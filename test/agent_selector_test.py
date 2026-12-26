import numpy as np
import pytest

from pettingzoo.butterfly import cooperative_pong_v7
from pettingzoo.classic import connect_four_v4, rps_v2, tictactoe_v4
from pettingzoo.test.example_envs import generated_agents_env_v0
from pettingzoo.utils import AECEnv, AgentSelector


def test_reset_rewinds_to_first_agent():
    selector = AgentSelector(["a", "b", "c"])
    assert selector.reset() == "a"
    assert selector.next() == "b"
    assert selector.next() == "c"

    assert selector.reset() == "a"
    assert selector.next() == "b"


def test_reset_after_partial_dead_step_restores_every_agent():
    """The case reported in #1229 and checked in #1332.

    Resetting while one agent has already been dead stepped out of .agents must
    bring both agents back into the cycle.
    """
    env = tictactoe_v4.env()
    env.reset(seed=0)
    unwrapped = env.unwrapped

    env.step(0)  # player_1 plays a legal move
    env.step(0)  # player_2 plays an illegal one, terminating both
    env.step(None)  # dead step only player_1, so .agents is short

    assert unwrapped.agents == ["player_2"]

    env.reset(seed=0)

    assert unwrapped.agents == ["player_1", "player_2"]
    assert unwrapped._agent_selector.agent_order == ["player_1", "player_2"]
    assert env.agent_selection == "player_1"


def _play_episode(env, seed):
    env.reset(seed=seed)
    for agent in env.agent_iter(10_000):
        obs, _, termination, truncation, info = env.last()
        if termination or truncation:
            action = None
        else:
            mask = None
            if isinstance(obs, dict):
                mask = obs.get("action_mask")
            mask = info.get("action_mask", mask)
            if mask is not None:
                mask = np.asarray(mask, dtype=np.int8)
            action = env.action_space(agent).sample(mask)
        env.step(action)
    assert not env.agents


@pytest.mark.parametrize(
    "make_env",
    [
        tictactoe_v4.env,
        connect_four_v4.env,
        lambda: rps_v2.env(num_actions=3, max_cycles=5),
        # builds its selector once in __init__ and only calls reset() on it
        lambda: cooperative_pong_v7.env(max_cycles=50),
    ],
    ids=["tictactoe", "connect_four", "rps", "cooperative_pong"],
)
def test_reset_after_finished_episode_restores_the_cycle(make_env):
    env = make_env()

    for seed in range(3):
        _play_episode(env, seed)

        env.reset(seed=seed)
        unwrapped = env.unwrapped
        assert unwrapped.agents == unwrapped.possible_agents
        assert list(unwrapped._agent_selector.agent_order) == unwrapped.agents
        assert env.agent_selection == unwrapped.agents[0]


def test_reinit_copies_the_order():
    """The selector owns its order; mutating the caller's list must not move it."""
    agents = ["player_1", "player_2"]
    selector = AgentSelector(agents)

    agents.remove("player_1")

    assert selector.agent_order == ["player_1", "player_2"]
    assert selector.reset() == "player_1"


def test_add_and_remove_agent():
    selector = AgentSelector(["a", "b"])
    selector.add_agent("c")
    assert selector.agent_order == ["a", "b", "c"]

    selector.remove_agent("b")
    assert selector.agent_order == ["a", "c"]


@pytest.mark.parametrize(
    ("turns", "removed", "expected"),
    [
        (1, "a", ["b", "c", "b"]),  # current agent
        (2, "b", ["c", "a", "c"]),
        (3, "c", ["a", "b", "a"]),  # current agent, last in the order
        (2, "a", ["c", "b", "c"]),  # earlier agent
        (3, "a", ["b", "c", "b"]),  # earlier agent, next turn wraps around
        (1, "b", ["c", "a", "c"]),  # agent that was up next
        (2, "c", ["a", "b", "a"]),  # agent that was up next, last in the order
        (1, "c", ["b", "a", "b"]),  # last agent, before its turn
    ],
)
def test_remove_agent_keeps_the_turn_order(turns, removed, expected):
    selector = AgentSelector(["a", "b", "c"])
    selector.reset()
    for _ in range(turns - 1):
        selector.next()

    selector.remove_agent(removed)

    assert [selector.next() for _ in range(3)] == expected


def test_dead_step_keeps_the_turn_order():
    """An elimination must not skip or repeat a survivor."""

    class EliminationEnv(AECEnv):
        metadata = {"name": "elimination"}

        def __init__(self):
            self.possible_agents = ["a", "b", "c"]

        def reset(self, seed=None, options=None):
            self.agents = self.possible_agents[:]
            self.rewards = dict.fromkeys(self.agents, 0)
            self._cumulative_rewards = dict.fromkeys(self.agents, 0)
            self.terminations = dict.fromkeys(self.agents, False)
            self.truncations = dict.fromkeys(self.agents, False)
            self.infos = {agent: {} for agent in self.agents}
            self._agent_selector = AgentSelector(self.agents)
            self.agent_selection = self._agent_selector.reset()

        def step(self, action):
            if self.terminations[self.agent_selection]:
                self._was_dead_step(action)
                return
            if action == "die":
                self.terminations[self.agent_selection] = True
            self.agent_selection = self._agent_selector.next()
            self._deads_step_first()

    env = EliminationEnv()
    env.reset()
    env.step("die")
    assert env.agent_selection == "a"
    env.step(None)

    turns = []
    for _ in range(4):
        turns.append(env.agent_selection)
        env.step("live")
    assert turns == ["b", "c", "b", "c"]


def test_remove_absent_agent_raises():
    """remove_agent follows list.remove rather than failing quietly."""
    selector = AgentSelector(["a", "b"])
    with pytest.raises(ValueError):
        selector.remove_agent("not_an_agent")
    assert selector.agent_order == ["a", "b"]


def test_add_duplicate_agent_raises():
    """Duplicates would break remove_agent and the is_first/is_last checks."""
    selector = AgentSelector(["a", "b"])
    with pytest.raises(ValueError):
        selector.add_agent("a")
    assert selector.agent_order == ["a", "b"]


def test_reset_restores_order_after_removals():
    """reset() undoes mid-episode remove_agent calls.

    Envs such as mpe2 only call ``_agent_selector.reset()`` on env reset and
    never reinit. After every agent has been dead-stepped out, that reset must
    still put the original cycle back — not reinit an empty list.
    """
    selector = AgentSelector(["speaker_0", "listener_0"])
    selector.reset()
    selector.remove_agent("speaker_0")
    selector.remove_agent("listener_0")

    assert selector.agent_order == []

    assert selector.reset() == "speaker_0"
    assert selector.agent_order == ["speaker_0", "listener_0"]
    assert selector.next() == "listener_0"


def test_reset_drops_episode_local_additions():
    """add_agent is episode-local; reset restores the last reinit order."""
    selector = AgentSelector(["a", "b"])
    selector.add_agent("c")
    assert selector.agent_order == ["a", "b", "c"]

    assert selector.reset() == "a"
    assert selector.agent_order == ["a", "b"]


def test_reinit_updates_what_reset_restores():
    selector = AgentSelector(["a", "b"])
    selector.reinit(["x", "y", "z"])
    selector.remove_agent("y")

    assert selector.reset() == "x"
    assert selector.agent_order == ["x", "y", "z"]


def test_dead_step_removes_agent_from_the_cycle():
    """_was_dead_step() keeps the selector in sync when it drops an agent."""
    env = tictactoe_v4.env()
    env.reset(seed=0)
    unwrapped = env.unwrapped

    # An illegal move terminates both players, so both get dead-stepped out.
    env.step(0)
    env.step(0)

    dead = env.agent_selection
    env.step(None)

    assert dead not in unwrapped.agents
    assert dead not in unwrapped._agent_selector.agent_order


def test_agents_added_mid_episode_join_the_cycle():
    """Dynamic-agent envs register new agents with the selector explicitly."""
    env = generated_agents_env_v0.raw_env()
    env.reset(seed=0)

    agent = env.add_agent(env.types[0])

    assert agent in env.agents
    assert agent in env._agent_selector.agent_order


def test_selector_order_does_not_leak_across_resets():
    env = generated_agents_env_v0.raw_env()
    env.reset(seed=0)
    first = list(env._agent_selector.agent_order)

    env.reset(seed=0)

    assert env._agent_selector.agent_order == first
    assert env._agent_selector.agent_order == env.agents


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_generated_agents_env_cycles_cleanly(seed):
    """The selector and .agents stay consistent through a full dynamic episode."""
    env = generated_agents_env_v0.env()
    env.reset(seed=seed)

    for agent in env.agent_iter(200):
        _, _, termination, truncation, _ = env.last()
        action = None if termination or truncation else env.action_space(agent).sample()
        env.step(action)

    assert env.unwrapped._agent_selector.agent_order == env.unwrapped.agents
