---
field: mathematics
slug: analysis-pde
name: Analysis and PDE
revision: draft-1
first_light: run 2026-12-04, macOS arm64, pass
---

# Analysis and PDE

## Who this is for

Analysts who prove estimates and want them tested, bounded or certified: eigenvalue problems, inequalities with constants, asymptotics, special functions, and PDE simulation used as experiment. Signals: a priori estimate, blow-up, sharp constant, spectral gap, DLMF, interval arithmetic, computer-assisted proof. If the interest is discretisation, solvers or conditioning for their own sake, use `applied`. Exactly solvable and integrable models belong to `math-physics`; iterated maps and transfer operators to `dynamics`; formal proof to `formalization`.

## Bench

Python 3.12.15 managed by uv 0.13.1. The receipt's `bench_probe.py` pins, imports and calls every Python package below; `uv run --managed-python --script bench_probe.py` builds that tested bench. The first-result scripts retain their own recorded pins.

| Package | For |
| --- | --- |
| `python-flint` 0.9.0 (FLINT 3.6.0) | Ball arithmetic: special functions, power series, matrices, `acb.integral` with error bounds |
| `mpmath` 1.3.0 | Arbitrary-precision exploration and a second opinion (not a bound) |
| `numpy` 2.5.5, `scipy` 1.18.1 | Floating-point experiments, ODE and spectral time stepping, optimisation |
| `matplotlib` 3.11.2 | Figures |

Open references, no account needed: DLMF for formulas, arXiv for papers.

AGENTS.md notes for this subfield:

- Say which of these a statement is: proved, bounded rigorously by interval arithmetic (name the theorem it rests on), supported numerically over a stated range, or conjectured.
- Build balls from exact data. `arb("0.1")` encloses one tenth; `arb(0.1)` is the binary double.
- Printing rounds. Round lower endpoints down and upper endpoints up before quoting them.
- State the normalisation: sign of the Laplacian, boundary condition, domain scaling, Fourier convention, branch cut.
- A formula taken from a handbook carries its DLMF equation number and is tested at random arguments before it is used.

## First light

A rigorous enclosure of the first Dirichlet eigenvalue of the L-shaped domain, the square (-1,1)² with the quadrant [0,1]×[-1,0] removed.

Published: Betcke and Trefethen (SIAM Review 47, 2005, section 8) give 9.6397238440216 ≤ λ1 ≤ 9.6397238440222. Dahne and Salvy (arXiv:2003.08095, section 2.5) give the certified enclosure λ ∈ [9.63972384402194105271145926 ± 7.36e-27].

Steps (the whole script is in `research/receipts/mathematics-analysis-pde.md`):

1. Expand u in J_ν(√λ r) sin(νθ) with ν = 2k/3, k odd, about the reentrant corner. These solve Δu + λu = 0 and vanish on the two adjacent sides.
2. Find λ and 96 coefficients by collocation at 400 bits, starting from the coarse bracket 9.5 to 9.8. This stage proves nothing.
3. Bound max |u| on the remaining sides with Taylor models in ball arithmetic, including the truncated tail of each Bessel series.
4. Bound ‖u‖ from below on the inscribed three-quarter disc, where the angular modes are orthogonal and the radial integral is closed form (DLMF 10.22.5).
5. Apply the Fox–Henrici–Moler bound in the Moler–Payne form (Betcke–Trefethen Theorem 8.1): with ε = √area · max|u| on the boundary / ‖u‖, some eigenvalue λk has |λ − λk|/λk ≤ ε.
6. Fix the index: the L lies in the square, so λ2(L) ≥ λ2(square) = 5π²/4, above the enclosure. The eigenvalue found is λ1.

Pass, stated beforehand: the enclosure meets Dahne and Salvy's, lies inside Betcke and Trefethen's, is narrower than 1e-20, and the index argument succeeds.

Result of the run: 9.63972384402194105271145926198 ≤ λ1 ≤ 9.63972384402194105271145926274, inside both published intervals.

Show the person the figure, the two enclosures side by side, and then the six steps. Status: a rigorous enclosure resting on a classical theorem, FLINT's ball arithmetic and the supplied script. It is not a proof-assistant proof. It uses the same theorem and arithmetic library family as Dahne and Salvy, in separately written code. The receipt records 63 seconds from an empty folder, displayed as two whole minutes rounded up.

## Menu

### They would expect

1. "Check this identity against DLMF to fifty digits at random complex arguments." Staff evaluates both sides in ball arithmetic and reports overlap or the arguments where the balls are disjoint, which disproves the identity as typed.
2. "Prove this inequality holds on the whole interval, not just where I sampled." Subdivision with mean-value or Taylor forms until every cell is certified, or the cell that resists. Endpoint degeneracies are handled by a written argument.
3. "Is my asymptotic expansion right? Show the error as the parameter grows." The exact function in high precision, the error against the first omitted term, and the fitted order.
4. "Evaluate this integral with a rigorous error bound." `acb.integral`, with the analyticity condition the integrand must report; compared with a closed form where one exists.
5. "Simulate this dispersive equation and show which conserved quantities the scheme actually conserves." A spectral time stepper, refinement in time and space, drift of each invariant.
6. "Who has proved this estimate, and with what constant?" A dated search in which each statement is quoted from a paper the staff opened, with theorem numbers.

### They would not expect

1. "Try to enclose the next eigenvalue, and tell me what is still missing to prove its index." Adapt the basis to antisymmetric modes and attempt a new enclosure. The supplied script treats only the first eigenvalue; locating another one and proving its index require a new run and a lower bound for λ3.
2. "Recompute every constant in this paper's table with error balls." Each entry recomputed from its definition; disagreements listed with the digit where they part.
3. "Check every displayed formula in section 3 of my draft at random parameters." The ones that fail come back with the parameters that break them. Their draft stays on their computer apart from the model they chose.
4. "Hunt for a counterexample to my conjectured inequality, then push the worst cases further." Large randomised search, then local optimisation from the extremisers, with any violation re-verified in ball arithmetic.
5. "Have a second agent bound this independently without seeing my code or my number." Two intervals. If they are disjoint, one is wrong, and the staff finds out which.
6. "Teach me to write the computer-assisted part of this proof, and stop me where the rigour leaks." The guide takes over on their estimate.

## How this field checks work

- A floating-point residual is evidence; a bound is computed in ball arithmetic over the whole set.
- Convergence is shown under refinement, with the observed rate beside the expected one.
- Known solutions and limiting cases are reproduced before the new case is trusted.
- For a computer-assisted theorem, the analytic lemma, the arithmetic and the code are stated and checkable separately.

## Traps

- Direct interval evaluation of a sum with heavy cancellation returns nothing useful. Expand first.
- A small residual at collocation points says nothing between them.
- The a posteriori bound locates some eigenvalue, not the one you wanted. Index is a separate argument.
- Collocation in double precision produces spurious solutions that are tiny everywhere. Check the norm.
- An interval test that fails to decide is not a counterexample.
- Asymptotic constants fitted from a short range are not the constants.

## Deeper

- Dahne's Julia code for certified Laplacian eigenvalues, for polygons and spherical triangles.
- FEniCS for finite-element experiments on their own domains.
- Chebfun, if they have MATLAB.
- Turning the analytic lemma into Lean: see `formalization`.

## Sources

- python-flint: https://python-flint.readthedocs.io/
- FLINT: https://flintlib.org/
- mpmath: https://mpmath.org/
- NumPy: https://numpy.org/
- SciPy: https://scipy.org/
- Matplotlib: https://matplotlib.org/
- DLMF: https://dlmf.nist.gov/10.22.E5
- Betcke and Trefethen, Reviving the method of particular solutions: https://people.maths.ox.ac.uk/trefethen/publication/PDF/2005_112.pdf
- Dahne and Salvy, Computation of tight enclosures for Laplacian eigenvalues: https://arxiv.org/abs/2003.08095
- Dahne's code: https://github.com/Joel-Dahne/MethodOfParticularSolutions.jl
- FEniCS: https://fenicsproject.org/
- Chebfun: https://www.chebfun.org/
