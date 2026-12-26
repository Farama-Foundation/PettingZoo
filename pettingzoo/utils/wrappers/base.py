from __future__ import annotations

from typing import Any

import gymnasium.spaces
import numpy as np
from typing_extensions import override

from pettingzoo.utils.env import ActionType, AECEnv, AgentID, ObsType


class BaseWrapper(AECEnv[AgentID, ObsType, ActionType]):
    """Creates a wrapper around `env` parameter.

    All AECEnv wrappers should inherit from this base class
    """

    # Only opt in wrappers that change a space. Custom accessors may rely
    # on reading the inner dictionary directly, which would otherwise recurse.
    _transforms_observations = False
    _transforms_actions = False

    def __init__(self, env: AECEnv[AgentID, ObsType, ActionType]):
        super().__init__()
        self.env = env

    def __getattr__(self, name: str) -> Any:
        """Returns an attribute with ``name``, unless ``name`` starts with an underscore."""
        if name.startswith("_") and name != "_cumulative_rewards":
            raise AttributeError(f"accessing private attribute '{name}' is prohibited")
        value = getattr(self.env, name)
        if name == "observation_spaces" and self._transforms_observations:
            return {agent: self.observation_space(agent) for agent in value}
        if name == "action_spaces" and self._transforms_actions:
            return {agent: self.action_space(agent) for agent in value}
        return value

    @property
    @override
    def unwrapped(self) -> AECEnv[AgentID, ObsType, ActionType]:
        return self.env.unwrapped

    @override
    def close(self) -> None:
        self.env.close()

    @override
    def render(self) -> None | np.ndarray | str | list[Any]:
        return self.env.render()

    @override
    def reset(self, seed: int | None = None, options: dict[str, Any] | None = None):
        self.env.reset(seed=seed, options=options)

    @override
    def observe(self, agent: AgentID) -> ObsType | None:
        return self.env.observe(agent)

    @override
    def state(self) -> np.ndarray:
        return self.env.state()

    @override
    def step(self, action: ActionType) -> None:
        self.env.step(action)

    @override
    def observation_space(self, agent: AgentID) -> gymnasium.spaces.Space[ObsType]:
        return self.env.observation_space(agent)

    @override
    def action_space(self, agent: AgentID) -> gymnasium.spaces.Space[ActionType]:
        return self.env.action_space(agent)

    @override
    def __str__(self) -> str:
        """Returns a name which looks like: "max_observation<space_invaders_v1>"."""
        return f"{type(self).__name__}<{self.env!s}>"
