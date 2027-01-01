import re

import tenacity
from langchain_core.messages import HumanMessage, SystemMessage


class GymnasiumAgent:
    # Accepts "Action: 3" anywhere in the reply, or a reply that is just "3".
    ACTION_PATTERN = re.compile(r"Action:\s*(-?\d+)|^\s*(-?\d+)\s*$", re.MULTILINE)

    @classmethod
    def get_docs(cls, env):
        return env.unwrapped.__doc__

    def __init__(self, model, env):
        self.model = model
        self.env = env
        self.docs = self.get_docs(env)

        self.instructions = """
Your goal is to maximize your return, i.e. the sum of the rewards you receive.
I will give you an observation, reward, termination flag, truncation flag, and the return so far, formatted as:

Observation: <observation>
Reward: <reward>
Termination: <termination>
Truncation: <truncation>
Return: <sum_of_rewards>

You will respond with an action, formatted as:

Action: <action>

where you replace <action> with your actual action.
Do nothing else but return the action. Reply with the action number only, for example `Action: 2`.
"""
        self.message_history = []
        self.ret = 0

    def action_space(self):
        return self.env.action_space

    def random_action(self):
        action = self.action_space().sample()
        return action

    def reset(self):
        self.message_history = [
            SystemMessage(content=self.docs),
            SystemMessage(content=self.instructions),
        ]
        self.ret = 0

    def observe(self, obs, rew=0, term=False, trunc=False, info=None):
        self.ret += rew

        obs_message = f"""
Observation: {obs}
Reward: {rew}
Termination: {term}
Truncation: {trunc}
Return: {self.ret}
        """
        self.message_history.append(HumanMessage(content=obs_message))
        return obs_message

    def _act(self):
        act_message = self.model.invoke(self.message_history)
        self.message_history.append(act_message)
        match = self.ACTION_PATTERN.search(act_message.content)
        if match is None:
            raise ValueError(f"No action in reply: {act_message.content!r}")
        action = int(match.group(1) or match.group(2))
        if not self.action_space().contains(action):
            raise ValueError(f"Action {action} is not in the action space")
        return action

    def act(self):
        try:
            for attempt in tenacity.Retrying(
                stop=tenacity.stop_after_attempt(2),
                wait=tenacity.wait_none(),  # No waiting time between retries
                retry=tenacity.retry_if_exception_type(ValueError),
                before_sleep=lambda retry_state: print(
                    f"ValueError occurred: {retry_state.outcome.exception()}, retrying..."
                ),
            ):
                with attempt:
                    action = self._act()
        except tenacity.RetryError as e:  # noqa: F841
            action = self.random_action()
            # Record what was actually played so the history matches the env.
            self.message_history.append(
                HumanMessage(
                    content=f"No valid action was given, so a random one was played. Action: {action}"
                )
            )
        return action
