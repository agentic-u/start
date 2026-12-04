---
field: astronomy
slug: radio
name: Radio and millimetre astronomy
revision: draft-1
first_light: run 2026-12-04, macOS arm64, pass
---

# Radio and millimetre astronomy

## Who this is for

People who work from visibilities, cubes and arrival times: interferometric imaging and VLBI, spectral lines, pulsar timing, fast radio bursts. Signals: uv coverage, closure phase, self-calibration, CLEAN, beam, moment map, HI, CO, TOA, DM, timing residuals, ATNF, CHIME. If the question is about the galaxies the lines come from, use `galaxies`; transients across all bands, `time-domain`; X-ray or gamma-ray counterparts, `high-energy`; receivers and correlators, `instrumentation`.

## Bench

Python 3.12 in `env/py`. Before installing or importing anything, follow the receipt's cache setup: create the bench-local directories first and set uv, Astropy, XDG, Matplotlib and temporary paths inside the bench. Keep ephemerides and clock downloads there too. The receipt's first-light environment is separate from this larger menu bench.

Install from the bench root:

```
uv venv env/py --python 3.12
uv pip install --python env/py/bin/python numpy==2.5.5 scipy==1.18.1 matplotlib==3.11.2 astropy==8.0.3 ehtim==1.3.2 pint-pulsar==1.1.8 psrqpy==1.3.3 astroquery==0.4.12 radio-beam==0.3.10 spectral-cube==0.7.0 certifi==2026.11.20
```

| Package | For |
| --- | --- |
| `ehtim` (eht-imaging) | UVFITS, closure quantities, regularized imaging and self-calibration |
| `pint-pulsar` | Released pulsar timing models and residuals; the wideband refit did not converge |
| `psrqpy` | The ATNF pulsar catalogue |
| `astroquery` | ALMA Science Archive, CADC, VizieR |
| `spectral-cube`, `radio-beam` | Cubes, spectral axes, moments, beams |
| `astropy`, `numpy`, `scipy`, `matplotlib` | FITS, units, fitting, figures |
| `certifi` | A CA bundle for Python builds that ship none |

Open archives used, none needing an account: the EHT's 2017 M87 Stokes I visibilities (GitHub, also DOI 10.25739/g85n-f134); the NANOGrav 12.5-year wideband release (Zenodo 4312887); the ATNF catalogue; CHIME/FRB Catalog 1 as VizieR J/ApJS/257/59; public ALMA metadata through astroquery; VLASS records at CADC; THINGS HI maps at MPIA.

For psrqpy, use the receipt probe's assignments to both `psrqpy.utils.CACHEDIR` and `psrqpy.search.CACHEDIR` before querying. `PSRQPY_CACHE_DIR` is not read by this version; its macOS default would otherwise escape the bench.

AGENTS.md notes for this subfield:

- State the brightness unit (Jy/beam, Jy/pixel, K) and carry BMAJ, BMIN and BPA.
- State the velocity convention (radio or optical), the frame and the rest frequency.
- In sky images east is left and position angle runs east of north. Check the sign of CDELT1.
- Name the triangle, in order, for every closure phase, and say whether errors are thermal only.
- For timing, state the ephemeris, clock realisation, time units (TDB or TCB), binary model, and narrowband or wideband TOAs.
- State the catalogue and its version.

## First light

Reconstruct M87* for 11 April 2017 from the Event Horizon Telescope's released visibilities and measure the ring.

Published (EHT Collaboration 2019, ApJL 875, L4, Table 7, eht-imaging, 11 April): diameter d = 41.0 ± 1.4 μas, width 15.5 ± 1.8 μas, brightness position angle η = 168.0 ± 6.9°, asymmetry A = 0.20 ± 0.02. Paper I (ApJL 875, L1) gives d = 42 ± 3 μas.

1. Fetch the released UVFITS archive (1.6 MB) and the collaboration's fiducial eht-imaging pipeline at fixed commits.
2. Change one line, `ttype = 'nfft'` to `ttype = 'direct'`.
3. Run the pipeline on the low and high bands together. It writes a 64 by 64 FITS image.
4. Measure it with code based on Paper IV section 9.1: find the centre that minimises the spread of radial peak distances, then take diameter, width and first-mode orientation.

Pass, stated beforehand: d within 41.0 ± 1.4 μas, η within 168.0 ± 6.9°, and d within Paper I's 42 ± 3 μas. Width and asymmetry are reported, not tested.

Run on 2026-12-04: d = 40.7 ± 1.3 μas, η = 167.7 ± 2.6°, width 15.4 ± 0.8 μas, A = 0.20 ± 0.01. Pass. Empty folder to result in 245 s on a loaded Apple silicon laptop. Show the person the image with the published circle on it, the radial profiles, and the two sets of numbers. Scripts and log: `research/receipts/astronomy-radio.md`.

Say what this is: a re-run of the collaboration's own pipeline plus a fresh measurement code. It is not an independent imaging method.

The quoted run uncertainties describe variation within one image. Table 7 also includes variation across imaging settings. The receipt flags a difference between the implemented orientation average and the paper's circular mean; agreement here does not establish an exact reproduction of that estimator.

## Menu

### They would expect

1. "Give me the closure phases on every triangle with ALMA in it." Staff loads both bands, scan-averages, lists the 15 triangles. Check: the trivial ALMA–APEX–SMT triangle should sit near zero (this bench: −1.5 ± 0.9° low band, −1.7 ± 0.9° high).
2. "Image the other three days with the same settings." Staff runs the same pipeline on 5, 6 and 10 April, which are in the archive already fetched. Check: Paper IV Table 7 rows.
3. "Load the released J1614−2230 timing model and show me its residuals and Shapiro parameters." Staff computes residuals for the NANOGrav 12.5-year wideband TOAs and reads the released model's parameters, explicitly labelled as released values, not a new fit. Needs DE436 (120 MB). A longer refit also failed to converge and warned about unsupported correlated errors; it is kept in the receipt.
4. "What is the HI mass of DDO 154 from the THINGS map?" Staff reads the natural-weighted moment 0 map and beam. On this bench: 82.2 Jy km/s and 3.58 × 10^8 solar masses at 4.3 Mpc, against 82.1 and 3.58 × 10^8 in Walter et al. 2008.
5. "What public ALMA data cover this source?" Staff queries the archive and lists projects, bands and release status. Check: the counts say when a query was capped.
6. "How many bursts in CHIME Catalog 1, and how many from repeaters?" Staff pulls the table: 600 rows, 536 burst names, because sub-bursts get their own rows. Check: the paper reports 536 bursts, 62 of them from 18 previously reported repeaters.

### They would not expect

1. "Leave out one station at a time, reimage, and tell me which features survive." Staff runs one reconstruction per station and tabulates diameter, orientation and fit statistics, with the lost coverage beside each.
2. "Sweep the regularizer weights and show me how far the diameter moves." A grid of reconstructions with fit statistics; unacceptable fits are kept and marked. Budget minutes per image.
3. "Have a second agent measure the ring from our FITS file with its own code, without seeing our numbers." A fresh agent gets the image and the section of the paper. Differences are reported, not averaged.
4. "For every binary in ATNF, compute the mass function and minimum companion mass and show me which systems stand apart." Staff queries period and projected semi-major axis, states the assumed pulsar mass, lists the binaries missing either number, and checks a handful against their timing papers.
5. "Compute residuals from every released model in the 12.5-year wideband release and rank where they differ from the released residuals." Staff budgets the batch first, keeps every failure and compares the released models without refitting them.
6. "For each repeater in CHIME Catalog 1, show me how DM and width vary from burst to burst." Staff groups by repeater name, handles sub-bursts, and plots each source with the table's uncertainties.

## How this field checks work

- Images are judged in data space: residuals in visibility and closure quantities, and the fit statistics for each.
- Structure is believed after synthetic data with the same coverage recover it and absent structure stays absent.
- Trivial triangles and calibrator behaviour are looked at before science closure phases.
- Bands, days and independent methods are compared before a feature is described.
- A timing solution comes with its residual rms, reduced chi-square, and the changes from the previous solution.

## Traps

- The released EHT pipeline asks for NFFT. Without that binding it stops with `NameError: name 'NFFT' is not defined`; the direct transform works at this data size.
- `ehtim` 1.3.2's own ring extraction (`features/rex.py`) calls `scipy.interpolate.interp2d`, which current SciPy no longer provides. Write and test your own.
- THINGS moment 0 maps are in `JY/B*M/S`. Divide by pixels per beam and by 1000 to get Jy km/s.
- CHIME's VizieR table has more rows than bursts.
- On Apple silicon PINT warns that the platform lacks extended precision. Say so in any timing result and check whether it matters for the precision claimed.
- PINT could not fetch DE436 from its mirrors in this run. Fetch it from JPL over HTTPS and load it with `load_kernel`.
- The CDS VizieR VOTable endpoint returned 404 in this run; the CfA mirror answered.
- A ring appearing in an image is not evidence that the data require one.

## Deeper

- Refitting the NANOGrav wideband models: a solver that handles their correlated-error model and a demonstrated converged fit. The tested PINT refit failed; the bench currently supports loading models and computing residuals.
- Calibration of raw VLA or ALMA data in CASA: a heavy install and their own project data or a large archive download.
- Polarimetry: the release used here is Stokes I only.
- Spectral-line cubes at survey size: disk space, and an agreed download.
- Their own unpublished or proprietary data stays on their machine and is theirs to connect.

## Sources

- EHT Paper I: https://arxiv.org/abs/1906.11238
- EHT Paper IV: https://arxiv.org/abs/1906.11241 (DOI https://doi.org/10.3847/2041-8213/ab0e85)
- EHT data release: https://github.com/eventhorizontelescope/2019-D01-01 and https://doi.org/10.25739/g85n-f134
- EHT imaging pipelines: https://github.com/eventhorizontelescope/2019-D01-02
- eht-imaging: https://github.com/achael/eht-imaging
- PINT: https://github.com/nanograv/PINT
- psrqpy: https://github.com/mattpitkin/psrqpy
- ATNF Pulsar Catalogue: https://www.atnf.csiro.au/research/pulsar/psrcat/
- NANOGrav 12.5-year wideband release: https://zenodo.org/records/4312887
- Alam et al. 2021, wideband timing paper: https://arxiv.org/abs/2005.06495
- Demorest et al. 2010: https://arxiv.org/abs/1010.5788
- JPL DE436: https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de436.bsp
- CHIME/FRB Catalog 1: https://arxiv.org/abs/2106.04352 and https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/ApJS/257/59
- THINGS data: https://www2.mpia-hd.mpg.de/THINGS/Data.html
- Walter et al. 2008: https://arxiv.org/abs/0810.2125
- astroquery: https://astroquery.readthedocs.io/
- ALMA Science Archive: https://almascience.eso.org/aq/
- CADC: https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/
- spectral-cube: https://spectral-cube.readthedocs.io/
- radio-beam: https://radio-beam.readthedocs.io/
- CASA: https://casa.nrao.edu/
- uv: https://docs.astral.sh/uv/
