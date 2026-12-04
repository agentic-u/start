# Receipt: mathematics / math-physics

Ground state energy of the periodic spin-1/2 Heisenberg antiferromagnet from the Bethe ansatz.

## Published value

M. Karbach, K. Hu and G. Müller (1998), "Introduction to the Bethe Ansatz II", https://arxiv.org/abs/cond-mat/9809163v1 , Table I, (E_A - E_F)/JN. Reviewer opened https://arxiv.org/pdf/cond-mat/9809163 on 2026-12-04 and found the following rows in Table I, p. 2:

| N | Table I |
| --- | --- |
| 16 | -0.696393522538549 |
| 64 | -0.693348459146139 |
| 256 | -0.693159743366446 |
| 1024 | -0.693147965376242 |
| 4096 | -0.693147229600349 |
| limit | -0.693147180559945 |

## Pass criterion, fixed before the first run

(a) all five finite size values agree with Table I to within 1e-14; (b) exact diagonalisation at N = 16 agrees with the Bethe ansatz to within 1e-12; (c) for N <= 1024 a Krawczyk test in ball arithmetic proves the Bethe equations have a unique real, reflection symmetric solution in a small box and the enclosed energy is compatible with the table. (The same test was extended to N = 4096 after the first run passed.)

## Verdict

**Pass** on (a), (b) and (c). The largest difference from the table is 6.4e-16 at N = 4096: the refined value -0.693147229600349637535832 rounds to ...350 at 15 decimals while the table prints ...349.

What the certificate proves: a real symmetric root set exists and is unique in the box, and its energy lies in the stated ball. That this root set is the ground state rests on agreement with exact diagonalisation at N = 8 to 22, which is numerical evidence. The logarithmic corrections to the central charge are supported numerically.

“Exact diagonalisation” names the finite-system method here. The script uses SciPy's floating-point sparse eigensolver; agreement with it is numerical evidence, not an exact-arithmetic certificate.

## Environment

Darwin 25.2.0 arm64, Apple M1 Pro. uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin); Python 3.12.15.

Resolved packages:

```
numpy==2.5.5
python-flint==0.9.0
scipy==1.18.1
```

## Wall clock

Cold arrival on 2026-12-04: a new empty folder, an empty uv cache and a Python downloaded by uv.

| Step | Seconds |
| --- | --- |
| Install (`uv sync --script first_light.py`) | 11 |
| Run (`uv run first_light.py`) | 135 |
| Total | 146 |

The machine was shared with other jobs: load averages 80.65 52.33 43.71 before and 41.49 47.56 43.27 after, on 10 cores. The run step includes macOS scanning newly installed binaries on first use.

Timing provenance recovered, 2026-12-04: `cold/math-physics-012750/work/timing.txt` records 11 seconds for `uv sync --script first_light.py` and 135 seconds for `uv run first_light.py`; that same folder's `run.log` contains the displayed 18.0-second internal timer. The page's 3 minutes is the 146-second sum rounded up. The wrapper measures complete commands; the script's timer starts after imports, so it covers a shorter interval. The figure covers managed-Python/environment setup and the first-result command from a new folder, not plotting or later bench probes.

## How to run

From an empty `work/first-light/`, save the files below under the names given, then:

```sh
uv run first_light.py
uv run plot.py results.json mathematics-math-physics.png
```

## Script: `first_light.py`

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1", "python-flint==0.9.0"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Ground state of the periodic spin-1/2 Heisenberg antiferromagnet from the Bethe ansatz.

Reproduce Table I of Karbach, Hu & Mueller, "Introduction to the Bethe Ansatz II"
(arXiv:cond-mat/9809163): (E_A - E_F)/(J N) for N = 16, 64, 256, 1024, 4096, limit -ln 2.

Pass criterion, fixed before the first run:
  (a) all five finite-size values agree with Table I to within 1e-14;
  (b) exact diagonalisation at N = 16 agrees with the Bethe ansatz to within 1e-12;
  (c) for N <= 1024 a Krawczyk test in ball arithmetic proves the Bethe equations have a
      unique real, reflection-symmetric solution in a small box, and the enclosed energy
      is compatible with the table within its 1e-14.
      (The same test now also runs at N = 4096, added after the first run passed.)

usage: uv run first_light.py
"""
import json, math, sys, time
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import eigsh
from flint import arb, arb_mat, ctx

T0 = time.time()
TABLE = {16: "-0.696393522538549", 64: "-0.693348459146139", 256: "-0.693159743366446",
         1024: "-0.693147965376242", 4096: "-0.693147229600349"}
LIMIT = "-0.693147180559945"


def quantum_numbers(N):
    r = N // 2
    return -N / 4 + 0.5 + np.arange(r)


def solve_double(N):
    """Newton on the logarithmic Bethe equations, started at z = tan(pi I / N)."""
    I = quantum_numbers(N)
    z = np.tan(np.pi * I / N)
    for it in range(60):
        d = (z[:, None] - z[None, :]) / 2
        F = 2 * N * np.arctan(z) - 2 * np.pi * I - 2 * np.arctan(d).sum(1)
        K = 1 / (1 + d * d)
        J = K.copy()
        J[np.diag_indices_from(J)] = 2 * N / (1 + z * z) - (K.sum(1) - 1)
        step = np.linalg.solve(J, F)
        z = z - step
        if np.max(np.abs(step) / (1 + np.abs(z))) < 1e-13:
            return z, it + 1
    raise RuntimeError("Newton did not converge")


def energy_double(N, z):
    return math.fsum(-2 / (1 + z * z)) / N


# reflection-symmetric form: unknowns are the N/4 positive roots
def reduced_residual(N, y, I):
    m = len(y)
    two_pi = 2 * arb.pi()
    out = []
    for i in range(m):
        yi = y[i]
        s = arb(0)
        for j in range(m):
            if j != i:
                s += ((yi - y[j]) / 2).atan() + ((yi + y[j]) / 2).atan()
        s += yi.atan()                       # partner -y_i
        out.append(2 * N * yi.atan() - two_pi * arb(float(I[i])) - 2 * s)
    return out


def reduced_jacobian(N, y):
    """Jacobian of the reduced residual; works for floats or balls."""
    m = len(y)
    J = [[None] * m for _ in range(m)]
    for i in range(m):
        diag = 2 * N / (1 + y[i] * y[i])
        for j in range(m):
            if j == i:
                continue
            a = (y[i] - y[j]) / 2
            b = (y[i] + y[j]) / 2
            ka, kb = 1 / (1 + a * a), 1 / (1 + b * b)
            diag = diag - ka - kb
            J[i][j] = ka - kb
        diag = diag - 2 / (1 + y[i] * y[i])   # d/dy of 2 atan(y_i), the partner term
        J[i][i] = diag
    return J


def jacobian_double(N, y):
    a = (y[:, None] - y[None, :]) / 2
    b = (y[:, None] + y[None, :]) / 2
    ka, kb = 1 / (1 + a * a), 1 / (1 + b * b)
    J = ka - kb
    off = ka + kb
    np.fill_diagonal(off, 0)
    J[np.diag_indices_from(J)] = 2 * N / (1 + y * y) - off.sum(1) - 2 / (1 + y * y)
    return J


def refine(N, z):
    """Iterative refinement: residual in 128-bit balls, correction solved in double."""
    ctx.prec = 128
    r = N // 2
    I = quantum_numbers(N)[r // 2:]
    yd = z[r // 2:].copy()
    Jinv = np.linalg.inv(jacobian_double(N, yd))
    y = [arb(float(v)) for v in yd]
    for it in range(3):
        F = reduced_residual(N, y, I)
        Fd = np.array([float(f.mid()) for f in F])
        step = Jinv @ Fd
        y = [(y[i] - arb(float(step[i]))).mid() for i in range(len(y))]
        if np.max(np.abs(step)) < 1e-24:
            break
    return y, I, Jinv, float(np.max(np.abs(step)))


def energy_ball(N, y):
    return sum((-4 / (1 + v * v) for v in y), arb(0)) / N


def krawczyk(N, y, I, Jinv, radius):
    m = len(y)
    X = [arb(v, radius) for v in y]
    F = reduced_residual(N, y, I)
    Y = arb_mat([[arb(float(Jinv[i, j])) for j in range(m)] for i in range(m)])
    J = arb_mat(reduced_jacobian(N, X))
    Id = arb_mat([[1 if i == j else 0 for j in range(m)] for i in range(m)])
    D = arb_mat([[arb(0, radius)] for _ in range(m)])
    K = arb_mat([[y[i]] for i in range(m)]) - Y * arb_mat([[f] for f in F]) + (Id - Y * J) * D
    ok = all(X[i].contains_interior(K[i, 0]) for i in range(m))
    return ok, [K[i, 0] for i in range(m)]


def exact_diagonalisation(N):
    states = np.arange(1 << N, dtype=np.int64)
    cnt = np.zeros(1 << N, dtype=np.int8)
    for b in range(N):
        cnt += ((states >> b) & 1).astype(np.int8)
    basis = states[cnt == N // 2]
    dim = len(basis)
    diag = np.zeros(dim)
    rows, cols = [], []
    for i in range(N):
        j = (i + 1) % N
        anti = ((basis >> i) ^ (basis >> j)) & 1
        diag += np.where(anti == 1, -0.25, 0.25)
        src = np.nonzero(anti)[0]
        flipped = basis[src] ^ ((1 << i) | (1 << j))
        rows.append(np.searchsorted(basis, flipped))
        cols.append(src)
    rows, cols = np.concatenate(rows), np.concatenate(cols)
    H = sp.csr_matrix((np.full(len(rows), 0.5), (rows, cols)), shape=(dim, dim)) + sp.diags(diag)
    w = eigsh(H, k=1, which="SA", tol=1e-15, return_eigenvectors=False, ncv=40)[0]
    return w / N - 0.25, dim


out = {"table": TABLE, "N": {}, "ed": {}, "scaling": []}
roots = {}
print("(a) Bethe ansatz against Table I")
print("    N  Newton   computed (double)     computed (refined)              Table I             difference")
for N in TABLE:
    t = time.time()
    z, its = solve_double(N)
    e = energy_double(N, z)
    y, I, Jinv, last = refine(N, z)
    eb = energy_ball(N, y)
    ctx.prec = 128
    diff = float((eb - arb(TABLE[N])).mid())
    roots[N] = (z, y, I, Jinv)
    out["N"][N] = {"double": e, "refined": eb.str(24, radius=False), "table": TABLE[N], "diff": diff,
                   "newton_iterations": its, "seconds": round(time.time() - t, 2)}
    print(f"{N:5d}  {its:6d}   {e:.15f}   {eb.str(24, radius=False):<28s}  {TABLE[N]}  {diff:+.2e}"
          f"   [{time.time() - t:.1f} s]", flush=True)
ctx.prec = 128
lim = -arb(2).log()
print(f"    limit: -ln 2 = {lim.str(20, radius=False)}   Table I {LIMIT}")
pass_a = all(abs(v["diff"]) < 1e-14 for v in out["N"].values())

print("\n(b) exact diagonalisation in the S^z = 0 sector against the Bethe ansatz")
pass_b = None
for N in (8, 12, 16, 20, 22):
    t = time.time()
    e_ed, dim = exact_diagonalisation(N)
    if N % 4 == 0:
        z, _ = solve_double(N)
    else:
        z, _ = solve_double(N)
    e_ba = energy_double(N, z)
    out["ed"][N] = {"ed": e_ed, "bethe": e_ba, "diff": e_ed - e_ba, "dim": dim}
    print(f"  N={N:3d} dim={dim:7d}  ED {e_ed:.15f}  Bethe {e_ba:.15f}  diff {e_ed - e_ba:+.1e}   [{time.time() - t:.1f} s]", flush=True)
    if N == 16:
        pass_b = abs(e_ed - e_ba) < 1e-12

print("\n(c) Krawczyk certificates (existence and local uniqueness of the symmetric real root set)")
pass_c = True
cert = [N for N in TABLE if N <= (int(sys.argv[1]) if len(sys.argv) > 1 else 4096)]
for N in cert:
    t = time.time()
    z, y, I, Jinv = roots[N]
    ctx.prec = 128
    ok, K = krawczyk(N, y, I, Jinv, arb(2) ** -60)
    eK = energy_ball(N, K)
    pos = all(K[i] > (K[i - 1] if i else arb(0)) for i in range(len(K)))
    gap = abs(eK - arb(TABLE[N]))
    compatible = bool(gap < arb("1e-14"))
    pass_c &= ok and pos and compatible
    out["N"][N].update(certified=bool(ok), energy_ball=eK.str(30), radius=float(eK.rad()), cert_seconds=round(time.time() - t, 2))
    print(f"  N={N:5d} unknowns={len(y):4d} inside={ok} roots ordered={pos}  e = {eK.str(28)}   [{time.time() - t:.1f} s]", flush=True)

print("\nfinite-size scaling: c_eff(N) = 12 N^2 (-ln 2 - e(N)) / pi^2")
for N in (16, 32, 64, 128, 256, 512, 1024, 2048, 4096):
    z, _ = solve_double(N)
    ctx.prec = 128
    y = roots[N][1] if N in roots else refine(N, z)[0]
    e = energy_ball(N, y)
    c = float((12 * N * N * (-arb(2).log() - e) / arb.pi() ** 2).mid())
    out["scaling"].append({"N": N, "e": float(e.mid()), "c_eff": c})
    print(f"  N={N:5d}  e = {float(e.mid()):.15f}   c_eff = {c:.8f}   (c_eff-1) ln^3 N = {(c - 1) * math.log(N) ** 3:.4f}")

out["pass"] = {"a": pass_a, "b": bool(pass_b), "c": bool(pass_c)}
out["total_s"] = time.time() - T0
print(f"\n(a) {'PASS' if pass_a else 'FAIL'}  (b) {'PASS' if pass_b else 'FAIL'}  (c) {'PASS' if pass_c else 'FAIL'}"
      f"   total wall {time.time() - T0:.1f} s")
json.dump(out, open("results.json", "w"), indent=1)
```

## Output

```
(a) Bethe ansatz against Table I
    N  Newton   computed (double)     computed (refined)              Table I             difference
   16       6   -0.696393522538549   -0.696393522538548741493300   -0.696393522538549  +2.59e-16   [0.0 s]
   64       8   -0.693348459146139   -0.693348459146138640370408   -0.693348459146139  +3.60e-16   [0.0 s]
  256       9   -0.693159743366446   -0.693159743366445828418756   -0.693159743366446  +1.72e-16   [0.0 s]
 1024      10   -0.693147965376242   -0.693147965376241896183083   -0.693147965376242  +1.04e-16   [0.2 s]
 4096      12   -0.693147229600350   -0.693147229600349637535832   -0.693147229600349  -6.38e-16   [3.2 s]
    limit: -ln 2 = -0.69314718055994530942   Table I -0.693147180559945

(b) exact diagonalisation in the S^z = 0 sector against the Bethe ansatz
  N=  8 dim=     70  ED -0.706386676117147  Bethe -0.706386676117147  diff +3.3e-16   [0.2 s]
  N= 12 dim=    924  ED -0.698949243120434  Bethe -0.698949243120434  diff +0.0e+00   [0.0 s]
  N= 16 dim=  12870  ED -0.696393522538548  Bethe -0.696393522538549  diff +5.6e-16   [0.0 s]
  N= 20 dim= 184756  ED -0.695219326493822  Bethe -0.695219326493822  diff +3.3e-16   [0.9 s]
  N= 22 dim= 705432  ED -0.694858211443895  Bethe -0.694858211443896  diff +4.4e-16   [5.2 s]

(c) Krawczyk certificates (existence and local uniqueness of the symmetric real root set)
  N=   16 unknowns=   4 inside=True roots ordered=True  e = [-0.6963935225385487414932998436 +/- 3.71e-29]   [0.0 s]
  N=   64 unknowns=  16 inside=True roots ordered=True  e = [-0.6933484591461386403704076298 +/- 4.30e-29]   [0.0 s]
  N=  256 unknowns=  64 inside=True roots ordered=True  e = [-0.6931597433664458284187557148 +/- 6.29e-30]   [0.0 s]
  N= 1024 unknowns= 256 inside=True roots ordered=True  e = [-0.6931479653762418961830826559 +/- 3.03e-29]   [0.2 s]
  N= 4096 unknowns=1024 inside=True roots ordered=True  e = [-0.6931472296003496375358324015 +/- 3.27e-29]   [5.6 s]

finite-size scaling: c_eff(N) = 12 N^2 (-ln 2 - e(N)) / pi^2
  N=   16  e = -0.696393522538549   c_eff = 1.01045211   (c_eff-1) ln^3 N = 0.2228
  N=   32  e = -0.693953982467173   c_eff = 1.00449637   (c_eff-1) ln^3 N = 0.1872
  N=   64  e = -0.693348459146139   c_eff = 1.00239530   (c_eff-1) ln^3 N = 0.1723
  N=  128  e = -0.693197455088091   c_eff = 1.00149652   (c_eff-1) ln^3 N = 0.1709
  N=  256  e = -0.693159743366446   c_eff = 1.00103233   (c_eff-1) ln^3 N = 0.1760
  N=  512  e = -0.693150320393360   c_eff = 1.00075560   (c_eff-1) ln^3 N = 0.1834
  N= 1024  e = -0.693147965376242   c_eff = 1.00057449   (c_eff-1) ln^3 N = 0.1913
  N= 2048  e = -0.693147376739366   c_eff = 1.00044877   (c_eff-1) ln^3 N = 0.1989
  N= 4096  e = -0.693147229600350   c_eff = 1.00035798   (c_eff-1) ln^3 N = 0.2060

(a) PASS  (b) PASS  (c) PASS   total wall 18.0 s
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
N = [s["N"] for s in r["scaling"]]
gap = [-math.log(2) - s["e"] for s in r["scaling"]]
c = [s["c_eff"] for s in r["scaling"]]
tN = [int(k) for k in r["table"]]
tgap = [-math.log(2) - float(v) for v in r["table"].values()]
tc = [12 * n * n * g / math.pi**2 for n, g in zip(tN, tgap)]

fig, (a, b) = plt.subplots(1, 2)
a.loglog(N, [math.pi**2 / (12 * n * n) for n in N], "--", color=GREY, label=r"$\pi^2/12N^2$ (c = 1)")
a.loglog(N, gap, "o-", color=NAVY, ms=4, label="Bethe ansatz, computed")
a.loglog(tN, tgap, "o", ms=11, mfc="none", mec=GOLD, mew=2.2, label="Karbach, Hu, Müller, Table I")
a.set_xlabel("chain length N"); a.set_ylabel(r"$-\ln 2 - e(N)$")
a.set_title("Approach to Hulthén's limit", fontsize=13)
a.legend(frameon=False, fontsize=10, loc="lower left")
b.semilogx(N, c, "o-", color=NAVY, ms=4, label="computed")
b.semilogx(tN, tc, "o", ms=11, mfc="none", mec=GOLD, mew=2.2, label="from Table I")
b.axhline(1, ls="--", color=GREY, label="c = 1")
b.set_xlabel("chain length N"); b.set_ylabel(r"$12N^2(-\ln 2 - e(N))/\pi^2$")
b.set_title("Effective central charge", fontsize=13)
b.legend(frameon=False, fontsize=10)
b.set_ylim(0.9992, 1.0112)
for ax in (a, b):
    ax.set_xticks([16, 64, 256, 1024, 4096], ["16", "64", "256", "1024", "4096"])
    ax.minorticks_off()
fig.suptitle("Heisenberg antiferromagnetic chain: ground-state energy per site", fontsize=15)
fig.subplots_adjust(left=0.09, right=0.975, top=0.85, bottom=0.13, wspace=0.3)
fig.savefig(sys.argv[2])
```

## History, including what failed

- The first run, 2026-12-03, passed (a), (b) and (c) up to N = 1024. The N = 4096 certificate was added afterwards.

## Bench checks behind the pack

### `probe_menu.py`

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1", "mpmath==1.3.0", "python-flint==0.9.0", "sympy==1.14.0", "highspy==1.16.1"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Single real calls behind menu items and traps in the applied and mathematical-physics packs."""
import math, importlib.metadata as md
import numpy as np, scipy, mpmath as mm, sympy as sy, highspy
from scipy.integrate import solve_ivp
from flint import arb, arb_mat, acb_mat, ctx

for p in ["numpy", "scipy", "mpmath", "python-flint", "sympy", "highspy"]:
    print(p, md.version(p))
print("longdouble mantissa bits:", np.finfo(np.longdouble).nmant, "(double has 52)")

# certified eigenvalues of a nonsymmetric matrix in ball arithmetic
ctx.prec = 128
A = acb_mat([[4, 1, 0], [2, 3, 1], [0, 1, 2]])
E = A.eig()
print("acb_mat.eig enclosures:", [e.real.str(20) for e in E])

# anharmonic oscillator p^2 + x^4: ground state in a scaled harmonic-oscillator basis
mm.mp.dps = 40
def quartic(N, w):
    n = N + 4
    x = mm.zeros(n, n)
    for k in range(n - 1):
        x[k, k + 1] = x[k + 1, k] = mm.sqrt(mm.mpf(k + 1) / (2 * w))
    p2 = mm.zeros(n, n)
    for k in range(n):
        p2[k, k] = w * (2 * k + 1) / mm.mpf(2)
        if k + 2 < n:
            p2[k, k + 2] = p2[k + 2, k] = -w * mm.sqrt((k + 1) * (k + 2)) / 2
    x2 = x * x
    H = p2 + x2 * x2
    return min(mm.eigsy(H[:N, :N], eigvals_only=True))
for N in (40, 60):
    print(f"quartic oscillator E0, basis {N}:", mm.nstr(quartic(N, mm.mpf(4)), 22))

# Toda lattice: Lax-matrix eigenvalues along a numerically integrated orbit
n = 6
def toda(t, s):
    q, p = s[:n], s[n:]
    e = np.exp(q - np.roll(q, -1))
    return np.r_[p, np.roll(e, 1) - e]
def lax(s):
    q, p = s[:n], s[n:]
    a = 0.5 * np.exp((q - np.roll(q, -1)) / 2)
    L = np.diag(-p / 2)
    for k in range(n):
        L[k, (k + 1) % n] = L[(k + 1) % n, k] = a[k]
    return np.linalg.eigvalsh(L)
s0 = np.random.default_rng(1).normal(size=2 * n)
sol = solve_ivp(toda, (0, 50), s0, rtol=1e-12, atol=1e-12, method="DOP853")
print("periodic Toda, max drift of Lax eigenvalues over t=50:", f"{np.max(np.abs(lax(sol.y[:, -1]) - lax(s0))):.1e}")

# 2D Ising: free energy at the critical point from Onsager's integral against ln2/2 + 2G/pi
beta = mm.log(1 + mm.sqrt(2)) / 2
k = 2 * mm.sinh(2 * beta) / mm.cosh(2 * beta) ** 2
f = mm.log(2 * mm.cosh(2 * beta)) + mm.quad(lambda t: mm.log((1 + mm.sqrt(1 - (k * mm.sin(t)) ** 2)) / 2), [0, mm.pi / 2, mm.pi]) / (2 * mm.pi)
print("Onsager ln Z per site at criticality:", mm.nstr(f, 25), " ln2/2 + 2G/pi:", mm.nstr(mm.log(2) / 2 + 2 * mm.catalan / mm.pi, 25))

# sympy: a Lax pair identity checked symbolically (KdV)
x, t = sy.symbols("x t")
u = sy.Function("u")(x, t); g = sy.Function("g")(x, t)
L = lambda w: -sy.diff(w, x, 2) + u * w
P = lambda w: -4 * sy.diff(w, x, 3) + 6 * u * sy.diff(w, x) + 3 * sy.diff(u, x) * w
res = sy.simplify(sy.diff(u, t) * g + L(P(g)) - P(L(g)))
print("KdV Lax identity, L_t - [P, L] applied to g:", sy.factor(res))
```

Output:

```
numpy 2.5.5
scipy 1.18.1
mpmath 1.3.0
python-flint 0.9.0
sympy 1.14.0
highspy 1.16.1
longdouble mantissa bits: 52 (double has 52)
acb_mat.eig enclosures: ['[5.1149075414767557985 +/- 1.57e-20]', '[2.7458983116349475879 +/- 2.98e-20]', '[1.1391941468882966136 +/- 1.42e-20]']
quartic oscillator E0, basis 40: 1.060362090484182899647
quartic oscillator E0, basis 60: 1.060362090484182899647
periodic Toda, max drift of Lax eigenvalues over t=50: 7.7e-13
Onsager ln Z per site at criticality: 0.929695398341610214985385  ln2/2 + 2G/pi: 0.929695398341610214985385
KdV Lax identity, L_t - [P, L] applied to g: (-6*u(x, t)*Derivative(u(x, t), x) + Derivative(u(x, t), t) + Derivative(u(x, t), (x, 3)))*g(x, t)
```

### `probe_menu2.py`

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5", "mpmath==1.3.0", "python-flint==0.9.0"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Two more real calls behind mathematical-physics menu items: PSLQ and a transfer-matrix check."""
import numpy as np, mpmath as mm

mm.mp.dps = 60
beta = mm.log(1 + mm.sqrt(2)) / 2
k = 2 * mm.sinh(2 * beta) / mm.cosh(2 * beta) ** 2
f = mm.log(2 * mm.cosh(2 * beta)) + mm.quad(lambda t: mm.log((1 + mm.sqrt(1 - (k * mm.sin(t)) ** 2)) / 2), [0, mm.pi / 2, mm.pi]) / (2 * mm.pi)
rel = mm.pslq([f, mm.log(2), mm.catalan / mm.pi], tol=mm.mpf(10) ** -40, maxcoeff=1000, maxsteps=100000)
print("PSLQ on [lnZ, ln 2, G/pi]:", rel)

# XXX R-matrix R(u) = u*1 + i*P: Yang-Baxter equation and commuting transfer matrices
I2 = np.eye(2)
P = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], complex)
R = lambda u: u * np.eye(4) + 1j * P
P23 = np.kron(I2, P)
u, v = 0.37 + 0.21j, -1.13 + 0.05j
R12 = lambda w: np.kron(R(w), I2)
R23 = lambda w: np.kron(I2, R(w))
R13 = lambda w: P23 @ R12(w) @ P23
print("Yang-Baxter residual:", f"{np.linalg.norm(R12(u - v) @ R13(u) @ R23(v) - R23(v) @ R13(u) @ R12(u - v)):.1e}")


def transfer(w, n):
    dim = 2 ** n
    # monodromy as a 2x2 block matrix in the auxiliary space
    sz = np.diag([1.0, -1.0]); sp = np.array([[0, 1], [0, 0]]); sm = sp.T
    T = [[np.eye(dim, dtype=complex), np.zeros((dim, dim))], [np.zeros((dim, dim)), np.eye(dim, dtype=complex)]]
    for site in range(n):
        op = lambda a: np.kron(np.kron(np.eye(2 ** site), a), np.eye(2 ** (n - site - 1)))
        L = [[(w + 0.5j) * np.eye(dim) + 0.5j * op(sz), 1j * op(sm)], [1j * op(sp), (w + 0.5j) * np.eye(dim) - 0.5j * op(sz)]]
        T = [[sum(L[a][c] @ T[c][b] for c in range(2)) for b in range(2)] for a in range(2)]
    return T[0][0] + T[1][1]


A, B = transfer(u, 8), transfer(v, 8)
print("N=8 transfer matrices, relative commutator norm:", f"{np.linalg.norm(A @ B - B @ A) / np.linalg.norm(A @ B):.1e}")
```

Output:

```
PSLQ on [lnZ, ln 2, G/pi]: [2, -1, -4]
Yang-Baxter residual: 1.6e-15
N=8 transfer matrices, relative commutator norm: 2.5e-16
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
timeout 600 uv run --managed-python --script bench_probe.py math-physics
```

Recorded output:

```text
Python 3.12.15 arm64
numpy 2.5.5
numpy solve [2.0, 3.0]
scipy 1.18.1
scipy quad x^2 on [0,1] 0.3333333333333333
mpmath 1.3.0
mpmath sqrt(2) 1.414213562373095048801689
sympy 1.14.0
sympy derivative cos(x)
python-flint 0.9.0
flint exact rational 1 sqrt2 ball [1.4142135623730950488016887242096980786 +/- 3.69e-38]
matplotlib 3.11.2
matplotlib rendered RGBA shape (100, 200, 4)
BENCH PASS math-physics
```

All tools in this subfield's Bench were called successfully; none was removed or moved to Deeper.

## Recovered cold-run timing, 2026-12-04

Timing provenance recovered, 2026-12-04: `cold/math-physics-012750/work/timing.txt` records 11 seconds for `uv sync --script first_light.py` and 135 seconds for `uv run first_light.py`; that same folder's `run.log` contains the displayed 18.0-second internal timer. The page's 3 minutes is the 146-second sum rounded up. The wrapper measures complete commands; the script's timer starts after imports, so it covers a shorter interval. The figure covers managed-Python/environment setup and the first-result command from a new folder, not plotting or later bench probes.

```sh
cat cold/math-physics-012750/work/timing.txt
cat cold/math-physics-012750/work/run.log
```
```text
install_s=11 run_s=135 exit=0

(a) Bethe ansatz against Table I
    N  Newton   computed (double)     computed (refined)              Table I             difference
   16       6   -0.696393522538549   -0.696393522538548741493300   -0.696393522538549  +2.59e-16   [0.0 s]
   64       8   -0.693348459146139   -0.693348459146138640370408   -0.693348459146139  +3.60e-16   [0.0 s]
  256       9   -0.693159743366446   -0.693159743366445828418756   -0.693159743366446  +1.72e-16   [0.0 s]
 1024      10   -0.693147965376242   -0.693147965376241896183083   -0.693147965376242  +1.04e-16   [0.2 s]
 4096      12   -0.693147229600350   -0.693147229600349637535832   -0.693147229600349  -6.38e-16   [3.2 s]
    limit: -ln 2 = -0.69314718055994530942   Table I -0.693147180559945

(b) exact diagonalisation in the S^z = 0 sector against the Bethe ansatz
  N=  8 dim=     70  ED -0.706386676117147  Bethe -0.706386676117147  diff +3.3e-16   [0.2 s]
  N= 12 dim=    924  ED -0.698949243120434  Bethe -0.698949243120434  diff +0.0e+00   [0.0 s]
  N= 16 dim=  12870  ED -0.696393522538548  Bethe -0.696393522538549  diff +5.6e-16   [0.0 s]
  N= 20 dim= 184756  ED -0.695219326493822  Bethe -0.695219326493822  diff +3.3e-16   [0.9 s]
  N= 22 dim= 705432  ED -0.694858211443895  Bethe -0.694858211443896  diff +4.4e-16   [5.2 s]

(c) Krawczyk certificates (existence and local uniqueness of the symmetric real root set)
  N=   16 unknowns=   4 inside=True roots ordered=True  e = [-0.6963935225385487414932998436 +/- 3.71e-29]   [0.0 s]
  N=   64 unknowns=  16 inside=True roots ordered=True  e = [-0.6933484591461386403704076298 +/- 4.30e-29]   [0.0 s]
  N=  256 unknowns=  64 inside=True roots ordered=True  e = [-0.6931597433664458284187557148 +/- 6.29e-30]   [0.0 s]
  N= 1024 unknowns= 256 inside=True roots ordered=True  e = [-0.6931479653762418961830826559 +/- 3.03e-29]   [0.2 s]
  N= 4096 unknowns=1024 inside=True roots ordered=True  e = [-0.6931472296003496375358324015 +/- 3.27e-29]   [5.6 s]

finite-size scaling: c_eff(N) = 12 N^2 (-ln 2 - e(N)) / pi^2
  N=   16  e = -0.696393522538549   c_eff = 1.01045211   (c_eff-1) ln^3 N = 0.2228
  N=   32  e = -0.693953982467173   c_eff = 1.00449637   (c_eff-1) ln^3 N = 0.1872
  N=   64  e = -0.693348459146139   c_eff = 1.00239530   (c_eff-1) ln^3 N = 0.1723
  N=  128  e = -0.693197455088091   c_eff = 1.00149652   (c_eff-1) ln^3 N = 0.1709
  N=  256  e = -0.693159743366446   c_eff = 1.00103233   (c_eff-1) ln^3 N = 0.1760
  N=  512  e = -0.693150320393360   c_eff = 1.00075560   (c_eff-1) ln^3 N = 0.1834
  N= 1024  e = -0.693147965376242   c_eff = 1.00057449   (c_eff-1) ln^3 N = 0.1913
  N= 2048  e = -0.693147376739366   c_eff = 1.00044877   (c_eff-1) ln^3 N = 0.1989
  N= 4096  e = -0.693147229600350   c_eff = 1.00035798   (c_eff-1) ln^3 N = 0.2060

(a) PASS  (b) PASS  (c) PASS   total wall 18.0 s
```
