import numpy as np
import pytest

from pettingzoo import make


@pytest.mark.parametrize("board_size", [9, 19])
def test_render_stones_centered_on_corner_intersections(board_size):
    # At native resolution the first grid line is six pixels from the edge.
    side = 8 * board_size + 5
    env = make(
        "aec",
        "classic/go",
        board_size=board_size,
        render_mode="rgb_array",
        screen_height=side,
    )
    try:
        env.reset(seed=0)
        empty = env.render()
        for action, center in [(0, 6), (board_size**2 - 1, side - 7)]:
            before = env.render()
            env.step(action)
            rows, cols = np.where(np.any(env.render() != before, axis=2))
            assert (rows.min(), rows.max()) == (center - 3, center + 3)
            assert (cols.min(), cols.max()) == (center - 3, center + 3)

        env.reset(seed=0)
        np.testing.assert_array_equal(env.render(), empty)
    finally:
        env.close()


@pytest.mark.parametrize(
    "komi, expected_rewards",
    [
        (0, {"black_0": 0, "white_0": 0}),
        (7.5, {"black_0": -1, "white_0": 1}),
        (-7.5, {"black_0": 1, "white_0": -1}),
    ],
)
def test_rewards_after_both_players_pass(komi, expected_rewards):
    env = make("aec", "classic/go", board_size=5, komi=komi)
    try:
        env.reset(seed=0)
        env.step(25)
        env.step(25)
        assert all(env.terminations.values())
        assert env.rewards == expected_rewards
    finally:
        env.close()
