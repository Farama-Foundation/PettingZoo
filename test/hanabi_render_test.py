import os

import numpy as np
import pytest

pygame = pytest.importorskip("pygame")

from pettingzoo.classic.hanabi.rendering import (  # noqa: E402
    SCALE,
    HanabiRenderer,
    parse_hanabi_state,
)

IMG = os.path.join(os.path.dirname(__file__), "../pettingzoo/classic/hanabi/img")

STATE = """Life tokens: 2
Info tokens: 6
Fireworks: R3 Y1 G2 W0 B4
Hands:
{p0}B2 || XX|RYGWB12345
R1 || XX|RYGWB12345
W4 || XX|RYGWB12345
G3 || XX|RYGWB12345
Y5 || XX|RYGWB12345
-----
{p1}G1 || XX|RYGWB12345
B5 || XX|RYGWB12345
R4 || XX|RYGWB12345
Y2 || XX|RYGWB12345
W2 || XX|RYGWB12345
Deck size: {deck}
Discards: {discards}"""


def board(cur=0, deck=32, discards="Y1 R2", **kwargs):
    text = STATE.format(
        p0="Cur player\n" if cur == 0 else "",
        p1="Cur player\n" if cur == 1 else "",
        deck=deck,
        discards=discards,
    )
    surface = HanabiRenderer(**kwargs).draw(parse_hanabi_state(text))
    return np.transpose(pygame.surfarray.array3d(surface), (1, 0, 2))


def sprite(name):
    """The sprite scaled to the board, and a mask of its opaque pixels."""
    surf = pygame.image.load(os.path.join(IMG, f"{name}.png"))
    size = (surf.get_width() * SCALE, surf.get_height() * SCALE)
    surf = pygame.transform.scale(surf, size)
    rgb = np.transpose(pygame.surfarray.array3d(surf), (1, 0, 2))
    return rgb, pygame.surfarray.array_alpha(surf).T > 0


def drawn(frame, x, y, name):
    """Whether the sprite is drawn at (x, y) on the artwork's grid."""
    rgb, opaque = sprite(name)
    h, w = opaque.shape
    area = frame[y * SCALE : y * SCALE + h, x * SCALE : x * SCALE + w]
    return area.shape == rgb.shape and np.array_equal(area[opaque], rgb[opaque])


def test_board_uses_the_artwork_grid():
    frame = board()
    # the default board is the artist's 168 by 184 canvas, scaled up
    assert frame.shape == (184 * SCALE, 168 * SCALE, 3)
    for x, y, name in [
        (8, 6, "label_fireworks"),
        (8, 13, "hanabi_red_3"),
        (58, 13, "hanabi_green_2"),
        (108, 13, "hanabi_blue_4"),
        (8, 45, "token_info"),
        (73, 45, "token_info"),
        (86, 45, "token_info_used"),
        (121, 45, "token_life"),
        (147, 45, "token_life_used"),
        (8, 61, "label_p0"),
        (8, 71, "hanabi_blue_2"),
        (8, 103, "label_p1"),
        (108, 110, "hanabi_white_2"),
        (8, 142, "label_deck"),
        (8, 149, "card_back"),
        (32, 158, "digit_3"),
        (40, 158, "digit_2"),
        (83, 142, "label_discard"),
        (97, 149, "hanabi_yellow_1"),
    ]:
        assert drawn(frame, x, y, name), name
    # the white firework is empty: a faded white 1, not the card itself
    assert not drawn(frame, 83, 13, "hanabi_white_1")
    assert np.any(
        frame[13 * SCALE : 41 * SCALE, 83 * SCALE : 103 * SCALE] != frame[0, 0]
    )


def test_marker_follows_the_current_player():
    for cur, (here, there) in enumerate([(71, 110), (110, 71)]):
        frame = board(cur=cur)
        assert drawn(frame, 8, here - 4, "marker_active")
        assert drawn(frame, 8, here - 10, f"label_p{cur}")
        assert not drawn(frame, 8, there - 4, "marker_active")
        assert drawn(frame, 8, there - 7, f"label_p{1 - cur}")


def test_long_discard_pile_stays_on_the_board():
    pile = " ".join(f"{c}{r}" for c in "RYGWB" for r in "112233")
    frame = board(discards=pile)
    # 30 cards share the 55 pixels left of the last one, 1 pixel apart
    assert drawn(frame, 83 + 29, 149, "hanabi_blue_3")
    # the right margin of the bottom row is still background
    assert np.all(frame[149 * SCALE : 177 * SCALE, 158 * SCALE :] == frame[0, 0])


@pytest.mark.parametrize("players, hand_size", [(2, 5), (3, 5), (4, 4), (5, 4)])
def test_every_player_count_renders(players, hand_size):
    pytest.importorskip("pyspiel")
    from pettingzoo.classic import hanabi_v5

    env = hanabi_v5.env(render_mode="rgb_array", players=players, hand_size=hand_size)
    try:
        env.reset(seed=0)
        frame = env.render()
        # one 39-pixel row per hand
        assert frame.shape == ((184 + 39 * (players - 2)) * SCALE, 168 * SCALE, 3)
        for p in range(1, players):
            assert drawn(frame, 8, 71 + 39 * p - 7, f"label_p{p}")
    finally:
        env.close()


@pytest.mark.parametrize("discards", [2, 5, 14, 20])
def test_discard_pile_fits_a_narrow_board(discards):
    # the Hanabi-Small preset (a 20-card deck): short token row, two colors, two cards a hand
    renderer = HanabiRenderer(colors=2, players=2, hand_size=2, max_info=3, max_life=1)
    pile = [f"{c}{r}" for c in "RY" for r in "1112233445"][:discards]
    text = STATE.format(p0="Cur player\n", p1="", deck=0, discards=" ".join(pile))
    surface = renderer.draw(parse_hanabi_state(text))
    frame = np.transpose(pygame.surfarray.array3d(surface), (1, 0, 2))
    # the board keeps the default board's 55 pixels for the pile, and its margin
    assert frame.shape[1] == 168 * SCALE
    step = min(14, 55 // (discards - 1))
    color = {"R": "red", "Y": "yellow"}[pile[-1][0]]
    assert drawn(
        frame, 83 + (discards - 1) * step, 149, f"hanabi_{color}_{pile[-1][1]}"
    )
