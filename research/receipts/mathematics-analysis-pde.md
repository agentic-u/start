# Receipt: mathematics / analysis-pde

## First Dirichlet eigenvalue of the L-shaped domain

Run 2026-12-04, from an empty folder.

## Published values

- Dahne and Salvy, *Computation of tight enclosures for Laplacian eigenvalues*, SIAM J. Sci. Comput. 42 (2020) A3210-A3232, doi:10.1137/20M1326520, section 2.5.4: λ₁ = 9.63972384402194105271145926 ± 7.36e-27. https://arxiv.org/abs/2003.08095
- Betcke and Trefethen, *Reviving the method of particular solutions*, SIAM Review 47 (2005) 469-491, section 8: 9.6397238440216 ≤ λ₁ ≤ 9.6397238440222. https://people.maths.ox.ac.uk/trefethen/publication/PDF/2005_112.pdf
- Norm identity used for the lower bound on ‖u‖: DLMF 10.22.5. https://dlmf.nist.gov/10.22.E5

## Pass criterion, stated before running

The computed interval intersects Dahne and Salvy's enclosure, lies inside Betcke and Trefethen's, and is narrower than 1e-20. No published digit enters the search: it starts from the bracket 9.5 to 9.8.

## Current verdict, 2026-12-04 rework

PASS. Rigorous enclosure: 9.63972384402194105271145926198 ≤ λ₁ ≤ 9.63972384402194105271145926274. These are exactly the outward-rounded endpoints printed by the rerun below.

## Original verdict

PASS. λ₁ ∈ [9.639723844021941052711459261989662, 9.639723844021941052711459262739984], half-width 3.752e-28, inside both published enclosures.

## What this does and does not establish

Rigorous enclosure: the Fox-Henrici-Moler / Moler-Payne theorem, FLINT ball arithmetic and this script. The index is fixed by domain monotonicity, λ₂(L) ≥ λ₂(square of side 2) = 5π²/4. It is not a proof-assistant proof. It uses the same theorem and the same arithmetic library family as Dahne and Salvy, with separately written code.

## Second-agent review, 2026-12-04

PASS retained from inspection of the script and recorded output, without rerunning. All three numerical criteria and the index assertion are met. Opened Dahne and Salvy v2, section 2.5.4, and found “λ ∈ [9.63972384402194105271145926 ± 7.36 × 10⁻²⁷]”; opened Betcke and Trefethen, section 8, p. 485, and found “9.6397238440216 ≤ λ₁ ≤ 9.6397238440222”. DLMF 10.22.5 gives the cylinder-function product integral used here, specialised to both factors Jν.

Every result number in the first-light pack and page traces to the output or outward rounding of it; algorithm settings trace to the script. The page's two minutes round the recorded 63 seconds up. Timing gap: the recorded install and run steps, 6 s and 58 s, sum to 64 s rather than the recorded total of 63 s; the original timer record is needed to reconcile this, so none of those measurements was changed.

The printed endpoint strings use nearest decimal rounding, not directed rounding. The shorter, outward-widened endpoints in the pack and page avoid treating those last printed digits as exact certified endpoints. The script and raw output are preserved. The wider bench's mpmath version is absent from this receipt's installed-version list, and its environment creation commands are not recorded. The second-eigenvalue run is not recorded here. All Sources and page bench/data URLs were opened; plots inspected. This review does not independently establish the chronology of the stated pre-run criteria.

## Attempts that did not pass

A trial with 60 basis functions gave half-width 2.6e-18 and failed the width test. The run below uses the script's setting of 96; the test was not changed.

## Outward-printing rerun, 2026-12-04

Only endpoint formatting changed: multiply each endpoint by 10^29, take floor for the lower endpoint and ceiling for the upper endpoint, convert the resulting exact integer, then print 29 decimal places. The computation, precision, basis size and all pass criteria are unchanged. The original script and output remain in their original sections. The pack, page and current verdict quote exactly the new printed endpoints.

Use the Bench probe environment above/below, save this script as `src/lshape.py`, and create `rework/analysis-pde/` before running:

```sh
uv run --managed-python --script src/lshape.py 96 rework/analysis-pde
```

### Script used for this rerun

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "python-flint==0.9.0",
#     "numpy==2.5.5",
#     "scipy==1.18.1",
#     "matplotlib==3.11.2",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Certified enclosure of the first Dirichlet eigenvalue of the L-shaped domain
[-1,1]^2 minus [0,1]x[-1,0], by the method of particular solutions with a
Fox-Henrici-Moler / Moler-Payne a posteriori bound in ball arithmetic (python-flint).

Non-rigorous stage: find lambda and coefficients by high-precision collocation.
Rigorous stage: bound sup|u| on the boundary (Taylor models), bound ||u|| from
below on the inscribed three-quarter disc, apply the theorem, fix the index.
"""
import json
import sys
import time

from flint import arb, acb, arb_mat, arb_series, ctx

ctx.prec = 400
N = int(sys.argv[1]) if len(sys.argv) > 1 else 96   # basis functions (odd k only)
OUT = sys.argv[2] if len(sys.argv) > 2 else "."
M = 90        # terms kept in each Bessel power series
L = 40        # Taylor order of the boundary models
CELLS = 128   # subintervals per unit length of boundary

nu = [arb(2 * (2 * j + 1)) / 3 for j in range(N)]   # sin(nu*theta), symmetric modes
I = acb(0, 1)


def points(n):
    """n Chebyshev points on the half boundary: x=1, 0<y<1 and y=1, -1<x<1."""
    pts = []
    na = n // 3
    for count, edge, lo, hi in ((na, "A", 0, 1), (n - na, "B", -1, 1)):
        for i in range(count):
            c = (arb(2 * i + 1) / (2 * count)).cos_pi()
            pts.append((edge, ((arb(lo + hi) + (hi - lo) * c) / 2).mid()))
    return pts


def row(lam, edge, t, n):
    x, y = (arb(1), t) if edge == "A" else (t, arb(1))
    r = (x * x + y * y).sqrt()
    th = acb(x, y).arg()
    k = lam.sqrt()
    return [((k * r).bessel_j(nu[j]) * (nu[j] * th).sin()).mid() for j in range(n)]


def det(lam, n):
    A = arb_mat([row(lam, e, t, n) for e, t in points(n)])
    return A.det().mid()


def secant(a, b, n, tol):
    fa, fb = det(a, n), det(b, n)
    for _ in range(40):
        c = (b - fb * (b - a) / (fb - fa)).mid()
        a, fa, b = b, fb, c
        if abs(b - a) < tol:
            return b
        fb = det(b, n)
    raise RuntimeError("secant did not converge")


t0 = time.time()
# no published value is used: start from a coarse bracket and refine
lam = secant(arb("9.5"), arb("9.8"), 12, arb("1e-6"))
for n in (24, 48, N):
    lam = secant(lam, (lam * (1 + arb("1e-5") if n == 24 else 1 + arb("1e-9"))).mid(), n,
                 arb("1e-12") if n == 24 else arb("1e-24") if n == 48 else arb("1e-45"))
    print(f"collocation n={n:3d}  lambda ~ {lam.str(32, radius=False)}", flush=True)

# coefficients: c_0 = 1, impose u=0 at N-1 boundary points
pts = points(N - 1)
A = [row(lam, e, t, N) for e, t in pts]
B = arb_mat([r[1:] for r in A])
rhs = arb_mat([[-r[0]] for r in A])
sol = B.solve(rhs, algorithm="approx")
c = [arb(1)] + [sol[i, 0].mid() for i in range(N - 1)]
t_find = time.time() - t0

# ---------------- rigorous stage ----------------
t1 = time.time()
kappa = lam.sqrt()
half = kappa / 2

# g_k(s) = J_nu(kappa r) / r^nu = sum_m d[m][k] s^m,  s = r^2
D = [[None] * N for _ in range(M)]
for j in range(N):
    term = half ** nu[j] * (nu[j] + 1).rgamma()
    for m in range(M):
        D[m][j] = c[j] * term
        term = -term * half * half / ((m + 1) * (nu[j] + m + 1))
D = arb_mat(D)

# tail of the truncated power series on the whole boundary (s <= 2)
S = arb(2)
tail = arb(0)
for j in range(N):
    first = half ** nu[j] * (nu[j] + 1).rgamma()
    for m in range(M):
        first = first * half * half / ((m + 1) * (nu[j] + m + 1))
    first = first * S ** M
    ratio = half * half * S / ((M + 1) * (nu[j] + M + 1))
    assert ratio < 1
    tail += abs(c[j]) * S ** (nu[j] / 2) * first / (1 - ratio)


def taylor(edge, t):
    """Taylor coefficients 0..L of the truncated u along an edge, expanded at t.
    t may be a point or a ball."""
    z = acb(1, t) if edge == "A" else acb(t, 1)
    dz = I if edge == "A" else acb(1)
    q = dz / z
    zp = z ** (acb(2) / 3)          # z^nu_0, principal branch, arg z in [0, 3pi/4]
    step = z ** (acb(4) / 3)
    Z = []
    for j in range(N):
        a = zp
        col = []
        for i in range(L + 1):
            col.append(a.imag)
            a = a * (nu[j] - i) / (i + 1) * q
        Z.append(col)
        zp = zp * step
    Am = D * arb_mat(Z)             # M x (L+1)
    s = arb_series([1 + t * t, 2 * t, 1])
    acc = arb_series([Am[M - 1, i] for i in range(L + 1)])
    for m in range(M - 2, -1, -1):
        acc = acc * s + arb_series([Am[m, i] for i in range(L + 1)])
    co = acc.coeffs()
    return co + [arb(0)] * (L + 1 - len(co))


ctx.cap = L + 1
sup = arb(0)
worst_rem = arb(0)
profile = []
cells = 0
for edge, lo, hi in (("A", 0, 1), ("B", -1, 1)):
    count = (hi - lo) * CELLS
    h = arb(1) / (2 * CELLS)
    for i in range(count):
        mid = arb(lo) + arb(2 * i + 1) / (2 * CELLS)
        at_mid = taylor(edge, mid)
        poly = sum((abs(at_mid[p]) * h ** p for p in range(L)), arb(0))
        ball = mid + arb(0, 1) * h
        rem = abs(taylor(edge, ball)[L]) * h ** L
        b = (poly + rem).abs_upper()
        sup = sup.max(arb(b))
        worst_rem = worst_rem.max(arb(rem.abs_upper()))
        profile.append((edge, float(mid), float(abs(at_mid[0]).abs_upper()), float(arb(b))))
        cells += 1
sup_total = (sup + tail).abs_upper()
sup_total = arb(sup_total)

# ||u||^2 >= (3pi/4) sum c_k^2 int_0^1 r J_nu(kappa r)^2 dr   (DLMF 10.22.5)
norm2 = arb(0)
for j in range(N):
    integral = (kappa.bessel_j(nu[j]) ** 2
                - kappa.bessel_j(nu[j] - 1) * kappa.bessel_j(nu[j] + 1)) / 2
    assert integral > 0
    norm2 += c[j] ** 2 * integral
norm2 *= 3 * arb.pi() / 4
assert norm2 > 0

eps = arb(3).sqrt() * sup_total / norm2.sqrt()      # area of the L is 3
eps = arb(eps.abs_upper())
assert eps < 1
lower = (lam / (1 + eps)).lower()
upper = (lam / (1 - eps)).upper()
lower, upper = arb(lower), arb(upper)

# index: domain monotonicity, lambda_2(L) >= lambda_2(square of side 2) = 5 pi^2/4
lam2_floor = 5 * arb.pi() ** 2 / 4
assert upper < lam2_floor
t_cert = time.time() - t1

radius = (upper - lower) / 2
centre = (upper + lower) / 2

# published certified enclosures, entered only after our bounds exist
ds_mid, ds_rad = arb("9.63972384402194105271145926"), arb("7.36e-27")
ds_lo, ds_hi = ds_mid - ds_rad, ds_mid + ds_rad
bt_lo, bt_hi = arb("9.6397238440216"), arb("9.6397238440222")
meets_ds = bool(lower <= ds_hi) and bool(ds_lo <= upper)
inside_bt = bool(bt_lo < lower) and bool(upper < bt_hi)
narrow = bool(2 * radius < arb("1e-20"))

print(f"sup |u| on boundary       <= {sup_total.str(4, radius=False)}  "
      f"(series tail <= {arb(tail.abs_upper()).str(3, radius=False)}, "
      f"largest Taylor remainder {worst_rem.str(3, radius=False)}, {cells} cells)")
print(f"||u||_2 on inscribed disc >= {norm2.sqrt().str(8, radius=False)}")
print(f"Moler-Payne epsilon       <= {eps.str(4, radius=False)}")
# Directed integer rounding makes the displayed decimal endpoints enclosing too.
lo_digits = int((lower * 10**29).floor().fmpz())
hi_digits = int((upper * 10**29).ceil().fmpz())
print(f"lambda_1 lower bound         {lo_digits // 10**29}.{lo_digits % 10**29:029d}")
print(f"lambda_1 upper bound         {hi_digits // 10**29}.{hi_digits % 10**29:029d}")
print(f"half-width                   {radius.str(4, radius=False)}")
print(f"index: lambda_2(L) >= 5 pi^2/4 = {lam2_floor.str(8, radius=False)} > upper bound")
print(f"intersects Dahne-Salvy enclosure: {meets_ds}")
print(f"inside Betcke-Trefethen enclosure: {inside_bt}")
print(f"width below 1e-20: {narrow}")
print("VERDICT:", "PASS" if (meets_ds and inside_bt and narrow) else "FAIL")
print(f"time: search {t_find:.1f} s, certification {t_cert:.1f} s")

# for the figure: eigenfunction on a grid (double precision is plenty) and boundary profile
import numpy as np
from scipy.special import jv
nuf = np.array([float(x) for x in nu])
keep = 24                                   # higher modes are below double precision inside
cf = np.array([float(x) for x in c[:keep]])
xs = np.linspace(-1, 1, 201)
X, Y = np.meshgrid(xs, xs)
R = np.hypot(X, Y)
TH = np.mod(np.arctan2(Y, X), 2 * np.pi)
U = sum(cf[j] * jv(nuf[j], float(kappa) * R) * np.sin(nuf[j] * TH) for j in range(keep))
U[(X > 0) & (Y < 0)] = np.nan
np.savez(f"{OUT}/lshape.npz", X=X, Y=Y, U=U)
json.dump({"profile": profile, "sup": float(sup_total), "norm": float(norm2.sqrt()),
           "radius": float(radius), "eps": float(eps),
           "centre": centre.str(34, radius=False)}, open(f"{OUT}/lshape.json", "w"))
```

### Rerun stdout

```text
collocation n= 24  lambda ~ 9.6397238440423282547145314296066
collocation n= 48  lambda ~ 9.6397238440219410527080889143116
collocation n= 96  lambda ~ 9.6397238440219410527114592623648
sup |u| on boundary       <= 1.150e-29  (series tail <= 1.13e-216, largest Taylor remainder 8.17e-74, 384 cells)
||u||_2 on inscribed disc >= 0.51181346
Moler-Payne epsilon       <= 3.892e-29
lambda_1 lower bound         9.63972384402194105271145926198
lambda_1 upper bound         9.63972384402194105271145926274
half-width                   3.752e-28
index: lambda_2(L) >= 5 pi^2/4 = 12.337006 > upper bound
intersects Dahne-Salvy enclosure: True
inside Betcke-Trefethen enclosure: True
width below 1e-20: True
VERDICT: PASS
time: search 2.2 s, certification 10.5 s
```

Exit 0; measured environment preparation plus rerun 41.272162 seconds. This reused the rework caches and is not the cold-arrival timing. All original criteria pass again; outcome remains pass.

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

macOS 26.2, arm64 (Apple M1 Pro). Python 3.12.15, uv 0.13.1. Each script declares its dependencies inline (PEP 723), with `exclude-newer` fixing the indirect ones. Resolved for `lshape.py`:

```
contourpy==1.4.0 cycler==0.12.1 fonttools==4.69.1 kiwisolver==1.5.1 matplotlib==3.11.2 numpy==2.5.5 packaging==26.4 pillow==13.0.0 pyparsing==3.3.3 python-dateutil==4.0.0 python-flint==0.9.0 scipy==1.18.1 tzdata==2026.6
```

## Re-run

Save the scripts below into one empty folder, then:

```sh
uv run --managed-python lshape.py 96 .
uv run --managed-python plot_lshape.py . plot.png
```

## Timing reconciliation, 2026-12-04

Read back the original cold-run record: environment steps total 5.613262708000093 s, run steps total 57.87443983299954 s, and the independently measured end-to-end total is 63.49465024999972 s. The run steps include the eigenvalue result and the figure. The original 6 s and 58 s are separately rounded subtotals; their sum of 64 s need not equal the separately rounded total of 63 s. The page's two minutes is ceil(63.49465024999972 / 60), including Python/package setup, execution and plotting from an empty folder/cache. Later bench probes and warm reruns are excluded. No cold timing was remeasured.

## Wall clock

From an empty folder with an empty uv cache, including the download of Python and every package: install steps 6 s, run steps 58 s, total 63 s. The machine was running other jobs (one-minute load average 38 at the start, 26 at the end), so these are not best-case times.

## Output

```
$ uv run --managed-python lshape.py 96 .
collocation n= 24  lambda ~ 9.6397238440423282547145314296066
collocation n= 48  lambda ~ 9.6397238440219410527080889143116
collocation n= 96  lambda ~ 9.6397238440219410527114592623648
sup |u| on boundary       <= 1.150e-29  (series tail <= 1.13e-216, largest Taylor remainder 8.17e-74, 384 cells)
||u||_2 on inscribed disc >= 0.51181346
Moler-Payne epsilon       <= 3.892e-29
lambda_1 lower bound         9.639723844021941052711459261989662
lambda_1 upper bound         9.639723844021941052711459262739984
half-width                   3.752e-28
index: lambda_2(L) >= 5 pi^2/4 = 12.337006 > upper bound
intersects Dahne-Salvy enclosure: True
inside Betcke-Trefethen enclosure: True
width below 1e-20: True
VERDICT: PASS
time: search 2.2 s, certification 11.0 s
$ uv run --managed-python plot_lshape.py . plot.png
```

## Scripts

### lshape.py

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "python-flint==0.9.0",
#     "numpy==2.5.5",
#     "scipy==1.18.1",
#     "matplotlib==3.11.2",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Certified enclosure of the first Dirichlet eigenvalue of the L-shaped domain
[-1,1]^2 minus [0,1]x[-1,0], by the method of particular solutions with a
Fox-Henrici-Moler / Moler-Payne a posteriori bound in ball arithmetic (python-flint).

Non-rigorous stage: find lambda and coefficients by high-precision collocation.
Rigorous stage: bound sup|u| on the boundary (Taylor models), bound ||u|| from
below on the inscribed three-quarter disc, apply the theorem, fix the index.
"""
import json
import sys
import time

from flint import arb, acb, arb_mat, arb_series, ctx

ctx.prec = 400
N = int(sys.argv[1]) if len(sys.argv) > 1 else 96   # basis functions (odd k only)
OUT = sys.argv[2] if len(sys.argv) > 2 else "."
M = 90        # terms kept in each Bessel power series
L = 40        # Taylor order of the boundary models
CELLS = 128   # subintervals per unit length of boundary

nu = [arb(2 * (2 * j + 1)) / 3 for j in range(N)]   # sin(nu*theta), symmetric modes
I = acb(0, 1)


def points(n):
    """n Chebyshev points on the half boundary: x=1, 0<y<1 and y=1, -1<x<1."""
    pts = []
    na = n // 3
    for count, edge, lo, hi in ((na, "A", 0, 1), (n - na, "B", -1, 1)):
        for i in range(count):
            c = (arb(2 * i + 1) / (2 * count)).cos_pi()
            pts.append((edge, ((arb(lo + hi) + (hi - lo) * c) / 2).mid()))
    return pts


def row(lam, edge, t, n):
    x, y = (arb(1), t) if edge == "A" else (t, arb(1))
    r = (x * x + y * y).sqrt()
    th = acb(x, y).arg()
    k = lam.sqrt()
    return [((k * r).bessel_j(nu[j]) * (nu[j] * th).sin()).mid() for j in range(n)]


def det(lam, n):
    A = arb_mat([row(lam, e, t, n) for e, t in points(n)])
    return A.det().mid()


def secant(a, b, n, tol):
    fa, fb = det(a, n), det(b, n)
    for _ in range(40):
        c = (b - fb * (b - a) / (fb - fa)).mid()
        a, fa, b = b, fb, c
        if abs(b - a) < tol:
            return b
        fb = det(b, n)
    raise RuntimeError("secant did not converge")


t0 = time.time()
# no published value is used: start from a coarse bracket and refine
lam = secant(arb("9.5"), arb("9.8"), 12, arb("1e-6"))
for n in (24, 48, N):
    lam = secant(lam, (lam * (1 + arb("1e-5") if n == 24 else 1 + arb("1e-9"))).mid(), n,
                 arb("1e-12") if n == 24 else arb("1e-24") if n == 48 else arb("1e-45"))
    print(f"collocation n={n:3d}  lambda ~ {lam.str(32, radius=False)}", flush=True)

# coefficients: c_0 = 1, impose u=0 at N-1 boundary points
pts = points(N - 1)
A = [row(lam, e, t, N) for e, t in pts]
B = arb_mat([r[1:] for r in A])
rhs = arb_mat([[-r[0]] for r in A])
sol = B.solve(rhs, algorithm="approx")
c = [arb(1)] + [sol[i, 0].mid() for i in range(N - 1)]
t_find = time.time() - t0

# ---------------- rigorous stage ----------------
t1 = time.time()
kappa = lam.sqrt()
half = kappa / 2

# g_k(s) = J_nu(kappa r) / r^nu = sum_m d[m][k] s^m,  s = r^2
D = [[None] * N for _ in range(M)]
for j in range(N):
    term = half ** nu[j] * (nu[j] + 1).rgamma()
    for m in range(M):
        D[m][j] = c[j] * term
        term = -term * half * half / ((m + 1) * (nu[j] + m + 1))
D = arb_mat(D)

# tail of the truncated power series on the whole boundary (s <= 2)
S = arb(2)
tail = arb(0)
for j in range(N):
    first = half ** nu[j] * (nu[j] + 1).rgamma()
    for m in range(M):
        first = first * half * half / ((m + 1) * (nu[j] + m + 1))
    first = first * S ** M
    ratio = half * half * S / ((M + 1) * (nu[j] + M + 1))
    assert ratio < 1
    tail += abs(c[j]) * S ** (nu[j] / 2) * first / (1 - ratio)


def taylor(edge, t):
    """Taylor coefficients 0..L of the truncated u along an edge, expanded at t.
    t may be a point or a ball."""
    z = acb(1, t) if edge == "A" else acb(t, 1)
    dz = I if edge == "A" else acb(1)
    q = dz / z
    zp = z ** (acb(2) / 3)          # z^nu_0, principal branch, arg z in [0, 3pi/4]
    step = z ** (acb(4) / 3)
    Z = []
    for j in range(N):
        a = zp
        col = []
        for i in range(L + 1):
            col.append(a.imag)
            a = a * (nu[j] - i) / (i + 1) * q
        Z.append(col)
        zp = zp * step
    Am = D * arb_mat(Z)             # M x (L+1)
    s = arb_series([1 + t * t, 2 * t, 1])
    acc = arb_series([Am[M - 1, i] for i in range(L + 1)])
    for m in range(M - 2, -1, -1):
        acc = acc * s + arb_series([Am[m, i] for i in range(L + 1)])
    co = acc.coeffs()
    return co + [arb(0)] * (L + 1 - len(co))


ctx.cap = L + 1
sup = arb(0)
worst_rem = arb(0)
profile = []
cells = 0
for edge, lo, hi in (("A", 0, 1), ("B", -1, 1)):
    count = (hi - lo) * CELLS
    h = arb(1) / (2 * CELLS)
    for i in range(count):
        mid = arb(lo) + arb(2 * i + 1) / (2 * CELLS)
        at_mid = taylor(edge, mid)
        poly = sum((abs(at_mid[p]) * h ** p for p in range(L)), arb(0))
        ball = mid + arb(0, 1) * h
        rem = abs(taylor(edge, ball)[L]) * h ** L
        b = (poly + rem).abs_upper()
        sup = sup.max(arb(b))
        worst_rem = worst_rem.max(arb(rem.abs_upper()))
        profile.append((edge, float(mid), float(abs(at_mid[0]).abs_upper()), float(arb(b))))
        cells += 1
sup_total = (sup + tail).abs_upper()
sup_total = arb(sup_total)

# ||u||^2 >= (3pi/4) sum c_k^2 int_0^1 r J_nu(kappa r)^2 dr   (DLMF 10.22.5)
norm2 = arb(0)
for j in range(N):
    integral = (kappa.bessel_j(nu[j]) ** 2
                - kappa.bessel_j(nu[j] - 1) * kappa.bessel_j(nu[j] + 1)) / 2
    assert integral > 0
    norm2 += c[j] ** 2 * integral
norm2 *= 3 * arb.pi() / 4
assert norm2 > 0

eps = arb(3).sqrt() * sup_total / norm2.sqrt()      # area of the L is 3
eps = arb(eps.abs_upper())
assert eps < 1
lower = (lam / (1 + eps)).lower()
upper = (lam / (1 - eps)).upper()
lower, upper = arb(lower), arb(upper)

# index: domain monotonicity, lambda_2(L) >= lambda_2(square of side 2) = 5 pi^2/4
lam2_floor = 5 * arb.pi() ** 2 / 4
assert upper < lam2_floor
t_cert = time.time() - t1

radius = (upper - lower) / 2
centre = (upper + lower) / 2

# published certified enclosures, entered only after our bounds exist
ds_mid, ds_rad = arb("9.63972384402194105271145926"), arb("7.36e-27")
ds_lo, ds_hi = ds_mid - ds_rad, ds_mid + ds_rad
bt_lo, bt_hi = arb("9.6397238440216"), arb("9.6397238440222")
meets_ds = bool(lower <= ds_hi) and bool(ds_lo <= upper)
inside_bt = bool(bt_lo < lower) and bool(upper < bt_hi)
narrow = bool(2 * radius < arb("1e-20"))

print(f"sup |u| on boundary       <= {sup_total.str(4, radius=False)}  "
      f"(series tail <= {arb(tail.abs_upper()).str(3, radius=False)}, "
      f"largest Taylor remainder {worst_rem.str(3, radius=False)}, {cells} cells)")
print(f"||u||_2 on inscribed disc >= {norm2.sqrt().str(8, radius=False)}")
print(f"Moler-Payne epsilon       <= {eps.str(4, radius=False)}")
print(f"lambda_1 lower bound         {lower.str(34, radius=False)}")
print(f"lambda_1 upper bound         {upper.str(34, radius=False)}")
print(f"half-width                   {radius.str(4, radius=False)}")
print(f"index: lambda_2(L) >= 5 pi^2/4 = {lam2_floor.str(8, radius=False)} > upper bound")
print(f"intersects Dahne-Salvy enclosure: {meets_ds}")
print(f"inside Betcke-Trefethen enclosure: {inside_bt}")
print(f"width below 1e-20: {narrow}")
print("VERDICT:", "PASS" if (meets_ds and inside_bt and narrow) else "FAIL")
print(f"time: search {t_find:.1f} s, certification {t_cert:.1f} s")

# for the figure: eigenfunction on a grid (double precision is plenty) and boundary profile
import numpy as np
from scipy.special import jv
nuf = np.array([float(x) for x in nu])
keep = 24                                   # higher modes are below double precision inside
cf = np.array([float(x) for x in c[:keep]])
xs = np.linspace(-1, 1, 201)
X, Y = np.meshgrid(xs, xs)
R = np.hypot(X, Y)
TH = np.mod(np.arctan2(Y, X), 2 * np.pi)
U = sum(cf[j] * jv(nuf[j], float(kappa) * R) * np.sin(nuf[j] * TH) for j in range(keep))
U[(X > 0) & (Y < 0)] = np.nan
np.savez(f"{OUT}/lshape.npz", X=X, Y=Y, U=U)
json.dump({"profile": profile, "sup": float(sup_total), "norm": float(norm2.sqrt()),
           "radius": float(radius), "eps": float(eps),
           "centre": centre.str(34, radius=False)}, open(f"{OUT}/lshape.json", "w"))
```

### plot_lshape.py

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "python-flint==0.9.0",
#     "numpy==2.5.5",
#     "scipy==1.18.1",
#     "matplotlib==3.11.2",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
import json
import sys
from decimal import Decimal, getcontext

import numpy as np
from style import mpl, NAVY, GOLD, GREY
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

work, out = sys.argv[1], sys.argv[2]
g = np.load(f"{work}/lshape.npz")
d = json.load(open(f"{work}/lshape.json"))
getcontext().prec = 50

fig = plt.figure()
gs = fig.add_gridspec(2, 2, width_ratios=[1, 1.25], height_ratios=[1.7, 1],
                      left=0.055, right=0.975, top=0.86, bottom=0.11, wspace=0.28, hspace=0.75)
fig.suptitle("First Dirichlet eigenvalue of the L-shaped domain, certified in ball arithmetic",
             fontsize=15)

ax = fig.add_subplot(gs[:, 0])
U = g["U"] / np.nanmax(np.abs(g["U"]))
U = U * np.sign(np.nansum(U))
cmap = LinearSegmentedColormap.from_list("n", ["#fbf9f4", "#8a93b5", NAVY])
ax.contourf(g["X"], g["Y"], U, levels=np.linspace(0, 1, 11), cmap=cmap)
ax.plot([0, 1, 1, -1, -1, 0, 0], [0, 0, 1, 1, -1, -1, 0], color=NAVY)
ax.set_aspect("equal")
ax.set_xticks([-1, 0, 1])
ax.set_yticks([-1, 0, 1])
ax.set_title("eigenfunction", fontsize=13)

ax = fig.add_subplot(gs[0, 1])
prof = d["profile"]
s = [m if e == "A" else 1 + (m + 1) for e, m, _, _ in prof]
ax.semilogy(s, [v for _, _, v, _ in prof], color=NAVY, label="|u| at cell midpoints")
ax.semilogy(s, [b for _, _, _, b in prof], color=GREY, label="certified bound on each cell")
ax.axvline(1, color=GREY, lw=0.8, ls=":")
ax.set_ylim(min(v for _, _, v, _ in prof if v > 0) / 3, d["sup"] * 60)
ax.set_xlim(0, 3)
ax.set_xticks([0, 1, 3], ["(1,0)", "(1,1)", "(-1,1)"])
ax.set_ylabel("|u| on the boundary")
ax.set_title("residual on half of the non-adjacent boundary", fontsize=13)
ax.legend(frameon=False, fontsize=10, loc="lower right")

ax = fig.add_subplot(gs[1, 1])
base = Decimal("9.639723844021941052711459")
unit = Decimal("1e-27")
ds_m, ds_r = Decimal("9.63972384402194105271145926"), Decimal("7.36e-27")
ds = (float((ds_m - ds_r - base) / unit), float((ds_m + ds_r - base) / unit))
c, r = Decimal(d["centre"]), Decimal(repr(d["radius"]))
us = (float((c - r - base) / unit), float((c + r - base) / unit))
ax.plot(ds, [1, 1], color=GOLD, lw=7, solid_capstyle="butt")
ax.plot(us, [0, 0], color=NAVY, lw=7, solid_capstyle="butt")
ax.text(ds[1] + 0.4, 1, "Dahne and Salvy 2020", va="center", fontsize=10)
ax.text(us[1] + 0.4, 0, "this run", va="center", fontsize=10)
ax.set_ylim(-0.7, 1.7)
ax.set_xlim(250, 279)
ax.set_yticks([])
ax.spines["left"].set_visible(False)
ax.set_xlabel(r"($\lambda_1$ - 9.639723844021941052711459) / $10^{-27}$", fontsize=11)
ax.set_title("two certified enclosures", fontsize=13)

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
