"""Exercise the native SB3 adapter with small, deterministic games."""

import numpy as np
import pytest
from gymnasium.spaces import Box, Discrete

from pettingzoo import ParallelEnv
from pettingzoo.utils.sb3 import SB3ParallelVecEnv


class TwoPlayers(ParallelEnv):
    possible_agents = ["a", "b"]
    metadata = {
        "name": "two_players_v0",
        "render_modes": ["rgb_array"],
        "render_fps": 20,
    }
    render_mode = "rgb_array"

    def __init__(self):
        self.agents = []
        self.obs_space = Box(0, 255, (1,), np.uint8)
        self.act_space = Discrete(2)
        self.renders = 0

    def observation_space(self, agent):
        return self.obs_space

    def action_space(self, agent):
        return self.act_space

    def _data(self):
        return (
            {a: np.array([self.count], dtype=np.uint8) for a in self.agents},
            {
                a: {
                    "_custom": self.count,
                    "nested": {"final_state": self.count},
                    "seed": self.seed_value,
                }
                for a in self.agents
            },
        )

    def reset(self, seed=None, options=None):
        self.seed_value = -1 if seed is None else seed
        self.agents = self.possible_agents.copy()
        self.count = 0
        return self._data()

    def step(self, actions):
        self.count += 1
        obs, infos = self._data()
        self.agents = []
        return (
            obs,
            {"a": 1, "b": 2},
            {"a": True, "b": False},
            {"a": True, "b": True},
            infos,
        )

    def render(self):
        self.renders += 1
        return np.full((2, 3, 3), max(0, self.seed_value), dtype=np.uint8)

    def close(self):
        pass


@pytest.mark.parametrize("workers", [1, 2])
def test_adapter(workers):
    env = SB3ParallelVecEnv([TwoPlayers] * 3, num_workers=workers)
    try:
        seeds = env.seed(7)
        env.reset()
        assert [info["seed"] for info in env.reset_infos] == seeds == [7, 7, 8, 8, 9, 9]
        images = env.get_images()
        assert [img[0, 0, 0] for img in images] == [7, 8, 9]
        assert env.get_attr("renders") == [1] * 6
        assert env.render().shape == (4, 6, 3)
        actions = np.zeros(6, dtype=int)
        obs, _, dones, infos = env.step(actions)
        assert dones.all()
        assert not obs.any()
        for slot, info in enumerate(infos):
            assert info["terminal_observation"].tolist() == [1]
            assert info["TimeLimit.truncated"] is bool(slot % 2)
            assert info["_custom"] == info["nested"]["final_state"] == 1
            assert env.reset_infos[slot]["_custom"] == 0
            assert env.reset_infos[slot]["seed"] == -1
        env.step_async(actions)
        with pytest.raises(RuntimeError, match="pending"):
            env.step_async(actions)
        env.reset()
        with pytest.raises(RuntimeError, match="pending"):
            env.step_wait()
        assert env.step(actions)[2].all()
    finally:
        env.close()


if __name__ == "__main__":
    test_adapter(1)
    test_adapter(2)
