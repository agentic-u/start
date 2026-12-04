---
field: archaeology
slug: environmental
name: Zooarchaeology and archaeobotany
revision: draft-1
first_light: run 2026-12-04, macOS arm64, partial (summary rows A pass at 131 of 143 and other rows B listed; raw count cells C missed at 6 of 10 with all 10 required)
---

# Zooarchaeology and archaeobotany

## Who this is for

Zooarchaeologists, archaeobotanists and others who identify, count and measure animal and plant remains and compare assemblages. Signals: NISP, MNI, MNE, tooth wear, mortality profile, log size index, biometry, taphonomy, flotation, charred seeds, chaff, ubiquity, crop processing, rarefaction. Human remains, isotopes and ancient DNA belong to `bioarchaeology`; residues and materials analysis to `archaeometry`; dating to `chronology`.

## Bench

Python 3.12.15 run with uv 0.13.1. Each script carries its own pinned dependencies in its header. The receipt's dated Bench probe imports and calls every package below.

| Package | For |
| --- | --- |
| `openpyxl==3.1.5`, `xlrd==2.0.2` | Reading new and old Excel supplements cell by cell, including text in number columns |
| `pandas==3.1.2` | Count tables and reshaping |
| `numpy==2.5.5`, `scipy==1.18.1` | Bootstrap intervals and rank tests |
| `matplotlib==3.11.2` | Figures |

Open sources, none needing an account:

- Journal supplements. PLOS ONE files are served directly.
- Zenodo records, with their API.
- Neotoma Paleoecology Database API: https://api.neotomadb.org/v2.0/.

AGENTS.md notes:

- Say which quantification unit a number is (NISP, MNI, weight, seed count, fragment) and never mix them.
- Keep the analyst's identification and certainty as written. Do not merge `cf.`, aggregate or combined categories without saying so.
- Read every text cell and footnote marker before summing a column.
- Record recovery method, mesh size and sample volume with any comparison.
- Keep the supplement's original files unchanged; write derived tables beside them.

## First light

**Audit the livestock size and count tables of a Neolithic Anatolia synthesis against its own supplements.**

Published values: mean log size index and N by assemblage in Tables S3 to S6, and identified-specimen counts in Table S2, of Arbuckle et al. 2014, PLOS ONE 9(6): e99845, https://doi.org/10.1371/journal.pone.0099845.

Pass criteria, stated before running: A, at least 90% of comparable summary rows rebuild (N exact, mean within 0.0005). B, every other row is listed. C, ten Bademağacı count cells rebuild exactly from the raw count table.

Result: A passes, 131 of 143 (91.6%), with 12 disagreeing and 11 without usable values listed (B met). C fails, 6 of 10. A reading of the footnoted text cells, found afterwards, gives all ten. It is a proposed explanation to put to the authors, not a pass.

Steps:

1. Download the supplements and the correction; read the correction.
2. Parse the four summary tables and the individual values; match site names with an explicit alias list.
3. Compare N, mean and standard deviation; list every miss.
4. Sum the raw count table by phase; compare cell by cell.
5. Read the text cells and notes before proposing why anything differs.

Script, full output and probes: `research/receipts/archaeology-environmental.md`. Measured: under a minute from an empty folder.

What to show: the agreement plot, then the rows that disagree, framed as queries.

## Menu

### They would expect

1. "Rebuild my NISP table by phase from this count sheet." Totals with every text cell listed. Check: marginal totals against the report.
2. "Summarise log size index by site and period and plot it." N, mean, spread. Check: a few values recomputed from measurements and your standard animal.
3. "Do these two assemblages differ in pig size?" Bootstrap intervals and a rank test (two large Ilıpınar phases gave p 0.41). Check: sample sizes shown; non-independence is yours to judge.
4. "Tabulate tooth wear for caprines." Counts by recorded code, unconverted (the test supplement holds 330 caprine records). Check: your wear scheme applied by you.
5. "Compute ubiquity for the crops in this botanical table." Share of rows with presence. Check: what one row is, from the data dictionary.
6. "Pull vertebrate fauna datasets from Neotoma for my question." API results kept as received. Check: open records and their publications.

### They would not expect

1. "Rebuild every printed summary row in this paper from its raw supplement and list what does not." Done in first light. Check: open the cells.
2. "Find places where the same mean and deviation are printed for different taxa." Two sites showed this. Check: recompute each.
3. "Does this dataset match its own description?" The Italian botanical record describes 195 assemblages; the file has 239 rows, one repeated. Check: ask the authors.
4. "Work out what rule the footnote markers must follow for the totals to come out." Proposed reading, labelled post hoc. Check: authors or notes confirm.
5. "This archive file has samples as columns and plants as rows. Make it tidy without losing a note." Long table plus untouched original. Check: totals before and after.
6. "Go through these reports and extract the assemblage tables with page numbers." Needs page-labelled text or spreadsheet exports supplied by you; PDF extraction and OCR are not installed on this bench. Check: you open a sample of original pages.

## How this field checks work

- Another analyst can follow identification criteria and see the reference collection used.
- Counts reconcile across tables, phases and the text.
- Comparisons account for recovery, preservation and sample size.
- Raw measurements and counts are released so summaries can be rebuilt.

## Traps

- Number columns holding text such as `99/9*`; a plain sum skips them silently.
- Footnote markers that change whether specimens count once or each.
- The same site spelled differently between tables of one paper.
- A published correction that fixes something else. Read it before assuming it explains a gap.
- Ubiquity computed on rows that are not equal units.
- An archive description that no longer matches its file.
- Some repositories put downloads behind bot protection. Open Context raw tables and Archaeology Data Service downloads met such pages here. Ask the person to download; do not work around it.

## Deeper

- Taxonomic and element identification stays with you and your reference collection; give the staff your coded records.
- Mortality profile modelling from your wear data, with the scheme written down.
- Multivariate and crop-processing analyses on your own coded data, with the method you name; none was run here.
- Open Context (https://opencontext.org/) and the Archaeology Data Service (https://archaeologydataservice.ac.uk/) hold relevant data; downloads may need you.

## Sources

- https://doi.org/10.1371/journal.pone.0099845
- https://doi.org/10.1371/journal.pone.0107824
- https://zenodo.org/records/14767877
- https://zenodo.org/records/8519
- https://api.neotomadb.org/v2.0/data/datasets?datasettype=vertebrate%20fauna&limit=25
- https://www.neotomadb.org/
- https://openpyxl.readthedocs.io/
- https://xlrd.readthedocs.io/
- https://pandas.pydata.org/
- https://numpy.org/
- https://scipy.org/
- https://matplotlib.org/
- https://docs.astral.sh/uv/
- https://opencontext.org/
- https://archaeologydataservice.ac.uk/
