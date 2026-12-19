"""Smoke tests for shared-policy training with fixed agent slots."""

import numpy as np
import pytest

from pettingzoo import make
from pettingzoo.utils.sb3 import SB3ParallelVecEnv
from pettingzoo.utils.wrappers import BlackDeathParallelV4


@pytest.mark.parametrize("obs_method", ["vector", "image"])
def test_kaz_autoreset(obs_method):
    """A retained global image must not prevent drawing the next frame."""

    def make_game():
        return BlackDeathParallelV4(
            make(
                "parallel",
                "butterfly/knights_archers_zombies-v11",
                obs_method=obs_method,
                max_cycles=2,
            )
        )

    env = SB3ParallelVecEnv([make_game, make_game])
    try:
        env.seed(7)
        initial = env.reset()
        assert env.num_envs == 8
        assert initial.shape == (8, *env.observation_space.shape)
        actions = np.zeros(env.num_envs, dtype=int)
        _, _, dones, _ = env.step(actions)
        assert not dones.any()
        obs, rewards, dones, infos = env.step(actions)
        assert obs.shape == initial.shape
        assert rewards.shape == (8,)
        assert dones.all()
        assert len(infos) == 8
        for info in infos:
            assert info["TimeLimit.truncated"]
            assert env.observation_space.contains(info["terminal_observation"])
        _, _, dones, _ = env.step(actions)
        assert not dones.any()
    finally:
        env.close()


if __name__ == "__main__":
    test_kaz_autoreset("vector")
    test_kaz_autoreset("image")
