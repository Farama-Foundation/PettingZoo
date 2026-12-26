import inspect

from gymnasium_agent import GymnasiumAgent


class PettingZooAgent(GymnasiumAgent):
    @classmethod
    def get_docs(cls, env):
        return inspect.getmodule(env.unwrapped).__doc__

    def __init__(self, name, model, env):
        super().__init__(model, env)
        self.name = name

    def action_space(self):
        return self.env.action_space(self.name)
