---
field: astronomy
slug: solar
name: The Sun and heliophysics
revision: draft-1
first_light: run 2026-12-04, macOS arm64, partial (median and distances pass; interval start fails)
---

# The Sun and heliophysics

## Who this is for

People who study the Sun, the corona and the solar wind, from remote sensing and in situ: flares and CMEs, coronal imaging, wind and turbulence, the sunspot record, space weather. Signals: SDO, AIA, HMI, SOHO, LASCO, Parker Solar Probe, FIELDS, SWEAP, GOES XRS, active region, Alfvén surface, Dst, OMNI, SunPy. Other stars' activity is `stars`; high-energy flare spectroscopy may be `high-energy`; planets and small bodies, `solar-system`; spacecraft instrument calibration, `instrumentation`.

## Bench

Python 3.12 in `env/py`. Before installing or importing anything, follow the receipt's cache setup: create the bench-local directories first and set uv, Astropy, XDG, Matplotlib and temporary paths inside the bench. Keep ephemerides and clock downloads there too. The receipt's first-light environment is separate from this larger menu bench.

Install from the bench root:

```
uv venv env/py --python 3.12
uv pip install --python env/py/bin/python "sunpy[net,timeseries,map]==8.0.1" aiapy==0.12.1 cdflib==1.3.16 astropy==8.0.3 numpy==2.5.5 matplotlib==3.11.2 certifi==2026.11.20
```

| Package | For |
| --- | --- |
| `sunpy` | Searching and fetching solar data (Fido), time series, maps, coordinates, JPL Horizons lookups |
| `aiapy` | AIA calibration tools; a synthetic pixel-restoration call was tested |
| `cdflib` | Reading heliophysics CDF files |
| `numpy`, `matplotlib` | Arrays and figures |
| `astropy` | Units and coordinates |
| `certifi` | A CA bundle for Python builds that ship none |

Open archives used, none needing an account: NASA SPDF (Parker Solar Probe), GOES-15 science-quality XRS from NCEI, the HEK event database, the VSO (one AIA level 1 image), CDAWeb (OMNI hourly), JPL Horizons through SunPy, SILSO sunspot numbers, and the CDAW LASCO CME catalogue.

Before importing SunPy, also apply the receipt's SunPy configuration. Its default working and remote-data-manager directories otherwise point outside the bench; setting Fido's fetch path alone does not contain them.

AGENTS.md notes for this subfield:

- Times are UT unless stated; know which epoch type a CDF file carries.
- State the solar radius used and the coordinate frame (heliographic Stonyhurst or Carrington, helioprojective).
- Name instrument, data level, product version and quality-flag treatment.
- Say which GOES flare scale: science-quality or the older operational one.
- State the sunspot series version and the smoothing.
- State the Alfvén Mach definition: radial or total, proton or electron density, which velocity instrument.

## First light

Parker Solar Probe crosses below the Alfvén surface on 28 April 2021.

Published (Kasper et al. 2021, PRL 127, 255101, Table I, interval I1): 09:33 to 14:42 UT, 19.8 to 18.4 solar radii, median radial Alfvén Mach number 0.79, with a solar radius of 6.95e5 km.

1. Fetch one day of FIELDS 1-minute magnetometer data, quasi-thermal-noise electron density, and SWEAP SPC and SPAN-i files from SPDF (about 28 MB).
2. Check SPC quality flags; take radial velocity from SPAN-i.
3. Form v_A from |B| and n_e, then M_A = v_r / v_A in one-minute bins.
4. Compare the median, the sub-Alfvénic run and the distances.

Pass, stated beforehand: median within 0.79 ± 0.08; longest run of the 10-minute running median below 1 starting and ending within 15 minutes of 09:33 and 14:42; distances within 0.1 solar radii.

Run on 2026-12-04: median 0.809 (pass); distances 19.79 to 18.43 (pass); run 09:01 to 14:47, so the start is 32 minutes early (**fail**). A 13 per cent density shift, larger than the file's quoted 11 per cent, moves the start only to 09:14; the cause was not established. The paper takes v_r from SPC; every SPC sample in the interval is flagged in the archived version, so SPAN-i was used. Out of sample, the paper's other two intervals came out at 0.520 against 0.49 and 0.916 against 0.88, within the 10 per cent set beforehand. Empty folder to result: 50 s. Scripts and log: `research/receipts/astronomy-solar.md`.

Show the Mach number through the day with the published interval shaded, the three criteria including the failed one, and the instrument substitution.

## Menu

### They would expect

1. "Pull the GOES curve for the 6 September 2017 flare and give me its class on both scales." Staff fetches the GOES-15 science-quality file. On this bench the 1-minute long-channel peak is 1.337e-3 W/m² at 12:02 UT; HEK lists X9.3. Check: 0.7 times the science value is 9.36e-4, as NOAA's note on the old scaling predicts.
2. "What does HEK have on that flare and its region?" On this bench: X9.3, AR 12673, start 11:53, at (515″, −232″). Check: which automated or operator record each field came from.
3. "Get me the AIA 171 image near the peak." Staff searches the VSO and fetches level 1 (4096 × 4096, 2.000 s exposure here). Check: level, exposure and flags stated; calibration steps listed before any photometry.
4. "Where was Parker, in Stonyhurst coordinates, when that interval began?" JPL Horizons through SunPy: 19.79 solar radii at 09:33.
5. "Give me the cycle 19 maximum from the monthly sunspot series." 13-month smoothed SILSO V2: 285.0 in March 1958, matching SILSO's table of cycle extrema.
6. "Show me Dst through the 7 to 8 September 2017 storm." OMNI hourly from CDAWeb. On this bench: minimum −148 nT at 01:00 on 8 September. Check: which Dst version OMNI carries for the date.

### They would not expect

1. "Run this Mach calculation on every Parker perihelion in the archive and list each sub-Alfvénic stretch over 30 minutes." Staff states the download first, loops, applies quality flags, and keeps the days with no usable data.
2. "Put every flare in my event list on the science-quality scale and show me which change class." A table with both values and the source file for each.
3. "Have a second agent rebuild the interval boundaries from the paper alone." A fresh agent gets the paper and the data, and its boundaries are set beside ours.
4. "Vary the velocity instrument, density product and smoothing window, and show how far the boundaries move." This is the next step on the failed criterion.
5. "For each X-class flare since 2010, put the HEK record, the GOES curve and the LASCO CME entry in one table." Gaps and ambiguous associations are marked, with the association rule stated.
6. "Read these switchback papers and table every detection threshold with the page it came from." Papers are opened; missing values are marked missing.

## How this field checks work

- Quality flags and instrument caveats are read before the data.
- A plasma quantity is compared between two instruments or methods where both exist.
- Event associations state their timing and position rules.
- Boundaries and thresholds are varied to show what depends on them.
- Remote and in situ connections come with the mapping model and its uncertainty.

## Traps

- In the SPC level 3 files used here, `general_flag` is 1 on every sample in the published interval.
- The quasi-thermal-noise density directory named `sqtn_rfs_v1v2` had no April 2021 files; the `v3v4` product did.
- GOES operational fluxes before GOES-16 carried scaling factors; science-quality data do not.
- OMNI CDF variables are r-variables: reading only `zVariables` returns nothing.
- Sunspot number version 2 dropped the old 0.6 factor.
- Some Python builds ship no CA bundle and fail HTTPS; set `SSL_CERT_FILE` from `certifi`.
- Using a different solar radius from the paper when comparing distances.

## Deeper

- AIA time-series photometry with aiapy calibration, which needs pointing and degradation tables and much more disk.
- Source-surface magnetic field mapping of the intervals, as the paper does with ADAPT-GONG magnetograms.
- Whole-mission or multi-year in situ analysis: far larger downloads; agree the size first.
- Their own instrument data or proprietary pipelines.

## Sources

- Kasper et al. 2021: https://doi.org/10.1103/PhysRevLett.127.255101 and https://par.nsf.gov/servlets/purl/10319180
- Parker Solar Probe data at SPDF: https://spdf.gsfc.nasa.gov/pub/data/psp/
- NOAA GOES-R XRS user guide: https://data.ngdc.noaa.gov/platforms/solar-space-observing-satellites/goes/goes16/l2/docs/GOES-R_XRS_L2_Data_Users_Guide.pdf
- NCEI GOES XRS science data: https://www.ncei.noaa.gov/data/goes-space-environment-monitor/access/science/
- HEK: https://www.lmsal.com/hek/
- VSO: https://sdac.virtualsolar.org/
- CDAWeb: https://cdaweb.gsfc.nasa.gov/
- JPL Horizons: https://ssd.jpl.nasa.gov/horizons/
- SILSO monthly series: https://www.sidc.be/SILSO/DATA/SN_m_tot_V2.0.txt
- SILSO cycle extrema: https://www.sidc.be/SILSO/cyclesminmax
- SILSO on version 2: https://www.sidc.be/SILSO/newdataset
- CDAW LASCO CME catalogue: https://cdaw.gsfc.nasa.gov/CME_list/
- SunPy: https://sunpy.org/
- aiapy: https://aiapy.readthedocs.io/
- cdflib: https://github.com/MAVENSDC/cdflib
- uv: https://docs.astral.sh/uv/
