# Receipt: mathematics / logic-tcs

Optimal depth of sorting networks on 3 to 10 channels, with every refutation proof checked.

## Published value

D. Bundala and J. Závodný (2013), "Optimal Sorting Networks", https://arxiv.org/abs/1310.6271v2 , Figure 2: the optimal depth V(n) for n = 3..10 is 3, 3, 5, 5, 6, 6, 7, 7. The paper credits the lower bounds for n = 9, 10 to Parberry. Figure 3 gives the numbers of second layer candidates. Reviewer opened https://arxiv.org/pdf/1310.6271 on 2026-12-04 and found both bound rows in Figure 2, p. 3.

## Pass criterion, fixed before the first run

A network of depth V(n) is found for every n in 3..10 and sorts all 2^n inputs when run by code that does not use the encoding; the formulas for (n, d) = (3,2), (5,4), (7,5), (9,6) are unsatisfiable and each proof is accepted by drat-trim and then by cake_lpr; a deliberately truncated proof is rejected by cake_lpr.

## Verdict

**Pass.**

- The solver's four UNSAT answers are checked by proof certificates: drat-trim checks the DRAT output and converts it to LRAT; the independent, formally verified checker cake_lpr accepts those LRAT certificates.
- Checked by exhaustive execution: each witness network sorts all Boolean inputs; no depth 4 network on 5 channels with the fixed first layer sorts (17,576 candidates).
- The encoding is argued in prose, not verified or machine checked: this includes that the formulas encode the absence of such a network, the 0-1 principle, the fixed first layer (Lemma 5 of the paper) and the monotonicity of V that extends four refutations to eight sizes.
- Not reproduced: the paper's new results for n = 11 and above (see history).

## Environment

Darwin 25.2.0 arm64, Apple M1 Pro. uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin); Python 3.12.15. Also needs git, make and a C compiler (Xcode command line tools). drat-trim and cake_lpr are built from the commits pinned in the script during the run step.

Resolved packages:

```
python-sat==1.9.dev25
six==1.17.0
```

## Wall clock

Cold arrival on 2026-12-04: a new empty folder, an empty uv cache and a Python downloaded by uv.

| Step | Seconds |
| --- | --- |
| Install (`uv sync --script first_light.py`) | 8 |
| Run (`uv run first_light.py`) | 22 |
| Total | 30 |

The machine was shared with other jobs: load averages 21.61 37.98 40.12 before and 44.03 42.04 41.52 after, on 10 cores. The run step includes macOS scanning newly installed binaries on first use.

Timing provenance recovered, 2026-12-04: `cold/logic-tcs-013237/work/timing.txt` records 8 seconds for `uv sync --script first_light.py` and 22 seconds for `uv run first_light.py`; that same folder's `run.log` contains the displayed 17.2-second internal timer. The page's 1 minute is the 30-second sum rounded up. The wrapper measures complete commands; the script's timer starts after imports, so it covers a shorter interval. The figure covers managed-Python/environment setup and the first-result command from a new folder, not plotting or later bench probes. git, make and a C compiler were already installed; the first-result command includes the checker builds.

## How to run

From an empty `work/first-light/`, save the files below under the names given, then:

```sh
uv run first_light.py
uv run plot.py results.json mathematics-logic-tcs.png
```

## Script: `first_light.py`

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["python-sat==1.9.dev25"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Optimal depth of sorting networks, n = 3..10, with every refutation proof-checked.

Published (Bundala & Zavodny, arXiv:1310.6271, Fig. 2; n = 9, 10 first by Parberry):
    n      3 4 5 6 7 8 9 10
    V(n)   3 3 5 5 6 6 7 7

Pass criterion, fixed before the first run:
  * a network of depth V(n) is found for every n in 3..10 and sorts all 2^n inputs when run
    by code that does not use the encoding;
  * the formulas for (n, d) = (3,2), (5,4), (7,5), (9,6) are unsatisfiable and each proof is
    accepted by drat-trim and then by cake_lpr (formally verified checker);
  * a deliberately truncated proof is rejected by cake_lpr.
V is nondecreasing in n, so the four refutations give every lower bound in the table.

Needs uv, git, make and a C compiler. usage: uv run first_light.py
"""
import hashlib, itertools, json, os, platform, subprocess, time
from itertools import product
from pysat.solvers import Solver

PUBLISHED = {3: 3, 4: 3, 5: 5, 6: 5, 7: 6, 8: 6, 9: 7, 10: 7}
CHECKERS = {"drat-trim": ("https://github.com/marijnheule/drat-trim", "2e3b2dc0ecf938addbd779d42877b6ed69d9a985"),
            "cake_lpr": ("https://github.com/tanyongkiam/cake_lpr", "033aad53d1733bd4b8ca41cf6f1b5fb5d84f8de2")}
T0 = time.time()


def sh(*cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, check=True, capture_output=True, text=True).stdout


def build_checkers():
    os.makedirs("checkers", exist_ok=True)
    for name, (url, commit) in CHECKERS.items():
        d = f"checkers/{name}"
        if not os.path.exists(d):
            os.makedirs(d)
            sh("git", "init", "-q", cwd=d)
            sh("git", "fetch", "-q", "--depth", "1", url, commit, cwd=d)
            sh("git", "checkout", "-q", "FETCH_HEAD", cwd=d)
        assert sh("git", "rev-parse", "HEAD", cwd=d).strip() == commit
    sh("cc", "-O2", "-o", "drat-trim", "drat-trim.c", cwd="checkers/drat-trim")
    sh("shasum", "-a", "256", "-c", "cake_lpr.sha256", cwd="checkers/cake_lpr")
    sh("make", cwd="checkers/cake_lpr")
    return os.path.abspath("checkers/drat-trim/drat-trim"), os.path.abspath("checkers/cake_lpr/cake_lpr")


# ---------- the encoding -----------------------------------------------------------------
def first_layer(n):                      # Parberry; Bundala & Zavodny, Lemma 5
    h = (n + 1) // 2
    return [(i, h + i) for i in range(n // 2)]


def apply_layer(x, layer):
    x = list(x)
    for i, j in layer:
        if x[i] > x[j]:
            x[i], x[j] = x[j], x[i]
    return tuple(x)


def inputs(n):
    """Unsorted outputs of the fixed first layer on all Boolean inputs (0-1 principle)."""
    out = {apply_layer(x, first_layer(n)) for x in product((0, 1), repeat=n)}
    return sorted(y for y in out if list(y) != sorted(y))


def encode(n, d):
    """CNF satisfiable iff some network of depth d with that first layer sorts n channels."""
    layers = d - 1
    nv, clauses = 1, [[1]]               # variable 1 is the constant "true"

    def new():
        nonlocal nv
        nv += 1
        return nv

    def add(*lits):
        if 1 not in lits:
            clauses.append([l for l in lits if l != -1])

    g = [{(i, j): new() for i in range(n) for j in range(i + 1, n)} for _ in range(layers)]
    used = [[new() for _ in range(n)] for _ in range(layers)]
    for k in range(layers):
        for i in range(n):
            inc = [g[k][min(i, j), max(i, j)] for j in range(n) if j != i]
            for a in range(len(inc)):
                add(-inc[a], used[k][i])
                for b in range(a + 1, len(inc)):
                    add(-inc[a], -inc[b])
            add(-used[k][i], *inc)
    for x in inputs(n):
        target = sorted(x)
        p = x.index(1)                                         # leading zeros never move
        q = n - 1 - max(i for i in range(n) if x[i] == 0)      # nor do trailing ones
        v = []
        for k in range(layers + 1):
            row = []
            for i in range(n):
                if i < p:
                    row.append(-1)
                elif i >= n - q:
                    row.append(1)
                elif k == 0:
                    row.append(1 if x[i] else -1)
                elif k == layers:
                    row.append(1 if target[i] else -1)
                else:
                    row.append(new())
            v.append(row)
        for k in range(layers):
            a, b = v[k], v[k + 1]
            for i in range(n):
                add(used[k][i], -b[i], a[i])
                add(used[k][i], b[i], -a[i])
                for j in range(n):
                    if j < i:                                  # i takes the maximum
                        c = g[k][j, i]
                        add(-c, -a[j], b[i])
                        add(-c, -a[i], b[i])
                        add(-c, -b[i], a[j], a[i])
                    elif j > i:                                # i takes the minimum
                        c = g[k][i, j]
                        add(-c, -b[i], a[i])
                        add(-c, -b[i], a[j])
                        add(-c, -a[i], -a[j], b[i])
    return nv, clauses, g


def decode(n, g, model):
    true = {l for l in model if l > 0}
    return [first_layer(n)] + [[c for c, var in layer.items() if var in true] for layer in g]


def sorts_everything(n, net):
    """Independent of the encoding: run the network on all 2^n Boolean inputs."""
    for layer in net:
        ch = [c for comp in layer for c in comp]
        assert len(ch) == len(set(ch)), "a channel is used twice in a layer"
        assert all(i < j for i, j in layer)
    for x in product((0, 1), repeat=n):
        y = x
        for layer in net:
            y = apply_layer(y, layer)
        if list(y) != sorted(x):
            return False
    return True


def matchings(free):
    if not free:
        yield []
        return
    i, rest = free[0], free[1:]
    yield from matchings(rest)
    for j in rest:
        yield from ([(i, j)] + m for m in matchings([c for c in rest if c != j]))


# ---------- the run ----------------------------------------------------------------------
t = time.time()
DRAT_TRIM, CAKE = build_checkers()
print(f"checkers built from pinned commits in {time.time() - t:.1f} s  ({platform.machine()})", flush=True)
os.makedirs("proofs", exist_ok=True)
out = {"upper": {}, "lower": {}}


def cake(cnf, lrat):
    r = subprocess.run([CAKE, cnf, lrat], capture_output=True, text=True)
    return "s VERIFIED UNSAT" in r.stdout


print("lower bounds: no network of depth V(n) - 1")
for n, d in [(3, 2), (5, 4), (7, 5), (9, 6)]:
    t = time.time()
    nv, clauses, _ = encode(n, d)
    cnf, drat, lrat = (f"proofs/n{n}d{d}.{e}" for e in ("cnf", "drat", "lrat"))
    with open(cnf, "w") as fh:
        fh.write(f"p cnf {nv} {len(clauses)}\n")
        fh.writelines(" ".join(map(str, c)) + " 0\n" for c in clauses)
    with Solver(name="cd19", bootstrap_with=clauses, with_proof=True) as s:   # CaDiCaL 1.9.5
        sat = s.solve()
        proof = None if sat else s.get_proof()
    ts = time.time() - t
    assert not sat, f"n={n} d={d} unexpectedly satisfiable"
    with open(drat, "w") as fh:
        fh.write("\n".join(proof) + "\n")
    t = time.time()
    r = subprocess.run([DRAT_TRIM, cnf, drat, "-L", lrat], capture_output=True, text=True)
    trim_ok = "s VERIFIED" in r.stdout
    td = time.time() - t
    t = time.time()
    cake_ok = cake(cnf, lrat)
    tc = time.time() - t
    out["lower"][n] = dict(depth=d, variables=nv, clauses=len(clauses), proof_lines=len(proof),
                           drat_trim=trim_ok, cake_lpr=cake_ok, solve_s=round(ts, 2), trim_s=round(td, 2),
                           cake_s=round(tc, 2), cnf_sha256=hashlib.sha256(open(cnf, "rb").read()).hexdigest(),
                           drat_mb=round(os.path.getsize(drat) / 1e6, 2), lrat_mb=round(os.path.getsize(lrat) / 1e6, 2))
    print(f"  n={n} d={d}: {nv} variables, {len(clauses)} clauses: UNSAT, proof {len(proof)} lines, "
          f"drat-trim {'VERIFIED' if trim_ok else 'REJECTED'}, cake_lpr {'VERIFIED UNSAT' if cake_ok else 'REJECTED'}  "
          f"[solve {ts:.1f} s, trim {td:.1f} s, cake {tc:.1f} s]", flush=True)
    print(f"      cnf sha256 {out['lower'][n]['cnf_sha256']}")

lines = open("proofs/n7d5.lrat").read().splitlines()
with open("proofs/n7d5.truncated.lrat", "w") as fh:
    fh.write("\n".join(lines[: len(lines) // 2]) + "\n")
rejected = not cake("proofs/n7d5.cnf", "proofs/n7d5.truncated.lrat")
out["negative_control_rejected"] = rejected
print(f"  negative control (first half of the n=7 proof only): {'rejected' if rejected else 'ACCEPTED'}")

print("upper bounds: a witness at depth V(n)")
for n, d in PUBLISHED.items():
    t = time.time()
    nv, clauses, g = encode(n, d)
    with Solver(name="cd19", bootstrap_with=clauses) as s:
        assert s.solve(), f"n={n} d={d} unexpectedly unsatisfiable"
        net = decode(n, g, s.get_model())
    ok = sorts_everything(n, net)
    out["upper"][n] = dict(depth=len(net), network=net, sorts_all=ok, comparators=sum(map(len, net)),
                           seconds=round(time.time() - t, 2))
    print(f"  n={n:2d} depth {len(net)}: sorts all {2**n} inputs: {ok}   [{time.time() - t:.1f} s]", flush=True)
print("  a 10-channel witness, layer by layer:")
for k, layer in enumerate(out["upper"][10]["network"], 1):
    print(f"    {k}: {layer}")

# independent of SAT: exhaustive search confirms there is nothing of depth 4 on 5 channels
M = list(matchings(list(range(5))))
found = 0
for layers in itertools.product(M, repeat=3):
    states = inputs(5)
    for L in layers:
        states = {apply_layer(x, L) for x in states}
    found += all(list(y) == sorted(y) for y in states)
out["brute_force_n5_d4"] = dict(candidates=len(M) ** 3, sorting=found)
print(f"exhaustive check, n=5 depth 4, first layer fixed: {len(M)**3} candidates, {found} sort")

# size of the symmetry reduction for the second layer, against Fig. 3 of the paper
FIG3 = {3: (4, 4), 4: (10, 8), 5: (26, 18), 6: (76, 28), 7: (232, 74), 8: (764, 101), 9: (2620, 295),
        10: (9496, 350), 11: (35696, 1134)}
counts_ok = True
for n, want in FIG3.items():
    allm = [tuple(sorted(m)) for m in matchings(list(range(n)))]
    h, half = (n + 1) // 2, n // 2
    perms = []
    for p in itertools.permutations(range(half)):
        pi = list(range(n))
        for a, b in enumerate(p):
            pi[a], pi[h + a] = b, h + b
        perms.append(pi)
    seen, reps = set(), 0
    for L in allm:
        if L not in seen:
            reps += 1
            for pi in perms:
                img = tuple(sorted((pi[i], pi[j]) for i, j in L))
                if all(i < j for i, j in img):
                    seen.add(img)
    counts_ok &= (len(allm), reps) == want
print(f"second-layer counts |G_n| and |R(G_n)|, n = 3..11, match Fig. 3: {counts_ok}")
out["fig3_counts_match"] = counts_ok

passed = (all(v["drat_trim"] and v["cake_lpr"] for v in out["lower"].values())
          and all(v["sorts_all"] and v["depth"] == PUBLISHED[n] for n, v in out["upper"].items())
          and rejected and found == 0)
out["pass"], out["total_s"] = passed, round(time.time() - T0, 1)
print("\n n   published V(n)   lower bound from       upper bound from")
src = {3: 3, 4: 3, 5: 5, 6: 5, 7: 7, 8: 7, 9: 9, 10: 9}
for n, v in PUBLISHED.items():
    print(f"{n:2d}        {v}          refutation at n={src[n]}         verified network")
print("PASS" if passed else "FAIL", f"  total wall {time.time() - T0:.1f} s")
json.dump(out, open("results.json", "w"), indent=1)
```

## Output

```
checkers built from pinned commits in 5.7 s  (arm64)
lower bounds: no network of depth V(n) - 1
  n=3 d=2: 7 variables, 21 clauses: UNSAT, proof 11 lines, drat-trim VERIFIED, cake_lpr VERIFIED UNSAT  [solve 0.0 s, trim 1.2 s, cake 1.2 s]
      cnf sha256 df17e85ffc09d1a1185cfc0a6372af6ceb74e149cc55ae55455df82e688b55c7
  n=5 d=4: 118 variables, 998 clauses: UNSAT, proof 68 lines, drat-trim VERIFIED, cake_lpr VERIFIED UNSAT  [solve 0.0 s, trim 0.0 s, cake 0.0 s]
      cnf sha256 f22274adf1fa4c00e57535c1a58b0f186c09203cd694a53dddf91ce4f6486da2
  n=7 d=5: 701 variables, 10681 clauses: UNSAT, proof 1278 lines, drat-trim VERIFIED, cake_lpr VERIFIED UNSAT  [solve 0.0 s, trim 0.1 s, cake 0.0 s]
      cnf sha256 75b1b72f2d7dae771fd5ec971188cf304a0413aa09a77984f0e49da89dd11044
  n=9 d=6: 3730 variables, 81466 clauses: UNSAT, proof 82883 lines, drat-trim VERIFIED, cake_lpr VERIFIED UNSAT  [solve 3.2 s, trim 0.6 s, cake 0.2 s]
      cnf sha256 fbe599d9d827ae1d98968383d7d3b0c85b66e3a7517a60e089cfd3c00315b265
  negative control (first half of the n=7 proof only): rejected
upper bounds: a witness at depth V(n)
  n= 3 depth 3: sorts all 8 inputs: True   [0.0 s]
  n= 4 depth 3: sorts all 16 inputs: True   [0.0 s]
  n= 5 depth 5: sorts all 32 inputs: True   [0.0 s]
  n= 6 depth 5: sorts all 64 inputs: True   [0.0 s]
  n= 7 depth 6: sorts all 128 inputs: True   [0.0 s]
  n= 8 depth 6: sorts all 256 inputs: True   [0.0 s]
  n= 9 depth 7: sorts all 512 inputs: True   [0.6 s]
  n=10 depth 7: sorts all 1024 inputs: True   [3.3 s]
  a 10-channel witness, layer by layer:
    1: [(0, 5), (1, 6), (2, 7), (3, 8), (4, 9)]
    2: [(0, 3), (1, 2), (4, 8), (5, 9), (6, 7)]
    3: [(0, 1), (2, 8), (3, 5), (4, 6), (7, 9)]
    4: [(1, 4), (2, 3), (5, 6), (7, 8)]
    5: [(1, 2), (3, 7), (4, 5), (6, 8)]
    6: [(0, 1), (2, 4), (3, 5), (6, 7), (8, 9)]
    7: [(1, 2), (3, 4), (5, 6), (7, 8)]
exhaustive check, n=5 depth 4, first layer fixed: 17576 candidates, 0 sort
second-layer counts |G_n| and |R(G_n)|, n = 3..11, match Fig. 3: True

 n   published V(n)   lower bound from       upper bound from
 3        3          refutation at n=3         verified network
 4        3          refutation at n=3         verified network
 5        5          refutation at n=5         verified network
 6        5          refutation at n=5         verified network
 7        6          refutation at n=7         verified network
 8        6          refutation at n=7         verified network
 9        7          refutation at n=9         verified network
10        7          refutation at n=9         verified network
PASS   total wall 17.2 s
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
import json, sys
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
published = {3: 3, 4: 3, 5: 5, 6: 5, 7: 6, 8: 6, 9: 7, 10: 7}
fig, (a, b) = plt.subplots(1, 2, gridspec_kw={"width_ratios": [1.0, 1.1]})
n = list(published)
a.step(n, [published[k] for k in n], where="mid", color=GOLD, lw=5, alpha=0.75, label="published optimal depth")
a.plot(n, [r["upper"][str(k)]["depth"] for k in n], "o", color=NAVY, ms=7, label="network found and verified")
low = sorted(int(k) for k in r["lower"])
a.plot(low, [r["lower"][str(k)]["depth"] for k in low], "X", color=GREY, ms=10, label="depth refuted, proof checked")
a.set_xlabel("channels n"); a.set_ylabel("depth"); a.set_xticks(n); a.set_ylim(1, 8.6)
a.set_title("Computed against published", fontsize=13)
a.legend(frameon=False, fontsize=10, loc="upper left")

net = r["upper"]["10"]["network"]
for c in range(10):
    b.plot([0, len(net) + 1], [c, c], color=GREY, lw=1)
for k, layer in enumerate(net, 1):
    used = []
    for i, j in sorted(layer):
        # comparators of one layer that overlap are drawn side by side
        lane = 0
        while any(l == lane and not (j < p or i > q) for p, q, l in used):
            lane += 1
        used.append((i, j, lane))
        x = k - 0.28 + 0.14 * lane
        b.plot([x, x], [i, j], color=NAVY, lw=1.8, marker="o", ms=4)
b.set_xlim(0.2, len(net) + 0.8); b.set_ylim(9.6, -0.6)
b.set_xticks(range(1, len(net) + 1)); b.set_yticks(range(10), range(1, 11))
b.set_xlabel("parallel step"); b.set_ylabel("channel")
b.set_title("Solver's 10-channel network, depth 7", fontsize=13)
fig.suptitle("Optimal depth of sorting networks", fontsize=15)
fig.subplots_adjust(left=0.08, right=0.975, top=0.85, bottom=0.13, wspace=0.24)
fig.savefig(sys.argv[2])
```

## History, including what failed

- First run, 2026-12-03, took 572 s, of which 423 s was the first execution of the freshly built drat-trim on a 7 variable proof, consistent with macOS scanning a new binary; the second run took 52 s. Both on an external drive on a heavily loaded machine. The cold run above is on the internal SSD.
- n = 11, depth 7: a single formula with the first layer fixed had not finished after 7 minutes. The case split has 1,134 second layer representatives. A random sample of 16 (seed 1), six processes, 2026-12-03, loaded machine:

```
n=11 |G_n|=35696 |R(G_n)|=1134
window 8: sat=0/16 median=15.09s max=24.19s mean=14.43s mean_proof_lines=178773 wall=46.1s
window 9: sat=0/16 median=32.71s max=56.14s mean=35.62s mean_proof_lines=256833 wall=112.8s
```

  These 16 unsatisfiable answers were not proof checked and say nothing about the other 1,118 cases. The windows keep only inputs whose unsorted middle fits in that many channels, a subset, so unsatisfiability of a case remains valid.

## Bench checks behind the pack

### `bench_probe.py`

```python
"""One real call for each thing the logic pack's menu leans on."""
import subprocess, time
import z3
from pysat.examples.rc2 import RC2
from pysat.formula import WCNF
from pysat.card import CardEnc, EncType
from pysat.solvers import Solver

print("z3", z3.get_version_string())
# bit-vectors: a Hacker's Delight identity over all 2^128 pairs of 64-bit values
x, y = z3.BitVecs("x y", 64)
s = z3.Solver(); s.add((x & y) + ((x ^ y) >> 1) != (z3.LShR(x ^ y, 1) + (x & y)))
r1 = s.check()
s = z3.Solver(); s.add(z3.LShR(x ^ y, 1) + (x & y) != z3.Extract(63, 0, z3.LShR(z3.ZeroExt(1, x) + z3.ZeroExt(1, y), 1)))
print("overflow-free average identity, 64 bit:", s.check(), "(unsat means it holds)   arithmetic shift variant:", r1)
# constrained Horn clauses: an unbounded loop invariant with Spacer
fp = z3.Fixedpoint(); fp.set(engine="spacer")
Inv = z3.Function("Inv", z3.IntSort(), z3.IntSort(), z3.BoolSort()); Bad = z3.Function("Bad", z3.BoolSort())
i, j = z3.Ints("i j"); fp.register_relation(Inv, Bad); fp.declare_var(i, j)
fp.rule(Inv(0, 0)); fp.rule(Inv(i + 1, j + 2), [Inv(i, j)]); fp.rule(Bad(), [Inv(i, j), j != 2 * i])
print("spacer: is j != 2i reachable?", fp.query(Bad()))
# MaxSAT with RC2
w = WCNF(); w.append([1, 2]); w.append([-1, -2]); w.append([-1], weight=1); w.append([-2], weight=2)
with RC2(w) as m:
    m.compute(); print("RC2 optimum cost", m.cost)
# cardinality encodings
enc = CardEnc.atmost(lits=list(range(1, 11)), bound=3, encoding=EncType.seqcounter)
with Solver(name="cd19", bootstrap_with=enc.clauses) as sv:
    print("at-most-3 of 10 with four forced true:", sv.solve(assumptions=[1, 2, 3, 4]))
# computability: run the BB(5) champion to halting, in C
code = "1RB1LC_1RC1RB_1RD0LE_1LA1LD_1RZ0LA"
rows = code.split("_")
table = ",".join("{%s}" % ",".join("{%d,%d,%d}" % (int(r[k]), 1 if r[k + 1] == "R" else -1, -1 if r[k + 2] == "Z" else ord(r[k + 2]) - 65) for k in (0, 3)) for r in rows)
src = """#include <stdio.h>
static unsigned char t[1<<20];
int main(void){int T[5][2][3]={%s};long p=1<<19,s=0,n=0,i;int q=0;
while(q>=0){int*a=T[q][t[p]];t[p]=a[0];p+=a[1];q=a[2];n++;}
for(i=0;i<(1<<20);i++)s+=t[i];printf("steps %%ld ones %%ld\\n",n,s);return 0;}""" % table
open("bb5.c", "w").write(src)
subprocess.run(["cc", "-O2", "-o", "bb5", "bb5.c"], check=True)
t = time.time()
print("BB(5) champion", code, "->", subprocess.run(["./bb5"], capture_output=True, text=True).stdout.strip(), f"[{time.time() - t:.1f} s]")
```

Output:

```
z3 5.4.2
overflow-free average identity, 64 bit: unsat (unsat means it holds)   arithmetic shift variant: sat
spacer: is j != 2i reachable? unsat
RC2 optimum cost 1
at-most-3 of 10 with four forced true: False
BB(5) champion 1RB1LC_1RC1RB_1RD0LE_1LA1LD_1RZ0LA -> steps 47176870 ones 4098 [0.4 s]
```

Run with `z3-solver==5.4.2.0` and `python-sat==1.9.dev25`.

### `gbd_probe.py`

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["python-sat==1.9.dev25"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Fetch one instance of the SAT Competition 2023 main track from GBD and solve it."""
import lzma, subprocess, time
from pysat.formula import CNF
from pysat.solvers import Solver

listing = subprocess.run(["curl", "-sSL", "--fail", "-m", "60",
                          "https://benchmark-database.de/getinstances?query=track%3Dmain_2023&context=cnf"],
                         capture_output=True, text=True, check=True).stdout.split()
print("instances listed:", len(listing))
url = listing[0].replace("http://", "https://")
raw = subprocess.run(["curl", "-sSL", "--fail", "-m", "120", "--max-filesize", "50000000", url],
                     capture_output=True, check=True).stdout
text = lzma.decompress(raw) if raw[:6] == b"\xfd7zXZ\x00" else raw
cnf = CNF(from_string=text.decode())
print(url.rsplit("/", 1)[1], "download bytes", len(raw), "variables", cnf.nv, "clauses", len(cnf.clauses))
with Solver(name="cd19", bootstrap_with=cnf.clauses) as s:   # no interrupt support: bound it from outside
    t = time.time()
    r = s.solve()
    print("cd19 result:", "SAT" if r else "UNSAT", f"(no proof requested) [{time.time() - t:.1f} s]")
```

Output:

```
instances listed: 400
004b0f451f7d96f6a572e9e76360f51a download bytes 9858128 variables 674643 clauses 3463100
cd19 result: UNSAT (no proof requested) [57.7 s]
```

An earlier run of the same instance reported UNSAT after 70.7 s. Neither answer was proof checked.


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
timeout 600 uv run --managed-python --script bench_probe.py logic-tcs
```

Recorded output:

```text
Python 3.12.15 arm64
python-sat 1.9.dev25
CaDiCaL 1.9.5 (cd19) contradictory units SAT False DRAT lines 2
cardinality two forced true SAT False
RC2 optimum 1
z3-solver 5.4.2.0
z3 runtime 5.4.2 inconsistent inequalities unsat
Spacer empty bad relation unsat
matplotlib 3.11.2
matplotlib rendered RGBA shape (100, 200, 4)
BENCH PASS logic-tcs
```

All tools in this subfield's Bench were called successfully; none was removed or moved to Deeper.

### Native tools and independent checker calls, 2026-12-04

The checker builds and small certificate inputs are retained from the original first-light run; the full first-light script above recreates them. Source commits identify the checkers because they do not expose a release-version command.

### `logic_native_probe.py`

```python
# /// script
# requires-python = ">=3.12,<3.13"
# ///
"""Use checker builds and certificates produced by the receipt's first_light.py.
usage: uv run --managed-python --script logic_native_probe.py <checkers> <proofs>
"""
from pathlib import Path
import hashlib
import subprocess
import sys

checkers, proofs = (Path(p).resolve() for p in sys.argv[1:])
for tool in ("git", "make", "cc"):
    result = subprocess.run([tool, "--version"], check=True, text=True, capture_output=True)
    print(result.stdout.splitlines()[0])
Path("native_probe.c").write_text('#include <stdio.h>\nint main(void) { puts("native compiler call: 6"); return 0; }\n')
Path("Makefile.probe").write_text('native_probe: native_probe.c\n\tcc -O2 -o native_probe native_probe.c\n')
subprocess.run(["make", "-f", "Makefile.probe"], check=True)
subprocess.run(["./native_probe"], check=True)
for name in ("drat-trim", "cake_lpr"):
    revision = subprocess.run(["git", "rev-parse", "HEAD"], cwd=checkers / name,
                              check=True, text=True, capture_output=True).stdout.strip()
    binary = checkers / name / name
    print(name, "source commit", revision, "binary sha256", hashlib.sha256(binary.read_bytes()).hexdigest(), flush=True)
cnf = proofs / "n5d4.cnf"
drat = proofs / "n5d4.drat"
lrat = Path("native-probe.lrat").resolve()
trim = subprocess.run([str(checkers / "drat-trim/drat-trim"), str(cnf), str(drat), "-L", str(lrat)],
                      check=True, text=True, capture_output=True)
print("drat-trim real call:", " | ".join(line for line in trim.stdout.splitlines() if "VERIFIED" in line))
assert "s VERIFIED" in trim.stdout
cake = subprocess.run([str(checkers / "cake_lpr/cake_lpr"), str(cnf), str(lrat)],
                      check=True, text=True, capture_output=True)
print("cake_lpr real call:", cake.stdout.strip())
assert "s VERIFIED UNSAT" in cake.stdout
print("NATIVE BENCH PASS")
```

Command (relative to the retained run folder):

```sh
source rework_env.sh
timeout 600 uv run --managed-python --script logic_native_probe.py cold/logic-tcs-013237/work/checkers cold/logic-tcs-013237/work/proofs
```

Recorded output:

```text
cc -O2 -o native_probe native_probe.c
native compiler call: 6
git version 2.50.1 (Apple Git-155)
GNU Make 3.81
Apple clang version 21.0.0 (clang-2100.0.119.1)
drat-trim source commit 2e3b2dc0ecf938addbd779d42877b6ed69d9a985 binary sha256 d7fadef1fda867c0eed5f45e0e21f8d40db00b9f068b1e03416663ef66b85666
cake_lpr source commit 033aad53d1733bd4b8ca41cf6f1b5fb5d84f8de2 binary sha256 6597eb0a60ac2d865657e7cf6b8dc4ab02aca915c42257e029658227a863a961
drat-trim real call: s VERIFIED
cake_lpr real call: s VERIFIED UNSAT
NATIVE BENCH PASS
```

### Competition-instance rerun, 2026-12-04

The historical 71-second claim had no corresponding output and is removed. This run is a new observation, not evidence of that old timing. No proof was requested, so UNSAT remains the solver's own report.

### `logic/gbd_probe.py`

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["python-sat==1.9.dev25"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Fetch one instance of the SAT Competition 2023 main track from GBD and solve it."""
import lzma, subprocess, time
from pysat.formula import CNF
from pysat.solvers import Solver

listing = subprocess.run(["curl", "-sSL", "--fail", "-m", "60",
                          "https://benchmark-database.de/getinstances?query=track%3Dmain_2023&context=cnf"],
                         capture_output=True, text=True, check=True).stdout.split()
print("instances listed:", len(listing))
url = listing[0].replace("http://", "https://")
raw = subprocess.run(["curl", "-sSL", "--fail", "-m", "120", "--max-filesize", "50000000", url],
                     capture_output=True, check=True).stdout
text = lzma.decompress(raw) if raw[:6] == b"\xfd7zXZ\x00" else raw
cnf = CNF(from_string=text.decode())
print(url.rsplit("/", 1)[1], "download bytes", len(raw), "variables", cnf.nv, "clauses", len(cnf.clauses))
with Solver(name="cd19", bootstrap_with=cnf.clauses) as s:   # no interrupt support: bound it from outside
    t = time.time()
    r = s.solve()
    print("cd19 result:", "SAT" if r else "UNSAT", f"(no proof requested) [{time.time() - t:.1f} s]")
```

Command (relative to the retained run folder):

```sh
source rework_env.sh
timeout 600 uv run --managed-python --script logic/gbd_probe.py
```

Recorded output:

```text
Installed 2 packages in 19ms
instances listed: 400
004b0f451f7d96f6a572e9e76360f51a download bytes 9858128 variables 674643 clauses 3463100
cd19 result: UNSAT (no proof requested) [50.2 s]
```

## Recovered cold-run timing, 2026-12-04

Timing provenance recovered, 2026-12-04: `cold/logic-tcs-013237/work/timing.txt` records 8 seconds for `uv sync --script first_light.py` and 22 seconds for `uv run first_light.py`; that same folder's `run.log` contains the displayed 17.2-second internal timer. The page's 1 minute is the 30-second sum rounded up. The wrapper measures complete commands; the script's timer starts after imports, so it covers a shorter interval. The figure covers managed-Python/environment setup and the first-result command from a new folder, not plotting or later bench probes. git, make and a C compiler were already installed; the first-result command includes the checker builds.

```sh
cat cold/logic-tcs-013237/work/timing.txt
cat cold/logic-tcs-013237/work/run.log
```
```text
install_s=8 run_s=22 exit=0

checkers built from pinned commits in 5.7 s  (arm64)
lower bounds: no network of depth V(n) - 1
  n=3 d=2: 7 variables, 21 clauses: UNSAT, proof 11 lines, drat-trim VERIFIED, cake_lpr VERIFIED UNSAT  [solve 0.0 s, trim 1.2 s, cake 1.2 s]
      cnf sha256 df17e85ffc09d1a1185cfc0a6372af6ceb74e149cc55ae55455df82e688b55c7
  n=5 d=4: 118 variables, 998 clauses: UNSAT, proof 68 lines, drat-trim VERIFIED, cake_lpr VERIFIED UNSAT  [solve 0.0 s, trim 0.0 s, cake 0.0 s]
      cnf sha256 f22274adf1fa4c00e57535c1a58b0f186c09203cd694a53dddf91ce4f6486da2
  n=7 d=5: 701 variables, 10681 clauses: UNSAT, proof 1278 lines, drat-trim VERIFIED, cake_lpr VERIFIED UNSAT  [solve 0.0 s, trim 0.1 s, cake 0.0 s]
      cnf sha256 75b1b72f2d7dae771fd5ec971188cf304a0413aa09a77984f0e49da89dd11044
  n=9 d=6: 3730 variables, 81466 clauses: UNSAT, proof 82883 lines, drat-trim VERIFIED, cake_lpr VERIFIED UNSAT  [solve 3.2 s, trim 0.6 s, cake 0.2 s]
      cnf sha256 fbe599d9d827ae1d98968383d7d3b0c85b66e3a7517a60e089cfd3c00315b265
  negative control (first half of the n=7 proof only): rejected
upper bounds: a witness at depth V(n)
  n= 3 depth 3: sorts all 8 inputs: True   [0.0 s]
  n= 4 depth 3: sorts all 16 inputs: True   [0.0 s]
  n= 5 depth 5: sorts all 32 inputs: True   [0.0 s]
  n= 6 depth 5: sorts all 64 inputs: True   [0.0 s]
  n= 7 depth 6: sorts all 128 inputs: True   [0.0 s]
  n= 8 depth 6: sorts all 256 inputs: True   [0.0 s]
  n= 9 depth 7: sorts all 512 inputs: True   [0.6 s]
  n=10 depth 7: sorts all 1024 inputs: True   [3.3 s]
  a 10-channel witness, layer by layer:
    1: [(0, 5), (1, 6), (2, 7), (3, 8), (4, 9)]
    2: [(0, 3), (1, 2), (4, 8), (5, 9), (6, 7)]
    3: [(0, 1), (2, 8), (3, 5), (4, 6), (7, 9)]
    4: [(1, 4), (2, 3), (5, 6), (7, 8)]
    5: [(1, 2), (3, 7), (4, 5), (6, 8)]
    6: [(0, 1), (2, 4), (3, 5), (6, 7), (8, 9)]
    7: [(1, 2), (3, 4), (5, 6), (7, 8)]
exhaustive check, n=5 depth 4, first layer fixed: 17576 candidates, 0 sort
second-layer counts |G_n| and |R(G_n)|, n = 3..11, match Fig. 3: True

 n   published V(n)   lower bound from       upper bound from
 3        3          refutation at n=3         verified network
 4        3          refutation at n=3         verified network
 5        5          refutation at n=5         verified network
 6        5          refutation at n=5         verified network
 7        6          refutation at n=7         verified network
 8        6          refutation at n=7         verified network
 9        7          refutation at n=9         verified network
10        7          refutation at n=9         verified network
PASS   total wall 17.2 s
```
