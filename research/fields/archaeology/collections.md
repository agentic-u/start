---
field: archaeology
slug: collections
name: Museums, archives and legacy data
revision: draft-1
first_light: run 2026-12-04, macOS arm64, partial (inventory counts match after missing-value interpretation; period counting rule inferred after failure)
---

# Museums, archives and legacy data

## Who this is for

People who work with museum collection records, old excavation archives, dispersed finds, gazetteers and provenance. Signals: "collections database", "legacy data", "archive digitisation", "partage" or "finds division", "gazetteer", "linked open data", "provenance research". Neighbours: material-culture for the typology of the objects themselves, texts for inscriptions and papyri, heritage for national registers.

## Bench

One Python script per task with pinned dependencies in its header, run with `uv run --script` (Python 3.12). Caches stay inside the bench folder.

| Package | Version | For |
| --- | --- | --- |
| pandas | 3.1.2 | tables, counting rules, reconciliation |
| requests | 2.34.2 | museum and repository APIs |
| numpy | 2.5.5 | counts and positions for figures |
| matplotlib | 3.11.2 | comparison figures |
| zstandard | 0.25.0 | the PeriodO dataset, which is served zstd-compressed |
| uv | 0.13.1 | script environments and managed Python |

Open sources, no account or key:

- Zenodo records API, for deposits with checksums: https://zenodo.org/
- PeriodO period definitions: https://perio.do/en/ , dataset https://data.perio.do/d.json
- Pleiades gazetteer and daily dumps: https://pleiades.stoa.org/downloads
- The Met Collection API, version 1.1 search (version 1 search returns 410): https://metmuseum.github.io/
- Cleveland Museum of Art Open Access API, with provenance lists: https://openaccess-api.clevelandart.org/
- Art Institute of Chicago API: https://api.artic.edu/docs/
- Wikidata Query Service: https://www.wikidata.org/wiki/Wikidata:SPARQL_query_service

AGENTS.md notes: keep the original string beside every normalised value. Write the counting rule next to every count. Never merge records without a list you can veto. Treat anything about human remains, sacred objects or community-held material as restricted, and ask before it leaves the machine.

## First light

**What.** Audit a reunited museum dataset against its own data paper: Garstang's Beni Hasan Lower Cemetery finds across 10 collections.

**Published value.** 2,120 records, of which 1,313 carry a period and 822 a tomb number; Middle Kingdom 1,037. Solchaga 2026, Journal of Open Archaeology Data 14: 25, https://doi.org/10.5334/joad.224 ; data https://doi.org/10.5281/zenodo.21300715

**Steps.**

1. Copy the script from `research/receipts/archaeology-collections.md` into `work/first-light/first_light.py`.
2. Run `uv run --managed-python --script work/first-light/first_light.py`. It reads the Zenodo record, downloads one CSV, checks its checksum and recounts.

**Pass criterion, stated before running.** Every count in the paper agrees exactly; each "fewer than 5" period has fewer than 5.

**What happened.** Partial. The first run failed. The tomb column marks absence with "Unknown", not the "x" the paper describes: the first rule gave 2,120 filled cells against 822. Counting every listed period gave Middle Kingdom 1,235 against 1,037. The period totals match only after counting each record once under its earliest period, a rule inferred after failure and stated in neither paper nor README. This changed an analysis choice, not an invalid download. The inferred rule is one way to match the printed counts; it does not establish the author's rule. Object type is also empty on 8 rows against the printed 7.

**Measured.** 171 seconds from an empty folder on one Mac, 2 seconds on rerun.

**Show.** The dot plot of deposit against paper, with the grey crosses showing what the other counting rule gives.

## Menu

### They would expect

1. "Check my dataset against my data paper before I submit it." Staff recomputes every stated number from the file. Check: each number listed with the rule that produced it.
2. "Which registration numbers appear twice, and which are two parts of one object?" Staff groups by museum and number and lays pairs side by side. Check: you decide; nothing is merged silently. Beni Hasan has 9 such numbers on 19 rows.
3. "Clean up the object and material names without losing the originals." Staff proposes merges in a table. Check: you veto rows; originals are kept.
4. "Match our period terms to published definitions." Staff pulls PeriodO and lists each definition with years and source. Check: you choose the authority; the choice is recorded.
5. "Link these place names to a gazetteer." Staff matches against the Pleiades dump and returns candidates. Check: ambiguous and unmatched names stay marked.
6. "Find the other museums' records for this site." Staff queries open collection APIs. Check: every hit screened, because text search returns objects that only mention the name. The Met's search returns 14 for Beni Hasan today; none of the ten collections in the dataset is the Met.

### They would not expect

1. "Recompute every number in this data paper and tell me which unstated rules you needed to get there." Staff tries rules one at a time and keeps each failed attempt. Check: a second person reads the deposit's README against the rules.
2. "Show me the definitions labelled Middle Kingdom in PeriodO, side by side." PeriodO holds 7 under exactly that label, with starts from 2060 to 1996 BC and ends from 1814 to 1640 BC. Check: open the cited sources for the ones you lean on; the service is not an exhaustive bibliography.
3. "Go through a thousand collection records and list those with no recorded ownership history." In a dry run of 1,000 records from Cleveland's Egyptian and ancient Near Eastern department, 295 had an empty provenance list in the open API. Check: an empty field is a gap in the record served, not a finding about the object; confirm with the museum.
4. "Read the whole scanned register, page by page, and flag every line you are unsure of." This needs a local image-reading or OCR tool beyond the Python bench recorded here. Staff proposes a transcription for you to proofread against every flagged line; send scans nowhere new without asking.
5. "Every time the deposit gets a new version, redo the audit and show me only what changed." Staff compares checksums and diffs rows. Check: the run on the old version still reproduces.
6. "Search the literature for objects from these tombs that are missing from the dataset, with page references." Staff reads what it can open and proposes additions. Check: every proposal carries a page you can open; unopened works are listed.

## How this field checks work

- Every record traces to a holding institution and a registration number.
- Original values are preserved; normalisation is a separate, reversible column.
- Absence is recorded in a stated way and counted.
- Counting rules are written down.
- Uncertain attributions keep their question marks.

## Traps

- Three markers of absence in one deposit: "x", "X" and "Unknown". Count them per column.
- Multi-period strings change totals: Middle Kingdom is 1,037 counted once under the earliest listed period and 1,235 counted under every listing.
- Object type is empty on 8 rows in the file against 7 in the paper.
- Eleven filled tomb cells hold a name or a note, not a number.
- Full-text museum searches are not findspot queries.
- An empty provenance field in an API is not proof of missing provenance, and a filled one is not proof of lawful removal.
- A period label without an authority hides a date range.
- This is cemetery material, with animal mummies and wrapping in the list. Image rights sit with each museum.

## Deeper

- OpenRefine requires its own local installation for interactive reconciliation; it was not installed in this Python bench.
- Reconciliation across several museums with a reviewable match table.
- Publishing a corrected version with a change log, as a proposal to the depositor.
- Linked data export using stable gazetteer and period identifiers.
- Reconstructing dispersed burial groups by tomb number, with confidence marked per object.

## Sources

- https://doi.org/10.5334/joad.224
- https://doi.org/10.5281/zenodo.21300715
- https://zenodo.org/api/records/21300715
- https://zenodo.org/
- https://perio.do/en/
- https://data.perio.do/d.json
- https://pleiades.stoa.org/downloads
- https://atlantides.org/downloads/pleiades/dumps/pleiades-places-latest.csv.gz
- https://metmuseum.github.io/
- https://openaccess-api.clevelandart.org/
- https://api.artic.edu/docs/
- https://www.wikidata.org/wiki/Wikidata:SPARQL_query_service
- https://openrefine.org/
- https://pandas.pydata.org/
- https://requests.readthedocs.io/
- https://numpy.org/
- https://matplotlib.org/
- https://pypi.org/project/zstandard/
- https://docs.astral.sh/uv/guides/scripts/
