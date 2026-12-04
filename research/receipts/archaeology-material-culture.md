# Material culture: outline shape analysis receipt

Run on 2026-12-04, macOS arm64, Python 3.12.15, from an empty bench folder. Verdict: **partial** (9 of 9 published values agree after outlier removal was added following initial misses: PC1 46.74% against 54%, PC2 32.53% against 24%, PC4 2.82% against 4%).

## Published result

Matzig DN, Hussain ST, Riede F. 2021. "Design Space Constraints and the Cultural Taxonomy of European Final Palaeolithic Large Tanged Points: A Comparison of Typological, Landmark-Based and Whole-Outline Geometric Morphometric Approaches". Journal of Paleolithic Archaeology 4, 27. https://doi.org/10.1007/s41982-021-00097-2

Research compendium: https://doi.org/10.5281/zenodo.4560743 (file used: `yesdavid/designspace_culttax_article_2021-0.1.0.zip`, 3,357,128 bytes, MD5 `089eef3d6a8e8855b459915d4efcffd0`). Its outlines come from earlier work: Buchanan, Collard and O'Brien, American Antiquity 85, https://doi.org/10.1017/aaq.2019.89 (Goshen and Plainview points); Petřík and colleagues, Archaeological and Anthropological Sciences 10, https://doi.org/10.1007/s12520-016-0423-z (Moravian Bell Beaker arrowheads); and Nicolas 2016, Flèches de pouvoir (north-west European arrowheads), as cited in the compendium.

The article states these shares of shape variance from elliptic Fourier analysis and PCA of the three comparison sets: Goshen/Plainview PC1 61.3%, PC2 24.8%; Bell Beaker (n = 189) PC1 76%, PC5 3%, PC1 to PC5 95%; north-west European Late Neolithic and Early Bronze Age PC1 54%, PC2 24%, PC3 9%, PC4 4%.

## What was run here

A second code path. The authors worked in R with Momocs. Here the outlines are read from the compendium's RDS files with the `rdata` package, and normalisation, elliptic Fourier coefficients (Kuhl and Giardina 1982, https://doi.org/10.1016/0146-664x(82)90034-x), harmonic calibration and PCA are written out in NumPy following the conventions in the Momocs 1.3.0 source (https://cran.r-project.org/src/contrib/Archive/Momocs/Momocs_1.3.0.tar.gz). No R was executed.

## Pass criterion, fixed before any PCA was run

Every stated share of variance for these three sets is reproduced within 1 percentage point.

## What failed first

The first run missed the north-west European set badly (PC1 46.7% against 54%, PC2 32.5% against 24%). Reading the authors' script showed that it removes outliers with DBSCAN (eps 0.3, minimum 3 points) on the PC scores, keeps the main cluster, then recalibrates and refits before the reported analysis. With that step added (14 of 736 outlines removed, 722 left), all values agree. The criterion was not changed. Both sets of shares are printed below.

## How to rerun

With uv already installed, save the complete script below as `work/first-light/outlines.py`, creating its parent folders first. Run this command from the bench root. The script header pins the direct packages and sets a cutoff date for the ones underneath:

```sh
uv run --managed-python --script work/first-light/outlines.py
```

Resolved packages on the run (`uv export --script`):

```text
certifi==2026.11.20
charset-normalizer==3.5.3
cloudpickle==3.1.3
contourpy==1.4.0
cycler==0.12.1
fonttools==4.69.1
idna==3.21
joblib==1.6.0
kiwisolver==1.5.1
matplotlib==3.11.2
narwhals==2.30.0
numpy==2.5.5
packaging==26.4
pandas==3.1.2
pillow==13.0.0
pyparsing==3.3.3
python-dateutil==4.0.0
rdata==1.1.0
requests==2.34.2
scikit-learn==1.9.1
scipy==1.18.1
threadpoolctl==3.8.0
typing-extensions==4.16.0
tzdata==2026.6
urllib3==2.8.0
xarray==2026.12.0
```

## Script

`work/first-light/outlines.py`

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "numpy==2.5.5",
#     "pandas==3.1.2",
#     "scikit-learn==1.9.1",
#     "rdata==1.1.0",
#     "matplotlib==3.11.2",
#     "requests==2.34.2",
# ]
#
# [tool.uv]
# exclude-newer = "2026-12-05T00:00:00Z"
# ///
"""First light: outline shape analysis of three published arrowhead and point datasets.

Data and published numbers: Matzig, Hussain & Riede 2021, J. Paleolithic Archaeology 4, 27,
doi:10.1007/s41982-021-00097-2, with its research compendium on Zenodo (doi:10.5281/zenodo.4560743). The authors worked in
R with Momocs. This is a second code path: elliptic Fourier analysis (Kuhl & Giardina 1982)
written out in NumPy, following the conventions of Momocs 1.3.0.

Pass criterion, fixed before any PCA was run here: every share of variance the article states
for its own outline analysis of these three datasets is reproduced to within 1 percentage point
  Goshen/Plainview (Buchanan et al. 2020 points)   PC1 61.3, PC2 24.8
  Bell Beaker (Petrik et al. 2018), n = 189        PC1 76,  PC5 3,  PC1-5 95
  N.W. European LN/EBA (Nicolas 2016)              PC1 54,  PC2 24, PC3 9,  PC4 4
"""
import hashlib
import io
import time
import warnings
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rdata
import requests
from sklearn.cluster import DBSCAN

warnings.filterwarnings("ignore")  # rdata has no R class definitions for Momocs "Out"
t0 = time.time()
DATA = Path("data/matzig2021")
DATA.mkdir(parents=True, exist_ok=True)
OUT = Path("work/first-light")
OUT.mkdir(parents=True, exist_ok=True)
URL = ("https://zenodo.org/api/records/4560744/files/"
       "yesdavid/designspace_culttax_article_2021-0.1.0.zip/content")
zpath = DATA / "compendium-0.1.0.zip"
if not zpath.exists():
    r = requests.get(URL, timeout=600)
    r.raise_for_status()
    zpath.write_bytes(r.content)
print(f"compendium: {zpath.stat().st_size} bytes, md5 {hashlib.md5(zpath.read_bytes()).hexdigest()}")
z = zipfile.ZipFile(zpath)


def member(name):
    return z.read([n for n in z.namelist() if n.endswith("/1_data/" + name)][0])


def load_outlines(name):
    tmp = DATA / name
    tmp.write_bytes(member(name))
    obj = rdata.read_rds(tmp)
    coo = obj["coo"]
    items = coo.items() if isinstance(coo, dict) else enumerate(coo)
    return {str(k): np.asarray(v, dtype=float) for k, v in items}


def prepare(xy):
    """centre, scale to unit centroid size, start the contour at the top (Momocs 'up')."""
    xy = xy - xy.mean(axis=0)
    xy = xy / np.sqrt((xy ** 2).sum(axis=1).mean())
    xy = xy - xy.mean(axis=0)
    order = np.argsort(np.abs(xy[:, 0]), kind="stable")
    start = order[np.argmax(xy[order, 1] > 0)]
    return np.roll(xy, -start, axis=0)


def efourier(xy, nh):
    if np.array_equal(xy[0], xy[-1]):
        xy = xy[:-1]
    d = xy - np.roll(xy, 1, axis=0)
    dt = np.hypot(d[:, 0], d[:, 1])
    dt[dt < 1e-10] = 1e-10
    t1 = np.cumsum(dt)
    t0_ = np.concatenate(([0.0], t1[:-1]))
    T = dt.sum()
    i = np.arange(1, nh + 1)[:, None]
    k = T / (2 * np.pi ** 2 * i[:, 0] ** 2)
    c = np.cos(2 * np.pi * i * t1 / T) - np.cos(2 * np.pi * i * t0_ / T)
    s = np.sin(2 * np.pi * i * t1 / T) - np.sin(2 * np.pi * i * t0_ / T)
    ux, uy = d[:, 0] / dt, d[:, 1] / dt
    return k * (c @ ux), k * (s @ ux), k * (c @ uy), k * (s @ uy)


def harmonics_needed(shapes, threshold=99.9):
    """Momocs calibrate_harmonicpower_efourier: drop harmonic 1, median cumulative power."""
    nh = min(len(s) for s in shapes) // 2 - 1
    rows = []
    for s in shapes:
        a, b, c, d = efourier(s, nh)
        p = ((a * a + b * b + c * c + d * d) / 2)[1:]
        rows.append(np.cumsum(p) / p.sum() * 100)
    med = np.median(np.array(rows), axis=0)
    return int(np.argmax(med > threshold)) + 1 + 1


def analyse(shapes):
    shapes = [prepare(s) for s in shapes]
    nh = harmonics_needed(shapes)
    coe = np.array([np.concatenate(efourier(s, nh)) for s in shapes])
    coe[np.abs(coe) < 1e-12] = 0
    X = coe - coe.mean(axis=0)
    u, sv, vt = np.linalg.svd(X, full_matrices=False)
    share = 100 * sv ** 2 / np.sum(sv ** 2)
    return nh, share, u * sv


sets = {}
sets["Goshen / Plainview points"] = (load_outlines("outlines_combined_goshen_plainview.RDS"),
                                     {1: 61.3, 2: 24.8}, None)
sets["Moravian Bell Beaker arrowheads"] = (load_outlines("outlines_combined_petrik_2018.RDS"),
                                           {1: 76, 5: 3}, 95)
nic = load_outlines("outlines_combined_nicholas_2016.RDS")
cat = pd.read_csv(io.BytesIO(member("nicolas_fleches_2016_catalog_ids_with_coordinates.csv")))
drop = {"UK_60_XX_pseudo_no_10", "UK_15_XX_pseudo_no_4"}  # removed by the authors' script as fragments
ids = set(cat["ID"])
nic = {k: v for k, v in nic.items() if "-".join(k.split(".")[0].split("_")[:2]) in ids and k.split(".")[0] not in drop and k not in drop}
sets["N.W. European LN/EBA arrowheads"] = (nic, {1: 54, 2: 24, 3: 9, 4: 4}, None)

results, rows, ok = {}, [], True
for label, (outl, published, cum5) in sets.items():
    shapes = list(outl.values())
    nh, share, scores = analyse(shapes)
    if label.startswith("N.W."):
        # The authors' script 3 removes outliers before the analysis the article reports:
        # fpc::dbscan(PC scores, eps = 0.3, MinPts = 3), keep cluster 1, then calibrate and refit.
        lab = DBSCAN(eps=0.3, min_samples=3).fit(scores).labels_
        gone = [name for name, v in zip(outl, lab) if v != 0]
        print(f"{label}: before outlier removal n = {len(shapes)}, PC1-4 (%) "
              + " ".join(f"{v:.2f}" for v in share[:4]))
        print(f"   DBSCAN removes {len(gone)} outlines")
        Path(OUT / "nicolas_outliers.txt").write_text("\n".join(gone) + "\n")
        shapes = [s for s, v in zip(shapes, lab) if v == 0]
        nh, share, scores = analyse(shapes)
    n = len(shapes)
    results[label] = (share, published, n, nh)
    print(f"{label}: n = {n}, harmonics at 99.9% power = {nh}")
    print("   PC1-6 share (%):", " ".join(f"{v:.2f}" for v in share[:6]), f"| PC1-5 {share[:5].sum():.2f}")
    checks = [(f"PC{k}", share[k - 1], v) for k, v in published.items()]
    if cum5:
        checks.append(("PC1-5", share[:5].sum(), cum5))
    for name, here, pub in checks:
        good = abs(here - pub) <= 1.0
        ok &= good
        rows.append((label, n, name, round(float(here), 2), pub, good))
        print(f"   {name}: here {here:.2f}  published {pub}  {'agrees' if good else 'DIFFERS'}")
tab = pd.DataFrame(rows, columns=["dataset", "n", "quantity", "computed", "published", "within_1pt"])
tab.to_csv(OUT / "variance_shares.csv", index=False)
print(f"{tab.within_1pt.sum()} of {len(tab)} published shares reproduced within 1 point")
print("VERDICT:", "pass" if ok else "fail")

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
fig, axes = plt.subplots(1, 3, sharey=True)
short = ["Goshen / Plainview", "Moravian Bell Beaker", "NW Europe LN/EBA"]
for ax, name, (label, (share, published, n, nh)) in zip(axes, short, results.items()):
    k = np.arange(1, 6)
    ax.bar(k, share[:5], color=NAVY, width=0.65, label="computed here")
    ax.plot(list(published), list(published.values()), "o", ms=11, mfc="none", mec=GOLD, mew=2.4,
            label="published")
    ax.set_title(f"{name}\n{n} outlines", fontsize=12)
    ax.set_xticks(k)
    ax.set_xlabel("principal component")
axes[0].set_ylabel("share of shape variance (%)")
axes[0].set_ylim(0, 86)
axes[2].legend(frameon=False, loc="upper right", fontsize=11)
fig.suptitle("Elliptic Fourier shape analysis, recomputed against Matzig et al. 2021", fontsize=15)
fig.tight_layout()
fig.savefig(OUT / "outlines.png")
print(f"wall clock {time.time() - t0:.1f} s")
```

## Output

```text
compendium: 3357128 bytes, md5 089eef3d6a8e8855b459915d4efcffd0
Goshen / Plainview points: n = 156, harmonics at 99.9% power = 28
   PC1-6 share (%): 61.31 24.77 4.38 2.18 1.65 1.20 | PC1-5 94.28
   PC1: here 61.31  published 61.3  agrees
   PC2: here 24.77  published 24.8  agrees
Moravian Bell Beaker arrowheads: n = 189, harmonics at 99.9% power = 25
   PC1-6 share (%): 75.95 7.20 5.37 4.42 2.65 1.28 | PC1-5 95.60
   PC1: here 75.95  published 76  agrees
   PC5: here 2.65  published 3  agrees
   PC1-5: here 95.60  published 95  agrees
N.W. European LN/EBA arrowheads: before outlier removal n = 736, PC1-4 (%) 46.74 32.53 8.57 2.82
   DBSCAN removes 14 outlines
N.W. European LN/EBA arrowheads: n = 722, harmonics at 99.9% power = 19
   PC1-6 share (%): 53.75 23.66 8.98 4.11 2.51 1.44 | PC1-5 93.01
   PC1: here 53.75  published 54  agrees
   PC2: here 23.66  published 24  agrees
   PC3: here 8.98  published 9  agrees
   PC4: here 4.11  published 4  agrees
9 of 9 published shares reproduced within 1 point
VERDICT: pass
wall clock 10.2 s
```

## Reviewer source check, 2026-12-04

Opened the article at https://link.springer.com/article/10.1007/s41982-021-00097-2. The Buchanan results section prints "PC1 = 61.3%" and "PC2 = 24.8%". The Petřík methods/results sections give 189 outlines, 95% in the first five PCs, 76% for PC1 and 3% for PC5. The Nicolas results section gives 54%, 24%, 9% and 4%. All nine comparison values were found. The recorded output supports the final agreement, but adding outlier removal after the miss makes the review outcome partial under PACKS.md. The script and historical output remain unchanged.

The plot was inspected. The compendium record returned HTTP 403 in this review; its licence and downloadable archive were not independently verified. Momocs and outlineR are optional later tools, not installed R packages in this Python run. The full resolved versions are listed, but the command selects Python 3.12.* and does not lock every transitive version to the listed resolution.

## Reading the result

- Agreement of variance shares shows the outline handling and mathematics match. It does not test the article's taxonomic conclusions about Final Palaeolithic large tanged points, which were not rerun.
- Several published values are whole numbers, so a 1-point tolerance is the honest limit for them.
- The result depends on the outlier step. A different threshold gives a different PC1; the shares before removal are in the output.

## Wall-clock

123 s (3 minutes, rounded up) for the one command above on the laptop's internal SSD, with empty uv, Python and font caches: Python download, packages, data and analysis. About 3.4 MB of data, plus Python and packages. No account, key or administrator access. The compendium's code is under the MIT licence; read the Zenodo record for the terms on the data before redistributing outlines.

## Other numbers quoted in the pack

Computed here on the same downloads after the first result. They are not compared with a publication and carry no pass criterion. Save as `work/menu/material-culture_menu.py` and run `uv run --managed-python --script work/menu/material-culture_menu.py` from the bench.

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "numpy==2.5.5",
#     "pandas==3.1.2",
#     "scikit-learn==1.9.1",
#     "rdata==1.1.0",
#     "matplotlib==3.11.2",
#     "requests==2.34.2",
# ]
#
# [tool.uv]
# exclude-newer = "2026-12-05T00:00:00Z"
# ///
"""Numbers the material-culture pack quotes outside the first result. Run from the bench after it."""
import contextlib
import io
import runpy

import requests
from sklearn.cluster import DBSCAN

with contextlib.redirect_stdout(io.StringIO()):
    first = runpy.run_path("work/first-light/outlines.py")
shapes = list(first["nic"].values())
_, _, scores = first["analyse"](shapes)
print(f"north-west European set before outlier removal: {len(shapes)} outlines")
for eps in (0.2, 0.25, 0.3, 0.35, 0.4):
    labels = DBSCAN(eps=eps, min_samples=3).fit(scores).labels_
    kept = [s for s, v in zip(shapes, labels) if v == 0]
    _, share, _ = first["analyse"](kept)
    print(f"eps {eps}: kept {len(kept)}, PC1-4 (%) " + " ".join(f"{v:.1f}" for v in share[:4]))

query = ("SELECT (COUNT(*) AS ?n) WHERE { ?s <http://www.cidoc-crm.org/cidoc-crm/P32_used_general_technique> "
         "<https://kerameikos.org/id/red_figure> }")
r = requests.get("https://kerameikos.org/query", params={"query": query, "output": "json"},
                 headers={"Accept": "application/sparql-results+json"}, timeout=120)
r.raise_for_status()
print("Kerameikos, statements with red figure as general technique (live query):",
      r.json()["results"]["bindings"][0]["n"]["value"])
```

Output:

```text
north-west European set before outlier removal: 736 outlines
eps 0.2: kept 720, PC1-4 (%) 53.9 23.8 8.7 4.1
eps 0.25: kept 722, PC1-4 (%) 53.8 23.7 9.0 4.1
eps 0.3: kept 722, PC1-4 (%) 53.8 23.7 9.0 4.1
eps 0.35: kept 722, PC1-4 (%) 53.8 23.7 9.0 4.1
eps 0.4: kept 723, PC1-4 (%) 53.3 24.1 9.0 4.1
Kerameikos, statements with red figure as general technique (live query): 3566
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

## Public-source retry: zenodo-compendium, 2026-12-04

One retry, using curl with a plain user agent and no login. Command from the run root:

```sh
curl -sL --max-time 45 -A 'Mozilla/5.0' -D logs/rework-zenodo-compendium.headers -o logs/rework-zenodo-compendium.json -w 'HTTP %{http_code}\nbytes %{size_download}\nurl %{url_effective}\n' 'https://zenodo.org/api/records/4560744' > logs/rework-zenodo-compendium.out
```

Output:

```text
HTTP 403
bytes 763
url https://zenodo.org/api/records/4560744
```

Returned body:

```html
<html>
          <head><title>403 Forbidden</title></head>
          <body style="max-width: 600px; margin: 40px auto; padding: 0 20px; line-height: 1.6;">
          <h1>403 Forbidden</h1>
          <hr>
          <p>Access to this resource has been restricted due to unusual traffic from your network.</p>
          <p>If you believe this is a mistake, please <a href="/support?ref=c21fbfb177e582bd66f75d5cf9d5a10f&category=problem-report">contact our support line</a> and we will look into your request.</p>
          <p>
          <strong>Reference:</strong> <code>c21fbfb177e582bd66f75d5cf9d5a10f</code><br>
          <strong>Timestamp:</strong> <code>2026-12-04T11:44:18+01:00</code><br>
          </p>
          </body>
          </html>
```

Title, licence and release terms could not be read from this response. The source-access gap remains open.

## Timing scope, rechecked 2026-12-04

The original Wall-clock section measures environment build, data and analysis from an empty folder; the shorter wall-clock line in the script output starts inside Python after environment setup. The displayed whole minutes round up the original end-to-end seconds. The warm bench probe and added runs do not replace that measurement.

## Optional R tooling, 2026-12-04

Momocs and outlineR remain explicitly in Deeper, with their requirements stated in both the pack and the page: a separate R environment, installed dependencies and a pinned version imported and called before use. Neither package was installed or called in this rework, and neither is advertised as part of the Python bench. The starter's outline asks take supplied outlines and use NumPy, scikit-learn and rdata; image extraction is later setup. The historical statement that the first-result run did not execute R remains true.
