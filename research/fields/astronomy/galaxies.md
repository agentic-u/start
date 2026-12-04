---
field: astronomy
slug: galaxies
name: Galaxies and extragalactic surveys
revision: draft-1
first_light: run 2026-12-04, macOS arm64, pass
---

# Galaxies and extragalactic surveys

## Who this is for

People who study galaxies and active nuclei from survey photometry, imaging and spectra: scaling relations, stellar populations, SED fitting, morphology, redshifts, emission-line diagnostics, AGN selection and high-redshift samples. Signals: SDSS, DESI, Legacy Surveys, MPA-JHU, BPT, main sequence, mass-metallicity, SED, Sérsic, JWST NIRCam or NIRSpec, CEERS, JADES. For distances and dark energy use `cosmology`. For individual transients in galaxies use `time-domain`. For resolved Milky Way populations use `stars`. For radio or X-ray AGN work use `radio` or `high-energy`. For hydrodynamic simulations use `theory`.

## Bench

Python 3.12.15 managed by uv. `uv run --script work/first-light/galaxies.py` builds the first-light environment. For the full menu, run the pinned shared bench probe in the receipt; every package below was imported and called on 2026-12-04.

| Package | For |
| --- | --- |
| `numpy` 2.3.5, `scipy` 1.18.1, `pandas` 2.3.3 | Arrays, fits, tables |
| `matplotlib` 3.11.2 | Figures |
| `requests` 2.34.2 | The SkyServer SQL and Data Lab TAP web services |
| `astropy` 8.0.3 | FITS, units, coordinates, cosmology |
| `astroquery` 0.4.12 | MAST, VizieR and other archives |
| `photutils` 3.1.1 | Background estimation, segmentation and source catalogues on image cutouts |
| `emcee` 3.1.6 | Posterior sampling |

Open archives used without an account:

- SDSS SkyServer: SQL over HTTP, including the MPA-JHU tables `galSpecInfo`, `galSpecLine`, `galSpecExtra` in DR18.
- Astro Data Lab TAP (`https://datalab.noirlab.edu/tap/sync`, `LANG=ADQL`): `desi_dr1.zpix` and `ls_dr10.tractor`.
- Legacy Surveys viewer: FITS cutouts, for example `https://www.legacysurvey.org/viewer/fits-cutout?ra=150.0&dec=2.2&layer=ls-dr10&pixscale=0.262&size=256&bands=r`.
- MAST: public JWST and HST products through `astroquery.mast`.

AGENTS.md notes for this subfield:

- State the cosmology, the IMF and the magnitude system with every mass, luminosity and star-formation rate.
- A metallicity has a calibration attached. Never compare or concatenate values from different calibrations without a published conversion.
- Name the data release. MPA-JHU measurements in DR8 and later are not the DR4 files that many classic papers used.
- Say whether a quantity is from a fibre, an aperture or a total-light model.
- In `desi_dr1.zpix` filter on `zwarn` and `zcat_primary`, or say why not.

## First light

Recompute the local mass-metallicity relation of star-forming galaxies on the Pettini and Pagel (2004) O3N2 scale from SDSS emission-line fluxes, and lay it on the published fit.

Published: Kewley & Ellison 2008, ApJ 681, 1183 (arXiv:0801.1849), Table 2, PP04 O3N2: 12 + log(O/H) = 32.1488 − 8.51258 x + 0.976384 x² − 0.0359763 x³ with x = log M*/M☉, rms residual 0.10 dex, from SDSS DR4.

Steps:

1. One SQL query to DR18 SkyServer: primary galaxy spectra with z < 0.1, a stellar mass, S/N of at least 8 in [O II], Hβ, [O III] 5007, Hα, [N II] 6584 and [S II], and a g-band fibre-to-Petrosian flux ratio above 0.2.
2. Select star-forming galaxies with the optical criteria of Kewley et al. 2006 (arXiv:astro-ph/0605681), equations 1 to 3.
3. 12 + log(O/H) = 8.73 − 0.32 O3N2, for O3N2 < 2.
4. Take medians in 0.2 dex mass bins from 8.6 to 11.0 and compare with the published cubic.

Pass, stated beforehand: every bin with at least 100 galaxies within 0.10 dex of the published curve, and a mean absolute offset within 0.05 dex.

Result on 2026-12-04: 30,548 star-forming galaxies, 30,487 inside the O3N2 calibration range. Largest bin offset 0.030 dex, mean absolute offset 0.010 dex, scatter about the published curve 0.101 dex. Pass. Script and output: `research/receipts/astronomy-galaxies.md`.

Show the person the figure and the bin table, and say plainly what differs from the paper: the data release and its mass estimates, the sample size (39,059 after the cuts and 30,548 star-forming, against 27,730 published), the star-forming fraction (78 against 84 percent), and that the top bin holds only 55 galaxies.

## Menu

### They would expect

1. "Pull SDSS and DESI redshifts for my target list and tell me where they disagree." Staff queries both, applies the quality flags, and reports velocity differences with the spectra opened for outliers.
2. "Put my sample on the BPT diagrams and show me which objects change class when I move the S/N cut." Staff runs the stated demarcations and lists the movers.
3. "Measure sizes and aperture photometry from Legacy Surveys images for these galaxies." Staff downloads cutouts, runs photutils, and compares with the Tractor catalogue values.
4. "Give me one cross-matched table for this sample and tell me where every column came from." Staff matches on position, records radius and release, and reports ambiguous matches.
5. "What public JWST imaging covers my field?" Staff queries MAST and lists programme, instrument, filter and exposure time.
6. "Fit these SEDs." Needs Prospector or Bagpipes and their stellar population grids installed first; staff says the size, then recovers a mock galaxy before fitting real ones.

### They would not expect

1. "Redo my mass-metallicity result with every calibration in Kewley and Ellison's table that these lines support, and tell me which conclusions survive." Staff checks each implementation against its published fit, then reports which numerical trends persist for your interpretation.
2. "Rebuild this paper's sample from its methods section alone and show me how many objects each cut removes." Staff writes the query from the text, reports every ambiguity, and compares counts.
3. "Look at the image of every one of my 500 outliers and sort mergers, bad deblends and artefacts." Staff fetches each cutout, looks at it, and hands you a graded sheet with a random subset for you to audit.
4. "Use repeat spectra between DESI and SDSS to measure what the redshift errors really are." Staff finds the overlaps in your footprint and compares the scatter with the quoted uncertainties.
5. "Have a second agent make the sample selection without seeing mine, then diff the object lists." Differences are traced to a specific cut or flag.
6. "Read the high-redshift mass-metallicity papers from JWST spectra and tabulate calibration, IMF, sample size and fit, with page numbers." Staff opens each paper and marks what it could not find.

## How this field checks work

- A known relation is recovered on the same selection before a new trend is read from it.
- Calibration, IMF and cosmology are matched before any comparison with the literature.
- Selection effects are tested by moving the cuts: S/N, redshift range, aperture covering fraction.
- Outliers are looked at, as spectra and as images, before they are counted or removed.

## Traps

- Missing values coded as large negative numbers in SDSS tables. Require positive flux errors and a positive mass.
- Assuming a Data Lab query is quick: three rows of `desi_dr1.zpix` took three minutes in our check. Set long timeouts.
- Joining on the wrong identifier. `specObjID` identifies a spectrum; the photometric object comes through `SpecObj.bestObjID`.
- Applying an extinction correction twice, or to catalogue values that already carry one.
- Quoting a fibre metallicity or star-formation rate as global.
- Reading a trend created by a line S/N cut as evolution.
- Inventing a DESI or JWST programme identifier. Resolve it against the archive.

## Deeper

- SED fitting with Prospector or Bagpipes; needs model grids and their yes for the download.
- Stellar kinematics and population fitting of spectra with pPXF.
- Quantitative morphology with statmorph.
- DESI spectra themselves through SPARCL (`sparclclient`). In this run its pinned pandas conflicted with the shared environment, so give it its own.
- JWST reduction from uncalibrated files: heavy, with large reference data; say the size first.

## Sources

- SDSS DR18 SkyServer SQL: https://skyserver.sdss.org/dr18/SearchTools/sql
- SDSS DR18: https://www.sdss.org/dr18/
- Astro Data Lab: https://datalab.noirlab.edu/
- DESI DR1: https://data.desi.lbl.gov/doc/releases/dr1/
- Legacy Surveys DR10: https://www.legacysurvey.org/dr10/
- MAST: https://mast.stsci.edu/
- astroquery: https://astroquery.readthedocs.io/
- Astropy: https://www.astropy.org/
- photutils: https://photutils.readthedocs.io/
- emcee: https://emcee.readthedocs.io/
- uv: https://docs.astral.sh/uv/
- Kewley & Ellison 2008: https://arxiv.org/abs/0801.1849
- Kewley et al. 2006: https://arxiv.org/abs/astro-ph/0605681
- Prospector: https://prospect.readthedocs.io/
- Bagpipes: https://bagpipes.readthedocs.io/
- pPXF: https://pypi.org/project/ppxf/
- statmorph: https://statmorph.readthedocs.io/
- SPARCL client: https://sparclclient.readthedocs.io/
