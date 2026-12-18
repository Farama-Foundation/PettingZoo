import numpy as np
import pytest

from pettingzoo import make


@pytest.mark.parametrize("moves", [(3, 0), (4, 0), (0, 3), (0, 4)])
def test_spock_and_lizard_history_columns(moves):
    env = make(
        "aec",
        "classic/rps-v2",
        num_actions=5,
        render_mode="rgb_array",
        screen_height=504,
    )
    try:
        env.reset()
        empty = env.render()
        for move in moves:
            env.step(move)
        frame = env.render()

        # The current moves occupy the top quarter. Each player should also
        # have a move in their own half of the history below it.
        start = frame.shape[0] // 4
        left, right = np.hsplit(frame[start:] != empty[start:], 2)
        assert left.any()
        assert right.any()
    finally:
        env.close()
