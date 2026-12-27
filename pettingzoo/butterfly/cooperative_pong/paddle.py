"""A flat paddle."""

import math
from enum import Enum
from typing import Literal

import pygame

ActionType = Literal[0, 1, 2]


class PaddleLocation(Enum):
    """The location of the paddle."""

    PADDLE_LEFT = 1
    PADDLE_RIGHT = 2


# map side to an index
paddle_location_mapping = {
    "left": PaddleLocation.PADDLE_LEFT,
    "right": PaddleLocation.PADDLE_RIGHT,
}


class Paddle(pygame.sprite.Sprite):
    """A flat paddle for the pong game."""

    def __init__(
        self, dims: tuple[int, int], speed: float, location: Literal["left", "right"]
    ) -> None:
        """Initialize the Paddle object.

        The paddle needs to be placed in the proper location by calling
        reset() prior to use.

        Args:
            dims: the dimensions of the paddle.
            speed: the speed the paddle will move at
            location: the location of the paddle, either "left" or "right"
        """
        self._side = paddle_location_mapping[location]
        self.rects = [pygame.Rect((0, 0), dims)]
        self._speed = speed

    def reset(self, area: pygame.Rect, speed: float) -> None:
        """Resets the speed and location for a new game.

        The paddle is placed on the proper edge of the given
        area, centered vertically. The speed is set to the
        given value.

        Args:
            area: the screen to place the paddle in
            speed: the new speed of the paddle
        """
        self._speed = speed
        if self._side == PaddleLocation.PADDLE_LEFT:
            self.rects[0].midleft = area.midleft
        else:
            self.rects[0].midright = area.midright

    def draw(self, screen: pygame.Surface) -> None:
        """Draw the paddle on the given screen."""
        for rect in self.rects:
            pygame.draw.rect(screen, (255, 255, 255), rect)

    def update(self, area: pygame.Rect, action: ActionType) -> None:
        """Apply the given action and update the paddle position.

        Valid actions are:
            0 - do nothing
            1 - move paddle up
            2 - move paddle down

        The paddle is moved a distance equal to its speed (defined either
        on creation or during reset()). If moving the paddle up or down
        would result in it leaving the screen, no movement is done.

        Args:
            area: the Rect of the screen to move in
            action: the action to take
        """
        if action == 0:
            return
        movepos = [0.0, 0.0]
        if action == 1:
            movepos[1] = -self._speed
        elif action == 2:
            movepos[1] = self._speed

        # make sure the players stay inside the screen
        newpos = self.rects[0].move(movepos)
        if area.contains(newpos):
            for rect in self.rects:
                rect.move_ip(movepos)

    def process_collision(
        self,
        b_rect: pygame.Rect,
        b_speed: list[float],
        *,
        position: list[float] | None = None,
    ) -> tuple[bool, pygame.Rect, list[float]]:
        """Reflect a ball overlapping the paddle at the end of a step.

        The optional position is the unrounded top-left corner. Keep it in
        sync with the display rectangle so fractional motion survives a hit.
        """
        if position is None:
            position = [float(b_rect.x), float(b_rect.y)]
        x, y = position
        # Test the front tiers of the cake paddle first.
        for rect in reversed(self.rects):
            if (
                rect.left - b_rect.width < x < rect.right
                and rect.top - b_rect.height < y < rect.bottom
            ):
                self._reflect(rect, b_rect, position, b_speed)
                b_rect.topleft = (round(position[0]), round(position[1]))
                return True, b_rect, b_speed
        return False, b_rect, b_speed

    def _reflect(
        self,
        rect: pygame.Rect,
        ball: pygame.Rect,
        position: list[float],
        speed: list[float],
    ) -> None:
        """Find the face crossed on entry and reflect only its normal component."""
        # Signed distances back to the exposed faces, measured from the
        # ball's final top-left corner. The back of the paddle is off court.
        x, y = position
        if self._side == PaddleLocation.PADDLE_LEFT:
            side = rect.right - x
        else:
            side = rect.left - ball.width - x
        faces = ((0, side), (1, rect.top - ball.height - y), (1, rect.bottom - y))

        # Rewind from the end of the step. The first boundary reached is the
        # one the ball entered through. A true corner hit crosses both at once.
        crossings = [
            (-offset / speed[axis], axis, offset)
            for axis, offset in faces
            if speed[axis] * offset < 0 and abs(offset) <= abs(speed[axis])
        ]
        if crossings:
            elapsed = min(crossings)[0]
            for time, axis, offset in crossings:
                if math.isclose(time, elapsed):
                    position[axis] += 2 * offset
                    speed[axis] *= -1
        else:
            # A moving paddle can cover the ball before it takes its step.
            # Separate at the nearest face without reversing an outgoing ball.
            axis, offset = min(faces, key=lambda face: abs(face[1]))
            position[axis] += offset
            if speed[axis] * offset < 0:
                speed[axis] *= -1
