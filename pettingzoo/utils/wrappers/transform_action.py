"""Transform each agent's actions and corresponding spaces."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, Generic

from gymnasium.spaces import Space
from typing_extensions import override

from pettingzoo.utils.env import ActionType, AECEnv, AgentID, ObsType, ParallelEnv
from pettingzoo.utils.wrappers._agent_callback import AgentCallback
from pettingzoo.utils.wrappers.base import BaseWrapper
from pettingzoo.utils.wrappers.base_parallel import BaseParallelWrapper


class _TransformAction(Generic[AgentID]):
    def __init__(
        self,
        change_action_fn: Callable[..., Any],
        change_space_fn: Callable[..., Space[Any]],
    ):
        self.value = AgentCallback(change_action_fn, 2)
        self.space_fn = AgentCallback(change_space_fn, 1)
        self.spaces: dict[AgentID, tuple[Space[Any], Space[Any]]] = {}

    def space(self, agent: AgentID, source: Space[Any]) -> Space[Any]:
        # Keep seeded spaces stable until the environment replaces the source.
        cached = self.spaces.get(agent)
        if cached is not None and cached[0] is source:
            return cached[1]
        result = self.space_fn(agent, source)
        if not isinstance(result, Space):
            raise TypeError("change_space_fn must return a Gymnasium space.")
        self.spaces[agent] = (source, result)
        return result


class TransformActionV2(BaseWrapper[AgentID, ObsType, Any]):
    """Map the selected agent’s action to its original space. Dead steps pass through.

    :param env: The AEC environment to wrap.
    :param change_action_fn: Function of (action, original_space[, agent]) returning
        an action for the wrapped environment.
    :param change_space_fn: Function of (original_space[, agent]) returning
        the action space exposed to the policy.
    """

    _transforms_actions = True

    def __init__(
        self,
        env: AECEnv[AgentID, ObsType, ActionType],
        change_action_fn: Callable[..., Any],
        change_space_fn: Callable[..., Space[Any]],
    ):
        if not isinstance(env, AECEnv):
            raise TypeError(
                "Expected an AEC environment. See TransformActionParallelV2."
            )
        super().__init__(env)
        self._transform = _TransformAction[AgentID](change_action_fn, change_space_fn)
        for agent in getattr(env, "possible_agents", []):
            self.action_space(agent)

    @override
    def action_space(self, agent: AgentID) -> Space[Any]:
        return self._transform.space(agent, self.env.action_space(agent))

    @override
    def step(self, action: Any) -> None:
        if action is not None:
            agent = self.env.agent_selection
            action = self._transform.value(agent, action, self.env.action_space(agent))
        self.env.step(action)


class TransformActionParallelV2(BaseParallelWrapper[AgentID, ObsType, Any]):
    """Map each submitted action to the corresponding agent’s original action space.

    :param env: The Parallel environment to wrap.
    :param change_action_fn: Function of (action, original_space[, agent]) returning
        an action for the wrapped environment.
    :param change_space_fn: Function of (original_space[, agent]) returning
        the action space exposed to the policy.
    """

    _transforms_actions = True

    def __init__(
        self,
        env: ParallelEnv[AgentID, ObsType, ActionType],
        change_action_fn: Callable[..., Any],
        change_space_fn: Callable[..., Space[Any]],
    ):
        if not isinstance(env, ParallelEnv):
            raise TypeError("Expected a Parallel environment. See TransformActionV2.")
        super().__init__(env)
        self._transform = _TransformAction[AgentID](change_action_fn, change_space_fn)
        for agent in getattr(env, "possible_agents", []):
            self.action_space(agent)

    @override
    def action_space(self, agent: AgentID) -> Space[Any]:
        return self._transform.space(agent, self.env.action_space(agent))

    @override
    def step(
        self, actions: dict[AgentID, Any]
    ) -> tuple[
        dict[AgentID, ObsType],
        dict[AgentID, float],
        dict[AgentID, bool],
        dict[AgentID, bool],
        dict[AgentID, dict[str, Any]],
    ]:
        transformed = {
            agent: self._transform.value(agent, action, self.env.action_space(agent))
            for agent, action in actions.items()
        }
        return self.env.step(transformed)
