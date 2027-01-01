"""Checks the action masking tutorial's observations and action masks."""

from itertools import product

import numpy as np
from gymnasium.spaces import Dict, MultiBinary, MultiDiscrete
from tutorial3_action_masking import CustomActionMaskedEnvironment


def test_observation_space_contains_observations():
    env = CustomActionMaskedEnvironment()

    for agent in env.possible_agents:
        space = env.observation_space(agent)
        assert isinstance(space, Dict)
        assert space["observation"] == MultiDiscrete([49, 49, 49])
        assert isinstance(space["action_mask"], MultiBinary)
        assert space["action_mask"].shape == (4,)
        assert space["action_mask"].dtype == np.int8

    observations, _ = env.reset(seed=42)
    for agent, obs in observations.items():
        assert obs in env.observation_space(agent), f"{agent} reset obs {obs}"

    for _ in range(100):
        if not env.agents:
            break
        actions = {agent: env.action_space(agent).sample() for agent in env.agents}
        observations, _, _, _, _ = env.step(actions)
        for agent, obs in observations.items():
            assert obs in env.observation_space(agent), f"{agent} step obs {obs}"


def test_guard_mask_only_blocks_walls_and_escape_cell():
    env = CustomActionMaskedEnvironment()
    moves = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    for escape, start, action in product(
        product(range(2, 6), repeat=2), product(range(7), repeat=2), range(4)
    ):
        env.reset()
        env.escape_x, env.escape_y = escape
        env.guard_x, env.guard_y = start
        observations, _, _, _, _ = env.step({"prisoner": 0, "guard": action})
        guard = (env.guard_x, env.guard_y)
        if guard == escape:
            continue

        expected = []
        for dx, dy in moves:
            x, y = guard[0] + dx, guard[1] + dy
            expected.append(0 <= x < 7 and 0 <= y < 7 and (x, y) != escape)
        mask = observations["guard"]["action_mask"]
        assert mask.tolist() == expected, f"guard {guard}, escape {escape}: {mask}"


if __name__ == "__main__":
    test_observation_space_contains_observations()
    test_guard_mask_only_blocks_walls_and_escape_cell()
    print("Observation space and action mask tests passed.")
