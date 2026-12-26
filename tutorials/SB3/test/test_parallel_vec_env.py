"""Smoke tests for shared-policy training with fixed agent slots."""

import numpy as np
import pytest

from pettingzoo import make
from pettingzoo.utils.sb3 import SB3ParallelVecEnv
from pettingzoo.utils.vector import AsyncParallelVectorEnv
from pettingzoo.utils.wrappers import BlackDeathParallelV4


@pytest.mark.parametrize("obs_method", ["vector", "image"])
def test_kaz_autoreset(obs_method):
    """A retained global image must not prevent drawing the next frame."""

    def make_game():
        return BlackDeathParallelV4(
            make(
                "parallel",
                "butterfly/knights_archers_zombies-v12",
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


def test_pistonball_workers():
    """Two workers run four games, with one SB3 slot per piston."""

    def make_game():
        return make(
            "parallel",
            "butterfly/pistonball-v6",
            n_pistons=5,
            continuous=True,
            max_cycles=2,
        )

    env = SB3ParallelVecEnv([make_game] * 4, num_workers=2)
    try:
        assert isinstance(env.vector, AsyncParallelVectorEnv)
        assert env.vector.num_workers == 2
        assert env.num_envs == 20
        env.seed(7)
        obs = env.reset()
        assert obs.shape == (20, *env.observation_space.shape)
        assert env.action_space.shape == (1,)

        # Slots in the same game share attributes, even across indexed calls.
        env.set_attr("label", "left", indices=[0])
        env.set_attr("label", "right", indices=[15])
        assert env.get_attr("label", indices=[19, 1, 15]) == ["right", "left", "right"]
        assert env.env_method("action_space", "piston_0", indices=[1, 19]) == [
            env.action_space,
            env.action_space,
        ]

        actions = np.zeros((20, 1), dtype=np.float32)
        env.step_async(actions)
        env.reset()  # Discard the pending step before starting a new episode.
        env.step_async(actions)
        _, _, dones, _ = env.step_wait()
        assert not dones.any()
        obs, rewards, dones, infos = env.step(actions)
        assert dones.all()
        assert rewards.shape == (20,)
        for observation, info in zip(obs, infos):
            assert env.observation_space.contains(observation)
            assert info["TimeLimit.truncated"]
            assert env.observation_space.contains(info["terminal_observation"])
        assert not env.step(actions)[2].any()
    finally:
        env.close()


if __name__ == "__main__":
    test_pistonball_workers()
    test_kaz_autoreset("vector")
    test_kaz_autoreset("image")
