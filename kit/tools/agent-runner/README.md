# Agent runner

A small PowerShell script that lets the lead (Claude, in the Echo Park chat) run local Codex agents on this laptop. The chat cannot start programs here, so it writes task files into a folder and this script picks them up.

Hammad chose this method on 18 Dec 2026, with full access for local agents (decisions D18 and D19 in `docs/QUESTIONS_AND_DECISIONS.md`).

## What it does

1. Watches `agent_jobs\inbox` for `*.json` job files.
2. Checks each job: valid fields, a brief that lies inside this project, and the lead token.
3. Starts `codex exec` with the model and reasoning effort the job names, and feeds it the brief.
4. Saves the event log, the agent's final message and the exit code in `agent_jobs\done\<job id>\`.
5. Rewrites `agent_jobs\runner_status.json` every two seconds, so the lead can see it is alive.

It never runs anything other than `codex exec`, which it calls by its full path. It removes the lead token from a job the moment the job is accepted, so no finished or running job holds it. A job still waiting in the inbox does carry the token, so the lead only queues a job when a slot is free.

## Start it

Open a terminal in `D:\UE\EchoParkv2` and run the self test first. It needs no Codex and takes a few seconds:

```
powershell -ExecutionPolicy Bypass -File tools\agent-runner\runner.ps1 -SelfTest
```

If it prints `SELF TEST PASSED`, start the runner with the hash the lead gave you in the chat:

```
powershell -ExecutionPolicy Bypass -File tools\agent-runner\runner.ps1 -TokenHash <hash from the chat>
```

Leave that window open. `-ExecutionPolicy Bypass` applies to this one process only. It is needed because the script is not signed.

## Pause and stop

- Pause new jobs: create an empty file `agent_jobs\STOP`. Delete it to resume.
- Stop the runner: Ctrl+C in its window. Agents that are already running finish on their own. Start the runner again later and it picks up where it left off.
- Stop one agent: end its `codex` process in Task Manager. The runner records the job as failed or interrupted.

## What you should know before running it

- **Full access.** By default agents run with `-s danger-full-access`, which is Codex without a sandbox. They can do anything your Windows account can. To restrict them, start the runner with `-Sandbox workspace-write`. Some Unreal builds and webcam access may then fail.
- **The lead token.** A job is only accepted if it carries a token whose SHA-256 matches the hash you started the runner with. The token lives only in the chat. This stops anything other than the lead (for example a research agent that read a hostile web page) from dropping a job into the inbox. If the chat loses the token, the lead makes a new one and you restart the runner with the new hash.
- **Everything is logged.** Each job keeps its brief, its full event log and its final message under `agent_jobs\done\`. The console shows every start and finish.
- **At most three agents run at once.** Change it with `-MaxParallel`.

## Options

| Option | Default | Meaning |
|---|---|---|
| `-TokenHash <hex>` | none | SHA-256 of the lead token. Required unless `-NoToken` |
| `-NoToken` | off | Skip the token check. Anything dropped into the inbox is executed |
| `-Sandbox <mode>` | `danger-full-access` | `danger-full-access`, `workspace-write` or `read-only` |
| `-MaxParallel <n>` | 3 | Agents running at the same time |
| `-DefaultTimeoutMinutes <n>` | 60 | Used when a job gives no timeout |
| `-SelfTest` | off | Check the queue with a stub, then exit |

## Job file format

The lead writes these. Shown here so you can read what is being asked.

```json
{
  "id": "0001-preflight",
  "runner": "codex",
  "model": "",
  "effort": "medium",
  "brief": "agent_jobs/briefs/0001-preflight.md",
  "timeout_minutes": 45,
  "token": "<lead token>"
}
```

An empty `model` means the Codex default for your account. Every brief is kept in `agent_jobs\briefs\` and committed to git, so there is a full record of what each agent was asked to do.

The lead writes each job as `<id>.tmp` and then renames it to `<id>.json`, so the runner never reads half a file. A job id can be used once.

## Folders

| Folder | Holds |
|---|---|
| `agent_jobs\briefs` | The brief for every job. Kept in git |
| `agent_jobs\inbox` | Jobs waiting to start |
| `agent_jobs\running` | Jobs in progress |
| `agent_jobs\done` | Finished jobs: `job.json`, `result.json`, `last_message.md`, `events.jsonl`, `stderr.log` |
| `agent_jobs\rejected` | The reason for each refused job |

## Status

Written by Claude on 18 Dec 2026. A second agent reviewed it line by line and its findings were fixed. Neither could run PowerShell, so the self test above is its first real run. If it fails, paste the output into the chat.

The self test works in its own folder, `agent_jobs\_selftest-<time>`, and removes it afterwards. It never touches real jobs.

The first two real jobs double as checks of the runner itself:

- `0000-exitcode-check` asks for a model name that does not exist. It must end with status `failed`. That proves a Codex error reaches the result file.
- `0001-preflight` inventories the laptop and sets up git.
