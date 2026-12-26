from __future__ import annotations

import pytest
from gymnasium.spaces import Discrete

from docs.code_examples import aec_rps, parallel_rps
from pettingzoo.test import api_test, parallel_api_test


def test_rps_aec_example():
    api_test(aec_rps.raw_env(), 100)
    api_test(aec_rps.env(), 100)


def test_rps_parallel_example():
    print(type(parallel_rps.raw_env()))
    print(type(parallel_rps.raw_env().env))
    parallel_api_test(parallel_rps.parallel_env(), 100)
    api_test(parallel_rps.raw_env(), 100)
    api_test(parallel_rps.env(), 100)


@pytest.mark.parametrize("env_fn", [aec_rps.raw_env, parallel_rps.parallel_env])
def test_rps_action_space_seeding(env_fn):
    env = env_fn()
    env.reset()
    agent = env.agents[0]
    space = env.action_space(agent)
    assert space.contains(space.sample())

    for seed in (42, 42, 0):
        env.reset(seed=seed)
        assert env.action_space(agent) is space
        expected = Discrete(3, seed=seed)
        for _ in range(10):
            assert space.sample() == expected.sample()
    env.close()
