from __future__ import annotations

from unittest.mock import patch

import pytest

from pettingzoo import AECEnv
from pettingzoo.classic import rps_v2, tictactoe_v4
from pettingzoo.test.example_envs import generated_agents_parallel_v0
from pettingzoo.utils.conversions import (
    parallel_to_aec,
    parallel_to_aec_wrapper,
    turn_based_aec_to_parallel,
)


class EmptyAECEnv(AECEnv):
    metadata = {"name": "empty_test_env"}
    render_mode = None

    def reset(self, seed=None, options=None):
        self.agents = []
        self.infos = {}

    def step(self, action):
        raise AssertionError("An empty environment must not be stepped")


def test_turn_based_step_with_no_initial_agents():
    env = turn_based_aec_to_parallel(EmptyAECEnv())
    assert env.reset() == ({}, {})

    for _ in range(2):
        observations, rewards, terminations, truncations, infos = env.step({})
        assert (observations, rewards, terminations, truncations, infos) == (
            {},
            {},
            {},
            {},
            {},
        )
        assert env.agents == []


@pytest.mark.parametrize(
    ("env_fn", "kwargs", "actions", "final_rewards", "terminated"),
    [
        (tictactoe_v4.env, {}, [0, 3, 1, 4, 2], [1, -1], True),
        (rps_v2.env, {"max_cycles": 1}, [0, 1], [-1, 1], False),
    ],
    ids=["termination", "truncation"],
)
def test_turn_based_step_after_dead_agents(
    env_fn, kwargs, actions, final_rewards, terminated
):
    aec_env = env_fn(**kwargs)
    env = turn_based_aec_to_parallel(aec_env)
    try:
        env.reset(seed=42)
        agents = env.agents[:]
        with patch.object(aec_env, "step", wraps=aec_env.step) as step:
            for index, action in enumerate(actions):
                observations, rewards, terminations, truncations, infos = env.step(
                    {aec_env.agent_selection: action}
                )
                for result in (observations, rewards, terminations, truncations, infos):
                    assert set(result) == set(agents)
                if index < len(actions) - 1:
                    assert not any(terminations.values())
                    assert not any(truncations.values())
                    assert env.agents == agents
                    assert all(
                        info["active_agent"] == aec_env.agent_selection
                        for info in infos.values()
                    )

            assert rewards == dict(zip(agents, final_rewards))
            assert terminations == dict.fromkeys(agents, terminated)
            assert truncations == dict.fromkeys(agents, not terminated)
            assert env.agents == aec_env.agents == []
            assert [call.args[0] for call in step.call_args_list] == actions + [
                None,
                None,
            ]

            step.reset_mock()
            for _ in range(2):
                observations, rewards, terminations, truncations, infos = env.step({})
                assert (observations, rewards, terminations, truncations, infos) == (
                    {},
                    {},
                    {},
                    {},
                    {},
                )
                assert env.agents == aec_env.agents == []
            step.assert_not_called()
    finally:
        env.close()


def test_turn_based_reset_reports_active_agent_without_touching_aec_infos():
    aec_env = tictactoe_v4.env()
    env = turn_based_aec_to_parallel(aec_env)
    try:
        _, infos = env.reset(seed=42)
        assert set(infos) == set(env.agents)
        assert all(
            info["active_agent"] == aec_env.agent_selection for info in infos.values()
        )
        # the AEC env's own info dicts must stay untouched
        assert all("active_agent" not in info for info in aec_env.infos.values())

        _, _, _, _, infos = env.step({aec_env.agent_selection: 0})
        assert all(
            info["active_agent"] == aec_env.agent_selection for info in infos.values()
        )
        assert all("active_agent" not in info for info in aec_env.infos.values())
    finally:
        env.close()


@pytest.mark.parametrize("to_aec", [parallel_to_aec, parallel_to_aec_wrapper])
def test_converted_parallel_env_is_unwrapped(to_aec):
    """The original env comes back, so that all agents still act in every step."""
    parallel_env = generated_agents_parallel_v0.parallel_env()
    assert turn_based_aec_to_parallel(to_aec(parallel_env)) is parallel_env


def test_turn_based_agents_is_a_copy_after_step():
    aec_env = tictactoe_v4.env()
    env = turn_based_aec_to_parallel(aec_env)
    try:
        env.reset(seed=42)
        env.step({aec_env.agent_selection: 0})
        agents_after_first_step = env.agents
        snapshot = agents_after_first_step[:]
        assert env.agents is not aec_env.agents

        for action in [3, 1, 4, 2]:
            env.step({aec_env.agent_selection: action})
        assert aec_env.agents == []
        assert agents_after_first_step == snapshot
        assert env.agents is not aec_env.agents
    finally:
        env.close()
