# Job 0015: fix the park link tools after review

You are a local agent on Hammad's Windows 11 laptop, working in `D:\UE\EchoParkv2`. Read `AGENTS.md`, then `agent_jobs\briefs\0014-park-link-tools.md` and the scripts in `tools\park-link\`. Job 0014 built them and all its local tests passed. An independent reviewer then read them. Its verdict: safe for the park PC itself, but the link is not reliable enough to run unattended. Fix the findings below, keep the scripts small, and prove each fix with the test harness (`bakeoff\_cache\parklink_test\exercise.ps1`, extend it).

Same limits as job 0014: no git command that writes in `D:\UE\EchoParkv2` itself (job 0009 commits there this afternoon), no push outside this disk, no sign-ins, never print environment variables. PowerShell 5.1, plain ASCII. Hammad has already cloned the real link repo to `D:\UE\EchoParkv2\park_link` (branch `main`, no commits yet). Do not touch that clone.

## Critical

**C1. One failing file stops the whole park round before the push.** (`park_sync.ps1`, `link_common.ps1`) Each round is one `try` around pull, heartbeat, files, jobs, reports and push. `[IO.File]::Copy` fails on a file another process holds open for writing, and the trackers keep `poses.jsonl` and other result files open while they run. Then nothing comes home and the lead only sees a stale heartbeat.
- Run each step in its own try/catch, always push at the end of the round, and put the step errors into `heartbeat.json` (an `errors` list).
- Inside the list copy and the `park_files` loop, catch per file and skip that file.
- Copy by opening the source for shared reading (`[IO.File]::Open(src, 'Open', 'Read', 'ReadWrite, Delete')`), and skip files whose length and last write time already match the target. That also stops the loop from rewriting every result file every 20 seconds during GPU measurements, and from reverting an agent's edit to a `park_files` file.
- A bad name, a reparse point or a directory in the way under `bakeoff\results` must skip that entry, not the round.

## Important

**I1. Running `park_start.ps1` again overwrites the agents' edits.** On a second run every kit file is copied over the project, so scripts the park jobs adapted go back to the laptop versions. If the project already holds `tools\park-link\park_sync.ps1`, copy only kit files that are missing, unless a new `-RefreshKit` switch is given.

**I2. `-ProjectDir` is not checked.** Refuse a folder that exists, is not empty and is not a park test folder. Check free space on its drive and stop with a clear message below 100 GB (make the threshold a parameter).

**I3. The uv download can abort the start.** Force TLS 1.2 before the download. Make a failed download a warning: the runner and the link do not need uv.

**I4. Runner rejections never reach the lead.** Publish `agent_jobs\rejected\*.reason.txt` to `from_park\rejected\` and the ledger of delivered ids as `from_park\delivered.json`.

**I5. After a runner restart, jobs waiting in the inbox carry the old token and are lost.** In `park_start.ps1`, before starting the runner: remove each `agent_jobs\inbox\*.json` and `*.tmp` and take its id out of the ledger, so the sync loop delivers it again with the new token.

**I6. No cap on the results mirror, and git operations time out after 120 seconds.** Cap the mirror at 300 MB and 3000 files, skip the rest and report how many were skipped in the heartbeat. Give `pull` and `push` 600 seconds.

**I7. One oversized file in `to_park` jams the laptop loop.** Before committing on the laptop, refuse files over 45 MB in `to_park` with a clear message. Recognise GitHub's size and branch-rule refusals in the push error text and report them as such, not as "will rebase".

**I8. The README.** Rewrite it as the operator's one page, still plain English with no em-dashes, each step marked with who does it:
- Laptop: the clone already exists, so no `git clone` line: start with the attributes line, then `make_kit.ps1`, then `laptop_sync.ps1`. Say that the kit is rebuilt once after job 0009 (stop sync, make kit, start sync).
- Park PC: exact install steps for Git for Windows and for Codex CLI (find out how Codex is installed on this laptop and give the same route, with the command), then clone, then `park_start.ps1`. Describe the GitHub sign-in window ("Connect to GitHub", choices "Sign in with your browser" or "Token") and recommend the Token choice with a token limited to this one repository.
- Add: do not click inside the two script windows (a click can pause a console script until Esc is pressed). Keep the remote session connected or close its window without signing out or locking. Check that the PC will not sleep or restart for updates overnight. Back up `%APPDATA%\obs-studio` before and restore it after.
- Add the Dollars MONO settings, done by Hammad before the capture job: install the trial and sign in. Live tab. Camera "OBS Virtual Camera", resolution 960x540. Settings, Capture tab: People Tracked 5, Enhanced Hands off. Settings, Stream tab: Unreal Engine on (39639), Live Link (UE Plugin) on (12351). Then leave it on the Live tab until the lead says the capture is done, and close it.
- At the end: wait for the queue to drain, stop the windows, check Task Manager for leftover `python`, `codex`, `node`, `uv` and `cmd` processes from the test folder before restarting the Echo Park app. Teardown: `codex logout`, delete `%USERPROFILE%\.codex`, remove the GitHub entry from Windows Credential Manager and revoke the token on GitHub, uninstall what was installed, delete the two folders.
- Recovery: `git -C park_link rebase --abort`, a stale `.git\index.lock`, and how to drop an oversized commit.
- For the lead: write the brief completely before the job file, use a fresh id and a unique brief name for each job.

## Minor, do these if they are quick

1. `laptop_sync.ps1`: refuse a `-LinkDir` that is the project repo itself.
2. `make_kit.ps1`: copy first and delete stale files last. List files skipped for size. Add `.pfx`, `.p12`, `id_rsa`, `.netrc`, `.npmrc`, `auth.json`, `.git-credentials` to the secret-name check. Leave the Dollars MONO handshake files out of the kit (`bakeoff\dollarsmono\*.txt`).
3. `link_common.ps1`: if `ls-remote` shows a branch but the local remote ref is missing, fetch and continue.
4. `park_sync.ps1`: give `nvidia-smi` a timeout. Delete orphan `*.tmp` files in the inbox at start. Refuse a brief whose name already exists in the project with different content.
5. `park_start.ps1`: find `codex` with the same extension filter as `runner.ps1`. Make the dry run say what it still does.
6. Both loops: skip the push when there is nothing to push.

## Prove it

Extend the harness and show real output for: a result file held open for writing by another process (the round must still push everything else and report the error in the heartbeat); a second `park_start` run that keeps an edited script; a refused `-ProjectDir`; a waiting job that survives a runner restart with a new token; a runner rejection that reaches `from_park`; the mirror cap; the oversized `to_park` file. Run `runner.ps1 -SelfTest` from a fresh kit once more.

## Limits

- Time budget: about 60 minutes. Append your entry to `docs\BUILD_LOG.md`.

Your final message: follow `AGENTS.md`. Lead with one line: which findings are fixed and tested, and which are not.
