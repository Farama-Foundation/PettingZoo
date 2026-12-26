"""Uses Stable-Baselines3 to train agents in the Pistonball environment with a shared policy.

For more information, see https://stable-baselines3.readthedocs.io/en/master/modules/ppo.html

Author: Elliot (https://github.com/elliottower)
"""

from __future__ import annotations

import glob
import os
import sys
import time
from contextlib import closing

from stable_baselines3 import PPO
from stable_baselines3.ppo import CnnPolicy

from pettingzoo import make, wrappers
from pettingzoo.utils.sb3 import SB3ParallelVecEnv


def make_env(env_id, **env_kwargs):
    # Pistonball v6 skips drawing the observation surface in headless None mode.
    if env_kwargs.get("render_mode") is None:
        env_kwargs["render_mode"] = "rgb_array"

    def make_game():
        env = make("parallel", env_id, **env_kwargs)

        env = wrappers.ColorReductionObservationParallelV1(env, mode="B")
        env = wrappers.ResizeObservationParallelV2(env, x_size=84, y_size=84)
        env = wrappers.FrameStackV3(env, 3, initial="zeros")
        return env

    return SB3ParallelVecEnv([make_game] * 4, num_workers=2)


def train(env_id, steps: int = 10_000, seed: int | None = 0, **env_kwargs):
    with closing(make_env(env_id, **env_kwargs)) as env:
        env_name = env.vector.metadata["name"]
        print(f"Starting training on {env_name}.")
        model = PPO(
            CnnPolicy,
            env,
            verbose=3,
            seed=seed,
            gamma=0.95,
            n_steps=256,
            ent_coef=0.0905168,
            learning_rate=0.00062211,
            vf_coef=0.042202,
            max_grad_norm=0.9,
            gae_lambda=0.99,
            n_epochs=5,
            clip_range=0.3,
            batch_size=256,
        )

        model.learn(total_timesteps=steps)

        model.save(f"{env_name}_{time.strftime('%Y%m%d-%H%M%S')}")

        print("Model has been saved.")

        print(f"Finished training on {env_name}.")


def eval(env_id, num_games: int = 100, render_mode: str | None = None, **env_kwargs):
    # Evaluate the shared policy on all pistons.
    env = make("aec", env_id, render_mode=render_mode or "rgb_array", **env_kwargs)

    env = wrappers.ColorReductionObservationV1(env, mode="B")
    env = wrappers.ResizeObservationV2(env, x_size=84, y_size=84)
    env = wrappers.FrameStackV3(env, 3, initial="zeros")

    print(
        f"\nStarting evaluation on {env.metadata['name']!s} (num_games={num_games}, render_mode={render_mode})"
    )

    try:
        latest_policy = max(
            glob.glob(f"{env.metadata['name']}*.zip"), key=os.path.getctime
        )
    except ValueError:
        print("Policy not found.")
        sys.exit(0)

    model = PPO.load(latest_policy)

    rewards = dict.fromkeys(env.possible_agents, 0)

    # Note: We train using the Parallel API but evaluate using the AEC API
    for i in range(num_games):
        env.reset(seed=i)

        for agent in env.agent_iter():
            obs, reward, termination, truncation, info = env.last()

            rewards[agent] += reward
            if termination or truncation:
                env.step(None)
                continue
            act = model.predict(obs, deterministic=True)[0]

            env.step(act)

    env.close()

    avg_reward = sum(rewards.values()) / (num_games * len(rewards))
    print(f"Avg reward: {avg_reward}")
    return avg_reward


if __name__ == "__main__":
    env_id = "butterfly/pistonball-v6"

    env_kwargs = {
        "n_pistons": 20,
        "time_penalty": -0.1,
        "continuous": True,
        "random_drop": True,
        "random_rotate": True,
        "ball_mass": 0.75,
        "ball_friction": 0.3,
        "ball_elasticity": 1.5,
        "max_cycles": 25,
    }

    # Train a model (takes ~3 minutes on a laptop CPU)
    # Note: stochastic environment makes training difficult, for better results try order of 2 million (~2 hours on GPU)
    train(env_id, steps=40_960 * 2, seed=0, **env_kwargs)

    # Evaluate 10 games (takes ~10 seconds on a laptop CPU)
    eval(env_id, num_games=10, render_mode=None, **env_kwargs)

    # Watch 2 games (takes ~10 seconds on a laptop CPU)
    eval(env_id, num_games=2, render_mode="human", **env_kwargs)
