from __future__ import annotations

import functools
import pickle

import numpy as np
import pytest
from gymnasium.spaces import Box, Dict, Discrete
from gymnasium.spaces.utils import flatten

from pettingzoo.test import api_test, parallel_api_test
from pettingzoo.test.example_envs import (
    generated_agents_env_v0,
    generated_agents_parallel_v0,
)
from pettingzoo.utils.env import AECEnv, ParallelEnv
from pettingzoo.utils.wrappers import FlattenObservationParallelV1, FlattenObservationV1

AGENTS = ["agent_0", "agent_1"]

FIXED_OBS = {
    "agent_0": np.arange(6, dtype=np.float32).reshape(2, 3) / 10.0,
    "agent_1": {"a": np.array([-1.0, -0.5, 0.0, 0.5], dtype=np.float32), "b": 2},
}


@functools.cache
def obs_space(agent):
    if agent == "agent_0":
        return Box(low=0.0, high=1.0, shape=(2, 3), dtype=np.float32)
    return Dict(
        {"a": Box(low=-1.0, high=1.0, shape=(4,), dtype=np.float32), "b": Discrete(3)}
    )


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


@pytest.mark.parametrize("agent", AGENTS)
def test_aec_observation_space_is_flat(agent):
    space = FlattenObservationV1(DummyAEC()).observation_space(agent)
    assert isinstance(space, Box)
    assert len(space.shape) == 1


@pytest.mark.parametrize("agent", AGENTS)
def test_parallel_observation_space_is_flat(agent):
    space = FlattenObservationParallelV1(DummyParallel()).observation_space(agent)
    assert isinstance(space, Box)
    assert len(space.shape) == 1


def test_flattened_sizes():
    env = FlattenObservationV1(DummyAEC())
    assert env.observation_space("agent_0").shape == (6,)
    assert env.observation_space("agent_1").shape == (7,)


@pytest.mark.parametrize("agent", AGENTS)
def test_aec_observe_matches_flatten(agent):
    inner = DummyAEC()
    env = FlattenObservationV1(inner)
    env.reset(seed=0)

    obs = env.observe(agent)
    assert np.allclose(obs, flatten(obs_space(agent), FIXED_OBS[agent]))
    assert env.observation_space(agent).contains(obs)

    raw = inner.observe(agent)
    assert not (isinstance(raw, np.ndarray) and raw.shape == np.asarray(obs).shape)


@pytest.mark.parametrize("agent", AGENTS)
def test_parallel_reset_matches_flatten(agent):
    env = FlattenObservationParallelV1(DummyParallel())
    obs, _ = env.reset(seed=0)
    assert np.allclose(obs[agent], flatten(obs_space(agent), FIXED_OBS[agent]))
    assert env.observation_space(agent).contains(obs[agent])


@pytest.mark.parametrize("agent", AGENTS)
def test_parallel_step_matches_flatten(agent):
    env = FlattenObservationParallelV1(DummyParallel())
    env.reset(seed=0)
    obs, _, _, _, _ = env.step(dict.fromkeys(env.agents, 0))
    assert np.allclose(obs[agent], flatten(obs_space(agent), FIXED_OBS[agent]))


@pytest.mark.parametrize("agent", AGENTS)
def test_aec_last_matches_flatten(agent):
    env = FlattenObservationV1(DummyAEC())
    env.reset(seed=0)
    while env.agent_selection != agent:
        env.step(0)

    obs, _, _, _, _ = env.last()
    assert np.allclose(obs, flatten(obs_space(agent), FIXED_OBS[agent]))


def test_observe_passes_through_none():
    class NoneObsEnv(DummyAEC):
        def observe(self, agent):
            return None

    env = FlattenObservationV1(NoneObsEnv())
    env.reset(seed=0)
    assert env.observe("agent_0") is None


def test_aec_api():
    api_test(FlattenObservationV1(DummyAEC()), num_cycles=5)


def test_parallel_api():
    parallel_api_test(FlattenObservationParallelV1(DummyParallel()), num_cycles=5)


def test_rejects_parallel_env():
    with pytest.raises(AssertionError):
        FlattenObservationV1(DummyParallel())


@pytest.mark.parametrize("seed", [1, 3])
def test_aec_observation_spaces_after_reset(seed):
    env = FlattenObservationV1(generated_agents_env_v0.env())
    env.reset(seed=1)
    for agent in env.agents:
        assert env.observation_space(agent).contains(env.observe(agent))

    env.reset(seed=seed)
    for agent in env.agents:
        space = env.observation_space(agent)
        assert space is env.observation_space(agent)
        assert space.contains(env.observe(agent))
    env.step(env.action_space(env.agent_selection).sample())
    assert env.observation_space(env.agent_selection).contains(env.last()[0])


@pytest.mark.parametrize("seed", [1, 3])
def test_parallel_observation_spaces_after_reset(seed):
    env = FlattenObservationParallelV1(generated_agents_parallel_v0.parallel_env())
    observations, _ = env.reset(seed=1)
    for agent, obs in observations.items():
        assert env.observation_space(agent).contains(obs)

    observations, _ = env.reset(seed=seed)
    for agent, obs in observations.items():
        space = env.observation_space(agent)
        assert space is env.observation_space(agent)
        assert space.contains(obs)
    observations, _, _, _, _ = env.step(
        {agent: env.action_space(agent).sample() for agent in env.agents}
    )
    for agent, obs in observations.items():
        assert env.observation_space(agent).contains(obs)


@pytest.mark.parametrize(
    "wrapper, inner",
    [(FlattenObservationV1, DummyAEC), (FlattenObservationParallelV1, DummyParallel)],
)
def test_flatten_keeps_seeded_space_across_resets(wrapper, inner):
    env = wrapper(inner())
    space = env.observation_space("agent_0")
    space.seed(43)
    reference = Box(space.low, space.high, dtype=space.dtype, seed=43)
    for seed in (1, 3):
        env.reset(seed=seed)
        assert env.observation_space("agent_0") is space
        np.testing.assert_array_equal(space.sample(), reference.sample())


@pytest.mark.parametrize(
    "wrapper, inner",
    [(FlattenObservationV1, DummyAEC), (FlattenObservationParallelV1, DummyParallel)],
)
def test_flatten_refreshes_only_the_replaced_space(wrapper, inner, monkeypatch):
    base = inner()
    spaces = {a: base.observation_space(a) for a in AGENTS}
    monkeypatch.setattr(base, "observation_space", spaces.__getitem__)
    env = wrapper(base)
    previous = env.observation_space("agent_0")
    unchanged = env.observation_space("agent_1")
    spaces["agent_0"] = Box(-2, 3, shape=(2, 3), dtype=np.float32)

    env.reset(seed=5)
    current = env.observation_space("agent_0")
    assert current is not previous
    np.testing.assert_array_equal(current.low, -2)
    np.testing.assert_array_equal(current.high, 3)
    assert env.observation_space("agent_1") is unchanged


@pytest.mark.parametrize(
    "wrapper, inner",
    [(FlattenObservationV1, DummyAEC), (FlattenObservationParallelV1, DummyParallel)],
)
def test_flatten_restores_legacy_space_cache(wrapper, inner):
    env = wrapper(inner())
    env.observation_space("agent_0")
    env.__dict__.pop("_source_spaces", None)
    restored = pickle.loads(pickle.dumps(env))
    space = restored.observation_space("agent_0")
    assert space.contains(FIXED_OBS["agent_0"].ravel())
    assert restored.observation_space("agent_0") is space
