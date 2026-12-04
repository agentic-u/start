---
field: mathematics
slug: statistics
name: Statistics
revision: draft-1
first_light: run 2026-12-04, macOS arm64, partial (1055 of 1057 values within 0.001; printed 0.953 differs from computed 0.95095825 and printed 0.875 differs from computed 0.86989489)
---

# Statistics

## Who this is for

Statistical methodology, simulation studies, Bayesian computation and reproduction of published analyses. Signals: coverage, estimator, bias and variance, bootstrap, MCMC, Stan, mixed model, survival, simulation study, R. Limit theorems and stochastic processes belong to `probability`. If the person's question is about a scientific dataset more than about method, use that science's pack.

## Bench

The first light needs base R only, plus uv for the Python that fetches the paper and recomputes the disagreements. If R is already installed, use it (4.3.2, probed again on 2026-12-04). If not, do not run an installer that asks for an administrator password: install R under the work folder with micromamba from conda-forge, using `userlevel_r.sh` in the receipt (tested: R 4.6.2, 238 MB of downloads, 44 s, same 1,057 results). The package versions below are CRAN binaries on R 4.3.2 in a project library, `env/Rlib`, set through `R_LIBS_USER`; installing them on the micromamba R was not tested.

| Package | For |
| --- | --- |
| `Matrix` 1.6.5 | Needed so the `lme4` binary loads on R 4.3.2 |
| `lme4` 1.1.37 | Linear and generalised linear mixed models |
| `rstan` 2.32.7 | Stan models; needs a C++ compiler (Xcode command line tools) |
| `posterior` 1.6.1 | Draws, R-hat, effective sample sizes |
| `loo` 2.8.0 | PSIS leave-one-out comparison |
| `survival` 3.5.7 | Ships with R |
| `pypdf==7.2.0`, `fonttools==4.69.1` (Python) | Text of the paper |
| `python-flint==0.9.0` (Python) | Ball arithmetic for the second computation |
| `matplotlib==3.11.2` (Python) | Figures |

Use the receipt's dated exact binary installer and 46-URL manifest for the R 4.3.2 stack; the generic current-CRAN command does not select these versions. Every listed R and Python package passed a real-call probe. The Stan stack is large; allow for it. Open reference data: NIST Statistical Reference Datasets.

Checked on this bench: `lm` on NIST Longley reproduced all seven certified coefficients to at least 12.9 digits; a Cox model on the `lung` data gave age 0.0170, sex -0.5132, with `cox.zph` global p = 0.25; `lmer` on `sleepstudy` gave fixed effects 251.405 and 10.467; non-centred eight schools in rstan compiled in 45 s, sampled with no divergences and R-hat 1.00, and PSIS-LOO flagged 2 of 8 Pareto k values above 0.7.

AGENTS.md notes:

- Put the project library first with `.libPaths()` and record `sessionInfo()` with results.
- Set the seed and name the generator. Report Monte Carlo standard errors beside every simulated number.
- Report sampler diagnostics before estimates.
- Where a quantity can be computed exactly, compute it and use simulation as the check.
- Their data stays on their computer. Ask before any of it is sent anywhere.

## First light

Recompute the printed numbers of Brown, Cai and DasGupta, "Interval Estimation for a Binomial Proportion", Statistical Science 16(2), 101-133 (2001), doi 10.1214/ss/1009213286: Examples 1 to 3, Tables 1 to 5 and Appendix Table A.1.

Steps: save the corrected `first_light.py` and `bcd.R` under the dated rework headings in `research/receipts/mathematics-statistics.md` into `work/first-light/`, run `uv run first_light.py` (it downloads the paper from the University of Pennsylvania repository), then the plot script.

Pass, stated beforehand: every printed value agrees with exact recomputation to within 0.001; any that does not is listed and counts as a discrepancy only after a second, independent computation.

Recorded result: partial. Of 1,057 values, 1,020 round to the printed three decimals and 1,055 are within 0.001. Computed C(0.2, 30) = 0.946328 and C(0.2, 98) = 0.928100 round to the printed 0.946 and 0.928. Two values differ from the printed values; a second independent computation in 200 bit ball arithmetic gives the same result as the first calculation in R, to the digits R reports:

- Introduction: C(0.5, 17) is printed 0.953; it computes to 0.950958, and Table 1 of the same paper says 0.951.
- Table 3, gamma = 5: printed 0.875; the stated Poisson probability computes to 0.869895. The same sum without its upper limit is 0.875348.

The criterion asked for every value and two do not meet it. The reviewer searched the title with the authors and with the DOI for errata or corrections on 2026-12-04 and found none; this does not establish their absence. The other values that miss the third decimal are all in Tables 5 and A.1 and within 0.00055; double rounding would explain them, but that is not established. Here “exact coverage” means a finite probability sum evaluated numerically, not exact arithmetic. Show the figure, then the Monte Carlo check (4,000,000 draws in each of six cells, largest |z| 2.84).

## Menu

### They would expect

1. "Reproduce the coverage curves for the Wald interval and set Wilson and Jeffreys beside it." Exact binomial coverage, plots over n and p, checked by simulation with standard errors.
2. "Fit this mixed model and tell me whether the random slope is supported." `lmer` fits, profile or bootstrap intervals, singular fit warnings reported.
3. "Run my model in Stan and check the diagnostics." Sampling with divergences, R-hat and effective sample sizes listed first.
4. "Compare these models by leave-one-out and tell me when the approximation fails." `loo` with Pareto k per observation and exact refits for the bad ones.
5. "Fit a Cox model and test proportional hazards." Estimates, `cox.zph`, residual plots.
6. "Set up a simulation study for my estimator." Pre-stated settings and performance measures, seeds, Monte Carlo errors.

### They would not expect

1. "Recompute every number printed in this methods paper." Each accessible value gets code and a difference; a second independent computation checks disagreements, which are not called errors in the paper without a published erratum.
2. "Compute the coverage and find the worst p for each n." Staff evaluates finite probability sums and searches numerically between interval breakpoints, reporting one-sided limits and numerical minima without claiming exact extrema.
3. "Reanalyse my study from the methods section alone, without seeing my code." A second agent's estimates beside yours, differences traced to unstated choices.
4. "Rerun my simulation across these settings and show me which estimates move." Staff times a pilot, agrees a laptop-sized grid, and returns recorded seeds, Monte Carlo errors and changes in estimates.
5. "Test my regression code against the NIST certified datasets." Correct digits per coefficient on the hard cases.
6. "Read the papers that recommend this method and tabulate the conditions each one states." Page references for every entry; unopened papers marked.

## How this field checks work

- Exact calculation and simulation are set against each other, with the simulation error stated.
- Software is run on certified or simulated data with known truth first.
- Diagnostics decide whether estimates are read at all.
- The analysis plan and the pass rule are written before the result is seen.

## Traps

- Choosing the n at which an oscillating coverage looks fine.
- Reading one large z among many simulation cells as a failure.
- Tables parsed from a PDF without checking the number of cells.
- A binary R package built against a newer dependency than the one installed (here `lme4` and `Matrix`).
- PSIS-LOO read without its Pareto k values.
- Calling a printed disagreement an error in the paper without a published erratum, even when a second computation agrees with the first.

## Deeper

- Stan through brms for formula based Bayesian models.
- Approximate inference for latent Gaussian models with R-INLA.
- Large simulation grids on their cluster, with their allocation and their yes.
- Their own study data, analysed locally under their governance rules.

## Sources

- Brown, Cai, DasGupta (2001): https://doi.org/10.1214/ss/1009213286
- Repository record: https://repository.upenn.edu/handle/20.500.14332/47517
- NIST StRD Longley: https://www.itl.nist.gov/div898/strd/lls/data/Longley.shtml
- R: https://www.r-project.org/
- lme4: https://cran.r-project.org/package=lme4
- rstan: https://cran.r-project.org/package=rstan
- posterior: https://cran.r-project.org/package=posterior
- loo: https://cran.r-project.org/package=loo
- survival: https://cran.r-project.org/package=survival
- Stan: https://mc-stan.org/
- brms: https://paul-buerkner.github.io/brms/
- R-INLA: https://www.r-inla.org/
- pypdf: https://pypdf.readthedocs.io/en/stable/
- fonttools: https://fonttools.readthedocs.io/en/latest/
- Matrix: https://cran.r-project.org/package=Matrix
- python-flint: https://python-flint.readthedocs.io/en/latest/
- Matplotlib: https://matplotlib.org/stable/
- uv scripts: https://docs.astral.sh/uv/guides/scripts/
- micromamba download: https://micro.mamba.pm/api/micromamba/osx-arm64/latest
- conda-forge: https://conda-forge.org/
