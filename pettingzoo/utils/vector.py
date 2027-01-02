"""Vectorized runners for PettingZoo Parallel environments."""

from __future__ import annotations

import multiprocessing as mp
import os
import time
from abc import ABC, abstractmethod
from collections.abc import Callable, Sequence
from copy import deepcopy
from enum import Enum
from operator import itemgetter
from typing import Any

import cloudpickle
import gymnasium.spaces
import numpy as np
from gymnasium.error import ClosedEnvironmentError
from gymnasium.spaces import Box, Discrete, MultiBinary, MultiDiscrete
from gymnasium.vector import VectorEnv
from gymnasium.vector.utils import batch_space, concatenate, create_empty_array, iterate
from typing_extensions import override

from pettingzoo.utils.conversions import _slot_infos
from pettingzoo.utils.env import AgentID, ParallelEnv

try:
    from gymnasium.vector import AutoresetMode
except ImportError:

    class AutoresetMode(Enum):
        """Fallback AutoresetMode enum when running with gymnasium<1.1.0."""

        NEXT_STEP = "NextStep"
        SAME_STEP = "SameStep"
        DISABLED = "Disabled"


def _same_space(
    left: gymnasium.spaces.Space[Any] | None,
    right: gymnasium.spaces.Space[Any] | None,
) -> bool:
    """Compare Box bounds exactly, including inside structured spaces."""
    if left is right:
        return True
    if isinstance(left, gymnasium.spaces.Box):
        # Box equality uses allclose, which can accept endpoints outside the
        # declared batch space (even when the bounds are integers).
        return (
            isinstance(right, gymnasium.spaces.Box)
            and left.dtype == right.dtype
            and np.array_equal(left.low, right.low)
            and np.array_equal(left.high, right.high)
        )
    if isinstance(left, gymnasium.spaces.Dict):
        return (
            isinstance(right, gymnasium.spaces.Dict)
            and tuple(left.spaces) == tuple(right.spaces)
            and all(_same_space(left[key], right[key]) for key in left.spaces)
        )
    if isinstance(left, gymnasium.spaces.Tuple):
        return (
            isinstance(right, gymnasium.spaces.Tuple)
            and len(left.spaces) == len(right.spaces)
            and all(_same_space(a, b) for a, b in zip(left.spaces, right.spaces))
        )
    return left == right


def _validate_world(
    env: ParallelEnv[Any, Any, Any],
) -> tuple[
    list[AgentID],
    gymnasium.spaces.Space[Any],
    gymnasium.spaces.Space[Any],
    gymnasium.spaces.Space[Any] | None,
]:
    """Validate a ParallelEnv for homogeneous vectorized slot batching."""
    if not isinstance(env, ParallelEnv):
        raise TypeError(f"Expected a PettingZoo ParallelEnv, got {type(env).__name__}.")

    possible_agents = list(getattr(env, "possible_agents", []))
    if not possible_agents:
        raise ValueError("ParallelEnv must define a non-empty 'possible_agents' list.")

    if len(set(possible_agents)) != len(possible_agents):
        raise ValueError("Each entry in possible_agents must be unique.")

    first_agent = possible_agents[0]
    obs_space = env.observation_space(first_agent)
    act_space = env.action_space(first_agent)

    for agent in possible_agents[1:]:
        if not _same_space(env.observation_space(agent), obs_space):
            raise ValueError(
                "All agents must share an identical observation_space; "
                f"mismatch for agent {agent!r}: {env.observation_space(agent)} != {obs_space}."
            )
        if not _same_space(env.action_space(agent), act_space):
            raise ValueError(
                "All agents must share an identical action_space; "
                f"mismatch for agent {agent!r}: {env.action_space(agent)} != {act_space}."
            )

    state_space = getattr(env, "state_space", None)
    if state_space is not None and not isinstance(state_space, gymnasium.spaces.Space):
        state_space = None

    return possible_agents, obs_space, act_space, state_space


def _snapshot_state(env: ParallelEnv[Any, Any, Any], has_state: bool) -> Any:
    """Fetch the world's global state when supported, returning None otherwise."""
    if not has_state:
        return None
    try:
        return env.state()
    except NotImplementedError:
        return None


_FLAT_ARRAY_SPACES = (Box, Discrete, MultiDiscrete, MultiBinary)
_DIRECT_SLICE_ACTION_SPACES = (Box, MultiDiscrete, MultiBinary)
_SCALAR_INFO_TYPES = (int, float, bool)


def _require_full_agent_set(
    env: ParallelEnv[Any, Any, Any],
    possible_agents: list[AgentID],
    phase: str,
) -> None:
    """Ensure all possible_agents remain active, directing users to BlackDeathParallelV4."""
    if env.agents == possible_agents:
        return
    active = list(env.agents)
    if len(active) != len(possible_agents) or set(active) != set(possible_agents):
        raise ValueError(
            f"Agent set changed during {phase} (expected {possible_agents}, got {active}). "
            "Wrap environments with BlackDeathParallelV4 when agents can depart early."
        )


def _make_agent_getter(
    possible_agents: list[AgentID],
) -> Callable[[dict[AgentID, Any]], tuple[Any, ...]]:
    """Build a C-level tuple extractor for ordered per-agent dictionary lookups."""
    if len(possible_agents) == 1:
        (only_agent,) = possible_agents
        return lambda mapping: (mapping[only_agent],)
    return itemgetter(*possible_agents)


def _world_infos(
    info_dict: dict[AgentID, dict[str, Any]],
    possible_agents: list[AgentID],
    possible_agents_set: set[AgentID],
    get_items: Callable[[dict[AgentID, Any]], tuple[Any, ...]],
) -> tuple[dict[str, Any], ...]:
    """Unpack ordered per-agent info dicts, merging shared keys when present."""
    if not info_dict:
        return ({},) * len(possible_agents)
    if (
        len(info_dict) == len(possible_agents)
        and info_dict.keys() == possible_agents_set
    ):
        return get_items(info_dict)
    return tuple(_slot_infos(info_dict, possible_agents, possible_agents_set))


def _resolve_autoreset_mode(autoreset_mode: str | AutoresetMode) -> AutoresetMode:
    """Normalize Gymnasium AutoresetMode enums and snake/pascal strings."""
    if isinstance(autoreset_mode, AutoresetMode):
        mode = autoreset_mode
    elif isinstance(autoreset_mode, str):
        normalized = autoreset_mode.strip().lower().replace("-", "_")
        if normalized in ("same_step", "samestep"):
            mode = AutoresetMode.SAME_STEP
        elif normalized in ("next_step", "nextstep"):
            mode = AutoresetMode.NEXT_STEP
        elif normalized == "disabled":
            mode = AutoresetMode.DISABLED
        else:
            raise ValueError(
                f"Unsupported autoreset_mode {autoreset_mode!r}; "
                "expected 'same_step' or 'next_step'."
            )
    else:
        raise TypeError(
            f"Expected AutoresetMode or str, got {type(autoreset_mode).__name__}."
        )
    if mode not in (AutoresetMode.SAME_STEP, AutoresetMode.NEXT_STEP):
        raise ValueError(
            f"Unsupported autoreset_mode {mode!r}; expected SAME_STEP or NEXT_STEP."
        )
    return mode


def _reset_world(
    env: ParallelEnv[Any, Any, Any],
    possible_agents: list[AgentID],
    possible_agents_set: set[AgentID],
    get_items: Callable[[dict[AgentID, Any]], tuple[Any, ...]],
    has_state: bool,
    seed: int | None = None,
    options: dict[str, Any] | None = None,
) -> tuple[tuple[Any, ...], tuple[dict[str, Any], ...], Any, bool]:
    """Reset one world and unpacks ordered agent observations and infos."""
    obs_dict, info_dict = env.reset(seed=seed, options=options)
    _require_full_agent_set(env, possible_agents, phase="reset()")
    obs_tuple = get_items(obs_dict)
    info_tuple = _world_infos(
        info_dict, possible_agents, possible_agents_set, get_items
    )
    state = _snapshot_state(env, has_state)
    return obs_tuple, info_tuple, state, False


def _step_world(
    env: ParallelEnv[Any, Any, Any],
    possible_agents: list[AgentID],
    possible_agents_set: set[AgentID],
    get_items: Callable[[dict[AgentID, Any]], tuple[Any, ...]],
    actions_slice: Sequence[Any],
    autoreset_mode: AutoresetMode,
    needs_reset: bool,
    has_state: bool,
    autoreset_seed: int | None = None,
) -> tuple[
    tuple[Any, ...],
    tuple[Any, ...],
    tuple[Any, ...],
    tuple[Any, ...],
    tuple[dict[str, Any], ...],
    Any,
    tuple[Any, ...] | None,
    tuple[dict[str, Any], ...] | None,
    Any,
    bool,
]:
    """Step one Parallel world and handles SAME_STEP / NEXT_STEP autoresets."""
    num_agents = len(possible_agents)

    if autoreset_mode == AutoresetMode.NEXT_STEP and needs_reset:
        obs_tuple, info_tuple, state, next_needs_reset = _reset_world(
            env,
            possible_agents,
            possible_agents_set,
            get_items,
            has_state,
            seed=autoreset_seed,
            options=None,
        )
        return (
            obs_tuple,
            (0.0,) * num_agents,
            (False,) * num_agents,
            (False,) * num_agents,
            info_tuple,
            state,
            None,
            None,
            None,
            next_needs_reset,
        )

    _require_full_agent_set(env, possible_agents, phase="step()")
    actions_dict = dict(zip(possible_agents, actions_slice))
    obs_dict, rew_dict, term_dict, trunc_dict, info_dict = env.step(actions_dict)
    if env.agents:
        _require_full_agent_set(env, possible_agents, phase="step()")

    obs_tuple = get_items(obs_dict)
    rew_tuple = get_items(rew_dict)
    term_tuple = get_items(term_dict)
    trunc_tuple = get_items(trunc_dict)
    info_tuple = _world_infos(
        info_dict, possible_agents, possible_agents_set, get_items
    )
    state = _snapshot_state(env, has_state)

    episode_done = all(term_tuple) or all(trunc_tuple)
    if not episode_done and (any(term_tuple) or any(trunc_tuple) or not env.agents):
        # A done slot must have terminal data and be reset before its next action.
        # Resetting just one agent would also reset its live teammates.
        raise ValueError(
            "All slots must finish together. Wrap environments with "
            "BlackDeathParallelV4 when agents can depart early."
        )

    if episode_done and autoreset_mode == AutoresetMode.SAME_STEP:
        final_obs = _copy_tree(obs_tuple)
        final_infos = _copy_tree(info_tuple)
        final_state = _copy_tree(state)
        obs_tuple, info_tuple, state, next_needs_reset = _reset_world(
            env,
            possible_agents,
            possible_agents_set,
            get_items,
            has_state,
            seed=autoreset_seed,
            options=None,
        )
        return (
            obs_tuple,
            rew_tuple,
            term_tuple,
            trunc_tuple,
            info_tuple,
            state,
            final_obs,
            final_infos,
            final_state,
            next_needs_reset,
        )

    next_needs_reset = episode_done and autoreset_mode == AutoresetMode.NEXT_STEP
    return (
        obs_tuple,
        rew_tuple,
        term_tuple,
        trunc_tuple,
        info_tuple,
        state,
        None,
        None,
        None,
        next_needs_reset,
    )


def _copy_tree(data: Any) -> Any:
    """Recursively copy NumPy arrays inside nested Gymnasium space outputs."""
    if isinstance(data, np.ndarray):
        return data.copy()
    if isinstance(data, dict):
        return {k: _copy_tree(v) for k, v in data.items()}
    if isinstance(data, gymnasium.spaces.GraphInstance):
        return deepcopy(data)  # Preserve the named tuple and copy its arrays.
    if isinstance(data, tuple):
        return tuple(_copy_tree(v) for v in data)
    if isinstance(data, list):
        return [_copy_tree(v) for v in data]
    return data


def _set_info_slot(
    vector_infos: dict[str, Any],
    info: dict[str, Any],
    slot: int,
    num_envs: int,
    *,
    is_top_level: bool,
) -> None:
    """Merge a single slot's info dictionary into ``vector_infos`` without redundant mask allocations."""
    for key, value in info.items():
        mask_key = f"_{key}"
        mask = vector_infos.get(mask_key)
        if is_top_level and key == "final_obs":
            array = vector_infos.get(key)
            if array is None:
                array = np.full(num_envs, fill_value=None, dtype=object)
                vector_infos[key] = array
            array[slot] = value
        elif isinstance(value, dict):
            sub = vector_infos.get(key)
            if sub is None:
                sub = {}
                vector_infos[key] = sub
            _set_info_slot(sub, value, slot, num_envs, is_top_level=False)
        else:
            array = vector_infos.get(key)
            if array is None:
                value_type = type(value)
                if value_type in _SCALAR_INFO_TYPES or isinstance(value, np.number):
                    array = np.zeros(num_envs, dtype=value_type)
                elif isinstance(value, np.ndarray):
                    array = np.zeros((num_envs, *value.shape), dtype=value.dtype)
                else:
                    array = np.full(num_envs, fill_value=None, dtype=object)
                vector_infos[key] = array
            array[slot] = value
        if mask is None:
            mask = np.zeros(num_envs, dtype=np.bool_)
            vector_infos[mask_key] = mask
        mask[slot] = True


class _BaseParallelVectorEnv(VectorEnv[Any, Any, Any], ABC):
    """Shared Gymnasium VectorEnv base for PettingZoo Parallel environments."""

    def __init__(
        self,
        num_worlds: int,
        possible_agents: list[AgentID],
        single_obs_space: gymnasium.spaces.Space[Any],
        single_act_space: gymnasium.spaces.Space[Any],
        single_state_space: gymnasium.spaces.Space[Any] | None,
        env_metadata: dict[str, Any],
        render_mode: str | None,
        autoreset_mode: str | AutoresetMode = AutoresetMode.SAME_STEP,
        copy: bool = True,
    ) -> None:
        super().__init__()
        if num_worlds < 1:
            raise ValueError(
                f"Expected at least 1 environment factory, got {num_worlds}."
            )

        mode = _resolve_autoreset_mode(autoreset_mode)

        self.num_worlds = int(num_worlds)
        self.possible_agents = list(possible_agents)
        self._possible_agents_set: set[AgentID] = set(self.possible_agents)
        self._get_agent_items: Callable[[dict[AgentID, Any]], tuple[Any, ...]] = (
            _make_agent_getter(self.possible_agents)
        )
        self.agents_per_world = len(self.possible_agents)
        self.num_envs = self.num_worlds * self.agents_per_world
        self.autoreset_mode = mode
        self.copy = copy

        self.metadata = dict(env_metadata)
        self.metadata["autoreset_mode"] = self.autoreset_mode
        self.render_mode = render_mode

        self.single_observation_space = single_obs_space
        self.single_action_space = single_act_space
        self.observation_space = batch_space(single_obs_space, self.num_envs)
        self.action_space = batch_space(single_act_space, self.num_envs)

        self.single_state_space = single_state_space
        self.has_state = single_state_space is not None
        self.state_space = (
            batch_space(single_state_space, self.num_worlds)
            if single_state_space is not None
            else None
        )
        self.closed = False

        self._is_flat_obs_space = isinstance(single_obs_space, _FLAT_ARRAY_SPACES)
        self._is_direct_slice_act_space = isinstance(
            single_act_space, _DIRECT_SLICE_ACTION_SPACES
        )
        obs_buf = create_empty_array(
            self.single_observation_space, n=self.num_envs, fn=np.zeros
        )
        self._observations = obs_buf
        self._observations_view = (
            obs_buf.reshape(self.num_worlds, self.agents_per_world, *obs_buf.shape[1:])
            if self._is_flat_obs_space and isinstance(obs_buf, np.ndarray)
            else None
        )
        self._is_flat_state_space = (
            self.has_state
            and single_state_space is not None
            and isinstance(single_state_space, _FLAT_ARRAY_SPACES)
        )
        self._states_buf = (
            create_empty_array(single_state_space, n=self.num_worlds, fn=np.zeros)
            if self._is_flat_state_space and single_state_space is not None
            else None
        )
        self._rewards = np.zeros((self.num_envs,), dtype=np.float64)
        self._terminations = np.zeros((self.num_envs,), dtype=np.bool_)
        self._truncations = np.zeros((self.num_envs,), dtype=np.bool_)
        self._needs_reset = [False] * self.num_worlds
        self._latest_states: list[Any] = [None] * self.num_worlds

    def _collate_infos(
        self,
        vector_infos: dict[str, Any],
        per_slot_infos: Sequence[dict[str, Any]],
        slot_finals: Sequence[dict[str, Any] | None] | None = None,
    ) -> None:
        """Collate per-slot info dicts in one pass, fast-pathing uniform scalar infos."""
        num_envs = self.num_envs
        if slot_finals is None and num_envs > 0:
            first = per_slot_infos[0]
            if not first:
                if not any(per_slot_infos):
                    return
            elif (
                "final_obs" not in first
                and all(
                    (type(v) in _SCALAR_INFO_TYPES or isinstance(v, np.number))
                    for v in first.values()
                )
                and len(set(map(len, per_slot_infos))) == 1
            ):
                built: list[tuple[str, np.ndarray[Any, Any]]] = []
                uniform = True
                try:
                    for k, v0 in first.items():
                        expected_dtype = np.dtype(type(v0))
                        arr: np.ndarray[Any, Any] = np.asarray(
                            [info[k] for info in per_slot_infos]
                        )
                        if arr.dtype != expected_dtype:
                            uniform = False
                            break
                        built.append((k, arr))
                except KeyError:
                    uniform = False
                if uniform:
                    for k, arr in built:
                        vector_infos[k] = arr
                        vector_infos[f"_{k}"] = np.ones(num_envs, dtype=np.bool_)
                    return

        for slot, agent_info in enumerate(per_slot_infos):
            if agent_info:
                _set_info_slot(
                    vector_infos, agent_info, slot, num_envs, is_top_level=True
                )
        if slot_finals is not None:
            for slot, slot_final in enumerate(slot_finals):
                if slot_final is not None:
                    _set_info_slot(
                        vector_infos, slot_final, slot, num_envs, is_top_level=True
                    )

    def _collate_reset_results(
        self,
        world_results: Sequence[
            tuple[tuple[Any, ...], tuple[dict[str, Any], ...], Any, bool]
        ],
    ) -> tuple[Any, dict[str, Any]]:
        """Concatenate per-world reset outputs into VectorEnv arrays and infos."""
        vector_infos: dict[str, Any] = {}
        per_slot_infos: list[dict[str, Any]] = []

        if self._observations_view is not None:
            obs_view = self._observations_view
            latest_states = self._latest_states
            needs_reset_arr = self._needs_reset
            for world_idx, (obs_tuple, info_tuple, state, needs_reset) in enumerate(
                world_results
            ):
                needs_reset_arr[world_idx] = needs_reset
                latest_states[world_idx] = state
                obs_view[world_idx] = obs_tuple
                per_slot_infos.extend(info_tuple)
            self._collate_infos(vector_infos, per_slot_infos)
            obs_out = (
                self._observations.copy()
                if self.copy and isinstance(self._observations, np.ndarray)
                else _copy_tree(self._observations)
                if self.copy
                else self._observations
            )
            return obs_out, vector_infos

        flat_obs: list[Any] = []
        for world_idx, (obs_tuple, info_tuple, state, needs_reset) in enumerate(
            world_results
        ):
            self._needs_reset[world_idx] = needs_reset
            self._latest_states[world_idx] = state
            flat_obs.extend(obs_tuple)
            per_slot_infos.extend(info_tuple)

        self._collate_infos(vector_infos, per_slot_infos)

        # For Sequence and Graph spaces, only the return value holds the batch.
        self._observations = concatenate(
            self.single_observation_space, flat_obs, self._observations
        )
        obs_out = _copy_tree(self._observations) if self.copy else self._observations
        return obs_out, vector_infos

    def _collate_step_results(
        self,
        world_results: Sequence[_StepWorldResult],
    ) -> tuple[Any, np.ndarray, np.ndarray, np.ndarray, dict[str, Any]]:
        """Concatenate per-world step outputs, preserving final_obs and final_state."""
        vector_infos: dict[str, Any] = {}
        final_states: list[tuple[int, Any]] = []
        has_finals = False
        per_slot_infos: list[dict[str, Any]] = []
        slot_finals: list[dict[str, Any] | None] | None = None

        obs_view = self._observations_view
        rewards = self._rewards
        terminations = self._terminations
        truncations = self._truncations
        latest_states = self._latest_states
        needs_reset_arr = self._needs_reset
        agents_per_world = self.agents_per_world
        flat_obs: list[Any] | None = None if obs_view is not None else []

        base_slot = 0
        for (
            obs_tuple,
            rew_tuple,
            term_tuple,
            trunc_tuple,
            info_tuple,
            state,
            final_obs,
            final_infos,
            final_state,
            needs_reset,
        ) in world_results:
            world_idx = base_slot // agents_per_world
            next_slot = base_slot + agents_per_world
            needs_reset_arr[world_idx] = needs_reset
            latest_states[world_idx] = state
            if obs_view is not None:
                obs_view[world_idx] = obs_tuple
            elif flat_obs is not None:
                flat_obs.extend(obs_tuple)
            rewards[base_slot:next_slot] = rew_tuple
            terminations[base_slot:next_slot] = term_tuple
            truncations[base_slot:next_slot] = trunc_tuple
            per_slot_infos.extend(info_tuple)
            if final_obs is not None:
                if slot_finals is None:
                    slot_finals = [None] * base_slot
                    has_finals = True
                for agent_offset in range(agents_per_world):
                    slot_final: dict[str, Any] = {"final_obs": final_obs[agent_offset]}
                    if final_infos is not None:
                        slot_final["final_info"] = final_infos[agent_offset]
                    slot_finals.append(slot_final)
            elif slot_finals is not None:
                slot_finals.extend([None] * agents_per_world)
            if final_state is not None:
                final_states.append((world_idx, final_state))
            base_slot = next_slot

        self._collate_infos(
            vector_infos, per_slot_infos, slot_finals if has_finals else None
        )

        if final_states and self.single_state_space is not None:
            state_mask = np.zeros((self.num_worlds,), dtype=np.bool_)
            final_state_arr = np.full((self.num_worlds,), fill_value=None, dtype=object)
            for world_idx, f_state in final_states:
                final_state_arr[world_idx] = f_state
                state_mask[world_idx] = True
            vector_infos["final_state"] = final_state_arr
            vector_infos["_final_state"] = state_mask

        if obs_view is None:
            self._observations = concatenate(
                self.single_observation_space, flat_obs, self._observations
            )
        if self.copy:
            obs_out = (
                self._observations.copy()
                if isinstance(self._observations, np.ndarray)
                else _copy_tree(self._observations)
            )
            return (
                obs_out,
                self._rewards.copy(),
                self._terminations.copy(),
                self._truncations.copy(),
                vector_infos,
            )
        return (
            self._observations,
            self._rewards,
            self._terminations,
            self._truncations,
            vector_infos,
        )

    def _split_world_actions(self, actions: Any) -> Sequence[Sequence[Any]]:
        """Split batched VectorEnv actions into per-world slices."""
        if self._is_direct_slice_act_space and isinstance(actions, np.ndarray):
            if len(actions) != self.num_envs:
                raise ValueError(
                    f"Expected {self.num_envs} agent actions, got {len(actions)}."
                )
            n = self.agents_per_world
            return [
                actions[world_idx * n : (world_idx + 1) * n]
                for world_idx in range(self.num_worlds)
            ]
        if self._is_direct_slice_act_space:
            flat_actions = list(actions)
        else:
            flat_actions = list(iterate(self.action_space, actions))
        if len(flat_actions) != self.num_envs:
            raise ValueError(
                f"Expected {self.num_envs} agent actions, got {len(flat_actions)}."
            )
        n = self.agents_per_world
        return [
            flat_actions[world_idx * n : (world_idx + 1) * n]
            for world_idx in range(self.num_worlds)
        ]

    def states(self) -> Any:
        """Return batched CTDE global states across all ``num_worlds`` worlds."""
        if not self.has_state or self.single_state_space is None:
            raise NotImplementedError(
                "Wrapped ParallelEnv does not declare a Gymnasium 'state_space'."
            )
        if any(s is None for s in self._latest_states):
            raise RuntimeError(
                "Cannot call states() before reset() initializes all worlds."
            )
        if self._states_buf is not None:
            states_buf = concatenate(
                self.single_state_space, self._latest_states, self._states_buf
            )
            self._states_buf = states_buf
            if self.copy:
                return (
                    states_buf.copy()
                    if isinstance(states_buf, np.ndarray)
                    else _copy_tree(states_buf)
                )
            return states_buf
        out = create_empty_array(
            self.single_state_space, n=self.num_worlds, fn=np.zeros
        )
        out = concatenate(self.single_state_space, self._latest_states, out)
        return _copy_tree(out) if self.copy else out

    @abstractmethod
    def call(
        self,
        name: str,
        *args: Any,
        world_indices: Sequence[int] | None = None,
        **kwargs: Any,
    ) -> list[Any]:
        """Call a method or fetches an attribute value on selected Parallel worlds."""

    def get_attr(
        self, name: str, world_indices: Sequence[int] | None = None
    ) -> list[Any]:
        """Get an attribute or property from each selected Parallel world."""
        return self.call(name, world_indices=world_indices)

    def _ensure_open(self) -> None:
        """Raise ClosedEnvironmentError if the vector runner has already been closed."""
        if self.closed:
            raise ClosedEnvironmentError(
                f"Operation called on closed {self.__class__.__name__}."
            )

    def _resolve_reset_seeds(self, seed: int | list[int] | None) -> list[int | None]:
        """Expand an integer or sequence seed into per-world reset seeds."""
        if seed is None:
            return [None] * self.num_worlds
        if isinstance(seed, int):
            return [seed + idx for idx in range(self.num_worlds)]
        if len(seed) != self.num_worlds:
            raise ValueError(
                f"Expected {self.num_worlds} seeds (one per world), got {len(seed)}."
            )
        return list(seed)

    def _resolve_world_indices(self, world_indices: Sequence[int] | None) -> list[int]:
        """Normalize optional world indices with bounds validation."""
        if world_indices is None:
            return list(range(self.num_worlds))
        indices = list(world_indices)
        for idx in indices:
            if idx < 0 or idx >= self.num_worlds:
                raise IndexError(
                    f"World index {idx} out of range [0, {self.num_worlds})."
                )
        return indices


def _call_on_world(
    env: ParallelEnv[Any, Any, Any], name: str, *args: Any, **kwargs: Any
) -> Any:
    """Invoke a method or fetches an attribute on a single ParallelEnv."""
    target = getattr(env, name)
    if callable(target):
        return target(*args, **kwargs)
    if args or kwargs:
        raise TypeError(
            f"Attribute {name!r} on {env!s} is not callable, cannot pass arguments."
        )
    return target


_WorldSpec = tuple[
    list[AgentID],
    gymnasium.spaces.Space[Any],
    gymnasium.spaces.Space[Any],
    gymnasium.spaces.Space[Any] | None,
]

_StepWorldResult = tuple[
    tuple[Any, ...],
    tuple[Any, ...],
    tuple[Any, ...],
    tuple[Any, ...],
    tuple[dict[str, Any], ...],
    Any,
    tuple[Any, ...] | None,
    tuple[dict[str, Any], ...] | None,
    Any,
    bool,
]


def _check_world_spec_match(
    expected: _WorldSpec, actual: _WorldSpec, world_idx: int
) -> None:
    """Ensure every world matches the reference agents and spaces."""
    exp_agents, exp_obs, exp_act, exp_state = expected
    act_agents, act_obs, act_act, act_state = actual
    if act_agents != exp_agents:
        raise ValueError(
            f"World {world_idx} possible_agents {act_agents} != {exp_agents}."
        )
    if not _same_space(act_obs, exp_obs):
        raise ValueError(f"World {world_idx} observation_space {act_obs} != {exp_obs}.")
    if not _same_space(act_act, exp_act):
        raise ValueError(f"World {world_idx} action_space {act_act} != {exp_act}.")
    if not _same_space(act_state, exp_state):
        raise ValueError(f"World {world_idx} state_space {act_state} != {exp_state}.")


def _verify_homogeneous_envs(
    envs: Sequence[ParallelEnv[Any, Any, Any]], world_offset: int = 0
) -> _WorldSpec:
    """Validate a sequence of worlds and ensures matching specs."""
    reference = _validate_world(envs[0])
    for local_idx, env in enumerate(envs[1:], start=1):
        _check_world_spec_match(
            reference, _validate_world(env), world_offset + local_idx
        )
    return reference


def _close_envs_quietly(envs: Sequence[Any]) -> None:
    """Close instantiated environments without masking prior initialization errors."""
    for env in envs:
        close_fn = getattr(env, "close", None)
        if callable(close_fn):
            try:
                close_fn()
            except Exception:
                pass


class SyncParallelVectorEnv(_BaseParallelVectorEnv):
    """Synchronous single-process vector runner for PettingZoo Parallel environments.

    Executes ``E`` homogeneous ``ParallelEnv`` instances sequentially in the main
    process while exposing standard Gymnasium ``VectorEnv`` ``(E * N, ...)`` arrays
    alongside CTDE ``states()`` and per-world ``call()`` inspection.

    String info keys outside ``possible_agents`` (for example ``common_log``)
    are shared across that world's slots. Agent-specific fields take precedence.
    On same-step autoreset, the completed step's fields are in ``final_info``.
    Use Gymnasium-compatible info names and shapes, avoiding its reserved keys
    (``final_obs``, ``final_info``, ``final_state`` and presence masks).

    Args:
        env_fns: Sequence of zero-argument factories returning homogeneous
            ``ParallelEnv`` instances.
        autoreset_mode: Auto-reset mode for finished worlds (``"same_step"`` /
            ``AutoresetMode.SAME_STEP`` default, or ``"next_step"`` /
            ``AutoresetMode.NEXT_STEP``).
        copy: Whether to return copies of internal observation, reward, done,
            and state buffers from ``reset()``, ``step()``, and ``states()``.
    """

    def __init__(
        self,
        env_fns: Sequence[Callable[[], ParallelEnv[Any, Any, Any]]],
        autoreset_mode: str | AutoresetMode = AutoresetMode.SAME_STEP,
        copy: bool = True,
    ) -> None:
        # Gymnasium may finalize partially initialized runners.
        self.closed = True
        if not env_fns:
            raise ValueError("Expected at least 1 environment factory in 'env_fns'.")

        envs: list[ParallelEnv[Any, Any, Any]] = []
        try:
            for env_fn in env_fns:
                envs.append(env_fn())

            possible_agents, obs_space, act_space, state_space = (
                _verify_homogeneous_envs(envs)
            )

            self.env_fns = list(env_fns)
            self.envs = envs
            super().__init__(
                num_worlds=len(envs),
                possible_agents=possible_agents,
                single_obs_space=obs_space,
                single_act_space=act_space,
                single_state_space=state_space,
                env_metadata=getattr(envs[0], "metadata", {}),
                render_mode=getattr(envs[0], "render_mode", None),
                autoreset_mode=autoreset_mode,
                copy=copy,
            )
        except Exception:
            self.closed = True
            _close_envs_quietly(envs)
            raise

    @override
    def reset(
        self,
        *,
        seed: int | list[int] | None = None,
        options: dict[str, Any] | None = None,
    ) -> tuple[Any, dict[str, Any]]:
        self._ensure_open()
        seeds = self._resolve_reset_seeds(seed)
        possible_agents = self.possible_agents
        possible_agents_set = self._possible_agents_set
        get_items = self._get_agent_items
        has_state = self.has_state
        results = [
            _reset_world(
                env,
                possible_agents,
                possible_agents_set,
                get_items,
                has_state,
                seed=world_seed,
                options=options,
            )
            for env, world_seed in zip(self.envs, seeds)
        ]
        return self._collate_reset_results(results)

    @override
    def step(
        self, actions: Any
    ) -> tuple[Any, np.ndarray, np.ndarray, np.ndarray, dict[str, Any]]:
        self._ensure_open()
        world_actions = self._split_world_actions(actions)
        possible_agents = self.possible_agents
        possible_agents_set = self._possible_agents_set
        get_items = self._get_agent_items
        num_agents = self.agents_per_world
        same_step = self.autoreset_mode == AutoresetMode.SAME_STEP
        needs_reset = self._needs_reset
        has_state = self.has_state

        obs_view = self._observations_view
        rewards = self._rewards
        terminations = self._terminations
        truncations = self._truncations
        latest_states = self._latest_states

        vector_infos: dict[str, Any] = {}
        final_states: list[tuple[int, Any]] = []
        has_finals = False
        per_slot_infos: list[dict[str, Any]] = []
        slot_finals: list[dict[str, Any] | None] | None = None
        flat_obs: list[Any] | None = None if obs_view is not None else []
        empty_infos: tuple[dict[str, Any], ...] = ({},) * num_agents
        zeros_rew = (0.0,) * num_agents
        falses = (False,) * num_agents

        base_slot = 0
        for world_idx, env in enumerate(self.envs):
            next_slot = base_slot + num_agents
            if not same_step and needs_reset[world_idx]:
                obs_tuple, info_tuple, state, next_needs_reset = _reset_world(
                    env,
                    possible_agents,
                    possible_agents_set,
                    get_items,
                    has_state,
                    seed=None,
                    options=None,
                )
                needs_reset[world_idx] = next_needs_reset
                latest_states[world_idx] = state
                if obs_view is not None:
                    obs_view[world_idx] = obs_tuple
                elif flat_obs is not None:
                    flat_obs.extend(obs_tuple)
                rewards[base_slot:next_slot] = zeros_rew
                terminations[base_slot:next_slot] = falses
                truncations[base_slot:next_slot] = falses
                per_slot_infos.extend(info_tuple)
                base_slot = next_slot
                continue

            if env.agents != possible_agents:
                _require_full_agent_set(env, possible_agents, phase="step()")
            obs_dict, rew_dict, term_dict, trunc_dict, info_dict = env.step(
                dict(zip(possible_agents, world_actions[world_idx]))
            )
            if env.agents and env.agents != possible_agents:
                _require_full_agent_set(env, possible_agents, phase="step()")

            term_tuple = get_items(term_dict)
            trunc_tuple = get_items(trunc_dict)
            dones = tuple(term or trunc for term, trunc in zip(term_tuple, trunc_tuple))
            episode_done = all(dones)
            if not episode_done and (any(dones) or not env.agents):
                raise ValueError(
                    "All slots must finish together. Wrap environments with "
                    "BlackDeathParallelV4 when agents can depart early."
                )

            if episode_done and same_step:
                final_obs = _copy_tree(get_items(obs_dict))
                info_tuple = _world_infos(
                    info_dict, possible_agents, possible_agents_set, get_items
                )
                final_infos = _copy_tree(info_tuple)
                state = _snapshot_state(env, has_state)
                final_state = _copy_tree(state)
                obs_tuple, info_tuple, state, next_needs_reset = _reset_world(
                    env,
                    possible_agents,
                    possible_agents_set,
                    get_items,
                    has_state,
                    seed=None,
                    options=None,
                )
                needs_reset[world_idx] = next_needs_reset
                latest_states[world_idx] = state
                if obs_view is not None:
                    obs_view[world_idx] = obs_tuple
                elif flat_obs is not None:
                    flat_obs.extend(obs_tuple)
                rewards[base_slot:next_slot] = get_items(rew_dict)
                terminations[base_slot:next_slot] = term_tuple
                truncations[base_slot:next_slot] = trunc_tuple
                per_slot_infos.extend(info_tuple)
                if slot_finals is None:
                    slot_finals = [None] * base_slot
                    has_finals = True
                for agent_offset in range(num_agents):
                    slot_final: dict[str, Any] = {"final_obs": final_obs[agent_offset]}
                    if final_infos is not None:
                        slot_final["final_info"] = final_infos[agent_offset]
                    slot_finals.append(slot_final)
                if final_state is not None:
                    final_states.append((world_idx, final_state))
            else:
                needs_reset[world_idx] = episode_done
                latest_states[world_idx] = _snapshot_state(env, has_state)
                if obs_view is not None:
                    obs_view[world_idx] = get_items(obs_dict)
                elif flat_obs is not None:
                    flat_obs.extend(get_items(obs_dict))
                rewards[base_slot:next_slot] = get_items(rew_dict)
                terminations[base_slot:next_slot] = term_tuple
                truncations[base_slot:next_slot] = trunc_tuple
                if info_dict:
                    if (
                        len(info_dict) == num_agents
                        and info_dict.keys() == possible_agents_set
                    ):
                        per_slot_infos.extend(get_items(info_dict))
                    else:
                        per_slot_infos.extend(
                            _slot_infos(info_dict, possible_agents, possible_agents_set)
                        )
                else:
                    per_slot_infos.extend(empty_infos)
                if slot_finals is not None:
                    slot_finals.extend([None] * num_agents)

            base_slot = next_slot

        self._collate_infos(
            vector_infos, per_slot_infos, slot_finals if has_finals else None
        )

        if final_states and self.single_state_space is not None:
            state_mask = np.zeros((self.num_worlds,), dtype=np.bool_)
            final_state_arr = np.full((self.num_worlds,), fill_value=None, dtype=object)
            for world_idx, f_state in final_states:
                final_state_arr[world_idx] = f_state
                state_mask[world_idx] = True
            vector_infos["final_state"] = final_state_arr
            vector_infos["_final_state"] = state_mask

        if obs_view is None:
            self._observations = concatenate(
                self.single_observation_space, flat_obs, self._observations
            )
        if self.copy:
            obs_out = (
                self._observations.copy()
                if isinstance(self._observations, np.ndarray)
                else _copy_tree(self._observations)
            )
            return (
                obs_out,
                self._rewards.copy(),
                self._terminations.copy(),
                self._truncations.copy(),
                vector_infos,
            )
        return (
            self._observations,
            self._rewards,
            self._terminations,
            self._truncations,
            vector_infos,
        )

    @override
    def render(self) -> tuple[Any, ...]:
        self._ensure_open()
        return tuple(env.render() for env in self.envs)

    @override
    def call(
        self,
        name: str,
        *args: Any,
        world_indices: Sequence[int] | None = None,
        **kwargs: Any,
    ) -> list[Any]:
        self._ensure_open()
        indices = self._resolve_world_indices(world_indices)
        return [
            _call_on_world(self.envs[idx], name, *args, **kwargs) for idx in indices
        ]

    @override
    def close_extras(self, **kwargs: Any) -> None:
        for env in self.envs:
            env.close()


def _shard_world_slices(num_worlds: int, num_workers: int | None) -> list[slice]:
    """Partition ``num_worlds`` evenly into contiguous slices across workers."""
    if num_worlds < 1:
        raise ValueError(f"Expected at least 1 world, got {num_worlds}.")
    if num_workers is None:
        effective = min(num_worlds, os.cpu_count() or 1)
    else:
        if num_workers < 1:
            raise ValueError(f"num_workers must be >= 1, got {num_workers}.")
        effective = min(num_worlds, num_workers)

    base, remainder = divmod(num_worlds, effective)
    slices: list[slice] = []
    start = 0
    for worker_idx in range(effective):
        stop = start + base + (1 if worker_idx < remainder else 0)
        slices.append(slice(start, stop))
        start = stop
    return slices


def _send_worker_error(pipe: Any, exc: Exception) -> None:
    """Send an exception over a pipe, falling back to RuntimeError if unpicklable."""
    try:
        pipe.send(("error", exc))
    except Exception:
        pipe.send(("error", RuntimeError(f"{type(exc).__name__}: {exc}")))


def _async_worker(
    pipe: Any,
    pickled_fns: bytes,
    autoreset_mode: AutoresetMode,
    world_offset: int,
) -> None:
    """Subprocess worker loop owning a contiguous shard of ParallelEnv worlds."""
    envs: list[ParallelEnv[Any, Any, Any]] = []
    try:
        env_fns = cloudpickle.loads(pickled_fns)
        # Retain earlier worlds for cleanup if a later factory raises.
        for fn in env_fns:
            envs.append(fn())
        spec = _verify_homogeneous_envs(envs, world_offset=world_offset)
        possible_agents, _, _, state_space = spec
        possible_agents_set = set(possible_agents)
        get_items = _make_agent_getter(possible_agents)
        has_state = state_space is not None
        needs_reset = [False] * len(envs)
        metadata = dict(getattr(envs[0], "metadata", {}))
        render_mode = getattr(envs[0], "render_mode", None)
        pipe.send(("init_ok", cloudpickle.dumps((spec, metadata, render_mode))))
    except Exception as exc:
        _send_worker_error(pipe, exc)
        _close_envs_quietly(envs)
        pipe.close()
        return

    try:
        while True:
            try:
                cmd, payload = pipe.recv()
            except EOFError:
                break

            if cmd == "close":
                pipe.send(("ok", None))
                break

            try:
                if cmd == "reset":
                    world_seeds, options = payload
                    reset_results = []
                    for i, (env, w_seed) in enumerate(zip(envs, world_seeds)):
                        res = _reset_world(
                            env,
                            possible_agents,
                            possible_agents_set,
                            get_items,
                            has_state,
                            seed=w_seed,
                            options=options,
                        )
                        needs_reset[i] = res[-1]
                        reset_results.append(res)
                    pipe.send(("ok", reset_results))
                elif cmd == "step":
                    shard_actions = payload
                    step_results: list[_StepWorldResult] = []
                    for i, env in enumerate(envs):
                        res = _step_world(
                            env,
                            possible_agents,
                            possible_agents_set,
                            get_items,
                            shard_actions[i],
                            autoreset_mode,
                            needs_reset[i],
                            has_state,
                        )
                        needs_reset[i] = res[-1]
                        step_results.append(res)
                    pipe.send(("ok", step_results))
                elif cmd == "render":
                    pipe.send(("ok", tuple(env.render() for env in envs)))
                elif cmd == "call":
                    local_indices, name, pickled_args = payload
                    args, kwargs = cloudpickle.loads(pickled_args)
                    out = [
                        _call_on_world(envs[i], name, *args, **kwargs)
                        for i in local_indices
                    ]
                    pipe.send(("ok", out))
                else:
                    raise ValueError(f"Unknown worker command: {cmd!r}.")
            except Exception as exc:
                _send_worker_error(pipe, exc)
    finally:
        _close_envs_quietly(envs)
        pipe.close()


class AsyncParallelVectorEnv(_BaseParallelVectorEnv):
    """Multiprocess vector runner sharding Parallel environments across worker processes.

    Shards ``E`` homogeneous ``ParallelEnv`` instances evenly across ``num_workers``
    ``spawn``-safe worker processes (serialized with ``cloudpickle``) while preserving
    exact ``SyncParallelVectorEnv`` slot ordering, auto-reset behavior, ``states()``,
    and per-world ``call()`` semantics.

    String info keys outside ``possible_agents`` (for example ``common_log``)
    are shared across that world's slots. Agent-specific fields take precedence.
    On same-step autoreset, the completed step's fields are in ``final_info``.
    Use Gymnasium-compatible info names and shapes, avoiding its reserved keys
    (``final_obs``, ``final_info``, ``final_state`` and presence masks).

    Args:
        env_fns: Sequence of zero-argument factories returning homogeneous
            ``ParallelEnv`` instances.
        num_workers: Number of worker processes (defaults to
            ``min(len(env_fns), os.cpu_count() or 1)``; clamped to ``len(env_fns)``).
        autoreset_mode: Auto-reset mode for finished worlds (``"same_step"`` /
            ``AutoresetMode.SAME_STEP`` default, or ``"next_step"`` /
            ``AutoresetMode.NEXT_STEP``).
        copy: Whether to return copies of internal observation, reward, done,
            and state buffers from ``reset()``, ``step()``, and ``states()``.
        context: Multiprocessing start method (defaults to ``"spawn"``).
    """

    def __init__(
        self,
        env_fns: Sequence[Callable[[], ParallelEnv[Any, Any, Any]]],
        num_workers: int | None = None,
        autoreset_mode: str | AutoresetMode = AutoresetMode.SAME_STEP,
        copy: bool = True,
        context: str = "spawn",
    ) -> None:
        # Gymnasium may finalize partially initialized runners.
        self.closed = True
        if not env_fns:
            raise ValueError("Expected at least 1 environment factory in 'env_fns'.")

        mode = _resolve_autoreset_mode(autoreset_mode)
        self.env_fns = list(env_fns)
        num_worlds = len(self.env_fns)
        self._world_slices = _shard_world_slices(num_worlds, num_workers)
        self.num_workers = len(self._world_slices)

        self._world_lookup: list[tuple[int, int]] = []
        for worker_idx, sl in enumerate(self._world_slices):
            for local_idx in range(sl.stop - sl.start):
                self._world_lookup.append((worker_idx, local_idx))

        mp_ctx: Any = mp.get_context(context)
        self._parent_pipes: list[Any] = []
        self._processes: list[Any] = []
        self._pending_step = False

        try:
            worker_specs: list[tuple[_WorldSpec, dict[str, Any], str | None]] = []
            for sl in self._world_slices:
                pickled_fns = cloudpickle.dumps(self.env_fns[sl])
                parent_pipe, child_pipe = mp_ctx.Pipe()
                proc = mp_ctx.Process(
                    target=_async_worker,
                    args=(child_pipe, pickled_fns, mode, sl.start),
                    daemon=True,
                )
                try:
                    proc.start()
                except Exception:
                    parent_pipe.close()
                    raise
                finally:
                    child_pipe.close()
                self._parent_pipes.append(parent_pipe)
                self._processes.append(proc)

            for pipe in self._parent_pipes:
                tag, payload = self._recv_packet(pipe)
                if tag != "init_ok":
                    raise RuntimeError(f"Unexpected worker handshake tag: {tag!r}.")
                worker_specs.append(cloudpickle.loads(payload))

            reference_spec, env_metadata, render_mode = worker_specs[0]
            for sl, (worker_spec, _, _) in zip(
                self._world_slices[1:], worker_specs[1:]
            ):
                _check_world_spec_match(reference_spec, worker_spec, sl.start)

            possible_agents, obs_space, act_space, state_space = reference_spec
            super().__init__(
                num_worlds=num_worlds,
                possible_agents=possible_agents,
                single_obs_space=obs_space,
                single_act_space=act_space,
                single_state_space=state_space,
                env_metadata=env_metadata,
                render_mode=render_mode,
                autoreset_mode=mode,
                copy=copy,
            )
        except Exception:
            self.closed = True
            self._shutdown_workers(timeout=2.0)
            raise

    def _recv_packet(self, pipe: Any) -> tuple[str, Any]:
        """Receive a message from a worker pipe or raises on worker crash."""
        try:
            tag, payload = pipe.recv()
        except (EOFError, BrokenPipeError) as exc:
            raise RuntimeError(
                "AsyncParallelVectorEnv worker process terminated unexpectedly."
            ) from exc
        if tag == "error":
            raise payload
        return tag, payload

    def _recv_ok(self, pipe: Any) -> Any:
        """Receive an ``('ok', value)`` response from a worker pipe."""
        tag, payload = self._recv_packet(pipe)
        if tag != "ok":
            raise RuntimeError(f"Unexpected worker message tag: {tag!r}.")
        return payload

    def _recv_all_ok(self, pipes: Sequence[Any]) -> list[Any]:
        """Drain every targeted pipe before raising the first worker error."""
        results: list[Any] = []
        first_error: Exception | None = None
        for pipe in pipes:
            try:
                results.append(self._recv_ok(pipe))
            except Exception as exc:
                if first_error is None:
                    first_error = exc
        if first_error is not None:
            raise first_error
        return results

    def _ensure_idle(self) -> None:
        """Ensure the runner is open and no ``step_async()`` is awaiting wait."""
        self._ensure_open()
        if self._pending_step:
            raise RuntimeError(
                "Operation disallowed while an async step is awaiting step_wait()."
            )

    @override
    def reset(
        self,
        *,
        seed: int | list[int] | None = None,
        options: dict[str, Any] | None = None,
    ) -> tuple[Any, dict[str, Any]]:
        self._ensure_idle()

        seeds = self._resolve_reset_seeds(seed)
        for sl, pipe in zip(self._world_slices, self._parent_pipes):
            pipe.send(("reset", (seeds[sl], options)))

        results = []
        for worker_results in self._recv_all_ok(self._parent_pipes):
            results.extend(worker_results)
        return self._collate_reset_results(results)

    def step_async(self, actions: Any) -> None:
        """Dispatch batched actions to all worker processes without blocking."""
        self._ensure_idle()
        world_actions = self._split_world_actions(actions)
        for sl, pipe in zip(self._world_slices, self._parent_pipes):
            pipe.send(("step", world_actions[sl]))
        self._pending_step = True

    def step_wait(
        self,
    ) -> tuple[Any, np.ndarray, np.ndarray, np.ndarray, dict[str, Any]]:
        """Wait for an in-flight ``step_async()`` and collates all world results."""
        self._ensure_open()
        if not self._pending_step:
            raise RuntimeError(
                "Cannot call step_wait() without a pending step_async()."
            )
        self._pending_step = False
        results: list[_StepWorldResult] = []
        for worker_results in self._recv_all_ok(self._parent_pipes):
            results.extend(worker_results)
        return self._collate_step_results(results)

    @override
    def step(
        self, actions: Any
    ) -> tuple[Any, np.ndarray, np.ndarray, np.ndarray, dict[str, Any]]:
        self.step_async(actions)
        return self.step_wait()

    @override
    def render(self) -> tuple[Any, ...]:
        self._ensure_idle()
        for pipe in self._parent_pipes:
            pipe.send(("render", None))
        frames: list[Any] = []
        for worker_frames in self._recv_all_ok(self._parent_pipes):
            frames.extend(worker_frames)
        return tuple(frames)

    @override
    def call(
        self,
        name: str,
        *args: Any,
        world_indices: Sequence[int] | None = None,
        **kwargs: Any,
    ) -> list[Any]:
        self._ensure_idle()
        indices = self._resolve_world_indices(world_indices)
        if not indices:
            return []

        per_worker_reqs: dict[int, list[tuple[int, int]]] = {}
        for out_pos, world_idx in enumerate(indices):
            worker_idx, local_idx = self._world_lookup[world_idx]
            per_worker_reqs.setdefault(worker_idx, []).append((out_pos, local_idx))

        pickled_args = cloudpickle.dumps((args, kwargs))
        target_workers = list(per_worker_reqs.items())
        for worker_idx, pairs in target_workers:
            local_indices = [local_idx for _, local_idx in pairs]
            self._parent_pipes[worker_idx].send(
                ("call", (local_indices, name, pickled_args))
            )

        worker_outputs = self._recv_all_ok(
            [self._parent_pipes[worker_idx] for worker_idx, _ in target_workers]
        )
        outputs: list[Any] = [None] * len(indices)
        for (_, pairs), worker_out in zip(target_workers, worker_outputs):
            for (out_pos, _), val in zip(pairs, worker_out):
                outputs[out_pos] = val
        return outputs

    def _shutdown_workers(self, timeout: float = 5.0) -> None:
        """Bound shutdown even when an outstanding step never returns."""
        deadline = time.monotonic() + max(0.0, timeout)
        # Queue close behind any in-flight step, then drain replies. Waiting on
        # recv() unconditionally would bypass the join timeout for a stuck env.
        for pipe in self._parent_pipes:
            try:
                pipe.send(("close", None))
            except OSError:
                pass

        for pipe, proc in zip(self._parent_pipes, self._processes):
            try:
                while proc.is_alive() and pipe.poll(
                    max(0.0, deadline - time.monotonic())
                ):
                    pipe.recv_bytes()
            except (EOFError, OSError):
                pass
            finally:
                pipe.close()
            proc.join(timeout=max(0.0, deadline - time.monotonic()))
            if proc.is_alive():
                proc.terminate()
                proc.join(timeout=1.0)

        self._pending_step = False
        self._parent_pipes = []
        self._processes = []

    @override
    def close_extras(self, **kwargs: Any) -> None:
        timeout = float(kwargs.get("timeout", 5.0))
        self._shutdown_workers(timeout=timeout)

    def __del__(self) -> None:
        if not getattr(self, "closed", True):
            self.close()


__all__ = ["AsyncParallelVectorEnv", "SyncParallelVectorEnv"]
