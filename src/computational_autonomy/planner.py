from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from enum import Enum

from .controller import Action, step
from .environment import Environment

Position = tuple[int, int]
NEIGHBOR_ORDER = (Action.RIGHT, Action.DOWN, Action.LEFT, Action.UP)


class PlanStatus(str, Enum):
    FOUND = "found"
    NO_ROUTE = "no_route"
    INVALID_START = "invalid_start"


@dataclass(frozen=True)
class PlanResult:
    """A found route includes both endpoints. Other outcomes have an empty route and no length."""

    status: PlanStatus
    route: tuple[Position, ...]
    discovered: int
    expanded: int

    @property
    def length(self) -> int | None:
        return len(self.route) - 1 if self.route else None


def plan_bfs(env: Environment, start: Position | None = None) -> PlanResult:
    """Find a shortest safe route on a rectangular grid that stays fixed during search."""
    width = env.width
    if width == 0 or any(len(row) != width for row in env.grid):
        raise ValueError("planner requires a nonempty rectangular grid")

    origin = env.start if start is None else start
    if not _passable(env, origin):
        return PlanResult(PlanStatus.INVALID_START, (), discovered=0, expanded=0)

    frontier = deque([origin])
    predecessor: dict[Position, Position | None] = {origin: None}
    expanded = 0

    while frontier:
        current = frontier.popleft()
        if env.is_goal(*current):
            return PlanResult(
                PlanStatus.FOUND, _route_to(current, predecessor), len(predecessor), expanded
            )

        expanded += 1
        for action in NEIGHBOR_ORDER:
            neighbor = step(current, action)
            if neighbor not in predecessor and _passable(env, neighbor):
                # Record the parent before enqueueing so each cell enters the queue once.
                predecessor[neighbor] = current
                frontier.append(neighbor)

    return PlanResult(PlanStatus.NO_ROUTE, (), len(predecessor), expanded)


def _passable(env: Environment, pos: Position) -> bool:
    return env.in_bounds(*pos) and not env.is_blocked(*pos) and not env.is_hazard(*pos)


def _route_to(goal: Position, predecessor: dict[Position, Position | None]) -> tuple[Position, ...]:
    route = []
    current: Position | None = goal
    while current is not None:
        route.append(current)
        current = predecessor[current]
    route.reverse()
    return tuple(route)
