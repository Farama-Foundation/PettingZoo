# Butterfly


<!DOCTYPE html>
<html>
    <body>
        <div class="env-grid">
            
            <a href="cooperative_pong">
                <div class="env-grid_\_cell">
                    <div class="cell_\_image-container">
                        <img src="../../_images/butterfly_cooperative_pong.gif">
                    </div>
                    <div class="cell_\_title">
                        <span>Cooperative Pong</span>
                    </div>
                </div>
            </a>
    

            <a href="knights_archers_zombies">
                <div class="env-grid_\_cell">
                    <div class="cell_\_image-container">
                        <img src="../../_images/butterfly_knights_archers_zombies.gif">
                    </div>
                    <div class="cell_\_title">
                        <span>Knights Archers Zombies</span>
                    </div>
                </div>
            </a>
    

            <a href="pistonball">
                <div class="env-grid_\_cell">
                    <div class="cell_\_image-container">
                        <img src="../../_images/butterfly_pistonball.gif">
                    </div>
                    <div class="cell_\_title">
                        <span>Pistonball</span>
                    </div>
                </div>
            </a>
    
        </div>
        
    </body>
</html>
    
Butterfly environments are challenging scenarios created by Farama, using Pygame with visual Atari spaces.

All environments require a high degree of coordination and require learning of emergent behaviors to achieve an optimal policy. As such, these environments are currently very challenging to learn.

Environments are highly configurable via arguments specified in their respective documentation:
[Cooperative Pong](butterfly/cooperative_pong.md),
[Knights Archers Zombies](butterfly/knights_archers_zombies.md),
[Pistonball](butterfly/pistonball.md).

## Installation

The unique dependencies for this set of environments can be installed via:

```bash
pip install 'pettingzoo[butterfly]'
```

## Usage

To launch a [Pistonball](butterfly/pistonball.md) environment with random agents:

```python
from pettingzoo import make

env = make("parallel", "butterfly/pistonball-v6", render_mode="human")
observations, infos = env.reset()

while env.agents:
    # this is where you would insert your policy
    actions = {agent: env.action_space(agent).sample() for agent in env.agents}

    observations, rewards, terminations, truncations, infos = env.step(actions)
env.close()
```

To launch a [Knights Archers Zombies](butterfly/knights_archers_zombies.md) environment with interactive user input (see [manual_policy.py](https://github.com/Farama-Foundation/PettingZoo/blob/master/pettingzoo/butterfly/knights_archers_zombies/manual_policy.py)):

```python
import pygame
from pettingzoo import make
from pettingzoo.butterfly.knights_archers_zombies.manual_policy import ManualPolicy

env = make("aec", "butterfly/knights_archers_zombies-v11", render_mode="human")
env.reset(seed=42)

manual_policy = ManualPolicy(env)

for agent in env.agent_iter():
    observation, reward, termination, truncation, info = env.last()

    if termination or truncation:
        action = None
    elif agent == manual_policy.agent:
        # get user input (controls are WASD and space)
        action = manual_policy(observation, agent)
    else:
        # this is where you would insert your policy (for non-player agents)
        action = env.action_space(agent).sample()

    env.step(action)
env.close()
```
