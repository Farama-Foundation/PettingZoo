from __future__ import annotations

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


@pytest.fixture
def dummy_drivers(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    pygame.quit()
    yield
    pygame.quit()


@pytest.mark.parametrize("env_module", [rps_v2, pursuit_v6])
def test_close_keeps_other_env_rendering(env_module, dummy_drivers):
    # Both environments draw text, so they share the pygame font subsystem.
    env = env_module.env(render_mode="rgb_array")
    other = env_module.env(render_mode="rgb_array")
    env.reset(seed=42)
    other.reset(seed=42)
    frame = env.render()
    other.render()
    other.close()
    np.testing.assert_array_equal(env.render(), frame)
    env.close()


@pytest.mark.parametrize("render_mode", [None, "rgb_array"])
@pytest.mark.parametrize("env_module", [*pygame_envs, hanabi_v5])
def test_close_without_window_keeps_pygame_running(
    env_module, render_mode, dummy_drivers
):
    if env_module is multiwalker_v11 and render_mode == "rgb_array":
        pytest.skip("Multiwalker draws rgb_array frames on the pygame window")
    # Stand in for another environment that shows a window and draws text.
    pygame.font.init()
    pygame.display.init()
    window = pygame.display.set_mode((100, 100))
    env = env_module.env(render_mode=render_mode)
    env.reset(seed=42)
    if render_mode is not None:
        env.render()
    env.close()
    assert pygame.display.get_surface() is window
    assert pygame.font.get_init() is True


@pytest.mark.parametrize("env_module", [*pygame_envs, hanabi_v5])
def test_close_human_only_closes_the_window(env_module, dummy_drivers):
    if env_module is tictactoe_v4:
        pytest.skip("Tic-Tac-Toe does not close its window")
    pygame.font.init()
    env = env_module.env(render_mode="human")
    env.reset(seed=42)
    env.render()
    assert pygame.display.get_init() is True
    env.close()
    assert pygame.display.get_init() is False
    assert pygame.font.get_init() is True
    assert pygame.mixer.get_init() is None


@pytest.mark.parametrize("env_module", [*pygame_envs, hanabi_v5])
def test_second_close_keeps_newer_window(env_module, dummy_drivers):
    env = env_module.env(render_mode="human")
    env.reset(seed=42)
    env.render()
    env.close()
    pygame.display.init()
    window = pygame.display.set_mode((100, 100))
    env.close()
    assert pygame.display.get_surface() is window


@pytest.mark.parametrize("env_module", [*pygame_envs, hanabi_v5])
def test_late_close_keeps_newer_window(env_module, dummy_drivers):
    env = env_module.env(render_mode="human")
    env.reset(seed=42)
    env.render()
    # The window is closed elsewhere, and a new one opens before env.close().
    pygame.display.quit()
    pygame.display.init()
    window = pygame.display.set_mode((100, 100))
    env.close()
    assert pygame.display.get_surface() is window
