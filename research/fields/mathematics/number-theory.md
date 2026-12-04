---
field: mathematics
slug: number-theory
name: Number theory
revision: draft-1
first_light: run 2026-12-04, macOS arm64, partial (five curves agree with Cremona at relative 2e-14 and the paper's table and constants agree; the original 1e-20 reference tolerance was changed and the absolute value of L'(1) at 250 terms is 9.3e-12, not below 1e-13)
---

# Number theory

## Who this is for

People who work on elliptic curves, modular forms, L-functions, primes, class groups and Diophantine equations, and who check ideas by computing. Signals: LMFDB labels, Cremona tables, PARI, BSD, Sha, newform, conductor, Heegner point, Thue equation, murmurations. If the goal is a Lean proof, use `formalization`. If the question is about varieties or ideals more than arithmetic, use `algebra-geometry`. Sieve and additive questions that are really searches may sit better in `combinatorics`.

## Bench

First-light scripts run with `uv run --managed-python --script`, which reads their pinned dependencies. Mirror the pins in `env/py` for later work. Nothing needs a compiler.

The dated Bench probe in the receipt imports and calls every package below and records uv 0.13.1 and Python 3.12.15.

| Package | Version run | For |
| --- | --- | --- |
| `cypari` | 2.5.7 (PARI 2.15.4) | PARI/GP from Python: curves, number fields, modular forms, L-functions |
| `python-flint` | 0.9.0 | Ball arithmetic with rigorous error bounds, fast integer and polynomial arithmetic |
| `matplotlib` | 3.11.2 | Figures |

Open sources, none needing an account: Cremona's elliptic curve data (`github.com/JohnCremona/ecdata`, plain text, pin a commit); the LMFDB (read its pages; see the trap about scripted API calls); the OEIS; arXiv.

AGENTS.md notes for this subfield:

- Name curves by LMFDB label and say which Cremona label you mean. They differ: LMFDB 11.a2 is Cremona 11a1, LMFDB 571.b1 is Cremona 571a1.
- Weierstrass coefficients as [a1,a2,a3,a4,a6], minimal model unless stated.
- PARI's default precision is low. Set `default(realprecision, ...)` inside GP, then print enough digits to see it took effect.
- State what is conditional: GRH (`bnfinit` without `bnfcertify`), BSD, parity, numerical analytic rank.
- Analytic Sha is a number computed to some precision. It is not the order of a group until descent or theory says so.
- Record data commit or access date with every database value.
- Never type `gp` in their shell without checking what it is; a common zsh plugin aliases it to `git push`.

## First light

Recompute the Birch and Swinnerton-Dyer quantities for five classic curves, ranks 0 to 3 plus one with analytic Sha 4, by two routes, and compare with Cremona's tables and with Buhler, Gross and Zagier on the curve of conductor 5077.

1. Run the receipt's script. It fetches two files from a pinned commit of `ecdata` and checks their checksums.
2. Path A: PARI does 2-descent, saturates the points, and computes heights, analytic rank, leading coefficient and Sha.
3. Path B, without PARI: count points modulo p, build a_n, sum the rapidly convergent series in ball arithmetic with explicit truncation bounds.
4. Redo Table 2 and equations (8), (9), (14) of the 1985 paper.

Published: Cremona's records at commit `6fedd3a` (for example 1.73184990011930 for 5077a1), and eq. (14) of the paper, 1.7318499001193006897919750851.

Criteria for the recorded run: exact agreement of conductor, rank, torsion and Tamagawa product; reals within relative 2e-14 of Cremona; the two routes within 1e-25 of each other; a_p equal to Cremona's below 100; the paper's table and constants within the printed digits; and L'(1) below 1e-13 after 250 terms, as page 479 says. The original LMFDB comparison used 1e-20; the reference and tolerance changed after the first attempt, so these are not all the original criteria.

Result on the run recorded in `research/receipts/mathematics-number-theory.md`: **partial**. The reference and tolerance changed, and the last clause still failed: the sum after 250 terms is 9.3e-12, and stays below 1e-13 only from term 295 through the 600 checked. Show these limits first. The recorded cold run took 55 s, rounded up to one minute.

Say plainly: this is numerical agreement with BSD for five curves, not a proof of anything about their Sha.

## Menu

### They would expect

1. "Give me everything about this curve: rank, generators, torsion, conductor, regulator, analytic Sha." Staff runs descent and the L-function side in PARI. Checked against Cremona's record and by saturation.
2. "What is the class group of this number field, unconditionally?" Staff runs `bnfinit` then `bnfcertify` (ran: Q(sqrt(-5077)) has cyclic class group of order 22, certified).
3. "Which newforms live at this level, and give me their q-expansions." Staff uses `mfinit` and `mfeigenbasis` (ran: both rational forms at level 37). Checked by point counts on the matching curves.
4. "Compute the first zeros of this L-function." Staff uses `lfunzeros` (ran: zeta and 37.a1) and reruns at higher precision.
5. "Solve this Thue equation and tell me if the answer is unconditional." Staff calls `thueinit` with its certification flag (ran: x^3 - 2y^3 = 6 gives only (2,1)).
6. "Is this number prime? I want a certificate." Staff produces an ECPP certificate and validates it (ran at 100 digits).

### They would not expect

1. "157 is a congruent number. Give me the triangle." Staff finds a Heegner point with `ellheegner` and checks sides and area in exact rationals. Ran: under a second, hypotenuse with a 48-digit numerator.
2. "Average a_p over every curve in a conductor range, split by rank, and show me what happens." Staff streams Cremona's files. Ran for conductors 7500 to 9999 with p below 100: rank 0 and rank 1 means have opposite signs. He, Lee, Oliver and Pozdnyakov's murmurations (arXiv:2204.10140) need a wider range and larger p.
3. "Recompute the table in my paper from scratch by a method that shares no code with the one I used." A fresh agent gets definitions only. Disagreements are listed cell by cell.
4. "Check the numerical claims in this classic paper." Staff checks the claims within the agreed tools and runtime and lists those needing other tools. The first light found one it could not reproduce.
5. "Turn this heuristic bound into a rigorous one for the range you computed." Staff redoes the sum in ball arithmetic where applicable and proposes a tail estimate for a person to check, leaving any unproved bound explicit.
6. "Search these families for points up to a large height overnight and tell me which are still open." Staff runs `hyperellratpoints` or descent per case with logs, and never turns "none found" into "none exist".

## How this field checks work

- Two methods that share no code for any headline number: descent against L-values, point counts against modular forms.
- Precision raised and the digits compared; ball arithmetic where a bound is claimed.
- Exact verification of exact objects: points satisfy equations in rationals, certificates validate.
- Database values quoted with label, source version and date.
- Conditionality stated with every result.

## Traps

- The LMFDB API answered a scripted request with a reCAPTCHA page and a success status on this bench. Check the content before parsing, do not work around the challenge, and use bulk sources such as `ecdata` for batch work.
- Mixing Cremona and LMFDB labels.
- Believing `set_real_precision` in cypari raised PARI's working precision. It did not here.
- Unsaturated generators give a regulator off by a square.
- Real period with or without the factor for two real components.
- `ellrank` bounds that differ are not a rank. Report the interval.
- Analytic rank decided by a numerical threshold, quoted as if proved.

## Deeper

- Sage (https://www.sagemath.org/), including the pip-installable passagemath distributions, for modular symbols and more; not installed as a full suite, test before relying on it.
- Magma, if their institution has it: their licence, their machine.
- Larger LMFDB and Cremona ranges downloaded in bulk, with disk sized first.
- Number field and L-function computations at heavy precision on a cluster, with their yes per job.
- Formalising a lemma the computation depends on (see `formalization`).

## Sources

- Cremona ecdata: https://github.com/JohnCremona/ecdata
- Buhler, Gross, Zagier 1985: https://people.mpim-bonn.mpg.de/zagier/files/doi/10.2307/2007967/fulltext.pdf
- PARI/GP: https://pari.math.u-bordeaux.fr/
- PARI elliptic curve functions: https://pari.math.u-bordeaux.fr/dochtml/html-stable/Elliptic_curves.html
- CyPari: https://github.com/3-manifolds/CyPari
- FLINT: https://flintlib.org/
- python-flint: https://python-flint.readthedocs.io/
- LMFDB: https://www.lmfdb.org/
- He, Lee, Oliver, Pozdnyakov: https://arxiv.org/abs/2204.10140
- passagemath: https://github.com/passagemath/passagemath
- oh-my-zsh git plugin (the `gp` alias): https://github.com/ohmyzsh/ohmyzsh/blob/master/plugins/git/git.plugin.zsh
