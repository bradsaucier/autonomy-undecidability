from __future__ import annotations

import argparse
import platform
from collections.abc import Sequence
from dataclasses import dataclass

from .cli import build_default_environment
from .controller import step
from .environment import Cell, Environment
from .machine import Machine, MachineProgram
from .planner import NEIGHBOR_ORDER, Position, plan_bfs
from .reduction import ReductionController


@dataclass(frozen=True)
class ReplayResult:
    end: Position
    moves: int
    goal_reached: bool
    hazard_entries: int


def replay_route(env: Environment, route: tuple[Position, ...], budget: int) -> ReplayResult:
    """Replay the available route prefix, counting entries into hazard cells."""
    if budget < 0:
        raise ValueError("movement budget must be nonnegative")
    if not route or route[0] != env.start:
        raise ValueError("route must start at the environment's start")

    pos = env.start
    if not env.in_bounds(*pos) or env.is_blocked(*pos):
        raise ValueError(f"illegal route start at {pos}")

    limit = min(budget, len(route) - 1)
    moves = hazard_entries = 0
    while moves < limit and not env.is_goal(*pos):
        target = route[moves + 1]
        adjacent = any(step(pos, action) == target for action in NEIGHBOR_ORDER)
        if not adjacent or not env.in_bounds(*target) or env.is_blocked(*target):
            raise ValueError(f"illegal route step from {pos} to {target}")
        pos = target
        moves += 1
        if env.is_hazard(*pos):
            hazard_entries += 1

    return ReplayResult(pos, moves, env.is_goal(*pos), hazard_entries)


def render_overlay(
    env: Environment, trace: Sequence[Position], route: Sequence[Position]
) -> list[str]:
    baseline_cells = set(trace)
    route_cells = set(route)
    rows = []
    for r, row in enumerate(env.grid):
        line = []
        for c, cell in enumerate(row):
            pos = (r, c)
            if pos == env.start:
                line.append("S")
            elif cell != Cell.EMPTY:
                line.append(cell.value)
            elif pos in route_cells:
                line.append("+" if pos in baseline_cells else "*")
            else:
                line.append("b" if pos in baseline_cells else cell.value)
        rows.append("".join(line))
    return rows


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m computational_autonomy.compare",
        description="Compare the local controller with a BFS route.",
    )
    parser.add_argument("--preset", choices=("default", "open"), default="default")
    parser.add_argument("--program", choices=("halt", "loop"), default="halt")
    parser.add_argument("--x", type=int, default=10)
    parser.add_argument("--bound", type=int, default=200, help="toy machine step bound")
    parser.add_argument("--max-steps", type=int, default=60, help="baseline action limit")
    parser.add_argument(
        "--budget", type=int, action="append", help="replay move limit (repeatable)"
    )
    args = parser.parse_args(argv)
    if args.bound < 0 or args.max_steps <= 0:
        parser.error("--bound must be nonnegative and --max-steps must be positive")
    if args.budget and any(budget < 0 for budget in args.budget):
        parser.error("--budget must be nonnegative")

    env = build_default_environment(args.preset)
    machine = Machine(MachineProgram(args.program), x=args.x)
    halted = machine.simulate(args.bound) is not None
    safe, success, trace = ReductionController(machine, args.bound).run_episode(env, args.max_steps)
    plan = plan_bfs(env)

    order = ",".join(action.name for action in NEIGHBOR_ORDER)
    gate = "halted within bound" if halted else "no halt within bound"
    print(f"{args.preset} grid ({env.height}x{env.width}) | Python {platform.python_version()}")
    print(f"Machine gate: program={args.program} x={args.x} bound={args.bound} ({gate})")
    print()
    print("\n".join(render_overlay(env, trace, plan.route)))
    print("S start  G goal  X obstacle  H hazard  b baseline  * route  + both")
    print()

    moves = sum(before != after for before, after in zip(trace, trace[1:]))
    reached = any(env.is_goal(*pos) for pos in trace)
    print(
        f"Baseline (action limit={args.max_steps}): safe={safe} goal_reached={reached} "
        f"success_signal={success} actions={len(trace) - 1} moves={moves} "
        f"distinct_positions={len(set(trace))}"
    )
    print(
        f"Map-only BFS ({order}): status={plan.status.value} length={plan.length} "
        f"discovered={plan.discovered} expanded={plan.expanded}"
    )

    length = plan.length
    if length is None:
        print("Map-only replay: no route to execute")
    else:
        budgets = args.budget or ([length - 1, length] if length else [0])
        for budget in budgets:
            result = replay_route(env, plan.route, budget)
            print(
                f"Map-only replay (move budget={budget}): goal_reached={result.goal_reached} "
                f"moves={result.moves} end={result.end} hazard_entries={result.hazard_entries}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
