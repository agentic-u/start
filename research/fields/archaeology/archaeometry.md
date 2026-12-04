---
field: archaeology
slug: archaeometry
name: Archaeological science and provenance
revision: draft-1
first_light: run 2026-12-04, macOS arm64, pass
---

# Archaeological science and provenance

## Who this is for

People who measure materials to ask where they came from and how they were made: pXRF and other compositional data, lead isotopes, obsidian and ceramic sourcing, metallurgy, multivariate provenance statistics. Signals: pXRF, ICP-MS, NAA, calibration, reference collection, LDA, Mahalanobis distance, lead isotope ratios, GlobaLID, Pofatu. Typology and shape belong to `material-culture`; human and animal isotopes to `bioarchaeology` or the environmental pack; radiocarbon to chronology.

The first result checks published obsidian source assignments from rounded pXRF tables, with summary-count comparison limited to six units. It does not exercise lead isotopes, metallurgy or instrument calibration.

## Bench

Python 3.12.15 through uv's inline-script environment; the dated receipt probe imported and called every package below.

| Package | For |
| --- | --- |
| `numpy==2.5.5` | Discriminant analysis and distances, written out |
| `pandas==3.1.2` | Measurement tables |
| `scipy==1.18.1` | Distribution quantiles and statistics |
| `pdfplumber==0.11.11` | Reading tables out of supplementary PDFs |
| `beautifulsoup4==4.15.0`, `lxml==6.2.1` | Reading published web tables |
| `matplotlib==3.11.2` | Biplots and comparisons |
| `requests==2.34.2` | Downloads |

Open sources, no account needed:

- Journal supplements with reference and artefact measurements.
- GlobaLID, a lead isotope database of ore sources, CC BY 4.0, as CSV on GitHub with R code for model ages.
- Pofatu, a database of geochemical sourcing data for Pacific stone, on Zenodo, CC BY 4.0.
- Compositional datasets on Zenodo with their own records and licences.

AGENTS.md notes for this subfield:

- Every value keeps its instrument, calibration, units and analytical session. Different instruments are different datasets until shown otherwise.
- Report reference materials and their recovered values before any grouping.
- Compositional data are constrained. Say whether raw values, ratios or log-ratios were used, and why.
- A classifier trained on a reference set can only name sources in it. Report distance to the assigned group beside the assignment.
- Lead isotope overlap can exclude a source; it rarely proves one.
- Source and findspot coordinates can lead to looting or cross land and heritage restrictions. Withhold by default.
- Ask before analysing unpublished measurements or sensitive site data, or sending them to any model provider. Follow repository and custodian restrictions.

## First light

Re-source the obsidian from Yeghegis-1 rockshelter (Armenia) from its published numbers. Frahm et al. 2024 (Scientific Reports, doi:10.1038/s41598-024-59661-9) assigned excavated artefacts by linear discriminant analysis of pXRF data against geological reference specimens; Table 2 counts them by source, and Supplementary Information S1 prints the measurements and each assignment.

1. Run the receipt's two scripts with `uv run --script` (the main one's header pins the packages); put the same pins in `env/py` for later work. They download S1 (about 4 MB) and Table 2.
2. Extract both tables from the PDF. Check the parse: 261 reference rows, and published labels equal Table 2 in units 1/1, 2/2, 3/2, 4/1, 4/2 and 5.
3. Rebuild the discriminant analysis on 8 elements and 8 ratios with pooled covariance and balanced class weights.
4. Compare per artefact and per count.

Pass, stated before classifying: the same source area as published for at least 99% of tabulated artefacts; in the parse-checked units no more than 1% would have to move to match Table 2.

Result on 2026-12-04: 2,371 of 2,379 (99.66%); 5 of 1,090 would move (0.46%); reference specimens return to their own source 261 of 261, also leaving one out.

The original fit trained on all 261 references; the paper's XLSTAT fit held one out. Added 2026-12-04 sensitivity: all 261 possible one-reference omissions (260 training references each) meet the original assignment and count thresholds, with assignment agreement 99.37-99.79%. The receipt retains the separate script and output; original criteria and timing are unchanged.

Tell the person two more things the run found. Parsed units 2/1, 3/1, 1/2 and 0 do not match Table 2 even using the supplement's labels. The article explicitly excludes surface finds and other material from its excavated total; context exclusions and mixed/collapse labels need a row-level audit before interpreting this difference. And 1,375 of 2,379 artefacts sit beyond the 99.9% distance of their assigned source cloud: a reason to look at size effects and calibration, not a new source. Script and output: `research/receipts/archaeology-archaeometry.md`.

## Menu

### They would expect

1. "Assign my artefacts to sources against this reference set, with uncertainty." Their tables, the same method plus distances and leave-one-out on the references. Checked on held-out references.
2. "Compare my pXRF readings on standards with certified values." Recovery, precision and drift by session. Checked against the certificate they supply.
3. "Plot my lead isotope ratios against candidate ore fields." GlobaLID rows with their citations. Checked by opening the source publications for the near matches.
4. "Cluster these ceramic compositions and show me what drives the groups." Stated transformation, two methods, loadings. Checked by whether the groups survive the second method.
5. "Pull every published analysis of this source and put them in one table." Values with instrument and standards, unconverted units flagged. Checked cell by cell on a sample.
6. "Redraw this biplot for publication." The figure and the script. Checked against the table.

### They would not expect

1. "Delete one source from the reference set and show me where its artefacts go." Here, without Arteni all 88 published Arteni pieces are assigned to Gegham; without Kelbadjar all 542 go to Syunik, both at median squared distances of about 100. This is what a missing source looks like. Checked against the distances under the full reference set.
2. "How much do the assignments depend on using ratios?" Against the published labels: elements only 2,314 of 2,379, ratios only 2,216, both 2,371. Computed here. Checked by listing the pieces that change.
3. "Check this paper's supplement against its own tables." As above, unit by unit, with every difference listed.
4. "Re-run five published sourcing studies in my region from their supplements and say which can be repeated." One page each: data present, settings stated, result matched or not. Checked by quoting each paper's settings.
5. "Simulate my instrument's error on every measurement and tell me which assignments are fragile." Repeated draws with their stated precision; a per-artefact share. Checked by showing the error model.
6. "Have a second agent extract the same PDF table independently." Cell-by-cell differences before any statistics.

## How this field checks work

- Accuracy and precision on reference materials, reported with the data.
- Reference collections are judged for coverage of the geological variability, not just size.
- Assignments are cross-validated, and doubtful pieces are checked with a second technique.
- Instrument calibrations are not assumed to transfer.

## Traps

- Merging data from different calibrations and finding "groups" that are laboratories.
- Reading a forced assignment as a positive identification.
- Ignoring size, thickness and surface effects in pXRF.
- Trusting PDF extraction without a count check.
- Using rounded published values and expecting exact replication.
- Quoting a database value without its original publication.

## Deeper

- GlobaLID's model-age script (R) for lead isotopes.
- Laboratory data reduction from their own ICP-MS or NAA exports.
- Spectrum-level pXRF processing from their instrument files.
- Bayesian or mixing models for recycled metal, with stated priors.
- Their reference collection as a versioned dataset with a data paper at the end.

## Sources

- Frahm et al. 2024: https://doi.org/10.1038/s41598-024-59661-9
- Table 2: https://www.nature.com/articles/s41598-024-59661-9/tables/2
- Supplementary Information S1: https://static-content.springer.com/esm/art%3A10.1038%2Fs41598-024-59661-9/MediaObjects/41598_2024_59661_MOESM1_ESM.pdf
- GlobaLID: https://github.com/archmetalDBM/GlobaLID-database
- Pofatu: https://zenodo.org/records/21217159
- Eastern Bohemia XRF data: https://zenodo.org/records/14950261
- Nitra obsidian ED-XRF data: https://zenodo.org/records/14771241
- NumPy: https://numpy.org/
- pandas: https://pandas.pydata.org/
- SciPy: https://scipy.org/
- pdfplumber: https://github.com/jsvine/pdfplumber
- Beautiful Soup: https://www.crummy.com/software/BeautifulSoup/
- lxml: https://lxml.de/
- Matplotlib: https://matplotlib.org/
- Requests: https://requests.readthedocs.io/
