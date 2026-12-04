---
field: mathematics
slug: formalization
name: Formal proof with Lean 4
revision: draft-1
first_light: run 2026-12-04, macOS arm64, pass
---

# Formal proof with Lean 4

## Who this is for

People who want statements and proofs checked by machine: formalising a definition, lemma or paper, repairing proofs, finding what Mathlib already has, and reading what a formal statement actually says. Signals: Lean, Mathlib, Lake, tactic, `sorry`, axioms, kernel, blueprint, `exact?`, Loogle, Zulip. If the aim is a computation and no formal proof, use the subfield that owns the mathematics: `number-theory`, `algebra-geometry`, `combinatorics`. If proof theory, type theory or SAT and SMT is the object of study, use `logic-tcs`.

## Bench

No Python packages: a small driver script (run with `uv run --managed-python --script`) installs Lean into the bench folder and adds nothing to the shell profile.

The dated Bench probe reuses the toolchain, records uv 0.13.1 and Python 3.12.15, and calls every executable below. Checker binaries have no separate version claimed here: their identities are the Lean release plus the SHA256 values in the receipt.

| Tool | Version run | For |
| --- | --- | --- |
| `elan` | 4.5.0 (checksum pinned) | Installs and pins Lean toolchains, with `ELAN_HOME` inside the bench |
| Lean 4 | 4.36.0 | Elaboration and the kernel |
| Lake | 5.0.0-src+611c117 (Lean 4.36.0) | Builds |
| Bundled checkers and exporter | Lean 4.36.0 distribution, binary hashes in receipt | `leanchecker`, `leanchecker-paranoid`, `lean4lean`, `nanoda_bin`, `con-leche`, `con-ron`, `leanexport` |

Say before installing: about 665 MB downloads in total (638 MB toolchain, 2.2 MB elan and 24 MB Python), exceeding the 500 MB light-on-arrival limit, and about 3.3 GB on disk. This first light needs an exception to the light-on-arrival rule; it does not meet that rule.

Open sources, none needing an account to read: the Lean reference manual; Mathlib documentation and source; Loogle and LeanSearch; Freek Wiedijk's list of 100 theorems; the public Lean Zulip (posting is theirs to do).

AGENTS.md notes for this subfield:

- Keep `lean-toolchain` and the Mathlib commit pinned and recorded with every result.
- Every headline theorem ends with `#print axioms`. The expected list is within `propext`, `Classical.choice`, `Quot.sound`. Anything else is named and explained.
- Never change a statement to make a proof go through. Show the old and new statements side by side and ask.
- Read each statement back in words, with the definitions it uses, before calling it done.
- `native_decide` and `bv_decide` add trust in compiled code. Ask before leaving either in.
- Use the INTEGRITY.md words: proved and machine-checked, argued, supported numerically, conjectured. Anything still resting on `sorry` is not proved.

## First light

Euclid IX.20 and the irrationality of √2, proved in core Lean without Mathlib, checked on their own machine, with controls that show what a check does not say.

1. Run the receipt's script. It installs elan and Lean 4.36.0 inside the folder.
2. Lean checks `FirstLight.lean`; print the statements, the definition of `IsPrime` and the axioms.
3. Replay the compiled module with `leanchecker`, export the three theorems and hand the export to all six bundled checkers.
4. Run the controls: a false claim, a `sorry`, a `native_decide`, and statements that are true for surprising reasons.

Published: "Prime numbers are more than any assigned multitude of prime numbers" (Euclid IX.20, https://mathcs.clarku.edu/~djoyce/java/elements/bookIX/propIX20.html); both theorems appear on Formalizing 100 Theorems (https://www.cs.ru.nl/~freek/100/).

The recorded run met all six final criteria: no error or warning on the proof file; only the three standard axioms; kernel replay; negative controls; acceptance by six export checkers; the observed split on `sorry`. Outcome: **pass**, on the four criteria set in advance, (a) to (d), which the first cold run met. Checks (e) and (f) were added after that run, and (f) was written after seeing the checker behaviour it tests: (f) records an observation, it is not a test set in advance, and it is not counted toward the pass. The downloads (about 665 MB) are above this repository's usual 500 MB limit for a first result; that is a stated exception, because the Lean toolchain alone is 638 MB. The recorded cold run took 98 s, rounded up to 2 minutes. No script or criterion was changed during review.

Show the person: the two statements as Lean printed them, read aloud; then the line where an accept on a `sorry` proof sits beside the axiom list that exposes it. The square-root statement checked here is the natural-number formulation p² ≠ 2q² for q ≠ 0; its translation to irrationality in the rationals is explained in prose, not formalised in this file. These are classical theorems, formalised long ago, checked here in a fresh environment.

## Menu

### They would expect

1. "Can you formalise the statement of my theorem?" Staff writes the definitions and statement, prints what Lean elaborated, reads it back in words and tests the definitions on instances (ran: the definition of prime rejects 25).
2. "Prove this lemma." Staff writes the proof, leaves no `sorry` and prints the axioms (the first light).
3. "Is this already in Mathlib?" Staff tries `exact?`, Loogle and the docs. Ran: `exact?` found `Nat.exists_infinite_primes`. Checked by building against the found lemma.
4. "My proof broke after the update. Can you fix it?" Staff pins both versions, rebuilds, repairs the proofs and diffs the statements to show none moved.
5. "Is there a `sorry` or an extra axiom hiding anywhere?" Staff prints axioms for each headline theorem (ran: the controls).
6. "Can a referee check this without trusting your editor?" Staff exports the theorems and runs the bundled checkers with an axiom allow-list (ran: six checkers).

### They would not expect

1. "Show me my definition means the same as Mathlib's." Staff proves the equivalence. Ran: `IsPrime p` against `Nat.Prime p`, and Euclid restated in Mathlib's terms.
2. "Test my statement before anyone spends a week proving it." Staff evaluates it on instances first (ran: n² + n + 41 is first composite at n = 40).
3. "Where could this be true for a silly reason?" Staff hunts truncated subtraction, division by zero and hypotheses nothing satisfies (ran as controls).
4. "Settle this bit-level identity and tell me what I am now trusting." Staff uses `bv_decide` (ran on a 32-bit identity) and shows the native axiom it adds.
5. "Turn my informal proof into a skeleton of lemmas and keep an honest list of the open ones." Staff states each lemma with `sorry`, then closes them one at a time; the axiom list says what is left.
6. "A stranger sent a proof. Does it prove my statement and nothing weaker?" Staff writes your statement as a challenge file for `lake comparator`. Not run here: it needs a `bwrap` sandbox, so plan it on Linux.

## How this field checks work

- The kernel accepts the proof, and the axiom list is read every time.
- The statement is read by a person; definitions are tested on instances and against Mathlib's.
- Independent checkers on an export for anything that matters.
- Negative controls: a checker is trusted after it has been seen to refuse something.
- Pinned toolchain and library commit, built from a clean folder.

## Traps

- Three of the six bundled checkers exited 0 on a proof that is only `sorry` on this bench. Accepting is not the same as complete.
- `sorry` is a warning, so the build still succeeds.
- In the naturals `1 - 2 = 0`, and `5 / 0 = 0`.
- A hypothesis nothing satisfies proves anything.
- `bv_decide` adds a native axiom although no `native_decide` appears in the source.
- A proof that checks can still be of the wrong statement: quantifier order, coercions, a definition that is off by one case.
- `leanchecker --help` produced nothing in 13 minutes here. Name the module to check.
- Lean and Mathlib versions move together; a mismatch looks like broken mathematics.

## Deeper

- Mathlib, run on this bench: fetching only the cache for two modules and what they import (1,909 files) took 0.13 GB of archives and 2.07 GB on disk, about 2 minutes including sources and build, on top of the toolchain. The full cache was not fetched or measured; size it before agreeing.
- `lake comparator --paranoid` for adversarial checking, on a Linux machine.
- Formalising a whole paper: dependency graph first, then lemma by lemma, with their review of every definition.
- Contributing to Mathlib: their name, their pull request, their decision.
- Longer builds on a server of theirs, with their yes.

## Sources

- Lean: https://lean-lang.org/
- Validating a Lean proof: https://lean-lang.org/doc/reference/latest/ValidatingProofs/
- elan: https://github.com/leanprover/elan
- Lean 4.36.0 release: https://github.com/leanprover/lean4/releases/tag/v4.36.0
- Mathlib: https://github.com/leanprover-community/mathlib4
- Mathlib documentation: https://leanprover-community.github.io/mathlib4_docs/
- Loogle: https://loogle.lean-lang.org/
- LeanSearch: https://leansearch.net/
- Lean Zulip: https://leanprover.zulipchat.com/
- nanoda: https://github.com/ammkrn/nanoda_lib
- lean4lean: https://github.com/digama0/lean4lean
- con-leche: https://github.com/leanprover/con-leche
- con-ron: https://github.com/leanprover/con-ron
- Euclid IX.20: https://mathcs.clarku.edu/~djoyce/java/elements/bookIX/propIX20.html
- Formalizing 100 Theorems: https://www.cs.ru.nl/~freek/100/
