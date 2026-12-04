---
field: archaeology
slug: material-culture
name: Ceramics, lithics and material culture
revision: draft-1
first_light: run 2026-12-04, macOS arm64, partial (nine variance shares agree after revision; initial north-west European PCA missed tolerance before outlier removal was added)
---

# Ceramics, lithics and material culture

## Who this is for

Ceramicists, lithic analysts and finds specialists: typology, seriation, quantification, geometric morphometrics, assemblage comparison, fabric series, drawings and image archives. Signals: EVE, MNV, chaîne opératoire, outline analysis, elliptic Fourier, landmarks, Momocs, correspondence analysis, fabric reference collection, type series. Chemical and isotopic sourcing belongs to `archaeometry`; museum catalogue APIs to `collections`; network analysis of assemblages to `computational`. The agent measures and counts. It does not decide what a form meant or who made it.

The first result checks PCA variance shares for three lithic outline sets. It does not exercise ceramics, seriation or assemblage quantification, or retest the paper's cultural taxonomy.

## Bench

Python 3.12.15 through uv's inline-script environment; the dated receipt probe imported and called every package below.

| Package | For |
| --- | --- |
| `numpy==2.5.5` | Elliptic Fourier coefficients and PCA, written out |
| `pandas==3.1.2` | Catalogues and results |
| `scikit-learn==1.9.1` | Clustering used for outlier screening |
| `rdata==1.1.0` | Reading R data files from published compendia without R |
| `matplotlib==3.11.2` | Figures |
| `requests==2.34.2` | Downloads and query services |

Open sources, no account needed:

- Research compendia on Zenodo with outlines, catalogues and code, such as Matzig, Hussain and Riede's (code MIT; read the record's terms for data).
- Kerameikos.org, linked open data on ancient Greek vases: SPARQL at `https://kerameikos.org/query`; data under the Open Database License, image rights per institution.
- The National Roman Fabric Reference Collection handbook: text and hand-specimen photographs under CC BY 4.0, photomicrographs under CC BY-NC-SA 4.0.

AGENTS.md notes for this subfield:

- Say what was counted: sherds, weight, rim equivalents, minimum vessels. Never compare unlike measures silently.
- Keep the specialist's type and fabric names exactly. Do not merge or translate types without saying so and getting a yes.
- An outline analysis depends on orientation, start point, scaling, number of harmonics and outlier handling. Record all five.
- Drawings and photographs differ in error. Say which, and the scale.
- Keep context, phase and collection method with every count.
- Ask before analysing unpublished assemblages or sensitive findspots, or sending restricted drawings or images to any model provider. Keep exact site coordinates withheld by default and follow repository terms.

## First light

Repeat the outline shape analysis of three published point and arrowhead datasets and compare with Matzig, Hussain and Riede 2021 (Journal of Paleolithic Archaeology 4, 27). The article states: Goshen and Plainview points PC1 61.3%, PC2 24.8%; Moravian Bell Beaker arrowheads (n = 189) PC1 76%, PC5 3%, PC1 to PC5 95%; north-west European Late Neolithic and Early Bronze Age arrowheads PC1 54%, PC2 24%, PC3 9%, PC4 4%.

1. Run the receipt's script with `uv run --script` (its header pins the packages); put the same pins in `env/py` for later work. It downloads the compendium (about 3 MB) and records the checksum.
2. Read the outlines from the RDS files with `rdata`.
3. Centre, scale, set the start point at the top, compute elliptic Fourier coefficients (Kuhl and Giardina 1982) in NumPy following Momocs 1.3.0, and keep harmonics to 99.9% power.
4. For the north-west European set, remove outliers as the authors' script does (DBSCAN on PC scores, eps 0.3, minimum 3), then recalibrate.
5. PCA, and compare.

Pass, stated before any PCA: every stated share within 1 percentage point.

Partial result on 2026-12-04: the first attempt missed the third set (PC1 46.74% against 54%, PC2 32.53% against 24%, PC4 2.82% against 4%). Outlier removal was added after seeing that miss. The revised pipeline matches 9 of 9 shares within the stated tolerance: for example 61.31 against 61.3, 75.95 against 76, 53.75 against 54. This is agreement after a pipeline revision. No R was run. Script and output: `research/receipts/archaeology-material-culture.md`.

## Menu

### They would expect

1. "Run outline analysis on my points and show me the shape space." From their outlines or coordinates; coefficients, PCA, reconstructed extreme shapes. Checked by reconstructing sample outlines and showing error against harmonics.
2. "Seriate these contexts from the type counts." Correspondence analysis written out in NumPy on their table, with the ordering and the types driving it. Checked against stratigraphy they supply; disagreements listed.
3. "Compare these assemblages by EVE, weight and count and tell me where the three disagree." Three tables and the differences. Checked against totals in their database.
4. "Turn this finds spreadsheet into consistent types without losing the originals." A proposed mapping, every change listed, original column kept. Checked by their review of the mapping.
5. "Which published parallels exist for this form?" Searches and opened references only, each with where it was read. Checked by opening them.
6. "Make the typology figure for the report." Outlines laid out to scale with a scale bar and the script. Checked against measured dimensions.

### They would not expect

1. "Does the result survive if the outlier threshold changes?" On the north-west European set, thresholds from 0.2 to 0.4 keep 720 to 723 outlines and PC1 stays between 53.3 and 53.9%. Computed here. Checked by rerunning.
2. "Rerun a colleague's published morphometrics without their software." A second code path from the compendium; differences traced to a stated step.
3. "Query every red-figure object in Kerameikos and tabulate shapes by holding institution." One SPARQL query on technique; 3,566 statements use red figure as general technique on the run date. Holding collections are not ancient distributions. Checked by opening records.
4. "Resample my assemblage and tell me which percentage differences are noise." Bootstrap by context with intervals. Checked against a hand calculation on one pair.
5. "Have two agents classify these descriptions independently and show me only the disagreements." Disagreements go to the specialist. Agreement between agents is not correctness.
6. "Read forty site reports and extract every quantified assemblage with the page and the unit counted." A table with exact quotations; unquantified reports marked.

## How this field checks work

- Intra- and inter-observer error is measured, not assumed, for measurements and for type assignments.
- A quantification states its measure, its sampling and its recovery method.
- Morphometric groups are tested against context, raw material, resharpening and breakage before they are called traditions.
- The specialist handles the object. A shape from a drawing is a shape of a drawing.

## Traps

- Reading statistical clusters as cultural groups.
- Mixing outlines from different drawing conventions.
- Leaving out the outlier step, or the number removed.
- Percentages from small assemblages with no counts beside them.
- Treating museum holdings as a sample of past distribution; Kerameikos itself warns that findspots come from holding institutions and some vessels lack secure provenance.
- Inventing a parallel or a catalogue number.

## Deeper

- R with Momocs: needs a separate R environment, installed dependencies, an exact package pin and a successful import/call before use. Neither R nor Momocs is part of this Python bench.
- Extracting outlines with `outlineR`: needs R, its image-processing dependencies and a tested pinned installation. Not installed or called here; the starter asks require supplied outlines.
- Landmark and 3D scan analysis; heavier tools and their own meshes.
- Linking their type series to linked open data vocabularies.
- Their own database, read-only first, with a copy before any change.

## Sources

- Matzig, Hussain and Riede 2021: https://doi.org/10.1007/s41982-021-00097-2
- Compendium: https://zenodo.org/records/4560744
- Kuhl and Giardina 1982: https://doi.org/10.1016/0146-664x(82)90034-x
- Bonhomme et al. 2014, Momocs: https://www.jstatsoft.org/article/view/v056i13
- Momocs 1.3.0 source: https://cran.r-project.org/src/contrib/Archive/Momocs/Momocs_1.3.0.tar.gz
- Kerameikos: https://kerameikos.org/
- National Roman Fabric Reference Collection: https://romanpotterystudy.org.uk/nrfrc/base/index.php
- outlineR: https://github.com/yesdavid/outlineR
- NumPy: https://numpy.org/
- pandas: https://pandas.pydata.org/
- scikit-learn: https://scikit-learn.org/
- rdata: https://pypi.org/project/rdata/
- Matplotlib: https://matplotlib.org/
- Requests: https://requests.readthedocs.io/
