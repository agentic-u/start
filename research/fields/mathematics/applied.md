---
field: mathematics
slug: applied
name: Applied and numerical mathematics
revision: draft-1
first_light: run 2026-12-04, macOS arm64, pass
---

# Applied and numerical mathematics

## Who this is for

Numerical analysts, scientific computing, optimisation, inverse problems and numerical linear algebra. Signals: condition number, preconditioner, Krylov, convergence order, mesh refinement, quadrature, regularisation, LP or MIP, Netlib, SuiteSparse. If their work is estimates, asymptotics or rigorous PDE analysis, use `analysis-pde`. Spectra of solvable models go to `math-physics`, inference from data to `statistics`, SAT and SMT to `logic-tcs`.

## Bench

Python 3.12.15 and uv 0.13.1, both probed. The dated receipt uses a managed Python and one shared package cache. The first-light script also carries inline script metadata, so `uv run first_light.py` builds its own pinned environment. Use the operator's one shared `UV_CACHE_DIR` for all script environments.

| Package | For |
| --- | --- |
| `numpy==2.5.5` | Dense linear algebra |
| `scipy==1.18.1` | Sparse matrices, CG and MINRES, least squares, ODE integrators |
| `mpmath==1.3.0` | Arbitrary precision quadrature, root finding, special functions |
| `python-flint==0.9.0` | Ball arithmetic (Arb), enclosures of functions, linear solves and eigenvalues |
| `highspy==1.16.1` | LP, MIP and QP with the HiGHS solver |
| `sympy==1.14.0` | Symbolic derivations |
| `matplotlib==3.11.2` | Figures |

Open references, no account: NIST Statistical Reference Datasets (certified nonlinear least squares values), the Netlib LP readme (problem sizes and optimal values), the SuiteSparse Matrix Collection, OEIS. Checked on this bench: HiGHS solved Netlib AFIRO to -4.6475314286e+02, matching the readme; HB/bcsstk03 downloaded from the SuiteSparse collection and loaded; Levenberg-Marquardt on NIST Thurber from its first start reached at least 7.3 correct digits in all seven parameters.

AGENTS.md notes:

- State the norm, and whether an error is absolute, relative, forward or backward.
- Keep the continuous problem, the discretisation and the solver tolerance as three separate things.
- Write high precision constants from strings (`mpf("0.1")`), never from floats.
- On Apple silicon `numpy.longdouble` is ordinary double (52 mantissa bits). For extra precision use mpmath or python-flint.
- "Certified" is reserved for an enclosure that proves the stated thing. Agreement of two floating point methods is "computed" or "checked independently".

## First light

All ten problems of Trefethen's Hundred-dollar, Hundred-digit Challenge (SIAM News 35(1), 2002), computed from their statements and compared with the author's forty digit answers at https://people.maths.ox.ac.uk/trefethen/hundred.html. Problem statements: https://people.maths.ox.ac.uk/trefethen/publication/PDF/2002_98.pdf. The challenge and its solutions are well known, so this is a test that the bench computes correctly, not new mathematics. Say so.

Steps: save the corrected script under the dated outward-bound rework heading in `research/receipts/mathematics-applied.md` as `work/first-light/first_light.py`, run `uv run first_light.py`, then the plot script.

Pass, stated beforehand: each of the ten values agrees with the published one to at least 10 significant digits, the challenge's own scoring rule. Published values enter only in the final comparison.

Recorded result: all ten pass. Problem 3 agrees to 13.5 digits, problem 7 to 15.7, the other eight to all 20 digits printed.

Show the table, the figure (the photon path of problem 2 and digits per problem), and then what kind of evidence each answer has:

- Problem 2: a ball arithmetic enclosure of the distance, with every collision decided rigorously.
- Problem 4: interval branch and bound over the square, then a Krawczyk test; the global minimum is enclosed.
- Problem 5: a ball arithmetic two sided bound on the minimax error, width 2e-13. The dated rerun prints outward bounds 0.214335234590459639461526400184 <= value <= 0.214335234590659639461526400185. The further digits are numerical.
- Problems 8 and 10: exact series formulas, each checked by a second route.
- Problems 1, 6 and 9: two numerical routes that agree. Problem 3: extrapolation, supported numerically. Problem 7: two Krylov solvers and a 200 bit residual, not a certified bound.

Tell them what failed on the way: a Meijer G expression for problem 9, written from memory, disagreed with quadrature by 2.2 and was thrown out.

## Menu

### They would expect

1. "Why is CG stalling on this system, and which preconditioner fixes it?" Staff estimates the spectrum, tries diagonal and incomplete factorisation preconditioners, plots residual histories. Checked against a direct solve and a recomputed residual.
2. "Verify the order of convergence of my discretisation." Staff builds a manufactured solution, runs a refinement study, fits the order and extrapolates. Checked by dropping the coarsest grid and by changing quadrature tolerance.
3. "Run my least squares code against the NIST certified problems." Staff runs both published starts and reports correct digits per parameter against the certified values.
4. "Solve these LP instances and compare with the known optima." Staff runs HiGHS on the Netlib files and sets objective values beside the readme's, with status and residuals.
5. "Is this oscillatory integral actually converged?" Staff deforms the contour or accelerates the series between zeros, repeats at higher precision, and shows where double precision stops.
6. "Regularise this inverse problem and show me how the answer depends on the parameter." Staff computes the SVD, sweeps Tikhonov parameters, plots the L-curve and discrepancy rule. Checked on synthetic data from a finer forward model, with the noise model stated.

### They would not expect

1. "Turn the minimum my optimiser found into a proof that it is global." In low dimension, staff runs interval branch and bound and a Krawczyk test, and reports the surviving boxes. It says plainly when dimension or conditioning defeats it.
2. "Run my solver on every symmetric positive definite matrix in SuiteSparse below a size I choose, and show me where it breaks." Staff downloads them, runs the sweep overnight, and reproduces each failure in a small script.
3. "Give me enclosures for these eigenvalues, not estimates." Staff uses Arb's certified eigenvalue routine on moderate matrices and reports radii, or reports that isolation failed.
4. "Recompute every number in the tables of my draft from the code, and list the ones that do not come back." Staff maps each table entry to a script and flags mismatches and orphans.
5. "Have a second agent implement this method from the paper's text alone, then diff it against mine." Staff lists differences, ambiguities and candidate bugs, with tests that distinguish them where possible.
6. "Read the papers on this scheme and tabulate every claimed rate with its assumptions and theorem number." Staff opens each paper, records the location of each claim, and marks what it could not open.

## How this field checks work

- Residual and forward error are reported separately and linked through an estimate of conditioning.
- A quoted digit survives a change of precision, mesh or truncation.
- A second method with a different failure mode reproduces the number before it goes in a paper.
- A solver is run on a problem with a known answer before it is trusted on theirs.

## Traps

- A small residual on an ill conditioned system.
- Richardson extrapolation with an assumed exponent that was never tested.
- A grid search followed by Newton, reported as a global optimum.
- Closed forms recalled from memory. Evaluate them against an independent computation first.
- Timing or convergence claims from a single run on a loaded machine.
- Inverse crime: generating synthetic data with the same discretisation used to invert.

## Deeper

- PETSc for distributed solvers, FEniCS or Firedrake for finite elements: larger installs, set up when their problem needs them.
- Their own matrices, observation operators and data, which stay on their computer.
- Cluster runs for parameter sweeps: their allocation, their yes for each submission.
- Machine checked proofs of an analytic lemma: see the `formalization` pack.

## Sources

- Trefethen's answers: https://people.maths.ox.ac.uk/trefethen/hundred.html
- Problem statements: https://people.maths.ox.ac.uk/trefethen/publication/PDF/2002_98.pdf
- OEIS, solution to problem 1: https://oeis.org/A117231 (through problem 10: https://oeis.org/A117240)
- NIST StRD nonlinear regression: https://www.itl.nist.gov/div898/strd/nls/nls_main.shtml
- Netlib LP readme: https://www.netlib.org/lp/data/readme
- SuiteSparse Matrix Collection: https://sparse.tamu.edu/HB/bcsstk03
- NumPy: https://numpy.org/doc/stable/
- SciPy: https://docs.scipy.org/doc/scipy/
- mpmath: https://mpmath.org/doc/current/
- python-flint: https://python-flint.readthedocs.io/en/latest/
- HiGHS: https://highs.dev/
- SymPy: https://docs.sympy.org/latest/index.html
- Matplotlib: https://matplotlib.org/stable/
- uv scripts: https://docs.astral.sh/uv/guides/scripts/
- PETSc: https://petsc.org/release/
- FEniCS: https://fenicsproject.org/
- Firedrake: https://www.firedrakeproject.org/
