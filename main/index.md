![image](_static/img/environments-demo.gif)

**PettingZoo is a simple, pythonic interface capable of representing general multi-agent reinforcement learning (MARL) problems.**
PettingZoo includes a wide variety of reference environments, helpful utilities, and tools for creating your own custom environments.

The [AEC API](api/aec.md) supports sequential, turn-based environments, while the [Parallel API](api/parallel.md) supports environments with simultaneous actions.

Environments can be interacted with using a similar interface to [Gymnasium](https://gymnasium.farama.org):

```python
from pettingzoo import make

env = make("aec", "butterfly/knights_archers_zombies-v12", render_mode="human")
env.reset(seed=42)

for agent in env.agent_iter():
    observation, reward, termination, truncation, info = env.last()

    if termination or truncation:
        action = None
    else:
        # this is where you would insert your policy
        action = env.action_space(agent).sample()

    env.step(action)
```
