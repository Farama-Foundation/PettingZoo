import pytest
from gymnasium.spaces import Discrete

from pettingzoo import make
from pettingzoo.test import api_test, parallel_api_test
from pettingzoo.wrappers import TransformActionParallelV2, TransformActionV2


def test_aec_maps_actions_and_skips_dead_steps():
    calls = []

    def transform(action, space, agent):
        calls.append((agent, action, space.n))
        return action + 1

    env = TransformActionV2(
        make("aec", "classic/rps-v2", max_cycles=1),
        transform,
        lambda space: Discrete(space.n - 1),
    )
    env.reset(seed=0)
    assert env.action_space("player_0") == Discrete(2)
    env.step(0)
    env.step(1)
    assert env.last()[0] == 2
    env.step(None)
    assert env.last()[0] == 1
    env.step(None)
    assert calls == [("player_0", 0, 3), ("player_1", 1, 3)]


def test_parallel_uses_agent_ids_and_preserves_input():
    env = TransformActionParallelV2(
        make("parallel", "classic/rps-v2", max_cycles=1),
        lambda action, space, agent: (action + int(agent == "player_1")) % space.n,
        lambda space, agent: Discrete(2) if agent == "player_0" else space,
    )
    env.reset()
    assert env.action_space("player_0") == Discrete(2)
    assert env.action_space("player_1") == Discrete(3)
    actions = {"player_1": 0, "player_0": 0}
    obs, rewards, _, truncations, _ = env.step(actions)
    assert actions == {"player_1": 0, "player_0": 0}
    assert obs == {"player_0": 1, "player_1": 0}
    assert rewards == {"player_0": -1, "player_1": 1}
    assert all(truncations.values())


def test_callback_type_error_is_not_retried():
    calls = []

    def broken(action, space, agent=None):
        calls.append(agent)
        raise TypeError("bad action")

    env = TransformActionV2(make("aec", "classic/rps-v2"), broken, lambda space: space)
    env.reset()
    with pytest.raises(TypeError, match="bad action"):
        env.step(0)
    assert calls == ["player_0"]


def test_invalid_space():
    with pytest.raises(TypeError, match="change_space_fn"):
        TransformActionV2(make("aec", "classic/rps-v2"), lambda a, s: a, lambda s: None)


@pytest.mark.parametrize(
    "api,wrapper,check",
    [
        ("aec", TransformActionV2, api_test),
        ("parallel", TransformActionParallelV2, parallel_api_test),
    ],
)
def test_action_apis(api, wrapper, check):
    env = wrapper(
        make(api, "classic/rps-v2"),
        lambda action, space: space.n - 1 - action,
        lambda space: space,
    )
    check(env, num_cycles=5)


def test_action_space_refreshes_when_source_changes(monkeypatch):
    inner = make("parallel", "classic/rps-v2")
    env = TransformActionParallelV2(inner, lambda a, s: a, lambda s: Discrete(s.n - 1))
    space = env.action_space("player_0")
    assert env.action_space("player_0") is space
    replacement = Discrete(5)
    monkeypatch.setattr(inner, "action_space", lambda agent: replacement)
    assert env.action_space("player_0") == Discrete(4)
