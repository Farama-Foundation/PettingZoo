import numpy as np
from gymnasium.spaces import Box, Discrete

from pettingzoo import ParallelEnv, make
from pettingzoo.test import api_test, parallel_api_test
from pettingzoo.utils.conversions import parallel_to_aec
from pettingzoo.utils.wrappers import BaseParallelWrapper


def test_parallel_to_aec_keeps_action_masks_with_shared_infos():
    class LoggedGame(BaseParallelWrapper):
        def reset(self, seed=None, options=None):
            obs, infos = super().reset(seed=seed, options=options)
            infos["substitute"] = {"bench": True}
            infos["common"] = {"round": 0}
            for move, agent in enumerate(self.agents):
                infos[agent]["action_mask"] = np.eye(3, dtype=np.int8)[move]
            return obs, infos

        def step(self, actions):
            obs, rewards, terms, truncs, infos = super().step(actions)
            obs["common"] = {"round": 1}
            infos["score"] = 0
            infos["player_1"]["score"] = 1
            self.raw_infos = infos
            return obs, rewards, terms, truncs, infos

    game = LoggedGame(make("parallel", "classic/rps-v2", max_cycles=1))
    game.possible_agents = [*game.possible_agents, "substitute"]
    env = parallel_to_aec(game)
    try:
        env.reset(seed=42)
        for move in (0, 1):
            info = env.last()[-1]
            assert info.keys() == {"common", "action_mask"}
            assert info["common"] == {"round": 0}
            space = env.action_space(env.agent_selection)
            action = space.sample(mask=info["action_mask"])
            assert action == move
            env.step(action)

        # Both players have left the parallel game but still have a final AEC turn.
        for expected_score in (0, 1):
            assert env.infos.keys() == set(env.agents)
            assert env.last()[-1]["score"] == expected_score
            env.step(None)
        assert not env.infos
        assert "score" not in game.raw_infos["player_0"]
    finally:
        env.close()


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
