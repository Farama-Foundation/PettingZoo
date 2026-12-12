from __future__ import annotations

import numpy as np
import pytest
from gymnasium.spaces import Box, Discrete

from pettingzoo.test import api_test
from pettingzoo.test.api_test import test_reward as check_reward
from pettingzoo.utils.env import AECEnv

AGENTS = ["agent_0", "agent_1"]
OBS_SPACE = Box(low=0.0, high=1.0, shape=(2,), dtype=np.float32)
ACTION_SPACE = Discrete(2)


class ArrayRewardAEC(AECEnv):
    """Gives its agents rewards built by ``make_reward``."""

    metadata = {"render_modes": [], "name": "array_reward_aec"}

    def __init__(self, make_reward):
        super().__init__()
        self.make_reward = make_reward
        self.possible_agents = list(AGENTS)

    def observation_space(self, agent):
        return OBS_SPACE

    def action_space(self, agent):
        return ACTION_SPACE

    def reset(self, seed=None, options=None):
        self.agents = list(self.possible_agents)
        self.rewards = {a: self.make_reward(0.0) for a in self.agents}
        self._cumulative_rewards = {a: self.make_reward(0.0) for a in self.agents}
        self.terminations = dict.fromkeys(self.agents, False)
        self.truncations = dict.fromkeys(self.agents, False)
        self.infos = {a: {} for a in self.agents}
        self._idx = 0
        self.agent_selection = self.agents[0]

    def observe(self, agent):
        return np.full(2, 0.5, dtype=np.float32)

    def step(self, action):
        self._cumulative_rewards[self.agent_selection] = self.make_reward(0.0)
        self.rewards = {a: self.make_reward(1.0) for a in self.agents}
        self._idx = (self._idx + 1) % len(self.agents)
        self.agent_selection = self.agents[self._idx]
        self._accumulate_rewards()

    def render(self):
        return None

    def close(self):
        pass


@pytest.mark.parametrize(
    "make_reward",
    [
        lambda x: x,
        lambda x: np.float32(x),
        lambda x: np.array(x),
        lambda x: np.array([x]),
    ],
    ids=["float", "np.float32", "0d array", "shape (1,) array"],
)
def test_api_test_accepts_scalar_like_rewards(make_reward):
    api_test(ArrayRewardAEC(make_reward), num_cycles=10)


@pytest.mark.parametrize("shape", [(2,), (1, 1), (3, 2)])
def test_reward_rejects_array_rewards_of_other_shapes(shape):
    with pytest.raises(AssertionError, match="Rewards can only be one number"):
        check_reward(np.zeros(shape))
