"""Transform each agent's observations and corresponding spaces."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, Generic

import numpy as np
from gymnasium.spaces import Box, Space
from typing_extensions import override

from pettingzoo.utils.env import ActionType, AECEnv, AgentID, ObsType, ParallelEnv
from pettingzoo.utils.wrappers._agent_callback import AgentCallback
from pettingzoo.utils.wrappers.base import BaseWrapper
from pettingzoo.utils.wrappers.base_parallel import BaseParallelWrapper


class _TransformObservation(Generic[AgentID]):
    def __init__(
        self,
        change_observation_fn: Callable[..., Any],
        change_obs_space_fn: Callable[..., Space[Any]] | None = None,
    ):
        self.value = AgentCallback(change_observation_fn, 2)
        self.space_fn = (
            None
            if change_obs_space_fn is None
            else AgentCallback(change_obs_space_fn, 1)
        )
        self.spaces: dict[AgentID, tuple[Space[Any], Space[Any]]] = {}

    def space(self, agent: AgentID, source: Space[Any]) -> Space[Any]:
        # Keep seeded spaces stable until the environment replaces the source.
        cached = self.spaces.get(agent)
        if cached is not None and cached[0] is source:
            return cached[1]
        if self.space_fn is None:
            if not isinstance(source, Box):
                raise TypeError("Non-Box observations require change_obs_space_fn.")
            low = self.value(agent, source.low.copy(), source)
            high = self.value(agent, source.high.copy(), source)
            lower = np.minimum(low, high)
            result = Box(lower, np.maximum(low, high), dtype=lower.dtype)
        else:
            result = self.space_fn(agent, source)
        if not isinstance(result, Space):
            raise TypeError("change_obs_space_fn must return a Gymnasium space.")
        self.spaces[agent] = (source, result)
        return result


class TransformObservationV1(BaseWrapper[AgentID, Any, ActionType]):
    """Transform observations returned by observe and last.

    :param env: The AEC environment to wrap.
    :param change_observation_fn: Function of (observation, original_space[, agent]).
    :param change_obs_space_fn: Function of (original_space[, agent]) returning
        the new observation space. Omit only for Box transforms whose extrema
        occur at the two bounds, such as negation. Otherwise supply the space
        explicitly.
    """

    _transforms_observations = True

    def __init__(
        self,
        env: AECEnv[AgentID, ObsType, ActionType],
        change_observation_fn: Callable[..., Any],
        change_obs_space_fn: Callable[..., Space[Any]] | None = None,
    ):
        if not isinstance(env, AECEnv):
            raise TypeError(
                "Expected an AEC environment. See TransformObservationParallelV1."
            )
        super().__init__(env)
        self._transform = _TransformObservation[AgentID](
            change_observation_fn, change_obs_space_fn
        )
        for agent in getattr(env, "possible_agents", []):
            self.observation_space(agent)

    @override
    def observation_space(self, agent: AgentID) -> Space[Any]:
        return self._transform.space(agent, self.env.observation_space(agent))

    @override
    def observe(self, agent: AgentID) -> Any:
        observation = self.env.observe(agent)
        if observation is None:
            return None
        return self._transform.value(
            agent, observation, self.env.observation_space(agent)
        )


class TransformObservationParallelV1(BaseParallelWrapper[AgentID, Any, ActionType]):
    """Transform observations returned by reset and step.

    :param env: The Parallel environment to wrap.
    :param change_observation_fn: Function of (observation, original_space[, agent]).
    :param change_obs_space_fn: Function of (original_space[, agent]) returning
        the new observation space. Omit only for Box transforms whose extrema
        occur at the two bounds, such as negation. Otherwise supply the space
        explicitly.
    """

    _transforms_observations = True

    def __init__(
        self,
        env: ParallelEnv[AgentID, ObsType, ActionType],
        change_observation_fn: Callable[..., Any],
        change_obs_space_fn: Callable[..., Space[Any]] | None = None,
    ):
        if not isinstance(env, ParallelEnv):
            raise TypeError(
                "Expected a Parallel environment. See TransformObservationV1."
            )
        super().__init__(env)
        self._transform = _TransformObservation[AgentID](
            change_observation_fn, change_obs_space_fn
        )
        for agent in getattr(env, "possible_agents", []):
            self.observation_space(agent)

    @override
    def observation_space(self, agent: AgentID) -> Space[Any]:
        return self._transform.space(agent, self.env.observation_space(agent))

    def _observations(self, observations: dict[AgentID, Any]) -> dict[AgentID, Any]:
        return {
            agent: self._transform.value(agent, obs, self.env.observation_space(agent))
            if obs is not None
            else None
            for agent, obs in observations.items()
        }

    @override
    def reset(
        self, seed: int | None = None, options: dict[str, Any] | None = None
    ) -> tuple[dict[AgentID, Any], dict[AgentID, dict[str, Any]]]:
        observations, infos = self.env.reset(seed=seed, options=options)
        return self._observations(observations), infos

    @override
    def step(
        self, actions: dict[AgentID, ActionType]
    ) -> tuple[
        dict[AgentID, Any],
        dict[AgentID, float],
        dict[AgentID, bool],
        dict[AgentID, bool],
        dict[AgentID, dict[str, Any]],
    ]:
        observations, rewards, terminations, truncations, infos = self.env.step(actions)
        return (
            self._observations(observations),
            rewards,
            terminations,
            truncations,
            infos,
        )
