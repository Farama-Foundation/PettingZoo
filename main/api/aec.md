# AEC API

By default, PettingZoo models games as [*Agent Environment Cycle*](https://arxiv.org/abs/2009.13051) (AEC) environments. This allows PettingZoo to represent any type of game multi-agent RL can consider.

For more information, see [About AEC]() or [*PettingZoo: A Standard API for Multi-Agent Reinforcement Learning*](https://arxiv.org/pdf/2009.14471.pdf).

[PettingZoo Wrappers](wrappers/pz_wrappers.md) can be used to convert between Parallel and AEC environments, with some restrictions (e.g., an AEC env must only update once at the end of each cycle).

## Examples

[PettingZoo Classic](../environments/classic.md) provides standard examples of AEC environments for turn-based games, many of which implement [Illegal Action Masking]().

We provide a [tutorial](../content/environment_creation.md) for creating a simple Rock-Paper-Scissors AEC environment, showing how games with simultaneous actions can also be represented with AEC environments.

## Usage

AEC environments can be interacted with as follows:

```python
from pettingzoo import make

env = make("aec", "classic/rps-v2", render_mode="human")
env.reset(seed=42)

for agent in env.agent_iter():
    observation, reward, termination, truncation, info = env.last()

    if termination or truncation:
        action = None
    else:
        action = env.action_space(agent).sample() # this is where you would insert your policy

    env.step(action)
env.close()
```

### Action Masking

AEC environments often include action masks, in order to mark valid/invalid actions for the agent.

To sample actions using action masking:

```python
from pettingzoo import make

env = make("aec", "classic/chess-v7", render_mode="human")
env.reset(seed=42)

for agent in env.agent_iter():
    observation, reward, termination, truncation, info = env.last()

    if termination or truncation:
        action = None
    else:
        # invalid action masking is optional and environment-dependent
        if "action_mask" in info:
            mask = info["action_mask"]
        elif isinstance(observation, dict) and "action_mask" in observation:
            mask = observation["action_mask"]
        else:
            mask = None
        action = env.action_space(agent).sample(mask) # this is where you would insert your policy

    env.step(action)
env.close()
```

Note: action masking is optional, and can be implemented using either `observation` or `info`.

* [PettingZoo Classic](../environments/classic.md) environments store action masks in the `observation` dict:
  * `mask = observation["action_mask"]`
* [Shimmy](https://shimmy.farama.org/)’s [OpenSpiel environments](https://shimmy.farama.org/environments/open_spiel/) stores action masks in the `info` dict:
  * `mask = info["action_mask"]`

To implement action masking in a custom environment, see [Custom Environment: Action Masking](../tutorials/custom_environment/3-action-masking.md)

For more information on action masking, see [A Closer Look at Invalid Action Masking in Policy Gradient Algorithms](https://arxiv.org/abs/2006.14171) (Huang, 2022)

## About AEC

The [*Agent Environment Cycle*](https://arxiv.org/abs/2009.13051) (AEC) model was designed as a [Gym](https://github.com/openai/gym)-like API for MARL, supporting all possible use cases and types of environments. This includes environments with:

- Large number of agents (see [Magent2](https://magent2.farama.org/))
- Variable number of agents (see [Knights, Archers, Zombies](../environments/butterfly/knights_archers_zombies.md))
- Action and observation spaces of any type (e.g., [Box](https://gymnasium.farama.org/api/spaces/fundamental/#gymnasium.spaces.Box), [Discrete](https://gymnasium.farama.org/api/spaces/fundamental/#gymnasium.spaces.Discrete), [MultiDiscrete](https://gymnasium.farama.org/api/spaces/fundamental/#gymnasium.spaces.MultiDiscrete), [MultiBinary](https://gymnasium.farama.org/api/spaces/fundamental/#gymnasium.spaces.MultiBinary), [Text](https://gymnasium.farama.org/api/spaces/fundamental/#gymnasium.spaces.Text))
- Nested action and observation spaces (e.g., [Dict](https://gymnasium.farama.org/api/spaces/composite/#gymnasium.spaces.Dict), [Tuple](https://gymnasium.farama.org/api/spaces/composite/#gymnasium.spaces.Tuple), [Sequence](https://gymnasium.farama.org/api/spaces/composite/#gymnasium.spaces.Sequence), [Graph](https://gymnasium.farama.org/api/spaces/composite/#gymnasium.spaces.Graph))
- Support for action masking (see [Classic](../environments/classic.md) environments)
- Action and observation spaces which can change over time, and differ per agent (see [generated_agents](https://github.com/Farama-Foundation/PettingZoo/blob/master/pettingzoo/test/example_envs/generated_agents_env_v0.py) and [variable_env_test](https://github.com/Farama-Foundation/PettingZoo/blob/master/test/variable_env_test.py))
- Changing turn order and evolving environment dynamics (e.g., games with multiple stages, reversing turns)

In an AEC environment, agents act sequentially, receiving updated observations and rewards before taking an action. The environment updates after each agent’s step, making it a natural way of representing sequential games such as Chess. The AEC model is flexible enough to handle any type of game that multi-agent RL can consider.

![image](_static/img/aec_cycle_figure.png)

This is in contrast to the [*Partially Observable Stochastic Game*](https://en.wikipedia.org/wiki/Game_theory) (POSG) model, represented in our [Parallel API](parallel.md), where agents act simultaneously and can only receive observations and rewards at the end of a cycle.
This makes it difficult to represent sequential games, and results in race conditions–where agents choose to take actions which are mutually exclusive. This causes environment behavior to differ depending on internal resolution of agent order, resulting in hard-to-detect bugs if even a single race condition is not caught and handled by the environment (e.g., through tie-breaking).

The AEC model is similar to [*Extensive Form Games*](https://en.wikipedia.org/wiki/Extensive-form_game) (EFGs) model, used in DeepMind’s [OpenSpiel](https://github.com/deepmind/open_spiel).
EFGs represent sequential games as trees, explicitly representing every possible sequence of actions as a root to leaf path in the tree.
A limitation of EFGs is that the formal definition is specific to game-theory, and only allows rewards at the end of a game, whereas in RL, learning often requires frequent rewards.

EFGs can be extended to represent stochastic games by adding a player representing the environment (e.g., [chance nodes](https://openspiel.readthedocs.io/en/latest/concepts.html#the-tree-representation) in OpenSpiel), which takes actions according to a given probability distribution. However, this requires users to manually sample and apply chance node actions whenever interacting with the environment, leaving room for user error and potential random seeding issues.

AEC environments, in contrast, handle environment dynamics internally after each agent step, resulting in a simpler mental model of the environment, and allowing for arbitrary and evolving environment dynamics (as opposed to static chance distribution). The AEC model also more closely resembles how computer games are implemented in code, and can be thought of similar to the game loop in game programming.

For more information about the AEC model and PettingZoo’s design philosophy, see [*PettingZoo: A Standard API for Multi-Agent
Reinforcement Learning*](https://arxiv.org/pdf/2009.14471.pdf).

## AECEnv

### *class* pettingzoo.utils.env.AECEnv

The AECEnv steps agents one at a time.

If you are unsure if you have implemented a AECEnv correctly, try running
the api_test documented in the Developer documentation on the website.

## Attributes

#### AECEnv.agents *: list[AgentID]*

A list of the names of all current agents, typically integers. These may be changed as an environment progresses (i.e. agents can be added or removed).

Maintaining this list is the environment’s job, not the base class’s. Environments are expected to keep a terminated or truncated agent listed until it has taken its final vacuous `step(None)`, and to remove it during that step (`AECEnv._was_dead_step` does this). Every PettingZoo environment follows this convention and `api_test` checks it, so for those environments:

* the agent is *still* listed when `last()` first reports `termination` or `truncation` for it, so `not env.agents` is not yet true at that point;
* once every dead agent has been stepped off, the list is empty and `not env.agents` means the environment is done.

* **Type:**
  List[AgentID]

#### AECEnv.num_agents

The length of the agents list.

#### AECEnv.possible_agents *: list[AgentID]*

A list of all possible_agents the environment could generate. Equivalent to the list of agents in the observation and action spaces. This cannot be changed through play or resetting.

* **Type:**
  List[AgentID]

#### AECEnv.max_num_agents

The length of the possible_agents list.

#### AECEnv.agent_selection *: AgentID*

An attribute of the environment corresponding to the currently selected agent that an action can be taken for.

* **Type:**
  AgentID

#### AECEnv.terminations *: dict[AgentID, bool]*

#### AECEnv.truncations *: dict[AgentID, bool]*

#### AECEnv.rewards *: dict[AgentID, float]*

A dict of the rewards of every current agent at the time called, keyed by name. Rewards the instantaneous reward generated after the last step. Note that agents can be added or removed from this attribute. last() does not directly access this attribute, rather the returned reward is stored in an internal variable. The rewards structure looks like:

```default
{0:[first agent reward], 1:[second agent reward] ... n-1:[nth agent reward]}
```

* **Type:**
  Dict[AgentID, float]

#### AECEnv.infos *: dict[AgentID, dict[str, Any]]*

A dict of info for each current agent, keyed by name. Each agent’s info is also a dict. Note that agents can be added or removed from this attribute. last() accesses this attribute. The returned dict looks like:

```default
infos = {0:[first agent info], 1:[second agent info] ... n-1:[nth agent info]}
```

* **Type:**
  Dict[AgentID, Dict[str, Any]]

#### AECEnv.observation_spaces *: dict[AgentID, Space[ObsType]]*

Legacy dictionary of observation spaces keyed by agent. Use `observation_space(agent)` to read the current space, including any wrapper transformations.

* **Type:**
  Dict[AgentID, gymnasium.spaces.Space]

#### AECEnv.action_spaces *: dict[AgentID, Space[ActionType]]*

Legacy dictionary of action spaces keyed by agent. Use `action_space(agent)` to read the current space, including any wrapper transformations.

* **Type:**
  Dict[AgentID, gymnasium.spaces.Space]

#### AECEnv.state_space *: Space[Any]*

The Gymnasium space describing the global state, if the environment implements `state()`. This can be a structured space such as `Dict` or `Tuple`.

## Methods

#### AECEnv.step(action: ActionType) → None

Accepts and executes the action of the current agent_selection in the environment.

Automatically switches control to the next agent.

#### AECEnv.reset(seed: int | None = None, options: dict[str, Any] | None = None) → None

Resets the environment to a starting state.

#### AECEnv.observe(agent: AgentID) → ObsType | None

Returns the observation an agent currently can make.

last() calls this function.

#### AECEnv.state() → Any

Returns a global view of the environment.

This optional method supports centralized training with decentralized
execution, as in QMIX. The returned value must belong to `state_space`
and may be structured, for example a dictionary or tuple.

#### AECEnv.render() → None | ndarray | str | list[Any]

Renders the environment as specified by self.render_mode.

Render mode can be human to display a window.
Other render modes in the default environments are ‘rgb_array’
which returns a numpy array and is supported by all environments outside of classic,
and ‘ansi’ which returns the strings printed (specific to classic environments).

#### AECEnv.close()

Closes any resources that should be released.

Closes the rendering window, subprocesses, network connections,
or any other resources that should be released.

#### AECEnv.\_was_dead_step(action: ActionType) → None

Helper function that performs step() for dead agents.

Does the following:

1. Removes dead agent from .agents, .terminations, .truncations, .rewards, ._cumulative_rewards, and .infos
2. Loads next agent into .agent_selection: if another agent is dead, loads that one, otherwise load next live agent
3. Clear the rewards dict

Why the extra step is needed: an agent that dies must still be given one
more turn so that the user can call last() and see its final
observation, accumulated reward and termination/truncation flag. If the
agent were dropped from .agents as soon as it died, agent_iter would
never select it again and that final transition would be lost. The dead
step is where the agent is retired instead, which is why a dead agent is
still listed in .agents when last() first reports it done, and is
gone right after its step(None).

Environments are responsible for calling this; the base class cannot do
it for them. Environments that skip it break the usual not env.agents
done check and can leave agent_iter looping forever, so implementing
it is effectively required rather than optional.

### Examples

Highly recommended to use at the beginning of step as follows:

```default
def step(self, action):
    if (
        self.terminations[self.agent_selection]
        or self.truncations[self.agent_selection]
    ):
        self._was_dead_step(action)
        return
    # main contents of step
```
