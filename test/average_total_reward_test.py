import io
from contextlib import redirect_stdout

import numpy as np
import pytest
from gymnasium.spaces import Box, Dict, Discrete, MultiBinary

from pettingzoo import AECEnv
from pettingzoo.classic import connect_four_v4
from pettingzoo.utils.average_total_reward import average_total_reward
from pettingzoo.utils.env_logger import EnvLogger
from pettingzoo.utils.random_demo import random_demo


class OneLegalActionEnv(AECEnv):
    """Only one action is legal in each step, all others raise an error."""

    metadata = {"render_modes": [], "name": "one_legal_action_v0"}
    render_mode = None
    num_actions = 4

    def __init__(self, mask_in, start):
        self.mask_in = mask_in
        self.possible_agents = ["player_0"]
        self._action_space = Discrete(self.num_actions, start=start)
        self._observation_space = Box(0, 1, (1,), np.float32)
        if mask_in == "observation":
            self._observation_space = Dict(
                {
                    "observation": self._observation_space,
                    "action_mask": MultiBinary(self.num_actions),
                }
            )

    def observation_space(self, agent):
        return self._observation_space

    def action_space(self, agent):
        return self._action_space

    def _mask(self):
        mask = np.zeros(self.num_actions, dtype=np.int8)
        mask[self.num_steps % self.num_actions] = 1
        return mask

    def observe(self, agent):
        observation = np.zeros(1, dtype=np.float32)
        if self.mask_in == "observation":
            return {"observation": observation, "action_mask": self._mask()}
        return observation

    def _update_info(self):
        self.infos = {"player_0": {}}
        if self.mask_in == "info":
            self.infos["player_0"]["action_mask"] = self._mask()

    def reset(self, seed=None, options=None):
        self.agents = self.possible_agents[:]
        self.agent_selection = "player_0"
        self.num_steps = 0
        self.rewards = {"player_0": 0}
        self._cumulative_rewards = {"player_0": 0}
        self.terminations = {"player_0": False}
        self.truncations = {"player_0": False}
        self._update_info()

    def step(self, action):
        if self.truncations[self.agent_selection]:
            self._was_dead_step(action)
            return
        legal = self._action_space.start + self.num_steps % self.num_actions
        assert action == legal, f"Illegal action {action}, expected {legal}"
        self.num_steps += 1
        self.truncations["player_0"] = self.num_steps == 2 * self.num_actions
        self._update_info()

    def render(self):
        pass

    def close(self):
        pass


@pytest.mark.parametrize("run", [average_total_reward, random_demo])
@pytest.mark.parametrize("mask_in", ["observation", "info"])
@pytest.mark.parametrize("start", [0, 5])
def test_random_actions_follow_the_action_mask(run, mask_in, start):
    with redirect_stdout(io.StringIO()):
        run(OneLegalActionEnv(mask_in, start))


def test_average_total_reward_does_not_sample_illegal_moves():
    EnvLogger.flush()
    env = connect_four_v4.env()
    with redirect_stdout(io.StringIO()):
        result = average_total_reward(env, max_episodes=20, max_steps=100000)
    assert isinstance(result, float)
    assert not any("Illegal move" in str(msg) for msg in EnvLogger.mqueue)
