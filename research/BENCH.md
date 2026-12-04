# Build the bench

The bench is one folder where a researcher's staff works: the tools for their field, a place for data, and a record of every claim and how it was checked. It belongs to them and stays on their computer.

## Where it goes

Default: `projects/bench/` inside the personal house (`~/AgenticU/house/projects/bench/`). If they already keep their analysis somewhere, leave it where it is and point to it from the bench's `AGENTS.md`. Never move, rename or reorganize an existing research folder, and never put the bench inside someone else's Git repository.

```
bench/
  AGENTS.md      who they are, what they study, the field's conventions, the tools here
  claims.md      every result: what, from which data, by which code, checked how
  handoff.md     where the work stands and the next action
  sources/       their exact words and the papers and records opened, never summaries in place of them
  work/          one folder per question, with the code and outputs for it
  data/          downloaded open data, with a note saying where each file came from and when
  receipts/      first light and other reproductions: command, output, published value, verdict
  env/           the environment (see below)
```

Register the bench as its own T3 project when supported tools allow, so new threads start in it. Add `data/` and `env/` to `.gitignore`: history keeps the instructions and the code, not gigabytes of downloads.

## The environment

Keep everything inside `env/` so nothing changes on the rest of the computer and the bench can be deleted cleanly.

- **Python** (most fields): use `uv`. If it is absent, fetch the official installer from https://astral.sh/uv/install.sh to a file, read it, and run it with `UV_UNMANAGED_INSTALL` pointing inside the bench so it does not touch the shell profile.
  - **Each script carries its own environment.** Put the Python version and every dependency, with exact versions, in the script's header (inline script metadata, the `# /// script` block), and run it with `uv run --managed-python --script work/<question>/<name>.py`. Nothing is installed by hand and nothing drifts: the script is the record of what ran. The receipts in this repository are written this way, so copying a receipt's script into an empty folder and running that one command repeats it.
  - **Lock it once it works.** `uv lock --script <name>.py` writes `<name>.py.lock` beside the script with every indirect version; run with `--locked` from then on, and commit both files.
  - **Keep uv itself inside the bench.** Before the first run, set `UV_CACHE_DIR` and `UV_PYTHON_INSTALL_DIR` to absolute paths under `env/` (`env/uv-cache`, `env/uv-python`).
  - **Keep the tools' own downloads inside the bench.** Many scientific packages cache downloads in the home directory unless told otherwise (astropy, lightkurve, sunpy and pooch among them). The pack names the variable or argument for each; point them at `data/`, and create the folder first, because some ignore a cache folder that does not exist.
  - For interactive work (a notebook, a shell they want to poke at), a shared environment is fine: `uv venv env/py --python 3.12`, then `uv pip install --python env/py/bin/python ...`. Anything that produces a claim still goes into a script with its own header.
- **Lean** (formal proof): install `elan` with `ELAN_HOME` inside `env/`, then let `lake` fetch the toolchain a project pins. Mathlib's prebuilt cache is several gigabytes; check free disk space first and tell them before downloading.
- **R**, **Julia**, **Sage**, **PARI/GP**, **Macaulay2**, **GAP** and similar: follow the pack. Prefer a user-level install that needs no administrator password. If the only route needs one, stop and say exactly what would be installed and why, and offer the no-install alternative the pack names.
- **Large field suites** (CASA, HEASoft, CIAO, OxCal desktop and the like): do not install on arrival. The pack's first result is chosen to work without them. Install one when their actual work needs it, after saying how large it is.

Check free disk space before any download larger than about 500 MB. Record every tool's actual version in `AGENTS.md`. A package appearing in a list is not proof it works: import it and run one real call.

## Accounts and keys

Most open archives need nothing. Where a free key helps (NASA ADS, some survey archives), explain what it is for, send them to the service's own page to create it, and have them place it using the host's private secret input or a file under `env/` that Git ignores. Never ask for a key, password or token in chat. Institutional logins, telescope archives with proprietary periods and cluster accounts are theirs to connect when work needs them.

## claims.md

One entry per result that could ever be repeated to someone else:

```
## 2026-12-03 Orbital period of WASP-18 b from TESS sector 2
claim:    P = 0.94146 d
status:   computed, agrees with published value
data:     TESS SPOC 120 s light curve, sector 2, TIC 100100827, from MAST on 2026-12-03
code:     work/first-light/period.py at commit 3f2a9c1
check:    published P = 0.9414526 d (Shporer et al. 2019, AJ 157, 178); difference 1e-5 d
by:       staff; reviewed by the researcher 2026-12-03
```

Statuses come from INTEGRITY.md. An entry without a check says `check: none yet`. Never delete an entry that turned out wrong; mark it retracted and say why.

## Finishing

The bench is ready when the first-result script runs from its own header, the first result has a receipt, `AGENTS.md` describes the person's field and conventions in their own terms, and the first local commit is verified. Tell them where it is and how to come back to it.
