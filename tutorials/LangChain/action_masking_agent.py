import collections

import numpy as np
from langchain_core.messages import HumanMessage
from pettingzoo_agent import PettingZooAgent


class ActionMaskAgent(PettingZooAgent):
    def __init__(self, name, model, env):
        super().__init__(name, model, env)
        self.obs_buffer = collections.deque(maxlen=1)

    def random_action(self):
        obs = self.obs_buffer[-1]
        action = self.action_space().sample(obs["action_mask"])
        return action

    def observe(self, obs, rew=0, term=False, trunc=False, info=None):
        self.obs_buffer.append(obs)
        return super().observe(obs, rew, term, trunc, info)

    def _act(self):
        legal = [int(i) for i in np.flatnonzero(self.obs_buffer[-1]["action_mask"])]
        valid_action_instruction = f"Legal actions: {legal}. Choose one of them, formatted as Action: <action>."
        self.message_history.append(HumanMessage(content=valid_action_instruction))
        action = super()._act()
        if action not in legal:
            raise ValueError(f"Action {action} is not legal: {legal}")
        return action
