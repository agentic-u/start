# What has been run, and what has not

Written 2026-12-04. This page is about the researcher route only; the repository's root EVIDENCE.md covers the business house.

## Run

**Every pack's first result, from an empty folder.** Each of the 36 packs under `research/fields/` was written by an agent that first built the pack's environment in an empty folder on one Mac (macOS, Apple silicon) and ran the first result against live public sources. The recorded runs are dated 2026-12-04. Each receipt, `research/receipts/<field>-<slug>.md`, holds the packages and versions, the full script, the output, the published value with its citation, what would count as success, the outcome and the time taken. [research/fields/INDEX.md](fields/INDEX.md) lists every pack with its outcome and receipt.

**The outcomes: 22 pass, 14 partial.** A pass means every check set before the run was met. A partial means a check set in advance was missed, or agreement was reached only after something was changed once the first result was known. A partial is never upgraded by a rerun. The rule is in [PACKS.md](PACKS.md).

- Astronomy, 6 pass: cosmology, exoplanets, galaxies, radio, solar-system, stars. 6 partial: gravitational-waves, high-energy, instrumentation, solar, theory, time-domain.
- Archaeology, 6 pass: archaeometry, bioarchaeology, computational, field, heritage, landscape. 6 partial: chronology, collections, environmental, maritime, material-culture, texts.
- Mathematics, 10 pass: algebra-geometry, analysis-pde, applied, combinatorics, dynamics, formalization, geometry-topology, logic-tcs, math-physics, probability. 2 partial: number-theory, statistics.

Each partial receipt and pack says which check was missed, with the numbers. Where a run differs from a paper, the receipt states both values and does not call the paper wrong.

**A second agent reviewed all 36.** A different agent on a different model opened each published value at its source, traced each number on the page to the receipt's output, followed the links and checked the outcome against the rule above. That review moved eight results from pass to partial. Two it marked partial were set back to pass by the lead, with the reason recorded in those receipts (combinatorics: a slower program was replaced by a faster one and no count ever disagreed; formalization: the four checks set in advance passed on the first run, and the two added later are not counted).

**Every tool a pack names was imported and called.** After the review, each bench was probed: a script imports and calls every tool listed in the pack's "Bench" section, and its output is in the receipt under "Bench probe". A capability a probe could not show working was narrowed or taken off the pack's menu, and the receipt says which. Plots whose labels overstated what they showed were regenerated.

**The exoplanets pack, cold.** The exemplar pack was written by one agent and its first result run by another, following only the pack. The corrections it reported were applied.

**The any-researcher route, cold, once.** On 2026-12-03 a fresh agent on a different model was given PROFILE.md, BENCH.md and INTEGRITY.md and one name, Vera C. Rubin, and told to follow the instructions as written. It identified her through a paper's byline, reported two h-indexes that disagree (41 and 35) and why, and corroborated the flat outer rotation curve of UGC 2885 with later open data (293.0 km/s against a published 289.5 ± 12.0). It did not finish: it opened three papers, not the five most cited, and did not survey the literature since. Its receipt is `research/receipts/profile-vera-rubin.md`, with every failed request and the eleven problems it found in the instructions. PROFILE.md was rewritten to answer each one.

**The sourced cases on the field pages.** Each "already happening" case on agenticu.surf/research was written by one agent from pages it opened, then checked by a second agent that opened every URL again and tried to break the summary.

## Not run

- **No researcher has been through this with their own work.** Every run above is an agent following instructions on open data. Whether a working astronomer, archaeologist or mathematician gets to a useful result of their own in twenty minutes is untested.
- **The review did not rerun every script.** The reviewing agent read receipts and opened sources. Some first results were rerun during review or the later probe, and those receipts say so; the others rest on the author's recorded run.
- **The rewritten PROFILE.md.** The any-researcher instructions were rewritten after their one cold run. The rewritten version has not been run.
- **The whole route end to end in a fresh T3 Code install.** The house and its setup are tested in the root EVIDENCE.md. The research route on top of it (one pasted line, pack matched, bench built inside the house, first result shown, menu offered) has not been walked from a clean machine.
- **Windows and Linux.** Every receipt is from macOS on Apple silicon.
- **The menus.** Each pack lists twelve things to ask. Items marked "ran" in a pack were executed and their evidence is in the receipt. The rest were written by an author who had the tools working, and were not executed.
- **The "Deeper" sections.** Heavy suites, proprietary archives, clusters and instruments are described, not installed.
- **The guide.** GUIDE.md has not been exercised with a learner.
- **Repeatability over time.** Archives change. A receipt records what a query returned on its date. Some archive records (Zenodo and Dataverse) refused automated requests during review; where a record could not be opened, the receipt names it and says its licence or contents are unverified.

## Known open points

These are stated in the receipts and repeated here so nobody has to find them.

- Archaeology, field: no open-data licence was found for the Elephantine dataset. The records are publicly readable; reuse terms are unverified.
- Archaeology, heritage: the order in which three analysis choices were made was not recorded, so the receipt cannot show they came before the result.
- Archaeology, landscape: the published volume is taken from a later paper that cites the original; the original's method could not be opened.
- Astronomy, theory: the tolerance on the relativity check (± 0.07) has no verified source. That check failed and the result is partial.
- Astronomy, time-domain: the first design (refitting 100 light curves) missed its bar and was replaced; why it missed was not investigated.
- Astronomy, cosmology: the second chain is short (1,200 accepted samples); longer chains were not run.
- Mathematics, formalization: the downloads (about 665 MB) are above the 500 MB limit this repository sets for a first result.
- Mathematics, statistics: R 4.3.2 was already on the machine, so its install is not in the recorded time. The page says so on its card.
- The times on the pages are the recorded run that finished, rounded up to whole minutes. Where a first attempt was replaced or changed, its time is not included.
- The page copy was rewritten on 2026-12-04 after the review. Numbers, outcomes, citations and links were held fixed and checked by script against the receipts and packs; the sentences were not reviewed by a second agent.

## How to check any of it

Open a receipt. Each one holds the script with its pinned versions in the header and the `uv run` command that was used. Make an empty folder, save the script and run that command. If your number differs from the receipt's beyond what a data release explains, that is a defect in the pack: open an issue with your output.
