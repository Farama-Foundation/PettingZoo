from __future__ import annotations

import functools
import pickle

import numpy as np
import pytest
from gymnasium.spaces import Box, Discrete

from pettingzoo.test import api_test, parallel_api_test
from pettingzoo.utils.env import AECEnv, ParallelEnv
from pettingzoo.utils.wrappers import (
    ColorReductionObservationParallelV1,
    ColorReductionObservationV1,
)

AGENTS = ["agent_0", "agent_1"]

DEFAULT_SPACE = Box(low=0, high=255, shape=(2, 2, 3), dtype=np.uint8)

# 2x2 RGB images, one per agent.
FIXED_OBS = {
    "agent_0": np.array(
        [[[10, 20, 30], [0, 0, 0]], [[255, 255, 255], [100, 150, 200]]], dtype=np.uint8
    ),
    "agent_1": np.array(
        [[[1, 2, 3], [4, 5, 6]], [[7, 8, 9], [10, 11, 12]]], dtype=np.uint8
    ),
}

# 0.299 * 10 + 0.587 * 20 + 0.114 * 30 = 18.15, and so on, truncated to uint8.
EXPECTED_GRAY_0 = np.array([[18, 0], [255, 140]], dtype=np.uint8)

# A space whose upper bound differs per channel, so the four modes give four
# different reduced spaces: 18 for full (18.15 truncated), then 10, 20, 30.
CHANNEL_SPACE = Box(
    low=0,
    high=np.tile(np.array([10, 20, 30], dtype=np.uint8), (2, 2, 1)),
    dtype=np.uint8,
)
CHANNEL_HIGHS = [("full", 18), ("R", 10), ("G", 20), ("B", 30)]

# A non-uint8 space, to pin down what each mode does to the dtype.
FLOAT_SPACE = Box(low=0.0, high=1.0, shape=(2, 2, 3), dtype=np.float32)
FLOAT_OBS = (np.arange(12, dtype=np.float32) / 11.0).reshape(2, 2, 3)


class DummyAEC(AECEnv):
    metadata = {"render_modes": [], "name": "dummy_aec"}

    def __init__(self, space=None, obs=None):
        super().__init__()
        self.possible_agents = list(AGENTS)
        self._space = DEFAULT_SPACE if space is None else space
        self._obs = FIXED_OBS if obs is None else obs

    def observation_space(self, agent):
        return self._space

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
        return self._obs[agent]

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

    def __init__(self, space=None, obs=None):
        super().__init__()
        self.possible_agents = list(AGENTS)
        self._space = DEFAULT_SPACE if space is None else space
        self._obs = FIXED_OBS if obs is None else obs

    def observation_space(self, agent):
        return self._space

    @functools.cache
    def action_space(self, agent):
        return Discrete(2)

    def reset(self, seed=None, options=None):
        self.agents = list(self.possible_agents)
        self._step_count = 0
        return dict(self._obs), {a: {} for a in self.agents}

    def step(self, actions):
        self._step_count += 1
        done = self._step_count >= 8
        obs = dict(self._obs)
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


def float_obs():
    return dict.fromkeys(AGENTS, FLOAT_OBS)


@pytest.mark.parametrize(
    ("wrapper", "base"),
    [
        (ColorReductionObservationV1, DummyAEC),
        (ColorReductionObservationParallelV1, DummyParallel),
    ],
)
def test_restore_legacy_observation_spaces(wrapper, base):
    """A 1.28.0 pickle can contain stale reduced Boxes without their sources."""
    inner = base()
    env = wrapper(inner)
    env._obs_spaces = {agent: env.observation_space(agent) for agent in AGENTS}
    inner._space = Box(0, 100, shape=(3, 4, 3), dtype=np.uint8)
    inner._obs = dict.fromkeys(AGENTS, inner._space.low)

    restored = pickle.loads(pickle.dumps(env))
    result = restored.reset()
    for agent in AGENTS:
        obs = restored.observe(agent) if result is None else result[0][agent]
        space = restored.observation_space(agent)
        assert space.contains(obs)
        assert restored.observation_space(agent) is space


@pytest.mark.parametrize("mode", ["full", "B"])
@pytest.mark.parametrize("parallel", [False, True])
def test_replaced_observation_space(mode, parallel):
    """A generated agent can reuse a name with a different image space."""
    if parallel:
        base = DummyParallel()
        env = ColorReductionObservationParallelV1(base, mode)
    else:
        base = DummyAEC()
        env = ColorReductionObservationV1(base, mode)

    env.reset()
    old = env.observation_space(AGENTS[0])
    assert env.observation_space(AGENTS[0]) is old

    base._space = Box(0, 100, shape=(3, 4, 3), dtype=np.uint8)
    base._obs = {a: base._space.sample() for a in AGENTS}
    if parallel:
        observations, _ = env.reset()
        obs = observations[AGENTS[0]]
    else:
        env.reset()
        obs = env.observe(AGENTS[0])

    current = env.observation_space(AGENTS[0])
    assert current is not old
    assert current.contains(obs)
    assert env.observation_space(AGENTS[0]) is current


@pytest.mark.parametrize("mode", ["full", "R", "G", "B"])
@pytest.mark.parametrize("agent", AGENTS)
def test_aec_observation_space_drops_channel_axis(mode, agent):
    space = ColorReductionObservationV1(DummyAEC(), mode).observation_space(agent)
    assert isinstance(space, Box)
    assert space.shape == (2, 2)
    assert space.dtype == np.uint8
    assert np.array_equal(space.low, np.zeros((2, 2), dtype=np.uint8))
    assert np.array_equal(space.high, np.full((2, 2), 255, dtype=np.uint8))


@pytest.mark.parametrize("mode", ["full", "R", "G", "B"])
def test_parallel_observation_space_drops_channel_axis(mode):
    space = ColorReductionObservationParallelV1(
        DummyParallel(), mode
    ).observation_space("agent_0")
    assert space.shape == (2, 2)
    assert space.dtype == np.uint8


@pytest.mark.parametrize("mode,high", CHANNEL_HIGHS)
def test_aec_space_bounds_follow_the_mode(mode, high):
    space = ColorReductionObservationV1(
        DummyAEC(space=CHANNEL_SPACE), mode
    ).observation_space("agent_0")
    assert np.array_equal(space.low, np.zeros((2, 2), dtype=np.uint8))
    assert np.array_equal(space.high, np.full((2, 2), high, dtype=np.uint8))


@pytest.mark.parametrize("mode,high", CHANNEL_HIGHS)
def test_parallel_space_bounds_follow_the_mode(mode, high):
    space = ColorReductionObservationParallelV1(
        DummyParallel(space=CHANNEL_SPACE), mode
    ).observation_space("agent_0")
    assert np.array_equal(space.high, np.full((2, 2), high, dtype=np.uint8))


def test_aec_grayscale_matches_hand_computed_values():
    env = ColorReductionObservationV1(DummyAEC(), "full")
    env.reset(seed=0)

    obs = env.observe("agent_0")
    assert np.array_equal(obs, EXPECTED_GRAY_0)
    assert obs.dtype == np.uint8
    assert env.observation_space("agent_0").contains(obs)


@pytest.mark.parametrize("mode,channel", [("R", 0), ("G", 1), ("B", 2)])
@pytest.mark.parametrize("agent", AGENTS)
def test_aec_single_channel_modes(mode, channel, agent):
    env = ColorReductionObservationV1(DummyAEC(), mode)
    env.reset(seed=0)

    obs = env.observe(agent)
    assert np.array_equal(obs, FIXED_OBS[agent][:, :, channel])
    assert env.observation_space(agent).contains(obs)


@pytest.mark.parametrize("mode,channel", [("R", 0), ("G", 1), ("B", 2)])
def test_aec_single_channel_modes_keep_the_input_dtype(mode, channel):
    env = ColorReductionObservationV1(
        DummyAEC(space=FLOAT_SPACE, obs=float_obs()), mode
    )
    env.reset(seed=0)

    space = env.observation_space("agent_0")
    assert space.dtype == np.float32
    assert np.array_equal(space.high, np.ones((2, 2), dtype=np.float32))

    obs = env.observe("agent_0")
    assert obs.dtype == np.float32
    assert np.array_equal(obs, FLOAT_OBS[:, :, channel])
    assert space.contains(obs)


@pytest.mark.parametrize("mode,channel", [("R", 0), ("G", 1), ("B", 2)])
def test_parallel_single_channel_modes_keep_the_input_dtype(mode, channel):
    env = ColorReductionObservationParallelV1(
        DummyParallel(space=FLOAT_SPACE, obs=float_obs()), mode
    )
    obs, _ = env.reset(seed=0)

    assert env.observation_space("agent_0").dtype == np.float32
    assert obs["agent_0"].dtype == np.float32
    assert np.array_equal(obs["agent_0"], FLOAT_OBS[:, :, channel])


def test_full_mode_returns_uint8_for_a_float_space():
    # SuperSuit casts the grayscale result to uint8 whatever went in, so a float
    # space in [0, 1] comes out as a uint8 Box and the values truncate to 0.
    env = ColorReductionObservationV1(
        DummyAEC(space=FLOAT_SPACE, obs=float_obs()), "full"
    )
    env.reset(seed=0)

    space = env.observation_space("agent_0")
    assert space.dtype == np.uint8
    assert np.array_equal(space.high, np.ones((2, 2), dtype=np.uint8))

    obs = env.observe("agent_0")
    assert obs.dtype == np.uint8
    assert np.array_equal(obs, np.zeros((2, 2), dtype=np.uint8))


def test_full_mode_clips_after_weighting_rgb():
    high = np.array([[[256, 256, 256], [300, 0, 0]]], dtype=np.uint16)
    space = Box(low=0, high=high, dtype=np.uint16)
    env = ColorReductionObservationV1(
        DummyAEC(space=space, obs=dict.fromkeys(AGENTS, high))
    )
    env.reset(seed=0)

    reduced = env.observation_space("agent_0")
    obs = env.observe("agent_0")
    assert np.array_equal(reduced.high, [[255, 89]])
    assert np.array_equal(obs, [[255, 89]])
    assert reduced.contains(obs)


def test_parallel_full_mode_handles_negative_float_bounds():
    image = np.array([[[-1, -1, -1], [1, 1, 1]]], dtype=np.float32)
    space = Box(low=-1.0, high=1.0, shape=image.shape, dtype=np.float32)
    env = ColorReductionObservationParallelV1(
        DummyParallel(space=space, obs=dict.fromkeys(AGENTS, image))
    )
    obs, _ = env.reset(seed=0)

    reduced = env.observation_space("agent_0")
    assert np.all(reduced.low == 0)
    assert np.all(reduced.high == 1)
    assert np.array_equal(obs["agent_0"], [[0, 1]])
    assert reduced.contains(obs["agent_0"])


def test_observation_does_not_alias_the_env_buffer():
    inner = DummyAEC()
    env = ColorReductionObservationV1(inner, "R")
    env.reset(seed=0)

    obs = env.observe("agent_0")
    obs[0, 0] = 99
    assert np.array_equal(inner.observe("agent_0"), FIXED_OBS["agent_0"])


def test_aec_last_is_reduced():
    env = ColorReductionObservationV1(DummyAEC(), "full")
    env.reset(seed=0)
    while env.agent_selection != "agent_0":
        env.step(0)

    obs, _, _, _, _ = env.last()
    assert np.array_equal(obs, EXPECTED_GRAY_0)


def test_parallel_reset_and_step_are_reduced():
    env = ColorReductionObservationParallelV1(DummyParallel(), "full")

    obs, _ = env.reset(seed=0)
    assert np.array_equal(obs["agent_0"], EXPECTED_GRAY_0)
    assert env.observation_space("agent_0").contains(obs["agent_0"])

    obs, _, _, _, _ = env.step(dict.fromkeys(env.agents, 0))
    assert np.array_equal(obs["agent_0"], EXPECTED_GRAY_0)
    assert obs["agent_1"].shape == (2, 2)


def test_parallel_single_channel_mode():
    env = ColorReductionObservationParallelV1(DummyParallel(), "G")
    obs, _ = env.reset(seed=0)
    assert np.array_equal(obs["agent_1"], FIXED_OBS["agent_1"][:, :, 1])


def test_default_mode_is_full():
    env = ColorReductionObservationV1(DummyAEC())
    env.reset(seed=0)
    assert np.array_equal(env.observe("agent_0"), EXPECTED_GRAY_0)


def test_observe_passes_through_none():
    class NoneObsEnv(DummyAEC):
        def observe(self, agent):
            return None

    env = ColorReductionObservationV1(NoneObsEnv())
    env.reset(seed=0)
    assert env.observe("agent_0") is None


def test_aec_str():
    inner = DummyAEC()
    assert (
        str(ColorReductionObservationV1(inner))
        == f"ColorReductionObservationV1<{inner}>"
    )


def test_parallel_str():
    inner = DummyParallel()
    assert (
        str(ColorReductionObservationParallelV1(inner))
        == f"ColorReductionObservationParallelV1<{inner}>"
    )


def test_aec_api():
    api_test(ColorReductionObservationV1(DummyAEC()), num_cycles=5)


def test_parallel_api():
    parallel_api_test(
        ColorReductionObservationParallelV1(DummyParallel()), num_cycles=5
    )


def test_rejects_parallel_env():
    with pytest.raises(AssertionError):
        ColorReductionObservationV1(DummyParallel())


@pytest.mark.parametrize("mode", ["gray", "r", "", "RGB", 0])
def test_rejects_unknown_mode(mode):
    with pytest.raises(AssertionError):
        ColorReductionObservationV1(DummyAEC(), mode)
    with pytest.raises(AssertionError):
        ColorReductionObservationParallelV1(DummyParallel(), mode)


@pytest.mark.parametrize(
    "space",
    [
        Discrete(4),
        Box(low=0, high=1, shape=(6,), dtype=np.float32),
        Box(low=0, high=255, shape=(2, 2, 4), dtype=np.uint8),
        Box(low=0, high=255, shape=(2, 2, 3, 1), dtype=np.uint8),
    ],
)
def test_rejects_non_image_observation_space(space):
    with pytest.raises(AssertionError, match="agent_0"):
        ColorReductionObservationV1(DummyAEC(space=space))
    with pytest.raises(AssertionError, match="agent_0"):
        ColorReductionObservationParallelV1(DummyParallel(space=space))
