from __future__ import annotations

from typing import Any
from warnings import warn

from typing_extensions import override


class AgentSelector:
    """Outputs an agent in the given order whenever agent_select is called.

    The selector owns its agent order: it copies the list it is given, rather
    than holding a reference to the caller's. An env whose agent set changes
    during an episode must therefore tell the selector about it, via
    :meth:`add_agent` and :meth:`remove_agent`, instead of mutating the list it
    passed to :meth:`reinit`. ``AECEnv._was_dead_step()`` already does this for
    agents it removes.

    :meth:`reset` restores the order last passed to :meth:`reinit` (or the
    constructor), undoing any mid-episode :meth:`add_agent` /
    :meth:`remove_agent` calls. Envs that only call ``_agent_selector.reset()``
    on env reset — and never ``reinit`` — therefore keep working across
    episodes even after every agent has been dead-stepped out.

    Example:
        >>> from pettingzoo.utils import AgentSelector
        >>> agent_selector = AgentSelector(agent_order=["player1", "player2"])
        >>> agent_selector.reset()
        'player1'
        >>> agent_selector.next()
        'player2'
        >>> agent_selector.is_last()
        True
        >>> agent_selector.reinit(agent_order=["player2", "player1"])
        >>> agent_selector.next()
        'player2'
        >>> agent_selector.is_last()
        False
        >>> agent_selector.add_agent("player3")
        >>> agent_selector.is_last()
        False
    """

    def __init__(self, agent_order: list[Any]):
        self.reinit(agent_order)

    def reinit(self, agent_order: list[Any]) -> None:
        """Reinitialize to a new order.

        The order is copied, so later mutations of ``agent_order`` by the caller
        do not silently change the cycle. The copy is also remembered as the
        baseline that :meth:`reset` restores.
        """
        self.agent_order = list(agent_order)
        self._original_agent_order = list(agent_order)
        self._current_agent = 0
        self.selected_agent = 0

    def add_agent(self, agent: Any) -> None:
        """Add an agent to the end of the cycle.

        Episode-local: :meth:`reset` will drop the agent again unless
        :meth:`reinit` is called with it included.

        Raises:
            ValueError: If the agent is already in the cycle. Duplicates break
                the selector's invariants: :meth:`remove_agent` would drop only
                the first copy, and :meth:`is_first` / :meth:`is_last` compare by
                value, so they would fire on the wrong turn.
        """
        if agent in self.agent_order:
            raise ValueError(f"agent {agent!r} is already in the cycle")
        self.agent_order.append(agent)

    def remove_agent(self, agent: Any) -> None:
        """Remove an agent from the cycle.

        The turn order of the remaining agents is unchanged: :meth:`next`
        returns the agent it would have returned before the removal, or the one
        after it if that is the agent being removed.

        Episode-local: :meth:`reset` restores the agent if it was in the order
        last passed to :meth:`reinit`.

        Raises:
            ValueError: If the agent is not in the cycle, matching
                ``list.remove``. Callers that cannot know whether the agent is
                still there should check ``agent in selector.agent_order`` first.
        """
        index = self.agent_order.index(agent)
        del self.agent_order[index]
        # _current_agent is the index next() will select, so it has to follow
        # that agent when the list shifts, and wrap if the tail was removed.
        if index < self._current_agent:
            self._current_agent -= 1
        elif self._current_agent == len(self.agent_order):
            self._current_agent = 0

    def reset(self) -> Any:
        """Reset to the order last passed to :meth:`reinit`.

        Mid-episode :meth:`add_agent` / :meth:`remove_agent` mutations are
        undone, so a second env episode can start cleanly even if the previous
        one dead-stepped every agent out of the cycle.

        Returns:
            The first agent of the restored order, already selected. This is a
            step through the cycle, not just a rewind, so it is the value envs
            assign to ``agent_selection``.
        """
        self.reinit(self._original_agent_order)
        return self.next()

    def next(self) -> Any:
        """Get the next agent.

        Returns:
            The agent that is now selected.
        """
        self._current_agent = (self._current_agent + 1) % len(self.agent_order)
        self.selected_agent = self.agent_order[self._current_agent - 1]
        return self.selected_agent

    def is_last(self) -> bool:
        """Check if the current agent is the last agent in the cycle."""
        return self.selected_agent == self.agent_order[-1]

    def is_first(self) -> bool:
        """Check if the current agent is the first agent in the cycle."""
        return self.selected_agent == self.agent_order[0]

    @override
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, AgentSelector):
            return NotImplemented

        return (
            self.agent_order == other.agent_order
            and self._original_agent_order == other._original_agent_order
            and self._current_agent == other._current_agent
            and self.selected_agent == other.selected_agent
        )


class agent_selector(AgentSelector):
    """Deprecated version of AgentSelector. Use that instead."""

    def __init__(self, *args, **kwargs):
        warn(
            "agent_selector is deprecated, please use AgentSelector",
            DeprecationWarning,
        )
        super().__init__(*args, **kwargs)
