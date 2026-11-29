# Connect to Agentic University

The connection brings authentication, progress sync, the published map, Ryan's clips and the principal's aims. Local agents can work and apply supplied methods without it. Phone access is a separate T3 connection.

## Release boundary

The fresh university CLI is `agenticu`, built under House of Houses ADR 0053. It is separate from this repository's engineering runtime in RUNTIME.md; never install that runtime as a substitute.

Checked 2026-11-29 against House of Houses b5ba9af: npm distribution is selected (HEL-1177), but @house-of-houses/university-cli remains private, ships TypeScript with a workspace dependency and has no qualified public install route. Its required account Worker changes are live; installation into a fresh house and deployed CLI sign-in remain unexercised. Do not send recipients to a private checkout, invent an npm package or copy developer credentials. Inspect current official release guidance when this changes. Until a supported distribution exists, record **waiting: university CLI release**, explain briefly and continue local work.

Clone the public starter and check for university announcements independently of login, following UPDATES.md. The public feed and source updates do not need a connected CLI.

## When a supported release exists

Acquire through the official release, recording version/source. Staff runs these with the actual root:

1. `agenticu login --root ABSOLUTE_ROOT` opens the approval page. Explain what it actually shares. Follow the actual account flow; no invented verified-email gate. Labels come only from the principal, never their business files.
2. The owner approves in their browser. Optional clip telemetry remains their choice. Passwords and codes stay in the service or host's private secret surface.
3. `agenticu whoami --root ABSOLUTE_ROOT` verifies account/house connection. An open page is not authenticated.
4. `agenticu sync --root ABSOLUTE_ROOT` pulls map, clips and aims, sends contracted progress metadata. Inspect before claiming success.
5. `agenticu where --root ABSOLUTE_ROOT` reports readiness; `agenticu result ID --root ABSOLUTE_ROOT` obtains a published result and its requirements; `agenticu clip ID --root ABSOLUTE_ROOT` resolves a recording.

The university release owns the schemas for .agenticu/lock.json, .agenticu/attempts/ and .agenticu/grants.json. The CLI reads these; it does not write them. Use the supported capability writer when distributed. Never invent a lock from installed tools or serialize handoff.md into those files. If the writer is missing, keep local observations in handoff.md and report progress sync incomplete. Don't fabricate readiness or upload owner words to fill the gap.

Keep tokens outside the house using the CLI's storage. Don't log tokens or approval codes. Preserve a pending sign-in and resume rather than reopening it repeatedly. Public methods and updates confer no additional authority.
