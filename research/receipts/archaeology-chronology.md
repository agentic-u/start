# Radiocarbon and chronology: L'Anse aux Meadows felling date receipt

Run on 2026-12-04, macOS 26.2 arm64, Python 3.12.15, uv 0.13.1, from an empty bench folder with an empty uv cache. Verdict: **partial. The felling year (A) and the calibration-curve wiggle match (D) pass. The article's printed chi-square table does not rebuild from its Source Data (B and C fail).**

## Published result

Kuitems M, Wallace BL, Lindsay C, et al. "Evidence for European presence in the Americas in AD 1021". Nature 601: 388-391. https://doi.org/10.1038/s41586-021-03972-8 (published online October 2021, open access, CC BY 4.0). Three pieces of wood cut with metal tools all have their outermost ring in AD 1021. The date comes from finding the AD 993 radiocarbon rise 28 to 29 rings inside the bark edge: a chi-square match of rings -31 to -26 against an annual reference (B2018), with 5 degrees of freedom and a 95% critical value of 11.07, after an OxCal wiggle match against IntCal20.

Inputs: Source Data for Figs. 1-2 and 3 from the article page, and IntCal20 from https://intcal.org/curves/intcal20.14c. B2018 is Büntgen et al. 2018, Nature Communications 9: 3605, https://doi.org/10.1038/s41467-018-06036-0; the values used are the ones printed in Source Data Fig. 3c.

## Pass criteria, fixed before the first run

- A: with the printed B2018 values, the best waney-edge year is 1021 for all three items. **Pass.**
- B: every value in Source Data Fig. 3a is reproduced within 0.05. **Fail.** None of the 18 cells where the printed reference covers all six rings agrees within 0.05 (largest gap 22.97), and the 15 other cells need years before AD 990, which the file does not give.
- C: the years passing at 95% are those the article lists. **Fail.** Computed from the printed reference, only 1021 passes for each item; the article lists 1021 and 1022 for the first two and 1019 to 1022 for the third.
- D: a separate wiggle match of all rings against IntCal20 (flat prior, no outlier model, not OxCal) gives 95% ranges whose ends are within 1 year of the published OxCal ranges. **Pass.** 1021-1023 against 1020-1024; 1021-1022 against 1020-1023; 1020-1022 against 1019-1022.

## What A does and does not show

The printed reference starts at AD 990, so A can only compare trial years 1021 to 1026. That is a weaker test than it sounds, and it was not noticed when the criterion was written. Two things were added afterwards, neither part of the verdict: IntCal20 standing in for the years before 990, which keeps 1021 best of all eleven years for each item (3.02, 4.38, 9.62); and dropping any one of the six rings, which keeps 1021 best.

## Looking for the cause of B

Tried against the published table, none matching: measurement errors only, a fitted offset, a fixed reference window with sliding rings, IntCal20 as the whole reference, and IntCal20 before 990. The reference itself is not the problem for 990-1000: it rebuilds from the single-tree series posted by ETH Zurich (see the last section). Which numbers produced Fig. 3a is unresolved. The authors' code is at https://github.com/mwdee/LAM1021; it was not run here.

## Timing

Empty folder to result: 38 s (install 4 s, run 34 s).

## How to rerun

From an empty bench folder holding the script below as `work/first-light/lam1021.py`:

```sh
uv run --managed-python --script work/first-light/lam1021.py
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


The script header pins the direct packages and sets a cutoff date for the rest, and the versions resolved are listed at the top of the output. The author's run added `--locked` against a saved lockfile, as the script's own comment shows. Without that lockfile, leave the flag off.

## Second-agent review, 2026-12-04

Opened the article full text through its DOI. Under "Precise dating of Norse activity in the Americas" it states that the optimal fit for all three waney edges is AD 1021, and lists the additional passing years quoted above. The paper is Nature 601: 388-391 (2022), published online in 2021. The publisher's Source Data workbook `41586_2021_3972_MOESM5_ESM.xlsx`, sheet `Data Fig 3 a`, row for 1021, was opened independently: 2.83, 5.32, 6.48. The other workbook, `41586_2021_3972_MOESM4_ESM.xlsx`, sheet `Data Fig 2 c`, gives the three OxCal ranges 1020-1024, 1020-1023 and 1019-1022.

Outcome stays partial. A passes only over fully covered trial years 1021-1026; B and C fail, and D passes within its one-year endpoint tolerance. The later mixed-reference calculation is not a recovery of the original test. Every number in First light and page firstLight traces to the recorded output, original criteria or source metadata, including zero of 18 full-coverage cells within 0.05. One minute rounds 38 seconds. The plot was inspected and shows the disagreement, not a reproduced chi-square table. No analysis was rerun.

All Sources and page bench/data URLs resolved to their named official resources in public fetch. First-light dependency versions are listed, but the later probe lists `iosacal==0.7.0` and `pandas==3.1.2` only as requested direct pins, with no installation/resolution output proving those installed versions or their transitive dependencies. The author's saved lockfile is absent. No personal paths occur in this receipt.

The summed-probability probe peaks at its calendar-grid lower boundary, 3000 cal BP, while input ages begin at 2500 BP. It is a truncated demonstration and needs a wider-grid rerun before interpretation; the menu now states this. Database counts lack a pinned source commit/hash for the mutable CSV. PDF/OCR extraction for the report-reading ask is not installed; the page requires supplied spreadsheets or page-labelled text instead.

## Recorded first-light script

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = ["matplotlib==3.11.2", "numpy==2.5.5", "openpyxl==3.1.5"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""First light, chronology: date the felling of three pieces of Norse-cut wood from
L'Anse aux Meadows against the AD 993 radiocarbon anomaly.

Compares against Kuitems et al. 2022, Nature 601, 388, https://doi.org/10.1038/s41586-021-03972-8
(published online 2021, open access, CC BY 4.0) from its Source Data, plus an
independent wiggle match against IntCal20. Run from the bench root:
    uv run --managed-python --locked --script work/first-light/lam1021.py

Pass criteria, fixed before the first run:
  A  chi-square on rings -31 to -26 against the B2018 values: the best waney-edge
     year is 1021 for all three items;
  B  every chi-square value in Source Data Fig. 3a is reproduced within 0.05;
  C  the years passing at 95 per cent (chi-square <= 11.07, 5 d.f. as the article
     states) are those the article lists;
  D  a separate wiggle match of all rings against IntCal20 gives 95 per cent
     ranges whose ends are within 1 year of the published OxCal ranges.
The first run stopped inside D on a ring with two determinations printed without
an average. They now enter D as two separate measurements. No criterion changed.
A is the headline result of the article; B, C and D are harder tests of it.
"""
import hashlib
import pathlib
import urllib.request

import matplotlib as mpl
import numpy as np
import openpyxl

mpl.use("Agg")
import matplotlib.pyplot as plt

DATA = pathlib.Path("data/lam1021")
OUT = pathlib.Path("work/first-light")
DATA.mkdir(parents=True, exist_ok=True)
ESM = ("https://static-content.springer.com/esm/art%3A10.1038%2Fs41586-021-03972-8/"
       "MediaObjects/41586_2021_3972_MOESM{}_ESM.xlsx")
FILES = {"source_fig12.xlsx": ESM.format(4), "source_fig3.xlsx": ESM.format(5),
         "intcal20.14c": "https://intcal.org/curves/intcal20.14c"}
for name, url in FILES.items():
    p = DATA / name
    if not p.exists():
        req = urllib.request.Request(url, headers={"User-Agent": "research-bench"})
        p.write_bytes(urllib.request.urlopen(req, timeout=120).read())
    print(name, p.stat().st_size, "bytes, sha256", hashlib.sha256(p.read_bytes()).hexdigest()[:16])

ITEMS = ["4A 59 E3-1", "4A 68 E2-2", "4A 68 J4-6"]
PUBLISHED_PASSING = {"4A 59 E3-1": [1021, 1022], "4A 68 E2-2": [1021, 1022],
                     "4A 68 J4-6": [1019, 1020, 1021, 1022]}
CRIT = 11.07
wb = openpyxl.load_workbook(DATA / "source_fig3.xlsx", data_only=True)

# ------------------------------------------------------------ measurements
rings = {i: {} for i in ITEMS}
item = ring = None
for row in wb["Data Fig 3 b"].iter_rows(values_only=True):
    beam, r, lab, age, err, avg, avg_err = row[:7]
    if not (isinstance(lab, str) and lab.startswith(("GrM", "MAMS"))):
        continue
    item = (beam or "").strip() or item
    if isinstance(r, (int, float)):
        ring = int(r)
    if item not in rings:
        continue
    d = rings[item].setdefault(ring, {"dets": [], "avg": None})
    d["dets"].append((float(age), float(err)))
    if avg is not None:
        d["avg"] = (float(avg), float(avg_err))


def combined(d):
    """Published ring average where the table gives one, otherwise the single date."""
    if d["avg"]:
        return d["avg"]
    assert len(d["dets"]) == 1, d
    return d["dets"][0]


n_det = sum(len(d["dets"]) for i in ITEMS for d in rings[i].values())
print("\ndeterminations on the three items:", n_det,
      "| rings:", {i: len(rings[i]) for i in ITEMS})
worst = 0.0
for i in ITEMS:
    for r, d in rings[i].items():
        if d["avg"]:
            w = np.array([e ** -2 for _, e in d["dets"]])
            m = float(np.dot(w, [a for a, _ in d["dets"]]) / w.sum())
            worst = max(worst, abs(m - d["avg"][0]))
print("largest gap between my inverse-variance ring means and the printed averages: %.1f 14C yr" % worst)

# ------------------------------------------------------------ B2018 reference
ref = {}
for row in wb["Data Fig 3 c"].iter_rows(values_only=True):
    if isinstance(row[0], (int, float)) and 900 < row[0] < 1100:
        ref[int(row[0])] = (float(row[5]), float(row[6]))
print("reference years in Source Data Fig. 3c:", min(ref), "to", max(ref),
      "(column is headed 'Year BC'; the values are CE)")

published = {}
rows = list(wb["Data Fig 3 a"].iter_rows(values_only=True))
head = next(r for r in rows if r[0] == "Year (CE)")
for r in rows:
    if isinstance(r[0], (int, float)):
        for k, name in enumerate(head[1:], start=1):
            if name:
                published.setdefault(name.strip(), {})[int(r[0])] = float(r[k])


def chi2(i, x):
    """Rings -31..-26; returns (value, number of rings that have a reference year)."""
    total, used = 0.0, 0
    for r in range(-31, -25):
        year = x + r
        if year not in ref:
            continue
        R, dR = combined(rings[i][r])
        C, dC = ref[year]
        total += (R - C) ** 2 / (dR ** 2 + dC ** 2)
        used += 1
    return total, used


print("\n== chi-square against B2018 (waney edge year x)")
print("year " + "".join(f"| {i:^25}" for i in ITEMS))
print("     " + "| computed publ.  rings    " * 3)
comp = {i: {} for i in ITEMS}
for x in range(1016, 1027):
    line = f"{x} "
    for i in ITEMS:
        v, used = chi2(i, x)
        comp[i][x] = (v, used)
        line += f"| {v:7.2f} {published[i][x]:6.2f}  {used}/6     "
    print(line)
full = [(i, x) for i in ITEMS for x in comp[i] if comp[i][x][1] == 6]
diffs = {k: comp[k[0]][k[1]][0] - published[k[0]][k[1]] for k in full}
print("cells with all six rings inside the reference:", len(full), "| largest |difference|: %.3f"
      % max(abs(v) for v in diffs.values()))
partial = [(i, x) for i in ITEMS for x in comp[i] if comp[i][x][1] < 6]
print("cells where the printed reference does not cover every ring:", len(partial))
print("  of those, reproduced within 0.05:",
      sum(abs(comp[i][x][0] - published[i][x]) <= 0.05 for i, x in partial))

best = {i: min((x for x in comp[i] if comp[i][x][1] == 6), key=lambda x: comp[i][x][0]) for i in ITEMS}
best_pub = {i: min(published[i], key=published[i].get) for i in ITEMS}
A = all(best[i] == 1021 and best_pub[i] == 1021 for i in ITEMS)
B_full = all(abs(v) <= 0.05 for v in diffs.values())
B = B_full and all(abs(comp[i][x][0] - published[i][x]) <= 0.05 for i, x in partial)
passing = {i: sorted(x for x in comp[i] if comp[i][x][1] == 6 and comp[i][x][0] <= CRIT) for i in ITEMS}
passing_pubtable = {i: sorted(x for x in published[i] if published[i][x] <= CRIT) for i in ITEMS}
for i in ITEMS:
    print(f"{i}: best year {best[i]} | passing, computed (full coverage) {passing[i]} "
          f"| passing, published table {passing_pubtable[i]} | article text {PUBLISHED_PASSING[i]}")
C = all(passing[i] == PUBLISHED_PASSING[i] for i in ITEMS)

# ------------------------------------------------------------ IntCal20 wiggle match
cal = np.loadtxt(DATA / "intcal20.14c", delimiter=",", comments="#")
ad = 1950 - cal[:, 0]
order = np.argsort(ad)
ad, c14, sig = ad[order], cal[order, 1], cal[order, 2]
wb2 = openpyxl.load_workbook(DATA / "source_fig12.xlsx", data_only=True)
oxcal = {}
for row in wb2["Data Fig 2 c"].iter_rows(values_only=True):
    label = str(row[0])
    for i, key in zip(ITEMS, ("E3-1", "E2-2", "J4-6")):
        if key in label:
            oxcal[i] = (int(row[1]), int(row[2]))
years = np.arange(900, 1101)


def posterior(i, use_rings):
    logl = np.zeros(len(years), float)
    for r in use_rings:
        d = rings[i][r]
        for R, dR in ([d["avg"]] if d["avg"] else d["dets"]):
            mu = np.interp(years + r, ad, c14)
            s2 = dR ** 2 + np.interp(years + r, ad, sig) ** 2
            logl += -0.5 * (R - mu) ** 2 / s2 - 0.5 * np.log(s2)
    p = np.exp(logl - logl.max())
    return p / p.sum()


def hpd(p, mass=0.95):
    idx = np.argsort(p)[::-1]
    keep = idx[: np.searchsorted(np.cumsum(p[idx]), mass) + 1]
    return int(years[keep].min()), int(years[keep].max()), len(keep)


print("\n== independent wiggle match, all rings, IntCal20, flat prior, no outlier model")
D = True
for i in ITEMS:
    p = posterior(i, sorted(rings[i]))
    lo, hi, n = hpd(p)
    mode = int(years[p.argmax()])
    ok = abs(lo - oxcal[i][0]) <= 1 and abs(hi - oxcal[i][1]) <= 1
    D &= ok
    print(f"{i}: n rings {len(rings[i])}, 95% {lo}-{hi} ({n} yr), mode {mode}, "
          f"P(1021) {p[years == 1021][0]:.2f} | published OxCal {oxcal[i][0]}-{oxcal[i][1]}")

# ------------------------------------------------------------ sensitivity
print("\n== sensitivity: drop one of the six rings (best year, full coverage only)")
for i in ITEMS:
    res = {}
    for drop in range(-31, -25):
        vals = {}
        for x in range(1021, 1027):
            vals[x] = sum((combined(rings[i][r])[0] - ref[x + r][0]) ** 2
                          / (combined(rings[i][r])[1] ** 2 + ref[x + r][1] ** 2)
                          for r in range(-31, -25) if r != drop)
        res[drop] = min(vals, key=vals.get)
    print(f"{i}: {res}")
# Added after the first full run: A can only compare years 1021 to 1026, because
# the printed reference starts at 990. Here IntCal20 stands in before 990 so
# that all eleven trial years use six rings. It is a mixed reference, and not
# part of any pass criterion.
print("\n== all eleven years, six rings each, IntCal20 standing in before AD 990")
for i in ITEMS:
    mixed = {}
    for x in range(1016, 1027):
        total = 0.0
        for r in range(-31, -25):
            y = x + r
            ref_age, ref_err = ref[y] if y in ref else (np.interp(y, ad, c14), np.interp(y, ad, sig))
            age, err = combined(rings[i][r])
            total += (age - ref_age) ** 2 / (err ** 2 + ref_err ** 2)
        mixed[x] = float(total)
    order = sorted(mixed, key=mixed.get)
    print(f"{i}: best {order[0]} ({mixed[order[0]]:.2f}), next {order[1]} ({mixed[order[1]]:.2f}) | "
          f"passing at 95%: {sorted(x for x in mixed if mixed[x] <= CRIT)}")
step = {i: combined(rings[i][-29])[0] - combined(rings[i][-28])[0] for i in ITEMS}
print("14C age step from ring -29 to ring -28:", step, "| B2018 992 to 993: %.0f"
      % (ref[992][0] - ref[993][0]))

print("\nA", "PASS" if A else "FAIL", "| B", "PASS" if B else "FAIL",
      "(full-coverage cells %s)" % ("PASS" if B_full else "FAIL"),
      "| C", "PASS" if C else "FAIL", "| D", "PASS" if D else "FAIL")

# ------------------------------------------------------------ figure
NAVY, GOLD, GREY = "#1c2545", "#d49a00", "#8a8f9c"
mpl.rcParams.update({
    "figure.figsize": (10, 5.6), "figure.dpi": 120, "savefig.dpi": 120,
    "figure.facecolor": "#fbf9f4", "axes.facecolor": "#fbf9f4", "savefig.facecolor": "#fbf9f4",
    "font.size": 13, "axes.titlesize": 14, "axes.labelsize": 13,
    "axes.edgecolor": "#1c2545", "axes.labelcolor": "#1c2545", "text.color": "#1c2545",
    "xtick.color": "#1c2545", "ytick.color": "#1c2545",
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "lines.linewidth": 1.6,
})
fig, axes = plt.subplots(1, 3, sharey=True)
fig.subplots_adjust(left=0.08, right=0.985, bottom=0.235, top=0.80, wspace=0.10)
for ax, i in zip(axes, ITEMS):
    ax.plot(sorted(published[i]), [published[i][x] for x in sorted(published[i])], "o",
            ms=10, mfc="none", mec=GOLD, mew=2, label="published (Source Data Fig. 3a)")
    xs = [x for x in sorted(comp[i]) if comp[i][x][1] == 6]
    ax.plot(xs, [comp[i][x][0] for x in xs], "o-", color=NAVY, ms=4.5,
            label="computed here, all six rings covered")
    ax.axhline(CRIT, color=GREY, ls="--", lw=1, label="95% critical value, 11.07")
    ax.axvline(1021, color=GREY, lw=0.8, alpha=0.5)
    ax.set_title(i)
    ax.set_yscale("log")
    ax.set_yticks([3, 5, 10, 20, 40, 70])
    ax.yaxis.set_major_formatter(mpl.ticker.FormatStrFormatter("%d"))
    ax.yaxis.set_minor_formatter(mpl.ticker.NullFormatter())
    ax.set_ylim(2.3, 90)
    ax.set_xticks([1016, 1019, 1021, 1024, 1026])
    ax.tick_params(axis="x", labelsize=11)
axes[0].set_ylabel("chi-square against B2018 (log scale)")
axes[1].set_xlabel("trial year (CE) of the outermost ring")
fig.suptitle("L'Anse aux Meadows: three felled trees against the AD 993 radiocarbon step",
             x=0.02, ha="left", fontsize=15)
h, lab = axes[0].get_legend_handles_labels()
fig.legend(h, lab, loc="lower center", ncol=3, frameon=False, fontsize=11)
fig.savefig(OUT / "archaeology-chronology.png")
print("figure written")
```

## Output

```text
cold run chronology, 2026-12-04 01:52 PST, macOS 26.2 arm64, uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
Downloading cpython-3.12.15-macos-aarch64-none (download) (23.9MiB)
 Downloaded cpython-3.12.15-macos-aarch64-none (download)
Creating script environment at: <uv cache>/environments-v2/lam1021-cb0c0a969833c9cd
Resolved 13 packages in 1ms
Downloading numpy (5.3MiB)
Downloading pillow (4.6MiB)
Downloading matplotlib (8.9MiB)
Downloading fonttools (3.6MiB)
 Downloaded fonttools
 Downloaded pillow
 Downloaded numpy
 Downloaded matplotlib
Prepared 13 packages in 1.65s
Installed 13 packages in 58ms
 + contourpy==1.4.0
 + cycler==0.12.1
 + et-xmlfile==2.0.0
 + fonttools==4.69.1
 + kiwisolver==1.5.1
 + matplotlib==3.11.2
 + numpy==2.5.5
 + openpyxl==3.1.5
 + packaging==26.4
 + pillow==13.0.0
 + pyparsing==3.3.3
 + python-dateutil==4.0.0
 + tzdata==2026.6
install exit 0 seconds 4
Matplotlib is building the font cache; this may take a moment.
source_fig12.xlsx 148263 bytes, sha256 d14cebf9774a90fc
source_fig3.xlsx 22226 bytes, sha256 3763b3251460380f
intcal20.14c 221617 bytes, sha256 974a66649f2ac8a5

determinations on the three items: 122 | rings: {'4A 59 E3-1': 12, '4A 68 E2-2': 35, '4A 68 J4-6': 31}
largest gap between my inverse-variance ring means and the printed averages: 0.5 14C yr
reference years in Source Data Fig. 3c: 990 to 1000 (column is headed 'Year BC'; the values are CE)

== chi-square against B2018 (waney edge year x)
year |        4A 59 E3-1        |        4A 68 E2-2        |        4A 68 J4-6
     | computed publ.  rings    | computed publ.  rings    | computed publ.  rings
1016 |   13.01  44.48  1/6     |   24.45  65.94  1/6     |    2.63  17.50  1/6
1017 |   28.38  43.33  2/6     |   37.59  59.59  2/6     |    4.53  14.17  2/6
1018 |   38.65  42.80  3/6     |   59.81  67.71  3/6     |   11.78  13.70  3/6
1019 |   31.41  38.31  4/6     |   28.21  41.24  4/6     |    9.30  10.36  4/6
1020 |    7.28  13.43  5/6     |   12.69  15.47  5/6     |   13.65  10.36  5/6
1021 |    3.02   2.83  6/6     |    4.38   5.32  6/6     |    9.62   6.48  6/6
1022 |   19.21   9.14  6/6     |   17.36   6.26  6/6     |   17.28   7.17  6/6
1023 |   45.43  32.79  6/6     |   42.59  26.77  6/6     |   34.10  20.75  6/6
1024 |   55.98  38.78  6/6     |   65.09  43.76  6/6     |   49.12  32.24  6/6
1025 |   64.52  46.28  6/6     |   76.08  53.11  6/6     |   56.15  41.78  6/6
1026 |   58.20  41.30  6/6     |   70.20  50.95  6/6     |   52.97  39.67  6/6
cells with all six rings inside the reference: 18 | largest |difference|: 22.974
cells where the printed reference does not cover every ring: 15
  of those, reproduced within 0.05: 0
4A 59 E3-1: best year 1021 | passing, computed (full coverage) [1021] | passing, published table [1021, 1022] | article text [1021, 1022]
4A 68 E2-2: best year 1021 | passing, computed (full coverage) [1021] | passing, published table [1021, 1022] | article text [1021, 1022]
4A 68 J4-6: best year 1021 | passing, computed (full coverage) [1021] | passing, published table [1019, 1020, 1021, 1022] | article text [1019, 1020, 1021, 1022]

== independent wiggle match, all rings, IntCal20, flat prior, no outlier model
4A 59 E3-1: n rings 12, 95% 1021-1023 (3 yr), mode 1022, P(1021) 0.34 | published OxCal 1020-1024
4A 68 E2-2: n rings 35, 95% 1021-1022 (2 yr), mode 1021, P(1021) 0.48 | published OxCal 1020-1023
4A 68 J4-6: n rings 31, 95% 1020-1022 (3 yr), mode 1021, P(1021) 0.49 | published OxCal 1019-1022

== sensitivity: drop one of the six rings (best year, full coverage only)
4A 59 E3-1: {-31: 1021, -30: 1021, -29: 1021, -28: 1021, -27: 1021, -26: 1021}
4A 68 E2-2: {-31: 1021, -30: 1021, -29: 1021, -28: 1021, -27: 1021, -26: 1021}
4A 68 J4-6: {-31: 1021, -30: 1021, -29: 1021, -28: 1021, -27: 1021, -26: 1021}

== all eleven years, six rings each, IntCal20 standing in before AD 990
4A 59 E3-1: best 1021 (3.02), next 1020 (7.49) | passing at 95%: [1020, 1021]
4A 68 E2-2: best 1021 (4.38), next 1020 (12.75) | passing at 95%: [1021]
4A 68 J4-6: best 1021 (9.62), next 1019 (10.12) | passing at 95%: [1017, 1019, 1021]
14C age step from ring -29 to ring -28: {'4A 59 E3-1': 31.0, '4A 68 E2-2': 42.0, '4A 68 J4-6': 54.0} | B2018 992 to 993: 61

A PASS | B FAIL (full-coverage cells FAIL) | C FAIL | D PASS
figure written
run exit 0 seconds 34
total seconds 38
```

## Earlier runs that failed

- The first run (2026-12-03) stopped inside D on a ring with two determinations printed without an average.
- A later run printed "C PASS" because a new block reused the variable holding the C verdict. The block was renamed and the run repeated.
- A first environment used a locally installed Python with no certificate store, and every HTTPS request failed.

## Menu asks run afterwards

Script (`work/probes/menu_probe.py`):

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = ["iosacal==0.7.0", "matplotlib==3.11.2", "numpy==2.5.5", "openpyxl==3.1.5", "pandas==3.1.2"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Run the asks listed in the chronology pack. From the bench root, after first light:
    uv run --managed-python --script work/probes/menu_probe.py
"""
import pathlib
import urllib.request

import numpy as np
import openpyxl
import pandas as pd
from iosacal import R

D = pathlib.Path("data")


def fetch(name, url):
    p = D / name
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists():
        req = urllib.request.Request(url, headers={"User-Agent": "research-bench"})
        p.write_bytes(urllib.request.urlopen(req, timeout=180).read())
    print(name, p.stat().st_size, "bytes from", url)
    return p


curves = {n: fetch(f"curves/{n}.14c", f"https://intcal.org/curves/{n}.14c")
          for n in ("intcal20", "shcal20", "marine20")}

# 1. one date on three curves with iosacal, against a direct grid calculation
date = R(1000, 30, "TEST-1")
for name in curves:
    cal = date.calibrate(name)
    print(f"iosacal {name}: 95% intervals (cal BP):",
          [(int(i.from_year), int(i.to_year), round(float(i.conf_perc), 3)) for i in cal.intervals[95]])
c = np.loadtxt(curves["intcal20"], delimiter=",", comments="#")
bp = np.arange(700, 1201)
mu = np.interp(bp, c[::-1, 0], c[::-1, 1])
sd = np.hypot(30, np.interp(bp, c[::-1, 0], c[::-1, 2]))
p = np.exp(-0.5 * ((1000 - mu) / sd) ** 2) / sd
p /= p.sum()
order = np.argsort(p)[::-1]
keep = np.sort(bp[order[: np.searchsorted(np.cumsum(p[order]), 0.95) + 1]])
parts = np.split(keep, np.where(np.diff(keep) > 1)[0] + 1)
print("direct grid intcal20 95% (cal BP):", [(int(s[-1]), int(s[0])) for s in parts])

# 2. the large public database
csv = fetch("p3k14c/p3k14c_scrubbed_fuzzed.csv",
            "https://raw.githubusercontent.com/people3k/p3k14c/main/inst/p3k14c_scrubbed_fuzzed.csv")
db = pd.read_csv(csv, low_memory=False)
print("p3k14c rows:", len(db), "| unique LabID:", db.LabID.nunique(), "| continents:",
      db.Continent.value_counts().head(7).to_dict())
print("rows with no Material:", int(db.Material.isna().sum()), "| no SiteID:", int(db.SiteID.isna().sum()))
print("LocAccuracy counts:", db.LocAccuracy.value_counts(dropna=False).sort_index().to_dict())
dup = db.LabID[db.LabID.duplicated(keep=False)]
print("rows sharing a LabID with another row:", len(dup))


# 3. summed probability for one country, two binnings
def spd(frame, years):
    total = np.zeros(len(years))
    for age, err in zip(frame.Age.to_numpy(float), frame.Error.to_numpy(float)):
        m = np.interp(years, c[::-1, 0], c[::-1, 1])
        s = np.hypot(err, np.interp(years, c[::-1, 0], c[::-1, 2]))
        q = np.exp(-0.5 * ((age - m) / s) ** 2) / s
        if q.sum() > 0:
            total += q / q.sum()
    return total


years = np.arange(3000, 8001, 5)
sub = db[(db.Country == "Ireland") & db.Age.between(2500, 8000) & db.Error.between(1, 200)]
every = spd(sub, years)
naive = sub.assign(bin=(sub.Age // 100)).drop_duplicates(["SiteID", "bin"])
site = sub.SiteID.fillna(sub.SiteName).fillna(sub.LabID)  # never let blanks pool into one "site"
bins = sub.assign(site=site, bin=(sub.Age // 100)).drop_duplicates(["site", "bin"])
thin = spd(bins, years)
print(f"Ireland, 2500-8000 BP: {len(sub)} dates | with SiteID {int(sub.SiteID.notna().sum())}, "
      f"with SiteName {int(sub.SiteName.notna().sum())}")
print(f"one per site per century: binning on SiteID alone keeps {len(naive)}; "
      f"with SiteName and LabID as fallback keeps {len(bins)} from {site.nunique()} sites")
print("SPD peak (cal BP), all dates:", int(years[every.argmax()]), "| binned:", int(years[thin.argmax()]))

# 4. dead-carbon sensitivity: the same shell-like date on Marine20 with a local offset
for dr in (-100, 0, 100):
    iv = R(1500 - dr, 40, f"shell dR {dr}").calibrate("marine20").intervals[95]
    print(f"marine20 with dR {dr:+d}: overall 95% {int(max(i.from_year for i in iv))}-{int(min(i.to_year for i in iv))} cal BP")

# 5. does the printed B2018 reference rebuild from the single-tree series
eth = ("https://ethz.ch/content/dam/ethz/special-interest/phys/particle-physics/ion-beam-physics-dam/"
       "documents/{}.xlsx")
ind = fetch("buntgen/individual_measurements.xlsx", eth.format("individual%20measurements"))
wb = openpyxl.load_workbook(ind, data_only=True, read_only=True)
series = {}
for ws in wb.worksheets:
    if "993" not in ws.title or "not used" in ws.title:
        continue
    cols = {}
    for row in ws.iter_rows(values_only=True):
        if len(row) > 12:
            try:
                y, d, e = float(row[1]), float(row[10]), float(row[12])
            except (TypeError, ValueError):
                continue
            if y == int(y) and 989 < y < 1001:
                cols[int(y)] = (d, e)  # the sheet's last block is the combined value per year
    series[ws.title] = cols
print("AD 993 tree series used:", len(series), list(series))
ref = {int(r[0]): (float(r[1]), float(r[2])) for r in openpyxl.load_workbook(
    D / "lam1021/source_fig3.xlsx", data_only=True)["Data Fig 3 c"].iter_rows(values_only=True)
    if isinstance(r[0], (int, float)) and 900 < r[0] < 1100}
north = [k for k in series if not k.startswith(("Argentina", "New Zealand"))]
for y in sorted(ref):
    v = [series[k][y] for k in north if y in series[k]]
    w = np.array([e ** -2 for _, e in v])
    m = float(w @ [d for d, _ in v] / w.sum())
    print(f"  {y}: northern weighted mean {m:8.3f} from {len(v)} series | printed {ref[y][0]:8.3f} | gap {m - ref[y][0]:+.3f}")
```

Output:

```text
curves/intcal20.14c 221617 bytes from https://intcal.org/curves/intcal20.14c
curves/shcal20.14c 221169 bytes from https://intcal.org/curves/shcal20.14c
curves/marine20.14c 141228 bytes from https://intcal.org/curves/marine20.14c
iosacal intcal20: 95% intervals (cal BP): [(956, 901, 0.564), (869, 797, 0.389)]
iosacal shcal20: 95% intervals (cal BP): [(926, 796, 0.954)]
iosacal marine20: 95% intervals (cal BP): [(536, 323, 0.953)]
direct grid intcal20 95% (cal BP): [(869, 798), (956, 901)]
p3k14c/p3k14c_scrubbed_fuzzed.csv 25855422 bytes from https://raw.githubusercontent.com/people3k/p3k14c/main/inst/p3k14c_scrubbed_fuzzed.csv
p3k14c rows: 173946 | unique LabID: 173946 | continents: {'Europe': 75114, 'North America': 64367, 'Asia': 13749, 'Africa': 9425, 'South America': 6450, 'Australia': 3624, 'Central America': 1217}
rows with no Material: 11528 | no SiteID: 121006
LocAccuracy counts: {0: 3814, 1: 90071, 2: 75973, 3: 4088}
rows sharing a LabID with another row: 0
Ireland, 2500-8000 BP: 3196 dates | with SiteID 0, with SiteName 3196
one per site per century: binning on SiteID alone keeps 55; with SiteName and LabID as fallback keeps 2227 from 1146 sites
SPD peak (cal BP), all dates: 3000 | binned: 3000
marine20 with dR -100: overall 95% 1150-842 cal BP
marine20 with dR +0: overall 95% 1034-734 cal BP
marine20 with dR +100: overall 95% 916-660 cal BP
buntgen/individual_measurements.xlsx 355630 bytes from https://ethz.ch/content/dam/ethz/special-interest/phys/particle-physics/ion-beam-physics-dam/documents/individual%20measurements.xlsx
AD 993 tree series used: 9 ['China CHI01 993', 'Mongolia MON05 993', 'Russia ALT02 993', 'Sweden SWE01 993', 'Sweden SWE02 993', 'Sweden SWE03 993', 'Sweden SWE04 993', 'Argentina PAT03 993', 'New Zealand DAR01 993']
  990: northern weighted mean  -18.628 from 5 series | printed  -18.638 | gap +0.010
  991: northern weighted mean  -19.197 from 7 series | printed  -19.210 | gap +0.013
  992: northern weighted mean  -21.054 from 7 series | printed  -21.055 | gap +0.001
  993: northern weighted mean  -13.759 from 7 series | printed  -13.772 | gap +0.014
  994: northern weighted mean  -10.666 from 7 series | printed  -10.673 | gap +0.008
  995: northern weighted mean  -10.763 from 7 series | printed  -10.772 | gap +0.009
  996: northern weighted mean  -10.432 from 7 series | printed  -10.443 | gap +0.011
  997: northern weighted mean  -11.632 from 7 series | printed  -11.641 | gap +0.009
  998: northern weighted mean  -11.923 from 7 series | printed  -11.938 | gap +0.015
  999: northern weighted mean  -13.351 from 7 series | printed  -13.370 | gap +0.019
  1000: northern weighted mean  -12.643 from 7 series | printed  -12.658 | gap +0.015
```


## Wider-grid summed-probability probe

2026-12-04 rework. The original country, radiocarbon-age, error and binning filters are unchanged. The only analysis change is widening the calendar grid. The earlier 3000 cal BP peak was at a truncated boundary; both wider grids peak at 5590 cal BP for all dates and for binned dates. This is an exploratory curve, not a population inference, and it changes none of the first-light criteria or the partial outcome. Input files are the original bench-chronology copies: the p3k14c CSV from https://raw.githubusercontent.com/people3k/p3k14c/main/inst/p3k14c_scrubbed_fuzzed.csv and IntCal20 from https://intcal.org/curves/intcal20.14c. The exact bytes used are identified by the full SHA-256 values below.

Command, from the shared bench root:

```sh
env UV_CACHE_DIR="$PWD/uv-cache" UV_PYTHON_INSTALL_DIR="$PWD/uv-python" MPLCONFIGDIR="$PWD/mpl" XDG_CACHE_HOME="$PWD/cache" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --managed-python --script scripts/spd_wider_grid.py > logs/rework-spd.log 2> logs/rework-spd-install.log
```

Script:

```python
# /// script
# requires-python = "==3.12.15"
# dependencies = ["numpy==2.5.5", "pandas==3.1.2"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Repeat the original Ireland SPD probe with wider calendar grids; no new pass test."""
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd

base = Path("bench-chronology/data")
csv = base / "p3k14c/p3k14c_scrubbed_fuzzed.csv"
curve = base / "curves/intcal20.14c"
print("numpy", np.__version__, "pandas", pd.__version__)
for p in (csv, curve):
    print(p.as_posix(), "bytes", p.stat().st_size, "sha256", hashlib.sha256(p.read_bytes()).hexdigest())
db = pd.read_csv(csv, low_memory=False)
c = np.loadtxt(curve, delimiter=",", comments="#")
sub = db[(db.Country == "Ireland") & db.Age.between(2500, 8000) & db.Error.between(1, 200)]
site = sub.SiteID.fillna(sub.SiteName).fillna(sub.LabID)
bins = sub.assign(site=site, bin=(sub.Age // 100)).drop_duplicates(["site", "bin"])
print("database rows", len(db), "selected Ireland dates", len(sub), "binned dates", len(bins))
for lo, hi in [(3000, 8000), (0, 15000), (0, 20000)]:
    years = np.arange(lo, hi + 1, 5)
    mu = np.interp(years, c[::-1, 0], c[::-1, 1])
    for label, frame in [("all", sub), ("binned", bins)]:
        total = np.zeros(len(years))
        for age, err in zip(frame.Age.to_numpy(float), frame.Error.to_numpy(float)):
            sigma = np.hypot(err, np.interp(years, c[::-1, 0], c[::-1, 2]))
            q = np.exp(-0.5 * ((age - mu) / sigma) ** 2) / sigma
            if q.sum() > 0:
                total += q / q.sum()
        peak = int(years[total.argmax()])
        print(f"grid {lo}-{hi} cal BP, 5-year step, {label}: peak {peak} cal BP, "
              f"mass in first/last 100 years {total[years <= lo+100].sum()/total.sum():.8g}, "
              f"{total[years >= hi-100].sum()/total.sum():.8g}")
```

Standard output:

```text
numpy 2.5.5 pandas 3.1.2
bench-chronology/data/p3k14c/p3k14c_scrubbed_fuzzed.csv bytes 25855422 sha256 5c92b7ae96959bc2924409cf66a8919aac955a4abac5545fad26f3fb209eca0c
bench-chronology/data/curves/intcal20.14c bytes 221617 sha256 974a66649f2ac8a53e6c99e256b019ac6982f999b12dcf7193162d4c1c09168e
database rows 173946 selected Ireland dates 3196 binned dates 2227
grid 3000-8000 cal BP, 5-year step, all: peak 3000 cal BP, mass in first/last 100 years 0.1895593, 0.0091711065
grid 3000-8000 cal BP, 5-year step, binned: peak 3000 cal BP, mass in first/last 100 years 0.19232703, 0.0095316577
grid 0-15000 cal BP, 5-year step, all: peak 5590 cal BP, mass in first/last 100 years 2.4432399e-75, 2.2971547e-289
grid 0-15000 cal BP, 5-year step, binned: peak 5590 cal BP, mass in first/last 100 years 3.4993261e-75, 3.2966801e-289
grid 0-20000 cal BP, 5-year step, all: peak 5590 cal BP, mass in first/last 100 years 2.4432399e-75, 0
grid 0-20000 cal BP, 5-year step, binned: peak 5590 cal BP, mass in first/last 100 years 3.4993261e-75, 0
```

Installation output:

```text
Installed 4 packages in 183ms
```


## Displayed minutes and rework status

2026-12-04. The page displays 1 whole minutes, rounding up the original recorded 38 seconds from an empty folder through environment build and the successful first-light run. This is not the duration of the later bench probe or the whole investigation, and it excludes earlier failed attempts. No new cold timing was substituted. First-light criteria and the original partial outcome are unchanged. The new Bench probe closes the missing import-and-call evidence for this pack; the old review notes above describe the state before rework. PDF/OCR-dependent asks still require supplied text or spreadsheets.

The wider-grid run and full CSV hash close the boundary and data-identity items raised by the review. The original script docstring below was changed from claiming reproduction to saying comparison; executable code and original output are unchanged.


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



