from __future__ import annotations

import numpy as np
import pytest

from pettingzoo.sisl.pursuit.pursuit_base import Pursuit


def test_pursuit_zero_evaders_and_independent_spaces(tmp_path):
    base = Pursuit(x_size=8, y_size=8, n_evaders=0, n_pursuers=3, max_cycles=10)
    try:
        assert base.is_terminal is True
        assert base.evader_layer.n_agents() == 0
        assert base.observation_space[0] is not base.observation_space[1]
        assert base.action_space[0] is not base.action_space[1]
        base.reset()
        base.step(4, 0, is_last=True)
    finally:
        base.close()


def test_pursuit_controller_action_counts_not_swapped(monkeypatch):
    from pettingzoo.sisl.pursuit.utils import agent_utils
    from pettingzoo.sisl.pursuit.utils.discrete_agent import DiscreteAgent

    class StubAgent(DiscreteAgent):
        def __init__(self, n_act):
            self._n_act = n_act
            self.current_pos = np.zeros(2, dtype=np.int32)
            self.terminal = False

        def nactions(self):
            return self._n_act

        def current_position(self):
            return self.current_pos

        def step(self, a):
            return self.current_pos

    calls = 0

    def fake_create_agents(nagents, map_matrix, obs_range, randomizer, **kwargs):
        nonlocal calls
        calls += 1
        n_act = 5 if calls == 1 else 3
        return [StubAgent(n_act) for _ in range(nagents)]

    monkeypatch.setattr(agent_utils, "create_agents", fake_create_agents)
    base = Pursuit(x_size=8, y_size=8, n_evaders=2, n_pursuers=3)
    try:
        assert base.evader_controller.n_actions == 3
        assert base.pursuer_controller.n_actions == 5
    finally:
        base.close()


@pytest.mark.parametrize("render_mode", [None, "rgb_array"])
def test_pursuit_save_image(tmp_path, render_mode):
    base = Pursuit(
        x_size=6, y_size=5, n_evaders=2, n_pursuers=2, render_mode=render_mode
    )
    try:
        out = tmp_path / f"pursuit_{render_mode}.png"
        base.save_image(str(out))
        assert out.exists()
        assert out.stat().st_size > 0
        import pygame

        img = pygame.image.load(str(out))
        assert img.get_size() == (base.pixel_scale * 6, base.pixel_scale * 5)
    finally:
        base.close()


def test_pursuit_remove_agents_and_obs_clip():
    base = Pursuit(
        x_size=8, y_size=8, n_evaders=2, n_pursuers=4, obs_range=5, surround=True
    )
    try:
        # Place evader 0 at corner (0, 0): needs 2 neighbors (1, 0) and (0, 1).
        base.evader_layer.set_position(0, 0, 0)
        base.pursuer_layer.set_position(0, 1, 0)
        base.pursuer_layer.set_position(1, 0, 1)
        base.pursuer_layer.set_position(2, 7, 7)
        base.pursuer_layer.set_position(3, 6, 7)
        base.evader_layer.set_position(1, 7, 7)
        base.model_state[1] = base.pursuer_layer.get_state_matrix()
        base.model_state[2] = base.evader_layer.get_state_matrix()

        assert base.need_to_surround(0, 0) == 2
        n_ev_removed, n_pur_removed, purs_sur = base.remove_agents()
        assert n_ev_removed == 1
        assert n_pur_removed == 0
        assert purs_sur.tolist() == [True, True, False, False]
        assert base.evader_layer.n_agents() == 1

        # Out-of-bounds collect_obs index raises AssertionError.
        with pytest.raises(AssertionError, match="bad index"):
            base.collect_obs(base.pursuer_layer, 99)

        # Verify non-surround catch condition.
        base_ns = Pursuit(
            x_size=8,
            y_size=8,
            n_evaders=1,
            n_pursuers=2,
            n_catch=2,
            surround=False,
        )
        try:
            base_ns.evader_layer.set_position(0, 3, 3)
            base_ns.pursuer_layer.set_position(0, 3, 3)
            base_ns.pursuer_layer.set_position(1, 3, 3)
            base_ns.model_state[1] = base_ns.pursuer_layer.get_state_matrix()
            n_ev_removed, _, purs_sur = base_ns.remove_agents()
            assert n_ev_removed == 1
            assert purs_sur.tolist() == [True, True]
        finally:
            base_ns.close()
    finally:
        base.close()
