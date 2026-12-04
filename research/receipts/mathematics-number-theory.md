# Number theory: the Birch and Swinnerton-Dyer quantities of five curves, by two routes

Run on 2026-12-04, macOS 26.2 arm64 (Apple M1 Pro, 10 cores, 16 GB), Python 3.12.15, PARI 2.15.4 (through cypari 2.5.7), FLINT through python-flint 0.9.0, from an empty bench folder. Verdict: **partial**. Criteria (a) to (d) pass for all five curves, and the 1985 paper's table and three constants are reproduced. One clause of (e) fails: |L'(1)| < 1e-13 after 250 terms, where the computed value is 9.3e-12.

## Published results

1. J. E. Cremona's elliptic curve data, https://github.com/JohnCremona/ecdata at commit `6fedd3ab463a70e52061ebc0b04832ad19fd2e01` (Artistic License 2.0), files `allbsd/allbsd.00000-09999` and `aplist/aplist.00000-09999`; column meanings from `docs/file-format.txt`, label correspondence from `alllabels/`. Rank, torsion, Tamagawa product, real period, leading coefficient, regulator and analytic order of Sha, reals printed to 15 significant digits.
2. J. P. Buhler, B. H. Gross and D. B. Zagier, "On the conjecture of Birch and Swinnerton-Dyer for an elliptic curve of rank 3", Mathematics of Computation 44 (1985) 473-481, read at https://people.mpim-bonn.mpg.de/zagier/files/doi/10.2307/2007967/fulltext.pdf . For y^2 + y = x^3 - 7x + 6 (conductor 5077): eq. (8) R = 0.417143558758383969817119544618093..., eq. (9) Omega = 4.151687983086933049884175683507286..., eq. (14) lim L(E,s)/(s-1)^3 = 1.7318499001193006897919750851, and Table 2.

Curves: 11.a2, 37.a1, 389.a1, 5077.a1, 571.b1 (Cremona 11a1, 37a1, 389a1, 5077a1, 571a1): ranks 0, 1, 2, 3, and a rank 0 curve whose analytic Sha is 4.

## What was run here

Path A is PARI at 60 digits: 2-descent, saturation, canonical heights, `ellanalyticrank`, `ellbsd`. Path B does not call PARI: a_p by counting points modulo p, a_n by multiplicativity, then the rapidly convergent series for L^(r)(E,1)/r! summed in FLINT ball arithmetic with explicit bounds on the quadrature cut-off and on the tail of the series. Path A and path B are compared with each other and each with the published values.

## Criteria for the recorded run (revised after the first attempt)
(a) coefficients, conductor, rank (descent bounds and analytic), torsion and Tamagawa product equal Cremona exactly; (b) path A period, leading coefficient, regulator and Sha agree with Cremona to relative 2e-14; (c) path B leading coefficient agrees with Cremona to 2e-14 and with path A to 1e-25; (d) a_p by counting equals Cremona's at every good p < 100 and PARI's `ellap` at every good p < 1000; (e) for 5077.a1, every a_n in the paper's Table 2 exactly, every other cell within 1.5e-8, |L'(1)| < 1e-13 after 250 terms, and eq. (8), (9), (14) within 1e-27.

## What failed first, and what changed

- The first version compared with the LMFDB API at relative 1e-20. After the first records, the API answered a request with an HTML reCAPTCHA page under a success status, and the script died parsing it. The challenge was not worked around. The reference was changed to Cremona's files, which print 15 digits, and tolerances (b) and (c) were set to that precision before running against them.
- In the same first version, path A missed 1e-20 on the first curve (1.5e-19): `set_real_precision` in cypari had not raised PARI's working precision. Fixed by `default(realprecision, 60)` inside GP; verified by printing 60 digits.
- The first quadrature cut-off bound in path B was wrong for r >= 2. It was replaced by the bound in the comments of `G` before the runs recorded here. The omitted part is of order e^-160.
- **Still failing.** The |L'(1)| clause of (e) comes from page 479: "Taking 250 terms of the series in (12) gives L'(1) = 0 to 13 decimal places." The partial sum after 250 terms is 9.3e-12, from the ball arithmetic and again from PARI's `eint1` with `ellak`. It stays below 1e-13 only from term 295 on (checked to 600). This criterion was not relaxed, so the verdict remains partial. The sum is of the size of its own truncation error at 250 terms, so it is consistent with L'(1) = 0, and the paper's argument for exactness uses Gross-Zagier. Why the two differ has not been settled.

## How to rerun

Create `work/first-light/` in an empty bench folder and save the first Python block below as `work/first-light/bsd.py`. With `uv` available, run from the bench folder:

```sh
uv run --managed-python --script work/first-light/bsd.py
```

Resolved packages on the run (`uv export --script`):

```text
contourpy==1.4.0
cycler==0.12.1
cypari==2.5.7
fonttools==4.69.1
kiwisolver==1.5.1
matplotlib==3.11.2
numpy==2.5.5
packaging==26.4
pillow==13.0.0
pyparsing==3.3.3
python-dateutil==4.0.0
python-flint==0.9.0
tzdata==2026.6
```

## Script

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["cypari==2.5.7", "python-flint==0.9.0", "matplotlib==3.11.2"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""First light, number theory: the Birch and Swinnerton-Dyer quantities of five classic curves.

Two code paths, compared with Cremona's tables (pinned commit) and with Buhler, Gross and Zagier.
  path A: PARI/GP through cypari at 60 digits: 2-descent (ellrank), saturation, heights,
          ellanalyticrank, ellbsd.
  path B: no PARI. a_p by counting points, then the rapidly convergent series
          L^(r)(E,1)/r! = 2 * sum_n a_n/n * G_r(2 pi n / sqrt(N)),
          G_0(x) = exp(-x),  G_r(x) = 1/(r-1)! * integral_1^oo exp(-x y) (log y)^(r-1) dy/y,
          in FLINT ball arithmetic with explicit bounds for both truncations.

Pass criterion, fixed before running, for each of the five curves:
  (a) coefficients, conductor, rank (descent bounds and analytic), torsion order and Tamagawa
      product equal the Cremona record exactly;
  (b) path A real period, leading coefficient, regulator and analytic Sha agree with Cremona to
      relative 2e-14 (the tables print 15 significant digits);
  (c) path B leading coefficient agrees with Cremona to relative 2e-14 and with path A to 1e-25;
  (d) a_p from point counting equals Cremona's a_p at every good p < 100 and PARI's ellap at
      every good p < 1000.
And for 5077.a1 against Buhler, Gross and Zagier, Math. Comp. 44 (1985) 473-481:
  (e) every a_n in their Table 2 exactly, every other cell within 1.5e-8, |L'(1)| < 1e-13 after
      250 terms, and eq. (8), (9), (14) within 1e-27.
Outcome on 2026-12-04: the |L'(1)| clause of (e), taken from the sentence on page 479 ("L'(1) = 0
to 13 decimal places"), fails: the sum is 9.3e-12, by this code and by PARI alone. The criterion is
left as it was set, so the verdict is PARTIAL. Everything else passes.
Not claimed: path B does not prove that the lower derivatives vanish. It assumes the rank and the
sign of the functional equation; ord L(E,s) = 3 for 5077.a1 rests on Gross-Zagier.
"""
import hashlib
import json
import math
import pathlib
import platform
import sys
import time
import urllib.request

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import flint
from cypari import pari
from flint import acb, arb, ctx

start = time.time()
ECDATA = "https://raw.githubusercontent.com/JohnCremona/ecdata/6fedd3ab463a70e52061ebc0b04832ad19fd2e01/"
FILES = {
    "allbsd/allbsd.00000-09999": "b078b5226d276fbc64289833abfd8430e3f5969c657bc32f94db546e8f96e8fd",
    "aplist/aplist.00000-09999": "a1cc11fb2c53b58bcf03600cd67d8d9133a14381f1df9dac7b096c20699eca65",
}
# Cremona label -> LMFDB label (from ecdata alllabels at the same commit)
CURVES = {"11a1": "11.a2", "37a1": "37.a1", "389a1": "389.a1", "5077a1": "5077.a1", "571a1": "571.b1"}
ref = pathlib.Path("ref")
out = pathlib.Path("out")
ref.mkdir(exist_ok=True)
out.mkdir(exist_ok=True)
ctx.prec = 140
pari("default(realprecision, 60)")
pari(r"""bsd(ai) = {
  my(E = ellinit(ai), gr = ellglobalred(E), tor = elltors(E)[1], rk = ellrank(E), pts, reg, an, lead, c);
  pts = if(#rk[4], ellsaturation(E, rk[4], 100), []);
  reg = if(#pts, matdet(ellheightmatrix(E, pts)), 1);
  an = ellanalyticrank(E); lead = an[2] / an[1]!; c = ellbsd(E);
  [gr[1], gr[3], tor, rk[1], rk[2], rk[3], an[1], lead, reg, c * tor^2 / gr[3], lead / (c * reg), pts]
}""")


def fetch(path):
    local = ref / path.split("/")[1]
    if not local.exists():
        req = urllib.request.Request(ECDATA + path, headers={"User-Agent": "bench-fetch"})
        with urllib.request.urlopen(req, timeout=300) as r:
            local.write_bytes(r.read())
    digest = hashlib.sha256(local.read_bytes()).hexdigest()
    print(f"{path}  {local.stat().st_size} bytes  sha256 {digest}")
    if digest != FILES[path]:
        sys.exit(f"checksum differs for {path}")
    return local.read_text().splitlines()


def real(x):
    """PARI real -> text arb can read."""
    return str(x).replace(" E", "e")


def rel(a, b):
    """Rigorous upper bound for |a - b| / |b|."""
    a, b = arb(a), arb(b)
    return float((abs(a - b) / abs(b)).abs_upper())


def count_ap(ai, p):
    """a_p = p + 1 - #E(F_p), by brute force on the long Weierstrass equation."""
    a1, a2, a3, a4, a6 = ai
    if p == 2:
        affine = sum((y * y + a1 * x * y + a3 * y - (x**3 + a2 * x * x + a4 * x + a6)) % 2 == 0
                     for x in range(2) for y in range(2))
        return p - affine
    roots = [0] * p
    for y in range(p):
        roots[y * y % p] += 1
    return p - sum(roots[((a1 * x + a3) ** 2 + 4 * (x**3 + a2 * x * x + a4 * x + a6)) % p] for x in range(p))


def coefficients(ai, N, M):
    """a_1..a_M from point counts: multiplicativity and the Hecke recursion at prime powers."""
    a = [0] * (M + 1)
    a[1] = 1
    spf = [0] * (M + 1)
    for i in range(2, M + 1):
        if spf[i] == 0:
            for j in range(i, M + 1, i):
                spf[j] = spf[j] or i
    ap = {}
    for n in range(2, M + 1):
        p, m, pk = spf[n], n, 1
        while m % p == 0:
            m //= p
            pk *= p
        if m > 1:
            a[n] = a[pk] * a[m]
        elif pk == p:
            ap[p] = a[n] = count_ap(ai, p)          # also correct at multiplicative primes
        else:
            good = 0 if N % p == 0 else 1
            a[n] = ap[p] * a[n // p] - good * p * a[n // (p * p)]
    return a, ap


def G(r, x):
    """Enclosure of G_r(x)."""
    if r == 0:
        return (-x).exp()
    # y = exp(t): integral_0^oo exp(-x e^t) t^(r-1) dt / (r-1)!, cut at T >= max(3, r - 1)
    T = arb(max(math.log(160.0 / float(x.mid())), 3.0) if float(x.mid()) < 160 else 3.0)
    val = acb.integral(lambda t, _: (-x * t.exp()).exp() * t ** (r - 1), 0, T).real
    # for y >= Y = e^T >= e^(r-1), (log y)^(r-1)/y decreases, so the cut-off part is at most
    # T^(r-1) exp(-x Y) / (x Y) / (r-1)!
    Y = T.exp()
    tail = T ** (r - 1) * (-x * Y).exp() / (x * Y)
    return (val + arb(0, tail.abs_upper())) / math.factorial(r - 1)


def series(a, N, r, M):
    c = 2 * arb.pi() / arb(N).sqrt()
    total, partial = arb(0), []
    for n in range(1, M + 1):
        if a[n]:
            total += 2 * arb(a[n]) / n * G(r, c * n)
        partial.append(total.mid())
    # |a_n| <= d(n) sqrt(n) <= 2n and G_r(x) <= exp(-x)/x^r bound the terms after M
    x1 = c * (M + 1)
    bound = 4 * (-x1).exp() / x1 ** r / (1 - (-c).exp())
    return total + arb(0, bound.abs_upper()), partial


print("python", platform.python_version(), "| PARI", pari("version()"), "| python-flint", flint.__version__)
table = {}
for line in fetch("allbsd/allbsd.00000-09999"):
    f = line.split()
    table[f[0] + f[1] + f[2]] = f[3:]
aplist = {}
for line in fetch("aplist/aplist.00000-09999"):
    f = line.split()
    aplist[f[0] + f[1]] = f[2:27]
SMALL = [p for p in range(2, 100) if all(p % d for d in range(2, p))]

rows, curves, ok_all = [], {}, True
for cremona, lmfdb in CURVES.items():
    t0 = time.time()
    ai_s, rank_s, tors_s, cp_s, om_s, lead_s, reg_s, sha_s = table[cremona]
    ai = [int(v) for v in ai_s.strip("[]").split(",")]
    rank = int(rank_s)
    v = pari(f"bsd({ai})")
    N, tam, tor, low, high, sha2, ar = (int(v[i]) for i in range(7))
    lead, reg, omega, sha = (real(v[i]) for i in range(7, 11))

    M = int(38 * math.sqrt(N)) + 40
    a, ap = coefficients(ai, N, max(M, 1000))
    ball, partial = series(a, N, rank, M)

    iso = cremona.rstrip("0123456789")
    pub_ap = dict(zip(SMALL, aplist[iso]))
    small_good = [p for p in SMALL if N % p]
    ap_table = all(int(pub_ap[p]) == ap[p] for p in small_good)
    good = [p for p in ap if p < 1000 and N % p]
    E = pari.ellinit(ai)
    ap_pari = all(int(E.ellap(p)) == ap[p] for p in good)

    errs = {"omega": rel(omega, om_s), "lead": rel(lead, lead_s), "regulator": rel(reg, reg_s),
            "sha": rel(sha, sha_s), "series_vs_cremona": rel(ball, lead_s), "series_vs_pari": rel(ball, lead)}
    exact = (N == int(iso.rstrip("abcdefghijklmnopqrstuvwxyz")) and low == high == ar == rank
             and tor == int(tors_s) and tam == int(cp_s) and [int(E[i]) for i in range(5)] == ai)
    ok = bool(exact and ap_table and ap_pari
              and max(errs[k] for k in ("omega", "lead", "regulator", "sha", "series_vs_cremona")) < 2e-14
              and errs["series_vs_pari"] < 1e-25)
    ok_all &= ok
    curves[lmfdb] = (partial, lead, rank)
    rows.append(dict(cremona=cremona, lmfdb=lmfdb, ainvs=ai, N=N, rank=rank, torsion=tor, tamagawa=tam,
                     ellrank_third_entry=sha2, points=str(v[11]), lead_cremona=lead_s, lead_pari=lead,
                     lead_series_ball=ball.str(30), regulator=reg, sha_an=sha, terms=M,
                     rel_errors=errs, seconds=round(time.time() - t0, 1), passed=ok))
    print(f"\n{lmfdb} (Cremona {cremona})  N={N}  {ai}  rank {rank}  descent bounds [{low},{high}], "
          f"third entry {sha2}  torsion {tor}  Tamagawa {tam}")
    if rank:
        print(f"  saturated points {v[11]}")
    print(f"  L^({rank})(E,1)/{rank}!  Cremona  {lead_s}")
    print(f"               PARI     {lead[:36]}   rel {errs['lead']:.1e}")
    print(f"               series   {ball.str(30)}  ({M} terms)   vs PARI {errs['series_vs_pari']:.1e}")
    print(f"  real period  PARI     {omega[:36]}   rel {errs['omega']:.1e}")
    print(f"  regulator    PARI     {reg[:36]}   rel {errs['regulator']:.1e}")
    print(f"  analytic Sha PARI     {sha[:36]}   Cremona {sha_s}")
    print(f"  a_p: Cremona at {len(small_good)} good p < 100: {ap_table};  ellap at {len(good)} good p < 1000: {ap_pari}")
    print(f"  {'PASS' if ok else 'FAIL'}   ({rows[-1]['seconds']} s)", flush=True)

# ------------------------------------------------ Buhler, Gross and Zagier 1985, the curve of conductor 5077
# Typed from the paper: eq. (8), (9), (14) and rows of Table 2 (n, a_n, G1, G3, partial L'(1), partial L'''(1)/3!).
BGZ_R = "0.417143558758383969817119544618093"
BGZ_OMEGA = "4.151687983086933049884175683507286"
BGZ_L = "1.7318499001193006897919750851"
TABLE2 = [
    (1, 1, 1.93741992, 2.26675143, 3.87483985, 4.53350286), (2, -2, 1.32687953, .98498602, 1.22108079, 2.56353082),
    (3, -3, 1.00056041, .54955613, -.78004003, 1.46441856), (4, 2, .78875755, .34359041, .00871752, 1.80800897),
    (5, -4, .63840821, .22972608, -1.01273562, 1.44044725), (6, 6, .52596620, .16064962, .03919678, 1.76174648),
    (7, -4, .43894007, .11604939, -.46244901, 1.62911861), (8, 0, .36992797, .08592813, -.46244901, 1.62911861),
    (9, 6, .31419941, .06487957, -.04351647, 1.71562470), (10, 8, .26856035, .04977090, .38618010, 1.79525814),
    (50, -22, .00231086, .00005681, -.00236637, 1.73179489), (100, 22, .00001521, .00000013, .00001335, 1.73185001),
    (250, 48, .00000000, .00000000, .00000000, 1.73184990),
]
a, _ = coefficients([0, 0, 1, -7, 6], 5077, 1000)
_, p1 = series(a, 5077, 1, 600)
d3, p3 = series(a, 5077, 3, 600)
x = 2 * arb.pi() / arb(5077).sqrt()
worst, cells = 0.0, 0
print("\nBuhler-Gross-Zagier 1985, Table 2, recomputed by path B:")
for n, an, g1, g3, s1, s3 in TABLE2:
    mine = (float(G(1, x * n).mid()), float(G(3, x * n).mid()), float(p1[n - 1]), float(p3[n - 1]))
    worst = max([worst] + [abs(m - t) for m, t in zip(mine, (g1, g3, s1, s3))])
    cells += 4
    if a[n] != an:
        ok_all = False
        print(f"  a_{n} differs: {a[n]} against {an}")
    print(f"  n={n:3d} a_n={a[n]:4d}  G1={mine[0]:.8f} G3={mine[1]:.8f}  L'={mine[2]:+.8f}  L'''/6={mine[3]:.8f}")
row = next(r for r in rows if r["lmfdb"] == "5077.a1")
omega = real(pari("bsd([0,0,1,-7,6])")[9])
bgz = {"a_n_rows": len(TABLE2), "real_cells": cells, "max_abs_diff": worst,
       "L1_at_250_terms": float(p1[249]),
       "L1_at_250_terms_pari": float(real(pari(
           "my(E=ellinit([0,0,1,-7,6])); 2*sum(n=1,250, ellak(E,n)/n*eint1(2*Pi*n/sqrt(5077)))"))),
       "last_term_count_with_L1_above_1e-13": max(i + 1 for i, v in enumerate(p1) if abs(float(v)) >= 1e-13),
       "diff_R": float(abs(arb(row["regulator"]) - arb(BGZ_R)).abs_upper()),
       "diff_Omega": float(abs(arb(omega) - arb(BGZ_OMEGA)).abs_upper()),
       "diff_L": float(abs(d3.mid() - arb(BGZ_L)).abs_upper()),
       "series_600_terms": d3.str(32)}
bgz_ok = worst < 1.5e-8 and max(bgz["diff_R"], bgz["diff_Omega"], bgz["diff_L"]) < 1e-27
l1_ok = abs(bgz["L1_at_250_terms"]) < 1e-13
ok_all &= bgz_ok
print(f"  {len(TABLE2)} values of a_n equal; {cells} printed reals, largest difference {worst:.1e}")
print(f"  {'PASS' if l1_ok else 'FAIL'}  (e) |L'(1)| < 1e-13 after 250 terms (page 479, \"0 to 13 decimal places\")\n"
      f"    after 250 terms: balls {bgz['L1_at_250_terms']:.3e}, PARI eint1 {bgz['L1_at_250_terms_pari']:.3e};"
      f" below 1e-13 only after term {bgz['last_term_count_with_L1_above_1e-13']} (checked to 600)")
print(f"  eq.(8)  R      {row['regulator'][:36]}   |diff| {bgz['diff_R']:.1e}")
print(f"  eq.(9)  Omega  {omega[:36]}   |diff| {bgz['diff_Omega']:.1e}")
print(f"  eq.(14) series {d3.mid().str(32, radius=False)}   |diff| {bgz['diff_L']:.1e}")
print(f"  {'PASS' if bgz_ok else 'FAIL'}  (e) Table 2 and eq. (8), (9), (14)")
verdict = ("PASS" if l1_ok else "PARTIAL (one clause of (e) fails; all others pass)") if ok_all else "FAIL"

(out / "result.json").write_text(json.dumps(dict(verdict=verdict, curves=rows, bgz=bgz), indent=1))

NAVY, GOLD, GREY = "#1c2545", "#d49a00", "#8a8f9c"
matplotlib.rcParams.update({
    "figure.figsize": (10, 5.6), "figure.dpi": 120, "savefig.dpi": 120,
    "figure.facecolor": "#fbf9f4", "axes.facecolor": "#fbf9f4", "savefig.facecolor": "#fbf9f4",
    "font.size": 13, "axes.titlesize": 15, "axes.labelsize": 13,
    "axes.edgecolor": NAVY, "axes.labelcolor": NAVY, "text.color": NAVY,
    "xtick.color": NAVY, "ytick.color": NAVY,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "lines.linewidth": 1.6,
})
fig, (ax, bx) = plt.subplots(1, 2, gridspec_kw=dict(width_ratios=[1, 1.1]))
ax.axhline(float(BGZ_L), color=GOLD, lw=5, alpha=0.75, label="published (1985): 1.73184990")
ax.plot(range(1, 601), [float(v) for v in p3], color=NAVY, label="partial sums from point counts")
ax.set_xlim(0, 120)
ax.set_ylim(1.4, 2.05)
ax.set_xlabel("terms of the series")
ax.set_title("5077.a1:  L'''(E,1) / 3!", fontsize=13)
ax.legend(frameon=False, loc="upper right", fontsize=11)
styles = {"11.a2": (GREY, "-"), "37.a1": (GREY, "--"), "389.a1": (GREY, ":"),
          "5077.a1": (NAVY, "-"), "571.b1": (NAVY, "--")}
for label, (partial, value, r) in curves.items():
    err = [max(float((abs(v - arb(value).mid()) / arb(value).mid()).abs_upper()), 1e-34) for v in partial]
    colour, ls = styles[label]
    bx.semilogy(range(1, len(err) + 1), err, color=colour, ls=ls, lw=1.2, label=f"{label} (rank {r})")
bx.axhline(1e-15, color=GOLD, lw=2, label="digits printed in the tables")
bx.set_xlabel("terms of the series")
bx.set_title("relative distance from PARI's value", fontsize=13)
bx.set_xlim(0, 1100)
bx.set_ylim(1e-33, 1e3)
bx.legend(frameon=False, fontsize=10, loc="upper right")
fig.suptitle("BSD leading coefficients by two independent routes", fontsize=15)
fig.tight_layout()
fig.savefig(out / "first-light.png")
print(f"\nwall {time.time() - start:.1f} s   VERDICT: {verdict}")
sys.exit(0 if ok_all else 1)
```

## Output

```text
python 3.12.15 | PARI [2, 15, 4] | python-flint 0.9.0
allbsd/allbsd.00000-09999  6307455 bytes  sha256 b078b5226d276fbc64289833abfd8430e3f5969c657bc32f94db546e8f96e8fd
aplist/aplist.00000-09999  3809559 bytes  sha256 a1cc11fb2c53b58bcf03600cd67d8d9133a14381f1df9dac7b096c20699eca65

11.a2 (Cremona 11a1)  N=11  [0, -1, 1, -10, -20]  rank 0  descent bounds [0,0], third entry 0  torsion 5  Tamagawa 5
  L^(0)(E,1)/0!  Cremona  0.253841860855911
               PARI     0.2538418608559106843377589233509094   rel 1.2e-15
               series   [0.253841860855910684337758923351 +/- 9.06e-32]  (166 terms)   vs PARI 3.1e-40
  real period  PARI     1.2692093042795534216887946167545473   rel 2.7e-15
  regulator    PARI     1   rel 0.0e+00
  analytic Sha PARI     1.0000000000000000000000000000000000   Cremona 1
  a_p: Cremona at 24 good p < 100: True;  ellap at 167 good p < 1000: True
  PASS   (0.0 s)

37.a1 (Cremona 37a1)  N=37  [0, 0, 1, -1, 0]  rank 1  descent bounds [1,1], third entry 0  torsion 1  Tamagawa 1
  saturated points [[0, -1]]
  L^(1)(E,1)/1!  Cremona  0.305999773834052
               PARI     0.3059997738340523018204836833216764   rel 9.9e-16
               series   [0.305999773834052301820483683322 +/- 3.24e-31]  (271 terms)   vs PARI 4.6e-40
  real period  PARI     5.9869172924639192596640199589050163   rel 1.2e-16
  regulator    PARI     0.0511114082399688402358860997569420   rel 7.9e-16
  analytic Sha PARI     1.0000000000000000000000000000000000   Cremona 1.00000000000000
  a_p: Cremona at 24 good p < 100: True;  ellap at 167 good p < 1000: True
  PASS   (0.0 s)

389.a1 (Cremona 389a1)  N=389  [0, 1, 1, -2, 0]  rank 2  descent bounds [2,2], third entry 0  torsion 1  Tamagawa 1
  saturated points [[0, -1], [1, 0]]
  L^(2)(E,1)/2!  Cremona  0.759316500288427
               PARI     0.7593165002884267702301926078947220   rel 3.0e-16
               series   [0.759316500288426770230192607895 +/- 2.79e-31]  (789 terms)   vs PARI 1.2e-39
  real period  PARI     4.9804251217101101506427155838846049   rel 3.0e-17
  regulator    PARI     0.1524601779431437516243247570494558   rel 1.6e-15
  analytic Sha PARI     1.0000000000000000000000000000000000   Cremona 1.00000000000000
  a_p: Cremona at 25 good p < 100: True;  ellap at 167 good p < 1000: True
  PASS   (0.1 s)

5077.a1 (Cremona 5077a1)  N=5077  [0, 0, 1, -7, 6]  rank 3  descent bounds [3,3], third entry 0  torsion 1  Tamagawa 1
  saturated points [[1, -1], [2, -1], [0, -3]]
  L^(3)(E,1)/3!  Cremona  1.73184990011930
               PARI     1.7318499001193006897919750850601528   rel 4.0e-16
               series   [1.73184990011930068979197508506 +/- 1.53e-31]  (2747 terms)   vs PARI 3.3e-39
  real period  PARI     4.1516879830869330498841756835072862   rel 7.3e-16
  regulator    PARI     0.4171435587583839698171195446180933   rel 7.2e-17
  analytic Sha PARI     1.0000000000000000000000000000000000   Cremona 1.00000000000000
  a_p: Cremona at 25 good p < 100: True;  ellap at 168 good p < 1000: True
  PASS   (0.4 s)

571.b1 (Cremona 571a1)  N=571  [0, -1, 1, -929, -10595]  rank 0  descent bounds [0,0], third entry 2  torsion 1  Tamagawa 1
  L^(0)(E,1)/0!  Cremona  1.72936502508744
               PARI     1.7293650250874438809412704044171868   rel 2.2e-15
               series   [1.72936502508744388094127040442 +/- 2.82e-30]  (948 terms)   vs PARI 6.6e-40
  real period  PARI     0.4323412562718609702353176011042967   rel 6.9e-17
  regulator    PARI     1   rel 0.0e+00
  analytic Sha PARI     4.0000000000000000000000000000000000   Cremona 4
  a_p: Cremona at 25 good p < 100: True;  ellap at 167 good p < 1000: True
  PASS   (0.0 s)

Buhler-Gross-Zagier 1985, Table 2, recomputed by path B:
  n=  1 a_n=   1  G1=1.93741992 G3=2.26675143  L'=+3.87483985  L'''/6=4.53350286
  n=  2 a_n=  -2  G1=1.32687953 G3=0.98498602  L'=+1.22108079  L'''/6=2.56353082
  n=  3 a_n=  -3  G1=1.00056041 G3=0.54955613  L'=-0.78004003  L'''/6=1.46441856
  n=  4 a_n=   2  G1=0.78875755 G3=0.34359041  L'=+0.00871752  L'''/6=1.80800897
  n=  5 a_n=  -4  G1=0.63840821 G3=0.22972608  L'=-1.01273562  L'''/6=1.44044725
  n=  6 a_n=   6  G1=0.52596620 G3=0.16064962  L'=+0.03919678  L'''/6=1.76174648
  n=  7 a_n=  -4  G1=0.43894007 G3=0.11604939  L'=-0.46244901  L'''/6=1.62911861
  n=  8 a_n=   0  G1=0.36992797 G3=0.08592813  L'=-0.46244901  L'''/6=1.62911861
  n=  9 a_n=   6  G1=0.31419941 G3=0.06487957  L'=-0.04351647  L'''/6=1.71562470
  n= 10 a_n=   8  G1=0.26856035 G3=0.04977090  L'=+0.38618010  L'''/6=1.79525814
  n= 50 a_n= -22  G1=0.00231086 G3=0.00005681  L'=-0.00236637  L'''/6=1.73179489
  n=100 a_n=  22  G1=0.00001521 G3=0.00000013  L'=+0.00001335  L'''/6=1.73185001
  n=250 a_n=  48  G1=0.00000000 G3=0.00000000  L'=+0.00000000  L'''/6=1.73184990
  13 values of a_n equal; 52 printed reals, largest difference 4.8e-09
  FAIL  (e) |L'(1)| < 1e-13 after 250 terms (page 479, "0 to 13 decimal places")
    after 250 terms: balls 9.332e-12, PARI eint1 9.332e-12; below 1e-13 only after term 294 (checked to 600)
  eq.(8)  R      0.4171435587583839698171195446180933   |diff| 4.0e-34
  eq.(9)  Omega  4.1516879830869330498841756835072862   |diff| 3.0e-34
  eq.(14) series 1.7318499001193006897919750851016   |diff| 1.6e-30
  PASS  (e) Table 2 and eq. (8), (9), (14)

wall 4.0 s   VERDICT: PARTIAL (one clause of (e) fails; all others pass)
real 55.24
user 19.62
sys 2.99
exit 0
```

## Reading the result

- Numerical agreement: five curves against Cremona's tables at relative 2e-14, and the 1985 table and constants for 5077.a1. Not reproduced: the paper's sentence about 250 terms. The reference changed from LMFDB to Cremona and the tolerance from 1e-20 to 2e-14 after the first attempt; this independently requires a partial outcome under review rule B.
- Checked independently: the leading coefficients by two routes that share no number theory code (PARI on one side, point counting and FLINT ball arithmetic on the other), agreeing to better than 1e-38.
- Analytic Sha equal to 1 or 4 to the working precision is a numerical statement. It is not a proof of the order of Sha, and nothing here proves the Birch and Swinnerton-Dyer conjecture for any curve.
- Path B assumes the rank and the sign of the functional equation. It does not show that lower derivatives vanish; for 5077.a1 that rests on Gross-Zagier. PARI's `ellanalyticrank` decides it numerically.

## Checks behind the pack's menu (separate scripts, same session)

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["cypari==2.5.7", "python-flint==0.9.0"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""One real call behind each number theory menu item that leans on the bench. Not the first light.

usage: bench_nt.py <ref folder of a finished first-light run (Cremona allbsd and aplist)>
"""
import pathlib
import sys
import time

import flint
from cypari import pari

ref = pathlib.Path(sys.argv[1])
start = time.time()
print("PARI", pari("version()"), "| python-flint", flint.__version__)
pari.allocatemem(512 * 10**6)
pari("default(realprecision, 38)")
calls = {
    "class group of Q(sqrt(-5077)), certified (bnfinit, bnfcertify)":
        "my(K=bnfinit(x^2+5077)); [K.clgp.no, K.clgp.cyc, bnfcertify(K)]",
    "dim of the new subspace of S_2(Gamma0(5077))": "mfdim([5077,2],0)",
    "newforms of weight 2 level 37 (mfeigenbasis)": "[mfcoefs(f,12) | f <- mfeigenbasis(mfinit([37,2],0))]",
    "zeros of zeta up to height 30 (lfunzeros)": "lfunzeros(lfuncreate(1),30)",
    "zeros of L(E,s) up to height 10 for 37.a1": "lfunzeros(lfuncreate(ellinit([0,0,1,-1,0])),10)",
    "Thue equation x^3-2y^3=6, unconditionally (thueinit flag 1)": "thue(thueinit(x^3-2,1),6)",
    "rational points on y^2=x^6+x+1 up to height 1000": "#hyperellratpoints(x^6+x+1,1000)",
    "a_p at the 100000th prime on 5077.a1": "ellap(ellinit([0,0,1,-7,6]),prime(100000))",
    "primality certificate for nextprime(10^100), then validated": "primecertisvalid(primecert(nextprime(10^100)))",
    "2-descent on y^2=x^3-157^2 x (ellrank)": "my(r=ellrank(ellinit([-157^2,0]),1)); [r[1],r[2],r[3],#r[4]]",
}
for name, code in calls.items():
    t = time.time()
    try:
        print(f"ok    {name}: {str(pari(code))[:140]}   ({time.time() - t:.1f} s)", flush=True)
    except Exception as exc:
        print(f"FAIL  {name}: {exc}", flush=True)
print("ok    flint factorisation of x^3-2x^2-5x+6:", flint.fmpz_poly([6, -5, -2, 1]).factor())
flint.ctx.prec = 200
print("ok    flint ball for zeta(3):", flint.arb(3).zeta())

# average a_p by rank over Cremona's classes with conductor in [7500, 10000)
rank = {}
for line in (ref / "allbsd.00000-09999").read_text().splitlines():
    f = line.split()
    rank.setdefault(f[0] + f[1], int(f[4]))
primes = [p for p in range(2, 100) if all(p % d for d in range(2, p))]
sums = {}
for line in (ref / "aplist.00000-09999").read_text().splitlines():
    f = line.split()
    N, key = int(f[0]), f[0] + f[1]
    if not 7500 <= N < 10000 or rank.get(key) not in (0, 1):
        continue
    for p, v in zip(primes, f[2:27]):
        if N % p:
            s = sums.setdefault((rank[key], p), [0, 0])
            s[0] += int(v)
            s[1] += 1
for r in (0, 1):
    row = [sums[(r, p)][0] / sums[(r, p)][1] for p in primes]
    classes = max(sums[(r, p)][1] for p in primes)
    print(f"mean a_p, rank {r}, conductor 7500-9999 (up to {classes} classes): "
          + " ".join(f"{p}:{v:+.2f}" for p, v in zip(primes, row) if p in (2, 11, 23, 47, 71, 97)))
print(f"total {time.time() - start:.1f} s")
```

```text
Installed 2 packages in 9ms
PARI [2, 15, 4] | python-flint 0.9.0
PARI stack size set to 512000000 bytes, maximum size set to 512000000
ok    class group of Q(sqrt(-5077)), certified (bnfinit, bnfcertify): [22, [22], 1]   (0.0 s)
ok    dim of the new subspace of S_2(Gamma0(5077)): 422   (0.0 s)
ok    newforms of weight 2 level 37 (mfeigenbasis): [[0, 1, 0, 1, -2, 0, 0, -1, 0, -2, 0, 3, -2], [0, 1, -2, -3, 2, -2, 6, -1, 0, 6, 4, -5, -6]]   (0.0 s)
ok    zeros of zeta up to height 30 (lfunzeros): [14.134725141734693790457251983562470271, 21.022039638771554992628479593896902777, 25.010857580145688763213790992562821819]   (0.0 s)
ok    zeros of L(E,s) up to height 10 for 37.a1: [0, 5.0031700140066586953462731557096274931, 6.8703912169544319485246521624010338820, 8.0143308078728792234188991969279241015, 9.93309835360   (0.0 s)
ok    Thue equation x^3-2y^3=6, unconditionally (thueinit flag 1): [[2, 1]]   (0.0 s)
ok    rational points on y^2=x^6+x+1 up to height 1000: 6   (0.0 s)
ok    a_p at the 100000th prime on 5077.a1: 835   (0.0 s)
ok    primality certificate for nextprime(10^100), then validated: 1   (0.1 s)
ok    2-descent on y^2=x^3-157^2 x (ellrank): [1, 1, 0, 0]   (0.0 s)
ok    flint factorisation of x^3-2x^2-5x+6: (1, [(x + 2, 1), (x + (-1), 1), (x + (-3), 1)])
ok    flint ball for zeta(3): [1.2020569031595942853997381615114499907649862923404988817923 +/- 3.05e-59]
mean a_p, rank 0, conductor 7500-9999 (up to 4284 classes): 2:+0.20 11:+0.75 23:+0.89 47:+1.20 71:+1.00 97:+0.92
mean a_p, rank 1, conductor 7500-9999 (up to 5137 classes): 2:-0.10 11:-0.23 23:-0.36 47:-0.63 71:-0.83 97:-1.21
total 0.3 s
```

The right triangle of area 157, from a Heegner point, verified in exact rational arithmetic:

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["cypari==2.5.7"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Heegner point on y^2 = x^3 - 157^2 x and the right triangle of area 157, checked exactly."""
import time
from fractions import Fraction

from cypari import pari

pari.allocatemem(512 * 10**6)
t = time.time()
P = pari("E=ellinit([-157^2,0]); P=ellheegner(E)")
x, y = Fraction(str(P[0])), Fraction(str(P[1]))
a = abs((x * x - 157**2) / y)
b = abs(2 * 157 * x / y)
c = abs((x * x + 157**2) / y)
print("on curve:", y * y == x**3 - 157**2 * x)
print("right triangle:", a * a + b * b == c * c, "| area 157:", a * b / 2 == 157)
print("a =", a)
print("b =", b)
print("c =", c)
print("digits in c numerator:", len(str(c.numerator)))
print("canonical height:", str(pari("ellheight(E,P)"))[:20])
print(f"{time.time() - t:.1f} s")
```

```text
Installed 1 package in 34ms
PARI stack size set to 512000000 bytes, maximum size set to 512000000
on curve: True
right triangle: True | area 157: True
a = 411340519227716149383203/21666555693714761309610
b = 6803298487826435051217540/411340519227716149383203
c = 224403517704336969924557513090674863160948472041/8912332268928859588025535178967163570016480830
digits in c numerator: 48
canonical height: 54.6008892940170
0.3 s
```

## Wall-clock

55 s (1 minute, rounded up) for the one command above on the laptop's internal SSD, with empty uv, Python and font caches, while other jobs held the load average between 60 and 75. The script itself took 4 s; the rest was getting Python and packages and loading them for the first time. Earlier runs of the same computation from other empty folders took 74 s and 117 s. About 55 MB downloaded, of which 10 MB is Cremona's two files; the bench folder is about 340 MB afterwards, mostly uv's cache. No account, key or administrator access.

## Second-agent review, 2026-12-04

Opened the full Buhler-Gross-Zagier paper: page 479, equation (14), prints `1.7318499001193006897919750851`; the same page says "Taking 250 terms of the series in (12) gives L'(1) = 0 to 13 decimal places." Table 2 is on page 480. Opened the pinned Cremona allbsd file and located all five records, including `5077 a 1` with leading coefficient `1.73184990011930` and `571 a 1` with analytic Sha `4`. This verifies the references, not a new execution.

Every numerical value in the pack's First light and the page's firstLight block traces to the recorded output or its wall-clock paragraph. The 295-term wording means after the last failing term 294, only through the 600 terms checked. The page's former "match Cremona's 15 digits" was too strong for the stated relative tolerance and is now relative 2e-14. Partial also records the changed reference and tolerance, not only the 250-term miss.

All pack Sources and page bench/data URLs were opened. No dead link was found. Review gaps: the uv version and its installation are not recorded; the supplementary scripts have no exact run commands. The complete mathematical justification of the ball-arithmetic quadrature and tail estimates was not independently proved in this review. No script, criterion or recorded output was edited, and no computation was rerun. General newforms need checks beyond elliptic-curve point counting; paper-wide claims and rigorous bounds remain bounded tasks, not guaranteed outcomes.


## Bench probe

Dated 2026-12-04. These are warm rework probes, not measurements of the first cold result. The original measured cold time and `minutes` are unchanged. Run commands from the bench root, with one shared uv cache at `../shared-uv-cache`, managed Python at `uv-python`, and `MPLCONFIGDIR` / `XDG_CACHE_HOME` at `rework/mpl` / `rework/cache`. uv's version is printed in the output. uv itself is a prerequisite; installing uv is not part of this probe.

The probe calls the two supplementary scripts recorded earlier in full: save the menu block as `src/bench_nt.py` and the triangle block as `dev/probe_157.py`. Their exact commands and fresh output are included below. The retained first-light ref folder supplies the two checksum-pinned Cremona files. All calls completed. No claim about the unresolved 250-term difference or an independent proof of the quadrature bound is closed by this probe; the first-light outcome stays partial.

```sh
uv run --managed-python --script rework/number-theory/bench_probe.py
```

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["cypari==2.5.7", "python-flint==0.9.0", "matplotlib==3.11.2"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
import importlib.metadata as md
import platform
import subprocess
import sys
from pathlib import Path

import cypari
import flint
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt

print("Python", platform.python_version(), flush=True)
subprocess.run(["uv", "--version"], check=True)
for name in ("cypari", "python-flint", "matplotlib"):
    print(name, md.version(name), flush=True)
pari = cypari.pari
print("PARI/GP", pari("version()"), "factor(5077) =", pari("factor(5077)"), flush=True)
print("python-flint factor", flint.fmpz_poly([-2, 0, 1]).factor(), flush=True)
flint.ctx.prec = 140
print("python-flint sqrt(2)", flint.arb(2).sqrt(), flush=True)
out = Path("rework/number-theory/out")
out.mkdir(parents=True, exist_ok=True)
fig, ax = plt.subplots()
ax.plot([0, 1], [0, 1])
fig.savefig(out / "probe.png")
plt.close(fig)
print("matplotlib PNG bytes", (out / "probe.png").stat().st_size, flush=True)
print("COMMAND: python src/bench_nt.py cold/number-theory-20261204-021005/work/first-light/ref", flush=True)
subprocess.run([sys.executable, "src/bench_nt.py", "cold/number-theory-20261204-021005/work/first-light/ref"], check=True, timeout=540)
print("COMMAND: python dev/probe_157.py", flush=True)
subprocess.run([sys.executable, "dev/probe_157.py"], check=True, timeout=540)
```

```text
Downloading cypari (5.5MiB)
 Downloaded cypari
Installed 13 packages in 198ms
Matplotlib is building the font cache; this may take a moment.
Python 3.12.15
uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
cypari 2.5.7
python-flint 0.9.0
matplotlib 3.11.2
PARI/GP [2, 15, 4] factor(5077) = Mat([5077, 1])
python-flint factor (1, [(x^2 + (-2), 1)])
python-flint sqrt(2) [1.4142135623730950488016887242096980785697 +/- 3.10e-41]
matplotlib PNG bytes 17771
COMMAND: python src/bench_nt.py cold/number-theory-20261204-021005/work/first-light/ref
PARI [2, 15, 4] | python-flint 0.9.0
PARI stack size set to 512000000 bytes, maximum size set to 512000000
ok    class group of Q(sqrt(-5077)), certified (bnfinit, bnfcertify): [22, [22], 1]   (0.0 s)
ok    dim of the new subspace of S_2(Gamma0(5077)): 422   (0.0 s)
ok    newforms of weight 2 level 37 (mfeigenbasis): [[0, 1, 0, 1, -2, 0, 0, -1, 0, -2, 0, 3, -2], [0, 1, -2, -3, 2, -2, 6, -1, 0, 6, 4, -5, -6]]   (0.0 s)
ok    zeros of zeta up to height 30 (lfunzeros): [14.134725141734693790457251983562470271, 21.022039638771554992628479593896902777, 25.010857580145688763213790992562821819]   (0.0 s)
ok    zeros of L(E,s) up to height 10 for 37.a1: [0, 5.0031700140066586953462731557096274931, 6.8703912169544319485246521624010338820, 8.0143308078728792234188991969279241015, 9.93309835360   (0.0 s)
ok    Thue equation x^3-2y^3=6, unconditionally (thueinit flag 1): [[2, 1]]   (0.0 s)
ok    rational points on y^2=x^6+x+1 up to height 1000: 6   (0.0 s)
ok    a_p at the 100000th prime on 5077.a1: 835   (0.0 s)
ok    primality certificate for nextprime(10^100), then validated: 1   (0.1 s)
ok    2-descent on y^2=x^3-157^2 x (ellrank): [1, 1, 0, 0]   (0.0 s)
ok    flint factorisation of x^3-2x^2-5x+6: (1, [(x + 2, 1), (x + (-1), 1), (x + (-3), 1)])
ok    flint ball for zeta(3): [1.2020569031595942853997381615114499907649862923404988817923 +/- 3.05e-59]
mean a_p, rank 0, conductor 7500-9999 (up to 4284 classes): 2:+0.20 11:+0.75 23:+0.89 47:+1.20 71:+1.00 97:+0.92
mean a_p, rank 1, conductor 7500-9999 (up to 5137 classes): 2:-0.10 11:-0.23 23:-0.36 47:-0.63 71:-0.83 97:-1.21
total 0.3 s
COMMAND: python dev/probe_157.py
PARI stack size set to 512000000 bytes, maximum size set to 512000000
on curve: True
right triangle: True | area 157: True
a = 411340519227716149383203/21666555693714761309610
b = 6803298487826435051217540/411340519227716149383203
c = 224403517704336969924557513090674863160948472041/8912332268928859588025535178967163570016480830
digits in c numerator: 48
canonical height: 54.6008892940170
0.3 s
```
