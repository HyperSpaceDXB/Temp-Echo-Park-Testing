# Agent tooling for the Echo Park R&D build (Codex CLI, Claude desktop MCP, Unreal 5.9 MCP, unattended UE build and test)

Research date: 2026-12-18. Web research only. Nothing was downloaded or run. Page retrieval dates are given where the fetch tool reported them.

## Brief

Topic: the agent tooling facts needed to run a software build in December 2026.

Objective: a sourced, exact reference (commands, flags, config keys, file paths, version notes) that lets a lead agent (1) dispatch local coding agents with a chosen model and reasoning effort, (2) give Claude sessions access to the running Unreal Editor, and (3) build, run and verify the project with no human at the keyboard. Anything that changed during 2026 is flagged with "CHANGED IN 2026".

Situation: R&D build of live webcam body tracking that drives characters in Unreal Engine 5.9. The lead Claude session runs in Anthropic's cloud and is linked to the user's Windows 11 PC through the Claude desktop app. It can read and write the project folder, but it cannot start programs on the PC and cannot reach the PC's localhost. The user has the OpenAI Codex CLI on the PC and a project .codex/config.toml pointing at the Unreal Editor MCP server at http://127.0.0.1:8000/mcp. Environment: Windows 11, UE 5.9.0 launcher build, project D:\UE\EchoParkv2, VS 2022 toolchain (MSVC 14.44).

Key questions:
1. Codex CLI: non-interactive mode, flags, config keys, models and effort, Windows sandbox, AGENTS.md, MCP client config, parallel sessions, Codex as MCP server.
2. Calling Codex from Claude (plugin or MCP).
3. Claude desktop: local MCP servers, and whether cloud sessions linked to the desktop app can use them.
4. Unreal 5.9 ModelContextProtocol plugin: startup, proxy, toolsets, limits, multi-client.
5. Unattended UE 5.9 C++ build, test, run, capture, Python, Live Coding.
6. Version control with several agents.

Legend: [unverified] means I could not confirm it from a source I read. "Practice" means established Unreal or Git practice that I did not re-confirm against 5.9 pages in this session (the Epic doc pages I fetched for these topics were empty or did not cover them). Where a fetch tool summarised a page, I report only what the summary said.

Assumptions made: the Unreal target name is EchoParkv2Editor and the .uproject is D:\UE\EchoParkv2\EchoParkv2.uproject (inferred from the folder name, [unverified]). The launcher engine is at C:\Program Files\Epic Games\UE_5.9 (launcher default; the user said "Epic Games\UE_5.9", exact drive unknown).

Source-reliability note: OpenAI docs now live on learn.chatgpt.com (developers.openai.com/codex/* URLs redirect there with a 302). No web page I read contained instructions aimed at an AI.

---

## 1. Codex CLI (OpenAI), December 2026

### Takeaway
Latest stable on GitHub is 0.179.0 (17 Dec 2026), with 0.180.0 alphas on 18 Dec. For headless dispatch use `codex exec` with `-m`, `-c model_reasoning_effort=...`, `-s`, `-C`, `--json`, `-o`, and `codex exec resume`. `--full-auto` is gone, and `codex mcp-server` has been removed (both CHANGED IN 2026).

### Cited Findings

Version
- Latest release 0.179.0 on 17 Dec; 0.180.0-alpha.5 on 18 Dec is a pre-release. Release 0.178.0 (15 Dec) makes new chats default to GPT-6.3 Astra for eligible consumer and business accounts with no model configured; 0.179.0 requires fresh approval for command retries outside the sandbox. The release page shows no years, and the summary may omit details. Source: [openai/codex releases](https://github.com/openai/codex/releases) (retrieved 2026-12-18)

Non-interactive mode (`codex exec`, alias `codex e`)
- Default sandbox is read-only; edits need `codex exec --sandbox workspace-write "<task>"`; broader is `--sandbox danger-full-access` for controlled environments only. Source: [Non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode.md) (retrieved 2026-12-17)
- CHANGED IN 2026: `--full-auto` is no longer supported. Use `--sandbox workspace-write`, or `--approve-for-me` (alias `--not-so-yolo`) to route approvals through automatic review. - same page
- Progress goes to stderr; only the final agent message goes to stdout. `--json` turns stdout into a JSON Lines stream. `-o/--output-last-message <path>` writes the final message to a file. `--output-schema <schema.json>` constrains the final answer. `--ephemeral` skips saving session files. - same page
- JSON event types: `thread.started`, `turn.started`, `turn.completed`, `turn.failed`, `item.*`, `error`. Items include agent messages, reasoning, command executions, file changes, MCP tool calls, web searches, plan updates. - same page
- Codex requires a Git repo unless `--skip-git-repo-check` is passed. - same page
- Prompt from stdin: `cat prompt.txt | codex exec -`. With both a prompt argument and piped stdin, the argument is the instruction and stdin is context. - same page
- An enabled MCP server marked `required = true` that fails to start makes `codex exec` exit with an error. - same page
- Auth: reuses saved CLI login. For one run with a key, set `CODEX_API_KEY` only on that invocation. (No credentials are needed or requested for this work.) - same page

Flags for `codex exec` (exact names)
- `--model/-m`, `--config/-c key=value` (repeatable), `--sandbox/-s read-only|workspace-write|danger-full-access`, `--cd/-C <path>`, `--add-dir`, `--profile/-p`, `--json` (alias `--experimental-json`), `--output-last-message/-o`, `--output-schema`, `--skip-git-repo-check`, `--ephemeral`, `--image/-i`, `--color always|never|auto`, `--ignore-user-config`, `--ignore-rules`, `--trust`, `--worktree`, `--oss`, `--dangerously-bypass-approvals-and-sandbox` (alias `--yolo`), `--approve-for-me`. Source: [Command reference](https://learn.chatgpt.com/docs/developer-commands?surface=cli) (retrieved via fetch 2026-12)
- Global flag `--ask-for-approval/-a` accepts `on-request | never`. It is a global flag; it is not in the `codex exec` flag list, which suggests exec does not prompt. [unverified whether `-a never` is accepted after `exec`] - same page
- `--trust` saves project trust; project config and project-defined MCP servers load only for trusted projects, and project MCP servers can run commands outside the sandbox. Source: [Non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode.md)
- `-C` and `--add-dir` go before the `resume` subcommand. - same page

Resume and fork
- `codex exec resume --last "<follow-up>"`, `codex exec resume <SESSION_ID> "<follow-up>"` (UUID or session name). `--last` means most recent in the current directory, `--all` searches all directories. Resumed sessions reuse their working directory and sandbox unless overridden. Source: [Command reference](https://learn.chatgpt.com/docs/developer-commands?surface=cli); [Non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode.md)
- `codex exec fork <SESSION_ID> [PROMPT]` copies a saved session. `--worktree` runs in a managed Git worktree and cannot be combined with `resume`, `--ephemeral` or `--ignore-user-config`. Source: [Command reference](https://learn.chatgpt.com/docs/developer-commands?surface=cli)
- Sessions are saved as rollout files under CODEX_HOME (default `~/.codex`, i.e. `%USERPROFILE%\.codex` on Windows). [exact subpath unverified]

Models and reasoning effort
- Models per the models page (retrieved 2026-12-18): GPT-6.3 Astra (`gpt-6.3-astra`, only if the plan includes it), GPT-6.2 Sol (`gpt-6.2-sol`), GPT-6.1 Terra (`gpt-6.1-terra`, needs CLI 0.159.0+), GPT-6 Luna (`gpt-6-luna`, most efficient). Astra is recommended for the hardest end-to-end work, Sol for everyday coding. Source: [Codex models](https://learn.chatgpt.com/docs/models.md)
- Set a model with `codex exec -m gpt-6.2-sol "..."` or `model = "gpt-6.2-sol"` in config.toml. - same page
- Effort: config key `model_reasoning_effort` (string). Examples listed: `low`, `medium`, `high`, `xhigh`, `max`, `ultra`; available levels depend on model and client, so it is not a fixed enum. Source: [Config reference](https://learn.chatgpt.com/docs/config-file/config-reference) (retrieved 2026-12-17)
- The models page says Light is called `low` in the CLI, that Max and Ultra exist, that Ultra uses subagents, and that Luna goes up to Max but not Ultra. The models page does not document the config key itself (the config reference does). Source: [Codex models](https://learn.chatgpt.com/docs/models.md)
- Command-line form (from the `-c key=value` rule): `codex exec -m gpt-6.2-sol -c model_reasoning_effort="high" -s workspace-write -C D:\UE\EchoParkv2 --json -o last.txt "task"`. Composed from the documented flags; I did not see this exact line in a doc. [unverified as a literal example]
- CHANGED IN 2026 (retirements): gpt-5.4 and gpt-5.4-mini retired from ChatGPT-sign-in Codex on Aug 31; GPT-5.3-Codex-Spark retired Sep 14; GPT-5.5 retired Oct 14 (API-key sessions unaffected); GPT-5.6 Sol and Terra removed from the picker Dec 2 and auto-switched from Dec 23. Source: [Codex models](https://learn.chatgpt.com/docs/models.md)
- The model list changes quickly. The lead should run a one-line probe on the PC (for example `codex exec -m <id> "say ok"`) before relying on a model ID. Which models the user's account can use is [unverified].

Config keys (config.toml)
- `approval_policy`: `on-request`, `never`, or `{ granular = {...} }`; `"untrusted"` is unsupported and `on-failure` is deprecated (CHANGED IN 2026). `sandbox_mode`: `read-only | workspace-write | danger-full-access`. `[sandbox_workspace_write]` has `writable_roots` (array) and `network_access` (bool). `default_permissions` selects a named profile (`:read-only`, `:workspace`, `:danger-full-access`) and must not be combined with `sandbox_mode`. Source: [Config reference](https://learn.chatgpt.com/docs/config-file/config-reference)
- Profiles are files named `$CODEX_HOME/<profile-name>.config.toml`, selected with `--profile <name>`. This differs from the older `[profiles.x]` table; project-scoped files ignore `profile`/`profiles`. - same page (CHANGED, per page text)
- A project `.codex/config.toml` loads only for trusted projects. Project-scoped files ignore `model_provider`, `model_providers`, `notify`, `profile`, `profiles`, `otel` and others. Whether `model` and `model_reasoning_effort` are honoured in project files is [unverified]. - same page

Windows
- Codex has a native Windows sandbox. Implementations: `mxc` (recommended where supported; needs Windows 11 build 26100.9278 or 26200.9278), `elevated` (preferred legacy; dedicated low-privilege sandbox users, firewall rules; needs administrator-approved setup), `unelevated` (restricted token and ACLs; weaker network isolation). Config: `[features] prefer_mxc = true`, `[windows] sandbox = "elevated"` or `"unelevated"`. Admin `requirements.toml` can set `[windows] allow_mxc = false`. Source: [Windows sandbox](https://learn.chatgpt.com/docs/windows/windows-sandbox.md) (retrieved 2026-12-17)
- MXC limitation: detached child processes stop when the foreground command exits. That matters if an agent tries to launch the editor in the background from inside a sandboxed command. - same page
- The page recommends native Windows by default and WSL2 if you need Linux tooling. It says nothing about writes to other drives such as D:. - same page
- `codex sandbox` has a Windows section (flags `-C`, `-c`, `-P/--permission-profile`, `-p`) and `codex sandbox uninstall` (run as administrator) removes sandbox accounts and network rules. Source: [Command reference](https://learn.chatgpt.com/docs/developer-commands?surface=cli)

AGENTS.md
- Global: `~/.codex/AGENTS.override.md` else `AGENTS.md` (first non-empty). Project: walks from project root (usually the Git root) down to the current directory; in each directory it checks `AGENTS.override.md`, then `AGENTS.md`, then names in `project_doc_fallback_filenames`; at most one file per directory; concatenated root to leaf, so deeper files win. Stops at `project_doc_max_bytes` (default 32 KiB). Verify with `codex --ask-for-approval never "Summarize the current instructions."`. Source: [AGENTS.md guide](https://learn.chatgpt.com/docs/agent-configuration/agents-md.md) (retrieved 2026-12-17)

MCP client config in Codex
- CLI: `codex mcp add <name> --url <https://...> [--bearer-token-env-var VAR]` for streamable HTTP; `codex mcp add <name> [--env K=V] -- <command...>` for stdio; `codex mcp list [--json]`, `codex mcp get <name> [--json]`. Source: [Command reference](https://learn.chatgpt.com/docs/developer-commands?surface=cli)
- TOML keys under `[mcp_servers.<id>]`: `command`, `args`, `env`, `url`, `bearer_token_env_var`, `http_headers`, `env_http_headers`, `startup_timeout_sec` (default 10), `tool_timeout_sec` (default 60), `enabled`, `required`, `enabled_tools`, `disabled_tools`. Source: [Config reference](https://learn.chatgpt.com/docs/config-file/config-reference)
- Epic's generator writes `.codex/config.toml` with an `[mcp_servers.unreal-mcp]` entry; it is write-once (an existing file is not merged). Source: [Unreal MCP in Unreal Editor](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-mcp-in-unreal-editor) (retrieved 2026-12-17)
- Snippet to use (keys from the config reference; the 600 value is my suggestion because the default 60 s tool timeout is short for editor compiles):

```toml
[mcp_servers.unreal-mcp]
url = "http://127.0.0.1:8000/mcp"
startup_timeout_sec = 20
tool_timeout_sec = 600
```

Parallel sessions
- Managed worktrees: `codex exec --worktree ...` exists for exec and fork (flag list above). In the Codex app, worktrees live in `$CODEX_HOME/worktrees`, start detached at the branch HEAD, the 15 most recent are kept, and a branch can be checked out in only one worktree at a time. Source: [Worktrees](https://learn.chatgpt.com/docs/environments/git-worktrees.md) (retrieved 2026-12-05)
- `.worktreeinclude` copies git-ignored files (for example .env) into managed worktrees. For an Unreal project a plain worktree has no Binaries/Intermediate/Saved/DerivedDataCache, so each worktree needs its own first build and shader compile. Inference.
- The docs give no lock mechanism for several Codex sessions in one directory. Safe pattern: one worktree per agent, or one agent per folder. Inference.

Codex as an MCP server
- CHANGED IN 2026: the `codex mcp-server` command and the `codex-mcp-server` binary have been removed. The official page says to migrate to the Codex app server (its own JSON-RPC protocol, not MCP, "experimental and not supported for production"). Codex can still be an MCP client. The page gives no removal version. Source: [MCP server page](https://learn.chatgpt.com/docs/mcp-server?site_locale=en) (retrieved 2026-12-12)
- A third-party blog says deprecation began in v0.149.1 (24 Aug 2026) and maps old tools to `thread/start` (from `codex`) and `turn/start` (from `codex-reply`). Blog, not official. Source: [codex.danielvaughan.com](https://codex.danielvaughan.com/2026/08/25/codex-mcp-server-deprecated-app-server-migration-claude-code-plugin-v0149/) (retrieved 2026-12-17)

### Inferences
- A cloud lead cannot run `codex` itself. It needs a PC-side runner (see sections 3 and 7).
- For Unreal build tasks, `workspace-write` on native Windows may block writes outside the cwd (UBT logs under %LOCALAPPDATA%, engine intermediates). Either add `writable_roots` in `[sandbox_workspace_write]` or run build agents with `danger-full-access` on a machine the user accepts the risk on. [unverified; test with a build on the PC]
- Project `.codex/config.toml` only works after the project is trusted; for unattended `codex exec` pass `--trust` once or pre-trust in user config.

### Gaps
- Exact on-disk session path and the full `codex exec resume` flag set beyond what is listed.
- Whether `-c model_reasoning_effort=` is honoured by every model (levels vary by model).
- Behaviour of long-running MCP calls in Codex beyond the 60 s default `tool_timeout_sec`; no doc on progress heartbeats.
- Official docs for the app-server (protocol details) were not fetched.

---

## 2. Calling Codex from Claude

### Takeaway
The official route is the `openai/codex-plugin-cc` plugin for Claude Code (runs on the same machine as Claude Code, wraps the local Codex app server). Adding Codex as an MCP server to Claude is no longer possible with OpenAI's own binary because `codex mcp-server` was removed. A cloud-only Claude session cannot use the plugin.

### Cited Findings
- Install inside Claude Code: `/plugin marketplace add openai/codex-plugin-cc`, then `/plugin install codex@openai-codex`, then `/reload-plugins`, then `/codex:setup`. Needs Node.js 18.18+ and a ChatGPT plan or OpenAI API key. Login with `!codex login` if needed. Source: [openai/codex-plugin-cc](https://github.com/openai/codex-plugin-cc) (retrieved 2026-12-07)
- Commands: `/codex:review` (read-only, `--base <ref>`, `--wait`, `--background`), `/codex:adversarial-review`, `/codex:rescue` (hand a task to Codex; flags `--background --wait --resume --fresh --model --effort`), `/codex:transfer`, `/codex:status`, `/codex:result`, `/codex:cancel`, `/codex:setup` (`--enable-review-gate`). - same page
- It uses the global `codex` binary on the same machine with the same auth and config, and reads `~/.codex/config.toml` and project `.codex/config.toml` (trusted projects only). Without `--model`/`--effort`, Codex picks defaults. The page does not list valid effort values. - same page
- Limits: usage counts against Codex limits; review gate can create long Claude/Codex loops. - same page
- A third-party blog lists different command names (`/codex:delegate`, `/codex:audit`) that do not appear in the README; treat the blog as unreliable on that point. Source: [blog](https://codex.danielvaughan.com/2026/08/25/codex-mcp-server-deprecated-app-server-migration-claude-code-plugin-v0149/) versus the README above
- Alternative: Claude can call Codex through any MCP wrapper that shells out to `codex exec` (community servers). I did not find or vet one. [unverified]

### Inferences
- The plugin helps only if Claude Code runs on the PC (local terminal session). It does not help the cloud lead directly.
- Practical plan: a local Claude Code session on the PC (or a script) acts as the executor, and the cloud lead drives it through files in the project folder.

### Gaps
- No official statement on adding Codex as an MCP server to the Claude desktop app after the removal.

---

## 3. Claude desktop app: local MCP servers and cloud-linked sessions (December 2026)

### Takeaway
Adding a local stdio server to Claude Desktop is documented (Settings, Developer, Edit Config, `%APPDATA%\Claude\claude_desktop_config.json`). Whether cloud-hosted, linked sessions (Cowork or task style) can call those local servers is not documented by Anthropic and has open bug reports; do not rely on it.

### Cited Findings
- Steps: Settings, Developer tab, Edit Config; file is `%APPDATA%\Claude\claude_desktop_config.json` on Windows; JSON shape `{"mcpServers": {"name": {"command": "...", "args": [...], "env": {...}}}}`; fully quit and restart Claude Desktop. Logs: `%APPDATA%\Claude\logs` (`mcp.log`, `mcp-server-<NAME>.log`). Use absolute paths, double backslashes in JSON. Source: [MCP: Connect to local MCP servers](https://modelcontextprotocol.io/docs/2026-07-28/develop/connect-local-servers.md) (retrieved 2026-10-28)
- Anthropic help article: desktop extensions (local) run on your computer and are available only in Claude Desktop and Claude Code, not web or mobile; remote connectors work on all surfaces including Cowork. Add extensions at Settings, Desktop app, Extensions, Manage. Source: [When to use desktop and web connectors](https://support.claude.com/en/articles/11725091-when-to-use-desktop-and-web-connectors.md)
- Open bug report: extension-based (MCPB) servers appear in Chat but are missing from the Cowork VM's MCP config; reported on Desktop 1.1.3189 (build 2026-02-14), still open with comments through 29 Mar 2026; no maintainer reply on the page; tool visibility also reportedly failed for servers with about 40 tools. Source: [anthropics/claude-code #26259](https://github.com/anthropics/claude-code/issues/26259) (retrieved 2026-09-27)
- A third-party blog claims servers in `claude_desktop_config.json` are bridged into Cowork as type "sdk" (undocumented) and shows a supergateway-over-HTTP workaround. Anecdotal, unverified by me. Source: [dev.to post](https://dev.to/murat-a-a/how-we-got-local-mcp-servers-working-in-claude-cowork-the-missing-guide-nbc)
- The Cowork architecture article could not be fetched (redirect to a trust-center page). [unverified architecture details]
- Org policy (documented for Desktop on third-party platforms: Bedrock, Vertex, Azure, gateway): `isLocalDevMcpEnabled = false` limits users to admin-managed servers; `managedMcpServers` deploys servers (http or stdio) with per-tool `toolPolicy` of `allow`, `ask`, `blocked`; `disabledBuiltinTools` can block tools as `mcp__<server>__<tool>`. For managed stdio entries the program must live in an admin-only folder (for example under `C:\Program Files`). Source: [Extending Cowork on 3P](https://support.claude.com/en/articles/14680753); [Managed MCP servers](https://claude.com/docs/third-party/claude-desktop/managed-mcp-servers) (fetched 2026-12)
- The same page says Claude Desktop does not follow HTTP redirects from a managed server, and tool background jobs in Code sessions need Desktop 19.28495.1+. - same managed MCP page
- Applicability of those 3P admin keys to standard claude.ai Team or Enterprise plans is [unverified].
- Timeouts for local MCP tool calls in Claude Desktop: no figure found. [unverified]
- In this session, the linked-device shell tool describes itself as running in a Linux VM on the user's machine with only the connected folders mounted, no direct TCP to the host, and no ability to control the user's apps. This matches the user's statement that the lead cannot start Windows programs or reach localhost. Source: tool description in this session, not a web page.

### Inferences
- Even if a local server were bridged, a local server added in Desktop is a PC-side process. For the cloud lead the only dependable shared channel is the project folder.
- A public tunnel to expose the Unreal MCP (no authentication per Epic) so that the cloud can call it would be unsafe; do not do it.
- This session also lists computer-use tools (`computer_*`) for the linked PC. That could in principle open a terminal and type commands, but it is slow, needs user permission per app and is outside what I was asked to use. Mention only as a fallback.

### Gaps
- Anthropic documentation for Cowork or linked cloud sessions using local stdio servers; the Cowork architecture page.
- Windows MSIX/Store-install config path (may be under `%LOCALAPPDATA%\Packages\Claude_*\LocalCache\Roaming\Claude`) [unverified].
- Standard-plan admin controls for local MCP.

---

## 4. Unreal Engine 5.9 ModelContextProtocol plugin

### Takeaway
Epic documents the plugin (Experimental). It auto-starts at http://127.0.0.1:8000/mcp (streamable HTTP, no auth), runs tool calls one at a time on the game thread, and has a client-config generator including Codex. Most of the specific toolset names in the request could not be confirmed; discover them in-editor with `list_toolsets`.

### Cited Findings
- Enable at Edit, Plugins: "Unreal MCP" (on by default), plus "All Toolsets" (restart); Toolset Registry loads automatically. Source: [Unreal MCP in Unreal Editor](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-mcp-in-unreal-editor) (retrieved 2026-12-17)
- Server: Editor Preferences, Agentic Workflows, Model Context Protocol. Defaults: Auto Start Server true, port 8000, path `/mcp`, Enable Tool Search true, Additional Allowed Origins empty, Dump Media To Disk false (if on, writes to `Saved/ModelContextProtocol/`). Project Settings has Instructions (stored in DefaultGame.ini) sent to all clients. - same page
- Console: `ModelContextProtocol.StartServer [port]`, `StopServer`, `RefreshTools`, `GenerateClientConfig <ClaudeCode|Cursor|VSCode|Gemini|Codex|All>`. Flags: `-ModelContextProtocolStartServer` (commandlets do not auto-start), `-ModelContextProtocolPort=N`. CVars: `WrapPODToolResultsInObject`, `AudioResultOggFormat`, `ProgressIntervalSeconds` (1.0), `PaginationPageSize` (0), `EnableAnalytics`. Bind address: `[HTTPServer.Listeners] DefaultBindAddress` (default 127.0.0.1). - same page
- Config generation: JSON clients get `.mcp.json` (project root for installed builds) with an `unreal-mcp` entry, merged; Codex gets `.codex/config.toml`, write-once. Launch the agent from the folder with the config after the editor is running. - same page
- Tool search is on by default: `tools/list` returns four meta-tools `list_toolsets`, `describe_toolsets`, `describe_tools`, `call_tool`. Tool attributes: `AICallable`, `AIRuntimeCallable`, `AIAccessMode` (Read/Write/Execute, maps to `readOnlyHint`), `AIIgnore`. - same page
- Named toolsets on the Epic page: `EditorToolset` (with `EditorAppToolset` e.g. `ExitEditor`, `ObjectToolset`, `MaterialInstanceToolset`), `GASToolsets.AttributeSetToolset` (experimental, off by default), `AgentSkillToolset` (`GetSkills`), import tools (Sound Wave, Texture, Static/Skeletal Mesh, Data/Curve/String Tables), cooked-runtime toolsets: NavMesh, Scene Capture, Console, Widget Finder, Perf, Input. Feature areas: actors, Blueprints, Widget Blueprints, materials, MetaSounds, PCG, Niagara, Sequencer, Slate inspection, profiling, automation tests. - same page
- Other sources: FabToolset ([UE 5.9 release news](https://www.unrealengine.com/news/unreal-engine-5-9-is-now-available)); `ProgrammaticToolset.execute_tool_script` runs Python in the editor, and testing covers C++ automation tests ([Epic skills plugin repo](https://github.com/epicgames/unreal-engine-skills-for-claude-code-plugin), retrieved 2026-10-15). The UE 5.9 news says MCP "keeps agent sessions connected across restarts" and agents can see viewport screenshots.
- Proxy: the Epic skills repo says there is an optional `unreal_mcp_proxy` in `Engine/Plugins/Experimental/ModelContextProtocol/Extras/Proxy` that keeps the client session open while the editor is down and can serve a cached tool catalog. Source: [Epic skills repo](https://github.com/epicgames/unreal-engine-skills-for-claude-code-plugin). The Epic doc page I fetched does not mention the proxy. Exact command-line arguments for registering it as a stdio server: not found. [unverified]
- Limits: streamable HTTP and SSE only (no stdio, no WebSocket); loopback by default and no authentication; calls run one at a time on the game thread so clients should not overlap calls; no Prompts or engine Resources; Live Coding cannot add new UFUNCTIONs (editor restart needed); some clients time out long calls (Claude Code about 120 s), use `progressToken` heartbeats or split work; Experimental. - Epic doc page above
- Safety: Origin checks against localhost, 127.0.0.1, [::1]; any local process or allowed-origin web page can call tools; setting `DefaultBindAddress` to `any` exposes MCP to the network (advised against); cooked games are not read-only (only `AIRuntimeCallable` filters). - same page
- Several clients: Epic documents multi-editor use (one port per editor, one named entry per editor by hand). The Unreal Assistant panel (runs Claude Code, Codex, Cursor, OpenCode or a custom ACP agent inside the editor) connects to one editor at a time. Whether several external clients can be connected to one editor simultaneously is not stated beyond the "one call at a time" rule. [unverified]
- Claude Code plugin from Epic: `/plugin install unreal-engine-skills-for-claude-code@claude-plugins-official`; needs ModelContextProtocol and AllToolsets enabled and a bash on PATH (Git Bash or WSL) for its hook. Source: [Epic skills repo](https://github.com/epicgames/unreal-engine-skills-for-claude-code-plugin)

Requested toolsets not confirmed by any page I read: ShellToolset, LiveCodingToolset, AutomationTestToolset, AnimBlueprintToolset, BlueprintToolsets, FileSystemToolset, PluginToolset, and SceneCaptureToolset by that exact name (Scene Capture appears as a cooked-runtime toolset). The Claude plugin page and the third-party review also did not name them. The names came from the task brief and may be correct.

### Inferences
- To register for the Claude desktop app (stdio only for local servers), the proxy exe is the likely bridge, but verify its arguments by running `unreal_mcp_proxy.exe --help` on the PC. Alternatively, a local Claude Code or Codex session on the PC can connect directly over HTTP.
- Because the server is single-threaded on the game thread and unauthenticated, route all MCP use through one executor and serialise calls.
- Raise Codex `tool_timeout_sec`, and have agents split compile or capture work into short calls.

### Gaps
- Official per-toolset documentation and the Extras/Proxy README.
- Whether the launcher build ships `Extras/Proxy` with a prebuilt exe.
- Multi-client behaviour.

---

## 5. Unattended build, test, run and capture for a UE 5.9 C++ project

### Takeaway
I could not confirm these from Epic's 5.9 pages (the pages I fetched covered only `-ExecCmds="Automation RunTest ...;Quit"` and `-ReportExportPath`). The commands below are standard UE practice, marked as such; the lead should run each once on the PC and record the real output.

### Cited Findings
- Verified from Epic: `-ExecCmds="Automation RunTest Test1+Test2;Quit"`, `-ExecCmds="Automation RunTest MySet.MySubSet;Quit"`, `-ExecCmds="Automation RunTest Group:MyGroup;Quit"`, `-ReportExportPath="<dir>"` (JSON plus HTML), `-ResumeRunTest`. Source: [Run automation tests](https://dev.epicgames.com/documentation/en-us/unreal-engine/run-automation-tests-in-unreal-engine) (retrieved 2026-12-18)
- Verified from Epic: for commandlets the MCP server needs `-ModelContextProtocolStartServer`; Live Coding cannot add new UFUNCTIONs. Source: [Unreal MCP page](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-mcp-in-unreal-editor)
- Epic pages on Live Coding, the Automation System command line and BuildCookRun returned no usable content to my fetches (empty or GUI-only). [unverified against 5.9 docs]

Practice commands (cmd.exe, paths per assumptions above; not re-confirmed against 5.9 docs)

```
rem 1. Build the editor target (editor must be closed, or Live Coding off)
"C:\Program Files\Epic Games\UE_5.9\Engine\Build\BatchFiles\Build.bat" EchoParkv2Editor Win64 Development -Project="D:\UE\EchoParkv2\EchoParkv2.uproject" -WaitMutex -NoHotReload

rem 2. Headless automation tests, report to disk
"C:\Program Files\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "D:\UE\EchoParkv2\EchoParkv2.uproject" -ExecCmds="Automation RunTests Project.EchoPark; Quit" -unattended -nosplash -nopause -NullRHI -log -ReportExportPath="D:\UE\EchoParkv2\Saved\AutomationReports"

rem 3. Python editor script
"...\UnrealEditor-Cmd.exe" "D:\UE\EchoParkv2\EchoParkv2.uproject" -ExecutePythonScript="D:\UE\EchoParkv2\Scripts\task.py" -unattended -nosplash -NullRHI

rem 4. Packaged build
"C:\Program Files\Epic Games\UE_5.9\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun -project="D:\UE\EchoParkv2\EchoParkv2.uproject" -noP4 -platform=Win64 -clientconfig=Development -build -cook -stage -pak -archive -archivedirectory="D:\UE\EchoParkv2\Packaged" -utf8output -unattended

rem 5. Screenshot run needing a real GPU RHI (no -NullRHI)
"...\UnrealEditor.exe" "D:\UE\EchoParkv2\EchoParkv2.uproject" /Game/Maps/TestMap -game -windowed -ResX=1920 -ResY=1080 -ExecCmds="HighResShot 1920x1080" -unattended -log
```

Notes on those commands (all practice, [unverified for 5.9]):
- Test filters: `Automation List` shows the registered names; both `RunTest` (Epic page) and `RunTests` are used in the wild.
- `-NullRHI` disables rendering: tests that need rendering, screenshots, shaders or scene capture will not work; pure logic, data and animation-math tests are fine. Packaged and screenshot runs need a real RHI and a desktop session (a Windows service or a locked session can break it).
- Exit codes: UBT and UAT return non-zero on failure. The editor's exit code after automation depends on test results; parse the JSON report instead of relying on the exit code.
- Live Coding versus full rebuild: Live Coding patches a running editor (Ctrl+Alt+F11, or via the MCP LiveCoding toolset if present); header changes, new UCLASS or UFUNCTION need an editor restart and a full Build.bat. Do not run Build.bat while the editor holds the binaries with Live Coding active; close the editor first.
- For unattended runs, always capture logs with `-log` and `-abslog=<path>` and read `Saved\Logs`.
- Build.bat tool detection for MSVC 14.44 under VS 2022 depends on the toolchain being installed with the "Game development with C++" workload and the right Windows SDK; mismatches are the most common first-build failure. [unverified for 5.9]

### Inferences
- The lead cannot run these. The PC-side runner must execute them and write stdout, exit code and report paths into the project folder.

### Gaps
- Epic's 5.9 pages for command-line build, Live Coding and automation switches; 5.9 specific pitfalls (none found).
- Movie Render Queue command-line capture details.

---

## 6. Version control for several agents

### Takeaway
No source for this was fetched (Epic's source-control pages were not retrieved). Everything below is established practice. Binary assets cannot be merged, so enforce one writer per asset.

### Cited Findings
- Epic's MCP page says JSON client config is merged but Codex config is write-once; this affects shared config files in the repo. Source: [Unreal MCP page](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-mcp-in-unreal-editor)
- Codex docs say one branch can be checked out in only one worktree. Source: [Worktrees](https://learn.chatgpt.com/docs/environments/git-worktrees.md)

Practice (not sourced here)
- .gitignore for UE: `Binaries/`, `Intermediate/`, `Saved/`, `DerivedDataCache/`, `.vs/`, `*.sln`, `*.suo`, `*.VC.db`, `*.opensdf`, `Build/*` except `Build/Win64/...` items you author, and plugin-level `Binaries/` and `Intermediate/`. Keep `Config/`, `Content/`, `Source/`, `Plugins/*/Source`, the `.uproject`.
- Git LFS `.gitattributes`: `*.uasset filter=lfs diff=lfs merge=lfs -text lockable`, same for `*.umap`, `*.upk`, `*.udk`, `*.fbx`, `*.wav`, `*.png`, `*.tga`, `*.mp4`, `*.exr`, `*.psd`. `lockable` lets `git lfs lock` work.
- Why not merge: `.uasset` and `.umap` are binary serialised packages; a text merge corrupts them.
- Conflict avoidance: assign folder ownership per agent (for example C++ in Source/ to a code agent, Content/Characters to one asset agent), one asset writer at a time, one worktree per agent, merge via a single integrator, and have agents never edit `.uproject`, `Config/Default*.ini` or maps concurrently. The MCP server is single-threaded anyway, so only one agent should drive the editor at a time.

### Inferences
- Because MCP edits write assets inside the one running editor, the editor is a natural single writer; code agents work in worktrees and hand over via commits.

### Gaps
- No Epic-published 5.9 gitignore or LFS guidance retrieved.

---

## 7. Recommended dispatch design (my synthesis, not sourced)

- Cloud lead cannot start programs or reach localhost, so use the project folder as a job queue: lead writes a job file (JSON: runner `codex` or `claude`, model, effort, cwd, prompt file, sandbox) into `D:\UE\EchoParkv2\agent_jobs\inbox`; a small PC-side watcher (started once by the user in a terminal) runs `codex exec -m <model> -c model_reasoning_effort="<effort>" -s <mode> -C <cwd> --json -o <result.txt> -` with the prompt on stdin and writes the JSONL log, final message and exit code into `agent_jobs\outbox`. For Claude agents the watcher would run Claude Code non-interactively (`claude -p`); I did not verify its current flags this session [unverified].
- For Unreal Editor access use a PC-side client (Codex with the project `.codex/config.toml`, or Claude Code with the generated `.mcp.json`) because the cloud lead cannot reach 127.0.0.1:8000. Registering the server in Claude Desktop through the proxy exe may work for the local Chat surface; reaching it from the cloud-linked session is not documented.
- One caveat on all of the above: the watcher is new software on the user's PC; they should review it and run it themselves.
