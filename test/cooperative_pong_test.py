from __future__ import annotations

import pickle

import numpy as np
import pytest

from pettingzoo.butterfly import cooperative_pong_v7


@pytest.mark.parametrize("render_mode", [None, "rgb_array"])
def test_cooperative_pong_unpickled_surface_and_contiguous_observes(render_mode):
    env = cooperative_pong_v7.env(render_mode=render_mode)
    restored = pickle.loads(pickle.dumps(env))
    try:
        env.reset(seed=42)
        restored.reset(seed=42)

        screen = env.unwrapped.env.screen
        restored_screen = restored.unwrapped.env.screen
        assert screen is not None
        assert restored_screen is not None

        obs = env.observe("paddle_0")
        restored_obs = restored.observe("paddle_0")
        assert obs.flags.c_contiguous
        assert restored_obs.flags.c_contiguous
        assert not screen.get_locked()
        assert not restored_screen.get_locked()
        assert np.array_equal(obs, restored_obs)

        state = env.state()
        restored_state = restored.state()
        assert state.flags.c_contiguous
        assert restored_state.flags.c_contiguous
        assert not screen.get_locked()
        assert np.array_equal(state, obs)
        assert np.array_equal(restored_state, restored_obs)

        if render_mode == "rgb_array":
            frame = env.render()
            restored_frame = restored.render()
            assert frame is not None and frame.flags.c_contiguous
            assert restored_frame is not None and restored_frame.flags.c_contiguous
            assert not screen.get_locked()
            assert np.array_equal(frame, obs)
            assert np.array_equal(restored_frame, restored_obs)

        # Calling render/observe/state after close() recreates the surface instead of raising.
        restored.close()
        assert restored.unwrapped.env.screen is None
        if render_mode == "rgb_array":
            post_close_frame = restored.render()
            assert post_close_frame is not None
            assert post_close_frame.shape == restored_obs.shape
        post_close_obs = restored.observe("paddle_0")
        post_close_state = restored.state()
        assert post_close_obs.shape == restored_obs.shape
        assert post_close_state.shape == restored_obs.shape
        assert restored.observation_space("paddle_0").contains(post_close_obs)
        assert restored.state_space.contains(post_close_state)
    finally:
        env.close()
        restored.close()
