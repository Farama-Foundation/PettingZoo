"""Regression tests for where the ball lands after a bounce."""

import numpy as np
import pygame
import pytest

from pettingzoo.butterfly.cooperative_pong.ball import Ball
from pettingzoo.butterfly.cooperative_pong.cake_paddle import CakePaddle
from pettingzoo.butterfly.cooperative_pong.paddle import Paddle


@pytest.mark.parametrize(
    "side, pos, velocity, expected, outgoing",
    [
        ("left", (17, 120), (-6, 2), (23, 120), (6, 2)),
        ("right", (373, 120), (6, 2), (367, 120), (-6, 2)),
        # The ball was already behind the side face when it reached the top.
        ("left", (4, 93), (-6, 6), (4, 87), (-6, -6)),
        ("right", (386, 93), (6, 6), (386, 87), (6, -6)),
        ("left", (4, 177), (-6, -6), (4, 183), (-6, 6)),
        ("right", (386, 177), (6, -6), (386, 183), (6, 6)),
        # When both boundaries were crossed, the later crossing enters the paddle.
        ("left", (19, 94), (-6, 6), (21, 94), (6, 6)),
        ("left", (16, 91), (-6, 6), (16, 89), (-6, -6)),
        ("left", (17, 93), (-6, 6), (23, 87), (6, -6)),
    ],
)
def test_paddle_faces(side, pos, velocity, expected, outgoing):
    """Mirror the distance through the contact face and keep tangential motion."""
    paddle = Paddle((20, 80), 0, side)
    paddle.reset(pygame.Rect(0, 0, 400, 280), 0)
    hit, rect, speed = paddle.process_collision(
        pygame.Rect(pos, (10, 10)), list(velocity)
    )
    assert hit
    assert rect.topleft == expected
    assert tuple(speed) == outgoing


@pytest.mark.parametrize(
    "start, velocity, expected, outgoing",
    [
        ((100, 2), (1.5, -5.25), (101.5, 3.25), (1.5, 5.25)),
        ((100, 268), (1.5, 5.25), (101.5, 266.75), (1.5, -5.25)),
        ((22, 130), (-5.25, 1.5), (23.25, 131.5), (5.25, 1.5)),
        ((368, 130), (5.25, 1.5), (366.75, 131.5), (-5.25, 1.5)),
        ((10, 87), (-2.25, 5.5), (7.75, 87.5), (-2.25, -5.5)),
    ],
)
def test_fractional_bounce(start, velocity, expected, outgoing):
    """The next step must start from the precise reflected coordinate."""
    area = pygame.Rect(0, 0, 400, 280)
    left = Paddle((20, 80), 0, "left")
    right = Paddle((20, 80), 0, "right")
    left.reset(area, 0)
    right.reset(area, 0)
    ball = Ball(np.random.default_rng(1), (10, 10), 1)
    ball.reset((start[0] + 5, start[1] + 5), 0)
    ball._speed = list(velocity)
    for i in range(2):
        ball.update2(area, left, right)
        position = np.add(expected, np.multiply(i, outgoing))
        assert not ball.is_out_of_bounds()
        assert ball._position == pytest.approx(position)
        assert ball._rect.topleft == tuple(map(round, position))
        assert tuple(ball._speed) == outgoing


def test_cake_paddle_tier():
    """The ball bounces off the exposed face of the outermost tier."""
    paddle = CakePaddle((15, 60), 0, "right")
    paddle.reset(pygame.Rect(0, 0, 400, 280), 0)
    hit, rect, speed = paddle.process_collision(pygame.Rect(332, 135, 10, 10), [5, 0])
    assert hit
    assert rect.topleft == (328, 135)
    assert speed == [-5, 0]


def test_paddle_moves_onto_departing_ball():
    """A paddle covering the ball cannot send it back into the paddle."""
    paddle = Paddle((20, 80), 0, "left")
    paddle.reset(pygame.Rect(0, 0, 400, 280), 0)
    hit, rect, speed = paddle.process_collision(pygame.Rect(18, 120, 10, 10), [3, 0])
    assert hit
    assert rect.topleft == (20, 120)
    assert speed == [3, 0]


def test_paddle_miss():
    """A ball passing above the paddle keeps its position and direction."""
    paddle = Paddle((20, 80), 0, "left")
    paddle.reset(pygame.Rect(0, 0, 400, 280), 0)
    hit, rect, speed = paddle.process_collision(pygame.Rect(18, 86, 10, 10), [-4, 0])
    assert not hit
    assert rect.topleft == (18, 86)
    assert speed == [-4, 0]
