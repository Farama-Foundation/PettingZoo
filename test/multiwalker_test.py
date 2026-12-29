"""Episode endings in the Box2D Multiwalker environment."""

import numpy as np
import pytest

pytest.importorskip("Box2D")

from pettingzoo import make


def step_world(env, mode):
    if mode == "parallel":
        _, _, terminations, truncations, _ = env.step(
            {agent: np.zeros(4, dtype=np.float32) for agent in env.agents}
        )
        return terminations, truncations
    for _ in range(len(env.agents)):
        dead = env.terminations[env.agent_selection]
        env.step(None if dead else np.zeros(4, dtype=np.float32))
    return env.terminations.copy(), env.truncations.copy()


@pytest.mark.parametrize("mode", ["aec", "parallel"])
@pytest.mark.parametrize("max_cycles", [1, 3])
@pytest.mark.parametrize("seed", [0, 7])
def test_time_limit_truncates_without_terminating(mode, max_cycles, seed):
    env = make(mode, "sisl/multiwalker", max_cycles=max_cycles)
    try:
        env.reset(seed=seed)
        for cycle in range(1, max_cycles + 1):
            terminations, truncations = step_world(env, mode)
            assert not any(terminations.values())
            assert all(value == (cycle == max_cycles) for value in truncations.values())
        if mode == "aec":
            # Truncated agents still get their final observation/reward before
            # the normal dead-step cleanup removes them.
            while env.agents:
                observation, _, terminated, truncated, _ = env.last()
                assert observation is not None
                assert truncated and not terminated
                env.step(None)
        assert env.agents == []
        env.reset(seed=seed)
        assert env.agents == env.possible_agents
        assert not any(env.unwrapped.terminations.values())
        assert not any(env.unwrapped.truncations.values())
    finally:
        env.close()


@pytest.mark.parametrize("mode", ["aec", "parallel"])
@pytest.mark.parametrize("failure_cycle", [1, 3])
def test_game_over_still_terminates_at_or_before_the_time_limit(mode, failure_cycle):
    env = make(mode, "sisl/multiwalker", max_cycles=3)
    try:
        env.reset(seed=0)
        for cycle in range(1, failure_cycle + 1):
            if cycle == failure_cycle:
                # The package contact listener sets this flag on terrain contact.
                env.unwrapped.env.game_over = True
            terminations, truncations = step_world(env, mode)
        assert all(terminations.values())
        assert all(value == (failure_cycle == 3) for value in truncations.values())
    finally:
        env.close()


@pytest.mark.parametrize("mode", ["aec", "parallel"])
@pytest.mark.parametrize("terminate_on_fall", [True, False])
def test_state_is_zero_for_removed_walkers(mode, terminate_on_fall):
    env = make(mode, "sisl/multiwalker", terminate_on_fall=terminate_on_fall)
    try:
        env.reset(seed=0)
        # The hull contact listener sets this flag when an individual walker falls.
        env.unwrapped.env.fallen_walkers[0] = True
        # Without terminate_on_fall, the survivors keep playing after the removal.
        for _ in range(1 if terminate_on_fall else 3):
            step_world(env, mode)
            state = env.state()
            assert env.unwrapped.state_space.contains(state)
            walkers = state[:-3].reshape(3, 24)
            assert not walkers[0].any()
            assert walkers[1].any() and walkers[2].any()
    finally:
        env.close()


def test_time_limit_truncates_survivors_after_an_individual_fall():
    env = make("parallel", "sisl/multiwalker", max_cycles=2, terminate_on_fall=False)
    try:
        env.reset(seed=0)
        # The hull contact listener sets this flag when an individual walker falls.
        env.unwrapped.env.fallen_walkers[0] = True
        terminations, truncations = step_world(env, "parallel")
        assert terminations == {"walker_0": True, "walker_1": False, "walker_2": False}
        assert not any(truncations.values())
        assert env.agents == ["walker_1", "walker_2"]
        terminations, truncations = step_world(env, "parallel")
        assert terminations == {"walker_1": False, "walker_2": False}
        assert truncations == {"walker_1": True, "walker_2": True}
        assert env.agents == []
    finally:
        env.close()


@pytest.mark.parametrize("remove_on_fall", [True, False])
def test_fall_penalty_is_applied_once_with_shared_reward(remove_on_fall):
    fall_reward, terminate_reward, n_walkers = -10.0, -100.0, 3
    env = make(
        "parallel",
        "sisl/multiwalker",
        n_walkers=n_walkers,
        max_cycles=10,
        terminate_on_fall=False,
        remove_on_fall=remove_on_fall,
        shared_reward=True,
        fall_reward=fall_reward,
        terminate_reward=terminate_reward,
    )
    try:
        env.reset(seed=0)
        zero_actions = {agent: np.zeros(4, dtype=np.float32) for agent in env.agents}
        # The hull contact listener sets this flag when an individual walker falls.
        env.unwrapped.env.fallen_walkers[0] = True
        _, rewards, terminations, _, _ = env.step(zero_actions)
        assert terminations == {"walker_0": True, "walker_1": False, "walker_2": False}
        # The fallen walker's penalty is shared by the team on the step it falls.
        penalty = (fall_reward + terminate_reward) / n_walkers
        assert all(abs(reward - penalty) < 1.0 for reward in rewards.values())

        # It must not be charged again on every later step of the survivors.
        for _ in range(3):
            survivors = {agent: zero_actions[agent] for agent in env.agents}
            _, rewards, _, _, _ = env.step(survivors)
            assert set(rewards) == {"walker_1", "walker_2"}
            assert all(abs(reward) < 1.0 for reward in rewards.values())
    finally:
        env.close()


def test_camera_follows_the_remaining_walkers():
    env = make(
        "parallel", "sisl/multiwalker", terminate_on_fall=False, remove_on_fall=True
    )
    try:
        env.reset(seed=0)
        base = env.unwrapped.env

        def camera_offset(walkers):
            return base.scroll - np.mean([w.hull.position.x for w in walkers])

        expected = camera_offset(base.walkers)
        for index in [2, 1]:
            # The hull contact listener sets this flag when a walker falls.
            base.fallen_walkers[index] = True
            # The first step removes the walker, the second one runs without it.
            for _ in range(2):
                step_world(env, "parallel")
            assert camera_offset(base.walkers[:index]) == pytest.approx(expected)

        # Nothing is left to follow after the last walker is removed.
        base.fallen_walkers[0] = True
        step_world(env, "parallel")
        last_scroll = base.scroll
        base.scroll_subroutine()
        assert base.scroll == last_scroll
    finally:
        env.close()
