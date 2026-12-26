# Preprocessing and migration guide

These examples target the development branch. PettingZoo 1.28.0 predates the public wrapper module, resize and transform wrappers, vector runners and SB3 adapter. To try the complete migration, use Python 3.11 or later and run the following from the root of a current PettingZoo checkout in a fresh virtual environment.

```sh
python -m pip install -e '.[butterfly]'
```

The examples here use the Butterfly extra. Install Stable-Baselines3 separately for the SB3 adapter. The native wrappers and runners have no SuperSuit dependency.

Import preprocessing wrappers from `pettingzoo.wrappers`. Start with the environment, then apply each transformation in the order you want it to run. For example, reducing each RGB frame to grayscale before stacking gives one channel per frame.

```python
from pettingzoo import make, wrappers

env = make("aec", "butterfly/pistonball-v7", render_mode="rgb_array")
env = wrappers.ColorReductionObservationV1(env, mode="full")
env = wrappers.FrameStackV3(env, 4, initial="zeros")
env.reset(seed=0)
observation, reward, terminated, truncated, info = env.last()
env.close()
```

## Migrating from SuperSuit

Choose the column matching the API of the environment you wrap. See the [wrapper reference](pz_wrappers.md) for details and the [Atari preprocessing example](../../environments/atari.md#preprocessing) for a longer pipeline.

| Former function         | AEC class                     | Parallel class                        | Effect                                                                                                                                                                         |
|-------------------------|-------------------------------|---------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `clip_reward_v0`        | `ClipRewardV1`                | `ClipRewardParallelV1`                | Rename `lower_bound` and `upper_bound` to `min_reward` and `max_reward`. AEC clips before accumulation.                                                                        |
| `reward_lambda_v0`      | `TransformRewardV1`           | `TransformRewardParallelV1`           | Apply a function to each reward, for example `change_reward_fn=lambda reward: reward * 0.1`.                                                                                   |
| `clip_actions_v0`       | `ClipOutOfBoundsWrapper`      | `ClipOutOfBoundsWrapper`              | Clip continuous actions to their Box bounds, warn when clipping and reject NaNs.                                                                                               |
| `color_reduction_v0`    | `ColorReductionObservationV1` | `ColorReductionObservationParallelV1` | Convert RGB to grayscale or select a channel.                                                                                                                                  |
| `dtype_v0`              | `DtypeObservationV1`          | `DtypeObservationParallelV1`          | Use a floating dtype before rescaling. Only cast to an integer when the bounds are finite and fit the target dtype.                                                            |
| `observation_lambda_v0` | `TransformObservationV1`      | `TransformObservationParallelV1`      | Transform observations and their spaces per agent. For monotone Box transforms the space can be inferred.                                                                      |
| `flatten_v0`            | `FlattenObservationV1`        | `FlattenObservationParallelV1`        | Flatten observations into vectors.                                                                                                                                             |
| `frame_skip_v0`         | `FrameSkipV1`                 | `FrameSkipParallelV1`                 | Repeat actions and accumulate rewards. The Parallel wrapper also accepts a `(low, high)` range.                                                                                |
| `delay_observations_v0` | `DelayObservationV1`          | `DelayObservationParallelV1`          | Delay each agent’s observations by a fixed number of steps.                                                                                                                    |
| `sticky_actions_v0`     | `StickyActionV1`              | `StickyActionParallelV1`              | Repeat the previous action with a given probability.                                                                                                                           |
| `frame_stack_v1`        | `FrameStackV3`                | `FrameStackV3`                        | Stack oldest first with `initial="zeros"`.                                                                                                                                     |
| `frame_stack_v2`        | `FrameStackV3`                | `FrameStackV3`                        | Repeat the first frame with `initial="first_obs"` (default).                                                                                                                   |
| `max_observation_v0`    | `MaxObservationV1`            | `MaxObservationParallelV1`            | Take a rolling elementwise maximum to reduce flicker.                                                                                                                          |
| `normalize_obs_v0`      | `RescaleObservationV1`        | `RescaleObservationParallelV1`        | Rename `env_min` and `env_max` to `min_obs` and `max_obs`. Use a float Box with finite, increasing bounds.                                                                     |
| `reshape_v0`            | `ReshapeObservationV1`        | `ReshapeObservationParallelV1`        | Change the shape while preserving the number of elements.                                                                                                                      |
| `resize_v1`             | `ResizeObservationV2`         | `ResizeObservationParallelV2`         | Set image width (`x_size`) and height (`y_size`).                                                                                                                              |
| `nan_noop_v0`           | `NanNoopV1`                   | `NanNoopParallelV1`                   | Supply a no-op action to replace NaNs.                                                                                                                                         |
| `nan_zeros_v0`          | `NanZerosV1`                  | `NanZerosParallelV1`                  | Replace NaNs with zeros in floating-point Box spaces containing zero. For a legal discrete fallback, use the no-op wrapper.                                                    |
| `nan_random_v0`         | `NanRandomV1`                 | `NanRandomParallelV1`                 | Sample a replacement for a NaN action. Masked Discrete spaces use the legal actions. The wrapper uses its own random stream, so seeded replacements can differ from SuperSuit. |
| `action_lambda_v1`      | `TransformActionV2`           | `TransformActionParallelV2`           | Map each action to the original action space and declare the space the policy uses.                                                                                            |
| `scale_actions_v0`      | `ScaleActionV1`               | `ScaleActionParallelV1`               | Multiply Box bounds by `scale`. The wrapper **divides** policy actions by the factor to map them back. SuperSuit multiplied them again.                                        |
| `agent_indicator_v0`    | `AgentIndicatorV1`            | `AgentIndicatorParallelV1`            | Append an agent or agent-type indicator for shared policies.                                                                                                                   |
| `black_death_v3`        | See conversion below          | `BlackDeathParallelV4`                | Keep Box slots for agents that leave early. Report each departure cause when the whole game ends.                                                                              |
| `pad_action_space_v0`   | `PadActionSpaceV1`            | `PadActionSpaceParallelV1`            | Give agents a common Box or Discrete action space. Action masks are unchanged.                                                                                                 |
| `pad_observations_v0`   | `PadObservationsV1`           | `PadObservationsParallelV1`           | Zero-pad Box observations or widen the shared Discrete range while retaining each value.                                                                                       |

### Porting a policy

- `FrameStackV3` and `ClipOutOfBoundsWrapper` select their implementation from the environment type. For image policies, check channel order, dtype and the first few frames. Resize interpolation and rounding can differ from the old backend.
- For `black_death_v3` (or the older `black_death_v2`), prefer a Parallel environment directly. Only convert an AEC game with [aec_to_parallel](pz_wrappers.md#aec-to-parallel) if it updates once per full cycle and supports conversion. Wrap the result in `BlackDeathParallelV4` after preprocessing so that departed slots contain zeros even when the policy stacks frames. Convert back with `parallel_to_aec` if the consumer needs AEC.
- Check episode endings before resuming training. SuperSuit 3.11.0 could miss an ending when only one flag was true. [SuperSuit #265](https://github.com/Farama-Foundation/SuperSuit/pull/265) fixed detection on main but still set both flags together. With `BlackDeathParallelV4`, bootstrap the value of the final observation on a time limit only if that slot was truncated and did not terminate.
- If a Dict observation contains `observation` and `action_mask`, use an observation transform with an explicit Dict space to pad each field separately. The padding wrappers do not handle the whole dictionary. For Discrete actions, align the mask with the shared range and mark added actions illegal. For example, actions 2 and 3 with mask `[1, 0]` become `[0, 0, 1, 0, 0]` in a shared range of 0 through 4. If the mask lives in `info`, update it there on reset and step.
- Observation and action callbacks receive the value and original space. Their space callbacks receive the original space. Both forms can accept a trailing agent ID. Supply an explicit observation space callback unless both extrema occur at the Box endpoints. The action space callback is required. Reward callbacks receive one reward, including zeros on AEC reset. Use a zero-preserving function for sparse rewards.
- Read the policy spaces with `observation_space(agent)` and `action_space(agent)`. Legacy dictionaries may describe the original game instead of the policy inputs. Compare these and a seeded rollout with your saved model before resuming training.

## Single-agent Gymnasium environments

For a `gymnasium.Env`, import from [gymnasium.wrappers](https://gymnasium.farama.org/api/wrappers/). These are migration choices for single-agent programs. The four multi-agent operations (indicators, black death and the two padding wrappers) apply only to PettingZoo.

| Former function                                | Gymnasium destination and differences                                                                                                                                                                        |
|------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `clip_reward_v0`, `reward_lambda_v0`           | `ClipReward`, `TransformReward`.                                                                                                                                                                             |
| `clip_actions_v0`, `action_lambda_v1`          | `ClipAction` advertises unbounded input. Use `TransformAction` with the policy space for a custom map.                                                                                                       |
| `scale_actions_v0`                             | `RescaleAction` for increasing affine maps. Use `TransformAction` for sign reversal.                                                                                                                         |
| `sticky_actions_v0`                            | `StickyAction`. Check the repeat probability and seed the environment.                                                                                                                                       |
| `nan_noop_v0`, `nan_zeros_v0`, `nan_random_v0` | Dedicated NaN helpers are discontinued for single-agent use. Use `TransformAction` for a fixed fallback or a custom `ActionWrapper` for mask-aware sampling.                                                 |
| `observation_lambda_v0`                        | `TransformObservation`. Pass the new space and close over the old space if the callback needs it.                                                                                                            |
| `color_reduction_v0`, `resize_v1`              | `GrayscaleObservation` for luminance, `TransformObservation` for one channel. `ResizeObservation` takes (height, width) and uses OpenCV.                                                                     |
| `dtype_v0`, `flatten_v0`, `reshape_v0`         | `DtypeObservation`, `FlattenObservation`, `ReshapeObservation`. Check Gymnasium’s encoding of discrete values.                                                                                               |
| `normalize_obs_v0`                             | `RescaleObservation` uses fixed bounds. `NormalizeObservation` uses running statistics.                                                                                                                      |
| `delay_observations_v0`                        | `DelayObservation`. Verify the initial placeholder for structured observations.                                                                                                                              |
| `frame_stack_v1`, `frame_stack_v2`             | `FrameStackObservation` with `padding_type="zero"` or `"reset"` respectively. Gymnasium adds a leading stack axis. Reorder or concatenate channels for older CNNs.                                           |
| `frame_skip_v0`                                | `RepeatAction` (Gymnasium 1.3+) for fixed repeats. Random repeat ranges require a custom wrapper.                                                                                                            |
| `max_observation_v0`                           | Standalone rolling maxima are discontinued for single-agent use. Keep a per-episode deque in a custom `ObservationWrapper`. `MaxAndSkipObservation` also repeats actions and only pools the last two frames. |

## Batching games for training

Wrappers transform one game at a time. Vector runners live in `pettingzoo.utils.vector` because they batch multiple games and manage their resets. The SB3 adapter lives separately in `pettingzoo.utils.sb3` so Gymnasium users can run these games without installing SB3. Apply preprocessing inside each factory so every game has its own frame history.

| Former function                | Destination                                                                                                                                                                                                                                  |
|--------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `pettingzoo_env_to_vec_env_v1` | Pass a factory to `SyncParallelVectorEnv([make_game])`. Use `single_observation_space` and `single_action_space` for the policy.                                                                                                             |
| `concat_vec_envs_v1`           | Pass one factory per game to `SyncParallelVectorEnv` or `AsyncParallelVectorEnv`. For `base_class="stable_baselines3"` use `SB3ParallelVecEnv`. Build each game independently instead of copying a running vector environment.               |
| `vectorize_aec_env_v0`         | The lockstep AEC vector interface is discontinued. For genuinely turn-based games, drive independent `agent_iter()` loops and batch policy calls for the selected agents. Only cycle-compatible games can use the Parallel conversion above. |
| `gym_vec_env_v0`               | Use [Gymnasium vector](https://gymnasium.farama.org/api/vector/) `SyncVectorEnv` or `AsyncVectorEnv` with single-agent factories.                                                                                                            |
| `stable_baselines3_vec_env_v0` | This constructor took a single-agent game. Use [SB3](https://stable-baselines3.readthedocs.io/en/master/guide/vec_envs.html) `DummyVecEnv` or `SubprocVecEnv` with Gymnasium factories.                                                      |
| `stable_baselines_vec_env_v0`  | The original Stable Baselines adapter and `base_class="stable_baselines"` are discontinued. Migrate the trainer to SB3 before choosing a runner.                                                                                             |

Slots are ordered by game, then by `possible_agents`. The native runners return a dictionary of batched infos with presence masks. With default same-step autoreset, use `final_obs` and `final_info` for the completed transition. SB3 returns one info dictionary per slot with `terminal_observation` on done and `TimeLimit.truncated` for a truncation without termination.

```python
from pettingzoo import make
from pettingzoo.utils.vector import SyncParallelVectorEnv

def make_game():
    return make("parallel", "butterfly/pistonball-v7", n_pistons=5, render_mode="rgb_array")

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
