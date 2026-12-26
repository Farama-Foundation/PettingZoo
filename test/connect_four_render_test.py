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
