---
field: mathematics
slug: combinatorics
name: Combinatorics and graph theory
revision: draft-1
first_light: run 2026-12-04, macOS arm64, pass
---

# Combinatorics and graph theory

## Who this is for

People who count, construct and rule out finite structures: enumeration, extremal and Ramsey-type problems, designs, additive combinatorics, computer search and SAT-based proofs. Signals: nauty, geng, graph6, OEIS, Ramsey, Turán, Schur, SAT, DRAT, isomorph rejection, orderly generation. If the proof itself is to be written in Lean, use `formalization`. If SAT, SMT or complexity is the object of study, use `logic-tcs`. If the objects come with a group action or a variety, look at `algebra-geometry`.

## Bench

First-light scripts run with `uv run --managed-python --script`, which reads their pinned dependencies. Mirror the pins in `env/py` for later work. A C compiler and `make` are needed; check `cc --version` first.

The dated Bench probe records uv 0.13.1, Python 3.12.15 and calls every tool below. The supplementary Python dependencies include six 1.17.0, now named in the receipt's resolved inventory.

| Package | Version run | For |
| --- | --- | --- |
| nauty (source tarball, built in the bench) | 2.9.3 | `geng` generation, `labelg` canonical forms, `countg` filters |
| `python-sat` | 1.9.dev25 | SAT solving from Python, with DRAT proof output |
| `drat-trim` (one C file, pinned commit) | 2e3b2dc | Independent checking of unsatisfiability proofs |
| `networkx` | 3.7 | Invariants and tests on graph6 input |
| `matplotlib` | 3.11.2 | Figures |

Open sources, none needing an account: Brendan McKay's combinatorial data pages (Ramsey graphs and graph catalogues as graph6 files); the OEIS (JSON search at `https://oeis.org/search?q=id:A000088&fmt=json`); Radziszowski's dynamic survey "Small Ramsey Numbers" in the Electronic Journal of Combinatorics; arXiv.

AGENTS.md notes for this subfield:

- Say "up to isomorphism" or "labelled" with every count.
- McKay's convention: a Ramsey(s,t)-graph has no clique of size s and no independent set of size t.
- Compare sets of graphs only after `labelg` canonical labelling; graph6 is the interchange format.
- An exhaustive search states why every object is reached and how isomorphs are removed, before its count is quoted.
- An OEIS match is a lead. Check the offset, compare every term you have, and record the A-number and access date.
- A satisfiable instance ships its witness, checked without the solver. An unsatisfiable one ships a proof, checked by a different program.
- Record CPU time, wall time and, for long searches, which cases finished.

## First light

Recount every Ramsey(4,4)-graph, 3,432,184 of them up to isomorphism, and compare with McKay's list.

1. Run the receipt's script: it downloads nauty 2.9.3 (checksum pinned), builds it, and compiles a short enumerator that extends each (4,4)-graph by a vertex of maximum degree and removes isomorphs with nauty canonical forms.
2. Compare the counts for 1 to 18 vertices with the published list.
3. Compare the graphs themselves with McKay's files at 15, 16 and 17 vertices, and with `geng` plus a pruning hook at 8 to 11.
4. Build Paley(17) from squares mod 17 and check it is the single 17-vertex graph.

Published: 1, 2, 4, 9, 24, 84, 362, 2079, 14701, 103706, 546356, 1449166, 1184231, 130816, 640, 2, 1 graphs on 1 to 17 vertices, none beyond (McKay, https://users.cecs.anu.edu.au/~bdm/data/ramsey.html).

Criteria for the recorded run: all 17 counts exact and zero on 18 vertices; identical canonical sets in every graph-level comparison; the (3,4) table matches; unfiltered `geng` matches OEIS A000088 for 1 to 10 vertices. The recorded run met every one: **pass**. History, so nobody has to ask: a first enumerator (`geng` with a pruning hook) matched McKay's counts through 13 vertices and was too slow to reach 18, so it was replaced by an extension enumerator. No count from either program ever disagreed with McKay's, and no criterion was changed. The final enumeration took 40 s of CPU and the whole recorded cold run 129 s, rounded up to 3 minutes.

Show the person: the two columns side by side, the figure, and the 17-vertex graph beside its construction. Say plainly that "none on 18 vertices", hence R(4,4) = 18, is an exhaustive computation with a written completeness argument, not a machine-checked proof.

## Menu

### They would expect

1. "Generate every triangle-free graph on up to 11 vertices and count them." Staff runs `geng -t` and counts. Checked against OEIS A006785 (ran: n = 1 to 11 agree).
2. "Is this sequence in the OEIS, and does it really match?" Staff queries the OEIS, aligns the offset, compares all terms and computes more of its own. Checked by terms beyond those used to search.
3. "Find me a colouring or prove there is none." Staff writes the CNF, solves it, re-checks a witness directly or sends the proof to `drat-trim`. Ran: Schur's S(4) = 44, a colouring at 44 and a verified 65 MB proof at 45.
4. "Compute these invariants for every graph in this class and give me the extremal ones." Staff pipes `geng` into its own code or `networkx`. Checked on small orders by a second implementation.
5. "Test my conjecture on all small graphs and give me the smallest counterexample." Staff streams the generator through a test, in C when the count is in the hundreds of millions. A counterexample is re-verified by separate code.
6. "What are the current bounds for this Ramsey number, and who proved each?" Staff opens the dynamic survey and McKay's page and cites section and reference. Checked by opening each reference it names; unopened ones are listed as unopened.

### They would not expect

1. "Rebuild the whole (3,6) table, not just the row I use." Staff runs the same enumerator. Ran: all 17 counts, 761,692 graphs, match McKay, in 16 s.
2. "Write a second generator with a different pruning idea, without seeing mine, and compare the sets graph by graph." A fresh agent gets the definition only. Checked by equality of canonical-form sets.
3. "Which of the 640 (4,4)-graphs on 15 vertices have symmetry, and which come from an algebraic construction?" Staff filters with `countg` (ran: 508 have only the identity) and tests candidate constructions by canonical form.
4. "Split this search into residue classes, run them overnight, and tell me exactly which are exhausted." Staff uses `geng`'s res/mod option with one log per class. Checked: class counts must add to the unsplit count on a smaller order (ran at n = 10).
5. "Turn the case analysis in section 4 of my paper into a SAT instance and give the referee a proof file." Staff encodes it, argues the symmetry breaking in prose, and checks the proof with `drat-trim`. The encoding itself is tested on small cases with known answers.
6. "Read the papers that give values of this extremal function and build the table, with the page each value came from." Staff opens each, extracts values with locations, flags disagreements and recomputes the small ones.

## How this field checks work

- Known counts first: the generator reproduces a published table or OEIS sequence before it is trusted on a new one.
- Two methods that differ in kind (extension against canonical augmentation, search against SAT) on the overlap.
- Sets compared, not only counts.
- Certificates for both answers: witness or proof, verified by code that did not find it.
- Completeness and symmetry-breaking arguments written out and read by a person. They are where errors hide.

## Traps

- Comparing labelled with unlabelled counts.
- A pruning rule that is not hereditary. `geng`'s PRUNE hook is only valid when every induced subgraph on the earlier vertices must pass.
- Symmetry-breaking clauses that remove all representatives of some class. An UNSAT with a checked proof still only refutes the formula you wrote.
- `geng` with a pruning hook can be far slower than a purpose-built extension search; on this bench it needed minutes at 13 vertices.
- Reading an OEIS sequence with the wrong offset.
- Running `networkx` over hundreds of millions of graphs. Filter in C first.
- "Verified up to n = N" becoming "true" in a summary.

## Deeper

- Larger Ramsey data: McKay's page records that McKay and Radziszowski proved in 1995 that no Ramsey(4,5)-graph has more than 24 vertices, and lists 352,366 on 24. Redoing that is a major computation; size it before agreeing.
- Parallel SAT (cube and conquer) for instances like Schur's number five (Heule, arXiv:1711.08076), which needs a cluster and very large proofs.
- Verified proof checkers, and formalising the reduction from the problem to the CNF in Lean (see `formalization`).
- Traces and dense or sparse nauty formats for large symmetric graphs.
- A cluster allocation of theirs, with their yes for each submission.

## Sources

- nauty and Traces: https://users.cecs.anu.edu.au/~bdm/nauty/
- McKay, Ramsey graphs: https://users.cecs.anu.edu.au/~bdm/data/ramsey.html
- McKay, graph data: https://users.cecs.anu.edu.au/~bdm/data/graphs.html
- OEIS: https://oeis.org/
- OEIS A000088, A006785: https://oeis.org/A000088 , https://oeis.org/A006785
- Radziszowski, Small Ramsey Numbers: https://www.combinatorics.org/ojs/index.php/eljc/article/view/DS1
- PySAT: https://pysathq.github.io/
- drat-trim: https://github.com/marijnheule/drat-trim
- Heule, Schur Number Five: https://arxiv.org/abs/1711.08076
- NetworkX: https://networkx.org/
