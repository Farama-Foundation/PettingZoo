from __future__ import annotations

import operator
from typing import Any

from gymnasium.spaces import Discrete, Space
from typing_extensions import override

from pettingzoo.utils.env import ActionType, AECEnv, AgentID, ObsType
from pettingzoo.utils.env_logger import EnvLogger
from pettingzoo.utils.wrappers.base import BaseWrapper


def _mask_allows(space: Space[Any], mask: Any, action: Any) -> bool:
    if isinstance(space, Discrete):
        # Mask entries are zero-based even when action labels are not.
        index = operator.index(action) - int(space.start)
        return 0 <= index < int(space.n) and bool(mask[index])
    return bool(mask[action])


class TerminateIllegalWrapper(BaseWrapper[AgentID, ObsType, ActionType]):
    """This wrapper terminates the game with the current player losing in case of illegal values.

    Args:
        illegal_reward: number that is the value of the player making an illegal move.
    """

    def __init__(
        self, env: AECEnv[AgentID, ObsType, ActionType], illegal_reward: float
    ):
        super().__init__(env)
        self._illegal_value = illegal_reward
        self._prev_obs: Any = None
        self._prev_info: Any = None
        self._terminated = False  # terminated by an illegal move

    @override
    def reset(
        self, seed: int | None = None, options: dict[str, Any] | None = None
    ) -> None:
        self._terminated = False
        self._prev_obs = None
        self._prev_info = None
        super().reset(seed=seed, options=options)

    @override
    def observe(self, agent: AgentID) -> ObsType | None:
        obs = super().observe(agent)
        if agent == self.agent_selection:
            self._prev_obs = obs
            if self.agent_selection in self.infos:
                self._prev_info = self.infos[self.agent_selection]
            else:
                self._prev_info = {}
        return obs

    @override
    def step(self, action: ActionType) -> None:
        current_agent = self.agent_selection
        if self._prev_obs is None:
            self.observe(self.agent_selection)
        if isinstance(self._prev_obs, dict) and "action_mask" in self._prev_obs:
            _prev_action_mask = self._prev_obs["action_mask"]
        elif isinstance(self._prev_info, dict) and "action_mask" in self._prev_info:
            _prev_action_mask = self._prev_info["action_mask"]
        else:
            raise AssertionError(
                f"`action_mask` not found in observation ({self._prev_obs}) or info ({self._prev_info}). "
                "Action mask must either be in `observation['action_mask']` or `info['action_mask']` to use TerminateIllegalWrapper."
            )
        self._prev_obs = None
        self._prev_info = None
        if self._terminated and (
            self.terminations[self.agent_selection]
            or self.truncations[self.agent_selection]
        ):
            self.env.unwrapped._was_dead_step(action)
        elif (
            not self.terminations[self.agent_selection]
            and not self.truncations[self.agent_selection]
            and not _mask_allows(
                self.action_space(current_agent), _prev_action_mask, action
            )
        ):
            EnvLogger.warn_on_illegal_move()
            self.env.unwrapped._cumulative_rewards[self.agent_selection] = 0
            self.env.unwrapped.terminations = dict.fromkeys(self.agents, True)
            self.env.unwrapped.truncations = dict.fromkeys(self.agents, False)
            self.env.unwrapped.rewards = dict.fromkeys(self.truncations, 0)
            self.env.unwrapped.rewards[current_agent] = float(self._illegal_value)
            self.env.unwrapped._accumulate_rewards()
            self.env.unwrapped._deads_step_first()
            self._terminated = True
        else:
            super().step(action)

    @override
    def __str__(self) -> str:
        return str(self.env)
