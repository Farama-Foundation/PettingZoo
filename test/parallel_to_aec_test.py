import numpy as np
from gymnasium.spaces import Box, Discrete

from pettingzoo import ParallelEnv, make
from pettingzoo.test import api_test, parallel_api_test
from pettingzoo.utils.conversions import parallel_to_aec
from pettingzoo.utils.wrappers import BaseParallelWrapper


def test_parallel_to_aec_preserves_actions_when_reusing_a_buffer():
    # Without a Parallel wrapper, parallel_to_aec returns the original AEC game.
    game = make("parallel", "classic/rps-v2", max_cycles=1)
    env = parallel_to_aec(BaseParallelWrapper(game))
    try:
        env.reset(seed=42)
        action = np.array(0)  # rock
        env.step(action)
        action[...] = 1  # reuse the policy output buffer for paper
        env.step(action)

        outcomes = {}
        for agent in env.agent_iter():
            opponent_move, reward, _, truncated, _ = env.last()
            assert truncated
            outcomes[agent] = (opponent_move, reward)
            env.step(None)
        assert outcomes == {"player_0": (1, -1), "player_1": (0, 1)}
    finally:
        env.close()


class SpawningEnv(ParallelEnv[str, np.ndarray, int]):
    """A new agent joins in every step, and all agents are truncated in the last."""

    metadata = {"name": "spawning_v0", "render_modes": []}
    render_mode = None

    def __init__(self, max_cycles):
        self.max_cycles = max_cycles
        self.possible_agents = [f"agent_{i}" for i in range(max_cycles + 1)]
        self._observation_space = Box(0, 1, (2,), np.float32)
        self._action_space = Discrete(2)

    def observation_space(self, agent):
        return self._observation_space

    def action_space(self, agent):
        return self._action_space

    def observe_all(self):
        return {a: np.ones(2, dtype=np.float32) for a in self.agents}

    def reset(self, seed=None, options=None):
        self.steps = 0
        self.agents = self.possible_agents[:1]
        return self.observe_all(), {a: {} for a in self.agents}

    def step(self, actions):
        assert set(actions) == set(self.agents)
        self.steps += 1
        self.agents = self.possible_agents[: self.steps + 1]
        observations = self.observe_all()
        rewards = {a: float(a in actions) for a in self.agents}
        terminations = dict.fromkeys(self.agents, False)
        truncations = dict.fromkeys(self.agents, self.steps >= self.max_cycles)
        infos = {a: {} for a in self.agents}
        if self.steps >= self.max_cycles:
            self.agents = []
        return observations, rewards, terminations, truncations, infos


def test_agent_that_joins_in_the_last_step():
    """An agent can be done before its first action. It still gets its last turn."""
    parallel_api_test(SpawningEnv(max_cycles=3))

    env = parallel_to_aec(SpawningEnv(max_cycles=3))
    env.reset()
    turns = []
    for agent in env.agent_iter():
        _, reward, termination, truncation, _ = env.last()
        turns.append((agent, reward, truncation))
        env.step(None if termination or truncation else 0)

    assert env.agents == []
    assert sorted(turns[-4:]) == [
        ("agent_0", 1.0, True),
        ("agent_1", 1.0, True),
        ("agent_2", 1.0, True),
        ("agent_3", 0.0, True),
    ]
    api_test(parallel_to_aec(SpawningEnv(max_cycles=3)))
