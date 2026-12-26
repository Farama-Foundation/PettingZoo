"""Uses Stable-Baselines3 to train agents in the Knights-Archers-Zombies environment with a shared policy.

This environment requires using BlackDeathParallelV4 to handle agent death.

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
from stable_baselines3.ppo import CnnPolicy, MlpPolicy

from pettingzoo import make, wrappers
from pettingzoo.utils.sb3 import SB3ParallelVecEnv


def make_env(env_id, num_games=8, **env_kwargs):
    def make_game():
        env = make("parallel", env_id, **env_kwargs)

        visual_observation = not env.unwrapped.vector_state
        if visual_observation:
            # If the observation space is visual, reduce the color channels, resize from 512px to 84px, and apply frame stacking
            env = wrappers.ColorReductionObservationParallelV1(env, mode="B")
            env = wrappers.ResizeObservationParallelV2(env, x_size=84, y_size=84)
            env = wrappers.FrameStackV3(env, 3, initial="zeros")
        # Pad after preprocessing so a departed agent has a completely
        # blank stack, with no frames carried over from its last live turn.
        return wrappers.BlackDeathParallelV4(env)

    return SB3ParallelVecEnv([make_game] * num_games)


def train(env_id, steps: int = 10_000, seed: int | None = 0, **env_kwargs):
    with closing(make_env(env_id, **env_kwargs)) as env:
        env_name = env.vector.metadata["name"]
        print(f"Starting training on {env_name}.")
        visual_observation = len(env.observation_space.shape) == 3
        model = PPO(
            CnnPolicy if visual_observation else MlpPolicy,
            env,
            verbose=3,
            seed=seed,
            batch_size=256,
        )

        model.learn(total_timesteps=steps)

        model.save(f"{env_name}_{time.strftime('%Y%m%d-%H%M%S')}")

        print("Model has been saved.")

        print(f"Finished training on {env_name}.")


def eval(env_id, num_games: int = 100, render_mode: str | None = None, **env_kwargs):
    # Evaluate a trained agent vs a random agent
    env = make("aec", env_id, render_mode=render_mode, **env_kwargs)

    visual_observation = not env.unwrapped.vector_state
    if visual_observation:
        # If the observation space is visual, reduce the color channels, resize from 512px to 84px, and apply frame stacking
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

    # Note: we evaluate here using an AEC environments, to allow for easy A/B testing against random policies
    # For example, we can see here that using a random agent for archer_0 results in less points than the trained agent
    for i in range(num_games):
        env.reset(seed=i)
        env.action_space(env.possible_agents[0]).seed(i)

        for agent in env.agent_iter():
            obs, reward, termination, truncation, info = env.last()

            # A dead agent can have live teammates. Consume its last reward
            # and advance the AEC iterator until the entire game ends.
            rewards[agent] += reward
            if termination or truncation:
                env.step(None)
                continue
            if agent == env.possible_agents[0]:
                act = env.action_space(agent).sample()
            else:
                act = model.predict(obs, deterministic=True)[0]
            env.step(act)
    env.close()

    avg_reward = sum(rewards.values()) / (num_games * len(rewards))
    avg_reward_per_agent = {
        agent: rewards[agent] / num_games for agent in env.possible_agents
    }
    print(f"Avg reward: {avg_reward}")
    print("Avg reward per agent, per game: ", avg_reward_per_agent)
    print("Full rewards: ", rewards)
    return avg_reward


if __name__ == "__main__":
    env_id = "butterfly/knights_archers_zombies-v12"

    # Set obs_method to "image" in order to use visual observations (significantly longer training time)
    env_kwargs = {"max_cycles": 100, "max_zombies": 4, "obs_method": "vector"}

    # Train a model (takes ~5 minutes on a laptop CPU)
    train(env_id, steps=81_920, seed=0, **env_kwargs)

    # Evaluate 10 games (takes ~10 seconds on a laptop CPU)
    eval(env_id, num_games=10, render_mode=None, **env_kwargs)

    # Watch 2 games (takes ~10 seconds on a laptop CPU)
    eval(env_id, num_games=2, render_mode="human", **env_kwargs)
