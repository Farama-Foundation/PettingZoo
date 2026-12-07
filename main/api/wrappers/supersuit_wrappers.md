# Supersuit Wrappers

The [SuperSuit](https://github.com/Farama-Foundation/SuperSuit) companion package (`pip install supersuit`) includes a collection of pre-processing functions which can applied to both [AEC](../aec.md) and [Parallel](../parallel.md) environments.

To convert [space invaders](../../environments/atari/space_invaders.md) to a greyscale observation space and stack the last 4 frames:

```python
from pettingzoo import make
from supersuit import color_reduction_v0, frame_stack_v1

env = make("aec", "atari/space_invaders-v2")

env = frame_stack_v1(color_reduction_v0(env, 'full'), 4)
```

## Included Functions

Supersuit includes the following wrappers:

### clip_reward_v0(env, lower_bound=-1, upper_bound=1)

Clips rewards to between lower_bound and upper_bound. This is a popular way of handling rewards with significant variance of magnitude, especially in Atari environments.

### clip_actions_v0(env)

Clips Box actions to be within the high and low bounds of the action space. This is a standard transformation applied to environments with continuous action spaces to keep the action passed to the environment within the specified bounds.

PettingZoo provides the native [`ClipOutOfBoundsWrapper`](pz_wrappers.md#pettingzoo.utils.wrappers.ClipOutOfBoundsWrapper) for both AEC and Parallel environments. Unlike `clip_actions_v0`, it warns when clipping and rejects NaN actions.

### color_reduction_v0(env, mode='full')

Simplifies color information in graphical ((x,y,3) shaped) environments. mode=’full’ fully greyscales of the observation. This can be computationally intensive. Arguments of ‘R’, ‘G’ or ‘B’ just take the corresponding R, G or B color channel from observation. This is much faster and is generally sufficient.

### dtype_v0(env, dtype)

Recasts your observation as a certain dtype. Many graphical games return uint8 observations, while neural networks generally want float16 or float32. dtype can be anything NumPy would except as a dtype argument (e.g. np.dtype classes or strings).

### flatten_v0(env)

flattens observations into a 1D array.

### frame_skip_v0(env, num_frames)

Skips num_frames number of frames by reapplying old actions over and over. Observations skipped over are ignored. Rewards skipped over are accumulated. Like Gymnasium Atari’s frameskip parameter, num_frames can also be a tuple (min_skip, max_skip), which indicates a range of possible skip lengths which are randomly chosen from (in single agent environments only).

PettingZoo provides the native [`FrameSkipV1`](pz_wrappers.md#pettingzoo.utils.wrappers.FrameSkipV1) and [`FrameSkipParallelV1`](pz_wrappers.md#pettingzoo.utils.wrappers.FrameSkipParallelV1) wrappers. The Parallel version also accepts a `(low, high)` range.

### delay_observations_v0(env, delay)

Delays observation by delay frames. Before delay frames have been executed, the observation is all zeros. Along with frame_skip, this is the preferred way to implement reaction time for high FPS games.

### sticky_actions_v0(env, repeat_action_probability)

Assigns a probability of an old action “sticking” to the environment and not updating as requested. This is to prevent agents from learning predefined action patterns in highly deterministic games like Atari. Note that the stickiness is cumulative, so an action has a repeat_action_probability^2 chance of an action sticking for two turns in a row, etc. This is the recommended way of adding randomness to Atari by  *“Machado et al. (2018), “Revisiting the Arcade Learning Environment: Evaluation Protocols and Open Problems for General Agents”*

### frame_stack_v1(env, num_frames=4)

Stacks the most recent frames. For vector games observed via plain vectors (1D arrays), the output is just concatenated to a longer 1D array. 2D or 3D arrays are stacked to be taller 3D arrays. At the start of the game, frames that don’t yet exist are filled with 0s. num_frames=1 is analogous to not using this function.

### max_observation_v0(env, memory)

The resulting observation becomes the max over memory number of prior frames. This is important for Atari environments, as many games have elements that are intermitently flashed on the instead of being constant, due to the peculiarities of the console and CRT TVs. The OpenAI baselines MaxAndSkip Atari wrapper is equivalent to doing memory=2 and then a  frame_skip of 4.

### normalize_obs_v0(env, env_min=0, env_max=1)

Linearly scales observations to the range env_min (default 0) to env_max (default 1), given the known minimum and maximum observation values defined in the observation space. Only works on Box observations with float32 or float64 dtypes and finite bounds. If you wish to normalize another type, you can first apply the dtype wrapper to convert your type to float32 or float64.

### reshape_v0(env, shape)

Reshapes observations into given shape.

### resize_v1(env, x_size, y_size, linear_interp=False)

Performs interpolation to up-size or down-size observation image using area interpolation by default. Linear interpolation is also available by setting linear_interp=True (it’s faster and better for up-sizing). This wrapper is only available for 2D or 3D observations, and only makes sense if the observation is an image.

### nan_noop_v0(env)

If an action is a NaN value for a step, the following wrapper will trigger a warning and perform a no operation action in its place. The noop action is accepted as an argument in the step(action, no_op_action) function.

### nan_zeros_v0(env)

If an action is a NaN value for a step, the following wrapper will trigger a warning and perform a zeros action in its place.

### nan_random_v0(env)

If an action is a NaN value for a step, the following wrapper will trigger a warning and perform a random action in its place. The random action will be retrieved from the action mask.

### scale_actions_v0(env, scale)

Scales the high and low bounds of the action space by the scale argument in \_\_init_\_(). Additionally, scales any actions by the same value when step() is called.

## Included Multi-Agent Only Functions

### agent_indicator_v0(env, type_only=False)

Adds an indicator of the agent ID to the observation, only supports discrete and 1D, 2D, and 3D box. For 1d spaces, the agent ID is converted to a 1-hot vector and appended to the observation (increasing the size of the observation space as necessary). 2d and 3d spaces are treated as images (with channels last) and the ID is converted to *n* additional channels with the channel that represents the ID as all 1s and the other channel as all 0s (a sort of one hot encoding). This allows MADRL methods like parameter sharing to learn policies for heterogeneous agents since the policy can tell what agent it’s acting on. Set the type_only parameter to parse the name of the agent as <type>_<n> and have the appended 1-hot vector only identify the type, rather than the specific agent name. This is useful for games where there are many agents in an environment but few types of agents. Agent indication for MADRL was first introduced in *Cooperative Multi-Agent Control Using Deep Reinforcement Learning.*

### black_death_v2(env)

Instead of removing dead actions, observations and rewards are 0 and actions are ignored. This can simplify handling agent death mechanics. The name “black death” does not come from the plague, but from the fact that you see a black image (an image filled with zeros) when you die.

### pad_action_space_v0(env)

Pads the action spaces of all agents to be be the same as the biggest, per the algorithm posed in *Parameter Sharing is Surprisingly Useful for Deep Reinforcement Learning*.  This enables MARL methods that require homogeneous action spaces for all agents to work with environments with heterogeneous action spaces. Discrete actions inside the padded region will be set to zero, and Box actions will be cropped down to the original space.

### pad_observations_v0(env)

Pads observations to be of the shape of the largest observation of any agent with 0s, per the algorithm posed in *Parameter Sharing is Surprisingly Useful for Deep Reinforcement Learning*. This enables MARL methods that require homogeneous observations from all agents to work in environments with heterogeneous observations. This currently supports Discrete and Box observation spaces.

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
