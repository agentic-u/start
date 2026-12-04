---
field: archaeology
slug: computational
name: Computational and quantitative archaeology
revision: draft-1
first_light: run 2026-12-04, macOS arm64, pass
---

# Computational and quantitative archaeology

## Who this is for

Archaeologists who work in agent-based models, network analysis, spatial statistics, simulation or reproducible research compendia. Signals: "network science", "agent-based model", "point pattern", "Brainerd-Robinson", "cultural transmission model", "research compendium". Neighbours: landscape for survey and GIS-led work, material-culture for typology and assemblages, chronology for date modelling.

## Bench

Each analysis is one Python script with its dependencies pinned in the header, run with `uv run --script` (Python 3.12). Keep caches inside the bench folder.

| Package | Version | For |
| --- | --- | --- |
| networkx | 3.7 | graph construction, centrality, modularity |
| numpy | 2.5.5 | similarity matrices, simulation, exhaustive comparisons |
| scipy | 1.18.1 | eigenvector solver, neighbour search for point patterns |
| pandas | 3.1.2 | tables aligned by site identifier |
| matplotlib | 3.11.2 | comparison figures |
| requests | 2.34.2 | pinned downloads |
| uv | 0.13.1 | script environments and managed Python |

Open sources, no account needed:

- The companion repository of the Online Companion to Network Science in Archaeology, pinned by commit: https://github.com/mpeeples2008/ArchNetSci (CC BY-NC-ND 4.0).
- Published models: CoMSES computational model library, https://www.comses.net/codebases/
- Directory of open archaeological software: https://open-archaeo.info/

AGENTS.md notes: keep isolates, node order, tie direction, weights, thresholds and normalisation with every statistic. Keep raw counts separate from proportions, and similarity separate from interaction. Record every random seed. Never print, map or send site coordinates that arrive in an attribute table.

## First light

**What.** Re-derive, in Python, the numbers that the Online Companion computes in R for the Cibola ceramic technological similarity network of 31 settlements.

**Published value.** Betweenness centralization 0.3064557. Peeples and Brughmans, Online Companion, chapter "Exploratory Network Analysis", https://book.archnetworks.net/exploratory ; rendered copy pinned at https://raw.githubusercontent.com/mpeeples2008/ArchNetSci/d06f2a1c876a2aa72ca7e81623b6dc37214d10e7/_book/Exploratory.html . Book: Brughmans and Peeples 2023, https://doi.org/10.1017/9781009170659

**Steps.**

1. Copy the script from `research/receipts/archaeology-computational.md` into `work/first-light/first_light.py`.
2. Run `uv run --managed-python --script work/first-light/first_light.py`. It downloads 140 KB, checks that each published string is in the rendered chapter, then computes from the CSV files.

**Pass criterion, stated before running.** Integers exact; all 31 degrees exact; all 31 betweenness values and the other compared decimals within one unit of the last printed digit.

**Measured.** 149 seconds from an empty folder on one Mac, 3 seconds on rerun.

**Show.** The 31-point betweenness comparison; the density with and without the isolate; the threshold sweep, where the rank correlation of degree with the published network falls to 0.47 at a threshold of 0.75.

## Menu

### They would expect

1. "Recalculate degree and betweenness for this network." Staff builds the graph from your matrix and returns a table by site. Check: every value against the previous publication or a second library.
2. "Tell me what I lose if I load the edge list instead of the matrix." Staff compares both and lists sites that vanish. Check: node counts and density under both.
3. "Build Brainerd-Robinson similarity from my ceramic counts." Staff converts counts to proportions and states the scale. Check: all pairs against any adjacency or similarity table you already trust.
4. "Does my regional partition hold up as network communities?" Staff computes modularity for your grouping and for detected communities. Check: membership order is verified by name, and seeds are recorded.
5. "Is this distribution of find spots clustered?" Staff compares Ripley's L with simulated random patterns, with coordinates kept on your machine. The recorded demonstration uses a periodic unit square; a real study window needs an appropriate edge correction before interpretation. Check: the demonstration detects clustering it was given on synthetic points; it does not validate an arbitrary survey boundary.
6. "Package this so a reviewer can rerun it." Staff writes one pinned script with named inputs. Check: a run from an empty folder prints the same output.

### They would not expect

1. "Redo my R results in another language without running my R." Staff reimplements from the data and definitions. Check: differences reported at printed precision.
2. "Try every similarity threshold and show me where my main sites stop being main." Staff sweeps and tabulates ties, isolates and rank correlations. Check: the threshold you published reproduces your network pair for pair.
3. "Resample every site's sherd counts a thousand times and tell me who stays the top broker." Staff draws multinomial samples at each site's own total. In the dry run on Cibola, where totals run from 7 to 129 sherds, Hinkson stayed top in 728 of 1,000. Check: seeds recorded; the unresampled data reproduces the first light.
4. "Check all 465 pairs, not a sample." Staff compares your matrix with the threshold rule exhaustively. Check: the count of disagreements, listed by pair.
5. "Before you add my rules to the model, show the neutral case behaves." Staff runs drift for tens of thousands of generations and compares with theory. The dry run gave homogeneity 0.3386 against an expected 0.3333. Check: more seeds, longer burn-in.
6. "Read every methods section in this literature and list the thresholds people used." Staff opens each paper it can reach and tabulates the choice with page references. Check: you spot-read rows; papers it could not open are listed.

## How this field checks work

- Isolates are kept and counted; node order is verified by identifier.
- Every statistic carries its direction, weighting, threshold and normalisation.
- A second implementation, compared at printed precision.
- Sensitivity to thresholds, sampling and chronology before any statement about contact.
- Code, data version and seeds released together.

## Traps

- The Cibola matrix has 31 sites including the isolate WS Ranch; the edge list has 30. Density is 0.359140 with the isolate and 0.383908 without it, and the printed density is the second.
- The printed degree centralization divides by n(n-1) = 930 (igraph's default allows loops). Dividing by (n-1)(n-2) = 870 gives 0.2574713.
- A community or partition vector is assigned by position. Check names first.
- Brainerd-Robinson is on 0 to 1 here; other work uses 0 to 200.
- Cibola rankings depend on the threshold: rank correlation of degree 0.56 at 0.55, 0.64 at 0.70, 0.47 at 0.75.
- Small sherd totals make centrality unstable.
- The attribute table carries site coordinates. Leave them out of output and out of any outside service.
- A model that reproduces a pattern does not show that it produced the pattern.

## Deeper

- Permutation null models with the exchangeability assumption written down.
- Agent-based models once you supply behavioural rules and calibration targets.
- Temporal networks with chronological uncertainty carried through.
- Release of the analysis as a research compendium with a data licence that permits it.

## Sources

- https://book.archnetworks.net/exploratory
- https://github.com/mpeeples2008/ArchNetSci
- https://raw.githubusercontent.com/mpeeples2008/ArchNetSci/d06f2a1c876a2aa72ca7e81623b6dc37214d10e7/_book/Exploratory.html
- https://doi.org/10.1017/9781009170659
- https://networkx.org/
- https://numpy.org/
- https://scipy.org/
- https://pandas.pydata.org/
- https://matplotlib.org/
- https://requests.readthedocs.io/
- https://docs.astral.sh/uv/guides/scripts/
- https://www.comses.net/codebases/
- https://open-archaeo.info/
