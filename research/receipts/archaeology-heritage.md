# Heritage management and commercial archaeology: designation statistics receipt



## Published result

Historic England, Heritage Counts, "Designated Assets, Protected Areas and the Built Environment", page updated 6 July 2026, source data accessed September 2025: https://historicengland.org.uk/research/heritage-counts/indicator-data/assets/ . The site answers scripted requests with status 403, so the text was read from the Internet Archive copy of 3 December 2026: https://web.archive.org/web/20261203042321/https://historicengland.org.uk/research/heritage-counts/indicator-data/assets/

It gives: listed buildings 379,580; scheduled monuments 20,001; registered parks and gardens 1,716; registered battlefields 46; protected wreck sites 57; World Heritage Sites 19; 401,419 entries in all. Regional shares: listed buildings South West 24%, South East 20%, East of England 15%; scheduled monuments South West 35%, Yorkshire and the Humber 13%, South East 13%; parks and gardens South East 22%, South West 18%, East of England 13%.

## Open data

- National Heritage List for England, Historic England's feature service (Open Government Licence): https://services-eu1.arcgis.com/ZOdPfBS3aqqDYPUQ/arcgis/rest/services/National_Heritage_List_for_England_NHLE_v02_VIEW/FeatureServer . Hub: https://opendata-historicengland.hub.arcgis.com/
- Regions (December 2024) boundaries, Office for National Statistics: https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/Regions_December_2024_Boundaries_EN_BGC/FeatureServer/0 . Portal: https://geoportal.statistics.gov.uk/

## Pass criterion, fixed before the register was downloaded

(a) listed buildings, scheduled monuments and parks and gardens within 0.5% of published; (b) battlefields, wreck sites and World Heritage Sites (unique list entries) within 1; (c) each of the nine published regional percentages within 1 percentage point.

## Limits of the reconstruction

- The live list holds no past states. The 2025 figures are approximated as today's entries designated on or before 30 September 2025. Entries removed since, and entries edited since, are not restored.
- **2,949 scheduled monuments have no designation date in the layer and are counted as designated before the cutoff.** Without that assumption the scheduled monument count would not come close.
- Regions are assigned from each entry's point against generalised boundaries; 420 listed buildings and 105 scheduled monuments fall outside them and are snapped to the nearest region.
- The page says the source was accessed in September 2025, not on which day; the last block of output shows how much the cutoff date matters.

## How to rerun

In an empty bench folder, save the script below as `work/first-light/first_light.py`. With `uv` (0.13.1 used here) installed:

```sh
export UV_CACHE_DIR="$PWD/env/uv-cache" UV_PYTHON_INSTALL_DIR="$PWD/env/uv-python" MPLCONFIGDIR="$PWD/env/mpl" XDG_CACHE_HOME="$PWD/env/cache"
uv run --managed-python --script work/first-light/first_light.py
```

No account, key or administrator access is needed. About 400,000 register rows are fetched in pages of 2,000. The register changes daily, so counts will drift from those below.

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
shapely==2.2.0
tzdata==2026.6
urllib3==2.8.0
```

## Wall-clock time

- Empty folder to result (Python download, package install, data download, computation, figure): **272 seconds**.
- Same script again with the environment in place and an empty data folder: 56 seconds.

One Mac, other work running at the same time. The warm rerun fetched the register again and printed identical output apart from the retrieval time.

## Script

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "numpy==2.5.5",
#     "pandas==3.1.2",
#     "matplotlib==3.11.2",
#     "requests==2.34.2",
#     "shapely==2.2.0",
# ]
# ///
"""First light, heritage: rebuild England's designation statistics from the open register.

Published target: Historic England, Heritage Counts, "Designated Assets, Protected Areas
and the Built Environment" (page updated 6 July 2026; figures for 2025, source accessed
September 2025):
https://historicengland.org.uk/research/heritage-counts/indicator-data/assets/
  listed buildings 379,580; scheduled monuments 20,001; registered parks and gardens 1,716;
  registered battlefields 46; protected wreck sites 57; World Heritage Sites 19.
  Regional shares: listed buildings SW 24 %, SE 20 %, East 15 %;
  scheduled monuments SW 35 %, Yorkshire and the Humber 13 %, SE 13 %;
  parks and gardens SE 22 %, SW 18 %, East 13 %.

Open data: the National Heritage List for England as published by Historic England
(ArcGIS feature service, OGL), and ONS Regions (December 2024) boundaries.
The live list carries no history, so the 2025 figures are reconstructed as the entries
on the list today whose designation date is on or before 30 September 2025. Entries
removed since then cannot be recovered this way.

Pass criterion, fixed before the register was downloaded:
  (a) listed buildings, scheduled monuments and parks and gardens within 0.5 % of published;
  (b) battlefields, wreck sites and World Heritage Sites (unique list entries) within 1;
  (c) each of the nine regional percentages within 1 percentage point.

Run from the bench root:  uv run --script work/first-light/first_light.py
"""

import datetime as dt
import json
import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
import shapely
from shapely.geometry import shape

HERE = pathlib.Path(__file__).resolve().parent
DATA = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "data"
OUT = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "first-light.png"
DATA.mkdir(parents=True, exist_ok=True)

NHLE = ("https://services-eu1.arcgis.com/ZOdPfBS3aqqDYPUQ/arcgis/rest/services/"
        "National_Heritage_List_for_England_NHLE_v02_VIEW/FeatureServer")
REGIONS = ("https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/"
           "Regions_December_2024_Boundaries_EN_BGC/FeatureServer/0/query")
LAYERS = {  # layer id, date field, columns kept
    "listed buildings": (0, "ListDate", "ListEntry,Grade,ListDate,Easting,Northing"),
    "scheduled monuments": (6, "SchedDate", "ListEntry,SchedDate,Easting,Northing"),
    "parks and gardens": (7, "RegDate", "ListEntry,Grade,RegDate,Easting,Northing"),
    "battlefields": (8, "RegDate", "ListEntry,RegDate,Easting,Northing"),
    "protected wreck sites": (9, "DesigDate", "ListEntry,DesigDate"),
    "World Heritage Sites": (10, "InscrDate", "ListEntry,Name,InscrDate"),
}
PUBLISHED = {"listed buildings": 379580, "scheduled monuments": 20001, "parks and gardens": 1716,
             "battlefields": 46, "protected wreck sites": 57, "World Heritage Sites": 19}
SHARES = {"listed buildings": {"South West": 24, "South East": 20, "East of England": 15},
          "scheduled monuments": {"South West": 35, "Yorkshire and The Humber": 13, "South East": 13},
          "parks and gardens": {"South East": 22, "South West": 18, "East of England": 13}}
CUTOFF = pd.Timestamp("2025-09-30 23:59:59")
session = requests.Session()


def get(url, **params):
    r = session.get(url, params=params, timeout=180)
    r.raise_for_status()
    j = r.json()
    if "error" in j:
        raise RuntimeError(j["error"])
    return j


def layer(name):
    path = DATA / f"{name.replace(' ', '_')}.csv"
    if path.exists():
        return pd.read_csv(path)
    lid, _, fields = LAYERS[name]
    total = get(f"{NHLE}/{lid}/query", where="1=1", returnCountOnly="true", f="json")["count"]
    rows, offset = [], 0
    while offset < total:
        j = get(f"{NHLE}/{lid}/query", where="1=1", outFields=fields, returnGeometry="false",
                orderByFields="OBJECTID", resultOffset=offset, resultRecordCount=2000, f="json")
        batch = [f["attributes"] for f in j["features"]]
        assert batch, f"empty page at offset {offset}"
        rows += batch
        offset += len(batch)
    df = pd.DataFrame(rows)
    assert len(df) == total, (name, len(df), total)
    df.to_csv(path, index=False)
    return df


stamp = DATA / "retrieved.txt"
if not stamp.exists():
    info = get(f"{NHLE}/0", f="pjson")
    edited = dt.datetime.fromtimestamp(info["editingInfo"]["dataLastEditDate"] / 1000, dt.timezone.utc)
    stamp.write_text(f"retrieved {dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC; "
                     f"listed building layer last edited {edited:%Y-%m-%d %H:%M} UTC\n")
print(stamp.read_text().strip())

rpath = DATA / "regions_dec2024_bgc.geojson"
if not rpath.exists():
    j = get(REGIONS, where="1=1", outFields="RGN24NM", outSR=27700, f="geojson")
    rpath.write_text(json.dumps(j))
gj = json.loads(rpath.read_text())
names = [f["properties"]["RGN24NM"] for f in gj["features"]]
polys = [shapely.make_valid(shape(f["geometry"])) for f in gj["features"]]
tree = shapely.STRtree(polys)
print("regions", len(names))

counts, regional, tables, ok = {}, {}, {}, True
for name, (lid, datefield, _) in LAYERS.items():
    df = layer(name)
    date = pd.to_datetime(df[datefield], unit="ms", errors="coerce")
    undated = int(date.isna().sum())
    keep = df[(date <= CUTOFF) | date.isna()]
    uniq = keep.drop_duplicates("ListEntry")
    counts[name] = (df.ListEntry.nunique(), uniq.ListEntry.nunique(), len(df), undated,
                    int(df.loc[date > CUTOFF, "ListEntry"].nunique()))
    tables[name] = (df, date)
    if "Easting" in uniq:
        pts = shapely.points(uniq.Easting.to_numpy(float), uniq.Northing.to_numpy(float))
        hit = np.full(len(uniq), -1)
        i_pt, i_poly = tree.query(pts, predicate="intersects")
        hit[i_pt] = i_poly
        outside = np.where(hit < 0)[0]
        if len(outside):  # generalised, coastline-clipped polygons: snap to the nearest region
            j_pt, j_poly = tree.query_nearest(pts[outside], all_matches=False)
            hit[outside[j_pt]] = j_poly
        s = pd.Series([names[k] for k in hit]).value_counts()
        regional[name] = (s, len(outside))

print(f"\n{'asset type':24s} {'rows now':>9s} {'entries':>8s} {'<= cutoff':>9s} {'published':>9s} {'diff':>7s}")
for name, (now, then, rows, undated, after) in counts.items():
    diff = then - PUBLISHED[name]
    if name in SHARES:
        good = abs(diff) / PUBLISHED[name] <= 0.005
    else:
        good = abs(diff) <= 1
    ok &= good
    print(f"{name:24s} {rows:9d} {now:8d} {then:9d} {PUBLISHED[name]:9d} {diff:+7d}  {'ok' if good else 'OUT'}"
          f"   (undated {undated}, designated after cutoff {after})")
total = sum(c[1] for c in counts.values())
print(f"{'all entries':24s} {'':9s} {'':8s} {total:9d} {401419:9d} {total-401419:+7d}")

print(f"\n{'regional share':24s} {'region':26s} {'ours %':>7s} {'published':>9s}")
worst = 0.0
share_rows = []
for name, want in SHARES.items():
    s, snapped = regional[name]
    for region, pub in want.items():
        mine = 100 * s.get(region, 0) / s.sum()
        worst = max(worst, abs(mine - pub))
        share_rows.append((name, region, mine, pub))
        print(f"{name:24s} {region:26s} {mine:7.2f} {pub:9d}  {'ok' if abs(mine-pub) <= 1 else 'OUT'}")
    print(f"{'':24s} points outside generalised polygons, snapped to nearest: {snapped} of {s.sum()}")
ok &= worst <= 1.0
print(f"largest regional difference {worst:.2f} percentage points")
print("VERDICT", "PASS" if ok else "FAIL")

print("\nsensitivity of the reconstructed counts to the cutoff date")
for when in ("2025-03-31", "2025-06-30", "2025-09-30", "2025-12-31"):
    row = []
    for name in SHARES:
        df, date = tables[name]
        row.append(df.loc[(date <= pd.Timestamp(when) + pd.Timedelta("1D")) | date.isna(), "ListEntry"].nunique())
    print(" ", when, dict(zip(SHARES, row)))
lb = tables["listed buildings"][0].drop_duplicates("ListEntry")
print("\nlisted buildings by grade today:", {k: f"{100*v/len(lb):.1f} %" for k, v in lb.Grade.value_counts().items()})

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
s, _ = regional["scheduled monuments"]
s = s.sort_values()
share = 100 * s / s.sum()
fig, ax = plt.subplots()
y = np.arange(len(s))
ax.barh(y, share.to_numpy(), color=NAVY, height=0.62, label="computed from the open register and ONS regions")
pub = SHARES["scheduled monuments"]
ax.plot([pub[r] for r in s.index if r in pub], [i for i, r in enumerate(s.index) if r in pub], "o", ms=13,
        mfc="none", mec=GOLD, mew=2.6, ls="none", label="published, Heritage Counts 2025 (three regions given)")
for i, (r, v) in enumerate(share.items()):
    ax.text(v + 1.3, i, f"{v:.1f} %  ({s[r]:,})", va="center", fontsize=11)
ax.set_yticks(y, [r.replace("Yorkshire and The Humber", "Yorkshire and the Humber") for r in s.index])
ax.set_xlim(0, 48)
ax.set_xlabel("share of scheduled monuments in England (%)")
ax.set_title(f"Scheduled monuments by region: rebuilt {counts['scheduled monuments'][1]:,}, published 20,001")
ax.legend(frameon=False, loc="lower right", fontsize=11)
fig.tight_layout()
fig.savefig(OUT)
print("figure written", OUT.name)
```

## Output

```text
retrieved 2026-12-04 09:38 UTC; listed building layer last edited 2026-12-04 06:55 UTC
regions 9

asset type                rows now  entries <= cutoff published    diff
listed buildings            379699   379699    379498    379580     -82  ok   (undated 0, designated after cutoff 201)
scheduled monuments          20006    20006     19973     20001     -28  ok   (undated 2949, designated after cutoff 33)
parks and gardens             1721     1721      1719      1716      +3  ok   (undated 0, designated after cutoff 2)
battlefields                    47       47        47        46      +1  ok   (undated 0, designated after cutoff 0)
protected wreck sites           57       57        57        57      +0  ok   (undated 0, designated after cutoff 0)
World Heritage Sites            28       19        19        19      +0  ok   (undated 0, designated after cutoff 0)
all entries                                    401313    401419    -106

regional share           region                      ours % published
listed buildings         South West                   23.77        24  ok
listed buildings         South East                   20.30        20  ok
listed buildings         East of England              15.39        15  ok
                         points outside generalised polygons, snapped to nearest: 420 of 379498
scheduled monuments      South West                   35.04        35  ok
scheduled monuments      Yorkshire and The Humber     13.26        13  ok
scheduled monuments      South East                   13.49        13  ok
                         points outside generalised polygons, snapped to nearest: 105 of 19973
parks and gardens        South East                   22.28        22  ok
parks and gardens        South West                   17.98        18  ok
parks and gardens        East of England              13.61        13  ok
                         points outside generalised polygons, snapped to nearest: 0 of 1719
largest regional difference 0.61 percentage points
VERDICT PASS

sensitivity of the reconstructed counts to the cutoff date
  2025-03-31 {'listed buildings': 379415, 'scheduled monuments': 19962, 'parks and gardens': 1716}
  2025-06-30 {'listed buildings': 379457, 'scheduled monuments': 19971, 'parks and gardens': 1718}
  2025-09-30 {'listed buildings': 379498, 'scheduled monuments': 19973, 'parks and gardens': 1719}
  2025-12-31 {'listed buildings': 379549, 'scheduled monuments': 19976, 'parks and gardens': 1720}

listed buildings by grade today: {'II': '91.7 %', 'II*': '5.8 %', 'I': '2.5 %'}
figure written first-light.png
```

## Verdict

**Pass for the stated approximate comparison.** Listed buildings 379,498 (82 under), scheduled monuments 19,973 (28 under), parks and gardens 1,719 (3 over), battlefields 47 (1 over), wreck sites 57, World Heritage Sites 19 from 28 rows. Largest regional difference 0.61 points. These meet criteria (a), (b) and (c) under the implemented assumptions. Including all 2,949 undated monuments gives 19,973 against 20,001; excluding them gives 17,024 by subtraction and would miss the 0.5% tolerance. The receipt does not establish when that rule, the cutoff day or nearest-region assignment was chosen, and records no post-result change to them. The review does not infer a changed method from the existence of assumptions alone. The writer must supply that chronology; if a choice changed after the result was seen, rule B requires partial. The live and historical populations differ, so this pass does not establish recovery of the historical counts. The script and recorded output remain unchanged.

This is a statistical reconstruction. It is not a record of what was designated on a particular day, and it is not evidence for any compliance or planning decision.

## Looking at the gap, after the fact

Not part of the criterion. The register's de-designated sites layer records 105 listings and 24 schedulings removed after 30 September 2025. Adding them back would give 379,603 listed buildings (23 over) and 19,997 scheduled monuments (4 under). This is arithmetic sensitivity, not an identifier-level reconciliation of the historical population or proof of what caused the gap.

Review and rework status: the dated Bench probe below closes current pyproj and openpyxl installation/import/call evidence. The live API has no immutable snapshot URL or checksum here, so a future run cannot be promised the recorded counts. The recorded 272 seconds is displayed as 5 minutes rounded up. During review, the official Heritage Counts page was readable through web retrieval while direct HTTP returned 403; its archived copy was also readable. Rework inspected the retained earlier scripts, logs and modification times. Both retained scripts contain all three choices, but the earlier script's modification time follows its saved result log. The order of choosing undated-entry inclusion, the cutoff day and nearest-region assignment is not recorded; file times alone cannot establish that any of these choices changed after a result was seen. Pass remains limited to the approximate numerical comparison.

## Menu dry runs, not part of the criterion

Run once with `uv run --managed-python --script menu_checks.py <download folder>`.

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "pandas==3.1.2",
#     "openpyxl==3.1.5",
#     "requests==2.34.2",
#     "pyproj==3.8.0",
# ]
# ///
"""Dry runs behind menu asks in the heritage pack. Not part of the pass criterion.

Prints counts only. No addresses or site positions are printed.

usage: uv run --script menu_checks.py <download folder>
"""
import io
import pathlib
import sys

import openpyxl
import pandas as pd
import requests
from pyproj import Transformer

S = requests.Session()
S.headers["User-Agent"] = "research-bench/0.1"
dest = pathlib.Path(sys.argv[1])
dest.mkdir(parents=True, exist_ok=True)
BASE = "https://services-eu1.arcgis.com/ZOdPfBS3aqqDYPUQ/arcgis/rest/services"
NHLE = f"{BASE}/National_Heritage_List_for_England_NHLE_v02_VIEW/FeatureServer"


def get(url, **params):
    r = S.get(url, params=params, timeout=180)
    r.raise_for_status()
    j = r.json()
    if "error" in j:
        raise RuntimeError(j["error"])
    return j


# 1. designated assets within 500 m of a point (a public point in central York)
x, y = 460300, 452000
lon, lat = Transformer.from_crs(27700, 4326, always_xy=True).transform(x, y)
print(f"example point: British National Grid {x}, {y} = WGS84 {lon:.4f}, {lat:.4f}")
for name, lid in (("listed buildings", 0), ("scheduled monuments", 6), ("parks and gardens", 7)):
    j = get(f"{NHLE}/{lid}/query", where="1=1", geometry=f"{x},{y}", geometryType="esriGeometryPoint",
            inSR=27700, distance=500, units="esriSRUnit_Meter", spatialRel="esriSpatialRelIntersects",
            returnCountOnly="true", f="json")
    print(f"  within 500 m, {name}: {j['count']}")
print("page size limit of the listed building layer:", get(f"{NHLE}/0", f="json").get("maxRecordCount"))

# 2. de-designations recorded since the cutoff used in the first light
D = f"{BASE}/Delisted/FeatureServer/0"
total = get(f"{D}/query", where="1=1", returnCountOnly="true", f="json")["count"]
rows, offset = [], 0
while offset < total:
    j = get(f"{D}/query", where="1=1", outFields="DateRemovedFromList,HERITAGECATEGORYDESCRIPTION",
            returnGeometry="false", resultOffset=offset, resultRecordCount=1000, f="json")
    batch = [f["attributes"] for f in j["features"]]
    if not batch:
        break
    rows += batch
    offset += len(batch)
d = pd.DataFrame(rows)
when = d["DateRemovedFromList"]
when = pd.to_datetime(when, unit="ms", errors="coerce") if pd.api.types.is_numeric_dtype(when) else pd.to_datetime(when, errors="coerce", dayfirst=True)
after = d[when > pd.Timestamp("2025-09-30")]
print("de-designated sites layer: rows", len(d), "| with a readable removal date", int(when.notna().sum()),
      "| latest", str(when.max())[:10])
print("removed after 30 September 2025, by category:", after["HERITAGECATEGORYDESCRIPTION"].value_counts().to_dict())

# 3. other national layers
for service in ("Historic England Heritage at Risk Register 2026 points", "Conservation_Areas"):
    u = f"{BASE}/{requests.utils.quote(service)}/FeatureServer"
    layers = get(u, f="json")["layers"]
    c = get(f"{u}/{layers[0]['id']}/query", where="1=1", returnCountOnly="true", f="json")["count"]
    print(f"{service}: {c} features in layer {layers[0]['name']!r}")

# 4. US National Register spreadsheet: how many entries carry a restricted address
NPS = "https://www.nps.gov/subjects/nationalregister/upload/national-register-listed_20260522.xlsx"
p = dest / "nrhp.xlsx"
if not p.exists():
    r = S.get(NPS, timeout=600)
    r.raise_for_status()
    p.write_bytes(r.content)
wb = openpyxl.load_workbook(io.BytesIO(p.read_bytes()), read_only=True, data_only=True)
it = wb.worksheets[0].iter_rows(values_only=True)
head = [str(h).strip() for h in next(it)]
df = pd.DataFrame(it, columns=head)
res = df["Restricted Address"].fillna("").astype(str).str.strip()
print("US National Register listed spreadsheet: rows", len(df), "| restricted address true", int(res.str.lower().eq("true").sum()))
```

```text
example point: British National Grid 460300, 452000 = WGS84 -1.0825, 53.9606
  within 500 m, listed buildings: 655
  within 500 m, scheduled monuments: 10
  within 500 m, parks and gardens: 1
page size limit of the listed building layer: 2000
de-designated sites layer: rows 2736 | with a readable removal date 2736 | latest 2026-11-26
removed after 30 September 2025, by category: {'Listing': 105, 'Scheduling': 24}
Historic England Heritage at Risk Register 2026 points: 4991 features in layer 'HAR_2026_OTHR_WGS84_Point'
Conservation_Areas: 8749 features in layer 'Conservation Areas'
US National Register listed spreadsheet: rows 100866 | restricted address true 5704
```

## Care

The scripts print counts only. The US spreadsheet marks 5,704 entries as restricted address; treat their locations as withheld.


## Bench probe

2026-12-04, macOS arm64. This shared probe pins the union of the four benches; the argument selects the tools called for this subfield. Each listed Python package was imported and called. Requests constructs a prepared request offline; this does not claim to test any remote service. uv was versioned and used to locate the managed interpreter. No administrator access was required.

Save the following as `bench_probe.py` at the bench root. Command as run, with paths relative to that root:

```sh
env UV_CACHE_DIR="$PWD/rework/env/uv-cache" UV_PYTHON_INSTALL_DIR="$PWD/rework/env/uv-python" MPLCONFIGDIR="$PWD/rework/env/mpl" XDG_CACHE_HOME="$PWD/rework/env/cache" PROJ_USER_WRITABLE_DIRECTORY="$PWD/rework/env/proj" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --managed-python --script bench_probe.py heritage > rework-heritage.out 2> rework-heritage.err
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
bench heritage; Python 3.12.15; Darwin arm64
requests==2.34.2: prepared GET https://example.org/?probe=1
pandas==3.1.2: grouped sum=5
numpy==2.5.5: dot=11
shapely==2.2.0: point in polygon=True
pyproj==3.8.0: EPSG:4326 to EPSG:3857 origin=(0.0, 0.0)
openpyxl==3.1.5: xlsx roundtrip=42
matplotlib==3.11.2: saved PNG signature=89504e470d0a1a0a
uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
uv real call: managed Python found=True
PROBE PASS
```

The original first-light scripts, criteria and output above are unchanged. This probe closes installation/import/call evidence for the tools it prints; it does not rerun the scientific result or change its outcome.

## Rework evidence, 2026-12-04

Save the following as `evidence_checks.py` at the bench root. Commands as run:

```sh
env UV_CACHE_DIR="$PWD/rework/env/uv-cache" UV_PYTHON_INSTALL_DIR="$PWD/rework/env/uv-python" MPLCONFIGDIR="$PWD/rework/env/mpl" XDG_CACHE_HOME="$PWD/rework/env/cache" uv run --managed-python --script evidence_checks.py heritage > rework-heritage-evidence.out 2> rework-heritage-evidence.err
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
prior/work/heritage/code/first_light.py: mtime=2026-12-04T06:44:42+00:00 sha256=ef9f8811f203d097c7e83a63bafea8fd5261373ada1a74a48f43cdf6b54ef2db
  65: CUTOFF = pd.Timestamp("2025-09-30 23:59:59")
  121: keep = df[(date <= CUTOFF) | date.isna()]
  133: j_pt, j_poly = tree.query_nearest(pts[outside], all_matches=False)
prior/work/heritage/run.log: mtime=2026-12-04T06:43:26+00:00 sha256=5439d790fc9f6a460a8d9fa9bca36466f0ccba877f7bcad7e84f0a4a30505239
  retrieved 2026-12-04 06:36 UTC; listed building layer last edited 2026-12-03 06:48 UTC
prior/heritage.json: mtime=2026-12-04T07:48:17+00:00 sha256=31441d445107ecdc11c794210bc62a59be8e02eea8ea2e9f2b55e2092ba84308
src/heritage/first_light.py: mtime=2026-12-04T09:20:57.913909+00:00 sha256=26f2e1e36490b967962ba58c6fe337c6a3903d429a271961dbfa12b4cc2ef8b6
  75: CUTOFF = pd.Timestamp("2025-09-30 23:59:59")
  131: keep = df[(date <= CUTOFF) | date.isna()]
  143: j_pt, j_poly = tree.query_nearest(pts[outside], all_matches=False)
logs/heritage.out: mtime=2026-12-04T09:42:01.985965+00:00 sha256=f51d2a3143c290c4b1257f022609f24e2b6082a9f95cb63ebb85991a9a75c5d0
  retrieved 2026-12-04 09:38 UTC; listed building layer last edited 2026-12-04 06:55 UTC
Earliest retained script has all three choices, but its mtime follows the earliest retained result log.
File times do not identify which edits followed a result; choice order is not recorded.
maritime: recorded cold=63s, warm=4s, rounded-up cold minutes=2
heritage: recorded cold=272s, warm=56s, rounded-up cold minutes=5
computational: recorded cold=149s, warm=3s, rounded-up cold minutes=3
collections: recorded cold=171s, warm=2s, rounded-up cold minutes=3
src/timed.sh starts its cold timer before uv run in a new bench with empty Python/package caches.
The recorded figure covers environment build plus first result, not investigation or later bench probes.
```

The inspected retained sources are listed and hashed above. No earlier version documenting the moment any of the three choices changed was found in the scoped run-folder inspection. Modification times alone cannot settle the choice order. The approximate numerical pass is retained; the chronology remains open.

The timing files and the retained timing wrapper identify the cold run unambiguously. Displayed minutes remain whole numbers rounded up from that first result; later probe installation, debugging and plot work are excluded.

Run on 2026-12-04, macOS arm64, Python 3.12.15, from an empty bench folder. Reviewed verdict: **pass** for the stated approximate comparison under its recorded assumptions. The historical population was not recovered and the timing of the undated-entry rule is unrecorded.

