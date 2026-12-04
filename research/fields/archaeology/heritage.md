---
field: archaeology
slug: heritage
name: Heritage management and commercial archaeology
revision: draft-1
first_light: run 2026-12-04, macOS arm64, pass
---

# Heritage management and commercial archaeology

## Who this is for

People in development-led and consultancy archaeology, historic environment services and heritage bodies. Signals: "desk-based assessment", "grey literature", "historic environment record", "listed building", "scheduled monument", "National Register", "compliance", "red line boundary". Neighbours: field for site archives and reporting from excavation, landscape for LiDAR and predictive work, collections for museum deposition.

The first light and live layers here are English. For another jurisdiction, the staff finds that register, reads its terms and picks a published total to recover first.

## Bench

One Python script per task with pinned dependencies in its header, run with `uv run --script` (Python 3.12). Caches stay inside the bench folder.

| Package | Version | For |
| --- | --- | --- |
| requests | 2.34.2 | register and boundary services |
| pandas | 3.1.2 | asset tables and counts |
| numpy | 2.5.5 | point handling |
| shapely | 2.2.0 | point in polygon, nearest region |
| pyproj | 3.8.0 | British National Grid to WGS84 |
| openpyxl | 3.1.5 | national register spreadsheets |
| matplotlib | 3.11.2 | figures |
| uv | 0.13.1 | script environments and managed Python |

Open sources, no account or key:

- National Heritage List for England and related layers (Open Government Licence): https://opendata-historicengland.hub.arcgis.com/
- ONS Open Geography Portal, boundaries: https://geoportal.statistics.gov.uk/
- US National Register of Historic Places downloads: https://www.nps.gov/subjects/nationalregister/data-downloads.htm
- Ireland, Wreck Inventory: https://data.gov.ie/dataset/national-monuments-service-wreck-inventory-of-ireland
- Archaeology Data Service and its Library: https://archaeologydataservice.ac.uk/ , https://archaeologydataservice.ac.uk/library/
- OASIS, the grey literature reporting system: https://oasis.ac.uk/
- Historic Environment Scotland portal: https://portal.historicenvironment.scot/

AGENTS.md notes: record layer name, retrieval time and licence beside every figure. The national list is designated assets only; the local historic environment record is a separate source with its own terms. Client names, red lines, unpublished results, restricted addresses and anything about human remains do not go to any outside service without a yes.

## First light

**What.** Compare a filtered live register with Historic England's 2025 designation statistics.

**Published value.** 379,580 listed buildings, 20,001 scheduled monuments, 401,419 entries. Historic England Heritage Counts, https://historicengland.org.uk/research/heritage-counts/indicator-data/assets/

**Steps.**

1. Copy the script from `research/receipts/archaeology-heritage.md` into `work/first-light/first_light.py`.
2. Run `uv run --managed-python --script work/first-light/first_light.py`. It pages through six register layers, keeps entries designated by 30 September 2025 and assigns regions.

**Pass criterion, stated before running.** Three large categories within 0.5%; three small ones within 1; nine regional percentages within 1 point.

**Result.** Pass for the stated approximate comparison: 379,498 listed buildings, 19,973 scheduled monuments, 401,313 entries; largest regional difference 0.61 points. All numerical tolerances are met under the recorded assumptions. The live register and the historical publication count different populations. Including 2,949 undated scheduled monuments gives 19,973 against 20,001; excluding them gives 17,024. Rework inspected the earlier scripts, logs and file times: all three choices occur in the earliest retained script, but its modification time follows the earliest saved result. The order of choosing undated-entry inclusion, the cutoff day and nearest-region assignment is not recorded. Do not present numerical proximity as recovery of the historical counts.

**Measured.** 272 seconds from an empty folder on one Mac, 56 seconds on rerun.

**Show.** The regional bars, then the arithmetic sensitivity: adding 105 later-removed listings and 24 schedulings gives 379,603 and 19,997. A historical reconciliation by identifier is still needed to attribute the gap.

## Menu

### They would expect

1. "List every designated asset within 500 m of this site, with list entry numbers and grades." Staff queries by British National Grid point or boundary. In the dry run at a public point in York: 655 listed buildings, 10 scheduled monuments, 1 park or garden. Check: map the results and spot-open entries on the list.
2. "Draft the designated assets baseline for the desk-based assessment." Staff tables each asset with source layer and retrieval date. Check: you set significance and setting judgements; the staff does not.
3. "Is anything near us on Heritage at Risk?" Staff queries the 2026 register points layer (4,991 features on the run date). Check: against the published register entry.
4. "Has anything near the site been de-listed or de-scheduled?" Staff queries the de-designated sites layer. Check: open the stated reason.
5. "Find the grey literature for this parish." Staff searches the ADS Library and OASIS records it can reach. Check: each report linked; county record office and HER holdings listed as still to ask.
6. "Make me the constraints figure." Staff draws assets against your boundary on your machine, with attribution. Check: coordinate system stated; licence line present.

### They would not expect

1. "Run the same constraints search for all 140 allocation sites tonight." Staff loops the query and returns one row per site. Check: re-run three by hand; page limits (2,000 rows) are paged through, not truncated.
2. "Compare a published heritage statistic with the raw register and investigate the gap." Staff tests the arithmetic effect of removals, undated entries and cutoffs. Check: explaining the gap needs a historical reconciliation by identifier; the untraced remainder stays marked.
3. "Audit the register layer for undated entries, repeated rows and points outside any region." Staff tabulates them. World Heritage Sites come as 28 rows for 19 entries. Check: reproduce each count.
4. "Read every grey literature report you can open for this valley and tabulate the trenches and what was in them, with page numbers." Staff reads and extracts. Check: verify a random sample against the pages; negative evaluations are kept.
5. "Have a second pass write the baseline from the red line alone, then show me where the two differ." Staff repeats independently. Check: you rule on each difference.
6. "Pull the US National Register listings for these counties and keep restricted addresses out." The spreadsheet has 100,866 rows, 5,704 marked restricted address. Check: confirm no restricted row's location reaches any output.

## How this field checks work

- Every asset carries its reference number, source layer and retrieval date.
- Designated lists and the historic environment record are both consulted and kept distinct.
- Search radius, boundary and coordinate system are stated.
- Statements of significance are signed by a person.
- Absence of a record is reported as absence of a record.

## Traps

- The National Heritage List holds designated assets only. Non-designated archaeology lives in the historic environment record.
- The live list has no history; do not present a filtered snapshot as a past state.
- 2,949 of 20,006 scheduled monuments in the layer have no scheduling date.
- Services return at most 2,000 rows per request; an unpaged query silently truncates.
- Rows are not entries: some layers repeat a list entry across parts.
- British National Grid and WGS84 mixed in one figure.
- historicengland.org.uk answered a script with 403; do not work around it, open it in a browser or use an archived copy and say so.
- An empty search is not a clean site.

## Deeper

- Batch screening of allocation sites or route options with an audit trail per site.
- Structured extraction across a county's grey literature, with page references.
- Change monitoring that reports new designations and removals near live projects.
- Checks of a draft report's reference numbers and grades against the register.

## Sources

- https://historicengland.org.uk/research/heritage-counts/indicator-data/assets/
- https://web.archive.org/web/20261203042321/https://historicengland.org.uk/research/heritage-counts/indicator-data/assets/
- https://services-eu1.arcgis.com/ZOdPfBS3aqqDYPUQ/arcgis/rest/services/National_Heritage_List_for_England_NHLE_v02_VIEW/FeatureServer
- https://opendata-historicengland.hub.arcgis.com/
- https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Regions_December_2024_Boundaries_EN_BGC/FeatureServer/0
- https://geoportal.statistics.gov.uk/
- https://www.nps.gov/subjects/nationalregister/data-downloads.htm
- https://data.gov.ie/dataset/national-monuments-service-wreck-inventory-of-ireland
- https://archaeologydataservice.ac.uk/
- https://archaeologydataservice.ac.uk/library/
- https://oasis.ac.uk/
- https://portal.historicenvironment.scot/
- https://requests.readthedocs.io/
- https://pandas.pydata.org/
- https://numpy.org/
- https://shapely.readthedocs.io/
- https://pyproj4.github.io/pyproj/stable/
- https://openpyxl.readthedocs.io/
- https://matplotlib.org/
- https://docs.astral.sh/uv/guides/scripts/
