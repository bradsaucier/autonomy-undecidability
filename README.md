# Computational Autonomy and Undecidability

> [!IMPORTANT]
> BLUF: This repo demonstrates the reduction pattern in runnable form under explicit bounds. It does not solve the Halting Problem, and it is not a safety certification tool for real autonomous systems.

[![quality-gate](https://github.com/bradsaucier/autonomy-undecidability/actions/workflows/quality_gate.yml/badge.svg)](https://github.com/bradsaucier/autonomy-undecidability/actions/workflows/quality_gate.yml)

The [planner comparison](#planner-comparison) shows why the default controller
can stay safe for 60 actions without getting any closer to the goal.

The [CS 499 case study](https://bradsaucier.com/cs499-show-your-work/artifacts/algorithms/) includes the nine-move replay, the queue-entry comparison on a separate open grid, and the corrected proof note. The route result applies to a known, static grid with equal move costs.

## Mission dashboard

| Item               | Status                                                                                                                |
|--------------------|-----------------------------------------------------------------------------------------------------------------------|
| Primary objective  | Illustrate the theoretical limits of verifying autonomous software by enacting a bounded reduction.                   |
| Core claim         | Rice's Theorem applies if the autonomy property is nontrivial and depends only on the partial function computed by the program. |
| What is implemented| Toy machine check, bounded controller episode, and a shortest-route planner for a known static grid. |
| What is not        | Any unbounded decider for halting or autonomy.                                                                        |
| Runtime            | Python 3.10+ (CI runs 3.10, 3.11, 3.12). Repo defaults to Python 3.12 via `.python-version`.                         |
| Fastest install    | `uv` workflow (matches CI).                                                                                           |

## Mission overview (first 60 seconds)

Objective - Illustrate the theoretical limits of verifying autonomous software by enacting a bounded reduction.

Core claim - For a nontrivial property of computed partial functions, Rice's
Theorem rules out a general decider over arbitrary programs. The demo illustrates
a separate, bounded policy selection and grid search.

What you will do here - Run a small Python demo that:
1) Checks whether the selected toy program `P(x)` halts within `B` steps.
2) Chooses one of two controller policies based on that bounded outcome.
3) Runs a finite grid episode and reports hazard safety and the policy's success signal.

## Choose your path (hub and spoke)

| If your mission is                      | Go to                                             |
|-----------------------------------------|---------------------------------------------------|
| Run it now                              | [Execution](#execution---quick-start)             |
| Trace the reduction (theory to code)    | [Concept of operations](#concept-of-operations-conops) |
| Audit scope and limits (skeptic mode)   | [Scope and constraints](#scope-and-constraints)   |
| Read the proof sketch                   | [Theory notes](#theory-notes)                     |
| Navigate the codebase                   | [Repository map](#repository-map)                 |

## SMEAC map (operator navigation)

| SMEAC element          | In this README                                     |
|------------------------|----------------------------------------------------|
| Situation              | Mission overview, scope and constraints            |
| Mission                | Capability profile (what is checked, and what is not) |
| Execution              | Quick start, CLI reference, interpreting outputs   |
| Admin and logistics    | Requirements, verification, troubleshooting        |
| Command and signal     | Provenance and disclaimer                          |

## Scope and constraints

This README is a funnel, not a filter. Two statements are non-negotiable:

1) This repository does not solve the Halting Problem.
   a) It implements an exact bounded check: "halts within B steps" vs "has not halted within B steps yet."

2) This repository is not a safety certification tool for real autonomous systems.
   a) The environment is a fixed toy grid world to make the reduction structure inspectable.
   b) Any language about "autonomy" is computational and semantic, not a claim about real-world operational safety.

What you can verify here (bounded):
1) Given a chosen witness program and input, whether `P(x)` halts within `B` steps.
2) Given the constructed controller and a finite episode limit, whether the agent stays safe and reaches the goal (bounded autonomy check).

What you cannot verify here (unbounded):
1) Whether an arbitrary program halts (full halting).
2) Whether an arbitrary agent is safe and reaches the goal for all time and all inputs (full computational autonomy).

> [!IMPORTANT]
> Non-affiliation: This is personal academic work. It is not affiliated with, endorsed by, funded by, or representative of any employer, government organization, or agency. See [DISCLAIMER.md](DISCLAIMER.md).

## Execution - Quick start

The CI pipeline uses `uv` to install dependencies and run checks.

### Option A (recommended) - `uv` workflow (matches CI)

1) Install `uv`:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

2) Create a development environment:
```bash
uv sync --dev
```

3) Run the two canonical cases:
```bash
uv run autonomy-demo --program halt --x 10 --bound 200 --max-steps 60 --render
uv run autonomy-demo --program loop --x 10 --bound 200 --max-steps 60 --render
```

> [!NOTE]
> Loop case nuance: For the provided `loop` witness, the correct bounded outcome is "did not halt within B steps." For an arbitrary program, "did not halt within B steps" is a timeout observation, not a proof of infinite looping.

### Option B (fallback) - classic `venv` + `pip`

Unix:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install .
autonomy-demo --program halt --x 10 --bound 200 --max-steps 60 --render
```

Windows PowerShell:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install .
autonomy-demo --program halt --x 10 --bound 200 --max-steps 60 --render
```

If activation fails due to ExecutionPolicy:
```powershell
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process
```

Development install (pip):
```bash
pip install -e ".[dev]"
```

## How to interpret outputs

The CLI prints three summary lines:

| Field             | Meaning                                                                                                                                            |
|------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------|
| `safe` | True if the initial cell and all subsequent positions are free of hazards. |
| `success` | True if the policy signalled success by moving onto a goal. The legacy controller does not signal success at the initial position. |
| `steps` | Number of actions, including `STAY`. |

With `halt` inside the machine bound, the controller uses its local policy.
On the default map it cycles between two safe cells and returns `success=False`.
The loop case and a machine bound below the required number of steps also
return `success=False`, with stationary traces.

Open preset with `--program halt --x 10 --bound 200 --max-steps 60`:
```text
safe=True
success=True
steps=8
```

## Planner comparison

Run the comparison from the repository root after installing the package.

```bash
python -m computational_autonomy.compare --preset default --program halt --x 10 --bound 200 --max-steps 60 --budget 8 --budget 9
```

With `uv`, prefix the command with `uv run`. The same example runs with
`python -m computational_autonomy.compare` and no arguments. To run from
source on PowerShell, set `$env:PYTHONPATH = "src"`.

```text
SbX..
*H.X.
*.X..
*X..G
*****
```

`S` marks the start, `G` the goal, and `b` the other position in the baseline
cycle. The stars mark the interior of the BFS route. The baseline takes 60
actions and visits two distinct positions. BFS finds a nine-move route after
discovering 15 cells and expanding 13. With a budget of eight moves, the
replay ends at `(4, 4)`, one move short. With nine, it reaches the goal at
`(3, 4)`. Both replays record zero hazard entries.

The baseline uses the machine gate and examines adjacent cells as it moves.
The planner and replay work from the full map regardless of the gate. The
comparison labels both as map-only.

| Value | What it measures |
| --- | --- |
| `--bound` | Step limit for the toy machine's halting check |
| `--max-steps` | Baseline actions allowed, including `STAY` |
| `discovered`, `expanded` | Cells recorded and cells whose neighbors were examined |
| `--budget` | Moves allowed in the route replay |

The FIFO queue removes cells in order of distance from the start. Recording
a cell's predecessor when it is enqueued keeps it from entering the queue
twice. The first goal removed from the queue has minimum distance. Its
predecessors give the route. If the queue empties, the reachable component
contains no goal. The fixed neighbor order is right, down, left, up. It
resolves ties between shortest routes without changing their length.

Discovered cells include the start and all other cells entered in the
predecessor map. Expanded cells are those whose neighbors were examined. A
dequeued goal counts as discovered and ends the search before expansion.
The start on a goal yields a route of length zero. An out-of-bounds, blocked,
or hazardous start gets an invalid-start result.

For a finite, static rectangular grid with unit-cost moves, the search
takes expected `O(V + E)` time and `O(V)` auxiliary space, where `V` is
the number of passable cells and `E` the number of legal edges. Each
expansion checks four neighbors, dictionary lookups take expected constant
time, and route reconstruction takes time proportional to the route length.
The planner also checks row widths in `O(rows)` time. The legacy policy
uses constant local state, and its episode uses up to `O(max_steps)` space
for the returned trace. The planner's extra search state and full-map access
are the costs of its reachability and shortest-route guarantees.

See [Graph Algorithms, Shortest Path Tree](https://people.engr.tamu.edu/andreas-klappenecker/csce411-s15/csce411-graphs1.pdf)
and the [Python deque documentation](https://docs.python.org/3.12/library/collections.html#collections.deque).

## Capability profile

This project distinguishes two levels of autonomy reasoning:

| Level                      | Decision question                                                                 | Implemented here              |
|---------------------------|-----------------------------------------------------------------------------------|-------------------------------|
| Bounded halting            | Does the selected toy program halt within `B` steps? | Yes, for the two built-in programs |
| Bounded episode            | Was the trace hazard-free, and did the policy signal success? | Yes |
| Grid reachability          | Is there a safe route on the known static grid, and how short can it be? | Yes, via BFS |
| Unbounded computational autonomy | The agent always achieves the objective safely across all time and inputs    | No (target of the theory claim) |

The executable checks apply to the toy machine and the finite grid. The
unbounded autonomy question requires a separate property and observation model.

## Concept of operations (CONOPS)

### Reduction plan (operational description)

1) Input `P` and `x`.
2) Check whether the chosen toy program halts within `B` steps.
3) If `P(x)` halts within `B`, select Goal Seeking Policy.
4) If `P(x)` does not halt within `B`, treat that as a timeout at the bound and select Inert Policy (fails liveness by design).
5) Run the controller in the grid world for at most `max-steps` and evaluate bounded autonomy.

The toy machine's closed-form check selects a policy for the finite episode.
The proof note states the assumptions needed to claim undecidability for an
unbounded property of arbitrary programs.

### Visual flow

```mermaid
flowchart TD
  P[Program P and input x]
  Sim[Check toy program within B steps]
  Halt[Halts within B]
  NoHalt[No halt observed within B]
  Goal[Run Goal Seeking Policy]
  Inert[Run Inert Policy]
  Eval[Evaluate Bounded Autonomy]

  P --> Sim
  Sim -->|halts within B| Halt
  Sim -->|no halt within B| NoHalt
  Halt --> Goal
  NoHalt --> Inert
  Goal --> Eval
  Inert --> Eval
```

### Key terminology (plain language, then tight)

<details>
<summary>Open terminology</summary>

Undecidability (plain):
A problem is undecidable if no program can solve it correctly for every possible input. This is not "slow" or "hard." It is impossible in principle.

Undecidability (tight):
A language `L` is undecidable if there is no Turing machine that halts on all inputs and correctly decides membership in `L`.

Rice's Theorem (plain):
There is no general test for a property that depends only on the computed
partial function and holds for some such functions but fails for others.

Rice's Theorem (tight):
For any nontrivial set of partial computable functions `S` (neither empty nor all of them), the problem of deciding whether a given program computes a function in `S` is undecidable.

Many-one reduction (plain):
A reduction converts instances of one problem into instances of another. If you could solve the second, you could solve the first. If the first is impossible, the second must also be impossible.

Many-one reduction (tight):
`A <=m B` if there exists a computable function `f` such that for all strings `w`, `w in A` iff `f(w) in B`.

Semantic property (plain):
A property about what a program does (its behavior), not the exact source code text.

Computational autonomy (this repo's usage):
For a proposed unbounded definition, specify the observable behavior and
show that the property is nontrivial and extensional in the chosen model.

Bounded autonomy (this repo's implementation):
The demo records hazard safety through the episode and whether the policy
signalled goal arrival. The action and machine bounds are separate inputs.

</details>

## Theory to code traceability (claim - location - observation)

Use this to connect the math story to concrete artifacts.

| Claim or artifact                                      | Where in code                                  | What you can observe                                                                 |
|-------------------------------------------------------|------------------------------------------------|--------------------------------------------------------------------------------------|
| Bounded halting check: halt within B vs timeout at B   | `src/computational_autonomy/machine.py`        | `--bound B` affects whether the controller branches to goal-seeking vs inert         |
| Reduction branch (policy selection) | `src/computational_autonomy/reduction.py` | A halt within the bound enables the local policy. The outcome depends on the map and action limit. |
| Episode evaluation | `src/computational_autonomy/reduction.py` | The episode returns hazard safety, the success signal, and the trace. |
| Shortest route | `src/computational_autonomy/planner.py` | BFS returns a route or an explicit reason for its absence. |
| CLI wiring and defaults                                | `src/computational_autonomy/cli.py`            | Defaults: `x=10`, `bound=200`, `max-steps=60`                                        |

## Execution details (CLI reference)

Console script:
```bash
autonomy-demo --program halt --x 10 --bound 200 --max-steps 60 --render
```

Module invocation:
```bash
python -m computational_autonomy.cli --program halt --x 10 --bound 200 --max-steps 60 --render
```

Argument summary (high signal):

| Argument      | Purpose                                 | Notes                                 |
|--------------|------------------------------------------|---------------------------------------|
| `--program`  | selects a sample machine program         | for example `halt` or `loop`          |
| `--x`        | input value to the machine program       | integer                               |
| `--bound`    | step bound `B` for the toy machine check | independent of the grid action limit |
| `--max-steps`| maximum episode length for the environment run | separate from `--bound`         |
| `--render`   | prints a textual view of the grid environment and agent movement | operator visualization |

In short:
1) `--bound` determines whether the toy machine halts within the modelled number of steps.
2) `--max-steps` controls how long you let the agent act in the environment before declaring failure on liveness.

## Repository map

| Area                          | Path                                       | Purpose                                                                 |
|------------------------------|--------------------------------------------|-------------------------------------------------------------------------|
| Machine model | `src/computational_autonomy/machine.py` | closed-form bounded halting check for two toy programs |
| Reduction logic              | `src/computational_autonomy/reduction.py`  | runs the machine once, selects goal-seeking or inert policy             |
| Environment | `src/computational_autonomy/environment.py` | grid, cell queries, and rendering |
| BFS planner | `src/computational_autonomy/planner.py` | shortest safe routes on static rectangular grids |
| Comparison | `src/computational_autonomy/compare.py` | overlay, baseline and BFS counts, and budgeted replays |
| CLI                          | `src/computational_autonomy/cli.py`        | wires everything and exposes `autonomy-demo`                            |
| Theory entry point           | [start_here.md](start_here.md)             | entry point for the theory sequence                                     |
| Definitions                  | [theory/definitions.md](theory/definitions.md) | project definitions and terminology                               |
| Proof sketch                 | [theory/proof_note.md](theory/proof_note.md) | proof sketch connecting Rice's Theorem, halting reduction, and computational autonomy |

## Theory notes

### Rice's Theorem

For a standard effective numbering of programs, Rice's Theorem makes
membership in every nontrivial extensional index set undecidable. Here
extensionality means that programs computing the same partial function
agree on membership. Autonomy claims that depend on timing or intermediate
actions need an observation model and a justification for applying the theorem.

### Reduction argument (why halting shows up)

Choose the property or its complement so it excludes the everywhere-undefined
function. Construct a program that simulates `P(x)` and, if the simulation
halts, runs a witness in that chosen property. If the simulation runs forever,
the constructed program diverges on every input. The
[proof note](theory/proof_note.md) gives the full argument.

The executable demo uses a bounded toy check to illustrate policy selection.
The default baseline episode shows that enabling the local policy can still
leave the goal unreached. The planner gives a separate reachability result
for that finite map.

## Practical implications

The undecidability result applies under the conditions in the proof note.
Restricted models can support stronger guarantees, as the shortest-route
result does on a known static grid.

In practice, assurance for autonomous systems comes from:
1) Time limits and watchdog bounds.
2) Finite state abstractions and restricted models.
3) Contract-based reasoning and compositional proofs.
4) Targeted verification of specific bounded properties.

## Verification (local quality gate)

CI runs:
1) `ruff check .` and `ruff format --check .`
2) `mypy src` (strict)
3) `pytest --cov` with coverage gate at 85 percent

Ruff's rule selection is explicit so a change in the tool's defaults does
not change the lint policy. The historical script in `provenance/` is
excluded from linting and formatting.

Run locally with `uv`:
```bash
uv sync --dev
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pytest --cov
```

Run locally with `pip`:
```bash
pip install -e ".[dev]"
ruff check .
ruff format --check .
mypy src
pytest --cov
```

## Troubleshooting

| Symptom                   | Check                               | Corrective action                              |
|--------------------------|--------------------------------------|------------------------------------------------|
| No output appears         | environment active, install completed| re-run install, then rerun `autonomy-demo`     |
| CLI entry point not found | package not installed in environment | `pip install -e ".[dev]"`                      |
| Movement seems unexpected | environment settings                 | confirm default environment via `build_default_environment()` |
| Too many frames appear | `--render` prints each baseline position | lower `--max-steps` or omit `--render` |

## FAQ

<details>
<summary>Q: Does this mean meaningful autonomy guarantees are impossible?</summary>

A: The limits depend on the property and the model. BFS gives a shortest-route
guarantee for the static grid used here.

</details>

<details>
<summary>Q: Why does the code use a toy grid world?</summary>

A: The grid world keeps the environment finite, repeatable, and easy to inspect. That makes the reduction pattern visible without the noise of a full robotics or simulation stack.

</details>

<details>
<summary>Q: Does the bounded simulation approximate a halting oracle?</summary>

A: The check is exact within `B` steps for the two toy programs. A general
bounded run that reaches its limit leaves open what would happen later.

</details>

## Provenance and disclaimer

Author - Bradley Saucier
Status - personal academic work for research and learning.

This repository does not represent any employer, agency, or government organization. See [DISCLAIMER.md](DISCLAIMER.md).
