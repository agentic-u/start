---
field: mathematics
slug: dynamics
name: Dynamical systems and ergodic theory
revision: draft-1
first_light: run 2026-12-04, macOS arm64, pass
---

# Dynamical systems and ergodic theory

## Who this is for

People who study iteration and flows, and compute to find or certify what happens: bifurcations, renormalisation, Lyapunov exponents, invariant measures, transfer operators, thermodynamic formalism, dimension of dynamically defined sets. Signals: Ruelle operator, pressure, Gauss map, period doubling, Feigenbaum, Hénon, continued fraction Cantor sets, computer-assisted proof. Random systems studied as stochastic processes belong to `probability`; PDE and spectral bounds on domains to `analysis-pde`; hyperbolic 3-manifolds to `geometry-topology`.

## Bench

Python 3.12.15 managed by uv 0.13.1. The receipt's `bench_probe.py` pins, imports and calls every Python package below; `uv run --managed-python --script bench_probe.py` builds that tested bench. The first-result scripts retain their own recorded pins.

| Package | For |
| --- | --- |
| `python-flint` 0.9.0 (FLINT 3.6.0) | Ball arithmetic: transfer operators, Taylor models, interval Newton and Krawczyk tests |
| `mpmath` 1.3.0 | High-precision iteration and root finding |
| `numpy` 2.5.5, `scipy` 1.18.1 | Orbits, ODE integration, spectra |
| `numba` 0.68.1 | Long orbits and parameter sweeps |
| `matplotlib` 3.11.2 | Bifurcation diagrams and figures |

Open references, no account needed: the OEIS for tabulated constants, arXiv.

AGENTS.md notes for this subfield:

- Fix the family and its normalisation before quoting anything: x → 1 − ax², x → rx(1 − x) and x → a − x² have different parameter values.
- Say which of these a statement is: proved, certified by interval arithmetic (name the lemma), supported numerically over a stated orbit length, or conjectured.
- Lyapunov exponents state base of logarithm, time units and averaging length.
- Build balls from exact data (`arb("1.3")`, not `arb(1.3)`), and round certified endpoints outward when printing.
- Record initial conditions and seeds.

## First light

A rigorous enclosure of the Hausdorff dimension of E₂, the set of reals whose continued fraction digits are all 1 or 2.

Published: Jenkinson and Pollicott (arXiv:1611.09276, Theorem 1) prove the dimension lies in an interval of width 2e-101 that begins 0.53128050627720514162446864736847178549305910901839877988839780392752953564383134591810957018118523987. Pollicott and Vytnova (arXiv:2012.07083, Theorem 1.5) state 200 digits, with a footnote that the calculation was done in Mathematica and its validity depends on the software's internal error estimates.

Method (Pollicott and Vytnova, Lemma 3.3): with (L_t f)(x) = (x+1)^(-2t) f(1/(x+1)) + (x+2)^(-2t) f(1/(x+2)), a positive f with L_t f > f on [0,1] proves the dimension exceeds t, and one with L_t f < f proves it is smaller.

Steps (script in `research/receipts/mathematics-dynamics.md`):

1. Estimate the dimension by Chebyshev-Lagrange collocation and secant iteration, from the coarse bracket 0.5 to 0.6. This proves nothing.
2. Take t just below and just above, 2e-102 apart in total, and build each test polynomial from the leading eigenvector.
3. Verify f > 0 and the strict inequality on 64 cells with Taylor models in ball arithmetic.
4. Repeat at 200 digits.

Pass, stated beforehand: both inequalities certified, and the interval inside Jenkinson and Pollicott's; at 200 digits, the interval meets Pollicott and Vytnova's.

Result of the run: certified to within 1e-102 either side, inside the Jenkinson-Pollicott interval; and to within 1e-202, inside the Pollicott-Vytnova error bar. The 100-digit certificate takes seconds, the 200-digit one about two minutes. The paper prints a few digits beyond its stated error bar; this run does not decide those.

Show the person the figure and the two inequalities. Status: a rigorous enclosure resting on the min-max lemma, FLINT's ball arithmetic and the supplied script. Not a proof-assistant proof. The receipt records 265 seconds from an empty folder, rounded up to five minutes on the page.

## Menu

### They would expect

1. "Draw the bifurcation diagram of this family and zoom where period doubling accumulates." Parameter sweep with transients discarded, figures at each zoom level.
2. "Compute Feigenbaum's delta and tell me which digits you trust." Superstable parameters by Newton iteration, extrapolation, comparison with OEIS A006890.
3. "Compute the Lyapunov exponent of this system and show it converging." Tangent dynamics with renormalisation, against averaging time and initial condition.
4. "Find the periodic orbits of this map up to period n and prove each one exists." Newton search, then a Krawczyk test in ball arithmetic per orbit. Completeness of the list is claimed only if separately established.
5. "Estimate the invariant density, and test your method on a case where it is known." Histogram or Ulam matrix, with the known case first.
6. "Compute the dimension of this Cantor set with real bounds." The min-max certificate on their iterated function system.

### They would not expect

1. "Try to enclose the dimension for digits 1, 2 and 3." Adapt every alphabet-dependent part of the operator and certification code, state a new comparison source and pass criterion, then attempt a new run. The supplied script is hard-coded for E₂; no three-digit-alphabet certificate is recorded in its receipt.
2. "Check the 200-digit value of dim E₂ without trusting anyone's floating point." The ball-arithmetic certificate, rerun on their computer.
3. "Prove there is an attracting periodic orbit for every parameter in this interval." Krawczyk and multiplier bounds with the parameter itself as a ball, subdividing where the test fails to decide.
4. "Recompute every numerical constant in this paper and list the ones I cannot reproduce." Each from its definition, with the digit where agreement stops.
5. "Have a second agent bound this without seeing my number or my code." Two intervals that must overlap.
6. "Teach me to write a transfer-operator certificate for my own system, and stop me when the inequality I check is not the one the lemma needs." The guide takes over.

## How this field checks work

- A computed orbit of a chaotic system is not a true orbit. Existence claims need a Newton-type certificate or a shadowing theorem.
- A method is first run on a case with an exact answer, such as the full logistic map.
- A certificate verifies the hypothesis of a named lemma on the whole domain, not at sample points.
- Averages and exponents are reported with their convergence, and non-uniqueness of invariant measures is kept in mind.

## Traps

- Iterating x → 2x mod 1 in binary floating point. It reaches zero in under sixty steps.
- Treating rapid convergence of an eigenvalue as a bound.
- Building a test function that solves all but one collocation equation. The residual collects at one node and the inequality fails; use the eigenvector.
- Converting a high-degree interpolant to monomials without enough working precision.
- Mixing parameterisations of the quadratic family.
- Lyapunov exponents averaged through the transient.

## Deeper

- CAPD, for rigorous integration of ODEs and computer-assisted proofs about flows.
- RigorousInvariantMeasures.jl in the JuliaDynamics organisation, for certified invariant densities.
- Certificates beyond 200 digits: more nodes and precision, longer runs, no new software.
- Formalising the min-max lemma in Lean: see `formalization`.

## Sources

- python-flint: https://python-flint.readthedocs.io/
- FLINT: https://flintlib.org/
- mpmath: https://mpmath.org/
- NumPy: https://numpy.org/
- SciPy: https://scipy.org/
- Numba: https://numba.pydata.org/
- Matplotlib: https://matplotlib.org/
- Jenkinson and Pollicott: https://arxiv.org/abs/1611.09276
- Pollicott and Vytnova: https://arxiv.org/abs/2012.07083
- OEIS A006890: https://oeis.org/A006890
- CAPD: http://capd.ii.uj.edu.pl/
- RigorousInvariantMeasures.jl: https://github.com/JuliaDynamics/RigorousInvariantMeasures.jl
