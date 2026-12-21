# Job 0016: rehearse the park side of the link on this laptop, against the real GitHub repository

Read `AGENTS.md` first. Then read `tools\park-link\README.md` and the scripts beside it. Do not read `Saved\Logs`.

## Why

Tonight at 22:00 Hammad has about 20 minutes at the Echo Park PC to get the link running. The scripts in `tools\park-link\` passed their local tests (jobs 0014 and 0015) and two reviews. But the park side has never run against the real GitHub repository, and nobody has followed the README's park steps on a fresh clone. Find what would break tonight while there is still time to fix it. You are testing, not fixing.

## What is running right now, and what you must not disturb

- Hammad's `laptop_sync.ps1` runs in his own PowerShell window against the clone `D:\UE\EchoParkv2\park_link` and pushes every 20 seconds. Never stop it. Never run `make_kit.ps1`. In that clone never run a git command that writes (no add, commit, pull, fetch, push, checkout, reset, stash). You may read it, and you may add and delete files under `park_link\to_park\`, because that is how the lead uses the link.
- The agent runner is running job 0009, which is timing trackers on the GPU. Keep your load light: nothing on the GPU, no parallel hashing or copying, and no second runner (do not start `runner.ps1`).
- Do not change any script, the README, a brief or any other project file. The only project files you write are your report and at most five lines in `docs\BUILD_LOG.md`. Do not commit: job 0009 commits its own work and a second commit could collide with it. The lead commits your report later.
- Never print, log or store credentials. Every git call you make yourself gets `-c credential.interactive=false` and runs with the environment variable `GIT_TERMINAL_PROMPT=0`, so that a missing sign-in fails instead of opening a window on Hammad's screen. If git cannot sign in, stop and report. Do not try to sign in.

## Where you work

A fresh folder outside the project: `$env:TEMP\ep_park_rehearsal`. If it exists, pick a new name. It stands in for the park PC's `$HOME`. Delete it at the end.

## Steps

### 0. Is the link up?

`D:\UE\EchoParkv2\park_link_laptop_status.json` must show a recent `last_push` and an empty `last_error`, and `git ls-remote --heads origin`, run in the laptop clone, must list `main`. If not, check again every minute for 10 minutes, then stop and report that the laptop side is not pushing.

### 1. The README's park PC steps on a fresh clone

In the rehearsal folder run the README's park PC lines exactly as written there, from `git clone --no-checkout` to the checkout, adding only the two git safety settings above. Skip the installs and `codex login`. Record the git version and `git config --show-origin --get core.autocrlf`. Note anything in those lines that fails, asks a question, or would be unclear to a person typing them.

### 2. Is the kit what the laptop has?

Compare every file under `<rehearsal>\park_link\kit\` with the file of the same relative path in `D:\UE\EchoParkv2\`. Report:
- how many are identical;
- how many differ only in line endings, counted by extension, and for every `.cmd`, `.bat` and `.ps1` among them the line endings on both sides (CRLF, LF or mixed);
- any other difference by path, 30 at most, with both modification times. Files under `bakeoff\results\` can differ because job 0009 is writing there, and a file the lead edited after the kit was built can differ too: list these apart and do not count them as faults.

One pass, one thread.

### 3. `park_start.ps1` in dry-run mode

From the rehearsal folder run the README's start line with two extra switches, `-DryRun -MinFreeGB 5`. Expected: it ends without an error, `EchoParkTests\` holds the kit files, `EchoParkTests\tools\bin\uv.exe` exists and answers `--version`, and neither a runner nor a sync loop was started. Run the same line a second time: it must accept the existing test project. Then parse every `.ps1` under `EchoParkTests\tools\` with `[System.Management.Automation.Language.Parser]::ParseFile` and report any syntax error. This catches damage from line-ending conversion.

### 4. A real round trip, without a runner

a. In the **laptop clone**, as the lead would do it, briefs first and the jobs last:
   - Copy `park_link\kit\agent_jobs\briefs\p01-facts.md` byte for byte to `park_link\to_park\briefs\p01-facts.md`. Say whether the kit's copy equals `D:\UE\EchoParkv2\agent_jobs\briefs\p01-facts.md`.
   - Write `park_link\to_park\briefs\0010-bakeoff-mhr-rig.md` as the kit's file of that name plus one extra line at the end. This is a deliberate mismatch with the kit's copy.
   - Write `park_link\to_park\files\rehearsal\hello.txt` with one line of text.
   - Write two job files into `park_link\to_park\inbox\`, each as `<id>.tmp` first and then renamed to `<id>.json`, ASCII, with exactly these fields and no `token` field:
     `{"id":"rehearsal-0016a","runner":"codex","model":"gpt-6-luna","effort":"low","brief":"p01-facts.md","timeout_minutes":5}`
     `{"id":"rehearsal-0016b","runner":"codex","model":"gpt-6-luna","effort":"low","brief":"0010-bakeoff-mhr-rig.md","timeout_minutes":5}`
b. Wait until Hammad's loop has pushed them: the status file's `last_push` moves on.
c. Start `EchoParkTests\tools\park-link\park_sync.ps1` as a child process with `-LinkDir <rehearsal>\park_link -ProjectDir <rehearsal>\EchoParkTests -IntervalSeconds 10` and a lead token made with `ConvertTo-SecureString 'rehearsal-only-not-a-real-token' -AsPlainText -Force`. A SecureString cannot travel on a command line, so use a small wrapper script in the rehearsal folder. No runner is running there, so the delivered job simply stays in the test project's inbox. Let it run until `EchoParkTests\agent_jobs\inbox\rehearsal-0016a.json` exists and it has pushed at least three heartbeats, or 6 minutes have passed. Then stop that one process by its process id. Stop nothing else.
d. Check the "park" side:
   - `EchoParkTests\agent_jobs\inbox\rehearsal-0016a.json`: `brief` is `agent_jobs\briefs\p01-facts.md`, it has a `token` field, the other fields are unchanged. Then read the validation in `tools\agent-runner\runner.ps1` (the fields, and how the brief path is resolved): would the runner accept this file?
   - `EchoParkTests\agent_jobs\park_delivered.txt` lists `rehearsal-0016a` and not `rehearsal-0016b`.
   - `EchoParkTests\park_files\rehearsal\hello.txt` arrived.
   - `<rehearsal>\park_link\from_park\refusals.json` names `rehearsal-0016b.json` with the reason "brief name already has different content".
   - `heartbeat.json`: give its `errors` and `results_skipped`.
e. Check the laptop side, after waiting up to 2 minutes for Hammad's loop to pull: `park_link\from_park\heartbeat.json` is there with a time from the last minutes, `delivered.json` lists `rehearsal-0016a`, `refusals.json` shows the refusal, `from_park\results\` has files, and `park_link_laptop_status.json` shows no error. Copy the exact text of `delivered.json` and `refusals.json` into your report, because the lead's helper `tools\park-link\lead_send.py` parses them.

### 5. Two small checks

- The README's fallback line for installing Codex sets TLS 1.2 before the download. Prove that part without installing anything: run `powershell -NoProfile -Command "[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; (Invoke-RestMethod https://chatgpt.com/codex/install.ps1).Length"` and report whether it prints a number.
- How much disk will the park PC need? Give the size in GB of each folder directly under `D:\UE\EchoParkv2\bakeoff\` and the total. One light pass, for example `robocopy <folder> NULL /L /S /NJH /NFL /NDL /BYTES /R:0 /W:0`, reading the Bytes line.

### 6. Clean up

This step matters most. Do it even if an earlier step failed.

- In the laptop clone delete `to_park\inbox\rehearsal-0016a.json`, `to_park\inbox\rehearsal-0016b.json` and any `.tmp` of yours, `to_park\briefs\p01-facts.md`, `to_park\briefs\0010-bakeoff-mhr-rig.md` and the folder `to_park\files\rehearsal`. Delete nothing else there.
- Wait until Hammad's loop has pushed the deletions, then prove it with `git ls-remote` and `git ls-tree -r --name-only origin/main -- to_park` in the laptop clone: none of those paths may be listed. A job file left in `to_park\inbox` would be run by the park PC at 22:00.
- Make sure your `park_sync.ps1` process is gone. Delete the rehearsal folder.
- The rehearsal's `from_park\` files stay in the repository. That is expected: the real park PC overwrites them tonight. Say so in the report.

## Report

Write `tools\park-link\REHEARSAL_2026-12-21.md` in plain English, no em-dashes:
- First a list "What would have gone wrong at 22:00", most serious first, each with the exact message or evidence and the smallest fix you would suggest. Do not apply it. If nothing would have gone wrong, say so.
- Then each step with PASS or FAIL and the evidence: the command and the lines of output that matter. No credentials.
- Then the facts: git version and autocrlf, the line-ending table, the disk sizes.

Append at most five lines to `docs\BUILD_LOG.md`.

## Limits

45 minutes. If time runs short, do step 6 first, then report what you have.

Your final message: follow `AGENTS.md`. Lead with one line: would the park side have worked tonight, yes or no, and the most serious finding.
