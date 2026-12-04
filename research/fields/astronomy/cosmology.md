---
field: astronomy
slug: cosmology
name: Cosmology
revision: draft-1
first_light: run 2026-12-04, macOS arm64, pass
---

# Cosmology

## Who this is for

People who test cosmological models against data: the CMB, large-scale structure, BAO and redshift-space distortions, weak lensing, supernova distances used for parameters, and the inference machinery around them. Signals: Planck, ACT, SPT, DESI, BAO, r_d, S8, w0wa, CAMB, CLASS, Cobaya, MCMC chains, Gelman-Rubin, getdist. For individual supernovae and alerts use `time-domain`. For galaxy physics use `galaxies`. For N-body or hydrodynamic runs use `theory`. For survey instruments and pipelines use `instrumentation`.

## Bench

Python 3.12.15 managed by uv. `uv run --script work/first-light/cosmology.py` builds the first-light environment. For the full menu, run the pinned shared bench probe in the receipt; every package below was imported and called on 2026-12-04.

| Package | For |
| --- | --- |
| `camb` 2.0.5 | Background and perturbation calculations |
| `cobaya` 3.6.2 | Likelihoods, samplers and their installation (`cobaya-install`) |
| `getdist` 1.7.7 | Marginal statistics and contour plots |
| `emcee` 3.1.6 | A second, independent sampler |
| `classy` 3.4.4.0 | CLASS background calculations; built from source by uv with the installed C compiler |
| `numpy` 2.3.5, `scipy` 1.18.1, `matplotlib` 3.11.2, `requests` 2.34.2 | Arrays, integrals, figures, downloads |

Set Cobaya's `packages_path` inside the bench so likelihood data stay there, and pass `no_set_global=True` to `cobaya.install` (or `--no-set-global` to `cobaya-install`); otherwise it writes a config file into the home directory.

Open data used without an account: DESI BAO data vectors and covariances (`CobayaSampler/bao_data`), the Pantheon+ likelihood data (`CobayaSampler/sn_data`), and the Planck likelihoods that `cobaya-install` fetches. Checked with one joint evaluation: `planck_2018_lowl.TT`, `planck_2018_highl_plik.TTTEEE_lite_native`, `sn.pantheonplus` and `bao.desi_dr2.desi_bao_all`, about 250 MB on disk together.

AGENTS.md notes for this subfield:

- State the data release, the likelihood name and version, and the commit of any data file.
- State sampled parameters and priors with every constraint; flat in H0 and flat in θ are not the same prior.
- State the neutrino convention. The runs here use one massive state of 0.06 eV and N_eff = 3.044.
- BAO alone constrains Ωm and h·r_d. H0 needs an external calibration of r_d, and that calibration is named.
- Quote a tension with the parameters, the covariance and the metric.

## First light

Refit the thirteen published compressed DESI DR2 BAO distance measurements in flat ΛCDM, by two likelihood and sampler implementations with different parameterisations and priors.

Published: DESI Collaboration 2025, Phys. Rev. D 112, 083515 (arXiv:2503.14738), equation 17: Ωm = 0.2975 ± 0.0086, h·r_d = 101.54 ± 0.73 Mpc, correlation −0.92.

Steps:

1. Download the combined mean vector and covariance from `CobayaSampler/bao_data` at a pinned commit.
2. Path A: about thirty lines of flat ΛCDM distances and a Gaussian likelihood, sampled with emcee.
3. Path B: Cobaya with CAMB and its shipped `bao.desi_dr2.desi_bao_all` likelihood, sampling H0 and Ω_c h² with Ω_b h² fixed, run to R−1 below 0.01.
4. Compare both with the paper and with each other, and draw the three sets of 68 and 95 percent ellipses.

Pass, stated beforehand, for each path: Ωm within 0.002, h·r_d within 0.18 Mpc (each about a quarter sigma), both widths within 10 percent, and the two paths within 0.002 of each other in Ωm.

Result on 2026-12-04: path A, Ωm = 0.2979 ± 0.0087 and h·r_d = 101.51 ± 0.74 Mpc, correlation −0.93, χ² = 10.27 for 13 points; path B, Ωm = 0.2978 ± 0.0091 and h·r_d = 101.52 ± 0.78 Mpc, correlation −0.94. The paths differ by 0.0001 in Ωm. Pass. Script and output: `research/receipts/astronomy-cosmology.md`.

Show the figure, both fits and χ² for 13 points. This refits published compressed distances, not survey catalogues. Path B has only 1,200 accepted samples; its widths and last digits need longer-chain checks. The ellipses are Gaussian summaries, not empirical credible-region contours.

## Menu

### They would expect

1. "Fit my extension to DESI DR2 plus the CMB and give me the constraints and a triangle plot." Staff first reproduces the ΛCDM baseline for the same data, runs to convergence, and plots with getdist.
2. "Add the Pantheon+ supernovae and tell me what happens to w0 and wa." Staff runs the combinations separately so you see which dataset does what.
3. "What are r_d, σ8, the age and H(z) for this parameter set?" Staff computes them with CAMB and states the settings.
4. "Run this model through CLASS as well and show me where the spectra differ." Staff builds `classy` (3.4.4.0 built here in under a minute; it needs a C compiler), matches the settings and plots the fractional difference. For one Planck-like ΛCDM point, lensed TT from ℓ = 30 to 2000 agreed with CAMB to a median 6 parts in 10,000 and at worst 14.
5. "Have my chains converged?" Staff reports R−1, effective samples, burn-in dependence and multimodality, and says no when it is no.
6. "Put my constraint beside the published ones and tell me how far apart they are." Staff opens each paper for its numbers and states the metric.

### They would not expect

1. "Drop each redshift bin and each tracer in turn and show me which one carries the pull." A table and overlaid contours, from the released per-tracer files.
2. "Simulate a thousand BAO data vectors from the covariance under ΛCDM and tell me how often a preference this strong appears by chance." Staff keeps every mock and the fits that failed.
3. "Write the likelihood yourself from the paper, without looking at mine, then compare." Differences are traced to a convention, a file or a bug.
4. "Vary every prior in my analysis across a defensible range and show me which conclusions move." One page per choice.
5. "Read every reanalysis of the DESI dark-energy result I send you and tabulate data combinations, priors and significance with page numbers." Missing values are marked missing.
6. "Reproduce this paper's constraint table row by row overnight." Rows that do not reproduce are listed with the best explanation and what was ruled out.

## How this field checks work

- The published baseline is recovered with the same data and priors before any extension is believed.
- A chain is not a result until convergence diagnostics are shown.
- A new likelihood is tested on mocks with a known input, and against a second implementation.
- Combinations are built up one dataset at a time, and tensions between them are examined before they are merged.

## Traps

- Mixing DR1 and DR2 files, or an isotropic D_V entry used as D_M.
- Counting the same information twice, for example a BAO-derived prior on top of the BAO data.
- Reading H0 from BAO alone.
- A prior boundary in w0 or wa that cuts the posterior, then a mean quoted as if it did not.
- Turning Δχ² into sigmas with the wrong number of added parameters.
- Quoting a published number from memory. Open the table.

## Deeper

- The full Planck likelihoods and chains from the Planck Legacy Archive, and ACT or SPT products on LAMBDA.
- Full-shape and other DESI products from the DESI data releases.
- Weak lensing from KiDS or DES public releases; larger likelihoods and a modelling choice for non-linear scales.
- Long multi-chain runs on a cluster: their allocation, their yes for each submission.
- Emulators for repeated Boltzmann calls, once an exact run exists to validate them against.

## Sources

- DESI DR2 BAO cosmology: https://arxiv.org/abs/2503.14738
- DESI 2024 VI: https://arxiv.org/abs/2404.03002
- DESI data releases: https://data.desi.lbl.gov/doc/releases/
- BAO data: https://github.com/CobayaSampler/bao_data
- SN data: https://github.com/CobayaSampler/sn_data
- CAMB: https://camb.info/
- Cobaya: https://cobaya.readthedocs.io/
- getdist: https://getdist.readthedocs.io/
- CLASS: https://github.com/lesgourg/class_public
- emcee: https://emcee.readthedocs.io/
- uv: https://docs.astral.sh/uv/
- Planck Legacy Archive: https://pla.esac.esa.int/
- LAMBDA: https://lambda.gsfc.nasa.gov/
- KiDS: https://kids.strw.leidenuniv.nl/
- DES releases: https://des.ncsa.illinois.edu/releases
