---
field: mathematics
slug: math-physics
name: Mathematical physics
revision: draft-1
first_light: run 2026-12-04, macOS arm64, pass
---

# Mathematical physics

## Who this is for

Exactly solvable models, integrable systems, spectral problems, and high precision or symbolic verification. Signals: Bethe ansatz, R-matrix, Yang-Baxter, transfer matrix, Lax pair, tau function, Schrödinger operator, spectral gap, central charge, finite-size scaling. Rigorous PDE estimates belong to `analysis-pde`, stochastic models to `probability`, quadrature and linear algebra for their own sake to `applied`.

## Bench

Python 3.12.15 and uv 0.13.1, both probed. The dated receipt uses a managed Python and one shared package cache. The first-light script carries inline script metadata, so `uv run first_light.py` builds its own pinned environment.

| Package | For |
| --- | --- |
| `numpy==2.5.5` | Dense linear algebra, transfer matrices |
| `scipy==1.18.1` | Sparse eigenvalues for exact diagonalisation, ODE integrators |
| `mpmath==1.3.0` | Arbitrary precision, special functions, PSLQ |
| `python-flint==0.9.0` | Ball arithmetic (Arb): enclosures, Krawczyk tests, certified eigenvalues |
| `sympy==1.14.0` | Symbolic identities |
| `matplotlib==3.11.2` | Figures |

Reference to open: DLMF for special functions. Checked on this bench: the quartic oscillator p² + x⁴ gave the same ground energy, 1.060362090484182899647, at basis sizes 40 and 60; a six site periodic Toda orbit kept its Lax eigenvalues to 7.7e-13 over t = 50; Onsager's free energy integral at the critical point matched ln 2 / 2 + 2G/π to 24 digits and PSLQ returned that relation; the XXX R-matrix satisfied Yang-Baxter to 1.6e-15 and two eight site transfer matrices commuted to 2.5e-16; SymPy reduced the KdV Lax equation to u_t - 6 u u_x + u_xxx = 0.

AGENTS.md notes:

- Fix the Hamiltonian's normalisation, sign and boundary condition in writing before comparing with any table.
- Bethe roots: state the quantum numbers, the symmetry assumed, and whether strings occur.
- "Certified" means an enclosure with a stated hypothesis. A Krawczyk test shows that a solution exists and is locally unique; it does not show it is the ground state.
- Do not invoke a theorem by name as justification unless it was opened.

## First light

Ground state energy of the antiferromagnetic spin-1/2 Heisenberg chain from the Bethe ansatz, against Table I of Karbach, Hu and Müller, "Introduction to the Bethe Ansatz II" (arXiv:cond-mat/9809163): (E_A - E_F)/JN for N = 16, 64, 256, 1024, 4096, printed to 15 decimals.

“Exact diagonalisation” is the field's name for the finite-system method; this receipt uses a floating-point sparse eigensolver, not exact arithmetic. The Krawczyk test encloses solutions of the stated reduced Bethe equations; it does not prove that they describe the ground state.

Steps: save the script from `research/receipts/mathematics-math-physics.md` as `work/first-light/first_light.py`, run `uv run first_light.py`, then the plot script.

Pass, stated beforehand: (a) all five values within 1e-14; (b) exact diagonalisation at N = 16 within 1e-12 of the Bethe ansatz; (c) a Krawczyk certificate for the root sets up to N = 1024 (N = 4096 was added after the first run passed).

Recorded result: all pass. Largest difference from the table is 6.4e-16, at N = 4096, where the recomputed value is -0.693147229600349637535832 and the table prints -0.693147229600349. This is within the stated tolerance; no cause for the last-place difference is established.

Show the five rows, the exact diagonalisation up to N = 22 (705,432 states), the certificates (radius near 1e-29), and the effective central charge falling slowly towards 1: 1.0105 at N = 16, 1.00036 at N = 4096. Explain that (c_eff - 1) ln³N stays near 0.2, the signature of logarithmic corrections, and that this is supported numerically.

## Menu

### They would expect

1. "Diagonalise this spin chain sector by sector and compare with the Bethe ansatz." Staff builds sparse Hamiltonians, finds low states and matches them to root sets, with differences listed per size.
2. "Solve these Bethe equations to fifty digits." Staff refines real root sets in high precision and states where complex or string solutions need separate treatment. Checked by residuals and a comparison with exact diagonalisation.
3. "Compute the low spectrum of this Schrödinger operator and tell me which digits are stable." Staff uses two bases or two discretisations and reports only digits that survive both.
4. "Extract the central charge and scaling dimensions from finite-size data." Staff fits with and without logarithmic terms and shows how much the answer moves.
5. "Check that this Lax pair gives my equation." Staff expands the commutator symbolically and prints what remains.
6. "Evaluate this free energy integral to high precision and compare it with the closed form." Both sides computed independently, digits of agreement stated.

### They would not expect

1. "Prove there is a solution of my Bethe equations near these numbers." Staff runs a Krawczyk test in ball arithmetic and returns an enclosure, or says why the test fails.
2. "Run the same check at every size up to a thousand roots and show me where the iteration or the root ordering breaks." One table, one script, failures kept.
3. "I have sixty digits of this constant. Is it a rational combination of these?" Staff runs PSLQ, states the coefficient bound and precision, and calls a hit a conjecture until proved.
4. "Take my R-matrix, test Yang-Baxter and check that the transfer matrices commute." Numerical residuals at random complex spectral parameters on small chains, with the convention used written out.
5. "Recompute every table in this review of a solvable model and mark the entries that do not come back." Each entry gets a script and a difference, including last place discrepancies.
6. "Have a second agent redo my derivation of these finite-size corrections without seeing mine, then compare against data." Two expansions side by side, tested at sizes neither was fitted on.

## How this field checks work

- Small sizes are diagonalised numerically and compared with the analytic method before large sizes are trusted.
- Known limits (thermodynamic, free fermion, classical) are recovered.
- A numerical digit survives a change of precision, basis or truncation.
- A closed form found by integer relation search stays a conjecture until derived.

## Traps

- Factors of 2 and 4 between spin operators and Pauli matrices.
- Newton converging to a different root set than the quantum numbers intended.
- Fitting logarithmic corrections as power laws.
- Taking agreement at small N as proof of which state a root set describes.
- Double precision energies differenced against a limit: cancellation grows as 1/N².
- Symbolic simplification that silently assumes commuting operators or real variables.

## Deeper

- Tensor network calculations with ITensor or TeNPy, and exact dynamics with QuSpin, as separate installs.
- Complex Bethe strings, finite temperature Bethe ansatz and form factors.
- Machine checked proofs of an identity: see the `formalization` pack.
- Large diagonalisations on their cluster, with their allocation and their yes.

## Sources

- Karbach, Hu, Müller, Introduction to the Bethe Ansatz II: https://arxiv.org/abs/cond-mat/9809163
- Karbach and Müller, Introduction to the Bethe Ansatz I: https://arxiv.org/abs/cond-mat/9809162
- DLMF: https://dlmf.nist.gov/
- NumPy: https://numpy.org/doc/stable/
- SciPy: https://docs.scipy.org/doc/scipy/
- mpmath: https://mpmath.org/doc/current/
- python-flint: https://python-flint.readthedocs.io/en/latest/
- SymPy: https://docs.sympy.org/latest/index.html
- Matplotlib: https://matplotlib.org/stable/
- uv scripts: https://docs.astral.sh/uv/guides/scripts/
- ITensor: https://itensor.org/
- TeNPy: https://tenpy.readthedocs.io/en/latest/
- QuSpin: https://quspin.github.io/QuSpin/
