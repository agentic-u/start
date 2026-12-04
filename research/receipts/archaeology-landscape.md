# Landscape, GIS and remote sensing: Mound A volume receipt

Run on 2026-12-04, macOS 26.2 arm64, Python 3.12.15, uv 0.13.1, from an empty bench folder with an empty uv cache. Verdict: **pass, on the second attempt**. The first attempt failed and is described below.

## Published result

Grooms SB, Ward GMV, Kidder TR. 2023. "Convergence at Poverty Point: a revised chronology of the Late Archaic Lower Mississippi Valley". Antiquity 97(396): 1453-1469. https://doi.org/10.15184/aqy.2023.155 (open access, CC BY). The article says Mound A comprises "approximately 238 500m3 of earth", citing Ortmann & Kidder 2013, Geoarchaeology 28(1): 66-86 (record: https://api.crossref.org/works/10.1002/gea.21430). Only the abstract record of the 2013 paper was read, so its method of measurement is not known here and no like-for-like method is claimed.

Data: USGS 3DEP 1 m bare-earth elevation, project `LA_NortheastDOTD_2017_C20`, vertical datum NAVD88, read as a 1,000 m square window from the cloud-optimised GeoTIFF on the public USGS bucket. Poverty Point is a public monument and World Heritage property, and a place of Native American heritage. For any site that is not already public in this way, withhold coordinates.

## Pass criterion, fixed before the first run

Base: least-squares plane through ground in an annulus 160-230 m from the footprint centre, re-fitted after dropping cells more than 0.5 m off it. Footprint: the connected area containing the summit that stands more than 0.5 m above that plane. Volume: sum of height above the plane over the footprint. Pass: within 15% of 238,500 m3 with a footprint that does not run off the clip.

## Result

252,771 m3 against about 238,500 m3: +6.0%. **Pass.** Footprint 74,503 m2, summit 21.70 m above the base plane.

The footprint takes in a low apron west and south-west of the mound. Whether that belongs to the mound is a question for those who know the site. Of ten choices of base and threshold, eight keep the footprint on the clip and give 203,580 to 256,319 m3. The other two (threshold 0.25 m, ground tolerance 1.0 m) spread into surrounding ground and are not mound volumes. The agreement depends on these choices, and the number should not be quoted without them.

## The failed first attempt

A 700 m square centred north of the mound gave 250,993 m3, inside the 15% band, but the footprint ran off the south edge, which the code counts as a failure. The run had also taken a point 3.5 m below the true summit as the summit, because the true one lay outside its search circle. The square was re-centred near the mound and widened to 1,000 m. Base, threshold, footprint rule and tolerance were not changed.

## Timing

Empty folder to result: 71 s (install 6 s, run 65 s) for the script below. The first attempt took 250 s. Two earlier cold runs of the same method, before the figure's palette was settled, took 103 s and 91 s and printed the same volumes.

## How to rerun

From an empty bench folder holding the script below as `work/first-light/mound_a.py`:

```sh
uv run --managed-python --script work/first-light/mound_a.py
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

Opened Grooms, Ward and Kidder (2023), section "Overview of the Poverty Point culture", at https://doi.org/10.15184/aqy.2023.155. It states "approximately 238 500m3 of earth" and attributes the estimate to Ortmann and Kidder (2013). The latter's publisher record at https://onlinelibrary.wiley.com/doi/10.1002/gea.21430 confirms Geoarchaeology 28(1): 66-86; its full-text link returned the abstract. The comparison is therefore explicitly to a secondary source, with the original measurement method unverified.

Both criteria pass in the recorded output: 252,771 m3 is within 15% of 238,500 m3 and the footprint does not touch the clip edge. The first attempt's cropped input is disclosed in pack and page. The receipt says only centre and window size changed; the first script and complete failed output are not supplied, so that history cannot be checked independently. No analysis was rerun. Every First light and page firstLight number traces to output, criteria or source metadata; one minute rounds 71 seconds.

The plot was inspected. The summit search is restricted to a circle and has no automated comparison against the full clip's maximum; the menu now promises an edge test and inspection map rather than proof of the true summit. The two-model relief probe uses different windows, so it does not quantify retained relief over a matched footprint. Report-reading asks require supplied page-labelled text; no PDF/OCR package is on the bench.

All Sources and page bench/data URLs were attempted. The USGS programme URL returned HTTP 403 in direct fetch, but its official page with a trailing slash was readable through web search. The ImageServer HTML returned HTTP 504; its `?f=pjson` service description opened successfully. Other cited URLs resolved to their named official sources. Complete first-light versions and both scripts are recorded; the later probe lacks a dependency-resolution log and the saved first-light lockfile is absent. No personal paths occur in this receipt.

## Recorded first-light script

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = ["matplotlib==3.11.2", "numpy==2.5.5", "pillow==13.0.0",
#                 "pyproj==3.8.0", "rasterio==1.5.2", "scipy==1.18.1"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""First light, landscape: re-measure the volume of Mound A, Poverty Point
(Louisiana), from public USGS 3DEP 1 m bare-earth LiDAR and set it beside the
published estimate of about 238,500 cubic metres (Ortmann & Kidder 2013, as
quoted in Grooms, Ward & Kidder 2023, Antiquity 97, 1453,
https://doi.org/10.15184/aqy.2023.155).

Run from the bench root:
    uv run --managed-python --locked --script work/first-light/mound_a.py

Method and pass criterion, fixed before the first run:
  base      least-squares plane through ground in an annulus 160-230 m from the
            footprint centre, re-fitted after dropping cells more than 0.5 m off
            the plane (other earthworks, cuts, spoil);
  footprint the connected area containing the summit that stands more than 0.5 m
            above that plane;
  volume    sum of height above plane over the footprint, 1 m cells;
  PASS      volume within 15 per cent of 238,500 m3, and a footprint that does
            not run off the clip. The spread across other defensible bases and
            thresholds is reported whatever the verdict.

History. Run 1 used a 700 m square centred north of the mound. It gave
250,993 m3, but the footprint ran off the south edge, so it failed. It had also
stopped 3.5 m short of the real summit, which lay outside its 150 m search
circle. This version re-centres near the mound and widens the square to
1,000 m. Base, threshold, footprint rule and tolerance are unchanged.
"""
import hashlib
import pathlib

import matplotlib as mpl
import numpy as np
import rasterio
from PIL import Image
from pyproj import Transformer
from rasterio.windows import from_bounds
from scipy import ndimage
from scipy.interpolate import griddata

mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LightSource

URL = ("https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1m/Projects/"
       "LA_NortheastDOTD_2017_C20/TIFF/USGS_1M_15_x64y362_LA_NortheastDOTD_2017_C20.tif")
PUBLISHED = 238_500.0
APPROX_LONLAT = (-91.4112, 32.6356)  # public monument, state park and World Heritage property
HALF = 500  # metres either side
DATA = pathlib.Path("data/poverty-point")
OUT = pathlib.Path("work/first-light")
DATA.mkdir(parents=True, exist_ok=True)
clip = DATA / "mound_a_1m.tif"

if not clip.exists():
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR"):
        with rasterio.open("/vsicurl/" + URL) as src:
            x, y = Transformer.from_crs(4326, src.crs, always_xy=True).transform(*APPROX_LONLAT)
            win = from_bounds(x - HALF, y - HALF, x + HALF, y + HALF, src.transform)
            win = win.round_offsets().round_lengths()
            z = src.read(1, window=win)
            prof = dict(driver="GTiff", height=z.shape[0], width=z.shape[1], count=1,
                        dtype=z.dtype, crs=src.crs, transform=src.window_transform(win),
                        nodata=src.nodata, compress="deflate")
    with rasterio.open(clip, "w", **prof) as dst:
        dst.write(z, 1)
with rasterio.open(clip) as src:
    z = src.read(1).astype(float)
    crs, res, nodata = src.crs, src.res, src.nodata
    tr = src.transform
print("source", URL.rsplit("/", 1)[1])
print("clip", z.shape, "cell", res, "crs", crs.to_string()[:60], "| vertical NAVD88 metres")
print("sha256 of clip", hashlib.sha256(clip.read_bytes()).hexdigest()[:16])
assert nodata is None or not np.any(z == nodata), "holes in the clip"
print("elevation range %.2f to %.2f m" % (z.min(), z.max()))

cell = res[0] * res[1]
rows, cols = np.indices(z.shape)
centre0 = np.array(z.shape) / 2
near = np.hypot(rows - centre0[0], cols - centre0[1]) < 150
summit = np.unravel_index(np.argmax(np.where(near, z, -np.inf)), z.shape)
sx, sy = tr * (summit[1] + 0.5, summit[0] + 0.5)
slon, slat = Transformer.from_crs(crs, 4326, always_xy=True).transform(sx, sy)
print("summit %.2f m NAVD88 near %.4f N %.4f W" % (z[summit], slat, -slon))


def fit_plane(mask, tol):
    keep = mask.copy()
    for _ in range(20):
        A = np.c_[cols[keep], rows[keep], np.ones(keep.sum())]
        coef = np.linalg.lstsq(A, z[keep], rcond=None)[0]
        resid = z - (coef[0] * cols + coef[1] * rows + coef[2])
        new = mask & (np.abs(resid) <= tol)
        if np.array_equal(new, keep):
            break
        keep = new
    return coef[0] * cols + coef[1] * rows + coef[2], keep


def footprint_of(height, thresh):
    lab, _ = ndimage.label(height > thresh)
    return ndimage.binary_fill_holes(lab == lab[summit])


def measure(r_in=160, r_out=230, tol=0.5, thresh=0.5, verbose=False):
    centre = np.array(summit, float)
    for _ in range(10):
        d = np.hypot(rows - centre[0], cols - centre[1])
        base, kept = fit_plane((d >= r_in) & (d <= r_out), tol)
        h = z - base
        fp = footprint_of(h, thresh)
        new = np.array(ndimage.center_of_mass(fp))
        if np.hypot(*(new - centre)) < 0.5:
            break
        centre = new
    vol = float(h[fp].sum() * cell)
    touches = fp[0].any() or fp[-1].any() or fp[:, 0].any() or fp[:, -1].any()
    out = dict(volume=vol, area=float(fp.sum() * cell), height=float(h[summit]),
               kept=int(kept.sum()), ring=int(((np.hypot(rows - centre[0], cols - centre[1]) >= r_in)
                                              & (np.hypot(rows - centre[0], cols - centre[1]) <= r_out)).sum()),
               edge=bool(touches), fp=fp, base=base, h=h)
    if verbose:
        ys, xs = np.nonzero(fp)
        print("footprint area %.0f m2, bounding box %d m E-W x %d m N-S" %
              (out["area"], xs.max() - xs.min() + 1, ys.max() - ys.min() + 1))
        print("summit height above base plane %.2f m" % out["height"])
        print("base annulus cells kept %d of %d; footprint reaches clip edge: %s"
              % (out["kept"], out["ring"], out["edge"]))
        A = np.c_[cols[kept], rows[kept]]
        print("rms of kept ground about the plane %.2f m" % np.sqrt(np.mean((z - base)[kept] ** 2)))
    return out


print("\n== primary method")
main = measure(verbose=True)
diff = main["volume"] / PUBLISHED - 1
print("volume %.0f m3 | published about %.0f m3 | difference %+.1f per cent" %
      (main["volume"], PUBLISHED, 100 * diff))
verdict = abs(diff) <= 0.15 and not main["edge"]
print("verdict:", "PASS" if verdict else "FAIL")

print("\n== sensitivity (same data, other defensible choices)")
table = []
for label, kw in [("threshold 0.25 m", dict(thresh=0.25)), ("threshold 1.0 m", dict(thresh=1.0)),
                  ("annulus 140-200 m", dict(r_in=140, r_out=200)),
                  ("annulus 180-260 m", dict(r_in=180, r_out=260)),
                  ("ground tolerance 0.25 m", dict(tol=0.25)),
                  ("ground tolerance 1.0 m", dict(tol=1.0))]:
    m = measure(**kw)
    table.append((label, m["volume"], m["edge"]))
    print("%-34s %9.0f m3  %+6.1f %%  area %6.0f m2%s" %
          (label, m["volume"], 100 * (m["volume"] / PUBLISHED - 1), m["area"],
           "  FOOTPRINT RUNS OFF THE CLIP, not a mound volume" if m["edge"] else ""))

# a base interpolated across the same footprint from the ground at its rim
fp = main["fp"]
rim = ndimage.binary_dilation(fp, iterations=3) & ~fp
pts = np.c_[rows[rim], cols[rim]]
for method in ("linear", "nearest"):
    surf = np.full(z.shape, np.nan)
    surf[fp] = griddata(pts, z[rim], (rows[fp], cols[fp]), method=method)
    v = float(np.nansum(z[fp] - surf[fp]) * cell)
    table.append(("rim-interpolated base, " + method, v, False))
    print("%-34s %9.0f m3  %+6.1f %%" % ("rim-interpolated base, " + method, v, 100 * (v / PUBLISHED - 1)))
flat = np.median(z[rim])
v = float((z[fp] - flat).sum() * cell)
table.append(("flat base at median rim height", v, False))
print("%-34s %9.0f m3  %+6.1f %%" % ("flat base at median rim height", v, 100 * (v / PUBLISHED - 1)))
closed = [v for _, v, edge in table if not edge] + [main["volume"]]
print("choices whose footprint stays on the clip: %d of %d, %.0f to %.0f m3"
      % (len(closed), len(table) + 1, min(closed), max(closed)))

# -------------------------------------------------------------- figure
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
fig = plt.figure()
ax = fig.add_axes([0.02, 0.07, 0.43, 0.77])
shade = LightSource(azdeg=315, altdeg=35).hillshade(z, vert_exag=3, dx=res[0], dy=res[1])
ext = [-z.shape[1] / 2, z.shape[1] / 2, -z.shape[0] / 2, z.shape[0] / 2]
ax.imshow(shade, cmap="gray", extent=ext, interpolation="bilinear")
ax.contour(np.arange(z.shape[1]) + ext[0] + 0.5, ext[3] - np.arange(z.shape[0]) - 0.5,
           main["fp"].astype(float), levels=[0.5], colors=[NAVY], linewidths=1.8)
bx = ext[0] + 40
ax.plot([bx, bx + 100], [ext[2] + 35] * 2, color=GOLD, lw=3)
ax.text(bx + 50, ext[2] + 50, "100 m", ha="center", color=GOLD, fontsize=11)
ax.annotate("N", xy=(ext[1] - 40, ext[3] - 25), xytext=(ext[1] - 40, ext[3] - 105), ha="center",
            color=GOLD, arrowprops=dict(arrowstyle="->", color=GOLD))
ax.set_xticks([])
ax.set_yticks([])
ax.set_title("Hillshade and measured footprint", fontsize=12)
ax2 = fig.add_axes([0.65, 0.13, 0.33, 0.71])
rows_ = [("primary method", main["volume"], False)] + table
labels = [l.replace(" base, ", " base,\n").replace("flat base at median rim height",
                                                   "flat base, median rim") for l, _, _ in rows_]
ypos = np.arange(len(rows_))[::-1]
ax2.axvspan(PUBLISHED * 0.85, PUBLISHED * 1.15, color=GOLD, alpha=0.13, lw=0)
ax2.axvline(PUBLISHED, color=GOLD, lw=2.2)
for k, (_, v, edge) in enumerate(rows_):
    if edge:
        ax2.text(PUBLISHED * 1.02, ypos[k], "footprint ran off the clip", va="center",
                 fontsize=9, color="#6b6f7c")
    else:
        ax2.plot(v, ypos[k], "o", color=NAVY if k == 0 else GREY, ms=10 if k == 0 else 7)
ax2.set_yticks(ypos, labels, fontsize=9.5)
shown = [v for _, v, edge in rows_ if not edge]
ax2.set_xlim(min(shown + [PUBLISHED * 0.85]) * 0.96, max(shown + [PUBLISHED * 1.15]) * 1.04)
ax2.xaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda v, p: f"{v/1000:.0f}"))
ax2.set_xlabel("volume, thousand m$^3$ (band: 15%)", fontsize=11)
fig.text(0.02, 0.93, "Mound A, Poverty Point: volume from public 1 m LiDAR", fontsize=15)
fig.text(0.65, 0.87, "gold line: published ~238,500 m$^3$", fontsize=10.5, color="#8a6500")
png = OUT / "archaeology-landscape.png"
fig.savefig(png)
# The hillshade makes a full-colour PNG too large for the page, so map it to a
# fixed palette: a grey ramp for the relief plus the figure's own colours and
# their blends with the background. An automatic palette dulled the gold line.
bg = np.array((251, 249, 244))
pal = [(v, v, v) for v in np.linspace(40, 255, 48).round().astype(int)]
for c in ((212, 154, 0), (28, 37, 69), (138, 143, 156), (138, 101, 0), (107, 111, 124)):
    pal += [tuple((t * np.array(c) + (1 - t) * bg).round().astype(int)) for t in np.linspace(1.0, 0.2, 9)]
pal += [tuple(bg), (245, 237, 212)]
palette = Image.new("P", (1, 1))
flat_pal = [int(x) for c in pal for x in c]
palette.putpalette(flat_pal + flat_pal[-3:] * (256 - len(pal)))
Image.open(png).convert("RGB").quantize(palette=palette, dither=Image.Dither.NONE).save(png, optimize=True)
print("figure written, %d bytes" % png.stat().st_size)
```

## Output

```text
cold run landscape, 2026-12-04 01:59 PST, macOS 26.2 arm64, uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
Downloading cpython-3.12.15-macos-aarch64-none (download) (23.9MiB)
 Downloaded cpython-3.12.15-macos-aarch64-none (download)
Creating script environment at: <uv cache>/environments-v2/mound-a-6e2a4dd0e6daae51
Resolved 18 packages in 0.80ms
Downloading pyproj (4.8MiB)
Downloading rasterio (22.4MiB)
Downloading numpy (5.3MiB)
Downloading pillow (4.6MiB)
Downloading matplotlib (8.9MiB)
Downloading fonttools (3.6MiB)
Downloading scipy (19.5MiB)
 Downloaded fonttools
 Downloaded pyproj
 Downloaded pillow
 Downloaded numpy
 Downloaded matplotlib
 Downloaded scipy
 Downloaded rasterio
Prepared 18 packages in 3.34s
Installed 18 packages in 101ms
 + affine==3.0.1
 + attrs==26.1.0
 + certifi==2026.11.20
 + click==8.5.1
 + contourpy==1.4.0
 + cycler==0.12.1
 + fonttools==4.69.1
 + kiwisolver==1.5.1
 + matplotlib==3.11.2
 + numpy==2.5.5
 + packaging==26.4
 + pillow==13.0.0
 + pyparsing==3.3.3
 + pyproj==3.8.0
 + python-dateutil==4.0.0
 + rasterio==1.5.2
 + scipy==1.18.1
 + tzdata==2026.6
install exit 0 seconds 6
Matplotlib is building the font cache; this may take a moment.
source USGS_1M_15_x64y362_LA_NortheastDOTD_2017_C20.tif
clip (1000, 1000) cell (1.0, 1.0) crs EPSG:26915 | vertical NAVD88 metres
sha256 of clip 8fe3117fb978b800
elevation range 21.79 to 51.01 m
summit 51.01 m NAVD88 near 32.6353 N 91.4112 W

== primary method
footprint area 74503 m2, bounding box 414 m E-W x 374 m N-S
summit height above base plane 21.70 m
base annulus cells kept 55562 of 85762; footprint reaches clip edge: False
rms of kept ground about the plane 0.20 m
volume 252771 m3 | published about 238500 m3 | difference +6.0 per cent
verdict: PASS

== sensitivity (same data, other defensible choices)
threshold 0.25 m                      997198 m3  +318.1 %  area 472675 m2  FOOTPRINT RUNS OFF THE CLIP, not a mound volume
threshold 1.0 m                       226739 m3    -4.9 %  area  45148 m2
annulus 140-200 m                     203580 m3   -14.6 %  area  38548 m2
annulus 180-260 m                     245327 m3    +2.9 %  area  71109 m2
ground tolerance 0.25 m               256319 m3    +7.5 %  area  76038 m2
ground tolerance 1.0 m                308749 m3   +29.5 %  area 122935 m2  FOOTPRINT RUNS OFF THE CLIP, not a mound volume
rim-interpolated base, linear         216315 m3    -9.3 %
rim-interpolated base, nearest        216539 m3    -9.2 %
flat base at median rim height        232507 m3    -2.5 %
choices whose footprint stays on the clip: 8 of 10, 203580 to 256319 m3
figure written, 130548 bytes
run exit 0 seconds 65
total seconds 71
```

## Menu asks run afterwards

Script (`work/probes/menu_probe.py`):

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = ["matplotlib==3.11.2", "numpy==2.5.5", "pyproj==3.8.0", "rasterio==1.5.2", "scipy==1.18.1"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Run the asks listed in the landscape pack. From the bench root, after first light:
    uv run --managed-python --script work/probes/menu_probe.py
"""
import json
import pathlib
import urllib.request

import matplotlib as mpl
import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.windows import from_bounds
from scipy import ndimage, sparse
from scipy.sparse.csgraph import dijkstra

mpl.use("Agg")
from matplotlib.colors import LightSource

OUT = pathlib.Path("work/probes")
with rasterio.open("data/poverty-point/mound_a_1m.tif") as src:
    z, tr, crs = src.read(1).astype(float), src.transform, src.crs
    prof = src.profile
print("1 m clip", z.shape, crs.to_string())

# 1. hillshades from eight directions and a local relief model
shades = np.stack([LightSource(azdeg=a, altdeg=35).hillshade(z, vert_exag=3, dx=1, dy=1) for a in range(0, 360, 45)])
lrm = z - ndimage.gaussian_filter(z, 15)
prof.update(dtype="float32")
with rasterio.open(OUT / "local_relief.tif", "w", **prof) as dst:
    dst.write(lrm.astype("float32"), 1)
print("hillshade stack", shades.shape, "| local relief range %.2f to %.2f m" % (lrm.min(), lrm.max()))

# 2. viewshed from the summit, observer 1.6 m, along 720 rays
sr, sc = np.unravel_index(np.argmax(z), z.shape)
vis = np.zeros(z.shape, bool)
eye = z[sr, sc] + 1.6
for az in np.linspace(0, 2 * np.pi, 2880, endpoint=False):
    d = np.arange(1.0, 480.0)
    r = np.round(sr - d * np.cos(az)).astype(int)
    c = np.round(sc + d * np.sin(az)).astype(int)
    ok = (r >= 0) & (r < z.shape[0]) & (c >= 0) & (c < z.shape[1])
    r, c, d = r[ok], c[ok], d[ok]
    ang = (z[r, c] - eye) / d
    vis[r[ang >= np.maximum.accumulate(ang) - 1e-9], c[ang >= np.maximum.accumulate(ang) - 1e-9]] = True
rr, cc = np.indices(z.shape)
disc = np.hypot(rr - sr, cc - sc) <= 450
print("bare-earth viewshed from the summit within 450 m: %.0f per cent of cells seen" % (100 * vis[disc].mean()))

# 3. least-cost walking path with Tobler's function on a 5 m grid
g = z[::5, ::5]
n = g.size
ids = np.arange(n).reshape(g.shape)
rows, cols, cost = [], [], []
for dr, dc in [(0, 1), (1, 0), (1, 1), (1, -1), (0, -1), (-1, 0), (-1, -1), (-1, 1)]:
    a = ids[max(0, -dr):g.shape[0] - max(0, dr), max(0, -dc):g.shape[1] - max(0, dc)]
    b = ids[max(0, dr):g.shape[0] + min(0, dr), max(0, dc):g.shape[1] + min(0, dc)]
    dist = 5 * np.hypot(dr, dc)
    slope = (g.ravel()[b.ravel()] - g.ravel()[a.ravel()]) / dist
    speed = 6 * np.exp(-3.5 * np.abs(slope + 0.05)) / 3.6  # m/s
    rows.append(a.ravel())
    cols.append(b.ravel())
    cost.append(dist / speed)
graph = sparse.csr_matrix((np.concatenate(cost), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))
start, end = ids[5, 5], ids[sr // 5, sc // 5]
dist, pred = dijkstra(graph, indices=start, return_predecessors=True)
node, steps = end, 0
while node != start:
    node, steps = pred[node], steps + 1
back = dijkstra(graph, indices=end)[start]
print("Tobler path NW corner to summit: %.1f min up, %.1f min back, %d steps" % (dist[end] / 60, back / 60, steps))

# 4. Copernicus 30 m surface model over the same square
url = ("https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N32_00_W092_00_DEM/"
       "Copernicus_DSM_COG_10_N32_00_W092_00_DEM.tif")
lon, lat = Transformer.from_crs(crs, 4326, always_xy=True).transform(*(tr * (sc + 0.5, sr + 0.5)))
with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR"):
    with rasterio.open("/vsicurl/" + url) as src:
        win = from_bounds(lon - 0.002, lat - 0.002, lon + 0.002, lat + 0.002, src.transform)
        cop = src.read(1, window=win.round_offsets().round_lengths())
        print("Copernicus GLO-30 crs", src.crs, "| max near summit %.1f m (lidar summit %.1f m, other vertical datum)"
              % (cop.max(), z[sr, sc]))
        print("Copernicus relief in a 0.004 degree square %.1f m | lidar relief in the clip %.1f m"
              % (cop.max() - cop.min(), z.max() - z.min()))

# 5. Sentinel-2 L2A: find low-cloud scenes and read NDVI over the square
body = {"collections": ["sentinel-2-l2a"], "bbox": [lon - 0.004, lat - 0.004, lon + 0.004, lat + 0.004],
        "datetime": "2025-06-01T00:00:00Z/2025-09-30T23:59:59Z", "limit": 100,
        "query": {"eo:cloud_cover": {"lt": 10}}}
req = urllib.request.Request("https://earth-search.aws.element84.com/v1/search", data=json.dumps(body).encode(),
                             headers={"Content-Type": "application/json", "User-Agent": "research-bench"})
items = json.load(urllib.request.urlopen(req, timeout=90))["features"]
print("Sentinel-2 scenes, June to September 2025, cloud under 10 per cent:", len(items))
item = sorted(items, key=lambda f: f["properties"]["eo:cloud_cover"])[0]
bands = {}
for k in ("red", "nir"):
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR"):
        with rasterio.open("/vsicurl/" + item["assets"][k]["href"]) as src:
            x, y = Transformer.from_crs(4326, src.crs, always_xy=True).transform(lon, lat)
            win = from_bounds(x - 400, y - 400, x + 400, y + 400, src.transform).round_offsets().round_lengths()
            bands[k] = src.read(1, window=win).astype(float)
ndvi = (bands["nir"] - bands["red"]) / (bands["nir"] + bands["red"])
print("scene", item["id"], item["properties"]["datetime"][:10], "| NDVI median %.2f, 5-95%% %.2f to %.2f"
      % (np.median(ndvi), *np.percentile(ndvi, [5, 95])))

# 6. what the national elevation index says about the 1 m product
import urllib.parse

q = {"geometry": f"{lon:.4f},{lat:.4f}", "geometryType": "esriGeometryPoint", "inSR": 4326,
     "spatialRel": "esriSpatialRelIntersects", "outFields": "*", "returnGeometry": "false", "f": "json"}
u = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/query?" + urllib.parse.urlencode(q)
d = json.load(urllib.request.urlopen(u, timeout=90))
print("3DEP index entries at the summit:", len(d.get("features", [])))
for f in d.get("features", [])[:6]:
    a = {k: v for k, v in f["attributes"].items() if v not in (None, "")}
    print("   ", {k: a[k] for k in list(a) if k.lower() in ("name", "productname", "project", "verticaldatum", "dem_type")})
```

Output:

```text
1 m clip (1000, 1000) EPSG:26915
hillshade stack (8, 1000, 1000) | local relief range -3.61 to 4.92 m
bare-earth viewshed from the summit within 450 m: 90 per cent of cells seen
Tobler path NW corner to summit: 9.8 min up, 9.0 min back, 102 steps
Copernicus GLO-30 crs EPSG:4326 | max near summit 53.6 m (lidar summit 51.0 m, other vertical datum)
Copernicus relief in a 0.004 degree square 25.0 m | lidar relief in the clip 29.2 m
Sentinel-2 scenes, June to September 2025, cloud under 10 per cent: 3
scene S2A_15SXS_20250918_0_L2A 2025-09-18 | NDVI median 0.82, 5-95% 0.53 to 0.88
3DEP index entries at the summit: 16
    {'Name': 'n33w092', 'ProductName': 'USGS_3DEP', 'DEM_Type': 1, 'VerticalDatum': 'North American Vertical Datum of 1988 (NAVD 88)'}
    {'Name': 'n33w092', 'ProductName': 'USGS_3DEP', 'DEM_Type': 1, 'VerticalDatum': 'North American Vertical Datum of 1988 (NAVD 88)'}
    {'Name': 'ned19_n32x75_w091x50_la_statewide_east_2008', 'ProductName': 'USGS_3DEP', 'DEM_Type': 1, 'VerticalDatum': 'North American Vertical Datum of 1988 (NAVD 88)'}
    {'Name': 'LA_NortheastDOTD_2017_C20', 'ProductName': 'USGS_3DEP', 'DEM_Type': 1, 'VerticalDatum': 'North American Vertical Datum of 1988 (NAVD 88)'}
    {'Name': 'Ov_i02_L01_R00000058_C00000019.tif'}
    {'Name': 'Ov_i02_L02_R0000002C_C0000000C.tif'}
```


## Relief over the same window

2026-12-04 rework. The exact projected bounds of the saved 1 m clip define the common square. Native Copernicus cells are selected by centres inside that square, excluding the enclosing geographic bounding-box corners. No elevations from different vertical datums are subtracted. The 29.222 m LiDAR and 32.740 m Copernicus relief values replace the earlier unlike-window comparison in the pack and page. The original first-light volume, plot and pass outcome are unchanged. Input is the original saved USGS clip at bench-landscape/data/poverty-point/mound_a_1m.tif, reproduced by the original first-light script; the output records its full hash.

Command, from the shared bench root:

```sh
env UV_CACHE_DIR="$PWD/uv-cache" UV_PYTHON_INSTALL_DIR="$PWD/uv-python" MPLCONFIGDIR="$PWD/mpl" XDG_CACHE_HOME="$PWD/cache" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --managed-python --script scripts/relief_same_window.py > logs/rework-relief.log 2> logs/rework-relief-install.log
```

Script:

```python
# /// script
# requires-python = "==3.12.15"
# dependencies = ["numpy==2.5.5", "rasterio==1.5.2", "pyproj==3.8.0"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Compare relief inside exactly the same projected square, without datum subtraction."""
import hashlib
from pathlib import Path
import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.warp import transform_bounds
from rasterio.windows import from_bounds

path = Path("bench-landscape/data/poverty-point/mound_a_1m.tif")
with rasterio.open(path) as src:
    z = src.read(1, masked=True)
    bounds, crs = src.bounds, src.crs
    print("lidar clip sha256", hashlib.sha256(path.read_bytes()).hexdigest())
    print("common square", tuple(bounds), crs, "metres")
    print("lidar native shape", z.shape, "relief %.3f m, NAVD88" % (z.max() - z.min()))
url = ("https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N32_00_W092_00_DEM/"
       "Copernicus_DSM_COG_10_N32_00_W092_00_DEM.tif")
with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR"):
    with rasterio.open("/vsicurl/" + url) as src:
        bbox = transform_bounds(crs, src.crs, *bounds, densify_pts=21)
        win = from_bounds(*bbox, src.transform).round_offsets().round_lengths()
        cop = src.read(1, window=win, masked=True)
        tr = src.window_transform(win)
        rr, cc = np.indices(cop.shape)
        lon = tr.c + (cc + .5) * tr.a
        lat = tr.f + (rr + .5) * tr.e
        x, y = Transformer.from_crs(src.crs, crs, always_xy=True).transform(lon, lat)
        inside = ((x >= bounds.left) & (x < bounds.right) &
                  (y >= bounds.bottom) & (y < bounds.top) & ~np.ma.getmaskarray(cop))
        selected = cop[inside]
        print("Copernicus source", url)
        print("Copernicus native cells with centres inside common square", int(inside.sum()))
        print("Copernicus relief %.3f m, surface model, EGM2008" % (selected.max() - selected.min()))
        print("same window; native resolutions and surfaces differ; no pointwise height subtraction")
```

Standard output:

```text
lidar clip sha256 8fe3117fb978b800e244ab2444b3de4369200710671e1bff6a6ca2e9f0fed890
common square (648533.9999832098, 3611506.000308026, 649533.9999832098, 3612506.000308026) EPSG:26915 metres
lidar native shape (1000, 1000) relief 29.222 m, NAVD88
Copernicus source https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N32_00_W092_00_DEM/Copernicus_DSM_COG_10_N32_00_W092_00_DEM.tif
Copernicus native cells with centres inside common square 1216
Copernicus relief 32.740 m, surface model, EGM2008
same window; native resolutions and surfaces differ; no pointwise height subtraction
```

Installation output:

```text
Installed 8 packages in 123ms
```


## Displayed minutes and rework status

2026-12-04. The page displays 2 whole minutes, rounding up the original recorded 71 seconds from an empty folder through environment build and the successful first-light run. This is not the duration of the later bench probe or the whole investigation, and it excludes earlier failed attempts. No new cold timing was substituted. First-light criteria and the original pass outcome are unchanged. The new Bench probe closes the missing import-and-call evidence for this pack; the old review notes above describe the state before rework. PDF/OCR-dependent asks still require supplied text or spreadsheets.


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



