from __future__ import annotations

import copy
from typing import Any

from typing_extensions import override

from pettingzoo.utils.env import ActionType, AECEnv, AgentID, ObsType
from pettingzoo.utils.wrappers.base import BaseWrapper


class MultiEpisodeEnv(BaseWrapper[AgentID, ObsType, ActionType]):
    """Creates a new environment using the base environment that runs for `num_episodes` before truncating.

    This is useful for creating evaluation environments.
    When there are no more valid agents in the underlying environment, the environment is automatically reset.
    After `num_episodes` have been run internally, the environment terminates normally.
    The result of this wrapper is that the environment is no longer Markovian around the environment reset.
    """

    def __init__(self, env: AECEnv[AgentID, ObsType, ActionType], num_episodes: int):
        """__init__.

        Args:
            env (AECEnv): env
            num_episodes (int): num_episodes

        Raises:
            ValueError: If ``num_episodes`` is less than one.
        """
        assert isinstance(env, AECEnv), (
            "MultiEpisodeEnv is only compatible with AEC environments"
        )
        super().__init__(env)

        # `_episodes_elapsed` starts at one, so any value below one compares
        # equal to a single episode and the wrapper silently runs one episode
        # instead of the number asked for.
        if num_episodes < 1:
            raise ValueError(f"`num_episodes` must be at least 1, got {num_episodes}.")

        self._num_episodes = num_episodes

    @override
    def reset(
        self, seed: int | None = None, options: dict[str, Any] | None = None
    ) -> None:
        """Reset the environment and the episode counter.

        Args:
            seed (int | None): seed
            options (dict | None): options
        """
        self._episodes_elapsed = 1
        self._seed = copy.deepcopy(seed)
        self._options = copy.deepcopy(options)
        super().reset(seed=seed, options=options)

    @override
    def step(self, action: ActionType) -> None:
        """Steps the underlying environment for `num_episodes`.

        This is useful for creating evaluation environments.
        When there are no more valid agents in the underlying environment, the environment is automatically reset.
        After `num_episodes` have been run internally, the environment terminates normally.
        The result of this wrapper is that the environment is no longer Markovian around the environment reset.

        Args:
            action (ActionType): action

        Returns:
            None:
        """
        super().step(action)
        if self.env.agents:
            return

        # if we've crossed num_episodes, truncate all agents
        # and let the environment terminate normally.
        # self.env.agents is already empty here (every agent just finished
        # its episode), so build the dict from possible_agents instead, or
        # every agent would be silently left truncations=False.
        if self._episodes_elapsed >= self._num_episodes:
            self.env.unwrapped.truncations = dict.fromkeys(
                self.env.unwrapped.possible_agents, True
            )
            return

        # if no more agents and haven't had enough episodes,
        # increment the number of episodes and the seed for reset
        self._episodes_elapsed += 1
        self._seed = self._seed + 1 if self._seed is not None else None
        super().reset(seed=self._seed, options=self._options)

    @override
    def __str__(self) -> str:
        """Return the wrapped environment's string representation."""
        return str(self.env)
