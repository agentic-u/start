---
field: archaeology
slug: chronology
name: Radiocarbon and chronology
revision: draft-1
first_light: run 2026-12-04, macOS arm64, partial (best year A and IntCal20 ranges D pass; printed chi-square values B and passing years C missed)
---

# Radiocarbon and chronology

## Who this is for

Archaeologists and dating specialists who calibrate radiocarbon determinations, build chronological models, work with large date lists or tree rings, and argue about offsets, outliers and plateaus. Signals: IntCal20, SHCal20, Marine20, delta R, cal BP, HPD range, OxCal, wiggle match, waney edge, Miyake event, phase model, summed probability distribution, p3k14c, laboratory code. Stratigraphy and site records belong to `field`, isotopes and ancient DNA to `bioarchaeology`, simulation and network methods to `computational`.

## Bench

Python 3.12.15 run with uv 0.13.1. Each script carries its own pinned dependencies in its header. The receipt's dated Bench probe imports and calls every package below.

| Package | For |
| --- | --- |
| `numpy==2.5.5` | Calibration and wiggle matching on an annual grid |
| `openpyxl==3.1.5` | Reading source-data spreadsheets cell by cell |
| `pandas==3.1.2` | Large date databases |
| `iosacal==0.7.0` | Single-date calibration with bundled curves, and delta R through the date |
| `matplotlib==3.11.2` | Figures |

Open sources, none needing an account:

- IntCal curves as text files: https://intcal.org/curves/intcal20.14c, and `shcal20.14c`, `marine20.14c` beside it.
- Source Data spreadsheets attached to journal articles.
- Annual tree-ring series from ETH Zurich (linked from https://ams.ethz.ch/research/published-data.html).
- p3k14c, a global radiocarbon database: https://github.com/people3k/p3k14c, file `inst/p3k14c_scrubbed_fuzzed.csv`, coordinates fuzzed.

AGENTS.md notes:

- Write determinations as laboratory code, age BP, one sigma, material. Never drop the code.
- Say cal BP, cal BC or cal AD, name the curve and its version, and give the probability of each range.
- A calibrated range is not a point. Do not report the mode as the date.
- Keep reservoir corrections, their source and their uncertainty visible.
- Sample taphonomy and association decide what a date dates. That is the researcher's call.
- Record which package bundles which curve. Some packages also ship superseded curves.

## First light

**Compare three pieces of Norse-cut wood at L'Anse aux Meadows with the AD 993 reference and audit the published match.**

Published value: the outermost ring of all three dates to AD 1021 (Kuitems et al., Nature 601: 388-391, https://doi.org/10.1038/s41586-021-03972-8).

Pass criteria, stated before running: A, best year 1021 for all three against the printed annual reference. B, every printed chi-square value rebuilds within 0.05. C, the passing years match the article. D, an independent IntCal20 wiggle match lands within 1 year of the published OxCal range ends.

Result: partial. A and D pass. B fails: 0 of the 18 printed cells with full reference cover rebuild within 0.05 (largest gap 22.97; best-year values 3.02, 4.38 and 9.62 here against 2.83, 5.32 and 6.48 printed). C fails: only 1021 passes here, where the article also passes 1022, and 1019 and 1020 for the third piece. The printed reference starts at AD 990, so A only compares 1021 to 1026. A follow-up, labelled as added afterwards, fills earlier years from IntCal20 and 1021 stays best of all eleven.

Steps:

1. Download the two Source Data files and IntCal20; record sizes and hashes.
2. Parse ring measurements, keeping replicates and the two that were left unaveraged.
3. Compute the six-ring chi-square for each trial year, saying how many rings the reference covers.
4. Wiggle match all rings against IntCal20 on an annual grid.
5. Drop each ring in turn. Report every criterion with its verdict.

Script, full output and probes: `research/receipts/archaeology-chronology.md`. Measured: under a minute from an empty folder.

What to show: 1021 three times, then the table beside the published one, with the failure stated before anyone asks.

## Menu

### They would expect

1. "Calibrate this date on IntCal20 and give me both 95% ranges." iosacal. Check: a direct grid calculation agrees within a year, as it did here for 1000 BP.
2. "What changes if this southern sample goes on SHCal20?" Both curves side by side. Check: curve names in the output.
3. "Calibrate this shell on Marine20 and show how delta R moves it." Three values of delta R. Check: the offset's source is yours.
4. "Wiggle match these ring dates and give me the felling year." Annual grid, flat prior. Check: leave-one-ring-out, and OxCal before publication.
5. "Make a summed probability curve for my region." Filters stated, with and without site binning. Check: dates in and out counted and grid limits tested. The Ireland probe's boundary peak at 3000 cal BP moves to 5590 on a wider grid and stays there when extended again; it is not a population estimate.
6. "Pull every date for this country from p3k14c with its reference." Table with laboratory codes. Check: open a sample against the cited source.

### They would not expect

1. "Rebuild the published chi-square table from the article's own files and tell me what will not rebuild." Done in first light. Check: every cell listed.
2. "Rebuild the reference series from the individual trees." Weighted means of the seven northern series came within 0.02 per mil of the printed values for AD 990 to 1000. Check: year by year gaps.
3. "How many rows lose their site if I bin on the site identifier?" For Ireland, none of 3,196 selected dates had one; binning on it alone kept 55, binning with site name as fallback kept 2,227. Check: counts both ways.
4. "Does the database hold the number its paper states?" The abstract says 180,070; the scrubbed file read here had 173,946 rows. Check: which release and which filter.
5. "Which single measurement is carrying my match?" Drops each in turn. Check: best year per drop.
6. "Read the supplementary files of these papers and list every date reported two ways." A comparison table with page and cell. Needs spreadsheets or supplied page-labelled text; PDF extraction and OCR require additional tools. Check: you open each source.

## How this field checks work

- Every date is traceable to a laboratory code and a published or laboratory report.
- Replicates are tested before they are combined, and rejected ones stay listed.
- Known-age or independent evidence is held back to test a model.
- Sensitivity to priors, outliers, curve and offsets is reported with the result.
- A Bayesian model is run more than once and its agreement and convergence diagnostics are shown.

## Traps

- Reporting "best year" from a reference that cannot test the other years.
- Assuming a supplement's tables can be rebuilt from its own input files. Check.
- Column headings that are wrong: Source Data Fig. 3c here is headed "Year BC" and holds CE years.
- Reusing a variable name in a verdict script. It turned a fail into a pass once during this work.
- Binning on an identifier that is blank for most rows.
- Treating peaks in a summed curve as population without testing against a null and the research history.
- Fuzzed coordinates are not site locations. Do not try to sharpen them.

## Deeper

- OxCal (https://c14.arch.ox.ac.uk/oxcal/) for phase models, outlier models and published wiggle matches. A separate install or the web service, and your model.
- The authors' own code for this paper, https://github.com/mwdee/LAM1021.
- Ring-width crossdating with the International Tree-Ring Data Bank (https://www.ncei.noaa.gov/products/paleoclimatology/tree-ring). Needs your series and a crossdating tool.
- Null-model testing of summed distributions. Needs a chosen method and many simulations.
- Your laboratory reports and unpublished dates, kept on your machine.

## Sources

- https://doi.org/10.1038/s41586-021-03972-8
- https://doi.org/10.1038/s41467-018-06036-0
- https://intcal.org/
- https://intcal.org/curves/intcal20.14c
- https://intcal.org/curves/shcal20.14c
- https://intcal.org/curves/marine20.14c
- https://ams.ethz.ch/research/published-data.html
- https://github.com/people3k/p3k14c
- https://www.nature.com/articles/s41597-022-01118-7
- https://pypi.org/project/iosacal/
- https://c14.iosa.it/en/latest/
- https://c14.arch.ox.ac.uk/oxcal/
- https://github.com/mwdee/LAM1021
- https://www.ncei.noaa.gov/products/paleoclimatology/tree-ring
- https://docs.astral.sh/uv/
- https://numpy.org/
- https://openpyxl.readthedocs.io/
- https://pandas.pydata.org/
- https://matplotlib.org/
