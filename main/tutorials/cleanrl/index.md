# CleanRL Tutorial

This tutorial shows how to use [CleanRL](https://github.com/vwxyzjn/cleanrl) to implement a training algorithm from scratch and train it on the Pistonball environment.

* [Implementing PPO](implementing_PPO.md): *Train an agent using a simple PPO implementation*
* [Advanced PPO](advanced_PPO.md): *CleanRL’s official PPO example, with CLI, TensorBoard and WandB integration*

## CleanRL Overview

[CleanRL](https://github.com/vwxyzjn/cleanrl) is a lightweight, highly-modularized reinforcement learning library, providing high-quality single-file implementations with research-friendly features.

See the [documentation](https://docs.cleanrl.dev/) for more information.

## Examples using PettingZoo:

* [PPO PettingZoo Atari example](https://docs.cleanrl.dev/rl-algorithms/ppo/#ppo_pettingzoo_ma_ataripy)

## WandB Integration

A key feature is CleanRL’s tight integration with [Weights & Biases](https://wandb.ai/) (WandB): for experiment tracking, hyperparameter tuning, and benchmarking.
The [Open RL Benchmark](https://github.com/openrlbenchmark/openrlbenchmark) allows users to view public leaderboards for many tasks, including videos of agents’ performance across training timesteps.

![CleanRl integration with Weights & Biases](_static/img/tutorials/cleanrl-wandb.png)
