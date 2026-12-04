# Excavation and field recording: Elephantine seal register receipt

Run on 2026-12-04, macOS 26.2 arm64, Python 3.12.15, uv 0.13.1, from an empty bench folder with an empty uv cache. Verdict: **pass**.

## Published result

Consola, K. M. "Recently Excavated Seal Impressions of the Middle Kingdom from Elephantine". Journal of the American Research Center in Egypt 61(1): 13-32. https://doi.org/10.5913/jarce.61.2025.a001. Abstract page opened at https://lockwoodonlinejournals.com/index.php/jarce/article/view/3002 (published online 12 November 2025). The English abstract says the article "analyzes a corpus of 372 seal impressions". The article itself is paywalled and was not read. The same page carries an Arabic abstract that gives 273; this receipt compares with the English figure and records the other one.

Data: the publicly accessible iDAI.field publication project `elephantine-v1`, which describes itself as the dataset for that article (German Archaeological Institute), read through https://field.idai.world/api/documents/. An open-data licence has not been verified, so ask the institute before redistributing the records.

## What was run here

The script downloads the publication index (6,275 records), then every context record and every seal-impression record one by one (2,014 requests, 8 at a time), because the index carries only some of each record's relations. It reconciles the register with the abstract, then checks the stratigraphic relations. No images are downloaded.

## Pass criterion

The publicly accessible register holds exactly 372 seal-impression records, and each has exactly one "lies within" link that resolves to a recorded context. The count of 372 had already been seen while exploring the data, so this is a reconciliation, not a blind prediction. The stratigraphic checks have no published counterpart and are not part of the verdict.

## Result

372 records against 372. No duplicate find identifiers, one resolving context link on each. **Pass.**

Things the records show that the one-line total does not:

- The `amount` field sums to 554 over 370 records; 2 records have none. Records and the amount field are different counts.
- With "same as" units merged, 10 groups of contexts form cycles (45 units). Without the merge, 8 groups (31 units). 7 pairs are recorded in both directions.
- 17 relations run against the order of the stratum letters that 199 others follow.
- 23 of 368 records have a typed ward class that is not among their linked types.

These are queries for the excavators. A recording convention may explain any of them.

## Timing

Empty folder to result: 365 s (install 15 s, run 350 s, of which 293 s fetching records). An earlier cold run with an earlier version of the script took 319 s. Both fetched the same 2,014 full records (identical SHA-256 of the sorted records).

## How to rerun

From an empty bench folder holding the script below as `work/first-light/register_and_matrix.py`:

```sh
uv run --managed-python --script work/first-light/register_and_matrix.py
```


## Bench probe

2026-12-04 rework. One shared superset environment qualifies the four archaeology benches. Every package named in this pack was imported and called; none was removed. The xlrd call reads the original File S1.xls from the environmental bench; keep that relative input or supply that published workbook at the stated path. All caches stay inside the run folder.

Command, from the shared bench root:

```sh
env UV_CACHE_DIR="$PWD/uv-cache" UV_PYTHON_INSTALL_DIR="$PWD/uv-python" MPLCONFIGDIR="$PWD/mpl" XDG_CACHE_HOME="$PWD/cache" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --managed-python --script bench_probe.py > logs/rework-bench-probe.log 2> logs/rework-bench-install.log
```

Script (`bench_probe.py`):

```python
# /// script
# requires-python = "==3.12.15"
# dependencies = ["networkx==3.7", "matplotlib==3.11.2", "numpy==2.5.5",
# "scipy==1.18.1", "pillow==13.0.0", "pyproj==3.8.0", "rasterio==1.5.2",
# "openpyxl==3.1.5", "xlrd==2.0.2", "pandas==3.1.2", "iosacal==0.7.0"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Shared bench qualification for field, landscape, chronology and environmental."""
import importlib.metadata as md
import pathlib
import platform
import subprocess

import networkx as nx
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np
from scipy import stats
from PIL import Image
from pyproj import Transformer
import rasterio
from rasterio.io import MemoryFile
from rasterio.transform import from_origin
import openpyxl
import xlrd
import pandas as pd
from iosacal import R

out = pathlib.Path("work/rework")
out.mkdir(parents=True, exist_ok=True)
print("Python", platform.python_version(), platform.system(), platform.machine())
print(subprocess.check_output(["uv", "--version"], text=True).strip())
for name in ["networkx", "matplotlib", "numpy", "scipy", "pillow", "pyproj",
             "rasterio", "openpyxl", "xlrd", "pandas", "iosacal"]:
    print(name, md.version(name))
g = nx.DiGraph([(1, 2), (2, 3), (1, 3)])
print("networkx reduced edges", sorted(nx.transitive_reduction(g).edges()))
print("numpy mean", np.mean([1., 2., 3.]))
print("scipy Mann-Whitney", stats.mannwhitneyu([1, 2, 3], [4, 5, 6]).pvalue)
fig, ax = plt.subplots()
ax.plot([1, 2, 3], [1, 4, 9])
fig.savefig(out / "bench_probe.png")
plt.close(fig)
with Image.open(out / "bench_probe.png") as im:
    print("matplotlib figure read by pillow", im.size, im.mode)
print("pyproj origin", Transformer.from_crs(4326, 3857, always_xy=True).transform(0, 0))
with MemoryFile() as mem:
    with mem.open(driver="GTiff", width=2, height=2, count=1, dtype="float32",
                  crs="EPSG:26915", transform=from_origin(100, 200, 1, 1)) as dst:
        dst.write(np.array([[1, 2], [3, 4]], dtype="float32"), 1)
    with mem.open() as src:
        print("rasterio mean", src.read(1).mean(), "CRS", src.crs)
wb = openpyxl.Workbook()
wb.active.append(["count", 372])
wb.save(out / "bench_probe.xlsx")
print("openpyxl roundtrip", openpyxl.load_workbook(out / "bench_probe.xlsx").active["B1"].value)
book = xlrd.open_workbook("bench-environmental/data/arbuckle2014/FileS1.xls")
print("xlrd sheet", book.sheet_by_name("Table A NISP").name)
print("pandas grouped sum", pd.DataFrame({"phase": ["A", "A", "B"], "n": [2, 3, 4]}).groupby("phase").n.sum().to_dict())
print("iosacal IntCal20 TEST-1 1000 +/- 30 BP", [(int(i.from_year), int(i.to_year), round(float(i.conf_perc), 3)) for i in R(1000, 30, "TEST-1").calibrate("intcal20").intervals[95]])
print("all bench calls completed")
```

Standard output:

```text
Python 3.12.15 Darwin arm64
uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
networkx 3.7
matplotlib 3.11.2
numpy 2.5.5
scipy 1.18.1
pillow 13.0.0
pyproj 3.8.0
rasterio 1.5.2
openpyxl 3.1.5
xlrd 2.0.2
pandas 3.1.2
iosacal 0.7.0
networkx reduced edges [(1, 2), (2, 3)]
numpy mean 2.0
scipy Mann-Whitney 0.1
matplotlib figure read by pillow (640, 480) RGBA
pyproj origin (0.0, 0.0)
rasterio mean 2.5 CRS EPSG:26915
openpyxl roundtrip 372
xlrd sheet Table A NISP
pandas grouped sum {'A': 5, 'B': 4}
iosacal IntCal20 TEST-1 1000 +/- 30 BP [(956, 901, 0.564), (869, 797, 0.389)]
all bench calls completed
```

Installation output:

```text
Downloading networkx (2.0MiB)
Downloading rasterio (22.4MiB)
Downloading pandas (10.7MiB)
Downloading scipy (19.5MiB)
Downloading numpy (5.3MiB)
Downloading fonttools (3.6MiB)
Downloading pyproj (4.8MiB)
Downloading pillow (4.6MiB)
Downloading matplotlib (8.9MiB)
 Downloaded networkx
 Downloaded fonttools
 Downloaded pillow
 Downloaded pyproj
 Downloaded numpy
 Downloaded matplotlib
 Downloaded pandas
 Downloaded scipy
 Downloaded rasterio
Installed 24 packages in 198ms
```


The script header pins the direct packages and sets a cutoff date for the rest. The versions resolved are listed at the top of the output. The script's comment includes `--locked`, but no lockfile is included in this receipt; the command above omits it.

## Second-agent review, 2026-12-04

The publisher abstract was opened independently. Its English count is 372 and its Arabic count is 273. The citation gives online publication on 12 November 2025, while the linked issue is labelled 2026; retain that distinction. The full article requires payment and was not read.

The project API record was opened and its fields inspected. It contains no licence field or reuse grant. The public application's JavaScript supports a project-level `license` field but supplies no general data licence in the inspected text. The software repository's licence is not a grant for this dataset. The open-data requirement remains unverified and needs the lead's decision before this is presented as an open-data example. Matching totals alone do not establish item-by-item identity with the article's corpus.

All numbers in the pack's First light section and the page's firstLight block trace to the recorded output or the publisher metadata. Six minutes rounds the recorded 365 seconds. Both numerical criteria pass; this is a known-count reconciliation. The plot was inspected. No analysis was rerun. All Sources and page bench/data URLs were opened; NetworkX's root is an HTML redirect to its working official `/en/` page. No personal paths occur in this receipt.

The first-light dependency-resolution output is complete; the later probe has direct pins but no resolved dependency log. The full scripts are present. The lockfile used by the author is absent, so exact transitive resolution cannot be guaranteed by the supplied rerun command.

## Recorded first-light script

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = ["matplotlib==3.11.2", "networkx==3.7"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""First light, excavation records: reconcile a published finds corpus with its
open field database, then test the stratigraphic relations behind it.

Dataset: iDAI.field publication "elephantine-v1" (German Archaeological
Institute, Realities of Life project), supplementary to K. M. Consola,
JARCE 61 (2025), https://doi.org/10.5913/jarce.61.2025.a001
Run from the bench root:
    uv run --managed-python --locked --script work/first-light/register_and_matrix.py

Pass criterion: the open register holds exactly as many seal-impression records
as the article's English abstract states (372), and every one of them has
exactly one "lies within" link that resolves to a recorded context.
The stratigraphic checks have no published counterpart; they are queries for
the people who dug.
"""
import collections
import concurrent.futures as cf
import datetime
import hashlib
import json
import pathlib
import re
import time
import urllib.parse
import urllib.request

import matplotlib as mpl
import networkx as nx

mpl.use("Agg")
import matplotlib.pyplot as plt

BASE = "https://field.idai.world/api/documents/"
PROJECT = "elephantine-v1"
PUBLISHED = 372  # "a corpus of 372 seal impressions", abstract of the article
DATA = pathlib.Path("data") / PROJECT
OUT = pathlib.Path("work/first-light")
DATA.mkdir(parents=True, exist_ok=True)


def get(url):
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "research-bench"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2 * (attempt + 1))


# ---------------------------------------------------------------- retrieve
t0 = time.time()
cache = DATA / "records.json"
if cache.exists():
    blob = json.loads(cache.read_text())
else:
    idx = get(BASE + "?" + urllib.parse.urlencode({"q": "project:" + PROJECT, "size": 9500}))
    assert idx["size"] == len(idx["documents"]), "index truncated"
    wanted = [d["resource"]["id"] for d in idx["documents"]
              if d["resource"]["category"]["name"] in ("Feature", "Elephantine:Seal")]
    with cf.ThreadPoolExecutor(max_workers=8) as ex:
        full = list(ex.map(lambda i: get(BASE + i)["resource"], wanted))
    blob = {"retrieved": datetime.date.today().isoformat(),
            "index": [d["resource"] for d in idx["documents"]], "full": full}
    cache.write_text(json.dumps(blob, ensure_ascii=False))
print("retrieved", blob["retrieved"], "| fetch seconds", round(time.time() - t0))
index, full = blob["index"], blob["full"]
canon = json.dumps(sorted(full, key=lambda r: r["id"]), sort_keys=True, ensure_ascii=False)
print("sha256 of the", len(full), "full records, sorted by id:", hashlib.sha256(canon.encode()).hexdigest())
cats = collections.Counter(r["category"]["name"] for r in index)
print("records in publication:", len(index))
print("by category:", dict(cats.most_common(6)))


def fields(r):
    return {f["name"]: f.get("value") for g in r.get("groups", []) for f in g.get("fields", [])}


def text(v):
    if isinstance(v, dict):
        return v.get("unspecifiedLanguage") or v.get("en") or v.get("value", {}).get("name")
    return v


def targets(r, name):
    return [t["resource"] for t in r.get("relations", {}).get(name, [])]


units = {r["id"]: r for r in full if r["category"]["name"] == "Feature"}
seals = [r for r in full if r["category"]["name"] == "Elephantine:Seal"]
F = {i: fields(r) for i, r in units.items()}
ident = {i: r["identifier"] for i, r in units.items()}

# ---------------------------------------------------------------- register
print("\n== finds register against the publication")
print("seal-impression records:", len(seals), "| abstract:", PUBLISHED)
dup = [k for k, n in collections.Counter(s["identifier"] for s in seals).items() if n > 1]
print("duplicate find identifiers:", len(dup))
links = collections.Counter(len(targets(s, "liesWithin")) for s in seals)
unresolved = [s["identifier"] for s in seals
              if any(t["id"] not in units for t in targets(s, "liesWithin"))]
print("liesWithin links per record:", dict(links), "| unresolved targets:", len(unresolved))
prefix_bad = [s["identifier"] for s in seals
              if not s["identifier"].startswith(targets(s, "liesWithin")[0]["identifier"] + "-")]
print("find numbers not prefixed by their context number:", len(prefix_bad), prefix_bad[:6])
amounts = [fields(s).get("amount") for s in seals]
print("sum of the 'amount' field:", sum(int(a) for a in amounts if a is not None),
      "| records with no amount:", sum(a is None for a in amounts))
ward_bad, ward_checked = [], 0
for s in seals:
    w = text(fields(s).get("elephantine:sealWardClass"))
    linked = [t["identifier"] for t in targets(s, "isInstanceOf")]
    if w and linked:
        ward_checked += 1
        parts = [p.strip() for p in w.split(";") if p.strip()]  # several classes share one cell
        if any(p not in linked for p in parts):
            ward_bad.append((s["identifier"], w, linked))
print("records with both a typed class field and type links:", ward_checked,
      "| a typed class missing from the links:", len(ward_bad))
for row in ward_bad[:5]:
    print("   ", row)
holder = [targets(s, "liesWithin")[0]["id"] for s in seals]
per_unit = collections.Counter(holder)
print("contexts holding seals:", len(per_unit),
      "| richest:", [(ident[i], n) for i, n in per_unit.most_common(3)])
house = collections.Counter(text(F[h].get("elephantine:architectUnitNumber")
                                 or F[h].get("watfa:architectUnitNumber")) or "not recorded"
                            for h in holder)
print("records by building unit of their context:", dict(house.most_common()))
period = collections.Counter(
    (F[h].get("period") or {}).get("value", {}).get("name", "not recorded") for h in holder)
print("records by period of their context:", dict(period.most_common()))
back = collections.Counter()
for s in seals:
    for b in fields(s).get("elephantine:sealBackType") or []:
        back[b["label"]["en"]] += 1
print("back types (a record may carry more than one):", dict(back.most_common(8)))

# ---------------------------------------------------------------- stratigraphy
print("\n== stratigraphic relations")
said = collections.defaultdict(set)  # (later, earlier) -> sides that recorded it
dangling = 0
same, contemporary = [], set()
for i, r in units.items():
    for name, later_is_self in (("isAbove", True), ("isBelow", False),
                                ("cuts", True), ("isCutBy", False)):
        for t in targets(r, name):
            if t["id"] not in units:
                dangling += 1
                continue
            pair = (i, t["id"]) if later_is_self else (t["id"], i)
            said[pair].add(name)
    for t in targets(r, "isSameAs"):
        same.append((i, t["id"]))
    for t in targets(r, "isContemporaryWith"):
        contemporary.add(frozenset((i, t["id"])))
print("stratigraphic units:", len(units), "| directed later/earlier pairs:", len(said),
      "| links to records outside the download:", dangling)
one_sided = []
for (a, b), sides in said.items():
    ab = ("isAbove" in sides, "isBelow" in sides)
    cu = ("cuts" in sides, "isCutBy" in sides)
    if ab[0] != ab[1] or cu[0] != cu[1]:
        one_sided.append((ident[a], ident[b], sorted(sides)))
print("pairs recorded on one unit but not mirrored on the other:", len(one_sided))
for row in sorted(one_sided)[:8]:
    print("   later", row[0], "earlier", row[1], "recorded as", row[2])
both_ways = sorted({tuple(sorted((ident[a], ident[b]))) for a, b in said if (b, a) in said})
print("pairs recorded in both directions (A over B and B over A):", len(both_ways), both_ways[:8])

# merge "same as" units, as a Harris matrix does
uf = nx.utils.UnionFind(units)
for a, b in same:
    if b in units:
        uf.union(a, b)
rep, members = {}, {}
for group in uf.to_sets():
    head = min(group, key=lambda i: (ident[i], i))  # a stable name for the merged box
    members[head] = sorted(ident[i] for i in group)
    rep.update({i: head for i in group})
G = nx.DiGraph()
G.add_nodes_from(sorted(members, key=lambda i: (ident[i], i)))
self_loops = []
for a, b in sorted(said, key=lambda p: (ident[p[0]], ident[p[1]])):
    if rep[a] == rep[b]:
        self_loops.append((ident[a], ident[b]))
    else:
        G.add_edge(rep[a], rep[b])
print("units after merging 'same as':", G.number_of_nodes(), "| relations:", G.number_of_edges())
print("units recorded both as the same and as one over the other:", len(self_loops), self_loops[:6])
loops = [c for c in nx.strongly_connected_components(G) if len(c) > 1]
print("cycles (strongly connected groups):", len(loops), "| units caught:", sum(map(len, loops)))
for c in sorted(loops, key=lambda c: (len(c), min(ident[n] for n in c)))[:6]:
    names = sorted("=".join(members[n]) for n in c)
    print("   ", len(c), names[:10])
    if len(c) <= 8:
        sub = G.subgraph(c)
        print("      relations:", sorted(ident[a] + " over " + ident[b] for a, b in sub.edges()))
C = nx.condensation(G)
R = nx.transitive_reduction(C)
print("after collapsing each cycle to one box:", C.number_of_nodes(), "boxes,",
      C.number_of_edges(), "relations;", R.number_of_edges(), "survive transitive reduction;",
      C.number_of_edges() - R.number_of_edges(), "are already implied")
isolated = [n for n in G if G.degree(n) == 0]
print("units with no above/below/cut relation:", len(isolated))
comps = sorted(map(len, nx.weakly_connected_components(G)), reverse=True)
print("connected sequences (size > 1):", sum(c > 1 for c in comps), "| largest:", comps[:3])
print("longest chain of successive boxes:", nx.dag_longest_path_length(R) + 1)
print("'contemporary with' pairs (not used for ordering):", len(contemporary))

letters = {}
for i in units:
    v = (text(F[i].get("watfa:stratum")) or "").strip()
    if re.fullmatch(r"[A-Z]\d?", v):
        letters[i] = v[0]
cmp = collections.Counter()
odd = []
for a, b in said:
    if a in letters and b in letters:
        k = "same letter" if letters[a] == letters[b] else (
            "upper unit has earlier letter" if letters[a] < letters[b] else
            "upper unit has later letter")
        cmp[k] += 1
        if k == "upper unit has later letter":
            odd.append((ident[a], text(F[a]["watfa:stratum"]), ident[b], text(F[b]["watfa:stratum"])))
print("stratum letters across relations:", dict(cmp))
for row in sorted(odd)[:8]:
    print("    upper %s (stratum %s) over %s (stratum %s)" % row)

(OUT / "queries.json").write_text(json.dumps(
    {"one_sided": sorted(one_sided), "both_ways": both_ways, "same_and_over": self_loops,
     "cycles": sorted(sorted("=".join(members[n]) for n in c) for c in loops),
     "letter_order": sorted(odd),
     "ward_field_vs_link": ward_bad, "find_prefix": prefix_bad}, indent=1, ensure_ascii=False))

# ---------------------------------------------------------------- verdict
ok = len(seals) == PUBLISHED and links == {1: PUBLISHED} and not unresolved
print("\nverdict:", "PASS" if ok else "FAIL")

# ---------------------------------------------------------------- figure
NAVY, GOLD, GREY = "#1c2545", "#d49a00", "#8a8f9c"
mpl.rcParams.update({
    "figure.figsize": (10, 5.6), "figure.dpi": 120, "savefig.dpi": 120,
    "figure.facecolor": "#fbf9f4", "axes.facecolor": "#fbf9f4", "savefig.facecolor": "#fbf9f4",
    "font.size": 13, "axes.titlesize": 15, "axes.labelsize": 13,
    "axes.edgecolor": "#1c2545", "axes.labelcolor": "#1c2545", "text.color": "#1c2545",
    "xtick.color": "#1c2545", "ytick.color": "#1c2545",
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "lines.linewidth": 1.6,
})
fig = plt.figure()
ax = fig.add_axes([0.085, 0.12, 0.27, 0.70])
top = house.most_common(3)
rest = len(seals) - sum(n for _, n in top)
bars = [(k if k not in ("---", "--") else "unit blank", n) for k, n in top] + [("other", rest)]
bottom = 0
for j, (k, n) in enumerate(bars):
    ax.bar(0, n, bottom=bottom, width=0.6, color=NAVY if j % 2 == 0 else GREY)
    if n > 14:
        ax.text(0, bottom + n / 2, f"{k}: {n}", ha="center", va="center", color="#fbf9f4", fontsize=11)
    bottom += n
ax.axhline(PUBLISHED, color=GOLD, lw=2.2, label=f"article abstract: {PUBLISHED}")
ax.set_xlim(-0.6, 0.6)
ax.set_xticks([0], [f"records: {len(seals)}"])
ax.set_ylim(0, 450)
ax.set_ylabel("seal impression records")
ax.legend(frameon=False, loc="upper center", fontsize=11)

# Harris matrix around the context with most seal records (two steps each way)
focus = C.graph["mapping"][rep[per_unit.most_common(1)[0][0]]]
up = {n for n, d in nx.single_source_shortest_path_length(R.reverse(copy=False), focus, 2).items()}
down = {n for n, d in nx.single_source_shortest_path_length(R, focus, 2).items()}
H = R.subgraph(up | down)
layer = {}
for n in nx.topological_sort(H):
    layer[n] = max([layer[p] + 1 for p in H.predecessors(n)], default=0)
rows = collections.defaultdict(list)
for n, l in layer.items():
    rows[l].append(n)
pos = {}
for l in sorted(rows):
    order = sorted(rows[l], key=lambda n: (
        sum(pos[p][0] for p in H.predecessors(n)) / max(1, H.in_degree(n)),
        min(ident[u] for u in C.nodes[n]["members"])))
    for k, n in enumerate(order):
        pos[n] = ((k + 0.5) / len(order), -l)
ax2 = fig.add_axes([0.40, 0.04, 0.59, 0.80])
ax2.axis("off")
for a, b in H.edges():
    (x1, y1), (x2, y2) = pos[a], pos[b]
    mid = y1 - 0.5
    ax2.plot([x1, x1, x2, x2], [y1, mid, mid, y2], color=GREY, lw=0.9, zorder=1)
widest = max(len(v) for v in rows.values())
size = 9 if widest <= 7 else 7
for n, (x, y) in pos.items():
    ms = [m for u in C.nodes[n]["members"] for m in members[u]]
    n_seals = sum(per_unit[i] for u in C.nodes[n]["members"] for i in units if rep[i] == u)
    label = sorted(ms)[0].replace("47501", "") + ("+" if len(ms) > 1 else "")
    if n_seals:
        label += f"\n{n_seals} seals" if n_seals > 1 else "\n1 seal"
    ax2.text(x, y, label, ha="center", va="center", fontsize=size, zorder=3,
             color="#fbf9f4" if n_seals else NAVY,
             bbox=dict(boxstyle="square,pad=0.3", fc=NAVY if n_seals else "#fbf9f4",
                       ec=GOLD if n == focus else NAVY, lw=2.2 if n == focus else 0.9))
ax2.set_xlim(0, 1)
ax2.set_ylim(min(p[1] for p in pos.values()) - 0.5, 0.5)
fig.text(0.40, 0.855, "Matrix two steps around 47501Z/h (later at top)", fontsize=12)
fig.text(0.02, 0.935, "Elephantine, Realities of Life: seal register and stratigraphy", fontsize=15)
fig.savefig(OUT / "archaeology-field.png")
print("figure written; boxes shown:", H.number_of_nodes(), "widest row:", widest)
```

## Output

```text
cold run field, 2026-12-04 01:22 PST, macOS 26.2 arm64, uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
Downloading cpython-3.12.15-macos-aarch64-none (download) (23.9MiB)
 Downloaded cpython-3.12.15-macos-aarch64-none (download)
Creating script environment at: <uv cache>/environments-v2/register-and-matrix-aefe6566d8184e92
Resolved 12 packages in 0.75ms
Downloading networkx (2.0MiB)
Downloading pillow (4.6MiB)
Downloading numpy (5.3MiB)
Downloading fonttools (3.6MiB)
Downloading matplotlib (8.9MiB)
 Downloaded fonttools
 Downloaded networkx
 Downloaded pillow
 Downloaded matplotlib
 Downloaded numpy
Prepared 12 packages in 9.89s
Installed 12 packages in 110ms
 + contourpy==1.4.0
 + cycler==0.12.1
 + fonttools==4.69.1
 + kiwisolver==1.5.1
 + matplotlib==3.11.2
 + networkx==3.7
 + numpy==2.5.5
 + packaging==26.4
 + pillow==13.0.0
 + pyparsing==3.3.3
 + python-dateutil==4.0.0
 + tzdata==2026.6
install exit 0 seconds 15
Matplotlib is building the font cache; this may take a moment.
retrieved 2026-12-04 | fetch seconds 293
sha256 of the 2014 full records, sorted by id: 9351e689764e5bc4bec0f923ad914e50cac36451501e2ec4fbffc9a2c0e2c252
records in publication: 6275
by category: {'Sample': 2787, 'Feature': 1642, 'Photo': 1231, 'Elephantine:Seal': 372, 'Type': 201, 'Drawing': 37}

== finds register against the publication
seal-impression records: 372 | abstract: 372
duplicate find identifiers: 0
liesWithin links per record: {1: 372} | unresolved targets: 0
find numbers not prefixed by their context number: 0 []
sum of the 'amount' field: 554 | records with no amount: 2
records with both a typed class field and type links: 368 | a typed class missing from the links: 23
    ('47501Z/h-36-10', 'T/W 12A', ['T/W 7'])
    ('46501M/l-19', 'T/W 12A', ['T/W 1', 'T/W 1E'])
    ('47501V/m-32', 'T/W 12A', ['T/W 3'])
    ('47501I/w-23', 'T/W 12A', ['T/W 12', 'T/W 12B'])
    ('46501M/s-37', 'T/W 12A', ['T/W 3'])
contexts holding seals: 146 | richest: [('47501Z/h', 39), ('47501R/t', 13), ('47501R/l', 10)]
records by building unit of their context: {'H169': 308, 'H166': 59, 'H73': 5}
records by period of their context: {'Mittleres Reich': 372}
back types (a record may carry more than one): {'peg': 141, 'unclear': 102, 'wood': 54, 'cord': 42, 'fabric': 20, 'papyrus': 15, 'wicker': 5, 'doorbolts': 2}

== stratigraphic relations
stratigraphic units: 1642 | directed later/earlier pairs: 2176 | links to records outside the download: 0
pairs recorded on one unit but not mirrored on the other: 0
pairs recorded in both directions (A over B and B over A): 7 [('43501I/o', '43501I/s'), ('43501M/a', '43501M/e'), ('45501A/i', '45501A/k'), ('45502A/d', '45502A/e'), ('45502H/b', '45502H/c'), ('45502H/b', '45502H/g'), ('46501B/b', '46501C/a')]
units after merging 'same as': 1582 | relations: 2139
units recorded both as the same and as one over the other: 10 [('43501E/z', '43501M/b'), ('43501I/m', '43501I/n'), ('43501M/a', '43501M/c'), ('43501M/a', '43501M/d'), ('43501M/f', '43501M/p'), ('43501M/g', '43501M/h')]
cycles (strongly connected groups): 10 | units caught: 45
    2 ['43501I/o', '43501I/s']
      relations: ['43501I/o over 43501I/s', '43501I/s over 43501I/o']
    2 ['43501M/f=43501M/g=43501M/h=43501M/i=43501M/k=43501M/l=43501M/n=43501M/p=43501O/m', '43501O/l']
      relations: ['43501M/f over 43501O/l', '43501O/l over 43501M/f']
    2 ['45502A/d', '45502A/e']
      relations: ['45502A/d over 45502A/e', '45502A/e over 45502A/d']
    2 ['46501B/b', '46501C/a']
      relations: ['46501B/b over 46501C/a', '46501C/a over 46501B/b']
    3 ['45502L/c', '45502L/g', '45502L/m']
      relations: ['45502L/c over 45502L/m', '45502L/g over 45502L/c', '45502L/m over 45502L/g']
    3 ['46501E/a=47501F/f', '46501E/b', '46501E/c']
      relations: ['46501E/a over 46501E/b', '46501E/b over 46501E/c', '46501E/c over 46501E/a']
after collapsing each cycle to one box: 1547 boxes, 2065 relations; 1682 survive transitive reduction; 383 are already implied
units with no above/below/cut relation: 42
connected sequences (size > 1): 29 | largest: [841, 473, 70]
longest chain of successive boxes: 69
'contemporary with' pairs (not used for ordering): 290
stratum letters across relations: {'same letter': 1533, 'upper unit has earlier letter': 199, 'upper unit has later letter': 17}
    upper 43501E/g (stratum F1) over 43501G/b (stratum E3)
    upper 43501E/h (stratum F1) over 43501G/b (stratum E3)
    upper 43501L/n (stratum G) over 44501G/a (stratum E2)
    upper 43501L/o (stratum G) over 44501B/y (stratum E2)
    upper 44501K/m (stratum G) over 44501K/o (stratum F3)
    upper 44501N/d (stratum H) over 44501F/d (stratum G)
    upper 45501D/v (stratum I) over 45501D/p (stratum H2)
    upper 45501F/d (stratum I) over 45501F/i (stratum H2)

verdict: PASS
figure written; boxes shown: 9 widest row: 6
run exit 0 seconds 350
total seconds 365
```

## Earlier attempts that failed

- A first environment used a locally installed Python with no certificate store, and every HTTPS request failed. `--managed-python` fixes it.
- On 2026-12-03 requests to the field database hung for several minutes at a time; the next night the same index came back in 11 seconds.
- Very large `size` values on the search endpoint returned HTTP 500. `size=9500` covers this project.
- An earlier version of the ward-class check compared a cell such as `T/W 1E3;T/W 3A3` as one string and reported 42 mismatches. Splitting on the semicolon gives 23.

## Menu asks run afterwards

Script (`work/probes/menu_probe.py`):

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = ["networkx==3.7"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Run the asks listed in the field pack against the saved records.
From the bench root, after first light:
    uv run --managed-python --script work/probes/menu_probe.py
"""
import collections
import csv
import json
import pathlib

import networkx as nx

blob = json.loads(pathlib.Path("data/elephantine-v1/records.json").read_text())
index, full = blob["index"], blob["full"]
units = {r["id"]: r for r in full if r["category"]["name"] == "Feature"}
seals = [r for r in full if r["category"]["name"] == "Elephantine:Seal"]
out = pathlib.Path("work/probes")


def fields(r):
    return {f["name"]: f.get("value") for g in r.get("groups", []) for f in g.get("fields", [])}


def targets(r, name):
    return [t["resource"] for t in r.get("relations", {}).get(name, [])]


def edges():
    seen = set()
    for i, r in units.items():
        for name, self_later in (("isAbove", True), ("isBelow", False), ("cuts", True), ("isCutBy", False)):
            for t in targets(r, name):
                seen.add((i, t["id"]) if self_later else (t["id"], i))
    return seen


# 1. the same cycle test without merging "same as"
G = nx.DiGraph()
G.add_nodes_from(units)
G.add_edges_from(edges())
loops = [c for c in nx.strongly_connected_components(G) if len(c) > 1]
print("cycles without merging 'same as':", len(loops), "| units caught:", sum(map(len, loops)))

# 2. finds register by context: records and pieces
reg = collections.defaultdict(lambda: [0, 0, 0])
for s in seals:
    ctx = targets(s, "liesWithin")[0]["identifier"]
    amount = fields(s).get("amount")
    reg[ctx][0] += 1
    reg[ctx][1] += int(amount) if amount is not None else 0
    reg[ctx][2] += amount is None
with (out / "register_by_context.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["context", "records", "sum_of_amount", "records_without_amount"])
    for k in sorted(reg):
        w.writerow([k, *reg[k]])
print("register by context:", len(reg), "rows | records", sum(v[0] for v in reg.values()),
      "| amount", sum(v[1] for v in reg.values()))

# 3. which seal records have no linked picture in the publication index
idx = {r["id"]: r for r in index}
nopic = [s["identifier"] for s in seals if not idx[s["id"]].get("relations", {}).get("isDepictedIn")]
print("seal records with no isDepictedIn link:", len(nopic), nopic[:5])

# 4. context records into a specialist table: which fields are filled, how often
filled = collections.Counter(k for r in units.values() for k, v in fields(r).items() if v not in (None, "", []))
print("distinct filled fields on context records:", len(filled))
print("most filled:", filled.most_common(8))

# 5. spelling variants in a free text field
vals = collections.Counter()
for r in units.values():
    for k, v in fields(r).items():
        if "areal" in k.lower() or "arealnumber" in k.lower():
            vals[(k, json.dumps(v, ensure_ascii=False))] += 1
print("values of area-like fields:", vals.most_common(15))

# 6. samples attached to the contexts that hold seals
sample_in = collections.Counter()
for r in index:
    if r["category"]["name"] == "Sample":
        for t in r.get("relations", {}).get("liesWithin", []):
            sample_in[t["resource"]["id"]] += 1
holders = {targets(s, "liesWithin")[0]["id"] for s in seals}
print("contexts with seals:", len(holders), "| of those with a sample record linked in the index:",
      sum(h in sample_in for h in holders), "| index records carrying liesWithin on samples:", sum(sample_in.values()))
types = collections.Counter(t["identifier"] for s in seals for t in targets(s, "isInstanceOf"))
print("type links on seal records:", sum(types.values()), "| top:", types.most_common(5))
```

Output:

```text
cycles without merging 'same as': 8 | units caught: 31
register by context: 146 rows | records 372 | amount 554
seal records with no isDepictedIn link: 0 []
distinct filled fields on context records: 24
most filled: [('identifier', 1642), ('category', 1642), ('shortDescription', 1641), ('processor', 1641), ('campaign', 1641), ('date', 1639), ('diary', 1639), ('period', 1636)]
values of area-like fields: [(('watfa:areal', '{"unspecifiedLanguage": "NW-Town"}'), 1629), (('watfa:areal', '{"unspecifiedLanguage": "Nw-Town"}'), 1), (('watfa:areal', '{"unspecifiedLanguage": "NW-Town---"}'), 1), (('watfa:areal', '{"unspecifiedLanguage": "M´NW-Town"}'), 1)]
contexts with seals: 146 | of those with a sample record linked in the index: 0 | index records carrying liesWithin on samples: 0
type links on seal records: 746 | top: [('T/W 12', 219), ('T/W 12A', 179), ('T/W 3', 58), ('T/W 2', 44), ('T/W 12B', 40)]
```


## Displayed minutes and rework status

2026-12-04. The page displays 7 whole minutes, rounding up the original recorded 365 seconds from an empty folder through environment build and the successful first-light run. This is not the duration of the later bench probe or the whole investigation, and it excludes earlier failed attempts. No new cold timing was substituted. First-light criteria and the original pass outcome are unchanged. The new Bench probe closes the missing import-and-call evidence for this pack; the old review notes above describe the state before rework. PDF/OCR-dependent asks still require supplied text or spreadsheets.


## Standalone bench probe

2026-12-04. Repeated the complete bench qualification after replacing the dependency on another bench's workbook with a direct public PLOS supplement download (273,408 bytes in the original source record). This script creates its own work directory and test files. No earlier first-light run is needed. The original shared probe above is retained; this standalone form is the command to use from a new bench folder with uv available. It completes all eleven package calls with the same printed versions.

```sh
env UV_CACHE_DIR="$PWD/uv-cache" UV_PYTHON_INSTALL_DIR="$PWD/uv-python" MPLCONFIGDIR="$PWD/mpl" XDG_CACHE_HOME="$PWD/cache" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --managed-python --script bench_probe.py > logs/rework-bench-standalone.log 2> logs/rework-bench-standalone-install.log
```

Create `logs/` before redirecting output (or omit redirection). Full script:

```python
# /// script
# requires-python = "==3.12.15"
# dependencies = ["networkx==3.7", "matplotlib==3.11.2", "numpy==2.5.5",
# "scipy==1.18.1", "pillow==13.0.0", "pyproj==3.8.0", "rasterio==1.5.2",
# "openpyxl==3.1.5", "xlrd==2.0.2", "pandas==3.1.2", "iosacal==0.7.0"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Shared bench qualification for field, landscape, chronology and environmental."""
import importlib.metadata as md
import pathlib
import platform
import subprocess
import urllib.request

import networkx as nx
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np
from scipy import stats
from PIL import Image
from pyproj import Transformer
import rasterio
from rasterio.io import MemoryFile
from rasterio.transform import from_origin
import openpyxl
import xlrd
import pandas as pd
from iosacal import R

out = pathlib.Path("work/rework")
out.mkdir(parents=True, exist_ok=True)
print("Python", platform.python_version(), platform.system(), platform.machine())
print(subprocess.check_output(["uv", "--version"], text=True).strip())
for name in ["networkx", "matplotlib", "numpy", "scipy", "pillow", "pyproj",
             "rasterio", "openpyxl", "xlrd", "pandas", "iosacal"]:
    print(name, md.version(name))
g = nx.DiGraph([(1, 2), (2, 3), (1, 3)])
print("networkx reduced edges", sorted(nx.transitive_reduction(g).edges()))
print("numpy mean", np.mean([1., 2., 3.]))
print("scipy Mann-Whitney", stats.mannwhitneyu([1, 2, 3], [4, 5, 6]).pvalue)
fig, ax = plt.subplots()
ax.plot([1, 2, 3], [1, 4, 9])
fig.savefig(out / "bench_probe.png")
plt.close(fig)
with Image.open(out / "bench_probe.png") as im:
    print("matplotlib figure read by pillow", im.size, im.mode)
print("pyproj origin", Transformer.from_crs(4326, 3857, always_xy=True).transform(0, 0))
with MemoryFile() as mem:
    with mem.open(driver="GTiff", width=2, height=2, count=1, dtype="float32",
                  crs="EPSG:26915", transform=from_origin(100, 200, 1, 1)) as dst:
        dst.write(np.array([[1, 2], [3, 4]], dtype="float32"), 1)
    with mem.open() as src:
        print("rasterio mean", src.read(1).mean(), "CRS", src.crs)
wb = openpyxl.Workbook()
wb.active.append(["count", 372])
wb.save(out / "bench_probe.xlsx")
print("openpyxl roundtrip", openpyxl.load_workbook(out / "bench_probe.xlsx").active["B1"].value)
sheet = out / "FileS1.xls"
if not sheet.exists():
    sheet.write_bytes(urllib.request.urlopen(
        "https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0099845.s013",
        timeout=60).read())
book = xlrd.open_workbook(sheet)
print("xlrd sheet", book.sheet_by_name("Table A NISP").name)
print("pandas grouped sum", pd.DataFrame({"phase": ["A", "A", "B"], "n": [2, 3, 4]}).groupby("phase").n.sum().to_dict())
print("iosacal IntCal20 TEST-1 1000 +/- 30 BP", [(int(i.from_year), int(i.to_year), round(float(i.conf_perc), 3)) for i in R(1000, 30, "TEST-1").calibrate("intcal20").intervals[95]])
print("all bench calls completed")
```

Standard output:

```text
Python 3.12.15 Darwin arm64
uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
networkx 3.7
matplotlib 3.11.2
numpy 2.5.5
scipy 1.18.1
pillow 13.0.0
pyproj 3.8.0
rasterio 1.5.2
openpyxl 3.1.5
xlrd 2.0.2
pandas 3.1.2
iosacal 0.7.0
networkx reduced edges [(1, 2), (2, 3)]
numpy mean 2.0
scipy Mann-Whitney 0.1
matplotlib figure read by pillow (640, 480) RGBA
pyproj origin (0.0, 0.0)
rasterio mean 2.5 CRS EPSG:26915
openpyxl roundtrip 372
xlrd sheet Table A NISP
pandas grouped sum {'A': 5, 'B': 4}
iosacal IntCal20 TEST-1 1000 +/- 30 BP [(956, 901, 0.564), (869, 797, 0.389)]
all bench calls completed
```

Standard error was empty.


