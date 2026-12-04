# Receipt: mathematics / applied

Current rerunnable scripts are under the dated rework headings at the end. The original scripts and outputs below remain as the first-attempt record.

All ten problems of Trefethen's Hundred-dollar, Hundred-digit Challenge, computed from their statements.

## Published value

L. N. Trefethen, "A Hundred-dollar, Hundred-digit Challenge", SIAM News 35(1), 2002. Statements: https://people.maths.ox.ac.uk/trefethen/publication/PDF/2002_98.pdf . Forty digit answers: https://people.maths.ox.ac.uk/trefethen/hundred.html . They are listed beside the computed values in the output below.

Reviewer opened both sources on 2026-12-04. The author's answer list gives problem 2 as `0.9952629194 4335416089 0311809426 7216210294...`; all ten entries were compared with the receipt's published constants to the precision used in the output. The statement PDF identifies SIAM News, Volume 35, Number 1, and gives the ten-digit scoring rule.

## Pass criterion, fixed before the first run

Each of the ten computed values agrees with the published one to at least 10 significant digits, the challenge's own scoring rule. Published values are used only in the final comparison.

## Verdict

**Pass**, 10 of 10. Eight agree on all 20 digits compared, problem 3 on 13.5, problem 7 on 15.7.

The strength of evidence differs by problem. Enclosed in ball arithmetic: 2 (distance), 4 (global minimum, by interval branch and bound and a Krawczyk test), 5 (two sided bound of width 2e-13 only; further digits are numerical). Exact series checked by a second route: 8, 10. Two numerical routes agreeing: 1, 6, 9. Extrapolation, supported numerically: 3. Two Krylov solvers and a 200 bit residual, not a certified bound: 7. These are well known solved problems: the run shows the bench computes them correctly, nothing more.

For problem 5, the output's bound endpoints use `str(15, radius=False)`. They are rounded display values, not outward bounds: the displayed lower endpoint must not be used as a rigorous decimal lower bound. The script's ball comparison is separate from that display. No script or output was changed during review.

## Environment

Darwin 25.2.0 arm64, Apple M1 Pro. uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin); Python 3.12.15.

Resolved packages:

```
mpmath==1.3.0
numpy==2.5.5
python-flint==0.9.0
scipy==1.18.1
```

## Wall clock

Cold arrival on 2026-12-04: a new empty folder, an empty uv cache and a Python downloaded by uv.

| Step | Seconds |
| --- | --- |
| Install (`uv sync --script first_light.py`) | 23 |
| Run (`uv run first_light.py`) | 207 |
| Total | 230 |

The machine was shared with other jobs: load averages 35.64 47.14 40.82 before and 80.65 52.33 43.71 after, on 10 cores. The run step includes macOS scanning newly installed binaries on first use.

Timing provenance recovered, 2026-12-04: `cold/applied-012400/work/timing.txt` records 23 seconds for `uv sync --script first_light.py` and 207 seconds for `uv run first_light.py`; that same folder's `run.log` contains the displayed 88.9-second internal timer. The page's 4 minutes is the 230-second sum rounded up. The wrapper measures complete commands; the script's timer starts after imports, so it covers a shorter interval. The figure covers managed-Python/environment setup and the first-result command from a new folder, not plotting or later bench probes.

## How to run

From an empty `work/first-light/`, save the files below under the names given, then:

```sh
uv run first_light.py
uv run plot.py results.json mathematics-applied.png
```

## Script: `first_light.py`

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1", "mpmath==1.3.0", "python-flint==0.9.0"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Trefethen's ten problems (SIAM News 35(1), 2002).

Pass criterion, fixed before the first run: each of the ten computed values agrees with
the published 40-digit value to at least 10 significant digits (the challenge's own score).
Published values are used only in the final comparison.
"""
import json, math, time
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl
from scipy.optimize import linprog
from mpmath import mp, mpf, mpc
import mpmath as m
from flint import arb, acb, arb_mat, ctx

T0 = time.time()
res, notes, second = {}, {}, {}
timing = {}

def lap(k, t):
    timing[k] = round(time.time() - t, 2)
    print(f"problem {k:2d}  {res[k]}   second: {second[k]}   [{timing[k]} s]", flush=True)

# 1. lim int_eps^1 cos(log(x)/x)/x dx = int_0^inf cos(u) W'(u) du
t = time.time()
mp.dps = 30
dW = lambda z: m.lambertw(z) / (z * (1 + m.lambertw(z)))
# A: rotate the contour onto the imaginary axis
a = m.re(m.quad(lambda s: m.exp(-s) * dW(1j * s) * 1j if s else mpc(0, 1), [0, 1, 5, 20, 80]))
# B: integrate between zeros of cos and accelerate the alternating series
dWr = lambda u: dW(u) if u else mpf(1)
head = m.quad(lambda u: m.cos(u) * dWr(u), [0, m.pi / 2])
term = lambda k: m.quad(lambda u: m.cos(u) * dWr(u),
                        [(k + mpf(1) / 2) * m.pi, (k + mpf(3) / 2) * m.pi])
b = head + m.nsum(term, [0, m.inf], method="alternating")
res[1], second[1] = m.nstr(a, 20), m.nstr(b, 20)
notes[1] = "A: contour rotation. B: alternating series between zeros, accelerated."
lap(1, t)

# 2. photon among mirrors, ray traced in ball arithmetic
t = time.time()
def trace(prec):
    ctx.prec = prec
    px, py = arb("0.5"), arb("0.1")
    dx, dy = arb(1), arb(0)
    r2 = arb(1) / 9
    r = arb(1) / 3
    left, last, path = arb(10), None, [(0.5, 0.1)]
    while True:
        reach = 1.0
        while True:
            x0, y0 = float(px), float(py)
            x1, y1 = x0 + float(dx) * reach, y0 + float(dy) * reach
            hits = []
            for i in range(math.floor(min(x0, x1)) - 1, math.ceil(max(x0, x1)) + 2):
                for j in range(math.floor(min(y0, y1)) - 1, math.ceil(max(y0, y1)) + 2):
                    if (i, j) == last:
                        continue
                    ex, ey = px - i, py - j
                    bb = ex * dx + ey * dy
                    disc = bb * bb - (ex * ex + ey * ey - r2)
                    if disc < 0:
                        continue
                    assert disc > 0, "undecided discriminant"
                    s = -bb - disc.sqrt()
                    if s < 0:
                        continue
                    assert s > 0, "undecided sign"
                    hits.append((s, i, j))
            hits.sort(key=lambda h: float(h[0]))
            if hits and float(hits[0][0]) <= reach:
                break
            if reach > float(left) + 1:
                hits = []
                break
            reach *= 2
        if not hits or hits[0][0] > left:
            px, py = px + dx * left, py + dy * left
            path.append((float(px), float(py)))
            return (px * px + py * py).sqrt(), path
        s, i, j = hits[0]
        assert s < left, "undecided final segment"
        assert all(s < h[0] for h in hits[1:]), "undecided first hit"
        px, py = px + dx * s, py + dy * s
        nx, ny = (px - i) / r, (py - j) / r
        k = 2 * (dx * nx + dy * ny)
        dx, dy = dx - k * nx, dy - k * ny
        left -= s
        last = (i, j)
        path.append((float(px), float(py)))

d, path = trace(200)
d2, _ = trace(300)
assert d.overlaps(d2)
res[2], second[2] = d.str(20, radius=False), f"ball radius {float(d.rad()):.1e}, {len(path)-2} reflections"
notes[2] = "Rigorous enclosure in ball arithmetic at 200 bits, repeated at 300 bits."
lap(2, t)

# 3. norm of the infinite matrix: truncations and Richardson extrapolation
t = time.time()
def sig(N):
    i = np.arange(1, N + 1, dtype=np.float64)
    I, J = np.meshgrid(i, i, indexing="ij")
    s = I + J
    A = 1.0 / ((s - 1) * (s - 2) / 2 + I)
    v = np.ones(N) / math.sqrt(N)
    old = 0.0
    for _ in range(200):
        w = A @ v
        z = A.T @ w
        lam = float(v @ z)
        v = z / np.linalg.norm(z)
        if abs(lam - old) < 1e-17 * lam:
            break
        old = lam
    return math.sqrt(math.fsum((A @ v) ** 2))

Ns = [512, 1024, 2048, 4096]
S = [sig(N) for N in Ns]
def richardson(vals, orders):
    T = list(vals)
    for p in orders:
        T = [(2**p * T[k + 1] - T[k]) / (2**p - 1) for k in range(len(T) - 1)]
    return T
r2lvl = richardson(S, [3, 4])
r3lvl = richardson(S, [3, 4, 5])
res[3], second[3] = f"{r3lvl[-1]:.15f}", f"two-level extrapolation {r2lvl[-1]:.15f}"
notes[3] = "Truncations N = 512..4096 increase to the norm; error model N^-3, N^-4, N^-5."
lap(3, t)

# 4. global minimum: interval branch and bound, then Krawczyk
t = time.time()
ctx.prec = 100
def f(x, y):
    return ((50 * x).sin().exp() + (60 * y.exp()).sin() + (70 * x.sin()).sin()
            + (80 * y).sin().sin() - (10 * (x + y)).sin() + (x * x + y * y) / 4)
def grad(x, y):
    c = 10 * (10 * (x + y)).cos()
    gx = 50 * (50 * x).cos() * (50 * x).sin().exp() + 70 * x.cos() * (70 * x.sin()).cos() - c + x / 2
    ey = y.exp()
    gy = 60 * ey * (60 * ey).cos() + 80 * (80 * y).cos() * (80 * y).sin().cos() - c + y / 2
    return gx, gy
def hess(x, y):
    s = 100 * (10 * (x + y)).sin()
    s5, c5 = (50 * x).sin(), (50 * x).cos()
    u = 70 * x.sin()
    hxx = s5.exp() * 2500 * (c5 * c5 - s5) - 70 * x.sin() * u.cos() - 4900 * x.cos()**2 * u.sin() + s + arb(1) / 2
    ey = y.exp(); v = 60 * ey
    s8, c8 = (80 * y).sin(), (80 * y).cos()
    hyy = v * v.cos() - v * v * v.sin() - 6400 * s8 * s8.cos() - 6400 * c8 * c8 * s8.sin() + s + arb(1) / 2
    return hxx, s, hyy

# outside [-1,1]^2 the quadratic term alone puts f above -3.2, so the square is enough
n0 = 64
h = 1.0 / n0
boxes = [(-1 + (2 * i + 1) * h, -1 + (2 * j + 1) * h) for i in range(n0) for j in range(n0)]
best = arb(10)
examined = 0
while True:
    keep = []
    for x, y in boxes:
        v = f(arb(x), arb(y)).upper()
        if v < best:
            best = v
    for x, y in boxes:
        examined += 1
        X, Y = arb(x, h), arb(y, h)
        if f(X, Y).lower() > best:
            continue
        gx, gy = grad(X, Y)
        mv = f(arb(x), arb(y)) + gx * arb(0, h) + gy * arb(0, h)
        if mv.lower() > best:
            continue
        keep.append((x, y))
    if h < 2**-17:
        break
    h /= 2
    boxes = [(x + sx * h, y + sy * h) for x, y in keep for sx in (-1, 1) for sy in (-1, 1)]
xs, ys = [k[0] for k in keep], [k[1] for k in keep]
cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
rx, ry = (max(xs) - min(xs)) / 2 + h, (max(ys) - min(ys)) / 2 + h
assert max(rx, ry) < 1e-3, "survivors are not one cluster"
ctx.prec = 200
X = [arb(cx, rx), arb(cy, ry)]
certified = False
for it in range(12):
    mx, my = arb(float(X[0].mid()) if it == 0 else X[0].mid()), arb(float(X[1].mid()) if it == 0 else X[1].mid())
    hm = hess(mx, my)
    H = arb_mat([[hm[0].mid(), hm[1].mid()], [hm[1].mid(), hm[2].mid()]])
    Yi = H.inv()
    Yi = arb_mat([[Yi[i, j].mid() for j in range(2)] for i in range(2)])
    g = grad(mx, my)
    hb = hess(X[0], X[1])
    HB = arb_mat([[hb[0], hb[1]], [hb[1], hb[2]]])
    K = arb_mat([[mx], [my]]) - Yi * arb_mat([[g[0]], [g[1]]]) + (arb_mat([[1, 0], [0, 1]]) - Yi * HB) * arb_mat([[X[0] - mx], [X[1] - my]])
    inside = all(X[i].contains_interior(K[i, 0]) for i in range(2))
    if inside:
        certified = True
    if not inside:
        break
    X = [K[0, 0], K[1, 0]]
assert certified, "Krawczyk test did not certify a critical point"
val = f(X[0], X[1])
res[4] = val.str(20, radius=False)
second[4] = f"certified: {examined} boxes, ball radius {float(val.rad()):.1e}, at x={X[0].str(12, radius=False)}, y={X[1].str(12, radius=False)}"
notes[4] = "All of [-1,1]^2 excluded except one cluster; Krawczyk proves one critical point there."
lap(4, t)

# 5. best cubic approximation to 1/Gamma on the unit disk: certified two-sided bound
t = time.time()
mp.dps = 40
th = np.linspace(0, math.pi, 600)
z = np.exp(1j * th)
fz = np.array([complex(m.rgamma(mpc(w.real, w.imag))) for w in z])
V = np.vander(z, 4, increasing=True)
phi = np.linspace(0, 2 * math.pi, 128, endpoint=False)
Aub = np.concatenate([np.column_stack([-(np.exp(-1j * p) * V).real, -np.ones(len(z))]) for p in phi])
bub = np.concatenate([-(np.exp(-1j * p) * fz).real for p in phi])
sol = linprog([0, 0, 0, 0, 1], A_ub=Aub, b_ub=bub, bounds=[(None, None)] * 5, method="highs")
c0, E0 = sol.x[:4], sol.x[4]
err = np.abs(fz - V @ c0)
peaks = [k for k in range(len(th)) if (k == 0 or err[k] >= err[k - 1]) and (k == len(th) - 1 or err[k] >= err[k + 1]) and err[k] > 0.99 * err.max()]
ang = [th[k] for k in peaks]
inner = [i for i, k in enumerate(peaks) if 0 < k < len(th) - 1]
nP = len(ang)
def e_(c, a):
    w = m.expj(a)
    return m.rgamma(w) - sum(c[j] * w**j for j in range(4))
def kkt(*u):
    c = u[:4]; E = u[4]; lam = u[5:5 + nP]; free = u[5 + nP:]
    a = [mpf(float(x)) for x in ang]
    for i, v in zip(inner, free):
        a[i] = v
    for k, p in enumerate(peaks):
        if p == len(th) - 1:
            a[k] = +m.pi
        if p == 0:
            a[k] = mpf(0)
    eq = [abs(e_(c, a[k]))**2 - E**2 for k in range(nP)]
    eq += [sum(lam[k] * m.re(m.conj(e_(c, a[k])) * m.expj(a[k] * j)) for k in range(nP)) for j in range(4)]
    eq += [sum(lam) - 1]
    eq += [m.diff(lambda s: abs(e_(c, s))**2, a[i]) for i in inner]
    return eq
start = [mpf(float(v)) for v in c0] + [mpf(float(E0))] + [mpf(1) / nP] * nP + [mpf(float(ang[i])) for i in inner]
u = m.findroot(kkt, start, tol=mpf(10)**-60, maxsteps=40)
c = [u[j] for j in range(4)]
E = u[4]
lam = [u[5 + k] for k in range(nP)]
a = [mpf(float(x)) for x in ang]
for n, i in enumerate(inner):
    a[i] = u[5 + nP + n]
for k, p in enumerate(peaks):
    if p == len(th) - 1: a[k] = +m.pi
assert all(l > 0 for l in lam)
# lower bound: weighted least squares on the extremal points, solved in ball arithmetic
ctx.prec = 130
to_arb = lambda v: arb(m.nstr(v, 35))
W = [to_arb(l) for l in lam]; tot = sum(W, arb(0)); W = [w / tot for w in W]
Z = [acb(0, to_arb(s)).exp() for s in a]
F = [w.rgamma() for w in Z]
G = arb_mat(4, 4); rhs = arb_mat(4, 1)
for i in range(4):
    rhs[i, 0] = sum((W[k] * (Z[k]**-i * F[k]).real for k in range(nP)), arb(0))
    for j in range(4):
        G[i, j] = sum((W[k] * (Z[k]**(j - i)).real for k in range(nP)), arb(0))
q = G.solve(rhs)
lb2 = sum((W[k] * (abs(F[k] - sum((q[j, 0] * Z[k]**j for j in range(4)), acb(0)))**2) for k in range(nP)), arb(0))
LB = lb2.sqrt().lower()
# upper bound: exhaust the half circle for the computed cubic
C = [to_arb(v) for v in c]
def err2(s):
    w = acb(0, s).exp()
    w2 = w + 2
    rg = w2.rgamma()
    p = C[0] + w * (C[1] + w * (C[2] + w * C[3]))
    e = w * (w + 1) * rg - p
    return e, w, w2, rg
target = (LB + arb("2e-13")) ** 2
stack = [(math.pi * (2 * i + 1) / 128, math.pi / 128 + 1e-15) for i in range(64)]
nboxes = 0
while stack:
    mid, rad = stack.pop()
    nboxes += 1
    em = err2(arb(mid))[0]
    e, w, w2, rg = err2(arb(mid, rad))
    de = ((2 * w + 1) - w * (w + 1) * w2.digamma()) * rg - (C[1] + w * (2 * C[2] + w * 3 * C[3]))
    d_abs2 = 2 * (e.conjugate() * de * acb(0, 1) * w).real
    bound = abs(em)**2 + d_abs2 * arb(0, rad)
    if bound < target:
        continue
    assert rad > 1e-10, "upper bound did not close"
    stack += [(mid - rad / 2, rad / 2 * (1 + 1e-12)), (mid + rad / 2, rad / 2 * (1 + 1e-12))]
UB = target.sqrt().upper()
res[5] = m.nstr(E, 20)
second[5] = f"certified {LB.str(15, radius=False)} <= value <= {UB.str(15, radius=False)} ({nboxes} arcs)"
notes[5] = "LP start, Newton on the optimality system, then a dual lower bound and an exhaustive upper bound."
assert LB.lower() <= to_arb(E) <= UB.upper()
lap(5, t)

# 6. biased walk on Z^2: Green's function at the origin equals 2
t = time.time()
mp.dps = 30
def G_bessel(eps):
    q = 2 * m.sqrt(mpf(1) / 16 - eps**2)
    return m.quad(lambda s: m.exp(-s) * m.besseli(0, s / 2) * m.besseli(0, q * s), [0, 10, 50, 200, 800, 3000, 12000])
e6 = m.findroot(lambda e: G_bessel(e) - 2, (mpf("0.05"), mpf("0.08")), solver="anderson")
def G_series(eps):
    # return probability after 2n steps, split into k horizontal pairs and n-k vertical pairs
    pq = mpf(1) / 16 - eps**2
    # u_{2n} = (2n)! sum_k (pq)^k (1/16)^(n-k) / (k!^2 (n-k)!^2)
    total, n, h_, v_ = mpf(0), 0, [mpf(1)], [mpf(1)]
    fact = mpf(1)
    while True:
        un = fact * m.fdot(h_, v_[::-1])
        total += un
        if n > 20 and un < mpf(10)**-24:
            return total
        n += 1
        fact *= (2 * n - 1) * (2 * n)
        h_.append(h_[-1] * pq / n**2)
        v_.append(v_[-1] / (16 * n**2))
mp.dps = 30
gs = G_series(e6)
slope = m.diff(G_bessel, e6)
res[6] = m.nstr(e6, 20)
second[6] = f"path-counting series gives G-2 = {m.nstr(gs - 2, 3)}, so shift in eps = {m.nstr((gs - 2) / slope, 3)}"
notes[6] = "A: Bessel integral for G and root finding. B: exact return-probability series."
lap(6, t)

# 7. (A^-1)_11 for the 20000 x 20000 prime matrix
t = time.time()
def primes(n):
    s = np.ones(300000, bool); s[:2] = False
    for i in range(2, 548):
        if s[i]: s[i*i::i] = False
    return np.nonzero(s)[0][:n]
N = 20000
pr = primes(N)
assert pr[-1] == 224737
diags, offs = [pr.astype(float)], [0]
k = 1
while k <= 16384:
    for o in (k, -k):
        diags.append(np.ones(N - k)); offs.append(o)
    k *= 2
A = sp.diags(diags, offs, format="csr")
rhs = np.zeros(N); rhs[0] = 1
Minv = sp.diags(1.0 / pr)
hist = []
x, info = spl.cg(A, rhs, M=Minv, rtol=1e-15, maxiter=500, callback=lambda xk: hist.append(xk[0]))
assert info == 0
y, info2 = spl.minres(A, rhs, M=Minv, rtol=1e-14, maxiter=2000)
# residual in 200-bit arithmetic (A has integer entries); A is symmetric, so x.r corrects x[0]
ctx.prec = 200
xa = [arb(float(v)) for v in x]
corr, rn2 = arb(0), arb(0)
for i in range(N):
    s_, e_i = arb(0), int(A.indptr[i + 1])
    for p in range(int(A.indptr[i]), e_i):
        s_ += int(A.data[p]) * xa[int(A.indices[p])]
    ri = (1 if i == 0 else 0) - s_
    corr += xa[i] * ri
    rn2 += ri * ri
res[7] = f"{x[0]:.16f}"
second[7] = f"MINRES {y[0]:.16f}; exact-residual norm {float(rn2.sqrt()):.1e}, first-order correction {float(corr):.1e}; {len(hist)} CG steps"
notes[7] = "Diagonally preconditioned CG, checked by MINRES and a 200-bit residual. Not a certified bound."
lap(7, t)

# 8. heated plate: exact separation of variables, checked by a spectral PDE solve
t = time.time()
mp.dps = 30
def S8(tt):
    return 4 / m.pi * m.nsum(lambda k: (-1)**int(k) / (2 * k + 1) * m.exp(-(2 * k + 1)**2 * m.pi**2 * tt / 4), [0, 40])
t8 = m.findroot(lambda tt: mpf(5) / 4 * (1 - S8(tt)**2) - 1, mpf("0.4"))
def cheb(n):
    xx = np.cos(np.pi * np.arange(n + 1) / n)
    cc = np.r_[2, np.ones(n - 1), 2] * (-1.0)**np.arange(n + 1)
    Xm = np.tile(xx, (n + 1, 1)).T
    D = np.outer(cc, 1 / cc) / (Xm - Xm.T + np.eye(n + 1))
    D -= np.diag(D.sum(1))
    return D, xx
n = 28
D, xx = cheb(n)
D2 = (D @ D)[1:-1, 1:-1]
w, Vv = np.linalg.eig(D2)
w, Vv = w.real, Vv.real
Vi = np.linalg.inv(Vv)
L = w[:, None] + w[None, :]
bx = (D @ D)[1:-1, 0]
Fm = np.outer(bx * 5.0, np.ones(n - 1))
Fh = Vi @ Fm @ Vi.T
ss = -Fh / L
mid = n // 2 - 1
def u_center(tt):
    U = Vv @ (ss * (1 - np.exp(L * tt))) @ Vv.T
    return U[mid, mid]
lo, hi = 0.3, 0.6
for _ in range(60):
    md = (lo + hi) / 2
    lo, hi = (md, hi) if u_center(md) < 1 else (lo, md)
res[8] = m.nstr(t8, 20)
second[8] = f"Chebyshev collocation, exact in time: {lo:.13f}"
notes[8] = "A: series reduces to S(t)^2 = 1/5. B: spectral discretisation of the PDE."
lap(8, t)

# 9. argmax of the oscillatory integral
t = time.time()
mp.dps = 30
def J(a):
    def g(y):
        z = a / 2 + 1j * y
        return (2 - a / z)**a * a / z**2 * m.exp(-y)
    return m.im(1j * m.expj(a / 2) * m.quad(g, [0, a / 4, a, 3 * a, 10, 30, 80]))
I = lambda a: (2 + m.sin(10 * a)) * J(a)
grid = [mpf(i) / 100 for i in range(1, 501)]
mp.dps = 15
vals = [I(g_) for g_ in grid]
top = grid[max(range(len(vals)), key=lambda i: vals[i])]
mp.dps = 34
a9 = m.findroot(lambda a: m.diff(I, a), top)
def I_B(a):
    # stay on the real axis: integrate between the zeros of sin(t), accelerate the tail
    h_ = lambda t: (2 - a / t)**a * a / t**2 * m.sin(t)
    head = m.quad(h_, [a / 2, m.pi])
    tail = m.nsum(lambda k: m.quad(h_, [k * m.pi, (k + 1) * m.pi]), [1, m.inf], method="alternating")
    return (2 + m.sin(10 * a)) * (head + tail)
mp.dps = 30
# one Newton step from A's maximiser, with five-point differences of B
hh = mpf("1e-5")
base = +a9
v = [I_B(base + k * hh) for k in (-2, -1, 0, 1, 2)]
d1 = (v[0] - 8 * v[1] + 8 * v[3] - v[4]) / (12 * hh)
d2 = (-v[0] + 16 * v[1] - 30 * v[2] + 16 * v[3] - v[4]) / (12 * hh**2)
b9 = base - d1 / d2
assert d2 < 0
res[9] = m.nstr(a9, 20)
second[9] = f"real-axis alternating series: stationary point {m.nstr(b9, 20)}, I'' = {m.nstr(d2, 5)}"
notes[9] = "A: contour quadrature, grid then stationary point. B: real-axis series between zeros, one Newton step."
lap(9, t)

# 10. Brownian exit through the ends of a 10 x 1 rectangle
t = time.time()
mp.dps = 40
a10 = m.nsum(lambda k: 4 / m.pi * (-1)**int(k) / (2 * k + 1) / m.cosh(5 * m.pi * (2 * k + 1)), [0, 12])
q = m.exp(-m.pi * 10)
lam10 = (m.jtheta(2, 0, q) / m.jtheta(3, 0, q))**4
b10 = 2 / m.pi * m.asin(m.sqrt(lam10))
res[10] = m.nstr(a10, 20)
second[10] = f"modular lambda form: {m.nstr(b10, 20)}"
notes[10] = "A: separation of variables. B: (2/pi) asin sqrt(lambda(10i))."
lap(10, t)

# comparison with the published values
published = {
 1: "0.323367431677778761399370087952170446651",
 2: "0.995262919443354160890311809426721621029",
 3: "1.274224152821228188212340639725078099472",
 4: "-3.306868647475237280076113770898515657166",
 5: "0.214335234590459639461526400184749396113",
 6: "0.0619139544739909428481752164732121769996",
 7: "0.725078346268401167468687719251160968869",
 8: "0.424011387033688363797433668593256451247",
 9: "0.785933674350371454565243986327545582962",
 10: "3.83758797925122610340713318620483910079e-7",
}
mp.dps = 50
digits = {}
for k in range(1, 11):
    pv, cv = mpf(published[k]), mpf(res[k])
    rel = abs((cv - pv) / pv)
    digits[k] = float(min(mpf(20), -m.log10(rel))) if rel else 20.0
print()
print(" k  computed                   published (Trefethen)       agreeing digits")
ok = True
for k in range(1, 11):
    mp.dps = 50
    print(f"{k:2d}  {res[k]:<26s} {m.nstr(mpf(published[k]), 20):<26s} {digits[k]:5.1f}")
    ok &= digits[k] >= 10
print("PASS" if ok else "FAIL", f"  total wall {time.time() - T0:.1f} s")
json.dump({"computed": res, "second": second, "notes": notes, "digits": digits, "timing": timing,
           "path": path, "published": published, "total_s": time.time() - T0},
          open("results.json", "w"), indent=1)
```

## Output

```
problem  1  0.3233674316777787614   second: 0.3233674316777787614   [25.34 s]
problem  2  0.99526291944335416089   second: ball radius 5.6e-37, 14 reflections   [0.33 s]
problem  3  1.274224152821192   second: two-level extrapolation 1.274224152821161   [0.7 s]
problem  4  -3.3068686474752372801   second: certified: 5320 boxes, ball radius 1.2e-58, at x=-0.0244030796944, y=0.210612427155   [0.07 s]
problem  5  0.21433523459045963946   second: certified 0.214335234590460 <= value <= 0.214335234590660 (10666 arcs)   [1.52 s]
problem  6  0.061913954473990942848   second: path-counting series gives G-2 = -3.06e-23, so shift in eps = 3.03e-24   [6.7 s]
problem  7  0.7250783462684013   second: MINRES 0.7250783462684011; exact-residual norm 7.5e-16, first-order correction -1.2e-16; 17 CG steps   [0.27 s]
problem  8  0.4240113870336883638   second: Chebyshev collocation, exact in time: 0.4240113870338   [0.05 s]
problem  9  0.78593367435037145457   second: real-axis alternating series: stationary point 0.78593367435037145457, I'' = -106.81   [53.83 s]
problem 10  3.8375879792512261034e-7   second: modular lambda form: 3.8375879792512261034e-7   [0.01 s]

 k  computed                   published (Trefethen)       agreeing digits
 1  0.3233674316777787614      0.3233674316777787614       20.0
 2  0.99526291944335416089     0.99526291944335416089      20.0
 3  1.274224152821192          1.2742241528212281882       13.5
 4  -3.3068686474752372801     -3.3068686474752372801      20.0
 5  0.21433523459045963946     0.21433523459045963946      20.0
 6  0.061913954473990942848    0.061913954473990942848     20.0
 7  0.7250783462684013         0.72507834626840116747      15.7
 8  0.4240113870336883638      0.4240113870336883638       20.0
 9  0.78593367435037145457     0.78593367435037145457      20.0
10  3.8375879792512261034e-7   3.8375879792512261034e-7    20.0
PASS   total wall 88.9 s
```

## Plot script: `plot.py`

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["matplotlib==3.11.2"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""usage: uv run plot.py results.json out.png"""
import json, math, sys
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
mpl.rcParams.update({
    "figure.figsize": (10, 5.6), "figure.dpi": 120, "savefig.dpi": 120,
    "figure.facecolor": "#fbf9f4", "axes.facecolor": "#fbf9f4", "savefig.facecolor": "#fbf9f4",
    "font.size": 13, "axes.titlesize": 15, "axes.labelsize": 13,
    "axes.edgecolor": "#1c2545", "axes.labelcolor": "#1c2545", "text.color": "#1c2545",
    "xtick.color": "#1c2545", "ytick.color": "#1c2545",
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False, "lines.linewidth": 1.6})
NAVY, GOLD, GREY = "#1c2545", "#d49a00", "#8a8f9c"

r = json.load(open(sys.argv[1]))
fig, (a, b) = plt.subplots(1, 2, gridspec_kw={"width_ratios": [1.0, 1.05]})
xs, ys = [p[0] for p in r["path"]], [p[1] for p in r["path"]]
x0, x1, y0, y1 = min(xs) - 0.7, max(xs) + 0.7, min(ys) - 0.7, max(ys) + 0.7
for i in range(math.floor(x0), math.ceil(x1) + 1):
    for j in range(math.floor(y0), math.ceil(y1) + 1):
        a.add_patch(plt.Circle((i, j), 1 / 3, fill=False, ec=GREY, lw=1))
a.plot(xs, ys, color=NAVY, lw=1.4)
a.plot(xs[0], ys[0], "o", color=NAVY, ms=6, mfc="#fbf9f4", label="start")
a.plot(xs[-1], ys[-1], "o", color=NAVY, ms=7, label="position at t = 10")
a.set_xlim(x0, x1); a.set_ylim(y0, y1); a.set_aspect("equal", adjustable="datalim")
a.set_title("Problem 2: photon among mirrors", fontsize=13)
a.set_xlabel("x"); a.set_ylabel("y")
a.legend(frameon=False, fontsize=10, loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2)

k = list(range(1, 11))
d = [r["digits"][str(i)] for i in k]
b.barh(k, d, color=NAVY, height=0.62, label="digits agreeing, computed against published")
b.axvline(10, color=GOLD, lw=2.5, label="10 digits, the challenge's score")
for i, v in zip(k, d):
    b.text(v + 0.3, i, "20+" if v >= 20 else f"{v:.1f}", va="center", fontsize=10)
b.set_yticks(k); b.invert_yaxis(); b.set_xlim(0, 23); b.set_xticks([0, 5, 10, 15, 20])
b.set_ylabel("problem"); b.set_xlabel("agreement with published 40-digit answers")
b.set_title("All ten problems", fontsize=13)
b.legend(frameon=False, fontsize=10, loc="upper center", bbox_to_anchor=(0.45, -0.14), ncol=1)
fig.suptitle("Trefethen's 100-digit challenge, recomputed", fontsize=15)
fig.subplots_adjust(left=0.095, right=0.97, top=0.86, bottom=0.24, wspace=0.22)
fig.savefig(sys.argv[2])
```

## History, including what failed

- First run, 2026-12-03: for problem 9 the second method was a Meijer G expression written from memory. It disagreed with the quadrature value by 2.2 and was discarded; the second method is now a real axis alternating series. Root finding on that series was too slow and was replaced by one Newton step with five point differences.
- Problem 7: the first version used `numpy.longdouble` for an extended precision residual. On arm64 that is ordinary double, so it checked nothing extra. It was replaced by a 200 bit Arb residual.
- The criterion did not change.

## Bench checks behind the pack

### `bench_probe.py`

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1", "highspy==1.16.1"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""One real call against each archive the applied pack names. usage: uv run bench_probe.py"""
import io, re, subprocess, tarfile
import numpy as np
import scipy.io, scipy.optimize
import highspy


def get(url, path):
    subprocess.run(["curl", "-sSL", "--fail", "-m", "90", "-o", path, url], check=True)
    return path


# Netlib LP: AFIRO, optimum from the netlib readme (MPS copy from the HiGHS test instances)
readme = open(get("https://www.netlib.org/lp/data/readme", "netlib_readme.txt"), errors="replace").read()
line = [l for l in readme.splitlines() if l.startswith("AFIRO")][0]
print("netlib readme:", " ".join(line.split()))
get("https://raw.githubusercontent.com/ERGO-Code/HiGHS/master/check/instances/afiro.mps", "afiro.mps")
h = highspy.Highs(); h.setOptionValue("output_flag", False)
h.readModel("afiro.mps"); h.run()
print("highs", h.version(), "afiro objective", f"{h.getObjectiveValue():.10e}", h.getModelStatus())

# SuiteSparse Matrix Collection
get("https://suitesparse-collection-website.herokuapp.com/MM/HB/bcsstk03.tar.gz", "bcsstk03.tar.gz")
with tarfile.open("bcsstk03.tar.gz") as t:
    data = t.extractfile("bcsstk03/bcsstk03.mtx").read()
A = scipy.io.mmread(io.BytesIO(data)).toarray()
w = np.linalg.eigvalsh(A)
print("suitesparse HB/bcsstk03", A.shape, "cond2 =", f"{w[-1] / w[0]:.4e}", "symmetric", np.allclose(A, A.T))

# NIST StRD nonlinear regression, certified values
txt = open(get("https://www.itl.nist.gov/div898/strd/nls/data/LINKS/DATA/Thurber.dat", "Thurber.dat")).read()
lines = txt.splitlines()
rows = [l.split() for l in lines if re.match(r"\s*b[1-7] =", l)]
cert = np.array([float(r[4]) for r in rows])
start = np.array([float(r[2]) for r in rows])
i0 = max(i for i, l in enumerate(lines) if l.startswith("Data:"))
d = np.array([[float(v) for v in l.split()] for l in lines[i0 + 1:] if l.strip()])
y, x = d[:, 0], d[:, 1]


def model(b):
    return (b[0] + b[1] * x + b[2] * x**2 + b[3] * x**3) / (1 + b[4] * x + b[5] * x**2 + b[6] * x**3)


r = scipy.optimize.least_squares(lambda b: model(b) - y, start, method="lm", xtol=1e-15, ftol=1e-15,
                                 gtol=1e-15, x_scale="jac", max_nfev=20000)
lre = -np.log10(np.maximum(np.abs(r.x - cert) / np.abs(cert), 1e-16))
print(f"NIST StRD Thurber ({len(y)} obs), start 1: minimum correct digits over 7 parameters = {lre.min():.1f}")
```

Output:

```
netlib readme: AFIRO 28 32 88 794 -4.6475314286E+02
highs 1.16.1 afiro objective -4.6475314286e+02 HighsModelStatus.kOptimal
suitesparse HB/bcsstk03 (112, 112) cond2 = 6.7913e+06 symmetric True
NIST StRD Thurber (37 obs), start 1: minimum correct digits over 7 parameters = 7.3
```

Two further lines used by the pack come from `probe_menu.py`, listed in the mathematical physics receipt:

```
longdouble mantissa bits: 52 (double has 52)
acb_mat.eig enclosures: ['[5.1149075414767557985 +/- 1.57e-20]', '[2.7458983116349475879 +/- 2.98e-20]', '[1.1391941468882966136 +/- 1.42e-20]']
```


## Bench probe

### 2026-12-04 rework

The same pinned Python environment is shared by the four probes; the argument selects imports and real calls. `SHARED_UV_CACHE` names the operator's one shared uv cache. `RUN` is the retained run folder. Only those two host-location aliases replace personal absolute paths below; the commands and probe bodies are otherwise retained. One process ran at a time, with a 600-second limit per run. No benchmark or first-light criterion changed.

Save as `rework_env.sh` and set `SHARED_UV_CACHE` before sourcing it:

```sh
export RUN="$PWD"
export UV_CACHE_DIR="${SHARED_UV_CACHE:?set the shared package cache}"
export UV_PYTHON_INSTALL_DIR=$RUN/rework-python
export MPLCONFIGDIR=$RUN/mpl
export XDG_CACHE_HOME=$RUN/cache
export TMPDIR=$RUN/tmp
export R_LIBS_USER=$RUN/Rlib
export PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
export R_USER=$RUN/rework-r-home
mkdir -p "$TMPDIR" "$MPLCONFIGDIR" "$XDG_CACHE_HOME" "$R_USER"
```

### `bench_probe.py`

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1", "mpmath==1.3.0", "python-flint==0.9.0", "highspy==1.16.1", "sympy==1.14.0", "matplotlib==3.11.2", "python-sat==1.9.dev25", "z3-solver==5.4.2.0", "pypdf==7.2.0", "fonttools==4.69.1"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Shared environment; call one selected field's packages once. No network calls.
usage: uv run --managed-python --script bench_probe.py <slug>
"""
import importlib.metadata as md
import io
import platform
from pathlib import Path
import sys

slug = sys.argv[1]
assert slug in ("applied", "statistics", "logic-tcs", "math-physics")
print("Python", platform.python_version(), platform.machine(), flush=True)

def version(name):
    print(name, md.version(name), flush=True)

if slug in ("applied", "math-physics"):
    import numpy as np
    version("numpy")
    print("numpy solve", np.linalg.solve([[2., 0.], [0., 3.]], [4., 9.]).tolist())
    import scipy.integrate
    version("scipy")
    print("scipy quad x^2 on [0,1]", scipy.integrate.quad(lambda x: x*x, 0, 1)[0])
    import mpmath as mp
    version("mpmath")
    mp.mp.dps = 30
    print("mpmath sqrt(2)", mp.nstr(mp.sqrt(2), 25))
    import sympy as sy
    version("sympy")
    x = sy.Symbol("x")
    print("sympy derivative", sy.diff(sy.sin(x), x))
    if slug == "applied":
        import highspy
        version("highspy")
        h = highspy.Highs()
        h.setOptionValue("output_flag", False)
        h.addVar(0, 1)
        h.changeColCost(0, -1)
        h.run()
        print("HiGHS version", h.version(), "objective", h.getObjectiveValue(), "status", h.getModelStatus())

if slug in ("applied", "statistics", "math-physics"):
    from flint import arb, fmpq, ctx
    version("python-flint")
    ctx.prec = 128
    print("flint exact rational", fmpq(1, 3) * 3, "sqrt2 ball", arb(2).sqrt())

if slug == "statistics":
    from pypdf import PdfReader, PdfWriter
    version("pypdf")
    pdf = io.BytesIO()
    writer = PdfWriter()
    writer.add_blank_page(width=72, height=72)
    writer.write(pdf)
    print("pypdf roundtrip pages", len(PdfReader(pdf).pages))
    from fontTools.ttLib import TTFont
    version("fonttools")
    import matplotlib
    font = TTFont(Path(matplotlib.get_data_path()) / "fonts/ttf/DejaVuSans.ttf")
    print("fonttools glyph count", len(font.getGlyphOrder()))
    font.close()

if slug == "logic-tcs":
    from pysat.solvers import Solver
    from pysat.card import CardEnc, EncType
    from pysat.formula import WCNF
    from pysat.examples.rc2 import RC2
    version("python-sat")
    with Solver(name="cd19", bootstrap_with=[[1], [-1]], with_proof=True) as solver:
        print("CaDiCaL 1.9.5 (cd19) contradictory units SAT", solver.solve(), "DRAT lines", len(solver.get_proof()))
    enc = CardEnc.atmost([1, 2, 3], 1, encoding=EncType.seqcounter)
    with Solver(name="cd19", bootstrap_with=enc.clauses) as solver:
        print("cardinality two forced true SAT", solver.solve(assumptions=[1, 2]))
    w = WCNF()
    w.append([1, 2]); w.append([-1], weight=1); w.append([-2], weight=2)
    with RC2(w) as solver:
        solver.compute()
        print("RC2 optimum", solver.cost)
    import z3
    version("z3-solver")
    x = z3.Int("x")
    solver = z3.Solver(); solver.add(x > 1, x < 1)
    print("z3 runtime", z3.get_version_string(), "inconsistent inequalities", solver.check())
    fp = z3.Fixedpoint(); fp.set(engine="spacer")
    bad = z3.Function("bad", z3.BoolSort()); fp.register_relation(bad)
    print("Spacer empty bad relation", fp.query(bad()))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
version("matplotlib")
fig, ax = plt.subplots(figsize=(2, 1))
ax.plot([0, 1], [0, 1])
fig.canvas.draw()
print("matplotlib rendered RGBA shape", tuple(fig.canvas.buffer_rgba().shape))
plt.close(fig)
print("BENCH PASS", slug)
```

Command (relative to the retained run folder):

```sh
source rework_env.sh
timeout 600 uv run --managed-python --script bench_probe.py applied
```

Recorded output:

```text
Downloading cpython-3.12.15-macos-aarch64-none (download) (23.9MiB)
 Downloaded cpython-3.12.15-macos-aarch64-none (download)
Downloading sympy (6.0MiB)
Downloading highspy (2.2MiB)
Downloading python-sat (2.3MiB)
Downloading python-flint (7.5MiB)
Downloading z3-solver (43.8MiB)
 Downloaded highspy
 Downloaded python-sat
 Downloaded sympy
 Downloaded python-flint
 Downloaded z3-solver
Installed 20 packages in 208ms
Python 3.12.15 arm64
numpy 2.5.5
numpy solve [2.0, 3.0]
scipy 1.18.1
scipy quad x^2 on [0,1] 0.3333333333333333
mpmath 1.3.0
mpmath sqrt(2) 1.414213562373095048801689
sympy 1.14.0
sympy derivative cos(x)
highspy 1.16.1
HiGHS version 1.16.1 objective -1.0 status HighsModelStatus.kOptimal
python-flint 0.9.0
flint exact rational 1 sqrt2 ball [1.4142135623730950488016887242096980786 +/- 3.69e-38]
matplotlib 3.11.2
matplotlib rendered RGBA shape (100, 200, 4)
BENCH PASS applied
```

All tools in this subfield's Bench were called successfully; none was removed or moved to Deeper.

## Outward-bound display rerun, 2026-12-04

The computation and criterion are unchanged. Only the bound display changed: scale by an exact integer, take floor/ceiling in ball arithmetic, require a unique integer, and print that decimal grid point. All ten computed values and their comparison digits are identical to the original cold-run results.

```text
outward bounds 0.214335234590459639461526400184 <= value <= 0.214335234590659639461526400185 (10666 arcs)
```

### `rework-applied/first_light.py`

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1", "mpmath==1.3.0", "python-flint==0.9.0"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Trefethen's ten problems (SIAM News 35(1), 2002).

Pass criterion, fixed before the first run: each of the ten computed values agrees with
the published 40-digit value to at least 10 significant digits (the challenge's own score).
Published values are used only in the final comparison.
"""
import json, math, time
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl
from scipy.optimize import linprog
from mpmath import mp, mpf, mpc
import mpmath as m
from flint import arb, acb, arb_mat, ctx

T0 = time.time()
res, notes, second = {}, {}, {}
timing = {}

def lap(k, t):
    timing[k] = round(time.time() - t, 2)
    print(f"problem {k:2d}  {res[k]}   second: {second[k]}   [{timing[k]} s]", flush=True)

# 1. lim int_eps^1 cos(log(x)/x)/x dx = int_0^inf cos(u) W'(u) du
t = time.time()
mp.dps = 30
dW = lambda z: m.lambertw(z) / (z * (1 + m.lambertw(z)))
# A: rotate the contour onto the imaginary axis
a = m.re(m.quad(lambda s: m.exp(-s) * dW(1j * s) * 1j if s else mpc(0, 1), [0, 1, 5, 20, 80]))
# B: integrate between zeros of cos and accelerate the alternating series
dWr = lambda u: dW(u) if u else mpf(1)
head = m.quad(lambda u: m.cos(u) * dWr(u), [0, m.pi / 2])
term = lambda k: m.quad(lambda u: m.cos(u) * dWr(u),
                        [(k + mpf(1) / 2) * m.pi, (k + mpf(3) / 2) * m.pi])
b = head + m.nsum(term, [0, m.inf], method="alternating")
res[1], second[1] = m.nstr(a, 20), m.nstr(b, 20)
notes[1] = "A: contour rotation. B: alternating series between zeros, accelerated."
lap(1, t)

# 2. photon among mirrors, ray traced in ball arithmetic
t = time.time()
def trace(prec):
    ctx.prec = prec
    px, py = arb("0.5"), arb("0.1")
    dx, dy = arb(1), arb(0)
    r2 = arb(1) / 9
    r = arb(1) / 3
    left, last, path = arb(10), None, [(0.5, 0.1)]
    while True:
        reach = 1.0
        while True:
            x0, y0 = float(px), float(py)
            x1, y1 = x0 + float(dx) * reach, y0 + float(dy) * reach
            hits = []
            for i in range(math.floor(min(x0, x1)) - 1, math.ceil(max(x0, x1)) + 2):
                for j in range(math.floor(min(y0, y1)) - 1, math.ceil(max(y0, y1)) + 2):
                    if (i, j) == last:
                        continue
                    ex, ey = px - i, py - j
                    bb = ex * dx + ey * dy
                    disc = bb * bb - (ex * ex + ey * ey - r2)
                    if disc < 0:
                        continue
                    assert disc > 0, "undecided discriminant"
                    s = -bb - disc.sqrt()
                    if s < 0:
                        continue
                    assert s > 0, "undecided sign"
                    hits.append((s, i, j))
            hits.sort(key=lambda h: float(h[0]))
            if hits and float(hits[0][0]) <= reach:
                break
            if reach > float(left) + 1:
                hits = []
                break
            reach *= 2
        if not hits or hits[0][0] > left:
            px, py = px + dx * left, py + dy * left
            path.append((float(px), float(py)))
            return (px * px + py * py).sqrt(), path
        s, i, j = hits[0]
        assert s < left, "undecided final segment"
        assert all(s < h[0] for h in hits[1:]), "undecided first hit"
        px, py = px + dx * s, py + dy * s
        nx, ny = (px - i) / r, (py - j) / r
        k = 2 * (dx * nx + dy * ny)
        dx, dy = dx - k * nx, dy - k * ny
        left -= s
        last = (i, j)
        path.append((float(px), float(py)))

d, path = trace(200)
d2, _ = trace(300)
assert d.overlaps(d2)
res[2], second[2] = d.str(20, radius=False), f"ball radius {float(d.rad()):.1e}, {len(path)-2} reflections"
notes[2] = "Rigorous enclosure in ball arithmetic at 200 bits, repeated at 300 bits."
lap(2, t)

# 3. norm of the infinite matrix: truncations and Richardson extrapolation
t = time.time()
def sig(N):
    i = np.arange(1, N + 1, dtype=np.float64)
    I, J = np.meshgrid(i, i, indexing="ij")
    s = I + J
    A = 1.0 / ((s - 1) * (s - 2) / 2 + I)
    v = np.ones(N) / math.sqrt(N)
    old = 0.0
    for _ in range(200):
        w = A @ v
        z = A.T @ w
        lam = float(v @ z)
        v = z / np.linalg.norm(z)
        if abs(lam - old) < 1e-17 * lam:
            break
        old = lam
    return math.sqrt(math.fsum((A @ v) ** 2))

Ns = [512, 1024, 2048, 4096]
S = [sig(N) for N in Ns]
def richardson(vals, orders):
    T = list(vals)
    for p in orders:
        T = [(2**p * T[k + 1] - T[k]) / (2**p - 1) for k in range(len(T) - 1)]
    return T
r2lvl = richardson(S, [3, 4])
r3lvl = richardson(S, [3, 4, 5])
res[3], second[3] = f"{r3lvl[-1]:.15f}", f"two-level extrapolation {r2lvl[-1]:.15f}"
notes[3] = "Truncations N = 512..4096 increase to the norm; error model N^-3, N^-4, N^-5."
lap(3, t)

# 4. global minimum: interval branch and bound, then Krawczyk
t = time.time()
ctx.prec = 100
def f(x, y):
    return ((50 * x).sin().exp() + (60 * y.exp()).sin() + (70 * x.sin()).sin()
            + (80 * y).sin().sin() - (10 * (x + y)).sin() + (x * x + y * y) / 4)
def grad(x, y):
    c = 10 * (10 * (x + y)).cos()
    gx = 50 * (50 * x).cos() * (50 * x).sin().exp() + 70 * x.cos() * (70 * x.sin()).cos() - c + x / 2
    ey = y.exp()
    gy = 60 * ey * (60 * ey).cos() + 80 * (80 * y).cos() * (80 * y).sin().cos() - c + y / 2
    return gx, gy
def hess(x, y):
    s = 100 * (10 * (x + y)).sin()
    s5, c5 = (50 * x).sin(), (50 * x).cos()
    u = 70 * x.sin()
    hxx = s5.exp() * 2500 * (c5 * c5 - s5) - 70 * x.sin() * u.cos() - 4900 * x.cos()**2 * u.sin() + s + arb(1) / 2
    ey = y.exp(); v = 60 * ey
    s8, c8 = (80 * y).sin(), (80 * y).cos()
    hyy = v * v.cos() - v * v * v.sin() - 6400 * s8 * s8.cos() - 6400 * c8 * c8 * s8.sin() + s + arb(1) / 2
    return hxx, s, hyy

# outside [-1,1]^2 the quadratic term alone puts f above -3.2, so the square is enough
n0 = 64
h = 1.0 / n0
boxes = [(-1 + (2 * i + 1) * h, -1 + (2 * j + 1) * h) for i in range(n0) for j in range(n0)]
best = arb(10)
examined = 0
while True:
    keep = []
    for x, y in boxes:
        v = f(arb(x), arb(y)).upper()
        if v < best:
            best = v
    for x, y in boxes:
        examined += 1
        X, Y = arb(x, h), arb(y, h)
        if f(X, Y).lower() > best:
            continue
        gx, gy = grad(X, Y)
        mv = f(arb(x), arb(y)) + gx * arb(0, h) + gy * arb(0, h)
        if mv.lower() > best:
            continue
        keep.append((x, y))
    if h < 2**-17:
        break
    h /= 2
    boxes = [(x + sx * h, y + sy * h) for x, y in keep for sx in (-1, 1) for sy in (-1, 1)]
xs, ys = [k[0] for k in keep], [k[1] for k in keep]
cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
rx, ry = (max(xs) - min(xs)) / 2 + h, (max(ys) - min(ys)) / 2 + h
assert max(rx, ry) < 1e-3, "survivors are not one cluster"
ctx.prec = 200
X = [arb(cx, rx), arb(cy, ry)]
certified = False
for it in range(12):
    mx, my = arb(float(X[0].mid()) if it == 0 else X[0].mid()), arb(float(X[1].mid()) if it == 0 else X[1].mid())
    hm = hess(mx, my)
    H = arb_mat([[hm[0].mid(), hm[1].mid()], [hm[1].mid(), hm[2].mid()]])
    Yi = H.inv()
    Yi = arb_mat([[Yi[i, j].mid() for j in range(2)] for i in range(2)])
    g = grad(mx, my)
    hb = hess(X[0], X[1])
    HB = arb_mat([[hb[0], hb[1]], [hb[1], hb[2]]])
    K = arb_mat([[mx], [my]]) - Yi * arb_mat([[g[0]], [g[1]]]) + (arb_mat([[1, 0], [0, 1]]) - Yi * HB) * arb_mat([[X[0] - mx], [X[1] - my]])
    inside = all(X[i].contains_interior(K[i, 0]) for i in range(2))
    if inside:
        certified = True
    if not inside:
        break
    X = [K[0, 0], K[1, 0]]
assert certified, "Krawczyk test did not certify a critical point"
val = f(X[0], X[1])
res[4] = val.str(20, radius=False)
second[4] = f"certified: {examined} boxes, ball radius {float(val.rad()):.1e}, at x={X[0].str(12, radius=False)}, y={X[1].str(12, radius=False)}"
notes[4] = "All of [-1,1]^2 excluded except one cluster; Krawczyk proves one critical point there."
lap(4, t)

# 5. best cubic approximation to 1/Gamma on the unit disk: certified two-sided bound
t = time.time()
mp.dps = 40
th = np.linspace(0, math.pi, 600)
z = np.exp(1j * th)
fz = np.array([complex(m.rgamma(mpc(w.real, w.imag))) for w in z])
V = np.vander(z, 4, increasing=True)
phi = np.linspace(0, 2 * math.pi, 128, endpoint=False)
Aub = np.concatenate([np.column_stack([-(np.exp(-1j * p) * V).real, -np.ones(len(z))]) for p in phi])
bub = np.concatenate([-(np.exp(-1j * p) * fz).real for p in phi])
sol = linprog([0, 0, 0, 0, 1], A_ub=Aub, b_ub=bub, bounds=[(None, None)] * 5, method="highs")
c0, E0 = sol.x[:4], sol.x[4]
err = np.abs(fz - V @ c0)
peaks = [k for k in range(len(th)) if (k == 0 or err[k] >= err[k - 1]) and (k == len(th) - 1 or err[k] >= err[k + 1]) and err[k] > 0.99 * err.max()]
ang = [th[k] for k in peaks]
inner = [i for i, k in enumerate(peaks) if 0 < k < len(th) - 1]
nP = len(ang)
def e_(c, a):
    w = m.expj(a)
    return m.rgamma(w) - sum(c[j] * w**j for j in range(4))
def kkt(*u):
    c = u[:4]; E = u[4]; lam = u[5:5 + nP]; free = u[5 + nP:]
    a = [mpf(float(x)) for x in ang]
    for i, v in zip(inner, free):
        a[i] = v
    for k, p in enumerate(peaks):
        if p == len(th) - 1:
            a[k] = +m.pi
        if p == 0:
            a[k] = mpf(0)
    eq = [abs(e_(c, a[k]))**2 - E**2 for k in range(nP)]
    eq += [sum(lam[k] * m.re(m.conj(e_(c, a[k])) * m.expj(a[k] * j)) for k in range(nP)) for j in range(4)]
    eq += [sum(lam) - 1]
    eq += [m.diff(lambda s: abs(e_(c, s))**2, a[i]) for i in inner]
    return eq
start = [mpf(float(v)) for v in c0] + [mpf(float(E0))] + [mpf(1) / nP] * nP + [mpf(float(ang[i])) for i in inner]
u = m.findroot(kkt, start, tol=mpf(10)**-60, maxsteps=40)
c = [u[j] for j in range(4)]
E = u[4]
lam = [u[5 + k] for k in range(nP)]
a = [mpf(float(x)) for x in ang]
for n, i in enumerate(inner):
    a[i] = u[5 + nP + n]
for k, p in enumerate(peaks):
    if p == len(th) - 1: a[k] = +m.pi
assert all(l > 0 for l in lam)
# lower bound: weighted least squares on the extremal points, solved in ball arithmetic
ctx.prec = 130
to_arb = lambda v: arb(m.nstr(v, 35))
W = [to_arb(l) for l in lam]; tot = sum(W, arb(0)); W = [w / tot for w in W]
Z = [acb(0, to_arb(s)).exp() for s in a]
F = [w.rgamma() for w in Z]
G = arb_mat(4, 4); rhs = arb_mat(4, 1)
for i in range(4):
    rhs[i, 0] = sum((W[k] * (Z[k]**-i * F[k]).real for k in range(nP)), arb(0))
    for j in range(4):
        G[i, j] = sum((W[k] * (Z[k]**(j - i)).real for k in range(nP)), arb(0))
q = G.solve(rhs)
lb2 = sum((W[k] * (abs(F[k] - sum((q[j, 0] * Z[k]**j for j in range(4)), acb(0)))**2) for k in range(nP)), arb(0))
LB = lb2.sqrt().lower()
# upper bound: exhaust the half circle for the computed cubic
C = [to_arb(v) for v in c]
def err2(s):
    w = acb(0, s).exp()
    w2 = w + 2
    rg = w2.rgamma()
    p = C[0] + w * (C[1] + w * (C[2] + w * C[3]))
    e = w * (w + 1) * rg - p
    return e, w, w2, rg
target = (LB + arb("2e-13")) ** 2
stack = [(math.pi * (2 * i + 1) / 128, math.pi / 128 + 1e-15) for i in range(64)]
nboxes = 0
while stack:
    mid, rad = stack.pop()
    nboxes += 1
    em = err2(arb(mid))[0]
    e, w, w2, rg = err2(arb(mid, rad))
    de = ((2 * w + 1) - w * (w + 1) * w2.digamma()) * rg - (C[1] + w * (2 * C[2] + w * 3 * C[3]))
    d_abs2 = 2 * (e.conjugate() * de * acb(0, 1) * w).real
    bound = abs(em)**2 + d_abs2 * arb(0, rad)
    if bound < target:
        continue
    assert rad > 1e-10, "upper bound did not close"
    stack += [(mid - rad / 2, rad / 2 * (1 + 1e-12)), (mid + rad / 2, rad / 2 * (1 + 1e-12))]
UB = target.sqrt().upper()
res[5] = m.nstr(E, 20)
scale = 10**30
lo_integer = int((LB * scale).floor().unique_fmpz())
hi_integer = int((UB * scale).ceil().unique_fmpz())
second[5] = f"outward bounds {lo_integer // scale}.{lo_integer % scale:030d} <= value <= {hi_integer // scale}.{hi_integer % scale:030d} ({nboxes} arcs)"
notes[5] = "LP start, Newton on the optimality system, then a dual lower bound and an exhaustive upper bound."
assert LB.lower() <= to_arb(E) <= UB.upper()
lap(5, t)

# 6. biased walk on Z^2: Green's function at the origin equals 2
t = time.time()
mp.dps = 30
def G_bessel(eps):
    q = 2 * m.sqrt(mpf(1) / 16 - eps**2)
    return m.quad(lambda s: m.exp(-s) * m.besseli(0, s / 2) * m.besseli(0, q * s), [0, 10, 50, 200, 800, 3000, 12000])
e6 = m.findroot(lambda e: G_bessel(e) - 2, (mpf("0.05"), mpf("0.08")), solver="anderson")
def G_series(eps):
    # return probability after 2n steps, split into k horizontal pairs and n-k vertical pairs
    pq = mpf(1) / 16 - eps**2
    # u_{2n} = (2n)! sum_k (pq)^k (1/16)^(n-k) / (k!^2 (n-k)!^2)
    total, n, h_, v_ = mpf(0), 0, [mpf(1)], [mpf(1)]
    fact = mpf(1)
    while True:
        un = fact * m.fdot(h_, v_[::-1])
        total += un
        if n > 20 and un < mpf(10)**-24:
            return total
        n += 1
        fact *= (2 * n - 1) * (2 * n)
        h_.append(h_[-1] * pq / n**2)
        v_.append(v_[-1] / (16 * n**2))
mp.dps = 30
gs = G_series(e6)
slope = m.diff(G_bessel, e6)
res[6] = m.nstr(e6, 20)
second[6] = f"path-counting series gives G-2 = {m.nstr(gs - 2, 3)}, so shift in eps = {m.nstr((gs - 2) / slope, 3)}"
notes[6] = "A: Bessel integral for G and root finding. B: exact return-probability series."
lap(6, t)

# 7. (A^-1)_11 for the 20000 x 20000 prime matrix
t = time.time()
def primes(n):
    s = np.ones(300000, bool); s[:2] = False
    for i in range(2, 548):
        if s[i]: s[i*i::i] = False
    return np.nonzero(s)[0][:n]
N = 20000
pr = primes(N)
assert pr[-1] == 224737
diags, offs = [pr.astype(float)], [0]
k = 1
while k <= 16384:
    for o in (k, -k):
        diags.append(np.ones(N - k)); offs.append(o)
    k *= 2
A = sp.diags(diags, offs, format="csr")
rhs = np.zeros(N); rhs[0] = 1
Minv = sp.diags(1.0 / pr)
hist = []
x, info = spl.cg(A, rhs, M=Minv, rtol=1e-15, maxiter=500, callback=lambda xk: hist.append(xk[0]))
assert info == 0
y, info2 = spl.minres(A, rhs, M=Minv, rtol=1e-14, maxiter=2000)
# residual in 200-bit arithmetic (A has integer entries); A is symmetric, so x.r corrects x[0]
ctx.prec = 200
xa = [arb(float(v)) for v in x]
corr, rn2 = arb(0), arb(0)
for i in range(N):
    s_, e_i = arb(0), int(A.indptr[i + 1])
    for p in range(int(A.indptr[i]), e_i):
        s_ += int(A.data[p]) * xa[int(A.indices[p])]
    ri = (1 if i == 0 else 0) - s_
    corr += xa[i] * ri
    rn2 += ri * ri
res[7] = f"{x[0]:.16f}"
second[7] = f"MINRES {y[0]:.16f}; exact-residual norm {float(rn2.sqrt()):.1e}, first-order correction {float(corr):.1e}; {len(hist)} CG steps"
notes[7] = "Diagonally preconditioned CG, checked by MINRES and a 200-bit residual. Not a certified bound."
lap(7, t)

# 8. heated plate: exact separation of variables, checked by a spectral PDE solve
t = time.time()
mp.dps = 30
def S8(tt):
    return 4 / m.pi * m.nsum(lambda k: (-1)**int(k) / (2 * k + 1) * m.exp(-(2 * k + 1)**2 * m.pi**2 * tt / 4), [0, 40])
t8 = m.findroot(lambda tt: mpf(5) / 4 * (1 - S8(tt)**2) - 1, mpf("0.4"))
def cheb(n):
    xx = np.cos(np.pi * np.arange(n + 1) / n)
    cc = np.r_[2, np.ones(n - 1), 2] * (-1.0)**np.arange(n + 1)
    Xm = np.tile(xx, (n + 1, 1)).T
    D = np.outer(cc, 1 / cc) / (Xm - Xm.T + np.eye(n + 1))
    D -= np.diag(D.sum(1))
    return D, xx
n = 28
D, xx = cheb(n)
D2 = (D @ D)[1:-1, 1:-1]
w, Vv = np.linalg.eig(D2)
w, Vv = w.real, Vv.real
Vi = np.linalg.inv(Vv)
L = w[:, None] + w[None, :]
bx = (D @ D)[1:-1, 0]
Fm = np.outer(bx * 5.0, np.ones(n - 1))
Fh = Vi @ Fm @ Vi.T
ss = -Fh / L
mid = n // 2 - 1
def u_center(tt):
    U = Vv @ (ss * (1 - np.exp(L * tt))) @ Vv.T
    return U[mid, mid]
lo, hi = 0.3, 0.6
for _ in range(60):
    md = (lo + hi) / 2
    lo, hi = (md, hi) if u_center(md) < 1 else (lo, md)
res[8] = m.nstr(t8, 20)
second[8] = f"Chebyshev collocation, exact in time: {lo:.13f}"
notes[8] = "A: series reduces to S(t)^2 = 1/5. B: spectral discretisation of the PDE."
lap(8, t)

# 9. argmax of the oscillatory integral
t = time.time()
mp.dps = 30
def J(a):
    def g(y):
        z = a / 2 + 1j * y
        return (2 - a / z)**a * a / z**2 * m.exp(-y)
    return m.im(1j * m.expj(a / 2) * m.quad(g, [0, a / 4, a, 3 * a, 10, 30, 80]))
I = lambda a: (2 + m.sin(10 * a)) * J(a)
grid = [mpf(i) / 100 for i in range(1, 501)]
mp.dps = 15
vals = [I(g_) for g_ in grid]
top = grid[max(range(len(vals)), key=lambda i: vals[i])]
mp.dps = 34
a9 = m.findroot(lambda a: m.diff(I, a), top)
def I_B(a):
    # stay on the real axis: integrate between the zeros of sin(t), accelerate the tail
    h_ = lambda t: (2 - a / t)**a * a / t**2 * m.sin(t)
    head = m.quad(h_, [a / 2, m.pi])
    tail = m.nsum(lambda k: m.quad(h_, [k * m.pi, (k + 1) * m.pi]), [1, m.inf], method="alternating")
    return (2 + m.sin(10 * a)) * (head + tail)
mp.dps = 30
# one Newton step from A's maximiser, with five-point differences of B
hh = mpf("1e-5")
base = +a9
v = [I_B(base + k * hh) for k in (-2, -1, 0, 1, 2)]
d1 = (v[0] - 8 * v[1] + 8 * v[3] - v[4]) / (12 * hh)
d2 = (-v[0] + 16 * v[1] - 30 * v[2] + 16 * v[3] - v[4]) / (12 * hh**2)
b9 = base - d1 / d2
assert d2 < 0
res[9] = m.nstr(a9, 20)
second[9] = f"real-axis alternating series: stationary point {m.nstr(b9, 20)}, I'' = {m.nstr(d2, 5)}"
notes[9] = "A: contour quadrature, grid then stationary point. B: real-axis series between zeros, one Newton step."
lap(9, t)

# 10. Brownian exit through the ends of a 10 x 1 rectangle
t = time.time()
mp.dps = 40
a10 = m.nsum(lambda k: 4 / m.pi * (-1)**int(k) / (2 * k + 1) / m.cosh(5 * m.pi * (2 * k + 1)), [0, 12])
q = m.exp(-m.pi * 10)
lam10 = (m.jtheta(2, 0, q) / m.jtheta(3, 0, q))**4
b10 = 2 / m.pi * m.asin(m.sqrt(lam10))
res[10] = m.nstr(a10, 20)
second[10] = f"modular lambda form: {m.nstr(b10, 20)}"
notes[10] = "A: separation of variables. B: (2/pi) asin sqrt(lambda(10i))."
lap(10, t)

# comparison with the published values
published = {
 1: "0.323367431677778761399370087952170446651",
 2: "0.995262919443354160890311809426721621029",
 3: "1.274224152821228188212340639725078099472",
 4: "-3.306868647475237280076113770898515657166",
 5: "0.214335234590459639461526400184749396113",
 6: "0.0619139544739909428481752164732121769996",
 7: "0.725078346268401167468687719251160968869",
 8: "0.424011387033688363797433668593256451247",
 9: "0.785933674350371454565243986327545582962",
 10: "3.83758797925122610340713318620483910079e-7",
}
mp.dps = 50
digits = {}
for k in range(1, 11):
    pv, cv = mpf(published[k]), mpf(res[k])
    rel = abs((cv - pv) / pv)
    digits[k] = float(min(mpf(20), -m.log10(rel))) if rel else 20.0
print()
print(" k  computed                   published (Trefethen)       agreeing digits")
ok = True
for k in range(1, 11):
    mp.dps = 50
    print(f"{k:2d}  {res[k]:<26s} {m.nstr(mpf(published[k]), 20):<26s} {digits[k]:5.1f}")
    ok &= digits[k] >= 10
print("PASS" if ok else "FAIL", f"  total wall {time.time() - T0:.1f} s")
json.dump({"computed": res, "second": second, "notes": notes, "digits": digits, "timing": timing,
           "path": path, "published": published, "total_s": time.time() - T0},
          open("results.json", "w"), indent=1)
```

Command (relative to the retained run folder):

```sh
source rework_env.sh
cd rework-applied
timeout 600 uv run --managed-python --script first_light.py
```

Recorded output:

```text
Installed 4 packages in 141ms
problem  1  0.3233674316777787614   second: 0.3233674316777787614   [24.41 s]
problem  2  0.99526291944335416089   second: ball radius 5.6e-37, 14 reflections   [0.0 s]
problem  3  1.274224152821192   second: two-level extrapolation 1.274224152821161   [0.55 s]
problem  4  -3.3068686474752372801   second: certified: 5320 boxes, ball radius 1.2e-58, at x=-0.0244030796944, y=0.210612427155   [0.04 s]
problem  5  0.21433523459045963946   second: outward bounds 0.214335234590459639461526400184 <= value <= 0.214335234590659639461526400185 (10666 arcs)   [1.18 s]
problem  6  0.061913954473990942848   second: path-counting series gives G-2 = -3.06e-23, so shift in eps = 3.03e-24   [5.9 s]
problem  7  0.7250783462684013   second: MINRES 0.7250783462684011; exact-residual norm 7.5e-16, first-order correction -1.2e-16; 17 CG steps   [0.23 s]
problem  8  0.4240113870336883638   second: Chebyshev collocation, exact in time: 0.4240113870338   [0.02 s]
problem  9  0.78593367435037145457   second: real-axis alternating series: stationary point 0.78593367435037145457, I'' = -106.81   [40.61 s]
problem 10  3.8375879792512261034e-7   second: modular lambda form: 3.8375879792512261034e-7   [0.0 s]

 k  computed                   published (Trefethen)       agreeing digits
 1  0.3233674316777787614      0.3233674316777787614       20.0
 2  0.99526291944335416089     0.99526291944335416089      20.0
 3  1.274224152821192          1.2742241528212281882       13.5
 4  -3.3068686474752372801     -3.3068686474752372801      20.0
 5  0.21433523459045963946     0.21433523459045963946      20.0
 6  0.061913954473990942848    0.061913954473990942848     20.0
 7  0.7250783462684013         0.72507834626840116747      15.7
 8  0.4240113870336883638      0.4240113870336883638       20.0
 9  0.78593367435037145457     0.78593367435037145457      20.0
10  3.8375879792512261034e-7   3.8375879792512261034e-7    20.0
PASS   total wall 73.0 s
```

### `compare_rework.py`

```python
# /// script
# requires-python = ">=3.12,<3.13"
# ///
from pathlib import Path
import csv
import hashlib
import json
import re

root = Path(__file__).parent
old = json.loads((root / "cold/applied-012400/work/results.json").read_text())
new = json.loads((root / "rework-applied/results.json").read_text())
print("applied computed values identical:", old["computed"] == new["computed"])
assert old["computed"] == new["computed"]
print("applied agreement digits identical:", old["digits"] == new["digits"])
assert old["digits"] == new["digits"]
print("applied all ten meet unchanged 10-digit criterion:", all(v >= 10 for v in new["digits"].values()))
print("applied problem 5:", new["second"]["5"])

for name in ("bcd_values.csv", "fig1.csv"):
    a = (root / "statistics" / name).read_bytes()
    b = (root / "rework-statistics" / name).read_bytes()
    print("statistics", name, "byte-identical:", a == b, "sha256", hashlib.sha256(b).hexdigest())
    assert a == b
rows = list(csv.DictReader((root / "rework-statistics/bcd_values.csv").open()))
print("statistics rows", len(rows), "within tolerance", sum(r["pass"] == "TRUE" for r in rows))
old = (root / "statistics/bcd.R").read_text()
new = (root / "rework-statistics/bcd.R").read_text()
print("statistics executable R code unchanged:", re.sub(r"#.*", "", old) == re.sub(r"#.*", "", new))
assert re.sub(r"#.*", "", old) == re.sub(r"#.*", "", new)

def scientific_lines(path):
    text = path.read_text()
    text = text[text.index("paper sha256"):]
    return [line for line in text.splitlines() if not re.match(r"(?:elapsed |total wall )", line)]

same = scientific_lines(root / "cold/statistics-013131/work/run.log") == scientific_lines(root / "rework-statistics/run.log")
print("statistics printed scientific output identical (elapsed timers excluded):", same)
assert same
```

Command (relative to the retained run folder):

```sh
source rework_env.sh
uv run --managed-python --script compare_rework.py
```

Recorded output:

```text
applied computed values identical: True
applied agreement digits identical: True
applied all ten meet unchanged 10-digit criterion: True
applied problem 5: outward bounds 0.214335234590459639461526400184 <= value <= 0.214335234590659639461526400185 (10666 arcs)
statistics bcd_values.csv byte-identical: True sha256 3c863f52610f2d64fd5ae53a1c0691f842f2993767581167238ea5464605cf1a
statistics fig1.csv byte-identical: True sha256 f9cd61ac32feaf79088a871ecd009180a7e01ddf2155ff44223f24bc92e757c9
statistics rows 1057 within tolerance 1055
statistics executable R code unchanged: True
statistics printed scientific output identical (elapsed timers excluded): True
```

## Recovered cold-run timing, 2026-12-04

Timing provenance recovered, 2026-12-04: `cold/applied-012400/work/timing.txt` records 23 seconds for `uv sync --script first_light.py` and 207 seconds for `uv run first_light.py`; that same folder's `run.log` contains the displayed 88.9-second internal timer. The page's 4 minutes is the 230-second sum rounded up. The wrapper measures complete commands; the script's timer starts after imports, so it covers a shorter interval. The figure covers managed-Python/environment setup and the first-result command from a new folder, not plotting or later bench probes.

```sh
cat cold/applied-012400/work/timing.txt
cat cold/applied-012400/work/run.log
```
```text
install_s=23 run_s=207 exit=0

problem  1  0.3233674316777787614   second: 0.3233674316777787614   [25.34 s]
problem  2  0.99526291944335416089   second: ball radius 5.6e-37, 14 reflections   [0.33 s]
problem  3  1.274224152821192   second: two-level extrapolation 1.274224152821161   [0.7 s]
problem  4  -3.3068686474752372801   second: certified: 5320 boxes, ball radius 1.2e-58, at x=-0.0244030796944, y=0.210612427155   [0.07 s]
problem  5  0.21433523459045963946   second: certified 0.214335234590460 <= value <= 0.214335234590660 (10666 arcs)   [1.52 s]
problem  6  0.061913954473990942848   second: path-counting series gives G-2 = -3.06e-23, so shift in eps = 3.03e-24   [6.7 s]
problem  7  0.7250783462684013   second: MINRES 0.7250783462684011; exact-residual norm 7.5e-16, first-order correction -1.2e-16; 17 CG steps   [0.27 s]
problem  8  0.4240113870336883638   second: Chebyshev collocation, exact in time: 0.4240113870338   [0.05 s]
problem  9  0.78593367435037145457   second: real-axis alternating series: stationary point 0.78593367435037145457, I'' = -106.81   [53.83 s]
problem 10  3.8375879792512261034e-7   second: modular lambda form: 3.8375879792512261034e-7   [0.01 s]

 k  computed                   published (Trefethen)       agreeing digits
 1  0.3233674316777787614      0.3233674316777787614       20.0
 2  0.99526291944335416089     0.99526291944335416089      20.0
 3  1.274224152821192          1.2742241528212281882       13.5
 4  -3.3068686474752372801     -3.3068686474752372801      20.0
 5  0.21433523459045963946     0.21433523459045963946      20.0
 6  0.061913954473990942848    0.061913954473990942848     20.0
 7  0.7250783462684013         0.72507834626840116747      15.7
 8  0.4240113870336883638      0.4240113870336883638       20.0
 9  0.78593367435037145457     0.78593367435037145457      20.0
10  3.8375879792512261034e-7   3.8375879792512261034e-7    20.0
PASS   total wall 88.9 s
```
