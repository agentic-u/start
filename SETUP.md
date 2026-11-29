# Establish the house; acquire tools as work needs them

Staff performs these steps. The person gives direction, makes meaningful choices and performs owner-only approvals. They never need to type a command.

## Personal house first

After an explicit setup go-ahead, inspect `~/AgenticU/house/` and the current environment. Reuse a house positively identified by its instructions and records. Don't adopt an unrelated folder, nest inside an existing Git repository, create another copy to evade a collision, or move an existing business. If the intended root is ambiguous, ask only that location question.

Create the unoccupied root and these folders using native file tools: `sources/`, `projects/`, `institutions/`, `repos/` and `.agenticu/`. Copy templates/house/AGENTS.md, handoff.md, permissions.md and onboarding.md, templates/gitignore as .gitignore, and templates/t3.json. Add CLAUDE.md containing `@AGENTS.md`. Fill the handoff's slots, including the exact starter revision/location and source filenames. Save the original request and go-ahead as separate, ordered source files; don't replace their exact text with a summary.

Use the host's project-create/read tools to register the root. Otherwise use supported `t3 app ABSOLUTE_ROOT` after checking its actual availability/help. Read back the project root. Registration doesn't move this thread; continue here and tell them where future threads belong. Record failures specifically instead of assigning path/terminal homework.

Set up local version history by default unless declined: follow VERSIONING.md, check `git --version`, initialize local main only in a new non-nested root, preserve effective identity or use the documented repository-local staff identity, and make and verify the first commit. A .git directory without a commit isn't a working checkpoint. Missing Git may require Apple's command line tools and owner OS approval; record pending history and continue independent work rather than blocking everything. Never invent the principal's identity, change global settings, add a remote or publish business data as part of this default.

A business institution is a separate space when identified, normally institutions/<chosen-name>/, with its own instructions/sources/work/permissions. Keep an established business checkout in place and reference it. Do not ask a business name to establish the personal house.

## Continuity without a runtime

Retain the verified official starter clone outside private house history and record its revision/path. Follow UPDATES.md for first-turn-of-day source and public university update checks, even before university sign-in. The daily check accompanies history hygiene; it is not a prerequisite of the principal's first useful task.

The staff uses native file tools. No Python, Node or AgenticU runtime installation is required for house creation, source preservation or presentation. Save exact answers in new files under sources/ before interpretation or another question, then update handoff.md with the newest source consumed and next action. A new thread checks for source answers newer than the handoff before repeating anything.

The source files are the original record; handoff.md is the current reading. Interrupted summary writes are recovered from sources. Never overwrite an original answer. A standalone HTML view is a dated projection, not a second readiness store.

## Providers, permissions and defaults

Keep the running Codex or Claude provider and explicit preferences. Don't force a model switch. Where the owner wants a missing Codex default, the template offers GPT-6.1-Sol, low reasoning and live search, with no approval/sandbox/trust settings. Don't copy .codex/config.toml over existing settings. A config file existing doesn't prove it's effective; T3 overrides and project trust can affect it.

The optional staff tool `python3 tools/codex_settings.py --binary ABSOLUTE_CODEX --root HOUSE_ROOT` reads these effective Codex settings if Python is already available. Its `--fill-user-defaults` fills absent defaults only through the supported config API, with the owner told this affects new account sessions. No need to acquire Python for this optional observation. Never change project trust or copy sign-in storage to make a default load. T3-managed provider auth may work independently of a standalone CLI login.

Observe actual T3 permission mode using supported host controls or show the owner the real Settings control. Don't assume a built-in mode or select full access. Explain access scope, independent work and approval. Store the principal's exact decisions in permissions.md; these don't change host/service enforcement. The fresh university schemas and connection are in UNIVERSITY.md; the older runtime is unrelated.

## Optional tool acquisition

If T3 returns a provider error before staff can act, preserve the actual request and error; don't mark setup or a pending external action complete. T3-managed authentication can differ from standalone Codex login status. In the 2026-11-29 rehearsal, authenticated managed Codex returned generic 400 errors on continuations and a fresh conversation; a diagnostic dry run found no repairs, and restarting only the helper's T3 app on the owner's instruction restored the original conversation. This is one observed recovery, not proof of the cause or a universal retry policy. Preserve native transcripts and local work before restarting; coordinate any other active work and do not clear app data, change accounts or copy credentials as a speculative fix.

Use the working provider's native capabilities and existing tools first. mise is a useful staff tool/version manager when selected projects need managed versions; it isn't a prerequisite of arrival. Use its official current install instructions only when required. The same applies to Apple command line tools, Node, browser control and hosting. Record actual version/effective access and failure/next step in handoff.md. Don't impose one provider's tools on another functioning provider.

The recipes below apply only to work that needs them. Existing browser/hosting authority and the host harness's required tools take precedence. Account creation, expenditure, sending and public publishing need the actual relevant authority. A setup request is not a grant to connect every service.

## Cloudflare through the `cf` CLI

Cloudflare is a useful default for selected web/app work, not a house prerequisite or a mandatory host. Reuse the person's established hosting and provider-native tools when they fit; use another host when their work or preference calls for it. When Cloudflare is selected, resources live on their own account. Check current free-plan limits with `cf docs search` before promising a fit, and never turn on a paid plan without the owner's yes. Use Cloudflare's official CLI, `cf` (npm package `cf`, source https://github.com/cloudflare/cf), for sign-in, creating resources and deploying. Follow the selected host consistently rather than switching because an unrelated hosting skill is available.

1. Node. `cf` needs Node 22.23+, 24.22+ or 26.12+. Reuse a working Node in that range. Otherwise install the current LTS without admin rights: with Homebrew present, `brew install node`; without it, download the official macOS tarball from nodejs.org, check it against that release's `SHASUMS256.txt`, and unpack it under `~/.local/node`, putting its `bin` on PATH for the agent's shells. Do not use sudo or change the owner's shell profile without saying so.
2. Install: `npm install -g cf@latest`, then `cf --version`. Record the version.
3. Sign in: run `cf auth login`. It opens Cloudflare's sign-in in the browser. Tell the owner exactly what they will see. If they have no account, they choose Sign up there and create a free one. Their password, email code and 2FA stay on Cloudflare's page; never ask for them in chat. They approve the access `cf` asks for.
4. Verify with `cf auth whoami` and record the account name (not tokens) in setup.json as `cloudflare: verified`. `cf auth scopes` shows what was granted. If sign-in cannot finish now, record `waiting_for_owner` with the exact next step.
5. Find commands with `cf cli search "<what you want to do>"` and documentation with `cf docs search "<question>"`, as `cf` itself asks. Keep those queries free of names, domains, emails and account or resource IDs. Typical path: `cf init` or your own project, `cf d1 create` and `cf d1 migrations apply` for data, `cf deploy` to publish. A first deploy goes to the account's free `workers.dev` address; a custom domain is a separate decision with its own cost, and buying one is the owner's go.

## OpenCode Browse (OCB)

OCB means Anomaly's **Browse**, not a requirement to install the OpenCode agent. Browse supports Codex directly. Prefer its native installer; Node is required for npm/npx installation, not for the native binary.

Check whether browse already exists and run `browse status --json`. If missing, fetch the official installer to a local file from `https://opencode.ai/browse/install`, inspect it, then run it with `--agent codex --no-open --no-wait`. Its native download checks the release's size and checksum. Reuse the vendor installer/config writer instead of rewriting the user's entire TOML. Do not pipe an unexamined response straight to a shell. Record actual installed version.

Use `browse install --agent codex` to preserve existing Codex settings and register its MCP server. A fresh Codex/T3 session may be needed to load MCP tools; the native browse CLI can test an already running session. Keep the relay on 127.0.0.1. Pair only the intended, owner-authorized Chrome-family browser, never a host's unrelated profile. Do not use SunBrowser unless the owner explicitly authorizes that browser for the current task.

Separate macOS users share loopback ports. In a helper/test account, check for a relay belonging to the normal account before starting Browse. Use a separate supported port (for example `OPENCODE_BROWSER_PORT=19990`) for the helper's install/relay and let the vendor config writer record that environment for Codex. Never stop another account's relay or pair its browser into the helper. A refused pairing can be a different profile trying the wrong relay; it is not permission to reset that profile. Record the actual relay endpoint and browser identity in setup evidence.

Verify the pinned-port environment with `codex mcp get browse`. In tested Browse 0.1.5, rerunning install with a port reported "already has browse" but left that environment absent. For that observed failure, use Codex's native writer: `codex mcp add browse --env OPENCODE_BROWSER_PORT=19990 -- /absolute/path/to/browse mcp`, then read it back. Keep other MCP entries intact. Do not assume behavior on current upstream main is already in the installed stable binary.

Install the official Chrome Web Store extension: https://chromewebstore.google.com/detail/mfnicocicmmlkpjnaffgihfjhdgjkdjg . The browser's permission confirmation is a real owner step: they click **Add to Chrome**, then **Add extension**. The extension then opens its "Connect your agent" page. When it says the relay was found but this browser isn't paired, run `browse pair`, give the owner the printed code, and have them type it into the **XXXX-XXXX** box and click **Pair**; the page then shows "Watching for your agent's first tab". There is no Connect button; describe what that page actually shows. If it cannot be completed with authorized control, record waiting_for_owner and show the exact step. Do not mark browser capability verified or silently substitute another browser. Continue the independent business conversation while it waits.

Qualification requires both connected-extension status and a real tab test: open https://example.com, read **Example Domain**, close that exact test tab, and verify it is gone. Record the browser/profile identity and evidence without pairing codes. A page renderer inside T3 does not prove control of the owner's signed-in browser. Later account sign-in, 2FA, payments, sending and publishing keep their own authority boundaries.

For browser tasks, follow the host harness's mandated browser when it has one; record a named unsupported/failure condition before switching. This bootstrap prepares OCB capability, it does not override the running harness's tools or grant account access.
