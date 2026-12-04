---
field: astronomy
slug: high-energy
name: X-ray and gamma-ray astronomy
revision: draft-1
first_light: run 2026-12-04, macOS arm64, partial (period and peak power pass; burst count fails)
---

# X-ray and gamma-ray astronomy

## Who this is for

People who work from photon event lists, spectra and high-energy catalogues: X-ray timing and spectroscopy, magnetars, accreting compact objects, gamma-ray bursts, gamma-ray sources. Signals: ObsID, good time intervals, barycentric correction, response files, Z² test, pulsed fraction, T90, NICER, Chandra, XMM, Swift, Fermi, HEASARC. Pulsar timing in radio is `radio`; transients across bands, `time-domain`; accretion simulations, `theory`.

## Bench

Python 3.12 in `env/py`. Before installing or importing anything, follow the receipt's cache setup: create the bench-local directories first and set uv, Astropy, XDG, Matplotlib and temporary paths inside the bench. Keep ephemerides and clock downloads there too. The receipt's first-light environment is separate from this larger menu bench.

Install from the bench root:

```
uv venv env/py --python 3.12
uv pip install --python env/py/bin/python numpy==2.5.5 scipy==1.18.1 matplotlib==3.11.2 astropy==8.0.3 pint-pulsar==1.1.8 stingray==2.3.2 astroquery==0.4.12 pyvo==1.10.0 certifi==2026.11.20
```

| Package | For |
| --- | --- |
| `pint-pulsar` | Barycentring event times with a spacecraft orbit file, timing models |
| `stingray` | Timing analysis; used here as a second Z² code |
| `astroquery` | HEASARC tables |
| `pyvo` | Virtual Observatory TAP queries, used here on the XMM-Newton archive |
| `astropy`, `numpy`, `scipy`, `matplotlib` | FITS events, statistics, figures |
| `certifi` | A CA bundle for Python builds that ship none |

Open archives used, none needing an account: HEASARC (NICER observation files over HTTPS; `nicermastr`, `fermigbrst`, `fermilpsc`, `swiftgrb`, `chanmaster`, `csc` tables), the XMM-Newton Science Archive over TAP, and the McGill magnetar catalogue.

HEASoft, CIAO and XMM SAS are not in this bench. Public cleaned event files are enough for timing.

AGENTS.md notes for this subfield:

- Name mission, instrument, ObsID and processing level (cleaned or unfiltered events).
- NICER event times are mission elapsed time in TT. State the orbit file, position, ephemeris and epoch used to barycentre.
- NICER PI channels are nominally 10 eV wide. State the band in keV.
- State good time intervals used or dropped, and the burst-removal rule.
- State the harmonic number of Z², the frequency range searched and whether pulsed fractions are background-subtracted.
- A catalogue period belongs to its epoch.

## First light

Recover the spin period of the magnetar SGR 1935+2154 from the NICER observation taken on 28 April 2020 (ObsID 3020560101).

Published (Younes et al. 2020, ApJL 904, L21, section 4.1): largest Z²₁ = 24.5 at P = 3.24732(2) s, MJD 58967.423047, 1.5 to 5 keV, bursts removed, first good time interval excluded, search from 3.236 to 3.249 s. Two bursts in each of intervals 2, 3 and 4, none in the last.

1. Fetch the cleaned event file (7 MB) and orbit file from HEASARC.
2. Group good time intervals, run an iterative Poisson burst search, remove flagged bins.
3. Barycentre the 1.5 to 5 keV events with PINT and DE421.
4. Compute Z²₁ over the paper's period range; fold; compare.

Pass, stated beforehand: period within 3.24732 ± 0.00006 s; peak Z²₁ at least 18; bursts found in intervals 2 to 4 and none in 5.

Run on 2026-12-04: P = 3.247317 ± 0.000018 s (pass), Z²₁ = 23.2 (pass). Burst groups 4, 3, 2, 2 against 2, 2, 2, 0 (**fail**). A diagnostic chosen afterwards (chance below 1e-10) leaves 2, 2, 2, 0; the extra groups are marginal. The period moves by less than 0.00001 s whichever way bursts are treated. Empty folder to result: 148 s on a loaded Apple silicon laptop. Script and log: `research/receipts/astronomy-high-energy.md`.

Show the person the periodogram with the published period on it, the folded profile, and the three criteria including the failed one. Say that a second peak near 3.2454 s is almost as high, so the answer leans on the paper's narrow search range.

## Menu

### They would expect

1. "Find the bursts in this observation and give me times, durations and counts." Staff runs the Poisson search at several time resolutions. Check: the chance count for each group is listed, so marginal ones are visible.
2. "Check that period with a different code." Staff runs Stingray's Z² search on the same barycentred events. On this bench: 3.247319 s, Z²₁ = 23.0 binned.
3. "What NICER observations of SGR 1935+2154 are public?" Staff queries `nicermastr` by position. On this bench: 473 rows on 2026-12-04, including 3020560101. Check: query kept with its date.
4. "What fraction of Fermi GBM bursts have T90 under two seconds?" Staff queries `fermigbrst`. On this bench: 0.169 of 4432 with a T90. Check: T90 errors and the date of the table.
5. "Which Chandra and XMM-Newton observations cover this position?" Staff queries `chanmaster` and the XMM archive, and lists ObsIDs and exposure.
6. "What does the McGill catalogue give for this period, and why is mine different?" Catalogue: 3.2450650 s; April 2020 NICER: 3.247317 s. Check: the staff opens the catalogue's reference and compares epochs before explaining.

### They would not expect

1. "Run this timing search on every public NICER observation of the source and give me the period history." Staff states download volume first, loops over ObsIDs, keeps non-detections, and plots period against date with the search range used for each.
2. "Show me how the period and Z² move with every choice I made." A grid over band, burst threshold and dropped intervals, with every cell kept.
3. "Have a second agent write its own barycentring and folding from the paper, without seeing our numbers." Differences are reported to the microsecond level and traced.
4. "Inject a pulsation into the real event times and tell me what we would have recovered." Staff modulates the observed events at known pulsed fractions and gives the recovery rate against the real window function.
5. "Read the burst-search sections of these magnetar papers and table every threshold with its page." Papers are opened; values not found are marked missing.
6. "Cross-match the Fermi LAT point sources in this region against Chandra and XMM entries and list what has no counterpart." Staff queries the HEASARC tables, states the positional criterion, and gives the chance-match estimate.

## How this field checks work

- A period is quoted with its search range and the number of trials implied.
- Timing results are repeated with a second code, a second energy band, and binned against unbinned statistics.
- Gaps and window functions are examined before a peak is believed.
- Burst and flare filtering rules are written down and the result is shown with and without them.
- Pulsed fractions say whether background was removed.

## Traps

- The burst count depends on how flagged bins are grouped. The paper's exact grouping could not be recovered from its text.
- Orbit gaps leave strong neighbouring peaks. A wide blind search over short data can pick the wrong one.
- A wrong source position degrades barycentring without raising an error.
- `astropy` ignores `ASTROPY_CACHE_DIR` if the folder does not exist and writes to the home cache. Create it first.
- PINT downloads DE421 and clock files on first use.
- Some Python builds ship no CA bundle and fail HTTPS; set `SSL_CERT_FILE` from `certifi`.
- Calling a 7 per cent modulation a detection without saying what the search range and trials were.

## Deeper

- HEASoft for spectral extraction and responses; CIAO for Chandra; SAS for XMM-Newton. Large installs; ask first.
- Spectral fitting of the burst or persistent emission, which needs those responses.
- All public NICER data on a source: disk space and an agreed download.
- Proprietary observations: their own archive access stays theirs.

## Sources

- Younes et al. 2020: https://arxiv.org/abs/2009.07886 (https://doi.org/10.3847/2041-8213/abc94c)
- NICER observation directory: https://heasarc.gsfc.nasa.gov/FTP/nicer/data/obs/2020_04/3020560101/
- NICER analysis tips: https://heasarc.gsfc.nasa.gov/docs/nicer/data_analysis/nicer_analysis_tips.html
- HEASARC: https://heasarc.gsfc.nasa.gov/
- McGill magnetar catalogue: http://www.physics.mcgill.ca/~pulsar/magnetar/main.html
- XMM-Newton Science Archive: https://nxsa.esac.esa.int/nxsa-web/
- PINT: https://github.com/nanograv/PINT
- Stingray: https://docs.stingray.science/
- astroquery HEASARC: https://astroquery.readthedocs.io/en/latest/heasarc/heasarc.html
- pyvo: https://pyvo.readthedocs.io/
- HEASoft: https://heasarc.gsfc.nasa.gov/docs/software/lheasoft/
- CIAO: https://cxc.cfa.harvard.edu/ciao/
- XMM SAS: https://www.cosmos.esa.int/web/xmm-newton/sas
- uv: https://docs.astral.sh/uv/
