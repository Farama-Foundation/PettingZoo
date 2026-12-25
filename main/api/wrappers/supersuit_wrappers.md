# Preprocessing and migration guide

Import preprocessing wrappers from `pettingzoo.wrappers`. Start with the environment, then apply each transformation in the order you want it to run. For example, reducing each RGB frame to grayscale before stacking gives one channel per frame.

```python
from pettingzoo import make
from pettingzoo import wrappers

env = make("aec", "atari/space_invaders-v2")
env = wrappers.ColorReductionObservationV1(env, mode="full")
env = wrappers.FrameStackV3(env, 4, initial="zeros")
env.reset(seed=0)
observation, reward, terminated, truncated, info = env.last()
env.close()
```

## Migrating from SuperSuit

Choose the column matching the API of the environment you wrap. See the [wrapper reference](pz_wrappers.md) for details and the [Atari preprocessing example](../../environments/atari.md#preprocessing) for a longer pipeline.

| Former function                    | AEC class                     | Parallel class                        | Effect                                                                                                    |
|------------------------------------|-------------------------------|---------------------------------------|-----------------------------------------------------------------------------------------------------------|
| `clip_reward_v0`                   | `ClipRewardV1`                | `ClipRewardParallelV1`                | Limit rewards with `min_reward` and `max_reward`.                                                         |
| `reward_lambda_v0`                 | `TransformRewardV1`           | `TransformRewardParallelV1`           | Apply a function to each reward, for example `change_reward_fn=lambda reward: reward * 0.1`.              |
| `clip_actions_v0`                  | `ClipOutOfBoundsWrapper`      | `ClipOutOfBoundsWrapper`              | Clip continuous actions to their Box bounds, warn when clipping and reject NaNs.                          |
| `color_reduction_v0`               | `ColorReductionObservationV1` | `ColorReductionObservationParallelV1` | Convert RGB to grayscale or select a channel.                                                             |
| `dtype_v0`                         | `DtypeObservationV1`          | `DtypeObservationParallelV1`          | Cast observations before rescaling.                                                                       |
| `observation_lambda_v0`            | `TransformObservationV1`      | `TransformObservationParallelV1`      | Transform observations and their spaces per agent. For monotone Box transforms the space can be inferred. |
| `flatten_v0`                       | `FlattenObservationV1`        | `FlattenObservationParallelV1`        | Flatten observations into vectors.                                                                        |
| `frame_skip_v0`                    | `FrameSkipV1`                 | `FrameSkipParallelV1`                 | Repeat actions and accumulate rewards. The Parallel wrapper also accepts a `(low, high)` range.           |
| `delay_observations_v0`            | `DelayObservationV1`          | `DelayObservationParallelV1`          | Delay each agent’s observations by a fixed number of steps.                                               |
| `sticky_actions_v0`                | `StickyActionV1`              | `StickyActionParallelV1`              | Repeat the previous action with a given probability.                                                      |
| `frame_stack_v1`                   | `FrameStackV3`                | `FrameStackV3`                        | Stack recent frames oldest first. Use `initial="zeros"` for zero padding.                                 |
| `max_observation_v0`               | `MaxObservationV1`            | `MaxObservationParallelV1`            | Take a rolling elementwise maximum to reduce flicker.                                                     |
| `normalize_obs_v0`                 | `RescaleObservationV1`        | `RescaleObservationParallelV1`        | Map floating-point observations to `[min_obs, max_obs]`.                                                  |
| `reshape_v0`                       | `ReshapeObservationV1`        | `ReshapeObservationParallelV1`        | Change the shape while preserving the number of elements.                                                 |
| `resize_v1`                        | `ResizeObservationV2`         | `ResizeObservationParallelV2`         | Set image width (`x_size`) and height (`y_size`).                                                         |
| `nan_noop_v0`                      | `NanNoopV1`                   | `NanNoopParallelV1`                   | Supply a no-op action to replace NaNs.                                                                    |
| `nan_zeros_v0`                     | `NanZerosV1`                  | `NanZerosParallelV1`                  | Replace NaN actions with zeros.                                                                           |
| `nan_random_v0`                    | `NanRandomV1`                 | `NanRandomParallelV1`                 | Sample a replacement for a NaN action.                                                                    |
| `action_lambda_v1`                 | `TransformActionV2`           | `TransformActionParallelV2`           | Map each action to the original action space and declare the space the policy uses.                       |
| `scale_actions_v0`                 | `ScaleActionV1`               | `ScaleActionParallelV1`               | Scale continuous actions.                                                                                 |
| `agent_indicator_v0`               | `AgentIndicatorV1`            | `AgentIndicatorParallelV1`            | Append an agent or agent-type indicator for shared policies.                                              |
| `black_death_v2`, `black_death_v3` | Convert to Parallel first     | `BlackDeathParallelV4`                | Keep slots for agents that leave early.                                                                   |
| `pad_action_space_v0`              | `PadActionSpaceV1`            | `PadActionSpaceParallelV1`            | Give agents a common action space.                                                                        |
| `pad_observations_v0`              | `PadObservationsV1`           | `PadObservationsParallelV1`           | Pad observations to a common shape.                                                                       |

## Batching games for training

Wrappers transform one game at a time. Vector runners live in `pettingzoo.utils.vector` because they batch multiple games and manage their resets. The SB3 adapter lives separately in `pettingzoo.utils.sb3` so Gymnasium users can run these games without installing SB3. Apply preprocessing inside each factory so every game has its own frame history.

* Replace `pettingzoo_env_to_vec_env_v1(env)` with `SyncParallelVectorEnv([make_game])` from `pettingzoo.utils.vector`.
* Replace `concat_vec_envs_v1` with a list of factories, one per game. Each game contributes one slot per agent in `possible_agents` order. Use `single_observation_space` and `single_action_space` for the policy.
* Replace `stable_baselines3_vec_env_v0` or `base_class="stable_baselines3"` with `SB3ParallelVecEnv([make_game] * 8)` from `pettingzoo.utils.sb3`. This optional adapter requires Stable-Baselines3. It translates Gymnasium’s termination and truncation flags into SB3’s done flags and terminal observations.

```python
from pettingzoo import make
from pettingzoo.utils.vector import SyncParallelVectorEnv

def make_game():
    return make("parallel", "butterfly/pistonball-v6", n_pistons=5)

games = SyncParallelVectorEnv([make_game] * 2)
observations, infos = games.reset(seed=0)
assert games.num_envs == 10
observations, rewards, terminated, truncated, infos = games.step(games.action_space.sample())
games.close()
```

### Training examples

| Tutorial                    | Runner                                          | Games × agents   |   Policy slots |
|-----------------------------|-------------------------------------------------|------------------|----------------|
| CleanRL advanced (Pong)     | `SyncParallelVectorEnv`                         | 8 × 2 by default |             16 |
| SB3 Knights-Archers-Zombies | `SB3ParallelVecEnv` with `BlackDeathParallelV4` | 8 × 4            |             32 |
| SB3 Multiwalker             | `SB3ParallelVecEnv`                             | 8 × 3            |             24 |
| SB3 Pistonball              | `SB3ParallelVecEnv` with `num_workers=2`        | 4 × 20           |             80 |

CleanRL’s `--num-envs` counts agent slots. Use a positive multiple of two for Pong. SB3 exposes the observation and action spaces of a single agent and expects an action batch covering every slot.

By default, SB3 runs games in the training process. To replace Pistonball’s `concat_vec_envs_v1(..., 4, num_cpus=2, base_class="stable_baselines3")`, use `SB3ParallelVecEnv([make_game] * 4, num_workers=2)`. This uses `AsyncParallelVectorEnv` to run two games per worker. Put the training entry point under `if __name__ == "__main__":` so spawned processes can import the script safely. Close the adapter when training ends to release the workers.

All slots must have matching observation and action spaces. Agents in a game must finish together. For environments with early departures, apply `BlackDeathParallelV4` inside the factory, as in the [Knights-Archers-Zombies tutorial](../../tutorials/sb3/kaz.md). The adapter resets a whole game together and does not support per-agent reset options.

## Citation

If you use this in your research, please cite:

```default
@article{SuperSuit,
  Title = {SuperSuit: Simple Microwrappers for Reinforcement Learning Environments},
  Author = {Terry, J K and Black, Benjamin and Hari, Ananth},
  journal={arXiv preprint arXiv:2008.08932},
  year={2020}
}
```
