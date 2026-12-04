# Formal proof: Euclid IX.20 and the irrationality of √2 in core Lean 4

Run on 2026-12-04, macOS 26.2 arm64 (Apple M1 Pro, 10 cores, 16 GB), Python 3.12.15 (the driver only), elan 4.5.0, Lean 4.36.0 (commit 611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9), from an empty bench folder. Verdict: **pass**, on the four criteria set in advance, (a) to (d), which the first cold run met. Checks (e) and (f) were added after that run, and (f) after its behaviour was observed, so (f) records an observation and is not counted toward the pass. Downloads total about 665 MB, a stated exception to the 500 MB limit. The script and its original PASS output below remain unchanged.

## The published statements

- Euclid, Elements IX.20: "Prime numbers are more than any assigned multitude of prime numbers", read in D. E. Joyce's edition, https://mathcs.clarku.edu/~djoyce/java/elements/bookIX/propIX20.html
- "The Irrationality of the Square Root of 2" and "The Infinitude of Primes" are on Freek Wiedijk's list Formalizing 100 Theorems, https://www.cs.ru.nl/~freek/100/ , with Lean entries. Neither is new mathematics or newly formalised. The point of the run is that the person's own machine checks them from nothing and shows what the check rests on.

## What was run here

A proof file with no imports (so no Mathlib) defines `IsPrime`, proves that above every n there is a prime, proves that p² = 2q² has no solution in naturals with q ≠ 0, and proves that Euclid's number 4! + 1 = 25 is not prime. Lean elaborates it, the axiom lists are printed, `leanchecker` replays the compiled module through the kernel, and an export of the three theorems goes to the six checkers shipped in the toolchain. Controls: a false claim, a `sorry`, a `native_decide`, three statements that are true for reasons a reader might not expect, and a `sorry` proof handed to all six checkers.

What the Lean reference manual says about those checkers (https://lean-lang.org/doc/reference/latest/ValidatingProofs/): the toolchain ships the official kernel; con-leche and con-ron, described as verified kernels in Lean and Rust (https://github.com/leanprover/con-leche , https://github.com/leanprover/con-ron); lean4lean, an external, partially verified checker in Lean (https://github.com/digama0/lean4lean); and nanoda, an external checker in Rust (https://github.com/ammkrn/nanoda_lib). The toolchain also contains `leanchecker` and `leanchecker-paranoid`; both reported "Lean default kernel accepts the solution" here.

## Pass criterion, fixed before the recorded run

(a) `FirstLight.lean` elaborates with exit 0, no error and no warning; (b) the axioms of its theorems are a subset of {propext, Classical.choice, Quot.sound}; (c) `leanchecker FirstLight` replays the module with exit 0; (d) a false `decide` proof is rejected, a `sorry` proof is accepted with a warning and reports sorryAx, and a `native_decide` proof reports a native axiom; (e) all six checkers accept the export of the three theorems, nanoda being allowed only the three standard axioms; (f) on a proof that is only `sorry`, leanchecker, leanchecker-paranoid and lean4lean exit 0, nanoda with the allow-list rejects it and con-leche and con-ron decline it.

How those criteria came about: the proofs were written and debugged in a development folder first, and (a) to (d) are the conditions any run of them has to meet. (e) was added after the first cold run of (a) to (d), and the expected behaviour in (f) was written after trying the `sorry` proof on each checker once. So (f) records observed behaviour and confirms it from cold; it was not a prediction. No criterion was changed after being missed.

## How to rerun

Before starting: about 665 MB downloads (638 MB Lean, 2.2 MB elan, 24 MB Python) and about 3.3 GB on disk, above the 500 MB light-on-arrival rule. Create `work/first-light/` in an empty bench folder and save the first Python block below as `work/first-light/lean_first.py`. With `uv` available, run from the bench folder on macOS arm64 (other platforms require another elan release and checksum):

```sh
uv run --managed-python --script work/first-light/lean_first.py
```

The script has no Python dependencies. It puts elan and the toolchain in `./lean-home` and adds nothing to the shell profile.

## Script, with both Lean files inside it

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = []
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""First light, formal proof: Euclid IX.20 and the irrationality of sqrt 2 in core Lean 4,
checked by the kernel, replayed, and set against controls that show what a check does not tell you.

Everything lands in ./lean-home (the toolchain) and ./out. Nothing is added to the shell profile.

Pass criterion, fixed before running:
  (a) FirstLight.lean (no imports) elaborates with exit 0, no error and no warning;
  (b) the axioms reported for its theorems are a subset of {propext, Classical.choice, Quot.sound};
  (c) `leanchecker FirstLight` replays the compiled module through the kernel with exit 0;
  (d) controls: a false `decide` proof is rejected with an error; a `sorry` proof is accepted with a
      warning and reports sorryAx; a `native_decide` proof reports an extra native axiom;
  (e) an export of the three theorems is accepted (exit 0) by all six checkers bundled with the
      toolchain: leanchecker, leanchecker-paranoid, lean4lean, nanoda_bin (allowed only the three
      standard axioms), con-leche and con-ron;
  (f) the same six on a proof that is only `sorry`: leanchecker, leanchecker-paranoid and lean4lean
      exit 0, nanoda_bin with the axiom allow-list rejects it, con-leche and con-ron decline it.
The statements are only as good as their reading. They are read back in the receipt.
"""
import hashlib
import json
import os
import pathlib
import platform
import re
import subprocess
import sys
import tarfile
import time
import urllib.request

ELAN_URL = "https://github.com/leanprover/elan/releases/download/v4.5.0/elan-aarch64-apple-darwin.tar.gz"
ELAN_SHA256 = "168e74a381e01c4d6d322f04dc72ab08fec416cbfb3aaa7805f209231f61acf6"
TOOLCHAIN = "leanprover/lean4:v4.36.0"
STANDARD = {"propext", "Classical.choice", "Quot.sound"}

PROOFS = r"""/- Euclid IX.20 and the irrationality of √2, core Lean only (no Mathlib, no imports). -/

namespace FirstLight

/-- `p` is prime: at least 2, and its only divisors are 1 and itself. -/
def IsPrime (p : Nat) : Prop := 2 ≤ p ∧ ∀ d : Nat, d ∣ p → d = 1 ∨ d = p

def fact : Nat → Nat
  | 0 => 1
  | n + 1 => (n + 1) * fact n

theorem fact_pos : ∀ n, 0 < fact n
  | 0 => Nat.one_pos
  | n + 1 => Nat.mul_pos (Nat.succ_pos n) (fact_pos n)

theorem dvd_fact : ∀ n d : Nat, 0 < d → d ≤ n → d ∣ fact n
  | 0, d, hd, hle => by omega
  | n + 1, d, hd, hle => by
    cases Nat.lt_or_eq_of_le hle with
    | inl h =>
      exact Nat.dvd_trans (dvd_fact n d hd (Nat.le_of_lt_succ h)) (Nat.dvd_mul_left (fact n) (n + 1))
    | inr h =>
      subst h
      exact Nat.dvd_mul_right (n + 1) (fact n)

theorem exists_prime_dvd (n : Nat) (hn : 2 ≤ n) : ∃ p, IsPrime p ∧ p ∣ n := by
  induction n using Nat.strongRecOn with
  | ind n ih =>
    by_cases h : IsPrime n
    · exact ⟨n, h, Nat.dvd_refl n⟩
    · have proper : ∃ d, d ∣ n ∧ d ≠ 1 ∧ d ≠ n := by
        apply Classical.byContradiction
        intro hc
        apply h
        refine ⟨hn, fun d hd => ?_⟩
        apply Classical.byContradiction
        intro hne
        exact hc ⟨d, hd, fun e => hne (Or.inl e), fun e => hne (Or.inr e)⟩
      obtain ⟨d, hd, h1, h2⟩ := proper
      have hdle : d ≤ n := Nat.le_of_dvd (by omega) hd
      have hd0 : d ≠ 0 := by
        intro e
        subst e
        have := Nat.eq_zero_of_zero_dvd hd
        omega
      obtain ⟨p, hp, hpd⟩ := ih d (by omega) (by omega)
      exact ⟨p, hp, Nat.dvd_trans hpd hd⟩

/-- Euclid, Elements IX.20: above every `n` there is a prime. -/
theorem exists_prime_gt (n : Nat) : ∃ p, n < p ∧ IsPrime p := by
  have h2 : 2 ≤ fact n + 1 := by
    have := fact_pos n
    omega
  obtain ⟨p, hp, hpd⟩ := exists_prime_dvd _ h2
  refine ⟨p, ?_, hp⟩
  apply Classical.byContradiction
  intro hle
  have hp2 := hp.1
  have hpf : p ∣ fact n := dvd_fact n p (by omega) (by omega)
  have h1 : p ∣ 1 := (Nat.dvd_add_iff_right hpf).mpr hpd
  have := Nat.le_of_dvd Nat.one_pos h1
  omega

theorem even_of_sq_even (n : Nat) (h : n * n % 2 = 0) : n % 2 = 0 := by
  rw [Nat.mul_mod] at h
  have : n % 2 = 0 ∨ n % 2 = 1 := by omega
  cases this with
  | inl h0 => exact h0
  | inr h1 =>
    rw [h1] at h
    exact absurd h (by decide)

/-- Infinite descent: `p² = 2q²` in the naturals forces `q = 0`. -/
theorem sq_eq_two_sq : ∀ p q : Nat, p * p = 2 * (q * q) → q = 0 := by
  intro p
  induction p using Nat.strongRecOn with
  | ind p ih =>
    intro q h
    apply Classical.byContradiction
    intro hq
    have hp : p % 2 = 0 := even_of_sq_even p (by omega)
    obtain ⟨k, hk⟩ : ∃ k, p = 2 * k := ⟨p / 2, by omega⟩
    have h1 : q * q = 2 * (k * k) := by
      have e : 2 * k * (2 * k) = 2 * (2 * (k * k)) := by
        rw [Nat.mul_assoc, Nat.mul_left_comm k 2 k]
      rw [hk, e] at h
      omega
    have hqq : 0 < q * q := Nat.mul_pos (by omega) (by omega)
    have hqp : q < p := by
      apply Classical.byContradiction
      intro hle
      have : p * p ≤ q * q := Nat.mul_le_mul (by omega) (by omega)
      omega
    have hk0 : k = 0 := ih q hqp k h1
    subst hk0
    omega

/-- No rational number squares to 2, stated on numerators and denominators. -/
theorem sqrt_two_irrational : ¬ ∃ p q : Nat, q ≠ 0 ∧ p * p = 2 * (q * q) :=
  fun ⟨p, q, hq, h⟩ => hq (sq_eq_two_sq p q h)

/-- A control on the definition: Euclid's number `4! + 1 = 25` is not itself prime. -/
theorem euclid_number_need_not_be_prime : ¬ IsPrime (fact 4 + 1) := by
  intro h
  have h5 : (5 : Nat) ∣ fact 4 + 1 := ⟨5, by decide⟩
  cases h.2 5 h5 with
  | inl e => exact absurd e (by decide)
  | inr e => exact absurd e (by decide)

end FirstLight

#check @FirstLight.exists_prime_gt
#check @FirstLight.sqrt_two_irrational
#print FirstLight.IsPrime
#print axioms FirstLight.exists_prime_gt
#print axioms FirstLight.sqrt_two_irrational
#print axioms FirstLight.euclid_number_need_not_be_prime
"""

CONTROLS = r"""/- Controls. The first theorem must be REJECTED. The rest are accepted, and each one is a warning
   about reading statements and axiom lists. -/

-- 1. A false statement: `decide` must refuse it.
theorem should_fail : (2 : Nat) ^ 5 + 1 = 32 := by decide

-- 2. An unfinished proof is accepted with a warning. The axiom list gives it away.
theorem unfinished (n : Nat) : n * n % 4 ≠ 3 := by sorry
#print axioms unfinished

-- 3. Trusting the compiler is an extra axiom, visible only here.
theorem by_compiler : (List.range 1000).foldl (· + ·) 0 = 499500 := by native_decide
#print axioms by_compiler

-- 4. Proved, and not what a mathematician would read.
theorem truncated_subtraction : (1 : Nat) - 2 = 0 := rfl
theorem division_by_zero : (5 : Nat) / 0 = 0 := rfl
theorem vacuous (n : Nat) (h : n < 0) : n = 37 := absurd h (Nat.not_lt_zero n)
#print axioms vacuous
"""

start = time.time()
here = pathlib.Path.cwd()
home, out = here / "lean-home", here / "out"
out.mkdir(exist_ok=True)
env = dict(os.environ, ELAN_HOME=str(home), PATH=f"{home / 'bin'}:{os.environ['PATH']}")
result = []


def run(label, cmd, cwd=out, extra=None, quiet=False):
    t = time.time()
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=dict(env, **(extra or {})))
    text = (p.stdout + p.stderr).strip()
    print(f"--- {label}: exit {p.returncode}, {time.time() - t:.1f} s", flush=True)
    if text and not quiet:
        print(text[-3000:], flush=True)
    return p.returncode, text


def check(name, ok):
    result.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name, flush=True)


if platform.system() != "Darwin" or platform.machine() != "arm64":
    sys.exit("this script pins the macOS arm64 elan release; take the matching release for another machine")
tarball = here / "elan.tar.gz"
if not tarball.exists():
    with urllib.request.urlopen(urllib.request.Request(ELAN_URL, headers={"User-Agent": "bench-fetch"}), timeout=300) as r:
        tarball.write_bytes(r.read())
digest = hashlib.sha256(tarball.read_bytes()).hexdigest()
print("elan 4.5.0 tarball sha256", digest)
if digest != ELAN_SHA256:
    sys.exit("elan checksum differs from the pinned one")
(here / "elan-init-dir").mkdir(exist_ok=True)
with tarfile.open(tarball) as tf:
    tf.extractall(here / "elan-init-dir", filter="data")
run("elan-init", [str(here / "elan-init-dir" / "elan-init"), "-y", "--no-modify-path", "--default-toolchain", "none"], here, quiet=True)
code, _ = run(f"install {TOOLCHAIN}", [str(home / "bin" / "elan"), "toolchain", "install", TOOLCHAIN], here, quiet=True)
if code:
    sys.exit("toolchain install failed")
run("default toolchain", [str(home / "bin" / "elan"), "default", TOOLCHAIN], here, quiet=True)
run("lean --version", [str(home / "bin" / "lean"), "--version"])
print(f"toolchain ready at {time.time() - start:.1f} s", flush=True)

(out / "FirstLight.lean").write_text(PROOFS)
(out / "Controls.lean").write_text(CONTROLS)
lean = str(home / "bin" / "lean")

code, text = run("lean FirstLight.lean", [lean, "-o", "FirstLight.olean", "FirstLight.lean"])
check("(a) FirstLight elaborates with no error and no warning",
      code == 0 and not re.search(r"\b(error|warning)\b:", text))
lists = re.findall(r"'FirstLight\.(\w+)' (?:depends on axioms: \[(.*?)\]|does not depend on any axioms)", text, flags=re.S)
used = {name: {a.strip() for a in body.split(",") if a.strip()} for name, body in lists}
check(f"(b) axioms of {len(used)} theorems within {sorted(STANDARD)}",
      len(used) == 3 and all(axioms <= STANDARD for axioms in used.values()))

code, _ = run("leanchecker FirstLight", [str(home / "bin" / "leanchecker"), "FirstLight"], extra={"LEAN_PATH": str(out)})
check("(c) leanchecker replays FirstLight through the kernel", code == 0)

code, text = run("lean Controls.lean (expected to fail)", [lean, "Controls.lean"])
check("(d1) the false `decide` proof is rejected", code != 0 and re.search(r"Controls\.lean:5:\d+: error", text)
      and len(re.findall(r": error", text)) == 1)
check("(d2) `sorry` is only a warning, and the axiom list says sorryAx",
      "declaration uses `sorry`" in text and re.search(r"'unfinished' depends on axioms: \[sorryAx\]", text))
check("(d3) `native_decide` adds a native axiom", re.search(r"'by_compiler' depends on axioms: \[[^\]]*_native", text))

tools = home / "toolchains" / "leanprover--lean4---v4.36.0" / "bin"
THEOREMS = ["FirstLight.exists_prime_gt", "FirstLight.sqrt_two_irrational", "FirstLight.euclid_number_need_not_be_prime"]
UNFINISHED = "theorem unfinished (n : Nat) : n * n % 4 ≠ 3 := by sorry\n"


def checkers(module, constants):
    """Export the constants of a compiled module and hand the export to each bundled checker."""
    export = out / f"{module}.ndjson"
    p = subprocess.run([str(tools / "leanexport"), module, "--", *constants], capture_output=True, cwd=out,
                       env=dict(env, LEAN_PATH=str(out), PATH=f"{tools}:{os.environ['PATH']}"))
    export.write_bytes(p.stdout)
    print(f"--- leanexport {module}: exit {p.returncode}, {len(p.stdout)} bytes", flush=True)
    config = out / f"{module}.nanoda.json"
    config.write_text(json.dumps({"use_stdin": False, "export_file_path": str(export),
                                  "permitted_axioms": sorted(STANDARD), "unpermitted_axiom_hard_error": True,
                                  "num_threads": 4, "nat_extension": True, "string_extension": True,
                                  "print_success_message": True}))
    commands = {
        "leanchecker": [tools / "leanchecker", "--from-export", export],
        "leanchecker-paranoid": [tools / "leanchecker-paranoid", "--from-export", export],
        "lean4lean": [tools / "lean4lean", "--import", export],
        "nanoda_bin": [tools / "nanoda_bin", config],
        "con-leche": [tools / "con-leche", export],
        "con-ron": [tools / "con-ron", export],
    }
    return {name: run(f"{name} on {module}", [str(c) for c in cmd])[0] for name, cmd in commands.items()}


codes = checkers("FirstLight", THEOREMS)
check(f"(e) all six checkers accept the three theorems {codes}", len(codes) == 6 and not any(codes.values()))

(out / "Unfinished.lean").write_text(UNFINISHED)
run("lean Unfinished.lean (a proof that is only `sorry`)", [lean, "-o", "Unfinished.olean", "Unfinished.lean"])
codes = checkers("Unfinished", ["unfinished"])
check(f"(f) on the `sorry` proof {codes}",
      all(codes[n] == 0 for n in ("leanchecker", "leanchecker-paranoid", "lean4lean"))
      and all(codes[n] != 0 for n in ("nanoda_bin", "con-leche", "con-ron")))

ok = all(result)
print(f"\nwall {time.time() - start:.1f} s   VERDICT: {'PASS' if ok else 'FAIL'}")
sys.exit(0 if ok else 1)
```

## Output

```text
elan 4.5.0 tarball sha256 168e74a381e01c4d6d322f04dc72ab08fec416cbfb3aaa7805f209231f61acf6
--- elan-init: exit 0, 0.3 s
--- install leanprover/lean4:v4.36.0: exit 0, 68.8 s
--- default toolchain: exit 0, 0.0 s
--- lean --version: exit 0, 0.1 s
Lean (version 4.36.0, arm64-apple-darwin24.6.0, commit 611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9, Release)
toolchain ready at 70.1 s
--- lean FirstLight.lean: exit 0, 2.8 s
FirstLight.exists_prime_gt : ∀ (n : Nat), ∃ p, n < p ∧ FirstLight.IsPrime p
FirstLight.sqrt_two_irrational : ¬∃ p q, q ≠ 0 ∧ p * p = 2 * (q * q)
def FirstLight.IsPrime : Nat → Prop :=
fun p => 2 ≤ p ∧ ∀ (d : Nat), d ∣ p → d = 1 ∨ d = p
'FirstLight.exists_prime_gt' depends on axioms: [propext, Classical.choice, Quot.sound]
'FirstLight.sqrt_two_irrational' depends on axioms: [propext, Classical.choice, Quot.sound]
'FirstLight.euclid_number_need_not_be_prime' does not depend on any axioms
PASS (a) FirstLight elaborates with no error and no warning
PASS (b) axioms of 3 theorems within ['Classical.choice', 'Quot.sound', 'propext']
--- leanchecker FirstLight: exit 0, 1.5 s
PASS (c) leanchecker replays FirstLight through the kernel
--- lean Controls.lean (expected to fail): exit 1, 0.3 s
Controls.lean:5:51: error: Tactic `decide` proved that the proposition
  2 ^ 5 + 1 = 32
is false
Controls.lean:8:8: warning: declaration uses `sorry`
'unfinished' depends on axioms: [sorryAx]
'by_compiler' depends on axioms: [by_compiler._native.native_decide.ax_1_1]
'vacuous' does not depend on any axioms
PASS (d1) the false `decide` proof is rejected
PASS (d2) `sorry` is only a warning, and the axiom list says sorryAx
PASS (d3) `native_decide` adds a native axiom
--- leanexport FirstLight: exit 0, 4859467 bytes
--- leanchecker on FirstLight: exit 0, 0.4 s
Lean default kernel accepts the solution
--- leanchecker-paranoid on FirstLight: exit 0, 0.9 s
Lean default kernel accepts the solution
--- lean4lean on FirstLight: exit 0, 9.3 s
checked 1473 declarations
--- nanoda_bin on FirstLight: exit 0, 0.9 s
Checked 1642 declarations with no typechecker errors, 1 pretty printer errors: [
    "Unable to print axioms",
]
--- con-leche on FirstLight: exit 0, 5.2 s
con-leche: accepted 1472 declarations (--verified)
con-leche: 1 inductive blocks modelled in-process: Lean.Syntax (30 generated records, checked by the fold as declarations and not counted as records of the file)
--- con-ron on FirstLight: exit 0, 2.1 s
con-ron: accepted 1472 declarations (--verified)
con-ron: 1 inductive blocks modelled in-process: Lean.Syntax (30 generated records, checked by the fold as declarations and not counted as records of the file)
PASS (e) all six checkers accept the three theorems {'leanchecker': 0, 'leanchecker-paranoid': 0, 'lean4lean': 0, 'nanoda_bin': 0, 'con-leche': 0, 'con-ron': 0}
--- lean Unfinished.lean (a proof that is only `sorry`): exit 0, 0.3 s
Unfinished.lean:1:8: warning: declaration uses `sorry`
--- leanexport Unfinished: exit 0, 598002 bytes
--- leanchecker on Unfinished: exit 0, 0.1 s
Lean default kernel accepts the solution
--- leanchecker-paranoid on Unfinished: exit 0, 0.1 s
Lean default kernel accepts the solution
--- lean4lean on Unfinished: exit 0, 0.1 s
checked 298 declarations
--- nanoda_bin on Unfinished: exit 1, 0.0 s
Error: export file declares unpermitted axiom "sorryAx"

run with `-h` or `--help` for help
--- con-leche on Unfinished: exit 2, 0.2 s
con-leche: declined (296 declarations checked, 1 skipped for tolerated axioms) (--verified): 1 via sorryAx; first skipped: unfinished
--- con-ron on Unfinished: exit 2, 0.2 s
con-ron: declined (296 declarations checked, 1 skipped for tolerated axioms) (--verified): 1 via sorryAx; first skipped: unfinished
PASS (f) on the `sorry` proof {'leanchecker': 0, 'leanchecker-paranoid': 0, 'lean4lean': 0, 'nanoda_bin': 1, 'con-leche': 2, 'con-ron': 2}

wall 95.7 s   VERDICT: PASS
real 98.19
user 14.91
sys 15.69
exit 0
```

## Reading the result

- Checked by the kernel: the three theorems, as stated in the file, from the axioms listed. The same export was accepted by the other bundled checkers.
- What the check does not do: say that the statement is the one you meant. The readings, done by hand: `exists_prime_gt` says that for every natural n some p > n satisfies `IsPrime p`; `IsPrime p` is 2 ≤ p together with "every divisor is 1 or p"; `sqrt_two_irrational` says no naturals p, q with q ≠ 0 have p·p = 2·(q·q). The last is the usual statement about rationals once a rational is written as ±p/q; that step is not in the file.
- `exists_prime_gt` uses `Classical.choice`: the proof argues by contradiction and does not compute the prime.
- Three of the six checkers exited 0 on a proof that is only `sorry`, because `sorryAx` is an axiom like any other to them. An accept means something only next to the axiom list or an allow-list.
- The controls `1 - 2 = 0` and `5 / 0 = 0` are theorems about natural numbers in Lean, and the vacuous one proves `n = 37` from the impossible hypothesis `n < 0`.
- nanoda also printed "1 pretty printer errors: Unable to print axioms" while reporting no typechecker errors; it was not asked to print any declaration, and the cause was not looked into.

## Mathlib, run afterwards (Deeper step, its own criterion)

Run in the same bench against the same toolchain. Needs git. Verdict: **pass**.

```sh
uv run --managed-python --script work/lean_mathlib.py work/first-light
```

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = []
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Deeper step: connect the core-Lean first light to Mathlib, fetching only the cache it needs.

usage: uv run --managed-python --script lean_mathlib.py <the first-light folder>

Needs git. Writes ../mathlib-bridge and ../mathlib-cache next to the first-light folder.

Pass criterion, fixed before running:
  (1) `lake update` and a cache fetch limited to the two imported Mathlib modules exit 0;
  (2) `lake build Bridge` exits 0 with no error: this definition of prime is equivalent to Mathlib's
      Nat.Prime, and Euclid's theorem restated in Mathlib's terms follows from the first light;
  (3) the axioms of both bridge theorems and of Mathlib's irrational_sqrt_two are within
      {propext, Classical.choice, Quot.sound}.
"""
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time

STANDARD = {"propext", "Classical.choice", "Quot.sound"}
MODULES = ["Mathlib.Data.Nat.Prime.Infinite", "Mathlib.NumberTheory.Real.Irrational"]
LAKEFILE = """name = "mathcheck"
defaultTargets = ["Bridge"]

[[require]]
name = "mathlib"
git = "https://github.com/leanprover-community/mathlib4"
rev = "v4.36.0"

[[lean_lib]]
name = "FirstLight"

[[lean_lib]]
name = "Bridge"
"""
BRIDGE = """import FirstLight
import Mathlib.Data.Nat.Prime.Infinite
import Mathlib.NumberTheory.Real.Irrational

/-- The first light's own definition of a prime says what Mathlib's says. -/
theorem isPrime_iff_natPrime (p : ℕ) : FirstLight.IsPrime p ↔ Nat.Prime p := Nat.prime_def.symm

theorem euclid_in_mathlib_terms (n : ℕ) : ∃ p, n ≤ p ∧ Nat.Prime p := by
  obtain ⟨p, hlt, hp⟩ := FirstLight.exists_prime_gt n
  exact ⟨p, Nat.le_of_lt hlt, (isPrime_iff_natPrime p).mp hp⟩

#check @Nat.exists_infinite_primes
#check @irrational_sqrt_two
#print axioms isPrime_iff_natPrime
#print axioms euclid_in_mathlib_terms
#print axioms irrational_sqrt_two
"""
SEARCH = """import Mathlib.Data.Nat.Prime.Infinite

example (n : ℕ) : ∃ p, n ≤ p ∧ Nat.Prime p := by exact?
"""

start = time.time()
first = pathlib.Path(sys.argv[1]).resolve()
work, cache = first.parent / "mathlib-bridge", first.parent / "mathlib-cache"
home = first / "lean-home"
work.mkdir()
env = dict(os.environ, ELAN_HOME=str(home), PATH=f"{home / 'bin'}:{os.environ['PATH']}",
           MATHLIB_CACHE_DIR=str(cache), MATHLIB_NO_CACHE_ON_UPDATE="1")
shutil.copy(first / "out" / "FirstLight.lean", work / "FirstLight.lean")
(work / "lakefile.toml").write_text(LAKEFILE)
(work / "lean-toolchain").write_text("leanprover/lean4:v4.36.0\n")
(work / "Bridge.lean").write_text(BRIDGE)
(work / "Search.lean").write_text(SEARCH)
result = []


def size(path):
    total = 0
    for root, _, files in os.walk(path):
        for name in files:
            total += os.lstat(os.path.join(root, name)).st_blocks * 512
    return total / 1e9


def run(label, cmd, tail=2500):
    t = time.time()
    p = subprocess.run(cmd, cwd=work, capture_output=True, text=True, env=env)
    text = (p.stdout + p.stderr).strip()
    print(f"--- {label}: exit {p.returncode}, {time.time() - t:.1f} s", flush=True)
    print(text[-tail:], flush=True)
    return p.returncode, text


def check(name, ok):
    result.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name, flush=True)


lake = str(home / "bin" / "lake")
free = shutil.disk_usage(work).free / 1e9
print(f"free disk before {free:.1f} GB", flush=True)
if free < 6:
    sys.exit("less than 6 GB free; not fetching Mathlib")
c1, _ = run("lake update", [lake, "update"], 1200)
print(f"sources: {size(work / '.lake' / 'packages'):.2f} GB on disk", flush=True)
c2, _ = run("lake exe cache get (two modules and what they import)", [lake, "exe", "cache", "get", *MODULES], 1200)
check("(1) update and targeted cache fetch", c1 == 0 and c2 == 0)
print(f"cache archive folder: {size(cache):.2f} GB on disk", flush=True)
code, text = run("lake build Bridge", [lake, "build", "Bridge"], 3500)
check("(2) the bridge builds with no error", code == 0 and not re.search(r"^error", text, flags=re.M))
lists = re.findall(r"'(\w+)' (?:depends on axioms: \[(.*?)\]|does not depend on any axioms)", text, flags=re.S)
used = {n: {a.strip() for a in body.split(",") if a.strip()} for n, body in lists}
want = ("isPrime_iff_natPrime", "euclid_in_mathlib_terms", "irrational_sqrt_two")
check("(3) axioms within the standard three", all(n in used and used[n] <= STANDARD for n in want))
rev = subprocess.run(["git", "-C", str(work / ".lake" / "packages" / "mathlib"), "rev-parse", "HEAD"],
                     capture_output=True, text=True).stdout.strip()
print("mathlib commit", rev)
run("search a statement with exact? (not part of the criterion)", [lake, "env", "lean", "Search.lean"], 800)
print(f"on disk: bridge project with sources and unpacked cache {size(work):.2f} GB, cache archives {size(cache):.2f} GB, toolchain {size(home):.2f} GB")
ok = all(result)
print(f"\nwall {time.time() - start:.1f} s   VERDICT: {'PASS' if ok else 'FAIL'}")
sys.exit(0 if ok else 1)
```

```text
free disk before 15.6 GB
--- lake update: exit 0, 47.1 s
0f3520daeac2d9310ff25b7a877a0e5cdaa203' from https://github.com/leanprover-community/ProofWidgets4
info: proofwidgets: checking out revision '2f0f3520daeac2d9310ff25b7a877a0e5cdaa203'
info: aesop: materializing new dependency
info: aesop: fetching revision '66ff77cf0c4c898799e4b94d14db55f7a02d0c5a' from https://github.com/leanprover-community/aesop
info: aesop: checking out revision '66ff77cf0c4c898799e4b94d14db55f7a02d0c5a'
info: Qq: materializing new dependency
info: Qq: fetching revision 'ff055a2fcc835935e0ae607339b455a5f5896b4b' from https://github.com/leanprover-community/quote4
info: Qq: checking out revision 'ff055a2fcc835935e0ae607339b455a5f5896b4b'
info: batteries: materializing new dependency
info: batteries: fetching revision 'b4b25a3886a16daacaf6615c2eea7170a6e8f458' from https://github.com/leanprover-community/batteries
info: batteries: checking out revision 'b4b25a3886a16daacaf6615c2eea7170a6e8f458'
info: Cli: materializing new dependency
info: Cli: fetching revision '50810f72af7618bee62fe9800dc26e806c188703' from https://github.com/leanprover/lean4-cli
info: Cli: checking out revision '50810f72af7618bee62fe9800dc26e806c188703'
info: mathlib: running post-update hooks
sources: 0.20 GB on disk
--- lake exe cache get (two modules and what they import): exit 0, 41.4 s
empted 1509/1909 = 79%, 464 KB/s]
Downloaded: 1909 file(s) [attempted 1909/1909 = 100%, 131 KB/s]
Still decompressing downloaded files...
PASS (1) update and targeted cache fetch
cache archive folder: 0.13 GB on disk
--- lake build Bridge: exit 0, 23.0 s
ℹ [2682/3025] Built FirstLight (813ms)
info: FirstLight.lean:112:0: FirstLight.exists_prime_gt : ∀ (n : Nat), ∃ p, n < p ∧ FirstLight.IsPrime p
info: FirstLight.lean:113:0: FirstLight.sqrt_two_irrational : ¬∃ p q, q ≠ 0 ∧ p * p = 2 * (q * q)
info: FirstLight.lean:114:0: def FirstLight.IsPrime : Nat → Prop :=
fun p => 2 ≤ p ∧ ∀ (d : Nat), d ∣ p → d = 1 ∨ d = p
info: FirstLight.lean:115:0: 'FirstLight.exists_prime_gt' depends on axioms: [propext, Classical.choice, Quot.sound]
info: FirstLight.lean:116:0: 'FirstLight.sqrt_two_irrational' depends on axioms: [propext, Classical.choice, Quot.sound]
info: FirstLight.lean:117:0: 'FirstLight.euclid_number_need_not_be_prime' does not depend on any axioms
⚠ [3836/3838] Built Bridge (16s)
warning: Bridge.lean: imports `Mathlib.Data.Nat.Prime.Infinite` from package `mathlib`, which is designed for use with the module system; consider adding `module` to the start of this file
warning: Bridge.lean: imports `Mathlib.NumberTheory.Real.Irrational` from package `mathlib`, which is designed for use with the module system; consider adding `module` to the start of this file
info: Bridge.lean:12:0: Nat.exists_infinite_primes : ∀ (n : ℕ), ∃ p, n ≤ p ∧ Nat.Prime p
info: Bridge.lean:13:0: irrational_sqrt_two : Irrational √2
info: Bridge.lean:14:0: 'isPrime_iff_natPrime' depends on axioms: [propext]
info: Bridge.lean:15:0: 'euclid_in_mathlib_terms' depends on axioms: [propext, Classical.choice, Quot.sound]
info: Bridge.lean:16:0: 'irrational_sqrt_two' depends on axioms: [propext, Classical.choice, Quot.sound]
⚠ [3837/3838] Ran Bridge:irArts
warning: Bridge.lean: imports `Mathlib.Data.Nat.Prime.Infinite` from package `mathlib`, which is designed for use with the module system; consider adding `module` to the start of this file
warning: Bridge.lean: imports `Mathlib.NumberTheory.Real.Irrational` from package `mathlib`, which is designed for use with the module system; consider adding `module` to the start of this file
Build completed successfully (3838 jobs).
PASS (2) the bridge builds with no error
PASS (3) axioms within the standard three
mathlib commit fc4f59e577feb1a4956671bc04ac18aaaf8cd842
--- search a statement with exact? (not part of the criterion): exit 0, 8.6 s
Try this:
  [apply] exact Nat.exists_infinite_primes n
on disk: bridge project with sources and unpacked cache 2.07 GB, cache archives 0.13 GB, toolchain 3.31 GB

wall 121.5 s   VERDICT: PASS
real 121.66
user 32.38
sys 64.88
exit 0
```

The cache fetch was limited to the two imported modules and their imports: 1,909 files, 0.13 GB of archives. The project with sources and unpacked cache took 2.07 GB, and the whole step 122 s. The full Mathlib cache was not fetched and its size was not measured.

## Checks behind the pack's menu (same session, same toolchain)

```lean
/- Checks behind the formalization pack's menu. Core Lean only. -/
import Std.Tactic.BVDecide

def isPrimeB (n : Nat) : Bool := decide (2 ≤ n) && (List.range' 2 (n - 2)).all (fun d => n % d != 0)

-- Test a statement before trying to prove it: Euler's n² + n + 41.
#eval (List.range 200).find? (fun n => !isPrimeB (n * n + n + 41))

theorem euler_polynomial_fails : isPrimeB (40 * 40 + 40 + 41) = false := by decide +kernel
#print axioms euler_polynomial_fails

-- A statement that reads true and is false in the naturals.
theorem pred_succ_is_false : ¬ ∀ n : Nat, n - 1 + 1 = n := fun h => absurd (h 0) (by decide)
#print axioms pred_succ_is_false

-- A finite word identity settled by the bundled SAT solver, and what the axiom list then says.
theorem and_pred_clears_bit (x : BitVec 32) : (x &&& (x - 1)) &&& 1 = 0 := by bv_decide
#print axioms and_pred_clears_bit

-- Let Lean look for the lemma in core.
example (a b : Nat) (h : a ∣ b) (hb : 0 < b) : a ≤ b := by exact?
```

```text
some 40
'euler_polynomial_fails' does not depend on any axioms
'pred_succ_is_false' does not depend on any axioms
'and_pred_clears_bit' depends on axioms: [propext,
 Classical.choice,
 Quot.sound,
 and_pred_clears_bit._native.bv_decide.ax_1_5]
Try this:
  [apply] exact Nat.le_of_dvd hb h
```

`bv_decide` settled the bit-level identity and added an axiom ending `_native.bv_decide`, so that theorem trusts compiled code and not the kernel alone.

`lake comparator`, which the reference manual recommends for judging a stranger's proof against your statement, was not run: the bundled source says it sandboxes with `bwrap`, which this machine does not have.

## Earlier runs

- An earlier cold run of criteria (a) to (d) alone, on the same day, passed them in 92 s; its log is superseded by the run above.
- Running `leanchecker --help` on this toolchain had produced no output after 13 minutes and was stopped. Name the modules.

## Wall-clock

98 s (2 minutes, rounded up) for the one command on the laptop's internal SSD, with empty uv and Python caches, while other jobs held the load average between 35 and 65. About 69 s of that was downloading and unpacking the toolchain. Downloads: the Lean 4.36.0 macOS arm64 release is 637,952,376 bytes (https://github.com/leanprover/lean4/releases/tag/v4.36.0), plus 2.2 MB for elan (https://github.com/leanprover/elan/releases/tag/v4.5.0) and 24 MB of Python. **That is over the 500 MB light-on-arrival limit, by the size of the toolchain alone.** The first-light folder is about 3.3 GB afterwards. No account, key or administrator access.

## Second-agent review, 2026-12-04

Opened Joyce's Euclid IX.20: "Prime numbers are more than any assigned multitude of prime numbers." Opened Wiedijk's list, entries 1 (irrationality of sqrt 2) and 11 (infinitude of primes), both with Lean entries. These are textbook theorems, not new mathematics. Read the Lean definitions and statements against the printed output: the second theorem is the natural-number formulation; the rational-number translation is not a checked theorem in this file.

All six checks are supported by the output. The reviewer first marked this partial because (e) and (f) were added after the first cold run. The lead set it back to pass on 2026-12-04: partial means a criterion set in advance was missed, or was set after the result was seen and then counted. Criteria (a) to (d) were set in advance and met; (e) and (f) are extra checks, disclosed as added later, and (f) is not counted. The script and PASS log remain unchanged. The download size is a stated exception to the 500 MB limit, not a failed result. The public GitHub release API confirms the macOS arm64 toolchain asset is 637952376 bytes. Total downloads of about 665 MB and about 3.3 GB installed are now stated before setup on pack and page.

Every numerical value in First light and the page's firstLight block traces to printed output or its wall-clock/size records; 98.19 s rounds up to two minutes. All Sources and page bench/data URLs were opened. Zulip returned an unsupported-browser/error shell, so its readable public chat was not verified. The other links resolve. No plot is intended. The exact uv version and installation are absent, and the supplementary Lean menu file has no exact run command. Mathlib is a separate, measured Deeper installation, not part of the initial bench. nanoda's reported pretty-printer error remains unexplained. No install, rerun, script or criterion edit was done in review.


## Bench probe

Dated 2026-12-04. These are warm rework probes, not measurements of the first cold result. The original measured cold time and `minutes` are unchanged. Run commands from the bench root, with one shared uv cache at `../shared-uv-cache`, managed Python at `uv-python`, and `MPLCONFIGDIR` / `XDG_CACHE_HOME` at `rework/mpl` / `rework/cache`. uv's version is printed in the output. uv itself is a prerequisite; installing uv is not part of this probe.

The probe reuses the retained elan/Lean toolchain and copies the original FirstLight proof source into a fresh output folder. There is no toolchain download and no Mathlib run. Save the supplementary Lean block recorded earlier as `dev/lean-bench/Bench.lean`; the exact fresh call is in the output. The export checker versions are identified by their Lean 4.36.0 distribution and individual binary SHA256 values, not invented independent version numbers. The lead's pass outcome is retained. The nanoda message below is reproduced exactly and remains unexplained; exit 0 and its no-typechecker-errors statement do not explain the pretty-printer failure.

```sh
uv run --managed-python --script rework/formalization/bench_probe.py
```

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = []
# ///
import hashlib
import json
import os
import platform
import shutil
import subprocess
from pathlib import Path

print("Python", platform.python_version(), flush=True)
subprocess.run(["uv", "--version"], check=True)
home = Path("cold/formalization-20261204-021721/work/first-light/lean-home").resolve()
original = home.parent / "out"
tools = home / "toolchains/leanprover--lean4---v4.36.0/bin"
out = Path("rework/formalization/out").resolve()
out.mkdir(parents=True, exist_ok=True)
env = dict(os.environ, ELAN_HOME=str(home), LEAN_PATH=str(out), PATH=f"{tools}:{home / 'bin'}:{os.environ['PATH']}")

def run(label, args, allowed=(0,)):
    p = subprocess.run(list(map(str, args)), cwd=out, env=env, capture_output=True, text=True, timeout=120)
    print(label, "exit", p.returncode, flush=True)
    print((p.stdout + p.stderr).strip(), flush=True)
    assert p.returncode in allowed, (label, p.returncode)
    return p

for tool in ("elan", "lean", "lake"):
    run(tool + " --version", [home / "bin" / tool, "--version"])
shutil.copy(original / "FirstLight.lean", out / "FirstLight.lean")
run("lean -o FirstLight.olean FirstLight.lean", [tools / "lean", "-o", "FirstLight.olean", "FirstLight.lean"])
run("leanchecker FirstLight", [tools / "leanchecker", "FirstLight"])
constants = ["FirstLight.exists_prime_gt", "FirstLight.sqrt_two_irrational", "FirstLight.euclid_number_need_not_be_prime"]
p = subprocess.run([str(tools / "leanexport"), "FirstLight", "--", *constants], cwd=out, env=env, capture_output=True, check=True, timeout=120)
export = out / "FirstLight.ndjson"
export.write_bytes(p.stdout)
print("leanexport: exit 0; bytes", len(p.stdout), flush=True)
config = out / "nanoda.json"
config.write_text(json.dumps({"use_stdin":False, "export_file_path":str(export), "permitted_axioms":["propext","Classical.choice","Quot.sound"], "unpermitted_axiom_hard_error":True, "num_threads":1, "nat_extension":True, "string_extension":True, "print_success_message":True}))
commands = {
    "leanchecker": ["--from-export", export],
    "leanchecker-paranoid": ["--from-export", export],
    "lean4lean": ["--import", export],
    "nanoda_bin": [config],
    "con-leche": [export],
    "con-ron": [export],
}
for name in ("leanexport", *commands):
    print(name, "bundled with Lean 4.36.0; binary sha256", hashlib.sha256((tools / name).read_bytes()).hexdigest(), flush=True)
for name, args in commands.items():
    run(name + " FirstLight export", [tools / name, *args])
shutil.copy(Path("dev/lean-bench/Bench.lean").resolve(), out / "Bench.lean")
run("lean Bench.lean (supplementary menu checks)", [tools / "lean", "Bench.lean"])
print("No toolchain download and no Mathlib run.", flush=True)
```

```text
Python 3.12.15
uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
elan --version exit 0
elan 4.5.0 (36ddaff58 2026-11-30)
lean --version exit 0
Lean (version 4.36.0, arm64-apple-darwin24.6.0, commit 611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9, Release)
lake --version exit 0
Lake version 5.0.0-src+611c117 (Lean version 4.36.0)
lean -o FirstLight.olean FirstLight.lean exit 0
FirstLight.exists_prime_gt : ∀ (n : Nat), ∃ p, n < p ∧ FirstLight.IsPrime p
FirstLight.sqrt_two_irrational : ¬∃ p q, q ≠ 0 ∧ p * p = 2 * (q * q)
def FirstLight.IsPrime : Nat → Prop :=
fun p => 2 ≤ p ∧ ∀ (d : Nat), d ∣ p → d = 1 ∨ d = p
'FirstLight.exists_prime_gt' depends on axioms: [propext, Classical.choice, Quot.sound]
'FirstLight.sqrt_two_irrational' depends on axioms: [propext, Classical.choice, Quot.sound]
'FirstLight.euclid_number_need_not_be_prime' does not depend on any axioms
leanchecker FirstLight exit 0

leanexport: exit 0; bytes 4859467
leanexport bundled with Lean 4.36.0; binary sha256 f636fac376b5e32381aa32aa90e4a51e4092176b2a9ad28bc7d7c74d61237897
leanchecker bundled with Lean 4.36.0; binary sha256 30ef5b70a29002c8835d6a44979876daad8c75380b7a95c05720750f403a0092
leanchecker-paranoid bundled with Lean 4.36.0; binary sha256 668a0fbbd98996db5b1ef210386baf2304ad37562893625e105810e531b5c481
lean4lean bundled with Lean 4.36.0; binary sha256 5d9522abac7f701e7b5324c96b0be5b0091d5d557b558d2a023d950688eccdea
nanoda_bin bundled with Lean 4.36.0; binary sha256 85daddc584afe0d8fa28e18d4c566219bc3c8ddd8b0d43b90285a8f5b35faf2c
con-leche bundled with Lean 4.36.0; binary sha256 58dec62973c706787b42834f720f00b969f9862948bfc2b7ae6582e5fcb36c63
con-ron bundled with Lean 4.36.0; binary sha256 7465bff67f9fdb1313bae4ad3cd32a876b8271bd09143e28c78ed452649fa6b3
leanchecker FirstLight export exit 0
Lean default kernel accepts the solution
leanchecker-paranoid FirstLight export exit 0
Lean default kernel accepts the solution
lean4lean FirstLight export exit 0
checked 1473 declarations
nanoda_bin FirstLight export exit 0
Checked 1642 declarations with no typechecker errors, 1 pretty printer errors: [
    "Unable to print axioms",
]
con-leche FirstLight export exit 0
con-leche: accepted 1472 declarations (--verified)
con-leche: 1 inductive blocks modelled in-process: Lean.Syntax (30 generated records, checked by the fold as declarations and not counted as records of the file)
con-ron FirstLight export exit 0
con-ron: accepted 1472 declarations (--verified)
con-ron: 1 inductive blocks modelled in-process: Lean.Syntax (30 generated records, checked by the fold as declarations and not counted as records of the file)
lean Bench.lean (supplementary menu checks) exit 0
some 40
'euler_polynomial_fails' does not depend on any axioms
'pred_succ_is_false' does not depend on any axioms
'and_pred_clears_bit' depends on axioms: [propext,
 Classical.choice,
 Quot.sound,
 and_pred_clears_bit._native.bv_decide.ax_1_5]
Try this:
  [apply] exact Nat.le_of_dvd hb h
No toolchain download and no Mathlib run.
```
