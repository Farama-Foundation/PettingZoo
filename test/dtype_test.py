from __future__ import annotations

import functools
import pickle

import numpy as np
import pytest
from gymnasium.spaces import Box, Discrete

from pettingzoo.test import api_test, parallel_api_test
from pettingzoo.test.example_envs import (
    generated_agents_env_v0,
    generated_agents_parallel_v0,
)
from pettingzoo.utils.env import AECEnv, ParallelEnv
from pettingzoo.utils.wrappers import DtypeObservationParallelV1, DtypeObservationV1

AGENTS = ["agent_0", "agent_1"]

FIXED_OBS = {
    "agent_0": np.arange(12, dtype=np.uint8).reshape(2, 2, 3),
    "agent_1": np.array([-1.0, -0.5, 0.25, 1.0], dtype=np.float32),
}


@functools.cache
def obs_space(agent):
    if agent == "agent_0":
        return Box(low=0, high=255, shape=(2, 2, 3), dtype=np.uint8)
    return Box(low=-1.0, high=1.0, shape=(4,), dtype=np.float32)


class DummyAEC(AECEnv):
    metadata = {"render_modes": [], "name": "dummy_aec"}

    def __init__(self):
        super().__init__()
        self.possible_agents = list(AGENTS)

    def observation_space(self, agent):
        return obs_space(agent)

    @functools.cache
    def action_space(self, agent):
        return Discrete(2)

    def reset(self, seed=None, options=None):
        self.agents = list(self.possible_agents)
        self.rewards = dict.fromkeys(self.agents, 0.0)
        self._cumulative_rewards = dict.fromkeys(self.agents, 0.0)
        self.terminations = dict.fromkeys(self.agents, False)
        self.truncations = dict.fromkeys(self.agents, False)
        self.infos = {a: {} for a in self.agents}
        self._idx = 0
        self._step_count = 0
        self.agent_selection = self.agents[0]

    def observe(self, agent):
        return FIXED_OBS[agent]

    def step(self, action):
        if (
            self.terminations[self.agent_selection]
            or self.truncations[self.agent_selection]
        ):
            self._was_dead_step(action)
            return
        self._step_count += 1
        self._cumulative_rewards[self.agent_selection] = 0.0
        self.rewards = dict.fromkeys(self.agents, 0.0)
        if self._step_count >= 8:
            self.terminations = dict.fromkeys(self.agents, True)
        self._idx = (self._idx + 1) % len(self.agents)
        self.agent_selection = self.agents[self._idx]
        self._accumulate_rewards()

    def render(self):
        return None

    def close(self):
        pass


class DummyParallel(ParallelEnv):
    metadata = {"render_modes": [], "name": "dummy_parallel"}

    def __init__(self):
        super().__init__()
        self.possible_agents = list(AGENTS)

    def observation_space(self, agent):
        return obs_space(agent)

    @functools.cache
    def action_space(self, agent):
        return Discrete(2)

    def reset(self, seed=None, options=None):
        self.agents = list(self.possible_agents)
        self._step_count = 0
        return dict(FIXED_OBS), {a: {} for a in self.agents}

    def step(self, actions):
        self._step_count += 1
        done = self._step_count >= 8
        obs = dict(FIXED_OBS)
        rewards = dict.fromkeys(self.agents, 0.0)
        terminations = dict.fromkeys(self.agents, done)
        truncations = dict.fromkeys(self.agents, False)
        infos = {a: {} for a in self.agents}
        if done:
            self.agents = []
        return obs, rewards, terminations, truncations, infos

    def render(self):
        return None

    def close(self):
        pass


# shape, low, high each agent's space should have after a cast to float32.
EXPECTED_FLOAT32 = {
    "agent_0": ((2, 2, 3), 0.0, 255.0),
    "agent_1": ((4,), -1.0, 1.0),
}


@pytest.mark.parametrize("agent", AGENTS)
def test_aec_observation_space(agent):
    space = DtypeObservationV1(DummyAEC(), np.float32).observation_space(agent)
    shape, low, high = EXPECTED_FLOAT32[agent]
    assert isinstance(space, Box)
    assert space.dtype == np.float32
    assert space.shape == shape
    assert (space.low == low).all()
    assert (space.high == high).all()


@pytest.mark.parametrize("agent", AGENTS)
def test_parallel_observation_space(agent):
    space = DtypeObservationParallelV1(DummyParallel(), np.float32).observation_space(
        agent
    )
    shape, low, high = EXPECTED_FLOAT32[agent]
    assert isinstance(space, Box)
    assert space.dtype == np.float32
    assert space.shape == shape
    assert (space.low == low).all()
    assert (space.high == high).all()


@pytest.mark.parametrize("agent", AGENTS)
def test_aec_observe_is_cast(agent):
    env = DtypeObservationV1(DummyAEC(), np.float32)
    env.reset(seed=0)

    obs = env.observe(agent)
    assert obs.dtype == np.float32
    assert np.array_equal(obs, FIXED_OBS[agent].astype(np.float32))
    assert env.observation_space(agent).contains(obs)


@pytest.mark.parametrize("agent", AGENTS)
def test_parallel_reset_and_step_are_cast(agent):
    env = DtypeObservationParallelV1(DummyParallel(), np.float32)

    obs, _ = env.reset(seed=0)
    assert obs[agent].dtype == np.float32
    assert np.array_equal(obs[agent], FIXED_OBS[agent].astype(np.float32))
    assert env.observation_space(agent).contains(obs[agent])

    obs, _, _, _, _ = env.step(dict.fromkeys(env.agents, 0))
    assert obs[agent].dtype == np.float32
    assert np.array_equal(obs[agent], FIXED_OBS[agent].astype(np.float32))


@pytest.mark.parametrize("agent", AGENTS)
def test_aec_last_is_cast(agent):
    env = DtypeObservationV1(DummyAEC(), np.float32)
    env.reset(seed=0)
    while env.agent_selection != agent:
        env.step(0)

    obs, _, _, _, _ = env.last()
    assert obs.dtype == np.float32
    assert np.array_equal(obs, FIXED_OBS[agent].astype(np.float32))


def test_uint8_image_to_float32():
    env = DtypeObservationV1(DummyAEC(), np.float32)
    env.reset(seed=0)

    space = env.observation_space("agent_0")
    assert space.shape == (2, 2, 3)
    assert (space.low == 0.0).all()
    assert (space.high == 255.0).all()

    obs = env.observe("agent_0")
    assert obs.dtype == np.float32
    assert np.array_equal(obs, np.arange(12, dtype=np.float32).reshape(2, 2, 3))


def with_obs_space(env, space, obs):
    """Gives every agent of ``env`` the same observation space and observation."""
    env.observation_space = lambda agent: space
    if isinstance(env, AECEnv):
        env.observe = lambda agent: obs
    else:
        env.reset = lambda seed=None, options=None: (
            dict.fromkeys(env.possible_agents, obs),
            {},
        )
    return env


AEC_AND_PARALLEL = [
    (DummyAEC, DtypeObservationV1),
    (DummyParallel, DtypeObservationParallelV1),
]


@pytest.mark.parametrize("make_env, wrapper", AEC_AND_PARALLEL)
@pytest.mark.parametrize(
    "low, high",
    [(-np.inf, 1.0), (0.0, np.inf), (-np.inf, np.inf), (0.0, 300.0), (-300.0, 0.0)],
    ids=["low-inf", "high-inf", "both-inf", "high-overflow", "low-overflow"],
)
@pytest.mark.parametrize("dtype", [np.int8, np.uint8])
def test_unsafe_integer_cast_is_rejected(make_env, wrapper, low, high, dtype):
    space = Box(low, high, (2,), dtype=np.float32)
    env = with_obs_space(make_env(), space, np.zeros(2, dtype=np.float32))

    # "raise" shows that the bounds are rejected before numpy casts them
    with (
        np.errstate(invalid="raise"),
        pytest.raises(ValueError, match="cannot cast agent 'agent_0'"),
    ):
        wrapper(env, dtype)


@pytest.mark.parametrize(
    "space, dtype",
    [
        (Box(0, 2**63, (2,), dtype=np.uint64), np.int64),
        (Box(0.0, 2.0**63, (2,), dtype=np.float64), np.int64),
        (Box(0.0, 2.0**64, (2,), dtype=np.float64), np.uint64),
        (Box(-1, 1, (2,), dtype=np.int64), np.uint64),
    ],
)
def test_overflow_at_64_bit_limits_is_rejected(space, dtype):
    env = with_obs_space(DummyAEC(), space, space.low)
    with pytest.raises(ValueError, match="cannot cast agent 'agent_0'"):
        DtypeObservationV1(env, dtype)


@pytest.mark.parametrize("make_env, wrapper", AEC_AND_PARALLEL)
@pytest.mark.parametrize(
    "space, dtype",
    [
        (Box(0.0, 255.0, (2,), dtype=np.float32), np.uint8),
        (Box(-128.0, 127.0, (2,), dtype=np.float32), np.int8),
        # truncating toward zero brings these bounds inside the dtype
        (Box(-0.5, 255.5, (2,), dtype=np.float32), np.uint8),
        (Box(-(2**63), 2**63 - 1, (2,), dtype=np.int64), np.int64),
        (Box(0, 2**64 - 1, (2,), dtype=np.uint64), np.uint64),
        (Box(-np.inf, np.inf, (2,), dtype=np.float32), np.float64),
    ],
)
def test_successful_cast_contains_the_observation(make_env, wrapper, space, dtype):
    for bound in (space.low, space.high):
        env = wrapper(with_obs_space(make_env(), space, bound), dtype)
        result = env.reset(seed=0)
        obs = (
            env.observe("agent_0") if isinstance(env, AECEnv) else result[0]["agent_0"]
        )

        assert obs.dtype == dtype
        assert env.observation_space("agent_0").contains(obs)


def test_impossible_cast_names_the_wrapper_and_agent():
    with pytest.raises(
        ValueError, match=r"DtypeObservationV1 cannot cast agent 'agent_0'"
    ):
        DtypeObservationV1(DummyAEC(), np.int8)

    with pytest.raises(
        ValueError, match=r"DtypeObservationParallelV1 cannot cast agent 'agent_0'"
    ):
        DtypeObservationParallelV1(DummyParallel(), np.int8)


def test_str():
    inner = DummyAEC()
    assert (
        str(DtypeObservationV1(inner, np.float32)) == f"DtypeObservationV1<{inner!s}>"
    )
    inner = DummyParallel()
    assert (
        str(DtypeObservationParallelV1(inner, np.float32))
        == f"DtypeObservationParallelV1<{inner!s}>"
    )


def test_observe_passes_through_none():
    class NoneObsEnv(DummyAEC):
        def observe(self, agent):
            return None

    env = DtypeObservationV1(NoneObsEnv(), np.float32)
    env.reset(seed=0)
    assert env.observe("agent_0") is None


def test_aec_api():
    api_test(DtypeObservationV1(DummyAEC(), np.float32), num_cycles=5)


def test_parallel_api():
    parallel_api_test(
        DtypeObservationParallelV1(DummyParallel(), np.float32), num_cycles=5
    )


def test_rejects_parallel_env():
    with pytest.raises(AssertionError):
        DtypeObservationV1(DummyParallel(), np.float32)


def test_rejects_bad_dtype():
    with pytest.raises(TypeError):
        DtypeObservationV1(DummyAEC(), "not_a_dtype")


def test_rejects_non_box_space_at_construction():
    class DiscreteObsAEC(DummyAEC):
        def observation_space(self, agent):
            return Discrete(4)

    class DiscreteObsParallel(DummyParallel):
        def observation_space(self, agent):
            return Discrete(4)

    with pytest.raises(
        AssertionError, match="DtypeObservationV1 only supports Box observation spaces"
    ):
        DtypeObservationV1(DiscreteObsAEC(), np.float32)

    with pytest.raises(
        AssertionError,
        match="DtypeObservationParallelV1 only supports Box observation spaces",
    ):
        DtypeObservationParallelV1(DiscreteObsParallel(), np.float32)


def test_agent_outside_possible_agents_resolves_lazily():
    class ExtraAgentEnv(DummyAEC):
        def observation_space(self, agent):
            if agent == "agent_2":
                return Box(low=0.0, high=1.0, shape=(3,), dtype=np.float64)
            return obs_space(agent)

    env = DtypeObservationV1(ExtraAgentEnv(), np.float32)
    space = env.observation_space("agent_2")
    assert space.dtype == np.float32
    assert space.shape == (3,)


@pytest.mark.parametrize(
    "make_env, wrapper",
    [
        (generated_agents_env_v0.env, DtypeObservationV1),
        (generated_agents_parallel_v0.parallel_env, DtypeObservationParallelV1),
    ],
)
@pytest.mark.parametrize("dtype", [np.uint8, np.float32, np.float64])
def test_generated_agents_spaces_follow_reset(make_env, wrapper, dtype):
    env = wrapper(make_env(), dtype)
    for seed in (1, 3):
        result = env.reset(seed=seed)
        for _ in range(10):
            observations = (
                {agent: env.observe(agent) for agent in env.agents}
                if isinstance(env, AECEnv)
                else result[0]
            )
            for agent, observation in observations.items():
                base = env.env.observation_space(agent)
                space = env.observation_space(agent)
                assert space.shape == base.shape
                assert space.dtype == dtype
                assert np.array_equal(space.low, base.low.astype(dtype))
                assert np.array_equal(space.high, base.high.astype(dtype))
                assert space.contains(observation)
                assert env.observation_space(agent) is space
            if isinstance(env, AECEnv):
                env.step(env.action_space(env.agent_selection).sample())
            else:
                result = env.step(
                    {agent: env.action_space(agent).sample() for agent in env.agents}
                )
    env.close()


@pytest.mark.parametrize(
    "make_env, wrapper",
    [(DummyAEC, DtypeObservationV1), (DummyParallel, DtypeObservationParallelV1)],
)
def test_unchanged_spaces_keep_identity_and_seed_after_reset(make_env, wrapper):
    env = wrapper(make_env(), np.float32)
    space = env.observation_space("agent_0")
    space.seed(7)
    reference = Box(space.low, space.high, dtype=space.dtype)
    reference.seed(7)
    for seed in (1, 3):
        env.reset(seed=seed)
        assert env.observation_space("agent_0") is space
        assert np.array_equal(space.sample(), reference.sample())


@pytest.mark.parametrize(
    "make_env, wrapper",
    [(DummyAEC, DtypeObservationV1), (DummyParallel, DtypeObservationParallelV1)],
)
def test_replaced_space_with_same_shape_updates_bounds(make_env, wrapper, monkeypatch):
    inner = make_env()
    spaces = {agent: inner.observation_space(agent) for agent in AGENTS}
    monkeypatch.setattr(inner, "observation_space", spaces.__getitem__)
    env = wrapper(inner, np.float32)
    previous = env.observation_space("agent_0")
    unchanged = env.observation_space("agent_1")
    spaces["agent_0"] = Box(0, 100, shape=previous.shape, dtype=np.uint8)
    space = env.observation_space("agent_0")
    assert space is not previous
    assert space.shape == previous.shape
    assert np.all(space.high == 100)
    assert env.observation_space("agent_0") is space
    assert env.observation_space("agent_1") is unchanged


@pytest.mark.parametrize(
    "make_env, wrapper",
    [(DummyAEC, DtypeObservationV1), (DummyParallel, DtypeObservationParallelV1)],
)
def test_pickle_preserves_seeded_space(make_env, wrapper):
    env = wrapper(make_env(), np.float32)
    space = env.observation_space("agent_0")
    space.seed(7)
    restored = pickle.loads(pickle.dumps(env))
    restored_space = restored.observation_space("agent_0")
    assert restored.observation_space("agent_0") is restored_space
    assert np.array_equal(space.sample(), restored_space.sample())


@pytest.mark.parametrize(
    "make_env, wrapper",
    [(DummyAEC, DtypeObservationV1), (DummyParallel, DtypeObservationParallelV1)],
)
def test_spaces_created_before_source_cache_keep_seed(make_env, wrapper):
    env = wrapper(make_env(), np.float32)
    space = env.observation_space("agent_0")
    space.seed(7)
    reference = Box(space.low, space.high, dtype=space.dtype)
    reference.seed(7)
    env.__dict__.pop("_base_obs_spaces", None)
    assert env.observation_space("agent_0") is space
    assert np.array_equal(space.sample(), reference.sample())
