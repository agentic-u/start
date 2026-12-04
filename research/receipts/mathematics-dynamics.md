# Receipt: mathematics / dynamics

## Hausdorff dimension of E₂ to 100 and 200 digits

Run 2026-12-04, from an empty folder.

## Published values

- Jenkinson and Pollicott, *Rigorous effective bounds on the Hausdorff dimension of continued fraction Cantor sets: a hundred decimal digits for the dimension of E₂*, doi:10.1016/j.aim.2017.11.028, Theorem 1: an interval of width 2e-101 beginning 0.53128050627720514162446864736847178549305910901839877988839780392752953564383134591810957018118523987. https://arxiv.org/abs/1611.09276
- Pollicott and Vytnova, *Hausdorff dimension estimates applied to Lagrange and Markov spectra, Zaremba theory, and limit sets of Fuchsian groups*, Theorem 1.5: 200 digits, stated ± 1e-201, with a footnote that the calculation was done in Mathematica and its validity depends on that software's internal error estimates. The test functions and min-max lemma (Lemma 3.3) are theirs. https://arxiv.org/abs/2012.07083

## Pass criterion, stated before running

Both inequalities L_t f > f > 0 and L_t f < f certified on all of [0,1]; the resulting interval inside Jenkinson and Pollicott's; at 200 digits, the interval meets Pollicott and Vytnova's.

## Verdict

PASS. Certified to within 1e-102 either side (inside the Jenkinson-Pollicott interval) and to within 1e-202 (inside the Pollicott-Vytnova error bar).

## What this does and does not establish

Rigorous enclosure resting on the min-max lemma, FLINT ball arithmetic and this script. Not a proof-assistant proof. The paper prints a few digits beyond its stated error bar; this run does not decide those.

## Second-agent review, 2026-12-04

PASS retained from inspection of the Taylor-remainder bounds and output, without a rerun: both strict inequalities and positivity pass on all cells at both precisions, both intervals lie inside Jenkinson and Pollicott's, and the 200-digit interval meets Pollicott and Vytnova's. Opened Jenkinson and Pollicott v2, section 6, definitions immediately before Theorem 1: the lower endpoint is the decimal printed above and s⁺ = s⁻ + 2/10¹⁰¹. Opened Pollicott and Vytnova v3, Theorem 1.5, and found the full decimal used in the script, ending 7630454110 1508045191 3969768071 3 ± 10⁻²⁰¹, including the Mathematica error-estimate footnote. Lemma 3.3 supplies the min-max implication used here.

All first-light result numbers trace to the output or interval-width arithmetic. Five page minutes is the ceiling of the measured 265 seconds. Opened OEIS A006890: “Decimal expansion of Feigenbaum bifurcation velocity”, 4.669201609102990671853203820466201617258185577475768632745651343004134...; no Feigenbaum computation is recorded here.

The wider bench's mpmath, scipy and numba versions are absent from this receipt's installed-version list, and its environment creation commands are not recorded. No three-digit-alphabet run is recorded; the supplied script hard-codes the E₂ alphabet in more than one place. All Sources and page bench/data URLs were opened and the plot inspected. The chronology of the stated pre-run criteria was not independently established.

## Attempts that did not pass

A first version built the test vector by solving all but one collocation equation. The residual collected at one node and neither inequality certified. It was replaced by inverse iteration for the eigenvector; the criterion was not changed.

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

macOS 26.2, arm64 (Apple M1 Pro). Python 3.12.15, uv 0.13.1. Each script declares its dependencies inline (PEP 723), with `exclude-newer` fixing the indirect ones. Resolved for `dim_e2.py`:

```
contourpy==1.4.0 cycler==0.12.1 fonttools==4.69.1 kiwisolver==1.5.1 matplotlib==3.11.2 numpy==2.5.5 packaging==26.4 pillow==13.0.0 pyparsing==3.3.3 python-dateutil==4.0.0 python-flint==0.9.0 tzdata==2026.6
```

## Re-run

Save the scripts below into one empty folder, then:

```sh
uv run --managed-python dim_e2.py 100 .
uv run --managed-python dim_e2.py 200 .
uv run --managed-python plot_dim.py . plot.png
```

## Timing reconciliation, 2026-12-04

The original cold-run record measures 11.186608167000031 s for environment steps, 254.11522933300012 s for run steps and 265.3478 s end to end. The page's five minutes rounds that total up, including Python/package setup, both dimension computations and the figure from an empty folder/cache. The later bench probe is excluded. No cold timing was remeasured.

## Wall clock

From an empty folder with an empty uv cache, including the download of Python and every package: install steps 11 s, run steps 254 s, total 265 s. The machine was running other jobs (one-minute load average 67 at the start, 64 at the end), so these are not best-case times.

## Output

```
$ uv run --managed-python dim_e2.py 100 .
target 100 decimals: m=140, 900 bits, Taylor order 56, 64 cells
  collocation m= 12: dim ~ 0.53128051
  collocation m= 40: dim ~ 0.531280506277205141624468647
  collocation m= 70: dim ~ 0.5312805062772051416244686473684717854931
  collocation m=140: dim ~ 0.5312805062772051416244686473684717854931
lower bound certified (L f > f > 0): True, margin >= 1.30e-102
upper bound certified (L f < f):     True, margin >= 1.23e-102
dim_H(E_2) > 0.5312805062772051416244686473684717854930591090183987798883978039275295356438313459181095701811852398794
dim_H(E_2) < 0.5312805062772051416244686473684717854930591090183987798883978039275295356438313459181095701811852398814
our interval lies inside Jenkinson-Pollicott Theorem 1: True
VERDICT: PASS
time: search 2.2 s, certification 9.6 s
$ uv run --managed-python dim_e2.py 200 .
target 200 decimals: m=280, 1600 bits, Taylor order 110, 64 cells
  collocation m= 12: dim ~ 0.53128051
  collocation m= 40: dim ~ 0.531280506277205141624468647
  collocation m=140: dim ~ 0.5312805062772051416244686473684717854931
  collocation m=280: dim ~ 0.5312805062772051416244686473684717854931
lower bound certified (L f > f > 0): True, margin >= 1.39e-202
upper bound certified (L f < f):     True, margin >= 1.14e-202
dim_H(E_2) > 0.53128050627720514162446864736847178549305910901839877988839780392752953564383134591810957018118523988042805724307518763342238933948082230901786959653287122354642997948966378403372876304541101508045191386
dim_H(E_2) < 0.53128050627720514162446864736847178549305910901839877988839780392752953564383134591810957018118523988042805724307518763342238933948082230901786959653287122354642997948966378403372876304541101508045191406
our interval lies inside Jenkinson-Pollicott Theorem 1: True
our interval meets Pollicott-Vytnova Theorem 1.5:   True
our interval lies inside it:                        True
VERDICT: PASS
time: search 34.0 s, certification 94.2 s
$ uv run --managed-python plot_dim.py . plot.png
10 -9.3
20 -18.1
30 -26.9
40 -36.4
50 -44.7
60 -52.9
70 -62.1
80 -70.3
90 -79.3
100 -87.8
110 -96.6
120 -105.3
130 -113.9
140 -124.0
150 -131.9
160 -139.8
170 -148.5
180 -157.8
190 -165.7
200 -174.3
```

## Scripts

### dim_e2.py

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "python-flint==0.9.0",
#     "numpy==2.5.5",
#     "matplotlib==3.11.2",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Certified bounds on dim_H(E_2), the reals whose continued fraction digits are all
1 or 2, by Chebyshev-Lagrange test functions and the min-max lemma (Pollicott and
Vytnova, Lemma 3.3), verified with Taylor models in ball arithmetic (python-flint).

    (L_t f)(x) = (x+1)^(-2t) f(1/(x+1)) + (x+2)^(-2t) f(1/(x+2))

If f > 0 and L_t f > f on [0,1] then dim > t.  If L_t f < f then dim < t.
"""
import json
import sys
import time
from decimal import Decimal, getcontext, ROUND_FLOOR

from flint import arb, arb_mat, arb_poly, arb_series, fmpz_poly, ctx

DIGITS = int(sys.argv[1]) if len(sys.argv) > 1 else 100
OUT = sys.argv[2] if len(sys.argv) > 2 else "."
#            m (nodes), working bits, Taylor order, cells
M, BITS, Q, CELLS = {100: (140, 900, 56, 64), 200: (280, 1600, 110, 64)}[DIGITS]
ctx.prec = BITS
getcontext().prec = 400


def nodes(m):
    theta = [arb(2 * j + 1) / (2 * m) for j in range(m)]          # in units of pi
    x = [t.cos_pi().mid() for t in theta]
    y = [((xx + 1) / 2).mid() for xx in x]
    w = [((-1) ** j * theta[j].sin_pi()).mid() for j in range(m)]  # barycentric weights
    return theta, y, w


def interpolation_matrices(m):
    """For a = 1, 2: rows ell_l(1/(y_k+a)); independent of t."""
    _, y, w = nodes(m)
    out = []
    for a in (1, 2):
        rows = []
        for yk in y:
            z = 1 / (yk + a)
            q = [wl / (z - yl) for wl, yl in zip(w, y)]
            s = sum(q, arb(0))
            rows.append([(v / s).mid() for v in q])
        out.append(rows)
    return y, out


def matrix(t, y, ell):
    m = len(y)
    B = []
    for k in range(m):
        p1 = ((y[k] + 1).log() * (-2 * t)).exp()
        p2 = ((y[k] + 2).log() * (-2 * t)).exp()
        B.append([(p1 * u + p2 * v).mid() for u, v in zip(ell[0][k], ell[1][k])])
    return B


def det(t, y, ell):
    B = matrix(t, y, ell)
    for i in range(len(y)):
        B[i][i] -= 1
    return arb_mat(B).det().mid()


def find_dimension():
    a, b = arb("0.5"), arb("0.6")
    stages = [(12, 8)] + [(m, d) for m, d in ((40, 27), (M // 2, int(0.7 * M)), (M, DIGITS + 6)) ]
    for m, digits in stages:
        y, ell = interpolation_matrices(m)
        fa, fb = det(a, y, ell), det(b, y, ell)
        for _ in range(40):
            c = (b - fb * (b - a) / (fb - fa)).mid()
            a, fa, b = b, fb, c
            if abs(b - a) < arb(10) ** (-digits):
                break
            fb = det(b, y, ell)
        else:
            raise RuntimeError("secant did not converge")
        print(f"  collocation m={m:3d}: dim ~ {b.str(min(digits, 40), radius=False)}", flush=True)
        a = (b * (1 + arb(10) ** (-min(digits, 60) // 2))).mid() if m != M else a
    return b, y, ell


def test_function(t, y, ell):
    """Eigenvector at the nodes, returned as exact monomial coefficients in x - 1/2."""
    m = len(y)
    B = matrix(t, y, ell)
    for i in range(m):
        B[i][i] -= 1
    A = arb_mat(B)                              # inverse iteration at shift 1
    v = [arb(1)] * m
    for _ in range(3):
        sol = A.solve(arb_mat([[e] for e in v]), algorithm="approx")
        v = [sol[i, 0].mid() for i in range(m)]
        v = [(e / v[0]).mid() for e in v]
    theta = nodes(m)[0]
    cheb = [sum((v[j] * (k * theta[j]).cos_pi() for j in range(m)), arb(0)) * 2 / m
            for k in range(m)]
    cheb[0] /= 2
    u = fmpz_poly([0, 2])                      # 2x - 1 = 2w with w = x - 1/2
    Tprev, T = fmpz_poly([1]), u
    total = arb_poly([cheb[0].mid()])
    for k in range(1, m):
        total += arb_poly([arb(c) for c in T.coeffs()]) * cheb[k].mid()
        Tprev, T = T, 2 * u * T - Tprev
    return [c.mid() for c in total.coeffs()]


def compose(coef, inner):
    acc = arb_series([coef[-1]])
    for c in coef[-2::-1]:
        acc = acc * inner + c
    return acc


def g_series(t, coef, x):
    """Taylor coefficients 0..Q at x (point or ball) of L_t f - f, and of f."""
    own = compose(coef, arb_series([x - arb("0.5"), 1]))
    total = -own
    for a in (1, 2):
        base = x + a
        inner = arb_series([base, 1]).inv() - arb("0.5")
        term = (base.log() * (-2 * t)).exp()
        weight = []
        for j in range(Q + 1):
            weight.append(term)
            term = term * (-2 * t - j) / ((j + 1) * base)
        total += arb_series(weight) * compose(coef, inner)
    pad = lambda s: s.coeffs() + [arb(0)] * (Q + 1 - len(s.coeffs()))
    return pad(total), pad(own)


def certify(t, coef, sign):
    """True only if f > 0 and sign*(L_t f - f) > 0 on every cell of [0,1].
    Returns (ok, smallest certified value of sign*(L_t f - f))."""
    ctx.cap = Q + 1
    h = arb(1) / (2 * CELLS)
    margin = None
    for i in range(CELLS):
        mid = arb(2 * i + 1) / (2 * CELLS)
        ball = mid + arb(0, 1) * h
        g_mid, f_mid = g_series(t, coef, mid)
        g_ball, f_ball = g_series(t, coef, ball)
        powers = [h ** q for q in range(Q + 1)]
        low_g = sign * g_mid[0] - sum((abs(g_mid[q]) * powers[q] for q in range(1, Q)), arb(0)) \
            - abs(g_ball[Q]) * powers[Q]
        low_f = f_mid[0] - sum((abs(f_mid[q]) * powers[q] for q in range(1, Q)), arb(0)) \
            - abs(f_ball[Q]) * powers[Q]
        if not (low_g > 0 and low_f > 0):
            return False, None
        low = arb(low_g.lower())
        margin = low if margin is None or low < margin else margin
    return True, margin


t0 = time.time()
print(f"target {DIGITS} decimals: m={M}, {BITS} bits, Taylor order {Q}, {CELLS} cells")
dim, y, ell = find_dimension()
t_find = time.time() - t0

# a bracket of half-width 10^-(DIGITS+2) around our own value, as exact decimals
t1 = time.time()
text = dim.str(DIGITS + 30, radius=False)
centre = Decimal(text).quantize(Decimal(1).scaleb(-(DIGITS + 3)), rounding=ROUND_FLOOR)
eps = Decimal(1).scaleb(-(DIGITS + 2))
lo, hi = centre - eps, centre + eps
f_lo = test_function(arb(str(lo)), y, ell)
ok_lo, margin_lo = certify(arb(str(lo)), f_lo, +1)
f_hi = test_function(arb(str(hi)), y, ell)
ok_hi, margin_hi = certify(arb(str(hi)), f_hi, -1)
t_cert = time.time() - t1
print(f"lower bound certified (L f > f > 0): {ok_lo}" + (f", margin >= {margin_lo.str(3, radius=False)}" if ok_lo else ""))
print(f"upper bound certified (L f < f):     {ok_hi}" + (f", margin >= {margin_hi.str(3, radius=False)}" if ok_hi else ""))
print(f"dim_H(E_2) > {lo}")
print(f"dim_H(E_2) < {hi}")

# published values, entered only after our bounds exist
JP = ("0.53128050627720514162446864736847178549305910901839"
      "87798883978039275295356438313459181095701811852398")
JP_lo = Decimal(JP + "7")      # Jenkinson-Pollicott Theorem 1: (s-, s- + 2e-101)
JP_hi = JP_lo + Decimal("2e-101")
PV = ("0.5312805062 7720514162 4468647368 4717854930 5910901839 8779888397"
      "8039275295 3564383134 5918109570 1811852398 8042805724 3075187633"
      "4223893394 8082230901 7869596532 8712235464 2997948966 3784033728"
      "7630454110 1508045191 3969768071 3").replace(" ", "")
PVv = Decimal(PV)              # Pollicott-Vytnova Theorem 1.5: value, stated +- 1e-201
inside_jp = JP_lo < lo and hi < JP_hi
print(f"our interval lies inside Jenkinson-Pollicott Theorem 1: {inside_jp}")
ok = ok_lo and ok_hi and inside_jp
if DIGITS == 200:
    inside_pv = PVv - Decimal("1e-201") < lo and hi < PVv + Decimal("1e-201")
    meets_pv = lo < PVv + Decimal("1e-201") and PVv - Decimal("1e-201") < hi
    print(f"our interval meets Pollicott-Vytnova Theorem 1.5:   {meets_pv}")
    print(f"our interval lies inside it:                        {inside_pv}")
    ok = ok and meets_pv
print("VERDICT:", "PASS" if ok else "FAIL")
print(f"time: search {t_find:.1f} s, certification {t_cert:.1f} s")
json.dump({"lo": str(lo), "hi": str(hi), "ok": ok, "find": t_find, "cert": t_cert},
          open(f"{OUT}/dim{DIGITS}.json", "w"))
```

### plot_dim.py

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "python-flint==0.9.0",
#     "numpy==2.5.5",
#     "matplotlib==3.11.2",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Figure: distance of the m-node collocation estimate from the certified 200-digit
bracket, beside the half-widths of the published and certified enclosures."""
import json
import sys

import numpy as np
from style import mpl, NAVY, GOLD, GREY
import matplotlib.pyplot as plt

work, out = sys.argv[1], sys.argv[2]
src = open(__file__.replace("plot_dim.py", "dim_e2.py")).read().split("t0 = time.time()\nprint(")[0]
saved, sys.argv = sys.argv, ["x", "200", work]
exec(src)
sys.argv = saved
b = json.load(open(f"{work}/dim200.json"))
ref = ((arb(b["lo"]) + arb(b["hi"])) / 2).mid()

ms = list(range(10, 201, 10))
err = []
for m in ms:
    y, ell = interpolation_matrices(m)
    d = (arb(10) ** -150).mid()
    f0, f1 = det(ref, y, ell), det((ref + d).mid(), y, ell)
    # Newton step from the certified value: distance to the m-node root
    step = -f0 * d / (f1 - f0)
    x0, x1, g0 = ref, (ref + step).mid(), f0
    for _ in range(6):
        g1 = det(x1, y, ell)
        if abs(g1 - g0) == 0:
            break
        x2 = (x1 - g1 * (x1 - x0) / (g1 - g0)).mid()
        done = abs(x2 - x1) < abs(x1 - ref) * arb("1e-8")
        x0, g0, x1 = x1, g1, x2
        if done:
            break
    err.append(float(abs(x1 - ref).log().mid() / arb(10).log().mid()))
    print(m, round(err[-1], 1), flush=True)

fig, ax = plt.subplots()
fig.subplots_adjust(left=0.1, right=0.97, top=0.88, bottom=0.12)
ax.set_title(r"Hausdorff dimension of $E_2$: certified bounds from Chebyshev test functions")
ax.plot(ms, err, "o-", color=NAVY, ms=4, label="error of the m-node estimate (not itself a bound)")
ax.axhline(np.log10(1e-101), color=GOLD, lw=2,
           label="published half-width, 100 digits (Jenkinson and Pollicott)")
ax.axhline(np.log10(1e-201), color=GOLD, lw=2, ls="--",
           label="published half-width, 200 digits (Pollicott and Vytnova)")
ax.plot([140, 280], [-102, -202], "D", color=NAVY, ms=10,
        label="certified here in ball arithmetic: 100 and 200 digits")
ax.set_xlim(0, 295)
ax.set_ylim(-222, 0)
ax.set_xlabel("Chebyshev nodes m")
ax.set_ylabel(r"$\log_{10}$ of error or half-width")
ax.legend(frameon=False, fontsize=10, loc="upper right")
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
