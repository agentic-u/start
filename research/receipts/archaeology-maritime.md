# Maritime and underwater archaeology: shipwrecks-by-century receipt



## Published result

Wilson A. 2011. "Developments in Mediterranean shipping and maritime trade from the Hellenistic period to AD 1000", in D. Robinson and A. Wilson (eds), *Maritime Archaeology and Ancient Trade in the Mediterranean*, Oxford Centre for Maritime Archaeology Monographs, pp. 33-59. Copy opened: https://www.ancientportsantiques.com/wp-content/uploads/Documents/AUTHORS/Wilson2011-MedShipping.pdf

Figure 2.3 graphs 1,646 Mediterranean wrecks by century, each spread with equal probability over every year of its date range. The first century AD is the peak and the last century BC second. The figure prints no table, so the bar heights were read from its embedded image (script and output below). Two retained readings disagree on 6 of 29 bars by up to 0.7 wrecks, about one pixel. The historical arrays and output retain their decimal digits for reproducibility, not as a claim to that measurement precision. Prose comparisons therefore round figure-read heights to whole wrecks and shares to tenths of a percentage point. No redigitisation was performed in rework.

## Open data

OxREP Shipwrecks Database, Strauss J. 2013, version 1.0, the frozen archive: http://oxrep.classics.ox.ac.uk/docs/StraussShipwrecks.zip . Catalogue page: https://oxrep.classics.ox.ac.uk/databases/shipwrecks_database/ . The current release and its terms: https://oxrep.site.ox.ac.uk/shipwrecks-database

**The data are not the state Wilson graphed.** Version 1.0 has 1,717 wrecks with both dates; the figure has 1,646. The comparison is therefore of each century's share of the whole, never of raw counts.

## Pass criterion, fixed before any century total was computed

(a) the tallest century is AD 1-100 and the second tallest 100-1 BC, in both; (b) no century's share differs from the published share by more than 1.5 percentage points.

Integrity checks added later, not part of that criterion: the archive holds the 1,784 records the catalogue page reports, and every dated wreck contributes exactly one unit to the century totals. An earlier version of the script used fixed century bins that dropped 0.3 of a wreck; the bins now come from the data and the script asserts conservation.

## An earlier target that failed

The first target tried was Manning SW, Lorentzen B, Demesticha S. 2022, Antiquity 96(388): 968-980, https://doi.org/10.15184/aqy.2022.76 , which reports for the same 1,717 wrecks that 20% are dated within a total range of at most 49 or 50 years and 42.6% within at most 99 or 100 years. The criterion was each share within 0.5 points on the inclusive reading. It failed: ranges of 50 years or less are 36.46%, of 100 years or less 64.82%. The printed 20% and 42.6% match ranges strictly under 49 years (19.98%) and strictly under 99 years (42.63%); 260 wrecks have a range of exactly 50 years and 247 of exactly 100. The authors have not been asked. Read this as an open question about the definition of a range.

## How to rerun

In an empty bench folder, save the main script below as `work/first-light/first_light.py`. With `uv` (0.13.1 used here) installed:

```sh
export UV_CACHE_DIR="$PWD/env/uv-cache" UV_PYTHON_INSTALL_DIR="$PWD/env/uv-python" MPLCONFIGDIR="$PWD/env/mpl" XDG_CACHE_HOME="$PWD/env/cache"
uv run --managed-python --script work/first-light/first_light.py
```

No account, key or administrator access is needed. The data download is 359 KB. The digitising script is only needed to check the published bar heights; it downloads an 11 MB chapter.

## Packages as resolved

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

## Wall-clock time

- Empty folder to result (Python download, package install, data download, computation, figure): **63 seconds**.
- Same script again with the environment in place and an empty data folder: 4 seconds. The difference is install time.

One Mac, other work running at the same time.

## Main script

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "numpy==2.5.5",
#     "pandas==3.1.2",
#     "matplotlib==3.11.2",
#     "requests==2.34.2",
#     "openpyxl==3.1.5",
# ]
# ///
"""First light, maritime: rebuild the century curve of Mediterranean shipwrecks.

Published target: Wilson 2011, "Developments in Mediterranean shipping and maritime
trade from the Hellenistic period to AD 1000", in Robinson and Wilson (eds),
Maritime Archaeology and Ancient Trade in the Mediterranean, pp. 33-59, Figure 2.3:
wrecks per century, n = 1,646, each wreck spread with equal probability over every
year of its date range. Bar heights were read from the figure's embedded raster
(digitise_fig23.py; the stored reading sums to 1646.5 against the captioned 1,646).

Open data: OxREP shipwreck database, Strauss 2013, version 1.0 (frozen zip).
This is a later state of the same data collection than the one Wilson graphed, so
the comparison is of shares per century, not raw counts.

Pass criterion, fixed before any century total was computed from the data:
  (a) the tallest century is AD 1-100 and the second tallest 100-1 BC, in both;
  (b) no century's share of the whole differs from the published share by more
      than 1.5 percentage points.
Integrity checks, added later and not part of that criterion: the file holds the
1,784 records the OxREP catalogue page reports, and every dated wreck contributes
exactly one unit to the century totals.

Run from the bench root:  uv run --script work/first-light/first_light.py
"""

import hashlib
import io
import pathlib
import re
import sys
import zipfile

import matplotlib

matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
import pandas as pd
import requests

URL = "http://oxrep.classics.ox.ac.uk/docs/StraussShipwrecks.zip"
HERE = pathlib.Path(__file__).resolve().parent
DATA = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "data"
OUT = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "first-light.png"
DATA.mkdir(parents=True, exist_ok=True)

# Wilson 2011 Figure 2.3, wrecks per century. Key 0 = AD 1-100, -1 = 100-1 BC.
PUBLISHED = {-15: 3.2, -14: 2.5, -13: 2.5, -12: 2.5, -9: 1.3, -8: 2.5, -7: 9.5, -6: 28.5,
             -5: 46.3, -4: 60.9, -3: 77.4, -2: 188.9, -1: 284.1, 0: 325.3, 1: 129.3,
             2: 124.3, 3: 104.0, 4: 50.7, 5: 41.8, 6: 32.3, 7: 6.3, 8: 7.0, 9: 10.1,
             10: 27.3, 11: 20.3, 12: 17.8, 13: 13.9, 14: 22.2, 15: 3.8}

zpath = DATA / "StraussShipwrecks.zip"
if not zpath.exists():
    r = requests.get(URL, timeout=120)
    r.raise_for_status()
    zpath.write_bytes(r.content)
blob = zpath.read_bytes()
print("zip bytes", len(blob))
print("zip sha256", hashlib.sha256(blob).hexdigest())

with zipfile.ZipFile(io.BytesIO(blob)) as z:
    xlsx = z.read("StraussShipwrecks.xlsx")
wb = openpyxl.load_workbook(io.BytesIO(xlsx), read_only=True, data_only=True)
rows = list(wb["Shipwrecks"].iter_rows(values_only=True))
df = pd.DataFrame(rows[1:], columns=rows[0])
early = pd.to_numeric(df["Earliest date"], errors="coerce")
late = pd.to_numeric(df["Latest date"], errors="coerce")
both = early.notna() & late.notna()
e = early[both].to_numpy(float)
l = late[both].to_numpy(float)
n = len(e)
print("records", len(df), "| with earliest and latest date", n,
      "| only one", int((early.notna() ^ late.notna()).sum()),
      "| neither", int((early.isna() & late.isna()).sum()))
assert (l >= e).all(), "a latest date precedes its earliest date"
print(f"earliest date in the file {e.min():.0f} | latest {l.max():.0f}")
page = requests.get("https://oxrep.classics.ox.ac.uk/databases/shipwrecks_database/", timeout=120)
page.raise_for_status()
listed = int(re.search(r"Showing records\s+1\s*-\s*20\s+of\s+(\d+)", re.sub(r"<[^>]+>", " ", page.text)).group(1))
print("records on the OxREP catalogue page", listed, "| matches the file:", listed == len(df))

# Century k covers the interval (k*100, (k+1)*100] on a signed-year axis; k = 0 is AD 1-100.
# A range is spread uniformly over [earliest, latest]; a single-year date goes wholly to its century.
# The bins are taken from the data so that no part of any range falls outside them.
ks = np.arange(int(np.floor(e.min() / 100)) - 1, int(np.ceil(l.max() / 100)) + 1)
lo, hi = ks * 100.0, ks * 100.0 + 100.0


def equal_probability(e, l):
    h = np.zeros(len(ks))
    for a, b in zip(e, l):
        if b > a:
            h += np.clip(np.minimum(b, hi) - np.maximum(a, lo), 0, None) / (b - a)
        else:
            h[(a > lo) & (a <= hi)] += 1
    return h


prob = equal_probability(e, l)
mid = (e + l) / 2
midh = np.array([((mid > a) & (mid <= b)).sum() for a, b in zip(lo, hi)], float)
print(f"wrecks placed: equal probability {prob.sum():.1f}, midpoint {midh.sum():.0f} of {n}")
assert abs(prob.sum() - n) < 1e-6 and midh.sum() == n, "some dated wrecks fell outside the bins"

pub = np.array([PUBLISHED.get(int(k), 0.0) for k in ks])
pub_share = 100 * pub / pub.sum()
share = 100 * prob / prob.sum()
mid_share = 100 * midh / midh.sum()


def label(k):
    return f"AD {k*100+1}-{k*100+100}" if k >= 0 else f"{-k*100}-{-k*100-99} BC"


print(f"\n{'century':>16s} {'pub n':>7s} {'ours n':>7s} {'pub %':>6s} {'ours %':>6s} {'diff':>6s}")
for i, k in enumerate(ks):
    if pub[i] > 0 or prob[i] >= 0.5:
        print(f"{label(int(k)):>16s} {pub[i]:7.1f} {prob[i]:7.1f} {pub_share[i]:6.2f} {share[i]:6.2f} {share[i]-pub_share[i]:+6.2f}")

order = ks[np.argsort(share)[::-1][:2]]
porder = ks[np.argsort(pub_share)[::-1][:2]]
worst = int(np.argmax(np.abs(share - pub_share)))
maxdiff = abs(share[worst] - pub_share[worst])
a_ok = list(order) == [0, -1] and list(porder) == [0, -1]
b_ok = maxdiff <= 1.5
print(f"\ntwo tallest centuries, ours: {label(int(order[0]))}, {label(int(order[1]))}")
print(f"largest share difference: {maxdiff:.2f} percentage points ({label(int(ks[worst]))})")
print("criterion (a)", "met" if a_ok else "NOT met", "| criterion (b)", "met" if b_ok else "NOT met")
print("VERDICT", "PASS" if a_ok and b_ok else "FAIL")

# Not part of the criterion: what the dating method does to the same wrecks.
at = lambda h, k: h[list(ks).index(k)]
for name, h in (("equal probability", prob), ("midpoint", midh)):
    print(f"{name:>18s}: 100-1 BC {at(h,-1):6.1f} | AD 1-100 {at(h,0):6.1f} | AD 101-200 {at(h,1):6.1f}"
          f" | peak {label(int(ks[np.argmax(h)]))}")
w = l - e
print(f"dated to within <=100 yr: {(w <= 100).sum()} of {n} ({100*(w <= 100).mean():.1f} %); Wilson: 1,062 of 1,646 ({100*1062/1646:.1f} %)")
print(f"dated to within <= 50 yr: {(w <= 50).sum()} of {n} ({100*(w <= 50).mean():.1f} %); Wilson:   596 of 1,646 ({100*596/1646:.1f} %)")
print(f"widths of exactly 50 yr: {(w == 50).sum()} | exactly 100 yr: {(w == 100).sum()}")
for t in (49, 50, 99, 100):
    print(f"   share with range < {t}: {100*(w < t).mean():.2f} %    <= {t}: {100*(w <= t).mean():.2f} %")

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
sel = (ks >= -10) & (ks <= 14)
x = ks[sel] * 100 + 50
fig, ax = plt.subplots()
ax.bar(x, share[sel], width=88, color=NAVY, label=f"computed, OxREP 1.0, equal probability (n = {n:,})")
ax.plot(x, pub_share[sel], "o", ms=8, color=GOLD, label="published, Wilson 2011 fig. 2.3 (n = 1,646)")
ax.step(x, mid_share[sel], where="mid", color=GREY, lw=1.4, label="same wrecks placed at the mid-point of their range")
ticks = [-1000, -500, 0, 500, 1000, 1500]
ax.set_xticks(ticks, ["1000 BC", "500 BC", "BC | AD", "AD 500", "AD 1000", "AD 1500"])
ax.set_ylabel("share of dated wrecks per century (%)")
ax.set_title("Mediterranean shipwrecks by century, rebuilt from the OxREP database")
ax.legend(frameon=False, loc="upper left", fontsize=11)
ax.set_ylim(0, max(share[sel].max(), mid_share[sel].max()) * 1.28)
fig.tight_layout()
fig.savefig(OUT)
print("figure written", OUT.name)
```

## Output

```text
zip bytes 358706
zip sha256 21ba9bc4a75988a600db8a46bea9e44be6001ad5519c8ce661b24013ef458587
records 1784 | with earliest and latest date 1717 | only one 1 | neither 66
earliest date in the file -2500 | latest 1800
records on the OxREP catalogue page 1784 | matches the file: True
wrecks placed: equal probability 1717.0, midpoint 1717 of 1717

         century   pub n  ours n  pub % ours %   diff
    2300-2201 BC     0.0     0.6   0.00   0.04  +0.04
    2200-2101 BC     0.0     0.6   0.00   0.04  +0.04
    1800-1701 BC     0.0     0.8   0.00   0.05  +0.05
    1700-1601 BC     0.0     0.7   0.00   0.04  +0.04
    1600-1501 BC     0.0     1.5   0.00   0.09  +0.09
    1500-1401 BC     3.2     2.7   0.19   0.16  -0.04
    1400-1301 BC     2.5     2.2   0.15   0.13  -0.02
    1300-1201 BC     2.5     2.2   0.15   0.13  -0.02
    1200-1101 BC     2.5     2.0   0.15   0.12  -0.03
    1100-1001 BC     0.0     0.5   0.00   0.03  +0.03
      900-801 BC     1.3     1.0   0.08   0.06  -0.02
      800-701 BC     2.5     2.0   0.15   0.12  -0.04
      700-601 BC     9.5     9.2   0.58   0.53  -0.04
      600-501 BC    28.5    29.2   1.73   1.70  -0.03
      500-401 BC    46.3    46.4   2.81   2.70  -0.11
      400-301 BC    60.9    61.2   3.70   3.56  -0.13
      300-201 BC    77.4    77.2   4.70   4.50  -0.20
      200-101 BC   188.9   191.7  11.47  11.17  -0.31
        100-1 BC   284.1   284.8  17.25  16.59  -0.67
        AD 1-100   325.3   342.8  19.76  19.96  +0.21
      AD 101-200   129.3   156.4   7.85   9.11  +1.26
      AD 201-300   124.3   137.7   7.55   8.02  +0.47
      AD 301-400   104.0   106.6   6.32   6.21  -0.11
      AD 401-500    50.7    55.4   3.08   3.23  +0.15
      AD 501-600    41.8    41.8   2.54   2.44  -0.10
      AD 601-700    32.3    31.8   1.96   1.85  -0.11
      AD 701-800     6.3     5.2   0.38   0.30  -0.08
      AD 801-900     7.0     6.2   0.43   0.36  -0.07
     AD 901-1000    10.1    10.6   0.61   0.61  +0.00
    AD 1001-1100    27.3    27.5   1.66   1.60  -0.06
    AD 1101-1200    20.3    20.7   1.23   1.20  -0.03
    AD 1201-1300    17.8    18.0   1.08   1.05  -0.04
    AD 1301-1400    13.9    13.3   0.84   0.77  -0.07
    AD 1401-1500    22.2    22.1   1.35   1.29  -0.06
    AD 1501-1600     3.8     2.8   0.23   0.16  -0.07

two tallest centuries, ours: AD 1-100, 100-1 BC
largest share difference: 1.26 percentage points (AD 101-200)
criterion (a) met | criterion (b) met
VERDICT PASS
 equal probability: 100-1 BC  284.8 | AD 1-100  342.8 | AD 101-200  156.4 | peak AD 1-100
          midpoint: 100-1 BC  263.0 | AD 1-100  305.0 | AD 101-200  266.0 | peak AD 1-100
dated to within <=100 yr: 1113 of 1717 (64.8 %); Wilson: 1,062 of 1,646 (64.5 %)
dated to within <= 50 yr: 626 of 1717 (36.5 %); Wilson:   596 of 1,646 (36.2 %)
widths of exactly 50 yr: 260 | exactly 100 yr: 247
   share with range < 49: 19.98 %    <= 49: 21.32 %
   share with range < 50: 21.32 %    <= 50: 36.46 %
   share with range < 99: 42.63 %    <= 99: 50.44 %
   share with range < 100: 50.44 %    <= 100: 64.82 %
figure written first-light.png
```

## Verdict

**Partial.** Both curves peak in AD 1-100 with 100-1 BC second. The largest difference in any century's share is about 1.3 points, in AD 101-200 (computed 9.11%, figure-read about 7.9%). AD 1-100 is computed as 19.96% against about 19.8%; 100-1 BC is 16.59% against about 17.3%. These are different populations, 1,717 versus 1,646 dated wrecks. The earlier inclusive dating-range target missed the 0.5-point tolerance: 36.46% versus 20% and 64.82% versus 42.6%. Replacing that target with this comparison is not a correction of invalid input. The script's executable code and its historical PASS output are retained; they test only the replacement criterion. Rework corrects only the docstring's sum from 1646.6 to the recorded 1646.5, with no code change.

The comparison tests the method and the broad shape across two states of one data collection. It does not test the underlying dates, and it says nothing about volumes of ancient trade.

## Where the published bar heights come from

The fixed target was read from the figure image as extracted with poppler's `pdfimages`. The script below re-reads it using only Python packages; it differs on 6 of 29 bars by at most 0.7 wrecks, about one pixel. Neither reading changes the script's numerical tolerance result; the reviewed outcome remains partial.

Review and rework status: the dated Bench probe below closes current pypdf installation/import/call evidence. The original poppler version and extraction command remain unrecorded. The retained digitising script is not rerun in rework. The recorded 63 seconds is displayed as 2 minutes rounded up; it excludes the separate published-figure extraction. The PDF was opened during review and its figure 2.3 caption on printed page 35 confirms n=1,646; numerical bar heights remain figure-read estimates, not a published table.

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "numpy==2.5.5",
#     "pillow==13.0.0",
#     "pypdf==7.2.0",
#     "requests==2.34.2",
# ]
# ///
"""Read the bar heights of Wilson 2011, Figure 2.3 (wrecks per century, n = 1,646).

Downloads a posted copy of the chapter, takes the figure's embedded raster from the
fifth PDF page, and measures each bar against the figure's own gridlines (0 and 350).
No shipwreck data are read here.

usage: uv run --script digitise_fig23.py <empty download folder>
"""
import hashlib
import io
import pathlib
import sys

import numpy as np
import requests
from PIL import Image
from pypdf import PdfReader

URL = ("https://www.ancientportsantiques.com/wp-content/uploads/Documents/AUTHORS/"
       "Wilson2011-MedShipping.pdf")
dest = pathlib.Path(sys.argv[1])
dest.mkdir(parents=True, exist_ok=True)
path = dest / "wilson2011.pdf"
if not path.exists():
    r = requests.get(URL, timeout=180)
    r.raise_for_status()
    path.write_bytes(r.content)
blob = path.read_bytes()
print("chapter pdf bytes", len(blob), "sha256", hashlib.sha256(blob).hexdigest())

page = PdfReader(io.BytesIO(blob)).pages[4]
images = [i.image for i in page.images]
print("images on page 5:", [(im.size, im.mode) for im in images])
img = max(images, key=lambda im: im.size[0] * im.size[1]).convert("RGBA")
bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
a = np.asarray(Image.alpha_composite(bg, img).convert("RGB")).astype(int)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
purple = (b - g > 50) & (r - g > 10)
grey = (abs(r - g) < 12) & (abs(g - b) < 12) & (r < 200) & (r > 80)

rows = np.where(grey[:, 200:1850].mean(axis=1) > 0.6)[0]
grid = [float(x.mean()) for x in np.split(rows, np.where(np.diff(rows) > 1)[0] + 1) if len(x)]
print("gridline rows", [round(v, 1) for v in grid])
y350, y0 = grid[0], grid[-1]
per_px = 350 / (y0 - y350)

cols = np.where(purple.sum(axis=0) > 0)[0]
bars = [x for x in np.split(cols, np.where(np.diff(cols) > 1)[0] + 1) if len(x) > 20]
out = [(float(bar.mean()), (y0 - float(np.median([np.argmax(purple[:, c]) for c in bar[5:-5]]))) * per_px)
       for bar in bars]

# bars sit on a regular pitch; the AD 1-100 bar is the tallest one
pitch = np.median([d for d in np.diff([c for c, _ in out]) if d < 70])
peak = max(out, key=lambda t: t[1])[0]
table = {int(round((c - peak) / pitch)): h for c, h in out}
print("bars", len(table), "| sum of bar heights", round(sum(table.values()), 1), "(figure caption n = 1646)")
print("this extraction =", {k: round(float(v), 1) for k, v in sorted(table.items())})

# the target fixed in first_light.py, read from the same raster extracted with poppler's pdfimages
FIXED = {-15: 3.2, -14: 2.5, -13: 2.5, -12: 2.5, -9: 1.3, -8: 2.5, -7: 9.5, -6: 28.5,
         -5: 46.3, -4: 60.9, -3: 77.4, -2: 188.9, -1: 284.1, 0: 325.3, 1: 129.3,
         2: 124.3, 3: 104.0, 4: 50.7, 5: 41.8, 6: 32.3, 7: 6.3, 8: 7.0, 9: 10.1,
         10: 27.3, 11: 20.3, 12: 17.8, 13: 13.9, 14: 22.2, 15: 3.8}
assert set(FIXED) == set(table)
d = {k: abs(round(float(table[k]), 1) - v) for k, v in FIXED.items()}
print("fixed target sum", round(sum(FIXED.values()), 1), "| bars that differ", sum(x > 0.05 for x in d.values()),
      "| largest difference", round(max(d.values()), 2), "wrecks | one pixel is", round(float(per_px), 2), "wrecks")
```

```text
chapter pdf bytes 10966357 sha256 6654168e6a07b7a7e9b2877f5d228c0a465795777751cd34e9f1984abee38c10
images on page 5: [((1896, 674), 'RGBA'), ((1896, 674), 'RGBA')]
gridline rows [13.0, 91.5, 170.5, 249.5, 328.0, 406.5, 485.5, 565.0]
bars 29 | sum of bar heights 1642.8 (figure caption n = 1646)
this extraction = {-15: 3.2, -14: 2.5, -13: 2.5, -12: 1.9, -9: 1.3, -8: 2.5, -7: 9.5, -6: 27.9, -5: 46.3, -4: 60.2, -3: 77.4, -2: 188.9, -1: 284.1, 0: 325.3, 1: 129.3, 2: 124.3, 3: 104.0, 4: 50.7, 5: 41.8, 6: 32.3, 7: 5.7, 8: 6.3, 9: 10.1, 10: 27.3, 11: 20.3, 12: 17.8, 13: 13.3, 14: 22.2, 15: 3.8}
fixed target sum 1646.5 | bars that differ 6 | largest difference 0.7 wrecks | one pixel is 0.63 wrecks
```

One thing for a reader to check against the printed page: the chapter's text describes second and third century numbers as under a third of the first century column, while the bars as read here stand at about 0.4 of it.

## Menu dry runs, not part of the criterion

Run once with `uv run --managed-python --script menu_checks.py work/first-light/data/StraussShipwrecks.zip <download folder>`.

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "numpy==2.5.5",
#     "pandas==3.1.2",
#     "openpyxl==3.1.5",
#     "requests==2.34.2",
# ]
# ///
"""Dry runs behind menu asks in the maritime pack. Not part of the pass criterion.

No wreck coordinates are read into output.

usage: uv run --script menu_checks.py <StraussShipwrecks.zip> <download folder>
"""
import gzip
import io
import pathlib
import sys
import zipfile

import numpy as np
import openpyxl
import pandas as pd
import requests

S = requests.Session()
S.headers["User-Agent"] = "research-bench/0.1"
dest = pathlib.Path(sys.argv[2])
dest.mkdir(parents=True, exist_ok=True)


def sheet(blob, name):
    wb = openpyxl.load_workbook(io.BytesIO(blob), read_only=True, data_only=True)
    rows = list(wb[name].iter_rows(values_only=True))
    return pd.DataFrame(rows[1:], columns=rows[0])


with zipfile.ZipFile(sys.argv[1]) as z:
    v1 = sheet(z.read("StraussShipwrecks.xlsx"), "Shipwrecks")
URL21 = ("https://oxrep.site.ox.ac.uk/sites/g/files/vzsiac3281/files/"
         "oxrep_shipwrecks_database_2.1_march_2017.xlsx")
p = dest / "oxrep21.xlsx"
if not p.exists():
    r = S.get(URL21, timeout=300)
    r.raise_for_status()
    p.write_bytes(r.content)
blob = p.read_bytes()
v2 = sheet(blob, "Shipwrecks")
am = sheet(blob, "Amphorae")
both = lambda d, a, b: (pd.to_numeric(d[a], errors="coerce").notna() & pd.to_numeric(d[b], errors="coerce").notna()).sum()
print("release 1.0: wrecks", len(v1), "| both dates", both(v1, "Earliest date", "Latest date"))
print("release 2.1: wrecks", len(v2), "| both dates", both(v2, "Earliest Date", "Latest Date"), "| amphora rows", len(am))

# blanket ranges that many wrecks share
e = pd.to_numeric(v1["Earliest date"], errors="coerce")
l = pd.to_numeric(v1["Latest date"], errors="coerce")
m = e.notna() & l.notna()
pairs = pd.Series(list(zip(e[m].astype(int), l[m].astype(int)))).value_counts()
print("most shared date ranges in 1.0 (earliest, latest): wrecks")
print(pairs.head(8).to_string())

# uncertainty on the century counts: draw one year per wreck, many times
rng = np.random.default_rng(1)
a, b = e[m].to_numpy(float), l[m].to_numpy(float)
draws = a + rng.random((5000, len(a))) * (b - a)
for lo, label in ((-100, "100-1 BC"), (0, "AD 1-100"), (100, "AD 101-200")):
    c = ((draws > lo) & (draws <= lo + 100)).sum(axis=1)
    print(f"{label}: mean {c.mean():.1f}, 95% of 5000 draws between {np.percentile(c, 2.5):.0f} and {np.percentile(c, 97.5):.0f}")
first = ((draws > 0) & (draws <= 100)).sum(axis=1)
before = ((draws > -100) & (draws <= 0)).sum(axis=1)
print("draws in which AD 1-100 holds more wrecks than 100-1 BC:", int((first > before).sum()), "of 5000")

# amphora type spellings
t = am["Amphora type"].dropna().astype(str).str.strip()
t = t[t != ""]
counts = t.value_counts()
print("distinct amphora type strings", len(counts))
for s in ("Dr 2-4", "Dressel 2-4", "Greco-Italic", "Graeco-Italic"):
    print(f"  {s!r}: {int(counts.get(s, 0))} rows")
d = pd.to_numeric(v2["Max depth"], errors="coerce")
print("2.1 wrecks with a maximum depth", int(d.notna().sum()), "| deeper than 200 m", int((d > 200).sum()))
print("2.1 wrecks with 'Sea area' blank", int(v2["Sea area"].isna().sum() + (v2["Sea area"].astype(str).str.strip() == "").sum()))

# bathymetry with its source, at an arbitrary open-water point (not a site)
r = S.get("https://rest.emodnet-bathymetry.eu/depth_sample", params={"geom": "POINT(18.0 36.0)"}, timeout=120)
r.raise_for_status()
j = r.json()
print("EMODnet depth sample at 18.0E 36.0N:", {k: j.get(k) for k in ("min", "max", "avg")},
      "| source fields:", sorted(k for k in j if k not in ("min", "max", "avg", "stdev", "smoothed")))

g = S.get("https://atlantides.org/downloads/pleiades/dumps/pleiades-places-latest.csv.gz", timeout=300)
g.raise_for_status()
pl = pd.read_csv(io.BytesIO(gzip.decompress(g.content)), dtype=str, keep_default_na=False)
port = pl[pl["featureTypes"].str.contains(r"\bport\b|harbou?r|anchorage", case=False)]
print("Pleiades places", len(pl), "| with a port, harbour or anchorage feature type", len(port))
```

```text
release 1.0: wrecks 1784 | both dates 1717
release 2.1: wrecks 1818 | both dates 1751 | amphora rows 887
most shared date ranges in 1.0 (earliest, latest): wrecks
(-150, 400)    96
(1, 100)       85
(-100, -1)     48
(1, 200)       28
(200, 300)     24
(-100, -25)    22
(100, 200)     21
(-125, -75)    19
100-1 BC: mean 284.9, 95% of 5000 draws between 270 and 301
AD 1-100: mean 342.7, 95% of 5000 draws between 326 and 359
AD 101-200: mean 156.5, 95% of 5000 draws between 142 and 171
draws in which AD 1-100 holds more wrecks than 100-1 BC: 5000 of 5000
distinct amphora type strings 416
  'Dr 2-4': 23 rows
  'Dressel 2-4': 20 rows
  'Greco-Italic': 14 rows
  'Graeco-Italic': 12 rows
2.1 wrecks with a maximum depth 416 | deeper than 200 m 15
2.1 wrecks with 'Sea area' blank 1126
EMODnet depth sample at 18.0E 36.0N: {'min': -4089.2, 'max': -4075.0, 'avg': -4080.2} | source fields: ['elementarySurfaces', 'interpolationType', 'reference', 'smoothedOffset']
Pleiades places 42545 | with a port, harbour or anchorage feature type 295
```

## Care

The catalogue page states that its coordinates are not to be taken as accurate, because excavators do not reveal precise locations, to prevent pillaging. These scripts print no coordinates and put none on the figure. Keep it that way.


## Bench probe

2026-12-04, macOS arm64. This shared probe pins the union of the four benches; the argument selects the tools called for this subfield. Each listed Python package was imported and called. Requests constructs a prepared request offline; this does not claim to test any remote service. uv was versioned and used to locate the managed interpreter. No administrator access was required.

Save the following as `bench_probe.py` at the bench root. Command as run, with paths relative to that root:

```sh
env UV_CACHE_DIR="$PWD/rework/env/uv-cache" UV_PYTHON_INSTALL_DIR="$PWD/rework/env/uv-python" MPLCONFIGDIR="$PWD/rework/env/mpl" XDG_CACHE_HOME="$PWD/rework/env/cache" PROJ_USER_WRITABLE_DIRECTORY="$PWD/rework/env/proj" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --managed-python --script bench_probe.py maritime > rework-maritime.out 2> rework-maritime.err
```

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#   "numpy==2.5.5", "pandas==3.1.2", "matplotlib==3.11.2",
#   "requests==2.34.2", "openpyxl==3.1.5", "pillow==13.0.0",
#   "pypdf==7.2.0", "shapely==2.2.0", "pyproj==3.8.0",
#   "networkx==3.7", "scipy==1.18.1", "zstandard==0.25.0",
# ]
# ///
"""Offline calls for the four archaeology benches; run from the bench root."""
import importlib
import importlib.metadata
import io
import pathlib
import platform
import subprocess
import sys

TOOLS = {
    "maritime": ["numpy", "pandas", "openpyxl", "matplotlib", "requests", "pillow", "pypdf"],
    "heritage": ["requests", "pandas", "numpy", "shapely", "pyproj", "openpyxl", "matplotlib"],
    "computational": ["networkx", "numpy", "scipy", "pandas", "matplotlib", "requests"],
    "collections": ["pandas", "requests", "numpy", "matplotlib", "zstandard"],
}
slug = sys.argv[1]
tools = TOOLS[slug]
dest = pathlib.Path("rework") / slug
dest.mkdir(parents=True, exist_ok=True)
print(f"bench {slug}; Python {platform.python_version()}; {platform.system()} {platform.machine()}")
for name in tools:
    module = importlib.import_module("PIL" if name == "pillow" else name)
    version = importlib.metadata.version(name)
    if name == "numpy":
        result = f"dot={int(module.dot([1, 2], [3, 4]))}"
    elif name == "pandas":
        frame = module.read_csv(io.StringIO("group,value\na,2\na,3\n"))
        result = f"grouped sum={int(frame.groupby('group').value.sum().loc['a'])}"
    elif name == "openpyxl":
        book = module.Workbook()
        book.active["A1"] = 42
        stream = io.BytesIO()
        book.save(stream)
        stream.seek(0)
        loaded = module.load_workbook(stream, read_only=True)
        result = f"xlsx roundtrip={loaded.active['A1'].value}"
        loaded.close()
        book.close()
    elif name == "matplotlib":
        module.use("Agg")
        pyplot = importlib.import_module("matplotlib.pyplot")
        fig, ax = pyplot.subplots(figsize=(2, 1), dpi=100)
        ax.plot([0, 1], [0, 1])
        path = dest / "probe.png"
        fig.savefig(path)
        pyplot.close(fig)
        result = f"saved PNG signature={path.read_bytes()[:8].hex()}"
    elif name == "requests":
        request = module.Request("GET", "https://example.org/", params={"probe": 1}).prepare()
        result = f"prepared {request.method} {request.url}"
    elif name == "pillow":
        image = importlib.import_module("PIL.Image")
        stream = io.BytesIO()
        image.new("RGB", (2, 3), "white").save(stream, format="PNG")
        stream.seek(0)
        with image.open(stream) as loaded:
            result = f"PNG roundtrip={loaded.size[0]}x{loaded.size[1]}"
    elif name == "pypdf":
        writer = module.PdfWriter()
        writer.add_blank_page(width=72, height=72)
        stream = io.BytesIO()
        writer.write(stream)
        stream.seek(0)
        reader = module.PdfReader(stream)
        result = f"PDF roundtrip pages={len(reader.pages)} width={int(reader.pages[0].mediabox.width)}"
    elif name == "shapely":
        geometry = importlib.import_module("shapely.geometry")
        result = f"point in polygon={geometry.box(0, 0, 1, 1).contains(geometry.Point(0.5, 0.5))}"
    elif name == "pyproj":
        x, y = module.Transformer.from_crs(4326, 3857, always_xy=True).transform(0, 0)
        result = f"EPSG:4326 to EPSG:3857 origin=({x:.1f}, {y:.1f})"
    elif name == "networkx":
        graph = module.path_graph(3)
        result = f"path midpoint betweenness={module.betweenness_centrality(graph)[1]:.1f}"
    elif name == "scipy":
        spatial = importlib.import_module("scipy.spatial")
        distance, index = spatial.cKDTree([[0, 0], [2, 0]]).query([0.5, 0])
        result = f"nearest distance={distance:.1f} index={index}"
    elif name == "zstandard":
        raw = b"archaeology bench"
        encoded = module.ZstdCompressor().compress(raw)
        result = f"zstd roundtrip={module.ZstdDecompressor().decompress(encoded) == raw}"
    else:
        raise AssertionError(name)
    print(f"{name}=={version}: {result}")
print(subprocess.check_output(["uv", "--version"], text=True).strip())
command = ["uv", "python", "find", "--managed-python", "3.12"]
found = subprocess.check_output(command, text=True).strip()
print(f"uv real call: managed Python found={pathlib.Path(found).is_file()}")
print("PROBE PASS")
```

Standard output:

```text
bench maritime; Python 3.12.15; Darwin arm64
numpy==2.5.5: dot=11
pandas==3.1.2: grouped sum=5
openpyxl==3.1.5: xlsx roundtrip=42
matplotlib==3.11.2: saved PNG signature=89504e470d0a1a0a
requests==2.34.2: prepared GET https://example.org/?probe=1
pillow==13.0.0: PNG roundtrip=2x3
pypdf==7.2.0: PDF roundtrip pages=1 width=72
uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
uv real call: managed Python found=True
PROBE PASS
```

The original first-light executable code, criteria and output above are unchanged; only the docstring sum was corrected as noted. This probe closes installation/import/call evidence for the tools it prints; it does not rerun the scientific result or change its outcome.

## Plot rerun, 2026-12-04

This copy of the original computation changes only the plotting title, legend, footnote and layout, plus the docstring's incorrect sum. It reuses the retained input ZIP, the original fixed figure-reading array, the same settings and the same pass criteria. It does not redigitise either reading. The numerical output retains the program's original formatting; the displayed digits of figure-read values do not imply that precision. Public prose rounds comparisons accordingly. An initial plotting-copy formatting error stopped at SyntaxError before loading data; literal newline escapes were replaced with actual line breaks before the successful run below.

Save as `rework_maritime_plot.py` at the bench root. Command as run:

```sh
env UV_CACHE_DIR="$PWD/rework/env/uv-cache" UV_PYTHON_INSTALL_DIR="$PWD/rework/env/uv-python" MPLCONFIGDIR="$PWD/rework/env/mpl" XDG_CACHE_HOME="$PWD/rework/env/cache" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --managed-python --script rework_maritime_plot.py bench/maritime/work/first-light/data rework/maritime.png > rework-maritime-plot.out 2> rework-maritime-plot.err
```

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "numpy==2.5.5",
#     "pandas==3.1.2",
#     "matplotlib==3.11.2",
#     "requests==2.34.2",
#     "openpyxl==3.1.5",
# ]
# ///
"""First light, maritime: rebuild the century curve of Mediterranean shipwrecks.

Published target: Wilson 2011, "Developments in Mediterranean shipping and maritime
trade from the Hellenistic period to AD 1000", in Robinson and Wilson (eds),
Maritime Archaeology and Ancient Trade in the Mediterranean, pp. 33-59, Figure 2.3:
wrecks per century, n = 1,646, each wreck spread with equal probability over every
year of its date range. Bar heights were read from the figure's embedded raster
(digitise_fig23.py; the stored reading sums to 1646.5 against the captioned 1,646).

Open data: OxREP shipwreck database, Strauss 2013, version 1.0 (frozen zip).
This is a later state of the same data collection than the one Wilson graphed, so
the comparison is of shares per century, not raw counts.

Pass criterion, fixed before any century total was computed from the data:
  (a) the tallest century is AD 1-100 and the second tallest 100-1 BC, in both;
  (b) no century's share of the whole differs from the published share by more
      than 1.5 percentage points.
Integrity checks, added later and not part of that criterion: the file holds the
1,784 records the OxREP catalogue page reports, and every dated wreck contributes
exactly one unit to the century totals.

Run from the bench root:  uv run --script work/first-light/first_light.py
"""

import hashlib
import io
import pathlib
import re
import sys
import zipfile

import matplotlib

matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
import pandas as pd
import requests

URL = "http://oxrep.classics.ox.ac.uk/docs/StraussShipwrecks.zip"
HERE = pathlib.Path(__file__).resolve().parent
DATA = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "data"
OUT = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "first-light.png"
DATA.mkdir(parents=True, exist_ok=True)

# Wilson 2011 Figure 2.3, wrecks per century. Key 0 = AD 1-100, -1 = 100-1 BC.
PUBLISHED = {-15: 3.2, -14: 2.5, -13: 2.5, -12: 2.5, -9: 1.3, -8: 2.5, -7: 9.5, -6: 28.5,
             -5: 46.3, -4: 60.9, -3: 77.4, -2: 188.9, -1: 284.1, 0: 325.3, 1: 129.3,
             2: 124.3, 3: 104.0, 4: 50.7, 5: 41.8, 6: 32.3, 7: 6.3, 8: 7.0, 9: 10.1,
             10: 27.3, 11: 20.3, 12: 17.8, 13: 13.9, 14: 22.2, 15: 3.8}

zpath = DATA / "StraussShipwrecks.zip"
if not zpath.exists():
    r = requests.get(URL, timeout=120)
    r.raise_for_status()
    zpath.write_bytes(r.content)
blob = zpath.read_bytes()
print("zip bytes", len(blob))
print("zip sha256", hashlib.sha256(blob).hexdigest())

with zipfile.ZipFile(io.BytesIO(blob)) as z:
    xlsx = z.read("StraussShipwrecks.xlsx")
wb = openpyxl.load_workbook(io.BytesIO(xlsx), read_only=True, data_only=True)
rows = list(wb["Shipwrecks"].iter_rows(values_only=True))
df = pd.DataFrame(rows[1:], columns=rows[0])
early = pd.to_numeric(df["Earliest date"], errors="coerce")
late = pd.to_numeric(df["Latest date"], errors="coerce")
both = early.notna() & late.notna()
e = early[both].to_numpy(float)
l = late[both].to_numpy(float)
n = len(e)
print("records", len(df), "| with earliest and latest date", n,
      "| only one", int((early.notna() ^ late.notna()).sum()),
      "| neither", int((early.isna() & late.isna()).sum()))
assert (l >= e).all(), "a latest date precedes its earliest date"
print(f"earliest date in the file {e.min():.0f} | latest {l.max():.0f}")
page = requests.get("https://oxrep.classics.ox.ac.uk/databases/shipwrecks_database/", timeout=120)
page.raise_for_status()
listed = int(re.search(r"Showing records\s+1\s*-\s*20\s+of\s+(\d+)", re.sub(r"<[^>]+>", " ", page.text)).group(1))
print("records on the OxREP catalogue page", listed, "| matches the file:", listed == len(df))

# Century k covers the interval (k*100, (k+1)*100] on a signed-year axis; k = 0 is AD 1-100.
# A range is spread uniformly over [earliest, latest]; a single-year date goes wholly to its century.
# The bins are taken from the data so that no part of any range falls outside them.
ks = np.arange(int(np.floor(e.min() / 100)) - 1, int(np.ceil(l.max() / 100)) + 1)
lo, hi = ks * 100.0, ks * 100.0 + 100.0


def equal_probability(e, l):
    h = np.zeros(len(ks))
    for a, b in zip(e, l):
        if b > a:
            h += np.clip(np.minimum(b, hi) - np.maximum(a, lo), 0, None) / (b - a)
        else:
            h[(a > lo) & (a <= hi)] += 1
    return h


prob = equal_probability(e, l)
mid = (e + l) / 2
midh = np.array([((mid > a) & (mid <= b)).sum() for a, b in zip(lo, hi)], float)
print(f"wrecks placed: equal probability {prob.sum():.1f}, midpoint {midh.sum():.0f} of {n}")
assert abs(prob.sum() - n) < 1e-6 and midh.sum() == n, "some dated wrecks fell outside the bins"

pub = np.array([PUBLISHED.get(int(k), 0.0) for k in ks])
pub_share = 100 * pub / pub.sum()
share = 100 * prob / prob.sum()
mid_share = 100 * midh / midh.sum()


def label(k):
    return f"AD {k*100+1}-{k*100+100}" if k >= 0 else f"{-k*100}-{-k*100-99} BC"


print(f"\n{'century':>16s} {'pub n':>7s} {'ours n':>7s} {'pub %':>6s} {'ours %':>6s} {'diff':>6s}")
for i, k in enumerate(ks):
    if pub[i] > 0 or prob[i] >= 0.5:
        print(f"{label(int(k)):>16s} {pub[i]:7.1f} {prob[i]:7.1f} {pub_share[i]:6.2f} {share[i]:6.2f} {share[i]-pub_share[i]:+6.2f}")

order = ks[np.argsort(share)[::-1][:2]]
porder = ks[np.argsort(pub_share)[::-1][:2]]
worst = int(np.argmax(np.abs(share - pub_share)))
maxdiff = abs(share[worst] - pub_share[worst])
a_ok = list(order) == [0, -1] and list(porder) == [0, -1]
b_ok = maxdiff <= 1.5
print(f"\ntwo tallest centuries, ours: {label(int(order[0]))}, {label(int(order[1]))}")
print(f"largest share difference: {maxdiff:.2f} percentage points ({label(int(ks[worst]))})")
print("criterion (a)", "met" if a_ok else "NOT met", "| criterion (b)", "met" if b_ok else "NOT met")
print("VERDICT", "PASS" if a_ok and b_ok else "FAIL")

# Not part of the criterion: what the dating method does to the same wrecks.
at = lambda h, k: h[list(ks).index(k)]
for name, h in (("equal probability", prob), ("midpoint", midh)):
    print(f"{name:>18s}: 100-1 BC {at(h,-1):6.1f} | AD 1-100 {at(h,0):6.1f} | AD 101-200 {at(h,1):6.1f}"
          f" | peak {label(int(ks[np.argmax(h)]))}")
w = l - e
print(f"dated to within <=100 yr: {(w <= 100).sum()} of {n} ({100*(w <= 100).mean():.1f} %); Wilson: 1,062 of 1,646 ({100*1062/1646:.1f} %)")
print(f"dated to within <= 50 yr: {(w <= 50).sum()} of {n} ({100*(w <= 50).mean():.1f} %); Wilson:   596 of 1,646 ({100*596/1646:.1f} %)")
print(f"widths of exactly 50 yr: {(w == 50).sum()} | exactly 100 yr: {(w == 100).sum()}")
for t in (49, 50, 99, 100):
    print(f"   share with range < {t}: {100*(w < t).mean():.2f} %    <= {t}: {100*(w <= t).mean():.2f} %")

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
sel = (ks >= -10) & (ks <= 14)
x = ks[sel] * 100 + 50
fig, ax = plt.subplots()
ax.bar(x, share[sel], width=88, color=NAVY, label=f"computed, OxREP 1.0, equal probability (n = {n:,})")
ax.plot(x, pub_share[sel], "o", ms=8, color=GOLD, label="read from Wilson 2011 fig. 2.3 (n = 1,646)")
ax.step(x, mid_share[sel], where="mid", color=GREY, lw=1.4, label="same wrecks placed at the mid-point of their range")
ticks = [-1000, -500, 0, 500, 1000, 1500]
ax.set_xticks(ticks, ["1000 BC", "500 BC", "BC | AD", "AD 500", "AD 1000", "AD 1500"])
ax.set_ylabel("share of dated wrecks per century (%)")
ax.set_title("Mediterranean wreck curves: different database populations")
ax.legend(frameon=False, loc="upper left", fontsize=11)
ax.set_ylim(0, max(share[sel].max(), mid_share[sel].max()) * 1.28)
fig.text(0.5, 0.015, "Two readings of the figure differ on 6 of 29 bars, by up to 0.7 wrecks (about one pixel).",
         ha="center", fontsize=10, color=NAVY)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(OUT)
print("figure written", OUT.name)
```

Standard output:

```text
zip bytes 358706
zip sha256 21ba9bc4a75988a600db8a46bea9e44be6001ad5519c8ce661b24013ef458587
records 1784 | with earliest and latest date 1717 | only one 1 | neither 66
earliest date in the file -2500 | latest 1800
records on the OxREP catalogue page 1784 | matches the file: True
wrecks placed: equal probability 1717.0, midpoint 1717 of 1717

         century   pub n  ours n  pub % ours %   diff
    2300-2201 BC     0.0     0.6   0.00   0.04  +0.04
    2200-2101 BC     0.0     0.6   0.00   0.04  +0.04
    1800-1701 BC     0.0     0.8   0.00   0.05  +0.05
    1700-1601 BC     0.0     0.7   0.00   0.04  +0.04
    1600-1501 BC     0.0     1.5   0.00   0.09  +0.09
    1500-1401 BC     3.2     2.7   0.19   0.16  -0.04
    1400-1301 BC     2.5     2.2   0.15   0.13  -0.02
    1300-1201 BC     2.5     2.2   0.15   0.13  -0.02
    1200-1101 BC     2.5     2.0   0.15   0.12  -0.03
    1100-1001 BC     0.0     0.5   0.00   0.03  +0.03
      900-801 BC     1.3     1.0   0.08   0.06  -0.02
      800-701 BC     2.5     2.0   0.15   0.12  -0.04
      700-601 BC     9.5     9.2   0.58   0.53  -0.04
      600-501 BC    28.5    29.2   1.73   1.70  -0.03
      500-401 BC    46.3    46.4   2.81   2.70  -0.11
      400-301 BC    60.9    61.2   3.70   3.56  -0.13
      300-201 BC    77.4    77.2   4.70   4.50  -0.20
      200-101 BC   188.9   191.7  11.47  11.17  -0.31
        100-1 BC   284.1   284.8  17.25  16.59  -0.67
        AD 1-100   325.3   342.8  19.76  19.96  +0.21
      AD 101-200   129.3   156.4   7.85   9.11  +1.26
      AD 201-300   124.3   137.7   7.55   8.02  +0.47
      AD 301-400   104.0   106.6   6.32   6.21  -0.11
      AD 401-500    50.7    55.4   3.08   3.23  +0.15
      AD 501-600    41.8    41.8   2.54   2.44  -0.10
      AD 601-700    32.3    31.8   1.96   1.85  -0.11
      AD 701-800     6.3     5.2   0.38   0.30  -0.08
      AD 801-900     7.0     6.2   0.43   0.36  -0.07
     AD 901-1000    10.1    10.6   0.61   0.61  +0.00
    AD 1001-1100    27.3    27.5   1.66   1.60  -0.06
    AD 1101-1200    20.3    20.7   1.23   1.20  -0.03
    AD 1201-1300    17.8    18.0   1.08   1.05  -0.04
    AD 1301-1400    13.9    13.3   0.84   0.77  -0.07
    AD 1401-1500    22.2    22.1   1.35   1.29  -0.06
    AD 1501-1600     3.8     2.8   0.23   0.16  -0.07

two tallest centuries, ours: AD 1-100, 100-1 BC
largest share difference: 1.26 percentage points (AD 101-200)
criterion (a) met | criterion (b) met
VERDICT PASS
 equal probability: 100-1 BC  284.8 | AD 1-100  342.8 | AD 101-200  156.4 | peak AD 1-100
          midpoint: 100-1 BC  263.0 | AD 1-100  305.0 | AD 101-200  266.0 | peak AD 1-100
dated to within <=100 yr: 1113 of 1717 (64.8 %); Wilson: 1,062 of 1,646 (64.5 %)
dated to within <= 50 yr: 626 of 1717 (36.5 %); Wilson:   596 of 1,646 (36.2 %)
widths of exactly 50 yr: 260 | exactly 100 yr: 247
   share with range < 49: 19.98 %    <= 49: 21.32 %
   share with range < 50: 21.32 %    <= 50: 36.46 %
   share with range < 99: 42.63 %    <= 99: 50.44 %
   share with range < 100: 50.44 %    <= 100: 64.82 %
figure written maritime.png
```

The output's PASS belongs to the unchanged replacement criterion, not the reviewed first-attempt outcome, which remains partial. The image was visually inspected, checked at 1200 by 672 pixels and 73,997 bytes, and copied over the page's existing receipt plot.



## Rework evidence, 2026-12-04

Save the following as `evidence_checks.py` at the bench root. Commands as run:

```sh
env UV_CACHE_DIR="$PWD/rework/env/uv-cache" UV_PYTHON_INSTALL_DIR="$PWD/rework/env/uv-python" MPLCONFIGDIR="$PWD/rework/env/mpl" XDG_CACHE_HOME="$PWD/rework/env/cache" uv run --managed-python --script evidence_checks.py plot > rework-plot-evidence.out 2> rework-plot-evidence.err
env UV_CACHE_DIR="$PWD/rework/env/uv-cache" UV_PYTHON_INSTALL_DIR="$PWD/rework/env/uv-python" MPLCONFIGDIR="$PWD/rework/env/mpl" XDG_CACHE_HOME="$PWD/rework/env/cache" uv run --managed-python --script evidence_checks.py timings > rework-timings-evidence.out 2> rework-timings-evidence.err
```

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = ["pillow==13.0.0"]
# ///
"""Read retained provenance, timing and the one saved API response; no network."""
import datetime
import hashlib
import json
import math
import pathlib
import sys

from PIL import Image

job = sys.argv[1]
if job == "heritage":
    paths = [
        "prior/work/heritage/code/first_light.py",
        "prior/work/heritage/run.log",
        "prior/heritage.json",
        "src/heritage/first_light.py",
        "logs/heritage.out",
    ]
    for name in paths:
        path = pathlib.Path(name)
        blob = path.read_bytes()
        stamp = datetime.datetime.fromtimestamp(path.stat().st_mtime, datetime.timezone.utc)
        print(f"{name}: mtime={stamp.isoformat()} sha256={hashlib.sha256(blob).hexdigest()}")
        if path.suffix == ".py":
            for i, line in enumerate(blob.decode().splitlines(), 1):
                if "CUTOFF =" in line or "keep = df[" in line or "tree.query_nearest" in line:
                    print(f"  {i}: {line.strip()}")
        elif name.endswith(("run.log", "heritage.out")):
            print("  " + blob.decode().splitlines()[0])
    print("Earliest retained script has all three choices, but its mtime follows the earliest retained result log.")
    print("File times do not identify which edits followed a result; choice order is not recorded.")
elif job == "zenodo":
    raw = pathlib.Path("rework-zenodo.out").read_text()
    body, status = raw.rsplit("\nHTTP_STATUS=", 1)
    print(f"saved curl HTTP status={status.strip()}")
    record = json.loads(body)
    print(f"record={record['id']} version={record['metadata']['version']} revision={record['revision']}")
    for item in record["files"]:
        print(f"{item['key']}: bytes={item['size']} {item['checksum']}")
    name = "museum_list_final_v3.csv"
    path = pathlib.Path("bench/collections/work/first-light/data") / name
    digest = "md5:" + hashlib.md5(path.read_bytes()).hexdigest()
    expected = next(item["checksum"] for item in record["files"] if item["key"] == name)
    print(f"retained CSV {digest}; matches current API={digest == expected}")
elif job == "timings":
    for slug in ("maritime", "heritage", "computational", "collections"):
        seconds = int(pathlib.Path(f"logs/{slug}.seconds").read_text())
        warm = int(pathlib.Path(f"logs/{slug}.warm.seconds").read_text())
        print(f"{slug}: recorded cold={seconds}s, warm={warm}s, rounded-up cold minutes={math.ceil(seconds / 60)}")
    print("src/timed.sh starts its cold timer before uv run in a new bench with empty Python/package caches.")
    print("The recorded figure covers environment build plus first result, not investigation or later bench probes.")
elif job == "plot":
    path = pathlib.Path("rework/maritime.png")
    with Image.open(path) as image:
        print(f"maritime plot: {image.width}x{image.height}; bytes={path.stat().st_size}")
        assert image.size == (1200, 672)
    assert path.stat().st_size < 200000
    print("plot dimensions and size PASS")
else:
    raise ValueError(job)
```

Standard output from the checks, in command order:

```text
maritime plot: 1200x672; bytes=73997
plot dimensions and size PASS
maritime: recorded cold=63s, warm=4s, rounded-up cold minutes=2
heritage: recorded cold=272s, warm=56s, rounded-up cold minutes=5
computational: recorded cold=149s, warm=3s, rounded-up cold minutes=3
collections: recorded cold=171s, warm=2s, rounded-up cold minutes=3
src/timed.sh starts its cold timer before uv run in a new bench with empty Python/package caches.
The recorded figure covers environment build plus first result, not investigation or later bench probes.
```

The plot check reads the regenerated image. Its data and original criteria are unchanged; the figure now labels the published points as readings and discloses the maximum disagreement between the two retained readings. Partial remains partial.

The timing files and the retained timing wrapper identify the cold run unambiguously. Displayed minutes remain whole numbers rounded up from that first result; later probe installation, debugging and plot work are excluded.

Run on 2026-12-04, macOS arm64, Python 3.12.15, from an empty bench folder. Reviewed verdict: **partial**. The replacement century comparison meets its numerical tests; the earlier dating-range target failed, and Wilson's 1,646-record population was not reproduced by the later 1,717 dated records.

