# Computational and quantitative archaeology: Cibola network receipt



## Published result

Peeples MA, Brughmans T. Online Companion to *Network Science in Archaeology*, chapter "Exploratory Network Analysis": https://book.archnetworks.net/exploratory . The book is Brughmans T, Peeples MA. 2023, Cambridge University Press, https://doi.org/10.1017/9781009170659 .

The chapter prints R (igraph and sna) results for the Cibola ceramic technological similarity network. This run compares against the rendered chapter in the companion repository, https://github.com/mpeeples2008/ArchNetSci , pinned at commit `d06f2a1c876a2aa72ca7e81623b6dc37214d10e7`: https://raw.githubusercontent.com/mpeeples2008/ArchNetSci/d06f2a1c876a2aa72ca7e81623b6dc37214d10e7/_book/Exploratory.html . The script checks that every published string it compares against is present in the file it downloads. The repository is licensed CC BY-NC-ND 4.0; keep the downloaded files local.

Headline value: betweenness centralization **0.3064557**.

## Pass criterion, fixed before the first run

Integer quantities exact; all 31 node degrees exact; all 31 betweenness values and every other compared decimal equal to the printed value within one unit in the last printed digit.

## How to rerun

In an empty bench folder, save the script below as `work/first-light/first_light.py`. With `uv` (0.13.1 used here) installed:

```sh
export UV_CACHE_DIR="$PWD/env/uv-cache" UV_PYTHON_INSTALL_DIR="$PWD/env/uv-python" MPLCONFIGDIR="$PWD/env/mpl" XDG_CACHE_HOME="$PWD/env/cache"
uv run --managed-python --script work/first-light/first_light.py
```

The script header pins Python 3.12 and the direct packages. No R code is run. No account, key or administrator access is needed.

## Packages as resolved

```text
certifi==2026.11.20
charset-normalizer==3.5.3
contourpy==1.4.0
cycler==0.12.1
fonttools==4.69.1
idna==3.21
kiwisolver==1.5.1
matplotlib==3.11.2
networkx==3.7
numpy==2.5.5
packaging==26.4
pandas==3.1.2
pillow==13.0.0
pyparsing==3.3.3
python-dateutil==4.0.0
requests==2.34.2
scipy==1.18.1
tzdata==2026.6
urllib3==2.8.0
```

## Wall-clock time

- Empty folder to result (Python download, package install, data download, computation, figure): **149 seconds**.
- Same script again with the environment in place and an empty data folder: 3 seconds. The difference is install time.

One Mac, other work running at the same time.

## Script

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "numpy==2.5.5",
#     "pandas==3.1.2",
#     "matplotlib==3.11.2",
#     "requests==2.34.2",
#     "networkx==3.7",
#     "scipy==1.18.1",
# ]
# ///
"""First light, computational: re-derive a textbook archaeological network in a second code path.

Published target: Peeples and Brughmans, Online Companion to Network Science in
Archaeology (companion to Brughmans and Peeples 2023, Cambridge University Press),
chapter "Exploratory Network Analysis", printed R / igraph / sna output for the Cibola
ceramic technological similarity network. https://github.com/mpeeples2008/ArchNetSci
(pinned commit below). The values are copied from that rendered chapter, and the script
checks that each printed string is present in the file it downloads.

This is an independent implementation in Python (numpy and networkx) from the CSV data.
No R code is run.

Pass criterion, fixed before the first run:
  integer quantities exact; the 31 node degrees exact; the 31 betweenness values and all
  other decimals equal to the printed values within one unit in the last printed digit.

Run from the bench root:  uv run --script work/first-light/first_light.py
"""

import hashlib
import html
import io
import itertools
import pathlib
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
import requests

COMMIT = "d06f2a1c876a2aa72ca7e81623b6dc37214d10e7"
RAW = f"https://raw.githubusercontent.com/mpeeples2008/ArchNetSci/{COMMIT}"
FILES = ["data/Cibola_adj.csv", "data/Cibola_edgelist.csv", "data/Cibola_clust.csv",
         "data/Cibola_attr.csv", "_book/Exploratory.html"]
HERE = pathlib.Path(__file__).resolve().parent
DATA = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "data"
OUT = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "first-light.png"
DATA.mkdir(parents=True, exist_ok=True)

blob = {}
for f in FILES:
    p = DATA / pathlib.Path(f).name
    if not p.exists():
        r = requests.get(f"{RAW}/{f}", timeout=120)
        r.raise_for_status()
        p.write_bytes(r.content)
    blob[p.name] = p.read_bytes()
    print(f"{p.name:22s} {len(blob[p.name]):7d} bytes  sha256 {hashlib.sha256(blob[p.name]).hexdigest()[:16]}")

page = html.unescape(re.sub(r"<[^>]+>", "", blob["Exploratory.html"].decode("utf8")))
printed = page.split()

# ---- published values, as printed in the chapter -------------------------------------
DEGREE = "11 8 1 11 13 11 6 13 14 18 11 12 13 11 12 12 13 14 11 5 10 12 13 13 9 14 13 14 6 0 10"
BETWEEN = ("1.1250000 0.0000000 0.0000000 8.8253059 8.0328650 3.2862641 0.2500000 58.7048084 "
           "15.6031093 142.3305364 1.1250000 9.0503059 11.9501530 6.2604913 1.2590038 12.8566507 "
           "8.0328650 41.0052110 0.5722222 2.7950980 0.2844828 9.0503059 15.3558646 8.0328650 "
           "0.0000000 16.0653473 11.9501530 17.0225282 0.0000000 0.0000000 2.1735632")
SCALARS = {
    "degree centralization": "0.2408602",
    "degree theoretical max": "930",
    "betweenness centralization": "0.3064557",
    "betweenness theoretical max": "13050",
    "density, isolate dropped": "0.383908",
    "modularity of subregions": "0.1325612",
    "BR centralization (sna)": "0.1082207",
}
VECTORS5 = {
    "eigenvector": "0.46230981 0.54637071 0.07114132 0.53026366 0.85007181",
    "closeness": "0.01470588 0.01470588 0.01315789 0.01886792 0.02000000",
    "Brainerd-Robinson strength": "16.00848 15.87024 14.77997 17.30358 17.09394",
}
TRIADS = {"003 (empty)": "1033", "102 (one tie)": "2551", "201 (open)": "441", "300 (closed)": "470"}
missing = [v for v in (DEGREE + " " + BETWEEN + " " + " ".join(SCALARS.values()) + " "
           + " ".join(VECTORS5.values()) + " " + " ".join(TRIADS.values())).split() if v not in printed]
assert not missing, f"not found in the rendered chapter: {missing[:5]}"
print("every published string found in the rendered chapter")

# ---- independent computation ---------------------------------------------------------
adj = pd.read_csv(io.BytesIO(blob["Cibola_adj.csv"]), index_col=0)
sites = list(adj.index)
A = adj.to_numpy()
assert (A == A.T).all() and set(np.unique(A)) <= {0, 1} and (np.diag(A) == 0).all()
G = nx.from_pandas_adjacency(adj)
edges = pd.read_csv(io.BytesIO(blob["Cibola_edgelist.csv"]))
H = nx.from_pandas_edgelist(edges, "FROM", "TO")
n, m = G.number_of_nodes(), G.number_of_edges()
isolates = list(nx.isolates(G))
same = {frozenset(e) for e in G.edges()} == {frozenset(e) for e in H.edges()}
print(f"adjacency matrix: {n} sites, {m} ties, isolates {isolates}")
print(f"edge list: {H.number_of_nodes()} sites, {H.number_of_edges()} ties; same ties as matrix: {same}")

deg = np.array([G.degree(s) for s in sites])
bc = nx.betweenness_centrality(G, normalized=False)
bc = np.array([bc[s] for s in sites])
deg_max = n * (n - 1)                      # igraph centr_degree default allows loops
bet_max = (n - 1) ** 2 * (n - 2) / 2
ev = nx.eigenvector_centrality_numpy(G.subgraph(max(nx.connected_components(G), key=len)))
ev = np.array([abs(ev.get(s, 0.0)) for s in sites])
ev = ev / ev.max()
dist = dict(nx.all_pairs_shortest_path_length(G))
close = np.array([1 / sum(dist[s].values()) if len(dist[s]) > 1 else np.nan for s in sites])

attr = pd.read_csv(io.BytesIO(blob["Cibola_attr.csv"]))
reg_col = "Region"
name_col = attr.columns[0]
# igraph assigns the membership vector by position, so the attribute table must be in matrix order
print("attribute table in matrix order:", list(attr[name_col]) == sites)
groups = [set(np.array(sites)[(attr[reg_col] == g).to_numpy()]) for g in attr[reg_col].unique()]
mod = nx.community.modularity(G, groups)

clust = pd.read_csv(io.BytesIO(blob["Cibola_clust.csv"]), index_col=0)
P = clust.to_numpy(float)
P = P / P.sum(axis=1, keepdims=True)
S = 1 - 0.5 * np.abs(P[:, None, :] - P[None, :, :]).sum(axis=2)    # Brainerd-Robinson on 0..1
strength = S.sum(axis=1) - 1
br_central = (strength.max() - strength).sum() / ((len(S) - 1) * (len(S) - 2))

census = [0, 0, 0, 0]
for trio in itertools.combinations(range(n), 3):
    census[int(A[trio[0], trio[1]] + A[trio[0], trio[2]] + A[trio[1], trio[2]])] += 1

mine = {
    "degree centralization": (deg.max() - deg).sum() / deg_max,
    "degree theoretical max": deg_max,
    "betweenness centralization": (bc.max() - bc).sum() / bet_max,
    "betweenness theoretical max": bet_max,
    "density, isolate dropped": nx.density(H),
    "modularity of subregions": mod,
    "BR centralization (sna)": br_central,
}
mine5 = {"eigenvector": ev[:5], "closeness": close[:5], "Brainerd-Robinson strength": strength[:5]}


def unit(s):
    return 10.0 ** -(len(s.split(".")[1])) if "." in s else 0.0


ok = True


def report(label, got, want):
    global ok
    got, want = np.atleast_1d(got).astype(float), want.split()
    diffs = [abs(g - float(w)) for g, w in zip(got, want)]
    good = len(got) == len(want) and all(d <= max(unit(w), 1e-9) for d, w in zip(diffs, want))
    ok &= good
    shown = f"{got[0]:.7g}" if len(got) == 1 else f"{len(got)} values"
    pub = want[0] if len(want) == 1 else f"{len(want)} values"
    print(f"{label:30s} {shown:>12s} {pub:>12s}  max diff {max(diffs):.1e}  {'ok' if good else 'DIFFERS'}")


print(f"\n{'quantity':30s} {'computed':>12s} {'published':>12s}")
report("degree, all sites", deg, DEGREE)
report("betweenness, all sites", bc, BETWEEN)
for k, v in SCALARS.items():
    report(k, mine[k], v)
for k, v in VECTORS5.items():
    report(k, mine5[k], v)
for (k, v), got in zip(TRIADS.items(), census):
    report("triads " + k, got, v)
print("VERDICT", "PASS" if ok else "FAIL")

# ---- not in the criterion: choices that change the number ------------------------------
print(f"\ndensity with the isolate kept ({n} sites): {nx.density(G):.6f}; dropped ({H.number_of_nodes()}): {nx.density(H):.6f}")
print(f"degree centralization over (n-1)(n-2) = {(n-1)*(n-2)}: {(deg.max()-deg).sum()/((n-1)*(n-2)):.7f}"
      f"  vs over n(n-1) = {deg_max}: {mine['degree centralization']:.7f}")
iu = np.triu_indices(len(S), 1)
print("\nBrainerd-Robinson threshold sweep (tie if similarity >= t), 31 sites")
print("    t   ties  density  isolates  rank corr. of degree with the published binary network")
for t in (0.55, 0.60, 0.65, 0.70, 0.75):
    B = (S >= t).astype(int)
    np.fill_diagonal(B, 0)
    d = pd.Series(B.sum(axis=1), index=clust.index)
    r = d.reindex(sites).rank().corr(pd.Series(deg, index=sites).rank())
    print(f"  {t:.2f}  {B[iu].sum():4d}   {B[iu].mean():.3f}   {(d == 0).sum():5d}     {r:.2f}")
assert list(clust.index) == sites
differ = int(((S >= 0.65).astype(int) - np.eye(len(S), dtype=int) != A)[iu].sum())
print(f"pairs on which BR >= 0.65 and the published adjacency matrix disagree: {differ} of {len(iu[0])}")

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
want = np.array(BETWEEN.split(), float)
order = np.argsort(-want)
x = np.arange(n)
fig, ax = plt.subplots()
ax.vlines(x, 0, bc[order], color=GREY, lw=1)
ax.plot(x, bc[order], "o", color=NAVY, ms=6, label="computed in Python (networkx)", ls="none")
ax.plot(x, want[order], "o", mfc="none", mec=GOLD, mew=2, ms=12, ls="none",
        label="published (R / igraph, Online Companion)")
for i in range(3):
    ax.annotate(sites[order[i]], (x[i], bc[order[i]]), (x[i] + 1.1, bc[order[i]] - 1), fontsize=10.5)
ax.set_xlim(-0.8, n - 0.2)
ax.set_xticks([])
ax.set_xlabel(f"the {n} Cibola settlements, ordered by published betweenness")
ax.set_ylabel("betweenness centrality (unnormalised)")
ax.set_title("Cibola ceramic similarity network: betweenness re-derived in a second code path")
ax.legend(frameon=False, loc="upper right", fontsize=11)
fig.tight_layout()
fig.savefig(OUT)
print("figure written", OUT.name)
```

## Output

```text
Cibola_adj.csv            2793 bytes  sha256 1f65a8679a5213af
Cibola_edgelist.csv       4007 bytes  sha256 0179db63aa42df8e
Cibola_clust.csv          1146 bytes  sha256 1f3751ac933fcdf4
Cibola_attr.csv           1734 bytes  sha256 602053e0422e5606
Exploratory.html        130312 bytes  sha256 233b08019e3a586c
every published string found in the rendered chapter
adjacency matrix: 31 sites, 167 ties, isolates ['WS Ranch']
edge list: 30 sites, 167 ties; same ties as matrix: True
attribute table in matrix order: True

quantity                           computed    published
degree, all sites                 31 values    31 values  max diff 0.0e+00  ok
betweenness, all sites            31 values    31 values  max diff 4.2e-08  ok
degree centralization             0.2408602    0.2408602  max diff 1.5e-08  ok
degree theoretical max                  930          930  max diff 0.0e+00  ok
betweenness centralization        0.3064557    0.3064557  max diff 2.0e-08  ok
betweenness theoretical max           13050        13050  max diff 0.0e+00  ok
density, isolate dropped           0.383908     0.383908  max diff 4.6e-08  ok
modularity of subregions          0.1325612    0.1325612  max diff 2.5e-08  ok
BR centralization (sna)           0.1082207    0.1082207  max diff 5.3e-09  ok
eigenvector                        5 values     5 values  max diff 4.9e-09  ok
closeness                          5 values     5 values  max diff 4.7e-09  ok
Brainerd-Robinson strength         5 values     5 values  max diff 4.9e-06  ok
triads 003 (empty)                     1033         1033  max diff 0.0e+00  ok
triads 102 (one tie)                   2551         2551  max diff 0.0e+00  ok
triads 201 (open)                       441          441  max diff 0.0e+00  ok
triads 300 (closed)                     470          470  max diff 0.0e+00  ok
VERDICT PASS

density with the isolate kept (31 sites): 0.359140; dropped (30): 0.383908
degree centralization over (n-1)(n-2) = 870: 0.2574713  vs over n(n-1) = 930: 0.2408602

Brainerd-Robinson threshold sweep (tie if similarity >= t), 31 sites
    t   ties  density  isolates  rank corr. of degree with the published binary network
  0.55   247   0.531       0     0.56
  0.60   208   0.447       0     0.87
  0.65   167   0.359       1     1.00
  0.70   133   0.286       2     0.64
  0.75    85   0.183       4     0.47
pairs on which BR >= 0.65 and the published adjacency matrix disagree: 0 of 465
figure written first-light.png
```

## Verdict

**Pass.** 31 sites and 167 ties; all 31 degrees exact; all 31 betweenness values within 4.2e-08 of the printed values; betweenness centralization 0.3064557; degree centralization 0.2408602; modularity of the subregion partition 0.1325612; triad census 1033, 2551, 441, 470. The warm rerun printed identical output.

What this does and does not show: a second implementation in Python reproduces the companion's printed numbers from the same files. It does not test whether ceramic similarity means contact between settlements, and it does not test the chronology or the sampling behind the counts.

Review note: the official chapter and the commit-pinned rendered copy were opened, including the betweenness centralization output 0.3064557 in section 4.3.2. No scientific analysis was rerun during review or rework. The recorded 149 seconds is displayed as 3 minutes rounded up. The point-pattern menu demonstration below uses a periodic unit square, not an arbitrary archaeological study window; an edge-correction method for a real window is additional work, not validated here.

## Menu dry runs, not part of the criterion

Run once with `uv run --managed-python --script menu_checks.py work/first-light/data/Cibola_clust.csv`. The point pattern is synthetic; no site locations are used.

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "numpy==2.5.5",
#     "pandas==3.1.2",
#     "networkx==3.7",
#     "scipy==1.18.1",
# ]
# ///
"""Dry runs behind three menu asks in the computational pack. Not part of the pass criterion.

usage: uv run --script menu_checks.py <path to Cibola_clust.csv>
"""
import sys

import networkx as nx
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

# 1. neutral drift (Wright-Fisher, infinite variants) against homogeneity theory
rng = np.random.default_rng(1)
N, mu = 100, 0.01
pop = np.zeros(N, dtype=np.int64)
nxt, F = 1, []
for g in range(60000):
    pop = pop[rng.integers(0, N, N)]
    new = rng.random(N) < mu
    k = int(new.sum())
    pop[new] = np.arange(nxt, nxt + k)
    nxt += k
    if g > 5000 and g % 10 == 0:
        _, c = np.unique(pop, return_counts=True)
        F.append(((c / N) ** 2).sum())
theta = 2 * N * mu
print(f"neutral model homogeneity: simulated {np.mean(F):.4f}; 1/(theta+1), theta=2N*mu: {1 / (theta + 1):.4f}")

# 2. sampling uncertainty on the Cibola network: multinomial resampling of the ceramic counts
clust = pd.read_csv(sys.argv[1], index_col=0)
C = clust.to_numpy(float)
totals = C.sum(1).astype(int)
P = C / totals[:, None]
rng = np.random.default_rng(1)
tops = {}
for i in range(1000):
    R = np.array([rng.multinomial(n, p) for n, p in zip(totals, P)]) / totals[:, None]
    S = 1 - 0.5 * np.abs(R[:, None, :] - R[None, :, :]).sum(2)
    A = (S >= 0.65).astype(int)
    np.fill_diagonal(A, 0)
    b = nx.betweenness_centrality(nx.from_numpy_array(A), normalized=False)
    top = clust.index[max(b, key=b.get)]
    tops[top] = tops.get(top, 0) + 1
print("ceramic totals per site: min", totals.min(), "median", int(np.median(totals)), "max", totals.max())
print("highest-betweenness site across 1000 resamples:", sorted(tops.items(), key=lambda t: -t[1])[:5])

# 3. point pattern: Ripley's L with a simulation envelope, on synthetic clustered points
rng = np.random.default_rng(2)
parents = rng.random((12, 2))
pts = (parents[rng.integers(0, 12, 150)] + rng.normal(0, 0.03, (150, 2))) % 1.0


def L(p, r):
    tree = cKDTree(p, boxsize=1.0)
    n = len(p)
    k = (tree.count_neighbors(tree, r) - n) / (n * (n - 1))
    return np.sqrt(k / np.pi)


r = np.array([0.02, 0.05, 0.10])
env = np.array([L(rng.random((150, 2)), r) for _ in range(999)])
print("synthetic points, L(r) at r =", r.tolist(), "observed", L(pts, r).round(3).tolist(),
      "| random-pattern envelope maximum", env.max(0).round(3).tolist())
```

```text
neutral model homogeneity: simulated 0.3386; 1/(theta+1), theta=2N*mu: 0.3333
ceramic totals per site: min 7 median 77 max 129
highest-betweenness site across 1000 resamples: [('Hinkson', 728), ('Garcia Ranch', 131), ('Mineral Creek Pueblo', 31), ('Heshotauthla', 30), ('Platt Ranch', 22)]
synthetic points, L(r) at r = [0.02, 0.05, 0.1] observed [0.055, 0.121, 0.182] | random-pattern envelope maximum [0.028, 0.059, 0.109]
```

## Care

`Cibola_attr.csv` carries site coordinates. The script reads only the site names and region column from it and prints no coordinates. Do not map, print or send them.


## Bench probe

2026-12-04, macOS arm64. This shared probe pins the union of the four benches; the argument selects the tools called for this subfield. Each listed Python package was imported and called. Requests constructs a prepared request offline; this does not claim to test any remote service. uv was versioned and used to locate the managed interpreter. No administrator access was required.

Save the following as `bench_probe.py` at the bench root. Command as run, with paths relative to that root:

```sh
env UV_CACHE_DIR="$PWD/rework/env/uv-cache" UV_PYTHON_INSTALL_DIR="$PWD/rework/env/uv-python" MPLCONFIGDIR="$PWD/rework/env/mpl" XDG_CACHE_HOME="$PWD/rework/env/cache" PROJ_USER_WRITABLE_DIRECTORY="$PWD/rework/env/proj" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --managed-python --script bench_probe.py computational > rework-computational.out 2> rework-computational.err
```

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#   "numpy==2.5.5", "pandas==3.1.2", "matplotlib==3.11.2",
#   "requests==2.34.2", "openpyxl==3.1.5", "pillow==13.0.0",
#   "pypdf==7.2.0", "shapely==2.2.0", "pyproj==3.8.0",
#   "networkx==3.7", "scipy==1.18.1", "zstandard==0.25.0",
# ]
# ///
"""Offline calls for the four archaeology benches; run from the bench root."""
import importlib
import importlib.metadata
import io
import pathlib
import platform
import subprocess
import sys

TOOLS = {
    "maritime": ["numpy", "pandas", "openpyxl", "matplotlib", "requests", "pillow", "pypdf"],
    "heritage": ["requests", "pandas", "numpy", "shapely", "pyproj", "openpyxl", "matplotlib"],
    "computational": ["networkx", "numpy", "scipy", "pandas", "matplotlib", "requests"],
    "collections": ["pandas", "requests", "numpy", "matplotlib", "zstandard"],
}
slug = sys.argv[1]
tools = TOOLS[slug]
dest = pathlib.Path("rework") / slug
dest.mkdir(parents=True, exist_ok=True)
print(f"bench {slug}; Python {platform.python_version()}; {platform.system()} {platform.machine()}")
for name in tools:
    module = importlib.import_module("PIL" if name == "pillow" else name)
    version = importlib.metadata.version(name)
    if name == "numpy":
        result = f"dot={int(module.dot([1, 2], [3, 4]))}"
    elif name == "pandas":
        frame = module.read_csv(io.StringIO("group,value\na,2\na,3\n"))
        result = f"grouped sum={int(frame.groupby('group').value.sum().loc['a'])}"
    elif name == "openpyxl":
        book = module.Workbook()
        book.active["A1"] = 42
        stream = io.BytesIO()
        book.save(stream)
        stream.seek(0)
        loaded = module.load_workbook(stream, read_only=True)
        result = f"xlsx roundtrip={loaded.active['A1'].value}"
        loaded.close()
        book.close()
    elif name == "matplotlib":
        module.use("Agg")
        pyplot = importlib.import_module("matplotlib.pyplot")
        fig, ax = pyplot.subplots(figsize=(2, 1), dpi=100)
        ax.plot([0, 1], [0, 1])
        path = dest / "probe.png"
        fig.savefig(path)
        pyplot.close(fig)
        result = f"saved PNG signature={path.read_bytes()[:8].hex()}"
    elif name == "requests":
        request = module.Request("GET", "https://example.org/", params={"probe": 1}).prepare()
        result = f"prepared {request.method} {request.url}"
    elif name == "pillow":
        image = importlib.import_module("PIL.Image")
        stream = io.BytesIO()
        image.new("RGB", (2, 3), "white").save(stream, format="PNG")
        stream.seek(0)
        with image.open(stream) as loaded:
            result = f"PNG roundtrip={loaded.size[0]}x{loaded.size[1]}"
    elif name == "pypdf":
        writer = module.PdfWriter()
        writer.add_blank_page(width=72, height=72)
        stream = io.BytesIO()
        writer.write(stream)
        stream.seek(0)
        reader = module.PdfReader(stream)
        result = f"PDF roundtrip pages={len(reader.pages)} width={int(reader.pages[0].mediabox.width)}"
    elif name == "shapely":
        geometry = importlib.import_module("shapely.geometry")
        result = f"point in polygon={geometry.box(0, 0, 1, 1).contains(geometry.Point(0.5, 0.5))}"
    elif name == "pyproj":
        x, y = module.Transformer.from_crs(4326, 3857, always_xy=True).transform(0, 0)
        result = f"EPSG:4326 to EPSG:3857 origin=({x:.1f}, {y:.1f})"
    elif name == "networkx":
        graph = module.path_graph(3)
        result = f"path midpoint betweenness={module.betweenness_centrality(graph)[1]:.1f}"
    elif name == "scipy":
        spatial = importlib.import_module("scipy.spatial")
        distance, index = spatial.cKDTree([[0, 0], [2, 0]]).query([0.5, 0])
        result = f"nearest distance={distance:.1f} index={index}"
    elif name == "zstandard":
        raw = b"archaeology bench"
        encoded = module.ZstdCompressor().compress(raw)
        result = f"zstd roundtrip={module.ZstdDecompressor().decompress(encoded) == raw}"
    else:
        raise AssertionError(name)
    print(f"{name}=={version}: {result}")
print(subprocess.check_output(["uv", "--version"], text=True).strip())
command = ["uv", "python", "find", "--managed-python", "3.12"]
found = subprocess.check_output(command, text=True).strip()
print(f"uv real call: managed Python found={pathlib.Path(found).is_file()}")
print("PROBE PASS")
```

Standard output:

```text
bench computational; Python 3.12.15; Darwin arm64
networkx==3.7: path midpoint betweenness=1.0
numpy==2.5.5: dot=11
scipy==1.18.1: nearest distance=0.5 index=0
pandas==3.1.2: grouped sum=5
matplotlib==3.11.2: saved PNG signature=89504e470d0a1a0a
requests==2.34.2: prepared GET https://example.org/?probe=1
uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
uv real call: managed Python found=True
PROBE PASS
```

The original first-light scripts, criteria and output above are unchanged. This probe closes installation/import/call evidence for the tools it prints; it does not rerun the scientific result or change its outcome.

## Rework evidence, 2026-12-04

Save the following as `evidence_checks.py` at the bench root. Commands as run:

```sh
env UV_CACHE_DIR="$PWD/rework/env/uv-cache" UV_PYTHON_INSTALL_DIR="$PWD/rework/env/uv-python" MPLCONFIGDIR="$PWD/rework/env/mpl" XDG_CACHE_HOME="$PWD/rework/env/cache" uv run --managed-python --script evidence_checks.py timings > rework-timings-evidence.out 2> rework-timings-evidence.err
```

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = ["pillow==13.0.0"]
# ///
"""Read retained provenance, timing and the one saved API response; no network."""
import datetime
import hashlib
import json
import math
import pathlib
import sys

from PIL import Image

job = sys.argv[1]
if job == "heritage":
    paths = [
        "prior/work/heritage/code/first_light.py",
        "prior/work/heritage/run.log",
        "prior/heritage.json",
        "src/heritage/first_light.py",
        "logs/heritage.out",
    ]
    for name in paths:
        path = pathlib.Path(name)
        blob = path.read_bytes()
        stamp = datetime.datetime.fromtimestamp(path.stat().st_mtime, datetime.timezone.utc)
        print(f"{name}: mtime={stamp.isoformat()} sha256={hashlib.sha256(blob).hexdigest()}")
        if path.suffix == ".py":
            for i, line in enumerate(blob.decode().splitlines(), 1):
                if "CUTOFF =" in line or "keep = df[" in line or "tree.query_nearest" in line:
                    print(f"  {i}: {line.strip()}")
        elif name.endswith(("run.log", "heritage.out")):
            print("  " + blob.decode().splitlines()[0])
    print("Earliest retained script has all three choices, but its mtime follows the earliest retained result log.")
    print("File times do not identify which edits followed a result; choice order is not recorded.")
elif job == "zenodo":
    raw = pathlib.Path("rework-zenodo.out").read_text()
    body, status = raw.rsplit("\nHTTP_STATUS=", 1)
    print(f"saved curl HTTP status={status.strip()}")
    record = json.loads(body)
    print(f"record={record['id']} version={record['metadata']['version']} revision={record['revision']}")
    for item in record["files"]:
        print(f"{item['key']}: bytes={item['size']} {item['checksum']}")
    name = "museum_list_final_v3.csv"
    path = pathlib.Path("bench/collections/work/first-light/data") / name
    digest = "md5:" + hashlib.md5(path.read_bytes()).hexdigest()
    expected = next(item["checksum"] for item in record["files"] if item["key"] == name)
    print(f"retained CSV {digest}; matches current API={digest == expected}")
elif job == "timings":
    for slug in ("maritime", "heritage", "computational", "collections"):
        seconds = int(pathlib.Path(f"logs/{slug}.seconds").read_text())
        warm = int(pathlib.Path(f"logs/{slug}.warm.seconds").read_text())
        print(f"{slug}: recorded cold={seconds}s, warm={warm}s, rounded-up cold minutes={math.ceil(seconds / 60)}")
    print("src/timed.sh starts its cold timer before uv run in a new bench with empty Python/package caches.")
    print("The recorded figure covers environment build plus first result, not investigation or later bench probes.")
elif job == "plot":
    path = pathlib.Path("rework/maritime.png")
    with Image.open(path) as image:
        print(f"maritime plot: {image.width}x{image.height}; bytes={path.stat().st_size}")
        assert image.size == (1200, 672)
    assert path.stat().st_size < 200000
    print("plot dimensions and size PASS")
else:
    raise ValueError(job)
```

Standard output from the checks, in command order:

```text
maritime: recorded cold=63s, warm=4s, rounded-up cold minutes=2
heritage: recorded cold=272s, warm=56s, rounded-up cold minutes=5
computational: recorded cold=149s, warm=3s, rounded-up cold minutes=3
collections: recorded cold=171s, warm=2s, rounded-up cold minutes=3
src/timed.sh starts its cold timer before uv run in a new bench with empty Python/package caches.
The recorded figure covers environment build plus first result, not investigation or later bench probes.
```

No scientific rerun was needed for the open item: the existing point-pattern demonstration remains explicitly restricted to a periodic unit square. A real-window edge correction is a later analysis choice. The original numerical pass is retained.

The timing files and the retained timing wrapper identify the cold run unambiguously. Displayed minutes remain whole numbers rounded up from that first result; later probe installation, debugging and plot work are excluded.

Run on 2026-12-04, macOS arm64, Python 3.12.15, from an empty bench folder. Verdict: **pass**.

