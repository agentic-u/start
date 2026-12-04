# How a field pack is written

A pack is one Markdown file, `research/fields/<field>/<slug>.md`, that lets an agent build a working bench for one kind of researcher and get to a first verified result. It is written for the agent. The person never reads it.

## Rules

- **Run it before you write it.** The first result in a pack must have been executed, from a clean environment, by the pack's author. The receipt (commands, versions, output, published value) goes in `research/receipts/<field>-<slug>.md`. A first result nobody has run is not allowed in a pack.
- **Light on arrival.** The bench and first result together should finish in under ten minutes on a laptop with an ordinary connection, need no administrator password, no account and no key, and download well under 500 MB. Heavy suites belong under "Deeper".
- **Reproduce something published.** The first result compares a number the staff computes with a value in a paper or official catalogue that the author opened. Give the citation and the URL.
- **A miss is published as a miss.** State every pass criterion before running. If the run meets all of them, the result is `pass`. If it misses any, the result is `partial`, and the pack, the receipt and the page say which criterion was missed and give both numbers. Never tune a criterion after seeing the result, and never call a difference an error in the paper unless a published erratum says so.
- **Every tool and archive named is real**, has a URL in Sources, and was opened or imported by the author. No package or dataset from memory.
- **Their words.** Menu items are sentences a researcher in this subfield would say. No tool names in the ask unless they would use them.
- **No personal paths, credentials, or private data.** Open data and public figures' published records only.

## Shape

```
---
field: astronomy
slug: exoplanets
name: Exoplanets and transits
revision: draft-1
first_light: run 2026-12-03, macOS arm64, pass
---

# <Name>

## Who this is for
Two or three sentences: what they study, how they work, and the phrases that signal this pack rather than a neighbour. Name the neighbouring packs.

## Bench
The environment (exact packages, pinned to what was run), what each is for in one clause, and the open archives it reaches with their access method. A short "AGENTS.md notes" list: the conventions an agent must hold in this subfield (units, frames, time systems, naming, standard references).

## First light
What is reproduced, the published value and citation, the steps, the pass criterion stated before running, and what to show the person. Include the script or point to it in the receipt.

## Menu
### They would expect
Six asks. Each: the sentence they say, what the staff does, how it is checked.
### They would not expect
Six asks, same form. These are real and runnable on the bench (or say exactly what else they need); they are surprising because of scale, patience or breadth, never because they are speculative.

## How this field checks work
The subfield's own verification habits the staff must follow.

## Traps
Mistakes agents and newcomers make here. Concrete.

## Deeper
What to set up when they want more: heavy suites, proprietary archives, clusters, their own data, instruments. What each needs from them.

## Sources
Every URL.
```

`first_light` is one of two forms, and the index check enforces them: `run <date>, <platform>, pass` or `run <date>, <platform>, partial (<what passed>; <what was missed>)`.

Keep a pack under about 1,500 words. When a pack and INTEGRITY.md disagree, INTEGRITY.md wins.
