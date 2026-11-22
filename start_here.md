# Start Here

## 1 The question

Many goals can be phrased like this: given a program that controls an agent, decide whether it will reliably reach its objective without unsafe behavior. If we ask for a universal algorithm that answers this question correctly for every possible program, we run into a formal barrier.

## 2 The formal barrier

A property is extensional over partial functions when programs that compute
the same partial function agree on whether they have it. It is nontrivial
when it holds for at least one program and fails for at least one program.

Rice's Theorem rules out a general test for membership in such a property.
Applying it to autonomy requires a definition that satisfies both conditions.

## 3 The reduction idea

The proof note connects a decision procedure for such a property to the
Halting Problem.

1. Choose the property or its complement so the everywhere-undefined function is outside it.
2. Pick a witness inside the chosen property.
3. Generate a program that first runs the given computation and then runs the witness if the first computation halts.
4. If the first computation runs forever, the generated program stays in that computation on every input.
5. A decider for the property would tell us which of those behaviors the generated program has and would therefore decide halting.

## 4 What the demo implements

The demo checks whether one of two toy machine programs halts within B
steps. A halt enables the local movement policy. Otherwise the controller
stays put. The default grid exposes a limit of the local policy. It moves
between two safe cells until the action budget runs out.

The BFS planner uses the whole map and finds a shortest safe route of nine
moves. The comparison replays that route under separate movement budgets
of eight and nine. It reaches the goal on the ninth move. These results
hold for the finite, static grid in the demo.

## 5 Where to look next

- Read the [proof note](theory/proof_note.md) for the reduction and its assumptions.
- See [definitions](theory/definitions.md) for terms.
- Run [the planner comparison](README.md#planner-comparison) for the default grid demonstration.
