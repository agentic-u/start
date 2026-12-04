---
field: astronomy
slug: theory
name: Theory and simulation
revision: draft-1
first_light: run 2026-12-04, macOS arm64, partial (frequency tolerances met; relativity shift 0.307 instead of 0.43 +/- 0.07 arcsec/yr)
---

# Theory and simulation

## Who this is for

People who learn about the sky by computing it: planetary and stellar dynamics, secular theory, N-body and hydrodynamic simulation, and analysis of simulation snapshots. Signals: REBOUND, Wisdom-Holman, symplectic, secular frequency, Laskar, resonance, MEGNO, Lyapunov time, snapshot, IllustrisTNG, EAGLE, yt. If the question is galaxy populations or large-scale structure, use `galaxies` or `cosmology`; ephemerides and survey objects belong to `solar-system`; transit and radial-velocity fitting to `exoplanets`.

## Bench

Python 3.12.15 managed by uv 0.13.1. Every package below was imported and called in the receipt's dated Bench probe. The first result runs as a script with its own pinned header.

| Package | Pinned | For |
| --- | --- | --- |
| `rebound` | 5.2.3 | N-body integration (WHFast, IAS15), MEGNO, simulation archives |
| `reboundx` | 5.1.0 | Added forces, here general relativity |
| `numpy`, `scipy` | 2.5.5, 1.18.1 | Arrays, Fourier analysis, optimisation |
| `matplotlib` | 3.11.2 | Figures |
| `requests` | 2.34.2 | JPL and archive queries |
| `yt` | 4.4.4 | Analysis of grid and particle data |
| `astroquery` | 0.4.12 | NASA Exoplanet Archive and JPL services |

The probe exercises yt on a synthetic uniform cube and astroquery by constructing a Horizons request. A real snapshot format still needs its own admission and check.

Open sources, no account: JPL Horizons (state vectors through its API), NAIF generic kernels (`gm_de440.tpc` for GM values), the NASA Exoplanet Archive TAP service.

AGENTS.md notes:

- State the integrator, step, corrector, units and G with every run, and report the energy error.
- State the frame. Inclination frequencies are read in the invariable plane; say whether elements are heliocentric or barycentric.
- Save initial conditions with their source and epoch, and the exact package versions.
- In a chaotic system quote the time span with every frequency, and do not compare trajectories beyond a few Lyapunov times.
- REBOUND 5 sets WHFast options on `sim.integrator`; the old `sim.ri_whfast` is gone. With `safe_mode = 0`, call `sim.synchronize()` before reading particles.

## First light

Recover the secular frequencies of the Solar System by direct integration and compare with Laskar et al. 2011, A&A 532, A89 (arXiv:1103.1084), Table 6, column La2010a.

1. Fetch states at JD 2451545.0 from JPL Horizons and GM values from `gm_de440.tpc`. Rotate to the invariable plane.
2. Integrate the Sun and eight planets for 10 Myr with WHFast, step 8 d, corrector 11, `gr_potential`; a second run without relativity beside it.
3. Sample heliocentric elements every 500 yr. Fourier-analyse e exp(i varpi) and sin(i/2) exp(i Omega).
4. Identify each mode as the strongest unclaimed line in the series of the planet it dominates. Never pick the line closest to the published number.

Partial against the original criteria: g5 to g8 and s6 to s8 within 0.02 arcsec/yr pass; g1 to g4 and s1 to s4 within 0.2 pass. Last run: 0.0010 and 0.070 at worst. The third criterion fails: relativity shifts g1 by 0.307 instead of 0.43 +/- 0.07 arcsec/yr; the outer-frequency shifts remain below 0.01. A 10 Myr window resolves about 0.13 arcsec/yr, and Mercury's g1 spreads over several lines. The receipt records an earlier answer-guided identification rule; the rule above was adopted after that run and before the recorded rerun. It is not a blind independent test.

The recorded cold run took 549 s; allow 10 minutes when rounding up. Laskar 2008, Icarus 196, 1-15, section 3.4 gives the 0.43 arcsec/yr GR contribution. The source of the full 0.43 +/- 0.07 target, including its tolerance, was not verified; retain it as the original criterion. Show the spectrum, frequency differences, numerical diagnostics and failed check. Scripts and output: `research/receipts/astronomy-theory.md`.

## Menu

### They would expect

1. "Integrate this system and look for instability over a stated span." Staff builds it in REBOUND, runs WHFast or IAS15, and reports the numerical diagnostics and the effect of halving the step; a finite run does not establish long-term stability.
2. "Compute MEGNO across a grid of eccentricity and period ratio." Staff runs the grid in parallel; checked on a case known to be regular (value near 2).
3. "Set up this multiplanet system from the archive's current parameters." Exoplanet Archive TAP, with the reference for each value; checked against the paper.
4. "Add relativity, tides or migration and show me what changes." REBOUNDx; each force is first tested against an analytic rate. Only `gr_potential` has been run here.
5. "Run a convergence test on step size and integrator." Staff repeats with smaller steps and IAS15 on a shorter span and tabulates differences.
6. "Analyse these snapshots: profiles, projections, the quantity in my paper." Use the probed yt or their reader, with the format first checked by reproducing a number they already know.

### They would not expect

1. "Reproduce Table 3 of this paper from its methods section alone, and list what the section leaves out." Staff builds the run, compares, and writes the missing choices as questions.
2. "Have a second agent write the frequency analysis independently." Two codes on the same saved elements; lines that disagree are examined.
3. "Run 100 clones of this system differing by metres and show the spread." Staff estimates core-hours from a timed run first; past the laptop it needs their cluster and their yes.
4. "Find every result in my analysis that depends on a choice made after seeing the answer." Staff rereads scripts and notes, reruns with the choice made blind, and reports what survives.
5. "Integrate every resonant-chain candidate in the archive with the same protocol and rank them." One query, one pipeline, one page per system, after a timing estimate.
6. "Check every number in my methods section against the run logs and saved files." Each value traced or marked untraceable.

## How this field checks work

- Conserved quantities first, then step-size convergence, then comparison with an independent code or integrator.
- A published solution is reproduced before the model is changed.
- Identification rules for modes and resonances are written before the numbers are compared.
- Sensitivity to initial conditions is measured with clones, not assumed.
- Saved states and scripts let someone else restart the run.

## Traps

- Choosing the spectral line nearest the published value. An earlier analysis here passed the relativity check that way, using the sixth strongest line of Mercury's series.
- Quoting a frequency more finely than the time span allows without saying how it was refined.
- Wisdom-Holman integrators through close encounters. Use IAS15 or a hybrid and check.
- Mixing frames: ecliptic and invariable-plane inclinations give different spectra.
- A step chosen for the giant planets while Mercury or an inner binary is in the system.
- Reading particle states between unsynchronised symplectic steps.

## Deeper

- Longer integrations (20 to 50 Myr) to resolve the inner modes, and ensembles for chaos: hours to days.
- ASSIST for ephemeris-quality test particles: needs large kernel files; not run here.
- IllustrisTNG (https://www.tng-project.org/data/) and EAGLE (https://astro.dur.ac.uk/ICC/Eagle/database.php) public releases: each needs the person's own registration, and downloads run to gigabytes.
- Hydrodynamics codes of their choice, built and tested on a standard problem first.
- Their cluster: their allocation, their yes for every submission.

## Sources

- REBOUND: https://rebound.hanno-rein.de/
- REBOUNDx: https://reboundx.readthedocs.io/en/latest/
- ASSIST: https://assist.readthedocs.io/en/latest/
- yt: https://yt-project.org/
- SciPy: https://scipy.org/
- JPL Horizons API: https://ssd-api.jpl.nasa.gov/doc/horizons.html
- NAIF constants: https://naif.jpl.nasa.gov/pub/naif/generic_kernels/pck/gm_de440.tpc
- NASA Exoplanet Archive: https://exoplanetarchive.ipac.caltech.edu/
- IllustrisTNG data: https://www.tng-project.org/data/
- EAGLE database: https://astro.dur.ac.uk/ICC/Eagle/database.php
- uv: https://docs.astral.sh/uv/
- Laskar et al. 2011: https://arxiv.org/abs/1103.1084
- Laskar 2008, section 3.4: https://faculty.wcas.northwestern.edu/yoram/teaching/astron441planets/00web/laskar2008.pdf
- Rein and Liu 2012, REBOUND: https://arxiv.org/abs/1110.4876
- Rein and Tamayo 2015, WHFast: https://arxiv.org/abs/1506.01084
- Tamayo et al. 2019, REBOUNDx: https://arxiv.org/abs/1908.05634
