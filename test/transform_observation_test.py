import numpy as np
import pytest
from gymnasium.spaces import Box, Discrete

from pettingzoo import make
from pettingzoo.test import api_test, parallel_api_test
from pettingzoo.utils.env import AECEnv
from pettingzoo.wrappers import TransformObservationParallelV1, TransformObservationV1


def test_aec_observe_and_last_use_agent_specific_transforms():
    env = TransformObservationV1(
        make("aec", "classic/rps-v2"),
        lambda obs, space, agent: obs + (space.n if agent == "player_1" else 0),
        lambda space, agent: Discrete(2 * space.n) if agent == "player_1" else space,
    )
    env.reset(seed=0)
    assert env.last()[0] == 3
    assert env.observe("player_1") == 7
    assert env.observation_space("player_0") == Discrete(4)
    assert env.observation_space("player_1") == Discrete(8)
    env.step(0)
    assert env.last()[0] == 7
    assert env.last(observe=False)[0] is None


def test_parallel_reset_and_final_observations():
    env = TransformObservationParallelV1(
        make("parallel", "classic/rps-v2", max_cycles=1),
        lambda obs, space: space.n - 1 - obs,
        lambda space: space,
    )
    obs, infos = env.reset()
    assert obs == {"player_0": 0, "player_1": 0}
    obs, rewards, _, truncations, final_infos = env.step({"player_0": 0, "player_1": 1})
    assert not env.agents
    assert obs == {"player_0": 2, "player_1": 3}
    assert rewards == {"player_0": -1, "player_1": 1}
    assert all(truncations.values())
    assert infos == final_infos == {"player_0": {}, "player_1": {}}


def test_box_inference_handles_decreasing_transform_and_replaced_spaces():
    class DynamicEnv(AECEnv):
        source = Box(-1, 3, (2,), dtype=np.float32)

        def observation_space(self, agent):
            return self.source

        def observe(self, agent):
            return None

    inner = DynamicEnv()
    env = TransformObservationV1(inner, lambda obs, space: -obs.astype(np.float64))
    space = env.observation_space("agent")
    assert space == Box(-3, 1, (2,), dtype=np.float64)
    assert env.observation_space("agent") is space
    assert env.observe("agent") is None
    inner.source = Box(0, 2, (1,), dtype=np.float32)
    assert env.observation_space("agent") == Box(-2, 0, (1,), dtype=np.float64)


def test_discrete_requires_explicit_space():
    with pytest.raises(TypeError, match="change_obs_space_fn"):
        TransformObservationV1(make("aec", "classic/rps-v2"), lambda obs, space: obs)


def test_callback_type_error_is_not_retried():
    calls = []

    def broken(obs, space, agent=None):
        calls.append(agent)
        raise TypeError("bad observation")

    env = TransformObservationV1(
        make("aec", "classic/rps-v2"), broken, lambda space: space
    )
    env.reset()
    with pytest.raises(TypeError, match="bad observation"):
        env.last()
    assert calls == ["player_0"]


@pytest.mark.parametrize(
    "api,wrapper,check",
    [
        ("aec", TransformObservationV1, api_test),
        ("parallel", TransformObservationParallelV1, parallel_api_test),
    ],
)
def test_observation_apis(api, wrapper, check):
    env = wrapper(
        make(api, "classic/rps-v2"),
        lambda obs, space: space.n - 1 - obs,
        lambda space: space,
    )
    check(env, num_cycles=5)
