import copy
import warnings
from collections import defaultdict
from collections.abc import Callable
from typing import Any, cast

from typing_extensions import override

from pettingzoo.utils import AgentSelector
from pettingzoo.utils.env import ActionType, AECEnv, AgentID, ObsType, ParallelEnv
from pettingzoo.utils.wrappers import OrderEnforcingWrapper


def _slot_infos(
    infos: dict[AgentID, dict[str, Any]],
    agents: list[AgentID],
    known_agents: set[AgentID] | None = None,
) -> list[dict[str, Any]]:
    """Merge shared logs with each agent's own fields in the requested order."""
    agent_ids = set(agents) if known_agents is None else known_agents
    shared = {
        key: value
        for key, value in infos.items()
        if isinstance(key, str) and key not in agent_ids
    }
    if not shared:
        return [infos.get(agent, {}) for agent in agents]
    # A field supplied by an individual agent takes precedence.
    return [{**shared, **infos.get(agent, {})} for agent in agents]


def _missing_spaces_error(name: str) -> AttributeError:
    """Returns the error for an environment without the spaces dictionary ``name``."""
    return AttributeError(
        f"The base environment does not have an `{name}` dict attribute. Use the environments `{name.removesuffix('s')}` method instead"
    )


def parallel_wrapper_fn(env_fn: Callable[..., Any]) -> Callable[..., Any]:
    def par_fn(**kwargs):
        env = env_fn(**kwargs)
        env = aec_to_parallel_wrapper(env)
        return env

    return par_fn


def aec_wrapper_fn(par_env_fn: Callable[..., Any]) -> Callable[..., Any]:
    """Converts class(pettingzoo.utils.env.ParallelEnv) -> class(pettingzoo.utils.env.AECEnv).

    Args:
        par_env_fn: The class to be wrapped.

    Example:
        class my_par_class(pettingzoo.utils.env.ParallelEnv):
            ...

        my_aec_class = aec_wrapper_fn(my_par_class)

    Note: applies the `OrderEnforcingWrapper` wrapper
    """

    def aec_fn(**kwargs):
        par_env = par_env_fn(**kwargs)
        aec_env = parallel_to_aec(par_env)
        return aec_env

    return aec_fn


def aec_to_parallel(
    aec_env: AECEnv[AgentID, ObsType, ActionType],
) -> ParallelEnv[AgentID, ObsType, ActionType]:
    """Converts an AEC environment to a Parallel environment.

    In the case of an existing Parallel environment wrapped using a `parallel_to_aec_wrapper`, this function will return the original Parallel environment.
    Otherwise, it will apply the `aec_to_parallel_wrapper` to convert the environment.
    """
    if isinstance(aec_env, OrderEnforcingWrapper) and isinstance(
        aec_env.env, parallel_to_aec_wrapper
    ):
        return aec_env.env.env
    par_env = aec_to_parallel_wrapper(aec_env)
    return par_env


def parallel_to_aec(
    par_env: ParallelEnv[AgentID, ObsType, ActionType | None],
) -> AECEnv[AgentID, ObsType, ActionType | None]:
    """Converts a Parallel environment to an AEC environment.

    In the case of an existing AEC environment wrapped using a `aec_to_parallel_wrapper`, this function will return the original AEC environment.
    Otherwise, `parallel_to_aec_wrapper` collects actions until all agents have acted.
    It copies pending actions so a policy can reuse its output buffer between turns.
    Shared string keys in Parallel infos are included in each agent's info,
    with the agent's own fields taking precedence. Shared observation keys
    do not create additional turns.
    """
    if isinstance(par_env, aec_to_parallel_wrapper):
        return par_env.aec_env
    aec_env = parallel_to_aec_wrapper(par_env)
    ordered_env = OrderEnforcingWrapper(aec_env)
    return ordered_env


def turn_based_aec_to_parallel(
    aec_env: AECEnv[AgentID, ObsType, ActionType | None],
) -> ParallelEnv[AgentID, ObsType, ActionType | None]:
    """Converts a turn-based AEC environment to a Parallel environment.

    In the case of an existing Parallel environment converted with `parallel_to_aec`, this function will return the original Parallel environment.
    Otherwise, it will apply the `turn_based_aec_to_parallel_wrapper` to convert the environment.
    """
    # parallel_to_aec puts an OrderEnforcingWrapper around its wrapper
    inner_env = aec_env.env if isinstance(aec_env, OrderEnforcingWrapper) else aec_env
    if isinstance(inner_env, parallel_to_aec_wrapper):
        return cast("ParallelEnv[AgentID, ObsType, ActionType | None]", inner_env.env)
    par_env = turn_based_aec_to_parallel_wrapper(aec_env)
    return par_env


def to_parallel(
    aec_env: AECEnv[AgentID, ObsType, ActionType],
) -> ParallelEnv[AgentID, ObsType, ActionType]:
    warnings.warn(
        "The `to_parallel` function is deprecated. Use the `aec_to_parallel` function instead."
    )
    return aec_to_parallel(aec_env)


def from_parallel(
    par_env: ParallelEnv[AgentID, ObsType, ActionType | None],
) -> AECEnv[AgentID, ObsType, ActionType | None]:
    warnings.warn(
        "The `from_parallel` function is deprecated. Use the `parallel_to_aec` function instead."
    )
    return parallel_to_aec(par_env)


class aec_to_parallel_wrapper(ParallelEnv[AgentID, ObsType, ActionType]):
    """Converts an AEC environment into a Parallel environment."""

    def __init__(self, aec_env):
        assert aec_env.metadata.get("is_parallelizable", False), (
            "Converting from an AEC environment to a Parallel environment "
            "with the to_parallel wrapper is not generally safe "
            "(the AEC environment should only update once at the end "
            "of each cycle). If you have confirmed that your AEC environment "
            "can be converted in this way, then please set the `is_parallelizable` "
            "key in your metadata to True"
        )

        self.aec_env = aec_env

        try:
            self.possible_agents = aec_env.possible_agents
        except AttributeError:
            pass

        self.metadata = aec_env.metadata

        try:
            self.render_mode = self.aec_env.render_mode
        except AttributeError:
            warnings.warn(
                f"The base environment `{aec_env}` does not have a `render_mode` defined."
            )

        # Not every environment has the .state_space attribute implemented
        try:
            self.state_space = self.aec_env.state_space
        except AttributeError:
            pass

    def __getattr__(self, name: str) -> Any:
        """Returns an attribute with ``name``, unless ``name`` starts with an underscore."""
        if name.startswith("_"):
            raise AttributeError(f"accessing private attribute '{name}' is prohibited")
        if name in ("observation_spaces", "action_spaces"):
            # Python calls this after the property raised an AttributeError.
            raise _missing_spaces_error(name)
        return getattr(self.aec_env, name)

    @property
    @override
    def observation_spaces(self):
        warnings.warn(
            "The `observation_spaces` dictionary is deprecated. Use the `observation_space` function instead."
        )
        try:
            return {
                agent: self.observation_space(agent) for agent in self.possible_agents
            }
        except AttributeError as e:
            raise _missing_spaces_error("observation_spaces") from e

    @property
    @override
    def action_spaces(self):
        warnings.warn(
            "The `action_spaces` dictionary is deprecated. Use the `action_space` function instead."
        )
        try:
            return {agent: self.action_space(agent) for agent in self.possible_agents}
        except AttributeError as e:
            raise _missing_spaces_error("action_spaces") from e

    @override
    def observation_space(self, agent):
        return self.aec_env.observation_space(agent)

    @override
    def action_space(self, agent):
        return self.aec_env.action_space(agent)

    @property
    @override
    def unwrapped(self):
        return self.aec_env.unwrapped

    @override
    def reset(self, seed=None, options=None):
        self.aec_env.reset(seed=seed, options=options)
        self.agents = self.aec_env.agents[:]
        observations = {
            agent: self.aec_env.observe(agent)
            for agent in self.aec_env.agents
            if not (self.aec_env.terminations[agent] or self.aec_env.truncations[agent])
        }

        infos = dict(self.aec_env.infos)
        return observations, infos

    @override
    def step(self, actions):
        rewards = defaultdict(int)
        terminations = {}
        truncations = {}
        infos = {}
        observations = {}
        # Step only the agents seen by the caller. The AEC environment may
        # append new agents in place when the last agent finishes this cycle.
        for agent in self.agents:
            if agent != self.aec_env.agent_selection:
                if self.aec_env.terminations[agent] or self.aec_env.truncations[agent]:
                    raise AssertionError(
                        f"expected agent {agent} got termination or truncation agent {self.aec_env.agent_selection}. Parallel environment wrapper expects all agent death (setting an agent's self.terminations or self.truncations entry to True) to happen only at the end of a cycle."
                    )
                raise AssertionError(
                    f"expected agent {agent} got agent {self.aec_env.agent_selection}, Parallel environment wrapper expects agents to step in a cycle."
                )
            obs, rew, termination, truncation, info = self.aec_env.last()
            self.aec_env.step(actions[agent])
            for agent in self.aec_env.agents:
                rewards[agent] += self.aec_env.rewards[agent]

        terminations = dict(self.aec_env.terminations)
        truncations = dict(self.aec_env.truncations)
        infos = dict(self.aec_env.infos)
        observations = {
            agent: self.aec_env.observe(agent) for agent in self.aec_env.agents
        }
        while self.aec_env.agents and (
            self.aec_env.terminations[self.aec_env.agent_selection]
            or self.aec_env.truncations[self.aec_env.agent_selection]
        ):
            self.aec_env.step(None)

        self.agents = self.aec_env.agents[:]
        return observations, rewards, terminations, truncations, infos

    @override
    def render(self):
        return self.aec_env.render()

    @override
    def state(self):
        return self.aec_env.state()

    @override
    def close(self):
        return self.aec_env.close()


class parallel_to_aec_wrapper(AECEnv[AgentID, ObsType, ActionType | None]):
    """Converts a Parallel environment into an AEC environment."""

    def __init__(self, parallel_env: ParallelEnv[AgentID, ObsType, ActionType | None]):
        self.env = parallel_env

        self.metadata = {**parallel_env.metadata}
        self.metadata["is_parallelizable"] = True

        try:
            self.render_mode = self.env.render_mode  # type: ignore
        except AttributeError:
            warnings.warn(
                f"The base environment `{parallel_env}` does not have a `render_mode` defined."
            )

        try:
            self.possible_agents = parallel_env.possible_agents
        except AttributeError:
            pass

        # Not every environment has the .state_space attribute implemented
        try:
            self.state_space = self.env.state_space
        except AttributeError:
            pass

    def __getattr__(self, name: str) -> Any:
        """Returns an attribute with ``name``, unless ``name`` starts with an underscore."""
        if name.startswith("_"):
            raise AttributeError(f"accessing private attribute '{name}' is prohibited")
        if name in ("observation_spaces", "action_spaces"):
            # Python calls this after the property raised an AttributeError.
            raise _missing_spaces_error(name)
        return getattr(self.env, name)

    @property
    @override
    def unwrapped(self):
        return self.env.unwrapped

    @property
    @override
    def observation_spaces(self):
        warnings.warn(
            "The `observation_spaces` dictionary is deprecated. Use the `observation_space` function instead."
        )
        try:
            return {
                agent: self.observation_space(agent) for agent in self.possible_agents
            }
        except AttributeError as e:
            raise _missing_spaces_error("observation_spaces") from e

    @property
    @override
    def action_spaces(self):
        warnings.warn(
            "The `action_spaces` dictionary is deprecated. Use the `action_space` function instead."
        )
        try:
            return {agent: self.action_space(agent) for agent in self.possible_agents}
        except AttributeError as e:
            raise _missing_spaces_error("action_spaces") from e

    @override
    def observation_space(self, agent):
        return self.env.observation_space(agent)

    @override
    def action_space(self, agent):
        return self.env.action_space(agent)

    def _set_infos(self, infos):
        # Rewards still include players awaiting a final AEC turn. Keep
        # inactive player IDs distinct from shared logs in dynamic games.
        self._known_agents.update(self.rewards)
        if infos.keys() == self.rewards.keys():
            self.infos = infos.copy()
            return

        slots = _slot_infos(infos, list(self.rewards), self._known_agents)
        self.infos = dict(zip(self.rewards, slots))

    @override
    def reset(self, seed=None, options=None):
        self._observations, infos = self.env.reset(seed=seed, options=options)
        self.agents = self.env.agents[:]
        self._live_agents = self.agents[:]
        self._actions: dict[AgentID, ActionType | None] = dict.fromkeys(self.agents)
        self._agent_selector = AgentSelector(self._live_agents)
        self.agent_selection = self._agent_selector.reset()
        self.terminations = dict.fromkeys(self.agents, False)
        self.truncations = dict.fromkeys(self.agents, False)
        self.rewards = dict.fromkeys(self.agents, 0)

        self._known_agents: set[AgentID] = set(
            getattr(self, "possible_agents", self.agents)
        )
        infos = infos or {}
        if not set(self.agents).issubset(infos):
            warnings.warn(
                "The `infos` dictionary returned by `env.reset()` is missing agents. "
                "Using only shared fields for those agents."
            )
        self._set_infos(infos)

        self._cumulative_rewards = dict.fromkeys(self.agents, 0)
        self.new_agents = []
        self.new_values = {}

    @override
    def observe(self, agent):
        return self._observations[agent]

    @override
    def state(self):
        return self.env.state()

    def add_new_agent(self, new_agent):
        self._agent_selector._current_agent = len(self._agent_selector.agent_order)
        self._agent_selector.agent_order.append(new_agent)
        self.agent_selection = self._agent_selector.next()
        self.agents.append(new_agent)
        self.terminations[new_agent] = False
        self.truncations[new_agent] = False
        self.infos[new_agent] = {}
        self.rewards[new_agent] = 0
        self._cumulative_rewards[new_agent] = 0

    @override
    def step(self, action: ActionType | None):
        if (
            self.terminations[self.agent_selection]
            or self.truncations[self.agent_selection]
        ):
            # An agent that joined in the step that ended it has no action yet.
            self._actions.pop(self.agent_selection, None)
            assert action is None
            self._was_dead_step(action)
            return
        if self._agent_selector.is_last():
            self._actions[self.agent_selection] = action
            obss, rews, terminations, truncations, infos = self.env.step(self._actions)

            self._observations = copy.copy(obss)
            self.terminations = {
                agent: done for agent, done in terminations.items() if agent in rews
            }
            self.truncations = {
                agent: done for agent, done in truncations.items() if agent in rews
            }
            self.rewards = copy.copy(rews)
            self._set_infos(infos)
            self._cumulative_rewards = copy.copy(rews)

            env_agent_set = set(self.env.agents)

            # Only agents awaiting a final AEC turn should join the live agents.
            # Parallel observations can also include shared fields such as "common".
            self.agents = self.env.agents + [
                agent
                for agent in sorted(self._observations.keys(), key=lambda x: str(x))
                if agent not in env_agent_set and agent in self.terminations
            ]

            if len(self.env.agents):
                self._agent_selector = AgentSelector(self.env.agents)
                self.agent_selection = self._agent_selector.reset()

            self._deads_step_first()
        else:
            # The caller may reuse a buffer, even inside a Dict or Tuple action,
            # before the last agent triggers the parallel step.
            self._actions[self.agent_selection] = copy.deepcopy(action)
            if self._agent_selector.is_first():
                self._clear_rewards()

            self.agent_selection = self._agent_selector.next()

    @override
    def last(self, observe=True):
        agent = self.agent_selection
        observation = self.observe(agent) if observe else None
        return (
            observation,
            self._cumulative_rewards[agent],
            self.terminations[agent],
            self.truncations[agent],
            self.infos[agent],
        )

    @override
    def render(self):
        return self.env.render()

    @override
    def close(self):
        self.env.close()

    @override
    def __str__(self):
        return str(self.env)


class turn_based_aec_to_parallel_wrapper(
    ParallelEnv[AgentID, ObsType, ActionType | None]
):
    def __init__(self, aec_env: AECEnv[AgentID, ObsType, ActionType | None]):
        self.aec_env = aec_env

        try:
            self.possible_agents = aec_env.possible_agents
        except AttributeError:
            pass

        self.metadata = aec_env.metadata

        # Not every environment has the .state_space attribute implemented
        try:
            self.state_space = self.aec_env.state_space
        except AttributeError:
            pass

        try:
            self.render_mode = self.aec_env.render_mode  # type: ignore
        except AttributeError:
            warnings.warn(
                f"The base environment `{aec_env}` does not have a `render_mode` defined."
            )

    def __getattr__(self, name: str) -> Any:
        """Returns an attribute with ``name``, unless ``name`` starts with an underscore."""
        if name.startswith("_"):
            raise AttributeError(f"accessing private attribute '{name}' is prohibited")
        if name in ("observation_spaces", "action_spaces"):
            # Python calls this after the property raised an AttributeError.
            raise _missing_spaces_error(name)
        return getattr(self.aec_env, name)

    @property
    @override
    def unwrapped(self):
        return self.aec_env.unwrapped

    @property
    @override
    def observation_spaces(self):
        warnings.warn(
            "The `observation_spaces` dictionary is deprecated. Use the `observation_space` function instead."
        )
        try:
            return {
                agent: self.observation_space(agent) for agent in self.possible_agents
            }
        except AttributeError as e:
            raise _missing_spaces_error("observation_spaces") from e

    @property
    @override
    def action_spaces(self):
        warnings.warn(
            "The `action_spaces` dictionary is deprecated. Use the `action_space` function instead."
        )
        try:
            return {agent: self.action_space(agent) for agent in self.possible_agents}
        except AttributeError as e:
            raise _missing_spaces_error("action_spaces") from e

    @override
    def observation_space(self, agent):
        return self.aec_env.observation_space(agent)

    @override
    def action_space(self, agent):
        return self.aec_env.action_space(agent)

    @override
    def reset(self, seed=None, options=None):
        self.aec_env.reset(seed=seed, options=options)
        self.agents = self.aec_env.agents[:]
        observations = {
            agent: self.aec_env.observe(agent)
            for agent in self.aec_env.agents
            if not (self.aec_env.terminations[agent] or self.aec_env.truncations[agent])
        }

        # copy each info dict so adding "active_agent" does not leak into the AEC env
        infos = {agent: {**info} for agent, info in self.aec_env.infos.items()}
        for agent in self.aec_env.agents:
            infos[agent]["active_agent"] = self.aec_env.agent_selection
        return observations, infos

    @override
    def step(self, actions):
        if not self.agents:
            return {}, {}, {}, {}, {}
        self.aec_env.step(actions[self.aec_env.agent_selection])
        rewards = {**self.aec_env.rewards}
        terminations = {**self.aec_env.terminations}
        truncations = {**self.aec_env.truncations}
        infos = {agent: {**info} for agent, info in self.aec_env.infos.items()}
        observations = {
            agent: self.aec_env.observe(agent) for agent in self.aec_env.agents
        }

        while self.aec_env.agents:
            if (
                self.aec_env.terminations[self.aec_env.agent_selection]
                or self.aec_env.truncations[self.aec_env.agent_selection]
            ):
                self.aec_env.step(None)
            else:
                break
            # no need to update data after null step (nothing should change other than the active agent)

        for agent in self.aec_env.agents:
            infos[agent]["active_agent"] = self.aec_env.agent_selection
        self.agents = self.aec_env.agents[:]
        return observations, rewards, terminations, truncations, infos

    @override
    def render(self):
        return self.aec_env.render()

    @override
    def state(self):
        return self.aec_env.state()

    @override
    def close(self):
        return self.aec_env.close()
