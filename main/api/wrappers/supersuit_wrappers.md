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

| Former function                    | AEC class                     | Parallel class                        | Effect                                                                                          |
|------------------------------------|-------------------------------|---------------------------------------|-------------------------------------------------------------------------------------------------|
| `clip_reward_v0`                   | `ClipRewardV1`                | `ClipRewardParallelV1`                | Limit rewards with `min_reward` and `max_reward`.                                               |
| `clip_actions_v0`                  | `ClipOutOfBoundsWrapper`      | `ClipOutOfBoundsWrapper`              | Clip continuous actions to their Box bounds, warn when clipping and reject NaNs.                |
| `color_reduction_v0`               | `ColorReductionObservationV1` | `ColorReductionObservationParallelV1` | Convert RGB to grayscale or select a channel.                                                   |
| `dtype_v0`                         | `DtypeObservationV1`          | `DtypeObservationParallelV1`          | Cast observations before rescaling.                                                             |
| `flatten_v0`                       | `FlattenObservationV1`        | `FlattenObservationParallelV1`        | Flatten observations into vectors.                                                              |
| `frame_skip_v0`                    | `FrameSkipV1`                 | `FrameSkipParallelV1`                 | Repeat actions and accumulate rewards. The Parallel wrapper also accepts a `(low, high)` range. |
| `delay_observations_v0`            | `DelayObservationV1`          | `DelayObservationParallelV1`          | Delay each agent’s observations by a fixed number of steps.                                     |
| `sticky_actions_v0`                | `StickyActionV1`              | `StickyActionParallelV1`              | Repeat the previous action with a given probability.                                            |
| `frame_stack_v1`                   | `FrameStackV3`                | `FrameStackV3`                        | Stack recent frames oldest first. Use `initial="zeros"` for zero padding.                       |
| `max_observation_v0`               | `MaxObservationV1`            | `MaxObservationParallelV1`            | Take a rolling elementwise maximum to reduce flicker.                                           |
| `normalize_obs_v0`                 | `RescaleObservationV1`        | `RescaleObservationParallelV1`        | Map floating-point observations to `[min_obs, max_obs]`.                                        |
| `reshape_v0`                       | `ReshapeObservationV1`        | `ReshapeObservationParallelV1`        | Change the shape while preserving the number of elements.                                       |
| `resize_v1`                        | `ResizeObservationV2`         | `ResizeObservationParallelV2`         | Set image width (`x_size`) and height (`y_size`).                                               |
| `nan_noop_v0`                      | `NanNoopV1`                   | `NanNoopParallelV1`                   | Supply a no-op action to replace NaNs.                                                          |
| `nan_zeros_v0`                     | `NanZerosV1`                  | `NanZerosParallelV1`                  | Replace NaN actions with zeros.                                                                 |
| `nan_random_v0`                    | `NanRandomV1`                 | `NanRandomParallelV1`                 | Sample a replacement for a NaN action.                                                          |
| `scale_actions_v0`                 | `ScaleActionV1`               | `ScaleActionParallelV1`               | Scale continuous actions.                                                                       |
| `agent_indicator_v0`               | `AgentIndicatorV1`            | `AgentIndicatorParallelV1`            | Append an agent or agent-type indicator for shared policies.                                    |
| `black_death_v2`, `black_death_v3` | Convert to Parallel first     | `BlackDeathParallelV4`                | Keep slots for agents that leave early.                                                         |
| `pad_action_space_v0`              | `PadActionSpaceV1`            | `PadActionSpaceParallelV1`            | Give agents a common action space.                                                              |
| `pad_observations_v0`              | `PadObservationsV1`           | `PadObservationsParallelV1`           | Pad observations to a common shape.                                                             |

## Batching games for training

Vector runners manage game instances and resets. Apply preprocessing inside each factory so every game has its own frame history.

* Replace `pettingzoo_env_to_vec_env_v1(env)` with `SyncParallelVectorEnv([make_game])` from `pettingzoo.utils.vector`.
* Replace `concat_vec_envs_v1` with a list of factories, one per game. Each game contributes one slot per agent in `possible_agents` order. Use `single_observation_space` and `single_action_space` for the policy.
* Replace `stable_baselines3_vec_env_v0` or `base_class="stable_baselines3"` with `SB3ParallelVecEnv([make_game] * 8)` from `pettingzoo.utils.sb3`. This optional adapter requires Stable-Baselines3. It runs games synchronously and translates Gymnasium’s termination and truncation flags into SB3’s done flags and terminal observations.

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
