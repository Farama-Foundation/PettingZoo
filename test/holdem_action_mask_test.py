"""Action masks of the Hold'em environments.

The environments are looked up by name without a version and are only used through
the public API, so the tests do not depend on the backend.
"""

from __future__ import annotations

import numpy as np
import pytest

from pettingzoo import make
from pettingzoo.utils.conversions import turn_based_aec_to_parallel

ENVS = [
    pytest.param("classic/leduc_holdem", {}, id="leduc_holdem"),
    pytest.param("classic/texas_holdem", {}, id="texas_holdem"),
    pytest.param("classic/texas_holdem", {"num_players": 4}, id="texas_holdem_4p"),
    pytest.param("classic/texas_holdem_no_limit", {}, id="texas_holdem_no_limit"),
    pytest.param(
        "classic/texas_holdem_no_limit",
        {"num_players": 4},
        id="texas_holdem_no_limit_4p",
    ),
]


def _mask(env, agent):
    return env.observe(agent)["action_mask"]


def _assert_no_moves_until_all_agents_left(env):
    """Take the final ``step(None)`` of every agent and check the masks around it."""
    while env.agents:
        observation, _, termination, truncation, _ = env.last()
        assert termination or truncation
        assert not observation["action_mask"].any()
        for agent in env.possible_agents:
            assert not _mask(env, agent).any()
        env.step(None)
    for agent in env.possible_agents:
        assert not _mask(env, agent).any()


@pytest.mark.parametrize(("env_id", "kwargs"), ENVS)
def test_only_the_acting_agent_has_legal_moves(env_id, kwargs):
    env = make("aec", env_id, **kwargs)
    for seed in range(5):
        env.reset(seed=seed)
        rng = np.random.default_rng(seed)
        while not any(env.terminations.values()) and not any(env.truncations.values()):
            for agent in env.agents:
                assert _mask(env, agent).any() == (agent == env.agent_selection)
            legal_moves = np.flatnonzero(_mask(env, env.agent_selection))
            env.step(int(rng.choice(legal_moves)))
        _assert_no_moves_until_all_agents_left(env)
    env.close()


@pytest.mark.parametrize(("env_id", "kwargs"), ENVS)
def test_no_legal_moves_after_an_illegal_move(env_id, kwargs):
    env = make("aec", env_id, **kwargs)
    hands_ended = 0
    for seed in range(5):
        env.reset(seed=seed)
        rng = np.random.default_rng(seed)
        while not any(env.terminations.values()) and not any(env.truncations.values()):
            mask = _mask(env, env.agent_selection)
            illegal_moves = np.flatnonzero(mask == 0)
            if illegal_moves.size:
                env.step(int(illegal_moves[0]))
                hands_ended += 1
                assert all(env.terminations.values())
            else:
                env.step(int(rng.choice(np.flatnonzero(mask))))
        _assert_no_moves_until_all_agents_left(env)
    assert hands_ended
    env.close()


@pytest.mark.parametrize("end_with_illegal_move", [False, True])
@pytest.mark.parametrize(("env_id", "kwargs"), ENVS)
def test_turn_based_parallel_masks(env_id, kwargs, end_with_illegal_move):
    env = turn_based_aec_to_parallel(make("aec", env_id, **kwargs))
    for seed in range(5):
        observations, infos = env.reset(seed=seed)
        rng = np.random.default_rng(seed)
        while env.agents:
            active_agent = infos[env.agents[0]]["active_agent"]
            for agent in env.agents:
                has_moves = observations[agent]["action_mask"].any()
                assert has_moves == (agent == active_agent)
            mask = observations[active_agent]["action_mask"]
            moves = np.flatnonzero(mask)
            if end_with_illegal_move and not mask.all():
                moves = np.flatnonzero(mask == 0)
            action = int(rng.choice(moves))
            observations, _, _, _, infos = env.step({active_agent: action})
        for observation in observations.values():
            assert not observation["action_mask"].any()
    env.close()
