# Museums, archives and legacy data: Beni Hasan data-paper audit receipt



## Published result

Solchaga M. 2026. "Excavating the Museum: A Dataset of Beni Hasan Lower Cemetery Objects Held in 10 Museum Collections (Garstang Excavations, 1902-1904)". Journal of Open Archaeology Data 14: 25, pp. 1-7. https://doi.org/10.5334/joad.224 . Data deposit: https://doi.org/10.5281/zenodo.21300715 (CC BY 4.0; record API https://zenodo.org/api/records/21300715).

The paper states: 2,120 object records, 10 fields, 10 institutions; 1,313 records with a recorded period and 807 without; of those Middle Kingdom 1,037 (79%), First Intermediate Period 200, New Kingdom 24, Late Period 24, Third Intermediate 5, Ptolemaic 5, Old Kingdom 4, and fewer than 5 each for Second Intermediate, Roman, Predynastic, Chalcolithic and Byzantine; 822 records (39%) with a tomb number.

## Pass criterion, fixed before the data were downloaded

Records, fields, institutions, records with and without a period, records with a tomb number and each stated period count agree exactly; each "fewer than 5" period has fewer than 5.

## History of this result

The first run failed on two things, and the criterion was not changed.

1. **Tomb numbers.** The paper says cells with no recorded value are marked "x". Counting only "x" or blank as empty makes all 2,120 records appear to have a tomb number (see the last block below). The tomb column uses "Unknown", which the deposit's README explains in its field table while also saying that missing values are marked "x" in every column.
2. **Period counts.** Counting a record under every period it lists gives Middle Kingdom 1,235, not 1,037. The published numbers all agree when a record listing several periods is counted once, under the earliest listed. **Neither the paper nor the README states that rule. It was inferred from the data after the failure.** The six inventory counts match after the missing-value interpretation; the period breakdown is one reconstruction that matches the printed counts, not proof of the author's method or a blind prediction. 218 records list more than one period. This changed a counting rule, not invalid input, so the review outcome is partial even though the script prints PASS under the inferred rule.

## How to rerun

In an empty bench folder, save the script below as `work/first-light/first_light.py`. With `uv` (0.13.1 used here) installed:

```sh
export UV_CACHE_DIR="$PWD/env/uv-cache" UV_PYTHON_INSTALL_DIR="$PWD/env/uv-python" MPLCONFIGDIR="$PWD/env/mpl" XDG_CACHE_HOME="$PWD/env/cache"
uv run --managed-python --script work/first-light/first_light.py
```

No account, key or administrator access is needed. The input is one 161 KB CSV, checked against the checksum in the Zenodo record.

## Packages as resolved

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

## Wall-clock time

- Empty folder to result (Python download, package install, data download, computation, figure): **171 seconds**.
- Same script again with the environment in place and an empty data folder: 2 seconds. The difference is install time.

One Mac, other work running at the same time.

## Script

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "numpy==2.5.5",
#     "pandas==3.1.2",
#     "matplotlib==3.11.2",
#     "requests==2.34.2",
# ]
# ///
"""First light, collections: audit a reunited museum dataset against its data paper.

Published target (Solchaga 2026, Journal of Open Archaeology Data 14: 25,
https://doi.org/10.5334/joad.224), data deposit https://doi.org/10.5281/zenodo.21300715:
  2,120 object records, 10 fields, 10 holding institutions;
  1,313 records with a recorded period, 807 without;
  of those: Middle Kingdom 1,037 (79%), First Intermediate Period 200,
  New Kingdom 24, Late Period 24, Third Intermediate 5, Ptolemaic 5, Old Kingdom 4,
  Second Intermediate, Roman, Predynastic, Chalcolithic, Byzantine: fewer than 5 each;
  822 records (39%) with a tomb number.

Pass criterion, fixed before the data were downloaded:
  records, fields, institutions, with-period, without-period, with-tomb-number and
  each stated period count agree exactly, and each "fewer than 5" period has < 5.

What the first run taught:
  * the paper says empty cells are marked "x"; the tomb field uses "Unknown" instead
    (the deposit's README, a UTF-16 file, explains that one);
  * the published period counts only add up if a record listing several periods
    ("First Intermediate Period; Middle Kingdom") is counted once, under the earliest
    period listed. Neither the paper nor the README states that rule; it was inferred
    from the data after the first run failed on it. Counting under every period listed
    is also printed, so the difference stays visible.

Run from the bench root:  uv run --script work/first-light/first_light.py
"""

import hashlib
import pathlib
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests

RECORD = "21300715"
API = f"https://zenodo.org/api/records/{RECORD}"
HERE = pathlib.Path(__file__).resolve().parent
DATA = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "data"
OUT = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "first-light.png"
DATA.mkdir(parents=True, exist_ok=True)

meta = requests.get(API, timeout=120)
meta.raise_for_status()
meta = meta.json()
print("record", meta["id"], "|", meta["metadata"]["title"])
print("licence", meta["metadata"].get("license", {}).get("id"), "| published", meta["metadata"].get("publication_date"))
files = {f["key"]: f for f in meta["files"]}
for k, f in files.items():
    print("  file", k, f["size"], f["checksum"])
name = next(k for k in files if k.lower().endswith(".csv"))
path = DATA / name
if not path.exists():
    r = requests.get(files[name]["links"]["self"], timeout=120)
    r.raise_for_status()
    path.write_bytes(r.content)
blob = path.read_bytes()
md5 = "md5:" + hashlib.md5(blob).hexdigest()
print("downloaded", name, len(blob), "bytes; checksum matches record:", md5 == files[name]["checksum"])

df = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
df.columns = [c.strip() for c in df.columns]
print("columns:", list(df.columns))


def blank(s):
    return s.str.strip().str.lower().isin(["x", "", "unknown"])


period = df["Period"].str.strip()
has_period = ~blank(period)
tomb = df["Tomb number"].str.strip()
has_tomb = ~blank(tomb)
museum = df["Museum"].str.strip()

# Egyptian periods, earliest first. "Chalcolithic; Late Neolithic" is reported as Chalcolithic.
ORDER = ["Chalcolithic", "Late Neolithic", "Predynastic", "Old Kingdom", "First Intermediate",
         "Middle Kingdom", "Second Intermediate", "New Kingdom", "Third Intermediate", "Late",
         "Ptolemaic", "Roman", "Byzantine", "Recent"]


def names(cell):
    """Period names in a cell, without '?', dynasty or phase qualifiers."""
    out = []
    for part in cell.split(";"):
        p = re.sub(r"\(.*?\)|\?|,.*$", "", part)
        p = re.sub(r"\s+Period\b", "", p).strip()
        if p:
            assert p in ORDER, f"unmapped period string: {part!r}"
            out.append(p)
    return out


listed = [names(c) for c in period[has_period]]
earliest = pd.Series([min(x, key=ORDER.index) for x in listed]).value_counts()
every = pd.Series([p for x in listed for p in set(x)]).value_counts()
first = pd.Series([x[0] for x in listed]).value_counts()

PUBLISHED = {"Middle Kingdom": 1037, "First Intermediate": 200, "New Kingdom": 24, "Late": 24,
             "Third Intermediate": 5, "Ptolemaic": 5, "Old Kingdom": 4}
FEWER = ["Second Intermediate", "Roman", "Predynastic", "Chalcolithic", "Byzantine"]

checks = [
    ("records", len(df), 2120),
    ("fields", df.shape[1], 10),
    ("holding institutions", museum.nunique(), 10),
    ("with a recorded period", int(has_period.sum()), 1313),
    ("without a recorded period", int((~has_period).sum()), 807),
    ("with a tomb number", int(has_tomb.sum()), 822),
] + [(p, int(earliest.get(p, 0)), n) for p, n in PUBLISHED.items()]

print(f"\n{'quantity':28s} {'computed':>9s} {'published':>9s}")
ok = True
for label, got, want in checks:
    ok &= got == want
    print(f"{label:28s} {got:9d} {want:9d}  {'ok' if got == want else 'DIFFERS'}")
for p in FEWER:
    got = int(earliest.get(p, 0))
    ok &= got < 5
    print(f"{p:28s} {got:9d} {'<5':>9s}  {'ok' if got < 5 else 'DIFFERS'}")
print(f"periods sum to records with a period: {int(earliest.sum())} of {int(has_period.sum())}")
print(f"Middle Kingdom share of dated records {100 * earliest['Middle Kingdom'] / has_period.sum():.1f} % (published 79 %)")
print(f"share with tomb number {100 * has_tomb.mean():.1f} % (published 39 %)")
print("VERDICT", "PASS (under the earliest-period rule)" if ok else "FAIL")

print("\nsame cells under three counting rules (records)")
t = pd.DataFrame({"earliest listed": earliest, "first listed": first, "every listed": every}).fillna(0).astype(int)
print(t.loc[[p for p in ORDER if p in t.index]].to_string())
print("records listing more than one period:", sum(len(set(x)) > 1 for x in listed))

digits = has_tomb & tomb.str.contains(r"\d")
print(f"\ntomb field filled {int(has_tomb.sum())}: with a numeral {int(digits.sum())}, without {int((has_tomb & ~digits).sum())}")
print(tomb[has_tomb & ~digits].value_counts().to_string())
g = pd.DataFrame({"museum": museum, "tomb": has_tomb, "period": has_period}).groupby("museum").agg(
    records=("tomb", "size"), with_tomb=("tomb", "sum"), with_period=("period", "sum"))
print("\nby institution")
print(g.sort_values("records", ascending=False).to_string())
reg = df["Registration Number"].str.strip()
key = museum + "|" + reg
again = df[key.duplicated(keep=False) & ~blank(reg)]
obj = df["Object"].str.strip()
print("\nobject type empty: 'x' on", int((obj == "x").sum()), "rows, 'X' on", int((obj == "X").sum()),
      "(paper and README: 7)")
print("fully duplicated rows", int(df.duplicated().sum()))
print("registration numbers on more than one row within a museum:",
      again.groupby(["Museum", "Registration Number"]).ngroups, "numbers,", len(again), "rows")
for field in ("Object", "Material"):
    raw = df[field].str.strip()
    folded = raw.str.lower().str.replace(r"\s*/\s*", "/", regex=True).str.replace(r"\s+", " ", regex=True)
    print(f"{field}: {raw.nunique()} distinct strings, {folded.nunique()} after folding case and spacing")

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
labels = ["all records", "with a period", "with a tomb number", "Middle Kingdom",
          "First Intermediate", "New Kingdom", "Late Period", "Third Intermediate", "Ptolemaic", "Old Kingdom"]
keys = ["records", "with a recorded period", "with a tomb number", "Middle Kingdom",
        "First Intermediate", "New Kingdom", "Late", "Third Intermediate", "Ptolemaic", "Old Kingdom"]
look = {c[0]: (c[1], c[2]) for c in checks}
got = np.array([look[k][0] for k in keys])
want = np.array([look[k][1] for k in keys])
multi = {k: int(every.get(k, 0)) for k in PUBLISHED}
y = np.arange(len(labels))[::-1]
fig, ax = plt.subplots()
ax.hlines(y, 2, 30000, color=GREY, lw=0.5, alpha=0.4)
ax.plot(got, y, "o", ms=8, color=NAVY, ls="none", label="computed from the deposit, one period per record (earliest listed)")
ax.plot(want, y, "o", ms=15, mfc="none", mec=GOLD, mew=2.4, ls="none", label="published in the data paper")
xe = [multi[k] for k in keys[3:]]
ax.plot(xe, y[3:], "x", ms=8, mew=2, color=GREY, ls="none", label="computed, record counted under every period listed")
for yy, a, b in zip(y, got, want):
    ax.text(max(a, multi.get(keys[len(labels) - 1 - yy], 0), 1) * 1.25, yy, f"{a:,} / {b:,}", va="center", fontsize=11)
ax.set_xscale("log")
ax.set_xlim(2, 30000)
ax.set_yticks(y, labels)
ax.set_xlabel("object records, log scale (computed / published)")
ax.set_title("Beni Hasan cemetery objects: deposit against data paper")
ax.legend(frameon=False, loc="lower right", fontsize=10)
fig.tight_layout()
fig.savefig(OUT)
print("figure written", OUT.name)
```

## Output

```text
record 21300715 | Excavating the Museum: A Dataset of Beni Hasan Lower Cemetery Objects Held in 10 Museum Collections (Garstang Excavations, 1902–1904)
licence cc-by-4.0 | published 2026-07-10
  file museum_list_final_v3.csv 160924 md5:07337ba2e2ef173d392114bfe66cb73f
  file museum_list_final_v3 (1).xlsx 96299 md5:cf8998af88a22720f62edd4fa5fcaba6
  file beni_hasan_table.html 606174 md5:e592db0339495e4784929d6fc7e01066
  file README.txt 8472 md5:2c57b887994ef02c01dad3951c0fe2fc
downloaded museum_list_final_v3.csv 160924 bytes; checksum matches record: True
columns: ['Registration Number', 'Other acc number', 'Museum', 'Tomb number', 'Object', 'Material', 'Height_cm', 'Length_cm', 'Width_cm', 'Period']

quantity                      computed published
records                           2120      2120  ok
fields                              10        10  ok
holding institutions                10        10  ok
with a recorded period            1313      1313  ok
without a recorded period          807       807  ok
with a tomb number                 822       822  ok
Middle Kingdom                    1037      1037  ok
First Intermediate                 200       200  ok
New Kingdom                         24        24  ok
Late                                24        24  ok
Third Intermediate                   5         5  ok
Ptolemaic                            5         5  ok
Old Kingdom                          4         4  ok
Second Intermediate                  3        <5  ok
Roman                                3        <5  ok
Predynastic                          3        <5  ok
Chalcolithic                         3        <5  ok
Byzantine                            1        <5  ok
periods sum to records with a period: 1313 of 1313
Middle Kingdom share of dated records 79.0 % (published 79 %)
share with tomb number 38.8 % (published 39 %)
VERDICT PASS (under the earliest-period rule)

same cells under three counting rules (records)
                     earliest listed  first listed  every listed
Chalcolithic                       3             3             3
Late Neolithic                     0             0             3
Predynastic                        3             3             3
Old Kingdom                        4             4             4
First Intermediate               200           200           203
Middle Kingdom                  1037          1037          1235
Second Intermediate                3             3             3
New Kingdom                       24            23            25
Third Intermediate                 5             6             8
Late                              24            24            27
Ptolemaic                          5             5             7
Roman                              3             3             9
Byzantine                          1             1             1
Recent                             1             1             1
records listing more than one period: 218

tomb field filled 822: with a numeral 811, without 11
Tomb number
Amunirdis       3
Ipi             3
Blurred         2
Userhet         1
Neferu-hetep    1
Hepeti          1

by institution
                           records  with_tomb  with_period
museum                                                    
Garstang Museum               1183        309          885
World Museum Liverpool         297        151          295
Ashmolean Museum               189        120           21
Fitzwilliam Museum             161         43            0
Cairo Museum                   131         95            8
Manchester Museum               37         14           37
National Museums Scotland       36         28           36
Bolton Museum                   32         18            0
Touchstones Museum              31         22           31
British Museum                  23         22            0

object type empty: 'x' on 7 rows, 'X' on 1 (paper and README: 7)
fully duplicated rows 0
registration numbers on more than one row within a museum: 9 numbers, 19 rows
Object: 286 distinct strings, 277 after folding case and spacing
Material: 69 distinct strings, 66 after folding case and spacing
figure written first-light.png
```

## Verdict

**Partial.** The original every-listed-period rule gives Middle Kingdom 1,235 against 1,037. The first tomb-absence rule gives 2,120 against 822. All six inventory counts and stated period counts match only after the recorded interpretations; the earliest-period rule was inferred after failure. The original script and output remain unchanged. Object type is empty on 8 rows against the printed 7, so claims to have matched every number in the paper are also too strong.

Other things the audit surfaced, for the depositor rather than against them: object type is empty on 7 rows marked "x" and 1 marked "X", where the paper and README say 7; 9 registration numbers appear on 19 rows (the README says some entries are parts of one object); 11 filled tomb cells hold a name or a note instead of a number; Object has 286 distinct strings that fold to 277 on case and spacing, Material 69 to 66.

Review and rework status: the dated Bench probe below closes current zstandard installation/import/call evidence. Zenodo returned HTTP 403 during review; the dated rework retry below returned HTTP 200, exposed all four file checksums and confirmed that the retained CSV matches the current API checksum. This closes API/checksum access, not the inference about the author's counting rule. The paper's full text was opened and its headline counts found. The recorded 171 seconds is displayed as 3 minutes rounded up.

## First-attempt rule and menu dry runs, not part of the criterion

Run once with `uv run --managed-python --script menu_checks.py work/first-light/data/museum_list_final_v3.csv`. Live services change; these counts are as of the run date.

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "pandas==3.1.2",
#     "requests==2.34.2",
#     "zstandard==0.25.0",
# ]
# ///
"""First-attempt rules that failed, and dry runs behind menu asks. Not part of the pass criterion.

usage: uv run --script menu_checks.py <path to museum_list_final_v3.csv>
"""
import gzip
import io
import json
import sys

import pandas as pd
import requests
import zstandard

S = requests.Session()
S.headers["User-Agent"] = "research-bench/0.1"

df = pd.read_csv(sys.argv[1], dtype=str, keep_default_na=False, encoding="utf-8-sig")
df.columns = [c.strip() for c in df.columns]
tomb = df["Tomb number"].str.strip()
print("tomb field filled if only 'x' or blank means empty (the paper's stated marker):",
      int((~tomb.str.lower().isin(["x", ""])).sum()), "| published 822")
obj = df["Object"].str.strip()
for word in ("mumm", "human", "skull", "skelet", "hair", "tooth", "bone"):
    hit = obj[obj.str.contains(word, case=False)]
    print(f"object strings containing '{word}': {len(hit)} rows", sorted(hit.unique().tolist())[:6])
period = df["Period"].str.strip()
print("period cells containing a question mark:", int(period.str.contains(r"\?").sum()))


def get(url, **kw):
    r = S.get(url, timeout=120, **kw)
    r.raise_for_status()
    return r.json()


# PeriodO answers with Content-Encoding: zstd even when it was not asked for
raw = S.get("https://data.perio.do/d.json", timeout=300, stream=True)
raw.raise_for_status()
body = raw.raw.read(decode_content=False)
if body[:4] == b"\x28\xb5\x2f\xfd":
    body = zstandard.ZstdDecompressor().stream_reader(io.BytesIO(body)).read()
print("PeriodO dataset:", raw.headers.get("etag"), "| last modified", raw.headers.get("last-modified"))
p = json.loads(body)
auth = p["authorities"]
periods = [(a, d) for a in auth.values() for d in a.get("periods", {}).values()]
print("PeriodO: authorities", len(auth), "| period definitions", len(periods))
mk = [(a, d) for a, d in periods if d.get("label", "").strip().lower() == "middle kingdom"]
print("definitions labelled exactly 'Middle Kingdom':", len(mk))
for a, d in mk:
    start, stop = d.get("start", {}), d.get("stop", {})
    src = a.get("source", {})
    title = src.get("title") or src.get("partOf", {}).get("title") or src.get("citation", "")
    print("  ", d.get("spatialCoverageDescription", ""), "|", start.get("label"), "to", stop.get("label"), "|", title[:70])

m = get("https://collectionapi.metmuseum.org/public/collection/v1.1/search", params={"q": "Beni Hasan"})
print("Met API v1.1 search 'Beni Hasan': total", m.get("total"))
old = S.get("https://collectionapi.metmuseum.org/public/collection/v1/search", params={"q": "Beni Hasan"}, timeout=120)
print("Met API v1 search status:", old.status_code)
c = get("https://openaccess-api.clevelandart.org/api/artworks/", params={"q": "Beni Hasan", "limit": 100})
rows = c.get("data", [])
print("Cleveland API 'Beni Hasan': total", c.get("info", {}).get("total"), "| returned", len(rows),
      "| with a non-empty provenance list", sum(bool(x.get("provenance")) for x in rows))

eg = get("https://openaccess-api.clevelandart.org/api/artworks/",
         params={"department": "Egyptian and Ancient Near Eastern Art", "limit": 1000})
rows = eg.get("data", [])
print("Cleveland Egyptian and Ancient Near Eastern Art: total", eg.get("info", {}).get("total"), "| returned", len(rows),
      "| empty provenance list", sum(not x.get("provenance") for x in rows))

d = S.get("https://atlantides.org/downloads/pleiades/dumps/pleiades-places-latest.csv.gz", timeout=300)
d.raise_for_status()
pl = pd.read_csv(io.BytesIO(gzip.decompress(d.content)), dtype=str, keep_default_na=False)
hit = pl[pl["title"].str.contains("Beni Has|Speos Artemidos", case=False)]
print("Pleiades places in today's dump:", len(pl), "| titles matching Beni Hasan or Speos Artemidos:",
      hit[["title", "path"]].values.tolist()[:5])
```

```text
tomb field filled if only 'x' or blank means empty (the paper's stated marker): 2120 | published 822
object strings containing 'mumm': 7 rows ['Bird Mummy', 'Cat mummy', 'Mummified cat', 'Mummy wrapping']
object strings containing 'human': 66 rows ['Human Figure', 'Human figure', 'Human figurine', 'Wooden Model. Human', 'Wooden model. Human', 'Wooden model. Human and cattle']
object strings containing 'skull': 0 rows []
object strings containing 'skelet': 0 rows []
object strings containing 'hair': 6 rows ['Hair pin', 'Hairpin']
object strings containing 'tooth': 0 rows []
object strings containing 'bone': 1 rows ['Bone cylinder']
period cells containing a question mark: 3
PeriodO dataset: W/"periodo-dataset-version-307" | last modified Thu, 22 Oct 2026 17:50:10 GMT
PeriodO: authorities 508 | period definitions 9537
definitions labelled exactly 'Middle Kingdom': 7
    | 2040 BCE to 1640 BCE | UCLA Encyclopedia of Egyptology
    | 2040 B.C. to 1640 B.C. | Egypt, Greece and Rome
   Egypt | -2040 to -1782 | The Levantine Ceramics Project
   Ancient Egypt | 2040 BC to 1640 BC | The art of ancient Egypt
   Egypt | ca. 2060 BC to 1795 BC | Ancient cities : the archaeology of urban life in the Ancient Near Eas
   Egypt | 1996 B.C. to 1814 B.C. | Tell el-Daba Chronology
   Egypt | -2050 to -1650 | EAMENA Database
Met API v1.1 search 'Beni Hasan': total 14
Met API v1 search status: 410
Cleveland API 'Beni Hasan': total 1 | returned 1 | with a non-empty provenance list 1
Cleveland Egyptian and Ancient Near Eastern Art: total 1070 | returned 1000 | empty provenance list 295
Pleiades places in today's dump: 42545 | titles matching Beni Hasan or Speos Artemidos: [['Speos Artemidos', '/places/756647'], ['Beni Hasan', '/places/112509596']]
```

## Care

The objects are grave goods from a cemetery, and the list includes animal mummies and mummy wrapping. Image rights stay with each museum; the deposit has no images and this run fetched none.


## Bench probe

2026-12-04, macOS arm64. This shared probe pins the union of the four benches; the argument selects the tools called for this subfield. Each listed Python package was imported and called. Requests constructs a prepared request offline; this does not claim to test any remote service. uv was versioned and used to locate the managed interpreter. No administrator access was required.

Save the following as `bench_probe.py` at the bench root. Command as run, with paths relative to that root:

```sh
env UV_CACHE_DIR="$PWD/rework/env/uv-cache" UV_PYTHON_INSTALL_DIR="$PWD/rework/env/uv-python" MPLCONFIGDIR="$PWD/rework/env/mpl" XDG_CACHE_HOME="$PWD/rework/env/cache" PROJ_USER_WRITABLE_DIRECTORY="$PWD/rework/env/proj" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --managed-python --script bench_probe.py collections > rework-collections.out 2> rework-collections.err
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
bench collections; Python 3.12.15; Darwin arm64
pandas==3.1.2: grouped sum=5
requests==2.34.2: prepared GET https://example.org/?probe=1
numpy==2.5.5: dot=11
matplotlib==3.11.2: saved PNG signature=89504e470d0a1a0a
zstandard==0.25.0: zstd roundtrip=True
uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
uv real call: managed Python found=True
PROBE PASS
```

The original first-light scripts, criteria and output above are unchanged. This probe closes installation/import/call evidence for the tools it prints; it does not rerun the scientific result or change its outcome.

## Rework evidence, 2026-12-04

Save the following as `evidence_checks.py` at the bench root. Commands as run:

```sh
curl -sL --max-time 60 -A research-bench -w '\nHTTP_STATUS=%{http_code}\n' https://zenodo.org/api/records/21300715 > rework-zenodo.out
env UV_CACHE_DIR="$PWD/rework/env/uv-cache" UV_PYTHON_INSTALL_DIR="$PWD/rework/env/uv-python" MPLCONFIGDIR="$PWD/rework/env/mpl" XDG_CACHE_HOME="$PWD/rework/env/cache" uv run --managed-python --script evidence_checks.py zenodo > rework-zenodo-evidence.out 2> rework-zenodo-evidence.err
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
saved curl HTTP status=200
record=21300715 version=1.0 revision=4
museum_list_final_v3.csv: bytes=160924 md5:07337ba2e2ef173d392114bfe66cb73f
museum_list_final_v3 (1).xlsx: bytes=96299 md5:cf8998af88a22720f62edd4fa5fcaba6
beni_hasan_table.html: bytes=606174 md5:e592db0339495e4784929d6fc7e01066
README.txt: bytes=8472 md5:2c57b887994ef02c01dad3951c0fe2fc
retained CSV md5:07337ba2e2ef173d392114bfe66cb73f; matches current API=True
maritime: recorded cold=63s, warm=4s, rounded-up cold minutes=2
heritage: recorded cold=272s, warm=56s, rounded-up cold minutes=5
computational: recorded cold=149s, warm=3s, rounded-up cold minutes=3
collections: recorded cold=171s, warm=2s, rounded-up cold minutes=3
src/timed.sh starts its cold timer before uv run in a new bench with empty Python/package caches.
The recorded figure covers environment build plus first result, not investigation or later bench probes.
```

The one curl retry returned HTTP 200. The checksum list above is extracted from that saved response, not copied from the old receipt. The retained CSV was hashed in this session and matches. The other three file checksums were read from API metadata; their file bytes were not downloaded again. Partial remains partial.

The timing files and the retained timing wrapper identify the cold run unambiguously. Displayed minutes remain whole numbers rounded up from that first result; later probe installation, debugging and plot work are excluded.

Run on 2026-12-04, macOS arm64, Python 3.12.15, from an empty bench folder. Reviewed verdict: **partial**, because the period counting rule was inferred after the first run failed.

