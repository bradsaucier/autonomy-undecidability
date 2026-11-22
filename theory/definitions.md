# Definitions

## 1 Partial computable function

A partial computable function is a function computed by a program that may fail to halt on some inputs. On inputs where it halts, it produces an output.

## 2 Semantic property

Here a property is semantic if it depends only on the partial input-output
function the program computes. Its set of program indices is extensional
because programs that compute the same partial function agree on membership.

## 3 Nontrivial property

A property is nontrivial if there exists at least one program that has the property and at least one program that does not.

## 4 Rice's Theorem

For a standard effective numbering of programs, Rice's Theorem states that
membership in every nontrivial extensional set of program indices is
undecidable.

## 5 Halting Problem

The Halting Problem asks whether a given program halts on a given input. It is undecidable.

## 6 Many-one reduction

A many-one reduction from problem A to problem B is a computable function f such that x is in A if and only if f(x) is in B. If such an f exists and B is decidable, then A would be decidable.

## 7 Bounded episodes and grid reachability

The demo uses a concrete property over bounded runs in a toy environment.

7.1 Safety requires that the initial position and subsequent trace avoid hazards.

7.2 Bounded liveness in the legacy episode is the policy's signal on moving
onto a goal before the episode ends. Starting on a goal does not trigger
the legacy signal. The comparison reports goal presence in the trace and
the signal separately.

These definitions describe the toy episode's observable behavior.

7.3 Grid reachability asks whether a start connects to a goal through
passable cells. Given a finite static grid and equal-cost orthogonal moves,
BFS decides reachability and returns a route of minimum length if one exists.

7.4 The episode observes positions and the policy's success signal. The
proof note uses a separate observation model based on partial functions.
