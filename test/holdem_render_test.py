import numpy as np
import pygame
import pytest

from pettingzoo import make
from pettingzoo.classic.rlcard_envs.rlcard_utils import _card, _sprite, draw_table


@pytest.mark.parametrize(
    "game_id,width",
    [
        ("classic/leduc_holdem-v4", 220),
        ("classic/texas_holdem-v4", 260),
        ("classic/texas_holdem_no_limit-v6", 260),
    ],
)
def test_holdem_render(game_id, width):
    env = make("aec", game_id, render_mode="rgb_array", screen_height=400)
    try:
        env.reset(seed=42)
        initial = env.render()
        assert initial.shape == (400, width, 3)
        assert initial.dtype == np.uint8
        np.testing.assert_array_equal(initial[0, 0], [196, 216, 158])
        np.testing.assert_array_equal(initial, env.render())

        # Call and check through to showdown.
        for _ in range(8):
            mask = env.last()[0]["action_mask"]
            env.step(1 if "no_limit" in game_id else (0 if mask[0] else 3))
            if env.last()[2]:
                break
        final = env.render()
        assert env.last()[2]
        # The opponent's card back and the empty public slots have changed.
        assert not np.array_equal(initial[50:85, 20:40], final[50:85, 20:40])
        assert not np.array_equal(initial[180:220], final[180:220])
        env.reset(seed=42)
        np.testing.assert_array_equal(initial, env.render())
    finally:
        env.close()


def test_holdem_deck():
    for suit in "CDHS":
        for rank in "23456789TJQKA":
            face = _card(suit + rank)
            assert face.get_size() == (20, 28)
            if rank == "T":
                assert face is _sprite(f"card_10{suit}")


@pytest.mark.parametrize(
    "game_id", ["classic/texas_holdem-v4", "classic/texas_holdem_no_limit-v6"]
)
def test_holdem_three_players(game_id):
    env = make(
        "aec", game_id, num_players=3, render_mode="rgb_array", screen_height=400
    )
    try:
        env.reset(seed=42)
        frame = env.render()
        assert frame.shape == (400, 500, 3)
        assert np.any(frame[310:360, 260:340] != frame[0, 0])
    finally:
        env.close()


def test_no_limit_all_in():
    env = make(
        "aec", "classic/texas_holdem_no_limit-v6", render_mode="rgb_array"
    ).unwrapped
    try:
        env.reset(seed=42)
        player = env.agent_selection
        env.step(4)
        table = draw_table(env.env.game)
        y = 43 if player == "player_1" else 197
        label = table.subsurface((74, y, 23, 5))
        expected = _sprite("label_all_in")
        mask = pygame.surfarray.array_alpha(expected) > 0
        np.testing.assert_array_equal(
            pygame.surfarray.array3d(label)[mask],
            pygame.surfarray.array3d(expected)[mask],
        )
    finally:
        env.close()


def test_fold_keeps_opponent_hidden():
    env = make("aec", "classic/texas_holdem-v4", render_mode="rgb_array")
    try:
        env.reset(seed=42)
        before = env.render()
        env.step(2)
        assert env.last()[2]
        np.testing.assert_array_equal(before[:250], env.render()[:250])
    finally:
        env.close()
