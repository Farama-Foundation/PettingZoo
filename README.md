[![Python](https://img.shields.io/pypi/pyversions/pettingzoo.svg)](https://pypi.org/project/pettingzoo/)
[![PyPI version](https://img.shields.io/pypi/v/pettingzoo.svg)](https://pypi.org/project/pettingzoo/)
[![Tests](https://img.shields.io/github/actions/workflow/status/Farama-Foundation/PettingZoo/linux-test.yml?branch=main&label=tests)](https://github.com/Farama-Foundation/PettingZoo/actions/workflows/linux-test.yml)
[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit&logoColor=white)](https://pre-commit.com/)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-261230.svg)](https://github.com/astral-sh/ruff)

<p align="center">
  <a href="https://pettingzoo.farama.org/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="docs/_static/img/pettingzoo-text-transparent-white.png">
      <source media="(prefers-color-scheme: light)" srcset="docs/_static/img/pettingzoo-text-transparent.png">
      <img alt="PettingZoo" src="https://raw.githubusercontent.com/Farama-Foundation/PettingZoo/main/docs/_static/img/pettingzoo-text-transparent.png" width="500px">
    </picture>
  </a>
</p>

PettingZoo is a Python library for multi-agent reinforcement learning. Use the [AEC API](https://pettingzoo.farama.org/api/aec/) when agents take turns and the [Parallel API](https://pettingzoo.farama.org/api/parallel/) when they act simultaneously.

[Documentation](https://pettingzoo.farama.org/) · [PyPI](https://pypi.org/project/pettingzoo/) · [Contributing](CONTRIBUTING.md) · [Issues](https://github.com/Farama-Foundation/PettingZoo/issues) · [Farama Discord](https://discord.gg/PfR7a79FpQ)

## Environments

PettingZoo includes the following families of environments:

* [Atari](https://pettingzoo.farama.org/environments/atari/): Multi-player Atari 2600 games (cooperative, competitive and mixed sum)
* [Butterfly](https://pettingzoo.farama.org/environments/butterfly): Cooperative graphical games developed by us, requiring a high degree of coordination
* [Classic](https://pettingzoo.farama.org/environments/classic): Classical games including card games, board games, etc.
* [SISL](https://pettingzoo.farama.org/environments/sisl): 2 cooperative environments, originally from https://github.com/sisl/MADRL

## Installation

To install the base PettingZoo library: `pip install pettingzoo`.

This does not include dependencies for all families of environments (some environments can be problematic to install on certain systems).

To install the dependencies for one family, use `pip install 'pettingzoo[atari]'`, or use `pip install 'pettingzoo[all]'` to install all dependencies.

We support and maintain PettingZoo for Linux and macOS. We will accept PRs related to Windows, but do not officially support it.

For native preprocessing and batched training, see the [SuperSuit migration guide](https://github.com/Farama-Foundation/PettingZoo/blob/main/docs/api/wrappers/supersuit_wrappers.md). It includes installation from a source checkout for APIs added after 1.28.0.

## Getting started

For an introduction to PettingZoo, see [Basic Usage](https://pettingzoo.farama.org/content/basic_usage/). To create a new environment, see our [Environment Creation Tutorial](https://pettingzoo.farama.org/tutorials/custom_environment/1-project-structure/) and [Custom Environment Examples](https://pettingzoo.farama.org/content/environment_creation/).
For examples of training RL models using PettingZoo see our tutorials:
* [CleanRL: Implementing PPO](https://pettingzoo.farama.org/tutorials/cleanrl/implementing_PPO/): train multiple PPO agents in the [Pistonball](https://pettingzoo.farama.org/environments/butterfly/pistonball/) environment.
* [Tianshou: Training Agents](https://pettingzoo.farama.org/tutorials/tianshou/intermediate/): train DQN agents in the [Tic-Tac-Toe](https://pettingzoo.farama.org/environments/classic/tictactoe/) environment.
* [AgileRL: Training, Curriculums and Self-play](https://pettingzoo.farama.org/main/tutorials/agilerl/DQN/): train agents with curriculum learning and self-play in the [Connect Four](https://pettingzoo.farama.org/environments/classic/connect_four/) environment.

## API

PettingZoo models environments as [*Agent Environment Cycle* (AEC) games](https://arxiv.org/pdf/2009.14471.pdf), in order to be able to cleanly support all types of multi-agent RL environments under one API and to minimize the potential for certain classes of common bugs.

Using environments in PettingZoo is very similar to Gymnasium, i.e. you initialize an environment via:

```python
from pettingzoo import make
env = make("aec", "butterfly/pistonball-v6")  # need to specify aec or parallel API
```

Environments can be interacted with in a manner very similar to Gymnasium:

```python
env.reset()
for agent in env.agent_iter():
    observation, reward, termination, truncation, info = env.last()
    action = None if termination or truncation else env.action_space(agent).sample()  # this is where you would insert your policy
    env.step(action)
```

For the complete API documentation, please see https://pettingzoo.farama.org/api/aec/

### Parallel API

In certain environments, it's valid to assume that agents take their actions at the same time. For these games, we offer a secondary API to allow for parallel actions, documented at https://pettingzoo.farama.org/api/parallel/

## Preprocessing

PettingZoo includes [wrappers](https://pettingzoo.farama.org/api/wrappers/) for frame stacking, color reduction, reward clipping and other common transformations. Import them with `from pettingzoo.utils import wrappers`.

## Environment Versioning

PettingZoo keeps strict versioning for reproducibility reasons. Versioned environment IDs end in a suffix such as `-v0`, while module names use `_v0`.  When changes are made to environments that might impact learning results, the number is increased by one to prevent potential confusion.

## Citation

To cite this project in publication, please use

```
@article{terry2021pettingzoo,
  title={Pettingzoo: Gym for multi-agent reinforcement learning},
  author={Terry, J and Black, Benjamin and Grammel, Nathaniel and Jayakumar, Mario and Hari, Ananth and Sullivan, Ryan and Santos, Luis S and Dieffendahl, Clemens and Horsch, Caroline and Perez-Vicente, Rodrigo and others},
  journal={Advances in Neural Information Processing Systems},
  volume={34},
  pages={15032--15043},
  year={2021}
}
```

## Project Maintainers
- Project Manager: [Travis Virgil](https://github.com/virgilt) - `travis@farama.org`
- Maintenance for this project is also contributed by the broader Farama team: [farama.org/team](https://farama.org/team).
