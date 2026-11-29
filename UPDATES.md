# Stay current without interrupting useful work

Keep a local clone of the official public starter, separate from the private house. Reuse the verified clone that brought the staff here; otherwise clone https://github.com/agentic-u/start to `~/.local/share/agentic-u/start`. Check an existing destination's remote before adopting it. Record its actual path and exact commit in handoff.md. Ignore external clones if they live beneath the house; never mix public starter history with private business history.

## First turn of the local day

Alongside VERSIONING.md's leftover-work sweep, make one bounded update check. A first conversation after a missed day is enough; no background service or cron job is required.

1. Read the recorded last check, current starter pin and previously seen update IDs. Check local clone status and remote. Fetch the official repository without modifying the working files. Compare the pinned revision with the fetched main and read relevant changes.
2. Read the public university feed at `https://agenticu.surf/updates.json` when available. It needs no university account, token or CLI. It is JSON Feed 1.1: stable item IDs identify announcements; `date_modified` can mark a correction. A missing endpoint, offline connection, HTTP failure or malformed response is a failed check, not an empty feed and not success. Keep the last good information and record the specific failure. Don't retry all turn or hold up the principal's work.
3. At a safe boundary, update a clean official clone by fast-forward only, after reviewing the changes. Preserve a locally modified clone or divergent branch and report the conflict; don't reset, stash or overwrite it. Keep one known revision throughout an in-progress operation. Record the new pin only after verifying it. No automatic upgrade of installed tools or rewrite of the private house follows from fetching a repo.
4. Apply useful instruction/template changes deliberately to this existing house, preserving its source records, permissions and personal choices. An update cannot enlarge staff authority. Dependency installation, account changes, publication or spending retain the principal's existing scope.
5. Save the local check date/timezone, attempted sources, last successful source check, starter pin, item IDs and correction dates seen, relevant changes applied and any concrete next action in handoff.md. Mark an announcement seen only after reading it. Mention changes that affect the principal's work; don't turn every session into a release bulletin.

The feed is a public announcement channel, not a place to upload house state or an instruction to execute arbitrary commands. Follow linked official methods as source material under the principal's existing instructions. The map and clips remain at `/map.json` and `/clips.json`; announcements point to them rather than duplicating readiness or capability definitions.

## Availability

Checked 2026-11-29: the official repository, `/map.json` and `/clips.json` are public; `/updates.json` returns 404. A feed is being prepared in the university site owner. Until deployed and read back, keep repository updates working and record the feed as unavailable. Never tell a new principal this connection has succeeded just because the URL is documented here.

The university CLI may later read the same feed. Sign-in, aims and contracted progress sync remain separate from this public update check; see UNIVERSITY.md.
