from __future__ import annotations

import warnings
from typing import Any

from pettingzoo.test.api_test import missing_attr_warning
from pettingzoo.utils.conversions import (
    aec_to_parallel_wrapper,
    parallel_to_aec_wrapper,
    turn_based_aec_to_parallel_wrapper,
)
from pettingzoo.utils.env import ActionType, AgentID, ObsType, ParallelEnv
from pettingzoo.utils.wrappers import BaseWrapper


def sample_action(
    env: ParallelEnv[AgentID, ObsType, ActionType],
    obs: dict[AgentID, ObsType],
    agent: AgentID,
    infos: dict[AgentID, dict[str, Any]] | None = None,
) -> ActionType:
    """Sample an action using an observation mask, then an info mask if present."""
    agent_obs = obs[agent]
    if isinstance(agent_obs, dict) and "action_mask" in agent_obs:
        return env.action_space(agent).sample(mask=agent_obs["action_mask"])
    if infos is not None and "action_mask" in infos.get(agent, {}):
        return env.action_space(agent).sample(mask=infos[agent]["action_mask"])
    return env.action_space(agent).sample()


def parallel_api_test(par_env: ParallelEnv, num_cycles=1000):
    par_env.max_cycles = num_cycles

    if not hasattr(par_env, "possible_agents"):
        warnings.warn(missing_attr_warning.format(name="possible_agents"))

    assert not isinstance(par_env.unwrapped, aec_to_parallel_wrapper)
    assert not isinstance(par_env.unwrapped, parallel_to_aec_wrapper)
    assert not isinstance(par_env.unwrapped, turn_based_aec_to_parallel_wrapper)
    assert not isinstance(par_env.unwrapped, BaseWrapper)

    # checks that reset takes arguments seed and options
    obs, _ = par_env.reset(seed=0, options={"options": 1})
    for agent in par_env.agents:
        assert par_env.observation_space(agent).contains(obs[agent]), (
            f"Observation for agent {agent!r} is not contained in its observation space after reset()"
        )

    MAX_RESETS = 2
    for _ in range(MAX_RESETS):
        obs, infos = par_env.reset()

        assert isinstance(obs, dict)
        assert isinstance(infos, dict)
        # Note: obs and info dicts must contain all AgentIDs, but can also have other additional keys (e.g., "common")
        assert set(par_env.agents).issubset(set(obs.keys()))
        assert set(par_env.agents).issubset(set(infos.keys()))
        for agent in par_env.agents:
            assert par_env.observation_space(agent).contains(obs[agent]), (
                f"Observation for agent {agent!r} is not contained in its observation space after reset()"
            )
        terminated = dict.fromkeys(par_env.agents, False)
        truncated = dict.fromkeys(par_env.agents, False)
        live_agents = set(par_env.agents[:])
        has_finished = set()
        for _ in range(num_cycles):
            actions = {
                agent: sample_action(par_env, obs, agent, infos)
                for agent in par_env.agents
                if (
                    (agent in terminated and not terminated[agent])
                    or (agent in truncated and not truncated[agent])
                )
            }
            obs, rew, terminated, truncated, infos = par_env.step(actions)
            for agent in par_env.agents:
                assert agent not in has_finished, "agent cannot be revived once dead"

                if agent not in live_agents:
                    live_agents.add(agent)

            assert isinstance(obs, dict)
            assert isinstance(rew, dict)
            assert isinstance(terminated, dict)
            assert isinstance(truncated, dict)
            assert isinstance(infos, dict)

            keys = ["observation", "reward", "terminated", "truncated", "info"]
            vals = [obs, rew, terminated, truncated, infos]
            for k, v in zip(keys, vals):
                key_set = set(v.keys())
                if key_set == live_agents:
                    continue
                if len(key_set) < len(live_agents):
                    warnings.warn(f"Live agent was not given {k}")
                else:
                    warnings.warn(f"Agent was given {k} but was dead last turn")

            has_finished |= {
                agent for agent in live_agents if terminated[agent] or truncated[agent]
            }

            if hasattr(par_env, "possible_agents"):
                assert set(par_env.agents).issubset(set(par_env.possible_agents)), (
                    "possible_agents defined but does not contain all agents"
                )

                if not par_env.agents and has_finished != set(par_env.possible_agents):
                    warnings.warn(
                        "No agents present but not all possible_agents are terminated or truncated"
                    )
            elif not par_env.agents:
                warnings.warn("No agents present")

            for agent in par_env.agents:
                # Missing observations are reported by the key checks above.
                if agent in obs:
                    assert par_env.observation_space(agent).contains(obs[agent]), (
                        f"Observation for agent {agent!r} is not contained in its observation space after step()"
                    )
                assert par_env.observation_space(agent) is par_env.observation_space(
                    agent
                ), (
                    "observation_space should return the exact same space object (not a copy) for an agent. Consider decorating your observation_space(self, agent) method with @functools.lru_cache(maxsize=None)"
                )
                assert par_env.action_space(agent) is par_env.action_space(agent), (
                    "action_space should return the exact same space object (not a copy) for an agent (ensures that action space seeding works as expected). Consider decorating your action_space(self, agent) method with @functools.lru_cache(maxsize=None)"
                )

            agents_to_remove = {
                agent for agent in live_agents if terminated[agent] or truncated[agent]
            }
            live_agents -= agents_to_remove

            assert set(par_env.agents) == live_agents, (
                f"{par_env.agents} != {live_agents}"
            )

            if len(live_agents) == 0:
                break
    print("Passed Parallel API test")
