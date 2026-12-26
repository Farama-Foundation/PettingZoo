from __future__ import annotations

import pytest

from pettingzoo.butterfly import pistonball_v6
from pettingzoo.classic import texas_holdem_no_limit_v6, tictactoe_v3
from pettingzoo.utils import AECEnv, ParallelEnv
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
    env = texas_holdem_no_limit_v6.env(num_players=3)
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
    env = pistonball_v6.parallel_env()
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
        MultiEpisodeEnv(tictactoe_v3.env(), num_episodes=num_episodes)

    with pytest.raises(ValueError, match="must be at least 1"):
        MultiEpisodeParallelEnv(pistonball_v6.parallel_env(), num_episodes=num_episodes)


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
    raw_env = tictactoe_v3.raw_env()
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
    env = TerminateIllegalWrapper(tictactoe_v3.raw_env(), illegal_reward=-1)
    env.reset(seed=0)
    env.step(0)
    env.step(0)  # square 0 is already taken

    assert env.terminations == {"player_1": True, "player_2": True}
    assert env.truncations == {"player_1": False, "player_2": False}


def test_capture_stdout_leaves_env_metadata_unchanged() -> None:
    """Wrapping an environment must not add "ansi" to its own metadata.

    `metadata` is a class attribute shared by every instance of an environment, so
    mutating it in place hands later instances a render mode they do not implement.
    """
    render_modes = tictactoe_v3.raw_env.metadata["render_modes"]
    original = list(render_modes)
    assert "ansi" not in original

    try:
        wrapper = CaptureStdoutWrapper(tictactoe_v3.env(render_mode="human"))
        assert "ansi" in wrapper.metadata["render_modes"]
        assert tictactoe_v3.raw_env.metadata["render_modes"] == original

        # a second wrapper must not accumulate another entry either
        CaptureStdoutWrapper(tictactoe_v3.env(render_mode="human"))
        assert tictactoe_v3.raw_env.metadata["render_modes"] == original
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
    inner = _RecordSeeds(texas_holdem_no_limit_v6.env(num_players=3))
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
    inner = _RecordSeedsParallel(pistonball_v6.parallel_env())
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
        lambda: aec_to_parallel(AECAttributeWrapper(pistonball_v6.env())),
        lambda: parallel_to_aec(ParallelAttributeWrapper(pistonball_v6.parallel_env())),
        lambda: turn_based_aec_to_parallel(AECAttributeWrapper(tictactoe_v3.env())),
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
    with pytest.raises(AttributeError, match="The base environment does not have"):
        with pytest.warns(UserWarning, match="is deprecated"):
            getattr(env, name)
