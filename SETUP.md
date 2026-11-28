# Prepare the agent's working environment

The agent performs these steps. Explain meaningful choices to the owner; do not turn them into a command-line operator. Setup evidence lives in the local business folder, never this public repo.

## Folders, Git and repositories

`~/AgenticU/<business>/` is the business T3 project and local Git repository on main. `sources/` holds original material and exact owner words. `projects/` holds useful work. `repos/` holds separate cloned repositories and is ignored by the parent Git repo. Public bootstrap tools live at `~/.local/share/agentic-u/start`.

Check `git --version`. If macOS prompts for Apple's command-line tools, installation needs the person's normal OS approval; this is a prerequisite waiting for the owner, not a successful Git check. Do not run Homebrew/Node installation to fix a broken npm Codex launcher; T3's managed native Codex works independently. Python 3 is required by this release's checkpoint tool; verify it actually executes. If it is missing, record the missing prerequisite and continue only with steps that do not depend on the tool. Do not claim durable onboarding ready before it runs.

Never set a global Git name/email. Ask which identity to use when a first commit requires it; project-local identity can use their supplied identity. Do not invent an email. Local Git creation needs no account. Adding a business-data remote needs the owner's explicit repository/visibility choice; default any newly authorized business remote to private. The bootstrap repository's public visibility says nothing about the business folder.

Reuse existing repositories in place when the owner points to them. Inspect status before changing them. Do not nest a new Git repository in an existing one or use worktrees unless requested. Register the business folder and meaningful independent project folders through T3's native project tools or CLI; read back the workspace root. Never inspect/edit the T3 SQLite database as a configuration interface.

## Codex and T3

The AgenticU runtime/CLI is not part of bootstrap setup. Do not install it or follow RUNTIME.md unless the person explicitly asks to work with that runtime. Repository capabilities use the agent's existing tools. Node is installed only for the `cf` CLI (see Cloudflare below), never for the runtime. Do not replace agent configuration to satisfy an unnecessary runtime prerequisite.

The template `.codex/config.toml` sets only GPT-6.1-Sol, low reasoning and live web search. It is project-local and does not contain sign-in state. Codex may ignore project config until the person trusts the folder; do not silently change trust. A T3-selected model can override the file. Verify the current thread model through T3's configuration or CLI readback. Preserve sandbox, approvals, accounts, other MCP servers and existing user preferences.

Read effective defaults with `python3 tools/codex_settings.py --binary ABSOLUTE_CODEX --root BUSINESS_ROOT`. It uses Codex's supported app-server config/read API and prints only these three settings and their source layers. When the owner asks for setup defaults, `--fill-user-defaults` fills only absent values through config/batchWrite in user config, preserving explicit existing values and all other keys. This makes missing defaults available without silently trusting the project. Tell the owner these become defaults for new Codex sessions in this account; current T3 thread choices still win. Do not use this option to replace a different existing preference. No approval/sandbox/trust or sign-in settings are written.

Use `t3.json` for supported local-workspace defaults and project actions. The bootstrap does not prescribe a new environment-wide theme, notifications, full-access mode or approval bypass. Its handoff uses supported `t3 app PATH`; it must point at the owner's business folder, not the public bootstrap clone. Use actual Settings controls for project defaults not exposed by t3.json. Record which settings were effective versus merely written.

The Codex runtime may be managed by T3; prefer the functioning provider. Standalone `codex login status` can report disconnected when managed T3 auth is working. If testing a direct CLI provider, the helper/device must authorize its own login. Never copy another device's token or Codex home.

## Cloudflare through the `cf` CLI

The owner's websites, apps, forms, databases and APIs live on their own Cloudflare account. Cloudflare's free plans cover a small business's site, Workers, D1 database and storage; check current limits with `cf docs search` before promising a fit, and never turn on a paid plan without the owner's yes. Use Cloudflare's official CLI, `cf` (npm package `cf`, source https://github.com/cloudflare/cf), for sign-in, creating resources and deploying. Do not swap in another host or a hosting skill the agent happens to have.

1. Node. `cf` needs Node 22.23+, 24.22+ or 26.12+. Reuse a working Node in that range. Otherwise install the current LTS without admin rights: with Homebrew present, `brew install node`; without it, download the official macOS tarball from nodejs.org, check it against that release's `SHASUMS256.txt`, and unpack it under `~/.local/node`, putting its `bin` on PATH for the agent's shells. Do not use sudo or change the owner's shell profile without saying so.
2. Install: `npm install -g cf@latest`, then `cf --version`. Record the version.
3. Sign in: run `cf auth login`. It opens Cloudflare's sign-in in the browser. Tell the owner exactly what they will see. If they have no account, they choose Sign up there and create a free one. Their password, email code and 2FA stay on Cloudflare's page; never ask for them in chat. They approve the access `cf` asks for.
4. Verify with `cf auth whoami` and record the account name (not tokens) in setup.json as `cloudflare: verified`. `cf auth scopes` shows what was granted. If sign-in cannot finish now, record `waiting_for_owner` with the exact next step.
5. Find commands with `cf cli search "<what you want to do>"` and documentation with `cf docs search "<question>"`, as `cf` itself asks. Keep those queries free of names, domains, emails and account or resource IDs. Typical path: `cf init` or your own project, `cf d1 create` and `cf d1 migrations apply` for data, `cf deploy` to publish. A first deploy goes to the account's free `workers.dev` address; a custom domain is a separate decision with its own cost, and buying one is the owner's go.

## OpenCode Browse (OCB)

OCB means Anomaly's **Browse**, not a requirement to install the OpenCode agent. Browse supports Codex directly. Prefer its native installer; Node is required only for npm/npx installation, not for the native binary.

Check whether browse already exists and run `browse status --json`. If missing, fetch the official installer to a local file from `https://opencode.ai/browse/install`, inspect it, then run it with `--agent codex --no-open --no-wait`. Its native download checks the release's size and checksum. Reuse the vendor installer/config writer instead of rewriting the user's entire TOML. Do not pipe an unexamined response straight to a shell. Record actual installed version.

Use `browse install --agent codex` to preserve existing Codex settings and register its MCP server. A fresh Codex/T3 session may be needed to load MCP tools; the native browse CLI can test an already running session. Keep the relay on 127.0.0.1. Pair only the intended, owner-authorized Chrome-family browser, never a host's unrelated profile. Do not use SunBrowser unless the owner explicitly authorizes that browser for the current task.

Separate macOS users share loopback ports. In a helper/test account, check for a relay belonging to the normal account before starting Browse. Use a separate supported port (for example `OPENCODE_BROWSER_PORT=19990`) for the helper's install/relay and let the vendor config writer record that environment for Codex. Never stop another account's relay or pair its browser into the helper. A refused pairing can be a different profile trying the wrong relay; it is not permission to reset that profile. Record the actual relay endpoint and browser identity in setup evidence.

Verify the pinned-port environment with `codex mcp get browse`. In tested Browse 0.1.5, rerunning install with a port reported "already has browse" but left that environment absent. For that observed failure, use Codex's native writer: `codex mcp add browse --env OPENCODE_BROWSER_PORT=19990 -- /absolute/path/to/browse mcp`, then read it back. Keep other MCP entries intact. Do not assume behavior on current upstream main is already in the installed stable binary.

Install the official Chrome Web Store extension: https://chromewebstore.google.com/detail/mfnicocicmmlkpjnaffgihfjhdgjkdjg . The browser's permission confirmation is a real owner step: they click **Add to Chrome**, then **Add extension**. The extension then opens its "Connect your agent" page. When it says the relay was found but this browser isn't paired, run `browse pair`, give the owner the printed code, and have them type it into the **XXXX-XXXX** box and click **Pair**; the page then shows "Watching for your agent's first tab". There is no Connect button; describe what that page actually shows. If it cannot be completed with authorized control, record waiting_for_owner and show the exact step. Do not mark browser capability verified or silently substitute another browser. Continue the independent business conversation while it waits.

Qualification requires both connected-extension status and a real tab test: open https://example.com, read **Example Domain**, close that exact test tab, and verify it is gone. Record the browser/profile identity and evidence without pairing codes. A page renderer inside T3 does not prove control of the owner's signed-in browser. Later account sign-in, 2FA, payments, sending and publishing keep their own authority boundaries.

For browser tasks, follow the host harness's mandated browser when it has one; record a named unsupported/failure condition before switching. This bootstrap prepares OCB capability, it does not override the running harness's tools or grant account access.
