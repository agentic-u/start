# Epigraphy, papyri and ancient texts: EDH habit-curve receipt

Run on 2026-12-04, macOS arm64, Python 3.12.15, from an empty bench folder. Verdict: **partial** (the prespecified curve checks met; count tolerances were set after 82,450 records and 60,474 dated records had been seen, against published 81,476 and 59,788).

## Published result

Heřmánková P, Kaše V, Sobotková A. 2021. "Inscriptions as data: digital epigraphy in macro-historical perspective". Journal of Digital History 1(1): 99-141. https://doi.org/10.1515/jdh-2021-1004 (article text and notebook: https://github.com/jdh-observer/jdh001-WBqfZzfi7nHK, `scripts/skim-article.ipynb` at commit `387de27df3bc0f86743cacac5179d96bdea1bc7d`).

The authors extracted the Epigraphic Database Heidelberg (EDH) on 22 September 2020 through its APIs and EpiDoc dumps: 81,476 records; a start year for 59,788 (73.38%); 4,393 records from the province Rome. For dated EDH inscriptions in 25-year blocks, the text describes growth up to AD 200 "with a maximum number of inscriptions reaching 6,000 per 25 years", then a century of decline and very low numbers from AD 300 to 600. Their method gives each inscription 1,000 uniform random dates inside its interval.

## What was run here, and how it differs

The input is the EDH CSV dump served on the day of the run (server file date 31 July 2025), not the 2020 extract. The dating is rewritten in NumPy: 1,000 draws per inscription, rounded uniform between the two years, a single year used as both ends, blocks with the same edges as `tempun` (200-176 BC down to 25-1 BC, then AD 1-25 onward). `tempun` itself was read, not run.

## Pass criteria

- A, B, C: records within 2% of 81,476; dated records within 2% of 59,788 and dated share within 2 points of 73.38%; province `Rom` or `Rom?` within 5% of 4,393. These counts had been looked at while exploring the columns, so they are consistency checks, not blind predictions.
- D, fixed before any date was binned: D1 the fullest block is AD 176-200 or 201-225; D2 its mean count is within 15% of 6,000; D3 counts fall in every block from the peak to AD 300 and every block after AD 300 is below 35% of the peak.

An earlier draft of D3 used a sentence about the other database in the article (EDCS, "dropped sharply by a half"). It was replaced with the EDH sentence before the curve was computed.

The first full run applied A to D and passed with the numbers below. After it, a descriptive step was added that reads the EDH curve off the article's own Figure 1 from the notebook's stored image. That comparison is not a pass criterion. The output below is from the final run from a new empty folder, and repeats the earlier numbers exactly.

## How to rerun

With uv already installed, save the complete script below as `work/first-light/edh_curve.py`, creating its parent folders first. Run this command from the bench root. The script header pins the direct packages and sets a cutoff date for the ones underneath:

```sh
uv run --managed-python --script work/first-light/edh_curve.py
```

Resolved packages on the run (`uv export --script`):

```text
certifi==2026.11.20
charset-normalizer==3.5.3
contourpy==1.4.0
cycler==0.12.1
fonttools==4.69.1
idna==3.21
kiwisolver==1.5.1
matplotlib==3.11.2
numpy==2.5.5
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

`work/first-light/edh_curve.py`

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "numpy==2.5.5",
#     "pandas==3.1.2",
#     "matplotlib==3.11.2",
#     "requests==2.34.2",
#     "pillow==13.0.0",
# ]
#
# [tool.uv]
# exclude-newer = "2026-12-05T00:00:00Z"
# ///
"""First light: the epigraphic-habit curve of the Epigraphic Database Heidelberg (EDH).

Published comparison: Hermankova, Kase & Sobotkova 2021, "Inscriptions as data: digital
epigraphy in macro-historical perspective", Journal of Digital History 1(1): 99-141,
doi:10.1515/jdh-2021-1004. They worked from an EDH extract of 22 September 2020 (API and
EpiDoc); this reads the later CSV dump EDH serves today, so counts are allowed to differ a little.

Pass criteria. The record, dated-record and Rome counts were looked at while exploring the
columns, so A to C are consistency checks. D was fixed before any dates were binned.
  A. records within 2% of 81,476;
  B. records with a start or end year within 2% of 59,788, and their share within 2 points of 73.38%;
  C. records in the province Rome ("Rom" or "Rom?") within 5% of 4,393;
  D. with 1,000 uniform random dates per inscription and 25-year blocks from 200 BC to AD 600:
     D1 the fullest block is AD 176-200 or AD 201-225;
     D2 its mean count is within 15% of the stated maximum of 6,000;
     D3 counts fall in every block from the peak to AD 300, and every block after AD 300
        is below 35% of the peak.
"""
import base64
import hashlib
import io
import json
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
from PIL import Image

t0 = time.time()
DATA = Path("data/edh")
DATA.mkdir(parents=True, exist_ok=True)
OUT = Path("work/first-light")
OUT.mkdir(parents=True, exist_ok=True)
URL = "https://edh.ub.uni-heidelberg.de/data/download/edh_data_text.csv"  # CC BY-SA 4.0
path = DATA / "edh_data_text.csv"
if not path.exists():
    with requests.get(URL, stream=True, timeout=900) as r:
        r.raise_for_status()
        print("server Last-Modified:", r.headers.get("Last-Modified"))
        with open(path, "wb") as fh:
            for chunk in r.iter_content(1 << 20):
                fh.write(chunk)
print(f"{path.name}: {path.stat().st_size} bytes, md5 {hashlib.md5(path.read_bytes()).hexdigest()}")
print(f"download or cache check done at {time.time() - t0:.1f} s")

d = pd.read_csv(path, dtype=str, low_memory=False)
a = pd.to_numeric(d.dat_jahr_a, errors="coerce")
e = pd.to_numeric(d.dat_jahr_e, errors="coerce")
n = len(d)
assert d.hd_nr.nunique() == n
dated = a.notna() | e.notna()
share = 100 * dated.mean()
rome = int(d.provinz.isin(["Rom", "Rom?"]).sum())
A = abs(n / 81476 - 1) <= 0.02
B = abs(dated.sum() / 59788 - 1) <= 0.02 and abs(share - 73.38) <= 2
C = abs(rome / 4393 - 1) <= 0.05
print(f"A. records: {n} here, 81,476 in the 2020 extract ({100 * (n / 81476 - 1):+.2f}%)")
print(f"B. dated: {dated.sum()} ({share:.2f}%) here, 59,788 (73.38%) published")
print(f"   start year only {(a.notna() & e.isna()).sum()}, end year only {(a.isna() & e.notna()).sum()}, "
      f"start after end {(a > e).sum()}, earliest {int(a.min())}, latest {int(e.max())}")
print(f"C. province Rome: {rome} here, 4,393 published")

# a single bound is used as both ends, as in the authors' tempun package
lo = a.fillna(e)[dated].to_numpy(float)
hi = e.fillna(a)[dated].to_numpy(float)
starts = np.arange(-200, 600, 25)
blocks = [(s, s + 24) if s < 0 else (s + 1, s + 25) for s in starts]
nb = len(blocks)


def block_index(year):
    """index of the 25-year block, or nb for years outside 200 BC to AD 600 (and year 0)."""
    idx = np.where(year < 0, (year + 200) // 25, 8 + (year - 1) // 25)
    inside = (year >= -200) & (year <= 600) & (year != 0)
    return np.where(inside, idx, nb).astype(np.int64)


NSIM = 1000
rng = np.random.default_rng(20261204)
counts = np.zeros((NSIM, nb + 1), dtype=np.int64)
offset = np.arange(NSIM) * (nb + 1)
for s in range(0, len(lo), 2000):
    l, h = lo[s:s + 2000, None], hi[s:s + 2000, None]
    year = np.rint(rng.random((len(l), NSIM)) * np.abs(h - l) + l).astype(np.int64)
    counts += np.bincount((block_index(year) + offset).ravel(), minlength=NSIM * (nb + 1)).reshape(NSIM, -1)
counts = counts[:, :nb]
mean = counts.mean(axis=0)
low, high = np.percentile(counts, [2.5, 97.5], axis=0)
mid = np.bincount(block_index(np.floor((lo + hi) / 2).astype(np.int64)), minlength=nb + 1)[:nb]

table = pd.DataFrame({"from": [b[0] for b in blocks], "to": [b[1] for b in blocks],
                      "mc_mean": mean.round(1), "mc_p2.5": low, "mc_p97.5": high, "midpoint": mid})
table.to_csv(OUT / "blocks.csv", index=False)
print(table.to_string(index=False))

p = int(mean.argmax())
after = [i for i, b in enumerate(blocks) if b[0] >= 301]
i300 = blocks.index((276, 300))
D1 = blocks[p] in [(176, 200), (201, 225)]
D2 = abs(mean[p] / 6000 - 1) <= 0.15
falls = bool(np.all(np.diff(mean[p:i300 + 1]) < 0))
worst = mean[after].max() / mean[p]
D3 = falls and worst < 0.35
print(f"D1. fullest block AD {blocks[p][0]}-{blocks[p][1]}: {'yes' if D1 else 'no'}")
print(f"D2. mean count there {mean[p]:.0f} (95% of simulations {low[p]:.0f}-{high[p]:.0f}); published about 6,000")
print(f"D3. falls in every block to AD 300: {falls}; largest later block is {100 * worst:.1f}% of the peak")
pm = int(mid.argmax())
print(f"for contrast, midpoint binning: fullest block AD {blocks[pm][0]}-{blocks[pm][1]} with {mid[pm]}")
verdict = all([A, B, C, D1, D2, D3])
print("checks:", dict(A=bool(A), B=bool(B), C=bool(C), D1=bool(D1), D2=bool(D2), D3=bool(D3)))
print("VERDICT:", "pass" if verdict else "fail")

centre = np.array([(b[0] + b[1]) / 2 for b in blocks])

# --- descriptive, added after the first run; not a pass criterion:
# read the blue EDH band off the article's own Figure 1, stored as an output in its notebook
NB = ("https://raw.githubusercontent.com/jdh-observer/jdh001-WBqfZzfi7nHK/"
      "387de27df3bc0f86743cacac5179d96bdea1bc7d/scripts/skim-article.ipynb")
nbpath = DATA / "skim-article.ipynb"
if not nbpath.exists():
    r = requests.get(NB, timeout=600)
    r.raise_for_status()
    nbpath.write_bytes(r.content)
print(f"{nbpath.name}: {nbpath.stat().st_size} bytes, md5 {hashlib.md5(nbpath.read_bytes()).hexdigest()}")
cell = next(c for c in json.loads(nbpath.read_text(encoding="utf-8"))["cells"]
            if "".join(c["source"]).startswith("%%time\n# Figure 1\n"))
png = next(o["data"]["image/png"] for o in cell["outputs"] if "image/png" in o.get("data", {}))
im = np.asarray(Image.open(io.BytesIO(base64.b64decode(png))).convert("RGB"), dtype=int)
height = im.shape[0]
ink = im.sum(axis=2)
spines = np.flatnonzero((ink < 200).mean(axis=0) > 0.6)
left, right = spines.min(), spines.max()
# y axis: centres of the seven tick labels 0, 2000 ... 12000, found left of the left spine
rows = np.flatnonzero((ink[:, left - 110:left - 8] < 400).any(axis=1))
runs = np.split(rows, np.flatnonzero(np.diff(rows) > 1) + 1)
labels = [run.mean() for run in runs if 0.02 * height < run.mean() < 0.95 * height]
assert len(labels) == 7, labels
slope, icept = np.polyfit(labels[::-1], np.arange(0, 12001, 2000), 1)
# x axis: the spines sit 5% of the data range (-188 to 588) outside the data
x0, x1 = -188 - 0.05 * 776, 588 + 0.05 * 776
blue = (im[:, :, 0] < 80) & (im[:, :, 1] < 80) & (im[:, :, 2] > 180)
blue[: int(0.15 * height)] = False  # legend
figure = []
for c in centre:
    px = int(round(left + (c - x0) / (x1 - x0) * (right - left)))
    mids = [(ys.min() + ys.max()) / 2 for ys in (np.flatnonzero(blue[:, k]) for k in range(px - 2, px + 3)) if len(ys)]
    figure.append(slope * np.mean(mids) + icept if mids else np.nan)
figure = np.array(figure)
table["figure1"] = np.round(figure, -1)
table.to_csv(OUT / "blocks.csv", index=False)
big = (mean >= 2000) & np.isfinite(figure)
rel = np.abs(mean[big] / figure[big] - 1)
print(table[["from", "to", "mc_mean", "figure1"]].to_string(index=False))
print(f"descriptive: against the curve read from Figure 1, over the {big.sum()} blocks with 2,000 or more: "
      f"median difference {100 * np.median(rel):.1f}%, largest {100 * rel.max():.1f}%")
print(f"descriptive: Figure 1 peak block AD {blocks[int(np.nanargmax(figure))][0]}-{blocks[int(np.nanargmax(figure))][1]}, "
      f"read as {np.nanmax(figure):.0f}")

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
ax.step(centre, mid, where="mid", color=GREY, lw=1.2, label="each date put at the middle of its range")
ax.fill_between(centre, low, high, color=NAVY, alpha=0.2, lw=0)
ax.plot(centre, mean, color=NAVY, label="1,000 random dates per inscription, computed here")
ax.plot(centre, figure, "o", ms=9, mfc="none", mec=GOLD, mew=2.0, label="read from the article's Figure 1 (2020 data)")
ax.set_xlabel("year (negative is BC)")
ax.set_ylabel("inscriptions per 25 years")
ax.set_xlim(-200, 600)
ax.set_ylim(0, max(mid.max(), high.max()) * 1.25)
ax.set_title(f"Dated inscriptions in EDH over time, {int(dated.sum()):,} records")
ax.legend(frameon=False, fontsize=11, loc="upper right")
fig.tight_layout()
fig.savefig(OUT / "edh_curve.png")
print(f"wall clock {time.time() - t0:.1f} s")
```

## Output

```text
server Last-Modified: Thu, 31 Jul 2025 13:58:22 GMT
edh_data_text.csv: 59953145 bytes, md5 464ad24bb68a6b3e0f95faca6394b557
download or cache check done at 11.1 s
A. records: 82450 here, 81,476 in the 2020 extract (+1.20%)
B. dated: 60474 (73.35%) here, 59,788 (73.38%) published
   start year only 3529, end year only 0, start after end 0, earliest -530, latest 1998
C. province Rome: 4394 here, 4,393 published
 from   to  mc_mean  mc_p2.5  mc_p97.5  midpoint
 -200 -176     16.2   11.000    22.000        20
 -175 -151     22.4   17.000    28.000        25
 -150 -126     23.0   17.000    30.000        18
 -125 -101     56.5   49.000    64.000        67
 -100  -76    104.2   91.000   118.000        72
  -75  -51    123.4  108.000   140.000       221
  -50  -26    283.8  259.975   308.000       158
  -25   -1    832.1  801.000   864.000       728
    1   25   2419.8 2345.000  2494.000      1491
   26   50   2642.3 2558.000  2721.025      3256
   51   75   3039.9 2953.975  3131.000      2428
   76  100   3916.5 3826.975  4006.025      4258
  101  125   5247.4 5128.000  5367.025      2893
  126  150   5529.4 5408.975  5644.100     11191
  151  175   6267.3 6147.950  6389.025      4449
  176  200   6781.5 6645.950  6918.025      9804
  201  225   6387.5 6268.975  6499.075      7746
  226  250   5311.0 5201.975  5429.000      4495
  251  275   3189.2 3097.000  3276.000       756
  276  300   2702.8 2610.975  2791.025      1035
  301  325    952.8  910.000   996.000       618
  326  350    679.6  634.975   721.025       948
  351  375    728.6  688.000   768.000       492
  376  400    659.5  621.000   698.000       682
  401  425    407.6  375.000   441.000       228
  426  450    357.7  327.975   388.000       934
  451  475    299.3  270.000   330.000       124
  476  500    295.0  262.975   325.025       274
  501  525    234.2  208.000   259.000       102
  526  550    212.3  189.000   238.000       264
  551  575    199.6  175.000   224.000        46
  576  600    204.7  178.975   230.000       145
D1. fullest block AD 176-200: yes
D2. mean count there 6782 (95% of simulations 6646-6918); published about 6,000
D3. falls in every block to AD 300: True; largest later block is 14.0% of the peak
for contrast, midpoint binning: fullest block AD 126-150 with 11191
checks: {'A': True, 'B': True, 'C': True, 'D1': True, 'D2': True, 'D3': True}
VERDICT: pass
skim-article.ipynb: 7708306 bytes, md5 c22470841fc6c0f08e60b3fd07993a14
 from   to  mc_mean  figure1
 -200 -176     16.2     20.0
 -175 -151     22.4     30.0
 -150 -126     23.0     30.0
 -125 -101     56.5     60.0
 -100  -76    104.2    110.0
  -75  -51    123.4    130.0
  -50  -26    283.8    280.0
  -25   -1    832.1    800.0
    1   25   2419.8   2370.0
   26   50   2642.3   2590.0
   51   75   3039.9   2990.0
   76  100   3916.5   3850.0
  101  125   5247.4   5170.0
  126  150   5529.4   5450.0
  151  175   6267.3   6170.0
  176  200   6781.5   6660.0
  201  225   6387.5   6120.0
  226  250   5311.0   5330.0
  251  275   3189.2   3420.0
  276  300   2702.8   2740.0
  301  325    952.8    970.0
  326  350    679.6    710.0
  351  375    728.6    700.0
  376  400    659.5    680.0
  401  425    407.6    430.0
  426  450    357.7    360.0
  451  475    299.3    320.0
  476  500    295.0    310.0
  501  525    234.2    230.0
  526  550    212.3    230.0
  551  575    199.6    220.0
  576  600    204.7    200.0
descriptive: against the curve read from Figure 1, over the 12 blocks with 2,000 or more: median difference 1.8%, largest 6.8%
descriptive: Figure 1 peak block AD 176-200, read as 6656
wall clock 15.1 s
```

## Reviewer source check, 2026-12-04

Opened the article's committed notebook at https://raw.githubusercontent.com/jdh-observer/jdh001-WBqfZzfi7nHK/387de27df3bc0f86743cacac5179d96bdea1bc7d/scripts/skim-article.ipynb. Its EDH sections give 81,476 records, 59,788 with a start year (73.38%) and 4,393 from Rome. The Figure 1 discussion says "with a maximum number of inscriptions reaching 6,000 per 25 years". Crossref's DOI record confirms authors, 2021, volume 1, issue 1 and pages 99-141. The figure-derived 6,660 is a computed pixel reading, not a printed tabular value.

The output meets A-C numerically and D1-D3 as stated. A-C were set after those counts had been seen, so they are descriptive checks rather than prespecified reproduction; the review outcome is partial. Neither the script nor its historical VERDICT line was changed. All first-result numbers trace to the output, script constants or the recorded 65-second end-to-end timing (2 minutes rounded up). The plot was inspected. The command does not lock Python's patch version or every transitive package to the listed resolution. `tempun` is a source comparison and optional later tool, not an installed package in this run.

## Reading the result

- The computed maximum, 6,782 in AD 176-200, is 13.0% above the "6,000" in the text, inside the 15% allowed but not far inside. The article's own figure shows about 6,660 in that block, so the text's number reads as a round description.
- Figure values are read from pixels, by the calibration in the script. Treat them as good to roughly a hundred inscriptions, not as published data.
- The 2025 dump holds 974 more records than the 2020 extract (+1.20%).
- Midpoint binning of the same rows puts the maximum in AD 126-150 with 11,191. The article warns about exactly this kind of mid-interval spike.
- None of this says how many inscriptions existed in antiquity. It is a count of dated records in one database.

## Wall-clock

65 s (2 minutes, rounded up) for the one command above on the laptop's internal SSD, with empty uv, Python and font caches: Python download, packages, data and analysis. Download speed from the EDH server varies a great deal: an earlier download of the same 60 MB file the previous evening took about seven minutes.

Downloads: the EDH text table (59,953,145 bytes) and the article notebook (7,708,306 bytes), plus the Python and packages. No account, key or administrator access. EDH data are CC BY-SA 4.0 (https://edh.ub.uni-heidelberg.de/data).

## Other numbers quoted in the pack

Computed here on the same downloads after the first result. They are not compared with a publication and carry no pass criterion. Save as `work/menu/texts_menu.py` and run `uv run --managed-python --script work/menu/texts_menu.py` from the bench.

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "pandas==3.1.2",
#     "requests==2.34.2",
# ]
#
# [tool.uv]
# exclude-newer = "2026-12-05T00:00:00Z"
# ///
"""Numbers the texts pack quotes outside the first result. Run from the bench after it."""
import hashlib
from pathlib import Path

import pandas as pd
import requests

DATA = Path("data/edh")
pers = DATA / "edh_data_pers.csv"
if not pers.exists():
    r = requests.get("https://edh.ub.uni-heidelberg.de/data/download/edh_data_pers.csv", timeout=900)
    r.raise_for_status()
    pers.write_bytes(r.content)
print(f"{pers.name}: {pers.stat().st_size} bytes, md5 {hashlib.md5(pers.read_bytes()).hexdigest()}")
d = pd.read_csv(DATA / "edh_data_text.csv", dtype=str, low_memory=False)
p = pd.read_csv(pers, dtype=str, low_memory=False)
a = pd.to_numeric(d.dat_jahr_a, errors="coerce")
e = pd.to_numeric(d.dat_jahr_e, errors="coerce")

pan = d.provinz.isin(["PaS", "PaI"]) & (d.i_gattung == "titsep") & (a >= 101) & (e <= 200)
print("epitaphs (titsep), PaS or PaI, both bounds within AD 101-200:", int(pan.sum()))

t = d.atext.fillna("")
literal = t.str.contains(r"legio\w* X Gemina", case=False, regex=True).sum()
clean = (t.str.replace(r"[()\[\]\?]|</?\w+[^>]*>", "", regex=True)
          .str.replace(r"\s*//?\s*", " ", regex=True).str.replace(r"\s+", " ", regex=True))
found = clean.str.contains(r"\bleg\w* X Gemin", case=False, regex=True).sum()
print(f"legio X Gemina: literal string in {literal} records, after cleaning in {found}")

two = a.notna() & e.notna()
century = two & (e - a == 99) & (a % 100 == 1)
print(f"records with both years that span exactly one century: {int(century.sum())} of {int(two.sum())}")

age = pd.to_numeric(p.l_jahre, errors="coerce")
sel = age[(age >= 23) & (age <= 62)]
print(f"persons rows {len(p)}; Whipple index, ages 23-62: {500 * (sel % 5 == 0).mean():.0f} (n = {len(sel)})")
```

Output:

```text
edh_data_pers.csv: 8898259 bytes, md5 1b51005ebf914775d5ec7774fbe8ce00
epitaphs (titsep), PaS or PaI, both bounds within AD 101-200: 612
legio X Gemina: literal string in 1 records, after cleaning in 196
records with both years that span exactly one century: 9509 of 56945
persons rows 93646; Whipple index, ages 23-62: 351 (n = 4138)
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

Rebuild the EDH "epigraphic habit" curve and set it beside Heřmánková, Kaše and Sobotková 2021 (Journal of Digital History 1(1): 99-141), who worked from an extract of September 2020: 81,476 records, 59,788 dated, 4,393 from Rome, and a curve rising to a maximum they describe as 6,000 inscriptions per 25 years around AD 200.

1. Run the receipt's script with `uv run --script` (its header pins the packages); put the same pins in `env/py` for later work. It downloads `edh_data_text.csv` (about 60 MB) and records the checksum.
2. Count records, records with a start or end year, and province `Rom` or `Rom?`.
3. Give each dated inscription 1,000 random years inside its interval (a single bound serves as both ends) and count per 25-year block from 200 BC to AD 600. Bin midpoints too, for contrast.
4. Read the EDH band off the article's Figure 1, stored as an image in its notebook.

Pass, stated before the dates were binned: records and dated records within 2% of published, dated share within 2 points, Rome within 5% (these counts had been seen while exploring columns); the fullest block is AD 176-200 or 201-225; its count is within 15% of 6,000; counts fall in every block from the peak to AD 300 and every later block is under 35% of the peak.

Result on 2026-12-04, dump dated 31 July 2025: 82,450 records, 60,474 dated (73.35%), 4,394 from Rome. Fullest block AD 176-200 with 6,782 (95% of simulations 6,646 to 6,918), 13.0% above the 6,000 in the text. Figure 1 itself shows about 6,660 there; over the 12 blocks holding 2,000 or more, the median difference from the figure is 1.8% and the largest 6.8%. Midpoint binning of the same rows puts the maximum in AD 126-150 with 11,191.

The review outcome is partial: the curve checks were specified before binning and met, but the count tolerances were set after those counts had been seen. Treat those comparisons as descriptive checks on a later dump. Show the plot and counts, keep the text value and the figure reading apart, and point at the midpoint curve: the dating method changes the shape. Script and output: `research/receipts/archaeology-texts.md`.


## Optional corpus tooling probe, 2026-12-04

The shared Python probe above calls the standard-library XML parser on synthetic
XML. Git was already available and was called without changing repository state:

```sh
git --version
```

```text
git version 2.51.0
```

From the owning site checkout:

```sh
git rev-parse --is-inside-work-tree
```

```text
true
```

This checks the local Git executable, not a clone of the full papyri repository.
The papyri ask now accepts a supplied local XML subset; a new remote checkout is
an additional setup with download size checked first. `tempun` is optional Deeper
work needing a separately pinned environment and a validated API call. It is not
installed, called or required by the demonstrated NumPy dating script.

## Timing scope, rechecked 2026-12-04

The original Wall-clock section measures environment build, data and analysis from an empty folder; the shorter wall-clock line in the script output starts inside Python after environment setup. The displayed whole minutes round up the original end-to-end seconds. The warm bench probe and added runs do not replace that measurement.
