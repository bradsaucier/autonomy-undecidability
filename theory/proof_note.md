# Proof note on computational autonomy

## 1. Model

Let each program index `e` in a standard effective numbering denote the partial
function `phi_e`. A set of indices `A` is extensional if programs that compute
the same partial function agree on membership in `A`. It is nontrivial if at
least one program index belongs to `A` and at least one does not.

If a proposed definition of computational autonomy gives such an index set,
Rice's Theorem says that membership in it is undecidable.

## 2. Reduction from halting

Let `bottom` denote the partial function that is undefined on every input.
Choose `C = A` if `A` excludes the indices for `bottom`. Otherwise choose
`C` to be the complement of `A`. In either case `C` is extensional and
nontrivial, excludes `bottom`, and is decidable exactly when `A` is.
Choose a program index `w` in `C`.

Given a program index `e` and input `x`, generate the index `g(e, x)` of a
program with the following instructions on input `y`.

1. Simulate `e` on `x`.
2. If the simulation halts, run `w` on `y` and pass through its output.

Generating the index is a total computable operation. The simulation runs
only when the generated program runs. If `e` halts on `x`, the generated
program computes `phi_w`, so its index belongs to `C`. If `e` diverges on
`x`, the generated program remains in the simulation on every input and
computes `bottom`, so its index lies outside `C`.

Thus `e` halts on `x` exactly when `g(e, x)` belongs to `C`. A decider
for `A` would decide `C` and therefore decide halting.

The [original paper](autonomy_undecidability_paper.pdf) uses the same
simulate-then-emulate construction in Theorem 4 (pp. 6-7). Its direct proof
assumes that the everywhere-undefined function is outside the proposed
autonomy property. The complement above handles the case where it is inside.

## 3. Scope of the claims

For an autonomy claim, specify the observable behavior and justify both
extensionality and nontriviality in that model. For example, two programs
can compute the same partial function while reaching their outputs at
different times. A claim about response time needs its own proof in a model
that observes time. The same requirement applies to claims that depend on
traces or intermediate actions.

The Python demo makes bounded checks. The toy machine performs a
closed-form check for its two built-in programs and the episode records
hazard safety and the controller's success signal through its action limit.
Separately, BFS decides reachability on a finite, known, static grid and
returns a shortest route when one exists. Replaying a route checks arrival
under a specified move budget. These results apply to the grid model.

For the theorem and the index-set proof, see
[Rice (1953)](https://doi.org/10.1090/S0002-9947-1953-0053041-6) and
[Many-one Reduction, Proposition 7.6](https://www.andrew.cmu.edu/user/kk3n/complearn/chapter7.pdf).
