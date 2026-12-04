# Receipt: astronomy / high-energy, first light

Spin period of the magnetar SGR 1935+2154 from the NICER observation of 28 April 2020.

- Run: 2026-12-04, macOS 26.2 arm64, uv 0.13.1, Python 3.12.15 (managed by uv).
- Verdict: **partial**. Two of three stated criteria pass (period and peak power). The burst-count criterion **fails**.

## Published values

Younes et al. 2020, ApJL 904, L21 (https://doi.org/10.3847/2041-8213/abc94c, https://arxiv.org/abs/2009.07886), section 4.1: largest Z²₁ = 24.5 at ν = 0.307946(2) Hz, P = 3.24732(2) s at MJD 58967.423047, from ObsID 3020560101 with bursts removed, the first good time interval excluded, 1.5 to 5 keV, searched from 3.236 to 3.249 s. The paper reports two bursts in each of intervals 2, 3 and 4 and none in the last, and an rms pulsed fraction of 8 ± 2 per cent.

Position used: RA 19:34:55.5978, Dec +21:53:47.7864, as listed in the McGill magnetar catalogue (http://www.physics.mcgill.ca/~pulsar/magnetar/TabO1.csv).

## Pass criterion, stated before the first run

1. Best period in the paper's search range within 3.24732 ± 0.00006 s.
2. Peak Z²₁ of at least 18.
3. The burst search finds bursts in intervals 2 to 4 and none in interval 5.

## Result against the criteria

1. P = 3.247317 ± 0.000018 s. Pass (differs by 0.000003 s).
2. Z²₁ = 23.2 (published 24.5). Pass.
3. Flagged groups per interval 4, 3, 2, 2 against the paper's 2, 2, 2, 0. **Fail.**

Diagnostic, defined after seeing criterion 3 failed: keeping only flagged groups whose chance count in the interval is below 1e-10 leaves exactly 2, 2, 2, 0. The other five have chance counts between 5e-2 and 1.5e-4. This shows where the disagreement sits. It does not turn the fail into a pass, and the threshold that reproduces the paper's count was chosen after seeing it. The paper's exact grouping of flagged bins into bursts could not be recovered from its text.

The period holds under all three burst treatments tried (3.247314 to 3.247319 s). Z²₁ moves from 18.9 (nothing removed) to 24.7 (only the strong groups removed).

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

Put the script in `work/first-light/` and run `uv run first_light.py`. It downloads a 7 MB event file and a 30 kB orbit file from HEASARC. PINT downloads the DE421 ephemeris and clock files on first use.

Resolved environment:

```text
astropy==8.0.3 astropy-iers-data==0.2026.11.30.0.36.9 certifi==2026.11.20 contourpy==1.4.0
corner==2.3.0 cycler==0.12.1 emcee==3.1.6 fonttools==4.69.1 jplephem==2.24 kiwisolver==1.5.1
loguru==0.8.0 matplotlib==3.11.2 nestle==0.2.1 numdifftools==0.11.2 numpy==2.5.5 packaging==26.4
pillow==13.0.0 pint-pulsar==1.1.8 pyerfa==2.0.1.5 pyparsing==3.3.3 python-dateutil==4.0.0
pyyaml==6.0.4 scipy==1.18.1 tzdata==2026.6 uncertainties==3.2.3
```

## first_light.py

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1", "matplotlib==3.11.2", "astropy==8.0.3",
#                 "pint-pulsar==1.1.8", "certifi==2026.11.20"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Spin period of SGR 1935+2154 from the first NICER observation of 28 April 2020.

Published value: Younes et al. 2020, ApJL 904, L21 (doi 10.3847/2041-8213/abc94c,
arXiv:2009.07886), section 4.1:
largest Z^2_1 = 24.5 at nu = 0.307946(2) Hz, P = 3.24732(2) s at MJD 58967.423047,
from ObsID 3020560101, bursts removed, first GTI excluded, 1.5-5 keV,
searched 3.236 s < P < 3.249 s.

Pass criterion, fixed before the first run:
  1. best period in the paper's search range within 3.24732 +/- 0.00006 s (3 sigma),
  2. peak Z^2_1 of at least 18 (the paper reports 24.5),
  3. burst search finds bursts in intervals 2-4 and none in interval 5
     (the paper reports two in each of 2, 3 and 4, none in the last).
"""
import gzip
import os
import shutil
import urllib.request
from pathlib import Path

import certifi

os.environ.setdefault("SSL_CERT_FILE", certifi.where())   # some Python builds ship no CA bundle

import numpy as np
from astropy.io import fits
from scipy.special import gammaln
from scipy.stats import poisson

import astropy.units as u
from pint.models import get_model
from pint.observatory.satellite_obs import get_satellite_observatory
from pint.event_toas import get_event_TOAs

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
DATA.mkdir(exist_ok=True)
BASE = "https://heasarc.gsfc.nasa.gov/FTP/nicer/data/obs/2020_04/3020560101/"
FILES = {
    "ni3020560101_0mpu7_cl.evt.gz": BASE + "xti/event_cl/ni3020560101_0mpu7_cl.evt.gz",
    "ni3020560101.orb.gz": BASE + "auxil/ni3020560101.orb.gz",
}
for name, url in FILES.items():
    if not (DATA / name).exists():
        urllib.request.urlretrieve(url, DATA / (name + ".part"))
        (DATA / (name + ".part")).rename(DATA / name)
    plain = DATA / name[:-3]
    if not plain.exists():
        with gzip.open(DATA / name) as src, open(plain, "wb") as dst:
            shutil.copyfileobj(src, dst)
EVT = DATA / "ni3020560101_0mpu7_cl.evt"
ORB = DATA / "ni3020560101.orb"

# Position: Israel et al. 2016, as listed in the McGill magnetar catalogue.
PAR = """PSR        SGR1935+2154
RAJ        19:34:55.5978
DECJ       21:53:47.7864
F0         0.307946
PEPOCH     58967.423047
POSEPOCH   58967.423047
EPHEM      DE421
UNITS      TDB
"""
(DATA / "sgr1935.par").write_text(PAR)

# ---- events and good time intervals ----
with fits.open(EVT) as f:
    ev = f["EVENTS"].data
    hdr = f["EVENTS"].header
    met = ev["TIME"].astype(float)
    pi = ev["PI"].astype(int)          # 1 PI channel = 10 eV
    gti = np.array([(a, b) for a, b in zip(f["GTI"].data["START"], f["GTI"].data["STOP"])])
    print("OBS_ID", hdr.get("OBS_ID"), "events", len(met), "TIMESYS", hdr.get("TIMESYS"))

# merge GTIs separated by less than 100 s into "uninterrupted intervals"
merged = [list(gti[0])]
for a, b in gti[1:]:
    if a - merged[-1][1] < 100.0:
        merged[-1][1] = b
    else:
        merged.append([a, b])
merged = [m for m in merged if m[1] - m[0] > 50.0]
print("intervals (s):", [round(b - a, 1) for a, b in merged])


def poisson_logpmf(n, lam):
    return n * np.log(lam) - lam - gammaln(n + 1)


def burst_bins(t, start, stop, resolutions=(0.004, 0.032, 0.128, 0.512), window=100.0):
    """Iterative Poisson search (Gavriil et al. 2004 as applied by Younes et al. 2020).
    Returns a list of (t0, t1) flagged bins in one interval."""
    flagged = []
    for w0 in np.arange(start, stop, window):
        w1 = min(w0 + window, stop)
        tw = t[(t >= w0) & (t < w1)]
        bad = []
        for dt in resolutions:
            nbin = int((w1 - w0) / dt)
            if nbin < 2:
                continue
            edges = w0 + dt * np.arange(nbin + 1)
            counts, _ = np.histogram(tw, edges)
            masked = np.zeros(nbin, bool)
            for b0, b1 in bad:                    # exclude bins flagged at finer resolution
                masked |= (edges[:-1] < b1) & (edges[1:] > b0)
            while True:
                good = ~masked
                if good.sum() == 0:
                    break
                lam = counts[good].mean()
                if lam <= 0:
                    break
                new = good & (counts > lam) & (poisson_logpmf(counts, lam) < np.log(0.01 / nbin))
                if not new.any():
                    break
                masked |= new
                bad += [(edges[i], edges[i + 1]) for i in np.where(new)[0]]
        flagged += bad
    return flagged


def group(bins, gap=0.5):
    """Join flagged bins separated by less than `gap` seconds into bursts."""
    out = []
    for a, b in sorted(bins):
        if out and a - out[-1][1] < gap:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


soft = (pi >= 100) & (pi < 1000)       # 1-10 keV for the burst search
tsoft = met[soft]
bursts, per_interval, strong = [], [], []
for k, (a, b) in enumerate(merged[1:], start=2):
    g = group(burst_bins(tsoft, a, b))
    per_interval.append(len(g))
    bursts += g
    print(f"interval {k}: {len(g)} flagged groups")
    for x, y in g:
        w0 = a + 100.0 * int((x - a) // 100.0)
        w1 = min(w0 + 100.0, b)
        lam = ((tsoft >= w0) & (tsoft < w1)).sum() / (w1 - w0)
        n = int(((tsoft >= x) & (tsoft < y)).sum())
        false_alarms = poisson.sf(n - 1, lam * (y - x)) * (b - a) / (y - x)
        if false_alarms < 1e-10:
            strong.append([x, y])
        print(f"    t+{x - a:7.2f} s, {y - x:.3f} s, {n:3d} counts, {lam * (y - x):4.1f} expected, "
              f"chance groups of this size in the interval {false_alarms:.1e}")

# ---- timing selection: intervals 2-5, 1.5-5 keV, bursts removed ----
keep = (pi >= 150) & (pi < 500)
inside = np.zeros(len(met), bool)
for a, b in merged[1:]:
    inside |= (met >= a) & (met <= b)
keep &= inside
for a, b in bursts:
    keep &= ~((met >= a) & (met <= b))
print("events in timing selection:", int(keep.sum()))

# ---- barycentre with PINT, using the observation's orbit file ----
get_satellite_observatory("NICER", str(ORB), overwrite=True)
model = get_model(str(DATA / "sgr1935.par"))
SEL = DATA / "selected.evt"                                  # same headers, selected rows only
with fits.open(EVT) as f:
    f["EVENTS"].data = f["EVENTS"].data[keep]
    f.writeto(SEL, overwrite=True)
toas = get_event_TOAs(str(SEL), "nicer", ephem="DE421", planets=False)
assert len(toas) == int(keep.sum()), (len(toas), int(keep.sum()))
bary = model.get_barycentric_toas(toas)                      # TDB MJD at the barycentre
bary = np.asarray(bary.to_value(u.d), dtype=np.longdouble)

PEPOCH = np.longdouble("58967.423047")
sec = np.asarray((bary - PEPOCH) * 86400.0, dtype=float)
span = sec.max() - sec.min()
print(f"barycentric span {span:.0f} s")


def z2(nu, m=1):
    total = np.zeros_like(nu)
    for i in range(0, len(nu), 200):
        ph = 2 * np.pi * np.outer(nu[i:i + 200], sec)
        for h in range(1, m + 1):
            total[i:i + 200] += np.cos(h * ph).sum(1) ** 2 + np.sin(h * ph).sum(1) ** 2
    return 2.0 / len(sec) * total


step = 1.0 / span / 40.0
nu = np.arange(1 / 3.249, 1 / 3.236, step)
power = z2(nu)
i = int(np.argmax(power))
fine = np.linspace(nu[i] - 3 * step, nu[i] + 3 * step, 601)
pf = z2(fine)
j = int(np.argmax(pf))
nu0, zmax = fine[j], pf[j]
within = fine[pf >= zmax - 2.3]
sig = (within.max() - within.min()) / 2
P, sP = 1 / nu0, sig / nu0**2
print(f"best nu = {nu0:.7f} +/- {sig:.7f} Hz")
print(f"best P  = {P:.6f} +/- {sP:.6f} s    Z^2_1 = {zmax:.1f}")

# pulse profile and rms pulsed fraction (not background subtracted)
phase = (sec * nu0) % 1.0
nb = 16
prof, _ = np.histogram(phase, bins=nb, range=(0, 1))
mean = prof.mean()
excess_var = ((prof - mean) ** 2).mean() - mean
rms = np.sqrt(max(excess_var, 0)) / mean
print(f"rms pulsed fraction (16 bins, no background subtraction) = {100 * rms:.1f} %")

c1 = abs(P - 3.24732) <= 0.00006
c2 = zmax >= 18
c3 = len(per_interval) == 4 and all(n > 0 for n in per_interval[:3]) and per_interval[3] == 0
print(f"criterion 1 period   : {'pass' if c1 else 'FAIL'}  (difference {P - 3.24732:+.6f} s)")
print(f"criterion 2 power    : {'pass' if c2 else 'FAIL'}  (published Z^2_1 = 24.5)")
print(f"criterion 3 bursts   : {'pass' if c3 else 'FAIL'}  (flagged {per_interval}, paper [2, 2, 2, 0])")
n_strong = [sum(a <= x < b for x, _ in strong) for a, b in merged[1:]]
print(f"   diagnostic, defined after seeing criterion 3: groups with < 1e-10 chance: {n_strong}")

# ---- does the answer depend on the burst removal? (diagnostic) ----
for label, removed in (("remove only the < 1e-10 groups", strong), ("remove no bursts", [])):
    k2 = (pi >= 150) & (pi < 500) & inside
    for a, b in removed:
        k2 &= ~((met >= a) & (met <= b))
    with fits.open(EVT) as f:
        f["EVENTS"].data = f["EVENTS"].data[k2]
        f.writeto(DATA / "variant.evt", overwrite=True)
    tv = get_event_TOAs(str(DATA / "variant.evt"), "nicer", ephem="DE421", planets=False)
    s2 = np.asarray((np.asarray(model.get_barycentric_toas(tv).to_value(u.d), dtype=np.longdouble) - PEPOCH) * 86400.0, dtype=float)
    keep_sec, sec = sec, s2
    p2 = z2(nu)
    sec = keep_sec
    print(f"{label:32s}: {len(s2)} events, P = {1 / nu[p2.argmax()]:.6f} s, Z^2_1 = {p2.max():.1f}")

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
fig, (ax, bx) = plt.subplots(1, 2, gridspec_kw={"width_ratios": [1.5, 1]})
ax.axvspan(3.24732 - 0.00002, 3.24732 + 0.00002, color=GOLD, alpha=0.35, lw=0)
ax.axvline(3.24732, color=GOLD, lw=2, label="published P = 3.24732(2) s")
ax.plot(1 / nu, power, color=NAVY, label=f"this run: P = {P:.5f} s, $Z^2_1$ = {zmax:.1f}")
ax.set_xlim(3.236, 3.249)
ax.set_ylim(0, zmax * 1.35)
ax.set_xlabel("trial period (s)")
ax.set_ylabel("$Z^2_1$")
ax.ticklabel_format(axis="x", useOffset=False)
ax.set_xticks([3.237, 3.240, 3.243, 3.246, 3.249])
ax.legend(frameon=False, fontsize=11, loc="upper left")
x = (np.arange(2 * nb) + 0.5) / nb
two = np.concatenate([prof, prof])
bx.errorbar(x, two / mean, yerr=np.sqrt(two) / mean, fmt="none", ecolor=GREY, elinewidth=1)
bx.step(np.arange(2 * nb + 1) / nb, np.append(two, two[0]) / mean, where="post", color=NAVY)
bx.set_xlabel("pulse phase (two cycles)")
bx.set_ylabel("counts / mean")
fig.suptitle("SGR 1935+2154, NICER 3020560101, 1.5-5 keV, bursts removed", fontsize=15)
fig.tight_layout()
fig.savefig(HERE / "high-energy.png")
```

## Output

```text
start 2026-12-04T09:32:35Z
load at start: 21.67 38.27 40.23
uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
macOS 26.2 arm64
== environment built in 15 s
Python 3.12.15
OBS_ID 3020560101 events 310766 TIMESYS TT
intervals (s): [np.float64(1119.0), np.float64(245.0), np.float64(238.0), np.float64(734.0), np.float64(813.0)]
interval 2: 4 flagged groups
    t+ 122.53 s, 0.512 s,  11 counts,  2.7 expected, chance groups of this size in the interval 5.2e-02
    t+ 143.71 s, 0.128 s,  33 counts,  0.7 expected, chance groups of this size in the interval 1.8e-40
    t+ 144.67 s, 0.128 s,   8 counts,  0.7 expected, chance groups of this size in the interval 1.0e-03
    t+ 187.52 s, 0.192 s,  29 counts,  1.0 expected, chance groups of this size in the interval 5.5e-29
interval 3: 3 flagged groups
    t+  39.33 s, 0.064 s,  19 counts,  0.3 expected, chance groups of this size in the interval 8.9e-26
    t+  40.45 s, 0.004 s,   4 counts,  0.0 expected, chance groups of this size in the interval 1.5e-04
    t+ 114.85 s, 0.064 s,  13 counts,  0.2 expected, chance groups of this size in the interval 1.0e-15
interval 4: 2 flagged groups
    t+  89.31 s, 0.040 s,  15 counts,  0.2 expected, chance groups of this size in the interval 9.6e-21
    t+ 591.74 s, 0.200 s,  71 counts,  0.8 expected, chance groups of this size in the interval 1.3e-106
interval 5: 2 flagged groups
    t+  94.59 s, 0.128 s,   6 counts,  0.3 expected, chance groups of this size in the interval 9.8e-03
    t+ 433.79 s, 0.512 s,  10 counts,  1.1 expected, chance groups of this size in the interval 5.0e-04
events in timing selection: 4590
barycentric span 44887 s
best nu = 0.3079465 +/- 0.0000017 Hz
best P  = 3.247317 +/- 0.000018 s    Z^2_1 = 23.2
rms pulsed fraction (16 bins, no background subtraction) = 7.4 %
criterion 1 period   : pass  (difference -0.000003 s)
criterion 2 power    : pass  (published Z^2_1 = 24.5)
criterion 3 bursts   : FAIL  (flagged [4, 3, 2, 2], paper [2, 2, 2, 0])
   diagnostic, defined after seeing criterion 3: groups with < 1e-10 chance: [np.int64(2), np.int64(2), np.int64(2), np.int64(0)]
remove only the < 1e-10 groups  : 4623 events, P = 3.247314 s, Z^2_1 = 24.7
remove no bursts                : 4760 events, P = 3.247319 s, Z^2_1 = 18.9
== script finished in 133 s, exit status 0
== empty folder to result: 148 s
load at end: 58.98 45.67 42.85
end 2026-12-04T09:35:03Z
```

## Time

From an empty folder with an empty uv cache: environment 15 s, script 133 s, total 148 s, on a machine heavily loaded by other work (load average 22 rising to 59).

A first cold run took 97 s with the same numbers. In that run astropy ignored the cache folder it was pointed at, because the folder did not yet exist, and used the home cache instead (nothing had been cached there before, so the downloads were fresh). The second run, reported above, creates the folder first. Create your cache folders before pointing astropy at them.

## Bench checks behind the pack's menu

Save this section's Python block as `work/first-light/bench_smoke.py`, alongside the first-light data and outputs. With the containment settings above still exported, run these commands from the bench root. These install commands are copied from the recorded pack, not newly executed.

```sh
uv venv env/py --python 3.12
uv pip install --python env/py/bin/python numpy==2.5.5 scipy==1.18.1 matplotlib==3.11.2 astropy==8.0.3 pint-pulsar==1.1.8 stingray==2.3.2 astroquery==0.4.12 pyvo==1.10.0 certifi==2026.11.20
env/py/bin/python work/first-light/bench_smoke.py
```

Pinned bench from the pack (`env/py`), run from a separate folder holding a copy of the first light's `data/`. Archive row counts are as of 2026-12-04 and will grow.

```text
astropy==8.0.3 astropy-iers-data==0.2026.11.30.0.36.9 astroquery==0.4.12 beautifulsoup4==4.15.0
certifi==2026.11.20 charset-normalizer==3.5.3 contourpy==1.4.0 corner==2.3.0 cycler==0.12.1
emcee==3.1.6 fonttools==4.69.1 html5lib==1.1 idna==3.20 jaraco-classes==3.4.0 jaraco-context==6.1.2
jaraco-functools==4.6.0 jplephem==2.24 keyring==25.7.0 kiwisolver==1.5.1 loguru==0.8.0
matplotlib==3.11.2 more-itertools==11.2.1 nestle==0.2.1 numdifftools==0.11.2 numpy==2.5.5
packaging==26.4 pillow==13.0.0 pint-pulsar==1.1.8 pyerfa==2.0.1.5 pyparsing==3.3.3
python-dateutil==4.0.0 pyvo==1.10.0 pyyaml==6.0.4 requests==2.34.2 scipy==1.18.1 six==1.17.0
soupsieve==4.1.4 stingray==2.3.2 typing-extensions==4.16.0 tzdata==2026.6 uncertainties==3.2.3
urllib3==2.8.0 webencodings==0.6.1
```

```python
"""One real call per high-energy bench tool and archive. Each block reports or fails on its own."""
import os
import signal
import sys
import traceback
from pathlib import Path

import certifi

os.environ.setdefault("SSL_CERT_FILE", certifi.where())

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"


def too_slow(*_):
    raise TimeoutError("no answer within 120 s")


signal.signal(signal.SIGALRM, too_slow)
ONLY = sys.argv[1:]


def block(name):
    def run(f):
        if ONLY and f.__name__ not in ONLY:
            return
        print(f"== {name}", flush=True)
        signal.alarm(120)
        try:
            f()
        except Exception:
            print("FAILED:", traceback.format_exc().strip().splitlines()[-1])
        signal.alarm(0)
    return run


@block("Stingray: independent Z^2_1 on the same barycentred events")
def stingray_z2():
    import astropy.units as u
    from astropy.io import fits
    from pint.event_toas import get_event_TOAs
    from pint.models import get_model
    from pint.observatory.satellite_obs import get_satellite_observatory
    import stingray
    from stingray.pulse.search import z_n_search
    get_satellite_observatory("NICER", str(DATA / "ni3020560101.orb"), overwrite=True)
    model = get_model(str(DATA / "sgr1935.par"))
    toas = get_event_TOAs(str(DATA / "selected.evt"), "nicer", ephem="DE421", planets=False)
    bary = np.asarray(model.get_barycentric_toas(toas).to_value(u.d), dtype=np.longdouble)
    sec = np.sort(np.asarray((bary - np.longdouble("58967.423047")) * 86400.0, dtype=float))
    nu = np.arange(1 / 3.249, 1 / 3.236, 1.0 / (sec[-1] - sec[0]) / 40.0)
    freq, stat = z_n_search(sec, nu, nharm=1, nbin=128)[:2]
    i = int(np.argmax(stat))
    print(f"stingray {stingray.__version__}: {len(sec)} events, best P = {1 / freq[i]:.6f} s, Z^2_1 = {stat[i]:.1f}")
    ph = 2 * np.pi * freq[i] * sec
    print(f"unbinned Z^2_1 at that frequency = {2 / len(sec) * (np.cos(ph).sum() ** 2 + np.sin(ph).sum() ** 2):.1f}")


@block("HEASARC through astroquery: Fermi GBM burst catalogue")
def gbm():
    from astroquery.heasarc import Heasarc
    t = Heasarc().query_tap("SELECT name, trigger_time, t90, t90_error FROM fermigbrst").to_table()
    t90 = np.asarray(np.ma.filled(t["t90"].astype(float), np.nan))
    ok = np.isfinite(t90) & (t90 > 0)
    print(f"{len(t)} bursts, {ok.sum()} with T90; fraction with T90 < 2 s = {np.mean(t90[ok] < 2):.3f}")


@block("HEASARC through astroquery: NICER observations of SGR 1935+2154")
def nicer():
    from astroquery.heasarc import Heasarc
    q = ("SELECT obsid, name, time, exposure FROM nicermastr WHERE "
         "CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 293.7317, 21.8966, 0.05)) = 1 ORDER BY time")
    t = Heasarc().query_tap(q).to_table()
    print(len(t), "observations; 3020560101 present:", "3020560101" in [str(x).strip() for x in t["obsid"]])


@block("HEASARC listing for the observation (HTTPS, no account)")
def listing():
    import re
    import urllib.request
    base = "https://heasarc.gsfc.nasa.gov/FTP/nicer/data/obs/2020_04/3020560101/xti/event_cl/"
    page = urllib.request.urlopen(base, timeout=120).read().decode()
    print(re.findall(r'href="(ni[^"]+)"', page))


@block("Chandra observation and source catalogues through HEASARC")
def chandra():
    from astroquery.heasarc import Heasarc
    for table in ("chanmaster", "csc"):
        q = (f"SELECT COUNT(*) AS n FROM {table} WHERE "
             "CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 83.6331, 22.0145, 0.05)) = 1")
        print(f"{table}: {int(Heasarc().query_tap(q).to_table()['n'][0])} rows within 3 arcmin of the Crab")


@block("XMM-Newton Science Archive over TAP")
def xsa():
    import pyvo
    tap = pyvo.dal.TAPService("https://nxsa.esac.esa.int/tap-server/tap")
    r = tap.search("SELECT TOP 5 observation_id, target, start_utc, duration FROM xsa.v_public_observations "
                   "WHERE target LIKE '%1935+2154%'")
    print(len(r), "rows;", [str(x["observation_id"]) for x in r][:5])


@block("Swift: BAT GRB table through HEASARC")
def swift():
    from astroquery.heasarc import Heasarc
    t = Heasarc().query_tap("SELECT COUNT(*) AS n FROM swiftgrb").to_table()
    print("swiftgrb rows:", int(t["n"][0]))


@block("HEASARC: Fermi LAT point source table")
def lat():
    from astroquery.heasarc import Heasarc
    t = Heasarc().query_tap("SELECT COUNT(*) AS n FROM fermilpsc").to_table()
    print("fermilpsc rows:", int(t["n"][0]))


@block("McGill magnetar catalogue table")
def mcgill():
    import csv
    import io
    import urllib.request
    raw = urllib.request.urlopen("http://www.physics.mcgill.ca/~pulsar/magnetar/TabO1.csv", timeout=120).read().decode()
    rows = list(csv.DictReader(io.StringIO(raw)))
    r = [x for x in rows if "1935" in x["Name"]][0]
    print(len(rows), "entries;", r["Name"], "P =", r["Period"], "s")
```

```text
== Stingray: independent Z^2_1 on the same barycentred events
stingray 2.3.2: 4590 events, best P = 3.247319 s, Z^2_1 = 23.0
unbinned Z^2_1 at that frequency = 23.2
== HEASARC through astroquery: Fermi GBM burst catalogue
4433 bursts, 4432 with T90; fraction with T90 < 2 s = 0.169
== HEASARC through astroquery: NICER observations of SGR 1935+2154
473 observations; 3020560101 present: True
== HEASARC listing for the observation (HTTPS, no account)
['ni3020560101_0mpu7_cl.evt.gz', 'ni3020560101_0mpu7_ufa.evt.gz']
== Chandra observation and source catalogues through HEASARC
chanmaster: 101 rows within 3 arcmin of the Crab
csc: 1 rows within 3 arcmin of the Crab
== XMM-Newton Science Archive over TAP
5 rows; ['0722412501', '0722412601', '0722412701', '0722412801', '0722412901']
== Swift: BAT GRB table through HEASARC
swiftgrb rows: 872
== HEASARC: Fermi LAT point source table
fermilpsc rows: 7195
== McGill magnetar catalogue table
31 entries; SGR 1935+2154 P = 3.2450650 s
```

## Second-agent review, 2026-12-04

Published timing values independently opened on 2026-12-04: https://arxiv.org/pdf/2009.07886, page 8, section 4.1: Z²₁ = 24.5 and P = 3.24732(2) at MJD 58967.423047. Page 7, section 3.4 reports two bursts in each of GTIs 2, 3 and 4, none in the last. The recorded period and power thresholds pass; the zero-bursts requirement in interval 5 fails. The post-result chance threshold is diagnostic only.

The computed period, uncertainty, power, burst counts and diagnostic variants trace to the output above. Page minutes = ceil(148 / 60) = 3. The 7 MB download size is stated in the receipt but no byte count is in its output. No original timestamped criterion declaration was supplied in the receipt; its chronology is asserted by the writer.

All listed package pins occur in the recorded environments. The burst-grouping convention remains unresolved. The review found a 1 s GTI comment beside a 100 s comparison; rework corrected only the receipt's comment to 100 s and replayed the unchanged code. A synthetic injection test still needs an explicit event-generation model; modulating an already pulsed event list alone does not establish recovery under a known null.

All source, bench and data URLs were opened. The plot was inspected: 1200 × 672 pixels, 112,197 bytes. Cache containment instructions were added, but not executed in this review.


## Bench probe

Date: 2026-12-04. This is a new bench qualification run, not a replacement for the original first-light record. The inline header pins every package called below. Existing public-data fixtures are retained under `cold/<slug>/work/first-light/`; radio also uses the public NANOGrav and DE436 files from the earlier bench checks under `bench/radio/work/smoke/`. They are inputs produced by the scripts already recorded above, not private data. Save the probe under `rework/high-energy/bench_probe.py` and the driver under `rework/run_job.py`, relative to the bench root. The driver creates the listed cache/config folders before importing any scientific package.

Command, from the bench root:

```sh
/usr/bin/python3 rework/run_job.py probe high-energy
```

The driver calls `uv run --managed-python --script bench_probe.py` in the probe folder. It prints relative paths; machine-specific path replacement is part of the driver. The home-directory inventories compare mtimes, sizes and directory membership, not merely whether the top-level folder exists. Full inventories are retained as `rework/high-energy/probe-home-before.json` and `probe-home-after.json`. The observation is limited to the four named home trees, not every path in the home directory.

### bench_probe.py

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1", "matplotlib==3.11.2", "astropy==8.0.3", "pint-pulsar==1.1.8", "stingray==2.3.2", "astroquery==0.4.12", "pyvo==1.10.0", "certifi==2026.11.20"]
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
from scipy.stats import poisson
print("scipy", scipy.__version__, "Poisson tail", poisson.sf(9, 1))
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
from astropy.io import fits
with fits.open(ROOT / "cold/high-energy-run2/work/first-light/data/ni3020560101_0mpu7_cl.evt") as hdul:
    print("astropy", astropy.__version__, "NICER events", len(hdul["EVENTS"].data))
import pint
import pint.logging
pint.logging.setup(level="WARNING")
from pint.models import get_model
model = get_model(str(ROOT / "cold/high-energy-run2/work/first-light/data/sgr1935.par"))
print("pint-pulsar", version("pint-pulsar"), "timing model spin", model.F0.quantity)
import stingray
lc = stingray.Lightcurve(np.arange(64) + 0.5, 20 + 2 * np.sin(2 * np.pi * np.arange(64) / 8), dt=1)
power = stingray.Powerspectrum(lc, norm="leahy")
print("stingray", version("stingray"), "synthetic power peak Hz", power.freq[np.argmax(power.power)])
import astroquery
from astroquery.heasarc import Heasarc
table = Heasarc().query_tap("SELECT TOP 1 name FROM fermigbrst").to_table()
print("astroquery", astroquery.__version__, "HEASARC query rows", len(table))
import pyvo
tap = pyvo.dal.TAPService("https://nxsa.esac.esa.int/tap-server/tap")
table = tap.search("SELECT TOP 1 observation_id FROM xsa.v_public_observations").to_table()
print("pyvo", version("pyvo"), "XMM TAP query rows", len(table))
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
date 2026-12-04T10:34:32.568541+00:00
cwd rework/high-energy
command uv run --managed-python --script bench_probe.py
UV_CACHE_DIR bench/uv-cache
UV_PYTHON_INSTALL_DIR bench/uv-python
ASTROPY_CACHE_DIR rework/high-energy/env/cache/astropy
ASTROPY_CONFIG_DIR rework/high-energy/env/config/astropy
XDG_CACHE_HOME rework/high-energy/env/cache/xdg
XDG_CONFIG_HOME rework/high-energy/env/config/xdg
XDG_DATA_HOME rework/high-energy/env/share
MPLCONFIGDIR rework/high-energy/env/matplotlib
TMPDIR rework/high-energy/env/tmp
SUNPY_CONFIGDIR rework/high-energy/env/sunpy
SUNPY_DOWNLOADDIR rework/high-energy/work/sunpy/data
NUMBA_CACHE_DIR rework/high-energy/env/numba
HOME BEFORE
~/.astropy absent
~/.cache/astropy mtime=2026-12-04T09:14:22.213960+00:00 entries=12 inventory_sha256=eb6a330e341e3d35d9c3f6cd2240a17c6db8b3f437caa7d8cf73963ec1e634d4
~/sunpy mtime=2026-12-04T08:39:46.009657+00:00 entries=3 inventory_sha256=9434ea14aa86179cffbdd66710d7b5c64c39995c9b55afef426bba9e32ae11dc
~/.sunpy absent
Installed 43 packages in 444ms
Matplotlib is building the font cache; this may take a moment.
RuntimeWarning: This platform does not support extended precision floating-point, and PINT will run at reduced precision.
[33m[1mWARNING [0m (pint.logging                  ): [33m[1mbench/uv-cache/environments-v2/bench-probe-4e617a7788688209/lib/python3.12/site-packages/stingray/utils.py:54 UserWarning: The recommended numba package is not installed. Some functionality might be slower.[0m
certifi 2026.11.20 CA bundle loaded
numpy 2.5.5 mean 2.0
scipy 1.18.1 Poisson tail 1.1142547833872071e-07
matplotlib 3.11.2 rendered PNG bytes 17771
astropy 8.0.3 NICER events 310766
pint-pulsar 1.1.8 timing model spin 0.307946 Hz
stingray 2.3.2 synthetic power peak Hz 0.125
astroquery 0.4.12 HEASARC query rows 1
pyvo 1.10.0 XMM TAP query rows 1
BENCH PROBE PASS

exit=0 elapsed_seconds=75.137
HOME AFTER
~/.astropy absent
~/.cache/astropy mtime=2026-12-04T09:14:22.213960+00:00 entries=12 inventory_sha256=eb6a330e341e3d35d9c3f6cd2240a17c6db8b3f437caa7d8cf73963ec1e634d4
~/sunpy mtime=2026-12-04T08:39:46.009657+00:00 entries=3 inventory_sha256=9434ea14aa86179cffbdd66710d7b5c64c39995c9b55afef426bba9e32ae11dc
~/.sunpy absent
home_changes []
```

The receipt comment about merging GTIs now says 100 seconds, matching the unchanged comparison `a - merged[-1][1] < 100.0`. No scientific code or criterion changed. The synthetic injection-model design remains open; the probe is not an injection-recovery experiment.


## Containment replay, 2026-12-04

Command from the bench root, using the complete `run_job.py` driver recorded in Bench probe:

```sh
/usr/bin/python3 rework/run_job.py first-light high-energy
```

This replays the original first-light scientific script already printed above, with existing downloads and the cache/config environment printed below. It changes no scientific code, settings or pass criterion. The high-energy listing's GTI comment was corrected from 1 to 100 seconds to match its unchanged code. This is a warm replay, not a new empty-folder measurement.

```text
date 2026-12-04T10:42:58.348417+00:00
cwd cold/high-energy-run2/work/first-light
command uv run --managed-python --script first_light.py
UV_CACHE_DIR bench/uv-cache
UV_PYTHON_INSTALL_DIR bench/uv-python
ASTROPY_CACHE_DIR rework/high-energy/env/cache/astropy
ASTROPY_CONFIG_DIR rework/high-energy/env/config/astropy
XDG_CACHE_HOME rework/high-energy/env/cache/xdg
XDG_CONFIG_HOME rework/high-energy/env/config/xdg
XDG_DATA_HOME rework/high-energy/env/share
MPLCONFIGDIR rework/high-energy/env/matplotlib
TMPDIR rework/high-energy/env/tmp
SUNPY_CONFIGDIR rework/high-energy/env/sunpy
SUNPY_DOWNLOADDIR rework/high-energy/work/sunpy/data
NUMBA_CACHE_DIR rework/high-energy/env/numba
HOME BEFORE
~/.astropy absent
~/.cache/astropy mtime=2026-12-04T09:14:22.213960+00:00 entries=12 inventory_sha256=eb6a330e341e3d35d9c3f6cd2240a17c6db8b3f437caa7d8cf73963ec1e634d4
~/sunpy mtime=2026-12-04T08:39:46.009657+00:00 entries=3 inventory_sha256=9434ea14aa86179cffbdd66710d7b5c64c39995c9b55afef426bba9e32ae11dc
~/.sunpy absent
Installed 25 packages in 446ms
RuntimeWarning: This platform does not support extended precision floating-point, and PINT will run at reduced precision.
2026-12-04 02:43:39.499 -08:00 | WARNING  | pint.event_toas:create_mission_config:154 - AXAF configuration not found -- likely HEADAS env variable not set.
2026-12-04 02:43:39.638 -08:00 | INFO     | pint.observatory.satellite_obs:load_FPorbit:114 - Opened FPorbit FITS file cold/high-energy-run2/work/first-light/data/ni3020560101.orb
2026-12-04 02:43:39.638 -08:00 | DEBUG    | pint.observatory.satellite_obs:load_FPorbit:124 - FPorbit TIMESYS TT
2026-12-04 02:43:39.639 -08:00 | DEBUG    | pint.observatory.satellite_obs:load_FPorbit:131 - FPorbit TIMEREF LOCAL
2026-12-04 02:43:39.639 -08:00 | DEBUG    | pint.fits_utils:read_fits_event_mjds:104 - TIMEZERO = 0.0
2026-12-04 02:43:39.639 -08:00 | DEBUG    | pint.fits_utils:read_fits_event_mjds:117 - MJDREF = 56658.00077759259
2026-12-04 02:43:39.639 -08:00 | DEBUG    | pint.observatory.satellite_obs:load_FPorbit:136 - FPorbit spacing is 9.99999982304871 s
2026-12-04 02:43:39.640 -08:00 | INFO     | pint.observatory.satellite_obs:load_FPorbit:143 - Building FPorbit table covering MJDs 58967.02758206677 d to 58967.682327437135 d
2026-12-04 02:43:39.640 -08:00 | DEBUG    | pint.observatory.satellite_obs:load_FPorbit:154 - Sorting FPorbit table
2026-12-04 02:43:39.730 -08:00 | DEBUG    | pint.event_toas:_get_timesys:233 - TIMESYS TT
2026-12-04 02:43:39.730 -08:00 | DEBUG    | pint.event_toas:_get_timeref:241 - TIMEREF LOCAL
2026-12-04 02:43:39.730 -08:00 | INFO     | pint.event_toas:get_fits_TOAs:396 - TIMESYS: TT TIMEREF: LOCAL
2026-12-04 02:43:39.730 -08:00 | INFO     | pint.event_toas:_default_obs_and_scale:186 - Building spacecraft local TOAs
2026-12-04 02:43:39.739 -08:00 | DEBUG    | pint.fits_utils:read_fits_event_mjds_tuples:48 - TIMEZERO = -1.0
2026-12-04 02:43:39.740 -08:00 | DEBUG    | pint.fits_utils:read_fits_event_mjds_tuples:65 - MJDREF = 56658.00077759259
2026-12-04 02:43:39.900 -08:00 | DEBUG    | pint.toa:__init__:1380 - No pulse number flags found in the TOAs
2026-12-04 02:43:39.904 -08:00 | DEBUG    | pint.toa:apply_clock_corrections:2260 - Applying clock corrections (include_bipm = False)
2026-12-04 02:43:40.000 -08:00 | INFO     | pint.observatory:gps_correction:230 - Applying GPS to UTC clock correction (~few nanoseconds)
2026-12-04 02:43:40.000 -08:00 | DEBUG    | pint.observatory:_load_gps_clock:108 - Loading global GPS clock file
2026-12-04 02:43:40.006 -08:00 | INFO     | pint.observatory.global_clock_corrections:get_file:129 - File index.txt to be downloaded due to download policy if_expired: https://raw.githubusercontent.com/ipta/pulsar-clock-corrections/main/index.txt
2026-12-04 02:43:40.190 -08:00 | DEBUG    | pint.observatory.clock_file:__init__:812 - Global clock file gps2utc.clk saving kwargs={'bogus_last_correction': False, 'valid_beyond_ends': False}
2026-12-04 02:43:40.191 -08:00 | INFO     | pint.observatory.global_clock_corrections:get_file:129 - File T2runtime/clock/gps2utc.clk to be downloaded due to download policy if_missing: https://raw.githubusercontent.com/ipta/pulsar-clock-corrections/main/T2runtime/clock/gps2utc.clk
2026-12-04 02:43:41.096 -08:00 | DEBUG    | pint.observatory.clock_file:read_tempo2_clock_file:463 - Loading TEMPO2-format observatory clock correction file gps2utc.clk (rework/high-energy/env/cache/astropy/download/url/d3c81b5766f4bfb84e65504c8a453085/contents) with bogus_last_correction=False
2026-12-04 02:43:41.109 -08:00 | INFO     | pint.observatory:find_clock_file:973 - Using global clock file for gps2utc.clk with bogus_last_correction=False
2026-12-04 02:43:41.523 -08:00 | DEBUG    | pint.toa:compute_TDBs:2306 - Computing TDB columns.
2026-12-04 02:43:41.523 -08:00 | DEBUG    | pint.toa:compute_TDBs:2327 - Using EPHEM = DE421 for TDB calculation.
2026-12-04 02:43:54.224 -08:00 | INFO     | pint.solar_system_ephemerides:_load_kernel_link:85 - Set solar system ephemeris to de421 from download
2026-12-04 02:43:54.259 -08:00 | DEBUG    | pint.observatory.satellite_obs:_get_TDB_default:374 - 	Topocentric Correction:	[5.64890052e-07 5.65281192e-07 5.65811472e-07 ... 6.77187638e-07
 6.77239546e-07 6.77303279e-07] s
2026-12-04 02:43:54.383 -08:00 | DEBUG    | pint.toa:compute_posvels:2407 - Computing PosVels of observatories and Earth, using DE421
2026-12-04 02:43:54.597 -08:00 | INFO     | pint.solar_system_ephemerides:_load_kernel_link:85 - Set solar system ephemeris to de421 from download
2026-12-04 02:43:54.628 -08:00 | DEBUG    | pint.toa:compute_posvels:2460 - SSB obs pos [-1.19321327e+08 -8.42220240e+07 -3.64993945e+07] km
2026-12-04 02:43:54.795 -08:00 | INFO     | pint.solar_system_ephemerides:_load_kernel_link:85 - Set solar system ephemeris to de421 from download
2026-12-04 02:43:54.821 -08:00 | DEBUG    | pint.toa:compute_posvels:2474 - Adding columns ssb_obs_pos ssb_obs_vel obs_sun_pos
2026-12-04 02:43:55.086 -08:00 | DEBUG    | pint.event_toas:_get_timesys:233 - TIMESYS TT
2026-12-04 02:43:55.086 -08:00 | DEBUG    | pint.event_toas:_get_timeref:241 - TIMEREF LOCAL
2026-12-04 02:43:55.086 -08:00 | INFO     | pint.event_toas:get_fits_TOAs:396 - TIMESYS: TT TIMEREF: LOCAL
2026-12-04 02:43:55.086 -08:00 | INFO     | pint.event_toas:_default_obs_and_scale:186 - Building spacecraft local TOAs
2026-12-04 02:43:55.097 -08:00 | DEBUG    | pint.fits_utils:read_fits_event_mjds_tuples:48 - TIMEZERO = -1.0
2026-12-04 02:43:55.097 -08:00 | DEBUG    | pint.fits_utils:read_fits_event_mjds_tuples:65 - MJDREF = 56658.00077759259
2026-12-04 02:43:55.273 -08:00 | DEBUG    | pint.toa:__init__:1380 - No pulse number flags found in the TOAs
2026-12-04 02:43:55.278 -08:00 | DEBUG    | pint.toa:apply_clock_corrections:2260 - Applying clock corrections (include_bipm = False)
2026-12-04 02:43:55.417 -08:00 | INFO     | pint.observatory:gps_correction:230 - Applying GPS to UTC clock correction (~few nanoseconds)
2026-12-04 02:43:55.843 -08:00 | DEBUG    | pint.toa:compute_TDBs:2306 - Computing TDB columns.
2026-12-04 02:43:55.844 -08:00 | DEBUG    | pint.toa:compute_TDBs:2327 - Using EPHEM = DE421 for TDB calculation.
2026-12-04 02:43:56.146 -08:00 | INFO     | pint.solar_system_ephemerides:_load_kernel_link:85 - Set solar system ephemeris to de421 from download
2026-12-04 02:43:56.187 -08:00 | DEBUG    | pint.observatory.satellite_obs:_get_TDB_default:374 - 	Topocentric Correction:	[5.64890052e-07 5.65281192e-07 5.65811472e-07 ... 6.77187638e-07
 6.77239546e-07 6.77303279e-07] s
2026-12-04 02:43:56.366 -08:00 | DEBUG    | pint.toa:compute_posvels:2407 - Computing PosVels of observatories and Earth, using DE421
2026-12-04 02:43:56.617 -08:00 | INFO     | pint.solar_system_ephemerides:_load_kernel_link:85 - Set solar system ephemeris to de421 from download
2026-12-04 02:43:56.655 -08:00 | DEBUG    | pint.toa:compute_posvels:2460 - SSB obs pos [-1.19321327e+08 -8.42220240e+07 -3.64993945e+07] km
2026-12-04 02:43:56.806 -08:00 | INFO     | pint.solar_system_ephemerides:_load_kernel_link:85 - Set solar system ephemeris to de421 from download
2026-12-04 02:43:56.845 -08:00 | DEBUG    | pint.toa:compute_posvels:2474 - Adding columns ssb_obs_pos ssb_obs_vel obs_sun_pos
2026-12-04 02:43:57.066 -08:00 | DEBUG    | pint.event_toas:_get_timesys:233 - TIMESYS TT
2026-12-04 02:43:57.066 -08:00 | DEBUG    | pint.event_toas:_get_timeref:241 - TIMEREF LOCAL
2026-12-04 02:43:57.066 -08:00 | INFO     | pint.event_toas:get_fits_TOAs:396 - TIMESYS: TT TIMEREF: LOCAL
2026-12-04 02:43:57.066 -08:00 | INFO     | pint.event_toas:_default_obs_and_scale:186 - Building spacecraft local TOAs
2026-12-04 02:43:57.077 -08:00 | DEBUG    | pint.fits_utils:read_fits_event_mjds_tuples:48 - TIMEZERO = -1.0
2026-12-04 02:43:57.077 -08:00 | DEBUG    | pint.fits_utils:read_fits_event_mjds_tuples:65 - MJDREF = 56658.00077759259
2026-12-04 02:43:57.260 -08:00 | DEBUG    | pint.toa:__init__:1380 - No pulse number flags found in the TOAs
2026-12-04 02:43:57.266 -08:00 | DEBUG    | pint.toa:apply_clock_corrections:2260 - Applying clock corrections (include_bipm = False)
2026-12-04 02:43:57.362 -08:00 | INFO     | pint.observatory:gps_correction:230 - Applying GPS to UTC clock correction (~few nanoseconds)
2026-12-04 02:43:57.771 -08:00 | DEBUG    | pint.toa:compute_TDBs:2306 - Computing TDB columns.
2026-12-04 02:43:57.771 -08:00 | DEBUG    | pint.toa:compute_TDBs:2327 - Using EPHEM = DE421 for TDB calculation.
2026-12-04 02:43:57.982 -08:00 | INFO     | pint.solar_system_ephemerides:_load_kernel_link:85 - Set solar system ephemeris to de421 from download
2026-12-04 02:43:58.017 -08:00 | DEBUG    | pint.observatory.satellite_obs:_get_TDB_default:374 - 	Topocentric Correction:	[5.64890052e-07 5.65281192e-07 5.65811472e-07 ... 6.77187638e-07
 6.77239546e-07 6.77303279e-07] s
2026-12-04 02:43:58.202 -08:00 | DEBUG    | pint.toa:compute_posvels:2407 - Computing PosVels of observatories and Earth, using DE421
2026-12-04 02:43:58.413 -08:00 | INFO     | pint.solar_system_ephemerides:_load_kernel_link:85 - Set solar system ephemeris to de421 from download
2026-12-04 02:43:58.481 -08:00 | DEBUG    | pint.toa:compute_posvels:2460 - SSB obs pos [-1.19321327e+08 -8.42220240e+07 -3.64993945e+07] km
2026-12-04 02:43:58.715 -08:00 | INFO     | pint.solar_system_ephemerides:_load_kernel_link:85 - Set solar system ephemeris to de421 from download
2026-12-04 02:43:58.730 -08:00 | DEBUG    | pint.toa:compute_posvels:2474 - Adding columns ssb_obs_pos ssb_obs_vel obs_sun_pos
OBS_ID 3020560101 events 310766 TIMESYS TT
intervals (s): [np.float64(1119.0), np.float64(245.0), np.float64(238.0), np.float64(734.0), np.float64(813.0)]
interval 2: 4 flagged groups
    t+ 122.53 s, 0.512 s,  11 counts,  2.7 expected, chance groups of this size in the interval 5.2e-02
    t+ 143.71 s, 0.128 s,  33 counts,  0.7 expected, chance groups of this size in the interval 1.8e-40
    t+ 144.67 s, 0.128 s,   8 counts,  0.7 expected, chance groups of this size in the interval 1.0e-03
    t+ 187.52 s, 0.192 s,  29 counts,  1.0 expected, chance groups of this size in the interval 5.5e-29
interval 3: 3 flagged groups
    t+  39.33 s, 0.064 s,  19 counts,  0.3 expected, chance groups of this size in the interval 8.9e-26
    t+  40.45 s, 0.004 s,   4 counts,  0.0 expected, chance groups of this size in the interval 1.5e-04
    t+ 114.85 s, 0.064 s,  13 counts,  0.2 expected, chance groups of this size in the interval 1.0e-15
interval 4: 2 flagged groups
    t+  89.31 s, 0.040 s,  15 counts,  0.2 expected, chance groups of this size in the interval 9.6e-21
    t+ 591.74 s, 0.200 s,  71 counts,  0.8 expected, chance groups of this size in the interval 1.3e-106
interval 5: 2 flagged groups
    t+  94.59 s, 0.128 s,   6 counts,  0.3 expected, chance groups of this size in the interval 9.8e-03
    t+ 433.79 s, 0.512 s,  10 counts,  1.1 expected, chance groups of this size in the interval 5.0e-04
events in timing selection: 4590
barycentric span 44887 s
best nu = 0.3079465 +/- 0.0000017 Hz
best P  = 3.247317 +/- 0.000018 s    Z^2_1 = 23.2
rms pulsed fraction (16 bins, no background subtraction) = 7.4 %
criterion 1 period   : pass  (difference -0.000003 s)
criterion 2 power    : pass  (published Z^2_1 = 24.5)
criterion 3 bursts   : FAIL  (flagged [4, 3, 2, 2], paper [2, 2, 2, 0])
   diagnostic, defined after seeing criterion 3: groups with < 1e-10 chance: [np.int64(2), np.int64(2), np.int64(2), np.int64(0)]
remove only the < 1e-10 groups  : 4623 events, P = 3.247314 s, Z^2_1 = 24.7
remove no bursts                : 4760 events, P = 3.247319 s, Z^2_1 = 18.9

exit=0 elapsed_seconds=64.874
HOME AFTER
~/.astropy absent
~/.cache/astropy mtime=2026-12-04T09:14:22.213960+00:00 entries=12 inventory_sha256=eb6a330e341e3d35d9c3f6cd2240a17c6db8b3f437caa7d8cf73963ec1e634d4
~/sunpy mtime=2026-12-04T08:39:46.009657+00:00 entries=3 inventory_sha256=9434ea14aa86179cffbdd66710d7b5c64c39995c9b55afef426bba9e32ae11dc
~/.sunpy absent
home_changes []
```

All four watched home trees have identical before/after mtime/size inventories. No additions or modifications were observed there. Full inventories are retained as `rework/high-energy/first-light-home-before.json` and `first-light-home-after.json`; other home paths were not inventoried.

### What the displayed minutes cover

The page retains 3 minutes = ceil(148 / 60), from the original empty-folder environment build plus first result. It does not use this warm replay time and does not claim a cold build of the larger menu bench.

The replay again returns the recorded period, power and burst groups. The outcome remains partial; the later diagnostic burst threshold still does not satisfy the original burst criterion.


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
