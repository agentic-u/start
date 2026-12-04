# Receipt: astronomy / gravitational-waves, first light

Detector-frame chirp mass and matched-filter SNR of GW170817 from public strain.

- Run: 2026-12-04, macOS 26.2 arm64, uv 0.13.1, Python 3.12.15 (managed by uv).
- Verdict: **partial**. Chirp mass passes; the first network SNR was 28.54 against 32.4 ± 1.5. Both criteria pass numerically after changing the upper frequency cutoff from 2000 to 1600 Hz. The thresholds were unchanged, but this was a post-result analysis change. The script's recorded `VERDICT: pass` below describes only the revised calculation, not this review verdict.

## Published values

Abbott et al. 2019, PRX 9, 011001 (https://arxiv.org/abs/1805.11579): detector-frame chirp mass 1.1975 +0.0001 −0.0001 solar masses (Table II, low-spin prior), matched-filter SNR 32.4.

Data: GWOSC event files for GW170817 (https://gwosc.org/eventapi/json/GWTC-1-confident/GW170817/v3/), 4096 s at 4096 Hz for H1 and L1, and the noise-subtracted L1 file from https://dcc.ligo.org/public/0146/P1700349/001/. Event time GPS 1187008882.4.

## Pass criterion, stated before the first run

1. Best chirp mass within 0.0005 solar masses of 1.1975. The templates are non-spinning TaylorF2, so the window is wider than the paper's interval.
2. H1+L1 network SNR within 32.4 ± 1.5.

The comparison is looser than it looks: this is a two-detector grid search with a gated glitch, against a published value from a fuller analysis.

## The failed first run

Same script with the filter integrated to 2000 Hz: chirp mass 1.1973, H1 16.17, L1 23.52, network 28.54 (ungated L1 23.58). Criterion 2 failed.

Cause: the 4 kHz strain has an anti-alias roll-off near the Nyquist frequency. The measured noise there is far too low (amplitude spectral density 3.0e-23 at 1600 Hz against 2.35e-25 at 2000 Hz), which inflated the template normalisation: template SNR squared from 23 to 1600 Hz was 718.9, and from 1900 to 2000 Hz alone 246.5. The GWOSC data description (https://arxiv.org/abs/1912.11716) says the 4 kHz data are valid only up to about 1700 Hz. The upper limit was set to 1600 Hz. The thresholds were not changed. Cutting at 500, 1000 or 1500 Hz gave H1 peaks of 18.42, 18.66 and 18.64.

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

Put the script in `work/first-light/` and run `uv run first_light.py`. It downloads about 320 MB from GWOSC and the LIGO document server, resuming if the connection drops.

Resolved environment:

```text
astropy==8.0.3 astropy-iers-data==0.2026.11.30.0.36.9 certifi==2026.11.20 contourpy==1.4.0
cycler==0.12.1 fonttools==4.69.1 h5py==3.16.0 igwn-ligolw==2.2.0 igwn-segments==2.1.2
kiwisolver==1.5.1 lalsuite==8.0.2 lscsoft-glue==4.1.1 matplotlib==3.11.2 numpy==2.5.5
packaging==26.4 pillow==13.0.0 pyerfa==2.0.1.5 pyparsing==3.3.3 python-dateutil==4.0.0 pyyaml==6.0.4
scipy==1.18.1 tqdm==4.70.1 tzdata==2026.6
```

## first_light.py

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1", "matplotlib==3.11.2", "h5py==3.16.0",
#                 "lalsuite==8.0.2", "certifi==2026.11.20"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Matched filter for GW170817 on public GWOSC strain (H1 and L1).

Published values: Abbott et al. 2019, PRX 9, 011001 (arXiv:1805.11579):
detector-frame chirp mass 1.1975 +0.0001 -0.0001 Msun (Table II, low-spin prior,
PhenomPNRT), matched-filter SNR 32.4 (abstract).

Pass criterion, fixed before the first run:
  1. best chirp mass within 0.0005 Msun of 1.1975 (non-spinning TaylorF2 templates,
     so wider than the paper's 90 per cent interval),
  2. H1+L1 network SNR within 32.4 +/- 1.5.
Controls: the same filter on the ungated L1 data, on LIGO's noise-subtracted L1 file
(the input the paper's parameter estimation used), and the loudest H1+L1 peak of the
best template anywhere else in the segment.

History: the first run integrated to 2000 Hz, failed criterion 2 (H1+L1 = 28.5) and was
traced to the data, not the physics. GWOSC 4 kHz strain is valid only to about 1700 Hz
(arXiv:1912.11716); the anti-alias roll-off made the noise look vanishingly small near
2 kHz and inflated the template norm. FHIGH is now 1600 Hz. Thresholds are unchanged.
"""
import os
import shutil
import time
import urllib.request
from pathlib import Path

import certifi

os.environ.setdefault("SSL_CERT_FILE", certifi.where())   # some Python builds ship no CA bundle

import h5py
import lal
import lalsimulation as ls
import numpy as np
from scipy.signal import welch
from scipy.signal.windows import tukey

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
DATA.mkdir(exist_ok=True)
BASE = "https://gwosc.org/eventapi/json/GWTC-1-confident/GW170817/v3/"
FILE = {d: f"{d[0]}-{d}_GWOSC_4KHZ_R1-1187006835-4096.hdf5" for d in ("H1", "L1")}
GPS_EVENT = 1187008882.4                 # GWOSC event record
FS, DUR, FLOW, FHIGH = 4096, 512, 23.0, 1600.0
N, DF = FS * DUR, 1.0 / DUR
CLEAN = "L-L1_LOSC_CLN_4_V1-1187007040-2048.hdf5"
CLEAN_URL = "https://dcc.ligo.org/public/0146/P1700349/001/" + CLEAN


def fetch(url, path, attempts=40):
    """Download with resume: these files are 60-130 MB and the connection can drop."""
    part = path.with_name(path.name + ".part")
    for _ in range(attempts):
        have = part.stat().st_size if part.exists() else 0
        req = urllib.request.Request(url, headers={"Range": f"bytes={have}-"} if have else {})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                resumed = r.status == 206
                total = int(r.headers["Content-Length"]) + (have if resumed else 0)
                with open(part, "ab" if resumed else "wb") as f:
                    shutil.copyfileobj(r, f, 1 << 20)
            if part.stat().st_size >= total:
                part.rename(path)
                print(f"downloaded {path.name}: {path.stat().st_size / 1e6:.0f} MB", flush=True)
                return
        except OSError as e:
            print(f"{path.name}: {e}; resuming", flush=True)
            time.sleep(5)
    raise SystemExit(f"could not download {url}")


def load(det):
    name = CLEAN if det == "L1clean" else FILE[det]
    path = DATA / name
    if not path.exists():
        fetch(CLEAN_URL if det == "L1clean" else BASE + name, path)
    with h5py.File(path) as f:
        x = f["strain/Strain"][:]
        t0 = float(f["meta/GPSstart"][()])
    assert np.isfinite(x).all(), f"{det}: gaps in file"
    return x, t0


def prepare(x, t0, gate_at=None):
    """PSD from the whole file (median Welch), 512 s analysis segment."""
    f, p = welch(x, fs=FS, window="hann", nperseg=16 * FS, noverlap=8 * FS, average="median")
    start = int(round((GPS_EVENT - 384 - t0) * FS))
    seg = x[start:start + N].copy()
    tstart = t0 + start / FS
    if gate_at is not None:                       # inverse Tukey gate over the glitch
        t = tstart + np.arange(N) / FS - gate_at
        gate = np.ones(N)
        gate[np.abs(t) <= 0.1] = 0.0
        ramp = (np.abs(t) > 0.1) & (np.abs(t) < 0.6)
        gate[ramp] = 0.5 * (1 - np.cos(np.pi * (np.abs(t[ramp]) - 0.1) / 0.5))
        seg *= gate
    seg *= tukey(N, 8.0 / DUR)
    freqs = np.arange(N // 2 + 1) * DF
    psd = np.interp(freqs, f, p)
    band = (freqs >= FLOW) & (freqs <= FHIGH)
    return np.fft.rfft(seg) / FS, psd, band, tstart


def template(mc, eta):
    mtot = mc / eta ** 0.6
    delta = np.sqrt(max(1 - 4 * eta, 0.0))
    m1, m2 = 0.5 * mtot * (1 + delta), 0.5 * mtot * (1 - delta)
    hp, _ = ls.SimInspiralChooseFDWaveform(
        m1 * lal.MSUN_SI, m2 * lal.MSUN_SI, 0, 0, 0, 0, 0, 0,
        40e6 * lal.PC_SI, 0.0, 0.0, 0.0, 0.0, 0.0,
        DF, FLOW, FHIGH, FLOW, None, ls.TaylorF2)
    h = np.zeros(N // 2 + 1, complex)
    n = min(len(hp.data.data), len(h))
    h[:n] = hp.data.data[:n]
    return h


def snr_series(d, h, psd, band):
    sigma2 = 4 * DF * np.sum(np.abs(h[band]) ** 2 / psd[band])
    buf = np.zeros(N, complex)
    idx = np.where(band)[0]
    buf[idx] = d[idx] * np.conj(h[idx]) / psd[idx]
    return np.abs(np.fft.ifft(buf)) * 4 * DF * N / np.sqrt(sigma2)


raw = {d: load(d) for d in ("H1", "L1")}

# locate the L1 glitch: largest excursion of the 30-1000 Hz whitened data within 5 s of the event
d, psd, band, tstart = prepare(*raw["L1"])
white = np.fft.irfft(np.where((np.arange(N // 2 + 1) * DF > 30) & (np.arange(N // 2 + 1) * DF < 1000),
                              d * FS / np.sqrt(psd * FS / 2), 0), N)
tt = tstart + np.arange(N) / FS
near = np.abs(tt - GPS_EVENT) < 5
glitch = tt[near][np.argmax(np.abs(white[near]))]
print(f"L1 glitch peak at GPS {glitch:.4f} ({glitch - GPS_EVENT:+.3f} s from the event time), "
      f"{np.abs(white[near]).max():.0f} sigma")

data = {"H1": prepare(*raw["H1"]), "L1": prepare(*raw["L1"], gate_at=glitch)}
data_nogate = prepare(*raw["L1"])


def window(tstart, half=0.1):
    i0 = int((GPS_EVENT - half - tstart) * FS)
    return slice(i0, i0 + int(2 * half * FS))


def network(rh, rl, sl):
    """Largest quadrature sum with H1-L1 arrival times within the 10 ms light travel time."""
    h, l = rh[sl], rl[sl]
    lag = int(0.010 * FS)
    best = (0, 0, 0)
    ih = int(np.argmax(h))
    il = int(np.argmax(l))
    for i in (ih, il):
        lo, hi = max(i - lag, 0), i + lag + 1
        if i == ih:
            j = lo + int(np.argmax(l[lo:hi]))
            v = (np.hypot(h[i], l[j]), i, j)
        else:
            j = lo + int(np.argmax(h[lo:hi]))
            v = (np.hypot(h[j], l[i]), j, i)
        best = max(best, v)
    return best


mcs = np.round(np.arange(1.1955, 1.19951, 0.0001), 4)
etas = [0.250, 0.249, 0.248, 0.246, 0.244, 0.240, 0.235, 0.225, 0.210]
grid = np.zeros((len(etas), len(mcs)))
best = None
for a, eta in enumerate(etas):
    for b, mc in enumerate(mcs):
        h = template(mc, eta)
        rh = snr_series(data["H1"][0], h, data["H1"][1], data["H1"][2])
        rl = snr_series(data["L1"][0], h, data["L1"][1], data["L1"][2])
        net, ih, il = network(rh, rl, window(data["H1"][3]))
        grid[a, b] = net
        if best is None or net > best["net"]:
            sl = window(data["H1"][3])
            best = dict(net=net, mc=mc, eta=eta, h1=rh[sl][ih], l1=rl[sl][il],
                        th=data["H1"][3] + (sl.start + ih) / FS, tl=data["L1"][3] + (sl.start + il) / FS,
                        rh=rh, rl=rl)
    print(f"eta {eta:.3f}: best {grid[a].max():.2f} at Mc {mcs[grid[a].argmax()]:.4f}", flush=True)

print(f"\nbest template: Mc(det) = {best['mc']:.4f} Msun, eta = {best['eta']:.3f}")
print(f"SNR H1 = {best['h1']:.2f}   L1 = {best['l1']:.2f}   H1+L1 = {best['net']:.2f}")
print(f"arrival: H1 GPS {best['th']:.4f}, L1 GPS {best['tl']:.4f}, H1-L1 = {1000 * (best['th'] - best['tl']):+.1f} ms")
# chirp-mass range within Delta(ln L) = 0.5 of the maximum, maximised over eta
prof = (grid ** 2).max(axis=0) / 2
inside = mcs[prof >= prof.max() - 0.5]
print(f"templates within delta lnL 0.5 of the peak: Mc {inside.min():.4f} to {inside.max():.4f}")

h = template(best["mc"], best["eta"])
l1_nogate = snr_series(data_nogate[0], h, data_nogate[1], data_nogate[2])[window(data_nogate[3])].max()
print(f"control, L1 without the gate: SNR = {l1_nogate:.2f}")
clean = prepare(*load("L1clean"))
rc = snr_series(clean[0], h, clean[1], clean[2])
l1_clean = rc[window(clean[3])].max()
net_clean = network(best["rh"], rc, window(data["H1"][3]))[0] if abs(clean[3] - data["H1"][3]) < 0.5 / FS else float("nan")
print(f"control, LIGO noise-subtracted L1: SNR = {l1_clean:.2f}, H1+L1 = {net_clean:.2f}")
t = data["H1"][3] + np.arange(N) / FS
off = (np.abs(t - GPS_EVENT) > 4) & (t > data["H1"][3] + 16) & (t < data["H1"][3] + DUR - 16)
quad = np.hypot(best["rh"], best["rl"])
print(f"control, loudest same-sample H1+L1 value more than 4 s from the event: {quad[off].max():.2f}")

c1 = abs(best["mc"] - 1.1975) <= 0.0005
c2 = abs(best["net"] - 32.4) <= 1.5
print(f"criterion 1 chirp mass : {'pass' if c1 else 'FAIL'}  (difference {best['mc'] - 1.1975:+.4f} Msun)")
print(f"criterion 2 SNR        : {'pass' if c2 else 'FAIL'}  (difference {best['net'] - 32.4:+.2f})")
print("VERDICT:", "pass" if (c1 and c2) else "FAIL")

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
fig, (ax, bx) = plt.subplots(1, 2, gridspec_kw={"width_ratios": [1.2, 1]})
rel = t - best["th"]
z = np.abs(rel) < 0.06
ax.plot(1000 * rel[z], best["rl"][z], color=GREY, label=f"L1 (gated): {best['l1']:.1f}")
ax.plot(1000 * rel[z], best["rh"][z], color=NAVY, label=f"H1: {best['h1']:.1f}")
ax.axhline(32.4, color=GOLD, lw=2, label="published network SNR 32.4")
ax.plot([0], [best["net"]], "o", color=NAVY, ms=8, label=f"this run, H1+L1: {best['net']:.1f}")
ax.set_ylim(0, 46)
ax.set_xlabel("time from H1 peak (ms)")
ax.set_ylabel("matched-filter SNR")
ax.legend(frameon=False, fontsize=11, loc="upper left")
bx.axvspan(1.1974, 1.1976, color=GOLD, alpha=0.35, lw=0)
bx.axvline(1.1975, color=GOLD, lw=2, label="published 1.1975 ± 0.0001")
bx.plot(mcs, np.sqrt(2 * prof), "o-", color=NAVY, ms=3, label=f"this run, best {best['mc']:.4f}")
bx.set_xlabel("detector-frame chirp mass ($M_\\odot$)")
bx.set_ylabel("H1+L1 SNR, maximised over η")
bx.set_ylim(0, 46)
bx.set_xticks([1.196, 1.197, 1.198, 1.199])
bx.legend(frameon=False, fontsize=11, loc="upper left")
fig.suptitle("GW170817 matched filter on GWOSC strain, TaylorF2 from 23 Hz", fontsize=15)
fig.tight_layout()
fig.savefig(HERE / "gravitational-waves.png")
```

## Output

```text
start 2026-12-04T09:15:11Z
load at start: 40.22 33.42 29.80
uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
macOS 26.2 arm64
== environment built in 9 s
Python 3.12.15
downloaded H-H1_GWOSC_4KHZ_R1-1187006835-4096.hdf5: 129 MB
downloaded L-L1_GWOSC_4KHZ_R1-1187006835-4096.hdf5: 130 MB
L1 glitch peak at GPS 1187008881.3884 (-1.012 s from the event time), 138 sigma
eta 0.250: best 31.20 at Mc 1.1976
eta 0.249: best 31.14 at Mc 1.1976
eta 0.248: best 31.27 at Mc 1.1975
eta 0.246: best 31.33 at Mc 1.1975
eta 0.244: best 31.31 at Mc 1.1974
eta 0.240: best 30.59 at Mc 1.1972
eta 0.235: best 29.06 at Mc 1.1970
eta 0.225: best 26.74 at Mc 1.1966
eta 0.210: best 24.26 at Mc 1.1956
best template: Mc(det) = 1.1975 Msun, eta = 0.246
SNR H1 = 18.65   L1 = 25.17   H1+L1 = 31.33
arrival: H1 GPS 1187008882.4468, L1 GPS 1187008882.4431, H1-L1 = +3.7 ms
templates within delta lnL 0.5 of the peak: Mc 1.1974 to 1.1975
control, L1 without the gate: SNR = 24.71
downloaded L-L1_LOSC_CLN_4_V1-1187007040-2048.hdf5: 62 MB
control, LIGO noise-subtracted L1: SNR = 27.35, H1+L1 = 33.10
control, loudest same-sample H1+L1 value more than 4 s from the event: 5.53
criterion 1 chirp mass : pass  (difference +0.0000 Msun)
criterion 2 SNR        : pass  (difference -1.07)
VERDICT: pass
== script finished in 207 s, exit status 0
== empty folder to result: 216 s
load at end: 49.87 46.97 36.86
end 2026-12-04T09:18:47Z
```

## Time

From an empty folder with an empty uv cache: environment 9 s, download and search 207 s, total 216 s, on a machine heavily loaded by other work (load average 40 to 50). On a slow connection the download dominates.

## Bench checks behind the pack's menu

Save this section's Python block as `work/first-light/bench_smoke.py`, alongside the first-light data and outputs. With the containment settings above still exported, run these commands from the bench root. These install commands are copied from the recorded pack, not newly executed.

```sh
uv venv env/py --python 3.12
uv pip install --python env/py/bin/python lalsuite==8.0.2 gwosc==0.8.3 gwpy==4.1.0 pycbc==2.12.1 bilby==2.8.3 dynesty==3.1.0 h5py==3.16.0 matplotlib==3.11.2 certifi==2026.11.20
env/py/bin/python work/first-light/bench_smoke.py
```

Pinned bench from the pack (`env/py`), run from a separate folder holding a copy of the first light's `data/`. PyCBC holds NumPy at 2.3.5 in this environment; the first light above runs on 2.5.5. The Bilby block is a straight-line toy that shows the sampler runs. It is not an astrophysical result, and its sampled numbers move slightly from run to run. Event counts from the GWOSC API grow with new releases.

```text
astropy==8.0.3 astropy-iers-data==0.2026.11.30.0.36.9 attrs==26.1.0 beautifulsoup4==4.15.0
bilby==2.8.3 bilby-cython==0.6.0 certifi==2026.11.20 cffi==2.1.1 charset-normalizer==3.5.3
click==8.5.1 contourpy==1.4.0 corner==2.3.0 cryptography==51.0.0 cycler==0.12.1 cython==3.3.2
dateparser==1.5.1 dill==0.4.1 dqsegdb2==1.3.1 dynesty==3.1.0 emcee==3.1.6 fonttools==4.69.1
gwdatafind==2.1.1 gwosc==0.8.3 gwpy==4.1.0 h5py==3.16.0 idna==3.20 igwn-auth-utils==1.4.0
igwn-ligolw==2.2.0 igwn-segments==2.1.2 jinja2==3.1.6 kiwisolver==1.5.1 lalsuite==8.0.2
ligotimegps==2.1.0 lscsoft-glue==4.1.1 mako==1.4.3 markupsafe==3.0.4 matplotlib==3.11.2
mpld3==0.5.12 numpy==2.3.5 packaging==26.4 pandas==3.1.2 pegasus-wms-api==5.1.3
pegasus-wms-common==5.1.3 pillow==13.0.0 pycbc==2.12.1 pycparser==3.12 pyerfa==2.0.1.5 pyjwt==2.15.1
pykerr==0.2.0 pyparsing==3.3.3 python-dateutil==4.0.0 pytz==2026.6 pyyaml==6.0.4 regex==2026.12.2
requests==2.34.2 safe-netrc==1.0.1 scipy==1.18.1 scitokens==1.9.7 setuptools==84.2.1
soupsieve==4.1.4 tenacity==9.2.1 tqdm==4.70.1 typing-extensions==4.16.0 tzdata==2026.6
tzlocal==5.4.5 urllib3==2.8.0
```

```python
"""One real call per gravitational-wave bench tool and archive. Each block reports or fails on its own."""
import json
import os
import sys
import traceback
import urllib.request
from pathlib import Path

import certifi

os.environ.setdefault("SSL_CERT_FILE", certifi.where())

import h5py
import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
SMOKE = HERE / "smoke"
SMOKE.mkdir(exist_ok=True)
GPS_EVENT, FS = 1187008882.4, 4096


def block(name):
    def run(f):
        if sys.argv[1:] and f.__name__ not in sys.argv[1:]:
            return
        print(f"== {name}", flush=True)
        try:
            f()
        except Exception:
            print("FAILED:", traceback.format_exc().strip().splitlines()[-1])
    return run


def load(name):
    with h5py.File(DATA / name) as f:
        return f["strain/Strain"][:], float(f["meta/GPSstart"][()])


@block("gwosc client: event record for GW170817")
def client():
    import gwosc
    from gwosc.datasets import event_gps
    from gwosc.locate import get_event_urls
    print("gwosc", gwosc.__version__, "GPS", event_gps("GW170817"))
    u = get_event_urls("GW170817", detector="V1", sample_rate=4096, duration=4096, format="hdf5")
    print("V1 file:", u)


@block("GWOSC event API: every event in the cumulative GWTC release")
def gwtc():
    d = json.load(urllib.request.urlopen("https://gwosc.org/eventapi/json/GWTC/", timeout=180))["events"]
    latest = {}
    for v in d.values():
        n = v["commonName"]
        if n not in latest or v["version"] > latest[n]["version"]:
            latest[n] = v
    m = np.array([v["mass_2_source"] for v in latest.values() if v.get("mass_2_source") is not None])
    cats = sorted({v["catalog.shortName"] for v in latest.values()})
    print(f"{len(latest)} named events; {len(m)} with secondary mass; {np.sum(m < 3)} with m2 < 3 Msun")
    print("catalogues:", cats)


@block("PyCBC: independent matched filter on the same H1 segment")
def pycbc_check():
    import pycbc
    from pycbc.filter import matched_filter
    from pycbc.psd import interpolate, welch
    from pycbc.types import TimeSeries
    from pycbc.waveform import get_fd_waveform
    x, t0 = load("H-H1_GWOSC_4KHZ_R1-1187006835-4096.hdf5")
    start = int(round((GPS_EVENT - 384 - t0) * FS))
    full = TimeSeries(x, delta_t=1.0 / FS)
    seg = TimeSeries(x[start:start + 512 * FS].copy(), delta_t=1.0 / FS)
    from scipy.signal.windows import tukey
    seg *= TimeSeries(tukey(len(seg), 8.0 / 512), delta_t=1.0 / FS)
    psd = interpolate(welch(full, seg_len=16 * FS, seg_stride=8 * FS, avg_method="median"), 1.0 / 512)
    mc, eta = 1.1975, 0.246
    mtot = mc / eta ** 0.6
    d = np.sqrt(1 - 4 * eta)
    hp, _ = get_fd_waveform(approximant="TaylorF2", mass1=0.5 * mtot * (1 + d), mass2=0.5 * mtot * (1 - d),
                            delta_f=1.0 / 512, f_lower=23.0, f_final=1600.0)
    hp.resize(len(psd))
    snr = abs(matched_filter(hp, seg, psd=psd, low_frequency_cutoff=23.0, high_frequency_cutoff=1600.0))
    t = t0 + start / FS + np.arange(len(snr)) / FS
    near = np.abs(t - GPS_EVENT) < 0.1
    v = snr.numpy()[near]
    print(f"pycbc {pycbc.__version__}: H1 peak SNR {v.max():.2f} at GPS {t[near][v.argmax()]:.4f} (first-light script: 18.65)")


@block("GWpy: Q transform of L1 around the glitch")
def qscan():
    import gwpy
    from gwpy.timeseries import TimeSeries
    x, t0 = load("L-L1_GWOSC_4KHZ_R1-1187006835-4096.hdf5")
    s = TimeSeries(x, t0=t0, sample_rate=FS).crop(GPS_EVENT - 66, GPS_EVENT + 62)
    q = s.q_transform(outseg=(GPS_EVENT - 3, GPS_EVENT), frange=(20, 1200), qrange=(4, 64))
    i, j = np.unravel_index(np.argmax(q.value), q.shape)
    print(f"gwpy {gwpy.__version__}: loudest tile at GPS {q.times.value[i]:.3f} ({q.times.value[i] - GPS_EVENT:+.3f} s), "
          f"{q.frequencies.value[j]:.0f} Hz, normalised energy {q.value[i, j]:.0f}")


@block("Bilby with dynesty: sampler runs (toy Gaussian, not an astrophysical result)")
def sampler():
    import bilby
    import dynesty

    x = np.linspace(0, 1, 200)
    y = 0.7 + 1.5 * x + np.random.default_rng(1).normal(0.0, 0.5, x.size)
    like = bilby.likelihood.GaussianLikelihood(x, y, lambda x, a, b: a + b * x, sigma=0.5)
    priors = {"a": bilby.core.prior.Uniform(-5, 5, "a"), "b": bilby.core.prior.Uniform(-5, 5, "b")}
    r = bilby.run_sampler(likelihood=like, priors=priors, sampler="dynesty", nlive=250, sample="rwalk",
                          outdir=str(SMOKE / "bilby"), label="line", seed=1)
    fit = np.polyfit(x, y, 1)
    print(f"bilby {bilby.__version__}, dynesty {dynesty.__version__}: b = {r.posterior['b'].mean():.3f} +/- "
          f"{r.posterior['b'].std():.3f} (least squares {fit[0]:.3f})")
```

```text
== gwosc client: event record for GW170817
gwosc 0.8.3 GPS 1187008882.4
V1 file: ['https://gwosc.org/eventapi/json/GWTC-1-confident/GW170817/v3/V-V1_GWOSC_4KHZ_R1-1187006835-4096.hdf5']
== GWOSC event API: every event in the cumulative GWTC release
391 named events; 282 with secondary mass; 9 with m2 < 3 Msun
catalogues: ['GWTC-1-confident', 'GWTC-2.1-confident', 'GWTC-3-confident', 'GWTC-4.1', 'GWTC-5.0']
== PyCBC: independent matched filter on the same H1 segment
pycbc 2.12.1: H1 peak SNR 18.65 at GPS 1187008882.4468 (first-light script: 18.65)
== GWpy: Q transform of L1 around the glitch
gwpy 4.1.0: loudest tile at GPS 1187008881.383 (-1.017 s), 24 Hz, normalised energy 306421
== Bilby with dynesty: sampler runs (toy Gaussian, not an astrophysical result)
nsamples: 650
ln_noise_evidence:    nan
ln_evidence: -138.748 +/-  0.205
ln_bayes_factor:    nan +/-  0.205
bilby 2.8.3, dynesty 3.1.0: b = 1.466 +/- 0.126 (least squares 1.473)
```

## Second-agent review, 2026-12-04

Published values independently opened on 2026-12-04: https://arxiv.org/pdf/1805.11579, page 8, Table II, low-spin PhenomPNRT detector-frame chirp mass 1.1975 (+0.0001, -0.0001) M☉; page 1, introduction, matched-filter SNR 32.4. The mass interval is a 90 percent credible interval, not a one-sigma error. The GWOSC data paper, https://arxiv.org/html/1912.11716, section 3, explicitly limits 4 kHz data to about 1700 Hz because of anti-alias roll-off.

The original saved run1.log and revised run.log were both read in this review. They corroborate 28.54 versus 31.33, and show the chirp-mass criterion passing in both runs. The current script sets FHIGH = 1600; the receipt records 2000 in the first run. There is no preserved original script here establishing a complete before/after diff or proving that thresholds were unchanged. The revised log also adds the noise-subtracted control. The evidence supports a post-result frequency-band change, hence partial under rule B, even though the revised numerical tests pass.

All computed first-light values trace to the recorded output or the failed-run log; page minutes = ceil(216 / 60) = 4. This timing measures the revised cold run, not the combined failed-and-revised investigation. All listed package pins occur in the recorded environments. Full-catalogue filtering and hundreds of injections need a runtime/download budget; no full batch was qualified.

All source, bench and data URLs were opened, including a bounded range of the binary strain link. The plot was inspected: 1200 × 672 pixels, 104,466 bytes. No scientific scripts were rerun.


## Bench probe

Date: 2026-12-04. Every package named in the current Bench is pinned and called below. This is a tool qualification probe, not parameter estimation of GW170817. It uses the H1 file retained from the original first-light script under `cold/gravitational-waves/work/first-light/data/`. Save this probe under `rework/gravitational-waves/bench_probe.py` and the driver under `rework/run_job.py`, relative to the bench root.

```sh
/usr/bin/python3 rework/run_job.py probe gravitational-waves
```

The driver calls `uv run --managed-python --script bench_probe.py`. It creates cache directories before imports and prints relative paths. The home inventories compare mtimes, sizes and directory membership in the four named trees; they do not establish that no other home path changed. Full before/after inventories are retained under `rework/gravitational-waves/`.

### bench_probe.py

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = ["numpy==2.3.5", "scipy==1.18.1", "astropy==8.0.3", "lalsuite==8.0.2", "gwosc==0.8.3", "gwpy==4.1.0", "pycbc==2.12.1", "bilby==2.8.3", "dynesty==3.1.0", "h5py==3.16.0", "matplotlib==3.11.2", "certifi==2026.11.20"]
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
import scipy
from scipy.signal import welch
f, p = welch(np.sin(2 * np.pi * np.arange(4096) * 40 / 1024), fs=1024)
print("scipy", scipy.__version__, "Welch peak Hz", f[p.argmax()])
import astropy
import astropy.units as u
print("astropy", astropy.__version__, "one solar mass kg", u.M_sun.to(u.kg))
import h5py
with h5py.File(ROOT / "cold/gravitational-waves/work/first-light/data/H-H1_GWOSC_4KHZ_R1-1187006835-4096.hdf5") as hdul:
    print("h5py", version("h5py"), "H1 strain samples", hdul["strain/Strain"].shape[0])
import lal
import lalsimulation as ls
hp, hc = ls.SimInspiralChooseFDWaveform(1.4 * lal.MSUN_SI, 1.4 * lal.MSUN_SI, 0, 0, 0, 0, 0, 0, 40e6 * lal.PC_SI, 0, 0, 0, 0, 0, 0.25, 30, 512, 30, None, ls.TaylorF2)
print("lalsuite", version("lalsuite"), "TaylorF2 frequency samples", len(hp.data.data))
import gwosc
from gwosc.datasets import event_gps
print("gwosc", version("gwosc"), "GW170817 GPS", event_gps("GW170817"))
import gwpy
from gwpy.timeseries import TimeSeries
series = TimeSeries(np.sin(2 * np.pi * np.arange(4096) * 40 / 1024), sample_rate=1024)
asd = series.asd(fftlength=1)
print("gwpy", version("gwpy"), "synthetic ASD peak Hz", asd.frequencies[asd.argmax()].value)
import pycbc
from pycbc.waveform import get_fd_waveform
from pycbc.filter import matched_filter
from pycbc.types import FrequencySeries
template, _ = get_fd_waveform(approximant="TaylorF2", mass1=1.4, mass2=1.4, delta_f=0.25, f_lower=30, f_final=512)
data = template.to_timeseries()
psd = FrequencySeries(np.ones(len(template)), delta_f=0.25)
snr = abs(matched_filter(template, data, psd=psd, low_frequency_cutoff=30, high_frequency_cutoff=500))
assert np.isfinite(snr.numpy()).all()
print("pycbc", version("pycbc"), "synthetic self-filter peak", float(snr.max()))
import bilby
like = bilby.likelihood.GaussianLikelihood(np.arange(5), 1 + 2 * np.arange(5), lambda x, a, b: a + b * x, sigma=1)
print("bilby", version("bilby"), "Gaussian log likelihood", like.log_likelihood(parameters={"a": 1, "b": 2}))
import dynesty
sampler = dynesty.NestedSampler(lambda x: -0.5 * x[0]**2, lambda u: 10 * (u - 0.5), ndim=1, nlive=30, rstate=np.random.default_rng(1))
sampler.run_nested(maxiter=500, dlogz=0.5, print_progress=False)
print("dynesty", version("dynesty"), "toy posterior samples", len(sampler.results.samples), "logZ", sampler.results.logz[-1])
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, ax = plt.subplots()
ax.plot([0, 1], [0, 1])
buf = io.BytesIO()
fig.savefig(buf, format="png")
plt.close(fig)
print("matplotlib", matplotlib.__version__, "rendered PNG bytes", len(buf.getvalue()))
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
date 2026-12-04T10:39:39.174979+00:00
cwd rework/gravitational-waves
command uv run --managed-python --script bench_probe.py
UV_CACHE_DIR bench/uv-cache
UV_PYTHON_INSTALL_DIR bench/uv-python
ASTROPY_CACHE_DIR rework/gravitational-waves/env/cache/astropy
ASTROPY_CONFIG_DIR rework/gravitational-waves/env/config/astropy
XDG_CACHE_HOME rework/gravitational-waves/env/cache/xdg
XDG_CONFIG_HOME rework/gravitational-waves/env/config/xdg
XDG_DATA_HOME rework/gravitational-waves/env/share
MPLCONFIGDIR rework/gravitational-waves/env/matplotlib
TMPDIR rework/gravitational-waves/env/tmp
SUNPY_CONFIGDIR rework/gravitational-waves/env/sunpy
SUNPY_DOWNLOADDIR rework/gravitational-waves/work/sunpy/data
NUMBA_CACHE_DIR rework/gravitational-waves/env/numba
HOME BEFORE
~/.astropy absent
~/.cache/astropy mtime=2026-12-04T09:14:22.213960+00:00 entries=12 inventory_sha256=eb6a330e341e3d35d9c3f6cd2240a17c6db8b3f437caa7d8cf73963ec1e634d4
~/sunpy mtime=2026-12-04T08:39:46.009657+00:00 entries=3 inventory_sha256=9434ea14aa86179cffbdd66710d7b5c64c39995c9b55afef426bba9e32ae11dc
~/.sunpy absent
bench/uv-cache/environments-v2/bench-probe-f0f1968ed6885b60/lib/python3.12/site-packages/bilby/core/likelihood.py:113: FutureWarning: Parameter attribute queried for <class 'bilby.core.likelihood.GaussianLikelihood'>. This is deprecated behaviour  and will be removed in Bilby version 3. See https://bilby-dev.github.io/bilby/parameters for more details.
  warnings.warn(msg, FutureWarning)
certifi 2026.11.20 CA bundle loaded
numpy 2.3.5 mean 2.0
scipy 1.18.1 Welch peak Hz 40.0
astropy 8.0.3 one solar mass kg 1.988409870698051e+30
h5py 3.16.0 H1 strain samples 16777216
lalsuite 8.0.2 TaylorF2 frequency samples 2049
gwosc 0.8.3 GW170817 GPS 1187008882.4
gwpy 4.1.0 synthetic ASD peak Hz 40.0
pycbc 2.12.1 synthetic self-filter peak 1.636609422911163e-20
bilby 2.8.3 Gaussian log likelihood -4.594692666023363
dynesty 3.1.0 toy posterior samples 104 logZ -1.4862861752042567
matplotlib 3.11.2 rendered PNG bytes 19450
BENCH PROBE PASS

exit=0 elapsed_seconds=6.230
HOME AFTER
~/.astropy absent
~/.cache/astropy mtime=2026-12-04T09:14:22.213960+00:00 entries=12 inventory_sha256=eb6a330e341e3d35d9c3f6cd2240a17c6db8b3f437caa7d8cf73963ec1e634d4
~/sunpy mtime=2026-12-04T08:39:46.009657+00:00 entries=3 inventory_sha256=9434ea14aa86179cffbdd66710d7b5c64c39995c9b55afef426bba9e32ae11dc
~/.sunpy absent
home_changes []
```

### Kept limited toy run

The first probe called the same tools but stopped the one-dimensional dynesty toy at 60 iterations before its stopping criterion. It was a sampler smoke test, not a qualified posterior. The second run let that toy reach `dlogz=0.5` within 500 iterations and passed parameters directly to the Bilby likelihood. No first-light method, criterion or outcome changed. Both source and output are kept:

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = ["numpy==2.3.5", "scipy==1.18.1", "astropy==8.0.3", "lalsuite==8.0.2", "gwosc==0.8.3", "gwpy==4.1.0", "pycbc==2.12.1", "bilby==2.8.3", "dynesty==3.1.0", "h5py==3.16.0", "matplotlib==3.11.2", "certifi==2026.11.20"]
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
import scipy
from scipy.signal import welch
f, p = welch(np.sin(2 * np.pi * np.arange(4096) * 40 / 1024), fs=1024)
print("scipy", scipy.__version__, "Welch peak Hz", f[p.argmax()])
import astropy
import astropy.units as u
print("astropy", astropy.__version__, "one solar mass kg", u.M_sun.to(u.kg))
import h5py
with h5py.File(ROOT / "cold/gravitational-waves/work/first-light/data/H-H1_GWOSC_4KHZ_R1-1187006835-4096.hdf5") as hdul:
    print("h5py", version("h5py"), "H1 strain samples", hdul["strain/Strain"].shape[0])
import lal
import lalsimulation as ls
hp, hc = ls.SimInspiralChooseFDWaveform(1.4 * lal.MSUN_SI, 1.4 * lal.MSUN_SI, 0, 0, 0, 0, 0, 0, 40e6 * lal.PC_SI, 0, 0, 0, 0, 0, 0.25, 30, 512, 30, None, ls.TaylorF2)
print("lalsuite", version("lalsuite"), "TaylorF2 frequency samples", len(hp.data.data))
import gwosc
from gwosc.datasets import event_gps
print("gwosc", version("gwosc"), "GW170817 GPS", event_gps("GW170817"))
import gwpy
from gwpy.timeseries import TimeSeries
series = TimeSeries(np.sin(2 * np.pi * np.arange(4096) * 40 / 1024), sample_rate=1024)
asd = series.asd(fftlength=1)
print("gwpy", version("gwpy"), "synthetic ASD peak Hz", asd.frequencies[asd.argmax()].value)
import pycbc
from pycbc.waveform import get_fd_waveform
from pycbc.filter import matched_filter
from pycbc.types import FrequencySeries
template, _ = get_fd_waveform(approximant="TaylorF2", mass1=1.4, mass2=1.4, delta_f=0.25, f_lower=30, f_final=512)
data = template.to_timeseries()
psd = FrequencySeries(np.ones(len(template)), delta_f=0.25)
snr = abs(matched_filter(template, data, psd=psd, low_frequency_cutoff=30, high_frequency_cutoff=500))
assert np.isfinite(snr.numpy()).all()
print("pycbc", version("pycbc"), "synthetic self-filter peak", float(snr.max()))
import bilby
like = bilby.likelihood.GaussianLikelihood(np.arange(5), 1 + 2 * np.arange(5), lambda x, a, b: a + b * x, sigma=1)
like.parameters.update(a=1, b=2)
print("bilby", version("bilby"), "Gaussian log likelihood", like.log_likelihood())
import dynesty
sampler = dynesty.NestedSampler(lambda x: -0.5 * x[0]**2, lambda u: 10 * (u - 0.5), ndim=1, nlive=30, rstate=np.random.default_rng(1))
sampler.run_nested(maxiter=60, print_progress=False)
print("dynesty", version("dynesty"), "toy posterior samples", len(sampler.results.samples), "logZ", sampler.results.logz[-1])
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, ax = plt.subplots()
ax.plot([0, 1], [0, 1])
buf = io.BytesIO()
fig.savefig(buf, format="png")
plt.close(fig)
print("matplotlib", matplotlib.__version__, "rendered PNG bytes", len(buf.getvalue()))
print("BENCH PROBE PASS")
```

```text
date 2026-12-04T10:36:03.415491+00:00
cwd rework/gravitational-waves
command uv run --managed-python --script bench_probe.py
UV_CACHE_DIR bench/uv-cache
UV_PYTHON_INSTALL_DIR bench/uv-python
ASTROPY_CACHE_DIR rework/gravitational-waves/env/cache/astropy
ASTROPY_CONFIG_DIR rework/gravitational-waves/env/config/astropy
XDG_CACHE_HOME rework/gravitational-waves/env/cache/xdg
XDG_CONFIG_HOME rework/gravitational-waves/env/config/xdg
XDG_DATA_HOME rework/gravitational-waves/env/share
MPLCONFIGDIR rework/gravitational-waves/env/matplotlib
TMPDIR rework/gravitational-waves/env/tmp
SUNPY_CONFIGDIR rework/gravitational-waves/env/sunpy
SUNPY_DOWNLOADDIR rework/gravitational-waves/work/sunpy/data
NUMBA_CACHE_DIR rework/gravitational-waves/env/numba
HOME BEFORE
~/.astropy absent
~/.cache/astropy mtime=2026-12-04T09:14:22.213960+00:00 entries=12 inventory_sha256=eb6a330e341e3d35d9c3f6cd2240a17c6db8b3f437caa7d8cf73963ec1e634d4
~/sunpy mtime=2026-12-04T08:39:46.009657+00:00 entries=3 inventory_sha256=9434ea14aa86179cffbdd66710d7b5c64c39995c9b55afef426bba9e32ae11dc
~/.sunpy absent
Installed 66 packages in 994ms
Matplotlib is building the font cache; this may take a moment.
bench/uv-cache/environments-v2/bench-probe-f0f1968ed6885b60/lib/python3.12/site-packages/bilby/core/likelihood.py:113: FutureWarning: Parameter attribute queried for <class 'bilby.core.likelihood.GaussianLikelihood'>. This is deprecated behaviour  and will be removed in Bilby version 3. See https://bilby-dev.github.io/bilby/parameters for more details.
  warnings.warn(msg, FutureWarning)
bench/uv-cache/environments-v2/bench-probe-f0f1968ed6885b60/lib/python3.12/site-packages/bilby/core/likelihood.py:42: FutureWarning: No parameters provided in likelihood call, falling back to values stored in GaussianLikelihood(x=[0 1 2 3 4], y=[1 3 5 7 9], func=<lambda>, sigma=1). This is deprecated behaviour  and will be removed in Bilby version 3. See https://bilby-dev.github.io/bilby/parameters for more details.
  warnings.warn(msg, FutureWarning)
bench/uv-cache/environments-v2/bench-probe-f0f1968ed6885b60/lib/python3.12/site-packages/dynesty/sampler.py:1081: UserWarning: The sampling was stopped short due to maxiter/maxcall limit the delta(log(z)) criterion is not achieved; posterior may be poorly sampled
  warnings.warn('The sampling was stopped short due to'
certifi 2026.11.20 CA bundle loaded
numpy 2.3.5 mean 2.0
scipy 1.18.1 Welch peak Hz 40.0
astropy 8.0.3 one solar mass kg 1.988409870698051e+30
h5py 3.16.0 H1 strain samples 16777216
lalsuite 8.0.2 TaylorF2 frequency samples 2049
gwosc 0.8.3 GW170817 GPS 1187008882.4
gwpy 4.1.0 synthetic ASD peak Hz 40.0
pycbc 2.12.1 synthetic self-filter peak 1.636609422911163e-20
bilby 2.8.3 Gaussian log likelihood -4.594692666023363
dynesty 3.1.0 toy posterior samples 91 logZ -1.4904616053221176
matplotlib 3.11.2 rendered PNG bytes 19450
BENCH PROBE PASS

exit=0 elapsed_seconds=89.311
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
/usr/bin/python3 rework/run_job.py first-light gravitational-waves
```

This replays the original first-light scientific script already printed above, with existing downloads and the cache/config environment printed below. It changes no scientific code, settings or pass criterion. This is a warm replay, not a new empty-folder measurement.

```text
date 2026-12-04T10:44:25.396126+00:00
cwd cold/gravitational-waves/work/first-light
command uv run --managed-python --script first_light.py
UV_CACHE_DIR bench/uv-cache
UV_PYTHON_INSTALL_DIR bench/uv-python
ASTROPY_CACHE_DIR rework/gravitational-waves/env/cache/astropy
ASTROPY_CONFIG_DIR rework/gravitational-waves/env/config/astropy
XDG_CACHE_HOME rework/gravitational-waves/env/cache/xdg
XDG_CONFIG_HOME rework/gravitational-waves/env/config/xdg
XDG_DATA_HOME rework/gravitational-waves/env/share
MPLCONFIGDIR rework/gravitational-waves/env/matplotlib
TMPDIR rework/gravitational-waves/env/tmp
SUNPY_CONFIGDIR rework/gravitational-waves/env/sunpy
SUNPY_DOWNLOADDIR rework/gravitational-waves/work/sunpy/data
NUMBA_CACHE_DIR rework/gravitational-waves/env/numba
HOME BEFORE
~/.astropy absent
~/.cache/astropy mtime=2026-12-04T09:14:22.213960+00:00 entries=12 inventory_sha256=eb6a330e341e3d35d9c3f6cd2240a17c6db8b3f437caa7d8cf73963ec1e634d4
~/sunpy mtime=2026-12-04T08:39:46.009657+00:00 entries=3 inventory_sha256=9434ea14aa86179cffbdd66710d7b5c64c39995c9b55afef426bba9e32ae11dc
~/.sunpy absent
Installed 23 packages in 658ms
L1 glitch peak at GPS 1187008881.3884 (-1.012 s from the event time), 138 sigma
eta 0.250: best 31.20 at Mc 1.1976
eta 0.249: best 31.14 at Mc 1.1976
eta 0.248: best 31.27 at Mc 1.1975
eta 0.246: best 31.33 at Mc 1.1975
eta 0.244: best 31.31 at Mc 1.1974
eta 0.240: best 30.59 at Mc 1.1972
eta 0.235: best 29.06 at Mc 1.1970
eta 0.225: best 26.74 at Mc 1.1966
eta 0.210: best 24.26 at Mc 1.1956

best template: Mc(det) = 1.1975 Msun, eta = 0.246
SNR H1 = 18.65   L1 = 25.17   H1+L1 = 31.33
arrival: H1 GPS 1187008882.4468, L1 GPS 1187008882.4431, H1-L1 = +3.7 ms
templates within delta lnL 0.5 of the peak: Mc 1.1974 to 1.1975
control, L1 without the gate: SNR = 24.71
control, LIGO noise-subtracted L1: SNR = 27.35, H1+L1 = 33.10
control, loudest same-sample H1+L1 value more than 4 s from the event: 5.53
criterion 1 chirp mass : pass  (difference +0.0000 Msun)
criterion 2 SNR        : pass  (difference -1.07)
VERDICT: pass

exit=0 elapsed_seconds=91.099
HOME AFTER
~/.astropy absent
~/.cache/astropy mtime=2026-12-04T09:14:22.213960+00:00 entries=12 inventory_sha256=eb6a330e341e3d35d9c3f6cd2240a17c6db8b3f437caa7d8cf73963ec1e634d4
~/sunpy mtime=2026-12-04T08:39:46.009657+00:00 entries=3 inventory_sha256=9434ea14aa86179cffbdd66710d7b5c64c39995c9b55afef426bba9e32ae11dc
~/.sunpy absent
home_changes []
```

All four watched home trees have identical before/after mtime/size inventories. No additions or modifications were observed there. Full inventories are retained as `rework/gravitational-waves/first-light-home-before.json` and `first-light-home-after.json`; other home paths were not inventoried.

### What the displayed minutes cover

The page retains 4 minutes = ceil(216 / 60), from the original empty-folder environment build plus first result. It does not use this warm replay time and does not claim a cold build of the larger menu bench.

The warm replay reproduces detector-frame chirp mass 1.1975 M☉ and H1+L1 SNR 31.33. The overall outcome remains partial: a new numerical pass cannot erase the original failed SNR or the later frequency-cutoff change. No complete historical script diff was recovered by this rerun.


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
