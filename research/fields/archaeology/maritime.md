---
field: archaeology
slug: maritime
name: Maritime and underwater archaeology
revision: draft-1
first_light: run 2026-12-04, macOS arm64, partial (century ranking and share tolerance met; original dating-range target missed and database populations differ)
---

# Maritime and underwater archaeology

## Who this is for

Archaeologists working on shipwrecks, cargoes and amphorae, ancient harbours and routes, bathymetry and underwater site survey. Signals: "shipwreck database", "OxREP", "Parker catalogue", "amphora", "harbour", "bathymetry", "multibeam". Neighbours: material-culture for amphora typology and fabrics, archaeometry for residues and provenance, heritage for protected wrecks in national registers.

## Bench

One Python script per task with pinned dependencies in its header, run with `uv run --script` (Python 3.12). Caches stay inside the bench folder.

| Package | Version | For |
| --- | --- | --- |
| numpy | 2.5.5 | date apportioning and repeated draws |
| pandas | 3.1.2 | wreck, cargo and amphora tables |
| openpyxl | 3.1.5 | the database spreadsheets |
| matplotlib | 3.11.2 | century curves |
| requests | 2.34.2 | downloads and web services |
| pillow | 13.0.0 | reading a published figure |
| pypdf | 7.2.0 | taking the figure out of a chapter PDF |
| uv | 0.13.1 | script environments and managed Python |

Open sources, no account or key:

- OxREP Shipwrecks Database, version 2.1: https://oxrep.site.ox.ac.uk/shipwrecks-database (cite Strauss, Wilson and Flohr 2017); the frozen version 1.0: http://oxrep.classics.ox.ac.uk/docs/StraussShipwrecks.zip (cite Strauss 2013).
- EMODnet Bathymetry, with a depth sample service that returns the source of each value: https://emodnet.ec.europa.eu/en/bathymetry , https://rest.emodnet-bathymetry.eu/
- GEBCO global grid: https://www.gebco.net/data-products/gridded-bathymetry-data
- Pleiades gazetteer, daily dumps: https://pleiades.stoa.org/downloads
- ORBIS, the Stanford model of Roman travel (web interface): https://orbis.stanford.edu/

AGENTS.md notes: state the database version with every count. State how date ranges are spread. Do not print, map or send wreck coordinates; ask before any unpublished position, survey file or target list leaves the machine. Human remains from wreck sites are restricted material.

## First light

**What.** Rebuild the century curve of Mediterranean shipwrecks with each wreck spread equally over its date range.

**Published value.** Peak in AD 1-100, second 100-1 BC (n = 1,646). Wilson 2011, figure 2.3, https://www.ancientportsantiques.com/wp-content/uploads/Documents/AUTHORS/Wilson2011-MedShipping.pdf

**Steps.**

1. Copy the script from `research/receipts/archaeology-maritime.md` into `work/first-light/first_light.py`.
2. Run `uv run --managed-python --script work/first-light/first_light.py`.

**Pass criterion, stated before running.** AD 1-100 first and 100-1 BC second in both; no century share differs by more than 1.5 percentage points. The open data (1,717 dated wrecks) are a later state than the figure's, so shares are compared, not counts.

**Result.** Partial. The largest share difference is about 1.3 points, AD 101-200. AD 1-100 is computed as 19.96% against about 19.8% read off the figure. The two figure readings disagree on 6 of 29 bars by up to 0.7 wrecks, about one pixel; their decimal heights are not exact published numbers. These are different populations: 1,717 later records versus 1,646 in Wilson. This is a comparison of curves, not reproduction of Wilson's counts. The earlier target missed its 0.5-point tolerance: inclusive ranges gave 36.46% versus 20% and 64.82% versus 42.6%. The target was then replaced with the Wilson comparison; the receipt retains the failed attempt.

**Measured.** 63 seconds from an empty folder on one Mac, 4 seconds on rerun.

**Show.** The bars against the published points, then the grey mid-point line: it lifts AD 101-200 from 156 wrecks to 266.

## Menu

### They would expect

1. "Give me the wreck curve by century, with the uncertainty shown." Staff apportions dates and draws one year per wreck 5,000 times. In the dry run AD 1-100 ran from 326 to 359 wrecks (95% of draws). Check: totals conserve the number of wrecks. This interval covers date placement only, not discovery bias.
2. "Pull every wreck carrying this amphora type." Staff merges spellings in a table you approve, then queries. Check: version 2.1 has both "Dr 2-4" (23 rows) and "Dressel 2-4" (20), "Greco-Italic" (14) and "Graeco-Italic" (12).
3. "What changed between release 1.0 and 2.1?" Staff diffs the two (1,784 and 1,818 wrecks). Check: matched on identifiers, with unmatched rows listed.
4. "What is the depth here, and where does that number come from?" Staff samples EMODnet and keeps the source reference. Check: compare with a second grid; a regional grid is not a site survey.
5. "Which ancient ports and anchorages lie along this stretch?" Staff queries the Pleiades dump (295 places typed port, harbour or anchorage on the run date). Check: against your harbour literature; the gazetteer is incomplete.
6. "What has been published on this cargo since 2022?" Staff searches and reads what is open. Check: every item has a link you can open; closed works are listed as unread.

### They would not expect

1. "List every date range shared suspiciously by many wrecks, and rerun the curve without each." In version 1.0, 96 wrecks are dated exactly 150 BC to AD 400. Check: you decide which are catalogue conventions.
2. "Redraw the curve five thousand times and compare AD 1-100 with 100-1 BC." In the dry run AD 1-100 beat 100-1 BC in 5,000 of 5,000 draws. Check: the seed is recorded; this comparison alone does not test which century is the global peak in every draw.
3. "Drop one region at a time and show me which conclusions depend on it." Staff reruns per region and tabulates. Check: blank region fields are counted (in 2.1, "Sea area" is empty on 1,126 of 1,818 wrecks).
4. "Show me all 416 amphora type strings and every merge you propose." Staff produces the full table. Check: you veto line by line; originals stay.
5. "Open every reference for these wrecks and mark each date confirmed, revised or not found." Staff reads what it can reach and quotes the page. Check: spot-read against the publication.
6. "Rebuild my cargo counts from the raw tables without looking at my numbers." Staff derives them independently and then compares. Check: every disagreement traced to a row.

## How this field checks work

- Database version and access date travel with every figure.
- Dating method is stated and a second method shown beside it.
- Wreck counts are not read as trade volume without arguing recovery, visibility and cargo bias.
- Amphora identifications trace to a reference and a typology.
- Positions are published only as precisely as the excavator and the law allow.

## Traps

- Mid-points pile "Roman" wrecks into the second century AD. Wilson names the problem for Parker's catalogue: a range of 150 BC to AD 400 has its mid-point at AD 125.
- Version 1.0 has 1,784 records but only 1,717 with both dates; 66 have neither.
- "Within 50 years" depends on whether 50 counts: 260 wrecks have a range of exactly 50 years. A 2022 paper's shares match the strict reading (see the receipt).
- Rice 2016 notes that large, recognisable cargoes such as amphorae are probably over-represented: https://www.ancientportsantiques.com/wp-content/uploads/Documents/AUTHORS/Rice2016-ShipwreckCargoes.pdf
- OxREP says its coordinates are not accurate and that excavators withhold precise positions to prevent pillaging. Early depths from sponge divers are imprecise.
- Interpolated bathymetry looks like survey. Keep the source flag.

## Deeper

- The folio R package offers these wreck data in R; it requires an R environment and was not installed in the Python bench.
- Cargo composition by region and century with date uncertainty carried through.
- Route and sailing-time modelling against gazetteer ports.
- Processing your own multibeam or photogrammetry products, kept on your machine.
- A versioned compendium of your cargo database with its cleaning steps.

## Sources

- https://www.ancientportsantiques.com/wp-content/uploads/Documents/AUTHORS/Wilson2011-MedShipping.pdf
- https://www.ancientportsantiques.com/wp-content/uploads/Documents/AUTHORS/Rice2016-ShipwreckCargoes.pdf
- https://doi.org/10.15184/aqy.2022.76
- https://oxrep.site.ox.ac.uk/shipwrecks-database
- https://oxrep.classics.ox.ac.uk/databases/shipwrecks_database/
- http://oxrep.classics.ox.ac.uk/docs/StraussShipwrecks.zip
- https://oxrep.site.ox.ac.uk/sites/g/files/vzsiac3281/files/oxrep_shipwrecks_database_2.1_march_2017.xlsx
- https://emodnet.ec.europa.eu/en/bathymetry
- https://rest.emodnet-bathymetry.eu/
- https://www.gebco.net/data-products/gridded-bathymetry-data
- https://pleiades.stoa.org/downloads
- https://atlantides.org/downloads/pleiades/dumps/pleiades-places-latest.csv.gz
- https://orbis.stanford.edu/
- https://packages.tesselle.org/folio/reference/shipwrecks.html
- https://numpy.org/
- https://pandas.pydata.org/
- https://openpyxl.readthedocs.io/
- https://matplotlib.org/
- https://requests.readthedocs.io/
- https://pypi.org/project/pillow/
- https://pypdf.readthedocs.io/
- https://docs.astral.sh/uv/guides/scripts/
