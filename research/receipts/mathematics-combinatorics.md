# Combinatorics: every Ramsey(4,4)-graph, recounted

Run on 2026-12-04, macOS 26.2 arm64 (Apple M1 Pro, 10 cores, 16 GB), Python 3.12.15, nauty 2.9.3, Apple clang 21.0.0, from an empty bench folder. Verdict: **pass**. All comparisons (a) to (f) pass. A first enumerator (`geng` with a pruning hook) matched the published counts through 13 vertices and was too slow to reach 18; it was replaced by the extension enumerator below. No count from either program disagreed with the published ones and no criterion was changed. The script and output below are as they ran.

## Published result

Brendan McKay, "Combinatorial Data: Ramsey Graphs", https://users.cecs.anu.edu.au/~bdm/data/ramsey.html (read live by the script). A Ramsey(4,4)-graph has no clique of size 4 and no independent set of size 4. The page lists all of them, up to isomorphism, for n = 1 to 17:

1, 2, 4, 9, 24, 84, 362, 2079, 14701, 103706, 546356, 1449166, 1184231, 130816, 640, 2, 1

and none beyond 17. The files `r44_15.g6`, `r44_16.g6` and `r44_17.g6` beside the page hold the graphs themselves.

## What was run here

An independent enumerator, written for this bench, extends every (4,4)-graph on n vertices by one vertex that has maximum degree in the result, and removes isomorphs with nauty canonical forms. Deleting a vertex of maximum degree from a (4,4)-graph leaves a (4,4)-graph, so every graph is reached. It is checked four other ways: McKay's own files, `geng` with a pruning hook (a different generation method), the Paley graph on 17 vertices built from squares mod 17, and unfiltered `geng` against OEIS A000088 (https://oeis.org/A000088).

nauty: McKay and Piperno, https://users.cecs.anu.edu.au/~bdm/nauty/ , tarball `nauty2_9_3.tar.gz`, checksum pinned in the script.

## Pass criterion, fixed before running

(a) all 17 published counts matched exactly and none on 18 vertices; (b) for n = 15, 16, 17 the canonical forms of our graphs and of McKay's files are identical sets; (c) `geng` with the pruning hook gives the same sets for n = 8 to 11; (d) the (3,4) table matches through the same code; (e) the single 17-vertex graph is Paley(17), and brute force over its 2380 four-sets finds no clique and no independent set; (f) unfiltered `geng` equals A000088 for n = 1 to 10.

## What failed first

- `geng` with the pruning hook alone was too slow to finish the table here: it matched the published counts up to n = 13, but the time grew steeply (about 3.6 s at n = 11, 42 s at n = 12, 282 s at n = 13, on a heavily loaded external drive). The extension enumerator replaced it, and `geng` was kept as the second method for small n.
- The first verification run used a system Python without certificate authorities and failed on the HTTPS download. `uv run --managed-python` avoids that.

## How to rerun

Create `work/first-light/` in an empty bench folder and save the first Python block below as `work/first-light/ramsey.py`. Needs `uv`, a C compiler and `make` (check `cc --version`). Run from the bench folder:

```sh
uv run --managed-python --script work/first-light/ramsey.py
```

Resolved packages on the run (`uv export --script`):

```text
contourpy==1.4.0
cycler==0.12.1
fonttools==4.69.1
kiwisolver==1.5.1
matplotlib==3.11.2
numpy==2.5.5
packaging==26.4
pillow==13.0.0
pyparsing==3.3.3
python-dateutil==4.0.0
tzdata==2026.6
```

## Script

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["matplotlib==3.11.2"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""First light, combinatorics: recount every Ramsey(4,4)-graph and compare with McKay's page.

Pass criterion, fixed before running:
  (a) the 17 counts on McKay's page for n = 1..17 are matched exactly, and n = 18 gives 0;
  (b) for n = 15, 16, 17 the canonical forms of our graphs and of McKay's files are identical sets;
  (c) geng with an independent PRUNE filter gives the same canonical sets for n = 8..11;
  (d) the (3,4) table, run through the same code, matches too;
  (e) the single 17-vertex graph is the Paley graph on 17 vertices, built here from squares mod 17,
      and brute force over all 4-sets finds neither a clique nor an independent set in it;
  (f) unfiltered geng for n = 1..10 equals OEIS A000088.

Needs a C compiler (cc) and make. Writes into the current directory.
"""
import hashlib
import itertools
import json
import pathlib
import platform
import re
import subprocess
import sys
import tarfile
import time
import urllib.request

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

NAUTY_URL = "https://users.cecs.anu.edu.au/~bdm/nauty/nauty2_9_3.tar.gz"
NAUTY_SHA256 = "9fc4edae04f88a0f5883985be3b39cf7f898fd6cc96e96b9ee25452743cc1b5b"
DATA = "https://users.cecs.anu.edu.au/~bdm/data/"

ENUMERATOR = r"""
/* All (s,t)-graphs (no clique of size s, no independent set of size t), order by order.

   Completeness: the property is hereditary, so deleting a vertex of maximum degree
   from an (s,t)-graph on n+1 vertices leaves an (s,t)-graph on n vertices. Every
   parent on n vertices is therefore extended by one new vertex, keeping only
   extensions in which the new vertex has maximum degree. Isomorphs are removed by
   comparing nauty canonical forms.

   usage: ramsey_extend s t maxn outdir
   writes outdir/r<s><t>_<n>.g6 (canonical graph6) and prints "n count seconds". */
#include <time.h>
#include "gtools.h"

static int S, T, N;                 /* N = order of the parent */
static graph P[WORDSIZE];
static int deg[WORDSIZE], maxdeg;
static setword topdeg;              /* parent vertices of maximum degree */

static setword *store;              /* open-addressing set of canonical graphs */
static size_t nstore, capstore;
static size_t *slot, nslot;
static int NN;

static unsigned long long hashg(const setword *g)
{
    unsigned long long h = 1469598103934665603ULL;
    int i;
    for (i = 0; i < NN; ++i) { h ^= g[i]; h *= 1099511628211ULL; h ^= h >> 29; }
    return h;
}

static void grow_slots(void)
{
    size_t k, j, newn = nslot * 2;
    size_t *ns = calloc(newn, sizeof(size_t));
    if (!ns) { fprintf(stderr, "out of memory\n"); exit(1); }
    for (k = 0; k < nstore; ++k)
    {
        j = hashg(store + k * NN) & (newn - 1);
        while (ns[j]) j = (j + 1) & (newn - 1);
        ns[j] = k + 1;
    }
    free(slot); slot = ns; nslot = newn;
}

static void insert(const setword *g)
{
    size_t j = hashg(g) & (nslot - 1);
    while (slot[j])
    {
        if (memcmp(store + (slot[j] - 1) * NN, g, NN * sizeof(setword)) == 0) return;
        j = (j + 1) & (nslot - 1);
    }
    if (nstore == capstore)
    {
        capstore *= 2;
        store = realloc(store, capstore * NN * sizeof(setword));
        if (!store) { fprintf(stderr, "out of memory\n"); exit(1); }
    }
    memcpy(store + nstore * NN, g, NN * sizeof(setword));
    slot[j] = ++nstore;
    if (nstore * 2 > nslot) grow_slots();
}

/* does the vertex set X contain a clique (comp=0) or independent set (comp=1) of size k? */
static int contains(setword X, int k, int comp)
{
    int a;
    setword rest = X;
    if (k <= 0) return 1;
    if (k == 1) return X != 0;
    while (rest)
    {
        TAKEBIT(a, rest);
        if (contains((comp ? ~P[a] : P[a]) & rest, k - 1, comp)) return 1;
    }
    return 0;
}

static void emit(setword nbrs, int d)
{
    graph child[WORDSIZE], canon[WORDSIZE];
    int i;
    if (d < maxdeg) return;
    if (d == maxdeg && (nbrs & topdeg)) return;
    for (i = 0; i < N; ++i) child[i] = P[i] | ((nbrs & bit[i]) ? bit[N] : 0);
    child[N] = nbrs;
    fcanonise(child, 1, N + 1, canon, NULL, FALSE);
    insert(canon);
}

/* decide vertex i: in the new vertex's neighbourhood (in) or outside it (out) */
static void extend(int i, setword in, setword out, int d)
{
    if (d + (N - i) < maxdeg) return;
    if (i == N) { emit(in, d); return; }
    if (!contains(P[i] & in, S - 2, 0))          /* no K_s through the new vertex */
        extend(i + 1, in | bit[i], out, d + 1);
    if (!contains(~P[i] & out, T - 2, 1))        /* no independent t-set through it */
        extend(i + 1, in, out | bit[i], d);
}

int main(int argc, char **argv)
{
    int n, i, maxn;
    size_t k, nprev = 1;
    setword *prev;
    char path[1024];

    if (argc != 5) { fprintf(stderr, "usage: %s s t maxn outdir\n", argv[0]); return 1; }
    S = atoi(argv[1]); T = atoi(argv[2]); maxn = atoi(argv[3]);
    if (S < 3 || T < 3 || maxn > WORDSIZE) return 1;
    nauty_check(WORDSIZE, 1, WORDSIZE, NAUTYVERSIONID);

    prev = calloc(1, sizeof(setword));           /* the one-vertex graph */
    printf("1 1 0.00\n");
    snprintf(path, sizeof path, "%s/r%d%d_1.g6", argv[4], S, T);
    { FILE *f = fopen(path, "w"); writeg6(f, prev, 1, 1); fclose(f); }

    for (n = 1; n < maxn; ++n)
    {
        clock_t t0 = clock();
        FILE *f;
        N = n; NN = n + 1;
        nstore = 0; capstore = 1024; nslot = 4096;
        store = malloc(capstore * NN * sizeof(setword));
        slot = calloc(nslot, sizeof(size_t));
        for (k = 0; k < nprev; ++k)
        {
            maxdeg = 0; topdeg = 0;
            for (i = 0; i < n; ++i) { P[i] = prev[k * n + i]; deg[i] = POPCOUNT(P[i]); if (deg[i] > maxdeg) maxdeg = deg[i]; }
            for (i = 0; i < n; ++i) if (deg[i] == maxdeg) topdeg |= bit[i];
            extend(0, 0, 0, 0);
        }
        printf("%d %zu %.2f\n", n + 1, nstore, (double)(clock() - t0) / CLOCKS_PER_SEC);
        fflush(stdout);
        snprintf(path, sizeof path, "%s/r%d%d_%d.g6", argv[4], S, T, n + 1);
        f = fopen(path, "w");
        if (!f) { perror(path); return 1; }
        for (k = 0; k < nstore; ++k) writeg6(f, store + k * NN, 1, NN);
        fclose(f);
        free(prev); free(slot);
        prev = store; nprev = nstore;
        if (nstore == 0) break;
    }
    return 0;
}
"""

PRUNE_HOOK = r"""
/* geng PRUNE hook: reject any graph containing K4 or an independent set of size 4.
   geng adds one vertex at a time and a graph reaches this test only if its parent
   passed, so only 4-sets containing the new vertex v = n-1 need checking. */
#include "gtools.h"

static int
triangle_within(graph *g, setword s, int complement)
{
    int a, b;
    setword rest = s, na, nb;

    while (rest)
    {
        TAKEBIT(a, rest);
        na = (complement ? ~g[a] : g[a]) & rest;
        while (na)
        {
            TAKEBIT(b, na);
            nb = (complement ? ~g[b] : g[b]) & na;
            if (nb) return 1;
        }
    }
    return 0;
}

int
ramsey44(graph *g, int n, int maxn)
{
    int v = n - 1;
    setword earlier = ALLMASK(v);

    if (triangle_within(g, g[v] & earlier, 0)) return 1;   /* K4 through v */
    if (triangle_within(g, ~g[v] & earlier, 1)) return 1;  /* independent 4-set through v */
    return 0;
}
"""

start = time.time()
here = pathlib.Path.cwd()
out, ref, src = here / "out", here / "ref", here / "src"
for d in (out, ref, src):
    d.mkdir(exist_ok=True)
result = {"pass": True}


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name, flush=True)
    result["pass"] = result["pass"] and bool(ok)


def fetch(url, path):
    if not path.exists():
        req = urllib.request.Request(url, headers={"User-Agent": "bench-fetch"})
        with urllib.request.urlopen(req, timeout=300) as r:
            path.write_bytes(r.read())
    return path


def sh(cmd, **kw):
    p = subprocess.run(cmd, capture_output=True, **kw)
    if p.returncode != 0:
        sys.exit(f"command failed: {cmd}\n{p.stderr[-2000:]}")
    return p


print("python", platform.python_version(), "|", platform.platform())
print(sh(["cc", "--version"], text=True).stdout.splitlines()[0])

# 1. build nauty and the two programs
tarball = fetch(NAUTY_URL, src / "nauty2_9_3.tar.gz")
digest = hashlib.sha256(tarball.read_bytes()).hexdigest()
print("nauty2_9_3.tar.gz", tarball.stat().st_size, "bytes, sha256", digest)
if digest != NAUTY_SHA256:
    sys.exit("nauty tarball checksum differs from the pinned one")
nauty = src / "nauty2_9_3"
if not (nauty / "geng").exists():
    with tarfile.open(tarball) as tf:
        tf.extractall(src, filter="data")
    sh(["./configure"], cwd=nauty)
    sh(["make", "-j4", "geng", "labelg", "nautyW1.a"], cwd=nauty)
(src / "ramsey_extend.c").write_text(ENUMERATOR)
(src / "ramsey44.c").write_text(PRUNE_HOOK)
flags = ["cc", "-O3", "-march=native", "-DMAXN=WORDSIZE", "-DWORDSIZE=32", f"-I{nauty}"]
sh(flags + ["-o", str(src / "ramsey_extend"), str(src / "ramsey_extend.c"), str(nauty / "nautyW1.a")])
objects = ["gtoolsW.o", "nautyW1.o", "nautilW1.o", "naugraphW1.o", "schreierW.o", "naurng.o"]
sh(flags + ["-DPRUNE=ramsey44", "-o", str(src / "geng44"), str(nauty / "geng.c"), str(src / "ramsey44.c")]
   + [str(nauty / o) for o in objects])
print(f"build done at {time.time() - start:.1f} s", flush=True)

# 2. the published tables
page = fetch(DATA + "ramsey.html", ref / "ramsey.html").read_text(errors="replace")


def mckay_counts(s, t):
    """Read the list headed 'All Ramsey(s,t)-graphs' off the page: {n: number of graphs}."""
    text = re.sub(r"<[^>]+>", " ", page).replace("&nbsp;", " ")
    text = re.sub(r"\s+", " ", text)
    block = text.split(f"All Ramsey({s},{t})-graphs", 1)[1]
    counts = {}
    for n, c in re.findall(r"(\d+) vert(?:ex|ices)[^()]*(?:\(gzipped\) )?\( ?(\d+) graphs?\)", block):
        n = int(n)
        if counts and n != max(counts) + 1:
            break
        counts[n] = int(c)
    return counts


def enumerate_graphs(s, t, maxn):
    p = sh([str(src / "ramsey_extend"), str(s), str(t), str(maxn), str(out)], text=True)
    rows = [line.split() for line in p.stdout.split("\n") if line]
    return {int(n): int(c) for n, c, _ in rows}, sum(float(x[2]) for x in rows)


def canon(data):
    return sorted(sh([str(nauty / "labelg"), "-qg"], input=data).stdout.split())


pub34, pub44 = mckay_counts(3, 4), mckay_counts(4, 4)
ours34, _ = enumerate_graphs(3, 4, 9)
check("(3,4): n = 1..8 match McKay, none on 9 vertices",
      max(pub34) == 8 and all(ours34.get(n) == pub34[n] for n in range(1, 9)) and ours34[9] == 0)

t0 = time.time()
ours44, cpu = enumerate_graphs(4, 4, 18)
wall = time.time() - t0
print(f"\n  n   computed      McKay      (enumeration: {cpu:.1f} s CPU, {wall:.1f} s wall)")
for n in range(1, 19):
    print(f"{n:3d} {ours44.get(n, 0):10d} {pub44.get(n, 0):10d}")
print("sum", sum(ours44.values()))
check("(4,4): all 17 published counts match, and none on 18 vertices",
      max(pub44) == 17 and all(ours44[n] == pub44[n] for n in range(1, 18)) and ours44[18] == 0)

for n in (15, 16, 17):
    f = fetch(DATA + f"r44_{n}.g6", ref / f"r44_{n}.g6")
    theirs = canon(f.read_bytes())
    check(f"(4,4,{n}): our graphs and McKay's file are the same {len(theirs)} isomorphism classes",
          canon((out / f"r44_{n}.g6").read_bytes()) == theirs)

for n in (8, 9, 10, 11):
    p = sh([str(src / "geng44"), "-q", str(n)])
    check(f"(4,4,{n}): geng with a PRUNE filter, a second code path, gives the identical set",
          canon(p.stdout) == canon((out / f"r44_{n}.g6").read_bytes()))

# 3. the 17-vertex witness, built from number theory instead of search
squares = {x * x % 17 for x in range(1, 17)}
adj = [[(i - j) % 17 in squares for j in range(17)] for i in range(17)]
bad = sum(
    len({adj[a][b] for a, b in itertools.combinations(four, 2)}) == 1
    for four in itertools.combinations(range(17), 4)
)
bits = [int(adj[i][j]) for j in range(1, 17) for i in range(j)]
bits += [0] * (-len(bits) % 6)
paley = bytes([63 + 17]) + bytes(63 + int("".join(map(str, bits[k:k + 6])), 2) for k in range(0, len(bits), 6))
check(f"Paley(17): 0 monochromatic 4-sets among {len(list(itertools.combinations(range(17), 4)))} "
      "and it is the one graph on 17 vertices",
      bad == 0 and canon(paley + b"\n") == canon((out / "r44_17.g6").read_bytes()))

# 4. calibration of the unfiltered generator against the count of all graphs
oeis_file = fetch("https://oeis.org/search?q=id:A000088&fmt=json", ref / "A000088.json")
oeis = json.loads(oeis_file.read_text())
entry = oeis[0] if isinstance(oeis, list) else oeis["results"][0]
terms = [int(x) for x in entry["data"].split(",")]
allg = []
for n in range(1, 11):
    p = sh([str(nauty / "geng"), "-u", str(n)], text=True)
    allg.append(int(re.search(r">Z (\d+) graphs", p.stderr).group(1)))
check(f"geng, no filter, n = 1..10 equals OEIS A000088 (n = 10: {allg[-1]})", allg == terms[1:11])

# 5. figure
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
fig, ax = plt.subplots()
ns = list(range(1, 18))
ax.plot(ns, [ours44[n] for n in ns], color=GREY, linewidth=1)
ax.scatter(ns, [pub44[n] for n in ns], s=130, facecolors="none", edgecolors=GOLD, linewidths=2,
           label="published (McKay)", zorder=3)
ax.scatter(ns, [ours44[n] for n in ns], s=28, color=NAVY, label="enumerated here", zorder=4)
ax.set_yscale("log")
ax.set_ylim(0.6, 8e6)
ax.set_xlim(0.4, 19.1)
ax.set_xticks(range(1, 19))
for n, shift, align in ((12, (-10, 9), "right"), (13, (10, 9), "left"), (15, (10, 4), "left"),
                        (16, (10, 4), "left"), (17, (0, 13), "center")):
    ax.annotate(f"{ours44[n]:,}", (n, ours44[n]), textcoords="offset points",
                xytext=shift, ha=align, fontsize=11)
ax.scatter([18], [0.75], marker="x", s=70, color=NAVY)
ax.annotate("none on 18", (18, 0.75), textcoords="offset points", xytext=(0, 40), ha="center", fontsize=11)
ax.set_xlabel("number of vertices")
ax.set_ylabel("graphs up to isomorphism")
ax.set_title("Every graph with no 4-clique and no independent 4-set")
ax.legend(frameon=False, loc="upper left")
fig.tight_layout()
fig.savefig(out / "first-light.png")

result.update(computed=ours44, published=pub44, enumeration_cpu_s=round(cpu, 1),
              seconds=round(time.time() - start, 1))
(out / "result.json").write_text(json.dumps(result, indent=1))
print(f"\nwall {result['seconds']} s   VERDICT:", "PASS" if result["pass"] else "FAIL")
sys.exit(0 if result["pass"] else 1)
```

## Output

```text
python 3.12.15 | macOS-26.2-arm64-arm-64bit
Apple clang version 21.0.0 (clang-2100.0.119.1)
nauty2_9_3.tar.gz 5496724 bytes, sha256 9fc4edae04f88a0f5883985be3b39cf7f898fd6cc96e96b9ee25452743cc1b5b
build done at 36.5 s
PASS (3,4): n = 1..8 match McKay, none on 9 vertices

  n   computed      McKay      (enumeration: 40.0 s CPU, 48.2 s wall)
  1          1          1
  2          2          2
  3          4          4
  4          9          9
  5         24         24
  6         84         84
  7        362        362
  8       2079       2079
  9      14701      14701
 10     103706     103706
 11     546356     546356
 12    1449166    1449166
 13    1184231    1184231
 14     130816     130816
 15        640        640
 16          2          2
 17          1          1
 18          0          0
sum 3432184
PASS (4,4): all 17 published counts match, and none on 18 vertices
PASS (4,4,15): our graphs and McKay's file are the same 640 isomorphism classes
PASS (4,4,16): our graphs and McKay's file are the same 2 isomorphism classes
PASS (4,4,17): our graphs and McKay's file are the same 1 isomorphism classes
PASS (4,4,8): geng with a PRUNE filter, a second code path, gives the identical set
PASS (4,4,9): geng with a PRUNE filter, a second code path, gives the identical set
PASS (4,4,10): geng with a PRUNE filter, a second code path, gives the identical set
PASS (4,4,11): geng with a PRUNE filter, a second code path, gives the identical set
PASS Paley(17): 0 monochromatic 4-sets among 2380 and it is the one graph on 17 vertices
PASS geng, no filter, n = 1..10 equals OEIS A000088 (n = 10: 12005168)

wall 99.3 s   VERDICT: PASS
real 129.32
user 92.55
sys 12.46
exit 0
```

## Reading the result

- Reproduced: the 17 counts, exactly. Checked independently: the graphs themselves at n = 15, 16, 17 against McKay's files, the sets at n = 8 to 11 against a second generation method, and the 17-vertex graph against its algebraic construction.
- "No (4,4)-graph on 18 vertices", which together with the 17-vertex graph gives R(4,4) = 18, is computed by an exhaustive search whose completeness is argued above. It is not a machine-checked proof.
- Counts at n = 12 and 13 were compared as numbers only, not graph by graph.

## Checks behind the pack's menu (separate script, same session)

`python-sat 1.9.dev25`, `networkx 3.7`, `drat-trim` compiled from https://github.com/marijnheule/drat-trim at commit `2e3b2dc0ecf938addbd779d42877b6ed69d9a985`. Schur's number S(4) = 44 is the value given in Heule, "Schur Number Five", https://arxiv.org/abs/1711.08076.

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["python-sat==1.9.dev25", "networkx==3.7"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""One real call behind each combinatorics menu item that leans on the bench. Not the first light.

usage: bench_comb.py <bench folder of a finished first-light run (holds src/nauty2_9_3, src/ramsey_extend)>
"""
import itertools
import json
import pathlib
import re
import subprocess
import sys
import time
import urllib.request

import networkx as nx
from pysat.solvers import Solver

first = pathlib.Path(sys.argv[1]).resolve()
nauty = first / "src" / "nauty2_9_3"
out = pathlib.Path("out")
out.mkdir(exist_ok=True)
start = time.time()


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, check=True, **kw)


def get(url, path):
    if not path.exists():
        req = urllib.request.Request(url, headers={"User-Agent": "bench-fetch"})
        with urllib.request.urlopen(req, timeout=300) as r:
            path.write_bytes(r.read())
    return path


# 1. SAT with a certificate checked by an independent program: Schur number S(4) = 44
DRAT = "https://raw.githubusercontent.com/marijnheule/drat-trim/2e3b2dc0ecf938addbd779d42877b6ed69d9a985/drat-trim.c"
src = pathlib.Path("src")
src.mkdir(exist_ok=True)
get(DRAT, src / "drat-trim.c")
sh(["cc", "-O2", "-o", str(src / "drat-trim"), str(src / "drat-trim.c")])
K = 4
for n in (44, 45):
    var = lambda i, c: (i - 1) * K + c + 1
    cls = [[var(i, c) for c in range(K)] for i in range(1, n + 1)]
    for x in range(1, n + 1):
        for y in range(x, n + 1 - x):
            cls += [sorted({-var(x, c), -var(y, c), -var(x + y, c)}) for c in range(K)]
    cls.append([var(1, 0)])
    t = time.time()
    with Solver(name="g4", bootstrap_with=cls, with_proof=True) as s:
        sat = s.solve()
        model, proof = (s.get_model(), None) if sat else (None, s.get_proof())
    print(f"Schur n={n}: {'SAT' if sat else 'UNSAT'} ({n * K} variables, {len(cls)} clauses, {time.time() - t:.1f} s)")
    if sat:
        colour = {i: next(c for c in range(K) if model[var(i, c) - 1] > 0) for i in range(1, n + 1)}
        bad = sum(x + y in colour and colour[x] == colour[y] == colour[x + y]
                  for x, y in itertools.combinations_with_replacement(colour, 2))
        print("  colouring re-checked without the solver, monochromatic x + y = z:", bad)
    else:
        (out / "schur45.cnf").write_text(f"p cnf {n * K} {len(cls)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cls))
        (out / "schur45.drat").write_text("\n".join(proof) + "\n")
        t = time.time()
        r = subprocess.run([str(src / "drat-trim"), str(out / "schur45.cnf"), str(out / "schur45.drat")], capture_output=True, text=True)
        print(f"  proof {(out / 'schur45.drat').stat().st_size / 1e6:.1f} MB; drat-trim:",
              [l for l in r.stdout.splitlines() if l.startswith("s ")], f"({time.time() - t:.1f} s)")

# 2. more Ramsey tables from the same enumerator, against McKay's page
page = get("https://users.cecs.anu.edu.au/~bdm/data/ramsey.html", out / "ramsey.html").read_text(errors="replace")
text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page).replace("&nbsp;", " "))
for s_, t_, top in ((3, 5, 14), (3, 6, 18)):
    block = text.split(f"All Ramsey({s_},{t_})-graphs", 1)[1]
    pub = {}
    for n, c in re.findall(r"(\d+) vert(?:ex|ices)[^()]*(?:\(gzipped\) )?\( ?(\d+) graphs?\)", block):
        if pub and int(n) != max(pub) + 1:
            break
        pub[int(n)] = int(c)
    d = out / f"r{s_}{t_}"
    d.mkdir(exist_ok=True)
    t = time.time()
    p = sh([str(first / "src" / "ramsey_extend"), str(s_), str(t_), str(top), str(d)], text=True)
    mine = {int(a): int(b) for a, b, _ in (l.split() for l in p.stdout.splitlines())}
    print(f"({s_},{t_}): n = 1..{max(pub)} match McKay: {all(mine[n] == pub[n] for n in pub)}; "
          f"none on {max(pub) + 1}: {mine.get(max(pub) + 1) == 0}; total {sum(mine.values())} ({time.time() - t:.1f} s)")


# 3. generator filters against the OEIS
def oeis(a):
    j = json.loads(get(f"https://oeis.org/search?q=id:{a}&fmt=json", out / f"{a}.json").read_text())
    e = j[0] if isinstance(j, list) else j["results"][0]
    return e, [int(v) for v in e["data"].split(",")]


for a, flags, label in (("A001349", ["-c"], "connected graphs"), ("A006785", ["-t"], "triangle-free graphs")):
    entry, terms = oeis(a)
    counts = [int(re.search(r">Z (\d+) graphs", sh([str(nauty / "geng"), "-u", *flags, str(n)], text=True).stderr).group(1))
              for n in range(1, 12)]
    offset = int(entry["offset"].split(",")[0])
    print(f"{a} ({label}): geng n = 1..11 equals the OEIS terms: {counts == terms[1 - offset:12 - offset]}; n = 11: {counts[-1]}")

# 4. networkx on generator output; automorphisms of a named graph
g6 = sh([str(nauty / "geng"), "-q", "-c", "8"]).stdout.split()
planar = sum(nx.check_planarity(nx.from_graph6_bytes(l))[0] for l in g6)
print(f"networkx {nx.__version__}: {planar} of {len(g6)} connected graphs on 8 vertices are planar")
entry, terms = oeis("A003094")
offset = int(entry["offset"].split(",")[0])
print("  OEIS A003094 (connected planar graphs) at n = 8:", terms[8 - offset])
print(f"total {time.time() - start:.1f} s")
```

```text
Downloading networkx (2.0MiB)
Downloading python-sat (2.3MiB)
 Downloaded networkx
 Downloaded python-sat
Installed 3 packages in 20ms
Schur n=44: SAT (176 variables, 1981 clauses, 0.0 s)
  colouring re-checked without the solver, monochromatic x + y = z: 0
Schur n=45: UNSAT (180 variables, 2070 clauses, 24.3 s)
  proof 65.0 MB; drat-trim: ['s VERIFIED'] (26.9 s)
(3,5): n = 1..13 match McKay: True; none on 14: True; total 1029 (0.1 s)
(3,6): n = 1..17 match McKay: True; none on 18: True; total 761692 (16.1 s)
A001349 (connected graphs): geng n = 1..11 equals the OEIS terms: True; n = 11: 1006700565
A006785 (triangle-free graphs): geng n = 1..11 equals the OEIS terms: True; n = 11: 105071
networkx 3.7: 5974 of 11117 connected graphs on 8 vertices are planar
  OEIS A003094 (connected planar graphs) at n = 8: 5974
total 297.6 s
```

Also run on the same build: `countg --a` on the 640 graphs with 15 vertices (508 have a trivial automorphism group), and `geng -u 10 r/4` for r = 0 to 3, whose four counts add to 12005168.

## Wall-clock

129 s (3 minutes, rounded up) for the one command above on the laptop's internal SSD, with empty uv, Python and font caches, while other jobs held the load average between 47 and 60. Of that, about 30 s was getting Python and packages, 37 s from script start to a built nauty, and 48 s the (4,4) enumeration (40 s of CPU). About 60 MB downloaded; the bench folder is about 415 MB afterwards, mostly uv's cache and the generated graph files. No account, key or administrator access.

## Second-agent review, 2026-12-04

Opened McKay's Ramsey Graphs page and read every count under All Ramsey(4,4)-graphs, from 1 vertex (1 graph) to 17 vertices (1 graph), including 12 vertices (1449166 graphs) and 15 vertices (640 graphs). All seventeen counts agree with this receipt and sum to 3432184. The page gives a complete list through 17, rather than an explicit row saying zero on 18; zero on 18 is recorded output of the enumerator. Also opened its (3,4) and (3,6) lists. Opened OEIS A000088 and A006785 using public fetch after the web fetch failed; the displayed sequences contain 12005168 at order 10 and 105071 at order 11 respectively.

Every number in the pack's First light and the page's firstLight block traces to output or the 129.32 s cold timing, rounded up to three minutes. All final criteria (a) to (f) pass numerically. The reviewer first marked this partial because the slow `geng` method was replaced. The lead set it back to pass on 2026-12-04: partial means a criterion set in advance was missed, or was set after the result was seen. Here an exact count has no analysis choice to tune, the first program's counts agreed as far as it got, and it was replaced for speed, not because it gave a wrong answer. The replacement is disclosed above.

All Sources and bench/data URLs were opened. OEIS resolved by curl; NetworkX's root is a meta redirect and its official /en/ destination opened. No dead link was found. uv's exact version and install are absent; supplementary dependency resolution reports three installed packages but records exact versions for only python-sat and networkx, leaving the third unnamed. The supplementary script and the countg/residue-class checks lack complete exact run commands. Counts through 13 from the first attempt are reported in prose rather than retained output. No rerun, install, criterion or script edit was performed; completeness and SAT encoding were read but not formally verified.


## Bench probe

Dated 2026-12-04. These are warm rework probes, not measurements of the first cold result. The original measured cold time and `minutes` are unchanged. Run commands from the bench root, with one shared uv cache at `../shared-uv-cache`, managed Python at `uv-python`, and `MPLCONFIGDIR` / `XDG_CACHE_HOME` at `rework/mpl` / `rework/cache`. uv's version is printed in the output. uv itself is a prerequisite; installing uv is not part of this probe.

The probe calls the supplementary script recorded earlier in full, saved as `src/bench_comb.py`, from `rework/combinatorics/out/`, using the retained first-light nauty build. The resolved package inventory identifies the formerly unnamed third supplementary dependency as `six==1.17.0`. The source hash printed for drat-trim identifies the retained source at the pinned commit stated above. No first-light criterion was changed; the lead's pass outcome is retained.

```sh
uv run --managed-python --script rework/combinatorics/bench_probe.py
```

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["python-sat==1.9.dev25", "networkx==3.7", "matplotlib==3.11.2"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
import hashlib
import importlib.metadata as md
import platform
import subprocess
import sys
from pathlib import Path

import networkx as nx
import pysat
from pysat.solvers import Solver
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt

print("Python", platform.python_version(), flush=True)
subprocess.run(["uv", "--version"], check=True)
for dist in sorted(md.distributions(), key=lambda d: d.metadata["Name"].lower()):
    print("installed", dist.metadata["Name"], dist.version, flush=True)
print("networkx C5 edges", nx.cycle_graph(5).number_of_edges(), flush=True)
with Solver(name="g4", bootstrap_with=[[1], [-1]], with_proof=True) as solver:
    print("PySAT contradictory units SAT", solver.solve(), "proof", solver.get_proof(), flush=True)
out = Path("rework/combinatorics/out")
out.mkdir(parents=True, exist_ok=True)
fig, ax = plt.subplots()
ax.plot([0, 1], [0, 1])
fig.savefig(out / "probe.png")
plt.close(fig)
print("matplotlib PNG bytes", (out / "probe.png").stat().st_size, flush=True)
nauty = Path("cold/combinatorics-20261204-013425/work/first-light/src/nauty2_9_3")
print("nauty source version declarations", [line for line in (nauty / "nauty.h").read_text().splitlines() if line.startswith('#define NAUTYVERSION ')], flush=True)
for name in ("geng", "labelg", "countg"):
    binary = nauty / name
    print(name, "sha256", hashlib.sha256(binary.read_bytes()).hexdigest(), flush=True)
    p = subprocess.run([str(binary), "-help"], capture_output=True, text=True, check=True, timeout=15)
    print("\n".join((p.stdout + p.stderr).splitlines()[:4]), flush=True)
graphs = subprocess.run([str(nauty / "geng"), "-q", "3"], capture_output=True, check=True).stdout
canonical = subprocess.run([str(nauty / "labelg"), "-qg"], input=graphs, capture_output=True, check=True).stdout
print("geng/labelg graphs on 3 vertices", len(canonical.splitlines()), flush=True)
p = subprocess.run([str(nauty / "countg"), "--a"], input=graphs, capture_output=True, check=True)
print(p.stdout.decode().strip(), p.stderr.decode().strip(), flush=True)
drat = Path("dev/comb/src/drat-trim")
print("drat-trim source sha256", hashlib.sha256(drat.with_suffix(".c").read_bytes()).hexdigest(), flush=True)
cnf, proof = out / "units.cnf", out / "units.drat"
cnf.write_text("p cnf 1 2\n1 0\n-1 0\n")
proof.write_text("0\n")
p = subprocess.run([str(drat), str(cnf), str(proof)], capture_output=True, text=True, check=True, timeout=60)
print(p.stdout.strip(), flush=True)
print("COMMAND: python src/bench_comb.py cold/combinatorics-20261204-013425/work/first-light", flush=True)
subprocess.run([sys.executable, str(Path("src/bench_comb.py").resolve()), str(nauty.parent.parent.resolve())], cwd=out, check=True, timeout=540)
```

```text
Installed 14 packages in 280ms
Python 3.12.15
uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
installed contourpy 1.4.0
installed cycler 0.12.1
installed fonttools 4.69.1
installed kiwisolver 1.5.1
installed matplotlib 3.11.2
installed networkx 3.7
installed numpy 2.5.5
installed packaging 26.4
installed pillow 13.0.0
installed pyparsing 3.3.3
installed python-dateutil 4.0.0
installed python-sat 1.9.dev25
installed six 1.17.0
installed tzdata 2026.6
networkx C5 edges 5
PySAT contradictory units SAT False proof []
matplotlib PNG bytes 17771
nauty source version declarations ['#define NAUTYVERSION "2.9.3 (16 bits)"', '#define NAUTYVERSION "2.9.3 (32 bits)"', '#define NAUTYVERSION "2.9.3 (64 bits)"', '#define NAUTYVERSION "2.9.3 (128 bits)"']
geng sha256 8fe125aad10619ed9f17c50e710bb24531eaa9553135d0106c02d15ebd76f503

Usage: geng [-cCmtfkbd#D#] [-kTSPF] [-uygsnh] [-lvq] 
              [-x#X#] n [mine[:maxe]] [res/mod] [file]

labelg sha256 04da5c66ff4a5d27aaa486123e40ade394a789dcc1f6d917afa79b3c1b808a3e

Usage: labelg [-q] [-sgz | -C#W#] [-fxxx] [-S|-t] 
                          [-i# -I#:# -K#] [infile [outfile]]

countg sha256 9a2dfb887cc681ab0e37f185e3c484442bdf740cbcfd0195c2fc3075f63853ff

Usage: [pickg|countg] [-fp#:#q -V -X] [--keys] [-constraints -v] [ifile [ofile]]

 countg : Count graphs according to their properties.
geng/labelg graphs on 3 vertices 4
2 graphs : groupsize=2
          2 graphs : groupsize=6
 4 graphs altogether; cpu=0.00 sec >A cold/combinatorics-20261204-013425/work/first-light/src/nauty2_9_3/countg --a
drat-trim source sha256 d834b649f437e091597f5347f259b9f681087f89ca0844d0cee250a1a1a0c2ee
c parsing input formula with 1 variables and 2 clauses

c finished parsing

c found complementary unit clauses: -1

s VERIFIED

c verification time: 0.026 seconds
COMMAND: python src/bench_comb.py cold/combinatorics-20261204-013425/work/first-light
Schur n=44: SAT (176 variables, 1981 clauses, 0.0 s)
  colouring re-checked without the solver, monochromatic x + y = z: 0
Schur n=45: UNSAT (180 variables, 2070 clauses, 18.0 s)
  proof 65.0 MB; drat-trim: ['s VERIFIED'] (22.0 s)
(3,5): n = 1..13 match McKay: True; none on 14: True; total 1029 (0.0 s)
(3,6): n = 1..17 match McKay: True; none on 18: True; total 761692 (15.1 s)
A001349 (connected graphs): geng n = 1..11 equals the OEIS terms: True; n = 11: 1006700565
A006785 (triangle-free graphs): geng n = 1..11 equals the OEIS terms: True; n = 11: 105071
networkx 3.7: 5974 of 11117 connected graphs on 8 vertices are planar
  OEIS A003094 (connected planar graphs) at n = 8: 5974
total 270.9 s
```

### Supplementary verification commands, 2026-12-04

```sh
uv run --managed-python --script rework/combinatorics/menu_checks.py
```

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = []
# ///
import re
import subprocess
from pathlib import Path

first=Path("cold/combinatorics-20261204-013425/work/first-light")
nauty=first / "src/nauty2_9_3"
print("COMMAND: countg --a on the retained 15-vertex graph file",flush=True)
p=subprocess.run([str(nauty/"countg"),"--a",str(first/"out/r44_15.g6")],capture_output=True,text=True,check=True,timeout=60)
print(p.stdout+p.stderr,flush=True)
counts=[]
for residue in range(4):
    print(f"COMMAND: geng -u 10 {residue}/4",flush=True)
    p=subprocess.run([str(nauty/"geng"),"-u","10",f"{residue}/4"],capture_output=True,text=True,check=True,timeout=60)
    print(p.stdout+p.stderr,flush=True)
    counts.append(int(re.search(r">Z (\d+) graphs",p.stderr).group(1)))
p=subprocess.run([str(nauty/"geng"),"-u","10"],capture_output=True,text=True,check=True,timeout=60)
print("COMMAND: geng -u 10",p.stdout+p.stderr,flush=True)
total=int(re.search(r">Z (\d+) graphs",p.stderr).group(1))
print("residue sum",sum(counts),"unsplit",total,"equal",sum(counts)==total,flush=True)
```

```text
COMMAND: countg --a on the retained 15-vertex graph file
        508 graphs : groupsize=1
        106 graphs : groupsize=2
          2 graphs : groupsize=3
         12 graphs : groupsize=4
          6 graphs : groupsize=6
          4 graphs : groupsize=12
          2 graphs : groupsize=24
 640 graphs altogether; cpu=0.00 sec
>A cold/combinatorics-20261204-013425/work/first-light/src/nauty2_9_3/countg --a cold/combinatorics-20261204-013425/work/first-light/out/r44_15.g6

COMMAND: geng -u 10 0/4
>A cold/combinatorics-20261204-013425/work/first-light/src/nauty2_9_3/geng -X0x200d0D9 n=10 e=0-45 class=0/4
>Z 3003652 graphs generated in 0.57 sec

COMMAND: geng -u 10 1/4
>A cold/combinatorics-20261204-013425/work/first-light/src/nauty2_9_3/geng -X0x200d0D9 n=10 e=0-45 class=1/4
>Z 2790736 graphs generated in 0.55 sec

COMMAND: geng -u 10 2/4
>A cold/combinatorics-20261204-013425/work/first-light/src/nauty2_9_3/geng -X0x200d0D9 n=10 e=0-45 class=2/4
>Z 3092500 graphs generated in 0.61 sec

COMMAND: geng -u 10 3/4
>A cold/combinatorics-20261204-013425/work/first-light/src/nauty2_9_3/geng -X0x200d0D9 n=10 e=0-45 class=3/4
>Z 3118280 graphs generated in 0.60 sec

COMMAND: geng -u 10 >A cold/combinatorics-20261204-013425/work/first-light/src/nauty2_9_3/geng -d0D9 n=10 e=0-45
>Z 12005168 graphs generated in 2.36 sec

residue sum 12005168 unsplit 12005168 equal True
```
