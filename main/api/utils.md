# Utils

PettingZoo has an assortment of helper utilities which provide additional functionality for interacting with environments.

Note: see also [PettingZoo Wrappers](wrappers/pz_wrappers.md), which provide additional functionality for customizing environments.

## Average Total Reward

### pettingzoo.utils.average_total_reward.average_total_reward(env: [AECEnv](aec.md#pettingzoo.utils.env.AECEnv)[Any, Any, Any], max_episodes: int = 100, max_steps: int = 10000000000) → float

Calculates the average total reward over the episodes for AEC environments.

Runs an env object with random actions until either max_episodes or
max_steps is reached.
Reward is summed across all agents, making it unsuited for use in zero-sum
games.

The average total reward for an environment, as presented in the documentation, is summed over all agents over all steps in the episode, averaged over episodes.

This value is important for establishing the simplest possible baseline: the random policy.

```python
from pettingzoo import make
from pettingzoo.utils import average_total_reward

env = make("aec", "butterfly/pistonball-v7")
average_total_reward(env, max_episodes=100, max_steps=10000000000)
```

Where `max_episodes` and `max_steps` both limit the total number of evaluations (when the first is hit evaluation stops)

## Observation Saving

### pettingzoo.utils.save_observation.save_observation(env: [AECEnv](aec.md#pettingzoo.utils.env.AECEnv)[AgentID, Any, Any], agent: AgentID | None = None, all_agents: bool = False, save_dir: str = '.') → None

If the agents in a game make observations that are images then the observations can be saved to an image file. This function takes in the environment, along with a specified agent. If no `agent` is specified, then the current selected agent for the environment is chosen. If `all_agents` is passed in as `True`, then the observations of all agents in the environment is saved. By default, the images are saved to the working directory at the time this function is called, in a folder matching the environment name. The saved image will match the name of the observing agent. If `save_dir` is passed in, a new folder is created where images will be saved to. This function can be called during training/evaluation if desired, which is why environments have to be reset before it can be used.

Image observations must have a Box space with bounds from 0 to 255. Grayscale observations can have shape `(height, width)` or `(height, width, 1)`, and both are saved as grayscale PNGs. RGB observations have shape `(height, width, 3)`.

```python
from pettingzoo import make
from pettingzoo.utils import save_observation

env = make("aec", "butterfly/pistonball-v7")
env.reset(seed=42)
save_observation(env, agent=None, all_agents=False)
```

## Capture Stdout

Base class which is used by [CaptureStdoutWrapper](https://pettingzoo.farama.org/api/wrappers/pz_wrappers/#pettingzoo.wrappers.CaptureStdoutWrapper). Captures system standard out as a string value in a variable.

<a id="module-pettingzoo.utils.capture_stdout"></a>

### *class* pettingzoo.utils.capture_stdout.capture_stdout

Class allowing to capture stdout.

### Example

```pycon
>>> from pettingzoo.utils.capture_stdout import capture_stdout
>>> with capture_stdout() as var:
...     print("test")
...     data = var.getvalue()
...
>>> data
'test\n'
```

## Agent Selector

The agent selector utility allows for easy cycling of agents in an AEC environment. At any time it can be reset or reinitialized with a new order, allowing for changes in turn order or handling a dynamic number of agents (see [Knights-Archers-Zombies](https://pettingzoo.farama.org/environments/butterfly/knights_archers_zombies/) for an example of spawning/killing agents)

Note: while many PettingZoo environments use AgentSelector to manage agent cycling internally, it is not intended to be used externally when interacting with an environment. Instead, use `for agent in env.agent_iter()` (see [AEC API Usage](https://pettingzoo.farama.org/api/aec/#usage)).

<a id="module-pettingzoo.utils.agent_selector"></a>

### *class* pettingzoo.utils.agent_selector.AgentSelector(agent_order: list[Any])

Outputs an agent in the given order whenever agent_select is called.

Can reinitialize to a new order.

### Example

```pycon
>>> from pettingzoo.utils import AgentSelector
>>> agent_selector = AgentSelector(agent_order=["player1", "player2"])
>>> agent_selector.reset()
'player1'
>>> agent_selector.next()
'player2'
>>> agent_selector.is_last()
True
>>> agent_selector.reinit(agent_order=["player2", "player1"])
>>> agent_selector.next()
'player2'
>>> agent_selector.is_last()
False
```

#### is_first() → bool

Check if the current agent is the first agent in the cycle.

#### is_last() → bool

Check if the current agent is the last agent in the cycle.

#### next() → Any

Get the next agent.

#### reinit(agent_order: list[Any]) → None

Reinitialize to a new order.

#### reset() → Any

Reset to the original order.

### *class* pettingzoo.utils.agent_selector.agent_selector(\*args, \*\*kwargs)

Deprecated version of AgentSelector. Use that instead.

## EnvLogger

EnvLogger provides functionality for common warnings and errors for environments, and allows for custom messages. It is used internally in [PettingZoo Wrappers](wrappers/pz_wrappers.md).

### *class* pettingzoo.utils.env_logger.EnvLogger

Used for logging warnings and errors for environments.

#### *static* error_agent_iter_before_reset() → None

Error: `reset() needs to be called before agent_iter().`.

#### *static* error_nan_action() → None

Error: `step() cannot take in a nan action.`.

#### *static* error_observe_before_reset() → None

Error: `reset() needs to be called before observe.`.

#### *static* error_possible_agents_attribute_missing(name: str) → None

Warns: `[ERROR]: This environment does not support {attribute}.`.

#### *static* error_render_before_reset() → None

Error: `reset() needs to be called before render.`.

#### *static* error_state_before_reset() → None

Error: `reset() needs to be called before state.`.

#### *static* error_step_before_reset() → None

Error: `reset() needs to be called before step.`.

#### *static* flush() → None

Flushes EnvLogger output.

#### *static* get_logger() → Logger

Returns the logger object.

#### mqueue *: list[Any]* *= []*

#### *static* suppress_output() → None

Suppresses EnvLogger output.

#### *static* unsuppress_output() → None

Resets EnvLogger output to be printed.

#### *static* warn_action_out_of_bound(action: Any, action_space: Space[Any], backup_policy: str) → None

Warns: `[WARNING]: Received an action {action} that was outside action space {action_space}.`.

#### *static* warn_on_illegal_move() → None

Warns: `[WARNING]: Illegal move made, game terminating with current player losing.`.

#### *static* warn_step_after_terminated_truncated() → None

Warns: `[WARNING]: step() called after all agents are terminated or truncated. Should reset() first.`.

## Vectorized Parallel Environments

`SyncParallelVectorEnv` and `AsyncParallelVectorEnv` (under `pettingzoo.utils.vector`) wrap `E` homogeneous [Parallel](parallel.md) environments with `N` agents each as a standard Gymnasium `VectorEnv` with `num_envs = E * N`.

* **Slot Ordering & Seeding**: Slots are ordered world-major, then `possible_agents`-minor (`world_idx * agents_per_world + agent_offset`). Passing an integer `seed` seeds world `i` with `seed + i`.
* **Variable-length observations**: For a Gymnasium `Sequence` space, `reset()` and `step()` return a tuple with one sequence per slot. For example, Knights, Archers, Zombies with `obs_method="vector-sequence"` keeps each agent’s current rows without padding.
* **Early Agent Exit**: Vectorized environments must keep the full `possible_agents` set active throughout an episode. Wrap environments where agents can terminate early with [`BlackDeathParallelV4`](wrappers/pz_wrappers.md#pettingzoo.wrappers.BlackDeathParallelV4).
* **Autoreset Modes**: Supports `AutoresetMode.SAME_STEP` (`"same_step"`, default — resets finished worlds immediately and exposes `final_obs`, `final_info`, and `final_state`/`_final_state` in `infos`) and `AutoresetMode.NEXT_STEP` (`"next_step"`).
* **CTDE & World Inspection**: Exposes `num_worlds`, `agents_per_world`, `state_space`, `states()` (batched `(E, ...)` global states when the underlying environment defines `state_space`), `call()`, and `get_attr()`.

Synchronous single-process usage (`SyncParallelVectorEnv`):

```python
from pettingzoo import make
from pettingzoo.utils.vector import SyncParallelVectorEnv

vec = SyncParallelVectorEnv(
    [lambda: make("parallel", "classic/rps-v2", max_cycles=4) for _ in range(3)]
)
obs, infos = vec.reset(seed=42)
actions = vec.action_space.sample()
obs, rewards, terminations, truncations, infos = vec.step(actions)
vec.close()
```

To run two games in separate processes, save this example as a Python script. The default `spawn` start method imports the script in each worker. The main guard prevents workers from creating more workers. Each game has a single global state for centralized training.

```python
from pettingzoo import make
from pettingzoo.utils.vector import AsyncParallelVectorEnv
from pettingzoo.wrappers import BlackDeathParallelV4


def make_env():
    return BlackDeathParallelV4(
        make("parallel", "butterfly/knights_archers_zombies-v12", max_cycles=4)
    )


if __name__ == "__main__":
    vec = AsyncParallelVectorEnv([make_env, make_env], num_workers=2)
    try:
        obs, infos = vec.reset(seed=42)
        actions = vec.action_space.sample()
        obs, rewards, terminations, truncations, infos = vec.step(actions)
        global_states = vec.states()
    finally:
        vec.close()
```

### *class* pettingzoo.utils.vector.SyncParallelVectorEnv(env_fns: Sequence[Callable[[], [ParallelEnv](parallel.md#pettingzoo.utils.env.ParallelEnv)[Any, Any, Any]]], autoreset_mode: str | AutoresetMode = AutoresetMode.SAME_STEP, copy: bool = True)

Synchronous single-process vector runner for PettingZoo Parallel environments.

Executes `E` homogeneous `ParallelEnv` instances sequentially in the main
process while exposing standard Gymnasium `VectorEnv` `(E * N, ...)` arrays
alongside CTDE `states()` and per-world `call()` inspection.

String info keys outside `possible_agents` (for example `common_log`)
are shared across that world’s slots. Agent-specific fields take precedence.
On same-step autoreset, the completed step’s fields are in `final_info`.
Use Gymnasium-compatible info names and shapes, avoiding its reserved keys
(`final_obs`, `final_info`, `final_state` and presence masks).

* **Parameters:**
  * **env_fns** – Sequence of zero-argument factories returning homogeneous
    `ParallelEnv` instances.
  * **autoreset_mode** – Auto-reset mode for finished worlds (`"same_step"` /
    `AutoresetMode.SAME_STEP` default, or `"next_step"` /
    `AutoresetMode.NEXT_STEP`).
  * **copy** – Whether to return copies of internal observation, reward, done,
    and state buffers from `reset()`, `step()`, and `states()`.

#### call(name: str, \*args: Any, world_indices: Sequence[int] | None = None, \*\*kwargs: Any) → list[Any]

Call a method or fetches an attribute value on selected Parallel worlds.

#### close(\*\*kwargs: Any) → None

Close all parallel environments and release resources.

It also closes all the existing image viewers, then calls `close_extras()` and set
`closed` as `True`.

#### WARNING
This function itself does not close the environments, it should be handled
in `close_extras()`. This is generic for both synchronous and asynchronous
vectorized environments.

#### NOTE
This will be automatically called when garbage collected or program exited.

* **Parameters:**
  **\*\*kwargs** – Keyword arguments passed to `close_extras()`

#### get_attr(name: str, world_indices: Sequence[int] | None = None) → list[Any]

Get an attribute or property from each selected Parallel world.

#### render() → tuple[Any, ...]

Returns the rendered frames from the parallel environments.

* **Returns:**
  **A tuple of rendered frames from the parallel environments**

#### reset(, seed: int | list[int] | None = None, options: dict[str, Any] | None = None) → tuple[Any, dict[str, Any]]

Reset all parallel environments and return a batch of initial observations and info.

* **Parameters:**
  * **seed** – The environment reset seed
  * **options** – If to return the options
* **Returns:**
  **A batch of observations and info from the vectorized environment.**

### Example

```pycon
>>> import gymnasium as gym
>>> envs = gym.make_vec("CartPole-v1", num_envs=3, vectorization_mode="sync")
>>> observations, infos = envs.reset(seed=42)
>>> observations
array([[ 0.0273956 , -0.00611216,  0.03585979,  0.0197368 ],
       [ 0.01522993, -0.04562247, -0.04799704,  0.03392126],
       [-0.03774345, -0.02418869, -0.00942293,  0.0469184 ]],
      dtype=float32)
>>> infos
{}
```

#### states() → Any

Return batched CTDE global states across all `num_worlds` worlds.

#### step(actions: Any) → tuple[Any, ndarray, ndarray, ndarray, dict[str, Any]]

Take an action for each parallel environment.

* **Parameters:**
  **actions** – Batch of actions with the `action_space` shape.
* **Returns:**
  **Batch of** (*observations, rewards, terminations, truncations, infos*)

#### NOTE
As the vector environments autoreset for a terminating and truncating sub-environments, this will occur on
the next step after terminated or truncated is True.

### Example

```pycon
>>> import gymnasium as gym
>>> import numpy as np
>>> envs = gym.make_vec("CartPole-v1", num_envs=3, vectorization_mode="sync")
>>> _ = envs.reset(seed=42)
>>> actions = np.array([1, 0, 1], dtype=np.int32)
>>> observations, rewards, terminations, truncations, infos = envs.step(actions)
>>> observations
array([[ 0.02727336,  0.18847767,  0.03625453, -0.26141977],
       [ 0.01431748, -0.24002443, -0.04731862,  0.3110827 ],
       [-0.03822722,  0.1710671 , -0.00848456, -0.2487226 ]],
      dtype=float32)
>>> rewards
array([1., 1., 1.])
>>> terminations
array([False, False, False])
>>> terminations
array([False, False, False])
>>> infos
{}
```

### *class* pettingzoo.utils.vector.AsyncParallelVectorEnv(env_fns: Sequence[Callable[[], [ParallelEnv](parallel.md#pettingzoo.utils.env.ParallelEnv)[Any, Any, Any]]], num_workers: int | None = None, autoreset_mode: str | AutoresetMode = AutoresetMode.SAME_STEP, copy: bool = True, context: str = 'spawn')

Multiprocess vector runner sharding Parallel environments across worker processes.

Shards `E` homogeneous `ParallelEnv` instances evenly across `num_workers`
`spawn`-safe worker processes (serialized with `cloudpickle`) while preserving
exact `SyncParallelVectorEnv` slot ordering, auto-reset behavior, `states()`,
and per-world `call()` semantics.

String info keys outside `possible_agents` (for example `common_log`)
are shared across that world’s slots. Agent-specific fields take precedence.
On same-step autoreset, the completed step’s fields are in `final_info`.
Use Gymnasium-compatible info names and shapes, avoiding its reserved keys
(`final_obs`, `final_info`, `final_state` and presence masks).

* **Parameters:**
  * **env_fns** – Sequence of zero-argument factories returning homogeneous
    `ParallelEnv` instances.
  * **num_workers** – Number of worker processes (defaults to
    `min(len(env_fns), os.cpu_count() or 1)`; clamped to `len(env_fns)`).
  * **autoreset_mode** – Auto-reset mode for finished worlds (`"same_step"` /
    `AutoresetMode.SAME_STEP` default, or `"next_step"` /
    `AutoresetMode.NEXT_STEP`).
  * **copy** – Whether to return copies of internal observation, reward, done,
    and state buffers from `reset()`, `step()`, and `states()`.
  * **context** – Multiprocessing start method (defaults to `"spawn"`).

#### call(name: str, \*args: Any, world_indices: Sequence[int] | None = None, \*\*kwargs: Any) → list[Any]

Call a method or fetches an attribute value on selected Parallel worlds.

#### close(\*\*kwargs: Any) → None

Close all parallel environments and release resources.

It also closes all the existing image viewers, then calls `close_extras()` and set
`closed` as `True`.

#### WARNING
This function itself does not close the environments, it should be handled
in `close_extras()`. This is generic for both synchronous and asynchronous
vectorized environments.

#### NOTE
This will be automatically called when garbage collected or program exited.

* **Parameters:**
  **\*\*kwargs** – Keyword arguments passed to `close_extras()`

#### get_attr(name: str, world_indices: Sequence[int] | None = None) → list[Any]

Get an attribute or property from each selected Parallel world.

#### render() → tuple[Any, ...]

Returns the rendered frames from the parallel environments.

* **Returns:**
  **A tuple of rendered frames from the parallel environments**

#### reset(, seed: int | list[int] | None = None, options: dict[str, Any] | None = None) → tuple[Any, dict[str, Any]]

Reset all parallel environments and return a batch of initial observations and info.

* **Parameters:**
  * **seed** – The environment reset seed
  * **options** – If to return the options
* **Returns:**
  **A batch of observations and info from the vectorized environment.**

### Example

```pycon
>>> import gymnasium as gym
>>> envs = gym.make_vec("CartPole-v1", num_envs=3, vectorization_mode="sync")
>>> observations, infos = envs.reset(seed=42)
>>> observations
array([[ 0.0273956 , -0.00611216,  0.03585979,  0.0197368 ],
       [ 0.01522993, -0.04562247, -0.04799704,  0.03392126],
       [-0.03774345, -0.02418869, -0.00942293,  0.0469184 ]],
      dtype=float32)
>>> infos
{}
```

#### states() → Any

Return batched CTDE global states across all `num_worlds` worlds.

#### step(actions: Any) → tuple[Any, ndarray, ndarray, ndarray, dict[str, Any]]

Take an action for each parallel environment.

* **Parameters:**
  **actions** – Batch of actions with the `action_space` shape.
* **Returns:**
  **Batch of** (*observations, rewards, terminations, truncations, infos*)

#### NOTE
As the vector environments autoreset for a terminating and truncating sub-environments, this will occur on
the next step after terminated or truncated is True.

### Example

```pycon
>>> import gymnasium as gym
>>> import numpy as np
>>> envs = gym.make_vec("CartPole-v1", num_envs=3, vectorization_mode="sync")
>>> _ = envs.reset(seed=42)
>>> actions = np.array([1, 0, 1], dtype=np.int32)
>>> observations, rewards, terminations, truncations, infos = envs.step(actions)
>>> observations
array([[ 0.02727336,  0.18847767,  0.03625453, -0.26141977],
       [ 0.01431748, -0.24002443, -0.04731862,  0.3110827 ],
       [-0.03822722,  0.1710671 , -0.00848456, -0.2487226 ]],
      dtype=float32)
>>> rewards
array([1., 1., 1.])
>>> terminations
array([False, False, False])
>>> terminations
array([False, False, False])
>>> infos
{}
```

#### step_async(actions: Any) → None

Dispatch batched actions to all worker processes without blocking.

#### step_wait() → tuple[Any, ndarray, ndarray, ndarray, dict[str, Any]]

Wait for an in-flight `step_async()` and collates all world results.
