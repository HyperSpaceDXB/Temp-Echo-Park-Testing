# Job 0014: tools that link this laptop to the Echo Park PC

You are a local agent on Hammad's Windows 11 laptop, working in `D:\UE\EchoParkv2`. Read `AGENTS.md` and `docs\STATE.md` (section 6b) first. This is process tooling that Hammad asked for. It will run unattended tonight on a production PC, so it has to be small, plain and safe. A second agent reviews it after you.

## Why

Tonight from 22:00 the tracker tests move to the Echo Park PC (RTX 4090), which Hammad reaches only by remote desktop. The lead (Claude, in the chat on this laptop) cannot touch that PC's disk. Jobs and results therefore travel through a small private GitHub repository, "the link repo". Hammad creates it and signs in on both machines. You build and test the tools. **You do not create repositories, sign in anywhere, or push to GitHub.**

## The link repo layout

```
kit/                 a copy of what the park PC needs from this project (made on the laptop)
to_park/inbox/       job files from the lead, without a token
to_park/briefs/      the briefs those jobs point to
to_park/files/       other small files the lead wants to send
from_park/           written only by the park side: heartbeat, runner status, finished jobs, results
```

Rule that prevents conflicts: the laptop side only ever changes `kit/` and `to_park/`. The park side only ever changes `from_park/`.

On the laptop the link repo is cloned to `D:\UE\EchoParkv2\park_link` (the lead adds that folder to the main `.gitignore`). On the park PC it is cloned to a folder next to the project.

## What to build, in `tools\park-link\`

PowerShell 5.1 compatible, plain ASCII, no modules to install. Follow the style of `tools\agent-runner\runner.ps1`.

1. `make_kit.ps1 -LinkDir <path>`: fills `kit\` in the link clone. Take the files of this project that git tracks or that are untracked but not ignored (`git ls-files --cached --others --exclude-standard`, a read-only command), plus `bakeoff\clips\*.mp4`. Leave out: `Source\`, `Config\`, `Content\`, `*.uproject`, `.codex\`, `Saved\`, `agent_jobs\inbox\`, `agent_jobs\running\`, `agent_jobs\done\`, `agent_jobs\rejected\`, `park_link\`, `docs\research\2026-12-21\output\`, anything under a folder named `out`, `third_party`, `models`, `.venv` or `_cache`, and any single file over 30 MB. Make the copy exact (remove files from `kit\` that no longer belong). Print a summary: file count and total size. Refuse to run if a file that looks like a secret would be copied (names containing `token`, `secret`, `apikey`, `.env`, `credentials`, or `.pem`/`.key` files): list them and stop.
2. `laptop_sync.ps1 -LinkDir <path> [-IntervalSeconds 20]`: a loop. Each round: pull with rebase, stage only `kit` and `to_park`, commit if anything changed, push. Write its own state to `<LinkDir>\..\park_link_laptop_status.json` each round (time, last successful pull and push, last error text). Never changes `from_park`. A failed network call must not stop the loop. Only one instance (mutex).
3. `park_sync.ps1 -LinkDir <path> -ProjectDir <path> [-IntervalSeconds 20]`: the loop on the park PC. It takes the runner's lead token as a SecureString parameter or from a variable set by `park_start.ps1`, and never writes it anywhere except into the job files it delivers. Each round:
   - pull with rebase;
   - for every `to_park\inbox\*.json` whose id has not been delivered yet (keep the list of delivered ids in `<ProjectDir>\agent_jobs\park_delivered.txt`): check the id with the same pattern the runner uses, check that the brief it names exists in `to_park\briefs\` and has a plain file name, copy the brief into `<ProjectDir>\agent_jobs\briefs\`, then write the job into `<ProjectDir>\agent_jobs\inbox\` with the token added, as `<id>.tmp` renamed to `<id>.json`. Deliver each id once, ever;
   - copy `to_park\files\**` into `<ProjectDir>\park_files\` (plain relative paths only, nothing that climbs out of the folder);
   - refresh `from_park\`: `heartbeat.json` (time, computer name, loop count, free disk space, one line per GPU from `nvidia-smi` with memory used and utilisation), `status\runner_status.json`, for each finished job `done\<id>\result.json` and `last_message.md` and the last 4000 characters of `stderr.log`, `results\` as a mirror of `<ProjectDir>\bakeoff\results\` without videos and without files over 2 MB, and `docs\BUILD_LOG.md`;
   - stage only `from_park`, commit if anything changed, push.
   A failed network call must not stop the loop. Only one instance. Nothing it reads from the repo is ever executed.
4. `park_start.ps1 -LinkDir <path> -ProjectDir <path> [-MaxParallel 3]`: the one command Hammad runs on the park PC. It:
   - checks that `git`, `codex` and `nvidia-smi` are found and that `codex` answers `--version`. If something is missing it says exactly what to install and stops;
   - copies `kit\*` into the project folder (creating it), without deleting anything that is already there;
   - puts `uv.exe` into `<ProjectDir>\tools\bin\` if `uv` is not already available there (download the official Windows x64 release for the same version this laptop has, check its SHA-256 against the published checksum, and say what you pinned);
   - asks once for the NGC key with `Read-Host` (Enter skips) and keeps it only in the environment of the processes it starts;
   - creates a random lead token in memory, starts `tools\agent-runner\runner.ps1` in a new window with that token's SHA-256 as `-TokenHash` and the given `-MaxParallel`, and then runs the `park_sync` loop in its own window with the token;
   - prints how to stop both, and that running it again makes a new token for both.
5. `README.md` in the same folder, in plain English with no em-dashes, written for Hammad:
   - "Before 22:00, on the laptop": create the private repo, the three or four git commands to clone it into `park_link`, run `make_kit.ps1`, start `laptop_sync.ps1`.
   - "At 22:00, on the park PC by remote desktop": install Git for Windows and Codex CLI, sign in to Codex, clone the link repo (signing in to GitHub in the browser when asked), run `park_start.ps1`, close the Echo Park app.
   - "At the end": stop the two windows, restart the Echo Park app, and how to remove everything again: the folders, the GitHub sign-in on that PC (Windows Credential Manager), Codex.
   Keep it to one page. Mark each step with who does it.

## Test it here, without GitHub

Use a bare repository on disk as the stand-in for GitHub, under `bakeoff\_cache\parklink_test\` (two clones: one "laptop", one "park", and a fake park project folder). Show with real command output that:
- a job file and its brief dropped into the laptop clone's `to_park` arrive in the fake park project's `agent_jobs\inbox` and `briefs`, once, with a token added, and are not delivered again on later rounds;
- a job file with a bad id, a missing brief, or a brief name with a path in it is refused and reported in `from_park`;
- fake results and a fake `runner_status.json` on the park side arrive in the laptop clone's `from_park`, while a video and a 3 MB file are left out;
- both loops survive the remote being unreachable for a minute (rename the bare repository and rename it back);
- both sides committing in the same minute does not produce a conflict;
- `make_kit.ps1` makes a kit from this project, with its file count and size, and none of the excluded folders in it;
- `park_start.ps1` can be dry-run with a `-WhatIf`-style switch that does everything except start the runner and the loop.
Run the real `runner.ps1 -SelfTest` once from a kit copy, to prove the kit holds a working runner.

## Limits

- In `D:\UE\EchoParkv2` itself run no git command that writes: another job commits there this afternoon. Git writes are fine inside your test clones.
- Do not push anywhere outside this disk. Do not sign in to anything. Do not print environment variables.
- Do not touch `agent_jobs\inbox`, `running` or `done` of the real project.
- Time budget: about 90 minutes. Append your entry to `docs\BUILD_LOG.md`.

Your final message: follow `AGENTS.md`. Lead with one line: do all the tests pass, and what Hammad has to type on each machine.
