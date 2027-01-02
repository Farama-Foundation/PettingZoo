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


def test_recreating_earlier_position_is_illegal():
    env = make("aec", "classic/go", board_size=3)
    try:
        env.reset(seed=0)
        # White captures the two black stones at 0 and 1 by playing at 2:
        #   . X .      X X .      . . O
        #   O O X  ->  O O X  ->  O O X
        #   . . .      . . .      . . .
        for action in [1, 3, 5, 4, 0, 2]:
            env.step(action)

        # Black could recapture at 1, but that is the first board again
        action_mask = env.observe("black_0")["action_mask"]
        np.testing.assert_array_equal(np.flatnonzero(action_mask), [0, 6, 7, 8, 9])
        env.step(1)
        assert env.terminations["black_0"]
        assert env.rewards["black_0"] == -1
    finally:
        env.close()


@pytest.mark.parametrize("seed", range(5))
def test_game_ends_without_early_passes(seed):
    """No board repeats, so the legal moves run out even if nobody passes early."""
    env = make("aec", "classic/go", board_size=3)
    rng = np.random.default_rng(seed)
    boards = set()
    try:
        env.reset(seed=seed)
        for _ in range(5000):
            observation, _, termination, truncation, _ = env.last()
            if termination or truncation:
                break
            *moves, pass_move = np.flatnonzero(observation["action_mask"])
            env.step(rng.choice(moves) if moves else pass_move)
            if moves:
                # the newest planes are from the view of the player who moved
                board = env.observe("black_0")["observation"][:, :, :2]
                if env.agent_selection == "black_0":
                    board = board[:, :, ::-1]
                assert board.tobytes() not in boards
                boards.add(board.tobytes())
        assert all(env.terminations.values())
    finally:
        env.close()
