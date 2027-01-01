from __future__ import annotations

import warnings

import numpy as np
import pytest
from gymnasium.spaces import Box, Discrete, MultiBinary, MultiDiscrete

from pettingzoo.test.api_test import play_test
from pettingzoo.test.api_test import test_observation_action_spaces as check_spaces
from pettingzoo.test.state_test import test_state_space as check_state_space
from pettingzoo.utils.env import AECEnv

AGENTS = ["player_0", "player_1"]
OBS_SPACE = Box(0, 1, shape=(2,), dtype=np.float32)


class DummyAEC(AECEnv):
    metadata = {"render_modes": [], "name": "dummy_spaces"}

    def __init__(self, action_spaces):
        super().__init__()
        self.possible_agents = list(AGENTS)
        self.agents = list(AGENTS)
        self._action_spaces = action_spaces
        self.agent_selection = self.agents[0]

    def observation_space(self, agent):
        return OBS_SPACE

    def action_space(self, agent):
        return self._action_spaces[agent]

    def reset(self, seed=None, options=None):
        pass

    def observe(self, agent):
        return np.zeros(2, np.float32)

    def step(self, action):
        pass


def _space_warnings(action_spaces):
    env = DummyAEC(action_spaces)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        check_spaces(env, env.agents[0])
    return [str(w.message) for w in caught]


def test_different_discrete_action_space_sizes_warn():
    msgs = _space_warnings({"player_0": Discrete(2), "player_1": Discrete(5)})
    assert any("action space sizes" in m for m in msgs)


def test_same_discrete_action_spaces_do_not_warn_size():
    msgs = _space_warnings({"player_0": Discrete(2), "player_1": Discrete(2)})
    assert not any("action space sizes" in m for m in msgs)


def test_different_action_space_classes_warn():
    msgs = _space_warnings(
        {
            "player_0": Discrete(2),
            "player_1": Box(0, 1, shape=(2,), dtype=np.float32),
        }
    )
    assert any("class of action spaces" in m for m in msgs)


def test_multi_discrete_and_multi_binary_action_spaces_do_not_warn_type():
    # Any gymnasium space is a valid action space; api_test should not suggest
    # Box or Discrete instead. See issue #1259.
    for space in (MultiDiscrete([3, 4]), MultiBinary(3)):
        msgs = _space_warnings({"player_0": space, "player_1": space})
        assert not any("probably should be" in m for m in msgs), msgs


class DummyStateEnv:
    def __init__(self, state_space):
        self.state_space = state_space


def test_non_box_state_space_does_not_warn_type():
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        check_state_space(DummyStateEnv(MultiDiscrete([3, 4])))
    assert not any("probably should be" in str(w.message) for w in caught)


@pytest.mark.parametrize("truncated", [False, True])
def test_last_agent_out_of_bounds(truncated):
    class FinalObservationEnv(DummyAEC):
        def reset(self, seed=None, options=None):
            self.agents = list(self.possible_agents)
            self.agent_selection = self.agents[0]
            self.rewards = dict.fromkeys(self.agents, 0)
            self._cumulative_rewards = self.rewards.copy()
            self.terminations = dict.fromkeys(self.agents, False)
            self.truncations = dict.fromkeys(self.agents, False)
            self.infos = {a: {} for a in self.agents}

        def observe(self, agent):
            if self.num_agents == 1:
                return np.full(2, 2, dtype=np.float32)
            return np.ones(2, dtype=np.float32)

        def step(self, action):
            if action is None:
                return self._was_dead_step(action)
            self.terminations = dict.fromkeys(self.agents, not truncated)
            self.truncations = dict.fromkeys(self.agents, truncated)
            self._deads_step_first()

    env = FinalObservationEnv(dict.fromkeys(AGENTS, Discrete(2)))
    with pytest.raises(AssertionError, match="Out of bounds observation"):
        play_test(env, np.ones(2, dtype=np.float32), num_cycles=2)
