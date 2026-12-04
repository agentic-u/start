---
field: archaeology
slug: field
name: Excavation and field recording
revision: draft-1
first_light: run 2026-12-04, macOS arm64, pass
---

# Excavation and field recording

## Who this is for

Excavators, field directors, recording supervisors, finds and archive officers, and post-excavation managers who live in context sheets, locus cards, registers and site databases, and who have to turn them into an archive and a report. Signals: context, locus, cut, fill, Harris matrix, phasing, small finds register, single context recording, iDAI.field, assessment, archive deposition. Work on terrain and imagery belongs to `landscape`, radiocarbon models to `chronology`, faunal and plant assemblages to `environmental`, museum and legacy collections to `collections`, development-led reporting and national records to `heritage`.

## Bench

Python 3.12.15 run with uv 0.13.1. Each script carries its own pinned dependencies in its header. The receipt's dated Bench probe imports and calls every package below.

| Package | For |
| --- | --- |
| `networkx==3.7` | Stratigraphic relations as a directed graph: cycles, merges, transitive reduction |
| `matplotlib==3.11.2` | Register charts and matrix drawings |

Publicly accessible source reached in the first result, no account needed: the iDAI.field publication API at https://field.idai.world/api/documents/. An open-data licence for this dataset has not been verified. Search with `?q=project:<id>&size=9500`; fetch one record at `/api/documents/<id>`. Search results carry only some relations. Fetch the single record for `isAbove`, `isBelow`, `cuts`, `isCutBy`, `isSameAs`, `isContemporaryWith` and `liesWithin`.

AGENTS.md notes:

- Record the project's own vocabulary (context, locus, Befund, feature) and never translate it silently.
- A relation is stored on a record. Check both sides.
- "Same as" merges units in a matrix. "Contemporary with" does not order them. Say which you did.
- A record count, a piece count and a minimum number of objects are three numbers. Name the one you give.
- Never edit the source record. Corrections go in a proposal table: record, field, current value, proposed value, reason, who decides.
- Phasing, equivalence of units and the meaning of a deposit are the excavator's calls.
- Withhold coordinates and unpublished plans by default.

## First light

**Reconcile a published seal-impression corpus with its publicly accessible field database, then test the stratigraphy behind it.**

Published value: "a corpus of 372 seal impressions" from a Middle Kingdom settlement on Elephantine (Consola, JARCE 61(1): 13-32, https://doi.org/10.5913/jarce.61.2025.a001, English abstract). The dataset is the iDAI.field project `elephantine-v1`.

Pass criterion, stated before running: exactly 372 seal-impression records, each with exactly one "lies within" link that resolves to a recorded context. The count had already been seen during exploration, so this is a reconciliation, not a blind reproduction. The Arabic abstract on the same publisher page gives 273. No dataset licence was found in the project record; public access does not establish open reuse rights.

Steps:

1. Download the project index, then every context and seal record singly, and save them with the date.
2. Reconcile the register: count, duplicate identifiers, context links, find numbers against context numbers.
3. Build the stratigraphic graph. Check that each relation is mirrored, find pairs recorded both ways, merge "same as", find cycles.
4. Collapse each cycle to one box, remove implied relations, draw the matrix around the context with most sealings.
5. Put the queries in a file for the excavators.

Script, full output and probes: `research/receipts/archaeology-field.md`. Measured: about 6 minutes from an empty folder, most of it fetching 2,014 records.

What to show: 372 against 372, then the sum of the `amount` field (554), then the cycles, each with its context numbers. Say that these are queries, not errors, until someone who knows the recording says otherwise.

## Menu

### They would expect

1. "Check my context relations and tell me where the matrix breaks." Builds the graph, tests mirroring and direction. Check: every break is listed with both record numbers.
2. "Draw the matrix two steps around this context." Reduced graph, later at the top, finds counted on each box. Check: three relations traced back to the records.
3. "Give me the finds register by context." A table of records and amounts per context. Check: column totals equal the raw counts.
4. "Does the register agree with the number in my draft?" Counts and a list of the records that explain any gap. Check: pass rule written first.
5. "Turn the context records into a table I can send the specialists." Export with the field names kept. Check: row count and filled-field counts against the source.
6. "Draft the stratigraphy section of the archive report from the records only." Prose with a record number behind each statement and gaps marked. Check: you read each cited record.

### They would not expect

1. "Fetch every sealing record and list where the typed class is missing from the linked types." Reads every record, splits multi-value cells. Check: open five on the live database.
2. "Find units recorded both as the same and as one above the other." A short list of contradictions. Check: the excavator rules on each.
3. "Do any relations run against the stratum letters?" Compares each pair. Check: the lettering convention is confirmed with the team before anything is called wrong.
4. "How many recorded relations are already implied by others?" Transitive reduction. Check: reachability is identical before and after.
5. "Which of my cycles come from the 'same as' merges?" Runs the test with and without them. Check: both lists side by side.
6. "Show me every spelling of the area name across all contexts." Frequency table of free-text variants. Check: nothing is normalised without your yes.

## How this field checks work

- Every statement about the sequence cites the two records and the relation.
- A matrix is tested for cycles before it is phased.
- Register totals are reconciled in both directions: report against database, database against report.
- Observation and interpretation stay in separate fields and separate sentences.
- Anything the staff inferred is marked as inferred, and the person who dug has the last word.
- The data snapshot is saved with its date and a hash, because live databases change.

## Traps

- Counting search results as if they held complete records. Relations are partial there.
- Reading 372 records as 372 objects when the `amount` field sums to 554.
- Treating a typed cell like `T/W 1E3;T/W 3A3` as one class.
- Calling a cycle an excavation error. It may be a recording convention or a bad merge.
- Using stratum letters as if they were measured order.
- Some repositories put a bot check in front of automated downloads. Do not work around it. Ask the person to download by hand.
- A local Python with no certificate store fails every request. Use `uv run --managed-python`.
- A dataset being public says nothing about its licence. Find the statement or ask.

## Deeper

- Their own records: an export from the site database, run on their machine. Needs their permission and the permit's terms.
- A recording check that runs after each day's entry, writing a query list for the morning.
- Phasing support: the staff proposes groupings with the relations behind each, the excavator decides.
- Linking finds and samples to specialist reports, which needs those tables.
- Archive deposition: the receiving repository's required formats and metadata, read from its current guidance.

## Sources

- https://doi.org/10.5913/jarce.61.2025.a001
- https://lockwoodonlinejournals.com/index.php/jarce/article/view/3002
- https://field.idai.world/
- https://field.idai.world/api/documents/elephantine-v1
- https://github.com/dainst/idai-field
- https://networkx.org/
- https://matplotlib.org/
- https://docs.astral.sh/uv/
