"""Regression tests for env.agents cleanup when the environment is done.

See https://github.com/Farama-Foundation/PettingZoo/issues/1244

Environments are expected to keep a terminated/truncated agent in ``env.agents``
until it takes a final vacuous ``step(None)``, and to drop it during that step
(this is what ``AECEnv._was_dead_step`` does). Only after those steps is
``env.agents`` empty. ``api_test`` enforces the convention for every
environment; these tests pin down the resulting timing on a few concrete ones.
"""

from __future__ import annotations

import pytest

from pettingzoo.classic import connect_four_v4, go_v7, rps_v2, tictactoe_v4


@pytest.mark.parametrize(
    "env_fn",
    [connect_four_v4.env, tictactoe_v4.env, rps_v2.env],
    ids=["connect_four", "tictactoe", "rps"],
)
def test_agents_empty_only_after_dead_steps(env_fn):
    """Agents remain listed when termination is first observed, then clear."""
    env = env_fn()
    env.reset(seed=42)

    saw_live_agent_terminated = False
    steps = 0
    max_steps = 500

    for agent in env.agent_iter():
        steps += 1
        assert steps <= max_steps, "episode did not finish"

        observation, reward, termination, truncation, info = env.last()
        done = termination or truncation

        if done:
            # Convention from the docs / issue #1244: agent is still present
            # when last() first reports termination/truncation.
            assert agent in env.agents, (
                "terminated agent must still be in env.agents before step(None)"
            )
            if len(env.agents) > 1 or not saw_live_agent_terminated:
                # At least once, termination is observed while agents remain.
                saw_live_agent_terminated = True
            action = None
        else:
            if isinstance(observation, dict) and "action_mask" in observation:
                action = env.action_space(agent).sample(observation["action_mask"])
            else:
                action = env.action_space(agent).sample()

        env.step(action)

        if done:
            # After the vacuous step, the agent that just acted is gone.
            assert agent not in env.agents, (
                "agent must be removed from env.agents after step(None)"
            )

    assert saw_live_agent_terminated, (
        "never observed a terminated agent still in agents"
    )
    assert not env.agents, "env.agents must be empty once the episode is fully done"
    assert env.num_agents == 0
    env.close()


def test_connect_four_user_mischeck_timing():
    """Reproduce the exact mistaken check from issue #1244.

    Checking ``not env.agents`` immediately when last() reports done is wrong;
    checking after the full agent_iter loop is correct.
    """
    env = connect_four_v4.env()
    env.reset(seed=42)

    mistaken_check_would_have_failed = False

    for agent in env.agent_iter():
        obs, _, termination, truncation, _ = env.last()

        if termination or truncation:
            if len(env.agents) > 0:
                mistaken_check_would_have_failed = True
            action = None
        else:
            mask = obs["action_mask"]
            action = env.action_space(agent).sample(mask)

        env.step(action)

    assert mistaken_check_would_have_failed, (
        "expected the premature not-env.agents check to fail mid-episode"
    )
    assert not env.agents
    env.close()


@pytest.mark.parametrize(
    "env_fn,moves",
    [
        (connect_four_v4.env, [0, 1, 0, 1, 0, 1, 0]),
        (tictactoe_v4.env, [0, 3, 1, 4, 2]),
        # Both players pass on the default 19x19 board
        (go_v7.env, [361, 361]),
    ],
    ids=["connect_four", "tictactoe", "go"],
)
def test_action_masks_after_win(env_fn, moves):
    env = env_fn()
    try:
        env.reset(seed=42)
        for move in moves:
            observation, _, terminated, truncated, _ = env.last()
            assert not (terminated or truncated)
            assert observation["action_mask"][move]
            env.step(move)

        for _ in env.possible_agents:
            observation, _, terminated, truncated, _ = env.last()
            assert terminated and not truncated
            assert not observation["action_mask"].any()
            env.step(None)

        assert not env.agents
        for agent in env.possible_agents:
            assert not env.observe(agent)["action_mask"].any()
    finally:
        env.close()
