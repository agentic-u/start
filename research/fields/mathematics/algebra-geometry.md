---
field: mathematics
slug: algebra-geometry
name: Algebra and algebraic geometry
revision: draft-1
first_light: run 2026-12-04, macOS arm64, pass
---

# Algebra and algebraic geometry

## Who this is for

People who work with ideals, varieties, groups and representations and who compute to test, find or exclude: commutative algebra, Gröbner bases, computational algebraic geometry, finite and permutation groups, character theory, invariant theory. Signals: Singular, GAP, primary decomposition, resolution, Betti table, Hilbert series, SmallGroup, Weyl group, Fano scheme. If the question is arithmetic of curves, L-functions or number fields, use `number-theory`. Pure graph and design enumeration is `combinatorics`. Machine-checked proof is `formalization`.

## Bench

First-light scripts run with `uv run --managed-python --script`, which reads their pinned dependencies. Mirror the pins in `env/py` for later work. A C compiler is needed (`pynauty` builds from source).

The dated Bench probe in the receipt imports the modular components and calls their executables, with uv 0.13.1 and Python 3.12.15.

| Package | Version run | For |
| --- | --- | --- |
| `passagemath-singular` | 10.8.15 (Singular reports 44105) | Singular: Gröbner bases, resolutions, primary decomposition |
| `passagemath-gap` | 10.8.15 (GAP 4.16.1) | Groups, characters, root systems, the small groups library |
| `pynauty` | 2.8.8.1 | Automorphism groups and canonical forms of incidence structures |
| `numpy`, `matplotlib` | 2.5.5, 3.11.2 | Brute-force point counts, figures |

Download about 300 MB; about 1.9 GB on disk once unpacked. Say so before installing.

Open sources, none needing an account: arXiv; Andries Brouwer's strongly regular graph pages; the GAP and Singular manuals.

AGENTS.md notes for this subfield:

- State the base field with every statement about components, points or irreducibility. Over Q, over a number field and over the algebraic closure are different results.
- State the monomial order and, in characteristic p, the prime. A computation mod 32003 is evidence about characteristic 0, not a proof.
- Distinguish a scheme from its reduced variety: check multiplicity (`vdim` of the ideal and of its radical).
- Projective or affine: say which, and note the chart. If a chart can miss solutions, show why it does not.
- Group names need their action: the same abstract group acts in several ways.
- Keep every Singular and GAP input file next to its output.

## First light

The 27 lines on the Clebsch cubic, x1 + ... + x5 = 0, x1^3 + ... + x5^3 = 0, computed from the equations and checked three other ways.

1. Singular: the scheme of lines in a chart of the Grassmannian; dimension, degree, radical, primary decomposition over Q.
2. Exact arithmetic in Q(sqrt 5) on the explicit lines of Basak (arXiv:2607.01878): incidences, planes, Eckardt points, double sixes; match each line to a Singular component.
3. nauty computes the symmetry group of the incidence graph; GAP identifies it with W(E6) built from the root system.
4. Count points over F_p for primes 7 to 101.

Published: the 15 rational and 12 further real lines are given by Basak, section 5.5; 10 Eckardt points by Cynk and van Straten (2009), section 6.1, p. 243; each line meets 10, 45 coplanar triples, 36 double sixes and incidence symmetry W(E6) by Brouwer. Nollet, section 3.6, identifies W(E6) with the automorphism group of the simple group PSp(4,3) of order 25920, supporting the derived-subgroup comparison. The finite-field point counts are computed here and compared with the standard p² + 7p + 1 / p² + 5p + 1 prediction; no opened citation directly states this Clebsch-specific split.

Pass, stated beforehand: degree 27 and reduced; 15 components of degree 1 and 6 of degree 2; every explicit line on exactly one component; 135 meeting pairs, 45 triples, 10 Eckardt points, 36 double sixes; incidence graph automorphism group of order 51840 isomorphic to W(E6) with simple derived subgroup of order 25920; #X(F_p) = p^2 + 7p + 1 or p^2 + 5p + 1 according to whether 5 is a square. On the run recorded in `research/receipts/mathematics-algebra-geometry.md` all passed, 2 minutes from an empty folder. The first attempt could not launch GAP; only its PATH was repaired, with method and criteria unchanged. W(E6) is the symmetry of the incidence configuration, not the automorphism group of the Clebsch surface.

Show the person: the Singular component degrees, the figure, and the point counts splitting by p mod 5. Say that this is exact computation trusting Singular, GAP and nauty, not a machine-checked proof.

## Menu

### They would expect

1. "Give me the primary decomposition of this ideal and tell me which components are embedded." Staff runs `primdecGTZ` (ran on a three-variable example) and checks that the intersection returns the ideal.
2. "What is the minimal free resolution and Betti table?" Staff runs `mres` (ran: twisted cubic, 1, 3, 2) and checks the Hilbert series both ways.
3. "Is this surface smooth? Where are the singularities?" Staff computes the Jacobian ideal (ran: Fermat quartic is smooth) and lists points with their fields of definition.
4. "Solve this polynomial system." Staff reports dimension, number of solutions with multiplicity (ran: cyclic-5 mod 32003 has 70), and repeats over a second prime or over Q.
5. "Give me the character table and the subgroups of this group." Staff uses GAP (ran: degrees of PSL(2,7); 11 classes of subgroups of index at most 3 in the free group of rank 2). Checked by orthogonality and orders.
6. "Which group is this permutation group, really?" Staff computes order, derived series and an explicit isomorphism, as the first light does for W(E6).

### They would not expect

1. "What is the Galois group of the 27 lines on this cubic surface?" Staff computes Frobenius cycle types prime by prime and compares with W(E6). Ran: 1000 primes for one random cubic in about a minute, 18 types seen, all among the 20 of W(E6), frequencies close to class sizes. Evidence, not a determination, until an argument closes it.
2. "Check this property for every group of order 64." Staff loops the small groups library (ran: 267 groups, 27 with centre of order 2) and lists the exceptions.
3. "Recompute the example in my paper from the equations alone, without using my parametrisation." Two routes and a matching, as in the first light.
4. "Count points over many finite fields and tell me what the trace of Frobenius says about the geometry." Staff counts by brute force and fits the prediction beforehand.
5. "Try my conjecture on thousands of random ideals over a finite field and bring me the smallest failure." Staff scripts a bounded sweep with seeds and the size ordering logged; a counterexample is checked in that characteristic. A characteristic-zero lift needs a separate argument and may not exist.
6. "Read the three papers that disagree on this classification and redo the disputed cases." Staff opens them, restates each claim with its hypotheses, computes, and marks what it could not check.

## How this field checks work

- A second system or a hand-written exact routine for anything headline.
- Invariants that must agree: degree and Hilbert polynomial, order and class equation, point counts and cohomology.
- Intersect the components and compare with the ideal; verify solutions exactly.
- Several primes before a modular result is believed; over Q where it matters.
- Expected numbers written down before the computation.

## Traps

- The `gap` launcher in the passagemath wheel failed here with `env: Support/Indigo: No such file or directory`, because it splices `PATH` unquoted. Remove entries containing spaces from `PATH` for that call.
- Singular prints polynomials in short form (`a2`) unless `short = 0;`.
- Eliminants and lex bases over Q can blow up. For a random cubic surface the line eliminant over Q did not finish in minutes; modulo primes it took milliseconds each.
- Losing solutions at infinity or outside a chart.
- Reading "irreducible over Q" as geometrically irreducible.
- The character table library did not load in this install; test a GAP package before relying on it.

## Deeper

- Macaulay2 (https://macaulay2.com/) and OSCAR (https://www.oscar-system.org/, Julia): test the install on their machine first; neither was run here.
- Magma on their own licence.
- Larger Gröbner computations with msolve or on a bigger machine, with their yes.
- GAP packages and databases beyond those in the wheels.
- Formalising the final statement in Lean (see `formalization`).

## Sources

- Basak, the 27 lines on the Clebsch surface: https://arxiv.org/abs/2607.01878
- Brouwer, Schläfli graph: https://aeb.win.tue.nl/graphs/Schlaefli.html
- Clebsch surface: https://en.wikipedia.org/wiki/Clebsch_surface
- Cynk and van Straten, Small resolutions and non-liftable Calabi-Yau threefolds, Manuscripta Math. 130 (2009), 233-249, section 6.1, DOI 10.1007/s00229-009-0293-0, author PDF: https://download.uni-mainz.de/mathematik/Algebraische%20Geometrie/DvS-Publikationen/42.Small%20Resolutions%20and%20Non-Liftable%20Calabi-Yau%20threefolds%20-%202009.pdf
- Nollet, The twenty-seven lines on the smooth cubic, November 2015, section 3.6: https://faculty.tcu.edu/richardson/Seminars/tcu2015.pdf
- Singular: https://www.singular.uni-kl.de/
- GAP: https://www.gap-system.org/
- passagemath: https://github.com/passagemath/passagemath
- passagemath-singular, passagemath-gap: https://pypi.org/project/passagemath-singular/ , https://pypi.org/project/passagemath-gap/
- pynauty: https://pypi.org/project/pynauty/
