# Archaeological science and provenance: obsidian re-sourcing receipt

Run on 2026-12-04, macOS arm64, Python 3.12.15, from an empty bench folder. Verdict: **pass**.

## Published result

Frahm E, Saribekyan M, Mkrtchyan S, Furquim L, Avagyan A, Sahakyan L, Azatyan K, Roberts P and colleagues. 2024. "Increasing obsidian diversity during the Chalcolithic Period at Yeghegis-1 Rockshelter (Armenia) reveals shifts in land use and social networks". Scientific Reports. https://doi.org/10.1038/s41598-024-59661-9 (CC BY).

The article sources 2,141 excavated obsidian artefacts by portable XRF with linear discriminant analysis (XLSTAT) trained on geological reference specimens, using eight calibrated elements and eight ratios. Table 2 (https://www.nature.com/articles/s41598-024-59661-9/tables/2) gives counts by source and unit. Supplementary Information S1 (https://static-content.springer.com/esm/art%3A10.1038%2Fs41598-024-59661-9/MediaObjects/41598_2024_59661_MOESM1_ESM.pdf) prints the reference specimens, the artefact measurements and each artefact's assigned source, with the XLSTAT settings.

## What was run here

The two tables are read out of the 114-page PDF with `pdfplumber`, and the classification is rebuilt in NumPy: linear discriminant analysis with a pooled within-class covariance and class weights set so every source carries equal total weight. The elements are printed as integers, so ratios are recomputed from the rounded values.

## Checks

- Parse check, using only published labels: 261 reference rows (the article reports 260 training and 1 validation), and published artefact labels aggregated by source equal Table 2 exactly in units 1/1, 2/2, 3/2, 4/1, 4/2 and 5 (1,090 artefacts).
- B, fixed before the classifier was first run: the same source area as the published assignment for at least 99% of tabulated artefacts.
- C, fixed at the same time: in the parse-checked units, no more than 1% of artefacts would have to move to turn the recomputed counts into Table 2.

The other parsed units do not match Table 2 even with the supplement's labels: units 2/1 and 3/1 each differ by one extra Gegham artefact, and units 1/2 and 0 differ more (324 against 255 and 234 against 179 artefacts). S1 tabulates 2,379 artefacts; Table 2 totals 2,141 excavated-context artefacts with exclusions. The run has not reconciled those exclusions or mixed/collapse context labels. These are differences between parsed selections and the printed counts, not evidence of an error in the paper.

## How to rerun

With uv already installed, save both complete scripts below side by side in `work/first-light/`, creating that folder first. Run this command from the bench root. The main script's header pins the direct packages and sets a cutoff date for the ones underneath:

```sh
uv run --managed-python --script work/first-light/source.py
```

Resolved packages on the run (`uv export --script`):

```text
beautifulsoup4==4.15.0
certifi==2026.11.20
cffi==2.1.1 ; platform_python_implementation != 'PyPy'
charset-normalizer==3.5.3
contourpy==1.4.0
cryptography==51.0.1
cycler==0.12.1
fonttools==4.69.1
idna==3.21
kiwisolver==1.5.1
lxml==6.2.1
matplotlib==3.11.2
numpy==2.5.5
packaging==26.4
pandas==3.1.2
pdfminer-six==20260107
pdfplumber==0.11.11
pillow==13.0.0
pycparser==3.12 ; implementation_name != 'PyPy' and platform_python_implementation != 'PyPy'
pyparsing==3.3.3
pypdfium2==5.15.2
python-dateutil==4.0.0
requests==2.34.2
scipy==1.18.1
soupsieve==4.1.4
typing-extensions==4.16.0
tzdata==2026.6
urllib3==2.8.0
```

## Scripts

`work/first-light/parse_s1.py`

```python
"""Parse the two data tables in Supplementary Information S1 of Frahm et al. 2024 from the
page text of the PDF (pdfplumber): the geological reference specimens and the artefacts."""
import re

import pandas as pd

GROUPS = ["Aghvorik", "Arteni", "Chikiani", "Gegham 1", "Gegham 2", "Gutansar", "Hatis",
          "Kars-Arpaçay", "Kelbadjar", "Khorapor", "Meydan Dağ", "Sarıkamış", "Syunik",
          "Tsaghkunyats"]
ELEMENTS = ["Mn", "Fe", "Zn", "Rb", "Sr", "Y", "Zr", "Nb"]
GRE = "|".join(re.escape(g) for g in GROUPS)

def parse(path):
    lines = open(path, encoding="utf-8").read().replace("\f", "").split("\n")
    ref_head = next(i for i, ln in enumerate(lines) if ln.startswith("Specimen ID"))
    art_head = next(i for i, ln in enumerate(lines) if ln.startswith("Meas #"))
    end = next(i for i, ln in enumerate(lines) if ln.startswith("XLSTAT"))

    ref, ref_bad = [], []
    for ln in lines[ref_head + 1:art_head]:
        if not ln.strip():
            continue
        m = re.match(rf"^(.*?)\s+({GRE})\s+((?:\d+(?:\.\d+)?\s*)+)$", ln.strip())
        nums = m.group(3).split() if m else []
        if len(nums) >= 8 and all("." not in v for v in nums[:8]):
            ref.append([" ".join(m.group(1).split()), m.group(2)] + [float(v) for v in nums[:8]])
        else:
            ref_bad.append(ln)

    art, art_bad = [], []
    for ln in lines[art_head + 1:end]:
        if not ln.strip() or ln.startswith("Meas #"):
            continue
        m = re.match(rf"^\s*(\d+)\s+(.*?)\s+({GRE})(\??)\s+(.*)$", ln)
        if not m:
            art_bad.append(ln)
            continue
        meas, info, source, _tentative, rest = m.groups()
        tok = rest.split()
        dates = [i for i, t in enumerate(tok) if re.match(r"^\d{1,2}/\d{1,2}/\d{2}$", t)]
        if not dates:
            art_bad.append(ln)
            continue
        nums = tok[dates[-1] + 1:]
        if len(nums) < 8 or not all(re.match(r"^\d+$", v) for v in nums[:8]):
            art_bad.append(ln)
            continue
        art.append([int(meas), info, source, tok[0], tok[1] if len(tok) > 1 else "",
                    tok[2] if len(tok) > 2 else ""] + [float(v) for v in nums[:8]])
    ref = pd.DataFrame(ref, columns=["specimen", "group"] + ELEMENTS)
    art = pd.DataFrame(art, columns=["meas", "info", "published", "trench", "horizon", "subhorizon"] + ELEMENTS)
    return ref, art, ref_bad, art_bad
```

`work/first-light/source.py`

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "numpy==2.5.5",
#     "pandas==3.1.2",
#     "scipy==1.18.1",
#     "matplotlib==3.11.2",
#     "requests==2.34.2",
#     "beautifulsoup4==4.15.0",
#     "lxml==6.2.1",
#     "pdfplumber==0.11.11",
# ]
#
# [tool.uv]
# exclude-newer = "2026-12-05T00:00:00Z"
# ///
"""First light: re-source the Yeghegis-1 obsidian assemblage from its published measurements.

Frahm et al. 2024, Scientific Reports, doi:10.1038/s41598-024-59661-9. Supplementary
Information S1 tabulates the geological reference specimens, the artefact pXRF values and the
authors' discriminant analysis assignment for each artefact (run in XLSTAT). Here the same
classification is rebuilt from the two data tables alone, in NumPy.

Parse check (uses only published labels): reference rows = 261 (XLSTAT: 260 training + 1
validation); labels aggregated by source area equal the article's Table 2 in the units
1/1, 2/2, 3/2, 4/1, 4/2 and 5.
Pass criteria, fixed before the classifier was first run:
  B. the same source area as the published assignment for at least 99% of tabulated artefacts;
  C. in the six parse-checked units, no more than 1% of artefacts would have to move to turn
     the recomputed counts into the article's Table 2.
"""
import hashlib
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pdfplumber
import requests
from bs4 import BeautifulSoup
from scipy.stats import chi2

sys.path.insert(0, str(Path(__file__).parent))
from parse_s1 import ELEMENTS, parse

t0 = time.time()
DATA = Path("data/frahm2024")
DATA.mkdir(parents=True, exist_ok=True)
OUT = Path("work/first-light")
S1 = ("https://static-content.springer.com/esm/art%3A10.1038%2Fs41598-024-59661-9/"
      "MediaObjects/41598_2024_59661_MOESM1_ESM.pdf")
TAB2 = "https://www.nature.com/articles/s41598-024-59661-9/tables/2"
for url, name in ((S1, "S1.pdf"), (TAB2, "table2.html")):
    p = DATA / name
    if not p.exists():
        r = requests.get(url, timeout=600)
        r.raise_for_status()
        p.write_bytes(r.content)
    print(f"{name}: {p.stat().st_size} bytes, md5 {hashlib.md5(p.read_bytes()).hexdigest()}")
with pdfplumber.open(DATA / "S1.pdf") as pdf:
    (DATA / "S1.txt").write_text("\n".join(page.extract_text() or "" for page in pdf.pages), encoding="utf-8")
    print(f"S1.pdf: {len(pdf.pages)} pages, text extracted at {time.time() - t0:.1f} s")
ref, art, ref_bad, art_bad = parse(str(DATA / "S1.txt"))
print(f"reference specimens parsed {len(ref)} ({ref.group.nunique()} sources), unparsed lines {len(ref_bad)}")
print(f"artefacts parsed {len(art)}, unparsed lines {len(art_bad)}")

AREA = {"Gegham 1": "Gegham", "Gegham 2": "Gegham", "Gutansar": "Hrazdan", "Hatis": "Hrazdan"}
AREAS = ["Gegham", "Khorapor", "Kelbadjar", "Syunik", "Hrazdan", "Tsaghkunyats", "Arteni",
         "Kars-Arpaçay", "Chikiani"]
art["pub_area"] = art.published.map(lambda g: AREA.get(g, g))
art["unit"] = np.where(art.horizon.isin(["1", "2", "3", "4"]), art.horizon + "/" + art.subhorizon, art.horizon + "/-")

rows = BeautifulSoup((DATA / "table2.html").read_bytes(), "lxml").find("table").find_all("tr")
table2 = {}
for tr in rows[2:]:
    c = [x.get_text(strip=True) for x in tr.find_all(["th", "td"])]
    if c[0].isdigit():
        unit = f"{c[0]}/{c[1] if c[1].isdigit() else '-'}"
        table2[unit] = pd.Series([int(v or 0) for v in c[2:11]], index=AREAS)
CHECKED = ["1/1", "2/2", "3/2", "4/1", "4/2", "5/-"]


def counts(frame, col):
    return frame[col].value_counts().reindex(AREAS, fill_value=0)


parse_ok = len(ref) == 261 and all(counts(art[art.unit == u], "pub_area").equals(table2[u]) for u in CHECKED)
n_checked = int(art.unit.isin(CHECKED).sum())
print(f"parse check against Table 2 in units {CHECKED}: {'ok' if parse_ok else 'FAILED'} ({n_checked} artefacts)")


def features(d):
    e = d[ELEMENTS].to_numpy(float)
    mn, fe, zn, rb, sr, y, zr, nb = e.T
    ratios = np.column_stack([rb / zr, sr / zr, y / zr, nb / zr, sr / rb, y / rb, zr / rb, nb / rb])
    return np.column_stack([e, ratios])


X, g = features(ref), ref.group.to_numpy()
classes = np.unique(g)
# XLSTAT settings printed in S1: equal within-class covariance, class weights corrected, so
# every source carries the same total weight and the priors are equal.
w = np.array([len(g) / (len(classes) * (g == c).sum()) for c in g])
mu = np.array([X[g == c].mean(axis=0) for c in classes])
res = X - mu[np.searchsorted(classes, g)]
S = (res * w[:, None]).T @ res / (w.sum() - len(classes))
Si = np.linalg.inv(S)


def classify(F):
    diff = F[:, None, :] - mu[None, :, :]
    d2 = np.einsum("nkj,jl,nkl->nk", diff, Si, diff)
    return classes[d2.argmin(axis=1)], d2.min(axis=1)


back, _ = classify(X)
print(f"reference specimens returned to their own source: {(back == g).sum()}/{len(g)}")
loo = 0
for i in range(len(g)):
    keep = np.arange(len(g)) != i
    gi, Xi, wi = g[keep], X[keep], w[keep]
    m = np.array([Xi[gi == c].mean(axis=0) for c in classes])
    r_ = Xi - m[np.searchsorted(classes, gi)]
    P = np.linalg.inv((r_ * wi[:, None]).T @ r_ / (wi.sum() - len(classes)))
    dv = X[i] - m
    loo += classes[np.einsum("kj,jl,kl->k", dv, P, dv).argmin()] == g[i]
print(f"leave-one-out on the reference specimens: {loo}/{len(g)}")

art["here"], art["d2"] = classify(features(art))
art["here_area"] = art.here.map(lambda s: AREA.get(s, s))
art.to_csv(OUT / "assignments.csv", index=False)
agree = (art.here_area == art.pub_area).mean()
print(f"B. same source area as published: {(art.here_area == art.pub_area).sum()}/{len(art)} = {100 * agree:.2f}%")
dis = art[art.here_area != art.pub_area]
print(dis[["meas", "pub_area", "here_area", "d2"] + ELEMENTS].to_string(index=False, max_rows=40))
here_t = sum(counts(art[art.unit == u], "here_area") for u in CHECKED)
pub_t = sum(table2[u] for u in CHECKED)
move = int((here_t - pub_t).abs().sum() // 2)
print(pd.DataFrame({"table2": pub_t, "here": here_t}).to_string())
print(f"C. artefacts that would have to move: {move}/{n_checked} = {100 * move / n_checked:.2f}%")
share_all = 100 * counts(art, "here_area") / len(art)
print("shares over all tabulated artefacts, %:", share_all.round(1).to_dict())
total = rows[-1].find_all(["th", "td"])
tot = pd.Series([int(x.get_text(strip=True) or 0) for x in total[1:10]], index=AREAS)
print("article Table 2 totals, n = 2141, %:", (100 * tot / 2141).round(1).to_dict())

# not a pass criterion: LDA always picks some source, so look at how typical each artefact is
cut = chi2.ppf(0.999, X.shape[1])
print(f"artefacts beyond the chi-square 99.9% distance ({cut:.1f}, 16 df) from their assigned source: "
      f"{(art.d2 > cut).sum()}/{len(art)}")
print(f"median squared distance, reference {np.median(classify(X)[1]):.1f}, artefacts {art.d2.median():.1f}")

verdict = parse_ok and agree >= 0.99 and move <= 0.01 * n_checked
print("VERDICT:", "pass" if verdict else "fail")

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
fig, (a, b) = plt.subplots(1, 2, gridspec_kw={"width_ratios": [1.25, 1]})
a.scatter(art.Rb / art.Zr, art.Sr / art.Zr, s=9, color=GREY, alpha=0.5, label="artefacts")
a.scatter(ref.Rb / ref.Zr, ref.Sr / ref.Zr, s=16, color=NAVY, marker="x", label="geological reference")
for c, (tx, ty) in {"Gegham 1": (3.45, 0.43), "Kelbadjar": (1.0, 0.045), "Syunik": (2.45, 0.025),
                    "Arteni": (1.8, 0.52)}.items():
    sel = art[art.here == c]
    x_, y_ = (sel.Rb / sel.Zr).median(), (sel.Sr / sel.Zr).median()
    a.annotate(c.replace(" 1", ""), (x_, y_), xytext=(tx, ty), fontsize=11,
               arrowprops={"arrowstyle": "-", "color": NAVY, "lw": 0.8})
a.set_xlim(0.9, 4.0)
a.set_ylim(0, 0.62)
a.set_xlabel("Rb / Zr")
a.set_ylabel("Sr / Zr")
a.set_title("The main sources, two of sixteen variables", fontsize=12)
a.legend(frameon=False, fontsize=10, loc="upper right")
show = ["Gegham", "Kelbadjar", "Syunik", "Arteni", "Hrazdan", "Khorapor", "Tsaghkunyats"]
pos = np.arange(len(show))
b.plot([pub_t[s] for s in show], pos, "o", ms=14, mfc="none", mec=GOLD, mew=2.4, label="article, Table 2")
b.plot([here_t[s] for s in show], pos, "o", ms=6, color=NAVY, label="recomputed")
for p, s_ in zip(pos, show):
    b.text(18000, p, f"{here_t[s_]} / {pub_t[s_]}", va="center", ha="right", fontsize=10)
b.text(18000, -0.75, "here / article", ha="right", fontsize=10, color=GREY)
b.set_yticks(pos, show, fontsize=11)
b.set_ylim(len(show) + 0.9, -1.1)
b.set_xscale("log")
b.set_xlim(1.5, 20000)
b.set_xticks([3, 10, 30, 100, 300, 1000], ["3", "10", "30", "100", "300", "1000"], fontsize=11)
b.minorticks_off()
b.set_xlabel("artefacts (log scale)")
b.set_title(f"Counts by source, six units, n = {n_checked}", fontsize=12)
b.legend(frameon=False, fontsize=10, loc="lower right", bbox_to_anchor=(0.9, 0.0))
fig.suptitle("Yeghegis-1 obsidian re-sourced from the published pXRF values", fontsize=15)
fig.tight_layout()
fig.savefig(OUT / "source.png")
print(f"wall clock {time.time() - t0:.1f} s")
```

## Output

```text
S1.pdf: 4009662 bytes, md5 ad77def80a26d93e43a330c2216e068c
table2.html: 175610 bytes, md5 553c1c74666900a451d1c8279d4379d4
S1.pdf: 114 pages, text extracted at 68.6 s
reference specimens parsed 261 (14 sources), unparsed lines 0
artefacts parsed 2379, unparsed lines 0
parse check against Table 2 in units ['1/1', '2/2', '3/2', '4/1', '4/2', '5/-']: ok (1090 artefacts)
reference specimens returned to their own source: 261/261
leave-one-out on the reference specimens: 261/261
B. same source area as published: 2371/2379 = 99.66%
 meas  pub_area here_area         d2    Mn     Fe   Zn    Rb   Sr    Y    Zr   Nb
  189    Gegham    Arteni  97.406485 756.0 5694.0 53.0 143.0 45.0 26.0  91.0 29.0
  228 Kelbadjar    Syunik  43.650660 476.0 5191.0 36.0 173.0 24.0 12.0 103.0 33.0
  234    Syunik Kelbadjar 105.911968 666.0 6546.0 48.0 187.0 19.0 11.0 113.0 36.0
  408    Gegham    Arteni 229.875015 837.0 7243.0 61.0 159.0 49.0 23.0  87.0 29.0
  949    Gegham    Arteni 165.155465 840.0 6400.0 55.0 155.0 43.0 28.0  94.0 29.0
 1000 Kelbadjar    Syunik 109.820002 607.0 6050.0 47.0 180.0 17.0  9.0 116.0 33.0
 1392 Kelbadjar    Syunik  58.606332 446.0 5077.0 40.0 173.0 25.0 13.0 107.0 32.0
 2107 Kelbadjar    Syunik  42.326530 461.0 4610.0 35.0 168.0 18.0 11.0  96.0 31.0
              table2  here
Gegham           778   776
Khorapor           3     3
Kelbadjar        155   152
Syunik           107   110
Hrazdan            5     5
Tsaghkunyats       3     3
Arteni            37    39
Kars-Arpaçay       1     1
Chikiani           1     1
C. artefacts that would have to move: 5/1090 = 0.46%
shares over all tabulated artefacts, %: {'Gegham': 63.4, 'Khorapor': 0.2, 'Kelbadjar': 22.7, 'Syunik': 9.0, 'Hrazdan': 0.6, 'Tsaghkunyats': 0.2, 'Arteni': 3.8, 'Kars-Arpaçay': 0.0, 'Chikiani': 0.1}
article Table 2 totals, n = 2141, %: {'Gegham': 64.2, 'Khorapor': 0.2, 'Kelbadjar': 21.9, 'Syunik': 9.1, 'Hrazdan': 0.6, 'Tsaghkunyats': 0.2, 'Arteni': 3.6, 'Kars-Arpaçay': 0.0, 'Chikiani': 0.1}
artefacts beyond the chi-square 99.9% distance (39.3, 16 df) from their assigned source: 1375/2379
median squared distance, reference 12.6, artefacts 43.5
VERDICT: pass
wall clock 72.7 s
```

## Reviewer source check, 2026-12-04

Opened the article PDF at https://www.nature.com/articles/s41598-024-59661-9.pdf (Scientific Reports 14, 9528). Page 3 describes "2141 artifacts from excavated contexts (excluding surface finds, etc.)". Table 2 on page 7 gives a total of 2141. Opened S1 at the URL above and read its PDF text: the artefact table's final measurement number is 2379, and the XLSTAT settings say "Validation: Validation set: Random / Number of observations: 1". This confirms different tabulated populations; it does not establish that the printed table is wrong. Resolving exclusions and mixed/collapse context labels requires the writer's row-level audit. The Nature HTML table was blocked in this review.

Opened the author correction, doi:10.1038/s41598-024-63715-3, via https://pure.mpg.de/rest/items/item_3587546_3/component/file_3593796/content. It concerns a corresponding author and an affiliation, not these counts. Do not cite it as a correction to Table 2.

The recorded output meets the scoped parse check and B-C: 261 references, six units matching Table 2, 2371/2379 assignment agreement above 99%, and 5/1090 movements below 1%. All first-result numbers trace to the output, script constants or recorded 199-second end-to-end timing (4 minutes rounded up). The plot was inspected. The classifier fits all 261 references, whereas the printed XLSTAT run held one out; agreement is approximate recomputation, not an identical software run. The command does not lock Python's patch version or every transitive package to the listed resolution. Pofatu and the Nitra Zenodo record returned HTTP 403; their content and licences remain unverified in this review.

## Reading the result

- Reclassifying with the same variables and the same reference set tests the arithmetic and the table transcription. It does not test the calibration, the reference collection or whether a source is missing from it.
- Discriminant analysis always names some source. 1,375 of 2,379 artefacts lie beyond the chi-square 99.9% distance from their assigned source's reference cloud (median squared distance 43.5 for artefacts against 12.6 for reference specimens). The article discusses effects of artefact size on measurements; this run does not decide why the distances are large. Read it as a reason to look, not as evidence of unknown sources.
- An earlier run of the same analysis read the PDF with poppler's `pdftotext`. `pdfplumber` returned identical values for all 261 reference rows and 2,379 artefacts, and the bench no longer needs a system package.

## Wall-clock

199 s (4 minutes, rounded up) for the one command above on the laptop's internal SSD, with empty uv, Python and font caches: Python download, packages, data, PDF text extraction and analysis. About 4.2 MB of data, plus Python and packages. The process used about 1 GB of memory. No account, key or administrator access.

## Other numbers quoted in the pack

Computed here on the same downloads after the first result. They are not compared with a publication and carry no pass criterion. Save as `work/menu/archaeometry_menu.py` and run `uv run --managed-python --script work/menu/archaeometry_menu.py` from the bench.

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
"""Numbers the archaeometry pack quotes outside the first result: variable choice, and what the
classifier does when the true source is left out. Run from the bench after the first result."""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "work/first-light")
from parse_s1 import ELEMENTS, parse

ref, art, _, _ = parse("data/frahm2024/S1.txt")
AREA = {"Gegham 1": "Gegham", "Gegham 2": "Gegham", "Gutansar": "Hrazdan", "Hatis": "Hrazdan"}


def features(d, which):
    e = d[ELEMENTS].to_numpy(float)
    mn, fe, zn, rb, sr, y, zr, nb = e.T
    ratios = np.column_stack([rb / zr, sr / zr, y / zr, nb / zr, sr / rb, y / rb, zr / rb, nb / rb])
    return {"elements": e, "ratios": ratios, "both": np.column_stack([e, ratios])}[which]


def classify(reference, which):
    X, g = features(reference, which), reference.group.to_numpy()
    classes = np.unique(g)
    w = np.array([len(g) / (len(classes) * (g == c).sum()) for c in g])
    mu = np.array([X[g == c].mean(axis=0) for c in classes])
    res = X - mu[np.searchsorted(classes, g)]
    P = np.linalg.inv((res * w[:, None]).T @ res / (w.sum() - len(classes)))
    diff = features(art, which)[:, None, :] - mu[None, :, :]
    d2 = np.einsum("nkj,jl,nkl->nk", diff, P, diff)
    return pd.Series(classes[d2.argmin(1)]).map(lambda s: AREA.get(s, s)), d2.min(1)


published = art.published.map(lambda s: AREA.get(s, s))
for which in ("elements", "ratios", "both"):
    got, _ = classify(ref, which)
    print(f"{which}: same source area as published {(got.values == published.values).sum()}/{len(art)}")
for left_out in ("Kelbadjar", "Syunik", "Arteni"):
    got, d2 = classify(ref[ref.group != left_out], "both")
    sel = (published == left_out).to_numpy()
    print(f"without {left_out} in the reference: its {sel.sum()} published artefacts go to "
          f"{got[sel].value_counts().to_dict()}, median squared distance {np.median(d2[sel]):.0f}")
```

Output:

```text
elements: same source area as published 2314/2379
ratios: same source area as published 2216/2379
both: same source area as published 2371/2379
without Kelbadjar in the reference: its 542 published artefacts go to {'Syunik': 542}, median squared distance 102
without Syunik in the reference: its 210 published artefacts go to {'Kelbadjar': 151, 'Khorapor': 59}, median squared distance 190
without Arteni in the reference: its 88 published artefacts go to {'Gegham': 88}, median squared distance 105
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

## Public-source retry: zenodo-pofatu, 2026-12-04

One retry, using curl with a plain user agent and no login. Command from the run root:

```sh
curl -sL --max-time 45 -A 'Mozilla/5.0' -D logs/rework-zenodo-pofatu.headers -o logs/rework-zenodo-pofatu.json -w 'HTTP %{http_code}\nbytes %{size_download}\nurl %{url_effective}\n' 'https://zenodo.org/api/records/21217159' > logs/rework-zenodo-pofatu.out
```

Output:

```text
HTTP 403
bytes 763
url https://zenodo.org/api/records/21217159
```

Returned body:

```html
<html>
          <head><title>403 Forbidden</title></head>
          <body style="max-width: 600px; margin: 40px auto; padding: 0 20px; line-height: 1.6;">
          <h1>403 Forbidden</h1>
          <hr>
          <p>Access to this resource has been restricted due to unusual traffic from your network.</p>
          <p>If you believe this is a mistake, please <a href="/support?ref=5929794ae737eccdc5076343754e1322&category=problem-report">contact our support line</a> and we will look into your request.</p>
          <p>
          <strong>Reference:</strong> <code>5929794ae737eccdc5076343754e1322</code><br>
          <strong>Timestamp:</strong> <code>2026-12-04T11:44:18+01:00</code><br>
          </p>
          </body>
          </html>
```

Title, licence and release terms could not be read from this response. The source-access gap remains open.

## Public-source retry: zenodo-nitra, 2026-12-04

One retry, using curl with a plain user agent and no login. Command from the run root:

```sh
curl -sL --max-time 45 -A 'Mozilla/5.0' -D logs/rework-zenodo-nitra.headers -o logs/rework-zenodo-nitra.json -w 'HTTP %{http_code}\nbytes %{size_download}\nurl %{url_effective}\n' 'https://zenodo.org/api/records/14771241' > logs/rework-zenodo-nitra.out
```

Output:

```text
HTTP 403
bytes 763
url https://zenodo.org/api/records/14771241
```

Returned body:

```html
<html>
          <head><title>403 Forbidden</title></head>
          <body style="max-width: 600px; margin: 40px auto; padding: 0 20px; line-height: 1.6;">
          <h1>403 Forbidden</h1>
          <hr>
          <p>Access to this resource has been restricted due to unusual traffic from your network.</p>
          <p>If you believe this is a mistake, please <a href="/support?ref=38fb1602818903b8ad6419f02b476745&category=problem-report">contact our support line</a> and we will look into your request.</p>
          <p>
          <strong>Reference:</strong> <code>38fb1602818903b8ad6419f02b476745</code><br>
          <strong>Timestamp:</strong> <code>2026-12-04T11:44:19+01:00</code><br>
          </p>
          </body>
          </html>
```

Title, licence and release terms could not be read from this response. The source-access gap remains open.

## Added leave-one-reference-out sensitivity run, 2026-12-04

The original run, criteria and output remain unchanged. The original classifier
used all 261 references; XLSTAT held one out. This added run tests each possible
one-reference omission: 261 fits with 260 training references each, recomputing
balanced class weights on each training set. It is not a reconstruction of
XLSTAT's unspecified random held-out row. It reads the retained S1 text, Table 2
HTML and original assignments; it does not download or re-extract the PDF.

Keep the original `parse_s1.py` beside this new file in `src/met/`. Run from the
retained `bench/uv-met/`, where `data/frahm2024/` and `work/first-light/` are the
original run's folders. The shared cache is the sibling of the run root.

Command:

```sh
env UV_CACHE_DIR="$PWD/../../../shared-uv-cache" UV_PYTHON_INSTALL_DIR="$PWD/../../dev/uv-python" MPLCONFIGDIR="$PWD/../../work/mpl" XDG_CACHE_HOME="$PWD/../../work/cache" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --managed-python --script ../../src/met/source_loo.py > ../../logs/rework-met-loo.out 2> ../../logs/rework-met-loo.err
```

Full added script:

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#   "numpy==2.5.5",
#   "pandas==3.1.2",
#   "beautifulsoup4==4.15.0",
#   "lxml==6.2.1",
# ]
# [tool.uv]
# exclude-newer = "2026-12-05T00:00:00Z"
# ///
"""Added sensitivity run, 2026-12-04; the original run and criteria are unchanged.

Use parse_s1.py from the original receipt beside this file. Run from the original
bench after source.py, using its retained S1.txt, table2.html and assignments.csv.
Each of 261 fits omits one reference. This covers each possible one-row omission,
not a reconstruction of XLSTAT's unrecorded random validation-row choice.
"""
import time
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
from bs4 import BeautifulSoup

from parse_s1 import ELEMENTS, parse

t0 = time.monotonic()
for package in ("numpy", "pandas", "beautifulsoup4", "lxml"):
    print(f"{package}=={version(package)}")
data = Path("data/frahm2024")
out = Path("work/first-light")
ref, art, ref_bad, art_bad = parse(str(data / "S1.txt"))
assert not ref_bad and not art_bad
print(f"retained text parsed: references {len(ref)}, artefacts {len(art)}")
AREA = {"Gegham 1": "Gegham", "Gegham 2": "Gegham", "Gutansar": "Hrazdan", "Hatis": "Hrazdan"}
AREAS = ["Gegham", "Khorapor", "Kelbadjar", "Syunik", "Hrazdan", "Tsaghkunyats", "Arteni", "Kars-Arpaçay", "Chikiani"]
CHECKED = ["1/1", "2/2", "3/2", "4/1", "4/2", "5/-"]
art["pub_area"] = art.published.map(lambda s: AREA.get(s, s))
art["unit"] = np.where(art.horizon.isin(["1", "2", "3", "4"]), art.horizon + "/" + art.subhorizon, art.horizon + "/-")
rows = BeautifulSoup((data / "table2.html").read_bytes(), "lxml").find("table").find_all("tr")
table2 = {}
for row in rows[2:]:
    cells = [c.get_text(strip=True) for c in row.find_all(["th", "td"])]
    if cells[0].isdigit():
        unit = f"{cells[0]}/{cells[1] if cells[1].isdigit() else '-'}"
        table2[unit] = pd.Series([int(v or 0) for v in cells[2:11]], index=AREAS)
pub_counts = sum(table2[u] for u in CHECKED)
checked = art.unit.isin(CHECKED).to_numpy()
n_checked = int(checked.sum())
parse_ok = len(ref) == 261 and all(
    art.loc[art.unit == u, "pub_area"].value_counts().reindex(AREAS, fill_value=0).equals(table2[u])
    for u in CHECKED
)
print(f"original scoped parse check: {parse_ok}; six-unit artefacts {n_checked}")


def features(frame):
    elements = frame[ELEMENTS].to_numpy(float)
    mn, fe, zn, rb, sr, y, zr, nb = elements.T
    ratios = np.column_stack([rb / zr, sr / zr, y / zr, nb / zr, sr / rb, y / rb, zr / rb, nb / rb])
    return np.column_stack([elements, ratios])


X, F = features(ref), features(art)
groups = ref.group.to_numpy()
classes = np.unique(groups)
class_areas = np.array([AREA.get(c, c) for c in classes])
published = art.pub_area.to_numpy()


def classify(keep):
    train, labels = X[keep], groups[keep]
    # Recompute balanced weights on each training set, including the omitted row's class.
    weights = np.array([len(labels) / (len(classes) * (labels == c).sum()) for c in labels])
    means = np.array([train[labels == c].mean(axis=0) for c in classes])
    residuals = train - means[np.searchsorted(classes, labels)]
    covariance = (residuals * weights[:, None]).T @ residuals / (weights.sum() - len(classes))
    precision = np.linalg.inv(covariance)
    # The common F' precision F term cancels in LDA's argmin.
    scores = F @ precision @ means.T - 0.5 * np.einsum("ij,jk,ik->i", means, precision, means)
    return scores.argmax(axis=1)


full = classify(np.ones(len(ref), dtype=bool))
recorded = pd.read_csv(out / "assignments.csv")
assert len(recorded) == len(art) and np.array_equal(recorded.meas, art.meas)
print(f"261-reference recomputation: {int((class_areas[full] == published).sum())}/{len(art)} same published source area")
print(f"261-reference labels identical to recorded run: {np.array_equal(classes[full], recorded.here)}")

votes = np.zeros((len(art), len(classes)), dtype=int)
changed = np.zeros(len(art), dtype=bool)
summary = []
for omitted in range(len(ref)):
    keep = np.arange(len(ref)) != omitted
    prediction = classify(keep)
    areas = class_areas[prediction]
    agreement = int((areas == published).sum())
    counts = pd.Series(areas[checked]).value_counts().reindex(AREAS, fill_value=0)
    moves = int((counts - pub_counts).abs().sum() // 2)
    votes[np.arange(len(art)), prediction] += 1
    changed |= areas != class_areas[full]
    summary.append((ref.specimen.iloc[omitted], ref.group.iloc[omitted], agreement, moves))

summary = pd.DataFrame(summary, columns=["omitted_specimen", "omitted_group", "same_area", "six_unit_moves"])
summary.to_csv(out / "loo_refit_summary.csv", index=False)
print(f"one-reference omissions: {len(summary)} fits, {len(ref) - 1} training references per fit")
print(f"assignment agreement range: {summary.same_area.min()}-{summary.same_area.max()}/{len(art)} "
      f"({100 * summary.same_area.min() / len(art):.2f}-{100 * summary.same_area.max() / len(art):.2f}%)")
print(f"original B (at least 99%): {int((summary.same_area >= 0.99 * len(art)).sum())}/{len(summary)} fits meet criterion")
print(f"six-unit movement range: {summary.six_unit_moves.min()}-{summary.six_unit_moves.max()}/{n_checked}")
print(f"original C (no more than 1%): {int((summary.six_unit_moves <= 0.01 * n_checked).sum())}/{len(summary)} fits meet criterion")
print(f"artefacts changing source area under at least one omission: {int(changed.sum())}/{len(art)}")
majority = class_areas[votes.argmax(axis=1)]
print(f"majority assignment across omission fits: {int((majority == published).sum())}/{len(art)} same published source area")
print("original first-result criteria unchanged; this is an added sensitivity run")
print(f"wall clock {time.monotonic() - t0:.2f} s")
```

Output:

```text
numpy==2.5.5
pandas==3.1.2
beautifulsoup4==4.15.0
lxml==6.2.1
retained text parsed: references 261, artefacts 2379
original scoped parse check: True; six-unit artefacts 1090
261-reference recomputation: 2371/2379 same published source area
261-reference labels identical to recorded run: True
one-reference omissions: 261 fits, 260 training references per fit
assignment agreement range: 2364-2374/2379 (99.37-99.79%)
original B (at least 99%): 261/261 fits meet criterion
six-unit movement range: 0-9/1090
original C (no more than 1%): 261/261 fits meet criterion
artefacts changing source area under at least one omission: 29/2379
majority assignment across omission fits: 2371/2379 same published source area
original first-result criteria unchanged; this is an added sensitivity run
wall clock 0.68 s
```

The command exited 0. Agreement ranges from 2364 to 2374 of 2379 (99.37-99.79%),
beside the recorded 2371/2379 (99.66%). All omission fits meet original B and C;
the six-unit movement count ranges from 0 to 9 of 1090. Under at least one omission,
29 artefacts change source area. The majority assignment agrees for 2371/2379.
The scoped outcome remains pass. This does not resolve context exclusions,
calibration or missing geological sources. New timing is a warm sensitivity run,
not a replacement for the recorded 199-second cold run or its displayed 4 minutes.

## Timing scope, rechecked 2026-12-04

The original Wall-clock section measures environment build, data and analysis from an empty folder; the shorter wall-clock line in the script output starts inside Python after environment setup. The displayed whole minutes round up the original end-to-end seconds. The warm bench probe and added runs do not replace that measurement.
