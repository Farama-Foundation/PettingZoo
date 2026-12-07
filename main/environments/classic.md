# Classic


<!DOCTYPE html>
<html>
    <body>
        <div class="env-grid">
            
            <a href="chess">
                <div class="env-grid_\_cell">
                    <div class="cell_\_image-container">
                        <img src="../../_images/classic_chess.gif">
                    </div>
                    <div class="cell_\_title">
                        <span>Chess</span>
                    </div>
                </div>
            </a>
    

            <a href="connect_four">
                <div class="env-grid_\_cell">
                    <div class="cell_\_image-container">
                        <img src="../../_images/classic_connect_four.gif">
                    </div>
                    <div class="cell_\_title">
                        <span>Connect Four</span>
                    </div>
                </div>
            </a>
    

            <a href="go">
                <div class="env-grid_\_cell">
                    <div class="cell_\_image-container">
                        <img src="../../_images/classic_go.gif">
                    </div>
                    <div class="cell_\_title">
                        <span>Go</span>
                    </div>
                </div>
            </a>
    

            <a href="hanabi">
                <div class="env-grid_\_cell">
                    <div class="cell_\_image-container">
                        <img src="../../_images/classic_hanabi.gif">
                    </div>
                    <div class="cell_\_title">
                        <span>Hanabi</span>
                    </div>
                </div>
            </a>
    

            <a href="leduc_holdem">
                <div class="env-grid_\_cell">
                    <div class="cell_\_image-container">
                        <img src="../../_images/classic_leduc_holdem.gif">
                    </div>
                    <div class="cell_\_title">
                        <span>Leduc Holdem</span>
                    </div>
                </div>
            </a>
    

            <a href="rps">
                <div class="env-grid_\_cell">
                    <div class="cell_\_image-container">
                        <img src="../../_images/classic_rps.gif">
                    </div>
                    <div class="cell_\_title">
                        <span>Rps</span>
                    </div>
                </div>
            </a>
    

            <a href="texas_holdem_no_limit">
                <div class="env-grid_\_cell">
                    <div class="cell_\_image-container">
                        <img src="../../_images/classic_texas_holdem_no_limit.gif">
                    </div>
                    <div class="cell_\_title">
                        <span>Texas Holdem No Limit</span>
                    </div>
                </div>
            </a>
    

            <a href="texas_holdem">
                <div class="env-grid_\_cell">
                    <div class="cell_\_image-container">
                        <img src="../../_images/classic_texas_holdem.gif">
                    </div>
                    <div class="cell_\_title">
                        <span>Texas Holdem</span>
                    </div>
                </div>
            </a>
    

            <a href="tictactoe">
                <div class="env-grid_\_cell">
                    <div class="cell_\_image-container">
                        <img src="../../_images/classic_tictactoe.gif">
                    </div>
                    <div class="cell_\_title">
                        <span>Tictactoe</span>
                    </div>
                </div>
            </a>
    
        </div>
        
    </body>
</html>
    
Classic environments represent implementations of popular turn-based human games and are mostly competitive.

## Installation

The unique dependencies for this set of environments can be installed via:

```bash
pip install 'pettingzoo[classic]'
```

## Usage

To launch a [Connect Four](classic/connect_four.md) environment with random agents:

```python
from pettingzoo import make

env = make("aec", "classic/connect_four-v3", render_mode="human")
env.reset(seed=42)

for agent in env.agent_iter():
    observation, reward, termination, truncation, info = env.last()

    if termination or truncation:
        action = None
    else:
        mask = observation["action_mask"]
        action = env.action_space(agent).sample(mask)  # this is where you would insert your policy

    env.step(action)
env.close()
```

The classic environments have a few differences from others in this library:

* No classic environments currently take any environment arguments.
* All classic environments are rendered solely via printing to terminal.
* Most environments only give rewards at the end of the games once an agent wins or losses, with a reward of 1 for winning and -1 for losing.
* Many classic environments have illegal moves in the action space. These environments communicate the legal moves at any given time as part of the observation. This is done with dictionary observations where the `observation` element is the observation and the `action_mask` element is a binary vector which is 1 if the action is legal. Note that the `action_mask` observation will only have non-zero values right before the agents takes its step.
* In environments with illegal moves, taking an illegal move will give a reward equal to losing the game to the illegally moving player and 0 to the other players before ending the game.

Many of the classic environments are based on [RLCard](https://github.com/datamllab/rlcard). If you use these libraries in your research, please cite them:

```default
@article{zha2019rlcard,
  title={RLCard: A Toolkit for Reinforcement Learning in Card Games},
  author={Zha, Daochen and Lai, Kwei-Herng and Cao, Yuanpu and Huang, Songyi and Wei, Ruzhe and Guo, Junyu and Hu, Xia},
  journal={arXiv preprint arXiv:1910.04376},
  year={2019}
}
```
