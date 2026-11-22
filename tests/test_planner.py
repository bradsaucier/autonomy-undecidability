from __future__ import annotations

from collections import deque
from math import inf
from random import Random

import pytest

from computational_autonomy import Cell, Environment, PlanResult, PlanStatus, plan_bfs, planner
from computational_autonomy.cli import build_default_environment

Position = tuple[int, int]


def test_default_route_and_search_counts() -> None:
    env = build_default_environment("default")
    expected = PlanResult(
        PlanStatus.FOUND,
        ((0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (4, 1), (4, 2), (4, 3), (4, 4), (3, 4)),
        discovered=15,
        expanded=13,
    )
    result = plan_bfs(env)
    assert result == expected
    assert plan_bfs(env) == result
    assert expected.length == 9


def test_open_grid() -> None:
    result = plan_bfs(build_default_environment("open"))
    assert result.route == (
        (0, 0),
        (0, 1),
        (0, 2),
        (0, 3),
        (0, 4),
        (1, 4),
        (2, 4),
        (3, 4),
        (4, 4),
    )
    assert (result.status, result.length, result.discovered, result.expanded) == (
        PlanStatus.FOUND,
        8,
        25,
        24,
    )


def test_each_cell_enters_the_frontier_once(monkeypatch: pytest.MonkeyPatch) -> None:
    appended: list[Position] = []

    class CountingDeque(deque[Position]):
        def append(self, item: Position) -> None:
            appended.append(item)
            super().append(item)

    monkeypatch.setattr(planner, "deque", CountingDeque)
    result = plan_bfs(build_default_environment("open"))
    assert len(appended) == len(set(appended)) == result.discovered - 1


@pytest.mark.parametrize(
    ("rows", "start", "route", "discovered", "expanded"),
    [
        (["G"], (0, 0), ((0, 0),), 1, 0),
        (["..", ".G"], (0, 0), ((0, 0), (0, 1), (1, 1)), 4, 3),
        (["..", "G."], (0, 0), ((0, 0), (1, 0)), 4, 2),
        (["G...G"], (0, 2), ((0, 2), (0, 3), (0, 4)), 5, 3),
        (["G....G"], (0, 2), ((0, 2), (0, 1), (0, 0)), 6, 4),
    ],
    ids=["start_on_goal", "tie_right_first", "dfs_trap", "equal_goals", "nearer_goal"],
)
def test_found_routes_and_tie_breaks(
    rows: list[str], start: Position, route: tuple[Position, ...], discovered: int, expanded: int
) -> None:
    result = plan_bfs(Environment.from_strings(rows, start))
    assert result == PlanResult(PlanStatus.FOUND, route, discovered, expanded)
    assert result.length == len(route) - 1


@pytest.mark.parametrize(
    ("rows", "reachable"),
    [
        (["..X..", "..X..", "XXX..", "....G", "....."], 4),
        ([".H", "HG"], 1),
        (["...", "..."], 6),
    ],
    ids=["walled", "hazard_wall", "no_goal"],
)
def test_no_route_expands_the_reachable_component(rows: list[str], reachable: int) -> None:
    result = plan_bfs(Environment.from_strings(rows, (0, 0)))
    assert result == PlanResult(PlanStatus.NO_ROUTE, (), reachable, reachable)
    assert result.length is None


@pytest.mark.parametrize("rows", [["X.G"], ["H.G"]])
def test_invalid_start_on_obstacle_or_hazard(rows: list[str]) -> None:
    result = plan_bfs(Environment.from_strings(rows, (0, 0)))
    assert result == PlanResult(PlanStatus.INVALID_START, (), 0, 0)
    assert result.length is None


def test_out_of_bounds_start_and_override() -> None:
    env = Environment(grid=[[Cell.EMPTY, Cell.GOAL]], start=(0, 5))
    invalid = PlanResult(PlanStatus.INVALID_START, (), 0, 0)
    assert plan_bfs(env) == invalid
    assert plan_bfs(env, (0, -1)) == invalid
    assert plan_bfs(env, (0, 1)) == PlanResult(PlanStatus.FOUND, ((0, 1),), 1, 0)


@pytest.mark.parametrize("grid", [[], [[]], [[Cell.EMPTY, Cell.EMPTY], [Cell.GOAL]]])
def test_unsupported_grid_shape(grid: list[list[Cell]]) -> None:
    with pytest.raises(ValueError, match="rectangular"):
        plan_bfs(Environment(grid, (0, 0)))


def test_saved_route_is_independent_of_later_grid_edits() -> None:
    env = Environment.from_strings([".G"], (0, 0))
    result = plan_bfs(env)
    env.grid[0][1] = Cell.OBSTACLE
    assert result.route == ((0, 0), (0, 1))
    assert plan_bfs(env).status is PlanStatus.NO_ROUTE


def _distance_and_component_size(rows: list[str], start: Position) -> tuple[int | None, int]:
    # Floyd-Warshall builds edges from the raw map rather than the planner's move helper.
    cells = [(r, c) for r, row in enumerate(rows) for c, glyph in enumerate(row) if glyph in ".G"]
    if start not in cells:
        return None, 0

    distances = [
        [0 if a == b else 1 if abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1 else inf for b in cells]
        for a in cells
    ]
    for via in range(len(cells)):
        for source in range(len(cells)):
            for target in range(len(cells)):
                distances[source][target] = min(
                    distances[source][target], distances[source][via] + distances[via][target]
                )

    from_start = distances[cells.index(start)]
    shortest = min(
        (from_start[i] for i, (r, c) in enumerate(cells) if rows[r][c] == "G"), default=inf
    )
    reachable = sum(distance < inf for distance in from_start)
    return (None if shortest == inf else int(shortest)), reachable


def test_shortest_distances_against_independent_oracle() -> None:
    rng = Random(230)
    for _ in range(200):
        height, width = rng.randint(1, 4), rng.randint(1, 4)
        rows = ["".join(rng.choices(".XHG", weights=(6, 2, 1, 1), k=width)) for _ in range(height)]
        start = (rng.randrange(height), rng.randrange(width))
        result = plan_bfs(Environment.from_strings(rows, start))
        expected, reachable = _distance_and_component_size(rows, start)

        assert result.length == expected, (rows, start, result)
        assert result.expanded <= result.discovered <= reachable
        if rows[start[0]][start[1]] in "XH":
            assert result == PlanResult(PlanStatus.INVALID_START, (), 0, 0)
        elif expected is None:
            assert result == PlanResult(PlanStatus.NO_ROUTE, (), reachable, reachable)
        else:
            assert result.status is PlanStatus.FOUND
            assert result.route[0] == start
            assert all(0 <= r < height and 0 <= c < width for r, c in result.route)
            assert all(rows[r][c] in ".G" for r, c in result.route)
            r, c = result.route[-1]
            assert rows[r][c] == "G"
            for (r1, c1), (r2, c2) in zip(result.route, result.route[1:]):
                assert abs(r1 - r2) + abs(c1 - c2) == 1
