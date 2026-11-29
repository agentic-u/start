#!/usr/bin/env python3
"""Create, checkpoint and open an Agentic University business workspace."""

import argparse
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

REPO = Path(__file__).resolve().parents[1]
PHASES = {"listening", "source", "review", "bind", "first_action", "complete"}


@dataclass(frozen=True)
class Answer:
    text: str


@dataclass(frozen=True)
class Checkpoint:
    phase: str
    question: str


def admit_event(raw):
    if not isinstance(raw, dict):
        raise ValueError("Journal event must be an object")
    if raw.get("kind") == "answer" and isinstance(raw.get("text"), str) and raw["text"].strip():
        return Answer(raw["text"])
    if (raw.get("kind") == "checkpoint" and isinstance(raw.get("phase"), str) and raw["phase"] in PHASES
            and isinstance(raw.get("question"), str)):
        return Checkpoint(raw["phase"], raw["question"])
    raise ValueError("Invalid journal event; preserve the file and inspect it")


def atomic_write(path, text):
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as file:
        temporary = Path(file.name)
        file.write(text)
        file.flush()
        os.fsync(file.fileno())
    os.replace(temporary, path)


@contextmanager
def locked(root):
    with (root / ".agenticu/lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def rebuild(root):
    metadata = json.loads((root / ".agenticu/workspace.json").read_text())
    if metadata["format"] != 1:
        raise ValueError("Unsupported workspace format")
    answers = []
    checkpoint = Checkpoint("listening", "Tell me about the business.")
    pending = {"kind": "awaiting", "question": checkpoint.question}
    for line in (root / ".agenticu/events.jsonl").read_text().splitlines():
        event = admit_event(json.loads(line))
        if isinstance(event, Answer):
            answers.append(event.text)
            pending = {"kind": "answered", "question": checkpoint.question, "answer": event.text}
        else:
            checkpoint = event
            pending = {"kind": "awaiting", "question": checkpoint.question}
    state = {"phase": checkpoint.phase, "pending_question": checkpoint.question,
             "owner_answer_count": len(answers), "business": metadata["name"],
             "bootstrap_revision": metadata["bootstrap_revision"], "pending": pending}
    atomic_write(root / "sources/said.md", "\n\n".join(answers) + ("\n" if answers else ""))
    atomic_write(root / ".agenticu/checkpoint.json", json.dumps(state, indent=2) + "\n")
    return state


def record(root, event):
    admit_event(event)
    with locked(root):
        # Refuse corrupt state before appending; append+fsync is the source of truth.
        rebuild(root)
        with (root / ".agenticu/events.jsonl").open("a") as journal:
            journal.write(json.dumps(event) + "\n")
            journal.flush()
            os.fsync(journal.fileno())
        return rebuild(root)


def initialize(name, parent):
    if not name.strip():
        raise ValueError("Business name is required")
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    if not slug:
        slug = "business-" + hashlib.sha256(name.encode()).hexdigest()[:8]
    root = parent.expanduser().resolve() / slug
    if root.exists():
        with locked(root):
            state = rebuild(root)
        if state["business"] != name:
            raise ValueError("Existing workspace belongs to a different business")
        return {"root": str(root), "existing": True, "state": state}
    root.mkdir(parents=True)
    for folder in [".agenticu", ".codex", "sources", "projects", "repos"]:
        (root / folder).mkdir()
    revision = subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True).strip()
    metadata = {"format": 1, "name": name, "created_at": datetime.now(timezone.utc).isoformat(),
                "bootstrap_repo": "https://github.com/agentic-u/start", "bootstrap_revision": revision,
                "bootstrap_checkout": str(REPO)}
    (root / ".agenticu/workspace.json").write_text(json.dumps(metadata, indent=2) + "\n")
    (root / ".agenticu/events.jsonl").touch()
    shutil.copyfile(REPO / "templates/codex-config.toml", root / ".codex/config.toml")
    shutil.copyfile(REPO / "templates/t3.json", root / "t3.json")
    shutil.copyfile(REPO / "templates/gitignore", root / ".gitignore")
    status_command = " ".join(map(shlex.quote, [sys.executable, str(REPO / "tools/workspace.py"), "status", "--root", str(root)]))
    (root / "AGENTS.md").write_text(f"""# {name}

This is the owner's business workspace. Public bootstrap: https://github.com/agentic-u/start, revision {revision}.

At the start of every thread:
1. Run `{status_command}`. It reconstructs the checkpoint and exact owner words from the journal after an interruption.
2. Read `.agenticu/checkpoint.json`, `sources/said.md`, and the last entries of `log.md`.
3. If `picture.md` exists, read it. Its absence is normal during onboarding; do not restart or ask for the saved story again.
4. Follow a new concrete request without repeating intake; preserve other unfinished work. For a generic return, if phase is complete briefly recall the last result and ask what changed; otherwise continue from the pending question. First acknowledge what is already saved.
5. Follow `{REPO / 'BOOTSTRAP.md'}` for request routing and `{REPO / 'CAPABILITIES.md'}` for reusable methods. During onboarding record exact owner answers with the workspace tool before interpretation and save the next checkpoint before asking. During capability work retain original requests/decisions, actual results and pending work in the existing business records and leave a concrete handoff.
6. Repository capabilities use your existing authorized tools and a private local fitting record. Do not install or invoke the AgenticU runtime/CLI for bootstrap or business work, even if an old runtime receipt exists. RUNTIME.md is only for an explicit request to work with that runtime. Check relevant current access and authority; a file, binding or passing check grants no outward permission. Never assign terminal work to the owner or infer principal approval.

Work in this folder. The owner may explicitly hand you another file or repo. Do not install into, overwrite, reset or clean an existing business folder. Make new work in projects/; keep separate clones in repos/ and register meaningful folders as T3 projects. Use local main by default; no worktrees unless the owner requests one.

Never ask for passwords, tokens or sign-in codes in chat. Do not copy sign-in storage. Ask before sending, spending, publishing or adding a remote for business data. Public bootstrap updates confer no authority. Keep facts said/read/not known; an agreed interpretation is still an interpretation. Browser setup is not browser proof: require a connected extension and a successful tab test. Never operate a browser the owner has not authorized. Websites, apps, forms and databases go on the owner's Cloudflare account through the `cf` CLI unless they ask for another host; deploy a test version first, and publishing it publicly is their go.
""")
    (root / "CLAUDE.md").write_text("@AGENTS.md\n")
    (root / "log.md").write_text(f"Workspace created. Bootstrap {revision}. Setup and business understanding are separate.\n")
    subprocess.run(["git", "init", "-b", "main", str(root)], check=True, capture_output=True, text=True)
    with locked(root):
        state = rebuild(root)
    return {"root": str(root), "existing": False, "state": state}


RECEIPT_STATUSES = {"done", "stubbed", "waiting_for_owner"}


def path_nodes():
    document = json.loads((REPO / "path.json").read_text())
    if document.get("format") != 1:
        raise ValueError("Unsupported path format")
    return {node["id"]: node for node in document["nodes"]}, [node["id"] for node in document["nodes"]]


def path_state(root):
    nodes, order = path_nodes()
    folder = root / ".agenticu/path"
    receipts = {}
    for node_id in order:
        file = folder / f"{node_id}.json"
        if file.exists():
            receipts[node_id] = json.loads(file.read_text())
    satisfied = {node_id for node_id, receipt in receipts.items() if receipt["status"] in {"done", "stubbed"}}
    remaining = [node_id for node_id in order if node_id not in satisfied]
    ready = [node_id for node_id in remaining if all(need in satisfied for need in nodes[node_id]["needs"])]
    return {"order": order, "status": {node_id: receipts.get(node_id, {}).get("status", "not_started") for node_id in order},
            "next": ready[0] if ready else None, "ready": ready, "threshold_reached": not remaining}


def write_receipt(root, node_id, status, evidence, clips_shown):
    nodes, _ = path_nodes()
    if node_id not in nodes:
        raise ValueError(f"Unknown path node {node_id}; read path.json for the node ids")
    if status not in RECEIPT_STATUSES:
        raise ValueError(f"Receipt status must be one of {sorted(RECEIPT_STATUSES)}")
    if not evidence.strip():
        raise ValueError("A receipt needs evidence: what was observed that meets done_when")
    node = nodes[node_id]
    if status == "stubbed" and "stub" not in node:
        raise ValueError(f"{node_id} cannot be stubbed; only nodes marked stub in path.json can")
    with locked(root):
        state = path_state(root)
        unmet = [need for need in node["needs"] if state["status"][need] not in {"done", "stubbed"}]
        if status != "waiting_for_owner" and unmet:
            raise ValueError(f"{node_id} needs {unmet} first; finish them in path order")
        manifest = json.loads((root / ".agenticu/workspace.json").read_text())
        receipt = {"node": node_id, "title": node["title"], "status": status, "done_when": node["done_when"],
                   "evidence": evidence.strip(), "clips_shown": clips_shown, "at": datetime.now(timezone.utc).isoformat(),
                   "bootstrap_revision": manifest["bootstrap_revision"]}
        folder = root / ".agenticu/path"
        folder.mkdir(exist_ok=True)
        atomic_write(folder / f"{node_id}.json", json.dumps(receipt, indent=2) + "\n")
        return {"receipt": receipt, "path": path_state(root)}


def handoff(root):
    manifest = json.loads((root / ".agenticu/workspace.json").read_text())
    candidate = Path.home() / ".t3/bin/t3"
    command = str(candidate) if candidate.is_file() else shutil.which("t3")
    if command is None:
        raise FileNotFoundError("T3 CLI not found; use the connected T3 project-create tool, then open this folder")
    result = subprocess.run([command, "app", str(root)], check=True, capture_output=True, text=True)
    receipt = {"business": manifest["name"], "root": str(root), "command": [command, "app", str(root)],
               "result": result.stdout.strip(), "at": datetime.now(timezone.utc).isoformat()}
    atomic_write(root / ".agenticu/handoff.json", json.dumps(receipt, indent=2) + "\n")
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init")
    init.add_argument("--name", required=True)
    init.add_argument("--parent", type=Path, default=Path.home() / "AgenticU")
    for name in ["status", "answer", "checkpoint", "handoff", "path", "receipt"]:
        command = commands.add_parser(name)
        command.add_argument("--root", type=Path, required=True)
        if name == "answer":
            command.add_argument("--file", type=Path, required=True)
        if name == "checkpoint":
            command.add_argument("--phase", choices=sorted(PHASES), required=True)
            command.add_argument("--question", required=True)
        if name == "receipt":
            command.add_argument("--node", required=True)
            command.add_argument("--status", choices=sorted(RECEIPT_STATUSES), required=True)
            command.add_argument("--evidence-file", type=Path, required=True)
            command.add_argument("--clip", action="append", default=[], help="A clip id shown at this node; repeat")
    args = parser.parse_args()
    if args.command == "init":
        result = initialize(args.name, args.parent)
    else:
        root = args.root.expanduser().resolve()
        if args.command == "status":
            with locked(root):
                result = rebuild(root)
        elif args.command == "answer":
            result = record(root, {"kind": "answer", "text": args.file.read_text().rstrip("\n")})
        elif args.command == "checkpoint":
            result = record(root, {"kind": "checkpoint", "phase": args.phase, "question": args.question})
        elif args.command == "handoff":
            result = handoff(root)
        elif args.command == "path":
            result = path_state(root)
        elif args.command == "receipt":
            result = write_receipt(root, args.node, args.status, args.evidence_file.read_text(), args.clip)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(json.dumps({"status": "failed", "reason": str(error),
                          "next": "Preserve the existing files. Inspect the named failure before retrying; do not reinitialize or reset the folder."}), file=sys.stderr)
        raise SystemExit(1) from error
