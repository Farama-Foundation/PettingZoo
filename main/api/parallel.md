# Parallel API

In addition to the main API, we have a secondary parallel API for environments where all agents have simultaneous actions and observations. An environment with parallel API support can be created via `make("parallel", <game>, ...)`. This API is based around the paradigm of *Partially Observable Stochastic Games* (POSGs) and the details are similar to [RLlib’s MultiAgent environment specification](https://docs.ray.io/en/latest/rllib/multi-agent-envs.html), except we allow for different observation and action spaces between the agents.

For a comparison with the AEC API, see [About AEC](https://pettingzoo.farama.org/api/aec/#about-aec). For more information, see [*PettingZoo: A Standard API for Multi-Agent Reinforcement Learning*](https://arxiv.org/pdf/2009.14471.pdf).

[PettingZoo Wrappers](wrappers/pz_wrappers.md) can be used to convert between Parallel and AEC environments, with some restrictions (e.g., an AEC env must only update once at the end of each cycle). For running multiple Parallel worlds simultaneously as a Gymnasium `VectorEnv` (synchronously or across worker processes), see [Vectorized Parallel Environments](utils.md#vectorized-parallel-environments).

## Examples

[PettingZoo Butterfly](../environments/butterfly.md) provides standard examples of Parallel environments, such as [Pistonball](../environments/butterfly/pistonball.md).

We provide tutorials for creating two custom Parallel environments: [Rock-Paper-Scissors (Parallel)](https://pettingzoo.farama.org/content/environment_creation/#example-custom-parallel-environment), and a simple [gridworld environment](../tutorials/custom_environment/2-environment-logic.md)

## Usage

Parallel environments can be interacted with as follows:

```python
from pettingzoo import make

parallel_env = make("parallel", "butterfly/pistonball-v7", render_mode="human")
observations, infos = parallel_env.reset(seed=42)

while parallel_env.agents:
    actions = {}
    for agent in parallel_env.agents:
        agent_observation = observations[agent]
        action_mask = infos[agent].get("action_mask")
        if isinstance(agent_observation, dict) and "action_mask" in agent_observation:
            # When both locations provide a mask, the observation mask takes precedence.
            action_mask = agent_observation["action_mask"]

        action_space = parallel_env.action_space(agent)
        if action_mask is None:
            actions[agent] = action_space.sample()
        else:
            actions[agent] = action_space.sample(mask=action_mask)

    observations, rewards, terminations, truncations, infos = parallel_env.step(actions)
parallel_env.close()
```

Parallel environments can provide an action mask in `infos[agent]["action_mask"]` or, when the
observation is a dictionary, in `observations[agent]["action_mask"]`. If both are present, the
dictionary observation takes precedence. The [custom action-masking tutorial](../tutorials/custom_environment/3-action-masking.md)
shows a working environment that supplies masks in dictionary observations.

## ParallelEnv

### *class* pettingzoo.utils.env.ParallelEnv

Parallel environment class.

It steps every live agent at once. If you are unsure if you
have implemented a ParallelEnv correctly, try running the parallel_api_test in
the Developer documentation on the website.

#### agents

A list of the names of all current agents, typically integers. These may be changed as an environment progresses (i.e. agents can be added or removed).

* **Type:**
  list[AgentID]

#### num_agents

The length of the agents list.

* **Type:**
  int

#### possible_agents

A list of all possible_agents the environment could generate. Equivalent to the list of agents in the observation and action spaces. This cannot be changed through play or resetting.

* **Type:**
  list[AgentID]

#### max_num_agents

The length of the possible_agents list.

* **Type:**
  int

#### observation_spaces

Legacy dictionary of observation spaces keyed by agent. Use `observation_space(agent)` to read the current space, including any wrapper transformations.

* **Type:**
  Dict[AgentID, gym.spaces.Space]

#### action_spaces

Legacy dictionary of action spaces keyed by agent. Use `action_space(agent)` to read the current space, including any wrapper transformations.

* **Type:**
  Dict[AgentID, gym.spaces.Space]

#### state_space

The Gymnasium space describing the global state, if the environment implements `state()`. This can be a structured space such as `Dict` or `Tuple`.

#### step(actions: dict[AgentID, ActionType]) → tuple[dict[AgentID, ObsType], dict[AgentID, float], dict[AgentID, bool], dict[AgentID, bool], dict[AgentID, dict[str, Any]]]

Receives a dictionary of actions keyed by the agent name.

Returns the observation dictionary, reward dictionary, terminated dictionary, truncated dictionary
and info dictionary, where each dictionary is keyed by the agent.

#### reset(seed: int | None = None, options: dict[str, Any] | None = None) → tuple[dict[AgentID, ObsType], dict[AgentID, dict[str, Any]]]

Resets the environment.

And returns a dictionary of observations (keyed by the agent name)

#### render() → None | ndarray | str | list[Any]

Displays a rendered frame from the environment, if supported.

Alternate render modes in the default environments are ‘rgb_array’
which returns a numpy array and is supported by all environments outside
of classic, and ‘ansi’ which returns the strings printed
(specific to classic environments).

#### close()

Closes any resources that should be released.

Closes the rendering window, subprocesses, network connections,
or any other resources that should be released.

#### state() → Any

Returns a global view of the environment.

This optional method supports centralized training with decentralized
execution, as in QMIX. The returned value must belong to `state_space`
and may be structured, for example a dictionary or tuple.

#### observation_space(agent: AgentID) → Space[ObsType]

Takes in agent and returns the observation space for that agent.

MUST return the same value for the same agent name

Default implementation is to return the observation_spaces dict

#### action_space(agent: AgentID) → Space[ActionType]

Takes in agent and returns the action space for that agent.

MUST return the same value for the same agent name

Default implementation is to return the action_spaces dict
