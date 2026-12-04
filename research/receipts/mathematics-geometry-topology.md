# Receipt: mathematics / geometry-topology

## Exceptional fillings of the eleven census manifolds with at least seven

Run 2026-12-04, from an empty folder.

## Published values

- Dunfield, *A census of exceptional Dehn fillings*, Theorem 1.2 (205,822 exceptional fillings) and section 3.4: the only manifolds in the census with seven or more are m003, m004, m006, m007, m009, m016, m017, m023, m035, m038, m039. https://arxiv.org/abs/1812.11940
- Data, CC0, doi:10.7910/DVN/6WNVG0, Harvard Dataverse file 3336324, md5 5014cb239f27e080beff974bf2fb63c5. https://dataverse.harvard.edu/api/access/datafile/3336324
- 6-theorem: Agol, Geom. Topol. 4 (2000) 431-449, https://arxiv.org/abs/math/9906183; Lackenby, Invent. Math. 140 (2000) 243-282, https://arxiv.org/abs/math/9808120

## Pass criterion, stated before running

For every one of the eleven: (a) SnapPy's verified list of slopes of length at most 6 equals, up to sign, the union of the published exceptional and hyperbolic lists; (b) the slopes certified hyperbolic here are exactly the published hyperbolic ones; (c) Regina identifies every other filling under the published name, each a non-hyperbolic manifold.

## Verdict

PASS. 110 short slopes, 28 certified hyperbolic, 82 of 82 remaining fillings identified by Regina under the published names. The figure-eight knot complement m004 has its ten exceptional slopes.

## What this does and does not establish

Certified computation of the exceptional set of these eleven manifolds, combining interval certificates and exact recognition, resting on the 6-theorem and geometrization (slopes longer than 6 give hyperbolic fillings), SnapPy's verified interval routines, and Regina's combinatorial recognition and closed census. Limits to state with it: SnapPy's verified routines expect SageMath and run here on the pip-installable passagemath parts through the short shim `sage_modular.py`; the Regina search stops when it reaches the published name, and the paper also used Regina, so side (c) is an independent search with the same software; the census totals in the output are read from the published tables, not recomputed.

## Second-agent review, 2026-12-04

PASS retained: (a) all eleven short-slope lists match the published union, (b) all eleven hyperbolic lists match, (c) all 82 remaining fillings receive the published name. Opened Dunfield v2 PDF, section 3.4, p. 7: “There are only 11 manifolds in C₉ where e(M) ≥ 7”, followed by the eleven names printed above. Retrieved Dataverse file 3336324: 6943744 bytes, md5 5014cb239f27e080beff974bf2fb63c5. Read its cusped_with_exceptional.csv.bz2 and exceptional_fillings.csv.bz2 tables. These give the eleven slope lists and the 82 exceptional names; m004 has the ten slopes printed in the output. SnapPy's official verification documentation was opened; it documents the SageMath requirement, so the shim remains a stated qualification.

All first-light result numbers trace to the output; nine page minutes rounds the measured 509 seconds up. The separate twenty-manifold output is partial (67 of 73 identifications), explicitly outside the eleven-manifold pass criterion. No KnotInfo volume comparison, homology-volume search or round-sphere computation is recorded in this receipt. Those menu examples cannot be described as completed runs.

Missing wider-bench records: gudhi, ripser, persim and database_knotinfo do not appear in the installed-version list. fpylll 0.6.4 is stated for the second environment, but its complete resolved package list and exact creation/test commands are not recorded. The doctest snippet and census_sample.py lack runnable environment metadata and exact invocation commands. The first-light scripts, pins and commands are present and use relative paths. All Sources and page bench/data links were opened; the plot was inspected. No script was rerun, no certificate rechecked by execution, and the chronology of the stated pre-run criteria was not independently established.

## Attempts that did not pass

Two earlier versions of the script fell short of the stated criterion. Without drilling dual curves the search failed to certify some published hyperbolic fillings of m006 and m007 (that run was stopped). With drilling, one full run ended FAIL on (c): m038(-2,1) was not recognised (81 of 82). A bounded Pachner-move search was added and recognised it. The criterion was not changed.

## Bench probe

2026-12-04 rework, initial combined-environment probe. Imported every Python tool in the geometry Bench and made the small calls below. This initial probe inspected KnotInfo's packaged resources; the follow-up below reads its actual table and runs the verification doctests. The original first-light script and output remain unchanged.

From the bench root, save this initial script as `bench_probe_geometry.py`, create the cache directories named below, and use the recorded environment and argv. uv 0.13.1 was already installed. This probe is separate from the original nine-minute first-light timing.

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
uv run --managed-python --script bench_probe_geometry.py
```

### Initial bench_probe_geometry.py

```python
# /// script
# requires-python = "==3.12.15"
# dependencies = [
#   "snappy==3.3.2", "regina==7.4.1", "fpylll==0.6.4", "sympy==1.14.0",
#   "passagemath-repl==10.8.15", "passagemath-modules==10.8.15",
#   "passagemath-flint==10.8.15", "passagemath-symbolics==10.8.15",
#   "passagemath-combinat==10.8.15", "passagemath-gap==10.8.15",
#   "passagemath-pari==10.8.15", "passagemath-groups==10.8.15",
#   "passagemath-graphs==10.8.15", "passagemath-plot==10.8.15",
#   "gudhi==3.13.0", "ripser==0.6.15", "persim==0.4.3",
#   "database_knotinfo==2026.12.2", "numpy==2.5.5", "matplotlib==3.11.2",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Geometry bench plus the verification doctests in the same pinned environment."""
import importlib
import importlib.metadata as md
import importlib.resources as resources
import platform
import sys
import types

# SnapPy expects sage.all; assemble it from the modular distribution.
shim = types.ModuleType("sage.all")
for part in ("categories", "environment", "objects", "ntl", "flint", "gsl", "pari",
             "modules", "gap", "groups", "graphs", "combinat", "symbolics", "plot", "repl"):
    exec(f"from sage.all__sagemath_{part} import *", shim.__dict__)
if "gap" not in shim.__dict__:
    from sage.libs.gap.libgap import libgap
    shim.gap = libgap
sys.modules["sage.all"] = shim
import sage
sage.all = shim

import snappy
import regina
from fpylll import IntegerMatrix, LLL
import sympy as sp
import gudhi
import ripser
import persim
import database_knotinfo
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

print("Python", platform.python_version(), flush=True)
packages = ("snappy", "regina", "fpylll", "sympy", "gudhi", "ripser", "persim",
            "database_knotinfo", "numpy", "matplotlib")
for package in packages:
    print(package, md.version(package), flush=True)
for part in ("repl", "modules", "flint", "symbolics", "combinat", "gap", "pari", "groups", "graphs", "plot"):
    importlib.import_module("sage.all__sagemath_" + part)
    print("passagemath-" + part, md.version("passagemath-" + part), flush=True)
print("repl: sage_eval(2+3):", shim.sage_eval("2+3"), flush=True)
print("modules: vector sum:", sum(shim.vector([1, 2, 3])), flush=True)
print("flint: RealBallField sqrt(2):", shim.RealBallField(80)(2).sqrt(), flush=True)
x = shim.SR.var("x")
print("symbolics: derivative x^3:", (x**3).diff(x), flush=True)
print("combinat: partitions of 4:", shim.Partitions(4).cardinality(), flush=True)
print("gap: size of cyclic group order 3:", shim.gap.eval("Size(Group((1,2,3)))"), flush=True)
print("pari: 7 prime:", shim.pari(7).isprime(), flush=True)
print("groups: symmetric group order:", shim.SymmetricGroup(3).order(), flush=True)
print("graphs: path edges:", shim.graphs.PathGraph(4).num_edges(), flush=True)
print("plot: primitives for x^2:", len(shim.plot(lambda x: x*x, (0, 1))), flush=True)
M = snappy.Manifold("m004")
print("snappy: m004 hyperbolicity certificate:", M.verify_hyperbolicity(bits_prec=100)[0], flush=True)
print("snappy: verified short slopes:", len(M.short_slopes(verified=True, bits_prec=100)[0]), flush=True)
T = regina.Example3.figureEight()
print("regina: tetrahedra and H1:", T.size(), str(T.homology()), flush=True)
A = IntegerMatrix.from_matrix([[1, 2], [3, 4]])
LLL.reduction(A)
print("fpylll: reduced basis:", [[A[i,j] for j in range(2)] for i in range(2)], flush=True)
sx = sp.Symbol("x")
print("sympy: derivative x^3:", sp.diff(sx**3, sx), flush=True)
S = gudhi.SimplexTree()
for edge in ([0,1], [1,2], [2,3], [3,0]):
    S.insert(edge)
S.compute_persistence(homology_coeff_field=2, persistence_dim_max=True)
print("gudhi: square Betti numbers:", S.betti_numbers(), flush=True)
theta = np.linspace(0, 2*np.pi, 32, endpoint=False)
points = np.column_stack((np.cos(theta), np.sin(theta)))
dgm = ripser.ripser(points, coeff=2)["dgms"][1]
print("ripser: circle H1 bars:", len(dgm), flush=True)
print("persim: self bottleneck:", persim.bottleneck(dgm, dgm), flush=True)
print("numpy: point cloud shape:", points.shape, flush=True)
fig, ax = plt.subplots()
ax.plot(points[:,0], points[:,1])
fig.canvas.draw()
print("matplotlib: rendered canvas:", fig.canvas.get_width_height(), flush=True)
plt.close(fig)
root = resources.files(database_knotinfo)
print("database_knotinfo: resources:", sorted(p.name for p in root.iterdir()), flush=True)
print("BENCH PROBE: PASS", flush=True)

if "--doctests" in sys.argv:
    import warnings
    warnings.filterwarnings("ignore")
    import snappy.cusps
    import snappy.cusps.short_slopes_for_cusp
    import snappy.testing
    import snappy.verify.test
    snappy.verify.test.run_doctests(verbose=False, print_info=True)
    result = snappy.testing.doctest_modules(
        [snappy.cusps, snappy.cusps.short_slopes_for_cusp],
        extraglobs={"snappy": snappy, "Manifold": snappy.Manifold},
        verbose=False, print_info=True)
    print(result, flush=True)
```

### Initial probe stdout

```text
Python 3.12.15
snappy 3.3.2
regina 7.4.1
fpylll 0.6.4
sympy 1.14.0
gudhi 3.13.0
ripser 0.6.15
persim 0.4.3
database_knotinfo 2026.12.2
numpy 2.5.5
matplotlib 3.11.2
passagemath-repl 10.8.15
passagemath-modules 10.8.15
passagemath-flint 10.8.15
passagemath-symbolics 10.8.15
passagemath-combinat 10.8.15
passagemath-gap 10.8.15
passagemath-pari 10.8.15
passagemath-groups 10.8.15
passagemath-graphs 10.8.15
passagemath-plot 10.8.15
repl: sage_eval(2+3): 5
modules: vector sum: 6
flint: RealBallField sqrt(2): [1.41421356237309504880169 +/- 3.83e-24]
symbolics: derivative x^3: 3*x^2
combinat: partitions of 4: 5
gap: size of cyclic group order 3: 3
pari: 7 prime: True
groups: symmetric group order: 6
graphs: path edges: 3
plot: primitives for x^2: 1
snappy: m004 hyperbolicity certificate: True
snappy: verified short slopes: 10
regina: tetrahedra and H1: 2 Z
fpylll: reduced basis: [[1, 0], [0, 2]]
sympy: derivative x^3: 3*x**2
gudhi: square Betti numbers: [1, 1]
ripser: circle H1 bars: 1
persim: self bottleneck: 0.0
numpy: point cloud shape: (32, 2)
matplotlib: rendered canvas: (640, 480)
database_knotinfo: resources: ['__init__.py', '__version__.py', 'csv_data']
BENCH PROBE: PASS
```

Exit 0; measured build plus probe 353.735464 seconds. The installer reported 97 installed packages. Persim emitted two SyntaxWarnings about its own LaTeX label escapes on stderr; the calls above completed. The follow-up retains a full installed-package resolution.

## Combined environment and verification rerun, 2026-12-04

This follow-up closes the missing second-environment record. It uses the same combined 97-package environment as the initial bench probe, adds a real KnotInfo table read, prints native GAP and PARI versions, and runs SnapPy's verification and short-slope doctests. All 280 verification tests and all 35 cusp/short-slope tests pass. The full installed resolution is printed below, including fpylll and every indirect dependency. No first-light criterion or original script/output changed.

Replace `bench_probe_geometry.py` with the full script below. Use the environment exports in Bench probe, then run this exact argv from the bench root:

```sh
uv run --managed-python --script bench_probe_geometry.py --doctests
```

### Script used for this follow-up

```python
# /// script
# requires-python = "==3.12.15"
# dependencies = [
#   "snappy==3.3.2", "regina==7.4.1", "fpylll==0.6.4", "sympy==1.14.0",
#   "passagemath-repl==10.8.15", "passagemath-modules==10.8.15",
#   "passagemath-flint==10.8.15", "passagemath-symbolics==10.8.15",
#   "passagemath-combinat==10.8.15", "passagemath-gap==10.8.15",
#   "passagemath-pari==10.8.15", "passagemath-groups==10.8.15",
#   "passagemath-graphs==10.8.15", "passagemath-plot==10.8.15",
#   "gudhi==3.13.0", "ripser==0.6.15", "persim==0.4.3",
#   "database_knotinfo==2026.12.2", "numpy==2.5.5", "matplotlib==3.11.2",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Geometry bench plus the verification doctests in the same pinned environment."""
import importlib
import importlib.metadata as md
import platform
import sys
import types

print("Geometry probe: importing modular Sage", flush=True)
# SnapPy expects sage.all; assemble it from the modular distribution.
shim = types.ModuleType("sage.all")
for part in ("categories", "environment", "objects", "ntl", "flint", "gsl", "pari",
             "modules", "gap", "groups", "graphs", "combinat", "symbolics", "plot", "repl"):
    print("Importing sage.all__sagemath_" + part, flush=True)
    exec(f"from sage.all__sagemath_{part} import *", shim.__dict__)
if "gap" not in shim.__dict__:
    from sage.libs.gap.libgap import libgap
    shim.gap = libgap
sys.modules["sage.all"] = shim
import sage
sage.all = shim

import snappy
import regina
from fpylll import IntegerMatrix, LLL
import sympy as sp
import gudhi
import ripser
import persim
import database_knotinfo
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

print("Python", platform.python_version(), flush=True)
packages = ("snappy", "regina", "fpylll", "sympy", "gudhi", "ripser", "persim",
            "database_knotinfo", "numpy", "matplotlib")
for package in packages:
    print(package, md.version(package), flush=True)
for part in ("repl", "modules", "flint", "symbolics", "combinat", "gap", "pari", "groups", "graphs", "plot"):
    importlib.import_module("sage.all__sagemath_" + part)
    print("passagemath-" + part, md.version("passagemath-" + part), flush=True)
print("repl: sage_eval(2+3):", shim.sage_eval("2+3"), flush=True)
print("modules: vector sum:", sum(shim.vector([1, 2, 3])), flush=True)
print("flint: RealBallField sqrt(2):", shim.RealBallField(80)(2).sqrt(), flush=True)
x = shim.SR.var("x")
print("symbolics: derivative x^3:", (x**3).diff(x), flush=True)
print("combinat: partitions of 4:", shim.Partitions(4).cardinality(), flush=True)
print("gap: size of cyclic group order 3:", shim.gap.eval("Size(Group((1,2,3)))"), flush=True)
print("GAP core:", shim.gap.eval("GAPInfo.Version"), flush=True)
print("pari: 7 prime:", shim.pari(7).isprime(), flush=True)
print("PARI core:", shim.pari.version(), flush=True)
print("groups: symmetric group order:", shim.SymmetricGroup(3).order(), flush=True)
print("graphs: path edges:", shim.graphs.PathGraph(4).num_edges(), flush=True)
print("plot: primitives for x^2:", len(shim.plot(lambda x: x*x, (0, 1))), flush=True)
M = snappy.Manifold("m004")
print("snappy: m004 hyperbolicity certificate:", M.verify_hyperbolicity(bits_prec=100)[0], flush=True)
print("snappy: verified short slopes:", len(M.short_slopes(verified=True, bits_prec=100)[0]), flush=True)
T = regina.Example3.figureEight()
print("regina: tetrahedra and H1:", T.size(), str(T.homology()), flush=True)
A = IntegerMatrix.from_matrix([[1, 2], [3, 4]])
LLL.reduction(A)
print("fpylll: reduced basis:", [[A[i,j] for j in range(2)] for i in range(2)], flush=True)
sx = sp.Symbol("x")
print("sympy: derivative x^3:", sp.diff(sx**3, sx), flush=True)
S = gudhi.SimplexTree()
for edge in ([0,1], [1,2], [2,3], [3,0]):
    S.insert(edge)
S.compute_persistence(homology_coeff_field=2, persistence_dim_max=True)
print("gudhi: square Betti numbers:", S.betti_numbers(), flush=True)
theta = np.linspace(0, 2*np.pi, 32, endpoint=False)
points = np.column_stack((np.cos(theta), np.sin(theta)))
dgm = ripser.ripser(points, coeff=2)["dgms"][1]
print("ripser: circle H1 bars:", len(dgm), flush=True)
print("persim: self bottleneck:", persim.bottleneck(dgm, dgm), flush=True)
print("numpy: point cloud shape:", points.shape, flush=True)
fig, ax = plt.subplots()
ax.plot(points[:,0], points[:,1])
fig.canvas.draw()
print("matplotlib: rendered canvas:", fig.canvas.get_width_height(), flush=True)
plt.close(fig)
knots = database_knotinfo.link_list()
trefoil = next(row for row in knots if row["name"] == "3_1")
print("database_knotinfo: 3_1 braid index:", trefoil["braid_index"], flush=True)
print("database_knotinfo: table rows:", len(knots), flush=True)
print("BENCH PROBE: PASS", flush=True)

if "--doctests" in sys.argv:
    import warnings
    warnings.filterwarnings("ignore")
    import snappy.cusps
    import snappy.cusps.short_slopes_for_cusp
    import snappy.testing
    import snappy.verify.test
    verification = snappy.verify.test.run_doctests(verbose=False, print_info=True)
    result = snappy.testing.doctest_modules(
        [snappy.cusps, snappy.cusps.short_slopes_for_cusp],
        extraglobs={"snappy": snappy, "Manifold": snappy.Manifold},
        verbose=False, print_info=True)
    print(result, flush=True)
    assert verification.failed == 0 and result.failed == 0
    print("VERIFICATION DOCTESTS: PASS", flush=True)
    print("Complete installed resolution:", flush=True)
    for dist in sorted(md.distributions(), key=lambda d: d.metadata["Name"].lower()):
        print(dist.metadata["Name"] + "==" + dist.version, flush=True)
```

### Follow-up stdout, including complete installed resolution

```text
Geometry probe: importing modular Sage
Importing sage.all__sagemath_categories
Importing sage.all__sagemath_environment
Importing sage.all__sagemath_objects
Importing sage.all__sagemath_ntl
Importing sage.all__sagemath_flint
Importing sage.all__sagemath_gsl
Importing sage.all__sagemath_pari
Importing sage.all__sagemath_modules
Importing sage.all__sagemath_gap
Importing sage.all__sagemath_groups
Importing sage.all__sagemath_graphs
Importing sage.all__sagemath_combinat
Importing sage.all__sagemath_symbolics
Importing sage.all__sagemath_plot
Importing sage.all__sagemath_repl
Python 3.12.15
snappy 3.3.2
regina 7.4.1
fpylll 0.6.4
sympy 1.14.0
gudhi 3.13.0
ripser 0.6.15
persim 0.4.3
database_knotinfo 2026.12.2
numpy 2.5.5
matplotlib 3.11.2
passagemath-repl 10.8.15
passagemath-modules 10.8.15
passagemath-flint 10.8.15
passagemath-symbolics 10.8.15
passagemath-combinat 10.8.15
passagemath-gap 10.8.15
passagemath-pari 10.8.15
passagemath-groups 10.8.15
passagemath-graphs 10.8.15
passagemath-plot 10.8.15
repl: sage_eval(2+3): 5
modules: vector sum: 6
flint: RealBallField sqrt(2): [1.41421356237309504880169 +/- 3.83e-24]
symbolics: derivative x^3: 3*x^2
combinat: partitions of 4: 5
gap: size of cyclic group order 3: 3
GAP core: "4.16.1"
pari: 7 prime: True
PARI core: (2, 19, 1)
groups: symmetric group order: 6
graphs: path edges: 3
plot: primitives for x^2: 1
snappy: m004 hyperbolicity certificate: True
snappy: verified short slopes: 10
regina: tetrahedra and H1: 2 Z
fpylll: reduced basis: [[1, 0], [0, 2]]
sympy: derivative x^3: 3*x**2
gudhi: square Betti numbers: [1, 1]
ripser: circle H1 bars: 1
persim: self bottleneck: 0.0
numpy: point cloud shape: (32, 2)
matplotlib: rendered canvas: (640, 480)
database_knotinfo: 3_1 braid index: 2
database_knotinfo: table rows: 12967
BENCH PROBE: PASS
snappy.verify.krawczyk_shapes_engine__with__KrawczykShapesEngine:
   0 failures out of 63 tests.
snappy.verify.interval_newton_shapes_engine__with__IntervalNewtonShapesEngine:
   0 failures out of 77 tests.
snappy.verify.hyperbolicity__with__KrawczykShapesEngine:
   0 failures out of 18 tests.
snappy.verify.hyperbolicity__with__IntervalNewtonShapesEngine:
   0 failures out of 18 tests.
snappy.verify.canonical:
   0 failures out of 40 tests.
snappy.verify.interval_tree:
   0 failures out of 11 tests.
snappy.verify.volume:
   0 failures out of 6 tests.
snappy.verify.square_extensions:
   0 failures out of 31 tests.
snappy.verify.real_algebra:
   0 failures out of 16 tests.

All doctests:
   0 failures out of 280 tests.
snappy.cusps:
   0 failures out of 26 tests.
snappy.cusps.short_slopes_for_cusp:
   0 failures out of 9 tests.

All doctests:
   0 failures out of 35 tests.
TestResults(failed=0, attempted=35)
VERIFICATION DOCTESTS: PASS
Complete installed resolution:
appnope==1.0.0
asttokens==3.0.2
cloudpickle==3.1.3
comm==0.2.3
contourpy==1.4.0
conway-polynomials==0.10
cycler==0.12.1
cypari==2.5.7
cysignals==1.12.6
Cython==3.3.2
database_knotinfo==2026.12.2
debugpy==1.8.22
decorator==5.3.2
Deprecated==3.0.1
dot2tex==2.12.0
executing==2.3.0
fonttools==4.69.1
fpylll==0.6.4
FXrays==1.3.6
gmpy2==2.3.2
gudhi==3.13.0
ipykernel==7.4.0
ipython==9.19.1
ipython_pygments_lexers==1.2.0
ipywidgets==8.1.9
jedi==0.20.1
joblib==1.6.0
jupyter-threejs-sage==130
jupyter_client==8.10.0
jupyter_core==5.9.1
jupyterlab_widgets==3.0.17
kiwisolver==1.5.1
knot_floer_homology==1.2.2
low_index==1.3
matplotlib==3.11.2
matplotlib-inline==0.2.2
memory_allocator==0.1.4
mpmath==1.3.0
narwhals==2.30.0
nest-asyncio2==1.7.4
networkx==3.7
numpy==2.5.5
packaging==26.4
parso==0.8.7
passagemath-categories==10.8.15
passagemath-combinat==10.8.15
passagemath-environment==10.8.15
passagemath-flint==10.8.15
passagemath-gap==10.8.15
passagemath-gap-pkg-factint-data==10.8.15
passagemath-gap-pkg-primgrp-data==10.8.15
passagemath-gap-pkg-smallgrp-data==10.8.15
passagemath-graphs==10.8.15
passagemath-groups==10.8.15
passagemath-gsl==10.8.15
passagemath-modules==10.8.15
passagemath-ntl==10.8.15
passagemath-objects==10.8.15
passagemath-pari==10.8.15
passagemath-plot==10.8.15
passagemath-repl==10.8.15
passagemath-symbolics==10.8.15
persim==0.4.3
pexpect==4.9.0
pickleshare==0.7.5
pillow==13.0.0
platformdirs==4.14.9
plink==2.4.9
prompt_toolkit==3.0.53
psutil==7.2.2
ptyprocess==0.7.0
pure_eval==0.2.4
Pygments==2.21.0
pyparsing==3.3.3
pypng==0.20220715.0
python-dateutil==4.0.0
PyX==0.18
pyzmq==27.3.0
regina==7.4.1
ripser==0.6.15
scikit-learn==1.9.1
scipy==1.18.1
setuptools==84.2.1
snappy==3.3.2
snappy_manifolds==1.4
spherogram==2.4.1
stack-data==0.6.3
sympy==1.14.0
threadpoolctl==3.8.0
tkinter-gl==1.1
tornado==6.6.2
traitlets==5.16.1
typing_extensions==4.16.0
tzdata==2026.6
wcwidth==0.9.6
widgetsnbextension==4.0.16
wrapt==2.5.2
```

Exit 0; measured 36.731181 seconds with the rework caches present. The same two Persim SyntaxWarnings appeared on stderr; all listed calls and doctests passed. This warm verification time does not replace the nine-minute original cold-arrival timing. The original twenty-manifold extension remains partial at 67 of 73 recognitions; it was not rerun or promoted to pass.

## Environment

macOS 26.2, arm64 (Apple M1 Pro). Python 3.12.15, uv 0.13.1. Each script declares its dependencies inline (PEP 723), with `exclude-newer` fixing the indirect ones. Resolved for `exceptional.py`:

```
appnope==1.0.0 asttokens==3.0.2 cffi==2.1.1 colorama==0.4.6 comm==0.2.3 contourpy==1.4.0 conway-polynomials==0.10 cycler==0.12.1 cypari==2.5.7 cysignals==1.12.6 cython==3.3.2 debugpy==1.8.22 decorator==5.3.2 dot2tex==2.12.0 executing==2.3.0 fonttools==4.69.1 fxrays==1.3.6 gmpy2==2.3.2 ipykernel==7.4.0 ipython==9.19.1 ipython-pygments-lexers==1.2.0 ipywidgets==8.1.9 jedi==0.20.1 jupyter-client==8.10.0 jupyter-core==5.9.1 jupyter-threejs-sage==130 jupyterlab-widgets==3.0.17 kiwisolver==1.5.1 knot-floer-homology==1.2.2 low-index==1.3 matplotlib==3.11.2 matplotlib-inline==0.2.2 memory-allocator==0.1.4 mpmath==1.3.0 nest-asyncio2==1.7.4 networkx==3.7 numpy==2.5.5 packaging==26.4 parso==0.8.7 passagemath-categories==10.8.15 passagemath-combinat==10.8.15 passagemath-environment==10.8.15 passagemath-flint==10.8.15 passagemath-gap==10.8.15 passagemath-gap-pkg-factint-data==10.8.15 passagemath-gap-pkg-primgrp-data==10.8.15 passagemath-gap-pkg-smallgrp-data==10.8.15 passagemath-graphs==10.8.15 passagemath-groups==10.8.15 passagemath-gsl==10.8.15 passagemath-modules==10.8.15 passagemath-ntl==10.8.15 passagemath-objects==10.8.15 passagemath-pari==10.8.15 passagemath-plot==10.8.15 passagemath-repl==10.8.15 passagemath-symbolics==10.8.15 pexpect==4.9.0 pickleshare==0.7.5 pillow==13.0.0 platformdirs==4.14.9 plink==2.4.9 prompt-toolkit==3.0.53 psutil==7.2.2 ptyprocess==0.7.0 pure-eval==0.2.4 pycparser==3.12 pygments==2.21.0 pyparsing==3.3.3 pypng==0.20220715.0 python-dateutil==4.0.0 pyx==0.18 pyzmq==27.3.0 regina==7.4.1 scipy==1.18.1 setuptools==84.2.1 snappy==3.3.2 snappy-manifolds==1.4 spherogram==2.4.1 stack-data==0.6.3 sympy==1.14.0 tkinter-gl==1.1 tornado==6.6.2 traitlets==5.16.1 typing-extensions==4.16.0 tzdata==2026.6 wcwidth==0.9.6 widgetsnbextension==4.0.16
```

## Re-run

Save the scripts below into one empty folder, then:

```sh
uv run --managed-python fetch_census.py census.tar
uv run --managed-python exceptional.py census.tar .
uv run --managed-python plot_exceptional.py . plot.png
```

## Timing reconciliation, 2026-12-04

The original cold-run record measures 106.09544229200037 s for environment steps, 402.51899237399994 s for run steps and 508.640963542 s end to end. The page's nine minutes rounds that total up, including Python/package setup, the census download, computation and figure from an empty folder/cache. Later bench and verification runs are excluded. No cold timing was remeasured.

## Wall clock

From an empty folder with an empty uv cache, including the download of Python and every package: install steps 106 s, run steps 403 s, total 509 s. The machine was running other jobs (one-minute load average 63 at the start, 42 at the end), so these are not best-case times.

Most of the verification step's wall clock is the first load of freshly installed libraries; the script reports its own elapsed time at the end of the output.

## Output

```
$ uv run --managed-python fetch_census.py census.tar
downloaded 6943744 bytes, md5 5014cb239f27e080beff974bf2fb63c5
$ uv run --managed-python exceptional.py census.tar .
snappy 3.3.2, regina 7.4
read from the published tables (not recomputed here):
  cusped manifolds 59107, exceptional fillings 205822, certified-hyperbolic short slopes 149306
m003: short slopes 12  certified hyperbolic 4  identified by Regina  8/ 8  published e(M)  8  a=True b=True c=True  40.3 s
m004: short slopes 10  certified hyperbolic 0  identified by Regina 10/10  published e(M) 10  a=True b=True c=True  2.1 s
m006: short slopes 10  certified hyperbolic 3  identified by Regina  7/ 7  published e(M)  7  a=True b=True c=True  0.3 s
m007: short slopes 12  certified hyperbolic 5  identified by Regina  7/ 7  published e(M)  7  a=True b=True c=True  0.3 s
m009: short slopes 10  certified hyperbolic 2  identified by Regina  8/ 8  published e(M)  8  a=True b=True c=True  3.0 s
m016: short slopes  9  certified hyperbolic 2  identified by Regina  7/ 7  published e(M)  7  a=True b=True c=True  0.3 s
m017: short slopes  9  certified hyperbolic 2  identified by Regina  7/ 7  published e(M)  7  a=True b=True c=True  0.2 s
m023: short slopes  9  certified hyperbolic 2  identified by Regina  7/ 7  published e(M)  7  a=True b=True c=True  1.6 s
m035: short slopes 10  certified hyperbolic 3  identified by Regina  7/ 7  published e(M)  7  a=True b=True c=True  1.0 s
m038: short slopes  9  certified hyperbolic 2  identified by Regina  7/ 7  published e(M)  7  a=True b=True c=True  7.9 s
m039: short slopes 10  certified hyperbolic 3  identified by Regina  7/ 7  published e(M)  7  a=True b=True c=True  2.5 s
totals: short slopes 110, certified hyperbolic 28, exceptional identified 82 of 82
  m003(-3,1): randomisation 0, 53 bits
  m003(-3,2): SFS [D: (2,1) (2,1)] U/m SFS [D: (2,1) (3,2)], m = [ 0,1 | 1,1 ]  [randomisation 29]
  m003(-2,1): SFS [S2: (2,1) (3,2) (3,-1)]  [randomisation 0]
  m003(-2,3): randomisation 0, 53 bits
  m003(-1,1): L(5,1)  [randomisation 0]
  m003(-1,2): T x I / [ -2,-1 | -1,-1 ]  [randomisation 0]
  m003(-1,3): randomisation 0, 53 bits
  m003(0,1): L(5,1)  [randomisation 0]
  m003(1,0): L(10,3)  [randomisation 0]
  m003(1,1): SFS [S2: (2,1) (3,2) (3,-1)]  [randomisation 0]
  m003(1,2): SFS [D: (2,1) (2,1)] U/m SFS [D: (2,1) (3,2)], m = [ 0,1 | 1,1 ]  [randomisation 257]
  m003(2,1): randomisation 0, 53 bits
  m004(-4,1): SFS [D: (2,1) (2,1)] U/m SFS [D: (2,1) (3,1)], m = [ 0,1 | 1,0 ]  [randomisation 0]
  m004(-3,1): SFS [S2: (3,1) (3,1) (4,-3)]  [randomisation 0]
  m004(-2,1): SFS [S2: (2,1) (4,1) (5,-4)]  [randomisation 0]
  m004(-1,1): SFS [S2: (2,1) (3,1) (7,-6)]  [randomisation 0]
  m004(0,1): T x I / [ 2,1 | 1,1 ]  [randomisation 0]
  m004(1,0): S3  [randomisation 0]
  m004(1,1): SFS [S2: (2,1) (3,1) (7,-6)]  [randomisation 0]
  m004(2,1): SFS [S2: (2,1) (4,1) (5,-4)]  [randomisation 0]
  m004(3,1): SFS [S2: (3,1) (3,1) (4,-3)]  [randomisation 0]
  m004(4,1): SFS [D: (2,1) (2,1)] U/m SFS [D: (2,1) (3,1)], m = [ 0,1 | 1,0 ]  [randomisation 1]
  m006(-3,1): SFS [A: (2,1)] / [ 0,-1 | -1,0 ]  [randomisation 0]
  m006(-2,1): SFS [S2: (2,1) (3,1) (7,-5)]  [randomisation 0]
  m006(-1,1): SFS [S2: (2,1) (3,2) (4,-3)]  [randomisation 0]
  m006(-1,2): randomisation 0, 53 bits
  m006(0,1): L(15,4)  [randomisation 0]
  m006(1,0): L(5,2)  [randomisation 0]
  m006(1,1): SFS [S2: (2,1) (2,1) (3,2)]  [randomisation 0]
  m006(1,2): SFS [D: (2,1) (3,1)] U/m SFS [D: (2,1) (3,1)], m = [ -1,1 | 0,1 ]  [randomisation 0]
  m006(2,1): drilled dual curve 0, randomisation 0, 53 bits
  m006(3,1): drilled dual curve 1, randomisation 0, 53 bits
  m007(-4,1): randomisation 0, 53 bits
  m007(-3,1): SFS [A: (2,1)] / [ 0,1 | 1,0 ]  [randomisation 0]
  m007(-2,1): SFS [S2: (2,1) (3,1) (9,-7)]  [randomisation 0]
  m007(-1,1): SFS [S2: (2,1) (4,1) (5,-3)]  [randomisation 0]
  m007(-1,2): drilled dual curve 0, randomisation 0, 53 bits
  m007(0,1): SFS [S2: (3,1) (3,1) (3,-1)]  [randomisation 0]
  m007(1,0): L(3,1)  [randomisation 0]
  m007(1,1): SFS [S2: (2,1) (2,1) (5,-2)]  [randomisation 0]
  m007(1,2): drilled dual curve 0, randomisation 0, 53 bits
  m007(2,1): SFS [S2: (2,1) (3,2) (3,-1)]  [randomisation 0]
  m007(3,1): degree 2 cover, drilled dual curve 0, randomisation 9, 53 bits
  m007(4,1): randomisation 0, 53 bits
  m009(-4,1): drilled dual curve 0, randomisation 0, 53 bits
  m009(-3,1): SFS [D: (2,1) (2,1)] U/m SFS [D: (2,1) (4,1)], m = [ 0,1 | 1,0 ]  [randomisation 15]
  m009(-2,1): SFS [S2: (3,1) (3,1) (5,-4)]  [randomisation 0]
  m009(-1,1): SFS [S2: (2,1) (4,1) (6,-5)]  [randomisation 0]
  m009(0,1): SFS [S2: (2,1) (3,1) (8,-7)]  [randomisation 0]
  m009(1,0): RP3  [randomisation 0]
  m009(1,1): T x I / [ 3,2 | 1,1 ]  [randomisation 0]
  m009(2,1): SFS [S2: (2,1) (4,1) (5,-4)]  [randomisation 0]
  m009(3,1): SFS [D: (2,1) (2,1)] U/m SFS [D: (2,1) (3,1)], m = [ -1,2 | 0,1 ]  [randomisation 0]
  m009(4,1): drilled dual curve 0, randomisation 0, 53 bits
  m016(-3,1): randomisation 0, 53 bits
  m016(-2,1): SFS [D: (2,1) (2,1)] U/m SFS [D: (2,1) (3,2)], m = [ 0,1 | 1,1 ]  [randomisation 12]
  m016(-1,1): L(19,7)  [randomisation 0]
  m016(-1,2): SFS [D: (2,1) (3,1)] U/m SFS [D: (2,1) (3,2)], m = [ -1,1 | 0,1 ]  [randomisation 0]
  m016(0,1): L(18,5)  [randomisation 0]
  m016(1,0): S3  [randomisation 0]
  m016(1,1): SFS [S2: (2,1) (3,2) (5,-3)]  [randomisation 0]
  m016(1,2): randomisation 0, 53 bits
  m016(2,1): SFS [D: (2,1) (2,1)] U/m SFS [D: (2,1) (3,1)], m = [ 1,1 | 0,1 ]  [randomisation 0]
  m017(-3,1): randomisation 0, 53 bits
  m017(-2,1): SFS [D: (2,1) (2,1)] U/m SFS [D: (2,1) (3,1)], m = [ 0,1 | 1,1 ]  [randomisation 1]
  m017(-1,1): L(21,8)  [randomisation 0]
  m017(-1,2): SFS [D: (2,1) (3,1)] U/m SFS [D: (2,1) (3,1)], m = [ -1,1 | 0,1 ]  [randomisation 0]
  m017(0,1): L(14,3)  [randomisation 2]
  m017(1,0): L(7,2)  [randomisation 0]
  m017(1,1): SFS [S2: (2,1) (3,1) (5,-3)]  [randomisation 0]
  m017(1,2): randomisation 0, 53 bits
  m017(2,1): SFS [A: (2,1)] / [ 0,-1 | -1,1 ]  [randomisation 0]
  m023(-3,1): drilled dual curve 0, randomisation 0, 53 bits
  m023(-2,1): SFS [S2: (3,1) (3,1) (4,-3)]  [randomisation 0]
  m023(-1,1): T x I / [ 4,3 | 1,1 ]  [randomisation 0]
  m023(0,1): SFS [S2: (2,1) (3,1) (9,-8)]  [randomisation 0]
  m023(1,0): L(3,1)  [randomisation 0]
  m023(1,1): SFS [S2: (2,1) (4,1) (7,-6)]  [randomisation 0]
  m023(2,1): SFS [S2: (3,1) (3,1) (6,-5)]  [randomisation 0]
  m023(3,1): SFS [D: (2,1) (2,1)] U/m SFS [D: (2,1) (5,1)], m = [ 0,1 | 1,0 ]  [randomisation 22]
  m023(4,1): drilled dual curve 0, randomisation 0, 53 bits
  m035(-4,1): drilled dual curve 0, randomisation 0, 53 bits
  m035(-3,1): SFS [D: (2,1) (2,1)] U/m SFS [D: (2,1) (3,2)], m = [ 0,1 | 1,1 ]  [randomisation 27]
  m035(-2,1): SFS [D: (2,1) (2,1)] U/m SFS [D: (2,1) (2,1)], m = [ 1,1 | 1,0 ]  [randomisation 0]
  m035(-1,1): SFS [S2: (3,1) (3,1) (5,-2)]  [randomisation 0]
  m035(-1,2): drilled dual curve 0, randomisation 0, 53 bits
  m035(0,1): SFS [S2: (2,1) (4,1) (8,-5)]  [randomisation 0]
  m035(1,0): L(4,1)  [randomisation 0]
  m035(1,1): SFS [S2: (2,1) (3,1) (14,-11)]  [randomisation 0]
  m035(2,1): SFS [A: (3,2)] / [ 0,1 | 1,0 ]  [randomisation 0]
  m035(3,1): randomisation 0, 53 bits
  m038(-4,1): drilled dual curve 0, randomisation 0, 53 bits
  m038(-3,1): SFS [D: (2,1) (3,1)] U/m SFS [D: (2,1) (3,1)], m = [ 0,1 | 1,0 ]  [randomisation 0]
  m038(-2,1): SFS [S2: (3,1) (4,1) (4,-3)]  [Pachner search, 1281 triangulations]
  m038(-1,1): SFS [S2: (2,1) (5,1) (5,-4)]  [randomisation 0]
  m038(0,1): SFS [S2: (2,1) (3,1) (8,-7)]  [randomisation 0]
  m038(1,0): L(3,1)  [randomisation 0]
  m038(1,1): SFS [S2: (2,1) (3,1) (7,-6)]  [randomisation 0]
  m038(2,1): SFS [D: (2,1) (2,1)] U/m SFS [D: (2,1) (3,1)], m = [ -2,3 | -1,2 ]  [randomisation 0]
  m038(3,1): drilled dual curve 0, randomisation 0, 53 bits
  m039(-3,1): drilled dual curve 0, randomisation 0, 53 bits
  m039(-2,1): SFS [D: (2,1) (2,1)] U/m SFS [D: (2,1) (6,1)], m = [ 0,1 | 1,0 ]  [randomisation 60]
  m039(-1,1): SFS [S2: (3,1) (3,1) (7,-6)]  [randomisation 1]
  m039(0,1): SFS [S2: (2,1) (4,1) (8,-7)]  [randomisation 0]
  m039(1,0): L(4,1)  [randomisation 0]
  m039(1,1): SFS [S2: (2,1) (3,1) (10,-9)]  [randomisation 0]
  m039(1,2): randomisation 0, 53 bits
  m039(2,1): T x I / [ 5,4 | 1,1 ]  [randomisation 0]
  m039(3,1): SFS [D: (2,1) (2,1)] U/m SFS [D: (2,1) (3,1)], m = [ 0,1 | 1,0 ]  [randomisation 1]
  m039(4,1): drilled dual curve 0, randomisation 0, 53 bits
elapsed 65.1 s
VERDICT: PASS
$ uv run --managed-python plot_exceptional.py . plot.png
```

## Check of the shim: SnapPy's own tests

In a second environment with the same packages plus `fpylll==0.6.4`, SnapPy's verification doctests ran with 0 failures out of 280, and the doctests of the cusp and short-slope routines with 0 failures out of 35. Without `fpylll`, 14 of the 280 fail, in canonical retriangulation and exact field finding, which the first result does not use.

```python
"""Run SnapPy's own verification doctests in the passagemath + shim configuration,
plus the doctests of the slope routines the first result relies on, with SnapPy's
own numeric-aware doctest runner."""
import warnings

warnings.filterwarnings("ignore")
import sage_modular  # noqa: F401
import snappy
import snappy.cusps
import snappy.cusps.short_slopes_for_cusp
import snappy.testing
import snappy.verify.test

print("snappy", snappy.__version__, "sage features:", snappy.sage_helper._within_sage)
snappy.verify.test.run_doctests(verbose=False, print_info=True)
print("slope routines:")
result = snappy.testing.doctest_modules([snappy.cusps, snappy.cusps.short_slopes_for_cusp],
                                        extraglobs={"snappy": snappy, "Manifold": snappy.Manifold},
                                        verbose=False, print_info=True)
print(result)
```

## Beyond the first result: twenty random manifolds

Not part of the pass criterion, and run in the second environment, not from an empty folder. Both slope lists matched on all twenty; 67 of 73 exceptional fillings were named. According to the published table the six left open are three connected sums, t09026(1,0), o9_18022(1,0) and o9_42499(1,0), and three manifolds with a hyperbolic JSJ piece, o9_31879(1,1), o9_39104(-1,1) and o9_42499(0,1). The script does not decompose manifolds, so these were not identified here.

```
o9_31879: a=True b=True exceptional 2 unrecognised [(1, 1)] [94 s]
o9_15477: a=True b=True exceptional 4 unrecognised [] [96 s]
s238: a=True b=True exceptional 5 unrecognised [] [96 s]
o9_06299: a=True b=True exceptional 5 unrecognised [] [97 s]
t00852: a=True b=True exceptional 5 unrecognised [] [98 s]
t09052: a=True b=True exceptional 3 unrecognised [] [98 s]
o9_34568: a=True b=True exceptional 2 unrecognised [] [98 s]
t06812: a=True b=True exceptional 4 unrecognised [] [98 s]
t01984: a=True b=True exceptional 5 unrecognised [] [99 s]
o9_18022: a=True b=True exceptional 3 unrecognised [(1, 0)] [139 s]
o9_39104: a=True b=True exceptional 2 unrecognised [(-1, 1)] [196 s]
o9_20314: a=True b=True exceptional 3 unrecognised [] [197 s]
t09026: a=True b=True exceptional 2 unrecognised [(1, 0)] [202 s]
o9_07726: a=True b=True exceptional 4 unrecognised [] [202 s]
t07050: a=True b=True exceptional 4 unrecognised [] [203 s]
o9_19653: a=True b=True exceptional 4 unrecognised [] [205 s]
o9_25983: a=True b=True exceptional 3 unrecognised [] [205 s]
o9_05163: a=True b=True exceptional 5 unrecognised [] [206 s]
o9_42499: a=True b=True exceptional 2 unrecognised [(1, 0), (0, 1)] [483 s]
v0191: a=True b=True exceptional 6 unrecognised [] [483 s]
seed 20261204: 15 of 20 manifolds fully reproduced; certified hyperbolic 51 (published 51); exceptional recognised 67 of 73; 483 s
```

```python
"""The first-light checks on a seeded random sample of census manifolds outside the eleven.

usage: census_sample.py <dataverse tar> <count> <seed>
Reports, per manifold, whether (a), (b) and (c) of exceptional.py hold; nothing is skipped.
"""
import ast
import io
import random
import sys
import tarfile
import time
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
import types

import sage_modular  # noqa: F401
import snappy

# Load the definitions from exceptional.py without running its command line.
source = (Path(__file__).parent / "exceptional.py").read_text()
e = types.ModuleType("exceptional")
exec(compile(source.rsplit("\nmain(", 1)[0], "exceptional.py", "exec"), e.__dict__)

tar_path, count, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
with tarfile.open(fileobj=io.BytesIO(Path(tar_path).read_bytes())) as tar:
    cusped = e.table(tar, "cusped_with_exceptional.csv.bz2")
    exceptional = e.table(tar, "exceptional_fillings.csv.bz2")
published = {(r["cusped"], e.canonical(ast.literal_eval(r["slope"]))): r["regina_name"] for r in exceptional}
sample = random.Random(seed).sample([r for r in cusped if r["name"] not in e.NAMES], count)
start = time.time()
ok = hyp = want_hyp_total = found = exc_total = 0
for row in sample:
    name = row["name"]
    want_exc = {e.canonical(s) for s in ast.literal_eval(row["exceptional_slopes"])}
    want_hyp = {e.canonical(s) for s in ast.literal_eval(row["hyperbolic_slopes"])}
    M = snappy.Manifold(name)
    short = {e.canonical(s) for s in M.short_slopes(verified=True, bits_prec=212)[0]}
    certified = {s for s in short if e.certify_hyperbolic(e.filled(name, s))}
    missed = [s for s in short - certified
              if not e.identify(e.filled(name, s), published.get((name, s)))[0]]
    a, b = short == want_exc | want_hyp, certified == want_hyp
    hyp += len(certified)
    want_hyp_total += len(want_hyp)
    exc_total += len(short - certified)
    found += len(short - certified) - len(missed)
    ok += a and b and not missed
    print(f"{name}: a={a} b={b} exceptional {len(short - certified)} unrecognised {missed} "
          f"[{time.time() - start:.0f} s]", flush=True)
print(f"seed {seed}: {ok} of {count} manifolds fully reproduced; certified hyperbolic {hyp} "
      f"(published {want_hyp_total}); exceptional recognised {found} of {exc_total}; "
      f"{time.time() - start:.0f} s")
```

## Scripts

### fetch_census.py

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = []
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Download Dunfield's exceptional-census archive (CC0) with curl and check its checksum.

usage: fetch_census.py <destination tar>
data doi:10.7910/DVN/6WNVG0, Harvard Dataverse file 3336324
"""
import hashlib
import subprocess
import sys
from pathlib import Path

URL = "https://dataverse.harvard.edu/api/access/datafile/3336324"
MD5 = "5014cb239f27e080beff974bf2fb63c5"

target = Path(sys.argv[1])
target.parent.mkdir(parents=True, exist_ok=True)
subprocess.run(["curl", "-sSL", "--fail", "--max-time", "300", "-o", str(target), URL], check=True)
data = target.read_bytes()
digest = hashlib.md5(data).hexdigest()
print(f"downloaded {len(data)} bytes, md5 {digest}")
assert digest == MD5, "checksum differs"
```

### sage_modular.py

```python
"""Give SnapPy a `sage.all` assembled from the pip-installable passagemath parts.

Import this before snappy.  SnapPy 3.3.2 looks for `sage.all`; its fallback for a
modular Sage omits one name (`gap`), so the verified routines never load without this.
Nothing installed is modified.
"""
import sys
import types

shim = types.ModuleType("sage.all")
for part in ("categories", "environment", "objects", "ntl", "flint", "gsl", "pari",
             "modules", "gap", "groups", "graphs", "combinat", "symbolics", "plot", "repl"):
    exec(f"from sage.all__sagemath_{part} import *", shim.__dict__)
if "gap" not in shim.__dict__:
    from sage.libs.gap.libgap import libgap
    shim.gap = libgap
sys.modules["sage.all"] = shim
import sage

sage.all = shim
```

### exceptional.py

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "snappy==3.3.2",
#     "regina==7.4.1",
#     "passagemath-repl==10.8.15",
#     "passagemath-modules==10.8.15",
#     "passagemath-flint==10.8.15",
#     "passagemath-symbolics==10.8.15",
#     "passagemath-combinat==10.8.15",
#     "passagemath-gap==10.8.15",
#     "passagemath-pari==10.8.15",
#     "passagemath-groups==10.8.15",
#     "passagemath-graphs==10.8.15",
#     "passagemath-plot==10.8.15",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Exceptional Dehn fillings of the eleven census manifolds that have at least seven.

usage: exceptional.py <dataverse tar> <outdir>

Source: N. M. Dunfield, "A census of exceptional Dehn fillings", arXiv:1812.11940,
data doi:10.7910/DVN/6WNVG0.  The eleven names are those listed in section 3.4.

PASS criterion, fixed before the run.  For every one of the eleven manifolds:
  (a) SnapPy's verified list of slopes of length at most 6 equals, up to sign, the
      union of the published exceptional and published hyperbolic slopes;
  (b) the slopes certified hyperbolic here (interval arithmetic) are exactly the
      published hyperbolic slopes;
  (c) Regina identifies every other filling under the published name, each of which
      is a non-hyperbolic manifold.
Any mismatch is a FAIL.
"""
import ast
import bz2
import csv
import hashlib
import io
import json
import sys
import tarfile
import time
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
import sage_modular  # noqa: F401  (must come before snappy)
import regina
import snappy

NAMES = "m003 m004 m006 m007 m009 m016 m017 m023 m035 m038 m039".split()
MD5 = "5014cb239f27e080beff974bf2fb63c5"


def table(tar, name):
    member = tar.extractfile("exceptional_census_dataverse/data/" + name)
    text = bz2.decompress(member.read()).decode()
    return list(csv.DictReader(io.StringIO(text)))


def canonical(slope):
    p, q = (int(x) for x in slope)
    return (-p, -q) if q < 0 or (q == 0 and p < 0) else (p, q)


def filled(name, slope):
    M = snappy.Manifold(name)
    M.dehn_fill(slope)
    return M


def retriangulations(N, count):
    yield N.copy()
    for _ in range(count):
        T = N.copy()
        T.randomize()
        yield T


def interval_check(T):
    """Bits of precision at which hyperbolicity is verified, or None."""
    if T.solution_type() != "all tetrahedra positively oriented":
        return None
    bits = 53
    while bits < 1000:
        try:
            if T.verify_hyperbolicity(bits_prec=bits)[0]:
                return bits
        except RuntimeError:
            pass
        bits *= 2
    return None


def positive_search(N, tries):
    """Randomise; then drill a dual curve, refill it by its meridian, and randomise."""
    def walk(T, label):
        for i in range(tries):
            bits = interval_check(T)
            if bits:
                return f"{label}randomisation {i}, {bits} bits"
            T.randomize()
        return None

    found = walk(N.copy(), "")
    if found:
        return found
    for k, curve in enumerate(N.dual_curves()):
        X = N.drill(curve).filled_triangulation()
        X.dehn_fill((1, 0))
        found = walk(X, f"drilled dual curve {k}, ")
        if found:
            return found
    return None


def certify_hyperbolic(N):
    """Return a description of the certificate, or None if none was found."""
    found = positive_search(N, 100)
    if found:
        return found
    # A hyperbolic finite cover forces the manifold itself to be hyperbolic.
    for degree in range(2, 7):
        for C in N.covers(degree):
            found = positive_search(C, 10)
            if found:
                return f"degree {degree} cover, {found}"
    return None


def regina_names(T):
    names = set()
    if T.isSphere():
        names.add("S3")
    standard = regina.StandardTriangulation.recognise(T)
    if standard is not None and standard.manifold() is not None:
        names.add(standard.manifold().name())
    if T.size() <= 11:
        names.update(h.name().rsplit(" : #", 1)[0] for h in regina.Census.lookup(T.isoSig()))
    return names


def regina_filled(N):
    T = regina.SnapPeaTriangulation(N._to_string()).filledAll()
    T.intelligentSimplify()
    return T


def identify(N, published):
    """Retriangulate until Regina produces the published name. Return (found, how, seen)."""
    seen = set()
    for i, S in enumerate(retriangulations(N, 300)):
        names = regina_names(regina_filled(S))
        seen |= names
        if published in names:
            return True, f"randomisation {i}", seen
    # Otherwise walk every 2-3 / 3-2 move neighbour with up to two extra tetrahedra.
    visited = [0]

    def action(*args):
        visited[0] += 1
        names = regina_names(args[-1])
        seen.update(names)
        return published in names or visited[0] >= 100000

    regina_filled(N).retriangulate(2, 1, action)
    return published in seen, f"Pachner search, {visited[0]} triangulations", seen


def main(tar_path, outdir):
    start = time.perf_counter()
    out = Path(outdir)
    data = Path(tar_path).read_bytes()
    assert hashlib.md5(data).hexdigest() == MD5, "archive checksum differs"
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        cusped = table(tar, "cusped_with_exceptional.csv.bz2")
        exceptional = table(tar, "exceptional_fillings.csv.bz2")
    print(f"snappy {snappy.__version__}, regina {regina.versionString()}")
    print("read from the published tables (not recomputed here):")
    print(f"  cusped manifolds {len(cusped)}, exceptional fillings {len(exceptional)}, "
          f"certified-hyperbolic short slopes {sum(int(r['num_hyperbolic']) for r in cusped)}")
    assert [r["name"] for r in cusped if int(r["e"]) >= 7] == NAMES
    published_name = {(r["cusped"], canonical(ast.literal_eval(r["slope"]))): r["regina_name"]
                      for r in exceptional if r["cusped"] in NAMES}
    rows = {r["name"]: r for r in cusped if r["name"] in NAMES}

    results, all_pass = [], True
    for name in NAMES:
        t = time.perf_counter()
        row = rows[name]
        want_exc = {canonical(s) for s in ast.literal_eval(row["exceptional_slopes"])}
        want_hyp = {canonical(s) for s in ast.literal_eval(row["hyperbolic_slopes"])}
        M = snappy.Manifold(name)
        short = {canonical(s) for s in M.short_slopes(verified=True, bits_prec=212)[0]}
        meridian, longitude = M.cusp_translations(verified=True, bits_prec=212)[0]
        a = short == want_exc | want_hyp
        certificates = {s: certify_hyperbolic(filled(name, s)) for s in sorted(short)}
        certified = {s for s, c in certificates.items() if c}
        b = certified == want_hyp
        identified = {}
        for s in sorted(short - certified):
            identified[s] = identify(filled(name, s), published_name.get((name, s)))
        c = all(found for found, _, _ in identified.values())
        ok = a and b and c
        all_pass &= ok
        n_id = sum(found for found, _, _ in identified.values())
        print(f"{name}: short slopes {len(short):2d}  certified hyperbolic {len(certified)}  "
              f"identified by Regina {n_id:2d}/{len(short - certified):2d}  "
              f"published e(M) {row['e']:>2}  a={a} b={b} c={c}  "
              f"{time.perf_counter() - t:.1f} s", flush=True)
        slopes = []
        for s in sorted(short):
            z = s[0] * meridian + s[1] * longitude
            entry = {"slope": s, "x": float(z.real().center()), "y": float(z.imag().center()),
                     "certificate": certificates[s]}
            if s in identified:
                found, how, seen = identified[s]
                entry.update(published=published_name.get((name, s)), found=found,
                             how=how, other_names=sorted(seen))
            slopes.append(entry)
        results.append({"name": name, "pass": ok, "slopes": slopes})

    total = sum(len(r["slopes"]) for r in results)
    hyp = sum(bool(s["certificate"]) for r in results for s in r["slopes"])
    found = sum(bool(s.get("found")) for r in results for s in r["slopes"])
    print(f"totals: short slopes {total}, certified hyperbolic {hyp}, "
          f"exceptional identified {found} of {total - hyp}")
    for r in results:
        for s in r["slopes"]:
            what = s["certificate"] or (f"{s['published']}  [{s['how']}]" if s.get("found") else
                                        f"NOT identified; saw {s.get('other_names')}")
            print(f"  {r['name']}({s['slope'][0]},{s['slope'][1]}): {what}")
    (out / "exceptional.json").write_text(json.dumps(results, indent=1))
    print(f"elapsed {time.perf_counter() - start:.1f} s")
    print("VERDICT:", "PASS" if all_pass else "FAIL")


main(sys.argv[1], sys.argv[2])
```

### plot_exceptional.py

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = [
#     "matplotlib==3.11.2",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""usage: plot_exceptional.py <workdir> <png>   (needs exceptional.json in workdir)"""
import json
import math
import sys
from pathlib import Path

from style import GOLD, GREY, NAVY
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

results = json.loads((Path(sys.argv[1]) / "exceptional.json").read_text())


def upper(x, y):
    return (-x, -y) if y < -1e-9 or (abs(y) < 1e-9 and x < 0) else (x, y)


fig, axes = plt.subplots(3, 4)
fig.subplots_adjust(left=0.025, right=0.975, bottom=0.04, top=0.84, wspace=0.08, hspace=0.42)
fig.suptitle("Every slope of length at most 6, on the eleven manifolds with seven or more exceptions",
             fontsize=13.5, y=0.965)
for ax, r in zip(axes.flat, results):
    at = {tuple(s["slope"]): (s["x"], s["y"]) for s in r["slopes"]}
    (mx, my), (lx, _) = at[(1, 0)], at[(0, 1)]
    far = [upper(p * mx + q * lx, p * my) for p in range(-9, 10) for q in range(0, 5)
           if math.gcd(p, q) == 1]
    far = [(x, y) for x, y in far if 6 < math.hypot(x, y) and abs(x) < 7.8 and y < 6.9]
    ax.scatter(*zip(*far), s=7, color=GREY, alpha=0.55, linewidths=0)
    angles = [math.pi * i / 200 for i in range(201)]
    ax.plot([6 * math.cos(a) for a in angles], [6 * math.sin(a) for a in angles], color=GREY, lw=1)
    ax.axhline(0, color=GREY, lw=0.8)
    count = 0
    for s in r["slopes"]:
        x, y = upper(s["x"], s["y"])
        if s["certificate"]:
            ax.scatter(x, y, s=30, color=NAVY, zorder=3, clip_on=False)
        else:
            count += 1
            ax.scatter(x, y, s=38, marker="D", color=GOLD, zorder=3, clip_on=False)
    ax.set_title(f"{r['name']}:  e = {count}", fontsize=11.5, pad=2)
    ax.set_xlim(-7.9, 7.9)
    ax.set_ylim(-0.5, 6.9)
    ax.set_aspect("equal")
    ax.axis("off")

legend = axes.flat[len(results)]
legend.axis("off")
hyp = sum(bool(s["certificate"]) for r in results for s in r["slopes"])
exc = sum(not s["certificate"] for r in results for s in r["slopes"])
legend.legend(handles=[
    Line2D([], [], marker="D", ls="", color=GOLD, label=f"exceptional, named ({exc})"),
    Line2D([], [], marker="o", ls="", color=NAVY, label=f"certified hyperbolic ({hyp})"),
    Line2D([], [], marker=".", ls="", color=GREY, label="longer than 6 (6-theorem)"),
    Line2D([], [], color=GREY, label="length 6 in the cusp"),
], loc="center", frameon=False, fontsize=10.5, handletextpad=0.5, borderaxespad=0)
fig.savefig(sys.argv[2])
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
