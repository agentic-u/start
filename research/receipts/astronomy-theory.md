# Theory and simulation: Solar System secular frequencies receipt

Run on 2026-12-04, macOS 26.2 arm64, Python 3.12.15, from an empty bench folder with an empty uv cache and no installed Python. Verdict: **partial**. The frequency criteria P1 and P2 pass; P3 fails because the g1 shift is 0.307 instead of 0.43 +/- 0.07 arcsec/yr. Its outer-frequency-shift condition passes.

## Published values

Laskar J., Fienga A., Gastineau M., Manche H. 2011, "La2010: a new orbital solution for the long-term motion of the Earth", A&A 532, A89, Table 6, column La2010a, in arcsec per year. https://arxiv.org/abs/1103.1084 (DOI 10.1051/0004-6361/201116836). The paper's inner-planet values are determined over 20 Myr and the outer over 50 Myr, from a far more complete model.

## What was run here, and how it differs

Sun and eight planets as point masses (Earth and Moon as one body at their barycentre), initial states from JPL Horizons at JD 2451545.0 TDB, masses from NAIF `gm_de440.tpc`, REBOUND WHFast with an order-11 symplectic corrector, step 8 d, 10 Myr forward, general relativity through REBOUNDx `gr_potential`. A second integration without relativity runs beside it. No Moon, asteroids, solar oblateness or tides. Frequencies come from an iterative Hann-windowed Fourier analysis of e exp(i varpi) and sin(i/2) exp(i Omega) in the invariable plane, sampled every 500 yr.

## Pass criteria, including the one that was wrong

```text
# Theory first light: criteria

Published: Laskar, Fienga, Gastineau & Manche (2011), A&A 532, A89 (arXiv:1103.1084),
Table 6, column La2010a (arcsec/yr).

Model: Sun and eight planets (Earth-Moon barycentre as one point mass), initial states
from JPL Horizons at JD 2451545.0 TDB, GM from NAIF gm_de440.tpc, 10 Myr forward,
REBOUND WHFast with REBOUNDx gr_potential. Elements heliocentric, invariable plane,
sampled every 500 yr.

## As first written, 2026-12-03, before any integration

Step 5 d. g_k and s_k read in planet k's own series; the line nearest the published value
must be among the six strongest of that series.

P1  g5, g6, g7, g8, s6, s7, s8 within 0.02 arcsec/yr.
P2  g1 to g4 and s1 to s4 within 0.2 arcsec/yr (the size of the chaotic variation the
    paper quotes over 100 Myr).
P3  A run without general relativity has g1 lower by 0.43 +/- 0.07 arcsec/yr and g5 to g8
    moved by less than 0.01.

## What the first 10 Myr run (step 5 d) showed

All three "passed" under that rule, but only because the rule looks for the line nearest the
answer. For g1 it picked the sixth strongest line in Mercury's series (5.637). The strongest
is 5.520.

## Amended 2026-12-04, before the run recorded in the receipt

Identification never looks at the published value: each mode is the strongest line not
already claimed (nothing within 0.1 arcsec/yr of an assigned mode of the same kind) in the
series of the planet it dominates, assigned in the order g5 g6 g7 g8 g1 g2 g4 g3 and
s6 s7 s8, then the two strongest remaining in Mercury's inclination series are s1, s2
(|s1| < |s2|) and in Mars's s3, s4 (|s3| > |s4|).

P1, P2: unchanged numbers. They are the pass criteria of the first result.
P3: unchanged numbers, still evaluated and printed. Applied to the step-5 arrays the new rule
gives a g1 shift of 0.307, so it is expected to FAIL: a 10 Myr window resolves about
0.13 arcsec/yr and Mercury's g1 is spread over several lines.

Step: raised from 5 d to 8 d (Mercury: 11 steps per orbit, symplectic corrector order 11) so
the pair of runs fits the arrival time. The step-5 run is the convergence comparison.
```

## Result

P1: g5 to g8 and s6 to s8 agree with La2010a to 0.0010 arcsec/yr or better.
P2: g1 to g4 and s1 to s4 agree to 0.070 arcsec/yr or better; the largest is g1.
P3: removing relativity moves g1 by 0.307, outside 0.43 +/- 0.07. Fail.

The table is in the output below. The unqualified claim that every step-5 and step-8 frequency agrees within 0.00001 arcsec/yr is removed. The dated saved-array reanalysis below prints both steps: the largest difference is 0.000007120 arcsec/yr with GR and 0.000011039 without GR. No fresh second integration was run in this rework. The sampled Newtonian `sim.energy()` diagnostic stayed at or below 1.7e-9 in relative change. The script does not include the added GR potential in that diagnostic, so this is not a check of conservation of the full GR Hamiltonian.

## How to rerun

Put the three files below in `work/first-light/`, then, from the bench:

```sh
uv run --managed-python --script work/first-light/first_light.py
```

Two processes integrate side by side. Pass a step in days as an argument to change it. The recorded run used a lock file; the header's cutoff date line was added afterwards, and resolving with it gives exactly the versions installed in that run.

## first_light.py

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = [
#     "rebound==5.2.3",
#     "reboundx==5.1.0",
#     "numpy==2.5.5",
#     "scipy==1.18.1",
#     "matplotlib==3.11.2",
#     "requests==2.34.2",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T10:00:00Z"
# ///
"""First light, theory: secular frequencies of the Solar System from 10 Myr of integration.

usage: uv run --locked --script first_light.py [step_in_days]
Runs the two integrations (with and without general relativity) side by side, then analyses them.
"""
import subprocess
import sys
import time
from pathlib import Path

T0 = time.time()
here = Path(__file__).resolve().parent
bench = here.parents[1]
out = here / "out"
data = bench / "data"
out.mkdir(parents=True, exist_ok=True)
step = sys.argv[1] if len(sys.argv) > 1 else "8"
py = sys.executable

# initial conditions are fetched once and shared by both runs
subprocess.run([py, "-u", str(here / "integrate.py"), "ic", str(data), "0", step], check=True)
runs = [subprocess.Popen([py, "-u", str(here / "integrate.py"), mode, str(data), "10", step]) for mode in ("gr", "nogr")]
if any(p.wait() for p in runs):
    sys.exit("an integration failed")
print(f"integrations finished after {time.time() - T0:.0f} s", flush=True)
subprocess.run([py, "-u", str(here / "analyse.py"), str(data), str(out)], check=True)
print(f"first light wall time {time.time() - T0:.0f} s")
```

## integrate.py

```python
"""Integrate the Sun and eight planets for 10 Myr and keep heliocentric orbit elements.

usage: integrate.py ic|gr|nogr outdir [myr] [step_days]     (ic: only fetch the initial states)
"""
import re
import sys
import time
from pathlib import Path

import numpy as np
import rebound
import reboundx
import requests

T0 = time.time()
MODE = sys.argv[1]
OUT = Path(sys.argv[2])
MYR = float(sys.argv[3]) if len(sys.argv) > 3 else 10.0
DT = float(sys.argv[4]) if len(sys.argv) > 4 else 5.0
OUT.mkdir(parents=True, exist_ok=True)
NAMES = ["Sun", "Mercury", "Venus", "EMB", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune"]
IDS = ["10", "1", "2", "3", "4", "5", "6", "7", "8"]
AU_KM, DAY = 149597870.7, 86400.0
C_AU_D = 299792.458 * DAY / AU_KM
EPOCH = 2451545.0
GM_URL = "https://naif.jpl.nasa.gov/pub/naif/generic_kernels/pck/gm_de440.tpc"
HZ = "https://ssd.jpl.nasa.gov/api/horizons.api"


def initial_conditions(path):
    if path.exists():
        return np.load(path)
    text = requests.get(GM_URL, timeout=120).text
    gm = np.array([float(re.search(rf"BODY{i}_GM\s*=\s*\(\s*([0-9.E+D-]+)", text).group(1).replace("D", "E"))
                   for i in IDS]) * DAY**2 / AU_KM**3
    state = []
    for i in IDS:
        for k in range(5):
            r = requests.get(HZ, timeout=120, params=dict(
                format="text", COMMAND=f"'{i}'", CENTER="'500@0'", EPHEM_TYPE="'VECTORS'", TLIST=f"'{EPOCH}'",
                OUT_UNITS="'AU-D'", REF_PLANE="'ECLIPTIC'", VEC_TABLE="'2'", CSV_FORMAT="'YES'", OBJ_DATA="'NO'"))
            if "$$SOE" in r.text:
                break
            time.sleep(3 * (k + 1))
        line = r.text.split("$$SOE")[1].split("$$EOE")[0].strip()
        state.append([float(v) for v in line.split(",")[2:8]])
    np.savez(path, gm=gm, state=np.array(state))
    return np.load(path)


ic = initial_conditions(OUT / "initial_conditions.npz")
if MODE == "ic":
    sys.exit(0)
gm, state = ic["gm"], ic["state"]
# barycentric, then rotate so that z is along the total orbital angular momentum (invariable plane)
r, v = state[:, :3].copy(), state[:, 3:].copy()
r -= gm @ r / gm.sum()
v -= gm @ v / gm.sum()
L = (gm[:, None] * np.cross(r, v)).sum(0)
zhat = L / np.linalg.norm(L)
xhat = np.cross([0.0, 0.0, 1.0], zhat)
xhat /= np.linalg.norm(xhat)                     # node of the invariable plane on the ecliptic
rot = np.vstack([xhat, np.cross(zhat, xhat), zhat])
r, v = r @ rot.T, v @ rot.T

sim = rebound.Simulation()
sim.G = 1.0                                      # masses are GM in au^3 / day^2
for m, p, u in zip(gm, r, v):
    sim.add(m=m, x=p[0], y=p[1], z=p[2], vx=u[0], vy=u[1], vz=u[2])
sim.integrator = "whfast"
sim.dt = DT
sim.integrator.corrector = 11
sim.integrator.safe_mode = 0
if MODE == "gr":
    rx = reboundx.Extras(sim)
    force = rx.load_force("gr_potential")
    rx.add_force(force)
    force.params["c"] = C_AU_D


def energy():
    return sim.energy()


sim.synchronize()
E0 = energy()
step = 500 * 365.25
n = int(round(MYR * 1e6 / 500)) + 1
t = np.zeros(n)
el = np.zeros((n, 8, 4))
worst = 0.0
for k in range(n):
    if k:
        sim.integrate(k * step, exact_finish_time=0)
    sim.synchronize()
    t[k] = sim.t / 365.25
    sun = sim.particles[0]
    for j in range(8):
        o = sim.particles[j + 1].orbit(primary=sun)
        el[k, j] = o.e, o.pomega, o.inc, o.Omega
    if k % 2000 == 0:
        worst = max(worst, abs(energy() / E0 - 1))
        print(f"{MODE}: {t[k]/1e6:5.2f} Myr, {time.time()-T0:6.0f} s, |dE/E| max {worst:.1e}", flush=True)
np.savez_compressed(OUT / f"elements_{MODE}.npz", t=t, el=el, names=np.array(NAMES[1:]), energy_error=worst,
                    seconds=time.time() - T0, myr=MYR, dt_days=DT, rebound=rebound.__version__,
                    reboundx=reboundx.__version__)
print(f"{MODE}: done in {time.time()-T0:.0f} s")
```

## analyse.py

```python
"""Frequency analysis of the integrated orbits and comparison with Laskar et al. (2011), Table 6."""
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar
import matplotlib
matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt

T0 = time.time()
IN = Path(sys.argv[1])
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
RAD_YR = 180 / np.pi * 3600            # rad/yr -> arcsec/yr
PLANETS = ["Mercury", "Venus", "EMB", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune"]
# La2010a column of Table 6, arcsec/yr
PUB = {"g1": 5.59, "g2": 7.453, "g3": 17.368, "g4": 17.916, "g5": 4.257482, "g6": 28.2449, "g7": 3.087946,
       "g8": 0.673019, "s1": -5.61, "s2": -7.06, "s3": -18.848, "s4": -17.751, "s6": -26.347841,
       "s7": -2.9925258, "s8": -0.691740}
HOME = {f"{k}{i+1}": i for k in "gs" for i in range(8) if f"{k}{i+1}" in PUB}


def lines(t, f, count=8):
    """Strongest quasi-periodic terms of f(t): Hann window, peak refinement, joint amplitude refit."""
    n = t.size
    w = 1 - np.cos(2 * np.pi * np.arange(n) / (n - 1))
    tc = t - t.mean()
    dt = t[1] - t[0]
    nfft = 1 << 20
    bin_w = 2 * np.pi / (nfft * dt)
    nus, amps, res = [], None, f.copy()
    for _ in range(count):
        spec = np.fft.fft(w * res, nfft)
        k = np.argmax(np.abs(spec))
        nu = 2 * np.pi * np.fft.fftfreq(nfft, dt)[k]
        sol = minimize_scalar(lambda x: -np.abs(np.sum(w * res * np.exp(-1j * x * tc))),
                              bounds=(nu - bin_w, nu + bin_w), method="bounded", options={"xatol": 1e-12})
        nus.append(sol.x)
        basis = np.exp(1j * np.outer(tc, nus))
        sw = np.sqrt(w)
        amps = np.linalg.lstsq(basis * sw[:, None], f * sw, rcond=None)[0]
        res = f - basis @ amps
    order = np.argsort(-np.abs(amps))
    return np.array(nus)[order] * RAD_YR, np.abs(amps)[order]


def analyse(mode):
    d = np.load(IN / f"elements_{mode}.npz")
    t, el = d["t"], d["el"]
    out, tables = {}, {}
    for kind in "gs":
        for j in range(8):
            if kind == "g":
                f = el[:, j, 0] * np.exp(1j * el[:, j, 1])
            else:
                f = np.sin(el[:, j, 2] / 2) * np.exp(1j * el[:, j, 3])
            tables[kind, j] = lines(t, f, 10)
    # Identification uses only which planet each mode dominates, never the published value:
    # take the strongest not-yet-claimed line in that planet's series (see CRITERIA.md).
    def strongest(kind, planet, count):
        nu, a = tables[kind, planet]
        ranked = [i for i in range(len(nu)) if abs(nu[i]) > 0.05]       # skip the constant term
        free = [i for i in ranked
                if all(abs(nu[i] - m["value"]) > 0.1 for k, m in out.items() if k[0] == kind)]
        return [dict(value=float(nu[i]), rank=ranked.index(i) + 1, amplitude=float(a[i])) for i in free[:count]]

    for name in ("g5", "g6", "g7", "g8", "g1", "g2", "g4", "g3", "s6", "s7", "s8"):
        out[name] = strongest(name[0], HOME[name], 1)[0]
    # two modes share each of Mercury and Mars in inclination; they are labelled by size, |s1|<|s2|, |s3|>|s4|
    out["s1"], out["s2"] = sorted(strongest("s", 0, 2), key=lambda m: abs(m["value"]))
    out["s4"], out["s3"] = sorted(strongest("s", 3, 2), key=lambda m: abs(m["value"]))
    return {k: out[k] for k in PUB}, tables, d


gr, tables, d = analyse("gr")
nogr, _, d2 = analyse("nogr")
print(f"integration: {float(d['myr'])} Myr, dt {float(d['dt_days'])} d, rebound {d['rebound']}, reboundx {d['reboundx']}")
print(f"wall time: with GR {float(d['seconds']):.0f} s, without {float(d2['seconds']):.0f} s; "
      f"max |dE/E| {float(d['energy_error']):.1e}")
for nm, j in (("Mercury", 0), ("EMB", 2), ("Jupiter", 4)):
    e = d["el"][:, j, 0]
    print(f"{nm:8s} eccentricity over the run: {e.min():.4f} to {e.max():.4f}")
print(f"\n{'':4s} {'La2010a':>12s} {'computed':>12s} {'diff':>9s} {'rank':>4s} {'no GR':>12s} {'GR shift':>9s}")
for name, v in PUB.items():
    c, n = gr[name]["value"], nogr[name]["value"]
    print(f"{name:4s} {v:12.6f} {c:12.6f} {c-v:+9.4f} {gr[name]['rank']:4d} {n:12.6f} {c-n:+9.4f}")
outer = ["g5", "g6", "g7", "g8", "s6", "s7", "s8"]
inner = ["g1", "g2", "g3", "g4", "s1", "s2", "s3", "s4"]
p1 = all(abs(gr[k]["value"] - PUB[k]) < 0.02 for k in outer)
p2 = all(abs(gr[k]["value"] - PUB[k]) < 0.2 for k in inner)
shift = gr["g1"]["value"] - nogr["g1"]["value"]
p3 = abs(shift - 0.43) < 0.07 and all(abs(gr[k]["value"] - nogr[k]["value"]) < 0.01 for k in ("g5", "g6", "g7", "g8"))
verdict = {True: "PASS", False: "FAIL"}
print(f"{verdict[p1]}  P1  g5-g8, s6-s8 within 0.02 arcsec/yr: largest difference "
      f"{max(abs(gr[k]['value'] - PUB[k]) for k in outer):.4f}")
print(f"{verdict[p2]}  P2  g1-g4, s1-s4 within 0.2 arcsec/yr: largest difference "
      f"{max(abs(gr[k]['value'] - PUB[k]) for k in inner):.4f}")
print(f"{verdict[p3]}  P3  relativity raises g1 by 0.43 +/- 0.07 and moves g5-g8 under 0.01: g1 shift {shift:.3f}")
j15 = gr["g2"]["value"] - gr["g5"]["value"]
print(f"g2 - g5 = {j15:.4f} arcsec/yr, period {1296000/j15/1000:.1f} kyr")
json.dump(dict(gr=gr, nogr=nogr, published=PUB, passed=[bool(p1), bool(p2), bool(p3)],
               shift_g1=shift), open(OUT / "frequencies.json", "w"), indent=1)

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
fig, (top, bot) = plt.subplots(2, 1, gridspec_kw={"height_ratios": [1.55, 1]})
t = d["t"]
w = 1 - np.cos(2 * np.pi * np.arange(t.size) / (t.size - 1))
nfft = 1 << 18
for j, label, colour in ((0, "Mercury", GREY), (2, "Earth-Moon barycentre", NAVY)):
    f = d["el"][:, j, 0] * np.exp(1j * d["el"][:, j, 1])
    sp = np.abs(np.fft.fftshift(np.fft.fft(w * f, nfft))) / w.sum()
    x = np.fft.fftshift(np.fft.fftfreq(nfft, t[1] - t[0])) * 1296000
    m = (x > 0) & (x < 32)
    top.semilogy(x[m], sp[m], color=colour, lw=1.2, label=f"{label}, e exp(i$\\varpi$)")
for k in range(1, 9):
    v = PUB[f"g{k}"]
    top.axvline(v, color=GOLD, lw=1.1, alpha=0.9, zorder=0, label="published (La2010a)" if k == 1 else None)
    dx = {1: 0.25, 2: 0.25, 3: -0.55, 4: 0.3, 5: -0.55, 6: 0.25, 7: -0.6, 8: 0.2}[k]
    top.text(v + dx, 0.17, f"$g_{k}$", fontsize=10, color=NAVY)
top.set_xlim(0, 32)
top.set_ylim(2e-6, 0.4)
top.set_ylabel("amplitude")
top.set_xlabel("frequency (arcsec per year)")
top.legend(frameon=False, fontsize=9.5, loc="upper left", bbox_to_anchor=(0.595, 0.99))
top.set_title("Secular frequencies from 10 Myr of N-body integration of the Solar System", fontsize=14)
names = list(PUB)
xs = np.arange(len(names))
bot.axhline(0, color=GOLD, lw=1.6, label="published")
bot.plot(xs, [nogr[k]["value"] - PUB[k] for k in names], "o", mfc="none", color=GREY, ms=7, label="computed, no relativity")
bot.plot(xs, [gr[k]["value"] - PUB[k] for k in names], "o", color=NAVY, ms=6, label="computed, with relativity")
bot.set_xticks(xs, [f"${k[0]}_{k[1]}$" for k in names])
bot.set_ylabel("computed $-$ published\n(arcsec/yr)", fontsize=10)
lo = min(-0.5, min(nogr[k]["value"] - PUB[k] for k in names) - 0.08)
bot.set_ylim(lo, 0.3)
bot.legend(frameon=False, fontsize=9, ncol=3, loc="upper right")
fig.tight_layout()
fig.savefig(OUT / "astronomy-theory.png")
print(f"analysis {time.time()-T0:.0f} s")
```

After the recorded run, one line of `analyse.py` was changed to move the figure legend. The analysis was repeated on the run's saved elements and printed identical numbers; the figure published with this receipt is from that repeat.

## Output

```text
gr:  0.00 Myr,      0 s, |dE/E| max 0.0e+00nogr:  0.00 Myr,      0 s, |dE/E| max 0.0e+00

nogr:  1.00 Myr,     48 s, |dE/E| max 2.2e-11
gr:  1.00 Myr,     50 s, |dE/E| max 1.6e-09
nogr:  2.00 Myr,     93 s, |dE/E| max 2.2e-11
gr:  2.00 Myr,     96 s, |dE/E| max 1.7e-09
nogr:  3.00 Myr,    140 s, |dE/E| max 5.1e-11
gr:  3.00 Myr,    145 s, |dE/E| max 1.7e-09
nogr:  4.00 Myr,    184 s, |dE/E| max 5.1e-11
gr:  4.00 Myr,    190 s, |dE/E| max 1.7e-09
nogr:  5.00 Myr,    227 s, |dE/E| max 5.1e-11
gr:  5.00 Myr,    234 s, |dE/E| max 1.7e-09
nogr:  6.00 Myr,    270 s, |dE/E| max 5.1e-11
gr:  6.00 Myr,    280 s, |dE/E| max 1.7e-09
nogr:  7.00 Myr,    314 s, |dE/E| max 5.1e-11
gr:  7.00 Myr,    325 s, |dE/E| max 1.7e-09
nogr:  8.00 Myr,    359 s, |dE/E| max 5.1e-11
gr:  8.00 Myr,    371 s, |dE/E| max 1.7e-09
nogr:  9.00 Myr,    402 s, |dE/E| max 5.1e-11
gr:  9.00 Myr,    416 s, |dE/E| max 1.7e-09
nogr: 10.00 Myr,    445 s, |dE/E| max 5.1e-11
nogr: done in 445 s
gr: 10.00 Myr,    460 s, |dE/E| max 1.7e-09
gr: done in 460 s
integrations finished after 465 s
integration: 10.0 Myr, dt 8.0 d, rebound 5.2.3, reboundx 5.1.0
wall time: with GR 460 s, without 445 s; max |dE/E| 1.7e-09
Mercury  eccentricity over the run: 0.1098 to 0.3007
EMB      eccentricity over the run: 0.0003 to 0.0618
Jupiter  eccentricity over the run: 0.0252 to 0.0618

          La2010a     computed      diff rank        no GR  GR shift
g1       5.590000     5.520062   -0.0699    1     5.213011   +0.3071
g2       7.453000     7.434805   -0.0182    1     7.335149   +0.0997
g3      17.368000    17.378131   +0.0101    4    17.316096   +0.0620
g4      17.916000    17.933758   +0.0178    1    17.859921   +0.0738
g5       4.257482     4.257433   -0.0000    1     4.256901   +0.0005
g6      28.244900    28.245247   +0.0003    1    28.245032   +0.0002
g7       3.087946     3.087714   -0.0002    2     3.087710   +0.0000
g8       0.673019     0.672016   -0.0010    1     0.672022   -0.0000
s1      -5.610000    -5.612811   -0.0028    2    -5.505412   -0.1074
s2      -7.060000    -7.055695   +0.0043    1    -6.799791   -0.2559
s3     -18.848000   -18.850536   -0.0025    2   -18.861066   +0.0105
s4     -17.751000   -17.733819   +0.0172    1   -17.738263   +0.0044
s6     -26.347841   -26.347837   +0.0000    1   -26.347867   +0.0000
s7      -2.992526    -2.992909   -0.0004    1    -2.992955   +0.0000
s8      -0.691740    -0.692366   -0.0006    1    -0.692373   +0.0000
PASS  P1  g5-g8, s6-s8 within 0.02 arcsec/yr: largest difference 0.0010
PASS  P2  g1-g4, s1-s4 within 0.2 arcsec/yr: largest difference 0.0699
FAIL  P3  relativity raises g1 by 0.43 +/- 0.07 and moves g5-g8 under 0.01: g1 shift 0.307
g2 - g5 = 3.1774 arcsec/yr, period 407.9 kyr
analysis 12 s
first light wall time 539 s
```

## Packages installed

```text
certifi==2026.11.20, charset-normalizer==3.5.3, contourpy==1.4.0, cycler==0.12.1, fonttools==4.69.1, idna==3.21, kiwisolver==1.5.1, matplotlib==3.11.2, numpy==2.5.5, packaging==26.4, pillow==13.0.0, pyparsing==3.3.3, python-dateutil==4.0.0, rebound==5.2.3, reboundx==5.1.0, requests==2.34.2, scipy==1.18.1, tzdata==2026.6, urllib3==2.8.0
```

## Time and size

Apple silicon laptop, 10 cores, 16 GB, internal SSD, while other jobs were running (one-minute load average 58 at the start, 67 at the end). uv 0.13.1.

- Empty folder to result: 549 s.
- Integrations, run in parallel: 460 s with relativity, 445 s without; 465 s together including start-up.
- Frequency analysis and figure: 12 s.
- Download: under 100 MB, nearly all Python and packages.

On a loaded machine this sits just under ten minutes. An idle one will be faster; that has not been measured here.

## Second-agent review, 2026-12-04

Review snapshot before the rework below. Later sections provide the missing bench probe, saved-step comparison and cold timing provenance. They do not establish a fresh integration or a published source for the full relativity tolerance.

Opened the full text at https://arxiv.org/pdf/1103.1084, page 9, Table 6, La2010a: g5 4.257482, g6 28.2449, s6 -26.347841 arcsec/yr. All fifteen reference frequencies match the table at the precision printed by the script. The separate 0.43 +/- 0.07 relativity-shift target is a recorded criterion; its source is not supplied or verified. The journal DOI returned HTTP 403; the full arXiv paper was accessible.

All computed values in the pack's First light and page firstLight block trace to Output. The page's 9 minutes rounds the recorded 549 s. No analysis was rerun. All pack Sources and page bench/data URLs were opened and resolved to the named sources. `yt` and `astroquery` are absent from this receipt's installed packages. The full scripts are present, but the original lock file, exact cold-run cache/environment commands, step-5 comparison output and timing transcript are not included. The current managed-script command resolves an environment again; the claim that its later cutoff reproduces the original lock was not independently tested. Cache and managed-Python locations must be configured inside the bench before a future run.

The original identification selected the line nearest the published value among the six strongest, choosing Mercury's sixth strongest line, 5.637, instead of the strongest, 5.520. The amended rule avoids consulting published frequencies, but was chosen after seeing the earlier results. Retain that history; this review does not establish prospective or independent validation.

## Bench probe

### 2026-12-04 rework

One shared environment covers all four astronomy C benches. The command below was run once, sequentially, and this exact script and output are recorded in each receipt. Small synthetic calls establish working imports and APIs, not scientific acceptance of every menu task. Astroquery constructs a Horizons request without sending it; yt measures a synthetic cube; emcee samples a synthetic Gaussian. The jplephem call opens the existing recorded `cold/solar-system/data/de440s.bsp`; populate that file using the solar-system receipt's kernel download before repeating this shared probe. No new science-data download was needed.

Setup saved as `rework_env.sh`, sourced from the run root:

```sh
# Source from the astronomy C run root. All newly written state stays here.
export UV_CACHE_DIR="$PWD/uv-cache"
export UV_PYTHON_INSTALL_DIR="$PWD/uv-python"
unset UV_PYTHON_PREFERENCE
export XDG_CACHE_HOME="$PWD/cache/xdg"
export XDG_CONFIG_HOME="$PWD/cache/config"
export MPLCONFIGDIR="$PWD/cache/mpl"
export TMPDIR="$PWD/tmp"
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
mkdir -p rework cache/mpl cache/xdg cache/config tmp
```

Exact command:

```sh
source rework_env.sh
uv run --managed-python --script bench_probe.py > rework/bench-probe.log 2>&1
```

An initial invocation failed before Python started because `--managed-python` conflicts with the inherited `UV_PYTHON_PREFERENCE`. The setup above removes that conflict. No package failure was hidden.

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = [
#   "numpy==2.5.5", "scipy==1.18.1", "astropy==8.0.3", "matplotlib==3.11.2",
#   "requests==2.34.2", "jplephem==2.24", "rebound==5.2.3", "reboundx==5.1.0",
#   "astroquery==0.4.12", "yt==4.4.4", "ccdproc==2.5.1", "photutils==3.1.1",
#   "astroplan==0.10.1", "lightkurve==2.6.0", "batman-package==2.5.3",
#   "setuptools==84.2.1", "emcee==3.1.6",
# ]
# ///
"""Shared small-call probe for the four astronomy C benches. Run from the run root."""
import os
from pathlib import Path
import subprocess
import sys
import time
import warnings
from importlib.metadata import version

ROOT = Path(__file__).resolve().parent
START = time.monotonic()
def portable_warning(message, category, filename, lineno, file=None, line=None):
    return f"{Path(filename).relative_to(ROOT)}:{lineno}: {category.__name__}: {message}\n"
warnings.formatwarning = portable_warning
for package in ("astropy", "lightkurve", "astroquery"):
    for variable in ("XDG_CACHE_HOME", "XDG_CONFIG_HOME"):
        (Path(os.environ[variable]) / package).mkdir(parents=True, exist_ok=True)
os.environ["MPLBACKEND"] = "Agg"
print("Python", sys.version.split()[0], flush=True)

import setuptools
from setuptools import Distribution
print("setuptools", version("setuptools"), "distribution", Distribution({"name": "probe"}).get_name(), flush=True)
import numpy as np
print("numpy", np.__version__, "dot", np.dot([1, 2], [3, 4]), flush=True)
import scipy
from scipy.optimize import least_squares
print("scipy", scipy.__version__, "least_squares", least_squares(lambda x: x - 2, [0.0]).x.tolist(), flush=True)
import astropy
from astropy import units as u
from astropy.coordinates import EarthLocation, SkyCoord
from astropy.time import Time
from astropy.utils import iers
iers.conf.auto_download = False
print("astropy", astropy.__version__, "au_km", u.au.to(u.km), flush=True)
import matplotlib
from matplotlib.figure import Figure
fig = Figure()
fig.subplots().plot([0, 1], [0, 1])
fig.savefig(ROOT / "rework" / "probe.png")
print("matplotlib", matplotlib.__version__, "saved rework/probe.png", flush=True)
import requests
prepared = requests.Request("GET", "https://example.org/", params={"probe": 1}).prepare()
print("requests", requests.__version__, "prepared", prepared.method, flush=True)
import jplephem
from jplephem.spk import SPK
with SPK.open(ROOT / "cold" / "solar-system" / "data" / "de440s.bsp") as kernel:
    p = kernel[0, 3].compute(2451545.0)
print("jplephem", jplephem.__version__, "DE440s EMB position km", np.round(p, 3).tolist(), flush=True)
import rebound
sim = rebound.Simulation()
sim.add(m=1)
sim.add(m=1e-3, a=1)
sim.integrate(1.0)
print("rebound", rebound.__version__, "integrated t", sim.t, flush=True)
import reboundx
extra = reboundx.Extras(sim)
force = extra.load_force("gr_potential")
extra.add_force(force)
force.params["c"] = 10000.0
sim.integrate(1.1)
print("reboundx", reboundx.__version__, "gr_potential integrated t", sim.t, flush=True)
import astroquery
from astroquery.jplhorizons import Horizons
payload = Horizons(id="136199", location="I41", epochs=[2458400.5]).ephemerides(get_query_payload=True)
print("astroquery", astroquery.__version__, "Horizons payload", payload["EPHEM_TYPE"], flush=True)
import yt
yt.set_log_level(40)
ds = yt.load_uniform_grid({("gas", "density"): (np.ones((8, 8, 8)), "g/cm**3")}, (8, 8, 8), length_unit="cm")
mass = ds.all_data().quantities.total_quantity(("gas", "mass")).to_value("g")
print("yt", yt.__version__, "uniform cube mass g", float(mass), flush=True)
import ccdproc
from astropy.nddata import CCDData
corrected = ccdproc.subtract_bias(CCDData(np.full((8, 8), 10.0), unit="adu"), CCDData(np.full((8, 8), 2.0), unit="adu"))
print("ccdproc", ccdproc.__version__, "bias-subtracted mean ADU", float(corrected.data.mean()), flush=True)
import photutils
from photutils.aperture import CircularAperture, aperture_photometry
phot = aperture_photometry(np.ones((16, 16)), CircularAperture((8, 8), r=2))
print("photutils", photutils.__version__, "unit-image aperture sum", float(phot["aperture_sum"][0]), flush=True)
import astroplan
observer = astroplan.Observer(location=EarthLocation.from_geodetic(-70.404*u.deg, -24.627*u.deg, 2635*u.m), name="Paranal")
target = astroplan.FixedTarget(coord=SkyCoord(0*u.deg, -30*u.deg), name="probe")
altitude = observer.altaz(Time("2026-12-04T04:00:00"), target).alt.deg
print("astroplan", astroplan.__version__, "Paranal target altitude deg", float(altitude), flush=True)
import lightkurve as lk
lk.conf.cache_dir = str(Path(os.environ["XDG_CACHE_HOME"]) / "lightkurve")
lc = lk.LightCurve(time=np.arange(9), flux=np.ones(9))
print("lightkurve", lk.__version__, "normalized flux mean", float(lc.normalize().flux.mean().value), flush=True)
import batman
params = batman.TransitParams()
params.t0, params.per, params.rp, params.a, params.inc = 0.0, 1.0, 0.1, 5.0, 90.0
params.ecc, params.w, params.u, params.limb_dark = 0.0, 90.0, [0.2, 0.3], "quadratic"
flux = batman.TransitModel(params, np.array([0.0, 0.25])).light_curve(params)
print("batman-package", version("batman-package"), "model flux", flux.tolist(), flush=True)
import emcee
np.random.seed(20261204)
sampler = emcee.EnsembleSampler(8, 1, lambda x: -0.5*np.sum(x*x))
sampler.run_mcmc(np.linspace(-1, 1, 8).reshape(8, 1), 20, progress=False)
print("emcee", emcee.__version__, "chain shape", sampler.get_chain().shape, "mean acceptance", float(sampler.acceptance_fraction.mean()), flush=True)
for args in (["uv", "--version"], ["gzip", "--version"]):
    result = subprocess.run(args, check=True, capture_output=True, text=True)
    print(args[0], "version command:", (result.stdout + result.stderr).strip() or "no version string returned; exit 0", flush=True)
compressed = subprocess.run(["gzip", "-c"], input=b"bench probe\n", check=True, capture_output=True).stdout
restored = subprocess.run(["gzip", "-dc"], input=compressed, check=True, capture_output=True).stdout
assert restored == b"bench probe\n"
print("gzip compression/decompression round trip", len(restored), "bytes", flush=True)
print("ALL BENCH CALLS PASS; seconds", round(time.monotonic()-START, 3), flush=True)
```

Combined output as recorded:

```text
Python 3.12.15
setuptools 84.2.1 distribution probe
numpy 2.5.5 dot 11
scipy 1.18.1 least_squares [2.0]
astropy 8.0.3 au_km 149597870.7
matplotlib 3.11.2 saved rework/probe.png
requests 2.34.2 prepared GET
jplephem 2.24 DE440s EMB position km [-27570283.695, 132358140.388, 57417728.597]
rebound 5.2.3 integrated t 1.0
reboundx 5.1.0 gr_potential integrated t 1.1
astroquery 0.4.12 Horizons payload OBSERVER
yt 4.4.4 uniform cube mass g 1.0
ccdproc 2.5.1 bias-subtracted mean ADU 8.0
photutils 3.1.1 unit-image aperture sum 12.566370614359172
astroplan 0.10.1 Paranal target altitude deg 35.07788907580427
uv-cache/environments-v2/bench-probe-af169753b32835d9/lib/python3.12/site-packages/lightkurve/prf/__init__.py:7: UserWarning: Warning: the tpfmodel submodule is not available without oktopus installed, which requires a current version of autograd. See #1452 for details.
lightkurve 2.6.0 normalized flux mean 1.0
batman-package 2.5.3 model flux [0.9886849435400444, 1.0]
emcee 3.1.6 chain shape (20, 8, 1) mean acceptance 0.90625
uv version command: uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
gzip version command: Apple gzip 475
gzip compression/decompression round trip 12 bytes
ALL BENCH CALLS PASS; seconds 5.073
```

## Saved-step reanalysis and relativity source

### 2026-12-04 rework

The original five-day integrations were not repeated: their retained logs record 663 s with GR and 641 s without GR, each beyond this rework's ten-minute process limit. The previous blanket convergence claim is removed. Instead, the following short run reanalyses the saved five-day and eight-day arrays using the original amended frequency-identification function. It checks that the saved initial GM and state arrays are exactly equal, checks the recorded five-day step, ten-Myr span and package versions, and prints all fifteen frequencies for both force settings. This establishes the displayed comparison of recorded arrays, not a newly executed pair of integrations or independent validation of the original identification choice.

The maximum differences are 0.000007120 arcsec/yr with GR and 0.000011039 without GR. The latter is above the formerly claimed 0.00001 bound. This corrects the convergence wording; it does not change P1, P2, P3 or the original partial outcome.

Setup: source the `rework_env.sh` recorded under Bench probe. Exact command:

```sh
source rework_env.sh
uv run --managed-python --script rework/theory/convergence.py > rework/theory/convergence.log 2>&1
```

Full comparison script:

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1", "matplotlib==3.11.2"]
# ///
"""Frequency analysis of the integrated orbits and comparison with Laskar et al. (2011), Table 6."""
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar
import matplotlib
matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt

T0 = time.time()
ROOT = Path(__file__).resolve().parents[2]
IN = ROOT / "cold" / "theory" / "data"
OUT = ROOT / "rework" / "theory"
OUT.mkdir(parents=True, exist_ok=True)
RAD_YR = 180 / np.pi * 3600            # rad/yr -> arcsec/yr
PLANETS = ["Mercury", "Venus", "EMB", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune"]
# La2010a column of Table 6, arcsec/yr
PUB = {"g1": 5.59, "g2": 7.453, "g3": 17.368, "g4": 17.916, "g5": 4.257482, "g6": 28.2449, "g7": 3.087946,
       "g8": 0.673019, "s1": -5.61, "s2": -7.06, "s3": -18.848, "s4": -17.751, "s6": -26.347841,
       "s7": -2.9925258, "s8": -0.691740}
HOME = {f"{k}{i+1}": i for k in "gs" for i in range(8) if f"{k}{i+1}" in PUB}


def lines(t, f, count=8):
    """Strongest quasi-periodic terms of f(t): Hann window, peak refinement, joint amplitude refit."""
    n = t.size
    w = 1 - np.cos(2 * np.pi * np.arange(n) / (n - 1))
    tc = t - t.mean()
    dt = t[1] - t[0]
    nfft = 1 << 20
    bin_w = 2 * np.pi / (nfft * dt)
    nus, amps, res = [], None, f.copy()
    for _ in range(count):
        spec = np.fft.fft(w * res, nfft)
        k = np.argmax(np.abs(spec))
        nu = 2 * np.pi * np.fft.fftfreq(nfft, dt)[k]
        sol = minimize_scalar(lambda x: -np.abs(np.sum(w * res * np.exp(-1j * x * tc))),
                              bounds=(nu - bin_w, nu + bin_w), method="bounded", options={"xatol": 1e-12})
        nus.append(sol.x)
        basis = np.exp(1j * np.outer(tc, nus))
        sw = np.sqrt(w)
        amps = np.linalg.lstsq(basis * sw[:, None], f * sw, rcond=None)[0]
        res = f - basis @ amps
    order = np.argsort(-np.abs(amps))
    return np.array(nus)[order] * RAD_YR, np.abs(amps)[order]


def analyse(mode):
    d = np.load(IN / f"elements_{mode}.npz")
    t, el = d["t"], d["el"]
    out, tables = {}, {}
    for kind in "gs":
        for j in range(8):
            if kind == "g":
                f = el[:, j, 0] * np.exp(1j * el[:, j, 1])
            else:
                f = np.sin(el[:, j, 2] / 2) * np.exp(1j * el[:, j, 3])
            tables[kind, j] = lines(t, f, 10)
    # Identification uses only which planet each mode dominates, never the published value:
    # take the strongest not-yet-claimed line in that planet's series (see CRITERIA.md).
    def strongest(kind, planet, count):
        nu, a = tables[kind, planet]
        ranked = [i for i in range(len(nu)) if abs(nu[i]) > 0.05]       # skip the constant term
        free = [i for i in ranked
                if all(abs(nu[i] - m["value"]) > 0.1 for k, m in out.items() if k[0] == kind)]
        return [dict(value=float(nu[i]), rank=ranked.index(i) + 1, amplitude=float(a[i])) for i in free[:count]]

    for name in ("g5", "g6", "g7", "g8", "g1", "g2", "g4", "g3", "s6", "s7", "s8"):
        out[name] = strongest(name[0], HOME[name], 1)[0]
    # two modes share each of Mercury and Mars in inclination; they are labelled by size, |s1|<|s2|, |s3|>|s4|
    out["s1"], out["s2"] = sorted(strongest("s", 0, 2), key=lambda m: abs(m["value"]))
    out["s4"], out["s3"] = sorted(strongest("s", 3, 2), key=lambda m: abs(m["value"]))
    return {k: out[k] for k in PUB}, tables, d


# Reanalyse saved arrays using the exact amended identification function above.
from hashlib import sha256
eight = {}
for mode in ("gr", "nogr"):
    values, _, d = analyse(mode)
    assert float(d["dt_days"]) == 8.0
    eight[mode] = values
    print(f"reference {mode}: dt={float(d['dt_days']):g} d, span={float(d['myr']):g} Myr, saved rebound={str(d['rebound'])}, reboundx={str(d['reboundx'])}")
IN = ROOT / "prior/work/theory/out"
with np.load(ROOT / "cold/theory/data/initial_conditions.npz") as ic8, np.load(IN / "initial_conditions.npz") as ic5:
    same = all(np.array_equal(ic8[key], ic5[key]) for key in ("gm", "state"))
    print("initial GM and state arrays exactly equal:", same)
    assert same
print("Reanalysis of recorded 5-day arrays, not a fresh integration")
for mode in ("gr", "nogr"):
    five, _, d = analyse(mode)
    assert float(d["dt_days"]) == 5.0 and float(d["myr"]) == 10.0
    assert str(d["rebound"]) == "5.2.3" and str(d["reboundx"]) == "5.1.0"
    print(f"recorded {mode}: dt={float(d['dt_days']):g} d, span={float(d['myr']):g} Myr, saved integration seconds={float(d['seconds']):.3f}")
    print("5-day array SHA-256", sha256((IN / f"elements_{mode}.npz").read_bytes()).hexdigest())
    print("mode    frequency    step5_arcsec_per_yr    step8_arcsec_per_yr    step5_minus_step8")
    differences = []
    for name in PUB:
        a, b = five[name]["value"], eight[mode][name]["value"]
        differences.append(abs(a-b))
        print(f"{mode:5s} {name:5s} {a:21.9f} {b:21.9f} {a-b:+.9f}")
    print(mode, "maximum absolute frequency difference arcsec/yr", f"{max(differences):.9f}")
print("saved-array reanalysis seconds", round(time.time()-T0, 3))

```

Output as printed:

```text
reference gr: dt=8 d, span=10 Myr, saved rebound=5.2.3, reboundx=5.1.0
reference nogr: dt=8 d, span=10 Myr, saved rebound=5.2.3, reboundx=5.1.0
initial GM and state arrays exactly equal: True
Reanalysis of recorded 5-day arrays, not a fresh integration
recorded gr: dt=5 d, span=10 Myr, saved integration seconds=662.160
5-day array SHA-256 53e2f30cdfc439509bb4285423155f34b558890905b5553afbffc416a3059b81
mode    frequency    step5_arcsec_per_yr    step8_arcsec_per_yr    step5_minus_step8
gr    g1              5.520062354           5.520062435 -0.000000080
gr    g2              7.434805820           7.434805322 +0.000000498
gr    g3             17.378137584          17.378131096 +0.000006489
gr    g4             17.933765560          17.933758440 +0.000007120
gr    g5              4.257433287           4.257433257 +0.000000031
gr    g6             28.245249614          28.245247082 +0.000002532
gr    g7              3.087714454           3.087714451 +0.000000003
gr    g8              0.672016039           0.672016039 +0.000000000
gr    s1             -5.612811711          -5.612810867 -0.000000844
gr    s2             -7.055696147          -7.055695109 -0.000001038
gr    s3            -18.850537498         -18.850535981 -0.000001517
gr    s4            -17.733821895         -17.733818713 -0.000003183
gr    s6            -26.347837377         -26.347837077 -0.000000300
gr    s7             -2.992908825          -2.992908827 +0.000000001
gr    s8             -0.692366143          -0.692366143 +0.000000001
gr maximum absolute frequency difference arcsec/yr 0.000007120
recorded nogr: dt=5 d, span=10 Myr, saved integration seconds=640.430
5-day array SHA-256 2897f015af1dd8d14145e5df6bff8b0cae4a0640e14e54e76628bb1e32becaa4
mode    frequency    step5_arcsec_per_yr    step8_arcsec_per_yr    step5_minus_step8
nogr  g1              5.213011184           5.213010701 +0.000000483
nogr  g2              7.335149273           7.335148831 +0.000000442
nogr  g3             17.316103387          17.316095707 +0.000007680
nogr  g4             17.859932121          17.859921082 +0.000011039
nogr  g5              4.256900696           4.256900660 +0.000000036
nogr  g6             28.245033761          28.245031675 +0.000002086
nogr  g7              3.087709573           3.087709569 +0.000000004
nogr  g8              0.672021628           0.672021628 +0.000000000
nogr  s1             -5.505412987          -5.505411504 -0.000001484
nogr  s2             -6.799791615          -6.799790890 -0.000000725
nogr  s3            -18.861069113         -18.861065870 -0.000003243
nogr  s4            -17.738261880         -17.738262707 +0.000000828
nogr  s6            -26.347867392         -26.347867094 -0.000000298
nogr  s7             -2.992955160          -2.992955161 +0.000000001
nogr  s8             -0.692372829          -0.692372830 +0.000000001
nogr maximum absolute frequency difference arcsec/yr 0.000011039
saved-array reanalysis seconds 18.952
```

Source search: the queries `Mercury g1 general relativity secular frequency 0.43 arcsec year Laskar` and `"g1" "0.43" "0.07" relativity` led to Laskar 2008, "Chaotic diffusion in the Solar System", Icarus 196, 1-15, DOI 10.1016/j.icarus.2008.02.017. Opened the complete published PDF at https://faculty.wcas.northwestern.edu/yoram/teaching/astron441planets/00web/laskar2008.pdf. Section 3.4, page 7, states "with a contribution of 0.43″/yr from general relativity." That supports the central scale. No source was verified for the complete 0.43 +/- 0.07 target, including its tolerance; it remains the original author's acceptance criterion, not a quoted published uncertainty. The pack, receipt and page disclose this distinction. The criterion and its original failure are unchanged.

## Timing interpretation

### 2026-12-04 rework

The original cold-run timing file was recovered and read in this session:

```text
date Fri Dec  4 01:49:41 PST 2026
exit 0
wall_seconds 549
load_before  1:40  up  1:11, 2 users, load averages: 58.09 54.99 48.24
load_after  1:49  up  1:20, 2 users, load averages: 67.08 64.44 56.89
uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
```

The 549 s wall measurement covers environment construction plus the first result, starting with an empty run folder, an empty uv cache and no managed Python in that folder. The internal script timers printed earlier cover only the scripts, so they are shorter. The page displays ceil(549/60) = 10 whole minutes. This is the original cold timing, not the later warm probe or plot rerun; no new cold time is claimed.

The original runner saved its locked scripts and package logs. From each cold bench it invoked `uv run --locked --script work/first-light/first_light.py` with `UV_PYTHON_PREFERENCE=only-managed`, `UV_CACHE_DIR=uv-cache`, `UV_PYTHON_INSTALL_DIR=uv-python`, `TMPDIR=tmp`, `MPLCONFIGDIR=cache/mpl`, `XDG_CACHE_HOME=cache`, and `XDG_CONFIG_HOME=cache/config` (absolute resolutions of these relative paths). It precreated the Lightkurve and Astropy cache/config package directories and used an isolated `home/` directory. These settings are recovered provenance, not a claim that the review had verified them earlier. The original lock is retained with the local run; it is not embedded in this public receipt.
