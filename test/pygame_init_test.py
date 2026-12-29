from __future__ import annotations

from importlib.util import find_spec

import numpy as np
import pygame
import pytest

from pettingzoo.butterfly import (
    cooperative_pong_v7,
    knights_archers_zombies_v12,
    pistonball_v7,
)
from pettingzoo.classic import (
    chess_v7,
    connect_four_v4,
    go_v6,
    hanabi_v5,
    leduc_holdem_v5,
    rps_v2,
    texas_holdem_v5,
    tictactoe_v4,
)
from pettingzoo.sisl import multiwalker_v11, pursuit_v6

pygame_envs = [
    cooperative_pong_v7,
    knights_archers_zombies_v12,
    pistonball_v7,
    chess_v7,
    connect_four_v4,
    go_v6,
    leduc_holdem_v5,
    rps_v2,
    texas_holdem_v5,
    tictactoe_v4,
    multiwalker_v11,
    pursuit_v6,
]

if find_spec("pyspiel") is not None:  # open_spiel (Hanabi) needs Python >= 3.11
    pygame_envs.append(hanabi_v5)


@pytest.mark.parametrize("env_module", pygame_envs)
def test_no_pygame_subsystem_init_without_rendering(env_module):
    # Constructing and stepping an environment that is not being rendered
    # should not initialize any pygame subsystem: full pygame.init() starts
    # the audio/joystick subsystems, and enumerating audio devices can take
    # several seconds on some platforms (https://github.com/Farama-Foundation/PettingZoo/issues/1252).
    pygame.quit()
    env = env_module.env(render_mode=None)
    env.reset(seed=42)
    for agent in env.agent_iter(max_iter=4):
        obs, reward, termination, truncation, info = env.last()
        action = (
            None
            if termination or truncation
            else env.action_space(agent).sample(
                obs["action_mask"] if isinstance(obs, dict) else None
            )
        )
        env.step(action)
    assert pygame.display.get_init() is False
    assert pygame.mixer.get_init() is None
    assert pygame.font.get_init() is False
    env.close()


@pytest.mark.parametrize("env_module", pygame_envs)
def test_rgb_array_render_does_not_init_audio(env_module):
    # Rendering only needs the display (and font) subsystems, never audio.
    pygame.quit()
    env = env_module.env(render_mode="rgb_array")
    env.reset(seed=42)
    frame = env.render()
    assert isinstance(frame, np.ndarray) and frame.size > 0
    assert pygame.mixer.get_init() is None
    env.close()


@pytest.mark.parametrize("env_module", pygame_envs)
def test_rgb_array_render_leaves_other_environments_alone(env_module, monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    pygame.quit()
    pygame.display.init()
    window = pygame.display.set_mode((10, 10))
    env = env_module.env(render_mode="rgb_array")
    other = env_module.env(render_mode="rgb_array")
    env.reset(seed=42)
    other.reset(seed=42)
    frame = env.render()
    other.render()
    other.close()
    assert env.render().shape == frame.shape
    env.close()
    # Opening another window resizes this one instead of replacing it.
    assert pygame.display.get_surface() is window
    assert window.get_size() == (10, 10)
    pygame.quit()


@pytest.mark.parametrize("env_module", pygame_envs)
def test_close_only_closes_the_window(env_module, monkeypatch):
    # Other environments may still need the font subsystem.
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    pygame.quit()
    pygame.font.init()
    env = env_module.env(render_mode="human")
    env.reset(seed=42)
    env.render()
    assert pygame.display.get_surface() is not None
    env.close()
    assert pygame.display.get_init() is False
    assert pygame.mixer.get_init() is None
    assert pygame.font.get_init() is True

    # Closing it again must not close a window opened by something else.
    window = pygame.display.set_mode((10, 10))
    env.close()
    assert pygame.display.get_surface() is window
    pygame.quit()
