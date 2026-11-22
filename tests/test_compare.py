from __future__ import annotations

import runpy
import sys

import pytest

from computational_autonomy import compare
from computational_autonomy.cli import build_default_environment, main as legacy_main
from computational_autonomy.compare import ReplayResult, main, render_overlay, replay_route
from computational_autonomy.environment import Cell, Environment
from computational_autonomy.machine import Machine, MachineProgram
from computational_autonomy.planner import plan_bfs
from computational_autonomy.reduction import ReductionController


@pytest.mark.parametrize(
    ("preset", "program", "bound", "success", "steps"),
    [
        ("default", "halt", "200", False, 60),
        ("open", "halt", "200", True, 8),
        ("default", "loop", "200", False, 60),
        ("default", "halt", "9", False, 60),
    ],
)
def test_legacy_cli_output(
    preset: str,
    program: str,
    bound: str,
    success: bool,
    steps: int,
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert legacy_main(["--preset", preset, "--program", program, "--bound", bound]) == 0
    assert capsys.readouterr().out == f"\nsafe=True\nsuccess={success}\nsteps={steps}\n"


def test_overlay_uses_the_baseline_trace_and_route() -> None:
    env = build_default_environment("default")
    controller = ReductionController(Machine(MachineProgram.HALT, x=10), bound=200)
    safe, success, trace = controller.run_episode(env, max_steps=60)
    assert (safe, success) == (True, False)
    assert trace == [(0, 0), (0, 1)] * 30 + [(0, 0)]
    assert render_overlay(env, trace, plan_bfs(env).route) == [
        "SbX..",
        "*H.X.",
        "*.X..",
        "*X..G",
        "*****",
    ]

    env = Environment.from_strings(["..G"], (0, 0))
    route = plan_bfs(env).route
    assert render_overlay(env, route, route) == ["S+G"]


@pytest.mark.parametrize(
    ("budget", "expected"),
    [
        (0, ReplayResult((0, 0), 0, False, 0)),
        (8, ReplayResult((4, 4), 8, False, 0)),
        (9, ReplayResult((3, 4), 9, True, 0)),
        (60, ReplayResult((3, 4), 9, True, 0)),
    ],
)
def test_route_replay(budget: int, expected: ReplayResult) -> None:
    env = build_default_environment("default")
    assert replay_route(env, plan_bfs(env).route, budget) == expected


def test_replay_arrival_at_start_and_hazard_entries() -> None:
    goal = Environment.from_strings(["G"], (0, 0))
    assert replay_route(goal, ((0, 0),), budget=0) == ReplayResult((0, 0), 0, True, 0)
    env = Environment.from_strings([".HG"], (0, 0))
    assert replay_route(env, ((0, 0), (0, 1), (0, 2)), budget=2) == ReplayResult((0, 2), 2, True, 1)


def test_replay_rejects_negative_budget_and_illegal_steps() -> None:
    env = Environment.from_strings([".XG"], (0, 0))
    with pytest.raises(ValueError, match="nonnegative"):
        replay_route(env, ((0, 0),), budget=-1)
    with pytest.raises(ValueError, match="environment's start"):
        replay_route(env, (), budget=0)
    for target in ((0, 1), (0, 2), (0, -1)):
        with pytest.raises(ValueError, match="illegal route step"):
            replay_route(env, ((0, 0), target), budget=1)


@pytest.mark.parametrize(
    ("cell", "start"),
    [(Cell.GOAL, (0, 5)), (Cell.OBSTACLE, (0, 0))],
    ids=["outside_grid", "blocked"],
)
def test_replay_rejects_illegal_start(cell: Cell, start: tuple[int, int]) -> None:
    with pytest.raises(ValueError, match="illegal route start"):
        replay_route(Environment([[cell]], start), (start,), budget=0)


def test_comparison_module_entrypoint(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    module_name = "computational_autonomy.compare"
    monkeypatch.setattr(sys, "argv", [module_name])
    monkeypatch.delitem(sys.modules, module_name)
    with pytest.raises(SystemExit) as caught:
        runpy.run_module(module_name, run_name="__main__")
    assert caught.value.code == 0
    report = capsys.readouterr().out
    assert "actions=60 moves=60 distinct_positions=2" in report
    assert "status=found length=9 discovered=15 expanded=13" in report
    assert "move budget=8): goal_reached=False moves=8 end=(4, 4)" in report
    assert "move budget=9): goal_reached=True moves=9 end=(3, 4)" in report


def test_comparison_reports_when_no_route_exists(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    env = Environment.from_strings([".XG"], (0, 0))
    monkeypatch.setattr(compare, "build_default_environment", lambda _preset: env)
    assert main([]) == 0
    report = capsys.readouterr().out
    assert "status=no_route length=None discovered=1 expanded=1" in report
    assert "Map-only replay: no route to execute" in report


@pytest.mark.parametrize("machine_args", [["--program", "loop"], ["--bound", "9"]])
def test_comparison_keeps_the_planner_independent(
    machine_args: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    assert main([*machine_args, "--budget", "9"]) == 0
    report = capsys.readouterr().out
    assert "no halt within bound" in report
    assert "actions=60 moves=0 distinct_positions=1" in report
    assert "status=found length=9" in report
    assert "Map-only replay (move budget=9): goal_reached=True" in report


@pytest.mark.parametrize("args", [["--budget", "-1"], ["--bound", "-1"], ["--max-steps", "0"]])
def test_comparison_rejects_invalid_limits(args: list[str]) -> None:
    with pytest.raises(SystemExit) as caught:
        main(args)
    assert caught.value.code == 2
