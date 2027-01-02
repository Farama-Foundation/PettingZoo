from __future__ import annotations

import numpy as np
import pytest

from pettingzoo.butterfly import pistonball_v7


@pytest.mark.parametrize("continuous", [True, False])
def test_pistonball_independent_spaces_and_contiguous_observes(continuous):
    env = pistonball_v7.env(n_pistons=4, continuous=continuous, render_mode="rgb_array")
    try:
        env.reset(seed=42)

        # Observation and action spaces must not alias the same Space instance.
        assert env.observation_space("piston_0") is not env.observation_space(
            "piston_1"
        )
        assert env.action_space("piston_0") is not env.action_space("piston_1")

        # Seeding one piston's spaces must not disturb another piston's RNG stream.
        env.observation_space("piston_0").seed(123)
        expected_obs = [env.observation_space("piston_0").sample() for _ in range(3)]
        env.observation_space("piston_0").seed(123)
        env.observation_space("piston_1").seed(999)
        actual_obs = [env.observation_space("piston_0").sample() for _ in range(3)]
        assert all(np.array_equal(a, b) for a, b in zip(expected_obs, actual_obs))

        env.action_space("piston_0").seed(123)
        expected_act = [env.action_space("piston_0").sample() for _ in range(3)]
        env.action_space("piston_0").seed(123)
        env.action_space("piston_1").seed(999)
        actual_act = [env.action_space("piston_0").sample() for _ in range(3)]
        assert all(np.array_equal(a, b) for a, b in zip(expected_act, actual_act))

        # Pistons initialize velocity cleanly without the misspelled velociy attribute.
        assert all(p.velocity == (0, 0) for p in env.unwrapped.pistonList)
        assert not any(hasattr(p, "velociy") for p in env.unwrapped.pistonList)

        # Observations, state, and rgb_array renders are C-contiguous and unlock the surface.
        screen = env.unwrapped.screen
        assert screen is not None
        for agent in env.possible_agents:
            obs = env.observe(agent)
            assert obs.flags.c_contiguous
            assert env.observation_space(agent).contains(obs)
            assert not screen.get_locked()

        state = env.state()
        assert state.flags.c_contiguous
        assert env.state_space.contains(state)
        assert not screen.get_locked()

        frame = env.render()
        assert frame is not None
        assert frame.flags.c_contiguous
        assert np.array_equal(frame, state)
        assert not screen.get_locked()
    finally:
        env.close()
