from __future__ import annotations

from dataclasses import dataclass
from typing import Any, cast

import gymnasium.spaces
import numpy as np
from gymnasium.spaces import Box
from typing_extensions import override

from pettingzoo.utils.env import ActionType, AECEnv, AgentID, ObsType, ParallelEnv
from pettingzoo.utils.wrappers.base import BaseWrapper
from pettingzoo.utils.wrappers.base_parallel import BaseParallelWrapper


def _check_params(x_size: int, y_size: int, linear_interp: bool) -> tuple[int, int]:
    for name, value in (("x_size", x_size), ("y_size", y_size)):
        assert (
            isinstance(value, (int, np.integer))
            and not isinstance(value, bool)
            and value > 0
        ), f"{name} must be an integer greater than zero, got {value!r}"
    assert isinstance(linear_interp, bool), (
        f"linear_interp must be a bool, got {linear_interp!r}"
    )
    return int(x_size), int(y_size)


def _weighted(
    values: np.ndarray[Any, Any], weights: np.ndarray[Any, Any]
) -> np.ndarray[Any, Any]:
    # Multiply only where weights are non-zero so 0.0 * inf cannot introduce NaNs.
    out = np.zeros(values.shape, dtype=np.float64)
    np.multiply(values, weights, out=out, where=(weights != 0.0))
    return out


@dataclass(frozen=True)
class _ResizePlan:
    """Precomputed sampling indices and weights for a fixed (src_h, src_w) -> (y_size, x_size) mapping."""

    linear_interp: bool
    x_first: bool
    y_idx: np.ndarray[Any, np.dtype[np.intp]] | None
    x_idx: np.ndarray[Any, np.dtype[np.intp]] | None
    y0: np.ndarray[Any, np.dtype[np.intp]] | None
    y1: np.ndarray[Any, np.dtype[np.intp]] | None
    x0: np.ndarray[Any, np.dtype[np.intp]] | None
    x1: np.ndarray[Any, np.dtype[np.intp]] | None
    w00: np.ndarray[Any, np.dtype[np.float64]] | None
    w01: np.ndarray[Any, np.dtype[np.float64]] | None
    w10: np.ndarray[Any, np.dtype[np.float64]] | None
    w11: np.ndarray[Any, np.dtype[np.float64]] | None
    w00_3d: np.ndarray[Any, np.dtype[np.float64]] | None
    w01_3d: np.ndarray[Any, np.dtype[np.float64]] | None
    w10_3d: np.ndarray[Any, np.dtype[np.float64]] | None
    w11_3d: np.ndarray[Any, np.dtype[np.float64]] | None


def _build_plan(
    src_h: int, src_w: int, x_size: int, y_size: int, linear_interp: bool
) -> _ResizePlan:
    if not linear_interp:
        y_idx = np.clip(
            np.floor(
                (np.arange(y_size, dtype=np.float64) + 0.5) * (src_h / y_size)
            ).astype(np.intp),
            0,
            src_h - 1,
        )
        x_idx = np.clip(
            np.floor(
                (np.arange(x_size, dtype=np.float64) + 0.5) * (src_w / x_size)
            ).astype(np.intp),
            0,
            src_w - 1,
        )
        return _ResizePlan(
            linear_interp=False,
            x_first=False,
            y_idx=y_idx,
            x_idx=x_idx,
            y0=None,
            y1=None,
            x0=None,
            x1=None,
            w00=None,
            w01=None,
            w10=None,
            w11=None,
            w00_3d=None,
            w01_3d=None,
            w10_3d=None,
            w11_3d=None,
        )

    src_y = np.clip(
        (np.arange(y_size, dtype=np.float64) + 0.5) * (src_h / y_size) - 0.5,
        0.0,
        src_h - 1.0,
    )
    src_x = np.clip(
        (np.arange(x_size, dtype=np.float64) + 0.5) * (src_w / x_size) - 0.5,
        0.0,
        src_w - 1.0,
    )
    y0 = np.floor(src_y).astype(np.intp)
    x0 = np.floor(src_x).astype(np.intp)
    y1 = np.minimum(y0 + 1, src_h - 1)
    x1 = np.minimum(x0 + 1, src_w - 1)

    wy = (src_y - y0)[:, None]
    wx = (src_x - x0)[None, :]
    omwy = 1.0 - wy
    omwx = 1.0 - wx
    w00 = omwy * omwx
    w01 = omwy * wx
    w10 = wy * omwx
    w11 = wy * wx
    x_first = src_h * x_size <= src_w * y_size
    return _ResizePlan(
        linear_interp=True,
        x_first=x_first,
        y_idx=None,
        x_idx=None,
        y0=y0,
        y1=y1,
        x0=x0,
        x1=x1,
        w00=w00,
        w01=w01,
        w10=w10,
        w11=w11,
        w00_3d=w00[:, :, None],
        w01_3d=w01[:, :, None],
        w10_3d=w10[:, :, None],
        w11_3d=w11[:, :, None],
    )


def _resize_wide_integers(
    arr: np.ndarray[Any, Any], x_size: int, y_size: int
) -> np.ndarray[Any, Any]:
    # float64 loses low bits of int64/uint64 pixels. Use Python integers for
    # the weighted sums and keep the denominator until both axes are done.
    values = arr.astype(object)
    denominator = 1
    # Shrink before expanding to keep the intermediate array small.
    axes = [(0, y_size), (1, x_size)]
    if x_size * arr.shape[0] < y_size * arr.shape[1]:
        axes.reverse()
    for axis, size in axes:
        length = arr.shape[axis]
        if length == size:
            continue
        # Pixel centers in source coordinates, scaled by 2 * size.
        scale = 2 * size
        centers = (2 * np.arange(size) + 1) * length - size
        left, weight = np.divmod(np.clip(centers, 0, (length - 1) * scale), scale)
        right = np.minimum(left + 1, length - 1)
        shape = [1] * arr.ndim
        shape[axis] = size
        weight = weight.reshape(shape)
        values = (
            np.take(values, left, axis=axis) * (scale - weight)
            + np.take(values, right, axis=axis) * weight
        )
        denominator *= scale

    # Round to nearest, breaking ties toward even as in np.rint.
    whole = values // denominator
    twice_remainder = 2 * (values % denominator)
    round_up = (twice_remainder > denominator) | (
        (twice_remainder == denominator) & (whole % 2 == 1)
    )
    return (whole + round_up).astype(arr.dtype)


def _resize_with_plan(
    arr: np.ndarray[Any, Any], plan: _ResizePlan
) -> np.ndarray[Any, Any]:
    if not plan.linear_interp:
        assert plan.y_idx is not None and plan.x_idx is not None
        return arr[plan.y_idx[:, None], plan.x_idx[None, :]]

    assert (
        plan.y0 is not None
        and plan.y1 is not None
        and plan.x0 is not None
        and plan.x1 is not None
        and plan.w00 is not None
        and plan.w01 is not None
        and plan.w10 is not None
        and plan.w11 is not None
        and plan.w00_3d is not None
        and plan.w01_3d is not None
        and plan.w10_3d is not None
        and plan.w11_3d is not None
    )
    if plan.x_first:
        col0 = arr[:, plan.x0]
        col1 = arr[:, plan.x1]
        p00 = col0[plan.y0].astype(np.float64)
        p01 = col1[plan.y0].astype(np.float64)
        p10 = col0[plan.y1].astype(np.float64)
        p11 = col1[plan.y1].astype(np.float64)
    else:
        row0 = arr[plan.y0]
        row1 = arr[plan.y1]
        p00 = row0[:, plan.x0].astype(np.float64)
        p01 = row0[:, plan.x1].astype(np.float64)
        p10 = row1[:, plan.x0].astype(np.float64)
        p11 = row1[:, plan.x1].astype(np.float64)

    dtype = arr.dtype
    if dtype.kind == "f":
        if arr.ndim == 3:
            w00, w01, w10, w11 = plan.w00_3d, plan.w01_3d, plan.w10_3d, plan.w11_3d
        else:
            w00, w01, w10, w11 = plan.w00, plan.w01, plan.w10, plan.w11
        with np.errstate(over="ignore", invalid="ignore"):
            result = (_weighted(p00, w00) + _weighted(p01, w01)) + (
                _weighted(p10, w10) + _weighted(p11, w11)
            )

        # Convex interpolation must remain within active corner values despite ULP drift.
        lower = np.minimum(
            np.minimum(
                np.where(w00 > 0.0, p00, np.inf),
                np.where(w01 > 0.0, p01, np.inf),
            ),
            np.minimum(
                np.where(w10 > 0.0, p10, np.inf),
                np.where(w11 > 0.0, p11, np.inf),
            ),
        )
        upper = np.maximum(
            np.maximum(
                np.where(w00 > 0.0, p00, -np.inf),
                np.where(w01 > 0.0, p01, -np.inf),
            ),
            np.maximum(
                np.where(w10 > 0.0, p10, -np.inf),
                np.where(w11 > 0.0, p11, -np.inf),
            ),
        )
        return np.clip(result, lower, upper).astype(dtype)

    if arr.ndim == 3:
        w00, w01, w10, w11 = plan.w00_3d, plan.w01_3d, plan.w10_3d, plan.w11_3d
    else:
        w00, w01, w10, w11 = plan.w00, plan.w01, plan.w10, plan.w11

    # For finite bool and <=32-bit integer inputs, every corner value is exact in
    # float64 and 0.0 * value == 0.0, so in-place accumulation matches the masked
    # weighted sum and active-corner clamping bit-for-bit.
    p00 *= w00
    p01 *= w01
    p00 += p01
    p10 *= w10
    p11 *= w11
    p10 += p11
    p00 += p10

    if dtype == np.bool_:
        return p00 >= 0.5
    info = np.iinfo(dtype)
    np.rint(p00, out=p00)
    np.clip(p00, info.min, info.max, out=p00)
    return p00.astype(dtype)


def _resize(
    obs: Any, x_size: int, y_size: int, linear_interp: bool
) -> np.ndarray[Any, Any]:
    arr = np.asarray(obs)
    src_h, src_w = arr.shape[:2]
    if src_h == y_size and src_w == x_size:
        return arr.copy()
    if linear_interp and arr.dtype.kind in "iu" and arr.itemsize == 8:
        return _resize_wide_integers(arr, x_size, y_size)
    plan = _build_plan(src_h, src_w, x_size, y_size, linear_interp)
    return _resize_with_plan(arr, plan)


def _resized_space(
    space: gymnasium.spaces.Space[Any],
    x_size: int,
    y_size: int,
    linear_interp: bool,
    agent: AgentID,
    get_plan: Any = None,
) -> Box:
    assert (
        isinstance(space, Box)
        and len(space.shape) in (2, 3)
        and all(dim > 0 for dim in space.shape)
    ), (
        "resize requires a non-empty 2D or 3D Box observation space, "
        f"got {space} for agent {agent!r}"
    )
    src_h, src_w = space.shape[:2]
    if src_h == y_size and src_w == x_size:
        new_low = space.low.copy()
        new_high = space.high.copy()
    elif linear_interp and space.dtype.kind in "iu" and space.dtype.itemsize == 8:
        new_low = _resize_wide_integers(space.low, x_size, y_size)
        new_high = _resize_wide_integers(space.high, x_size, y_size)
    else:
        plan = (
            get_plan(src_h, src_w)
            if get_plan is not None
            else _build_plan(src_h, src_w, x_size, y_size, linear_interp)
        )
        new_low = _resize_with_plan(space.low, plan)
        new_high = _resize_with_plan(space.high, plan)
    dtype = cast("type[np.floating[Any] | np.integer[Any]]", space.dtype)
    return Box(low=new_low, high=new_high, dtype=dtype)


class ResizeObservationV2(BaseWrapper[AgentID, Any, ActionType]):
    """Resizes each agent's 2D or 3D image observation to ``(y_size, x_size)``.

    Supports 2D ``(H, W)`` and 3D ``(H, W, C)`` ``Box`` observation spaces,
    preserving the channel count and observation dtype. Uses bilinear
    interpolation when ``linear_interp=True`` and nearest-neighbor sampling
    when ``linear_interp=False``. Observation-space bounds are transformed with
    the same resize operation.

    Ported from SuperSuit's ``resize_v1``; the version suffix continues that
    numbering.

    :param env: The AEC environment to wrap.
    :param x_size: Target image width (axis 1). Must be a positive integer.
    :param y_size: Target image height (axis 0). Must be a positive integer.
    :param linear_interp: Use bilinear interpolation when ``True``, or
        nearest-neighbor sampling when ``False``.
    """

    _transforms_observations = True

    def __init__(
        self,
        env: AECEnv[AgentID, ObsType, ActionType],
        x_size: int,
        y_size: int,
        linear_interp: bool = True,
    ):
        assert isinstance(env, AECEnv), (
            "ResizeObservationV2 is only compatible with AEC environments, "
            "use ResizeObservationParallelV2 instead."
        )
        self.x_size, self.y_size = _check_params(x_size, y_size, linear_interp)
        self.linear_interp = linear_interp
        super().__init__(env)
        self._obs_spaces: dict[AgentID, tuple[gymnasium.spaces.Space[Any], Box]] = {}
        self._plans: dict[tuple[int, int], _ResizePlan] = {}
        for agent in getattr(env, "possible_agents", []):
            self.observation_space(agent)

    def _get_plan(self, src_h: int, src_w: int) -> _ResizePlan:
        plans = self.__dict__.get("_plans")
        if plans is None:
            plans = {}
            self.__dict__["_plans"] = plans
        key = (src_h, src_w)
        plan = plans.get(key)
        if plan is None:
            plan = _build_plan(
                src_h, src_w, self.x_size, self.y_size, self.linear_interp
            )
            plans[key] = plan
        return plan

    @override
    def observation_space(self, agent: AgentID) -> Box:
        source = self.env.observation_space(agent)
        cached = self._obs_spaces.get(agent)
        if cached is not None and cached[0] is source:
            return cached[1]
        resized = _resized_space(
            source,
            self.x_size,
            self.y_size,
            self.linear_interp,
            agent,
            get_plan=self._get_plan,
        )
        self._obs_spaces[agent] = (source, resized)
        return resized

    @override
    def observe(self, agent: AgentID) -> np.ndarray[Any, Any] | None:
        self.observation_space(agent)
        obs = self.env.observe(agent)
        if obs is None:
            return None
        arr = np.asarray(obs)
        src_h, src_w = arr.shape[:2]
        if src_h == self.y_size and src_w == self.x_size:
            return arr.copy()
        if self.linear_interp and arr.dtype.kind in "iu" and arr.itemsize == 8:
            return _resize_wide_integers(arr, self.x_size, self.y_size)
        return _resize_with_plan(arr, self._get_plan(src_h, src_w))

    @override
    def __str__(self) -> str:
        return f"ResizeObservationV2<{self.env!s}>"


class ResizeObservationParallelV2(BaseParallelWrapper[AgentID, Any, ActionType]):
    """Resizes each agent's 2D or 3D image observation to ``(y_size, x_size)``.

    Supports 2D ``(H, W)`` and 3D ``(H, W, C)`` ``Box`` observation spaces,
    preserving the channel count and observation dtype. Uses bilinear
    interpolation when ``linear_interp=True`` and nearest-neighbor sampling
    when ``linear_interp=False``. Observation-space bounds are transformed with
    the same resize operation.

    Ported from SuperSuit's ``resize_v1``; the version suffix continues that
    numbering.

    :param env: The parallel environment to wrap.
    :param x_size: Target image width (axis 1). Must be a positive integer.
    :param y_size: Target image height (axis 0). Must be a positive integer.
    :param linear_interp: Use bilinear interpolation when ``True``, or
        nearest-neighbor sampling when ``False``.
    """

    _transforms_observations = True

    def __init__(
        self,
        env: ParallelEnv[AgentID, ObsType, ActionType],
        x_size: int,
        y_size: int,
        linear_interp: bool = True,
    ):
        assert isinstance(env, ParallelEnv), (
            "ResizeObservationParallelV2 is only compatible with parallel "
            "environments, use ResizeObservationV2 instead."
        )
        self.x_size, self.y_size = _check_params(x_size, y_size, linear_interp)
        self.linear_interp = linear_interp
        super().__init__(env)
        self._obs_spaces: dict[AgentID, tuple[gymnasium.spaces.Space[Any], Box]] = {}
        self._plans: dict[tuple[int, int], _ResizePlan] = {}
        for agent in getattr(env, "possible_agents", []):
            self.observation_space(agent)

    def _get_plan(self, src_h: int, src_w: int) -> _ResizePlan:
        plans = self.__dict__.get("_plans")
        if plans is None:
            plans = {}
            self.__dict__["_plans"] = plans
        key = (src_h, src_w)
        plan = plans.get(key)
        if plan is None:
            plan = _build_plan(
                src_h, src_w, self.x_size, self.y_size, self.linear_interp
            )
            plans[key] = plan
        return plan

    @override
    def observation_space(self, agent: AgentID) -> Box:
        source = self.env.observation_space(agent)
        cached = self._obs_spaces.get(agent)
        if cached is not None and cached[0] is source:
            return cached[1]
        resized = _resized_space(
            source,
            self.x_size,
            self.y_size,
            self.linear_interp,
            agent,
            get_plan=self._get_plan,
        )
        self._obs_spaces[agent] = (source, resized)
        return resized

    def _resize_all(
        self, observations: dict[AgentID, Any]
    ) -> dict[AgentID, np.ndarray[Any, Any]]:
        resized = {}
        for agent, obs in observations.items():
            self.observation_space(agent)
            arr = np.asarray(obs)
            src_h, src_w = arr.shape[:2]
            if src_h == self.y_size and src_w == self.x_size:
                resized[agent] = arr.copy()
            elif self.linear_interp and arr.dtype.kind in "iu" and arr.itemsize == 8:
                resized[agent] = _resize_wide_integers(arr, self.x_size, self.y_size)
            else:
                resized[agent] = _resize_with_plan(arr, self._get_plan(src_h, src_w))
        return resized

    @override
    def reset(
        self, seed: int | None = None, options: dict[str, Any] | None = None
    ) -> tuple[dict[AgentID, np.ndarray[Any, Any]], dict[AgentID, dict[str, Any]]]:
        observations, infos = self.env.reset(seed=seed, options=options)
        return self._resize_all(observations), infos

    @override
    def step(
        self, actions: dict[AgentID, ActionType]
    ) -> tuple[
        dict[AgentID, np.ndarray[Any, Any]],
        dict[AgentID, float],
        dict[AgentID, bool],
        dict[AgentID, bool],
        dict[AgentID, dict[str, Any]],
    ]:
        observations, rewards, terminations, truncations, infos = self.env.step(actions)
        return self._resize_all(observations), rewards, terminations, truncations, infos

    @override
    def __str__(self) -> str:
        return f"ResizeObservationParallelV2<{self.env!s}>"
