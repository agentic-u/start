# Receipt: astronomy / solar, first light

Parker Solar Probe below the Alfvén surface, 28 April 2021.

- Run: 2026-12-04, macOS 26.2 arm64, uv 0.13.1, Python 3.12.15 (managed by uv).
- Verdict: **partial**. The median Alfvén Mach number and the distances reproduce. The criterion on the interval's start time **fails**.

## Published values

Kasper et al. 2021, PRL 127, 255101 (https://doi.org/10.1103/PhysRevLett.127.255101, open copy https://par.nsf.gov/servlets/purl/10319180), Table I, interval I1: 2021-04-28 09:33 to 14:42 UT, 19.8 to 18.4 solar radii, median radial Alfvén Mach number 0.79. The paper takes v_r from the SPC instrument, |B| from FIELDS, electron density from quasi-thermal noise, v_A = B / sqrt(μ0 n_e m_p), and one solar radius as 6.95e5 km. It states that SPC and SPAN-i radial velocities agree to within a few km/s in this period.

Data: NASA SPDF, https://spdf.gsfc.nasa.gov/pub/data/psp/ (about 28 MB for 28 April).

## Pass criterion, stated before the first run

1. Median M_A over 09:33 to 14:42 within 0.79 ± 0.08.
2. The longest run of the 10-minute running median below 1 starts within 15 minutes of 09:33 and ends within 15 minutes of 14:42.
3. Distance at 09:33 and 14:42 within 0.1 solar radii of 19.8 and 18.4.

## Change made after the first attempt

The first attempt took v_r from SPC, as the paper does. In the archived SPC L3 files (v02) every sample in the interval has `general_flag = 1`, so no SPC minute survives a quality cut. v_r was therefore taken from SPAN-i. The thresholds were not changed.

## Result against the criteria

1. Median M_A 0.809 (16th to 84th percentile 0.73 to 0.87, 98 per cent of 310 minutes below 1). Pass.
2. Longest sub-Alfvénic run 09:01 to 14:47. Start is 32 minutes early. **Fail.**
3. 19.79 to 18.43 solar radii. Pass.

## Looking into the failure (after the fact, changes no verdict)

From 09:01 to 09:33 this method already has M_A mostly below 1 (median 0.93, 84 per cent of minutes). The density product quotes about 11 per cent uncertainty on each side. Raising the density by 13 per cent moves the start only to 09:14; lowering it keeps 09:01 and pushes the end to 15:23. So the quoted density uncertainty does not by itself explain the published 09:33 start. The velocity instrument differs from the paper's, and the paper's table gives no boundary rule beyond M_A. The cause was not established.

## Out-of-sample check, criteria stated before downloading those days

Same method on the paper's other two intervals: median within 10 per cent of the published value, distance at each end within 0.1 solar radii. I2: 0.520 against 0.49 (+6 per cent), 16.01 to 16.00 against 16.0 to 16.0. I3: 0.916 against 0.88 (+4 per cent), 17.70 to 18.08 against 17.7 to 18.0. Both pass.

## Run it

An earlier bench run created a SunPy directory outside the bench. Before importing SunPy for the menu checks, create `config/sunpy`, `work/sunpy/data`, `work/sunpy/data_manager` and `work/sunpy/sample` inside the bench, export `SUNPY_CONFIGDIR="$BENCH_ROOT/config/sunpy"` and `SUNPY_DOWNLOADDIR="$BENCH_ROOT/work/sunpy/data"`, and save this configuration as `config/sunpy/sunpyrc`. Replace `<absolute bench root>` with the bench's absolute path in each value, using a file editor. This review-added setup was checked against SunPy 8.0.1's configuration reader and defaults, not executed: https://raw.githubusercontent.com/sunpy/sunpy/v8.0.1/sunpy/util/config.py and https://raw.githubusercontent.com/sunpy/sunpy/v8.0.1/sunpy/data/sunpyrc.

```ini
[general]
working_dir = <absolute bench root>/work/sunpy
[downloads]
download_dir = data
remote_data_manager_dir = data_manager
sample_dir = <absolute bench root>/work/sunpy/sample
```



Apply the common environment setup below first so `BENCH_ROOT` is defined. Explicit Fido output paths do not replace the remote-data-manager configuration. No run in this review proves that all package writes are contained.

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

Put the scripts in `work/first-light/` and run `uv run first_light.py`, then `uv run other_intervals.py`. The two after-the-fact scripts further down run in the same folder with `uv run --no-project --python 3.12 --with numpy==2.5.5 --with cdflib==1.3.16 --with certifi==2026.11.20 python <script>`.

Resolved environment:

```text
cdflib==1.3.16 certifi==2026.11.20 contourpy==1.4.0 cycler==0.12.1 fonttools==4.69.1
kiwisolver==1.5.1 matplotlib==3.11.2 numpy==2.5.5 packaging==26.4 pillow==13.0.0 pyparsing==3.3.3
python-dateutil==4.0.0 tzdata==2026.6
```

## first_light.py

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = ["numpy==2.5.5", "matplotlib==3.11.2", "cdflib==1.3.16", "certifi==2026.11.20"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Parker Solar Probe crosses below the Alfven surface, 28 April 2021.

Published values: Kasper et al. 2021, PRL 127, 255101, Table I, interval I1:
09:33 to 14:42 UT, 19.8 to 18.4 solar radii, median radial Alfven Mach number 0.79
(solar radius 6.95e5 km, as in the paper). The paper takes v_r from SPC, |B| from the
FIELDS magnetometer and n_e from quasi-thermal noise, with v_A = B / sqrt(mu0 n_e m_p).

Pass criterion, fixed before the first run:
  1. median M_A over 09:33-14:42 UT within 0.79 +/- 0.08,
  2. the longest run on 28 April of the 10-minute running median of M_A below 1
     starts within 15 minutes of 09:33 and ends within 15 minutes of 14:42,
  3. heliocentric distance at 09:33 and 14:42 within 0.1 solar radii of 19.8 and 18.4.

History: the first run took v_r from SPC, as the paper's figure does, with SPAN-i as a
cross-check. The archived SPC L3 product (v02) has general_flag = 1 on every sample in
09:33-14:42, so no SPC minute survives. v_r is therefore taken from SPAN-i, which the
paper says agrees with SPC within a few km/s in this period. Thresholds are unchanged.
Criterion 2 fails on the start time and is reported as failed.
"""
import os
import urllib.request
from pathlib import Path

import certifi

os.environ.setdefault("SSL_CERT_FILE", certifi.where())   # some Python builds ship no CA bundle

import cdflib
import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
DATA.mkdir(exist_ok=True)
BASE = "https://spdf.gsfc.nasa.gov/pub/data/psp/"
FILES = {
    "mag": "fields/l2/mag_rtn_1min/2021/psp_fld_l2_mag_rtn_1min_20210428_v02.cdf",
    "qtn": "fields/l3/sqtn_rfs_v3v4/2021/psp_fld_l3_sqtn_rfs_v3v4_20210428_v2.0.cdf",
    "spc": "sweap/spc/l3/l3i/2021/psp_swp_spc_l3i_20210428_v02.cdf",
    "spi": "sweap/spi/l3/spi_sf00_l3_mom/2021/psp_swp_spi_sf00_l3_mom_20210428_v04.cdf",
}
cdf = {}
for key, rel in FILES.items():
    path = DATA / Path(rel).name
    if not path.exists():
        urllib.request.urlretrieve(BASE + rel, str(path) + ".part")
        os.replace(str(path) + ".part", path)
    cdf[key] = cdflib.CDF(str(path))

MU0, MP = 4e-7 * np.pi, 1.67262192e-27
RSUN = 6.95e5                                   # km, as in the paper
DAY = np.datetime64("2021-04-28T00:00:00")


def minutes(c, name):
    """Minutes after 00:00 UT on 28 April."""
    t = cdflib.cdfepoch.to_datetime(c.varget(name))
    return (t - DAY) / np.timedelta64(60, "s")


def binned(t, x):
    """Median in one-minute bins; fill values and non-finite samples dropped."""
    out = np.full(1440, np.nan)
    ok = np.isfinite(x) & (np.abs(x) < 1e20) & (t >= 0) & (t < 1440)
    t, x = t[ok], x[ok]
    k = t.astype(int)
    order = np.argsort(k, kind="stable")
    k, x = k[order], x[order]
    edges = np.searchsorted(k, np.arange(1441))
    for i in range(1440):
        if edges[i + 1] > edges[i]:
            out[i] = np.median(x[edges[i]:edges[i + 1]])
    return out


def positive(x):
    x = np.asarray(x, float)
    return np.where((x > 0) & (x < 1e20), x, np.nan)


b = np.asarray(cdf["mag"].varget("psp_fld_l2_mag_RTN_1min"), float)
b[np.abs(b) > 1e20] = np.nan
B = binned(minutes(cdf["mag"], "epoch_mag_RTN_1min"), np.linalg.norm(b, axis=1))
ne = binned(minutes(cdf["qtn"], "Epoch"), positive(cdf["qtn"].varget("electron_density")))

T0, T1 = 9 * 60 + 33, 14 * 60 + 42
spc_t = minutes(cdf["spc"], "Epoch")
flag = np.asarray(cdf["spc"].varget("general_flag"))
w = (spc_t >= T0) & (spc_t <= T1)
print(f"SPC samples in the published interval: {w.sum()}, with general_flag = 0: {(flag[w] == 0).sum()}")

spi_t = minutes(cdf["spi"], "Epoch")
vspi = np.asarray(cdf["spi"].varget("VEL_RTN_SUN"), float)[:, 0]
vr = binned(spi_t, np.where((np.abs(vspi) < 2000), vspi, np.nan))
dist = binned(spi_t, positive(cdf["spi"].varget("SUN_DIST"))) / RSUN

vA = B * 1e-9 / np.sqrt(MU0 * ne * 1e6 * MP) / 1e3          # km/s
MA = vr / vA


def hhmm(m):
    return f"{int(m) // 60:02d}:{int(m) % 60:02d}"


def stats(a, b):
    x = MA[a:b]
    x = x[np.isfinite(x)]
    return np.median(x), np.percentile(x, 16), np.percentile(x, 84), np.mean(x < 1), len(x)


inside = stats(T0, T1 + 1)
run = np.full(1440, np.nan)
for i in range(1440):
    w = MA[max(i - 5, 0):i + 5]
    if np.isfinite(w).sum() >= 5:
        run[i] = np.nanmedian(w)
below = np.nan_to_num(run, nan=99.0) < 1
start, stop, i = 0, 0, 0
while i < 1440:
    if below[i]:
        j = i
        while j < 1440 and below[j]:
            j += 1
        if j - i > stop - start:
            start, stop = i, j
        i = j
    else:
        i += 1

r0, r1 = np.nanmedian(dist[T0 - 2:T0 + 3]), np.nanmedian(dist[T1 - 2:T1 + 3])
w = slice(T0, T1 + 1)
print(f"median M_A 09:33-14:42 = {inside[0]:.3f} (16-84 % {inside[1]:.2f}-{inside[2]:.2f}, "
      f"{inside[4]} minutes, {100 * inside[3]:.0f} % below 1)   published 0.79")
print(f"longest sub-Alfvenic run (10 min median): {hhmm(start)} to {hhmm(stop)} UT   published 09:33 to 14:42")
for label, a, b in (("before, 08:00-09:33", 480, T0), ("after,  14:47-16:00", 887, 960)):
    s = stats(a, b)
    print(f"{label}: median {s[0]:.2f} (16-84 % {s[1]:.2f}-{s[2]:.2f}), {100 * s[3]:.0f} % of minutes below 1")
print(f"distance {r0:.2f} to {r1:.2f} solar radii   published 19.8 to 18.4")
print(f"medians in I1: B = {np.nanmedian(B[w]):.0f} nT, n_e = {np.nanmedian(ne[w]):.0f} cm^-3, "
      f"v_r = {np.nanmedian(vr[w]):.0f} km/s, v_A = {np.nanmedian(vA[w]):.0f} km/s")

c1 = abs(inside[0] - 0.79) <= 0.08
c2 = abs(start - T0) <= 15 and abs(stop - T1) <= 15
c3 = abs(r0 - 19.8) <= 0.1 and abs(r1 - 18.4) <= 0.1
print(f"criterion 1 median M_A : {'pass' if c1 else 'FAIL'}  (difference {inside[0] - 0.79:+.3f})")
print(f"criterion 2 interval   : {'pass' if c2 else 'FAIL'}  (start {start - T0:+d} min, end {stop - T1:+d} min)")
print(f"criterion 3 distance   : {'pass' if c3 else 'FAIL'}")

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
h = np.arange(1440) / 60
fig, (ax, bx) = plt.subplots(2, 1, sharex=True, gridspec_kw={"height_ratios": [1, 1.7]})
ax.plot(h, vr, color=NAVY, lw=1, label="radial wind speed (SPAN-i)")
ax.plot(h, vA, color=GREY, lw=1, label="Alfvén speed")
ax.set_ylabel("km s$^{-1}$")
ax.set_ylim(0, 900)
ax.legend(frameon=False, fontsize=11, loc="upper left", ncol=2)
bx.axvspan(T0 / 60, T1 / 60, color=GOLD, alpha=0.22, lw=0, label="published interval 09:33 to 14:42")
bx.hlines(0.79, T0 / 60, T1 / 60, color=GOLD, lw=2.6, label="published median 0.79")
bx.plot(h, MA, color=GREY, lw=0.8, label="radial $M_A$, one-minute")
bx.plot(h, run, color=NAVY, lw=1.4, label="10-minute running median")
bx.hlines(inside[0], T0 / 60, T1 / 60, color=NAVY, lw=1.8, ls=":", label=f"this run median {inside[0]:.2f}")
bx.axhline(1, color=NAVY, lw=0.8, ls="--")
bx.set_ylabel("radial Alfvén Mach number")
bx.set_xlabel("hours UT, 28 April 2021")
bx.set_xlim(5, 19)
bx.set_ylim(0, 3.2)
bx.set_xticks(range(5, 20, 2))
bx.legend(frameon=False, fontsize=10, loc="upper left", ncol=2)
ax.set_title("Parker Solar Probe, 28 April 2021: below the Alfvén surface")
fig.tight_layout()
fig.savefig(HERE / "solar.png")
```

## Output

```text
start 2026-12-04T09:12:15Z
load at start: 35.12 31.95 28.68
uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
macOS 26.2 arm64
== environment built in 4 s
Python 3.12.15
SPC samples in the published interval: 40888, with general_flag = 0: 0
median M_A 09:33-14:42 = 0.809 (16-84 % 0.73-0.87, 310 minutes, 98 % below 1)   published 0.79
longest sub-Alfvenic run (10 min median): 09:01 to 14:47 UT   published 09:33 to 14:42
before, 08:00-09:33: median 0.97 (16-84 % 0.90-1.12), 58 % of minutes below 1
after,  14:47-16:00: median 1.10 (16-84 % 0.96-1.26), 34 % of minutes below 1
distance 19.79 to 18.43 solar radii   published 19.8 to 18.4
medians in I1: B = 321 nT, n_e = 266 cm^-3, v_r = 327 km/s, v_A = 418 km/s
criterion 1 median M_A : pass  (difference +0.019)
criterion 2 interval   : FAIL  (start -32 min, end +5 min)
criterion 3 distance   : pass
== script finished in 46 s, exit status 0
== empty folder to result: 50 s
load at end: 39.53 33.57 29.46
end 2026-12-04T09:13:05Z
```

## other_intervals.py

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = ["numpy==2.5.5", "cdflib==1.3.16", "certifi==2026.11.20"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Out-of-sample test of the method on Kasper et al. 2021 Table I, intervals I2 and I3.

I2: 2021-04-29 07:18 to 07:52 UT, 16.0 to 16.0 solar radii, median M_A 0.49.
I3: 2021-04-29 23:40 to 2021-04-30 01:24 UT, 17.7 to 18.0 solar radii, median M_A 0.88.

Same instruments, binning and definition as first_light.py (v_r from SPAN-i).

Pass criterion, fixed before these days were downloaded:
  median M_A over each published interval within 10 per cent of the published median,
  and the distance at each end within 0.1 solar radii of the published value.
"""
import os
import urllib.request
from pathlib import Path

import certifi

os.environ.setdefault("SSL_CERT_FILE", certifi.where())   # some Python builds ship no CA bundle

import cdflib
import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
DATA.mkdir(exist_ok=True)
BASE = "https://spdf.gsfc.nasa.gov/pub/data/psp/"
MU0, MP, RSUN = 4e-7 * np.pi, 1.67262192e-27, 6.95e5
DAY0 = np.datetime64("2021-04-29T00:00:00")
NMIN = 2 * 1440


def fetch(rel):
    path = DATA / Path(rel).name
    if not path.exists():
        urllib.request.urlretrieve(BASE + rel, str(path) + ".part")
        os.replace(str(path) + ".part", path)
    return cdflib.CDF(str(path))


def binned(t, x):
    out = np.full(NMIN, np.nan)
    ok = np.isfinite(x) & (np.abs(x) < 1e20) & (t >= 0) & (t < NMIN)
    k, x = t[ok].astype(int), x[ok]
    order = np.argsort(k, kind="stable")
    k, x = k[order], x[order]
    edges = np.searchsorted(k, np.arange(NMIN + 1))
    for i in np.flatnonzero(np.diff(edges)):
        out[i] = np.median(x[edges[i]:edges[i + 1]])
    return out


parts = {k: ([], []) for k in ("B", "ne", "vr", "r")}
for day in ("20210429", "20210430"):
    mag = fetch(f"fields/l2/mag_rtn_1min/2021/psp_fld_l2_mag_rtn_1min_{day}_v02.cdf")
    qtn = fetch(f"fields/l3/sqtn_rfs_v3v4/2021/psp_fld_l3_sqtn_rfs_v3v4_{day}_v2.0.cdf")
    spi = fetch(f"sweap/spi/l3/spi_sf00_l3_mom/2021/psp_swp_spi_sf00_l3_mom_{day}_v04.cdf")

    def minutes(c, name):
        return (cdflib.cdfepoch.to_datetime(c.varget(name)) - DAY0) / np.timedelta64(60, "s")

    def positive(x):
        x = np.asarray(x, float)
        return np.where((x > 0) & (x < 1e20), x, np.nan)

    b = np.asarray(mag.varget("psp_fld_l2_mag_RTN_1min"), float)
    b[np.abs(b) > 1e20] = np.nan
    v = np.asarray(spi.varget("VEL_RTN_SUN"), float)[:, 0]
    for key, t, x in (
        ("B", minutes(mag, "epoch_mag_RTN_1min"), np.linalg.norm(b, axis=1)),
        ("ne", minutes(qtn, "Epoch"), positive(qtn.varget("electron_density"))),
        ("vr", minutes(spi, "Epoch"), np.where(np.abs(v) < 2000, v, np.nan)),
        ("r", minutes(spi, "Epoch"), positive(spi.varget("SUN_DIST")) / RSUN),
    ):
        parts[key][0].append(t)
        parts[key][1].append(x)

s = {k: binned(np.concatenate(t), np.concatenate(x)) for k, (t, x) in parts.items()}
MA = s["vr"] / (s["B"] * 1e-9 / np.sqrt(MU0 * s["ne"] * 1e6 * MP) / 1e3)

ok_all = True
for name, a, b, r_a, r_b, pub in (("I2", 7 * 60 + 18, 7 * 60 + 52, 16.0, 16.0, 0.49),
                                  ("I3", 23 * 60 + 40, 1440 + 84, 17.7, 18.0, 0.88)):
    x = MA[a:b + 1]
    x = x[np.isfinite(x)]
    med = np.median(x)
    d0, d1 = np.nanmedian(s["r"][a - 2:a + 3]), np.nanmedian(s["r"][b - 2:b + 3])
    c1 = abs(med - pub) <= 0.1 * pub
    c2 = abs(d0 - r_a) <= 0.1 and abs(d1 - r_b) <= 0.1
    ok_all &= c1 and c2
    print(f"{name}: median M_A {med:.3f} (published {pub}), {len(x)} of {b - a + 1} minutes, "
          f"{100 * np.mean(x < 1):.0f} % below 1; distance {d0:.2f} to {d1:.2f} (published {r_a} to {r_b})")
    print(f"    median: {'pass' if c1 else 'FAIL'} ({100 * (med / pub - 1):+.0f} %)   distance: {'pass' if c2 else 'FAIL'}")
print("VERDICT:", "pass" if ok_all else "FAIL")
```

```text
I2: median M_A 0.520 (published 0.49), 35 of 35 minutes, 97 % below 1; distance 16.01 to 16.00 (published 16.0 to 16.0)
    median: pass (+6 %)   distance: pass
I3: median M_A 0.916 (published 0.88), 105 of 105 minutes, 90 % below 1; distance 17.70 to 18.08 (published 17.7 to 18.0)
    median: pass (+4 %)   distance: pass
VERDICT: pass
```

## start_diagnostic.py

```python
"""Post hoc, written after criterion 2 failed: how well defined is the start of interval I1?

Run next to first_light.py (reuses its data and definitions). It changes no verdict.
"""
import contextlib
import io
from pathlib import Path

import numpy as np

src = (Path(__file__).resolve().parent / "first_light.py").read_text().split("# ---- figure ----")[0]
ns = {"__file__": str(Path(__file__).resolve().parent / "first_light.py")}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(src, "first_light.py", "exec"), ns)
MA, T0, hhmm = ns["MA"], ns["T0"], ns["hhmm"]

x = MA[9 * 60 + 1:T0]
x = x[np.isfinite(x)]
print(f"09:01-09:33: median M_A {np.median(x):.3f}, 16-84 % {np.percentile(x, 16):.2f}-{np.percentile(x, 84):.2f}, "
      f"{100 * np.mean(x < 1):.0f} % of {len(x)} minutes below 1")


def longest(below):
    best, i = (0, 0), 0
    while i < 1440:
        if below[i]:
            j = i
            while j < 1440 and below[j]:
                j += 1
            if j - i > best[1] - best[0]:
                best = (i, j)
            i = j
        else:
            i += 1
    return best


# M_A scales as sqrt(n_e): a density wrong by f moves the threshold to 1/sqrt(f)
for f in (0.87, 0.94, 1.00, 1.06, 1.13):
    run = np.nan_to_num(ns["run"] * np.sqrt(f), nan=99.0)
    a, b = longest(run < 1)
    print(f"density x {f:.2f}: longest sub-Alfvenic run {hhmm(a)} to {hhmm(b)}")
```

```text
09:01-09:33: median M_A 0.925, 16-84 % 0.85-0.99, 84 % of 32 minutes below 1
density x 0.87: longest sub-Alfvenic run 09:01 to 15:23
density x 0.94: longest sub-Alfvenic run 09:01 to 15:23
density x 1.00: longest sub-Alfvenic run 09:01 to 14:47
density x 1.06: longest sub-Alfvenic run 09:01 to 14:45
density x 1.13: longest sub-Alfvenic run 09:14 to 14:43
```

## density_uncertainty.py

```python
"""What uncertainty does the quasi-thermal-noise product itself quote for n_e in interval I1?"""
from pathlib import Path

import cdflib
import numpy as np

path = Path(__file__).resolve().parent / "data" / "psp_fld_l3_sqtn_rfs_v3v4_20210428_v2.0.cdf"
c = cdflib.CDF(str(path))
info = c.cdf_info()
print("variables:", list(info.zVariables) + list(info.rVariables))
t = cdflib.cdfepoch.to_datetime(c.varget("Epoch"))
w = (t >= np.datetime64("2021-04-28T09:33")) & (t <= np.datetime64("2021-04-28T14:42"))
ne = np.asarray(c.varget("electron_density"), float)[w]
for name in ("electron_density_delta", "electron_density_uncertainty"):
    if name in list(info.zVariables) + list(info.rVariables):
        d = np.asarray(c.varget(name), float)[w]
        d = d.reshape(len(ne), -1)
        ok = (ne > 0) & np.all((d > -1e20) & (d < 1e20), axis=1)
        rel = np.abs(d[ok]) / ne[ok, None]
        print(name, "shape", d.shape, "median relative size per column:", np.round(np.median(rel, axis=0), 3))
        print(" attributes:", {k: v for k, v in c.varattsget(name).items() if k in ("CATDESC", "VAR_NOTES", "UNITS")})
```

```text
variables: ['Epoch', 'electron_density', 'electron_core_temperature', 'electron_density_delta']
electron_density_delta shape (5293, 2) median relative size per column: [0.11  0.113]
 attributes: {'CATDESC': 'Uncertainty of electron density', 'UNITS': 'm^-3', 'VAR_NOTES': 'electron_density - electron_density_delta[0] < electron_density < electron_density + electron_density_delta[1]'}
```

## Time

From an empty folder with an empty uv cache: environment 4 s, download and analysis 46 s, total 50 s, on a machine heavily loaded by other work (load average 29 to 40).

## Bench checks behind the pack's menu

Save this section's Python block as `work/first-light/bench_smoke.py`, alongside the first-light data and outputs. With the containment settings above still exported, run these commands from the bench root. These install commands are copied from the recorded pack, not newly executed.

```sh
uv venv env/py --python 3.12
uv pip install --python env/py/bin/python "sunpy[net,timeseries,map]==8.0.1" aiapy==0.12.1 cdflib==1.3.16 numpy==2.5.5 matplotlib==3.11.2 certifi==2026.11.20
env/py/bin/python work/first-light/bench_smoke.py
```

Pinned bench from the pack (`env/py`), run from a separate folder.

```text
aiapy==0.12.1 aioftp==0.28.3 aiohappyeyeballs==2.7.1 aiohttp==3.14.5 aiosignal==1.4.0 astropy==8.0.3
astropy-healpix==2.0.1 astropy-iers-data==0.2026.11.30.0.36.9 attrs==26.1.0 beautifulsoup4==4.15.0
cdflib==1.3.16 certifi==2026.11.20 charset-normalizer==3.5.3 click==8.5.1 cloudpickle==3.1.3
contourpy==1.4.0 cycler==0.12.1 dask==2026.11.0 dask-image==2026.5.0 donfig==0.8.1.post1 drms==0.9.1
fonttools==4.69.1 frozenlist==1.8.0 fsspec==2026.9.0 google-crc32c==1.9.0 h5netcdf==1.8.3
h5py==3.16.0 idna==3.20 imageio==2.38.2 isodate==0.7.2 kiwisolver==1.5.1 locket==1.0.0 lxml==6.2.1
matplotlib==3.11.2 mpl-animators==1.2.4 msgspec==0.23.0 multidict==7.2.1 numcodecs==0.17.1
numpy==2.5.5 packaging==26.4 pandas==3.1.2 parfive==2.3.1 partd==1.4.2 pillow==13.0.0 pims==0.7
platformdirs==4.14.9 propcache==0.5.4 pyavm==0.9.10 pyerfa==2.0.1.5 pyparsing==3.3.3
python-dateutil==4.0.0 pyyaml==6.0.4 reproject==0.21.0 requests==2.34.2 requests-file==3.0.1
requests-toolbelt==1.0.0 scipy==1.18.1 slicerator==1.1.0 soupsieve==4.1.4 sunpy==8.0.1
tifffile==2026.11.26 toolz==1.2.0 tqdm==4.70.1 typing-extensions==4.16.0 tzdata==2026.6
urllib3==2.8.0 yarl==1.25.1 zarr==3.4.2 zeep==4.3.3
```

```python
"""One real call per solar bench tool and archive. Each block reports or fails on its own."""
import hashlib
import traceback
import urllib.request
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SMOKE = HERE / "smoke"
SMOKE.mkdir(exist_ok=True)


def block(name):
    def run(f):
        print(f"== {name}", flush=True)
        try:
            f()
        except Exception:
            print("FAILED:", traceback.format_exc().strip().splitlines()[-1])
    return run


@block("SunPy Fido: GOES XRS science data, 6 September 2017")
def goes():
    from sunpy.net import Fido, attrs as a
    from sunpy.timeseries import TimeSeries
    q = Fido.search(a.Time("2017-09-06 11:00", "2017-09-06 13:00"), a.Instrument("XRS"),
                    a.goes.SatelliteNumber(15), a.Resolution("avg1m"))
    print(q)
    files = Fido.fetch(q, path=str(SMOKE))
    ts = TimeSeries(files).truncate("2017-09-06 11:00", "2017-09-06 13:00")
    df = ts.to_dataframe()
    i = df["xrsb"].idxmax()
    print(f"GOES-15 1-min XRS-B peak {df['xrsb'].max():.3e} W/m2 at {i}")


@block("HEK: flare records for 6 September 2017")
def hek():
    from sunpy.net import Fido, attrs as a
    r = Fido.search(a.Time("2017-09-06 11:00", "2017-09-06 13:00"), a.hek.EventType("FL"),
                    a.hek.FL.GOESCls > "M1.0", a.hek.OBS.Observatory == "GOES")["hek"]
    for row in r:
        print(str(row["event_starttime"]), row["fl_goescls"], row["ar_noaanum"], row["hpc_x"], row["hpc_y"])


@block("SunPy + JPL Horizons: Parker Solar Probe distance")
def horizons():
    from sunpy.coordinates import get_horizons_coord
    c = get_horizons_coord("Parker Solar Probe", "2021-04-28T09:33:00")
    print(f"distance {c.radius.to_value('km') / 6.95e5:.2f} solar radii (published 19.8), "
          f"Stonyhurst lon {c.lon.deg:.1f} lat {c.lat.deg:.1f}")


@block("SILSO monthly V2: cycle 19 maximum with the 13-month smoother")
def silso():
    path = SMOKE / "SN_m_tot_V2.0.txt"
    urllib.request.urlretrieve("https://www.sidc.be/SILSO/DATA/SN_m_tot_V2.0.txt", path)
    x = np.loadtxt(path, usecols=(0, 1, 2, 3))
    s = np.convolve(x[:, 3], np.r_[0.5, np.ones(11), 0.5] / 12, mode="valid")
    ym = x[6:-6, 0] * 12 + x[6:-6, 1]
    sel = (ym >= 1954 * 12 + 4) & (ym <= 1964 * 12 + 10)
    i = np.flatnonzero(sel)[s[sel].argmax()]
    print(f"maximum {int(x[i + 6, 0])}-{int(x[i + 6, 1]):02d}: {s[i]:.1f}; sha256 {hashlib.sha256(path.read_bytes()).hexdigest()[:16]}")


@block("VSO: one SDO/AIA 171 level-1 image")
def aia():
    import astropy.units as u
    import sunpy.map
    from sunpy.net import Fido, attrs as a
    q = Fido.search(a.Time("2017-09-06 12:00:00", "2017-09-06 12:00:12"), a.Instrument("AIA"),
                    a.Wavelength(171 * u.angstrom))
    print("records:", len(q[0]))
    files = Fido.fetch(q[0][:1], path=str(SMOKE))
    m = sunpy.map.Map(files[0])
    print(f"{m.instrument} {m.wavelength} {m.data.shape} exposure {m.exposure_time:.3f} level {m.meta.get('lvl_num')}")
    import aiapy
    from aiapy.calibrate import update_pointing  # noqa: F401  (needs a pointing table)
    print("aiapy", aiapy.__version__, "imported")


@block("CDAW LASCO CME catalogue, September 2017")
def lasco():
    url = "https://cdaw.gsfc.nasa.gov/CME_list/UNIVERSAL_ver2/2017_09/univ2017_09.html"
    page = urllib.request.urlopen(url, timeout=120).read().decode("latin-1")
    print(len(page), "bytes;", "2017/09/06" in page, "(contains 2017/09/06)")


@block("CDAWeb through Fido: OMNI one-hour data")
def omni():
    from sunpy.net import Fido, attrs as a
    q = Fido.search(a.Time("2017-09-07", "2017-09-09"), a.cdaweb.Dataset("OMNI2_H0_MRG1HR"))
    files = Fido.fetch(q, path=str(SMOKE))
    import cdflib
    c = cdflib.CDF(files[0])
    info = c.cdf_info()
    names = list(info.zVariables) + list(info.rVariables)
    key = [n for n in names if n.upper().startswith("DST")]
    print(len(files), "file(s);", len(names), "variables; Dst variable:", key)
    dst = np.asarray(c.varget(key[0]), float)
    t = cdflib.cdfepoch.to_datetime(c.varget("Epoch"))
    sel = (t >= np.datetime64("2017-09-07")) & (t < np.datetime64("2017-09-10"))
    i = np.flatnonzero(sel)[dst[sel].argmin()]
    print(f"minimum hourly Dst 7-9 September 2017: {dst[i]:.0f} nT at {t[i]}")
```

```text
== SunPy Fido: GOES XRS science data, 6 September 2017
Results from 1 Provider:
1 Results from the XRSClient:
Source: <8: https://umbra.nascom.nasa.gov/goes/fits
8-15: https://www.ncei.noaa.gov/data/goes-space-environment-monitor/access/science/
16-17: https://data.ngdc.noaa.gov/platforms/solar-space-observing-satellites/goes/
       Start Time               End Time        Instrument  Physobs   Source Provider Resolution SatelliteNumber filename_res
----------------------- ----------------------- ---------- ---------- ------ -------- ---------- --------------- ------------
2017-09-06 00:00:00.000 2017-09-06 23:59:59.999        XRS irradiance   GOES     NOAA      avg1m              15         xrsf
GOES-15 1-min XRS-B peak 1.337e-03 W/m2 at 2017-09-06 12:02:00
== HEK: flare records for 6 September 2017
2017-09-06 11:53:00.000 X9.3 12673 515.086002 -231.89449199999999
== SunPy + JPL Horizons: Parker Solar Probe distance
2026-12-04 01:31:29 - sunpy - INFO: Obtained JPL Horizons location for Parker Solar Probe (spacecraft) (-96)
INFO: Obtained JPL Horizons location for Parker Solar Probe (spacecraft) (-96) [sunpy.coordinates.ephemeris]
distance 19.79 solar radii (published 19.8), Stonyhurst lon -130.4 lat -0.9
== SILSO monthly V2: cycle 19 maximum with the 13-month smoother
maximum 1958-03: 285.0; sha256 e57cfe33c3a63c68
== VSO: one SDO/AIA 171 level-1 image
records: 1
AIA 3 171.0 Angstrom (4096, 4096) exposure 2.000 s level 1.0
aiapy 0.12.1 imported
== CDAW LASCO CME catalogue, September 2017
129703 bytes; True (contains 2017/09/06)
== CDAWeb through Fido: OMNI one-hour data
1 file(s); 58 variables; Dst variable: ['DST']
minimum hourly Dst 7-9 September 2017: -148 nT at 2017-09-08T01:00:00.000000000
```

About the flare numbers: the NCEI science-quality GOES-15 one-minute peak, 1.337e-3 W/m², is on the true-irradiance scale. The event record in HEK lists X9.3. NOAA's GOES-R XRS documentation (https://data.ngdc.noaa.gov/platforms/solar-space-observing-satellites/goes/goes16/l2/docs/GOES-R_XRS_L2_Data_Users_Guide.pdf) says operational data before GOES-16 carried a 0.7 scaling factor in the long channel; 0.7 × 1.337e-3 = 9.36e-4.

## Second-agent review, 2026-12-04

Published values independently opened on 2026-12-04: https://journals.aps.org/prl/pdf/10.1103/PhysRevLett.127.255101, printed page 255101-3, Table I, I1: 2021-04-28 09:33 to 14:42, 19.8 to 18.4 R☉, median M_A 0.79. The other two rows give I2 median 0.49 and I3 median 0.88. Printed page 255101-2 defines R☉ = 6.95 × 10^5 km and states that SPC and SPAN ion radial velocities agree within a few km/s during this period.

The median, endpoint distances, failed interval, density-shift diagnostics and other-interval results trace to the output above. Start offset = 09:01 - 09:33 = -32 minutes; end offset = +5 minutes. Page minutes = ceil(50 / 60) = 1, for the primary first-light run only, excluding later diagnostics, other intervals and the larger menu bench. The 28 MB download size is stated but not byte-logged.

The SPC-to-SPAN-i substitution remains a method change and the boundary mismatch is unresolved. The code rejects extreme SPAN-i velocities but does not apply recorded SPAN-i quality flags; a writer must inspect those flags and the product's caveats. The rework Bench probe below now verifies electron_density's own UNITS as cm^-3, supporting its conversion to SI. The uncertainty field separately reports m^-3; that metadata difference is retained without altering the calculation.

All listed package pins occur in the recorded environments. All source, bench and data URLs were opened. The plot was inspected: 1200 × 672 pixels, 130,774 bytes. The original review had not executed its SunPy and Astropy containment setup; the rework Bench probe and Containment replay below now record an executed bench-local setup and unchanged inventories in the four watched home trees. Whole-mission and multi-year requests still need agreed resource budgets.


## Bench probe

Date: 2026-12-04. Save the probe under `rework/solar/bench_probe.py` and the driver under `rework/run_job.py`, relative to the bench root. It uses the public CDF file retained by the original first-light script under `cold/solar/work/first-light/data/`. The SunPy/aiapy fixture is a synthetic 16 by 16 AIA map with one supplied spike; it proves the functions run without claiming calibrated real-data photometry.

```sh
/usr/bin/python3 rework/run_job.py probe solar
```

The driver calls `uv run --managed-python --script bench_probe.py`. Its SunPy configuration is created before imports, and all named cache/config paths are inside the bench. The home inventory compares mtimes, sizes and directory membership in the four named trees; it does not monitor the whole home directory. Full inventories are retained under `rework/solar/`.

### bench_probe.py

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = ["sunpy[net,timeseries,map]==8.0.1", "aiapy==0.12.1", "cdflib==1.3.16", "numpy==2.5.5", "matplotlib==3.11.2", "astropy==8.0.3", "certifi==2026.11.20"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
import io
from importlib.metadata import version
import os
from pathlib import Path
import ssl
ROOT = Path(__file__).resolve().parents[2]
import certifi
os.environ["SSL_CERT_FILE"] = certifi.where()
ssl.create_default_context(cafile=certifi.where())
print("certifi", version("certifi"), "CA bundle loaded")
import numpy as np
print("numpy", np.__version__, "mean", np.mean([1, 2, 3]))
import astropy
import astropy.units as u
from astropy.coordinates import SkyCoord
print("astropy", astropy.__version__, "one solar radius km", u.R_sun.to(u.km))
import cdflib
path = ROOT / "cold/solar/work/first-light/data/psp_fld_l3_sqtn_rfs_v3v4_20210428_v2.0.cdf"
cdf = cdflib.CDF(path)
density = cdf.varget("electron_density")
attrs = cdf.varattsget("electron_density")
print("cdflib", version("cdflib"), "electron density samples", len(density))
print("electron_density metadata", {k: attrs[k] for k in ("UNITS", "CATDESC") if k in attrs})
print("electron_density_delta UNITS", cdf.varattsget("electron_density_delta").get("UNITS"))
import sunpy
import sunpy.map
from sunpy.coordinates import frames
from sunpy.map.mapbase import PixelPair
data = np.ones((16, 16))
center = SkyCoord(0 * u.arcsec, 0 * u.arcsec, frame=frames.Helioprojective, observer="earth", obstime="2017-09-06T12:00:00")
header = sunpy.map.make_fitswcs_header(data, center, scale=[0.6, 0.6] * u.arcsec / u.pixel, instrument="AIA", telescope="SDO/AIA", wavelength=171 * u.angstrom)
header.update({"lvl_num": 1.0, "nspikes": 1})
smap = sunpy.map.Map(data, header)
print("sunpy", version("sunpy"), "synthetic AIA map", type(smap).__name__, smap.data.shape, smap.wavelength)
import aiapy
from aiapy.calibrate import respike
coords = PixelPair(np.array([2]) * u.pixel, np.array([3]) * u.pixel)
restored = respike(smap, spikes=(coords, np.array([42.])))
assert restored.data[3, 2] == 42
print("aiapy", version("aiapy"), "synthetic respike pixel", restored.data[3, 2], "level", restored.meta["lvl_num"])
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, ax = plt.subplots()
ax.plot([0, 1], [0, 1])
buf = io.BytesIO()
fig.savefig(buf, format="png")
plt.close(fig)
print("matplotlib", matplotlib.__version__, "rendered PNG bytes", len(buf.getvalue()))
print("SunPy working directory", Path(sunpy.config.get('general', 'working_dir')).relative_to(ROOT))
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
date 2026-12-04T10:40:02.571838+00:00
cwd rework/solar
command uv run --managed-python --script bench_probe.py
UV_CACHE_DIR bench/uv-cache
UV_PYTHON_INSTALL_DIR bench/uv-python
ASTROPY_CACHE_DIR rework/solar/env/cache/astropy
ASTROPY_CONFIG_DIR rework/solar/env/config/astropy
XDG_CACHE_HOME rework/solar/env/cache/xdg
XDG_CONFIG_HOME rework/solar/env/config/xdg
XDG_DATA_HOME rework/solar/env/share
MPLCONFIGDIR rework/solar/env/matplotlib
TMPDIR rework/solar/env/tmp
SUNPY_CONFIGDIR rework/solar/env/sunpy
SUNPY_DOWNLOADDIR rework/solar/work/sunpy/data
NUMBA_CACHE_DIR rework/solar/env/numba
HOME BEFORE
~/.astropy absent
~/.cache/astropy mtime=2026-12-04T09:14:22.213960+00:00 entries=12 inventory_sha256=eb6a330e341e3d35d9c3f6cd2240a17c6db8b3f437caa7d8cf73963ec1e634d4
~/sunpy mtime=2026-12-04T08:39:46.009657+00:00 entries=3 inventory_sha256=9434ea14aa86179cffbdd66710d7b5c64c39995c9b55afef426bba9e32ae11dc
~/.sunpy absent
certifi 2026.11.20 CA bundle loaded
numpy 2.5.5 mean 2.0
astropy 8.0.3 one solar radius km 695700.0
cdflib 1.3.16 electron density samples 24368
electron_density metadata {'UNITS': 'cm^-3', 'CATDESC': 'Electron number density'}
electron_density_delta UNITS m^-3
sunpy 8.0.1 synthetic AIA map AIAMap (16, 16) 171.0 Angstrom
aiapy 0.12.1 synthetic respike pixel 42.0 level 0.5
matplotlib 3.11.2 rendered PNG bytes 17771
SunPy working directory rework/solar/work/sunpy
BENCH PROBE PASS

exit=0 elapsed_seconds=4.490
HOME AFTER
~/.astropy absent
~/.cache/astropy mtime=2026-12-04T09:14:22.213960+00:00 entries=12 inventory_sha256=eb6a330e341e3d35d9c3f6cd2240a17c6db8b3f437caa7d8cf73963ec1e634d4
~/sunpy mtime=2026-12-04T08:39:46.009657+00:00 entries=3 inventory_sha256=9434ea14aa86179cffbdd66710d7b5c64c39995c9b55afef426bba9e32ae11dc
~/.sunpy absent
home_changes []
```

The input variable `electron_density` explicitly reports `UNITS: cm^-3`, supporting the original script's multiplication by 10^6 when converting density to SI. `electron_density_delta` separately reports `m^-3`; that inconsistent metadata is retained, not used to alter the first result. No SPAN-i quality treatment, smoothing, density, speed or threshold was changed. The first-light outcome remains partial.

### Kept probe fixture error

The first attempt passed the CDF metadata call but used unsupported keyword arguments to `MetaDict.update`. Changing that fixture call to `update({...})` allowed the synthetic SunPy/aiapy tests to run; no first-light code changed. This script ran as `bench_probe.py` under the same driver command:

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = ["sunpy[net,timeseries,map]==8.0.1", "aiapy==0.12.1", "cdflib==1.3.16", "numpy==2.5.5", "matplotlib==3.11.2", "astropy==8.0.3", "certifi==2026.11.20"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
import io
from importlib.metadata import version
import os
from pathlib import Path
import ssl
ROOT = Path(__file__).resolve().parents[2]
import certifi
os.environ["SSL_CERT_FILE"] = certifi.where()
ssl.create_default_context(cafile=certifi.where())
print("certifi", version("certifi"), "CA bundle loaded")
import numpy as np
print("numpy", np.__version__, "mean", np.mean([1, 2, 3]))
import astropy
import astropy.units as u
from astropy.coordinates import SkyCoord
print("astropy", astropy.__version__, "one solar radius km", u.R_sun.to(u.km))
import cdflib
path = ROOT / "cold/solar/work/first-light/data/psp_fld_l3_sqtn_rfs_v3v4_20210428_v2.0.cdf"
cdf = cdflib.CDF(path)
density = cdf.varget("electron_density")
attrs = cdf.varattsget("electron_density")
print("cdflib", version("cdflib"), "electron density samples", len(density))
print("electron_density metadata", {k: attrs[k] for k in ("UNITS", "CATDESC") if k in attrs})
print("electron_density_delta UNITS", cdf.varattsget("electron_density_delta").get("UNITS"))
import sunpy
import sunpy.map
from sunpy.coordinates import frames
from sunpy.map.mapbase import PixelPair
data = np.ones((16, 16))
center = SkyCoord(0 * u.arcsec, 0 * u.arcsec, frame=frames.Helioprojective, observer="earth", obstime="2017-09-06T12:00:00")
header = sunpy.map.make_fitswcs_header(data, center, scale=[0.6, 0.6] * u.arcsec / u.pixel, instrument="AIA", telescope="SDO/AIA", wavelength=171 * u.angstrom)
header.update(lvl_num=1.0, nspikes=1)
smap = sunpy.map.Map(data, header)
print("sunpy", version("sunpy"), "synthetic AIA map", type(smap).__name__, smap.data.shape, smap.wavelength)
import aiapy
from aiapy.calibrate import respike
coords = PixelPair(np.array([2]) * u.pixel, np.array([3]) * u.pixel)
restored = respike(smap, spikes=(coords, np.array([42.])))
assert restored.data[3, 2] == 42
print("aiapy", version("aiapy"), "synthetic respike pixel", restored.data[3, 2], "level", restored.meta["lvl_num"])
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, ax = plt.subplots()
ax.plot([0, 1], [0, 1])
buf = io.BytesIO()
fig.savefig(buf, format="png")
plt.close(fig)
print("matplotlib", matplotlib.__version__, "rendered PNG bytes", len(buf.getvalue()))
print("SunPy working directory", Path(sunpy.config.get('general', 'working_dir')).relative_to(ROOT))
print("BENCH PROBE PASS")
```

```text
date 2026-12-04T10:37:39.714301+00:00
cwd rework/solar
command uv run --managed-python --script bench_probe.py
UV_CACHE_DIR bench/uv-cache
UV_PYTHON_INSTALL_DIR bench/uv-python
ASTROPY_CACHE_DIR rework/solar/env/cache/astropy
ASTROPY_CONFIG_DIR rework/solar/env/config/astropy
XDG_CACHE_HOME rework/solar/env/cache/xdg
XDG_CONFIG_HOME rework/solar/env/config/xdg
XDG_DATA_HOME rework/solar/env/share
MPLCONFIGDIR rework/solar/env/matplotlib
TMPDIR rework/solar/env/tmp
SUNPY_CONFIGDIR rework/solar/env/sunpy
SUNPY_DOWNLOADDIR rework/solar/work/sunpy/data
NUMBA_CACHE_DIR rework/solar/env/numba
HOME BEFORE
~/.astropy absent
~/.cache/astropy mtime=2026-12-04T09:14:22.213960+00:00 entries=12 inventory_sha256=eb6a330e341e3d35d9c3f6cd2240a17c6db8b3f437caa7d8cf73963ec1e634d4
~/sunpy mtime=2026-12-04T08:39:46.009657+00:00 entries=3 inventory_sha256=9434ea14aa86179cffbdd66710d7b5c64c39995c9b55afef426bba9e32ae11dc
~/.sunpy absent
Installed 69 packages in 643ms
Matplotlib is building the font cache; this may take a moment.
certifi 2026.11.20 CA bundle loaded
numpy 2.5.5 mean 2.0
astropy 8.0.3 one solar radius km 695700.0
cdflib 1.3.16 electron density samples 24368
electron_density metadata {'UNITS': 'cm^-3', 'CATDESC': 'Electron number density'}
electron_density_delta UNITS m^-3
Traceback (most recent call last):
  File "rework/solar/bench_probe.py", line 38, in <module>
    header.update(lvl_num=1.0, nspikes=1)
TypeError: MetaDict.update() got an unexpected keyword argument 'lvl_num'

exit=1 elapsed_seconds=92.428
HOME AFTER
~/.astropy absent
~/.cache/astropy mtime=2026-12-04T09:14:22.213960+00:00 entries=12 inventory_sha256=eb6a330e341e3d35d9c3f6cd2240a17c6db8b3f437caa7d8cf73963ec1e634d4
~/sunpy mtime=2026-12-04T08:39:46.009657+00:00 entries=3 inventory_sha256=9434ea14aa86179cffbdd66710d7b5c64c39995c9b55afef426bba9e32ae11dc
~/.sunpy absent
home_changes []
```

## Containment replay, 2026-12-04

Command from the bench root, using the complete `run_job.py` driver recorded in Bench probe:

```sh
/usr/bin/python3 rework/run_job.py first-light solar
```

This replays the original first-light scientific script already printed above, with existing downloads and the cache/config environment printed below. It changes no scientific code, settings or pass criterion. This is a warm replay, not a new empty-folder measurement.

```text
date 2026-12-04T10:46:42.545671+00:00
cwd cold/solar/work/first-light
command uv run --managed-python --script first_light.py
UV_CACHE_DIR bench/uv-cache
UV_PYTHON_INSTALL_DIR bench/uv-python
ASTROPY_CACHE_DIR rework/solar/env/cache/astropy
ASTROPY_CONFIG_DIR rework/solar/env/config/astropy
XDG_CACHE_HOME rework/solar/env/cache/xdg
XDG_CONFIG_HOME rework/solar/env/config/xdg
XDG_DATA_HOME rework/solar/env/share
MPLCONFIGDIR rework/solar/env/matplotlib
TMPDIR rework/solar/env/tmp
SUNPY_CONFIGDIR rework/solar/env/sunpy
SUNPY_DOWNLOADDIR rework/solar/work/sunpy/data
NUMBA_CACHE_DIR rework/solar/env/numba
HOME BEFORE
~/.astropy absent
~/.cache/astropy mtime=2026-12-04T09:14:22.213960+00:00 entries=12 inventory_sha256=eb6a330e341e3d35d9c3f6cd2240a17c6db8b3f437caa7d8cf73963ec1e634d4
~/sunpy mtime=2026-12-04T08:39:46.009657+00:00 entries=3 inventory_sha256=9434ea14aa86179cffbdd66710d7b5c64c39995c9b55afef426bba9e32ae11dc
~/.sunpy absent
Installed 13 packages in 161ms
SPC samples in the published interval: 40888, with general_flag = 0: 0
median M_A 09:33-14:42 = 0.809 (16-84 % 0.73-0.87, 310 minutes, 98 % below 1)   published 0.79
longest sub-Alfvenic run (10 min median): 09:01 to 14:47 UT   published 09:33 to 14:42
before, 08:00-09:33: median 0.97 (16-84 % 0.90-1.12), 58 % of minutes below 1
after,  14:47-16:00: median 1.10 (16-84 % 0.96-1.26), 34 % of minutes below 1
distance 19.79 to 18.43 solar radii   published 19.8 to 18.4
medians in I1: B = 321 nT, n_e = 266 cm^-3, v_r = 327 km/s, v_A = 418 km/s
criterion 1 median M_A : pass  (difference +0.019)
criterion 2 interval   : FAIL  (start -32 min, end +5 min)
criterion 3 distance   : pass

exit=0 elapsed_seconds=5.001
HOME AFTER
~/.astropy absent
~/.cache/astropy mtime=2026-12-04T09:14:22.213960+00:00 entries=12 inventory_sha256=eb6a330e341e3d35d9c3f6cd2240a17c6db8b3f437caa7d8cf73963ec1e634d4
~/sunpy mtime=2026-12-04T08:39:46.009657+00:00 entries=3 inventory_sha256=9434ea14aa86179cffbdd66710d7b5c64c39995c9b55afef426bba9e32ae11dc
~/.sunpy absent
home_changes []
```

All four watched home trees have identical before/after mtime/size inventories. No additions or modifications were observed there. Full inventories are retained as `rework/solar/first-light-home-before.json` and `first-light-home-after.json`; other home paths were not inventoried.

### What the displayed minutes cover

The page retains 1 minutes = ceil(50 / 60), from the original empty-folder environment build plus first result. It does not use this warm replay time and does not claim a cold build of the larger menu bench.

The warm replay reproduces median M_A 0.809, distances 19.79 to 18.43 solar radii and the 09:01 to 14:47 interval. The scientific interval criterion still fails even though the process exits zero. The overall outcome remains partial. SPAN-i quality treatment and the reason for the boundary difference were not investigated or changed.

## Retained download metadata, 2026-12-04

The previously unlogged download sizes were read from the retained files, without downloading or changing them. The NICER compressed event file is 7,237,934 bytes; the four primary solar CDF files total 28,061,248 bytes. The current run-folder size is also printed; no before-rework size was measured, so growth cannot be inferred from it.

```sh
/usr/bin/python3 rework/fixture_metadata.py
```

```python
"""Read retained download sizes and the current run-folder allocation; no scientific changes."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
high = ROOT / "cold/high-energy-run2/work/first-light/data"
for name in ("ni3020560101_0mpu7_cl.evt.gz", "ni3020560101.orb.gz"):
    path = high / name
    print(path.relative_to(ROOT), path.stat().st_size, "bytes")
solar = ROOT / "cold/solar/work/first-light/data"
total = 0
for name in (
    "psp_fld_l2_mag_rtn_1min_20210428_v02.cdf",
    "psp_fld_l3_sqtn_rfs_v3v4_20210428_v2.0.cdf",
    "psp_swp_spc_l3i_20210428_v02.cdf",
    "psp_swp_spi_sf00_l3_mom_20210428_v04.cdf",
):
    path = solar / name
    size = path.stat().st_size
    total += size
    print(path.relative_to(ROOT), size, "bytes")
print("solar primary downloads total", total, "bytes")
seen = set()
allocated = logical = files = 0
for path in ROOT.rglob("*"):
    st = path.lstat()
    if path.is_file() and not path.is_symlink():
        files += 1
        logical += st.st_size
        identity = (st.st_dev, st.st_ino)
        if identity not in seen:
            seen.add(identity)
            allocated += st.st_blocks * 512
print("run folder file entries", files)
print("run folder logical bytes including hard-link entries", logical)
print("run folder allocated bytes, hard links counted once", allocated)
print("run folder allocated GiB", round(allocated / 1024**3, 3))
```

```text
cold/high-energy-run2/work/first-light/data/ni3020560101_0mpu7_cl.evt.gz 7237934 bytes
cold/high-energy-run2/work/first-light/data/ni3020560101.orb.gz 31054 bytes
cold/solar/work/first-light/data/psp_fld_l2_mag_rtn_1min_20210428_v02.cdf 89973 bytes
cold/solar/work/first-light/data/psp_fld_l3_sqtn_rfs_v3v4_20210428_v2.0.cdf 370783 bytes
cold/solar/work/first-light/data/psp_swp_spc_l3i_20210428_v02.cdf 11617737 bytes
cold/solar/work/first-light/data/psp_swp_spi_sf00_l3_mom_20210428_v04.cdf 15982755 bytes
solar primary downloads total 28061248 bytes
run folder file entries 251350
run folder logical bytes including hard-link entries 9320695255
run folder allocated bytes, hard links counted once 9926754304
run folder allocated GiB 9.245
```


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
