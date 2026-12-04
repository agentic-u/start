---
field: mathematics
slug: logic-tcs
name: Logic and theoretical computer science
revision: draft-1
first_light: run 2026-12-04, macOS arm64, pass
---

# Logic and theoretical computer science

## Who this is for

SAT and SMT, automated reasoning, complexity and combinatorial search, model checking and computability. Signals: CNF, solver, proof logging, DRAT, symmetry breaking, invariant, Horn clauses, MaxSAT, Turing machine, busy beaver, lower bound by exhaustive search. Ramsey type problems may sit in `combinatorics`; Lean and Mathlib work belongs to `formalization`. Set theory and model theory are not covered by this pack: say so.

## Bench

Python 3.12.15 and uv 0.13.1, both probed, plus a C compiler, git and make (probed: Apple clang 21.0.0, git 2.50.1 and GNU Make 3.81). Scripts carry inline metadata, so `uv run` builds their environments.

| Tool | For |
| --- | --- |
| `python-sat==1.9.dev25` | Encodings, CaDiCaL 1.9.5 (`cd19`) with proof output, MaxSAT with RC2 |
| `z3-solver==5.4.2.0` | SMT over bit vectors and integers, constrained Horn clauses with Spacer |
| `drat-trim`, commit `2e3b2dc0ecf938addbd779d42877b6ed69d9a985` | Checks DRAT proofs and writes LRAT |
| `cake_lpr`, commit `033aad53d1733bd4b8ca41cf6f1b5fb5d84f8de2` | Formally verified LRAT/LPR checker; builds on Apple silicon |
| `matplotlib==3.11.2` | Figures |

Open sources, no account: the Global Benchmark Database (SAT competition instances), arXiv, the bbchallenge wiki.

Checked on this bench: Z3 reported UNSAT for the negation of the overflow free average identity over all 64 bit pairs and SAT for the arithmetic shift variant; Spacer reported a loop invariant's violation unreachable. These are solver reports without independently checked certificates. RC2 and a sequential counter encoding behaved as expected; a C simulation ran the BB(5) champion to halting after 47,176,870 steps with 4,098 ones; the database listed 400 instances for the 2023 main track, and one of them (674,643 variables, 3,463,100 clauses) downloaded and was reported UNSAT by CaDiCaL in 57.7 s in the original receipt and 50.2 s in the dated rerun, with no proof requested.

AGENTS.md notes:

- A solver's UNSAT is a claim. Keep the CNF, the proof, the checker's verdict and the file hashes.
- Separate three statements: this formula is unsatisfiable; this formula says what we mean; the theorem follows.
- Test every encoding on sizes with known answers, both SAT and UNSAT, and by brute force where possible.
- Verify every satisfying witness with code that does not use the encoding.
- Bound long solver runs from outside the process; `cd19` in python-sat cannot be interrupted.

## First light

Optimal depth of sorting networks on 3 to 10 channels, against Figure 2 of Bundala and Závodný, "Optimal Sorting Networks" (2013, arXiv:1310.6271v2): 3, 3, 5, 5, 6, 6, 7, 7. The values for 9 and 10 channels were first settled by Parberry; the paper quotes an estimate of 200 hours on a Cray-2 for the nine channel search.

Steps: save the script from `research/receipts/mathematics-logic-tcs.md` as `work/first-light/first_light.py`, run `uv run first_light.py` (it fetches and builds both checkers at the pinned commits), then the plot script.

Pass, stated beforehand: a network of the published depth is found for every size and sorts all inputs when run by code independent of the encoding; the formulas for (3,2), (5,4), (7,5) and (9,6) are unsatisfiable with proofs accepted by drat-trim and then cake_lpr; a truncated proof is rejected.

Recorded result: pass. The nine channel refutation has 3,730 variables, 81,466 clauses and an 82,883 line proof; it solved in 3 s and was checked in under a second. A 5 channel case was also confirmed by trying all 17,576 candidates. The counts of second layer candidates match Figure 3 of the paper for 3 to 11 channels.

The solver's four UNSAT answers have proof certificates: drat-trim checks the DRAT output and converts it to LRAT, then the independent, formally verified checker cake_lpr accepts the LRAT certificates. The encoding is argued in prose, not verified or machine checked. This includes the claim that the formulas encode "no network of this depth", the fixed first layer (Lemma 5 of the paper) and the step from 3, 5, 7, 9 to all sizes by monotonicity.

Show the figure, then say where it stops: 11 channels at depth 7, the paper's new result, was not reproduced. One monolithic formula had not finished after 7 minutes. Of 1,134 second layer cases, the solver reported all 16 sampled ones UNSAT, at means of 14 s and 36 s per case for two input restrictions. Those answers had no independent proof check. The full set was not run.

## Menu

### They would expect

1. "Encode this combinatorial question into CNF and solve it." Staff writes the encoding, tests it on known sizes, and returns a witness or a checked refutation.
2. "Give me a proof I can check for this UNSAT result." DRAT output, drat-trim, then cake_lpr on the LRAT file, with hashes.
3. "Prove this bit vector identity or give me a counterexample." Z3 over the full width, with the query kept and the answer labelled a solver report unless independently checked.
4. "Is this loop invariant inductive, and can the bad state be reached?" Spacer on Horn clauses, with its reported invariant or trace shown; no independent certificate check is recorded on this bench.
5. "Which encoding of this cardinality constraint behaves best on my instances?" Several encodings from python-sat, timed on the same instances with seeds recorded.
6. "Run this Turing machine and confirm its step count." A compiled simulator, counts compared with the published figure.

### They would not expect

1. "Finish the case split on this open ended instance and tell me what it will cost first." Staff samples cubes, projects the total with its uncertainty, and runs the full set only on your yes.
2. "Check my symmetry breaking by brute force on every small size." Solution counts with and without the breaking clauses, compared modulo the group.
3. "Take this paper's encoding from its text alone and see whether its numbers come back." A fresh implementation, with each ambiguity in the text listed.
4. "Run this solver over a competition track and keep every witness and proof it can." Instances fetched from the benchmark database, each run bounded in time, failures kept.
5. "Have a second agent try to break my encoding." Mutated instances, truncated proofs and known satisfiable cases sent against it.
6. "Read the papers on this lower bound and tell me which steps were machine checked and by what." A table citing the passage for each, with unopened sources marked.

## How this field checks work

- Witnesses are verified independently; refutations come with checkable proofs.
- The checker is shown to reject something broken.
- Encodings are validated against brute force and published small cases.
- Timeouts and unfinished cases are reported as such.

## Traps

- Trusting an UNSAT with no proof.
- A symmetry breaking clause that removes every solution.
- Arithmetic shift where a logical shift was meant.
- Reading a checked proof as a checked encoding.
- Estimating a full case split from a few easy cubes.
- First execution of a newly built binary on macOS can stall for minutes while the system scans it.

## Deeper

- Kissat and other current solvers, built from source.
- TLA+ for protocol and algorithm specifications.
- nuXmv for symbolic model checking, under its own licence terms.
- Cube and conquer on their cluster, with their allocation and their yes.
- A formal proof in Lean of the reduction from theorem to formula: see the `formalization` pack.

## Sources

- Bundala and Závodný: https://arxiv.org/abs/1310.6271
- python-sat: https://pysathq.github.io/
- CaDiCaL: https://github.com/arminbiere/cadical
- drat-trim: https://github.com/marijnheule/drat-trim
- cake_lpr: https://github.com/tanyongkiam/cake_lpr
- Z3: https://github.com/Z3Prover/z3
- Z3 guide: https://microsoft.github.io/z3guide/
- Global Benchmark Database: https://benchmark-database.de/
- BB(5): https://wiki.bbchallenge.org/wiki/BB(5) and https://arxiv.org/abs/2509.12337
- Matplotlib: https://matplotlib.org/stable/
- uv scripts: https://docs.astral.sh/uv/guides/scripts/
- Kissat: https://github.com/arminbiere/kissat
- TLA+ tools: https://github.com/tlaplus/tlaplus
- nuXmv: https://nuxmv.fbk.eu/
