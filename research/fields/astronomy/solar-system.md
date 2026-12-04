---
field: astronomy
slug: solar-system
name: Solar system and small bodies
revision: draft-1
first_light: run 2026-12-04, macOS arm64, pass
---

# Solar system and small bodies

## Who this is for

People who find, track and characterize asteroids, comets, centaurs and trans-Neptunian objects: survey searches, linking, astrometry, orbit fitting, ephemerides, light curves, colours and surfaces. Signals: MPC, observatory code, tracklet, linking, precovery, Horizons, SBDB, TNO, NEO, ZTF, DECam, LSST. If the target is a planet around another star, use `exoplanets`; supernovae and variables, `time-domain`; long-term dynamics without observations, `theory`; detector work, `instrumentation`.

## Bench

Python 3.12.15 managed by uv 0.13.1. Every package below was imported and called in the dated Bench probe in the receipt. The first result runs as a script with its own pinned header.

| Package | Pinned | For |
| --- | --- | --- |
| `numpy`, `scipy` | 2.5.5, 1.18.1 | Arrays, k-d trees, least squares |
| `astropy` | 8.0.3 | FITS tables, time scales, Earth position |
| `jplephem` | 2.24 | Reading JPL planetary ephemeris kernels |
| `rebound` | 5.2.3 | N-body propagation (IAS15) |
| `matplotlib`, `requests` | 3.11.2, 2.34.2 | Figures and service queries |
| `astroquery` | 0.4.12 | Horizons and other services from Python |

Open services, no account:

- IRSA ZTF public releases: image metadata search and per-quadrant PSF-fit catalogues (about 330 KB each).
- JPL Horizons (API, and the file API for lists of exposure times) and the Small-Body Database.
- NAIF kernels: `de440s.bsp` (33 MB) and `gm_de440.tpc`.
- Minor Planet Center observations API (`get-obs`).
- IMCCE SkyBoT cone search for known objects in a field at a time.

AGENTS.md notes:

- State the time scale (UTC or TDB), observatory code (ZTF is I41), light-time treatment, frame, and whether elements are heliocentric or barycentric, with their epoch.
- Comparing with JPL means naming the solution number and its data span.
- Recover known objects in the same data before trusting any search.
- Nothing is reported to the Minor Planet Center without the person deciding to send it.
- Public archives answer 503 at times: retry with backoff, and treat an empty answer as a question.

## First light

Recover the dwarf planet (136199) Eris in public ZTF catalogues without giving the search its ephemeris, then fit its orbit from ZTF positions alone and compare with JPL.

The region (ZTF field 399, CCD 9, quadrant 4, September and October 2018) was chosen because it contains Eris. Say so. The search itself gets detections, times and the observer's position only.

1. Query IRSA for the quadrant; take the deepest clean zg or zr image each night; download the PSF catalogues; keep S/N of 5 or more.
2. Drop detections repeated within 1.5 arcsec on another night. Over barycentric distances 25 to 150 au, move each detection to the barycentre and link uniform motion.
3. Controls: shuffle image times (should find nothing); inject 100 synthetic movers into the same lists.
4. Fit an orbit (REBOUND IAS15 with planets from DE440s), predict into 2019 to 2025, and add matching detections season by season.
5. Only now query Horizons and SBDB.

Pass, stated beforehand: exactly one track on 10 or more nights with rms 1 arcsec or better; median separation from Horizons below 0.5 arcsec; barycentric distance within 0.5 percent, inclination within 0.05 deg, node within 0.1 deg, semimajor axis within 5 percent. Last run: one track, 26 nights, 0.164 arcsec; separation 0.131 arcsec; 96.04 au; shuffled runs found 0, 0, 0; 100 of 100 injected movers recovered; from 111 detections over 7.37 years, a = 67.938 au (JPL 67.934), i = 43.9255 deg (43.9258).

The recorded cold run took 543 s; allow 10 minutes when rounding up, with under 200 MB of downloads. All original criteria pass: q was not one of them. At JD 2461200.5 TDB, q = 38.15480 +/- 0.00235 au differs from JPL's 38.16267 au by 3.4 formal sigma; this is not full element agreement or a total-error estimate. Show the track, offsets, controls and element differences. Scripts and output: `research/receipts/astronomy-solar-system.md`.

## Menu

### They would expect

1. "Give me the I41 ephemeris at every exposure midpoint." Horizons file API with the exact request saved; checked on one epoch through astroquery.
2. "What known objects are in this field at that time?" SkyBoT cone search; checked that an object you expect is listed.
3. "Pull every MPC observation of this object." `get-obs`; counts and span compared with the SBDB solution.
4. "Fit an orbit to my astrometry and compare it with JPL." REBOUND with DE440s perturbers; residuals plotted and differences quoted in sigma.
5. "Recover this known object in my survey field before I look for new ones." The first-light search on their field, with its nulls.
6. "Extract the photometry along this track and look for rotation." Catalogue magnitudes with comparison stars; checked against a shuffled-time periodogram.

### They would not expect

1. "Run the same search over a whole strip of quadrants." One quadrant-season took 26 catalogues and 4 seconds of linking; staff measures, states total gigabytes and hours, then asks.
2. "Find precoveries and later detections in every public season, and list every miss." The extension loop, with each non-detection explained or left open.
3. "Map our completeness against distance, rate and magnitude by injection." Thousands of synthetic movers; catalogue-level only unless images are used.
4. "Have a second agent link the same detections by a different method." Two linkers, then a look at every disagreement.
5. "Check every orbit in our table against JPL and the MPC and explain the differences." Epochs and frames matched first; discrepancies listed.
6. "Read the follow-up papers on this population and tabulate every colour with its page." Each value opened and located; missing ones marked.

## How this field checks work

- Known objects recovered in the same data, with the same cuts, before any new candidate is taken seriously.
- Null tests: scrambled times, reversed order, offset fields.
- Injection and recovery, with the level (catalogue or image) stated.
- Astrometric residuals plotted against time, filter and signal-to-noise.
- An independent ephemeris or orbit code on anything surprising.

## Traps

- Calling a search blind when the field was chosen around the answer.
- Reading a catalogue-level injection as image completeness.
- Removing "stationary" sources aggressively enough to lose objects near their stationary points.
- Letting a two-month arc fix the line-of-sight velocity: it needs a stated prior until the arc grows.
- Quoting formal element errors as total errors. Here the mean offset from JPL is about 0.15 arcsec and q differs by 3.4 sigma.
- Mixing UTC and TDB, geocentre and observatory, or osculating epochs.
- Believing an empty service reply: SkyBoT returned nothing once here and a full list minutes later.

## Deeper

- Image-level injection and shift-and-stack on ZTF or DECam images: gigabytes, state the size first.
- DECam and other data from the NOIRLab Astro Data Archive.
- ASSIST for ephemeris-quality integration (large kernel files); find_orb as an independent orbit fitter; Sorcha for survey simulation. None run here.
- Their own telescope time and unpublished astrometry, read only unless they say otherwise.
- A cluster for sky-scale linking: their allocation, their yes for each submission.

## Sources

- IRSA ZTF: https://irsa.ipac.caltech.edu/Missions/ztf.html
- ZTF image API: https://irsa.ipac.caltech.edu/docs/program_interface/ztf_api.html
- ZTF public releases: https://www.ztf.caltech.edu/ztf-public-releases.html
- JPL Horizons API: https://ssd-api.jpl.nasa.gov/doc/horizons.html
- Horizons file API: https://ssd-api.jpl.nasa.gov/doc/horizons_file.html
- JPL Small-Body Database API: https://ssd-api.jpl.nasa.gov/doc/sbdb.html
- NAIF planetary kernels: https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/
- MPC observations API: https://docs.minorplanetcenter.net/mpc-ops-docs/apis/get-obs/
- SkyBoT: https://ssp.imcce.fr/webservices/skybot/
- jplephem: https://github.com/brandon-rhodes/python-jplephem
- REBOUND: https://rebound.hanno-rein.de/
- astroquery: https://astroquery.readthedocs.io/
- NOIRLab Astro Data Archive: https://astroarchive.noirlab.edu/
- ASSIST: https://assist.readthedocs.io/en/latest/
- find_orb: https://www.projectpluto.com/find_orb.htm
- Sorcha: https://sorcha.readthedocs.io/en/latest/
- uv: https://docs.astral.sh/uv/
- Holman et al. 2018, HelioLinC: https://arxiv.org/abs/1805.02638
- Brown, Trujillo and Rabinowitz 2005, discovery of Eris: https://arxiv.org/abs/astro-ph/0508633
- Bellm et al. 2019, ZTF: https://arxiv.org/abs/1902.01932
- Masci et al. 2019, ZTF data processing: https://arxiv.org/abs/1902.01872
