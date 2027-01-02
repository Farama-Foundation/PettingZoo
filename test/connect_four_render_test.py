import numpy as np

from pettingzoo import make


def test_connect_four_render():
    env = make(
        "aec", "classic/connect_four-v4", render_mode="rgb_array", screen_scaling=2
    )
    try:
        env.reset()
        empty = env.render()
        assert empty.shape == (172, 198, 3)

        env.step(6)
        env.step(0)
        frame = env.render()

        # Cell centers on the 136-by-120 artist's canvas, scaled to the output.
        h, w = frame.shape[:2]
        for row in range(6):
            for col in range(7):
                x = (20 + 16 * col) * w // 136
                y = (20 + 16 * row) * h // 120
                if (row, col) == (5, 6):
                    np.testing.assert_array_equal(frame[y, x], [202, 102, 92])
                elif (row, col) == (5, 0):
                    np.testing.assert_array_equal(frame[y, x], [232, 196, 88])
                else:
                    np.testing.assert_array_equal(frame[y, x], empty[y, x])

        env.reset()
        np.testing.assert_array_equal(env.render(), empty)
    finally:
        env.close()


def test_connect_four_all_win_directions_and_tie():
    from pettingzoo.classic.connect_four.connect_four import _WIN_LINES, raw_env

    # Exhaustively check all 69 four-in-a-row windows for both players.
    for line in _WIN_LINES:
        for piece_idx, agent in enumerate(("player_0", "player_1"), start=1):
            env = raw_env()
            env.reset()
            env.agent_selection = agent
            assert not env.check_for_winner()
            for cell in line:
                env.board[cell] = piece_idx
            assert env.check_for_winner()
            env.board[line[0]] = 0
            assert not env.check_for_winner()

    # Verify step() win and draw detection.
    env = raw_env()
    env.reset()
    for col in [0, 1, 0, 1, 0, 1]:
        env.step(col)
        assert not any(env.terminations.values())
    env.step(0)
    assert all(env.terminations.values())
    assert env.rewards["player_0"] == 1.0
    assert env.rewards["player_1"] == -1.0

    env = raw_env()
    env.reset()
    draw_board = [
        1,
        1,
        2,
        2,
        1,
        1,
        0,
        2,
        2,
        1,
        1,
        2,
        2,
        1,
        1,
        1,
        2,
        2,
        1,
        1,
        2,
        2,
        2,
        1,
        1,
        2,
        2,
        1,
        1,
        1,
        2,
        2,
        1,
        1,
        2,
        2,
        2,
        1,
        1,
        2,
        2,
        1,
    ]
    env.board = draw_board
    env.step(6)
    assert not env.check_for_winner()
    assert all(env.terminations.values())
    assert env.rewards["player_0"] == 0.0
    assert env.rewards["player_1"] == 0.0
