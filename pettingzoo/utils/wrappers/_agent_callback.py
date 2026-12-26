"""Callback handling for per-agent transformations."""

from __future__ import annotations

from collections.abc import Callable
from inspect import signature
from typing import Any


class AgentCallback:
    """Accept callbacks with or without a trailing agent argument."""

    def __init__(self, fn: Callable[..., Any], nargs: int):
        if not callable(fn):
            raise TypeError("Expected a callable transformation.")
        self.fn = fn
        # Resolve the signature once. Retrying after a TypeError from the
        # callback itself could hide a bug or run a stateful transform twice.
        args = (None,) * nargs
        sig = signature(fn)
        try:
            sig.bind(*args, None)
        except TypeError:
            sig.bind(*args)
            self.with_agent = False
        else:
            self.with_agent = True

    def __call__(self, agent: Any, *args: Any) -> Any:
        if self.with_agent:
            return self.fn(*args, agent)
        return self.fn(*args)
