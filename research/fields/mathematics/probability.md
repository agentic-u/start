---
field: mathematics
slug: probability
name: Probability and stochastic processes
revision: draft-1
first_light: run 2026-12-04, macOS arm64, pass
---

# Probability and stochastic processes

## Who this is for

Probabilists who use computation as experiment: random matrices, percolation and lattice models, random walks, interacting particles, mixing, exact enumeration against conjectured constants. Signals: universality, Tracy-Widom, scaling limit, critical exponent, mixing time, large deviations, connective constant. Data analysis and inference belong to `statistics`; exactly solvable models studied for their algebra to `math-physics`; deterministic chaos to `dynamics`.

## Bench

Python 3.12.15 managed by uv 0.13.1. The receipt's `bench_probe.py` pins, imports and calls every Python package below; `uv run --managed-python --script bench_probe.py` builds that tested bench. The first-result scripts retain their own recorded pins.

| Package | For |
| --- | --- |
| `numpy` 2.5.5, `scipy` 1.18.1 | Random generators, linear algebra, tridiagonal eigensolvers, Airy functions |
| `mpmath` 1.3.0 | High-precision ODE and special-function work as a second route |
| `numba` 0.68.1 | Compiled loops for walks, percolation and Monte Carlo |
| `networkx` 3.7 | Small graphs, including an atlas of every graph up to seven vertices |
| `matplotlib` 3.11.2 | Figures |

Open references, no account needed: the OEIS (b-files over HTTPS), arXiv.

AGENTS.md notes for this subfield:

- Write the scaling before the number: which β-ensemble normalisation, which variance, where the edge is centred, excess or raw kurtosis.
- Every simulation records seed, generator, sample count, system size and burn-in.
- Monte Carlo numbers carry a standard error, with the effective sample size when samples are correlated.
- Parallel streams come from `numpy.random.SeedSequence` spawning, not from consecutive seeds chosen by hand.
- A simulation supports a statement over the sizes run. It proves nothing about the limit.

## First light

Numerical agreement to ten decimal places for the Tracy-Widom moments, plus agreement between two numerical CDF methods and a Monte Carlo comparison using truncated tridiagonal matrices.

Published: Bornemann, Markov Processes Relat. Fields 16 (2010) 803-866 (arXiv:0904.1581), Tables 9 and 10, rows F1(1; s) and F2(1; s), ten truncated digits. For F2: mean -1.7710868074, variance 0.8131947928, skewness 0.2240842036, excess kurtosis 0.0934480876.

Steps (script in `research/receipts/mathematics-probability.md`):

1. Evaluate det(I ∓ V) on L²(s, ∞), V(x, y) = Ai((x+y)/2)/2, by 100-point Gauss-Legendre quadrature. F1 = det(I − V) and F2 = det(I − V) det(I + V).
2. Integrate to the first four moments of each, with no cancellation between large terms.
3. Independently, integrate Painlevé II, q'' = sq + 2q³ with q ~ Ai, from s = 14 down to -8 using 50-digit working precision, and rebuild F1 and F2 from it. Compare at 29 points.
4. Sample the largest GUE eigenvalue at n = 10⁶ from the Dumitriu-Edelman tridiagonal model, keeping the leading 1200 × 1200 block, 100,000 times with a fixed seed.

Pass, stated beforehand: all eight moments within 2e-10 of the table; the two routes within 1e-12 everywhere compared; Monte Carlo mean and variance within three standard errors.

Result of the run: all eight moments differ from the table by at most 8.6e-11; the CDF routes differ by at most 1.3e-14 at the 29 comparison points. The sample mean is -1.7706 ± 0.0029 (one standard error), +0.17 standard errors from the published mean; the variance is 0.8157 ± 0.0038 (one estimated standard error), +0.67 standard errors from the published variance. The receipt records 164 seconds from an empty folder, rounded up to three minutes on the page.

Show the person the histogram under the computed density and the table of moments. Status: numerical agreement, with moments from one method and CDFs compared by two methods. The Monte Carlo comparison does not separately bound finite-size or matrix-truncation bias.

## Menu

### They would expect

1. "Simulate my model at several sizes and show me the finite-size scaling." Compiled simulation, replicated, collapse plot, with the fitted exponents and their errors.
2. "Give me the Tracy-Widom quantiles I need for this test." Numerical quantiles from the determinant, with changes under quadrature refinement reported; no rigorous error bound is supplied.
3. "Estimate this exponent and show how much it moves with the fit window." The estimate as a function of window and correction term, not one favourable number.
4. "Enumerate self-avoiding walks as far as you can and check them against the OEIS." Exact counts compared term by term with A001411 for the square lattice, then the ratio analysis.
5. "Compute the mixing profile of this chain exactly for small sizes." Transition matrices, total variation distance against time, and what the sizes can and cannot say about cutoff.
6. "Compare the rate of convergence in my limit theorem with what simulation shows." Distance to the limit against size, beside the proved rate.

### They would not expect

1. "Compute the bulk spacing law from the sine kernel and set it beside the Wigner surmise." Adapt the determinant code to the sine kernel and compare a new numerical run with Bornemann's Table 8, row p₂(0;s), variance 0.1799938776. This run is not recorded in the supplied receipt.
2. "Before estimating anything new on this lattice, reproduce the crossing probabilities that symmetry forces." A control with an exact answer, such as one half for a rhombus on the triangular lattice, run through the same code.
3. "Tell me how large a system I need before the finite-size law is indistinguishable from the limit at my sample size." A power calculation by simulation, with the answer as a curve.
4. "Re-run every simulation figure in this paper from its text alone and tell me which ones you cannot reproduce." Attempt the figures the laptop can support; list missing parameters, unavailable data and runs beyond the agreed budget.
5. "Check my conjectured monotonicity by exact computation on every graph with up to seven vertices." Exhaustive over the atlas in exact rational arithmetic, returning a counterexample or the range covered.
6. "Teach me to compute a Fredholm determinant myself, and stop me when my quadrature is lying." The guide takes over on a kernel from their work.

## How this field checks work

- Exact small cases first: enumeration or exact linear algebra against the simulator.
- Two independent routes to any constant, such as determinant and Painlevé, or two samplers.
- Convergence under refinement of quadrature, system size and sample count, reported separately.
- Rigorous bound, numerical value, Monte Carlo estimate and conjecture are named as such every time.

## Traps

- Factor of √2 between GOE and GUE variance conventions moves the edge.
- Using the wrong centring or n^(1/6) scaling and blaming finite size.
- Integrating Painlevé II backwards in double precision. The Hastings-McLeod solution is unstable.
- Quoting a naive standard error from a correlated chain.
- Correction-to-scaling mistaken for a different exponent.
- Reusing one random stream across workers.

## Deeper

- Rigorous enclosures of the determinants in ball arithmetic with python-flint; the quadrature error bound must be supplied. See `analysis-pde`.
- Lattice sizes and sample counts that need their cluster: their allocation, their yes for every submission.
- Higher-order level distributions through derivatives of the determinant, following Bornemann's review.
- Machine-checking a finite lemma in Lean: see `formalization`.

## Sources

- NumPy: https://numpy.org/
- SciPy: https://scipy.org/
- mpmath: https://mpmath.org/
- Numba: https://numba.pydata.org/
- NetworkX: https://networkx.org/
- Matplotlib: https://matplotlib.org/
- python-flint: https://python-flint.readthedocs.io/
- Bornemann, On the numerical evaluation of distributions in random matrix theory: https://arxiv.org/abs/0904.1581
- OEIS A001411: https://oeis.org/A001411
