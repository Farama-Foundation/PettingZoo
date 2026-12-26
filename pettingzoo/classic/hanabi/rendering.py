"""Pygame rendering for the Hanabi environment.

The game state is read from the string produced by the underlying OpenSpiel
``pyspiel`` state (``str(game_state)``), whose format is defined by the Hanabi
Learning Environment. A typical string looks like::

    Life tokens: 3
    Info tokens: 8
    Fireworks: R1 Y0 G2 W0 B1
    Hands:
    Cur player
    R1 || XX|RYGWB12345
    ...
    -----
    Y3 || XX|RYGWB12345
    ...
    Deck size: 40
    Discards: R1 Y5 G2

Colors are encoded as the letters ``RYGWB`` (red, yellow, green, white, blue)
and ranks as ``12345``. Fireworks are given as ``<color><height>`` where the
height is the value of the highest card played for that color (0 if empty).

The parsing here is kept isolated from the pygame drawing so that it can be
unit tested without a rendering backend.
"""

from __future__ import annotations

import os

# The board is laid out on the pixel grid of the artwork (1x sprites) and the
# whole board is scaled up by SCALE at the end, so every sprite stays crisp.
SCALE = 4
CARD_W, CARD_H = 20, 28
TOKEN = 11
MARGIN = 8
CARD_STEP = CARD_W + 5  # card columns are 25 pixels apart
TOKEN_STEP = TOKEN + 2
DISCARD_STEP = 14  # discarded cards overlap, showing their rank and color
DISCARD_ROOM = 55  # room the artwork leaves for the pile left of its last card
DIGIT_STEP = 8
BACKGROUND = (250, 250, 246)
EMPTY_ALPHA = 64  # an empty firework or deck is a faded card

# Order used to lay out the fireworks and to name the sprite files.
COLOR_ORDER = ["R", "Y", "G", "W", "B"]
COLOR_NAME = {"R": "red", "Y": "yellow", "G": "green", "W": "white", "B": "blue"}


def parse_hanabi_state(text: str) -> dict:
    """Parse an OpenSpiel Hanabi state string into a structured dict.

    Returns a dict with keys:
        ``life`` (int), ``info`` (int), ``deck`` (int),
        ``fireworks`` (dict color-letter -> height),
        ``hands`` (list of list of card strings, e.g. ``"R1"`` or ``"XX"``),
        ``cur_player`` (int index into ``hands``),
        ``discards`` (list of card strings).
    """
    data = {
        "life": 0,
        "info": 0,
        "deck": 0,
        "fireworks": {},
        "hands": [],
        "cur_player": 0,
        "discards": [],
    }
    lines = text.split("\n")

    hands_start = hands_end = None
    for i, raw in enumerate(lines):
        ln = raw.strip()
        if ln.startswith("Life tokens:"):
            data["life"] = int(ln.split(":", 1)[1])
        elif ln.startswith("Info tokens:"):
            data["info"] = int(ln.split(":", 1)[1])
        elif ln.startswith("Fireworks:"):
            for tok in ln[len("Fireworks:") :].split():
                data["fireworks"][tok[0]] = int(tok[1:])
        elif ln == "Hands:":
            hands_start = i + 1
        elif ln.startswith("Deck size:"):
            data["deck"] = int(ln.split(":", 1)[1])
            hands_end = i
        elif ln.startswith("Discards:"):
            data["discards"] = [t for t in ln[len("Discards:") :].split() if t]

    # Split the hands section (one group per player, separated by "-----").
    if hands_start is not None and hands_end is not None:
        groups: list[list[str]] = [[]]
        for raw in lines[hands_start:hands_end]:
            ln = raw.strip()
            if ln == "-----":
                groups.append([])
            elif ln:
                groups[-1].append(ln)
        for idx, group in enumerate(groups):
            cards = []
            for ln in group:
                if ln == "Cur player":
                    data["cur_player"] = idx
                elif "||" in ln:
                    cards.append(ln.split("||", 1)[0].strip())
            data["hands"].append(cards)

    return data


class HanabiRenderer:
    """Draws a Hanabi board with pygame using the pixel art card set."""

    def __init__(
        self,
        colors: int = 5,
        ranks: int = 5,
        players: int = 2,
        hand_size: int = 5,
        max_info: int = 8,
        max_life: int = 3,
    ):
        self.colors = colors
        self.ranks = ranks
        self.players = players
        self.max_info = max_info
        self.max_life = max_life
        self._img_dir = os.path.join(os.path.dirname(__file__), "img")
        self._sprite_cache: dict = {}

        # Vertical layout: fireworks, a row of tokens, one row per hand, then
        # the deck and the discard pile.
        self.fireworks_y = 13
        self.tokens_y = self.fireworks_y + CARD_H + 4
        self.hands_y = self.tokens_y + TOKEN + 15
        self.hand_step = CARD_H + 11
        self.bottom_y = self.hands_y + players * self.hand_step - 7
        self.discard_x = MARGIN + 3 * CARD_STEP
        self.life_x = MARGIN + max_info * TOKEN_STEP + (9 if max_info else 0)

        right = max(
            MARGIN + max(colors, hand_size) * CARD_STEP - 5,
            self.life_x + max_life * TOKEN_STEP - 2,
            # narrow boards keep the artwork's room for the discard pile
            self.discard_x + CARD_W + DISCARD_ROOM,
        )
        self.right = right
        self.native_w = right + 10
        self.native_h = self.bottom_y + 7 + CARD_H + 7
        self.width = self.native_w * SCALE
        self.height = self.native_h * SCALE

    # -- asset loading ------------------------------------------------------
    def _sprite(self, name: str, alpha: int = 255):
        import pygame

        key = (name, alpha)
        if key not in self._sprite_cache:
            surf = pygame.image.load(os.path.join(self._img_dir, f"{name}.png"))
            # convert_alpha() needs a video mode; skip it for headless
            # rgb_array rendering where no display has been created.
            if pygame.display.get_surface() is not None:
                surf = surf.convert_alpha()
            if alpha != 255:
                surf = surf.copy()
                surf.set_alpha(alpha)
            self._sprite_cache[key] = surf
        return self._sprite_cache[key]

    def _card_sprite(self, card: str, alpha: int = 255):
        """Sprite for a card string like ``"R3"``; ``"XX"`` -> card back."""
        if card == "XX" or len(card) < 2 or card[0] not in COLOR_NAME:
            return self._sprite("card_back", alpha)
        return self._sprite(f"hanabi_{COLOR_NAME[card[0]]}_{card[1]}", alpha)

    def _tokens(self, surface, x, name, count, maxcount):
        for i in range(maxcount):
            sprite = name if i < count else f"{name}_used"
            surface.blit(self._sprite(sprite), (x + i * TOKEN_STEP, self.tokens_y))

    # -- main entry point ---------------------------------------------------
    def draw(self, data: dict):
        """Render the parsed ``data`` to a new pygame Surface and return it."""
        import pygame

        board = pygame.Surface((self.native_w, self.native_h))
        board.fill(BACKGROUND)

        # ---- fireworks and tokens -----------------------------------------
        board.blit(self._sprite("label_fireworks"), (MARGIN, self.fireworks_y - 7))
        for i, c in enumerate(COLOR_ORDER[: self.colors]):
            height = data["fireworks"].get(c, 0)
            # an empty firework shows the card it needs next, faded
            card = self._card_sprite(
                f"{c}{max(height, 1)}", 255 if height else EMPTY_ALPHA
            )
            board.blit(card, (MARGIN + i * CARD_STEP, self.fireworks_y))
        self._tokens(board, MARGIN, "token_info", data["info"], self.max_info)
        self._tokens(board, self.life_x, "token_life", data["life"], self.max_life)

        # ---- hands ---------------------------------------------------------
        for p, hand in enumerate(data["hands"]):
            y = self.hands_y + p * self.hand_step
            if p == data["cur_player"]:
                board.blit(self._sprite(f"label_p{p}"), (MARGIN, y - 10))
                board.blit(self._sprite("marker_active"), (MARGIN, y - 4))
            else:
                board.blit(self._sprite(f"label_p{p}"), (MARGIN, y - 7))
            for i, card in enumerate(hand):
                board.blit(self._card_sprite(card), (MARGIN + i * CARD_STEP, y))

        # ---- deck ----------------------------------------------------------
        y = self.bottom_y
        board.blit(self._sprite("label_deck"), (MARGIN, y))
        alpha = 255 if data["deck"] else EMPTY_ALPHA
        board.blit(self._sprite("card_back", alpha), (MARGIN, y + 7))
        for i, digit in enumerate(str(data["deck"])):
            board.blit(
                self._sprite(f"digit_{digit}"),
                (MARGIN + CARD_W + 4 + i * DIGIT_STEP, y + 7 + 9),
            )

        # ---- discards ------------------------------------------------------
        board.blit(self._sprite("label_discard"), (self.discard_x, y))
        discards = sorted(
            data["discards"],
            key=lambda cc: (
                COLOR_ORDER.index(cc[0]) if cc and cc[0] in COLOR_ORDER else 9,
                cc[1:] if len(cc) > 1 else "",
            ),
        )
        # a long pile overlaps more so that it stays inside the board
        step = DISCARD_STEP
        room = self.right - CARD_W - self.discard_x
        if len(discards) > 1 and (len(discards) - 1) * step > room:
            step = max(1, room // (len(discards) - 1))
        for i, card in enumerate(discards):
            board.blit(self._card_sprite(card), (self.discard_x + i * step, y + 7))

        return pygame.transform.scale(board, (self.width, self.height))
