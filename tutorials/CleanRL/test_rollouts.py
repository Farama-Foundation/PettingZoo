"""Check the tutorial return calculations without an Atari installation."""

from pathlib import Path
from runpy import run_path

import numpy as np
import torch

ROOT = Path(__file__).parent


def test_last_transition():
    advantages = run_path(str(ROOT / "cleanrl.py"))["episode_advantages"]
    rewards = torch.tensor([[1.0, 1.0], [2.0, 2.0]])
    values = torch.tensor([[1.0, 1.0], [1.0, 1.0]])
    terminated = torch.tensor([[0.0, 0.0], [1.0, 0.0]])
    result = advantages(rewards, values, terminated, torch.tensor([8.0, 8.0]), 0.5, 0.5)
    torch.testing.assert_close(result, torch.tensor([[0.75, 1.75], [1.0, 5.0]]))


def test_same_step_bootstrap():
    bootstrap = run_path(str(ROOT / "cleanrl_advanced.py"))["bootstrap_time_limits"]

    class Critic:
        def get_value(self, frames):
            assert frames.tolist() == [[8.0], [10.0]]
            return frames

    rewards = torch.ones(5)
    terminated = np.array([True, False, False, True, False])
    truncated = np.array([False, True, False, True, True])
    info = {"final_obs": [None, [8], None, None, [10]]}
    bootstrap(rewards, terminated, truncated, info, Critic(), 0.5)
    torch.testing.assert_close(rewards, torch.tensor([1.0, 5.0, 1.0, 1.0, 6.0]))
    bootstrap(rewards, terminated, np.zeros_like(truncated), {}, Critic(), 0.5)


if __name__ == "__main__":
    test_last_transition()
    test_same_step_bootstrap()
