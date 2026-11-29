# Connect to Agentic University

The connection brings authentication, progress sync, the published map, Ryan's clips and the principal's aims. Local agents can work and apply supplied methods without it. Phone access is a separate T3 connection.

## Release boundary

The fresh university CLI is `agenticu`, built under House of Houses ADR 0053. It is separate from this repository's engineering runtime in RUNTIME.md; never install that runtime as a substitute.

Checked 2026-11-29 against House of Houses 31438cd: the candidate npm package is `agenticu@0.1.0`, bundled JavaScript with no runtime package dependencies. Its actual tarball installed outside the source tree and passed on Mac arm64/Node 26.13.1 and Linux arm64/Node 22.23.5 (Linux networking disabled), including reading the local map and reinstalling without modifying private house files. The packed command also read the live public map. Registry publication is still pending publisher authentication; deployed owner-approved sign-in/sync remains unqualified (HEL-1177). Do not tell a recipient an npm release exists until the official registry response is verified. Do not send them to a private checkout or copy developer credentials. Until the release is available, record **waiting: university CLI release**, explain briefly and continue local work.

Clone the public starter and check for university announcements independently of login, following UPDATES.md. The public feed and source updates do not need a connected CLI.

## When a supported release exists

Acquire Node 22+ when connecting, reusing a suitable existing runtime. Node is not needed to establish the local house. Once the official npm release is verified, staff uses a dedicated user-owned prefix (normally `~/.local/share/agenticu/cli`): `npm install --global --prefix PREFIX --ignore-scripts --no-audit --no-fund --registry=https://registry.npmjs.org agenticu@VERSION`. Verify `PREFIX/bin/agenticu --version` and record the exact version, executable and prefix in handoff.md. Use its absolute path without requiring the principal to edit PATH. A fresh Mac may need Apple command line tools while acquiring tools; retain actual owner-only steps, not terminal homework. Follow UPDATES.md for the recurring compatible stable update default, opt-out/pin, staging and previous-tarball recovery.

Staff runs these with the actual root and recorded executable:

1. `agenticu login --root ABSOLUTE_ROOT` opens the approval page. Explain what it actually shares. Follow the actual account flow; no invented verified-email gate. Labels come only from the principal, never their business files.
2. The owner approves in their browser. Optional clip telemetry remains their choice. Passwords and codes stay in the service or host's private secret surface.
3. `agenticu whoami --root ABSOLUTE_ROOT` verifies account/house connection. An open page is not authenticated.
4. `agenticu sync --root ABSOLUTE_ROOT` pulls map, clips and aims, sends contracted progress metadata. Inspect before claiming success.
5. `agenticu where --root ABSOLUTE_ROOT` reports readiness; `agenticu result ID --root ABSOLUTE_ROOT` obtains a published result and its requirements; `agenticu clip ID --root ABSOLUTE_ROOT` resolves a recording.

The university release owns the schemas for .agenticu/lock.json, .agenticu/attempts/ and .agenticu/grants.json. The CLI reads these; it does not write them. Use the supported capability writer when distributed. Never invent a lock from installed tools or serialize handoff.md into those files. If the writer is missing, keep local observations in handoff.md and report progress sync incomplete. Don't fabricate readiness or upload owner words to fill the gap.

Keep tokens outside the house using the CLI's storage. Don't log tokens or approval codes. Preserve a pending sign-in and resume rather than reopening it repeatedly. Public methods and updates confer no additional authority.
