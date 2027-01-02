from __future__ import annotations

import functools
import importlib
import sys
import types
import warnings

import numpy as np
import pytest
from gymnasium import spaces
from gymnasium.spaces import Box, Dict, Discrete, MultiBinary, MultiDiscrete

from pettingzoo import ParallelEnv
from pettingzoo.test.parallel_test import parallel_api_test


class PredictableDiscrete(spaces.Discrete):
    def sample(self, mask=None, probability=None):
        if mask is None:
            return 0
        return super().sample(mask=mask, probability=probability)


class ActionMaskParallelEnv(ParallelEnv):
    metadata = {"name": "action_mask_parallel_test_v0"}

    def __init__(self, mask_location):
        self.mask_location = mask_location
        self.possible_agents = ["player_0"]
        self.agents = []
        self.steps = 0
        self.max_cycles = 1
        self._action_space = PredictableDiscrete(3)

    @functools.cache
    def observation_space(self, agent):
        observation = spaces.Box(low=0, high=1, shape=(1,), dtype=np.int8)
        if self.mask_location in ("observation", "both"):
            return spaces.Dict(
                {
                    "observation": observation,
                    "action_mask": spaces.MultiBinary(3),
                }
            )
        return observation

    @functools.cache
    def action_space(self, agent):
        return self._action_space

    def _observations(self):
        observation = np.array([0], dtype=np.int8)
        if self.mask_location in ("observation", "both"):
            observation = {
                "observation": observation,
                "action_mask": np.array([0, 1, 0], dtype=np.int8),
            }
        return dict.fromkeys(self.agents, observation)

    def _infos(self):
        info = {}
        if self.mask_location in ("info", "both"):
            info["action_mask"] = np.array([0, 0, 1], dtype=np.int8)
        return {agent: info.copy() for agent in self.agents}

    def reset(self, seed=None, options=None):
        self.agents = list(self.possible_agents)
        self.steps = 0
        return self._observations(), self._infos()

    def step(self, actions):
        action = actions["player_0"]
        expected_action = {
            "info": 2,
            "observation": 1,
            "both": 1,
            "none": None,
        }[self.mask_location]
        if expected_action is not None:
            assert action == expected_action
        else:
            assert self.action_space("player_0").contains(action)

        self.steps += 1
        truncated = self.steps >= self.max_cycles
        agents = list(self.agents)
        observations = self._observations()
        infos = self._infos()
        rewards = dict.fromkeys(agents, 0.0)
        terminations = dict.fromkeys(agents, False)
        truncations = dict.fromkeys(agents, truncated)
        if truncated:
            self.agents = []
        return observations, rewards, terminations, truncations, infos


class ReviveParallelEnv(ParallelEnv):
    """Has no possible_agents; player_1 terminates, then returns under the same name."""

    metadata = {"name": "revive_parallel_test_v0"}

    @functools.cache
    def observation_space(self, agent):
        return spaces.Discrete(1)

    @functools.cache
    def action_space(self, agent):
        return spaces.Discrete(1)

    def reset(self, seed=None, options=None):
        self.agents = ["player_0", "player_1"]
        return dict.fromkeys(self.agents, 0), {a: {} for a in self.agents}

    def step(self, actions):
        stepped = ["player_0", "player_1"]
        self.agents = ["player_0"] if "player_1" in actions else stepped
        observations = dict.fromkeys(stepped, 0)
        rewards = dict.fromkeys(stepped, 0)
        terminations = {a: a not in self.agents for a in stepped}
        truncations = dict.fromkeys(stepped, False)
        infos = {a: {} for a in stepped}
        return observations, rewards, terminations, truncations, infos


def test_parallel_api_test_rejects_revived_agent_without_possible_agents():
    with pytest.raises(AssertionError, match="agent cannot be revived once dead"):
        parallel_api_test(ReviveParallelEnv(), num_cycles=5)


@pytest.mark.parametrize("mask_location", ["info", "observation", "both", "none"])
def test_parallel_api_test_samples_only_masked_actions(mask_location):
    parallel_api_test(ActionMaskParallelEnv(mask_location), num_cycles=3)


class ObservationEnv(ParallelEnv):
    metadata = {"render_modes": [], "name": "observation_test"}

    def __init__(
        self, observation_space, observation_override=None, override_phase=None
    ):
        self.possible_agents = ["agent_0"]
        self._observation_space = observation_space
        self._action_space = Discrete(2)
        self.observation_override = observation_override
        self.override_phase = override_phase
        self.step_calls = 0

    def observation_space(self, agent):
        return self._observation_space

    def action_space(self, agent):
        return self._action_space

    def _observations(self, phase):
        observation = (
            self.observation_override
            if phase == self.override_phase
            else self._observation_space.sample()
        )
        return {"agent_0": observation}

    def reset(self, seed=None, options=None):
        self.agents = self.possible_agents[:]
        return self._observations("reset"), {"agent_0": {}}

    def step(self, actions):
        self.step_calls += 1
        return (
            self._observations("step"),
            {"agent_0": 0},
            {"agent_0": False},
            {"agent_0": False},
            {"agent_0": {}},
        )


MASKED_SPACE = Dict(
    {
        "observation": Box(0, 1, shape=(2,), dtype=np.float32),
        "action_mask": MultiBinary(2),
    }
)


@pytest.mark.parametrize("phase", ["reset", "step"])
@pytest.mark.parametrize(
    "space, observation",
    [
        (Box(0, 1, shape=(2,), dtype=np.float32), np.zeros(3, dtype=np.float32)),
        (Box(0, 1, shape=(2,), dtype=np.float32), np.zeros(2, dtype=np.float64)),
        (Box(0, 1, shape=(2,), dtype=np.float32), np.array([0, 2], dtype=np.float32)),
        (MASKED_SPACE, {"observation": np.zeros(2, dtype=np.float32)}),
        (MultiDiscrete([2, 3]), np.array([0, 3])),
        (
            MultiDiscrete([2, 3]),
            {
                "observation": np.array([0, 1]),
                "action_mask": np.ones(2, dtype=np.int8),
            },
        ),
    ],
    ids=["shape", "dtype", "bounds", "missing-mask", "multidiscrete", "dict-mismatch"],
)
def test_invalid_observation_fails(space, observation, phase):
    env = ObservationEnv(space, observation, phase)

    with pytest.raises(AssertionError) as exc_info:
        parallel_api_test(env, num_cycles=2)

    assert "agent_0" in str(exc_info.value)
    assert phase in str(exc_info.value)
    assert env.step_calls == (0 if phase == "reset" else 1)


def test_valid_dict_observations_with_action_mask():
    parallel_api_test(ObservationEnv(MASKED_SPACE), num_cycles=2)


def test_invalid_observation_from_seeded_reset_fails():
    class SeededResetObservationEnv(ObservationEnv):
        def reset(self, seed=None, options=None):
            observations, infos = super().reset(seed=seed, options=options)
            if seed == 0:
                observations["agent_0"] = np.full(2, 2, dtype=np.float32)
            return observations, infos

    env = SeededResetObservationEnv(Box(0, 1, shape=(2,), dtype=np.float32))
    with pytest.raises(AssertionError, match=r"agent_0.*reset"):
        parallel_api_test(env, num_cycles=2)

    assert env.step_calls == 0


@pytest.mark.parametrize("phase", ["reset", "step"])
def test_valid_observation_with_castable_dtype(phase):
    env = ObservationEnv(
        Box(0, 1, shape=(2,), dtype=np.float64),
        np.zeros(2, dtype=np.float32),
        phase,
    )
    parallel_api_test(env, num_cycles=2)


def test_missing_step_observation_keeps_existing_warning():
    class MissingObservationEnv(ObservationEnv):
        def step(self, actions):
            _, rewards, terminations, truncations, infos = super().step(actions)
            return {}, rewards, terminations, truncations, infos

    env = MissingObservationEnv(Box(0, 1, shape=(2,), dtype=np.float32))
    with pytest.warns(UserWarning, match="Live agent was not given observation"):
        parallel_api_test(env, num_cycles=1)


class ChangingAgentsEnv(ParallelEnv):
    metadata = {"render_modes": [], "name": "changing_agents_observation_test"}

    def __init__(self, possible_agents=True, invalid_joining_agent=False):
        if possible_agents:
            self.possible_agents = [0, 1]
        self._observation_spaces = {
            0: Box(0, 1, shape=(2,), dtype=np.float32),
            1: Discrete(3),
        }
        self._action_space = Discrete(2)
        self.invalid_joining_agent = invalid_joining_agent

    def observation_space(self, agent):
        # Detect attempts to check observations for agents that have left.
        assert agent in self.agents
        return self._observation_spaces[agent]

    def action_space(self, agent):
        return self._action_space

    def reset(self, seed=None, options=None):
        self.agents = [0]
        self.steps = 0
        return (
            {0: np.zeros(2, dtype=np.float32), "common": None},
            {0: {}, "common": {}},
        )

    def step(self, actions):
        self.steps += 1
        if self.steps == 1:
            self.agents = [0, 1]
            observations = {
                0: np.zeros(2, dtype=np.float32),
                1: 3 if self.invalid_joining_agent else 2,
            }
            terminations = {0: False, 1: False}
        elif self.steps == 2:
            self.agents = [1]
            observations = {0: None, 1: 2}
            terminations = {0: True, 1: False}
        else:
            self.agents = []
            observations = {1: None}
            terminations = {1: True}
        return (
            observations,
            dict.fromkeys(observations, 0),
            terminations,
            dict.fromkeys(observations, False),
            {agent: {} for agent in observations},
        )


@pytest.mark.parametrize("possible_agents", [True, False])
def test_valid_observations_with_changing_agents(possible_agents):
    env = ChangingAgentsEnv(possible_agents=possible_agents)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        parallel_api_test(env, num_cycles=3)

    assert env.agents == []
    assert all(
        "possible_agents" in str(w.message) or "No agents present" in str(w.message)
        for w in caught
    )


def test_invalid_observation_from_joining_agent_fails():
    env = ChangingAgentsEnv(invalid_joining_agent=True)

    with pytest.raises(AssertionError) as exc_info:
        parallel_api_test(env, num_cycles=3)

    assert "1" in str(exc_info.value)
    assert "step" in str(exc_info.value)
    assert env.steps == 1


def _load_atari_base_with_stub(monkeypatch, tmp_path):
    (tmp_path / "pong.bin").touch()

    class FakeALEInterface:
        @staticmethod
        def setLoggerMode(mode):
            pass

        def setFloat(self, key, value):
            pass

        def setInt(self, key, value):
            pass

        def getAvailableModes(self, num_players):
            return [0]

        def setMode(self, mode):
            pass

        def numPlayersActive(self):
            return 2

        def getMinimalActionSet(self):
            return np.array([0, 1], dtype=np.int32)

        def getScreenDims(self):
            return (4, 4)

        def loadROM(self, rom_path):
            self._lives = [2, 2]
            self._game_over = False

        def reset_game(self):
            self._lives = [2, 2]
            self._game_over = False

        def act(self, actions):
            return [0.0, 0.0]

        def game_over(self):
            return self._game_over

        def allLives(self):
            return self._lives

        def getRAM(self):
            return np.zeros(128, dtype=np.uint8)

        def getScreenRGB(self):
            return np.zeros((4, 4, 3), dtype=np.uint8)

        def getScreenGrayscale(self):
            return np.zeros((4, 4, 1), dtype=np.uint8)

    fake_ale = types.ModuleType("multi_agent_ale_py")
    fake_ale.__file__ = str(tmp_path / "__init__.py")
    fake_ale.ALEInterface = FakeALEInterface

    module_name = "pettingzoo.atari.base_atari_env"
    if module_name in sys.modules:
        mod = sys.modules[module_name]
        monkeypatch.setattr(mod, "multi_agent_ale_py", fake_ale)
    else:
        monkeypatch.setitem(sys.modules, "multi_agent_ale_py", fake_ale)
        mod = importlib.import_module(module_name)
    return mod


def test_parallel_atari_env_truncation_and_independent_spaces(monkeypatch, tmp_path):
    from pettingzoo.test.api_test import api_test

    mod = _load_atari_base_with_stub(monkeypatch, tmp_path)
    env = mod.ParallelAtariEnv(game="pong", num_players=2, max_cycles=2, obs_type="ram")
    assert env.observation_space("first_0") is not env.observation_space("second_0")

    parallel_api_test(env, num_cycles=2)

    aec_env = mod.BaseAtariEnv(game="pong", num_players=2, max_cycles=2, obs_type="ram")
    api_test(aec_env, num_cycles=2)

    obs, _ = env.reset(seed=0)
    assert set(obs) == {"first_0", "second_0"}
    _, _, _, trunc1, _ = env.step({"first_0": 0, "second_0": 0})
    assert trunc1 == {"first_0": False, "second_0": False}
    assert env.agents == ["first_0", "second_0"]
    _, _, term2, trunc2, _ = env.step({"first_0": 0, "second_0": 0})
    assert term2 == {"first_0": False, "second_0": False}
    assert trunc2 == {"first_0": True, "second_0": True}
    assert env.agents == []
