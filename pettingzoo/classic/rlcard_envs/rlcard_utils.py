"""Hold'em tables using the 1x artwork from PettingZoo issue #1530."""

from functools import cache
from pathlib import Path

import pygame


@cache
def _sprite(name: str) -> pygame.Surface:
    return pygame.image.load(str(Path(__file__).with_name("img") / f"{name}.png"))


def _card(card: str) -> pygame.Surface:
    # RLCard uses suit then rank (HT), the artwork uses rank then suit (10H).
    suit, rank = card[0], card[1:]
    return _sprite(f"card_{'10' if rank == 'T' else rank}{suit}")


def _number(table, value, x, y):
    for digit in str(value):
        table.blit(_sprite(f"digit_{digit}"), (x, y))
        x += 4


def draw_table(game) -> pygame.Surface:
    """Draw from P0's seat, revealing the other hands at showdown."""
    state = game.get_state(0)
    leduc = "public_card" in state
    columns = (len(state["all_chips"]) + 1) // 2
    # Keep square pixels inside the existing portrait and multiplayer frames.
    width, height = (130, 236) if leduc else (12 + 140 * columns, 234)
    table = pygame.Surface((width, height))
    table.fill((196, 216, 158))
    # Leduc uses strings, Texas Hold'em uses a PlayerStatus enum.
    folded = [
        getattr(p.status, "name", p.status).lower() == "folded" for p in game.players
    ]
    showdown = game.is_over() and folded.count(False) > 1

    for i, chips in enumerate(state["all_chips"]):
        x = 8 + 140 * (i // 2)
        y = 26 if i % 2 else height - 54
        if i < 2:
            table.blit(_sprite(f"label_p{i}"), (x, y - 7))
        else:
            # Reuse the P glyph for seats beyond the supplied P0 and P1 labels.
            table.blit(_sprite("label_p0"), (x, y - 7), (0, 0, 3, 5))
            _number(table, i, x + 4, y - 7)
        if i == 0 or (showdown and not folded[i]):
            hand = state["hand"] if i == 0 else game.get_state(i)["hand"]
            cards = [_card(hand)] if leduc else [_card(card) for card in hand]
        else:
            cards = [_sprite("card_back")] * (1 if leduc else 2)
        for j, card in enumerate(cards):
            table.blit(card, (x + 22 * j, y))

        chip_x = x + (28 if leduc else 50)
        chip = _sprite("chip_blue" if i % 2 else "chip_red")
        for j in range(min(chips, 5)):
            table.blit(chip, (chip_x, y + 12 - 3 * j))
        _number(table, chips, chip_x + 16, y + 9)
        if "stakes" in state and state["stakes"][i] == 0:
            table.blit(_sprite("label_all_in"), (chip_x + 16, y + 17))

    center = width // 2
    y = height // 2 - 14
    if leduc:
        table.blit(_sprite("label_public"), (center - 12, y - 8))
        public = state["public_card"]
        table.blit(_card(public) if public else _sprite("card_slot"), (center - 10, y))
    else:
        pot = sum(state["all_chips"])
        x = center - (16 + 4 * len(str(pot))) // 2
        table.blit(_sprite("label_pot"), (x, y - 10))
        _number(table, pot, x + 16, y - 10)
        public = state["public_cards"]
        for i in range(5):
            card = _card(public[i]) if i < len(public) else _sprite("card_slot")
            table.blit(card, (center - 58 + i * 24, y))
    return table
