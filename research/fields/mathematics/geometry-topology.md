---
field: mathematics
slug: geometry-topology
name: Geometry and topology
revision: draft-1
first_light: run 2026-12-04, macOS arm64, pass
---

# Geometry and topology

## Who this is for

People who compute with knots, triangulated 3-manifolds and filtered complexes: hyperbolic structures, Dehn surgery, normal surfaces, homology, persistence, and tensor calculations on manifolds. Signals: cusp shape, peripheral basis, exceptional slope, isomorphism signature, Seifert fibred, Rips filtration, bottleneck distance. Algebraic varieties belong to `algebra-geometry`; transfer operators and fractal dimension to `dynamics`; spectral bounds on domains to `analysis-pde`.

## Bench

uv 0.13.1, with Python 3.12.15 managed by uv. The receipt's combined-environment bench probe pins, imports and calls every package below. The first-result scripts retain their own recorded pins.

| Package | For |
| --- | --- |
| `snappy` 3.3.2 | Hyperbolic structures, Dehn filling, verified interval routines, censuses |
| `regina` 7.4.1 | Exact triangulations, normal surfaces, recognition, closed census |
| `passagemath-*` 10.8.15 (repl, modules, flint, symbolics, combinat, gap, pari, groups, graphs, plot) | The parts of SageMath that SnapPy's verified routines need, with no Sage install |
| `fpylll` 0.6.4 | Canonical retriangulation and exact field finding |
| `sympy` 1.14.0 | Symbolic tensor calculus |
| `gudhi` 3.13.0, `ripser` 0.6.15, `persim` 0.4.3 | Persistent homology and diagram distances |
| `database_knotinfo` 2026.12.2 | KnotInfo tables as a local package |
| `numpy` 2.5.5 | Point clouds and numerical arrays |
| `matplotlib` 3.11.2 | Figures |

The 2026-12-04 bench probe runs all these packages together in one pinned environment. Its small calls, exact command, complete installed resolution and output are in the receipt; the original first-light environment remains recorded separately. The native GAP core reports 4.16.1 and PARI reports 2.19.1.

SnapPy looks for `sage.all`. Copy `sage_modular.py` from the original receipt and import it before `snappy`; the self-contained bench probe assembles the same shim inline. With `fpylll` included, the rework run passed SnapPy's 280 verification doctests and 35 cusp and short-slope doctests in this combined environment.

Open data, no account: Dunfield's exceptional-filling census (Harvard Dataverse, CC0, 7 MB), the censuses shipped with SnapPy and Regina, KnotInfo, arXiv.

AGENTS.md notes for this subfield:

- State the peripheral basis with every slope. A census manifold's basis need not be a knot's meridian and longitude.
- Separate numerical (solution type, double-precision volume) from verified (interval certificate) and from identified (exact combinatorial recognition).
- Failure to certify hyperbolicity is not evidence of an exceptional filling.
- Hyperbolic volume is for curvature -1.
- SnapPy's randomisation is random: keep the certificate found, not only the search that found it.
- For persistence record metric, filtration scale, coefficient field and the handling of infinite bars.

## First light

The exceptional Dehn fillings of the eleven census manifolds that have seven or more, headed by the figure-eight knot complement m004 with its ten.

Published: Dunfield, *A census of exceptional Dehn fillings* (arXiv:1812.11940), section 3.4: only m003, m004, m006, m007, m009, m016, m017, m023, m035, m038 and m039 have at least seven. The slope lists are in the paper's data (doi:10.7910/DVN/6WNVG0).

Steps (scripts in `research/receipts/mathematics-geometry-topology.md`):

1. Download the 7 MB archive and check its md5.
2. For each manifold, list with verified arithmetic every slope of length at most 6 on a maximal cusp. By the 6-theorem (Agol; Lackenby) and geometrization, every longer slope gives a hyperbolic manifold.
3. Try to certify each short filling hyperbolic: randomised triangulations, then drilled dual curves, then covers up to degree 6.
4. Identify every filling left over with Regina, by recognition and census lookup, widening to a bounded Pachner-move search.

Pass, stated beforehand, for all eleven: (a) the short-slope list equals the published exceptional plus hyperbolic lists; (b) the certified set equals the published hyperbolic list; (c) Regina gives each remaining filling the published name.

Result of the run: 110 short slopes, 28 certified hyperbolic, 82 of 82 others identified. About nine minutes from an empty folder on a loaded M1 Pro, mostly installation and first library loads.

Show the person the eleven cusp pictures and one line of each kind: a certificate, a recognised name. Status: a certified computation combining SnapPy's interval certificates with Regina's exact recognition, resting on those theorems and the shim. The paper identified exceptions mainly with Regina too, so step 4 repeats its method with an independent search. Two earlier versions of the search fell short of the criterion; the receipt says how. The measured 509 seconds round up to nine minutes on the page.

## Menu

### They would expect

1. "Compute volume, cusp shape and homology for these knots." Verified intervals where the structure certifies, numerical values labelled where it does not.
2. "Which fillings of this cusped manifold are exceptional?" The first-light pipeline. Each short slope ends certified, identified or listed as unresolved.
3. "What is this closed manifold?" Retriangulation, Regina recognition and census lookup; no name means unresolved.
4. "Are these two triangulations combinatorially the same?" Regina isomorphism signatures, with the isomorphism checked.
5. "Enumerate the vertex normal surfaces here." Regina, with the coordinate system stated.
6. "Compute the persistent homology of this point cloud over F₂." Rips filtration and diagram, with the conventions recorded.

### They would not expect

1. "Recompute knot volumes from their diagrams and list disagreements with KnotInfo." A new numerical run must retain each knot's exact KnotInfo entry, tabulated volume and computed volume. The supplied receipt records no KnotInfo volume run.
2. "Run the surgery census check on twenty manifolds picked at random, and show me every filling you could not settle." Same pipeline, seeded sample. Run here (seed 20261204): both slope lists matched on all twenty, 15 manifolds were fully reproduced, and 67 of 73 exceptional fillings were named. The six left open were three connected sums and three with a hyperbolic JSJ piece, which this script does not attempt to name.
3. "Find census manifolds with first homology Z whose volumes coincide." Search a stated finite census range, group volumes at a stated numerical tolerance, and retain the output. Numerical coincidence, not isometry; no such run is recorded in this receipt.
4. "Perturb my point cloud again and again and show which bars survive." Seeded noise, diagrams and bottleneck distances; the noise model is theirs to choose.
5. "Check my curvature computation symbolically, identity by identity." Derive Christoffel symbols and Ricci curvature in SymPy and test the Bianchi identity. The claimed round-sphere example is not recorded in this receipt.
6. "Teach me to read a verified hyperbolicity certificate, and stop me when I claim more than it says." The guide takes over on their manifold.

## How this field checks work

- Interval certificates for hyperbolicity; exact combinatorics for recognition.
- Change triangulation and precision before trusting a numerical invariant.
- An invariant that agrees proves nothing about homeomorphism.
- A persistence claim is tested against resampling, metric and coefficient field.

## Traps

- Treating "no positively oriented triangulation found" as non-hyperbolic.
- Searching only random retriangulations. Some fillings certified only after drilling a dual curve or passing to a cover.
- Comparing slopes across different peripheral bases, or without the sign convention (p, q) ~ (-p, -q).
- Expecting Regina to name every manifold: its recognition covers particular standard forms.
- Reading a long bar as topology without a noise model.

## Deeper

- Canonical retriangulations and verified isometry questions, with `fpylll`.
- Census-wide runs: tens of thousands of manifolds need their cluster, with their yes for every submission.
- Connected sums, manifolds with a hyperbolic JSJ piece and larger graph manifolds need a decomposition or normal-surface step the first-light script lacks; say which was used.
- Larger normal-surface enumerations need a memory budget and a stopping rule.
- Formalising any of the underlying theorems: see `formalization`. None of this result is machine-checked.

## Sources

- SnapPy: https://snappy.computop.org/
- Regina: https://regina-normal.github.io/
- passagemath: https://github.com/passagemath/passagemath
- SageMath: https://www.sagemath.org/
- fpylll: https://github.com/fplll/fpylll
- SymPy: https://www.sympy.org/
- GUDHI: https://gudhi.inria.fr/
- Ripser: https://ripser.scikit-tda.org/
- Persim: https://persim.scikit-tda.org/
- KnotInfo: https://knotinfo.org/
- database_knotinfo: https://github.com/soehms/database_knotinfo
- NumPy: https://numpy.org/
- Matplotlib: https://matplotlib.org/
- uv scripts: https://docs.astral.sh/uv/guides/scripts/
- Dunfield, A census of exceptional Dehn fillings: https://arxiv.org/abs/1812.11940
- Census data (doi:10.7910/DVN/6WNVG0): https://dataverse.harvard.edu/api/access/datafile/3336324
- Agol, Bounds on exceptional Dehn filling: https://arxiv.org/abs/math/9906183
- Lackenby, Word hyperbolic Dehn surgery: https://arxiv.org/abs/math/9808120
