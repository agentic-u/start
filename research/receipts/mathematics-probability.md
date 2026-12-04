# Receipt: mathematics / probability

## Tracy-Widom moments by two routes and a sample

Run 2026-12-04, from an empty folder.

## Published values

- Bornemann, *On the numerical evaluation of distributions in random matrix theory: a review*, Markov Processes Relat. Fields 16 (2010) 803-866, Table 9 row F1(1; s) and Table 10 row F2(1; s), ten truncated digits. https://arxiv.org/abs/0904.1581
- F1: mean -1.2065335745, variance 1.6077810345, skewness 0.2934645240, excess kurtosis 0.1652429384.
- F2: mean -1.7710868074, variance 0.8131947928, skewness 0.2240842036, excess kurtosis 0.0934480876.

## Pass criterion, stated before running

All eight moments within 2e-10 of the table; the Fredholm determinant and Painlevé II routes agree to 1e-12 at 29 points on [-8, 6]; the Monte Carlo mean and variance of F2 within three standard errors.

## Verdict

PASS. All eight moments within 8.6e-11, the two routes within 1.3e-14, sample mean z = +0.17 and variance z = +0.67.

## What this does and does not establish

Numerical agreement to ten decimal places against the moment tables, plus agreement between two CDF methods at the stated points and a statistical check. None of it is a rigorous enclosure. The Monte Carlo uses n = 10⁶ through the leading 1200 × 1200 block of the Dumitriu-Edelman tridiagonal model, so it carries finite-size and truncation effects that were not separately bounded. Its mean -1.7706 has standard error 0.0029 and z = +0.17 against the published mean; its variance 0.8157 has estimated standard error 0.0038 and z = +0.67 against the published variance. The z-scores were computed before rounding the displayed estimates and errors.

## Second-agent review, 2026-12-04

PASS retained from the recorded output: all eight moment differences below 2e-10, both CDF differences below 1e-12 at all 29 points, and both Monte Carlo z-scores below 3 in absolute value. Opened Bornemann v5 full text, Appendix A.2, Tables 9 and 10, and found all eight entries as printed above. Table 8, p₂(0;s), gives variance 0.1799938776. Opened OEIS A001411 and found “Number of n-step self-avoiding walks on square lattice”, beginning 1, 4, 12, 36, 100; no enumeration is recorded here.

Every first-light result number traces to the output; the three-minute page time is the ceiling of the measured 164 seconds. Fifty digits is the Painlevé working precision, not a demonstrated accuracy. The moments are computed only by the determinant route; the second route compares CDFs, not moments. The samples are from a truncated block, not full million-dimensional matrices. The plot was inspected; its histogram legend omits that truncation, and was not edited under the review scope.

The wider bench's numba and networkx versions do not appear in this receipt's installed-version list, and wider-bench environment commands are absent. No sine-kernel, lattice or graph-enumeration script or output is recorded here. All Sources and page bench/data URLs were opened. No scripts were rerun; the chronology of the pre-run criteria was not independently established.

## Plot relabelling rerun, 2026-12-04

Regenerated the figure from the original recorded `tw.npz` and `tw.json`, without resampling or changing the computation. Only the title and histogram legend changed. The legend now states that these are 100,000 samples from the leading 1200 by 1200 block of the n = 1,000,000 GUE tridiagonal model. Numerical agreement remains the status; no new error bound or proof is claimed. The original plotting script remains in its original section.

Use the Bench probe environment and the original `style.py` below. The input arrays are the outputs of the recorded `tracy_widom.py` run; a stranger can regenerate them with that full script. Save this relabelled script as `src/plot_tw.py`:

```sh
uv run --managed-python --script src/plot_tw.py cold-uv/probability/work/first-light rework/probability.png
```

### Script used for this rerun

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "numpy==2.5.5",
#     "scipy==1.18.1",
#     "mpmath==1.3.0",
#     "matplotlib==3.11.2",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
import json
import sys

import numpy as np
from style import mpl, NAVY, GOLD, GREY
import matplotlib.pyplot as plt

work, out = sys.argv[1], sys.argv[2]
g = np.load(f"{work}/tw.npz")
d = json.load(open(f"{work}/tw.json"))

fig, (ax, bx) = plt.subplots(1, 2, gridspec_kw={"width_ratios": [1.8, 1]})
fig.subplots_adjust(left=0.075, right=0.975, top=0.84, bottom=0.12, wspace=0.34)
fig.suptitle("Tracy-Widom F2: numerical CDFs and truncated GUE edge samples", fontsize=14)

ax.hist(g["x"], bins=80, range=(-5.5, 2.5), density=True, color=GREY, alpha=0.55,
        label="100,000 samples, leading 1200 by 1200 block\nof the n = 1,000,000 GUE tridiagonal model")
ax.plot(g["ss"], g["dens"], color=NAVY, label="density from the Fredholm determinant")
ax.axvline(-1.7710868074, color=GOLD, label="published mean, -1.7710868074")
ax.set_xlim(-5.5, 2.5)
ax.set_ylim(0, 0.62)
ax.set_xlabel(r"$s = (\lambda_{max} - 2\sqrt{n})\, n^{1/6}$")
ax.set_ylabel("density")
ax.set_title(f"computed mean {d['ours']['F2'][0]:.10f}", fontsize=12)
ax.legend(frameon=False, fontsize=10, loc="upper left")

diffs = g["diffs"]
bx.semilogy(diffs[:, 0], np.maximum(diffs[:, 2], 1e-18), "o", color=NAVY, ms=4)
bx.axhline(1e-12, color=GREY, ls="--", lw=1)
bx.text(-7.8, 1.6e-12, "tolerance stated beforehand", fontsize=10)
bx.set_ylim(1e-18, 1e-11)
bx.set_xlabel("s")
bx.set_title(r"$|F_2$ determinant $-$ $F_2$ Painlevé II$|$", fontsize=12)

fig.savefig(out)
```

### Output and artifact check

No stdout; exit 0. uv stderr:

```text
Installed 13 packages in 2.22s
```

Measured environment preparation plus plotting: 8.230261 seconds, with rework caches already present. Inspected the figure and replaced the page's existing plot. It is 1200 by 672 pixels, 86187 bytes, saved with the original style and without `bbox_inches="tight"`.

SHA-256 of the recorded inputs:

- tw.npz: `5c1d585c58bd60811dcdde5b3b799cdcbcb7022763e80854e3f7d48303642b3f`
- tw.json: `cf5974a460ec2ec9df35d673fbd23199facced595d279445c254cd482385e1d6`

SHA-256 of the replaced figure: `78360b62bc4f5ea0dcd5a01248e9712ea276caba7d19bd5b7b825d07ec83cdf1`. Outcome remains pass; the original first-light timing and criteria are unchanged.

## Bench probe

2026-12-04 rework. This shared numeric probe covers the Python benches for analysis-pde, probability and dynamics. Every listed package was imported and called. The original first-light scripts and output above/below are retained unchanged.

From the bench root, save the script as `bench_probe.py`, create the cache directories named below, then use this recorded environment and argv. uv 0.13.1 was already installed; Python was managed by uv. This is a bench smoke test, not a new first-light cold timing.

```sh
mkdir -p rework/env/{tmp,uv-cache,uv-python,mpl,cache,numba,sage,ipython}
export TMPDIR="$PWD/rework/env/tmp"
export UV_CACHE_DIR="$PWD/rework/env/uv-cache"
export UV_PYTHON_INSTALL_DIR="$PWD/rework/env/uv-python"
export MPLCONFIGDIR="$PWD/rework/env/mpl"
export XDG_CACHE_HOME="$PWD/rework/env/cache"
export NUMBA_CACHE_DIR="$PWD/rework/env/numba"
export DOT_SAGE="$PWD/rework/env/sage"
export IPYTHONDIR="$PWD/rework/env/ipython"
export OPENBLAS_NUM_THREADS="1"
export OMP_NUM_THREADS="1"
export MKL_NUM_THREADS="1"
export VECLIB_MAXIMUM_THREADS="1"
export PYTHONDONTWRITEBYTECODE="1"
export UV_LINK_MODE="copy"
uv run --managed-python --script bench_probe.py
```

### bench_probe.py

```python
# /// script
# requires-python = "==3.12.15"
# dependencies = [
#   "python-flint==0.9.0", "mpmath==1.3.0", "numpy==2.5.5",
#   "scipy==1.18.1", "numba==0.68.1", "networkx==3.7", "matplotlib==3.11.2",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Small real calls for the analysis, probability and dynamics Python benches."""
import importlib.metadata as md
import platform
import flint
import mpmath
import numpy as np
import scipy
from scipy.integrate import solve_ivp
import numba
import networkx as nx
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

print("Python", platform.python_version())
for package in ("python-flint", "mpmath", "numpy", "scipy", "numba", "networkx", "matplotlib"):
    print(package, md.version(package))
print("FLINT", flint.__FLINT_VERSION__)
print("python-flint: sqrt(2)^2 contains 2:", (flint.arb(2).sqrt() ** 2).contains(2))
print("mpmath: integral x^2 on [0,1]:", mpmath.mp.quad(lambda x: x*x, [0, 1]))
print("numpy: eigenvalues diag(1,2):", np.linalg.eigvalsh(np.diag([1., 2.])).tolist())
sol = solve_ivp(lambda t, y: -y, (0., 1.), [1.], rtol=1e-9, atol=1e-12)
assert sol.success
print("scipy: y'=-y, y(1):", format(sol.y[0, -1], ".12f"))

@numba.njit
def sum_squares(n):
    total = 0
    for k in range(n):
        total += k*k
    return total

print("numba: compiled sum of squares 0..9:", sum_squares(10))
print("networkx: graph atlas size:", len(nx.graph_atlas_g()))
fig, ax = plt.subplots()
ax.plot([0, 1], [0, 1])
fig.canvas.draw()
print("matplotlib: rendered canvas:", fig.canvas.get_width_height())
plt.close(fig)
print("BENCH PROBE: PASS")
```

### Output

```text
Python 3.12.15
python-flint 0.9.0
mpmath 1.3.0
numpy 2.5.5
scipy 1.18.1
numba 0.68.1
networkx 3.7
matplotlib 3.11.2
FLINT 3.6.0
python-flint: sqrt(2)^2 contains 2: True
mpmath: integral x^2 on [0,1]: 0.333333333333333
numpy: eigenvalues diag(1,2): [1.0, 2.0]
scipy: y'=-y, y(1): 0.367879441249
numba: compiled sum of squares 0..9: 285
networkx: graph atlas size: 1253
matplotlib: rendered canvas: (640, 480)
BENCH PROBE: PASS
```

Exit 0; measured environment build plus probe: 107.168451 seconds. All package versions above are from this run. The probe's numerical and rendering examples are smoke tests, not scientific results or proofs.

## Numeric probe dependency resolution, 2026-12-04

After the successful bench probe, exported its complete 17-package resolution using the same environment exports:

```sh
uv export --script bench_probe.py --no-hashes --no-header --no-annotate
```

Stdout (exit 0):

```text
contourpy==1.4.0
cycler==0.12.1
fonttools==4.69.1
kiwisolver==1.5.1
llvmlite==0.50.0
matplotlib==3.11.2
mpmath==1.3.0
networkx==3.7
numba==0.68.1
numpy==2.5.5
packaging==26.4
pillow==13.0.0
pyparsing==3.3.3
python-dateutil==4.0.0
python-flint==0.9.0
scipy==1.18.1
tzdata==2026.6
```

The bench probe and this resolution close the earlier review's missing wider-bench package/setup evidence. The receipt retains that dated review as history. The new probe is not evidence of any unrecorded menu experiment.

## Environment

macOS 26.2, arm64 (Apple M1 Pro). Python 3.12.15, uv 0.13.1. Each script declares its dependencies inline (PEP 723), with `exclude-newer` fixing the indirect ones. Resolved for `tracy_widom.py`:

```
contourpy==1.4.0 cycler==0.12.1 fonttools==4.69.1 kiwisolver==1.5.1 matplotlib==3.11.2 mpmath==1.3.0 numpy==2.5.5 packaging==26.4 pillow==13.0.0 pyparsing==3.3.3 python-dateutil==4.0.0 scipy==1.18.1 tzdata==2026.6
```

## Re-run

Save the scripts below into one empty folder, then:

```sh
uv run --managed-python tracy_widom.py .
uv run --managed-python plot_tw.py . plot.png
```

## Timing reconciliation, 2026-12-04

The original cold-run record measures 7.861481832999743 s for environment steps, 155.93662008300043 s for run steps and 163.81385441600014 s end to end. The page's three minutes rounds that total up, including Python/package setup, computation and the figure from an empty folder/cache. The later bench probe and plot relabelling are excluded. No cold timing was remeasured.

## Wall clock

From an empty folder with an empty uv cache, including the download of Python and every package: install steps 8 s, run steps 156 s, total 164 s. The machine was running other jobs (one-minute load average 26 at the start, 67 at the end), so these are not best-case times.

## Output

```
$ uv run --managed-python tracy_widom.py .
moments from Fredholm determinants (100-point Gauss-Legendre kernel quadrature)
  F1 mean      computed -1.206533574582  published -1.2065335745  diff -8.2e-11
  F1 variance  computed  1.607781034581  published  1.6077810345  diff  8.1e-11
  F1 skewness  computed  0.293464524086  published  0.2934645240  diff  8.6e-11
  F1 kurtosis  computed  0.165242938451  published  0.1652429384  diff  5.1e-11
  F2 mean      computed -1.771086807412  published -1.7710868074  diff -1.2e-11
  F2 variance  computed  0.813194792833  published  0.8131947928  diff  3.3e-11
  F2 skewness  computed  0.224084203607  published  0.2240842036  diff  6.7e-12
  F2 kurtosis  computed  0.093448087624  published  0.0934480876  diff  2.4e-11
Painleve II route: 29 points on [-8, 6], largest |F_det - F_PII| = 1.3e-14
GUE n=10^6, leading 1200x1200 block, 100000 samples, seed 20261203
  mean     -1.7706 +/- 0.0029   z = +0.17
  variance  0.8157 +/- 0.0038   z = +0.67
all eight moments within 2e-10 of the table: True
two routes agree to 1e-12: True
Monte Carlo within 3 standard errors: True
VERDICT: PASS
time: determinants 8.2 s, Painleve 0.7 s, Monte Carlo 85.2 s
$ uv run --managed-python plot_tw.py . plot.png
```

## Scripts

### tracy_widom.py

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "numpy==2.5.5",
#     "scipy==1.18.1",
#     "mpmath==1.3.0",
#     "matplotlib==3.11.2",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Tracy-Widom F1 and F2: moments from Airy-kernel Fredholm determinants (Bornemann's
quadrature method), the same CDFs from the Hastings-McLeod solution of Painleve II,
and a GUE Monte Carlo using the Dumitriu-Edelman tridiagonal model."""
import json
import sys
import time

import numpy as np
from mpmath import mp, mpf
from scipy.linalg import eigh_tridiagonal
from scipy.special import airy

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
t0 = time.time()


# ---------- 1. Fredholm determinants (Bornemann 2010, eqs. 6.4, 6.5, 6.8a) ----------
def dets(s, m=100):
    """det(I - V) and det(I + V) for V(x,y) = Ai((x+y)/2)/2 on L2(s, inf)."""
    xi, w = np.polynomial.legendre.leggauss(m)
    ang = np.pi * (xi + 1) / 4
    x = s + 10 * np.tan(ang)
    w = w * 10 * np.pi / 4 / np.cos(ang) ** 2
    r = np.sqrt(w)
    A = 0.5 * airy((x[:, None] + x[None, :]) / 2)[0] * r[:, None] * r[None, :]
    I = np.eye(m)
    return np.linalg.det(I - A), np.linalg.det(I + A)


def F1(s, m=100):
    return dets(s, m)[0]


def F2(s, m=100):
    a, b = dets(s, m)
    return a * b


def moments(F, lo, hi, c, n=160):
    """mean, variance, skewness, excess kurtosis. Moments about c are written as
    integrals of F (left of c) and 1-F (right of c) to avoid cancellation."""
    xi, w = np.polynomial.legendre.leggauss(n)
    left = lo + (c - lo) * (xi + 1) / 2
    right = c + (hi - c) * (xi + 1) / 2
    wl, wr = w * (c - lo) / 2, w * (hi - c) / 2
    Fl = np.array([F(s) for s in left])
    Gr = 1 - np.array([F(s) for s in right])
    m = [1.0] + [np.sum(wr * k * (right - c) ** (k - 1) * Gr)
                 - np.sum(wl * k * (left - c) ** (k - 1) * Fl) for k in (1, 2, 3, 4)]
    d = m[1]
    mu2 = m[2] - d ** 2
    mu3 = m[3] - 3 * d * m[2] + 2 * d ** 3
    mu4 = m[4] - 4 * d * m[3] + 6 * d ** 2 * m[2] - 3 * d ** 4
    return [c + d, mu2, mu3 / mu2 ** 1.5, mu4 / mu2 ** 2 - 3]


# Bornemann, arXiv:0904.1581, Table 9 (F1) and Table 10 (F2): ten truncated digits
published = {
    "F1": [-1.2065335745, 1.6077810345, 0.2934645240, 0.1652429384],
    "F2": [-1.7710868074, 0.8131947928, 0.2240842036, 0.0934480876],
}
ours = {"F1": moments(F1, -14.0, 18.0, -1.2), "F2": moments(F2, -12.0, 14.0, -1.8)}
names = ["mean", "variance", "skewness", "kurtosis"]
ok_moments = True
print("moments from Fredholm determinants (100-point Gauss-Legendre kernel quadrature)")
for key in ("F1", "F2"):
    for nm, a, b in zip(names, ours[key], published[key]):
        d = a - b
        ok_moments &= abs(d) < 2e-10
        print(f"  {key} {nm:9s} computed {a: .12f}  published {b: .10f}  diff {d: .1e}")
t_det = time.time() - t0

# ---------- 2. independent route: Painleve II, q'' = s q + 2 q^3, q ~ Ai ----------
t1 = time.time()
mp.dps = 50
ORDER, H = 32, mpf(1) / 10


def painleve(targets):
    s = mpf(14)
    q, dq = mp.airyai(s), mp.airyai(s, derivative=1)
    I1 = dq ** 2 - s * q ** 2                                   # int_s^inf Ai^2
    I2 = (2 * s ** 2 * q ** 2 - 2 * s * dq ** 2 - q * dq) / 3   # int_s^inf (x-s) Ai^2
    J = mpf(1) / 3 - mp.airyai(s, derivative=-1)                # int_s^inf Ai
    out = {}
    h = -H
    while s > min(targets) - H / 2:
        key = int(mp.nint(s * 10))
        if mpf(key) / 10 in targets:
            f2 = mp.exp(-I2)
            out[mpf(key) / 10] = (mp.exp(-J / 2) * mp.sqrt(f2), f2)
        a = [q, dq]
        sq = []
        for n in range(ORDER - 1):
            sq.append(mp.fdot(a[: n + 1], a[n::-1]))
            cube = mp.fdot(sq, a[n::-1])
            prev = a[n - 1] if n else 0
            a.append((s * a[n] + prev + 2 * cube) / ((n + 2) * (n + 1)))
        sq2 = [mp.fdot(a[: n + 1], a[n::-1]) for n in range(len(a))]     # q^2 series
        i1 = [I1] + [-sq2[n] / (n + 1) for n in range(len(a) - 1)]       # I1' = -q^2
        i2 = [I2] + [-i1[n] / (n + 1) for n in range(len(a) - 1)]        # I2' = -I1
        j = [J] + [-a[n] / (n + 1) for n in range(len(a) - 1)]           # J'  = -q
        ev = lambda c: mp.polyval(c[::-1], h)
        q, dq = ev(a), ev([k * a[k] for k in range(1, len(a))])
        I1, I2, J = ev(i1), ev(i2), ev(j)
        s += h
    return out


grid = [mpf(k) / 2 for k in range(-16, 13)]
grid = [mpf(int(g * 10)) / 10 for g in grid]
pii = painleve(set(grid))
diffs = []
for g in sorted(pii):
    s = float(g)
    a, b = dets(s)
    diffs.append((s, abs(a - float(pii[g][0])), abs(a * b - float(pii[g][1]))))
assert len(diffs) == len(grid)
worst = max(max(d[1], d[2]) for d in diffs)
ok_pii = worst < 1e-12
print(f"Painleve II route: {len(diffs)} points on [-8, 6], largest |F_det - F_PII| = {worst:.1e}")
t_pii = time.time() - t1

# ---------- 3. Monte Carlo: GUE largest eigenvalue, n = 10^6 ----------
t2 = time.time()
n, k, samples = 10 ** 6, 1200, 100_000
rng = np.random.default_rng(20261203)
dof = 2 * (n - np.arange(1, k))                 # beta = 2
top = np.empty(samples)
for i in range(samples):
    diag = rng.standard_normal(k)               # N(0,2)/sqrt 2
    off = np.sqrt(rng.chisquare(dof) / 2)       # chi_{beta(n-i)}/sqrt 2
    top[i] = eigh_tridiagonal(diag, off, eigvals_only=True, select="i",
                              select_range=(k - 1, k - 1))[0]
x = (top - 2 * np.sqrt(n)) * n ** (1 / 6)
mean, var = x.mean(), x.var(ddof=1)
se_mean = np.sqrt(var / samples)
se_var = np.sqrt((np.mean((x - mean) ** 4) - var ** 2) / samples)
z_mean = (mean - published["F2"][0]) / se_mean
z_var = (var - published["F2"][1]) / se_var
ok_mc = abs(z_mean) < 3 and abs(z_var) < 3
print(f"GUE n=10^6, leading {k}x{k} block, {samples} samples, seed 20261203")
print(f"  mean     {mean: .4f} +/- {se_mean:.4f}   z = {z_mean:+.2f}")
print(f"  variance {var: .4f} +/- {se_var:.4f}   z = {z_var:+.2f}")
t_mc = time.time() - t2

print(f"all eight moments within 2e-10 of the table: {ok_moments}")
print(f"two routes agree to 1e-12: {ok_pii}")
print(f"Monte Carlo within 3 standard errors: {ok_mc}")
print("VERDICT:", "PASS" if (ok_moments and ok_pii and ok_mc) else "FAIL")
print(f"time: determinants {t_det:.1f} s, Painleve {t_pii:.1f} s, Monte Carlo {t_mc:.1f} s")

ss = np.linspace(-5.5, 2.5, 401)
step = 1e-3
dens = [(-F2(s + 2 * step) + 8 * F2(s + step) - 8 * F2(s - step) + F2(s - 2 * step)) / (12 * step)
        for s in ss]
np.savez(f"{OUT}/tw.npz", x=x, ss=ss, dens=dens, diffs=np.array(diffs))
json.dump({"ours": ours, "mc": [mean, se_mean, var, se_var], "worst": worst},
          open(f"{OUT}/tw.json", "w"))
```

### plot_tw.py

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "numpy==2.5.5",
#     "scipy==1.18.1",
#     "mpmath==1.3.0",
#     "matplotlib==3.11.2",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
import json
import sys

import numpy as np
from style import mpl, NAVY, GOLD, GREY
import matplotlib.pyplot as plt

work, out = sys.argv[1], sys.argv[2]
g = np.load(f"{work}/tw.npz")
d = json.load(open(f"{work}/tw.json"))

fig, (ax, bx) = plt.subplots(1, 2, gridspec_kw={"width_ratios": [1.8, 1]})
fig.subplots_adjust(left=0.075, right=0.975, top=0.84, bottom=0.12, wspace=0.34)
fig.suptitle("Largest GUE eigenvalue: Tracy-Widom F2, computed three ways", fontsize=15)

ax.hist(g["x"], bins=80, range=(-5.5, 2.5), density=True, color=GREY, alpha=0.55,
        label=r"100,000 samples, $n = 10^6$")
ax.plot(g["ss"], g["dens"], color=NAVY, label="density from the Fredholm determinant")
ax.axvline(-1.7710868074, color=GOLD, label="published mean, -1.7710868074")
ax.set_xlim(-5.5, 2.5)
ax.set_ylim(0, 0.62)
ax.set_xlabel(r"$s = (\lambda_{max} - 2\sqrt{n})\, n^{1/6}$")
ax.set_ylabel("density")
ax.set_title(f"computed mean {d['ours']['F2'][0]:.10f}", fontsize=12)
ax.legend(frameon=False, fontsize=10, loc="upper left")

diffs = g["diffs"]
bx.semilogy(diffs[:, 0], np.maximum(diffs[:, 2], 1e-18), "o", color=NAVY, ms=4)
bx.axhline(1e-12, color=GREY, ls="--", lw=1)
bx.text(-7.8, 1.6e-12, "tolerance stated beforehand", fontsize=10)
bx.set_ylim(1e-18, 1e-11)
bx.set_xlabel("s")
bx.set_title(r"$|F_2$ determinant $-$ $F_2$ Painlevé II$|$", fontsize=12)

fig.savefig(out)
```

### style.py

```python
import matplotlib as mpl
mpl.use("Agg")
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
```
