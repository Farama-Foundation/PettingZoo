from __future__ import annotations

import numpy as np
import pytest

from pettingzoo.classic import (
    leduc_holdem_v4,
    texas_holdem_no_limit_v6,
    texas_holdem_v4,
)
from pettingzoo.utils.conversions import turn_based_aec_to_parallel

ENVS = [
    pytest.param(leduc_holdem_v4, {}, id="leduc_holdem"),
    pytest.param(texas_holdem_v4, {}, id="texas_holdem"),
    pytest.param(texas_holdem_v4, {"num_players": 4}, id="texas_holdem_4_players"),
    pytest.param(texas_holdem_no_limit_v6, {}, id="texas_holdem_no_limit"),
    pytest.param(
        texas_holdem_no_limit_v6,
        {"num_players": 4},
        id="texas_holdem_no_limit_4_players",
    ),
]


@pytest.mark.parametrize(("module", "kwargs"), ENVS)
def test_only_the_acting_agent_has_legal_moves(module, kwargs):
    env = module.env(**kwargs)
    for seed in range(5):
        env.reset(seed=seed)
        rng = np.random.default_rng(seed)
        for agent in env.agent_iter():
            observation, _, termination, truncation, _ = env.last()
            done = termination or truncation
            assert observation["action_mask"].any() == (not done)
            for other in env.agents:
                if other != agent:
                    assert not env.observe(other)["action_mask"].any()
            legal_moves = np.flatnonzero(observation["action_mask"])
            env.step(None if done else int(rng.choice(legal_moves)))
    env.close()


@pytest.mark.parametrize(("module", "kwargs"), ENVS)
def test_turn_based_parallel_masks_match_the_active_agent(module, kwargs):
    env = turn_based_aec_to_parallel(module.env(**kwargs))
    for seed in range(5):
        observations, infos = env.reset(seed=seed)
        rng = np.random.default_rng(seed)
        while env.agents:
            active_agent = infos[env.agents[0]]["active_agent"]
            agents_with_moves = [
                agent
                for agent in env.agents
                if observations[agent]["action_mask"].any()
            ]
            assert agents_with_moves == [active_agent]
            mask = observations[active_agent]["action_mask"]
            action = int(rng.choice(np.flatnonzero(mask)))
            observations, _, _, _, infos = env.step({active_agent: action})
    env.close()
