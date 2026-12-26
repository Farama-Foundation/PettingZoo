"""Apply a scalar function to each agent's reward."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from typing_extensions import override

from pettingzoo.utils.env import ActionType, AECEnv, AgentID, ObsType, ParallelEnv
from pettingzoo.utils.wrappers.base import BaseWrapper
from pettingzoo.utils.wrappers.base_parallel import BaseParallelWrapper


class TransformRewardV1(BaseWrapper[AgentID, ObsType, ActionType]):
    """Transform each agent's reward before accumulating it for ``last()``.

    Like SuperSuit's ``reward_lambda_v0``, this applies the function to every
    reward after reset and each AEC step, including zero rewards. Use a
    function that maps zero to zero to keep reset and empty turns reward-free.

    :param env: The AEC environment to wrap.
    :param change_reward_fn: Function taking one reward and returning its replacement.
    """

    def __init__(
        self,
        env: AECEnv[AgentID, ObsType, ActionType],
        change_reward_fn: Callable[[float], float],
    ):
        if not isinstance(env, AECEnv):
            raise TypeError("For Parallel environments use TransformRewardParallelV1.")
        if not callable(change_reward_fn):
            raise TypeError("change_reward_fn must be callable.")
        super().__init__(env)
        self.change_reward_fn = change_reward_fn

    def _transform_rewards(self) -> dict[AgentID, float]:
        return {
            agent: self.change_reward_fn(reward)
            for agent, reward in self.env.rewards.items()
        }

    @override
    def reset(self, seed: int | None = None, options: dict[str, Any] | None = None):
        self.env.reset(seed=seed, options=options)
        self.rewards = self._transform_rewards()
        self._cumulative_rewards = self.rewards.copy()

    @override
    def step(self, action: ActionType) -> None:
        acting_agent = self.env.agent_selection
        self.env.step(action)
        self.rewards = self._transform_rewards()
        # Only the acting agent consumed its previous total. Agents can also
        # enter or leave on this step, so follow the new reward keys.
        self._cumulative_rewards = {
            agent: reward
            if agent == acting_agent
            else self._cumulative_rewards.get(agent, 0.0) + reward
            for agent, reward in self.rewards.items()
        }


class TransformRewardParallelV1(BaseParallelWrapper[AgentID, ObsType, ActionType]):
    """Transform each reward returned by a Parallel step, including final rewards.

    :param env: The Parallel environment to wrap.
    :param change_reward_fn: Function taking one reward and returning its replacement.
    """

    def __init__(
        self,
        env: ParallelEnv[AgentID, ObsType, ActionType],
        change_reward_fn: Callable[[float], float],
    ):
        if not isinstance(env, ParallelEnv):
            raise TypeError("For AEC environments use TransformRewardV1.")
        if not callable(change_reward_fn):
            raise TypeError("change_reward_fn must be callable.")
        super().__init__(env)
        self.change_reward_fn = change_reward_fn

    @override
    def step(
        self, actions: dict[AgentID, ActionType]
    ) -> tuple[
        dict[AgentID, ObsType],
        dict[AgentID, float],
        dict[AgentID, bool],
        dict[AgentID, bool],
        dict[AgentID, dict[str, Any]],
    ]:
        observations, rewards, terminations, truncations, infos = self.env.step(actions)
        transformed = {
            agent: self.change_reward_fn(reward) for agent, reward in rewards.items()
        }
        return observations, transformed, terminations, truncations, infos
