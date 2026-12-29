---
title: "LangChain: Creating LLM agents"
---

# LangChain: Creating LLM agents

This tutorial will demonstrate how to use [LangChain](https://github.com/langchain-ai/langchain) to create LLM agents that can interact with PettingZoo environments.

This tutorial was originally adapted from a LangChain documentation page (*Simulated Environment: PettingZoo*) that no longer exists. It now uses LangChain 1.x and an open-source model from the [Hugging Face Hub](https://huggingface.co/models) that runs on your own machine, so no API key is needed.

> For many applications of LLM agents, the environment is real (internet, database, REPL, etc). However, we can also define agents to interact in simulated environments like text-based games. This is an example of how to create a simple agent-environment interaction loop with PettingZoo.


## Environment Setup
To follow this tutorial, you will need to install the dependencies shown below. It is recommended to use a newly-created virtual environment to avoid dependency conflicts.
```{eval-rst}
.. literalinclude:: ../../../tutorials/LangChain/requirements.txt
   :language: text
```

The first run downloads the model weights (about 3 GB for the default `Qwen/Qwen2.5-1.5B-Instruct`) into the Hugging Face cache at `~/.cache/huggingface`. Later runs load them from there. Set the `PETTINGZOO_LLM_MODEL` environment variable to use a different model; any instruction-tuned chat model from the Hub works, for example `Qwen/Qwen2.5-0.5B-Instruct` for a quicker run on a CPU.

Two notes on the dependencies:
- On Linux, `pip install torch` fetches the CUDA build, which is several gigabytes. If you have no GPU, install the CPU build first with `pip install torch --index-url https://download.pytorch.org/whl/cpu`, then install the requirements.
- `jinja2>=3.1.6` is required by `transformers` to render the model's chat template.

## Loading the Model
The model is loaded once per process and shared by every agent in a game.
```{eval-rst}
.. literalinclude:: ../../../tutorials/LangChain/model.py
   :language: python
```

A few things to note:
- `model.py` passes `dtype` explicitly: half precision on a GPU and full precision on a CPU. Without it, `transformers.pipeline` would load the model's native dtype on either device. `functools.cache` makes sure the weights are loaded only once.
- `HuggingFacePipeline` accepts `pipeline_kwargs` in its constructor but ignores them at call time, and it rejects `skip_prompt` there altogether. Both have to be bound to the chat model with `.bind(...)`, otherwise every reply starts with a copy of the whole prompt and the action parser picks up the wrong number.
- Decoding is greedy (`do_sample: False`), so a given prompt always produces the same reply and runs are reproducible.
- The commented-out `HuggingFaceEndpoint` shows how to use the Hugging Face Inference API instead of a local model. It needs an `HF_TOKEN` environment variable.

## Environment Loop
```{eval-rst}
.. literalinclude:: ../../../tutorials/LangChain/langchain_example.py
   :pyobject: main
   :language: python
```


## Gymnasium Agent
Here we reproduce the same `GymnasiumAgent` defined in LangChain's original Gymnasium example, updated for LangChain 1.x: messages come from `langchain_core.messages` and the model is called with `model.invoke(message_history)`.

The agent asks the model to answer with `Action: <n>` and reads the number back with a regular expression that also accepts a bare integer. If the reply contains no action, or the action is outside the action space, a `ValueError` is raised; `tenacity` retries once, and if that also fails the agent takes a random action and adds a message to the history saying so, so that the model's view of the game matches what the environment actually did.
```{eval-rst}
.. literalinclude:: ../../../tutorials/LangChain/gymnasium_agent.py
   :language: python
```
## PettingZoo Agent
The `PettingZooAgent` extends the `GymnasiumAgent` to the multi-agent setting. The main differences are:
- `PettingZooAgent` takes in a `name` argument to identify it among multiple agents
- the function `get_docs` is implemented differently because the `PettingZoo` repo structure is structured differently from the `Gymnasium` repo
- `action_space` is a method in PettingZoo (`env.action_space(agent_name)`) instead of an attribute, so the agent overrides the accessor the base class uses

```{eval-rst}
.. literalinclude:: ../../../tutorials/LangChain/pettingzoo_agent.py
   :language: python
```

### Rock-Paper-Scissors
We can now run a simulation of a multi-agent rock, paper, scissors game using the `PettingZooAgent`.

```{eval-rst}
.. literalinclude:: ../../../tutorials/LangChain/langchain_example.py
   :pyobject: rock_paper_scissors
   :language: python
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

```{eval-rst}
.. literalinclude:: ../../../tutorials/LangChain/action_masking_agent.py
   :language: python
```
### Tic-Tac-Toe
Here is an example of a Tic-Tac-Toe game that uses the `ActionMaskAgent`. The board is drawn in a pygame window (`render_mode="human"`), so the console only shows the observations and actions.
```{eval-rst}
.. literalinclude:: ../../../tutorials/LangChain/langchain_example.py
   :pyobject: tic_tac_toe
   :language: python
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

### Texas Holdem' No Limit
Here is an example of a two-player Texas Hold'em No Limit game that uses the `ActionMaskAgent`.
```{eval-rst}
.. literalinclude:: ../../../tutorials/LangChain/langchain_example.py
   :pyobject: texas_holdem_no_limit
   :language: python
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

In the run shown above, the 1.5B model never produced an illegal reply, but it mostly picks the first legal action it is offered (see the tic-tac-toe moves 0, 1, 2, 3, ...). It follows the format; it does not yet play well. Improving that is the subject of a future tutorial.

## Full Code

The following code should run without any issues. The comments are designed to help you understand how to use PettingZoo with LangChain. If you have any questions, please feel free to ask in the [Discord server](https://discord.gg/nhvKkYa6qX).

```{eval-rst}

.. literalinclude:: ../../../tutorials/LangChain/langchain_example.py
   :language: python

```
