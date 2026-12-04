---
field: astronomy
slug: stars
name: Stars and the Milky Way
revision: draft-1
first_light: run 2026-12-04, macOS arm64, pass
---

# Stars and the Milky Way

## Who this is for

People who study stars as physical objects and the Galaxy they make up: atmospheric parameters and abundances, open and globular clusters, ages, asteroseismology, pulsating and variable stars, Galactic structure, streams and orbits. Signals: Gaia, parallax zero point, RUWE, APOGEE, GALAH, LAMOST, isochrones, νmax and Δν, RR Lyrae, Cepheids, actions. If the planet is the point, use `exoplanets`. For explosive transients use `time-domain`. For other galaxies use `galaxies`. For N-body or hydrodynamic models use `theory`.

## Bench

Python 3.12.15 managed by uv. `uv run --script work/first-light/stars.py` builds the first-light environment. For the full menu, run the pinned shared bench probe in the receipt; every package below was imported and called on 2026-12-04.

| Package | For |
| --- | --- |
| `astroquery` 0.4.12 | VizieR, Gaia, MAST |
| `astropy` 8.0.3 | Units, coordinates, tables |
| `gaiadr3-zeropoint` 0.1.0 (imports as `zero_point`) | The Lindegren et al. 2021 parallax zero point |
| `galpy` 1.12.2 | Orbit integration in Galactic potentials |
| `lightkurve` 2.6.0 | Kepler and TESS light curves, periodograms, νmax and Δν estimates |
| `numpy` 2.3.5, `scipy` 1.18.1, `pandas` 2.3.3, `matplotlib` 3.11.2, `requests` 2.34.2, `emcee` 3.1.6 | Arrays, fits, figures, web queries, sampling |

Point `lightkurve`'s download directory and the astropy cache inside the bench.

Open archives used without an account: the Gaia archive (DR3), VizieR (Strasbourg, with a mirror at Harvard) including Hunt and Reffert's cluster catalogue, GALAH DR3 (`J/MNRAS/506/150`), LAMOST DR7 (`V/156`), Yu et al. 2018 red-giant seismology (`J/ApJS/236/42`) and the Gaia DR3 variability tables (`I/358`), SDSS SkyServer for APOGEE DR17 (`aspcapStar`), and MAST.

AGENTS.md notes for this subfield:

- Name the Gaia release with every `source_id`. Identifiers are not guaranteed to carry between releases.
- State RUWE and astrometric quality cuts, and whether the parallax zero point was applied.
- Gaia astrometry is at epoch J2016.0 for DR3.
- Abundances carry a survey, pipeline, release and solar scale.
- Say whether an age is from isochrones, seismology, gyrochronology or lithium, and with which models.
- νmax and Δν are quoted in μHz with the method that measured them.

## First light

Measure the distance to the Pleiades from Gaia DR3 and set it beside the radio interferometry that settled the Hipparcos dispute.

Published: Melis et al. 2014, Science 345, 1029 (arXiv:1408.6544): VLBI distance 136.2 ± 1.2 pc, against a Hipparcos distance of 120.2 ± 1.5 pc quoted in the same abstract. Second reference: Hunt & Reffert 2023, A&A 673, A114, VizieR `J/A+A/673/A114/clusters`, `Melotte_22`, mean parallax 7.3783 mas.

Steps:

1. One anonymous ADQL query: DR3 sources within 5 degrees of the cluster, in a wide box (parallax 5.5 to 10 mas, which includes both disputed distances), RUWE below 1.4, G below 18.
2. Find the densest cell in proper motion with no parallax prior, then iterate a clip in proper motion and parallax.
3. Apply the Lindegren et al. 2021 zero point star by star and take the inverse-variance mean parallax, with a 0.01 mas floor for spatial correlation.
4. Compare, and repeat the clip with two other widths.

Pass, stated beforehand: corrected distance within 2.4 pc (two sigma) of the VLBI value, and uncorrected mean parallax within 0.05 mas of the catalogue.

Result on 2026-12-04: 1050 members, 974 with a zero point (the other 76 are brighter than G = 6 or are six-parameter solutions with pseudocolour outside the model's range, and are left out of both means). Distance 135.0 ± 0.2 pc corrected, 135.66 pc uncorrected, 1.0 combined σ from the VLBI value. Uncorrected mean parallax 7.3715 mas against 7.3783. The three clips give 7.3686, 7.3713 and 7.3606 mas. Pass. Script and output: `research/receipts/astronomy-stars.md`.

Show the figure, both distances and the clip checks. The ±0.2 pc is a formal propagated error under the assumed 0.01 mas floor, not a measured total distance uncertainty or cluster depth. Membership is a simple clip, not Hunt and Reffert's selection. The Harvard mirror answered this run.

## Menu

### They would expect

1. "Pull DR3 for this cluster and give me members, a clean colour-magnitude diagram and a distance." Staff reports cuts, zero point and sensitivity to the selection, and compares with a published catalogue.
2. "Cross-match my targets with APOGEE, GALAH and LAMOST and show me where they disagree." Staff matches, keeps flags and releases, and plots differences in Teff, log g and [Fe/H].
3. "Integrate orbits for these stars and give me eccentricity and maximum height with errors." Staff samples the astrometric covariance, integrates in a named potential and repeats in a second.
4. "Measure νmax and Δν for these Kepler red giants." Staff fetches light curves, measures, and compares star by star with Yu et al. On KIC 2696955 the quick `lightkurve` estimator gave νmax 108.5 and Δν 8.73 μHz against 106.77 ± 1.70 and 8.649 ± 0.018.
5. "Fit isochrones to this cluster." Needs MIST grids from mist.science (the UBV(RI)c plus set is about 160 MB); staff first recovers the age of a cluster you trust.
6. "What do the Gaia variability tables say about this star, and does the literature agree?" Staff reads the DR3 classifications and opens the papers.

### They would not expect

1. "Rerun my membership for every cluster in this list under three selection recipes and tell me which results depend on the recipe." One page per cluster and a ranked list of fragile ones.
2. "Take every distance in my paper and recompute it with and without the zero point, then flag any sentence that changes." Staff reads the draft on your computer, after asking, and traces each number.
3. "Measure Δν for a few hundred bright red giants overnight and show me where the quick estimator fails." Failures are kept and sorted by dataset length, magnitude and νmax.
4. "Hand a second agent the star list and the question, not my numbers." Two independent answers; the difference is traced to a cut, a correction or a bug.
5. "Read the Pleiades distance papers since Hipparcos and tabulate method, value, sample and page." Staff opens each one and marks what it could not retrieve.
6. "Inject a fake stream into this patch of Gaia and tell me what my search would have recovered." Staff reports completeness against width, number of stars and distance.

## How this field checks work

- A method is run on a cluster, star or field with a known answer before it is used on a new one.
- Distances and abundances are quoted with and without the corrections applied, with the correction named.
- Uncertainties on cluster means include correlated systematics; they do not fall as one over root N without limit.
- Selections are varied, and a control field or injection test measures contamination and completeness.
- Survey parameters are compared with benchmark stars and between surveys before they are combined.

## Traps

- Inverting a parallax with large fractional error and calling it a distance.
- Sentinel values: APOGEE `aspcapStar` returns −9999 for missing abundances.
- The Strasbourg VizieR service can fail for a given query; the Harvard mirror holds the same catalogue. Say which one answered.
- Mixing columns from one catalogue that were computed differently: in Hunt and Reffert's `Melotte_22` row, `dist50` is 134.84 pc while 1000/`Plx` is 135.5 pc.
- Selecting members with a narrow parallax cut centred on the answer you expect.
- Trusting a scaling-relation mass without the Δν correction.
- Quoting a Gaia `source_id` or TIC number that was not returned by a query.

## Deeper

- MIST (mist.science) or PARSEC (stev.oapd.inaf.it) grids and a hierarchical age fit.
- Detailed seismic peak-bagging and stellar modelling with MESA and GYRE: heavy, plan it with them.
- Spectrum synthesis and their own abundance analysis; their spectra stay on their machine unless they say otherwise.
- Gaia XP continuous spectra through the Gaia DataLink service (`has_xp_continuous` marks the sources). Test a download first; the data server did not deliver during our check.
- Gaia DR4: open the ESA release page for its status before planning around it.

## Sources

- Gaia archive: https://gea.esac.esa.int/archive/
- Gaia DR3: https://www.cosmos.esa.int/web/gaia/dr3
- Gaia DR4: https://www.cosmos.esa.int/web/gaia/data-release-4
- Zero-point package: https://gitlab.com/icc-ub/public/gaiadr3_zeropoint
- Lindegren et al. 2021: https://arxiv.org/abs/2012.01742
- Melis et al. 2014: https://arxiv.org/abs/1408.6544
- Hunt & Reffert 2023: https://arxiv.org/abs/2303.13424
- VizieR: https://vizier.cds.unistra.fr/ and https://vizier.cfa.harvard.edu/
- APOGEE DR17: https://www.sdss4.org/dr17/irspec/
- SDSS SkyServer: https://skyserver.sdss.org/dr18/
- GALAH DR3: https://www.galah-survey.org/dr3/overview/
- LAMOST: https://www.lamost.org/
- galpy: https://docs.galpy.org/
- Lightkurve: https://lightkurve.github.io/lightkurve/
- Astroquery: https://astroquery.readthedocs.io/
- Astropy: https://www.astropy.org/
- uv: https://docs.astral.sh/uv/
- Yu et al. 2018 table: https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/ApJS/236/42
- MAST: https://mast.stsci.edu/
- emcee: https://emcee.readthedocs.io/
- MIST: https://mist.science/
- PARSEC (retrieved with curl during rework): https://stev.oapd.inaf.it/cgi-bin/cmd
