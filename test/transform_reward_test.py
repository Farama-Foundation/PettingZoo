import pytest

from pettingzoo import make
from pettingzoo.test import api_test, parallel_api_test
from pettingzoo.wrappers import (
    ClipRewardV1,
    TransformRewardParallelV1,
    TransformRewardV1,
)


def test_aec_transforms_each_turn_before_accumulating():
    inner = make("aec", "classic/rps-v2")
    env = TransformRewardV1(inner, change_reward_fn=lambda reward: reward + 2)
    env.reset(seed=0)
    assert env.last()[1] == 2
    env.step(0)  # Rock
    assert env.last()[1] == 4  # Reset plus the first turn's zero reward.
    env.step(1)  # Paper
    assert inner.rewards == {"player_0": -1, "player_1": 1}
    assert env.rewards == {"player_0": 1, "player_1": 3}
    assert env.last()[1] == 3
    env.step(0)
    assert env.last()[1] == 5
    env.reset()
    assert env.last()[1] == 2


def test_aec_composes_with_clipping_and_handles_dead_steps():
    inner = ClipRewardV1(make("aec", "classic/rps-v2", max_cycles=1), -0.5, 0.5)
    env = TransformRewardV1(inner, abs)
    env.reset()
    env.step(0)
    env.step(1)
    assert env.last()[1] == 0.5
    env.step(None)
    assert env.last()[1] == 0.5
    assert set(env.rewards) == {"player_1"}
    env.step(None)
    assert env.rewards == {}


def test_parallel_transforms_final_rewards():
    env = TransformRewardParallelV1(
        make("parallel", "classic/rps-v2", max_cycles=1), lambda reward: 3 * reward
    )
    env.reset(seed=0)
    observations, rewards, terminations, truncations, infos = env.step(
        {"player_0": 0, "player_1": 1}
    )
    assert not env.agents
    assert rewards == {"player_0": -3, "player_1": 3}
    assert observations == {"player_0": 1, "player_1": 0}
    assert not any(terminations.values())
    assert all(truncations.values())
    assert infos == {"player_0": {}, "player_1": {}}


@pytest.mark.parametrize(
    "api,wrapper", [("aec", TransformRewardV1), ("parallel", TransformRewardParallelV1)]
)
def test_requires_callable(api, wrapper):
    with pytest.raises(TypeError, match="callable"):
        wrapper(make(api, "classic/rps-v2"), None)


def test_reward_wrapper_apis():
    api_test(TransformRewardV1(make("aec", "classic/rps-v2"), abs), num_cycles=5)
    parallel_api_test(
        TransformRewardParallelV1(make("parallel", "classic/rps-v2"), abs),
        num_cycles=5,
    )
