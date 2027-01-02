from __future__ import annotations

import functools
from typing import Any

import numpy as np
import pytest
from gymnasium.spaces import Box, Dict, Discrete

from pettingzoo.test import api_test, parallel_api_test
from pettingzoo.utils.env import AECEnv, ParallelEnv
from pettingzoo.utils.wrappers import ResizeObservationParallelV2, ResizeObservationV2

AGENTS = ["agent_0", "agent_1"]

DEFAULT_SPACE = Box(low=0, high=255, shape=(4, 4, 3), dtype=np.uint8)

# 2x2 affine image: f(y, x) = 80 * y + 40 * x
SMALL_2X2 = np.array([[0, 40], [80, 120]], dtype=np.uint8)
EXPECTED_UPSAMPLE_BILINEAR = np.array(
    [
        [0, 10, 30, 40],
        [20, 30, 50, 60],
        [60, 70, 90, 100],
        [80, 90, 110, 120],
    ],
    dtype=np.uint8,
)
EXPECTED_UPSAMPLE_NEAREST = np.array(
    [
        [0, 0, 40, 40],
        [0, 0, 40, 40],
        [80, 80, 120, 120],
        [80, 80, 120, 120],
    ],
    dtype=np.uint8,
)

# 4x4 image for exact 2x downsampling.
GRID_4X4 = (np.arange(16, dtype=np.float32) * 10.0).reshape(4, 4)
EXPECTED_DOWNSAMPLE_BILINEAR = np.array(
    [[25.0, 45.0], [105.0, 125.0]], dtype=np.float32
)
EXPECTED_DOWNSAMPLE_NEAREST = np.array([[50.0, 70.0], [130.0, 150.0]], dtype=np.float32)

DEFAULT_OBS = {
    "agent_0": np.broadcast_to(
        (np.arange(16, dtype=np.uint8) * 10).reshape(4, 4, 1), (4, 4, 3)
    ).copy(),
    "agent_1": np.broadcast_to(
        (np.arange(16, dtype=np.uint8) * 5 + 100).reshape(4, 4, 1), (4, 4, 3)
    ).copy(),
}


class DummyAEC(AECEnv):
    metadata = {"render_modes": [], "name": "dummy_aec"}

    def __init__(self, spaces=None, obs_sequence=None):
        super().__init__()
        self.possible_agents = list(AGENTS)
        if spaces is None:
            self._spaces = dict.fromkeys(AGENTS, DEFAULT_SPACE)
        elif isinstance(spaces, dict):
            self._spaces = dict(spaces)
        else:
            self._spaces = dict.fromkeys(AGENTS, spaces)
        self._obs_sequence = (
            [DEFAULT_OBS] if obs_sequence is None else list(obs_sequence)
        )
        self._obs_idx = 0

    def observation_space(self, agent):
        return self._spaces[agent]

    @functools.cache
    def action_space(self, agent):
        return Discrete(2)

    def reset(self, seed=None, options=None):
        self.agents = list(self.possible_agents)
        self.rewards = dict.fromkeys(self.agents, 0.0)
        self._cumulative_rewards = dict.fromkeys(self.agents, 0.0)
        self.terminations = dict.fromkeys(self.agents, False)
        self.truncations = dict.fromkeys(self.agents, False)
        self.infos = {a: {"step": 0} for a in self.agents}
        self._idx = 0
        self._step_count = 0
        self._obs_idx = 0
        self.agent_selection = self.agents[0]

    def observe(self, agent):
        frame = self._obs_sequence[min(self._obs_idx, len(self._obs_sequence) - 1)]
        return frame[agent]

    def step(self, action):
        if (
            self.terminations[self.agent_selection]
            or self.truncations[self.agent_selection]
        ):
            self._was_dead_step(action)
            return
        self._step_count += 1
        self._obs_idx += 1
        self._cumulative_rewards[self.agent_selection] = 0.0
        self.rewards = dict.fromkeys(self.agents, float(self._step_count))
        self.infos = {a: {"step": self._step_count} for a in self.agents}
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

    def __init__(self, spaces=None, obs_sequence=None):
        super().__init__()
        self.possible_agents = list(AGENTS)
        if spaces is None:
            self._spaces = dict.fromkeys(AGENTS, DEFAULT_SPACE)
        elif isinstance(spaces, dict):
            self._spaces = dict(spaces)
        else:
            self._spaces = dict.fromkeys(AGENTS, spaces)
        self._obs_sequence = (
            [DEFAULT_OBS] if obs_sequence is None else list(obs_sequence)
        )
        self._obs_idx = 0

    def observation_space(self, agent):
        return self._spaces[agent]

    @functools.cache
    def action_space(self, agent):
        return Discrete(2)

    def reset(self, seed=None, options=None):
        self.agents = list(self.possible_agents)
        self._step_count = 0
        self._obs_idx = 0
        return dict(self._obs_sequence[0]), {a: {"step": 0} for a in self.agents}

    def step(self, actions):
        self._step_count += 1
        self._obs_idx += 1
        done = self._step_count >= 8
        frame = self._obs_sequence[min(self._obs_idx, len(self._obs_sequence) - 1)]
        obs = dict(frame)
        rewards = dict.fromkeys(self.agents, float(self._step_count))
        terminations = dict.fromkeys(self.agents, done)
        truncations = dict.fromkeys(self.agents, False)
        infos = {a: {"step": self._step_count} for a in self.agents}
        if done:
            self.agents = []
        return obs, rewards, terminations, truncations, infos

    def render(self):
        return None

    def close(self):
        pass


@pytest.mark.parametrize(
    "linear_interp,expected",
    [
        (True, EXPECTED_UPSAMPLE_BILINEAR),
        (False, EXPECTED_UPSAMPLE_NEAREST),
    ],
)
def test_aec_upsample_2d_hand_computed(linear_interp, expected):
    space = Box(low=0, high=255, shape=(2, 2), dtype=np.uint8)
    obs_frame = {"agent_0": SMALL_2X2, "agent_1": SMALL_2X2 + 10}
    env = ResizeObservationV2(
        DummyAEC(spaces=space, obs_sequence=[obs_frame]),
        x_size=4,
        y_size=4,
        linear_interp=linear_interp,
    )
    env.reset(seed=0)

    resized_space = env.observation_space("agent_0")
    assert resized_space.shape == (4, 4)
    assert resized_space.dtype == np.uint8

    obs = env.observe("agent_0")
    assert obs is not None
    assert np.array_equal(obs, expected)
    assert obs.dtype == np.uint8
    assert resized_space.contains(obs)


@pytest.mark.parametrize(
    "linear_interp,expected",
    [
        (True, EXPECTED_DOWNSAMPLE_BILINEAR),
        (False, EXPECTED_DOWNSAMPLE_NEAREST),
    ],
)
def test_parallel_downsample_2d_hand_computed(linear_interp, expected):
    space = Box(low=0.0, high=200.0, shape=(4, 4), dtype=np.float32)
    obs_frame = {"agent_0": GRID_4X4, "agent_1": GRID_4X4 + 1.0}
    env = ResizeObservationParallelV2(
        DummyParallel(spaces=space, obs_sequence=[obs_frame]),
        x_size=2,
        y_size=2,
        linear_interp=linear_interp,
    )
    obs, _ = env.reset(seed=0)

    resized_space = env.observation_space("agent_0")
    assert resized_space.shape == (2, 2)
    assert resized_space.dtype == np.float32
    assert np.allclose(obs["agent_0"], expected)
    assert obs["agent_0"].dtype == np.float32
    assert resized_space.contains(obs["agent_0"])


def test_default_interpolation_is_linear():
    space = Box(low=0, high=255, shape=(2, 2), dtype=np.uint8)
    obs_frame = {"agent_0": SMALL_2X2, "agent_1": SMALL_2X2}
    env = ResizeObservationV2(
        DummyAEC(spaces=space, obs_sequence=[obs_frame]), x_size=4, y_size=4
    )
    assert env.linear_interp is True
    env.reset(seed=0)
    assert np.array_equal(env.observe("agent_0"), EXPECTED_UPSAMPLE_BILINEAR)


@pytest.mark.parametrize(
    "linear_interp,expected_row",
    [
        (True, np.array([10.0, 50.0], dtype=np.float32)),
        (False, np.array([20.0, 60.0], dtype=np.float32)),
    ],
)
def test_x_size_is_width_and_y_size_is_height(linear_interp, expected_row):
    # Input shape (H=2, W=4); resizing to x_size=2, y_size=4 yields (H=4, W=2).
    space = Box(low=0.0, high=100.0, shape=(2, 4), dtype=np.float32)
    grad = np.tile(np.array([0.0, 20.0, 40.0, 60.0], dtype=np.float32), (2, 1))
    obs_frame = {"agent_0": grad, "agent_1": grad}
    expected = np.tile(expected_row, (4, 1))

    aec = ResizeObservationV2(
        DummyAEC(spaces=space, obs_sequence=[obs_frame]),
        x_size=2,
        y_size=4,
        linear_interp=linear_interp,
    )
    aec.reset(seed=0)
    assert aec.observation_space("agent_0").shape == (4, 2)
    obs = aec.observe("agent_0")
    assert obs is not None
    assert obs.shape == (4, 2)
    assert np.allclose(obs, expected)
    assert aec.observation_space("agent_0").contains(obs)

    par = ResizeObservationParallelV2(
        DummyParallel(spaces=space, obs_sequence=[obs_frame]),
        x_size=2,
        y_size=4,
        linear_interp=linear_interp,
    )
    par_obs, _ = par.reset(seed=0)
    assert par.observation_space("agent_0").shape == (4, 2)
    assert np.allclose(par_obs["agent_0"], expected)


@pytest.mark.parametrize("channels", [1, 2, 3, 4])
@pytest.mark.parametrize("linear_interp", [True, False])
def test_3d_channel_layouts_preserve_channels(channels, linear_interp):
    space = Box(low=0, high=255, shape=(4, 6, channels), dtype=np.uint8)
    img = np.stack(
        [np.full((4, 6), 30 * (c + 1), dtype=np.uint8) for c in range(channels)],
        axis=-1,
    )
    obs_frame = {"agent_0": img, "agent_1": img}

    env = ResizeObservationParallelV2(
        DummyParallel(spaces=space, obs_sequence=[obs_frame]),
        x_size=3,
        y_size=5,
        linear_interp=linear_interp,
    )
    obs, _ = env.reset(seed=0)
    out_space = env.observation_space("agent_0")
    assert out_space.shape == (5, 3, channels)
    assert obs["agent_0"].shape == (5, 3, channels)
    assert obs["agent_0"].dtype == np.uint8
    assert out_space.contains(obs["agent_0"])
    for c in range(channels):
        assert np.all(obs["agent_0"][:, :, c] == 30 * (c + 1))


def test_uint8_bilinear_rounding_and_constant_max():
    # Non-integer interpolation [0, 2.75, 8.25, 11] rounds to [0, 3, 8, 11].
    space = Box(low=0, high=255, shape=(2, 2), dtype=np.uint8)
    grad = np.array([[0, 11], [0, 11]], dtype=np.uint8)
    white = np.full((2, 2), 255, dtype=np.uint8)
    env = ResizeObservationV2(
        DummyAEC(spaces=space, obs_sequence=[{"agent_0": grad, "agent_1": white}]),
        x_size=4,
        y_size=2,
        linear_interp=True,
    )
    env.reset(seed=0)
    expected_grad = np.array([[0, 3, 8, 11], [0, 3, 8, 11]], dtype=np.uint8)
    assert np.array_equal(env.observe("agent_0"), expected_grad)
    assert np.array_equal(env.observe("agent_1"), np.full((2, 4), 255, dtype=np.uint8))


@pytest.mark.parametrize("parallel", [False, True])
@pytest.mark.parametrize("dtype", [np.int64, np.uint64])
def test_bilinear_preserves_large_integer_pixels_and_bounds(parallel, dtype):
    maximum = np.iinfo(dtype).max
    # A constant channel and two exact halfway cases, rounding to even in both directions.
    pixels = np.full((2, 2, 3), maximum, dtype=dtype)
    pixels[:, 0, 1] = maximum - 1
    pixels[:, 0, 2] = maximum - 2
    pixels[:, 1, 2] = maximum - 1
    expected = np.array([[[maximum, maximum - 1, maximum - 1]]], dtype=dtype)
    space = Box(low=pixels, high=pixels, dtype=dtype)
    inner = DummyParallel if parallel else DummyAEC
    wrapper = ResizeObservationParallelV2 if parallel else ResizeObservationV2
    env = wrapper(
        inner(spaces=space, obs_sequence=[dict.fromkeys(AGENTS, pixels)]),
        x_size=1,
        y_size=1,
    )
    if parallel:
        observations, _ = env.reset()
        observation = observations["agent_0"]
    else:
        env.reset()
        observation = env.observe("agent_0")

    resized = env.observation_space("agent_0")
    np.testing.assert_array_equal(observation, expected)
    np.testing.assert_array_equal(resized.low, expected)
    np.testing.assert_array_equal(resized.high, expected)


def test_bilinear_constant_int64_max():
    pixels = np.full((2, 2), np.iinfo(np.int64).max, dtype=np.int64)
    space = Box(low=pixels, high=pixels, dtype=np.int64)
    env = ResizeObservationV2(
        DummyAEC(spaces=space, obs_sequence=[dict.fromkeys(AGENTS, pixels)]),
        x_size=1,
        y_size=1,
    )
    env.reset()
    np.testing.assert_array_equal(env.observe("agent_0"), pixels[:1, :1])


def test_bilinear_is_symmetric_under_flips():
    rng = np.random.default_rng(7)
    img = rng.uniform(-5.0, 5.0, size=(5, 7, 3)).astype(np.float32)
    space = Box(low=-5.0, high=5.0, shape=(5, 7, 3), dtype=np.float32)

    env = ResizeObservationParallelV2(
        DummyParallel(
            spaces=space,
            obs_sequence=[{"agent_0": img, "agent_1": np.flip(img, axis=(0, 1))}],
        ),
        x_size=4,
        y_size=3,
        linear_interp=True,
    )
    obs, _ = env.reset(seed=0)
    assert np.allclose(obs["agent_1"], np.flip(obs["agent_0"], axis=(0, 1)), atol=1e-6)


@pytest.mark.parametrize("linear_interp", [True, False])
def test_1x1_and_identity_resizes(linear_interp):
    space_1x1 = Box(low=0, high=255, shape=(1, 1, 3), dtype=np.uint8)
    pixel = np.array([[[12, 34, 56]]], dtype=np.uint8)
    env_1x1 = ResizeObservationV2(
        DummyAEC(spaces=space_1x1, obs_sequence=[{"agent_0": pixel, "agent_1": pixel}]),
        x_size=3,
        y_size=2,
        linear_interp=linear_interp,
    )
    env_1x1.reset(seed=0)
    out = env_1x1.observe("agent_0")
    assert out is not None
    assert out.shape == (2, 3, 3)
    assert np.array_equal(out, np.broadcast_to(pixel, (2, 3, 3)))

    # Identity resize returns exact copy without aliasing inner env buffer.
    inner = DummyAEC()
    env_id = ResizeObservationV2(inner, x_size=4, y_size=4, linear_interp=linear_interp)
    env_id.reset(seed=0)
    obs = env_id.observe("agent_0")
    assert obs is not None
    assert np.array_equal(obs, DEFAULT_OBS["agent_0"])
    obs[0, 0, 0] = 99
    assert np.array_equal(inner.observe("agent_0"), DEFAULT_OBS["agent_0"])


@pytest.mark.parametrize(
    "dtype", [np.uint8, np.int32, np.int64, np.float32, np.float64, np.bool_]
)
@pytest.mark.parametrize("linear_interp", [True, False])
def test_dtypes_and_space_containment(dtype, linear_interp):
    if dtype == np.bool_:
        space = Box(low=0, high=1, shape=(3, 5), dtype=dtype)
        sample = np.array(
            [
                [True, False, True, False, True],
                [False, True, False, True, False],
                [True, True, False, False, True],
            ],
            dtype=np.bool_,
        )
    elif np.issubdtype(dtype, np.integer):
        space = Box(low=0, high=200, shape=(3, 5, 2), dtype=dtype)
        sample = np.arange(30, dtype=dtype).reshape(3, 5, 2) * 5
    else:
        space = Box(low=-2.5, high=2.5, shape=(3, 5, 2), dtype=dtype)
        sample = np.linspace(-2.5, 2.5, 30, dtype=dtype).reshape(3, 5, 2)

    env = ResizeObservationV2(
        DummyAEC(spaces=space, obs_sequence=[{"agent_0": sample, "agent_1": sample}]),
        x_size=4,
        y_size=6,
        linear_interp=linear_interp,
    )
    env.reset(seed=0)
    out_space = env.observation_space("agent_0")
    obs = env.observe("agent_0")
    assert obs is not None
    assert out_space.dtype == np.dtype(dtype)
    assert obs.dtype == np.dtype(dtype)
    assert out_space.contains(obs)


@pytest.mark.parametrize("linear_interp", [True, False])
def test_non_uniform_and_infinite_bounds(linear_interp):
    # Spatially varying finite bounds.
    low = np.tile(np.array([0.0, 10.0, 20.0, 30.0], dtype=np.float32), (2, 1))
    high = low + 5.0
    non_uniform_space = Box(low=low, high=high, dtype=np.float32)

    # Infinite and partially infinite bounds.
    inf_low = np.array([[-np.inf, 0.0], [-np.inf, 0.0]], dtype=np.float32)
    inf_high = np.array([[1.0, np.inf], [1.0, np.inf]], dtype=np.float32)
    inf_space = Box(low=inf_low, high=inf_high, dtype=np.float32)

    obs_frame = {
        "agent_0": low + 2.5,
        "agent_1": np.array([[-10.0, 10.0], [-1.0, 5.0]], dtype=np.float32),
    }
    env = ResizeObservationParallelV2(
        DummyParallel(
            spaces={"agent_0": non_uniform_space, "agent_1": inf_space},
            obs_sequence=[obs_frame],
        ),
        x_size=3,
        y_size=3,
        linear_interp=linear_interp,
    )
    obs, _ = env.reset(seed=0)

    for agent in AGENTS:
        sp = env.observation_space(agent)
        assert not np.any(np.isnan(sp.low))
        assert not np.any(np.isnan(sp.high))
        assert sp.contains(obs[agent])

    # Unbounded Box(-inf, inf) preserves infinite bounds with no NaNs.
    unbounded = Box(low=-np.inf, high=np.inf, shape=(3, 3, 2), dtype=np.float64)
    unbounded_obs = np.ones((3, 3, 2), dtype=np.float64)
    env_inf = ResizeObservationV2(
        DummyAEC(
            spaces=unbounded,
            obs_sequence=[{"agent_0": unbounded_obs, "agent_1": unbounded_obs}],
        ),
        x_size=2,
        y_size=4,
        linear_interp=linear_interp,
    )
    env_inf.reset(seed=0)
    sp_inf = env_inf.observation_space("agent_0")
    assert np.all(np.isneginf(sp_inf.low))
    assert np.all(np.isposinf(sp_inf.high))
    assert sp_inf.contains(env_inf.observe("agent_0"))


def test_heterogeneous_agents_and_reset_step_progression():
    spaces = {
        "agent_0": Box(low=0, high=255, shape=(2, 2), dtype=np.uint8),
        "agent_1": Box(low=0.0, high=1.0, shape=(4, 4, 3), dtype=np.float32),
    }
    frame0 = {
        "agent_0": SMALL_2X2,
        "agent_1": np.zeros((4, 4, 3), dtype=np.float32),
    }
    frame1 = {
        "agent_0": np.full((2, 2), 200, dtype=np.uint8),
        "agent_1": np.ones((4, 4, 3), dtype=np.float32),
    }

    # Parallel reset and step update resized observations while keeping metadata.
    par = ResizeObservationParallelV2(
        DummyParallel(spaces=spaces, obs_sequence=[frame0, frame1]),
        x_size=4,
        y_size=4,
        linear_interp=True,
    )
    obs0, infos0 = par.reset(seed=0)
    assert obs0["agent_0"].shape == (4, 4)
    assert obs0["agent_1"].shape == (4, 4, 3)
    assert np.array_equal(obs0["agent_0"], EXPECTED_UPSAMPLE_BILINEAR)
    assert np.allclose(obs0["agent_1"], 0.0)
    assert infos0 == {"agent_0": {"step": 0}, "agent_1": {"step": 0}}

    obs1, rewards, terminations, truncations, infos1 = par.step(
        dict.fromkeys(par.agents, 0)
    )
    assert np.array_equal(obs1["agent_0"], np.full((4, 4), 200, dtype=np.uint8))
    assert np.allclose(obs1["agent_1"], 1.0)
    assert rewards == {"agent_0": 1.0, "agent_1": 1.0}
    assert terminations == {"agent_0": False, "agent_1": False}
    assert truncations == {"agent_0": False, "agent_1": False}
    assert infos1 == {"agent_0": {"step": 1}, "agent_1": {"step": 1}}

    # AEC reset, observe, last, and step update observations per agent.
    aec = ResizeObservationV2(
        DummyAEC(spaces=spaces, obs_sequence=[frame0, frame1]),
        x_size=4,
        y_size=4,
        linear_interp=True,
    )
    aec.reset(seed=0)
    last_obs0, _, _, _, info0 = aec.last()
    assert np.array_equal(last_obs0, EXPECTED_UPSAMPLE_BILINEAR)
    assert info0 == {"step": 0}

    aec.step(0)
    assert aec.agent_selection == "agent_1"
    last_obs1, _, _, _, info1 = aec.last()
    assert last_obs1.shape == (4, 4, 3)
    assert np.allclose(last_obs1, 1.0)
    assert info1 == {"step": 1}


def test_observe_passes_through_none():
    class NoneObsEnv(DummyAEC):
        def observe(self, agent):
            return None

    env = ResizeObservationV2(NoneObsEnv(), x_size=2, y_size=2)
    env.reset(seed=0)
    assert env.observe("agent_0") is None


def test_non_aliasing_for_both_modes():
    for linear_interp in (True, False):
        inner = DummyAEC()
        env = ResizeObservationV2(
            inner, x_size=2, y_size=3, linear_interp=linear_interp
        )
        env.reset(seed=0)
        obs = env.observe("agent_0")
        assert obs is not None
        obs[0, 0, 0] = 255
        assert np.array_equal(inner.observe("agent_0"), DEFAULT_OBS["agent_0"])


def test_late_possible_agents_validated_on_first_use():
    class LateBadAEC(DummyAEC):
        def __init__(self):
            super().__init__(spaces=Discrete(3))
            self.possible_agents = []

        def reset(self, seed=None, options=None):
            self.possible_agents = list(AGENTS)
            super().reset(seed=seed, options=options)

    class LateBadParallel(DummyParallel):
        def __init__(self):
            super().__init__(spaces=Discrete(3))
            self.possible_agents = []

        def reset(self, seed=None, options=None):
            self.possible_agents = list(AGENTS)
            return super().reset(seed=seed, options=options)

    env = ResizeObservationV2(LateBadAEC(), x_size=2, y_size=2)
    env.reset(seed=0)
    with pytest.raises(AssertionError, match="agent_0"):
        env.observe("agent_0")

    par_env = ResizeObservationParallelV2(LateBadParallel(), x_size=2, y_size=2)
    with pytest.raises(AssertionError, match="agent_0"):
        par_env.reset(seed=0)


def test_refreshes_when_underlying_space_changes():
    inner_aec = DummyAEC()
    aec = ResizeObservationV2(inner_aec, x_size=2, y_size=3)
    assert aec.observation_space("agent_0").shape == (3, 2, 3)

    inner_aec._spaces["agent_0"] = Box(
        low=0.0, high=1.0, shape=(5, 5), dtype=np.float32
    )
    updated_aec = aec.observation_space("agent_0")
    assert updated_aec.shape == (3, 2)
    assert updated_aec.dtype == np.float32

    inner_par = DummyParallel()
    par = ResizeObservationParallelV2(inner_par, x_size=2, y_size=3)
    assert par.observation_space("agent_0").shape == (3, 2, 3)

    inner_par._spaces["agent_0"] = Box(
        low=0.0, high=1.0, shape=(5, 5), dtype=np.float32
    )
    updated_par = par.observation_space("agent_0")
    assert updated_par.shape == (3, 2)
    assert updated_par.dtype == np.float32


@pytest.mark.parametrize("parallel", [False, True])
def test_refreshes_near_equal_replacement_bounds(parallel):
    old = Box(0.0, 1.0, shape=(2, 2), dtype=np.float32)
    new = Box(0.0, 1.000005, shape=(2, 2), dtype=np.float32)
    assert old == new

    cls = DummyParallel if parallel else DummyAEC
    wrapper = ResizeObservationParallelV2 if parallel else ResizeObservationV2
    inner = cls(spaces=old)
    env = wrapper(inner, x_size=3, y_size=3)

    first = env.observation_space("agent_0")
    assert env.observation_space("agent_0") is first

    inner._spaces = dict.fromkeys(AGENTS, new)
    inner._obs_sequence = [dict.fromkeys(AGENTS, new.high.copy())]
    if parallel:
        observations, _ = env.reset()
        observation = observations["agent_0"]
    else:
        env.reset()
        observation = env.observe("agent_0")

    assert new.contains(inner._obs_sequence[0]["agent_0"])
    assert env.observation_space("agent_0").contains(observation)


def test_accepts_numpy_integer_sizes():
    env = ResizeObservationV2(DummyAEC(), x_size=np.int64(3), y_size=np.int32(2))
    assert env.x_size == 3
    assert env.y_size == 2
    assert isinstance(env.x_size, int)
    assert isinstance(env.y_size, int)
    assert env.observation_space("agent_0").shape == (2, 3, 3)


@pytest.mark.parametrize("linear_interp", [True, False])
@pytest.mark.parametrize("target", [(1, 1), (1, 3), (3, 1)])
def test_unit_target_dimensions(linear_interp, target):
    x_size, y_size = target
    space = Box(low=0.0, high=200.0, shape=(4, 4), dtype=np.float32)
    env = ResizeObservationV2(
        DummyAEC(
            spaces=space, obs_sequence=[{"agent_0": GRID_4X4, "agent_1": GRID_4X4}]
        ),
        x_size=x_size,
        y_size=y_size,
        linear_interp=linear_interp,
    )
    env.reset(seed=0)
    obs = env.observe("agent_0")
    assert obs is not None
    assert obs.shape == (y_size, x_size)
    assert env.observation_space("agent_0").shape == (y_size, x_size)
    assert env.observation_space("agent_0").contains(obs)
    if target == (1, 1) and linear_interp:
        assert np.allclose(obs, np.array([[75.0]], dtype=np.float32))


@pytest.mark.parametrize("linear_interp", [True, False])
def test_signed_and_extreme_integer_bounds(linear_interp):
    int8_space = Box(low=-128, high=127, shape=(2, 2), dtype=np.int8)
    int8_img = np.array([[-128, 127], [127, -128]], dtype=np.int8)
    env_i8 = ResizeObservationV2(
        DummyAEC(
            spaces=int8_space,
            obs_sequence=[{"agent_0": int8_img, "agent_1": int8_img}],
        ),
        x_size=3,
        y_size=3,
        linear_interp=linear_interp,
    )
    env_i8.reset(seed=0)
    obs_i8 = env_i8.observe("agent_0")
    assert obs_i8 is not None
    assert obs_i8.dtype == np.int8
    assert env_i8.observation_space("agent_0").contains(obs_i8)

    for dtype in (np.int64, np.uint64):
        info = np.iinfo(dtype)
        ext_space = Box(low=info.min, high=info.max, shape=(2, 2), dtype=dtype)
        ext_img = np.array([[info.min, info.max], [info.max, info.min]], dtype=dtype)
        env_ext = ResizeObservationV2(
            DummyAEC(
                spaces=ext_space,
                obs_sequence=[{"agent_0": ext_img, "agent_1": ext_img}],
            ),
            x_size=3,
            y_size=3,
            linear_interp=linear_interp,
        )
        env_ext.reset(seed=0)
        obs_ext = env_ext.observe("agent_0")
        assert obs_ext is not None
        assert obs_ext.dtype == dtype
        assert env_ext.observation_space("agent_0").contains(obs_ext)


@pytest.mark.parametrize("linear_interp", [True, False])
def test_equal_bounds_and_readonly_non_contiguous_input(linear_interp):
    const_space = Box(low=7.0, high=7.0, shape=(3, 4), dtype=np.float32)
    base = np.full((6, 8), 7.0, dtype=np.float32)
    strided = base[::-2, ::2]
    strided.setflags(write=False)
    assert not strided.flags["C_CONTIGUOUS"]
    assert not strided.flags["WRITEABLE"]

    env = ResizeObservationV2(
        DummyAEC(
            spaces=const_space,
            obs_sequence=[{"agent_0": strided, "agent_1": strided}],
        ),
        x_size=2,
        y_size=2,
        linear_interp=linear_interp,
    )
    env.reset(seed=0)
    obs = env.observe("agent_0")
    assert obs is not None
    assert obs.flags["WRITEABLE"]
    assert np.allclose(obs, 7.0)
    assert env.observation_space("agent_0").contains(obs)


def test_env_without_possible_agents_attribute():
    class NoPossibleAgentsAEC(DummyAEC):
        def __init__(self):
            super().__init__()
            del self.possible_agents

    env = ResizeObservationV2(NoPossibleAgentsAEC(), x_size=2, y_size=2)
    env.agents = list(AGENTS)
    obs = env.observe("agent_0")
    assert obs is not None
    assert obs.shape == (2, 2, 3)
    assert env.observation_space("agent_0").contains(obs)


def test_str_representation():
    aec = DummyAEC()
    assert str(ResizeObservationV2(aec, 2, 2)) == f"ResizeObservationV2<{aec}>"
    par = DummyParallel()
    assert (
        str(ResizeObservationParallelV2(par, 2, 2))
        == f"ResizeObservationParallelV2<{par}>"
    )


@pytest.mark.parametrize("linear_interp", [True, False])
def test_aec_api(linear_interp):
    api_test(
        ResizeObservationV2(
            DummyAEC(), x_size=3, y_size=2, linear_interp=linear_interp
        ),
        num_cycles=5,
    )


@pytest.mark.parametrize("linear_interp", [True, False])
def test_parallel_api(linear_interp):
    parallel_api_test(
        ResizeObservationParallelV2(
            DummyParallel(), x_size=3, y_size=2, linear_interp=linear_interp
        ),
        num_cycles=5,
    )


def test_rejects_wrong_env_api():
    with pytest.raises(AssertionError):
        ResizeObservationV2(DummyParallel(), x_size=2, y_size=2)
    with pytest.raises(AssertionError):
        ResizeObservationParallelV2(DummyAEC(), x_size=2, y_size=2)


@pytest.mark.parametrize("bad_size", [0, -1, 2.5, True, False, "4", None])
def test_rejects_invalid_sizes(bad_size: Any):
    with pytest.raises(AssertionError):
        ResizeObservationV2(DummyAEC(), x_size=bad_size, y_size=2)
    with pytest.raises(AssertionError):
        ResizeObservationV2(DummyAEC(), x_size=2, y_size=bad_size)
    with pytest.raises(AssertionError):
        ResizeObservationParallelV2(DummyParallel(), x_size=bad_size, y_size=2)
    with pytest.raises(AssertionError):
        ResizeObservationParallelV2(DummyParallel(), x_size=2, y_size=bad_size)


@pytest.mark.parametrize("bad_interp", [0, 1, "linear", None])
def test_rejects_non_bool_linear_interp(bad_interp: Any):
    with pytest.raises(AssertionError):
        ResizeObservationV2(DummyAEC(), x_size=2, y_size=2, linear_interp=bad_interp)
    with pytest.raises(AssertionError):
        ResizeObservationParallelV2(
            DummyParallel(), x_size=2, y_size=2, linear_interp=bad_interp
        )


@pytest.mark.parametrize(
    "space",
    [
        Discrete(4),
        Dict({"img": Box(low=0, high=255, shape=(4, 4, 3), dtype=np.uint8)}),
        Box(low=0, high=1, shape=(), dtype=np.float32),
        Box(low=0, high=1, shape=(6,), dtype=np.float32),
        Box(low=0, high=255, shape=(2, 2, 3, 1), dtype=np.uint8),
        Box(low=0, high=255, shape=(0, 4), dtype=np.uint8),
        Box(low=0, high=255, shape=(4, 0, 3), dtype=np.uint8),
        Box(low=0, high=255, shape=(4, 4, 0), dtype=np.uint8),
    ],
)
def test_rejects_unsupported_observation_spaces(space):
    with pytest.raises(AssertionError, match="agent_0"):
        ResizeObservationV2(DummyAEC(spaces=space), x_size=2, y_size=2)
    with pytest.raises(AssertionError, match="agent_0"):
        ResizeObservationParallelV2(DummyParallel(spaces=space), x_size=2, y_size=2)


@pytest.mark.parametrize("linear_interp", [True, False])
@pytest.mark.parametrize(
    ("shape", "dtype"),
    [
        ((16, 24, 3), np.uint8),
        ((24, 16, 3), np.uint8),
        ((16, 24), np.float32),
        ((12, 18, 3), np.int32),
        ((12, 18), np.bool_),
    ],
)
def test_precomputed_plan_matches_standalone_resize_and_pickles(
    linear_interp, shape, dtype
):
    import pickle

    from pettingzoo.utils.wrappers.resize import _resize

    rng = np.random.default_rng(7)
    if dtype == np.bool_:
        frame = rng.integers(0, 2, size=shape, dtype=np.bool_)
        space = Box(low=0, high=1, shape=shape, dtype=np.bool_)
    elif np.issubdtype(dtype, np.integer):
        info = np.iinfo(dtype)
        low, high = max(info.min, -1000), min(info.max, 1000)
        frame = rng.integers(low, high, size=shape, dtype=dtype, endpoint=True)
        space = Box(low=low, high=high, shape=shape, dtype=dtype)
    else:
        frame = rng.uniform(-10.0, 10.0, size=shape).astype(dtype)
        space = Box(low=-10.0, high=10.0, shape=shape, dtype=dtype)

    env = ResizeObservationParallelV2(
        DummyParallel(
            spaces=space, obs_sequence=[{"agent_0": frame, "agent_1": frame}]
        ),
        x_size=9,
        y_size=7,
        linear_interp=linear_interp,
    )
    obs, _ = env.reset(seed=0)
    expected = _resize(frame, x_size=9, y_size=7, linear_interp=linear_interp)
    assert np.array_equal(obs["agent_0"], expected)
    assert obs["agent_0"].flags["WRITEABLE"]
    assert not np.shares_memory(obs["agent_0"], frame)

    restored = pickle.loads(pickle.dumps(env))
    obs_after, _ = restored.reset(seed=0)
    assert np.array_equal(obs_after["agent_0"], expected)
