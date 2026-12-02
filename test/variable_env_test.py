from __future__ import annotations

import warnings

import numpy as np
import pytest
from gymnasium import spaces

from pettingzoo.test import api_test, parallel_api_test, seed_test
from pettingzoo.test.example_envs import (
    generated_agents_env_action_mask_obs_v0,
    generated_agents_env_cust_agentid_v0,
    generated_agents_env_v0,
    generated_agents_parallel_cust_agentid_v0,
    generated_agents_parallel_v0,
)
from pettingzoo.test.seed_test import (
    check_environment_deterministic_parallel,
    parallel_seed_test,
)
from pettingzoo.utils.conversions import aec_to_parallel, parallel_to_aec
from pettingzoo.utils.wrappers import BaseWrapper


def test_generated_agents_aec():
    # check that AEC env passes API test and produces deterministic behavior
    api_test(generated_agents_env_v0.env())
    seed_test(generated_agents_env_v0.env)
    # check that AEC env using a non-string agentID passes API test and produces deterministic behavior
    api_test(generated_agents_env_cust_agentid_v0.env())
    seed_test(generated_agents_env_cust_agentid_v0.env)


def test_generated_agents_parallel():
    # check that parallel env passes API test and produces deterministic behavior
    parallel_api_test(generated_agents_parallel_v0.parallel_env())
    parallel_seed_test(generated_agents_parallel_v0.parallel_env)
    # check that parallel env using a non-string agentID passes API test and produces deterministic behavior
    parallel_api_test(generated_agents_parallel_cust_agentid_v0.parallel_env())
    parallel_seed_test(generated_agents_parallel_cust_agentid_v0.parallel_env)


def test_generated_agents_parallel_to_aec():
    # check that converting parallel env to aec passes API test and produces deterministic behavior
    # we don't do this test for aec_to_parallel because generated_agents_env_v0.env() is not parallelizable
    api_test(parallel_to_aec(generated_agents_parallel_v0.parallel_env()))
    seed_test(lambda: parallel_to_aec(generated_agents_parallel_v0.parallel_env()))

    api_test(parallel_to_aec(generated_agents_parallel_cust_agentid_v0.parallel_env()))
    seed_test(
        lambda: parallel_to_aec(
            generated_agents_parallel_cust_agentid_v0.parallel_env()
        )
    )


def test_dict_obs_space_no_spurious_api_warnings():
    # A Dict observation space with an "observation" key (and a Discrete action
    # space) is a valid, common pattern. api_test should not warn that the
    # observation "is not a NumPy array" or that the observation space "probably
    # should be" Box/Discrete for such environments. See issue #1211.
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        api_test(generated_agents_env_action_mask_obs_v0.env())
    msgs = [str(w.message) for w in caught]
    assert not any("Observation is not a NumPy array" in m for m in msgs)
    assert not any(
        "Observation space" in m
        and "probably should be gymnasium.spaces.box or gymnasium.spaces.discrete" in m
        for m in msgs
    )


class FixedObservationWrapper(BaseWrapper):
    def __init__(self, observation_space, observation):
        super().__init__(generated_agents_env_v0.env())
        self.fixed_space = observation_space
        self.fixed_observation = observation

    def observation_space(self, agent):
        return self.fixed_space

    def observe(self, agent):
        return self.fixed_observation


def test_api_accepts_python_int_observation():
    space = spaces.Discrete(3)
    api_test(FixedObservationWrapper(space, 1), num_cycles=8)


@pytest.mark.parametrize("position", [(1, 2), [1, 2]], ids=["tuple", "list"])
def test_api_accepts_nested_tuple_observation(position):
    position_space = spaces.Tuple((spaces.Discrete(3), spaces.Discrete(4)))
    space = spaces.Dict({"observation": spaces.Dict({"position": position_space})})
    observation = {"observation": {"position": position}}
    assert space.contains(observation)
    api_test(FixedObservationWrapper(space, observation), num_cycles=8)


@pytest.mark.parametrize("in_tuple", [False, True], ids=["dict", "tuple"])
def test_api_rejects_observation_array_dtype_mismatch(in_tuple):
    value_space = spaces.Box(0, 1, shape=(1,), dtype=np.float64)
    value = np.array([0.5], dtype=np.float32)
    if in_tuple:
        value_space = spaces.Tuple((value_space,))
        value = [value]
    space = spaces.Dict({"observation": spaces.Dict({"value": value_space})})
    observation = {"observation": {"value": value}}
    assert space.contains(observation)
    with pytest.raises(AssertionError, match=r"dtype for observation .* is float32"):
        api_test(FixedObservationWrapper(space, observation), num_cycles=8)


def test_api_rejects_out_of_bounds_python_int():
    with pytest.raises(AssertionError, match="Out of bounds observation"):
        api_test(FixedObservationWrapper(spaces.Discrete(3), 3), num_cycles=8)


def test_double_conversion_equals():
    # tests that double wrapping results in the same environment
    # we don't do this test for aec_to_parallel because generated_agents_env_v0.env() is not parallelizable
    env1 = generated_agents_parallel_v0.parallel_env()
    env2 = aec_to_parallel(parallel_to_aec(generated_agents_parallel_v0.parallel_env()))
    assert type(env1) is type(env2), (
        f"Unequal types when double wrapped: {type(env1)} != {type(env2)}"
    )
    check_environment_deterministic_parallel(env1, env2, 500)
