# Echo Park night link

## Laptop before 22:00

**Hammad** - In Windows PowerShell at `D:\UE\EchoParkv2` use the existing clone. Keep write access to yourself. Anyone who can push can run full-access jobs on the park PC. On GitHub open the repository's Settings > Collaborators and teams and check that nobody else has Write, Maintain or Admin. Organisation owners can always push. So can every member if the organisation's base permission is Write or Admin (organisation Settings > Member privileges). If you cannot see that page, ask an owner.

```powershell
'kit/** -filter' | Add-Content park_link\.git\info\attributes -Encoding Ascii
powershell -NoProfile -ExecutionPolicy Bypass -File tools\park-link\make_kit.ps1 -LinkDir .\park_link
powershell -NoProfile -ExecutionPolicy Bypass -File tools\park-link\laptop_sync.ps1 -LinkDir .\park_link
```

**Hammad** - Check `park_link_laptop_status.json` for a successful push. Rebuild when the lead asks (after job 0009 and the last change to tonight's briefs). Press Ctrl+C to stop sync, repeat the last two lines and leave sync running.

**Hammad** - Make the park PC's token now and test it here. An organisation can block these tokens or hold them for an owner's approval, and 22:00 is too late to find out. On GitHub: your Settings > Developer settings > Personal access tokens > Fine-grained tokens > Generate new token. Resource owner HyperSpaceDXB, only Temp-Echo-Park-Testing, Repository permissions > Contents: Read and write, expiry 7 days or less. Keep it in your password manager. Never put it in chat or in a file. Test it after the first push:

```powershell
git -c credential.helper= ls-remote https://github.com/HyperSpaceDXB/Temp-Echo-Park-Testing.git
```

**Hammad** - Type your GitHub user name, then paste the token as the password. Nothing shows while you paste. A line ending in `refs/heads/main` means the token works. "Repository not found" or "Authentication failed" means it does not work yet: tell the lead. If HyperSpaceDXB is not offered as resource owner, tell the lead too.

**Hammad** - Tonight leave the laptop on power, awake and online, with the Claude app open and laptop sync running. If the laptop sleeps, the lead sees nothing and no new job reaches the park PC.

## Park PC at 22:00

**Hammad** - Close Echo Park and OBS. Back up `%APPDATA%\obs-studio` outside the test folders. Check free space on the drive you will use and tell the lead the number: the full set of tests needs about 110 GB, and the start line refuses under 100 GB. Check for no sleep and no update restart overnight. Stay in the Windows user that is already signed in. Run `Test-Path $HOME\.codex` first. If it says True, someone already uses Codex on this PC: stop and tell the lead before `codex login`. If C: has less than 100 GB free, make a folder on a drive that has, and use it in place of `$HOME` below. Install [Git for Windows](https://git-scm.com/install/windows) and the laptop's [standalone Codex CLI](https://github.com/openai/codex#installing-and-running-codex-cli) in Windows PowerShell.

```powershell
winget install --id Git.Git -e --source winget
powershell -NoProfile -ExecutionPolicy Bypass -Command "Invoke-RestMethod https://chatgpt.com/codex/install.ps1 | Invoke-Expression"
```

**Hammad** - If the Codex line stops with "Could not create SSL/TLS secure channel", use this line instead:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -Command "[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-RestMethod https://chatgpt.com/codex/install.ps1 | Invoke-Expression"
```

**Hammad** - Open a new PowerShell. Run each line separately. Complete Codex login. At "Connect to GitHub", choose "Token" over "Sign in with your browser". Paste a short-lived [fine-grained token](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens) only into that prompt. Select HyperSpaceDXB, only Temp-Echo-Park-Testing, Contents read and write.

```powershell
codex login
Set-Location $HOME
git clone --no-checkout https://github.com/HyperSpaceDXB/Temp-Echo-Park-Testing.git park_link
'kit/** -filter' | Add-Content park_link\.git\info\attributes -Encoding Ascii
git -C park_link checkout HEAD -- .
powershell -NoProfile -ExecutionPolicy Bypass -File park_link\kit\tools\park-link\park_start.ps1 -LinkDir .\park_link -ProjectDir .\EchoParkTests
```

**Hammad** - Enter the NGC key at the hidden prompt or press Enter to skip. Leave both script windows open. Do not click inside either window. A click can pause a script until you press Esc. Stay connected until the lead says the Dollars MONO capture is done: that test needs a live, unlocked desktop. After that you may close the remote window, but never sign out. Windows Remote Desktop locks the screen when you disconnect. That is fine for the remaining tests.

**Hammad** - Install the Dollars MONO trial and sign in while the lead's first jobs start. Wait until the lead says the test feed is running: without a feed MONO answers "Camera failed to start". Then on Live choose "OBS Virtual Camera" at 960x540. In Settings > Capture set People Tracked to 5 and Enhanced Hands off. In Settings > Stream turn on Unreal Engine (39639) and Live Link (UE Plugin) (12351). Return to Live and tell the lead. Stay there until the lead confirms capture is done, then close MONO.

**Lead** - Send jobs with `python3 tools/park-link/lead_send.py <id>` from the project root. Tonight's jobs are listed in `agent_jobs/park_jobs.json`. The helper copies the brief into `park_link\to_park\briefs` first and then publishes the token-free job in `to_park\inbox`, with only the file name in `brief`. A brief that is in the kit must travel byte for byte as it is in the kit, or the park side refuses the job. A brief changed after the last kit build gets a new file name. Use a fresh job ID each time. Extra files go in `to_park\files` and arrive in `park_files\` in the park project. Check `from_park` for heartbeat errors, `results_skipped`, `delivered.json`, `refusals.json`, `rejected` and results.

## Recovery

**Hammad** - Stop the affected sync first. Stop both windows for a park restart. From the clone's parent check `git -C park_link status`. For a stuck rebase run `git -C park_link rebase --abort`. Delete a stale `park_link\.git\index.lock` only after all Git processes using the clone have exited.

**Hammad** - For a size refusal back up edits, run `git -C park_link fetch origin` and check `git -C park_link log origin/main..HEAD`. If the oversized tip is the only unpublished commit, `git -C park_link reset --mixed HEAD~1` drops it and keeps the files. Move the large file out. Never force push. Repeat the relevant start line. Park restarts keep edits and requeue waiting jobs.

**Hammad** - If a start is refused with "needs at least 100 GB free", tell the lead how much is free. For a restart later in the night, when the tests have used the space, add `-MinFreeGB 10` to the start line.

## Finish

**Lead** - Stop sending jobs. Wait for zero waiting and running jobs and save the final results.

**Hammad** - Press Ctrl+C in park sync, runner, then laptop sync. Check Task Manager > Details > Command line for leftover `python`, `codex`, `node`, `uv` and `cmd`. End only test processes from EchoParkTests. Close OBS, restore its backup, restart Echo Park and check it.

**Hammad** - On the park PC run `codex logout`. Remove the test GitHub entry in Credential Manager > Windows Credentials and revoke the token on GitHub. Sign out of test browser sessions. Uninstall only what you installed, including MONO, Git and Codex. Remove the standalone `%LOCALAPPDATA%\Programs\OpenAI\Codex\bin` folder and its user Path entry. Delete `%USERPROFILE%\.codex` only if `Test-Path` said False at the start. Delete the two new folders `EchoParkTests` and `park_link`. If Windows asked tonight whether to allow Python through the firewall, remove those entries in Windows Security > Firewall & network protection > Allow an app through firewall.
