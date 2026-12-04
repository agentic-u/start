---
field: archaeology
slug: bioarchaeology
name: Bioarchaeology, isotopes and ancient DNA
revision: draft-1
first_light: run 2026-12-04, macOS arm64, pass
---

# Bioarchaeology, isotopes and ancient DNA

## Who this is for

Osteoarchaeologists, isotope specialists and archaeogeneticists: skeletal recording, age and sex estimation, palaeopathology, stable and radiogenic isotopes for diet and mobility, ancient genomes and their metadata. Signals: AADR, EIGENSTRAT, 1240K, pseudo-haploid, kinship, δ13C, δ15N, C:N ratio, 87Sr/86Sr, IsoArcH, MNI. Animal bone and plant remains belong to the environmental pack; radiocarbon modelling to the chronology pack; XRF and lead isotopes on objects to `archaeometry`.

The first result checks published Hazleton pairwise genetic relatedness only. It does not exercise skeletal recording, isotope analysis or pedigree reconstruction.

## Care, before anything else

This pack touches human remains. Say so to the person at the start, in plain words.

- Published open records may be read on their own computer. Ask before analysis, including this first result, or any transfer beyond that reading.
- Genotype work here uses only published, openly released genotype data and its published metadata. Restricted or unpublished genotype data are outside this pack.
- Skeletal records, images, genetic data and anything under Indigenous data governance follow the permit, the repository's terms and the CARE principles. Online does not settle consent.
- Ask before sending human-remains records, genetic data, unpublished data or collaborators' data to any model provider, including the chosen provider. Repository and custodian restrictions still apply.
- Withhold burial coordinates by default. AADR's metadata table has latitude and longitude; do not print or map precise positions without a reason the person gives.
- Do not identify living people or descendant communities, or infer their identity, ethnicity, ancestry or relationships, from genotype data. Keep ancient relationships within the published study's scope.
- Use only the current AADR release. Release v66.p1 removed 161 present-day individuals who should only be accessed under controlled access at EGA.

## Bench

Python 3.12.15 through uv's inline-script environment; the dated receipt probe imported and called every package below.

| Package | For |
| --- | --- |
| `numpy==2.5.5` | Unpacking genotypes and pairwise comparisons |
| `pandas==3.1.2` | AADR metadata and supplementary tables |
| `openpyxl==3.1.5` | Reading journal spreadsheets |
| `networkx==3.7` | Relatedness networks |
| `matplotlib==3.11.2` | Figures |
| `requests==2.34.2` | Downloads, including byte ranges |

Open sources, no account needed:

- Allen Ancient DNA Resource (AADR) on Harvard Dataverse, CC0: `.ind`, `.snp`, `.anno` and packed genotypes. Release v66.p1 lists 23,089 records on the 1240K panel; its README asks users to cite the release and the original papers.
- Journal supplementary tables, and raw reads at the European Nucleotide Archive.
- IsoArcH, an isotope database that describes itself as free and following FAIR and CARE principles; read its terms.

AGENTS.md notes for this subfield:

- A row in the AADR annotation is a genetic ID, not a person. In v66.p1, 23,089 rows cover 21,433 individual IDs, and 1,262 individuals have more than one.
- Record release, panel, genetic ID and library treatment for every genotype used.
- 1240K calls here are pseudo-haploid: one allele sampled per site. Heterozygosity and genotype-based methods built for diploids do not apply.
- Report overlap (SNPs compared) beside every relatedness value.
- Isotope values need their standard (VPDB, AIR), quality indicators and sampled element. Collagen with atomic C:N outside about 2.9 to 3.6 is conventionally rejected.
- Dates in AADR are means and standard deviations in years before 1950, with the method in its own column.
- Keep minimum number of individuals, individuals and samples as different counts.

## First light

Recompute Hazleton North pairwise relatedness against Fowler et al. 2022 (Nature 601: 584-587), Supplementary Table 5: 27 first-degree pairs among 35 individuals.

After the care questions and permission, run the receipt's pinned script. It checks AADR metadata, selects each individual's best-covered published record, fetches genotype byte ranges and computes autosomal mismatch rates with the paper's baseline b = 0.2504.

Criteria fixed before computing: decoded SNP counts match the annotation for 35/35; exactly the paper's 27 pairs have 0.375 <= r < 0.75; median absolute difference over all 595 pairs is at most 0.03.

Recorded result: 35/35, identical 27-pair sets, median difference 0.0035. Show the plot and criteria. This checks point values with the published baseline, without new uncertainty estimates or pedigree reconstruction. The detailed steps, download sizes and secondary statistics are retained in `research/receipts/archaeology-bioarchaeology.md`.

## Menu

### They would expect

1. "Run kinship on the individuals from my site as published in AADR." Same method with overlap per pair and a stated baseline. Checked against the original paper's table where there is one.
2. "Assemble every published genome from this region and period with its date and publication." A table from the annotation with genetic IDs, date method and DOI, one row per individual with duplicates listed. Checked by opening a sample of the papers.
3. "Screen my collagen results against the usual quality criteria." Their table, on their machine: C:N and yields, rejected rows with reasons. Checked against the thresholds they use and cite.
4. "Plot δ13C and δ15N for my population against published comparanda." Comparanda from sources whose terms allow it, with baselines and offsets stated. Checked row by row against the publication.
5. "Which of these individuals fail AADR's own quality assessment, and why?" From the assessment and warning columns. Checked by quoting the columns.
6. "Rebuild Supplementary Table whatever from this paper and tell me where text and table disagree." Extraction with page and cell references. Checked by hand on a sample.

### They would not expect

1. "Redo the kinship on transversions only, in case damage is doing the work." On the Hazleton set 228,560 autosomal transversion sites give a median overlap of 130,735 and, with the baseline rescaled by the ratio of median mismatch rates, the same 27 first-degree pairs of 27. Computed here, not a published result. Checked by showing the rescaling.
2. "Fetch only the forty individuals I care about from a seven gigabyte file." Range requests, with the decoded SNP count checked against the annotation for each.
3. "Tell me what changed for my samples between the release I used and this one." A comparison by genetic ID and individual ID; needs the earlier annotation file they used, read only to reconcile.
4. "Report the calls at one published variant across a population series, with the missing ones." At rs4988235 in the Hazleton 35: 31 calls of the reference allele, 4 missing. A count of pseudo-haploid calls, not a phenotype for any person. Checked against the `.snp` alleles.
5. "Have a second agent recompute my relatedness without seeing my numbers." Independent code on the same records; disagreements listed by pair.
6. "Read thirty isotope papers and tabulate who reported C:N, collagen yield and standards." A methods audit with page references, missing items marked missing.

## How this field checks work

- Contamination, coverage, damage patterns and authentication are read before any result is believed.
- Kinship degree from genome sharing is combined with age at death, uniparental markers and context before anyone draws a family tree.
- Isotope claims rest on quality criteria, local baselines and sample sizes that are shown.
- Every individual is traceable to a sample, a library and a publication.

## Traps

- Counting rows as people.
- Mixing panels, releases or damage treatments without saying so.
- Reading r near a cutoff with little overlap as a settled degree.
- Treating a genetic cluster label as an archaeological or ethnic group.
- Downloading the whole genotype file when range requests do.
- Inventing sample or accession numbers. Resolve every one.

## Deeper

- Published tools for relatedness from low coverage, such as READ (Monroy Kuhn et al. 2018, PLOS ONE 13: e0195491); read the method before choosing.
- Population genetic modelling with the field's established suites; needs a Linux toolchain or builds, and more disk.
- Reprocessing raw reads from ENA: tens of gigabytes per study; state sizes first.
- Isotope mixing models and mobility assignment with their own baselines and isoscapes.
- Their own unpublished skeletal database, only after the care questions are answered.

## Sources

- AADR: https://doi.org/10.7910/DVN/FFIDCW
- Mallick et al. 2024, the AADR: https://doi.org/10.1038/s41597-024-03031-7
- Fowler et al. 2022: https://doi.org/10.1038/s41586-021-04241-4
- Supplementary tables: https://static-content.springer.com/esm/art%3A10.1038%2Fs41586-021-04241-4/MediaObjects/41586_2021_4241_MOESM4_ESM.xlsx
- Monroy Kuhn et al. 2018: https://doi.org/10.1371/journal.pone.0195491
- IsoArcH: https://isoarch.org/
- Salesse et al. 2018, IsoArcH: https://doi.org/10.1016/j.jasrep.2017.07.030
- DeNiro 1985, collagen C:N: https://doi.org/10.1038/317806a0
- van Klinken 1999, collagen quality: https://doi.org/10.1006/jasc.1998.0385
- Guiry and Szpak quality-control data: https://zenodo.org/records/4327658
- ENA: https://www.ebi.ac.uk/ena/browser/view/PRJEB46958
- NumPy: https://numpy.org/
- pandas: https://pandas.pydata.org/
- openpyxl: https://openpyxl.readthedocs.io/
- NetworkX: https://networkx.org/documentation/stable/
- Matplotlib: https://matplotlib.org/
- Requests: https://requests.readthedocs.io/
