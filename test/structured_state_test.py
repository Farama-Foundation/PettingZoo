"""Regression tests for structured global state, including cases from PR #1458."""

import warnings

import gymnasium
import numpy as np
import pytest

from pettingzoo.test.example_envs import (
    generated_agents_env_v0,
    generated_agents_parallel_v0,
)
from pettingzoo.test.state_test import test_parallel_env as check_parallel
from pettingzoo.test.state_test import test_state as check_aec
from pettingzoo.test.state_test import test_state_space as check_space
from pettingzoo.utils.conversions import (
    aec_to_parallel,
    parallel_to_aec,
    turn_based_aec_to_parallel,
)
from pettingzoo.utils.env import ParallelEnv
from pettingzoo.utils.wrappers.base import BaseWrapper
from pettingzoo.utils.wrappers.base_parallel import BaseParallelWrapper


@pytest.mark.parametrize(
    ("make_space", "make_state"),
    [
        (
            lambda space: gymnasium.spaces.Dict({"environment": space}),
            lambda state: {"environment": state},
        ),
        (
            lambda space: gymnasium.spaces.Tuple((space,)),
            lambda state: (state,),
        ),
    ],
)
def test_structured_state(make_space, make_state):
    """Structured state values should be accepted throughout the public API."""

    class StructuredStateAECWrapper(BaseWrapper):
        def __init__(self, env):
            super().__init__(env)
            self.state_space = make_space(env.state_space)

        def state(self):
            return make_state(self.env.state())

    class StructuredStateParallelWrapper(BaseParallelWrapper):
        def __init__(self, env):
            super().__init__(env)
            self.state_space = make_space(env.state_space)

        def state(self):
            return make_state(self.env.state())

    aec_env = StructuredStateAECWrapper(generated_agents_env_v0.env())
    parallel_env = StructuredStateParallelWrapper(
        generated_agents_parallel_v0.parallel_env()
    )

    with warnings.catch_warnings():
        warnings.simplefilter("error")
        check_space(aec_env)
        check_aec(aec_env, num_cycles=2)
        check_parallel(parallel_env, num_cycles=3)


def test_structured_state_outside_space():
    """Structured states must still satisfy their declared state space."""

    class InvalidStateWrapper(BaseWrapper):
        def __init__(self, env):
            super().__init__(env)
            self.state_space = gymnasium.spaces.Dict({"environment": env.state_space})

        def state(self):
            return {"unexpected": self.env.state()}

    env = InvalidStateWrapper(generated_agents_env_v0.env())
    with pytest.raises(AssertionError, match="outside its state space"):
        check_aec(env, num_cycles=1)


@pytest.mark.parametrize("initial_array", [False, True])
def test_state_concrete_type_can_change(initial_array):
    """Containment permits Python/NumPy scalars and array-like state values."""

    class MixedStateWrapper(BaseWrapper):
        def __init__(self, env):
            super().__init__(env)
            self.state_space = (
                gymnasium.spaces.Box(0, 3, shape=(2,), dtype=np.float64)
                if initial_array
                else gymnasium.spaces.Discrete(3)
            )
            self.calls = 0

        def state(self):
            self.calls += 1
            if initial_array:
                return (1.0, 2.0) if self.calls == 1 else np.array([1.0, 2.0])
            return 1 if self.calls % 2 else np.int64(1)

    env = MixedStateWrapper(generated_agents_env_v0.env())
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        # Box.contains warns when it converts a valid tuple to an array.
        if initial_array:
            warnings.filterwarnings(
                "ignore", message=".*Casting input x to numpy array.*"
            )
        check_aec(env, num_cycles=2)


class MaskedStateEnv(ParallelEnv):
    """One legal action per step, communicated via observations or infos."""

    metadata = {}
    render_mode = None
    possible_agents = ["player"]
    state_space = gymnasium.spaces.Dict({"turn": gymnasium.spaces.Discrete(3)})

    def __init__(self, mask_in_obs=False):
        self.actions = gymnasium.spaces.Discrete(2, seed=11)
        self.mask_in_obs = mask_in_obs

    def action_space(self, agent):
        return self.actions

    def _obs_and_infos(self):
        mask = np.array([1, 0] if self.turn == 0 else [0, 1], dtype=np.int8)
        if self.mask_in_obs:
            return {"player": {"action_mask": mask}}, {"player": {}}
        return {"player": 0}, {"player": {"action_mask": mask}}

    def reset(self, seed=None, options=None):
        self.agents = self.possible_agents.copy()
        self.turn = 0
        return self._obs_and_infos()

    def step(self, actions):
        assert actions == {"player": self.turn}
        self.turn += 1
        done = self.turn == 2
        if done:
            self.agents = []
        obs, infos = self._obs_and_infos()
        return (
            obs,
            {"player": 0},
            {"player": done},
            {"player": False},
            infos,
        )

    def state(self):
        return {"turn": self.turn}


@pytest.mark.parametrize("mask_in_obs", [False, True])
@pytest.mark.parametrize("parallel", [False, True])
def test_state_uses_current_mask(mask_in_obs, parallel):
    env = MaskedStateEnv(mask_in_obs)
    if parallel:
        check_parallel(env)
    else:
        check_aec(parallel_to_aec(env), num_cycles=3)
    assert env.turn == 2


@pytest.mark.parametrize("convert", [aec_to_parallel, turn_based_aec_to_parallel])
def test_conversions_preserve_structured_state(convert):
    source = MaskedStateEnv()
    aec = parallel_to_aec(source)
    # Keep the conversion from unwrapping directly to the original Parallel env.
    converted = convert(BaseWrapper(aec))
    converted.reset(seed=0)
    assert converted.state_space == source.state_space
    assert converted.state() == {"turn": 0}
    converted.step({"player": 0})
    assert converted.state() == {"turn": 1}
    assert converted.state_space.contains(converted.state())


@pytest.mark.parametrize("parallel", [False, True])
@pytest.mark.parametrize("invalid_turn", [1, 2])
def test_state_invalid_after_step(parallel, invalid_turn):
    class InvalidAfterStep(MaskedStateEnv):
        def state(self):
            return {"turn": 3} if self.turn == invalid_turn else super().state()

    env = InvalidAfterStep()
    with pytest.raises(AssertionError, match="outside"):
        if parallel:
            check_parallel(env)
        else:
            check_aec(parallel_to_aec(env), num_cycles=2)


@pytest.mark.parametrize("parallel", [False, True])
def test_stacked_sequence_state_can_change_length(parallel):
    """A stack of discrete values can grow from zero to one to two entries."""

    class SequenceStateEnv(MaskedStateEnv):
        state_space = gymnasium.spaces.Sequence(
            gymnasium.spaces.Discrete(3), stack=True
        )

        def state(self):
            return np.arange(1, self.turn + 1, dtype=np.int64)

    env = SequenceStateEnv()
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        if parallel:
            check_parallel(env)
        else:
            check_aec(parallel_to_aec(env), num_cycles=2)
    assert env.turn == 2
