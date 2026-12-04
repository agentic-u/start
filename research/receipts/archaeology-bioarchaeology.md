# Bioarchaeology, isotopes and ancient DNA: Hazleton North relatedness receipt

Run on 2026-12-04, macOS arm64, Python 3.12.15, from an empty bench folder. Verdict: **pass**.

## Care

Before repeating this analysis, ask for permission under research/INTEGRITY.md: open publication is not permission for analysis of human-remains data or transfer to any model provider. Repository terms and Indigenous or custodian authority still apply. Do not use genotypes to identify living people or descendant communities or infer their identity, ethnicity, ancestry or relationships. The historical run record below does not establish that permission was recorded.

These are genome-wide data from the remains of 35 people buried in an Early Neolithic tomb, already published by the study authors and released in the Allen Ancient DNA Resource (AADR). The run reads those records on the local computer, reports pairwise relatedness that the paper itself reports, and adds no new inference about any person. AADR's own README says release v66.p1 removed 161 present-day individuals who should only be accessed through controlled access at EGA, and asks that decommissioned releases not be used. Do not point this script at older releases.

## Published result

Fowler C, Olalde I, Cummings V, Armit I, Büster L, Cuthbert S, Rohland N, Cheronet O, Pinhasi R, Reich D. 2022. "A high-resolution picture of kinship practices in an Early Neolithic tomb". Nature 601: 584-587. https://doi.org/10.1038/s41586-021-04241-4

The paper studies 35 individuals from Hazleton North and places 27 of them in a five-generation pedigree. Supplementary Table 5 lists all 595 pairs among the 35, of which 27 pairs are first degree. Relatedness is r = 1 - 2(x - b/2)/b, where x is the pairwise mismatch rate and b = 0.2504 the baseline for unrelated pairs. The 27 first-degree pairs and the 27 people in the pedigree are different counts that happen to be equal.

Supplementary tables: https://static-content.springer.com/esm/art%3A10.1038%2Fs41586-021-04241-4/MediaObjects/41586_2021_4241_MOESM4_ESM.xlsx

## Data

AADR release v66.p1, Harvard Dataverse, https://doi.org/10.7910/DVN/FFIDCW (CC0). The `.ind`, `.snp` and `.anno` files of the 1240K set are downloaded whole and checked against fixed MD5 sums. The 7.1 GB genotype file is in the individual-major `TGENO` packing, so each person's record is fetched alone with an HTTP range request (308,254 bytes each). For each person the AADR genetic ID of the form `I1234`, `I1234.AG` or `I1234.TW` with the most autosomal SNPs on the 1240k set is used.

## Pass criteria, fixed before any relatedness value was computed

- A. The decoded autosomal SNP count equals the AADR annotation exactly for all 35.
- B. With b = 0.2504, the pairs with 0.375 <= r < 0.75 are exactly the paper's 27 first-degree pairs.
- C. The median absolute difference in r from Supplementary Table 5 over all 595 pairs is 0.03 or less.

## How to rerun

With uv already installed, save the complete script below as `work/first-light/hazleton.py`, creating its parent folders first. Run this command from the bench root. The script header pins the direct packages and sets a cutoff date for the ones underneath:

```sh
uv run --managed-python --script work/first-light/hazleton.py
```

Resolved packages on the run (`uv export --script`):

```text
certifi==2026.11.20
charset-normalizer==3.5.3
contourpy==1.4.0
cycler==0.12.1
et-xmlfile==2.0.0
fonttools==4.69.1
idna==3.21
kiwisolver==1.5.1
matplotlib==3.11.2
networkx==3.7
numpy==2.5.5
openpyxl==3.1.5
packaging==26.4
pandas==3.1.2
pillow==13.0.0
pyparsing==3.3.3
python-dateutil==4.0.0
requests==2.34.2
tzdata==2026.6
urllib3==2.8.0
```

## Script

`work/first-light/hazleton.py`

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "numpy==2.5.5",
#     "pandas==3.1.2",
#     "openpyxl==3.1.5",
#     "networkx==3.7",
#     "matplotlib==3.11.2",
#     "requests==2.34.2",
# ]
#
# [tool.uv]
# exclude-newer = "2026-12-05T00:00:00Z"
# ///
"""First light: first-degree relatives in the Hazleton North tomb, from the AADR.

Published comparison: Fowler et al. 2022, Nature 601:584, Supplementary Table 5
(35 individuals, 595 pairs, 27 of them first degree), r = 2 - 2x/b with b = 0.2504.

Pass criteria, fixed before any relatedness value was computed here:
  A. every decoded autosomal SNP count equals the AADR annotation exactly (35/35);
  B. with the paper's b = 0.2504 and its cutoffs, the pairs with 0.375 <= r < 0.75
     are exactly the paper's 27 first-degree pairs;
  C. median |r(here) - r(paper)| over all 595 pairs is 0.03 or less.
"""
import hashlib
import itertools
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
import requests

DATA = Path("data/hazleton")
DATA.mkdir(parents=True, exist_ok=True)
OUT = Path("work/first-light")
OUT.mkdir(parents=True, exist_ok=True)

# AADR v66.p1, Harvard Dataverse doi:10.7910/DVN/FFIDCW, CC0
DV = "https://dataverse.harvard.edu/api/access/datafile/{}"
GENO_ID = 13994829  # v66.p1_1240K.aadr.patch.PUB.geno (7.1 GB, read by byte range only)
FILES = {
    "1240K.ind": (13994513, "19a434ac954bcd10dbb8dba1d1188a09"),
    "1240K.snp": (13994514, "50f66178fc81b8aa087cc4b135317e59"),
    "1240K.anno": (13994515, "a2db1ac16f0f3558ed66fb251e1d5c7d"),
}
SUPP = ("https://static-content.springer.com/esm/art%3A10.1038%2Fs41586-021-04241-4/"
        "MediaObjects/41586_2021_4241_MOESM4_ESM.xlsx")
B_PAPER = 0.2504
t0 = time.time()
session = requests.Session()


def fetch(url, path, md5=None):
    if not path.exists():
        with session.get(url, stream=True, timeout=600) as r:
            r.raise_for_status()
            with open(path, "wb") as fh:
                for chunk in r.iter_content(1 << 20):
                    fh.write(chunk)
    got = hashlib.md5(path.read_bytes()).hexdigest()
    if md5:
        assert got == md5, f"{path.name}: md5 {got} != {md5}"
    print(f"{path.name}: {path.stat().st_size} bytes, md5 {got}")


for name, (fid, md5) in FILES.items():
    fetch(DV.format(fid), DATA / name, md5)
fetch(SUPP, DATA / "fowler2022_tables.xlsx")

# --- who: the 35 individuals of the paper's Supplementary Table 1
st1 = pd.read_excel(DATA / "fowler2022_tables.xlsx", sheet_name="ST1 (by-sample information)", header=2)
st1 = st1[st1["Unique individual identifier from genetics"].astype(str).str.match(r"^I\d+$")]
people = {row["Unique individual identifier from genetics"]:
          str(row["Unique identifier (final)"]).split("(")[0] for _, row in st1.iterrows()}
assert len(people) == 35

# --- which representation: for each person, the AADR genetic ID with most autosomal 1240k SNPs
anno = pd.read_csv(DATA / "1240K.anno", sep="\t", dtype=str, quoting=3)
col_n = [c for c in anno.columns if "1240k snpset" in c][0]
col_gid, col_iid = anno.columns[0], anno.columns[2]
anno["n1240"] = pd.to_numeric(anno[col_n], errors="coerce")
chosen = {}
for iid in people:
    rows = anno[(anno[col_iid] == iid) & anno[col_gid].str.match(rf"^{iid}(\.(AG|TW))*$")]
    assert len(rows), iid
    chosen[iid] = rows.loc[rows["n1240"].idxmax()]

ind = [ln.split()[0] for ln in open(DATA / "1240K.ind")]
row_of = {g: i for i, g in enumerate(ind)}
chrom = np.array([int(ln.split()[1]) for ln in open(DATA / "1240K.snp")])
nsnp, nind = len(chrom), len(ind)
auto = chrom <= 22
rlen = max(48, -(-nsnp // 4))

head = session.get(DV.format(GENO_ID), headers={"Range": "bytes=0-47"}, timeout=120)
assert head.status_code == 206
tag, h_ind, h_snp = head.content.split()[:3]
assert tag == b"TGENO" and int(h_ind) == nind and int(h_snp) == nsnp
total = int(head.headers["Content-Range"].split("/")[1])
assert total == 48 + rlen * nind
print(f"geno: {tag.decode()} {nind} individuals x {nsnp} SNPs, {rlen} bytes per individual, file {total} bytes")


def genotypes(gid):
    path = DATA / f"{gid}.tgeno"
    if not path.exists():
        start = 48 + row_of[gid] * rlen
        r = session.get(DV.format(GENO_ID), headers={"Range": f"bytes={start}-{start + rlen - 1}"}, timeout=600)
        assert r.status_code == 206 and len(r.content) == rlen
        path.write_bytes(r.content)
    b = np.frombuffer(path.read_bytes(), dtype=np.uint8)
    g = np.stack([(b >> s) & 3 for s in (6, 4, 2, 0)], axis=1).ravel()[:nsnp]
    return g  # 0/1/2 = reference allele count, 3 = missing


geno, decode = {}, []
for iid, rec in chosen.items():
    gid = rec[col_gid]
    g = genotypes(gid)[auto]
    n = int((g != 3).sum())
    decode.append((people[iid], gid, n, int(rec["n1240"])))
    assert not (g == 1).any(), f"{gid} has heterozygous calls; expected pseudo-haploid"
    geno[people[iid]] = g
decode = pd.DataFrame(decode, columns=["person", "genetic_id", "decoded", "annotation"])
decode.to_csv(OUT / "decode_check.csv", index=False)
a_ok = int((decode.decoded == decode.annotation).sum())
print(f"A. decoded autosomal SNP count equals annotation for {a_ok}/35")

# --- pairwise mismatch rate and relatedness
rows = []
for p, q in itertools.combinations(sorted(geno), 2):
    both = (geno[p] != 3) & (geno[q] != 3)
    n = int(both.sum())
    x = float((geno[p][both] != geno[q][both]).mean())
    rows.append((p, q, n, x, 2 - 2 * x / B_PAPER))
mine = pd.DataFrame(rows, columns=["p", "q", "overlap", "mismatch", "r"])

st5 = pd.read_excel(DATA / "fowler2022_tables.xlsx", sheet_name="ST5 (Kinship analysis)", header=1)
st5 = st5[st5["Type of comparison"].astype(str).str.startswith("Within site (Hazleton")]
deg_col = [c for c in st5.columns if str(c).startswith("Degree of relationship:")][0]
pub = {frozenset((r["Individual 1"], r["Individual 2"])):
       (r["Number of overlapping SNPs (autosomes)"], r["Mismatch rate (autosomes)"],
        r["Relatedness coefficient r (autosomes)"], str(r[deg_col]),
        str(r["Degree of relationship according to tree in Fig. 1c"]))
       for _, r in st5.iterrows()}
assert len(pub) == 595
k = [pub[frozenset((r.p, r.q))] for r in mine.itertuples()]
mine["overlap_pub"], mine["mismatch_pub"], mine["r_pub"], mine["degree_pub"], mine["tree_pub"] = map(list, zip(*k))
mine.to_csv(OUT / "pairs.csv", index=False)

first_here = {frozenset((r.p, r.q)) for r in mine.itertuples() if 0.375 <= r.r < 0.75}
first_pub = {frozenset((r.p, r.q)) for r in mine.itertuples() if r.degree_pub == "1st degree"}
print(f"B. first-degree pairs: here {len(first_here)}, paper {len(first_pub)}, shared {len(first_here & first_pub)}")
for s in sorted(first_here ^ first_pub, key=sorted):
    r = mine[[frozenset((a, b)) == s for a, b in zip(mine.p, mine.q)]].iloc[0]
    print(f"   differs: {r.p}-{r.q} r here {r.r:.3f}, paper {r.r_pub:.3f} ({r.degree_pub}), overlap {r.overlap}")
d = (mine.r - mine.r_pub).abs()
print(f"C. median |dr| = {d.median():.4f}; mean {d.mean():.4f}; 95th percentile {d.quantile(.95):.4f}; "
      f"Pearson r {np.corrcoef(mine.r, mine.r_pub)[0, 1]:.4f}")
print(f"   median mismatch rate over all pairs: here {mine.mismatch.median():.4f}, paper {mine.mismatch_pub.median():.4f}")
print(f"   median SNP overlap: here {mine.overlap.median():.0f}, paper {mine.overlap_pub.median():.0f}")
f = mine[mine.degree_pub == "1st degree"]
print(f"   first-degree pairs: mean r here {f.r.mean():.3f}, paper {f.r_pub.mean():.3f}")

# --- which people hang together at first or second degree (descriptive, not a pass criterion)
for label, col, lo in (("here", "r", 0.1875), ("paper", "r_pub", 0.1875)):
    G = nx.Graph()
    G.add_nodes_from(geno)
    G.add_edges_from((r.p, r.q) for r in mine.itertuples() if lo <= getattr(r, col) < 0.75)
    comps = sorted(nx.connected_components(G), key=len, reverse=True)
    print(f"1st+2nd degree network ({label}): largest component {len(comps[0])} of 35; sizes {[len(c) for c in comps]}")

verdict = a_ok == 35 and first_here == first_pub and d.median() <= 0.03
print("VERDICT:", "pass" if verdict else "fail")

# --- figure
NAVY, GOLD, GREY = "#1c2545", "#d49a00", "#8a8f9c"
mpl.rcParams.update({
    "figure.figsize": (10, 5.6), "figure.dpi": 120, "savefig.dpi": 120,
    "figure.facecolor": "#fbf9f4", "axes.facecolor": "#fbf9f4", "savefig.facecolor": "#fbf9f4",
    "font.size": 13, "axes.titlesize": 15, "axes.labelsize": 13,
    "axes.edgecolor": NAVY, "axes.labelcolor": NAVY, "text.color": NAVY,
    "xtick.color": NAVY, "ytick.color": NAVY,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "lines.linewidth": 1.6,
})
fig, ax = plt.subplots()
lim = (min(mine.r.min(), mine.r_pub.min()) - 0.03, max(mine.r.max(), mine.r_pub.max()) + 0.03)
ax.plot(lim, lim, color=GOLD, label="equal to Fowler et al. 2022", zorder=1)
o = mine[mine.degree_pub != "1st degree"]
ax.scatter(o.r_pub, o.r, s=14, color=GREY, alpha=0.7, label=f"other pairs ({len(o)})", zorder=2)
ax.scatter(f.r_pub, f.r, s=34, color=NAVY, label=f"published first-degree pairs ({len(f)})", zorder=3)
for v in (0.375,):
    ax.axvline(v, color=GREY, lw=0.8, ls=":")
    ax.axhline(v, color=GREY, lw=0.8, ls=":")
ax.text(lim[1], 0.375, "first-degree cutoff 0.375 ", ha="right", va="bottom", fontsize=10, color=GREY)
ax.set_xlim(lim)
ax.set_ylim(lim)
ax.set_xlabel("relatedness coefficient r, published")
ax.set_ylabel("r computed from AADR v66.p1")
ax.set_title("Hazleton North: pairwise relatedness of 35 individuals, 595 pairs")
ax.legend(loc="upper left", frameon=False, fontsize=11)
fig.tight_layout()
fig.savefig(OUT / "hazleton.png")
print(f"wall clock {time.time() - t0:.1f} s")
```

## Output

```text
1240K.ind: 1017460 bytes, md5 19a434ac954bcd10dbb8dba1d1188a09
1240K.snp: 77679819 bytes, md5 50f66178fc81b8aa087cc4b135317e59
1240K.anno: 13443726 bytes, md5 a2db1ac16f0f3558ed66fb251e1d5c7d
fowler2022_tables.xlsx: 6419238 bytes, md5 623c8078e3e421a113ea6e447432c721
geno: TGENO 23089 individuals x 1233013 SNPs, 308254 bytes per individual, file 7117276654 bytes
A. decoded autosomal SNP count equals annotation for 35/35
B. first-degree pairs: here 27, paper 27, shared 27
C. median |dr| = 0.0035; mean 0.0051; 95th percentile 0.0156; Pearson r 0.9982
   median mismatch rate over all pairs: here 0.2497, paper 0.2494
   median SNP overlap: here 680777, paper 672407
   first-degree pairs: mean r here 0.488, paper 0.489
1st+2nd degree network (here): largest component 25 of 35; sizes [25, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
1st+2nd degree network (paper): largest component 25 of 35; sizes [25, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
VERDICT: pass
wall clock 55.7 s
```

## Reviewer source check, 2026-12-04

Opened the published supplementary workbook at the URL above and read the XML of sheet `ST5 (Kinship analysis)`. It contains 595 rows labelled "Within site (Hazleton North)", 27 labelled "1st degree". For example SP1m-SC2m has printed r = 0.54893216755113405 and degree "1st degree". This is a count of pair labels, distinct from the pedigree's count of people. The author-hosted manuscript at https://reich.hms.harvard.edu/sites/reich.hms.harvard.edu/files/inline-files/FowlerOlalde_Hazleton_Nature_MainManuscript_2021_0_0.pdf was also opened. The Nature HTML page and AADR landing page were blocked in this review; the current release status and removal warning were not independently confirmed.

The manuscript's Methods, "Biological kinship estimation" (PDF page 5), prints the unrelated-pair baseline as "Britain (0.2504; Supplementary Information Section 2.2)" and describes midpoint degree cutoffs. This verifies the baseline used here.

The recorded output meets all three criteria: 35/35 annotation checks, identical 27-pair sets and median difference 0.0035 below 0.03. All first-result quantities trace to the script, output or recorded 113-second end-to-end timing (2 minutes rounded up); the download total follows by adding the listed metadata and workbook sizes plus 35 genotype ranges and the header. The plot was inspected. The command does not lock Python's patch version or every transitive package to the listed resolution. READ is an optional later tool, not installed in this run.

## Reading the result

- The genotype calls come from a later AADR release than the paper's own data set, processed by the AADR team. Close agreement is expected; exact equality of r is not.
- r uses the paper's baseline b. No new baseline was estimated and no block jackknife uncertainty was computed, so this reproduces point values, not the paper's confidence in each relationship.
- Degrees come from r cutoffs only. Distinguishing parent from child or full sibling, and building the pedigree, needs ages at death, uniparental markers and X-chromosome sharing, which this run does not touch.
- The first-degree and second-degree network has the same component sizes from both sets of values. That line is descriptive, not a criterion.

## Wall-clock

113 s (2 minutes, rounded up) for the one command above on the laptop's internal SSD, with empty uv, Python and font caches: Python download, packages, data and analysis. About 109 MB of data was downloaded, plus Python and packages. No account, key or administrator access.

An earlier run of the same analysis on a slow external disk, with the environment already built, took 506 s. The numbers were identical.

## Other numbers quoted in the pack

Computed here on the same downloads after the first result. They are not compared with a publication and carry no pass criterion. Save as `work/menu/bioarchaeology_menu.py` and run `uv run --managed-python --script work/menu/bioarchaeology_menu.py` from the bench.

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "numpy==2.5.5",
#     "pandas==3.1.2",
# ]
#
# [tool.uv]
# exclude-newer = "2026-12-05T00:00:00Z"
# ///
"""Numbers the bioarchaeology pack quotes outside the first result. Run from the bench after it.
Reads only the metadata table and the 35 published Hazleton records already downloaded."""
import itertools
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path("data/hazleton")
anno = pd.read_csv(DATA / "1240K.anno", sep="\t", dtype=str, quoting=3)
per = anno.groupby(anno.columns[2]).size()
print(f"annotation rows {len(anno)}, individual IDs {per.size}, individuals with more than one genetic ID {(per > 1).sum()}")

snp = pd.read_csv(DATA / "1240K.snp", sep=r"\s+", header=None, names=["id", "chr", "cm", "bp", "ref", "alt"])
auto = (snp.chr <= 22).to_numpy()
transversion = auto & ~(snp.ref + snp.alt).isin(["CT", "TC", "AG", "GA"]).to_numpy()
decode = pd.read_csv("work/first-light/decode_check.csv")


def load(gid):
    b = np.frombuffer((DATA / f"{gid}.tgeno").read_bytes(), dtype=np.uint8)
    return np.stack([(b >> s) & 3 for s in (6, 4, 2, 0)], axis=1).ravel()[:len(snp)]


g = {r.person: load(r.genetic_id) for r in decode.itertuples()}
rows = []
for p, q in itertools.combinations(sorted(g), 2):
    both = transversion & (g[p] != 3) & (g[q] != 3)
    rows.append((p, q, (g[p][both] != g[q][both]).mean(), both.sum()))
t = pd.DataFrame(rows, columns=["p", "q", "x", "n"]).merge(pd.read_csv("work/first-light/pairs.csv"), on=["p", "q"])
b = 0.2504 * t.x.median() / t.mismatch.median()  # baseline rescaled by the ratio of all-pair medians
r = 2 - 2 * t.x / b
first = (r >= 0.375) & (r < 0.75)
published = t.degree_pub == "1st degree"
print(f"autosomal transversion SNPs {transversion.sum()}; median overlap {t.n.median():.0f}; rescaled b {b:.4f}")
print(f"first-degree pairs on transversions: {first.sum()}, shared with the paper {(first & published).sum()} of {published.sum()}")

j = snp.index[snp.id == "rs4988235"][0]
calls = pd.Series([int(v[j]) for v in g.values()])
print(f"rs4988235 ({snp.ref[j]}/{snp.alt[j]}): reference-allele calls {(calls == 2).sum()}, "
      f"alternate {(calls == 0).sum()}, missing {(calls == 3).sum()}")
```

Output:

```text
annotation rows 23089, individual IDs 21433, individuals with more than one genetic ID 1262
autosomal transversion SNPs 228560; median overlap 130735; rescaled b 0.2505
first-degree pairs on transversions: 27, shared with the paper 27 of 27
rs4988235 (G/A): reference-allele calls 31, alternate 0, missing 4
```

## Bench probe

### 2026-12-04: shared Python bench

The same probe covers the union of the four archaeology benches. Every advertised
Python package is imported, its installed version printed, and a small real call
made. Inputs are synthetic; no human-remains records are read. Requests constructs
a prepared GET request without sending it. This is a package call probe, not a
test of every archive's network access. Python and fonts were cached for the
recorded probe below; its timing does not replace the first-result cold timing.

Save as `bench_probe.py` at the run root, with an existing `logs/` folder. The shared
uv cache is the sibling `shared-uv-cache`; the managed Python and tool caches stay
inside this run root. The path expressions expand to absolute paths at execution.

Command, from the run root:

```sh
env UV_CACHE_DIR="$PWD/../shared-uv-cache" UV_PYTHON_INSTALL_DIR="$PWD/dev/uv-python" MPLCONFIGDIR="$PWD/work/mpl" XDG_CACHE_HOME="$PWD/work/cache" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --managed-python --script bench_probe.py > logs/rework-bench-probe.out 2> logs/rework-bench-probe.err
```

Full script:

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#   "numpy==2.5.5",
#   "pandas==3.1.2",
#   "openpyxl==3.1.5",
#   "networkx==3.7",
#   "matplotlib==3.11.2",
#   "requests==2.34.2",
#   "scikit-learn==1.9.1",
#   "rdata==1.1.0",
#   "scipy==1.18.1",
#   "pdfplumber==0.11.11",
#   "beautifulsoup4==4.15.0",
#   "lxml==6.2.1",
#   "pillow==13.0.0",
# ]
# [tool.uv]
# exclude-newer = "2026-12-05T00:00:00Z"
# ///
"""Small, synthetic calls for the union of the four archaeology benches.

Run from the folder containing this script. No human-remains records are read.
"""
import io
import platform
import time
import xml.etree.ElementTree as ET
from importlib.metadata import version
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import openpyxl
import pandas as pd
import pdfplumber
import rdata
import requests
import scipy.stats
from bs4 import BeautifulSoup
from lxml import etree
from PIL import Image
from sklearn.cluster import DBSCAN

t0 = time.monotonic()
out = Path("work/bench-probe")
out.mkdir(parents=True, exist_ok=True)
print(f"Python {platform.python_version()}, {platform.system()} {platform.machine()}")
for package in (
    "numpy", "pandas", "openpyxl", "networkx", "matplotlib", "requests",
    "scikit-learn", "rdata", "scipy", "pdfplumber", "beautifulsoup4", "lxml", "pillow",
):
    print(f"{package}=={version(package)}")

print("numpy: dot([1,2,3], [1,2,3]) =", int(np.dot([1, 2, 3], [1, 2, 3])))
frame = pd.DataFrame({"group": ["a", "a", "b"], "n": [2, 3, 7]})
print("pandas: grouped sums =", frame.groupby("group").n.sum().to_dict())

book = openpyxl.Workbook()
book.active.append(["sample", "value"])
book.active.append(["synthetic", 42])
book.save(out / "synthetic.xlsx")
read = openpyxl.load_workbook(out / "synthetic.xlsx", read_only=True)
print("openpyxl: saved/read cell B2 =", read.active["B2"].value)
read.close()

graph = nx.path_graph(4)
print("networkx: shortest path 0 to 3 =", nx.shortest_path(graph, 0, 3))
fig, ax = plt.subplots(figsize=(3, 2), dpi=100)
ax.plot([0, 1, 2], [0, 1, 4])
fig.savefig(out / "synthetic.png")
plt.close(fig)
with Image.open(out / "synthetic.png") as im:
    print("matplotlib: saved plot pixels =", im.size)

prepared = requests.Request("GET", "https://example.org/", params={"sample": "synthetic"}).prepare()
print("requests: prepared request =", prepared.method, prepared.url)
labels = DBSCAN(eps=0.3, min_samples=2).fit_predict([[0, 0], [0.1, 0], [5, 5]])
print("scikit-learn: DBSCAN labels =", labels.tolist())

rdata.write_rds(out / "synthetic.rds", np.array([1.0, 2.0, 3.0]))
vector = rdata.read_rds(out / "synthetic.rds")
print("rdata: saved/read RDS vector =", vector.tolist())
print("scipy: standard normal 97.5th percentile =", round(float(scipy.stats.norm.ppf(0.975)), 6))

image = Image.new("RGB", (16, 12), "white")
image.save(out / "synthetic.pdf", "PDF", resolution=72)
with pdfplumber.open(out / "synthetic.pdf") as pdf:
    print("pdfplumber: synthetic PDF pages =", len(pdf.pages), "size =", (pdf.pages[0].width, pdf.pages[0].height))
html = BeautifulSoup("<table><tr><td>42</td></tr></table>", "lxml")
print("beautifulsoup4: parsed table cell =", html.find("td").get_text())
root = etree.fromstring(b"<sample><value>42</value></sample>")
print("lxml: XPath value =", root.xpath("string(value)"))
buffer = io.BytesIO()
image.save(buffer, format="PNG")
buffer.seek(0)
with Image.open(buffer) as im:
    print("pillow: PNG round trip =", im.mode, im.size)
print("stdlib XML: parsed value =", ET.fromstring("<sample><value>42</value></sample>").findtext("value"))
print(f"probe wall clock {time.monotonic() - t0:.2f} s")
```

Output:

```text
Python 3.12.15, Darwin arm64
numpy==2.5.5
pandas==3.1.2
openpyxl==3.1.5
networkx==3.7
matplotlib==3.11.2
requests==2.34.2
scikit-learn==1.9.1
rdata==1.1.0
scipy==1.18.1
pdfplumber==0.11.11
beautifulsoup4==4.15.0
lxml==6.2.1
pillow==13.0.0
numpy: dot([1,2,3], [1,2,3]) = 14
pandas: grouped sums = {'a': 5, 'b': 7}
openpyxl: saved/read cell B2 = 42
networkx: shortest path 0 to 3 = [0, 1, 2, 3]
matplotlib: saved plot pixels = (300, 200)
requests: prepared request = GET https://example.org/?sample=synthetic
scikit-learn: DBSCAN labels = [0, 0, -1]
rdata: saved/read RDS vector = [1.0, 2.0, 3.0]
scipy: standard normal 97.5th percentile = 1.959964
pdfplumber: synthetic PDF pages = 1 size = (16.0, 12.0)
beautifulsoup4: parsed table cell = 42
lxml: XPath value = 42
pillow: PNG round trip = RGB (16, 12)
stdlib XML: parsed value = 42
probe wall clock 0.25 s
```

The shell command exited 0. uv used here reports
`uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)`.

## First-light detail moved from the pack, 2026-12-04

Retained verbatim from the reviewed pack; the shorter pack points here.

Find the first-degree relatives in the Hazleton North long cairn and compare with Fowler et al. 2022 (Nature 601: 584-587), who analysed 35 individuals and list 595 pairs in Supplementary Table 5, 27 of them first degree.

1. State the care points above. Run the receipt's script with `uv run --script` (its header pins the packages); put the same pins in `env/py` for later work.
2. It downloads the 1240K `.ind`, `.snp` and `.anno` files and the paper's supplementary spreadsheet and checks checksums.
3. For each of the 35, pick the AADR genetic ID with the most autosomal SNPs, then fetch only that person's record from the 7.1 GB genotype file with an HTTP range request.
4. Compute pairwise mismatch rates on autosomes and r = 1 - 2(x - b/2)/b with the paper's b = 0.2504.

Pass, stated before computing relatedness: decoded SNP counts equal the annotation for 35 of 35; pairs with 0.375 <= r < 0.75 are exactly the paper's 27 first-degree pairs; median absolute difference in r over all 595 pairs is 0.03 or less.

Result on 2026-12-04: 35 of 35; 27 pairs, the same 27; median difference 0.0035 (95th percentile 0.0156, correlation 0.998). About 109 MB downloaded.

Show the plot and the three criteria. Say that this reproduces point values with the paper's baseline, with no new uncertainty estimate, and that the 27 first-degree pairs are not the same count as the 27 people in the paper's pedigree. Script and output: `research/receipts/archaeology-bioarchaeology.md`.


## Public-source retry: aadr, 2026-12-04

One retry, using curl with a plain user agent and no login. Command from the run root:

```sh
curl -sL --max-time 45 -A 'Mozilla/5.0' -D logs/rework-aadr.headers -o logs/rework-aadr.html -w 'HTTP %{http_code}\nbytes %{size_download}\nurl %{url_effective}\n' 'https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/FFIDCW' > logs/rework-aadr.out
```

Output:

```text
HTTP 202
bytes 0
url https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/FFIDCW
```

The returned body was empty.

Title, licence and release terms could not be read from this response. The source-access gap remains open.

## Timing scope, rechecked 2026-12-04

The original Wall-clock section measures environment build, data and analysis from an empty folder; the shorter wall-clock line in the script output starts inside Python after environment setup. The displayed whole minutes round up the original end-to-end seconds. The warm bench probe and added runs do not replace that measurement.
