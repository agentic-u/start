# Receipt: astronomy / radio, first light

M87* on 11 April 2017: ring diameter and orientation from the EHT's released visibilities.

- Run: 2026-12-04, macOS 26.2 arm64, uv 0.13.1, Python 3.12.15 (managed by uv).
- Verdict: **pass** on all three stated criteria.

## Published values

EHT Collaboration 2019, ApJL 875, L4 (https://arxiv.org/abs/1906.11241, https://doi.org/10.3847/2041-8213/ab0e85), Table 7, eht-imaging, 11 April: d = 41.0 ± 1.4 μas, w = 15.5 ± 1.8 μas, η = 168.0 ± 6.9°, A = 0.20 ± 0.02. Measurement definitions: section 9.1.
EHT Collaboration 2019, ApJL 875, L1 (https://arxiv.org/abs/1906.11238, https://doi.org/10.3847/2041-8213/ab0ec7): d = 42 ± 3 μas.

## Pass criterion, stated before measuring

d within 41.0 ± 1.4 μas, η within 168.0 ± 6.9°, and d within 42 ± 3 μas. Width and asymmetry are reported, not tested.

## Run it

Before any install or Python command, work from the bench root and create the directories below. These are review-added containment instructions, checked against Astropy 8.0.3's path resolver (https://raw.githubusercontent.com/astropy/astropy/v8.0.3/astropy/config/paths.py); they were not rerun in this review. Existing absolute cache/config directories are required. Keep all later tool-specific caches inside the bench too.

```sh
export BENCH_ROOT="$PWD"
mkdir -p env work/first-light cache/uv cache/uv-python cache/astropy config/astropy config/xdg cache/xdg cache/matplotlib cache/tmp
export UV_CACHE_DIR="$BENCH_ROOT/cache/uv"
export UV_PYTHON_INSTALL_DIR="$BENCH_ROOT/cache/uv-python"
export ASTROPY_CACHE_DIR="$BENCH_ROOT/cache/astropy"
export ASTROPY_CONFIG_DIR="$BENCH_ROOT/config/astropy"
export XDG_CACHE_HOME="$BENCH_ROOT/cache/xdg"
export XDG_CONFIG_HOME="$BENCH_ROOT/config/xdg"
export MPLCONFIGDIR="$BENCH_ROOT/cache/matplotlib"
export TMPDIR="$BENCH_ROOT/cache/tmp"
```

Save the named first-light scripts below into `work/first-light/`, then `cd work/first-light` before the recorded `uv run` commands. Their inline dependency headers build the first-light environment; the larger menu bench uses the pack's `uv venv` and `uv pip install` commands from the bench root. The receipt records versions and timings but not the original shell wrapper or an environment lockfile.

Put the two scripts below in `work/first-light/` and run `uv run reconstruct.py`. The header declares the dependencies. `reconstruct.py` fetches the data and the pipeline at fixed commits, checks both by SHA-256, changes one line, reconstructs, then calls `measure_ring.py`.

Resolved environment:

```text
astropy==8.0.3 astropy-iers-data==0.2026.11.30.0.36.9 certifi==2026.11.20 charset-normalizer==3.5.3
contourpy==1.4.0 cycler==0.12.1 ehtim==1.3.2 fonttools==4.69.1 future==1.0.0 h5py==3.16.0
hdrhistogram==0.10.8 idna==3.20 jplephem==2.24 kiwisolver==1.5.1 matplotlib==3.11.2 networkx==3.7
numpy==2.5.5 packaging==26.4 pandas==3.1.2 pandas-appender==0.9.9 paramsurvey==0.4.21 pbr==7.1.3
pillow==13.0.0 psutil==7.2.2 pyerfa==2.0.1.5 pyparsing==3.3.3 python-dateutil==4.0.0 pyyaml==6.0.4
requests==2.34.2 scipy==1.18.1 setuptools==84.2.1 sgp4==2.27 skyfield==1.55 tzdata==2026.6
urllib3==2.8.0
```

## reconstruct.py

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1", "matplotlib==3.11.2", "astropy==8.0.3",
#                 "ehtim==1.3.2", "certifi==2026.11.20"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Reconstruct M87* for 11 April 2017 with the EHT's released eht-imaging pipeline,
then measure the ring (measure_ring.py, in the same folder). Run: uv run reconstruct.py

Data:     github.com/eventhorizontelescope/2019-D01-01 (also DOI 10.25739/g85n-f134)
Pipeline: github.com/eventhorizontelescope/2019-D01-02 (GPL-3.0)
Both are fetched at a fixed commit and checked by SHA-256. One line of the pipeline is
changed: ttype = 'nfft' becomes ttype = 'direct', because the NFFT binding that ehtim
looks for is not installed (the unchanged script stops with NameError: NFFT).
"""
import hashlib
import os
import subprocess
import sys
import tarfile
import urllib.request
from pathlib import Path

import certifi

os.environ.setdefault("SSL_CERT_FILE", certifi.where())

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
UPSTREAM = HERE / "upstream"
DATA.mkdir(exist_ok=True)
UPSTREAM.mkdir(exist_ok=True)

UVFITS = ("https://github.com/eventhorizontelescope/2019-D01-01/raw/"
          "27ae76aacb9067a83388395c3826012b97aac371/EHTC_FirstM87Results_Apr2019_uvfits.tgz")
UVFITS_SHA = "f36f77fe4c0cf772625dcf424ed34ba3d1b5766475c64ed90319b0000f1ed463"
PIPE = ("https://raw.githubusercontent.com/eventhorizontelescope/2019-D01-02/"
        "80d230e76c08edd31548e7cfe61dc7cf94300780/eht-imaging/eht-imaging_pipeline.py")
PIPE_SHA = "5b5ec6a3e33f786c9b032c617e524481028f90af330fc53f10cec514d491571f"


def fetch(url, path, sha):
    if not path.exists():
        part = path.with_name(path.name + ".part")
        urllib.request.urlretrieve(url, part)
        part.rename(path)
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if got != sha:
        sys.exit(f"{path.name}: SHA-256 {got} does not match {sha}")
    print(f"{path.name}: {path.stat().st_size} bytes, SHA-256 ok")


tgz = DATA / "EHTC_FirstM87Results_Apr2019_uvfits.tgz"
fetch(UVFITS, tgz, UVFITS_SHA)
fetch(PIPE, UPSTREAM / "eht-imaging_pipeline.py", PIPE_SHA)
with tarfile.open(tgz) as tf:
    tf.extractall(DATA, filter="data")
uv = DATA / "EHTC_FirstM87Results_Apr2019" / "uvfits"

src = (UPSTREAM / "eht-imaging_pipeline.py").read_text()
old = "ttype     = 'nfft'  "
assert src.count(old) == 1, "the line to change is not where it was"
patched = UPSTREAM / "eht-imaging_pipeline_direct.py"
patched.write_text(src.replace(old, "ttype     = 'direct'"))

cmd = [sys.executable, "-I", str(patched),
       "-i", str(uv / "SR1_M87_2017_101_lo_hops_netcal_StokesI.uvfits"),
       "-i2", str(uv / "SR1_M87_2017_101_hi_hops_netcal_StokesI.uvfits"),
       "-o", str(HERE / "SR1_M87_2017_101.fits")]
with open(HERE / "pipeline.log", "w") as log:
    subprocess.run(cmd, cwd=DATA, stdout=log, stderr=subprocess.STDOUT, check=True)
tail = [l for l in (HERE / "pipeline.log").read_text().splitlines() if "chi2" in l.lower()]
print("\n".join(tail[-3:]))
print("image written: SR1_M87_2017_101.fits", flush=True)
subprocess.run([sys.executable, str(HERE / "measure_ring.py")], check=True)
```

## measure_ring.py

```python
"""Measure the ring in an M87* image the way EHT Paper IV section 9.1 defines it.

Reads the FITS image written by the EHT's released eht-imaging pipeline and compares
with Paper IV Table 7 (eht-imaging, April 11): d = 41.0 +/- 1.4 uas, w = 15.5 +/- 1.8 uas,
eta = 168.0 +/- 6.9 deg, A = 0.20 +/- 0.02.

Pass criterion, fixed before measuring:
  d within 41.0 +/- 1.4 uas, eta within 168.0 +/- 6.9 deg, and Paper I's 42 +/- 3 uas.
Width and asymmetry are reported, not tested.
"""
import sys
from pathlib import Path

import numpy as np
from astropy.io import fits
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.optimize import minimize

HERE = Path(__file__).resolve().parent
path = sys.argv[1] if len(sys.argv) > 1 else str(HERE / "SR1_M87_2017_101.fits")
with fits.open(path) as f:
    img = np.squeeze(f[0].data).astype(float)       # Jy/pixel, row 0 is south in FITS order
    hdr = f[0].header
psize = abs(hdr["CDELT2"]) * 3600e6                  # uas per pixel
ny, nx = img.shape
total = img.sum()
print(f"image {nx}x{ny}, pixel {psize:.3f} uas, total flux {total:.3f} Jy")

# pixel coordinates in uas: x increases to the west (FITS CDELT1 < 0), y to the north
x_of = lambda j: (j - (nx - 1) / 2) * psize
j_of = lambda x: x / psize + (nx - 1) / 2
i_of = lambda y: y / psize + (ny - 1) / 2

theta = np.deg2rad(np.arange(0, 360, 1.0))           # position angle, east of north
radius = np.arange(0.0, 50.01, 0.5)


def unwrap(image, x0, y0):
    R, T = np.meshgrid(radius, theta)
    west = x0 - R * np.sin(T)                        # east of north: east is -x here
    north = y0 + R * np.cos(T)
    return map_coordinates(image, [i_of(north), j_of(west)], order=1, mode="constant")


# search image: 2 uas FWHM blur, thresholded at 5 per cent of the peak
search = gaussian_filter(img, 2.0 / 2.3548 / psize)
search[search < 0.05 * search.max()] = 0.0


def dispersion(c):
    I = unwrap(search, *c)
    rpk = radius[I.argmax(axis=1)]
    d = 2 * rpk.mean()
    if not 10 <= d <= 100:
        return 1e3
    return rpk.std() / rpk.mean()


grid = [(x, y) for x in np.arange(-15, 15.1, 1.0) for y in np.arange(-15, 15.1, 1.0)]
start = min(grid, key=dispersion)
best = minimize(dispersion, start, method="Nelder-Mead", options={"xatol": 0.05, "fatol": 1e-6}).x
I = unwrap(img, *best)                               # unblurred, unthresholded image
rpk = radius[I.argmax(axis=1)]
d, sd = 2 * rpk.mean(), 2 * rpk.std()

floor = I[:, -1].mean()
widths = []
for prof, r0 in zip(I - floor, rpk):
    k = int(round(r0 / 0.5))
    half = prof[k] / 2
    lo = k
    while lo > 0 and prof[lo] > half:
        lo -= 1
    hi = k
    while hi < len(radius) - 1 and prof[hi] > half:
        hi += 1
    widths.append(radius[hi] - radius[lo])
w, sw = np.mean(widths), np.std(widths)

rin, rout = (d - w) / 2, (d + w) / 2
band = (radius >= rin) & (radius <= rout)
first = (I[:, band] * np.exp(1j * theta)[:, None]).sum(0) / I[:, band].sum(0)
eta = np.rad2deg(np.angle(first.mean())) % 360
seta = np.rad2deg(np.std(np.angle(first * np.exp(-1j * np.angle(first.mean())))))
A, sA = np.abs(first).mean(), np.abs(first).std()

print(f"ring centre offset x={best[0]:+.2f} y={best[1]:+.2f} uas")
print(f"d   = {d:5.1f} +/- {sd:.1f} uas     published (Paper IV T7) 41.0 +/- 1.4")
print(f"w   = {w:5.1f} +/- {sw:.1f} uas     published 15.5 +/- 1.8")
print(f"eta = {eta:5.1f} +/- {seta:.1f} deg     published 168.0 +/- 6.9")
print(f"A   = {A:5.2f} +/- {sA:.2f}         published 0.20 +/- 0.02")
c1 = abs(d - 41.0) <= 1.4
c2 = abs(eta - 168.0) <= 6.9
c3 = abs(d - 42.0) <= 3.0
print(f"criterion d (Table 7)  : {'pass' if c1 else 'FAIL'}")
print(f"criterion eta          : {'pass' if c2 else 'FAIL'}")
print(f"criterion d (Paper I)  : {'pass' if c3 else 'FAIL'}")
print("VERDICT:", "pass" if (c1 and c2 and c3) else "FAIL")

# ---- figure ----
import matplotlib
matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
mpl.rcParams.update({
    "figure.figsize": (10, 5.6), "figure.dpi": 120, "savefig.dpi": 120,
    "figure.facecolor": "#fbf9f4", "axes.facecolor": "#fbf9f4", "savefig.facecolor": "#fbf9f4",
    "font.size": 13, "axes.titlesize": 15, "axes.labelsize": 13,
    "axes.edgecolor": "#1c2545", "axes.labelcolor": "#1c2545", "text.color": "#1c2545",
    "xtick.color": "#1c2545", "ytick.color": "#1c2545",
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "lines.linewidth": 1.6,
})
NAVY, GOLD, GREY = "#1c2545", "#d49a00", "#8a8f9c"
fig, (ax, bx) = plt.subplots(1, 2, gridspec_kw={"width_ratios": [1, 1.15]})
ext = [x_of(-0.5), x_of(nx - 0.5), x_of(-0.5), x_of(ny - 0.5)]
cmap = mpl.colors.LinearSegmentedColormap.from_list("n", ["#fbf9f4", "#9aa0b8", NAVY, "#05070f"])
tb = img / img.max()
ax.imshow(tb, origin="lower", extent=ext, cmap=cmap, interpolation="bicubic")
t = np.linspace(0, 2 * np.pi, 400)
ax.plot(best[0] + 20.5 * np.sin(t), best[1] + 20.5 * np.cos(t), color=GOLD, lw=2, ls="--",
        label="published d = 41.0 μas")
ax.set_xlim(-45, 45)
ax.set_ylim(-45, 45)
# x increases to the west, so east is on the left
ax.set_xlabel("relative position (μas), east left")
ax.set_ylabel("relative position (μas), north up")
ax.legend(frameon=False, fontsize=11, loc="upper center", bbox_to_anchor=(0.5, 1.12))
ax.text(-43, -42, "darker is brighter", fontsize=10, color=NAVY)
mean_prof = I.mean(0) / I.mean(0).max()
for prof in I[::12]:
    bx.plot(radius, prof / I.mean(0).max(), color=GREY, lw=0.6, alpha=0.6)
bx.plot(radius, mean_prof, color=NAVY, lw=2.4, label="azimuthal mean (this run)")
bx.axvspan((41.0 - 1.4) / 2, (41.0 + 1.4) / 2, color=GOLD, alpha=0.3, lw=0)
bx.axvline(20.5, color=GOLD, lw=2, label="published radius 20.5 ± 0.7 μas")
bx.axvline(d / 2, color=NAVY, lw=1.4, ls=":", label=f"this run d = {d:.1f} ± {sd:.1f} μas")
bx.set_xlim(0, 45)
bx.set_xlabel("radius from ring centre (μas)")
bx.set_ylabel("brightness (relative)")
bx.set_ylim(0, bx.get_ylim()[1] * 1.3)
bx.legend(frameon=False, fontsize=11, loc="upper right")
fig.suptitle("M87*, 11 April 2017, from the released EHT visibilities", fontsize=15)
fig.tight_layout()
fig.savefig(HERE / "radio.png")
from PIL import Image                                # 128-colour palette keeps the PNG small
Image.open(HERE / "radio.png").convert("RGB").quantize(colors=128, dither=Image.Dither.NONE).save(
    HERE / "radio.png", optimize=True)
```

## Output

```text
start 2026-12-04T09:18:47Z
load at start: 49.87 46.97 36.86
uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
macOS 26.2 arm64
== environment built in 10 s
Python 3.12.15
EHTC_FirstM87Results_Apr2019_uvfits.tgz: 1606171 bytes, SHA-256 ok
eht-imaging_pipeline.py: 17133 bytes, SHA-256 ok
chi2_cphase : 0.72 chi2_logcamp : 0.82 chi2_vis : 0.96
chi2_cphase : 0.72 chi2_logcamp : 0.82 chi2_vis : 0.95
chi2_cphase : 0.72 chi2_logcamp : 0.81 chi2_vis : 0.95
image written: SR1_M87_2017_101.fits
image 64x64, pixel 2.000 uas, total flux 0.596 Jy
ring centre offset x=+0.99 y=+5.12 uas
d   =  40.7 +/- 1.3 uas     published (Paper IV T7) 41.0 +/- 1.4
w   =  15.4 +/- 0.8 uas     published 15.5 +/- 1.8
eta = 167.7 +/- 2.6 deg     published 168.0 +/- 6.9
A   =  0.20 +/- 0.01         published 0.20 +/- 0.02
criterion d (Table 7)  : pass
criterion eta          : pass
criterion d (Paper I)  : pass
VERDICT: pass
== script finished in 235 s, exit status 0
== empty folder to result: 245 s
load at end: 45.03 51.86 41.91
end 2026-12-04T09:22:52Z
```

## Time and size

From an empty folder with an empty uv cache: environment 10 s, reconstruction and measurement 235 s, total 245 s. The machine was heavily loaded by other work (load average 45 to 52). Data downloaded: 1.6 MB of visibilities and a 17 kB script, plus the Python packages.

An earlier run of the same reconstruction from a slower external drive took 11 min 6 s. The cold run's FITS image is byte-identical to the one kept from the earlier work (SHA-256 `235f7a344569f31c3026ba09eed51e9d9ea9522f85bdf5d306e67d1c7370e8e7`).

## What this does and does not show

It is the collaboration's own imaging pipeline re-run, with a ring measurement written here from the paper's definitions. It reproduces Table 7 for one day and one pipeline. It is not an independent imaging method and does not test the other days.

## Kept failures

- The unchanged pipeline stops with `NameError: name 'NFFT' is not defined` when no NFFT binding is present. The only change made is `ttype = 'direct'`.
- An earlier version of the measurement also computed the central flux fraction without area weighting. That was wrong as a definition, so it was removed and no value is reported.

## Bench checks behind the pack's menu

Historical writer environment commands and smoke script are retained below. The current cache-contained entry is the later Bench probe: it assigns both psrqpy cache constants before querying. This older smoke script does not make those assignments and should not be used as a fresh bench entry without them. Its output remains evidence of the original run.

```sh
uv venv env/py --python 3.12
uv pip install --python env/py/bin/python numpy==2.5.5 scipy==1.18.1 matplotlib==3.11.2 astropy==8.0.3 ehtim==1.3.2 pint-pulsar==1.1.8 psrqpy==1.3.3 astroquery==0.4.12 radio-beam==0.3.10 spectral-cube==0.7.0 certifi==2026.11.20
env/py/bin/python work/first-light/bench_smoke.py
```

Pinned bench from the pack (`env/py`), run from a separate folder holding a copy of the first light's `data/`.

```text
ads==0.13.0 appdirs==1.4.4 astropy==8.0.3 astropy-iers-data==0.2026.11.30.0.36.9 astroquery==0.4.12
beautifulsoup4==4.15.0 casa-formats-io==0.3.1 certifi==2026.11.20 charset-normalizer==3.5.3
click==8.5.1 cloudpickle==3.1.3 contourpy==1.4.0 corner==2.3.0 cycler==0.12.1 dask==2026.11.0
ehtim==1.3.2 emcee==3.1.6 fonttools==4.69.1 fsspec==2026.9.0 future==1.0.0 h5py==3.16.0
hdrhistogram==0.10.8 html5lib==1.1 idna==3.20 jaraco-classes==3.4.0 jaraco-context==6.1.2
jaraco-functools==4.6.0 joblib==1.6.0 jplephem==2.24 keyring==25.7.0 kiwisolver==1.5.1 locket==1.0.0
loguru==0.8.0 markupsafe==3.0.4 matplotlib==3.11.2 mock==5.2.0 more-itertools==11.2.1 nestle==0.2.1
networkx==3.7 numdifftools==0.11.2 numpy==2.5.5 packaging==26.4 pandas==3.1.2 pandas-appender==0.9.9
paramsurvey==0.4.21 partd==1.4.2 pbr==7.1.3 pillow==13.0.0 pint-pulsar==1.1.8 psrqpy==1.3.3
psutil==7.2.2 pyerfa==2.0.1.5 pyparsing==3.3.3 python-dateutil==4.0.0 pyvo==1.10.0 pyyaml==6.0.4
radio-beam==0.3.10 requests==2.34.2 scipy==1.18.1 setuptools==84.2.1 sgp4==2.27 six==1.17.0
skyfield==1.55 soupsieve==4.1.4 spectral-cube==0.7.0 toolz==1.2.0 tqdm==4.70.1
typing-extensions==4.16.0 tzdata==2026.6 uncertainties==3.2.3 urllib3==2.8.0 webencodings==0.6.1
werkzeug==3.1.9
```

```python
"""One real call per radio bench tool and archive. Each block reports or fails on its own."""
import os
import tarfile
import traceback
import urllib.request
from pathlib import Path

import certifi

os.environ.setdefault("SSL_CERT_FILE", certifi.where())

import numpy as np

HERE = Path(__file__).resolve().parent
SMOKE = HERE / "smoke"
SMOKE.mkdir(exist_ok=True)
UVDIR = HERE / "data" / "EHTC_FirstM87Results_Apr2019" / "uvfits"   # copied from the first light


def fetch(url, path):
    if not path.exists():
        urllib.request.urlretrieve(url, str(path) + ".part")
        os.replace(str(path) + ".part", path)
    return path


def block(name):
    def run(f):
        print(f"== {name}", flush=True)
        try:
            f()
        except Exception:
            print("FAILED:", traceback.format_exc().strip().splitlines()[-1])
    return run


@block("eht-imaging: closure phases on ALMA triangles, 11 April, low and high band")
def closures():
    import ehtim as eh
    for band in ("lo", "hi"):
        obs = eh.obsdata.load_uvfits(str(UVDIR / f"SR1_M87_2017_101_{band}_hops_netcal_StokesI.uvfits"))
        obs.add_scans()
        obs = obs.avg_coherent(0.0, scan_avg=True)
        obs.add_cphase(count="max")
        c = obs.cphase
        alma = [r for r in c if "AA" in (r["t1"], r["t2"], r["t3"])]
        tri = sorted({"-".join((r["t1"], r["t2"], r["t3"])) for r in alma})
        print(f"{band}: {len(obs.data)} scan-averaged visibilities, stations {sorted(obs.tarr['site'])}, "
              f"{len(alma)} ALMA closure phases on {len(tri)} triangles")
        triv = np.array([{r["t1"], r["t2"], r["t3"]} == {"AA", "AP", "AZ"} for r in c])
        phi, sig = np.asarray(c["cphase"][triv], float), np.asarray(c["sigmacp"][triv], float)
        w = sig ** -2
        print(f"   trivial ALMA-APEX-SMT triangle: {triv.sum()} scans, weighted mean "
              f"{np.sum(w * phi) / w.sum():+.2f} +/- {w.sum() ** -0.5:.2f} deg, "
              f"reduced chi^2 about zero {np.mean((phi / sig) ** 2):.2f}")


@block("psrqpy: ATNF pulsar catalogue")
def atnf():
    from psrqpy import QueryATNF
    q = QueryATNF(params=["JNAME", "P0", "DM", "PB", "ASSOC"], psrs=["J1614-2230", "J0740+6620"])
    print("catalogue version", q.get_version)
    t = q.table
    for row in t:
        print(" ", row["JNAME"], f"P0 {row['P0']:.10f} s  DM {row['DM']:.4f}  PB {row['PB']:.6f} d")
    allq = QueryATNF(params=["JNAME", "P0"])
    print("pulsars in catalogue:", len(allq.table))


@block("PINT: PSR J1614-2230, NANOGrav 12.5-year wideband release")
def j1614():
    tar = fetch("https://zenodo.org/api/records/4312887/files/NANOGrav_12yv4_wideband.tar.gz/content",
                SMOKE / "NANOGrav_12yv4_wideband.tar.gz")
    base = "NANOGrav_12yv4_wideband/wideband"
    names = [f"{base}/par/J1614-2230_NANOGrav_12yv4.wb.gls.par", f"{base}/tim/J1614-2230_NANOGrav_12yv4.wb.tim"]
    with tarfile.open(tar) as tf:
        for n in names:
            (SMOKE / Path(n).name).write_bytes(tf.extractfile(n).read())
    from pint.fitter import Fitter
    from pint.models import get_model_and_toas
    from pint.residuals import WidebandTOAResiduals
    from pint.solar_system_ephemerides import load_kernel
    # PINT's own mirrors failed for DE436 on 2026-12-04, so fetch it from JPL over HTTPS (120 MB)
    load_kernel("de436", path=str(fetch("https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de436.bsp",
                                        SMOKE / "de436.bsp")))
    m, t =get_model_and_toas(str(SMOKE / Path(names[0]).name), str(SMOKE / Path(names[1]).name))
    print("TOAs:", t.ntoas, " model components include:", [c for c in m.components if "Binary" in c])
    r = WidebandTOAResiduals(t, m)
    print(f"pre-fit TOA residual rms {r.toa.rms_weighted().to_value('us'):.3f} us")
    f = Fitter.auto(t, m)
    f.fit_toas(maxiter=3)
    print(f"post-fit TOA residual rms {f.resids.toa.rms_weighted().to_value('us'):.3f} us")
    for p in ("M2", "SINI", "PB", "A1"):
        q = getattr(f.model, p)
        print(f"  {p} = {q.value:.6f} +/- {q.uncertainty_value:.6f} {q.units}")


@block("CHIME/FRB Catalog 1 through VizieR")
def chime():
    from astroquery.vizier import Vizier
    v = Vizier(columns=["**"], row_limit=-1, vizier_server="vizier.cfa.harvard.edu")
    tables = v.get_catalogs("J/ApJS/257/59")
    for t in tables:
        print(" ", t.meta.get("name"), len(t), "rows")
    t = tables[0]
    print("columns:", t.colnames[:14])
    key = [c for c in t.colnames if c.lower() in ("name", "frb", "tnsname")]
    if key:
        print("unique burst names:", len(set(t[key[0]])))


@block("ALMA Science Archive query through astroquery")
def alma():
    from astroquery.alma import Alma
    r = Alma.query_object("M87", public=True, maxrec=50)
    print(len(r), "records (capped at 50); columns include", [c for c in ("obs_id", "target_name", "frequency") if c in r.colnames])


@block("CADC: VLASS quick-look images covering M87")
def vlass():
    from astroquery.cadc import Cadc
    from astropy.coordinates import SkyCoord
    import astropy.units as u
    c = SkyCoord(187.7059, 12.3911, unit="deg")
    r = Cadc.query_region(c, radius=0.01 * u.deg, collection="VLASS")
    print(len(r), "VLASS records")


@block("radio-beam: HI flux of DDO 154 from the THINGS natural-weighted moment 0 map")
def things():
    from astropy.io import fits
    import astropy.units as u
    import radio_beam
    path = SMOKE / "DDO154_NA_MOM0_THINGS.FITS"
    if not path.exists():
        urllib.request.urlretrieve("https://www2.mpia-hd.mpg.de/THINGS/Data_files/DDO154_NA_MOM0_THINGS.FITS", path)
    with fits.open(path) as f:
        h, d = f[0].header, np.squeeze(f[0].data).astype(float)
    beam = radio_beam.Beam.from_fits_header(h)
    pix = abs(h["CDELT1"]) * u.deg
    per_beam = (beam.sr / (pix.to(u.rad) ** 2).to(u.sr, u.dimensionless_angles())).decompose().value
    unit = h.get("BUNIT", "")
    flux = np.nansum(d) / per_beam
    if unit.upper().replace(" ", "") in ("JY/B*M/S", "JY/BEAM*M/S", "JY/BM/S"):
        flux /= 1000.0
    mass = 2.356e5 * 4.3 ** 2 * flux
    print(f"BUNIT {unit!r}; beam {beam}; pixels per beam {per_beam:.2f}")
    print(f"S_HI {flux:.1f} Jy km/s (published 82.1); M_HI at 4.3 Mpc {mass:.3e} Msun (published 3.58e8)")


@block("spectral-cube: moments of a public 13CO cube")
def cube():
    from spectral_cube import SpectralCube
    from astropy.utils.data import download_file
    path = download_file("http://www.astropy.org/astropy-data/l1448/l1448_13co.fits", cache=True)
    s = SpectralCube.read(path)
    import astropy.units as u
    import radio_beam
    print("shape", s.shape, "spectral unit", s.spectral_axis.unit, "radio-beam", radio_beam.__version__,
          "header beam:", "BMAJ" in s.header)
    sv = s.with_spectral_unit(u.km / u.s, velocity_convention="radio")
    m0 = sv.moment(order=0)
    print(f"moment 0 peak {np.nanmax(m0.value):.2f} {m0.unit}; rest frequency {s.wcs.wcs.restfrq/1e9:.6f} GHz")
```

```text
== eht-imaging: closure phases on ALMA triangles, 11 April, low and high band
lo: 216 scan-averaged visibilities, stations [np.str_('AA'), np.str_('AP'), np.str_('AZ'), np.str_('JC'), np.str_('LM'), np.str_('PV'), np.str_('SM'), np.str_('SR')], 134 ALMA closure phases on 15 triangles
   trivial ALMA-APEX-SMT triangle: 15 scans, weighted mean -1.46 +/- 0.89 deg, reduced chi^2 about zero 0.94
hi: 223 scan-averaged visibilities, stations [np.str_('AA'), np.str_('AP'), np.str_('AZ'), np.str_('JC'), np.str_('LM'), np.str_('PV'), np.str_('SM'), np.str_('SR')], 139 ALMA closure phases on 15 triangles
   trivial ALMA-APEX-SMT triangle: 16 scans, weighted mean -1.65 +/- 0.89 deg, reduced chi^2 about zero 0.70
== psrqpy: ATNF pulsar catalogue
catalogue version 2.9.0
  J0740+6620 P0 0.0028857364 s  DM 14.9618  PB 4.766945 d
  J1614-2230 P0 0.0031508077 s  DM 34.4850  PB 8.686619 d
pulsars in catalogue: 4503
== PINT: PSR J1614-2230, NANOGrav 12.5-year wideband release
MaxiterReached: Convergence not detected after 3 steps.
TOAs: 275  model components include: ['BinaryELL1']
pre-fit TOA residual rms 0.251 us
post-fit TOA residual rms 0.222 us
  M2 = 0.490979 +/- 0.002216 solMass
  SINI = 0.999907 +/- 0.000003
  PB = 8.686619 +/- 0.000000 d
  A1 = 11.291198 +/- 0.000000 lsec
== CHIME/FRB Catalog 1 through VizieR
  J/ApJS/257/59/table2 600 rows
columns: ['recno', 'Name', 'OName', 'RpName', 'RAJ2000', 'e_RAJ2000', 'n_RAJ2000', 'DEJ2000', 'e_DEJ2000', 'n_DEJ2000', 'GLON', 'GLAT', 'ExpUp', 'e_ExpUp']
unique burst names: 536
== ALMA Science Archive query through astroquery
50 records (capped at 50); columns include ['obs_id', 'target_name', 'frequency']
== CADC: VLASS quick-look images covering M87
6 VLASS records
== radio-beam: HI flux of DDO 154 from the THINGS natural-weighted moment 0 map
BUNIT 'JY/B*M/S'; beam 4.737626087357947e-09 sr; pixels per beam 89.58
S_HI 82.2 Jy km/s (published 82.1); M_HI at 4.3 Mpc 3.579e+08 Msun (published 3.58e8)
== spectral-cube: moments of a public 13CO cube
shape (53, 105, 105) spectral unit m / s radio-beam 0.3.10 header beam: False
moment 0 peak 7.39 km / s; rest frequency 0.000000 GHz
```

## Second-agent review, 2026-12-04

Published values independently opened on 2026-12-04: https://arxiv.org/pdf/1906.11241, printed page 29, Table 7, eht-imaging April 11 row: d = 41.0 ± 1.4, w = 15.5 ± 1.8, η = 168.0 ± 6.9, A = 0.20 ± 0.02. Paper I's abstract at https://arxiv.org/pdf/1906.11238 gives 42 ± 3 μas. All three recorded numerical criteria pass.

The reported d, w, η, A and their scatter, image size, downloaded archive size and 245 s total trace to the output above. Page minutes = ceil(245 / 60) = 5; this is a whole-minute display of the measured first-light time, not a measurement of the larger menu bench setup.

Estimator limitation: the script takes the argument of the mean normalized complex first modes, weighting their angles by mode amplitude. Section 9.1 instead specifies a circular mean of their arguments. Its orientation scatter is also calculated with an ordinary standard deviation after phase centering. The quoted uncertainties cover variation within one image; Table 7 includes imaging-setting variation too. No script or computed number was changed. A writer rerun is needed to claim an exact reproduction of the published orientation estimator.

The NFFT binding failure predates the recorded direct-transform measurement. No evidence here establishes that the three acceptance thresholds were changed. The removed central-flux statistic is not one of those three criteria.

All listed package pins occur in the recorded environments. The original PINT example did not converge; the longer rework attempt below also failed, so the current menu promises released-model residuals instead of refits. The old spectral-cube smoke result has no brightness unit and a zero rest frequency. The rework below qualifies a separate synthetic FITS cube with explicit brightness and rest frequency, without repairing or reinterpreting the old cube. Full refitting is not qualified. All source, bench and data links were opened; Zenodo returned 403 to one fetch route but its public record opened through the web tool. The plot was inspected: 1200 × 672 pixels, 79,195 bytes.


## Bench probe

Date: 2026-12-04. This is a new bench qualification run, not a replacement for the original first-light record. The inline header pins every package called below. Existing public-data fixtures are retained under `cold/<slug>/work/first-light/`; radio also uses the public NANOGrav and DE436 files from the earlier bench checks under `bench/radio/work/smoke/`. They are inputs produced by the scripts already recorded above, not private data. Save the probe under `rework/radio/bench_probe.py` and the driver under `rework/run_job.py`, relative to the bench root. The driver creates the listed cache/config folders before importing any scientific package.

Command, from the bench root:

```sh
/usr/bin/python3 rework/run_job.py probe radio
```

The driver calls `uv run --managed-python --script bench_probe.py` in the probe folder. It prints relative paths; machine-specific path replacement is part of the driver. The home-directory inventories compare mtimes, sizes and directory membership, not merely whether the top-level folder exists. Full inventories are retained as `rework/radio/probe-home-before.json` and `probe-home-after.json`. The observation is limited to the four named home trees, not every path in the home directory.

### bench_probe.py

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1", "matplotlib==3.11.2", "astropy==8.0.3", "ehtim==1.3.2", "pint-pulsar==1.1.8", "psrqpy==1.3.3", "astroquery==0.4.12", "radio-beam==0.3.10", "spectral-cube==0.7.0", "certifi==2026.11.20"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
import io
from importlib.metadata import version
import os
from pathlib import Path
import ssl

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
import certifi
os.environ["SSL_CERT_FILE"] = certifi.where()
ssl.create_default_context(cafile=certifi.where())
print("certifi", version("certifi"), "CA bundle loaded")
import numpy as np
print("numpy", np.__version__, "mean", np.mean([1.0, 2.0, 3.0]))
import scipy
from scipy.optimize import minimize_scalar
print("scipy", scipy.__version__, "quadratic minimum", minimize_scalar(lambda x: (x - 2)**2).x)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, ax = plt.subplots()
ax.plot([0, 1], [0, 1])
buf = io.BytesIO()
fig.savefig(buf, format="png")
plt.close(fig)
print("matplotlib", matplotlib.__version__, "rendered PNG bytes", len(buf.getvalue()))
import astropy
import astropy.units as u
from astropy.io import fits
from astropy.wcs import WCS
image = ROOT / "cold/radio/work/first-light/SR1_M87_2017_101.fits"
with fits.open(image) as hdul:
    print("astropy", astropy.__version__, "M87 image", hdul[0].data.shape)
import ehtim as eh
uvdir = ROOT / "cold/radio/work/first-light/data/EHTC_FirstM87Results_Apr2019/uvfits"
obs = eh.obsdata.load_uvfits(str(uvdir / "SR1_M87_2017_101_lo_hops_netcal_StokesI.uvfits"))
obs.add_scans()
averaged = obs.avg_coherent(0, scan_avg=True)
averaged.add_cphase(count="max")
print("ehtim", version("ehtim"), "scan-averaged visibilities", len(averaged.data), "closure phases", len(averaged.cphase))
import pint
import pint.logging
pint.logging.setup(level="WARNING")
from pint.models import get_model_and_toas
from pint.residuals import WidebandTOAResiduals
from pint.solar_system_ephemerides import load_kernel
smoke = ROOT / "bench/radio/work/smoke"
load_kernel("de436", path=str(smoke / "de436.bsp"))
model, toas = get_model_and_toas(str(smoke / "J1614-2230_NANOGrav_12yv4.wb.gls.par"), str(smoke / "J1614-2230_NANOGrav_12yv4.wb.tim"))
residuals = WidebandTOAResiduals(toas, model)
print("pint-pulsar", version("pint-pulsar"), "released-model TOAs", toas.ntoas)
print(f"J1614 released-model M2={model.M2.value:.6f} +/- {model.M2.uncertainty_value:.6f} solMass SINI={model.SINI.value:.9f} rms={residuals.toa.rms_weighted().to_value('us'):.6f} us (not a refit)")
import psrqpy
import psrqpy.search
import psrqpy.utils
# These module constants, not PSRQPY_CACHE_DIR, own the macOS cache paths.
psrqpy.search.CACHEDIR = psrqpy.utils.CACHEDIR = str(HERE / "env/cache/psrqpy")
query = psrqpy.QueryATNF(params=["JNAME", "P0"], psrs=["J1614-2230"], checkupdate=False)
print("psrqpy", version("psrqpy"), "ATNF", query.get_version, "rows", len(query.table), "period", float(query.table["P0"][0]))
import astroquery
from astroquery.vizier import Vizier
payload = Vizier(columns=["Name"], row_limit=1).query_constraints(catalog="J/ApJS/257/59", get_query_payload=True)
print("astroquery", astroquery.__version__, "VizieR query payload built", bool(payload))
import radio_beam
beam = radio_beam.Beam(major=2 * u.arcsec, minor=1 * u.arcsec, pa=0 * u.deg)
print("radio-beam", version("radio-beam"), "beam solid angle", beam.sr)
import spectral_cube
from spectral_cube import SpectralCube
wcs = WCS(naxis=3)
wcs.wcs.ctype = ["RA---TAN", "DEC--TAN", "FREQ"]
wcs.wcs.cunit = ["deg", "deg", "Hz"]
wcs.wcs.crpix = [2, 2, 1]
wcs.wcs.crval = [0, 0, 115.271e9]
wcs.wcs.cdelt = [-1 / 3600, 1 / 3600, 1e5]
wcs.wcs.restfrq = 115.271e9
cube = SpectralCube(data=np.ones((8, 4, 4)) * u.K, wcs=wcs)
cube.write(HERE / "probe-cube.fits", overwrite=True)
read = SpectralCube.read(HERE / "probe-cube.fits")
velocity = read.with_spectral_unit(u.km / u.s, velocity_convention="radio", rest_value=115.271 * u.GHz)
moment = velocity.moment0()
assert moment.unit.is_equivalent(u.K * u.km / u.s)
print("spectral-cube", version("spectral-cube"), "synthetic cube", read.shape, "brightness", read.unit, "rest frequency", read.wcs.wcs.restfrq, "Hz")
print("synthetic moment0", moment[0, 0])
print("BENCH PROBE PASS")
```

### run_job.py

```python
"""Run one child at a time, with bench-local caches and before/after home inventories."""
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
HOME = Path.home()
WATCH = [HOME / x for x in (".astropy", ".cache/astropy", "sunpy", ".sunpy")]


def inventory():
    result = {}
    for base in WATCH:
        entries = {}
        if base.exists():
            for p in [base, *sorted(base.rglob("*"))]:
                st = p.lstat()
                entries[str(p.relative_to(base))] = [st.st_mtime_ns, st.st_size, p.is_dir()]
        result["~/" + str(base.relative_to(HOME))] = entries
    return result


def summary(state):
    for name, entries in state.items():
        if not entries:
            print(name, "absent", flush=True)
        else:
            stamp = datetime.datetime.fromtimestamp(entries["."][0] / 1e9, datetime.timezone.utc).isoformat()
            digest = hashlib.sha256(json.dumps(entries, sort_keys=True).encode()).hexdigest()
            print(name, f"mtime={stamp} entries={len(entries)} inventory_sha256={digest}", flush=True)


mode, slug = sys.argv[1:3]
job = ROOT / "rework" / slug
job.mkdir(parents=True, exist_ok=True)
env = dict(os.environ)
for key in ("VIRTUAL_ENV", "PYTHONPATH", "SSL_CERT_FILE", "PINT_CLOCK_OVERRIDE", "UV_PYTHON_PREFERENCE"):
    env.pop(key, None)
dirs = {
    "UV_CACHE_DIR": ROOT / "bench/uv-cache",
    "UV_PYTHON_INSTALL_DIR": ROOT / "bench/uv-python",
    "ASTROPY_CACHE_DIR": job / "env/cache/astropy",
    "ASTROPY_CONFIG_DIR": job / "env/config/astropy",
    "XDG_CACHE_HOME": job / "env/cache/xdg",
    "XDG_CONFIG_HOME": job / "env/config/xdg",
    "XDG_DATA_HOME": job / "env/share",
    "MPLCONFIGDIR": job / "env/matplotlib",
    "TMPDIR": job / "env/tmp",
    "SUNPY_CONFIGDIR": job / "env/sunpy",
    "SUNPY_DOWNLOADDIR": job / "work/sunpy/data",
    "NUMBA_CACHE_DIR": job / "env/numba",
}
for key, path in dirs.items():
    path.mkdir(parents=True, exist_ok=True)
    env[key] = str(path)
env.update(MPLBACKEND="Agg", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
sunpy_work = job / "work/sunpy"
for leaf in ("data", "data_manager", "sample"):
    (sunpy_work / leaf).mkdir(parents=True, exist_ok=True)
(dirs["SUNPY_CONFIGDIR"] / "sunpyrc").write_text(
    f"[general]\nworking_dir = {sunpy_work}\n[downloads]\ndownload_dir = data\nremote_data_manager_dir = data_manager\nsample_dir = {sunpy_work / 'sample'}\n"
)
cwd = job if mode == "probe" else ROOT / "cold" / ("high-energy-run2" if slug == "high-energy" else slug) / "work/first-light"
script = "bench_probe.py" if mode == "probe" else ("reconstruct.py" if slug == "radio" else "first_light.py")
cmd = ["uv", "run", "--managed-python", "--script", script]
before = inventory()
(job / f"{mode}-home-before.json").write_text(json.dumps(before, indent=2))
print("date", datetime.datetime.now(datetime.timezone.utc).isoformat(), flush=True)
print("cwd", cwd.relative_to(ROOT), flush=True)
print("command", " ".join(cmd), flush=True)
for key, path in dirs.items():
    print(key, path.relative_to(ROOT), flush=True)
print("HOME BEFORE", flush=True)
summary(before)
start = time.monotonic()
try:
    with (job / f"{mode}-child.log").open("w") as child_log:
        result = subprocess.run(cmd, cwd=cwd, env=env, stdout=child_log, stderr=subprocess.STDOUT, text=True, timeout=600)
    status = result.returncode
    output = (job / f"{mode}-child.log").read_text()
except subprocess.TimeoutExpired as exc:
    status = 124
    output = (job / f"{mode}-child.log").read_text()
    output += "\nSTOPPED: ten-minute run limit\n"
# Print the child's output with machine-specific paths replaced. This transform is
# part of this recorded runner, not an edit to scientific output after the run.
print(output.replace(str(ROOT) + "/", "").replace(str(HOME) + "/", "~/"), flush=True)
print(f"exit={status} elapsed_seconds={time.monotonic() - start:.3f}", flush=True)
after = inventory()
(job / f"{mode}-home-after.json").write_text(json.dumps(after, indent=2))
print("HOME AFTER", flush=True)
summary(after)
changes = []
for name in before:
    for rel in sorted(before[name].keys() | after[name].keys()):
        if before[name].get(rel) != after[name].get(rel):
            changes.append([name, rel, before[name].get(rel), after[name].get(rel)])
print("home_changes", json.dumps(changes), flush=True)
sys.exit(status or (2 if changes else 0))
```

### Probe output

```text
date 2026-12-04T10:33:53.607510+00:00
cwd rework/radio
command uv run --managed-python --script bench_probe.py
UV_CACHE_DIR bench/uv-cache
UV_PYTHON_INSTALL_DIR bench/uv-python
ASTROPY_CACHE_DIR rework/radio/env/cache/astropy
ASTROPY_CONFIG_DIR rework/radio/env/config/astropy
XDG_CACHE_HOME rework/radio/env/cache/xdg
XDG_CONFIG_HOME rework/radio/env/config/xdg
XDG_DATA_HOME rework/radio/env/share
MPLCONFIGDIR rework/radio/env/matplotlib
TMPDIR rework/radio/env/tmp
SUNPY_CONFIGDIR rework/radio/env/sunpy
SUNPY_DOWNLOADDIR rework/radio/work/sunpy/data
NUMBA_CACHE_DIR rework/radio/env/numba
HOME BEFORE
~/.astropy absent
~/.cache/astropy mtime=2026-12-04T09:14:22.213960+00:00 entries=12 inventory_sha256=eb6a330e341e3d35d9c3f6cd2240a17c6db8b3f437caa7d8cf73963ec1e634d4
~/sunpy mtime=2026-12-04T08:39:46.009657+00:00 entries=3 inventory_sha256=9434ea14aa86179cffbdd66710d7b5c64c39995c9b55afef426bba9e32ae11dc
~/.sunpy absent
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/io/load.py:1423: RuntimeWarning: invalid value encountered in multiply
  rl = (np.nansum(np.nansum(rl_2d * rlweight, axis=2), axis=1) /
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/io/load.py:1423: RuntimeWarning: invalid value encountered in divide
  rl = (np.nansum(np.nansum(rl_2d * rlweight, axis=2), axis=1) /
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/io/load.py:1425: RuntimeWarning: invalid value encountered in multiply
  lr = (np.nansum(np.nansum(lr_2d * lrweight, axis=2), axis=1) /
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/io/load.py:1425: RuntimeWarning: invalid value encountered in divide
  lr = (np.nansum(np.nansum(lr_2d * lrweight, axis=2), axis=1) /
RuntimeWarning: This platform does not support extended precision floating-point, and PINT will run at reduced precision.
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/models/timing_model.py:448 UserWarning: PINT only supports 'T2CMETHOD IAU2000B'[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/psrqpy/search.py:2095 RuntimeWarning: divide by zero encountered in divide[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/psrqpy/search.py:2094 RuntimeWarning: invalid value encountered in multiply[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/psrqpy/search.py:2104 RuntimeWarning: divide by zero encountered in divide[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/psrqpy/search.py:2103 RuntimeWarning: invalid value encountered in multiply[0m
certifi 2026.11.20 CA bundle loaded
numpy 2.5.5 mean 2.0
scipy 1.18.1 quadratic minimum 1.9999999999999998
matplotlib 3.11.2 rendered PNG bytes 17771
astropy 8.0.3 M87 image (64, 64)
Warning: No NFFT installed!
Welcome to eht-imaging!

Loading uvfits:  cold/radio/work/first-light/data/EHTC_FirstM87Results_Apr2019/uvfits/SR1_M87_2017_101_lo_hops_netcal_StokesI.uvfits
no IF in uvfits header!
POLREP_UVFITS: circ
Number of uvfits Correlation Products: 4
No NX table in uvfits!
Updated self.cphase: no averaging
updated self.cphase: avg_time 0.000000 s

ehtim 1.3.2 scan-averaged visibilities 216 closure phases 257
pint-pulsar 1.1.8 released-model TOAs 275
J1614 released-model M2=0.492293 +/- 0.002224 solMass SINI=0.999904000 rms=0.251437 us (not a refit)
psrqpy 1.3.3 ATNF 2.9.0 rows 1 period 0.0031508076556906726
astroquery 0.4.12 VizieR query payload built True
radio-beam 0.3.10 beam solid angle 5.3265272065876565e-11 sr
spectral-cube 0.7.0 synthetic cube (8, 4, 4) brightness K rest frequency 115271000000.0 Hz
synthetic moment0 2.0806097491997124 K km / s
BENCH PROBE PASS

exit=0 elapsed_seconds=13.930
HOME AFTER
~/.astropy absent
~/.cache/astropy mtime=2026-12-04T09:14:22.213960+00:00 entries=12 inventory_sha256=eb6a330e341e3d35d9c3f6cd2240a17c6db8b3f437caa7d8cf73963ec1e634d4
~/sunpy mtime=2026-12-04T08:39:46.009657+00:00 entries=3 inventory_sha256=9434ea14aa86179cffbdd66710d7b5c64c39995c9b55afef426bba9e32ae11dc
~/.sunpy absent
home_changes []
```

### Kept failed refit probe

The first scientific probe used the following script as `bench_probe.py` with the same driver command. The fit stopped without convergence after reporting unsupported correlated errors. PINT remains qualified for loading released models and computing residuals; the page no longer promises this refit. The spectral-cube probe that subsequently passed uses a synthetic fixture with explicit K brightness and 115.271 GHz rest frequency. It does not repair or reinterpret the old unitless cube.

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1", "matplotlib==3.11.2", "astropy==8.0.3", "ehtim==1.3.2", "pint-pulsar==1.1.8", "psrqpy==1.3.3", "astroquery==0.4.12", "radio-beam==0.3.10", "spectral-cube==0.7.0", "certifi==2026.11.20"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
import io
from importlib.metadata import version
import os
from pathlib import Path
import ssl

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
import certifi
os.environ["SSL_CERT_FILE"] = certifi.where()
ssl.create_default_context(cafile=certifi.where())
print("certifi", version("certifi"), "CA bundle loaded")
import numpy as np
print("numpy", np.__version__, "mean", np.mean([1.0, 2.0, 3.0]))
import scipy
from scipy.optimize import minimize_scalar
print("scipy", scipy.__version__, "quadratic minimum", minimize_scalar(lambda x: (x - 2)**2).x)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, ax = plt.subplots()
ax.plot([0, 1], [0, 1])
buf = io.BytesIO()
fig.savefig(buf, format="png")
plt.close(fig)
print("matplotlib", matplotlib.__version__, "rendered PNG bytes", len(buf.getvalue()))
import astropy
import astropy.units as u
from astropy.io import fits
from astropy.wcs import WCS
image = ROOT / "cold/radio/work/first-light/SR1_M87_2017_101.fits"
with fits.open(image) as hdul:
    print("astropy", astropy.__version__, "M87 image", hdul[0].data.shape)
import ehtim as eh
uvdir = ROOT / "cold/radio/work/first-light/data/EHTC_FirstM87Results_Apr2019/uvfits"
obs = eh.obsdata.load_uvfits(str(uvdir / "SR1_M87_2017_101_lo_hops_netcal_StokesI.uvfits"))
obs.add_scans()
averaged = obs.avg_coherent(0, scan_avg=True)
averaged.add_cphase(count="max")
print("ehtim", version("ehtim"), "scan-averaged visibilities", len(averaged.data), "closure phases", len(averaged.cphase))
import pint
import pint.logging
pint.logging.setup(level="WARNING")
from pint.fitter import Fitter
from pint.models import get_model_and_toas
from pint.solar_system_ephemerides import load_kernel
smoke = ROOT / "bench/radio/work/smoke"
load_kernel("de436", path=str(smoke / "de436.bsp"))
model, toas = get_model_and_toas(str(smoke / "J1614-2230_NANOGrav_12yv4.wb.gls.par"), str(smoke / "J1614-2230_NANOGrav_12yv4.wb.tim"))
fit = Fitter.auto(toas, model)
fit.fit_toas(maxiter=30)
assert fit.converged, "PINT fit did not converge within 30 steps"
print("pint-pulsar", version("pint-pulsar"), "fit", type(fit).__name__, "converged", fit.converged)
print(f"J1614 M2={fit.model.M2.value:.6f} +/- {fit.model.M2.uncertainty_value:.6f} solMass SINI={fit.model.SINI.value:.9f} rms={fit.resids.toa.rms_weighted().to_value('us'):.6f} us")
import psrqpy
import psrqpy.search
import psrqpy.utils
# These module constants, not PSRQPY_CACHE_DIR, own the macOS cache paths.
psrqpy.search.CACHEDIR = psrqpy.utils.CACHEDIR = str(HERE / "env/cache/psrqpy")
query = psrqpy.QueryATNF(params=["JNAME", "P0"], psrs=["J1614-2230"], checkupdate=False)
print("psrqpy", version("psrqpy"), "ATNF", query.get_version, "rows", len(query.table), "period", float(query.table["P0"][0]))
import astroquery
from astroquery.vizier import Vizier
payload = Vizier(columns=["Name"], row_limit=1).query_constraints(catalog="J/ApJS/257/59", get_query_payload=True)
print("astroquery", astroquery.__version__, "VizieR query payload built", bool(payload))
import radio_beam
beam = radio_beam.Beam(major=2 * u.arcsec, minor=1 * u.arcsec, pa=0 * u.deg)
print("radio-beam", version("radio-beam"), "beam solid angle", beam.sr)
import spectral_cube
from spectral_cube import SpectralCube
wcs = WCS(naxis=3)
wcs.wcs.ctype = ["RA---TAN", "DEC--TAN", "FREQ"]
wcs.wcs.cunit = ["deg", "deg", "Hz"]
wcs.wcs.crpix = [2, 2, 1]
wcs.wcs.crval = [0, 0, 115.271e9]
wcs.wcs.cdelt = [-1 / 3600, 1 / 3600, 1e5]
wcs.wcs.restfrq = 115.271e9
cube = SpectralCube(data=np.ones((8, 4, 4)) * u.K, wcs=wcs)
cube.write(HERE / "probe-cube.fits", overwrite=True)
read = SpectralCube.read(HERE / "probe-cube.fits")
velocity = read.with_spectral_unit(u.km / u.s, velocity_convention="radio", rest_value=115.271 * u.GHz)
moment = velocity.moment0()
assert moment.unit.is_equivalent(u.K * u.km / u.s)
print("spectral-cube", version("spectral-cube"), "synthetic cube", read.shape, "brightness", read.unit, "rest frequency", read.wcs.wcs.restfrq, "Hz")
print("synthetic moment0", moment[0, 0])
print("BENCH PROBE PASS")
```

```text
date 2026-12-04T10:29:46.679850+00:00
cwd rework/radio
command uv run --managed-python --script bench_probe.py
UV_CACHE_DIR bench/uv-cache
UV_PYTHON_INSTALL_DIR bench/uv-python
ASTROPY_CACHE_DIR rework/radio/env/cache/astropy
ASTROPY_CONFIG_DIR rework/radio/env/config/astropy
XDG_CACHE_HOME rework/radio/env/cache/xdg
XDG_CONFIG_HOME rework/radio/env/config/xdg
XDG_DATA_HOME rework/radio/env/share
MPLCONFIGDIR rework/radio/env/matplotlib
TMPDIR rework/radio/env/tmp
SUNPY_CONFIGDIR rework/radio/env/sunpy
SUNPY_DOWNLOADDIR rework/radio/work/sunpy/data
NUMBA_CACHE_DIR rework/radio/env/numba
HOME BEFORE
~/.astropy absent
~/.cache/astropy mtime=2026-12-04T09:14:22.213960+00:00 entries=12 inventory_sha256=eb6a330e341e3d35d9c3f6cd2240a17c6db8b3f437caa7d8cf73963ec1e634d4
~/sunpy mtime=2026-12-04T08:39:46.009657+00:00 entries=3 inventory_sha256=9434ea14aa86179cffbdd66710d7b5c64c39995c9b55afef426bba9e32ae11dc
~/.sunpy absent
Installed 73 packages in 566ms
Matplotlib is building the font cache; this may take a moment.
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/image.py:3350: SyntaxWarning: invalid escape sequence '\m'
  'Jy', 'm-Jy', '$\mu$Jy'
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/image.py:3508: SyntaxWarning: invalid escape sequence '\m'
  ('Jy','pixel'),('m-Jy','$\mu$as$^2$'),['Tb']
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/imaging/pol_imager_utils.py:145: SyntaxWarning: invalid escape sequence '\p'
  and \psi(\psi') from range (-inf, inf) to (-pi/2, pi/2)
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/imaging/pol_imager_utils.py:160: SyntaxWarning: invalid escape sequence '\p'
  and \psi'(\psi) from range (-pi/2, pi/2) to (-inf, inf)
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/imaging/pol_imager_utils.py:1580: SyntaxWarning: invalid escape sequence '\m'
  plt.xlabel('Relative RA ($\mu$as)')
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/imaging/pol_imager_utils.py:1581: SyntaxWarning: invalid escape sequence '\m'
  plt.ylabel('Relative Dec ($\mu$as)')
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/imaging/pol_imager_utils.py:1596: SyntaxWarning: invalid escape sequence '\m'
  plt.xlabel('Relative RA ($\mu$as)')
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/imaging/pol_imager_utils.py:1597: SyntaxWarning: invalid escape sequence '\m'
  plt.ylabel('Relative Dec ($\mu$as)')
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/imaging/pol_imager_utils.py:1603: SyntaxWarning: invalid escape sequence '\c'
  plotstr += "$\chi^2_{%s}$: %0.2f  " % (key, chi2_dict[key])
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/imaging/dynamical_imaging.py:186: SyntaxWarning: invalid escape sequence '\m'
  plt.xlabel('Relative RA ($\mu$as)')
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/imaging/dynamical_imaging.py:187: SyntaxWarning: invalid escape sequence '\m'
  plt.ylabel('Relative Dec ($\mu$as)')
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/imaging/dynamical_imaging.py:262: SyntaxWarning: invalid escape sequence '\m'
  plt.xlabel('Relative RA ($\mu$as)')
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/imaging/dynamical_imaging.py:263: SyntaxWarning: invalid escape sequence '\m'
  plt.ylabel('Relative Dec ($\mu$as)')
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/imaging/dynamical_imaging.py:2167: SyntaxWarning: invalid escape sequence '\m'
  plt.xlabel('Relative RA ($\mu$as)')
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/imaging/dynamical_imaging.py:2168: SyntaxWarning: invalid escape sequence '\m'
  plt.ylabel('Relative Dec ($\mu$as)')
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/imaging/dynamical_imaging.py:2194: SyntaxWarning: invalid escape sequence '\m'
  plt.xlabel('Relative RA ($\mu$as)')
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/imaging/dynamical_imaging.py:2195: SyntaxWarning: invalid escape sequence '\m'
  plt.ylabel('Relative Dec ($\mu$as)')
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/imaging/dynamical_imaging.py:2217: SyntaxWarning: invalid escape sequence '\m'
  plt.xlabel('Relative RA ($\mu$as)')
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/imaging/dynamical_imaging.py:2218: SyntaxWarning: invalid escape sequence '\m'
  plt.ylabel('Relative Dec ($\mu$as)')
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/imaging/dynamical_imaging.py:2219: SyntaxWarning: invalid escape sequence '\c'
  plt.title("step: %i  $\chi^2$: %f  $s$: %f  $s_{t}$: %f" % (nit, chi2, s, s_dynamic), fontsize=20)
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/scattering/stochastic_optics.py:767: SyntaxWarning: invalid escape sequence '\c'
  plt.suptitle("step: %i  $\chi^2$: %f " % (nit, chi2), fontsize=20)
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/scattering/stochastic_optics.py:776: SyntaxWarning: invalid escape sequence '\m'
  plt.xlabel('Relative RA ($\mu$as)')
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/scattering/stochastic_optics.py:777: SyntaxWarning: invalid escape sequence '\m'
  plt.ylabel('Relative Dec ($\mu$as)')
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/scattering/stochastic_optics.py:787: SyntaxWarning: invalid escape sequence '\m'
  plt.xlabel('Relative RA ($\mu$as)')
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/scattering/stochastic_optics.py:788: SyntaxWarning: invalid escape sequence '\m'
  plt.ylabel('Relative Dec ($\mu$as)')
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/scattering/stochastic_optics.py:798: SyntaxWarning: invalid escape sequence '\m'
  plt.xlabel('Relative RA ($\mu$as)')
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/scattering/stochastic_optics.py:799: SyntaxWarning: invalid escape sequence '\m'
  plt.ylabel('Relative Dec ($\mu$as)')
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/scattering/stochastic_optics.py:809: SyntaxWarning: invalid escape sequence '\m'
  plt.xlabel('Relative RA ($\mu$as)')
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/scattering/stochastic_optics.py:810: SyntaxWarning: invalid escape sequence '\m'
  plt.ylabel('Relative Dec ($\mu$as)')
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/plotting/summary_plots.py:242: SyntaxWarning: invalid escape sequence '\m'
  ax.text(.23, .3, "%0.1f $\mu$as" % (im_display.fovx()/ehc.RADPERUAS), fontsize=fs,
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/plotting/summary_plots.py:247: SyntaxWarning: invalid escape sequence '\c'
  ax.text(.5, .9, "$\chi^2_{vis}$", fontsize=fs,
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/plotting/summary_plots.py:249: SyntaxWarning: invalid escape sequence '\c'
  ax.text(.5, .7, "$\chi^2_{amp}$", fontsize=fs,
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/plotting/summary_plots.py:251: SyntaxWarning: invalid escape sequence '\c'
  ax.text(.5, .5, "$\chi^2_{cphase}$", fontsize=fs,
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/plotting/summary_plots.py:253: SyntaxWarning: invalid escape sequence '\c'
  ax.text(.5, .3, "$\chi^2_{log camp}$", fontsize=fs,
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/plotting/summary_plots.py:255: SyntaxWarning: invalid escape sequence '\c'
  ax.text(.5, .1, "$\chi^2_{camp}$", fontsize=fs,
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/plotting/summary_plots.py:473: SyntaxWarning: invalid escape sequence '\l'
  ax.set_xlabel('u-v distance (G$\lambda$)')
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/plotting/summary_plots.py:1028: SyntaxWarning: invalid escape sequence '\m'
  ax.text(.23, .3, "%0.1f $\mu$as" % (im.fovx()/ehc.RADPERUAS), fontsize=fs,
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/plotting/summary_plots.py:1033: SyntaxWarning: invalid escape sequence '\c'
  ax.text(.5, .9, "$\chi^2_{m}$", fontsize=fs,
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/plotting/summary_plots.py:1035: SyntaxWarning: invalid escape sequence '\c'
  ax.text(.5, .7, "$\chi^2_{P}$", fontsize=fs,
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/plotting/summary_plots.py:1037: SyntaxWarning: invalid escape sequence '\c'
  ax.text(.5, .5, "$\chi^2_{Q}$", fontsize=fs,
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/plotting/summary_plots.py:1039: SyntaxWarning: invalid escape sequence '\c'
  ax.text(.5, .3, "$\chi^2_{U}$", fontsize=fs,
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/plotting/summary_plots.py:1513: SyntaxWarning: invalid escape sequence '\m'
  unit = 'mJy/$\mu$ as$^2$'
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/plotting/summary_plots.py:1564: SyntaxWarning: invalid escape sequence '\m'
  plt.text(x=(start+end)/2.0, y=im.ydim-start-im.ydim/20, s=str(fov_scale) + " $\mu$as",
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/plotting/summary_plots.py:1722: SyntaxWarning: invalid escape sequence '\m'
  plt.text(x=(start+end)/2.0, y=im.ydim-start-im.ydim/20, s=str(fov_scale) + " $\mu$as",
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/calibrating/pol_cal.py:388: SyntaxWarning: invalid escape sequence '\%'
  x.set_xlabel('Re[$D$] (\%)')
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/calibrating/pol_cal.py:389: SyntaxWarning: invalid escape sequence '\%'
  x.set_ylabel('Im[$D$] (\%)')
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/calibrating/pol_cal.py:392: SyntaxWarning: invalid escape sequence '\%'
  plt.legend(plot_points[0], ['$D_R$ (\%)', '$D_L$ (\%)'], loc=4)
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/calibrating/pol_cal.py:392: SyntaxWarning: invalid escape sequence '\%'
  plt.legend(plot_points[0], ['$D_R$ (\%)', '$D_L$ (\%)'], loc=4)
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/io/load.py:1423: RuntimeWarning: invalid value encountered in multiply
  rl = (np.nansum(np.nansum(rl_2d * rlweight, axis=2), axis=1) /
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/io/load.py:1423: RuntimeWarning: invalid value encountered in divide
  rl = (np.nansum(np.nansum(rl_2d * rlweight, axis=2), axis=1) /
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/io/load.py:1425: RuntimeWarning: invalid value encountered in multiply
  lr = (np.nansum(np.nansum(lr_2d * lrweight, axis=2), axis=1) /
bench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/ehtim/io/load.py:1425: RuntimeWarning: invalid value encountered in divide
  lr = (np.nansum(np.nansum(lr_2d * lrweight, axis=2), axis=1) /
RuntimeWarning: This platform does not support extended precision floating-point, and PINT will run at reduced precision.
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/models/timing_model.py:448 UserWarning: PINT only supports 'T2CMETHOD IAU2000B'[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/fitter.py:2050 UserWarning: The current version of WidebandTOAFitter does not support models with correlated errors.[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/fitter.py:2050 UserWarning: The current version of WidebandTOAFitter does not support models with correlated errors.[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/fitter.py:2050 UserWarning: The current version of WidebandTOAFitter does not support models with correlated errors.[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/fitter.py:2050 UserWarning: The current version of WidebandTOAFitter does not support models with correlated errors.[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/fitter.py:2050 UserWarning: The current version of WidebandTOAFitter does not support models with correlated errors.[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/fitter.py:2050 UserWarning: The current version of WidebandTOAFitter does not support models with correlated errors.[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/fitter.py:2050 UserWarning: The current version of WidebandTOAFitter does not support models with correlated errors.[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/fitter.py:2050 UserWarning: The current version of WidebandTOAFitter does not support models with correlated errors.[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/fitter.py:2050 UserWarning: The current version of WidebandTOAFitter does not support models with correlated errors.[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/fitter.py:2050 UserWarning: The current version of WidebandTOAFitter does not support models with correlated errors.[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/fitter.py:2050 UserWarning: The current version of WidebandTOAFitter does not support models with correlated errors.[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/fitter.py:2050 UserWarning: The current version of WidebandTOAFitter does not support models with correlated errors.[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/fitter.py:2050 UserWarning: The current version of WidebandTOAFitter does not support models with correlated errors.[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/fitter.py:2050 UserWarning: The current version of WidebandTOAFitter does not support models with correlated errors.[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/fitter.py:2050 UserWarning: The current version of WidebandTOAFitter does not support models with correlated errors.[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/fitter.py:2050 UserWarning: The current version of WidebandTOAFitter does not support models with correlated errors.[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/fitter.py:2050 UserWarning: The current version of WidebandTOAFitter does not support models with correlated errors.[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/fitter.py:2050 UserWarning: The current version of WidebandTOAFitter does not support models with correlated errors.[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/fitter.py:2050 UserWarning: The current version of WidebandTOAFitter does not support models with correlated errors.[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/fitter.py:2050 UserWarning: The current version of WidebandTOAFitter does not support models with correlated errors.[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/fitter.py:2050 UserWarning: The current version of WidebandTOAFitter does not support models with correlated errors.[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/fitter.py:2050 UserWarning: The current version of WidebandTOAFitter does not support models with correlated errors.[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/fitter.py:2050 UserWarning: The current version of WidebandTOAFitter does not support models with correlated errors.[0m
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/fitter.py:2050 UserWarning: The current version of WidebandTOAFitter does not support models with correlated errors.[0m
certifi 2026.11.20 CA bundle loaded
numpy 2.5.5 mean 2.0
scipy 1.18.1 quadratic minimum 1.9999999999999998
matplotlib 3.11.2 rendered PNG bytes 17771
astropy 8.0.3 M87 image (64, 64)
Warning: No NFFT installed!
Welcome to eht-imaging!

Loading uvfits:  cold/radio/work/first-light/data/EHTC_FirstM87Results_Apr2019/uvfits/SR1_M87_2017_101_lo_hops_netcal_StokesI.uvfits
no IF in uvfits header!
POLREP_UVFITS: circ
Number of uvfits Correlation Products: 4
No NX table in uvfits!
Updated self.cphase: no averaging
updated self.cphase: avg_time 0.000000 s

ehtim 1.3.2 scan-averaged visibilities 216 closure phases 257
Traceback (most recent call last):
  File "rework/radio/bench_probe.py", line 58, in <module>
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-b9d43e4a4e13fb94/lib/python3.12/site-packages/pint/fitter.py:1032 StepProblem: Unable to improve chi2 even with very small steps[0m
    assert fit.converged, "PINT fit did not converge within 30 steps"
           ^^^^^^^^^^^^^
AssertionError: PINT fit did not converge within 30 steps

exit=1 elapsed_seconds=191.564
HOME AFTER
~/.astropy absent
~/.cache/astropy mtime=2026-12-04T09:14:22.213960+00:00 entries=12 inventory_sha256=eb6a330e341e3d35d9c3f6cd2240a17c6db8b3f437caa7d8cf73963ec1e634d4
~/sunpy mtime=2026-12-04T08:39:46.009657+00:00 entries=3 inventory_sha256=9434ea14aa86179cffbdd66710d7b5c64c39995c9b55afef426bba9e32ae11dc
~/.sunpy absent
home_changes []
```

An earlier setup attempt stopped before importing packages because `UV_PYTHON_PREFERENCE` conflicted with `--managed-python`; that variable was removed from the driver. Its log is retained as `rework/radio/probe-attempt1.log`.


## Containment replay, 2026-12-04

Command from the bench root, using the complete `run_job.py` driver recorded in Bench probe:

```sh
/usr/bin/python3 rework/run_job.py first-light radio
```

This replays the original first-light scientific script already printed above, with existing downloads and the cache/config environment printed below. It changes no scientific code, settings or pass criterion. The high-energy listing's GTI comment was corrected from 1 to 100 seconds to match its unchanged code. This is a warm replay, not a new empty-folder measurement.

```text
date 2026-12-04T10:40:27.489800+00:00
cwd cold/radio/work/first-light
command uv run --managed-python --script reconstruct.py
UV_CACHE_DIR bench/uv-cache
UV_PYTHON_INSTALL_DIR bench/uv-python
ASTROPY_CACHE_DIR rework/radio/env/cache/astropy
ASTROPY_CONFIG_DIR rework/radio/env/config/astropy
XDG_CACHE_HOME rework/radio/env/cache/xdg
XDG_CONFIG_HOME rework/radio/env/config/xdg
XDG_DATA_HOME rework/radio/env/share
MPLCONFIGDIR rework/radio/env/matplotlib
TMPDIR rework/radio/env/tmp
SUNPY_CONFIGDIR rework/radio/env/sunpy
SUNPY_DOWNLOADDIR rework/radio/work/sunpy/data
NUMBA_CACHE_DIR rework/radio/env/numba
HOME BEFORE
~/.astropy absent
~/.cache/astropy mtime=2026-12-04T09:14:22.213960+00:00 entries=12 inventory_sha256=eb6a330e341e3d35d9c3f6cd2240a17c6db8b3f437caa7d8cf73963ec1e634d4
~/sunpy mtime=2026-12-04T08:39:46.009657+00:00 entries=3 inventory_sha256=9434ea14aa86179cffbdd66710d7b5c64c39995c9b55afef426bba9e32ae11dc
~/.sunpy absent
Installed 35 packages in 635ms
EHTC_FirstM87Results_Apr2019_uvfits.tgz: 1606171 bytes, SHA-256 ok
eht-imaging_pipeline.py: 17133 bytes, SHA-256 ok
chi2_cphase : 0.72 chi2_logcamp : 0.82 chi2_vis : 0.96 
chi2_cphase : 0.72 chi2_logcamp : 0.82 chi2_vis : 0.95 
chi2_cphase : 0.72 chi2_logcamp : 0.81 chi2_vis : 0.95 
image written: SR1_M87_2017_101.fits
image 64x64, pixel 2.000 uas, total flux 0.596 Jy
ring centre offset x=+0.99 y=+5.12 uas
d   =  40.7 +/- 1.3 uas     published (Paper IV T7) 41.0 +/- 1.4
w   =  15.4 +/- 0.8 uas     published 15.5 +/- 1.8
eta = 167.7 +/- 2.6 deg     published 168.0 +/- 6.9
A   =  0.20 +/- 0.01         published 0.20 +/- 0.02
criterion d (Table 7)  : pass
criterion eta          : pass
criterion d (Paper I)  : pass
VERDICT: pass

exit=0 elapsed_seconds=112.333
HOME AFTER
~/.astropy absent
~/.cache/astropy mtime=2026-12-04T09:14:22.213960+00:00 entries=12 inventory_sha256=eb6a330e341e3d35d9c3f6cd2240a17c6db8b3f437caa7d8cf73963ec1e634d4
~/sunpy mtime=2026-12-04T08:39:46.009657+00:00 entries=3 inventory_sha256=9434ea14aa86179cffbdd66710d7b5c64c39995c9b55afef426bba9e32ae11dc
~/.sunpy absent
home_changes []
```

All four watched home trees have identical before/after mtime/size inventories. No additions or modifications were observed there. Full inventories are retained as `rework/radio/first-light-home-before.json` and `first-light-home-after.json`; other home paths were not inventoried.

### What the displayed minutes cover

The page retains 5 minutes = ceil(245 / 60), from the original empty-folder environment build plus first result. It does not use this warm replay time and does not claim a cold build of the larger menu bench.

The published plot was visually inspected again. Its title names released EHT visibilities; its legends label the published diameter/radius and this run's diameter. It contains no orientation-estimator label or claim of an exact orientation reproduction. No published plot file was overwritten. The pipeline replay still passes all three numerical criteria.


## Tool runner versions, 2026-12-04

The non-package runner was also version-checked in this session. Its real call is the `uv run --managed-python --script` invocation already recorded above. The system Python is used only for the standard-library driver; scientific environments use the inline Python 3.12 requirement.

```sh
uv --version
/usr/bin/python3 --version
```

```text
uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
Python 3.9.6
```
