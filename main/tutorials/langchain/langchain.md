# LangChain: Creating LLM agents

This tutorial will demonstrate how to use [LangChain](https://github.com/langchain-ai/langchain) to create LLM agents that can interact with PettingZoo environments.

This tutorial was originally adapted from a LangChain documentation page (*Simulated Environment: PettingZoo*) that no longer exists. It now uses LangChain 1.x and an open-source model from the [Hugging Face Hub](https://huggingface.co/models) that runs on your own machine, so no API key is needed.

> For many applications of LLM agents, the environment is real (internet, database, REPL, etc). However, we can also define agents to interact in simulated environments like text-based games. This is an example of how to create a simple agent-environment interaction loop with PettingZoo.

## Environment Setup

To follow this tutorial, you will need to install the dependencies shown below. It is recommended to use a newly-created virtual environment to avoid dependency conflicts.

```text
pettingzoo[classic]>=1.28.0
langchain-core>=1.9.6
langchain-huggingface>=1.3.0
transformers>=5.27.1
accelerate>=1.16.0
torch>=2.10.0
tenacity>=9.2.1
jinja2>=3.1.6
```

The first run downloads the model weights (about 3 GB for the default `Qwen/Qwen2.5-1.5B-Instruct`) into the Hugging Face cache at `~/.cache/huggingface`. Later runs load them from there. Set the `PETTINGZOO_LLM_MODEL` environment variable to use a different model; any instruction-tuned chat model from the Hub works, for example `Qwen/Qwen2.5-0.5B-Instruct` for a quicker run on a CPU.

Two notes on the dependencies:

- On Linux, `pip install torch` fetches the CUDA build, which is several gigabytes. If you have no GPU, install the CPU build first with `pip install torch --index-url https://download.pytorch.org/whl/cpu`, then install the requirements.
- `jinja2>=3.1.6` is required by `transformers` to render the model’s chat template.

## Loading the Model

The model is loaded once per process and shared by every agent in a game.

```python
"""Load a local Hugging Face chat model for the LangChain tutorial.

The model is loaded once per process with ``transformers`` and wrapped in
LangChain's ``HuggingFacePipeline`` and ``ChatHuggingFace``. Generation settings
and ``skip_prompt`` are bound at call time with ``.bind(...)``: the
``HuggingFacePipeline`` constructor accepts ``pipeline_kwargs`` too, but those
values are ignored when the model is invoked, and without ``skip_prompt=True``
every reply comes back with the whole prompt in front of it.
"""

import functools
import os

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

import torch
import transformers
from langchain_huggingface import ChatHuggingFace, HuggingFacePipeline

MODEL_ID = os.environ.get("PETTINGZOO_LLM_MODEL", "Qwen/Qwen2.5-1.5B-Instruct")


@functools.cache
def _pipeline():
    """Build the text-generation pipeline once; later calls return the same one."""
    transformers.logging.set_verbosity_error()
    use_cuda = torch.cuda.is_available()
    return transformers.pipeline(
        "text-generation",
        model=MODEL_ID,
        dtype=torch.float16 if use_cuda else torch.float32,
        device=0 if use_cuda else -1,
    )


def load_chat_model(max_new_tokens=8):
    """Return a chat model that replies with at most ``max_new_tokens`` tokens."""
    chat = ChatHuggingFace(llm=HuggingFacePipeline(pipeline=_pipeline()))
    return chat.bind(
        pipeline_kwargs={"max_new_tokens": max_new_tokens, "do_sample": False},
        skip_prompt=True,
    )


# To run the model on Hugging Face's servers instead of locally, set the
# HF_TOKEN environment variable and replace the body of load_chat_model with:
#
#     from langchain_huggingface import HuggingFaceEndpoint
#     llm = HuggingFaceEndpoint(repo_id=MODEL_ID, max_new_tokens=max_new_tokens)
#     return ChatHuggingFace(llm=llm)
```

A few things to note:

- `model.py` passes `dtype` explicitly: half precision on a GPU and full precision on a CPU. Without it, `transformers.pipeline` would load the model’s native dtype on either device. `functools.cache` makes sure the weights are loaded only once.
- `HuggingFacePipeline` accepts `pipeline_kwargs` in its constructor but ignores them at call time, and it rejects `skip_prompt` there altogether. Both have to be bound to the chat model with `.bind(...)`, otherwise every reply starts with a copy of the whole prompt and the action parser picks up the wrong number.
- Decoding is greedy (`do_sample: False`), so a given prompt always produces the same reply and runs are reproducible.
- The commented-out `HuggingFaceEndpoint` shows how to use the Hugging Face Inference API instead of a local model. It needs an `HF_TOKEN` environment variable.

## Environment Loop

```python
def main(agents, env):
    env.reset()

    for agent in agents.values():
        agent.reset()

    for agent_name in env.agent_iter():
        observation, reward, termination, truncation, info = env.last()
        obs_message = agents[agent_name].observe(
            observation, reward, termination, truncation, info
        )
        print(obs_message)
        if termination or truncation:
            action = None
        else:
            action = agents[agent_name].act()
        print(f"Action: {action}")
        env.step(action)
    env.close()
```

## Gymnasium Agent

Here we reproduce the same `GymnasiumAgent` defined in LangChain’s original Gymnasium example, updated for LangChain 1.x: messages come from `langchain_core.messages` and the model is called with `model.invoke(message_history)`.

The agent asks the model to answer with `Action: <n>` and reads the number back with a regular expression that also accepts a bare integer. If the reply contains no action, or the action is outside the action space, a `ValueError` is raised; `tenacity` retries once, and if that also fails the agent takes a random action and adds a message to the history saying so, so that the model’s view of the game matches what the environment actually did.

```python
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
```

## PettingZoo Agent

The `PettingZooAgent` extends the `GymnasiumAgent` to the multi-agent setting. The main differences are:

- `PettingZooAgent` takes in a `name` argument to identify it among multiple agents
- the function `get_docs` is implemented differently because the `PettingZoo` repo structure is structured differently from the `Gymnasium` repo
- `action_space` is a method in PettingZoo (`env.action_space(agent_name)`) instead of an attribute, so the agent overrides the accessor the base class uses

```python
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
```

### Rock-Paper-Scissors

We can now run a simulation of a multi-agent rock, paper, scissors game using the `PettingZooAgent`.

```python
def rock_paper_scissors():
    from pettingzoo import make

    env = make("aec", "classic/rps-v2", max_cycles=3, render_mode="human")
    model = load_chat_model()
    agents = {
        name: PettingZooAgent(name=name, model=model, env=env)
        for name in env.possible_agents
    }
    for _ in range(GAMES):
        main(agents, env)
```

Both players share one model with greedy decoding and see the same instructions, so they pick the same move and every round is a draw. The transcripts below show the first two and last two turns of each game.

```text
Observation: 3
Reward: 0
Termination: False
Truncation: False
Return: 0

Action: 0

Observation: 3
Reward: 0
Termination: False
Truncation: False
Return: 0

Action: 0

... (4 turns omitted) ...

Observation: 2
Reward: 0
Termination: False
Truncation: True
Return: 0

Action: None

Observation: 2
Reward: 0
Termination: False
Truncation: True
Return: 0

Action: None
```

## Action Masking Agent

Some `PettingZoo` environments provide an `action_mask` to tell the agent which actions are valid. The `ActionMaskAgent` subclasses `PettingZooAgent` to use information from the `action_mask` to select actions.

The prompt lists the legal action indices explicitly, since a small model cannot reliably read them out of the mask itself. If the model still answers with an illegal action, the agent raises a `ValueError` and the same retry-then-random path as above handles it, with the random action sampled from the mask.

```python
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
```

### Tic-Tac-Toe

Here is an example of a Tic-Tac-Toe game that uses the `ActionMaskAgent`. The board is drawn in a pygame window (`render_mode="human"`), so the console only shows the observations and actions.

```python
def tic_tac_toe():
    from pettingzoo import make

    env = make("aec", "classic/tictactoe-v3", render_mode="human")
    model = load_chat_model()
    agents = {
        name: ActionMaskAgent(name=name, model=model, env=env)
        for name in env.possible_agents
    }
    for _ in range(GAMES):
        main(agents, env)
```

```text
Observation: {'observation': array([[[0, 0],
        [0, 0],
        [0, 0]],

       [[0, 0],
        [0, 0],
        [0, 0]],

       [[0, 0],
        [0, 0],
        [0, 0]]], dtype=int8), 'action_mask': array([1, 1, 1, 1, 1, 1, 1, 1, 1], dtype=int8)}
Reward: 0
Termination: False
Truncation: False
Return: 0

Action: 0

Observation: {'observation': array([[[0, 1],
        [0, 0],
        [0, 0]],

       [[0, 0],
        [0, 0],
        [0, 0]],

       [[0, 0],
        [0, 0],
        [0, 0]]], dtype=int8), 'action_mask': array([0, 1, 1, 1, 1, 1, 1, 1, 1], dtype=int8)}
Reward: 0
Termination: False
Truncation: False
Return: 0

Action: 1

... (5 turns omitted) ...

Observation: {'observation': array([[[0, 1],
        [1, 0],
        [0, 1]],

       [[1, 0],
        [0, 1],
        [1, 0]],

       [[0, 1],
        [0, 0],
        [0, 0]]], dtype=int8), 'action_mask': array([0, 0, 0, 0, 0, 0, 0, 1, 1], dtype=int8)}
Reward: -1
Termination: True
Truncation: False
Return: -1

Action: None

Observation: {'observation': array([[[1, 0],
        [0, 1],
        [1, 0]],

       [[0, 1],
        [1, 0],
        [0, 1]],

       [[1, 0],
        [0, 0],
        [0, 0]]], dtype=int8), 'action_mask': array([0, 0, 0, 0, 0, 0, 0, 1, 1], dtype=int8)}
Reward: 1
Termination: True
Truncation: False
Return: 1

Action: None
```

### Texas Holdem’ No Limit

Here is an example of a two-player Texas Hold’em No Limit game that uses the `ActionMaskAgent`.

```python
def texas_holdem_no_limit():
    from pettingzoo import make

    env = make(
        "aec", "classic/texas_holdem_no_limit-v6", num_players=2, render_mode="human"
    )
    model = load_chat_model()
    agents = {
        name: ActionMaskAgent(name=name, model=model, env=env)
        for name in env.possible_agents
    }
    for _ in range(GAMES):
        main(agents, env)
```

```text
Observation: {'observation': array([0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 1.,
       0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0.,
       0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 1., 0., 0., 0., 0., 0.,
       0., 1., 2.], dtype=float32), 'action_mask': array([1, 1, 0, 1, 1], dtype=int8)}
Reward: 0
Termination: False
Truncation: False
Return: 0

Action: 1

Observation: {'observation': array([0., 0., 0., 0., 0., 0., 0., 0., 0., 1., 0., 0., 0., 0., 0., 0., 0.,
       0., 0., 0., 1., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0.,
       0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0., 0.,
       0., 2., 2.], dtype=float32), 'action_mask': array([1, 1, 1, 1, 1], dtype=int8)}
Reward: 0
Termination: False
Truncation: False
Return: 0

Action: 1

... (6 turns omitted) ...

Observation: {'observation': array([  0.,   1.,   0.,   0.,   0.,   0.,   0.,   0.,   0.,   0.,   0.,
         0.,   0.,   0.,   0.,   0.,   1.,   0.,   1.,   1.,   0.,   0.,
         0.,   0.,   0.,   0.,   1.,   0.,   0.,   0.,   0.,   0.,   0.,
         0.,   0.,   0.,   0.,   0.,   0.,   1.,   0.,   0.,   0.,   0.,
         0.,   1.,   0.,   0.,   0.,   0.,   0.,   0., 100., 100.],
      dtype=float32), 'action_mask': array([0, 0, 0, 0, 0], dtype=int8)}
Reward: 20
Termination: True
Truncation: False
Return: 20

Action: None

Observation: {'observation': array([  0.,   1.,   0.,   0.,   0.,   0.,   0.,   0.,   0.,   1.,   0.,
         0.,   0.,   0.,   0.,   0.,   0.,   0.,   1.,   1.,   1.,   0.,
         0.,   0.,   0.,   0.,   1.,   0.,   0.,   0.,   0.,   0.,   0.,
         0.,   0.,   0.,   0.,   0.,   0.,   1.,   0.,   0.,   0.,   0.,
         0.,   0.,   0.,   0.,   0.,   0.,   0.,   0.,  20., 100.],
      dtype=float32), 'action_mask': array([0, 0, 0, 0, 0], dtype=int8)}
Reward: -20
Termination: True
Truncation: False
Return: -20

Action: None
```

## Running It

`python langchain_example.py` plays one game of each example. Set the `GAMES` environment variable to play more; the agents are reused across games and reset between them. The continuous integration job runs the same script on a CPU with `PETTINGZOO_LLM_MODEL=Qwen/Qwen2.5-0.5B-Instruct`.

In the run shown above, the 1.5B model never produced an illegal reply, but it mostly picks the first legal action it is offered (see the tic-tac-toe moves 0, 1, 2, 3, …). It follows the format; it does not yet play well. Improving that is the subject of a future tutorial.

## Full Code

The following code should run without any issues. The comments are designed to help you understand how to use PettingZoo with LangChain. If you have any questions, please feel free to ask in the [Discord server](https://discord.gg/nhvKkYa6qX).

```python
import os

from model import load_chat_model
from pettingzoo_agent import PettingZooAgent

from action_masking_agent import ActionMaskAgent  # isort: skip

# Number of games (or hands) each example plays; CI sets this to 1.
GAMES = int(os.environ.get("GAMES", "1"))


def main(agents, env):
    env.reset()

    for agent in agents.values():
        agent.reset()

    for agent_name in env.agent_iter():
        observation, reward, termination, truncation, info = env.last()
        obs_message = agents[agent_name].observe(
            observation, reward, termination, truncation, info
        )
        print(obs_message)
        if termination or truncation:
            action = None
        else:
            action = agents[agent_name].act()
        print(f"Action: {action}")
        env.step(action)
    env.close()


def rock_paper_scissors():
    from pettingzoo import make

    env = make("aec", "classic/rps-v2", max_cycles=3, render_mode="human")
    model = load_chat_model()
    agents = {
        name: PettingZooAgent(name=name, model=model, env=env)
        for name in env.possible_agents
    }
    for _ in range(GAMES):
        main(agents, env)


def tic_tac_toe():
    from pettingzoo import make

    env = make("aec", "classic/tictactoe-v3", render_mode="human")
    model = load_chat_model()
    agents = {
        name: ActionMaskAgent(name=name, model=model, env=env)
        for name in env.possible_agents
    }
    for _ in range(GAMES):
        main(agents, env)


def texas_holdem_no_limit():
    from pettingzoo import make

    env = make(
        "aec", "classic/texas_holdem_no_limit-v6", num_players=2, render_mode="human"
    )
    model = load_chat_model()
    agents = {
        name: ActionMaskAgent(name=name, model=model, env=env)
        for name in env.possible_agents
    }
    for _ in range(GAMES):
        main(agents, env)


if __name__ == "__main__":
    rock_paper_scissors()
    tic_tac_toe()
    texas_holdem_no_limit()
```
