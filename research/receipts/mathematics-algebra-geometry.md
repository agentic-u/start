# Algebra and algebraic geometry: the 27 lines on the Clebsch cubic

Run on 2026-12-04, macOS 26.2 arm64 (Apple M1 Pro, 10 cores, 16 GB), Python 3.12.15, Singular and GAP from the passagemath 10.8.15 wheels, nauty through pynauty 2.8.8.1, from an empty bench folder. Verdict: **pass**.

## The surface and the published facts

x1 + ... + x5 = 0, x1^3 + ... + x5^3 = 0 in P^4.

- Lines: Tathagata Basak, "Petersen graph and monodromy of the 27 lines on the Clebsch surface", https://arxiv.org/html/2607.01878v1 , sections 5.3 and 5.5: the lines P(e_ij, e_kl) and P(e_ip + beta e_jk, e_jq + beta e_ik), beta = (1 - sqrt 5)/2.
- 15 lines of the first kind, 10 Eckardt points, all 27 lines real: https://en.wikipedia.org/wiki/Clebsch_surface
- Incidence structure: each of the 27 lines meets 10 others, 45 coplanar triples, 36 double sixes, symmetry group W(E6) = U(4,2).2: A. E. Brouwer, https://aeb.win.tue.nl/graphs/Schlaefli.html

## What was run here

A: Singular computes the scheme of lines from the two equations alone (Groebner basis of the coefficient ideal in a chart of the Grassmannian, after one fixed integer change of coordinates), its degree, radical and primary decomposition over Q. B: exact arithmetic in Q(sqrt 5), written for this bench, on the explicit lines. C: nauty computes the automorphism group of the incidence graph and GAP identifies it against the Weyl group it builds from the E6 root system. D: points are counted over F_p by brute force.

## Pass criterion, fixed before running

A: dimension 0, degree 27, radical of degree 27; over Q 15 components of degree 1 and 6 of degree 2. B: exactly 27 distinct lines on the surface, 15 rational; each meets 10; 135 meeting pairs; 45 coplanar triples; 10 Eckardt points; 36 double sixes; conjugation of sqrt 5 fixes 15 lines and exchanges the halves of one double six. Every explicit line satisfies the equations of exactly one Singular component, and each component receives as many lines as its degree. C: group order 51840, isomorphic to W(E6), derived subgroup simple of order 25920 and isomorphic to PSp(4,3), the conjugation in a class of 36. D: #X(F_p) = p^2 + 7p + 1 when 5 is a square mod p and p^2 + 5p + 1 when it is not, for every prime 7 to 101.

## What failed first

- The first development run passed A, B and D and failed all of C: GAP produced no output, only `env: Support/Indigo: No such file or directory`. The `gap` launcher in the passagemath wheel inserts `$PATH` unquoted into a shell command, so any `PATH` entry containing a space breaks it. The script now hands GAP a `PATH` without such entries. The criterion did not change.
- `pynauty` has no prebuilt wheel for this combination and is compiled during install, so a C compiler is needed.

## How to rerun

Create `work/first-light/` in an empty bench folder and save the first Python block below as `work/first-light/lines.py`. With `uv` and a C compiler available, run from the bench folder:

```sh
uv run --managed-python --script work/first-light/lines.py
```

Resolved packages on the run (`uv export --script`):

```text
appnope==1.0.0 ; sys_platform == 'darwin'
asttokens==3.0.2
cffi==2.1.1 ; implementation_name == 'pypy'
colorama==0.4.6 ; sys_platform == 'win32'
comm==0.2.3
contourpy==1.4.0
conway-polynomials==0.10
cycler==0.12.1
cysignals==1.12.6
cython==3.3.2
debugpy==1.8.22
dot2tex==2.12.0
executing==2.3.0
fonttools==4.69.1
gmpy2==2.3.2
ipykernel==7.4.0
ipython==9.19.1
ipython-pygments-lexers==1.2.0
ipywidgets==8.1.9
jedi==0.20.1
jupyter-client==8.10.0
jupyter-core==5.9.1
jupyterlab-widgets==3.0.17
kiwisolver==1.5.1
matplotlib==3.11.2
matplotlib-inline==0.2.2
memory-allocator==0.1.4
mpmath==1.3.0
nest-asyncio2==1.7.4
numpy==2.5.5
packaging==26.4
parso==0.8.7
passagemath-categories==10.8.15
passagemath-environment==10.8.15
passagemath-flint==10.8.15
passagemath-gap==10.8.15
passagemath-gap-pkg-factint-data==10.8.15
passagemath-gap-pkg-primgrp-data==10.8.15
passagemath-gap-pkg-smallgrp-data==10.8.15
passagemath-modules==10.8.15
passagemath-ntl==10.8.15
passagemath-objects==10.8.15
passagemath-pari==10.8.15
passagemath-repl==10.8.15
passagemath-singular==10.8.15
pexpect==4.9.0
pillow==13.0.0
platformdirs==4.14.9
prompt-toolkit==3.0.53
psutil==7.2.2 ; sys_platform != 'android' and sys_platform != 'cygwin' and sys_platform != 'emscripten'
ptyprocess==0.7.0
pure-eval==0.2.4
pycparser==3.12 ; implementation_name == 'pypy'
pygments==2.21.0
pynauty==2.8.8.1
pyparsing==3.3.3
python-dateutil==4.0.0
pyzmq==27.3.0
setuptools==84.2.1
stack-data==0.6.3
tornado==6.6.2
traitlets==5.16.1
typing-extensions==4.16.0
tzdata==2026.6
wcwidth==0.9.6
widgetsnbextension==4.0.16
```

## Script

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = [
#     "passagemath-singular==10.8.15",
#     "passagemath-gap==10.8.15",
#     "pynauty==2.8.8.1",
#     "numpy==2.5.5",
#     "matplotlib==3.11.2",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""First light, algebra and algebraic geometry: the 27 lines on the Clebsch diagonal cubic.

  surface:  x1+...+x5 = 0,  x1^3+...+x5^3 = 0  in P^4 (a cubic surface in P^3).

Four independent pieces:
  A  Singular: the scheme of lines, from the equations alone (Groebner basis, degree,
     radical, primary decomposition over Q). No line formula is used.
  B  Exact arithmetic in Q(sqrt5) on the explicit lines of Basak, arXiv:2607.01878, section 5:
     P(e_ij, e_kl) and P(e_ip + beta e_jk, e_jq + beta e_ik).  Incidences, planes, points.
  C  nauty + GAP: automorphism group of the incidence graph, compared with W(E6) built by
     GAP from the E6 root system.
  D  Brute-force point counts over F_p, which must equal p^2 + 7p + 1 when sqrt5 is in F_p
     and p^2 + 5p + 1 when it is not.

Pass criterion, fixed before running:
  A: dimension 0, degree 27, radical of degree 27; over Q, 15 components of degree 1 and 6 of
     degree 2, every degree-2 component splitting over Q(sqrt5).
  B: exactly 27 distinct lines on the surface; each meets 10 others; 135 meeting pairs;
     45 coplanar triples; 10 Eckardt points; 36 double sixes; 15 lines rational, 12 not.
     Every one of these lines satisfies the equations of a component found in A.
  C: |Aut| = |W(E6)| = 51840, GAP finds an isomorphism, derived subgroup simple of order 25920.
  D: equality for every prime 7 <= p <= 101.
"""
import itertools
import json
import os
import pathlib
import re
import subprocess
import sys
import sysconfig
import time
from fractions import Fraction as Fr

import numpy as np
import pynauty
import matplotlib
matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt

start = time.time()
site = pathlib.Path(sysconfig.get_paths()["purelib"])
checks = {}


def check(name, ok, detail=""):
    checks[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f"   [{detail}]" if detail else ""), flush=True)


def find_exe(name):
    """Singular and GAP arrive inside the passagemath wheels."""
    exe = site / "sage_wheels" / "bin" / name
    if not exe.exists():
        raise SystemExit(f"executable not found: {exe.name}")
    return str(exe)


# ---------------------------------------------------------------- A: the Fano scheme in Singular
# P^3 coordinates y1..y4, x_i = y_i for i<=4 and x5 = -(y1+...+y4).  A fixed integer change of
# coordinates y = M z puts all 27 lines into one affine chart of the Grassmannian.
M = [[1, 2, 3, 5], [7, 11, 13, 17], [1, 4, 9, 2], [3, 1, 8, 6]]
x_of_z = ["+".join(f"({M[i][j]})*z{j}" for j in range(4)) for i in range(4)]
sing = f"""
LIB "primdec.lib";
ring r = 0,(s,t,a,b,c,d),(dp(2),dp(4));
poly z0 = s;  poly z1 = t;  poly z2 = a*s + c*t;  poly z3 = b*s + d*t;
poly x1 = {x_of_z[0]};
poly x2 = {x_of_z[1]};
poly x3 = {x_of_z[2]};
poly x4 = {x_of_z[3]};
poly x5 = -(x1+x2+x3+x4);
poly F = x1^3+x2^3+x3^3+x4^3+x5^3;
matrix C = coef(F, s*t);
ideal I0; int k;
for (k = 1; k <= ncols(C); k++) {{ I0 = I0, C[2,k]; }}
ring q = 0,(a,b,c,d),dp;
short = 0;
ideal I = std(imap(r, I0));
printf("DIM %s", dim(I));
printf("DEGREE %s", vdim(I));
ideal R = std(radical(I));
printf("RADICALDEGREE %s", vdim(R));
list L = primdecGTZ(R);
for (k = 1; k <= size(L); k++) {{
  ideal P = std(L[k][2]);
  printf("COMPONENT %s", vdim(P));
  print(string(P));
}}
quit;
"""
work = pathlib.Path("out")
work.mkdir(exist_ok=True)
(work / "lines.sing").write_text(sing)
t0 = time.time()
run = subprocess.run([find_exe("Singular"), "-q", "--no-rc", str(work / "lines.sing")],
                     capture_output=True, text=True, timeout=1800)
(work / "singular.out").write_text(run.stdout + run.stderr)
out = run.stdout.split("\n")
val = {line.split()[0]: int(line.split()[1]) for line in out if re.match(r"(DIM|DEGREE|RADICALDEGREE) ", line)}
components = []
for i, line in enumerate(out):
    if line.startswith("COMPONENT "):
        components.append((int(line.split()[1]), out[i + 1].strip()))
degs = sorted(d for d, _ in components)
print(f"Singular: {time.time() - t0:.1f} s, dim {val.get('DIM')}, degree {val.get('DEGREE')}, "
      f"radical degree {val.get('RADICALDEGREE')}, component degrees {degs}")
check("A1 zero-dimensional scheme of lines of degree 27, reduced",
      val.get("DIM") == 0 and val.get("DEGREE") == 27 and val.get("RADICALDEGREE") == 27)
check("A2 over Q: 15 points of degree 1 and 6 of degree 2", degs == [1] * 15 + [2] * 6)

# ---------------------------------------------------------------- B: exact arithmetic in Q(sqrt5)


class Q5:
    """p + q*sqrt5 with rational p, q."""
    __slots__ = ("p", "q")

    def __init__(self, p=0, q=0):
        self.p, self.q = Fr(p), Fr(q)

    @staticmethod
    def of(v):
        return v if isinstance(v, Q5) else Q5(v)

    def __add__(self, o):
        o = Q5.of(o)
        return Q5(self.p + o.p, self.q + o.q)
    __radd__ = __add__

    def __neg__(self):
        return Q5(-self.p, -self.q)

    def __sub__(self, o):
        return self + (-Q5.of(o))

    def __rsub__(self, o):
        return Q5.of(o) - self

    def __mul__(self, o):
        o = Q5.of(o)
        return Q5(self.p * o.p + 5 * self.q * o.q, self.p * o.q + self.q * o.p)
    __rmul__ = __mul__

    def inv(self):
        n = self.p * self.p - 5 * self.q * self.q
        return Q5(self.p / n, -self.q / n)

    def __truediv__(self, o):
        return self * Q5.of(o).inv()

    def __bool__(self):
        return bool(self.p or self.q)

    def __eq__(self, o):
        o = Q5.of(o)
        return self.p == o.p and self.q == o.q

    def __hash__(self):
        return hash((self.p, self.q))

    def conj(self):
        return Q5(self.p, -self.q)

    def __float__(self):
        return float(self.p) + float(self.q) * 5 ** 0.5


def rref(rows):
    rows = [list(map(Q5.of, r)) for r in rows]
    out, col = [], 0
    while rows and col < len(rows[0]):
        piv = next((r for r in rows if r[col]), None)
        if piv is None:
            col += 1
            continue
        rows.remove(piv)
        inv = piv[col].inv()
        piv = [v * inv for v in piv]
        rows = [[a - r[col] * b for a, b in zip(r, piv)] for r in rows]
        out = [[a - r[col] * b for a, b in zip(r, piv)] for r in out]
        out.append(piv)
        col += 1
    return out


def rank(rows):
    return len(rref(rows))


def key(rows):
    return tuple(tuple(r) for r in rref(rows))


def e(i, j):
    return [Q5((k == i) - (k == j)) for k in range(1, 6)]


def vadd(u, c, v):
    return [a + c * b for a, b in zip(u, v)]


beta = Q5(Fr(1, 2), Fr(-1, 2))                      # (1 - sqrt5)/2
found = {}
for i, j, k, l, p in itertools.permutations(range(1, 6)):
    basis = [e(i, j), e(k, l)]
    found.setdefault(key(basis), basis)
for i, j, k, p, q in itertools.permutations(range(1, 6)):
    basis = [vadd(e(i, p), beta, e(j, k)), vadd(e(j, q), beta, e(i, k))]
    found.setdefault(key(basis), basis)


def on_surface(basis):
    u, v = basis
    if sum(u, Q5()) or sum(v, Q5()):
        return False
    for t in (0, 1, -1, 2):                         # a binary cubic vanishing at 4 points is zero
        if sum(((a + t * b) * (a + t * b) * (a + t * b) for a, b in zip(u, v)), Q5()):
            return False
    return True


lines = list(found)
check("B1 27 distinct lines of the paper's two shapes lie on the surface",
      len(lines) == 27 and all(on_surface(found[x]) for x in lines), f"{len(lines)} lines")
rational = [x for x in lines if all(v.q == 0 for r in x for v in r)]
check("B2 15 lines defined over Q, 12 only over Q(sqrt5)", len(rational) == 15, f"{len(rational)} rational")

n = len(lines)
meet = [[i != j and rank(list(lines[i]) + list(lines[j])) == 3 for j in range(n)] for i in range(n)]
pairs = sum(meet[i][j] for i in range(n) for j in range(i + 1, n))
triples = [t for t in itertools.combinations(range(n), 3) if all(meet[i][j] for i, j in itertools.combinations(t, 2))]
coplanar = [t for t in triples if rank([r for i in t for r in lines[i]]) == 3]


def point(i, j):
    """intersection point of two meeting lines, as a normalised vector"""
    u, v = lines[i]
    w, z = lines[j]
    m = rref([[u[k], v[k], -w[k], -z[k], Q5()] for k in range(5)])
    sol = [Q5()] * 4
    pivots = [next(c for c in range(4) if r[c]) for r in m]
    free = next(c for c in range(4) if c not in pivots)
    sol[free] = Q5(1)
    for r, c in zip(m, pivots):
        sol[c] = -r[free]
    return key([[sol[0] * a + sol[1] * b for a, b in zip(u, v)]])


through = {}
for i in range(n):
    for j in range(i + 1, n):
        if meet[i][j]:
            through.setdefault(point(i, j), set()).update((i, j))
eckardt = [p for p, s in through.items() if len(s) == 3]


def sixes():
    skew = lambda i, j: i != j and not meet[i][j]
    found6 = set()
    for a in itertools.combinations(range(n), 6):
        if all(skew(i, j) for i, j in itertools.combinations(a, 2)):
            found6.add(frozenset(a))
    doubles = set()
    for a in found6:
        for b in found6:
            if not (a & b) and all(sum(meet[i][j] for j in b) == 5 for i in a) \
                    and all(sum(meet[i][j] for i in a) == 5 for j in b):
                doubles.add(frozenset((a, b)))
    return found6, doubles


skew6, doubles = sixes()
check("B3 each line meets 10 others, 135 meeting pairs", all(sum(r) == 10 for r in meet) and pairs == 135, f"{pairs}")
check("B4 45 coplanar triples", len(coplanar) == 45, f"{len(coplanar)}")
check("B5 10 Eckardt points (three lines through a point)", len(eckardt) == 10, f"{len(eckardt)}")
check("B6 72 sixes of skew lines forming 36 double sixes", len(skew6) == 72 and len(doubles) == 36,
      f"{len(skew6)}, {len(doubles)}")
conj = [lines.index(key([[v.conj() for v in r] for r in x])) for x in lines]
moved = [i for i in range(n) if conj[i] != i]
swapped = any(a | b == set(moved) and all(conj[i] in b for i in a) for a, b in (tuple(d) for d in doubles))
check("B7 sqrt5 -> -sqrt5 fixes 15 lines and exchanges the two halves of one double six",
      len(moved) == 12 and swapped)

# match A with B: every explicit line satisfies the equations of exactly one Singular component


def chart(basis):
    """the (a,b,c,d) of a line in the Singular chart"""
    A = [[Q5(M[i][j]) for j in range(4)] for i in range(4)]
    z = []
    for vec in basis:
        sol = rref([A[i] + [vec[i]] for i in range(4)])
        z.append([r[4] for r in sol])
    m = rref(z)
    assert m[0][0] == 1 and m[0][1] == 0 and m[1][1] == 1
    return {"a": m[0][2], "b": m[0][3], "c": m[1][2], "d": m[1][3]}


def evaluate(poly, at):
    total = Q5()
    for sign, body in re.findall(r"([+-]?)([^+-]+)", poly.replace(" ", "")):
        term = Q5(-1 if sign == "-" else 1)
        for factor in body.split("*"):
            if factor[0] in "abcd":
                name, _, power = factor.partition("^")
                for _ in range(int(power or 1)):
                    term = term * at[name]
            else:
                term = term * Fr(factor)
        total = total + term
    return total


hits = [[k for k, (_, eqs) in enumerate(components) if all(not evaluate(f, chart(found[x])) for f in eqs.split(","))]
        for x in lines]
per = [sum(k in h for h in hits) for k in range(len(components))]
check("A/B every explicit line is a point of exactly one component, and each component gets as many "
      "lines as its degree", all(len(h) == 1 for h in hits) and per == [d for d, _ in components])

# ---------------------------------------------------------------- C: the symmetry group
graph = pynauty.Graph(n, adjacency_dict={i: [j for j in range(n) if meet[i][j]] for i in range(n)})
gens, size, exp10, _, norbits = pynauty.autgrp(graph)
order = round(size * 10 ** exp10)
perms = ", ".join("PermList([" + ",".join(str(v + 1) for v in g) + "])" for g in gens)
frob = "PermList([" + ",".join(str(v + 1) for v in conj) + "])"
gap = f"""
G := Group({perms});;
L := SimpleLieAlgebra("E", 6, Rationals);;
W := WeylGroup(RootSystem(L));;
Wp := Image(IsomorphismPermGroup(W));;
Print("ORDER ", Size(G), "\\n");
Print("WEYL ", Size(Wp), "\\n");
Print("ISO ", IsomorphismGroups(G, Wp) <> fail, "\\n");
D := DerivedSubgroup(G);;
Print("DERIVED ", Size(D), " ", IsSimpleGroup(D), "\\n");
Print("PSP43 ", IsomorphismGroups(D, PSp(4,3)) <> fail, "\\n");
f := {frob};;
Print("FROB ", f in G, " ", Size(ConjugacyClass(G, f)), "\\n");
Print("CLASSES ", NrConjugacyClasses(G), "\\n");
QUIT;
"""
(work / "group.g").write_text(gap)
t0 = time.time()
# The wheel's `gap` launcher splices $PATH unquoted into a shell command, so a directory with a
# space in it (common on macOS) breaks it. Hand it a PATH without such entries.
clean_env = dict(os.environ, PATH=":".join(p for p in os.environ["PATH"].split(":") if " " not in p))
g = subprocess.run([find_exe("gap"), "-q", "--quitonbreak", str(work / "group.g")],
                   capture_output=True, text=True, timeout=1800, env=clean_env)
(work / "gap.out").write_text(g.stdout + g.stderr)
res = dict(line.split(" ", 1) for line in g.stdout.split("\n") if re.match(r"[A-Z0-9]+ ", line))
print(f"GAP: {time.time() - t0:.1f} s  {res}")
check("C1 nauty and GAP: automorphism group of order 51840, transitive on the 27 lines",
      order == 51840 and res.get("ORDER") == "51840" and norbits == 1, f"nauty {order}")
check("C2 GAP: isomorphic to the Weyl group of the E6 root system", res.get("WEYL") == "51840" and res.get("ISO") == "true")
check("C3 derived subgroup simple of order 25920, isomorphic to PSp(4,3)",
      res.get("DERIVED") == "25920 true" and res.get("PSP43") == "true")
check("C4 the sqrt5 conjugation lies in a class of 36 elements, one per double six", res.get("FROB") == "true 36")

# ---------------------------------------------------------------- D: counting points


def count(p):
    """points of the cubic in P^3(F_p), x5 eliminated"""
    cube = np.array([pow(v, 3, p) for v in range(p)], dtype=np.int64)
    total = 0
    r = np.arange(p)
    # affine representatives by position of the first non-zero coordinate
    y, z, w = np.meshgrid(r, r, r, indexing="ij")
    total += int(np.count_nonzero((1 + cube[y] + cube[z] + cube[w] - cube[(1 + y + z + w) % p]) % p == 0))
    z2, w2 = np.meshgrid(r, r, indexing="ij")
    total += int(np.count_nonzero((1 + cube[z2] + cube[w2] - cube[(1 + z2 + w2) % p]) % p == 0))
    total += int(np.count_nonzero((1 + cube[r] - cube[(1 + r) % p]) % p == 0))
    total += int((1 - 1) % p == 0)
    return total


primes = [p for p in range(7, 102) if all(p % d for d in range(2, int(p ** 0.5) + 1))]
counts = {p: count(p) for p in primes}
trace = {p: 7 if p % 5 in (1, 4) else 5 for p in primes}
check("D  point counts equal p^2 + 7p + 1 (p = +-1 mod 5) or p^2 + 5p + 1 (p = +-2 mod 5)",
      all(counts[p] == p * p + trace[p] * p + 1 for p in primes), f"{len(primes)} primes, 7..101")

# ---------------------------------------------------------------- figure
NAVY, GOLD, GREY = "#1c2545", "#d49a00", "#8a8f9c"
mpl.rcParams.update({
    "figure.figsize": (10, 5.6), "figure.dpi": 120, "savefig.dpi": 120,
    "figure.facecolor": "#fbf9f4", "axes.facecolor": "#fbf9f4", "savefig.facecolor": "#fbf9f4",
    "font.size": 13, "axes.titlesize": 15, "axes.labelsize": 13,
    "axes.edgecolor": "#1c2545", "axes.labelcolor": "#1c2545", "text.color": "#1c2545",
    "xtick.color": "#1c2545", "ytick.color": "#1c2545",
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "lines.linewidth": 1.6,
})
fig = plt.figure()
ax = fig.add_axes([0.0, 0.02, 0.5, 0.86], projection="3d")
# affine chart of P^3 for drawing: w . x = 1 on the hyperplane sum x = 0
w = np.array([0.31, 0.17, -0.23, -0.41, 0.16])
basis3 = np.linalg.svd(np.vstack([np.ones(5), w]))[2][2:]
lim = 3.0
for x in lines:
    u, v = (np.array([float(c) for c in r]) for r in x)
    a, b = float(w @ u), float(w @ v)
    base = (a * u + b * v) / (a * a + b * b)
    direction = b * u - a * v
    p0, d = basis3 @ base, basis3 @ direction
    d = d / np.linalg.norm(d)
    s0 = -p0 @ d
    near = p0 + s0 * d
    h2 = lim ** 2 - near @ near
    if h2 <= 0:
        continue
    seg = np.array([near - h2 ** 0.5 * d, near + h2 ** 0.5 * d])
    ax.plot(*seg.T, color=NAVY if x in rational else GOLD, lw=1.2)
ax.set_xlim(-2.2, 2.2); ax.set_ylim(-2.2, 2.2); ax.set_zlim(-2.2, 2.2)
ax.set_axis_off()
ax.view_init(elev=18, azim=35)
ax.plot([], [], color=NAVY, label="15 lines over Q")
ax.plot([], [], color=GOLD, label="12 lines over Q(√5) only")
ax.legend(frameon=False, loc="lower left", fontsize=11)
bx = fig.add_axes([0.59, 0.13, 0.38, 0.72])
bx.axhline(7, color=GOLD, lw=4, alpha=0.7, label="predicted 7: √5 in F_p")
bx.axhline(5, color=GOLD, lw=4, alpha=0.7, ls=(0, (2, 1)), label="predicted 5: √5 not in F_p")
bx.plot(primes, [(counts[p] - p * p - 1) / p for p in primes], "o", color=NAVY, ms=6, label="counted")
bx.set_ylim(3, 9)
bx.set_xlabel("prime p")
bx.set_ylabel("(#X(F_p) − p² − 1) / p")
bx.legend(frameon=False, fontsize=11, loc="upper right")
fig.suptitle("The 27 lines on the Clebsch cubic, and what Frobenius does to them", fontsize=15)
fig.savefig(work / "first-light.png")

ok = all(checks.values())
(work / "result.json").write_text(json.dumps(dict(passed=ok, checks=checks, components=degs, gap=res,
                                                   aut_order=order, counts=counts), indent=1))
print(f"\nwall {time.time() - start:.1f} s   VERDICT: {'PASS' if ok else 'FAIL'}")
sys.exit(0 if ok else 1)
```

## Output

```text
   Building pynauty==2.8.8.1
      Built pynauty==2.8.8.1
Singular: 5.8 s, dim 0, degree 27, radical degree 27, component degrees [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2]
PASS A1 zero-dimensional scheme of lines of degree 27, reduced
PASS A2 over Q: 15 points of degree 1 and 6 of degree 2
PASS B1 27 distinct lines of the paper's two shapes lie on the surface   [27 lines]
PASS B2 15 lines defined over Q, 12 only over Q(sqrt5)   [15 rational]
PASS B3 each line meets 10 others, 135 meeting pairs   [135]
PASS B4 45 coplanar triples   [45]
PASS B5 10 Eckardt points (three lines through a point)   [10]
PASS B6 72 sixes of skew lines forming 36 double sixes   [72, 36]
PASS B7 sqrt5 -> -sqrt5 fixes 15 lines and exchanges the two halves of one double six
PASS A/B every explicit line is a point of exactly one component, and each component gets as many lines as its degree
GAP: 14.3 s  {'ORDER': '51840', 'WEYL': '51840', 'ISO': 'true', 'DERIVED': '25920 true', 'PSP43': 'true', 'FROB': 'true 36', 'CLASSES': '25'}
PASS C1 nauty and GAP: automorphism group of order 51840, transitive on the 27 lines   [nauty 51840]
PASS C2 GAP: isomorphic to the Weyl group of the E6 root system
PASS C3 derived subgroup simple of order 25920, isomorphic to PSp(4,3)
PASS C4 the sqrt5 conjugation lies in a class of 36 elements, one per double six
PASS D  point counts equal p^2 + 7p + 1 (p = +-1 mod 5) or p^2 + 5p + 1 (p = +-2 mod 5)   [23 primes, 7..101]

wall 22.1 s   VERDICT: PASS
real 89.76
user 32.94
sys 17.34
exit 0
```

## Reading the result

- Reproduced: the counts of lines, incidences, planes, points and double sixes, and the group.
- Checked independently: the lines found from the equations by Groebner bases agree with the explicit lines checked in exact arithmetic; the group order from nauty agrees with GAP; the split of lines over Q and Q(sqrt 5) agrees with the point counts at 23 primes.
- Everything here is exact computation, not a machine-checked proof. It trusts Singular's primary decomposition, GAP and nauty, and the point counts test the conclusion only at the primes listed.

## Checks behind the pack's menu (separate script, same session)

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["passagemath-singular==10.8.15", "passagemath-gap==10.8.15"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""One real call behind each algebra and geometry menu item that leans on the bench. Not the first light."""
import os
import pathlib
import random
import re
import subprocess
import sysconfig
import time

BIN = pathlib.Path(sysconfig.get_paths()["purelib"]) / "sage_wheels" / "bin"
ENV = dict(os.environ, PATH=":".join(p for p in os.environ["PATH"].split(":") if " " not in p))
out = pathlib.Path("out")
out.mkdir(exist_ok=True)


def run(name, code, exe, flags):
    (out / name).write_text(code)
    t = time.time()
    p = subprocess.run([str(BIN / exe), *flags, str(out / name)], capture_output=True, text=True, timeout=1500, env=ENV)
    print(f"--- {name} (exit {p.returncode}, {time.time() - t:.1f} s)", flush=True)
    return p.stdout + (("stderr: " + p.stderr[-1500:]) if p.stderr.strip() else "")


def singular(name, code):
    return run(name, code, "Singular", ["-q", "--no-rc"])


def gap(name, code):
    return run(name, code, "gap", ["-q", "--quitonbreak"])


print(singular("basics.sing", r"""
LIB "primdec.lib";
printf("Singular version %s", system("version"));
ring r = 0,(x,y,z,w),dp;
ideal I = xz-y2, yw-z2, xw-yz;
resolution F = mres(I,0);
print(betti(F),"betti");
printf("twisted cubic: projective dim %s degree %s", dim(std(I))-1, mult(std(I)));
ideal f = x4+y4+z4+w4;
printf("Fermat quartic: dim of affine cone of singular locus %s", dim(std(jacob(f[1])+f)));
ideal J = x2y, xy2, x3-y3z;
list L = primdecGTZ(J);
printf("primary components %s", size(L));
ring s = 32003,(a,b,c,d,e),dp;
ideal cyc = a+b+c+d+e, ab+bc+cd+de+ea, abc+bcd+cde+dea+eab, abcd+bcde+cdea+deab+eabc, abcde-1;
ideal G = std(cyc);
printf("cyclic-5 mod 32003: dim %s, solutions with multiplicity %s", dim(G), vdim(G));
quit;
"""))

print(gap("basics.g", r"""
Print("GAP ", GAPInfo.Version, "\n");
Print("groups of order 64: ", NrSmallGroups(64), ", of order 512: ", NrSmallGroups(512), "\n");
t := Number(AllSmallGroups(64), G -> Size(Centre(G)) = 2);;
Print("groups of order 64 with centre of order 2: ", t, "\n");
Print("PSL(2,7) irreducible degrees: ", List(Irr(CharacterTable(PSL(2,7))), x -> x[1]), "\n");
Print("subgroups of index <= 3 in F_2 up to conjugacy: ", Length(LowIndexSubgroupsFpGroup(FreeGroup("a","b")/[], 3)), "\n");
QUIT;
"""))

# Frobenius on the 27 lines of a random cubic surface, prime by prime, without ever computing over Q.
random.seed(20261204)
monomials = ["x^3", "y^3", "z^3", "w^3", "x^2*y", "x^2*z", "x^2*w", "y^2*x", "y^2*z", "y^2*w",
             "z^2*x", "z^2*y", "z^2*w", "w^2*x", "w^2*y", "w^2*z", "x*y*z", "x*y*w", "x*z*w", "y*z*w"]
F = "+".join(f"({random.randint(-9, 9)})*{m}" for m in monomials)
print("random cubic:", F)
WANTED = 1000
frob = singular("frobenius.sing", f"""
proc cycletype(int p)
{{
  ring r = p,(s,t,a,b,c,d),(dp(2),dp(4));
  poly x = s; poly y = t; poly z = a*s + c*t; poly w = b*s + d*t;
  poly F = {F};
  matrix C = coef(F, s*t);
  ideal I0 = C[2,1..ncols(C)];
  ring q = p,(a,b,c,d),dp;
  option(redSB);
  ideal I = std(imap(r, I0));
  if (dim(I) != 0) {{ return(""); }}
  if (vdim(I) != 27) {{ return(""); }}
  ring l = p,(a,b,c,d),lp;
  ideal J = std(fglm(q, I));
  poly e = J[1];
  if (deg(e) != 27) {{ return(""); }}
  if (deg(gcd(e, diff(e, d))) > 0) {{ return(""); }}
  list fs = factorize(e, 2);
  string one = ""; int i;
  for (i = 1; i <= size(fs[1]); i++) {{ one = one + string(deg(fs[1][i])) + "."; }}
  return(one);
}}
int p = 101; int done = 0; int tried = 0; string one;
while (done < {WANTED})
{{
  p = p + 2;
  if (prime(p) == p)
  {{
    one = cycletype(p); tried++;
    if (one != "") {{ printf("TYPE %s", one); done++; }}
  }}
}}
printf("TRIED %s LAST %s", tried, p);
quit;
""")
types = [tuple(sorted(int(v) for v in t.split(".") if v)) for t in re.findall(r"TYPE ([\d.]+)", frob)]
print("primes used:", len(types), "|", re.findall(r"TRIED \d+ LAST \d+", frob), "| distinct types:", len(set(types)))
if "stderr" in frob:
    print(frob[-1500:])

weyl = gap("types.g", r"""
L := SimpleLieAlgebra("E", 6, Rationals);;
W := Image(IsomorphismPermGroup(WeylGroup(RootSystem(L))));;
H := First(List(ConjugacyClassesMaximalSubgroups(W), Representative), H -> Index(W, H) = 27);;
A := Action(W, RightCosets(W, H), OnRight);;
for c in ConjugacyClasses(A) do
  x := Representative(c);
  l := List(Cycles(x, [1..27]), Length);; Sort(l);
  Print("W ", JoinStringsWithSeparator(List(l, String), "."), " ", Size(c), "\n");
od;
QUIT;
""")
allowed = {}
for t, size in re.findall(r"W ([\d.]+) (\d+)", weyl):
    key = tuple(int(v) for v in t.split("."))
    allowed[key] = allowed.get(key, 0) + int(size)
print("W(E6) on 27 points:", sum(allowed.values()), "elements,", len(allowed), "distinct cycle types")
print("every observed factorisation type is a W(E6) cycle type:", bool(types) and set(types) <= set(allowed))
print("types of W(E6) not observed:", len(set(allowed) - set(types)))
print("five commonest observed types (share seen, share in W(E6)):")
for t in sorted(set(types), key=types.count, reverse=True)[:5]:
    print("  ", ".".join(map(str, t)), f"{types.count(t) / len(types):.3f}", f"{allowed.get(t, 0) / 51840:.3f}")
```

```text
--- basics.sing (exit 0, 0.1 s)
Singular version 44105
           0     1     2
------------------------
    0:     1     -     -
    1:     -     3     2
------------------------
total:     1     3     2

twisted cubic: projective dim 1 degree 3
Fermat quartic: dim of affine cone of singular locus 0
primary components 2
cyclic-5 mod 32003: dim 0, solutions with multiplicity 70

--- basics.g (exit 0, 1.2 s)
GAP 4.16.1
groups of order 64: 267, of order 512: 10494213
groups of order 64 with centre of order 2: 27
PSL(2,7) irreducible degrees: [ 1, 3, 3, 6, 7, 8 ]
subgroups of index <= 3 in F_2 up to conjugacy: 11

random cubic: (6)*x^3+(-9)*y^3+(2)*z^3+(-7)*w^3+(-3)*x^2*y+(-4)*x^2*z+(-6)*x^2*w+(7)*y^2*x+(8)*y^2*z+(-3)*y^2*w+(2)*z^2*x+(-4)*z^2*y+(8)*z^2*w+(1)*w^2*x+(-9)*w^2*y+(2)*w^2*z+(-7)*x*y*z+(9)*x*y*w+(2)*x*z*w+(-4)*y*z*w
--- frobenius.sing (exit 0, 67.5 s)
primes used: 1000 | ['TRIED 1002 LAST 8191'] | distinct types: 18
--- types.g (exit 0, 6.2 s)
W(E6) on 27 points: 51840 elements, 20 distinct cycle types
every observed factorisation type is a W(E6) cycle type: True
types of W(E6) not observed: 2
five commonest observed types (share seen, share in W(E6)):
   1.2.8.8.8 0.150 0.125
   3.6.6.6.6 0.118 0.125
   1.1.5.5.5.5.5 0.113 0.100
   1.4.4.6.12 0.098 0.083
   9.9.9 0.097 0.111
```

The first attempt at a random-cubic experiment computed the eliminant over Q and counted its real roots; it had produced nothing after nine minutes for twenty cubics, and a single smaller cubic did not finish in four, so it was dropped. The version above works prime by prime. Its agreement with the cycle types of W(E6) is evidence about the Galois group of the 27 lines of that cubic, not a determination of it.

## Wall-clock

90 s (2 minutes, rounded up) for the one command above on the laptop's internal SSD, with empty uv, Python and font caches, while other jobs held the load average between 63 and 67. The script itself took 22 s; the rest was getting Python and 66 packages, compiling `pynauty`, and building the font cache. About 300 MB downloaded (279 MB of packages by PyPI's file sizes, 24 MB of Python); the bench folder is about 1.9 GB afterwards, almost all of it uv's cache of the unpacked wheels. No account, key or administrator access. A C compiler is needed for `pynauty`.

## Second-agent review, 2026-12-04

Opened Basak's full text, sections 5.3 and 5.5: the explicit lines split into fifteen rational lines and twelve further lines over Q(sqrt 5). Corrected the author's name from R. Basak to Tathagata Basak. Opened Brouwer's Schläfli page: its cubic-surface section explicitly states 27 lines, 10 incidences per line and 45 coplanar triples; its subgraphs section states 36 double sixes and 72 sixes; its Group section identifies W(E6). The displayed point stabilizer and orbit give order 27 × 16 × 120 = 51840. This is the incidence graph group, not the Clebsch surface's automorphism group.

The cited Wikipedia page does state 10 Eckardt points and all 27 lines real. A primary source explicitly asserting the total of 10 Eckardt points was not located in this review: Basak section 5.1 exhibits an Eckardt point, and coordinate permutations supply ten candidates, but completeness still rests on the recorded exact computation. The point-count formula and the derived-subgroup comparison are tested in the output; an external published source for those two predictions was not verified.

Every numerical value in First light and the page's firstLight block traces to recorded output or the measured 89.76 s cold-run timing, rounded up to two minutes. A through D pass. The GAP launch repair changes the execution environment only, with method and criteria untouched; rule B permits pass, now disclosed on the page. All Sources and bench/data URLs were opened; none was dead. The Singular landing page resolves to its official continuation.

Review gaps: uv and compiler versions for the cold install are not recorded; the supplementary script lacks an exact run command. Orthogonality, Hilbert-series and component-intersection checks promised in the menu are not demonstrated by its sample output. The character table library failed to load, although the built-in PSL(2,7) example worked. A finite-field failure need not lift to characteristic zero; the menu now says so. No scripts, criteria or output were changed or rerun.


## Bench probe

Dated 2026-12-04. These are warm rework probes, not measurements of the first cold result. The original measured cold time and `minutes` are unchanged. Run commands from the bench root, with one shared uv cache at `../shared-uv-cache`, managed Python at `uv-python`, and `MPLCONFIGDIR` / `XDG_CACHE_HOME` at `rework/mpl` / `rework/cache`. uv's version is printed in the output. uv itself is a prerequisite; installing uv is not part of this probe.

The probe calls the supplementary script recorded earlier in full, saved as `src/bench_ag.py`, from `rework/algebra-geometry/out/`. It repeats the fixed random seed and all 1000 primes. A first probe tried `from sage.all import QQ, PolynomialRing, libgap` and stopped with `ModuleNotFoundError: No module named 'sage.all'`; the installed modular wheels do not provide the full Sage entry point. The final probe imports the Singular/GAP namespaces and calls the bundled executables. Sage remains Deeper. The first-light script and criteria were untouched.

```sh
uv run --managed-python --script rework/algebra-geometry/bench_probe.py
```

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["passagemath-singular==10.8.15", "passagemath-gap==10.8.15", "pynauty==2.8.8.1", "numpy==2.5.5", "matplotlib==3.11.2"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
import importlib.metadata as md
import os
import platform
import subprocess
import sys
import sysconfig
from pathlib import Path

import numpy as np
import pynauty
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
import sage.libs.singular
import sage.libs.gap

print("Python", platform.python_version(), flush=True)
subprocess.run(["uv", "--version"], check=True)
for name in ("passagemath-singular", "passagemath-gap", "pynauty", "numpy", "matplotlib"):
    print(name, md.version(name), flush=True)
print("passagemath Singular and GAP Python namespaces imported; real calls use their bundled executables", flush=True)
print("numpy determinant", np.linalg.det(np.array([[1, 2], [3, 4]])), flush=True)
print("pynauty triangle group order", pynauty.autgrp(pynauty.Graph(3, adjacency_dict={0:[1,2],1:[0,2],2:[0,1]}))[1:3], flush=True)
out = Path("rework/algebra-geometry/out")
out.mkdir(parents=True, exist_ok=True)
fig, ax = plt.subplots()
ax.plot([0, 1], [0, 1])
fig.savefig(out / "probe.png")
plt.close(fig)
print("matplotlib PNG bytes", (out / "probe.png").stat().st_size, flush=True)
bins = Path(sysconfig.get_paths()["purelib"]) / "sage_wheels/bin"
env = dict(os.environ, PATH=":".join(p for p in os.environ["PATH"].split(":") if " " not in p))
for name, args, code in (
    ("Singular", ["-q", "--no-rc"], 'printf("Singular version %s",system("version")); ring r=0,(x,y),dp; ideal I=x2-y,y2-1; printf("quotient dimension %s",vdim(std(I))); quit;'),
    ("gap", ["-q", "--quitonbreak"], 'Print("GAP ",GAPInfo.Version," order S3 ",Size(SymmetricGroup(3)),"\\n"); QUIT;'),
):
    suffix = "sing" if name == "Singular" else "g"
    file = out / ("probe." + suffix)
    file.write_text(code)
    p = subprocess.run([str(bins / name), *args, str(file)], env=env, capture_output=True, text=True, check=True, timeout=120)
    print(p.stdout.strip(), flush=True)
print("COMMAND: python src/bench_ag.py", flush=True)
subprocess.run([sys.executable, str(Path("src/bench_ag.py").resolve())], env=env, cwd=out, check=True, timeout=540)
```

```text
Python 3.12.15
uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
passagemath-singular 10.8.15
passagemath-gap 10.8.15
pynauty 2.8.8.1
numpy 2.5.5
matplotlib 3.11.2
passagemath Singular and GAP Python namespaces imported; real calls use their bundled executables
numpy determinant -2.0000000000000004
pynauty triangle group order (6.0, 0)
matplotlib PNG bytes 17771
Singular version 44105
quotient dimension 4
GAP 4.16.1 order S3 6
COMMAND: python src/bench_ag.py
--- basics.sing (exit 0, 0.5 s)
Singular version 44105
           0     1     2
------------------------
    0:     1     -     -
    1:     -     3     2
------------------------
total:     1     3     2

twisted cubic: projective dim 1 degree 3
Fermat quartic: dim of affine cone of singular locus 0
primary components 2
cyclic-5 mod 32003: dim 0, solutions with multiplicity 70

--- basics.g (exit 0, 0.8 s)
GAP 4.16.1
groups of order 64: 267, of order 512: 10494213
groups of order 64 with centre of order 2: 27
PSL(2,7) irreducible degrees: [ 1, 3, 3, 6, 7, 8 ]
subgroups of index <= 3 in F_2 up to conjugacy: 11

random cubic: (6)*x^3+(-9)*y^3+(2)*z^3+(-7)*w^3+(-3)*x^2*y+(-4)*x^2*z+(-6)*x^2*w+(7)*y^2*x+(8)*y^2*z+(-3)*y^2*w+(2)*z^2*x+(-4)*z^2*y+(8)*z^2*w+(1)*w^2*x+(-9)*w^2*y+(2)*w^2*z+(-7)*x*y*z+(9)*x*y*w+(2)*x*z*w+(-4)*y*z*w
--- frobenius.sing (exit 0, 69.3 s)
primes used: 1000 | ['TRIED 1002 LAST 8191'] | distinct types: 18
--- types.g (exit 0, 6.2 s)
W(E6) on 27 points: 51840 elements, 20 distinct cycle types
every observed factorisation type is a W(E6) cycle type: True
types of W(E6) not observed: 2
five commonest observed types (share seen, share in W(E6)):
   1.2.8.8.8 0.150 0.125
   3.6.6.6.6 0.118 0.125
   1.1.5.5.5.5.5 0.113 0.100
   1.4.4.6.12 0.098 0.083
   9.9.9 0.097 0.111
```

### Supplementary verification commands, 2026-12-04

```sh
uv run --managed-python --script rework/algebra-geometry/menu_checks.py
```

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["passagemath-singular==10.8.15", "passagemath-gap==10.8.15"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
import os
import subprocess
import sysconfig
from pathlib import Path

out = Path("rework/algebra-geometry/out")
bins = Path(sysconfig.get_paths()["purelib"]) / "sage_wheels/bin"
env = dict(os.environ, PATH=":".join(p for p in os.environ["PATH"].split(":") if " " not in p))
singular = r'''
LIB "primdec.lib";
ring r=0,(x,y,z),dp;
ideal I=x2y,xy2,x3-y3z;
list D=primdecGTZ(I);
ideal J=D[1][1];
int k;
for(k=2;k<=size(D);k++){J=intersect(J,D[k][1]);}
printf("primary intersection contains original %s",size(reduce(I,std(J)))==0);
printf("original contains primary intersection %s",size(reduce(J,std(I)))==0);
ring s=0,(x,y,z,w),dp;
ideal C=x*z-y2,y*w-z2,x*w-y*z;
resolution F=mres(C,0);
print("BETTI"); print(betti(F),"betti");
print("HILB numerator from ideal"); print(hilb(std(C),1));
print("resolution predicts 1-3t2+2t3 from 1,3,2 generators in degrees 0,2,3");
quit;
'''
gap = r'''
t:=CharacterTable(PSL(2,7));; chi:=Irr(t);;
Print("GAP ",GAPInfo.Version,"\n");
Print("PSL(2,7) degrees ",List(chi,x->x[1]),"\n");
Print("row orthogonality ",ForAll([1..Length(chi)],i->ForAll([1..Length(chi)],j->(i=j and ScalarProduct(t,chi[i],chi[j])=1) or (i<>j and ScalarProduct(t,chi[i],chi[j])=0))),"\n");
Print("sum squared degrees ",Sum(chi,x->x[1]^2)," group order ",Size(PSL(2,7)),"\n");
QUIT;
'''
for name, code, args in (("Singular",singular,["-q","--no-rc"]),("gap",gap,["-q","--quitonbreak"])):
    file=out / ("menu.sing" if name=="Singular" else "menu.g")
    file.write_text(code)
    p=subprocess.run([str(bins/name),*args,str(file)],capture_output=True,text=True,env=env,check=True,timeout=120)
    print(name,"exit",p.returncode)
    print(p.stdout+p.stderr)
```

```text
Singular exit 0
primary intersection contains original 1
original contains primary intersection 1
BETTI
           0     1     2
------------------------
    0:     1     -     -
    1:     -     3     2
------------------------
total:     1     3     2

HILB numerator from ideal
1,0,-3,2,0
resolution predicts 1-3t2+2t3 from 1,3,2 generators in degrees 0,2,3

gap exit 0
GAP 4.16.1
PSL(2,7) degrees [ 1, 3, 3, 6, 7, 8 ]
row orthogonality true
sum squared degrees 168 group order 168
```

The first orthogonality helper used unavailable `KroneckerDelta` and GAP reported `Error, Variable: 'KroneckerDelta' must have an assigned value`. It was replaced with the explicit diagonal/off-diagonal condition, with the same mathematical test; the corrected output is above. The checks now show the primary intersection equals the original ideal in both directions, the ideal Hilbert numerator is `1,0,-3,2,0` matching the resolution, and character-row orthogonality is true with squared degrees summing to group order 168. These close the earlier missing-output items.

### Published predictions reconciled, 2026-12-04

Opened S. Cynk and D. van Straten, *Small resolutions and non-liftable Calabi-Yau threefolds*, Manuscripta Math. 130 (2009), 233-249, DOI 10.1007/s00229-009-0293-0, section 6.1, p. 243. It says the diagonal Clebsch cubic has "exactly ten Eckardt points". Author PDF: https://download.uni-mainz.de/mathematik/Algebraische%20Geometrie/DvS-Publikationen/42.Small%20Resolutions%20and%20Non-Liftable%20Calabi-Yau%20threefolds%20-%202009.pdf . This closes the primary-source gap for ten points.

Opened Scott Nollet, *The twenty-seven lines on the smooth cubic*, November 2015, section 3.6, p. 8: https://faculty.tcu.edu/richardson/Seminars/tcu2015.pdf . It identifies W(E6) as the automorphism group of the simple group of order 25920, identified as PSp4(3). Inference: that centerless nonabelian simple group is a normal subgroup of index two in its automorphism group of order 51840; it is perfect, so it is the derived subgroup. GAP independently checks the isomorphism and simplicity in the original run. The inference is not a verbatim statement in Nollet.

No opened source was found that directly prints the Clebsch-specific finite-field formula p² + 7p + 1 / p² + 5p + 1. This remains a computation here compared with the standard prediction, not a published value attributed to Brouwer or Basak. Pack and page say so.
