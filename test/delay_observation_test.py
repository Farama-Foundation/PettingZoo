from __future__ import annotations

from typing import Any

import gymnasium
import numpy as np
import pytest
from typing_extensions import override

from pettingzoo.test import api_test, parallel_api_test
from pettingzoo.test.example_envs import (
    generated_agents_env_v0,
    generated_agents_parallel_v0,
)
from pettingzoo.utils.agent_selector import AgentSelector
from pettingzoo.utils.env import AECEnv, ParallelEnv
from pettingzoo.utils.wrappers import DelayObservationParallelV1, DelayObservationV1

AGENTS = ["agent_0", "agent_1"]


class DeterministicAECEnv(AECEnv[str, Any, int]):
    metadata = {"name": "deterministic_delay_aec_v0"}

    def __init__(self, masked: bool = False):
        super().__init__()
        self.possible_agents = AGENTS[:]
        self.masked = masked
        self._observation_spaces = {
            agent: self._make_observation_space() for agent in self.possible_agents
        }
        self._action_spaces = {
            agent: gymnasium.spaces.Discrete(3) for agent in self.possible_agents
        }

    def _make_observation_space(self):
        if self.masked:
            return gymnasium.spaces.Dict(
                {
                    "observation": gymnasium.spaces.Box(
                        low=0, high=100, shape=(1,), dtype=np.int64
                    ),
                    "action_mask": gymnasium.spaces.MultiBinary(3),
                }
            )
        return gymnasium.spaces.Box(low=0, high=100, shape=(1,), dtype=np.int64)

    @override
    def observation_space(self, agent: str):
        return self._observation_spaces[agent]

    @override
    def action_space(self, agent: str):
        return self._action_spaces[agent]

    @override
    def reset(
        self, seed: int | None = None, options: dict[str, Any] | None = None
    ) -> None:
        self.agents = self.possible_agents[:]
        self.rewards = dict.fromkeys(self.agents, 0.0)
        self._cumulative_rewards = dict.fromkeys(self.agents, 0.0)
        self.terminations = dict.fromkeys(self.agents, False)
        self.truncations = dict.fromkeys(self.agents, False)
        self.infos = {agent: {} for agent in self.agents}
        self._observation_updates = dict.fromkeys(self.agents, 0)
        self._agent_selector = AgentSelector(self.agents)
        self.agent_selection = self._agent_selector.reset()

    @override
    def observe(self, agent: str):
        value = 10 * (self.possible_agents.index(agent) + 1)
        value += self._observation_updates[agent]
        observation = np.array([value], dtype=np.int64)
        if self.masked:
            return {
                "observation": observation,
                "action_mask": np.array([1, 0, 1], dtype=np.int8),
            }
        return observation

    @override
    def step(self, action: int) -> None:
        self._cumulative_rewards[self.agent_selection] = 0
        self._clear_rewards()
        self.agent_selection = self._agent_selector.next()
        self._observation_updates[self.agent_selection] += 1
        self._accumulate_rewards()

    @override
    def state(self) -> np.ndarray:
        return np.array(
            [self._observation_updates[agent] for agent in self.possible_agents],
            dtype=np.int64,
        )

    @override
    def render(self) -> None:
        return None


class DeterministicParallelEnv(ParallelEnv[str, Any, int]):
    metadata = {"name": "deterministic_delay_parallel_v0"}

    def __init__(self, masked: bool = False):
        super().__init__()
        self.possible_agents = AGENTS[:]
        self.masked = masked
        self._observation_spaces = {
            agent: self._make_observation_space() for agent in self.possible_agents
        }
        self._action_spaces = {
            agent: gymnasium.spaces.Discrete(3) for agent in self.possible_agents
        }

    def _make_observation_space(self):
        if self.masked:
            return gymnasium.spaces.Dict(
                {
                    "observation": gymnasium.spaces.Box(
                        low=0, high=100, shape=(1,), dtype=np.int64
                    ),
                    "action_mask": gymnasium.spaces.MultiBinary(3),
                }
            )
        return gymnasium.spaces.Box(low=0, high=100, shape=(1,), dtype=np.int64)

    @override
    def observation_space(self, agent: str):
        return self._observation_spaces[agent]

    @override
    def action_space(self, agent: str):
        return self._action_spaces[agent]

    def _observe(self, agent: str):
        value = 10 * (self.possible_agents.index(agent) + 1) + self._step_count
        observation = np.array([value], dtype=np.int64)
        if self.masked:
            return {
                "observation": observation,
                "action_mask": np.array([1, 0, 1], dtype=np.int8),
            }
        return observation

    @override
    def reset(self, seed: int | None = None, options: dict[str, Any] | None = None):
        self.agents = self.possible_agents[:]
        self._step_count = 0
        observations = {agent: self._observe(agent) for agent in self.agents}
        infos = {agent: {"reset": True} for agent in self.agents}
        return observations, infos

    @override
    def step(self, actions: dict[str, int]):
        self._step_count += 1
        observations = {agent: self._observe(agent) for agent in self.agents}
        rewards = {agent: float(i) for i, agent in enumerate(self.agents)}
        terminations = dict.fromkeys(self.agents, False)
        truncations = dict.fromkeys(self.agents, False)
        infos = {agent: {"step": self._step_count} for agent in self.agents}
        return observations, rewards, terminations, truncations, infos

    @override
    def state(self) -> np.ndarray:
        return np.array([self._step_count], dtype=np.int64)

    @override
    def render(self) -> None:
        return None


@pytest.mark.parametrize("wrapper", [DelayObservationV1, DelayObservationParallelV1])
def test_delay_validation(wrapper) -> None:
    env = (
        DeterministicAECEnv()
        if wrapper is DelayObservationV1
        else DeterministicParallelEnv()
    )

    assert wrapper(env, delay=np.int64(3)).delay == 3
    with pytest.raises(TypeError, match="delay is expected to be an integer"):
        wrapper(env, delay=1.5)
    with pytest.raises(TypeError, match="delay is expected to be an integer"):
        wrapper(env, delay=True)
    with pytest.raises(ValueError, match="greater than or equal to zero"):
        wrapper(env, delay=-1)


@pytest.mark.parametrize(
    ("delay", "expected"),
    [
        (0, {"agent_0": [10, 11, 12, 13], "agent_1": [21, 22, 23, 24]}),
        (1, {"agent_0": [0, 10, 11, 12], "agent_1": [0, 21, 22, 23]}),
        (2, {"agent_0": [0, 0, 10, 11], "agent_1": [0, 0, 21, 22]}),
    ],
)
def test_aec_delay_timeline_and_observe_idempotency(delay, expected) -> None:
    env = DelayObservationV1(DeterministicAECEnv(), delay=delay)
    env.reset()
    observations = {agent: [] for agent in AGENTS}

    for _ in range(8):
        agent = env.agent_selection
        observation = env.observe(agent)
        assert observation is not None
        observations[agent].append(int(observation[0]))
        assert env.observation_space(agent).contains(observation)

        for _ in range(20):
            np.testing.assert_array_equal(env.observe(agent), observation)
        env.step(0)

    assert observations == expected


@pytest.mark.parametrize("delay", [0, 1, 2])
def test_parallel_delay_timeline(delay) -> None:
    env = DelayObservationParallelV1(DeterministicParallelEnv(), delay=delay)
    observations, reset_infos = env.reset()
    timeline = {agent: [int(observations[agent][0])] for agent in env.possible_agents}
    assert reset_infos == {agent: {"reset": True} for agent in AGENTS}

    for _ in range(3):
        observations, rewards, terminations, truncations, infos = env.step(
            dict.fromkeys(env.agents, 0)
        )
        for agent in env.possible_agents:
            timeline[agent].append(int(observations[agent][0]))
            assert env.observation_space(agent).contains(observations[agent])
        assert rewards == {"agent_0": 0.0, "agent_1": 1.0}
        assert not any(terminations.values())
        assert not any(truncations.values())
        assert infos == {agent: {"step": env.unwrapped._step_count} for agent in AGENTS}

    raw = {"agent_0": [10, 11, 12, 13], "agent_1": [20, 21, 22, 23]}
    expected = {
        agent: [0] * delay + values[: 4 - delay] for agent, values in raw.items()
    }
    assert timeline == expected


@pytest.mark.parametrize("wrapper", [DelayObservationV1, DelayObservationParallelV1])
@pytest.mark.parametrize("masked", [False, True], ids=["box", "dict"])
@pytest.mark.parametrize("delay", [0, 1, 3])
@pytest.mark.parametrize("reuse_buffer", [False, True], ids=["fresh", "reused"])
def test_delay_preserves_observation_snapshots(
    wrapper, masked, delay, reuse_buffer, monkeypatch
) -> None:
    is_aec = wrapper is DelayObservationV1
    base_env = (
        DeterministicAECEnv(masked=masked)
        if is_aec
        else DeterministicParallelEnv(masked=masked)
    )
    method = "observe" if is_aec else "_observe"
    observe = getattr(base_env, method)
    buffers = {}

    def observe_buffer(agent):
        observation = observe(agent)
        if masked:
            observation["action_mask"][1] = observation["observation"][0] % 2
        if not reuse_buffer or agent not in buffers:
            buffers[agent] = observation
        elif masked:
            for key in observation:
                np.copyto(buffers[agent][key], observation[key])
        else:
            np.copyto(buffers[agent], observation)
        return buffers[agent]

    monkeypatch.setattr(base_env, method, observe_buffer)
    env = wrapper(base_env, delay=delay)

    for _ in range(2):
        if is_aec:
            env.reset()
            observations = {env.agent_selection: env.observe(env.agent_selection)}
        else:
            observations, infos = env.reset()
            assert infos == {agent: {"reset": True} for agent in AGENTS}
        updates = dict.fromkeys(AGENTS, 0)
        previous = {}

        for _ in range(12 if is_aec else 6):
            for agent, observation in observations.items():
                initial = updates[agent] < delay
                start = 10 * (AGENTS.index(agent) + 1)
                if is_aec and agent == "agent_1":
                    start += 1
                value = 0 if initial else start + updates[agent] - delay
                expected = np.array([value], dtype=np.int64)
                if masked:
                    expected = {
                        "observation": expected,
                        "action_mask": np.array(
                            [1, 1 if initial else value % 2, 1], dtype=np.int8
                        ),
                    }
                np.testing.assert_equal(observation, expected)
                assert env.observation_space(agent) is base_env.observation_space(agent)
                assert env.observation_space(agent).contains(observation)
                if delay == 0:
                    assert observation is buffers[agent]
                else:
                    # The next turn must not overwrite a previously returned frame or mask.
                    if agent in previous:
                        old_observation, old_expected = previous[agent]
                        np.testing.assert_equal(old_observation, old_expected)
                    previous[agent] = (observation, expected)
                if is_aec:
                    np.testing.assert_equal(env.observe(agent), expected)
                    np.testing.assert_equal(env.last()[0], expected)
                updates[agent] += 1

            if is_aec:
                env.step(0)
                observations = {env.agent_selection: env.observe(env.agent_selection)}
            else:
                observations, rewards, terminations, truncations, infos = env.step(
                    dict.fromkeys(env.agents, 0)
                )
                assert rewards == {"agent_0": 0.0, "agent_1": 1.0}
                assert terminations == dict.fromkeys(AGENTS, False)
                assert truncations == dict.fromkeys(AGENTS, False)
                assert infos == {
                    agent: {"step": base_env._step_count} for agent in AGENTS
                }


def test_aec_reset_clears_delay_history() -> None:
    env = DelayObservationV1(DeterministicAECEnv(), delay=1)
    env.reset()
    env.step(0)
    env.step(0)
    np.testing.assert_array_equal(env.observe("agent_0"), [10])

    env.reset()
    np.testing.assert_array_equal(env.observe("agent_0"), [0])


def test_parallel_reset_clears_delay_history() -> None:
    env = DelayObservationParallelV1(DeterministicParallelEnv(), delay=1)
    env.reset()
    observations, *_ = env.step(dict.fromkeys(env.agents, 0))
    np.testing.assert_array_equal(observations["agent_0"], [10])

    observations, _ = env.reset()
    np.testing.assert_array_equal(observations["agent_0"], [0])


@pytest.mark.parametrize("masked", [False, True], ids=["box", "dict"])
def test_aec_zero_delay_before_first_turn(masked: bool) -> None:
    base_env = DeterministicAECEnv(masked=masked)
    env = DelayObservationV1(base_env, delay=0)

    for _ in range(2):
        env.reset()
        assert env.agent_selection == "agent_0"
        for _ in range(2):
            np.testing.assert_equal(env.observe("agent_1"), base_env.observe("agent_1"))


def test_aec_unselected_agent_observation_does_not_start_history() -> None:
    env = DelayObservationV1(DeterministicAECEnv(), delay=1)
    env.reset()

    for _ in range(20):
        np.testing.assert_array_equal(env.observe("agent_1"), [0])

    env.step(0)
    np.testing.assert_array_equal(env.observe("agent_1"), [0])
    env.step(0)
    env.step(0)
    np.testing.assert_array_equal(env.observe("agent_1"), [21])


def test_initial_observation_is_valid_when_box_excludes_zero() -> None:
    base_env = DeterministicAECEnv()
    base_env._observation_spaces = {
        agent: gymnasium.spaces.Box(low=5, high=100, shape=(1,), dtype=np.int64)
        for agent in base_env.possible_agents
    }
    env = DelayObservationV1(base_env, delay=1)
    env.reset()

    observation = env.observe("agent_0")
    np.testing.assert_array_equal(observation, [5])
    assert env.observation_space("agent_0").contains(observation)


def test_aec_step_handles_episode_end_without_selected_agent() -> None:
    base_env = DeterministicAECEnv()
    env = DelayObservationV1(base_env, delay=1)
    env.reset()

    def terminate(_: int) -> None:
        base_env.agents = []

    base_env.step = terminate
    env.step(0)
    assert env.agents == []


@pytest.mark.parametrize(
    "wrapper,env",
    [
        (DelayObservationV1, DeterministicAECEnv(masked=True)),
        (DelayObservationParallelV1, DeterministicParallelEnv(masked=True)),
    ],
)
def test_action_mask_placeholder_is_all_ones(wrapper, env) -> None:
    wrapped_env = wrapper(env, delay=1)
    if isinstance(wrapped_env, DelayObservationV1):
        wrapped_env.reset()
        observation = wrapped_env.observe(wrapped_env.agent_selection)
    else:
        observations, _ = wrapped_env.reset()
        observation = observations["agent_0"]

    assert observation is not None
    np.testing.assert_array_equal(observation["observation"], [0])
    np.testing.assert_array_equal(observation["action_mask"], [1, 1, 1])
    assert wrapped_env.observation_space("agent_0").contains(observation)


def test_aec_action_mask_is_delayed_with_observation() -> None:
    env = DelayObservationV1(DeterministicAECEnv(masked=True), delay=1)
    env.reset()
    env.step(0)
    env.step(0)
    observation = env.observe("agent_0")

    assert observation is not None
    np.testing.assert_array_equal(observation["observation"], [10])
    np.testing.assert_array_equal(observation["action_mask"], [1, 0, 1])


def test_parallel_action_mask_is_delayed_with_observation() -> None:
    env = DelayObservationParallelV1(DeterministicParallelEnv(masked=True), delay=1)
    env.reset()
    observations, *_ = env.step(dict.fromkeys(env.agents, 0))

    np.testing.assert_array_equal(observations["agent_0"]["observation"], [10])
    np.testing.assert_array_equal(observations["agent_0"]["action_mask"], [1, 0, 1])


def test_aec_api() -> None:
    api_test(DelayObservationV1(generated_agents_env_v0.raw_env(max_cycles=5), delay=2))


def test_parallel_api() -> None:
    parallel_api_test(
        DelayObservationParallelV1(
            generated_agents_parallel_v0.parallel_env(max_cycles=5), delay=2
        ),
        num_cycles=10,
    )


def test_aec_departed_agent_history_is_pruned_and_rejoin_starts_fresh() -> None:
    class RejoinAECEnv(DeterministicAECEnv):
        @override
        def reset(
            self, seed: int | None = None, options: dict[str, Any] | None = None
        ) -> None:
            super().reset(seed=seed, options=options)
            self._phase = 0
            self._obs = {"agent_0": np.array([10]), "agent_1": np.array([20])}

        @override
        def observe(self, agent: str):
            return self._obs.get(agent)

        @override
        def step(self, action: int | None) -> None:
            if (
                self.terminations[self.agent_selection]
                or self.truncations[self.agent_selection]
            ):
                self._obs.pop(self.agent_selection, None)
                self._was_dead_step(action)
                self.agent_selection = "agent_1"
                return
            self._phase += 1
            if self._phase == 1:
                self._obs["agent_0"] = np.array([99])
                self.terminations["agent_0"] = True
                self.agent_selection = "agent_0"
            elif self._phase == 2:
                self.agents.append("agent_0")
                self.terminations["agent_0"] = False
                self.truncations["agent_0"] = False
                self.rewards["agent_0"] = 0.0
                self._cumulative_rewards["agent_0"] = 0.0
                self.infos["agent_0"] = {}
                self._obs["agent_0"] = np.array([50])
                self.agent_selection = "agent_0"
            else:
                self._obs["agent_0"] = np.array([51])

    env = DelayObservationV1(RejoinAECEnv(), delay=1)
    env.reset()
    np.testing.assert_array_equal(env.observe("agent_0"), [0])

    # agent_0 terminates while remaining in agents so its final delayed obs is readable.
    env.step(0)
    np.testing.assert_array_equal(env.observe("agent_0"), [10])
    assert "agent_0" in env._observation_queues

    # Dead step removes agent_0 from agents and must release its cached history.
    env.step(None)
    assert "agent_0" not in env.agents
    assert "agent_0" not in env._observation_queues
    assert "agent_0" not in env._delayed_observations
    assert env.observe("agent_0") is None

    # Returning agent_0 starts from a fresh placeholder and then its new observation.
    env.step(0)
    np.testing.assert_array_equal(env.observe("agent_0"), [0])
    env.step(0)
    np.testing.assert_array_equal(env.observe("agent_0"), [50])


def test_parallel_departed_agent_history_is_pruned_and_rejoin_starts_fresh() -> None:
    class RejoinParallelEnv(DeterministicParallelEnv):
        @override
        def reset(self, seed: int | None = None, options: dict[str, Any] | None = None):
            super().reset(seed=seed, options=options)
            self._step_count = 0
            return (
                {"agent_0": np.array([10]), "agent_1": np.array([20])},
                {"agent_0": {}, "agent_1": {}},
            )

        @override
        def step(self, actions: dict[str, int]):
            self._step_count += 1
            if self._step_count == 1:
                self.agents = ["agent_1"]
                return (
                    {"agent_0": np.array([99]), "agent_1": np.array([21])},
                    {"agent_0": 0.0, "agent_1": 0.0},
                    {"agent_0": True, "agent_1": False},
                    {"agent_0": False, "agent_1": False},
                    {"agent_0": {}, "agent_1": {}},
                )
            if self._step_count == 2:
                self.agents = ["agent_0", "agent_1"]
                return (
                    {"agent_0": np.array([50]), "agent_1": np.array([22])},
                    {"agent_0": 0.0, "agent_1": 0.0},
                    {"agent_0": False, "agent_1": False},
                    {"agent_0": False, "agent_1": False},
                    {"agent_0": {}, "agent_1": {}},
                )
            self.agents = []
            return (
                {"agent_0": np.array([51]), "agent_1": np.array([23])},
                {"agent_0": 0.0, "agent_1": 0.0},
                {"agent_0": True, "agent_1": True},
                {"agent_0": False, "agent_1": False},
                {"agent_0": {}, "agent_1": {}},
            )

    env = DelayObservationParallelV1(RejoinParallelEnv(), delay=1)
    obs, _ = env.reset()
    np.testing.assert_array_equal(obs["agent_0"], [0])

    # Final delayed obs is returned on departure, then history is pruned immediately.
    obs, *_ = env.step({"agent_0": 0, "agent_1": 0})
    np.testing.assert_array_equal(obs["agent_0"], [10])
    assert "agent_0" not in env._observation_queues

    # Immediate rejoin starts fresh instead of emitting the departed frame [99].
    obs, *_ = env.step({"agent_1": 0})
    np.testing.assert_array_equal(obs["agent_0"], [0])

    # Final step returns delayed observations and clears all queues once agents is empty.
    obs, *_ = env.step({"agent_0": 0, "agent_1": 0})
    np.testing.assert_array_equal(obs["agent_0"], [50])
    assert env._observation_queues == {}
