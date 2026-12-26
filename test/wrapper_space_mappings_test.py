"""Compatibility with callers that still read the space dictionaries."""

import numpy as np
import pytest
from gymnasium.spaces import Box

from pettingzoo import AECEnv, ParallelEnv, wrappers


class Spaces:
    possible_agents = ["player"]

    def __init__(self):
        self.observation_spaces = {
            "player": Box(0, 255, shape=(3, 4, 3), dtype=np.uint8)
        }
        self.action_spaces = {"player": Box(-1, 1, shape=(2,), dtype=np.float32)}

    def observation_space(self, agent):
        return self.observation_spaces[agent]

    def action_space(self, agent):
        return self.action_spaces[agent]


class AECSpaces(Spaces, AECEnv):
    pass


class ParallelSpaces(Spaces, ParallelEnv):
    pass


@pytest.mark.parametrize("parallel", [False, True])
def test_nested_space_mappings(parallel):
    if parallel:
        base = ParallelSpaces()
        env = wrappers.ColorReductionObservationParallelV1(base)
        env = wrappers.ScaleActionParallelV1(env, 2.0)
        env = wrappers.FlattenObservationParallelV1(env)
    else:
        base = AECSpaces()
        env = wrappers.ColorReductionObservationV1(base)
        env = wrappers.ScaleActionV1(env, 2.0)
        env = wrappers.FlattenObservationV1(env)

    assert env.observation_spaces["player"] is env.observation_space("player")
    assert env.observation_spaces["player"].shape == (12,)
    assert env.action_spaces["player"] is env.action_space("player")
    assert np.all(env.action_spaces["player"].high == 2)
    assert base.observation_spaces["player"].shape == (3, 4, 3)
    assert np.all(base.action_spaces["player"].high == 1)


@pytest.mark.parametrize("base", [AECSpaces, ParallelSpaces])
def test_frame_stack_preserves_optional_mappings(base):
    inner = base()
    env = wrappers.FrameStackV3(inner, 2)
    assert env.observation_spaces["player"].shape == (3, 4, 6)
    assert env.action_spaces is inner.action_spaces
    del inner.observation_spaces
    assert not hasattr(env, "observation_spaces")


def test_custom_wrapper_can_read_inner_space_mapping():
    class CustomWrapper(wrappers.BaseWrapper):
        def observation_space(self, agent):
            return self.observation_spaces[agent]

    base = AECSpaces()
    assert CustomWrapper(base).observation_space("player") is base.observation_space(
        "player"
    )


def test_black_death_mapping_uses_the_advertised_bounds():
    inner = ParallelSpaces()
    inner.observation_spaces["player"] = Box(1, 2, shape=(3,), dtype=np.float32)
    env = wrappers.BlackDeathParallelV4(inner)
    assert env.observation_spaces["player"] is env.observation_space("player")
    assert np.all(inner.observation_spaces["player"].low == 1)
