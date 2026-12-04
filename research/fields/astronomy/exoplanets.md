---
field: astronomy
slug: exoplanets
name: Exoplanets and transits
revision: draft-1
first_light: run 2026-12-04, macOS arm64, pass
---

# Exoplanets and transits

## Who this is for

People who find and characterize planets around other stars from photometry and spectra: transit searches and vetting, light-curve fitting, timing variations, phase curves, radial-velocity follow-up, and atmospheres. Signals: TESS, Kepler, K2, TOI, TIC, transit depth, BLS, TTV, RV, HARPS, JWST transmission spectra. If they mostly study the host stars, use `stars`. If they build the spectrograph or the pipeline, use `instrumentation`. If they model planet formation or dynamics numerically, use `theory`.

## Bench

Python 3.12.15, managed by uv 0.13.1. Every package below was imported and called in the receipt's dated Bench probe, including a synthetic emcee sampling run. Pin these exercised versions:

| Package | Version | For |
| --- | --- | --- |
| `lightkurve` | 2.6.0 | MAST light curves, flattening and folding |
| `astropy` | 8.0.3 | FITS, times and Box Least Squares |
| `astroquery` | 0.4.12 | Archive queries |
| `batman-package` | 2.5.3 | Transit models |
| `setuptools` | 84.2.1 | Supplies the distutils import batman needs on Python 3.12 |
| `emcee` | 3.1.6 | Posterior sampling |
| `numpy`, `scipy`, `matplotlib` | 2.5.5, 1.18.1, 3.11.2 | Arrays, optimisation and figures |

batman was built from source in the cold test and needs a C compiler; a machine without Apple's command line tools needs that prerequisite resolved first. Before importing Lightkurve, set `XDG_CACHE_HOME` to the bench's absolute `env/cache` path and `XDG_CONFIG_HOME` to `env/config`, and create their `lightkurve` subdirectories. Set `lk.conf.cache_dir` to that cache directory and pass `download_dir` pointing to the bench's `data/` on every download. This prevents Lightkurve's default home-directory cache/config writes. The receipt now records the recovered cold-run cache setup and the exercised probe setup. Lightkurve's optional `tpfmodel` needs oktopus, absent here; the probed light-curve calls work without it.

Open archives, none needing an account: MAST (TESS, Kepler, K2, HST, JWST public data), the NASA Exoplanet Archive (confirmed planets, TOIs, composite parameters, via its TAP service), ExoFOP-TESS (follow-up status, read-only), Gaia DR3 (stellar parameters and contamination), SIMBAD and VizieR. The NASA ADS API needs a free token for bulk literature queries; single lookups work on the web without one.

AGENTS.md notes for this subfield:

- Times are BJD_TDB unless a source says otherwise. TESS uses BTJD = BJD − 2457000; Kepler uses BKJD = BJD − 2454833. Never mix them silently.
- Say which light curve: SPOC 120 s or 20 s, QLP, or a custom extraction from full-frame images, and whether flux is SAP or PDCSAP.
- Identify a target by TIC or KIC number as well as name. Names resolve ambiguously.
- TESS pixels are 21 arcseconds. Check Gaia for neighbours before believing a depth.
- Quote a period with its uncertainty and the baseline it came from.

## First light

Recover the orbital period of the hot Jupiter WASP-18 b from one sector of TESS photometry and compare it with the published ephemeris.

1. Download the SPOC 120-second light curve of TIC 100100827, sector 2, with `flux_column="pdcsap_flux"` and `quality_bitmask="default"`.
2. Remove NaNs, normalize, then flatten with `window_length=1501` cadences (2.08 d), `polyorder=2`, `break_tolerance=50`, `niters=5`, `sigma=3`. Keep finite time, flux and error, with flattened flux below 1.01. Search 0.5 to 5 d with BLS.
3. Refine the strongest peak and check half and twice its period. Time 27 individual transits against the folded template; fit a weighted linear ephemeris and inflate its covariance by the reduced chi-squared if above unity, as in the receipt. This gives P = 0.9414578 +/- 0.0000037 d over 27.406 d.
4. Compare with Shporer et al. 2019, AJ 157, 178, Table 2: P = 0.9414526 (+0.0000016/-0.0000015) d, transit depth (Rp/Rs)^2 = 9439 (+27/-26) ppm. The paper jointly fits sectors 2 and 3. Our central-half depth is 10734 ppm, not the area ratio; 10651 ppm is the receipt's computed limb-darkened comparison using the paper's shape parameters with a circular-orbit approximation. It is not a printed depth or the paper's exact model (e = 0.0091).

Pass, stated beforehand: period within 0.001 d and a single clean transit about one percent deep. The script implements the latter as central depth 0.7 to 1.3 percent with no outside-transit phase bin deeper than a fifth of it. Both pass (outside bin 470 ppm). Empty folder to result: 355 s, about 6 minutes. Show the folded plot, periods, uncertainty and citation. Full script: `research/receipts/astronomy-exoplanets.md`.

## Menu

### They would expect

1. "Pull every TESS sector for this star and make me a clean, detrended light curve." Staff downloads all sectors, reports which pipeline each came from, stitches and flattens, and shows before and after. Checked against the archive's sector list.
2. "Fit this transit and give me Rp/Rs, a/Rs, inclination and T0 with uncertainties." Staff fits a batman model with emcee, shows the chains and parameter correlations, and compares with the Exoplanet Archive values.
3. "Is this TOI already known, and who has followed it up?" Staff reads the Exoplanet Archive and ExoFOP, lists dispositions and observations, and opens the papers.
4. "Check this candidate for contamination." Staff queries Gaia for sources within the aperture, computes the dilution, and inspects the centroid and the difference image where pixel files exist.
5. "Make the figure for the paper." Staff produces the phase-folded plot with residuals in the journal's column width and keeps the script that made it.
6. "What changed about this planet in the literature since 2023?" Staff searches ADS and arXiv, opens each hit, and writes a dated summary in which every statement cites what was opened.

### They would not expect

1. "Run the same vetting on all 400 candidates in my list and rank them." Staff times a sample and estimates total data, memory and runtime before scheduling the batch; returns diagnostics and injection-recovery checks, without promising overnight completion.
2. "Search for transit timing variations in every multi-sector planet in this table." Staff fits individual transit times per target, builds the O−C diagrams, and reports which ones depart from a linear ephemeris and by how much.
3. "Have a second agent redo my published fit from scratch without seeing my numbers." A fresh agent gets the data and the question only. You compare the two answers. Disagreement is the interesting result.
4. "Read these forty papers on hot-Jupiter phase curves and build the table of every measured day-night contrast, with the page each number came from." Staff opens each paper, extracts the values with their locations, and marks the ones it could not find.
5. "Draft the observing proposal's target list: every confirmed planet observable from Paranal in March brighter than V = 11 with a transit longer than two hours." Staff queries the archive, computes observability with astropy, and gives the table with the query that made it.
6. "Teach me to do the atmospheric retrieval myself, on this planet, and stop me when I get something wrong." Requires a separately installed and verified retrieval code and opacity data first; the transit bench cannot perform it.

## How this field checks work

- Injection and recovery: inject synthetic transits into the real light curve and confirm the pipeline finds them at the claimed depth.
- Odd and even transits compared, and a search for a secondary eclipse, before calling anything a planet.
- A fit is compared with the archive's composite values and the disagreement is explained, not averaged away.
- A second detrending is tried. If the result changes with the window, say so.
- "Validated", "confirmed" and "candidate" keep the field's meanings.

## Traps

- Folding on a harmonic or alias of the true period. Check P/2 and 2P.
- Flattening with a window short enough to eat the transit.
- Treating PDCSAP as ground truth for long-period signals it has removed.
- Quoting an archive's default parameter set without saying which reference it comes from.
- Inventing a TOI or TIC number. Always resolve the identifier against the archive.
- Mixing BTJD with BJD in an ephemeris.

## Deeper

- Atmospheric retrievals (petitRADTRANS, POSEIDON, TauREx): heavier installs and opacity data measured in gigabytes; say so before downloading.
- Radial velocities: public HARPS and HIRES archives, `radvel` and `exoplanet` for joint fits.
- Full-frame-image photometry at scale with `eleanor` or TESSCut; needs disk space.
- JWST: the public MAST holdings and the `jwst` pipeline; proprietary programmes need their own MAST login, which is theirs to connect.
- A cluster for population-scale searches: their allocation, their yes for every submission.

## Sources

- Lightkurve: https://lightkurve.github.io/lightkurve/
- Astropy BLS: https://docs.astropy.org/en/stable/timeseries/bls.html
- Astroquery: https://astroquery.readthedocs.io/
- MAST: https://archive.stsci.edu/
- NASA Exoplanet Archive: https://exoplanetarchive.ipac.caltech.edu/
- ExoFOP-TESS: https://exofop.ipac.caltech.edu/tess/
- batman: https://lkreidberg.github.io/batman/docs/html/index.html
- emcee: https://emcee.readthedocs.io/
- Lightkurve cache implementation (v2.6.0): https://github.com/lightkurve/lightkurve/blob/v2.6.0/src/lightkurve/config/__init__.py
- Shporer et al. 2019, Table 2: https://arxiv.org/html/1811.06020v2
- Published article: https://doi.org/10.3847/1538-3881/ab0f96
