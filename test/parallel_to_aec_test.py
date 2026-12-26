import numpy as np

from pettingzoo import make
from pettingzoo.utils.conversions import parallel_to_aec
from pettingzoo.utils.wrappers import BaseParallelWrapper


def test_parallel_to_aec_preserves_actions_when_reusing_a_buffer():
    # Without a Parallel wrapper, parallel_to_aec returns the original AEC game.
    game = make("parallel", "classic/rps-v2", max_cycles=1)
    env = parallel_to_aec(BaseParallelWrapper(game))
    try:
        env.reset(seed=42)
        action = np.array(0)  # rock
        env.step(action)
        action[...] = 1  # reuse the policy output buffer for paper
        env.step(action)

        outcomes = {}
        for agent in env.agent_iter():
            opponent_move, reward, _, truncated, _ = env.last()
            assert truncated
            outcomes[agent] = (opponent_move, reward)
            env.step(None)
        assert outcomes == {"player_0": (1, -1), "player_1": (0, 1)}
    finally:
        env.close()
