---
field: archaeology
slug: texts
name: Epigraphy, papyri and ancient texts
revision: draft-1
first_light: run 2026-12-04, macOS arm64, partial (prespecified curve checks met; count tolerances were set after the counts had been seen)
---

# Epigraphy, papyri and ancient texts

## Who this is for

Epigraphers, papyrologists, Assyriologists and ancient historians who work with inscribed objects as texts and as finds: editions, corpora, prosopography, dating, findspots and counts over time and space. Signals: EDH, EDCS, EDR, CIL, AE, PHI, Trismegistos, papyri.info, DDbDP, HGV, CDLI, EpiDoc, Leiden conventions, epigraphic habit, Herculaneum. If the question is typology or morphometrics of objects, use `material-culture`. If it is gazetteers, museum APIs or catalogues, use `collections`. If it is network, spatial or agent-based modelling as the main method, use `computational`.

The first result compares one EDH Latin-inscription dating curve with a published curve. It does not exercise papyrology, cuneiform, text restoration or the whole epigraphic corpus.

## Bench

Python 3.12.15 through uv's inline-script environment; the dated receipt probe imported and called every package below.

| Package | For |
| --- | --- |
| `numpy==2.5.5` | Repeated random dating of every record, with a fixed seed |
| `pandas==3.1.2` | The database dumps as tables |
| `matplotlib==3.11.2` | Curves and findspot plots |
| `requests==2.34.2` | Downloading dumps |
| `pillow==13.0.0` | Reading a published figure's pixels for a block-by-block comparison |

Open sources, none needing an account:

- Epigraphic Database Heidelberg (EDH) data dumps, CC BY-SA 4.0: CSV tables (`edh_data_text.csv`, `edh_data_pers.csv` and others) and EpiDoc XML in zipped ranges.
- Aggregated datasets on Zenodo by the SDAM project, CC BY 4.0: EDH cleaned JSON, and LIRE v3.0 (EDH and EDCS merged, 182,852 records).
- Papyri: the `papyri/idp.data` repository (EpiDoc XML for DDbDP, HGV, APIS, DCLP and others), CC BY 3.0.
- Cuneiform: CDLI's site; the `cdli-gh/data` dump on GitHub says it was last updated in August 2022.
- Search sites to read, not harvest: EDCS, PHI Greek Inscriptions.
- Herculaneum: the Vesuvius Challenge open data bucket (licence file: CC BY-NC 4.0).

AGENTS.md notes for this subfield:

- Cite a record by its database number (HD number) and its print publication from the bibliography field. A database is not an edition.
- Dates are editorial intervals (`dat_jahr_a`, `dat_jahr_e`, negative for BC). State how an interval is turned into time: uniform draws, aoristic weights, or midpoints. They give different curves.
- `atext` carries restorations, expansions and line breaks in Leiden-style marks; `btext` is the diplomatic form. Search a cleaned copy, quote the original.
- A `?` after a province or type code means the editor was unsure. Decide whether to keep those rows and say so.
- Counts of records are counts of what survived and was entered. Say what the database does not cover.
- Record the dump's file date and checksum with every number.
- Ask before analysing unpublished texts or sensitive findspots, or sending restricted texts or photographs to any model provider. Follow publication rights and repository terms; withhold exact site coordinates by default.

## First light

Compare the EDH dating curve with Heřmánková, Kaše and Sobotková 2021 (Journal of Digital History 1(1): 99-141), whose text describes a maximum of 6,000 inscriptions per 25 years near AD 200. The receipt keeps their corpus counts.

Run the receipt's script: sample 1,000 years per dated inscription inside its interval and compare 25-year counts with midpoint binning. A single bound supplies both endpoints.

Original criteria: records and dated records within 2%, dated share within 2 points, Rome within 5%; peak in AD 176-200 or 201-225, within 15% of 6,000; decline each block through AD 300, with later blocks below 35% of peak.

Partial: count tolerances followed count inspection. Prespecified curve checks pass: peak 6,782 in AD 176-200. Show both curves. Counts, intervals, pixel comparisons and history: `research/receipts/archaeology-texts.md`.

## Menu

### They would expect

1. "Pull every epitaph from the two Pannonias dated inside the second century." Filter `PaS` and `PaI`, type `titsep`, both date bounds; 612 rows on this dump. Checked by opening sample records and reporting what the `?` codes would add.
2. "Plot building inscriptions in Africa proconsularis against the whole database over time." One dating method for both, with intervals. Checked with a second method.
3. "Find every text naming legio X Gemina." Strip brackets and line breaks and ignore case first: the literal `legio... X Gemina` matches 1 record here, the cleaned search 196. Checked by reading hits for false matches.
4. "Map the findspots in my province and tell me which positions mean anything." After permission and terms are checked, show permitted spatial precision beside findspot text, withholding exact site coordinates by default. Check records that only say "near" or name a modern town.
5. "Give me these twenty inscriptions with bibliography, Trismegistos number and both text versions." A table from HD numbers. Checked against the live records.
6. "Collect the documentary papyri using this word, with dates and provenance." Read supplied local DDbDP/HGV XML with Python's standard parser. A remote checkout needs Git and a size check first. Check the source files.

### They would not expect

1. "How badly do the ages on epitaphs heap on fives, province by province?" Whipple's index from the persons table: 351 overall for ages 23 to 62 on this dump (4,138 ages; 100 is no heaping). Computed here, not compared with a publication. Checked with counts shown per province.
2. "Rerun the curve under every defensible dating assumption and tell me which conclusions survive." Uniform draws, midpoints, dropping wide intervals or uncertain types, with each statement marked held or lost.
3. "How much of my chronology is really century dating?" On this dump 9,509 of 56,945 two-bound records span exactly a whole century. The curve is redrawn without them and checked against the full one.
4. "Rank the family names whose distribution sits in one province." Persons joined to provinces; markers on names (`*`, `+`, `?`) looked up in EDH's documentation before merging or dropping. Checked on the rows behind the top names.
5. "Read the commentary on every record in my corpus and list where the editor doubted a reading or date, in their words." Passages with HD numbers, no verdicts. Checked by sampling.
6. "Have a second agent rebuild my counts from the EpiDoc XML and show every disagreement with the CSV." EDH serves the XML in zipped ranges. Checked record by record.

## How this field checks work

- Readings are checked against the stone, tablet or papyrus, or a good image, and against the print edition. A database string is a pointer.
- Restored text is not evidence for the thing restored.
- Dates carry the editor's grounds where known: consuls, titulature, formulae, letter forms, context.
- A pattern in a corpus is tested against how the corpus was collected.
- Every extracted claim keeps its record number so a colleague can open it.

## Traps

- Treating database totals as ancient totals. EDH holds few inscriptions from Rome and leans to the provinces.
- Midpoint dating, which here produces spikes that the same data do not show under uniform draws.
- Searching the marked-up text and reporting absence.
- Treating coordinates with many decimals as a located find. Many are a place, not a context.
- Mixing the 2025 text dump with the 2021 persons dump without saying so.
- Quoting a value read off a figure as if it were printed in the text.
- Bulk copying from PHI, whose front page limits use to personal study; or scripting against papyri.info, which answered with a bot check. Use the repository.
- Inventing a CIL or AE number. Resolve every reference.

## Deeper

- LIRE v3.0 or the SDAM EDH JSON for two-database work; read how each merged records before counting.
- `tempun`: optional, needs a separately pinned environment and a tested API call. The starter's dating script uses NumPy; `tempun` was not installed or called.
- Text models for restoration or attribution: treat output as a suggestion with a source list, never as a reading.
- Herculaneum: micro-CT volumes and surface segments in the Vesuvius Challenge bucket. Volumes are very large; check sizes first. The older data server has a separate registration licence that restricts publishing any revealed text without the project's written consent. Read both licences and get the person's yes before downloading, and never announce a reading.
- Their own corpus: EpiDoc encoding, their database, their photographs, on their machine.

## Sources

- EDH data: https://edh.ub.uni-heidelberg.de/data
- EDH downloads: https://edh.ub.uni-heidelberg.de/data/download
- Article: https://doi.org/10.1515/jdh-2021-1004
- Article notebook: https://github.com/jdh-observer/jdh001-WBqfZzfi7nHK
- SDAM article repository: https://github.com/sdam-au/digital_epigraphy
- SDAM EDH, 2022: https://zenodo.org/records/7303886
- LIRE v3.0: https://zenodo.org/records/8431452
- tempun: https://pypi.org/pypi/tempun/json
- papyri idp.data: https://github.com/papyri/idp.data
- CDLI: https://cdli.earth/
- CDLI data dump: https://github.com/cdli-gh/data
- EDCS: https://edcs.hist.uzh.ch/
- PHI Greek Inscriptions: https://inscriptions.packhum.org/
- EpiDoc: https://sourceforge.net/projects/epidoc/
- Vesuvius Challenge data: https://scrollprize.org/data
- Open data bucket licence: https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/LICENSE.txt
- Data server licence: https://dl.ash2txt.org/LICENSE.txt
- NumPy: https://numpy.org/
- pandas: https://pandas.pydata.org/
- Matplotlib: https://matplotlib.org/
- Requests: https://requests.readthedocs.io/
- Pillow: https://python-pillow.org/
- uv: https://docs.astral.sh/uv/
