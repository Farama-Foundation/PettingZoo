from __future__ import annotations

import runpy
from pathlib import Path

import numpy as np
import pygame
import pytest

from pettingzoo.butterfly.cooperative_pong import cooperative_pong
from pettingzoo.butterfly.knights_archers_zombies import knights_archers_zombies
from pettingzoo.butterfly.pistonball import pistonball
from pettingzoo.sisl.pursuit import pursuit


class StopPlaying(Exception):
    """Raised to leave a manual play script, which otherwise runs until ESC."""


@pytest.fixture(autouse=True)
def headless_pygame(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    # start like a fresh process, where only the environment opens the window
    pygame.quit()
    yield
    pygame.quit()


@pytest.mark.parametrize(
    ("env_module", "short_game"),
    [
        (cooperative_pong, {"max_cycles": 2}),
        (knights_archers_zombies, {"max_cycles": 2}),
        (pistonball, {"max_cycles": 2, "n_pistons": 2}),
        (pursuit, {"max_cycles": 2, "n_pursuers": 2}),
    ],
    ids=["cooperative_pong", "knights_archers_zombies", "pistonball", "pursuit"],
)
def test_manual_play_script_starts_new_game(monkeypatch, env_module, short_game):
    make_env = env_module.raw_env
    get_events = pygame.event.get
    games = 0
    polls = 0

    def make_short_env(**kwargs):
        env = make_env(**kwargs, **short_game)
        reset = env.reset

        def counting_reset(*args, **kwargs):
            nonlocal games
            if games > 0:
                assert env.agents == [], "the game restarted before it was over"
            if games == 2:
                raise StopPlaying
            games += 1
            reset(*args, **kwargs)

        monkeypatch.setattr(env, "reset", counting_reset)
        return env

    def bounded_get_events():
        # two short games need far fewer polls, so the script cannot run forever
        nonlocal polls
        polls += 1
        assert polls <= 20, "the script did not finish two short games"
        return get_events()

    # env() looks up raw_env here on every call, so the script gets the short
    # game however it imports the environment.
    monkeypatch.setattr(env_module, "raw_env", make_short_env)
    monkeypatch.setattr(pygame.event, "get", bounded_get_events)
    script = Path(env_module.__file__).with_name("manual_policy.py")

    with pytest.raises(StopPlaying):
        runpy.run_path(str(script), run_name="__main__")


def test_pursuit_manual_policy_stays_without_key_press():
    env = pursuit.env(render_mode="human", max_cycles=2)
    env.reset(seed=0)
    env.render()
    policy = pursuit.ManualPolicy(env)
    pursuers = env.unwrapped.env.pursuer_layer
    start = np.array(pursuers.get_position(0))
    pygame.event.clear()

    observation, *_ = env.last()
    env.step(policy(observation, env.agent_selection))

    np.testing.assert_array_equal(pursuers.get_position(0), start)
    env.close()
