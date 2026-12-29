from __future__ import annotations

import numpy as np
import pytest
from gymnasium import spaces

from pettingzoo import AECEnv, ParallelEnv
from pettingzoo.butterfly import pistonball_v7
from pettingzoo.classic import texas_holdem_no_limit_v7, tictactoe_v4
from pettingzoo.test import api_test
from pettingzoo.utils.conversions import (
    aec_to_parallel,
    aec_to_parallel_wrapper,
    parallel_to_aec,
    parallel_to_aec_wrapper,
    turn_based_aec_to_parallel,
    turn_based_aec_to_parallel_wrapper,
)
from pettingzoo.utils.wrappers import (
    BaseParallelWrapper,
    BaseWrapper,
    CaptureStdoutWrapper,
    MultiEpisodeEnv,
    MultiEpisodeParallelEnv,
    TerminateIllegalWrapper,
)


@pytest.mark.parametrize(("num_episodes"), [1, 2, 3, 4, 5, 6])
def test_multi_episode_env_wrapper(num_episodes: int) -> None:
    """test_multi_episode_env_wrapper.

    The number of steps per environment are dictated by the seeding of the action space, not the environment.

    Args:
        num_episodes: number of episodes to run the MultiEpisodeEnv
    """
    env = texas_holdem_no_limit_v7.env(num_players=3)
    env = MultiEpisodeEnv(env, num_episodes=num_episodes)
    env.reset(seed=42)

    steps = 0
    for agent in env.agent_iter():
        steps += 1
        obs, rew, term, trunc, info = env.last()

        if term or trunc:
            action = None
        else:
            action_space = env.action_space(agent)
            action_space.seed(0)
            action = action_space.sample(mask=obs["action_mask"])

        env.step(action)

    env.close()

    assert steps == num_episodes * 6, (
        f"Expected to have 6 steps per episode, got {steps / num_episodes}."
    )


@pytest.mark.parametrize(("num_episodes"), [1, 2, 3, 4, 5, 6])
def test_multi_episode_parallel_env_wrapper(num_episodes) -> None:
    """test_multi_episode_parallel_env_wrapper.

    The default action for this test is to move all pistons down. This results in an episode length of 125.

    Args:
        num_episodes: number of episodes to run the MultiEpisodeEnv
    """
    env = pistonball_v7.parallel_env()
    env = MultiEpisodeParallelEnv(env, num_episodes=num_episodes)
    _ = env.reset(seed=42)

    steps = 0
    while env.agents:
        steps += 1
        # this is where you would insert your policy
        actions = {agent: env.action_space(agent).low for agent in env.agents}

        _ = env.step(actions)

    env.close()

    assert steps == num_episodes * 125, (
        f"Expected to have 125 steps per episode, got {steps / num_episodes}."
    )


def test_multi_episode_env_marks_every_agent_truncated_at_episode_limit() -> None:
    """Once num_episodes elapses, every possible agent should be truncations=True.

    self.env.agents is already empty by the time the wrapper reacts to the
    final episode ending, so the dict it builds has to come from
    possible_agents, not agents, or every agent is silently left
    truncations=False.
    """
    env = texas_holdem_no_limit_v7.env(num_players=3)
    possible_agents = list(env.possible_agents)
    env = MultiEpisodeEnv(env, num_episodes=1)
    env.reset(seed=42)

    for agent in env.agent_iter():
        obs, rew, term, trunc, info = env.last()
        if term or trunc:
            action = None
        else:
            action_space = env.action_space(agent)
            action_space.seed(0)
            action = action_space.sample(mask=obs["action_mask"])
        env.step(action)

    env.close()

    truncations = env.unwrapped.truncations
    assert set(truncations) == set(possible_agents)
    assert all(truncations.values()), (
        f"expected every agent truncated at the episode limit, got {truncations}"
    )


@pytest.mark.parametrize("num_episodes", [0, -1, -100])
def test_multi_episode_env_rejects_non_positive_num_episodes(num_episodes: int) -> None:
    """A wrapper asked for zero or fewer episodes still runs exactly one.

    ``_episodes_elapsed`` starts at one, so the comparison against
    ``num_episodes`` is already satisfied at the first episode boundary and the
    request is silently ignored instead of reported.

    Args:
        num_episodes: a value that cannot describe a number of episodes
    """
    with pytest.raises(ValueError, match="must be at least 1"):
        MultiEpisodeEnv(tictactoe_v4.env(), num_episodes=num_episodes)

    with pytest.raises(ValueError, match="must be at least 1"):
        MultiEpisodeParallelEnv(pistonball_v7.parallel_env(), num_episodes=num_episodes)


def _do_game(env: TerminateIllegalWrapper, seed: int) -> None:
    """Run a single game with reproducible random moves."""
    assert isinstance(env, TerminateIllegalWrapper), (
        "test_terminate_illegal must use TerminateIllegalWrapper"
    )
    env.reset(seed)
    for agent in env.agents:
        # make the random moves reproducible
        env.action_space(agent).seed(seed)

    for agent in env.agent_iter():
        _, _, termination, truncation, _ = env.last()

        if termination or truncation:
            env.step(None)
        else:
            action = env.action_space(agent).sample()
            env.step(action)


def test_terminate_illegal() -> None:
    """Test for a problem with terminate illegal wrapper.

    The problem is that env variables, including agent_selection, are set by
    calls from TerminateIllegalWrapper to env functions. However, they are
    called by the wrapper object, not the env so they are set in the wrapper
    object rather than the base env object. When the code later tries to run,
    the values get updated in the env code, but the wrapper pulls it's own
    values that shadow them.

    The test here confirms that is fixed.
    """
    # not using env() because we need to ensure that the env is
    # wrapped by TerminateIllegalWrapper
    raw_env = tictactoe_v4.raw_env()
    env = TerminateIllegalWrapper(raw_env, illegal_reward=-1)

    _do_game(env, 42)
    # bug is triggered by a corrupted state after a game is terminated
    # due to an illegal move. So we need to run the game twice to
    # see the effect.
    _do_game(env, 42)

    # get a list of what all the agent_selection values in the wrapper stack
    unwrapped = env
    agent_selections = []
    while unwrapped != env.unwrapped:
        # the actual value for this wrapper (or None if no value)
        agent_selections.append(unwrapped.__dict__.get("agent_selection", None))
        assert isinstance(unwrapped, BaseWrapper)
        unwrapped = unwrapped.env

    # last one from the actual env
    agent_selections.append(unwrapped.__dict__.get("agent_selection", None))

    # remove None from agent_selections
    agent_selections = [x for x in agent_selections if x is not None]

    # all values must be the same, or else the wrapper and env are mismatched
    assert len(set(agent_selections)) == 1, "agent_selection mismatch"


def test_terminate_illegal_terminates_without_truncating() -> None:
    """An illegal move ends the game, so every agent is terminated, not truncated."""
    env = TerminateIllegalWrapper(tictactoe_v4.raw_env(), illegal_reward=-1)
    env.reset(seed=0)
    env.step(0)
    env.step(0)  # square 0 is already taken

    assert env.terminations == {"player_1": True, "player_2": True}
    assert env.truncations == {"player_1": False, "player_2": False}


class _DictObsInfoMaskEnv(AECEnv):
    metadata = {"render_modes": [], "name": "dict_obs_info_mask"}

    def __init__(self, include_mask: bool = True) -> None:
        super().__init__()
        self.possible_agents = ["agent_0", "agent_1"]
        self._include_mask = include_mask
        self._obs_space = spaces.Dict(
            {"pos": spaces.Box(low=0.0, high=1.0, shape=(2,), dtype=np.float32)}
        )
        self._act_space = spaces.Discrete(3)

    def observation_space(self, agent):
        return self._obs_space

    def action_space(self, agent):
        return self._act_space

    def reset(self, seed=None, options=None) -> None:
        self.agents = list(self.possible_agents)
        self.agent_selection = self.agents[0]
        self.rewards = dict.fromkeys(self.agents, 0.0)
        self._cumulative_rewards = dict.fromkeys(self.agents, 0.0)
        self.terminations = dict.fromkeys(self.agents, False)
        self.truncations = dict.fromkeys(self.agents, False)
        self.infos = {
            agent: (
                {"action_mask": np.array([1, 0, 1], dtype=np.int8)}
                if self._include_mask
                else {}
            )
            for agent in self.agents
        }
        self._steps = 0

    def observe(self, agent):
        return {"pos": np.zeros(2, dtype=np.float32)}

    def step(self, action) -> None:
        if (
            self.terminations[self.agent_selection]
            or self.truncations[self.agent_selection]
        ):
            self._was_dead_step(action)
            return
        self._steps += 1
        self._cumulative_rewards[self.agent_selection] = 0.0
        self.rewards = dict.fromkeys(self.agents, 0.0)
        if self._steps >= 6:
            self.terminations = dict.fromkeys(self.agents, True)
        self.agent_selection = (
            self.agents[1] if self.agent_selection == self.agents[0] else self.agents[0]
        )
        self._accumulate_rewards()

    def render(self):
        return None


def test_terminate_illegal_dict_obs_with_info_action_mask() -> None:
    """Dict observations without `action_mask` should fall back to `info['action_mask']`."""
    env = TerminateIllegalWrapper(_DictObsInfoMaskEnv(), illegal_reward=-1.0)
    api_test(env, num_cycles=5)

    # Legal step without a prior observe() call, then an illegal step.
    env.reset()
    env.step(0)
    assert not any(env.terminations.values())
    assert env.agent_selection == "agent_1"

    env.observe("agent_1")
    env.step(1)
    assert env.terminations == {"agent_0": True, "agent_1": True}
    assert env.rewards == {"agent_0": 0.0, "agent_1": -1.0}
    assert env._cumulative_rewards["agent_1"] == -1.0

    for _ in list(env.agents):
        env.step(None)
    assert env.agents == []


def test_terminate_illegal_dict_obs_missing_mask_raises() -> None:
    """Missing `action_mask` in both Dict observation and info still raises AssertionError."""
    env = TerminateIllegalWrapper(
        _DictObsInfoMaskEnv(include_mask=False), illegal_reward=-1.0
    )
    env.reset()
    with pytest.raises(AssertionError, match="action_mask"):
        env.step(0)


def test_capture_stdout_leaves_env_metadata_unchanged() -> None:
    """Wrapping an environment must not add "ansi" to its own metadata.

    `metadata` is a class attribute shared by every instance of an environment, so
    mutating it in place hands later instances a render mode they do not implement.
    """
    render_modes = tictactoe_v4.raw_env.metadata["render_modes"]
    original = list(render_modes)
    assert "ansi" not in original

    try:
        wrapper = CaptureStdoutWrapper(tictactoe_v4.env(render_mode="human"))
        assert "ansi" in wrapper.metadata["render_modes"]
        assert tictactoe_v4.raw_env.metadata["render_modes"] == original

        # a second wrapper must not accumulate another entry either
        CaptureStdoutWrapper(tictactoe_v4.env(render_mode="human"))
        assert tictactoe_v4.raw_env.metadata["render_modes"] == original
    finally:
        render_modes[:] = original


class _RecordSeeds(BaseWrapper):
    """Records the seed handed to every reset of the wrapped AEC env."""

    def __init__(self, env) -> None:
        super().__init__(env)
        self.seeds: list[int | None] = []

    def reset(self, seed: int | None = None, options: dict | None = None) -> None:
        self.seeds.append(seed)
        super().reset(seed=seed, options=options)


class _RecordSeedsParallel(BaseParallelWrapper):
    """Records the seed handed to every reset of the wrapped parallel env."""

    def __init__(self, env) -> None:
        super().__init__(env)
        self.seeds: list[int | None] = []

    def reset(self, seed: int | None = None, options: dict | None = None):
        self.seeds.append(seed)
        return super().reset(seed=seed, options=options)


@pytest.mark.parametrize(("seed"), [0, 42])
def test_multi_episode_env_wrapper_seeds_every_episode(seed: int) -> None:
    """Each internal reset gets the previous seed plus one, also when the first seed is 0.

    Args:
        seed: seed passed to the first reset
    """
    inner = _RecordSeeds(texas_holdem_no_limit_v7.env(num_players=3))
    env = MultiEpisodeEnv(inner, num_episodes=3)
    env.reset(seed=seed)

    for agent in env.agent_iter():
        obs, rew, term, trunc, info = env.last()

        if term or trunc:
            action = None
        else:
            action_space = env.action_space(agent)
            action_space.seed(0)
            action = action_space.sample(mask=obs["action_mask"])

        env.step(action)

    env.close()

    assert inner.seeds == [seed, seed + 1, seed + 2]


@pytest.mark.parametrize(("seed"), [0, 42])
def test_multi_episode_parallel_env_wrapper_seeds_every_episode(seed: int) -> None:
    """Each internal reset gets the previous seed plus one, also when the first seed is 0.

    Args:
        seed: seed passed to the first reset
    """
    inner = _RecordSeedsParallel(pistonball_v7.parallel_env())
    env = MultiEpisodeParallelEnv(inner, num_episodes=3)
    _ = env.reset(seed=seed)

    while env.agents:
        actions = {agent: env.action_space(agent).low for agent in env.agents}
        _ = env.step(actions)

    env.close()

    assert inner.seeds == [seed, seed + 1, seed + 2]


class AECAttributeWrapper(BaseWrapper):
    """Wrapper that adds an attribute, a method and a private attribute."""

    custom_attribute = 1
    _private_attribute = 2

    def custom_method(self):
        return self.custom_attribute + 1


class ParallelAttributeWrapper(BaseParallelWrapper):
    """Wrapper that adds an attribute, a method and a private attribute."""

    custom_attribute = 1
    _private_attribute = 2

    def custom_method(self):
        return self.custom_attribute + 1


@pytest.mark.parametrize(
    "make_env",
    [
        lambda: aec_to_parallel(AECAttributeWrapper(pistonball_v7.env())),
        lambda: parallel_to_aec(ParallelAttributeWrapper(pistonball_v7.parallel_env())),
        lambda: turn_based_aec_to_parallel(AECAttributeWrapper(tictactoe_v4.env())),
    ],
    ids=["aec_to_parallel", "parallel_to_aec", "turn_based_aec_to_parallel"],
)
def test_conversion_wrappers_forward_attributes(make_env):
    env = make_env()
    try:
        assert env.custom_attribute == 1
        assert env.custom_method() == 2
        assert not hasattr(env, "_private_attribute")
        assert not hasattr(env, "missing_attribute")
    finally:
        env.close()


class AECEnvWithoutPossibleAgents(AECEnv):
    metadata = {"is_parallelizable": True}
    render_mode = None


class ParallelEnvWithoutPossibleAgents(ParallelEnv):
    metadata = {}
    render_mode = None


@pytest.mark.parametrize("name", ["observation_spaces", "action_spaces"])
@pytest.mark.parametrize(
    "make_env",
    [
        lambda: aec_to_parallel_wrapper(AECEnvWithoutPossibleAgents()),
        lambda: parallel_to_aec_wrapper(ParallelEnvWithoutPossibleAgents()),
        lambda: turn_based_aec_to_parallel_wrapper(AECEnvWithoutPossibleAgents()),
    ],
    ids=["aec_to_parallel", "parallel_to_aec", "turn_based_aec_to_parallel"],
)
def test_conversion_wrappers_keep_the_hint_for_missing_spaces(make_env, name):
    env = make_env()
    with (
        pytest.warns(UserWarning) as record,
        pytest.raises(AttributeError, match=f"does not have an `{name}` dict"),
    ):
        getattr(env, name)
    assert [str(w.message).split(".")[0] for w in record] == [
        f"The `{name}` dictionary is deprecated"
    ]
