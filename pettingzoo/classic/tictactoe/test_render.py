"""Rendering tests for Tic Tac Toe."""

import numpy as np

from pettingzoo import make


def test_actions_update_their_rendered_cells():
    """Action indices increase down each column of the board."""
    env = make(
        "aec", "classic/tictactoe-v4", render_mode="rgb_array", screen_height=150
    )
    env.reset()
    previous = env.render()
    cell_size = previous.shape[0] // 3

    # A drawn game visits every cell with both X and O on the board.
    for action in (0, 1, 2, 4, 3, 5, 7, 6, 8):
        env.step(action)
        frame = env.render()
        rows, columns = np.nonzero(np.any(frame != previous, axis=2))
        assert rows.size > 0
        column, row = divmod(action, 3)
        assert np.all(rows // cell_size == row)
        assert np.all(columns // cell_size == column)
        previous = frame

    env.close()
