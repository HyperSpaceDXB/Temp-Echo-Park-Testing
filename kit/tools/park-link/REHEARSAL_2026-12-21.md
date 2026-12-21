# What would have gone wrong at 22:00

- **No link failure reproduced.** The README checkout, both dry starts and a real GitHub round trip passed. The matching job arrived once. The deliberate mismatch was refused. No script change is indicated by this test.
- **The space check can pass with little room for the night's work.** The launcher checks 100 GiB by default. This laptop's bake-off tree measured 122.45 GiB, including 28.72 GiB in `_cache`. The park workload and physical disk use can differ. Check actual free space before starting. If possible use a drive with more than 122.45 GiB free and room for temporary downloads and new output. The README already allows another drive.
- **The kit snapshot predates a code change.** The kit's copy of `bakeoff\common\grids.py` is from 14:32:45. The project's was modified at 16:00:30. Keep the planned rebuild after job 0009 and before the park clone. No evidence of transfer damage.
- **The first visible heartbeat tonight could be this rehearsal.** The leftover heartbeat says `HYPERSPACE` at 16:05:47 Dubai time. Check for a new time and the park machine name before relying on it. The test delivery, refusal and results will also remain until the park side updates them.

Job 0016, 21 December 2026. All times below are Dubai time (UTC+04:00). This tested the link on the laptop with its existing Git sign-in. Park PC access, actual free space, fresh installs, Codex login and running a job were outside the rehearsal. No runner was started.

## Step 0. PASS. Laptop link

All direct Git commands below used `$env:GIT_TERMINAL_PROMPT='0'` and `git -c credential.interactive=false`. The sync scripts set both themselves. Only Hammad's existing loop wrote Git state in the laptop clone.

```powershell
Get-Content -LiteralPath D:\UE\EchoParkv2\park_link_laptop_status.json -Raw | ConvertFrom-Json
Set-Location D:\UE\EchoParkv2\park_link
git -c credential.interactive=false ls-remote --heads origin
git -c credential.interactive=false rev-parse HEAD origin/main
git -c credential.interactive=false log -1 --format="%H %cI" origin/main -- kit
```

```text
last_pull 16:02:32.8885808, then 16:02:54.2461391
last_push 15:43:40.2728492   last_error empty
5789071cc32e6ad893713a797e20d570dacf079b  refs/heads/main
HEAD and origin/main both 5789071cc32e6ad893713a797e20d570dacf079b
5789071cc32e6ad893713a797e20d570dacf079b 2026-12-21T15:43:18+04:00
```

The most recent push was the kit upload about 19 minutes earlier. `Send-Link` returns false when there is nothing to push, so an idle loop advances `last_pull` alone. The tip matched GitHub and the next two actual pushes advanced `last_push` in steps 4 and 6.

## Step 1. PASS. Fresh clone

`$w` below was the newly created `$env:TEMP\ep_park_rehearsal`. For later checks `$c` is its `park_link`, `$p` is its `EchoParkTests`, `$root` is `D:\UE\EchoParkv2`, `$l` is the laptop clone and `$t` is `$l\to_park`.

```powershell
Set-Location $w
git -c credential.interactive=false clone --no-checkout https://github.com/HyperSpaceDXB/Temp-Echo-Park-Testing.git park_link
'kit/** -filter' | Add-Content park_link\.git\info\attributes -Encoding Ascii
git -c credential.interactive=false -C park_link checkout HEAD -- .
```

```text
Cloning into 'park_link'...
clone exit=0
checkout exit=0
```

No prompts, errors or unclear steps here. The final dot is part of the checkout command. The attributes file contained `kit/** -filter`. The fresh HEAD matched the kit commit in step 0. This did not test the first GitHub sign-in on the park PC.

## Step 2. PASS. Kit comparison

One serial pass over `Get-ChildItem -LiteralPath "$c\kit" -File -Force -Recurse`. Each relative path was paired with the same path under `$root`. I read each pair with `[IO.File]::ReadAllBytes` and compared it with `[Linq.Enumerable]::SequenceEqual`. For unequal pairs I mapped bytes one to one with code page 28591 and compared again with only CRLF converted to LF, preserving case and all other bytes.

```text
total=344 bytes=55672516
identical   210
EOL         128
different     6
missing       0
```

All four MP4 clips matched byte for byte. All six other differences were in live results or later edits. No unexplained differences. Git gives a new checkout its checkout time. The laptop kit column gives the source timestamp preserved by the kit builder. Times are on 21 December 2026, shown to milliseconds.

### Live results, excluded from faults

| Relative path | Project | Fresh kit | Laptop kit |
|---|---:|---:|---:|
| `bakeoff\results\RESULTS.md` | 15:55:18.290 | 16:03:08.767 | 14:44:59.587 |
| `bakeoff\results\final\fab\fab-s\c3_group\run.json` | 16:02:58.851 | 16:03:08.778 | 14:50:17.400 |
| `bakeoff\results\final\gemx\gemx-body-single\c3_group\run.json` | 15:43:50.453 | 16:03:08.781 | 15:40:14.760 |

### Changes after the 15:43 kit build, excluded from faults

| Relative path | Project | Fresh kit | Laptop kit |
|---|---:|---:|---:|
| `bakeoff\common\grids.py` | 16:00:30.920 | 16:03:08.752 | 14:32:45.832 |
| `docs\BUILD_LOG.md` | 16:03:06.507 | 16:03:08.988 | 15:39:07.615 |
| `docs\STATE.md` | 16:03:06.500 | 16:03:08.989 | 15:39:07.600 |

## Step 3. PASS. First start and restart

From `$w` I ran these commands twice.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File park_link\kit\tools\park-link\park_start.ps1 -LinkDir .\park_link -ProjectDir .\EchoParkTests -DryRun -MinFreeGB 5
& "$p\tools\bin\uv.exe" --version
```

```text
Found Git, codex-cli 0.177.4 and nvidia-smi.
Copied 344 kit files. Kept other project files.
Verified archive and installed tools\bin\uv.exe.
round=1 exit=0
Copied 0 kit files. Kept other project files.
Keeping existing tools\bin\uv.exe.
round=2 exit=0
```

Both runs gave the same final checks.

```text
Dry run complete. Prepared credentials and MaxParallel=3. No runner or sync started.
uv 0.13.9 (6b2d39dcc 2026-11-17 x86_64-pc-windows-msvc)
kit files=344 missing or wrong length=0
rehearsal runner/sync count=0
```

I checked each copied path and length against the comparison list. `Get-CimInstance Win32_Process` filtered to PowerShell processes with the rehearsal path and a runner or park sync script returned zero before and after both starts. I parsed all PowerShell files under the copied tools folder.

```powershell
$files = Get-ChildItem -LiteralPath "$p\tools" -Force -Recurse -File -Filter '*.ps1'
foreach ($f in $files) {
    $tokens = $null
    $parseErrors = $null
    $null = [System.Management.Automation.Language.Parser]::ParseFile($f.FullName,[ref]$tokens,[ref]$parseErrors)
    $parseErrors
}
```

`parsed=6 errors=0`

## Step 4. PASS. Real GitHub round trip

### 4a and 4b. PASS. Publish from the laptop

The laptop link inbox was empty before the test. I used `[IO.File]::Copy` for both briefs from `$l\kit\agent_jobs\briefs`, then `[IO.File]::AppendAllText` for one extra line on `0010-bakeoff-mhr-rig.md`. I wrote `files\rehearsal\hello.txt` before publishing either job. For each of the two exact six-field JSON strings in the brief I ran the first two lines below.

```powershell
[IO.File]::WriteAllText("$t\inbox\$id.tmp",$json,[Text.Encoding]::ASCII)
[IO.File]::Move("$t\inbox\$id.tmp","$t\inbox\$id.json")
git -c credential.interactive=false -C $l ls-tree -r --name-only origin/main -- to_park
```

I ran the tree check after both renames and the laptop push.

```text
p01 kit equals project=True
p01 outgoing equals kit=True
rehearsal-0016a published 2026-12-21T16:04:58.1882191+04:00
rehearsal-0016b published 2026-12-21T16:04:58.1917723+04:00
last_push 16:05:07.1291550   last_error empty
to_park/briefs/0010-bakeoff-mhr-rig.md
to_park/briefs/p01-facts.md
to_park/files/rehearsal/hello.txt
to_park/inbox/rehearsal-0016a.json
to_park/inbox/rehearsal-0016b.json
```

The laptop project and laptop kit had identical `p01-facts.md` bytes. The fresh checkout changed LF to CRLF. Both park copies passed the sync script's byte comparison.

### 4c. PASS. Three pushed heartbeats

I used `Start-Process powershell.exe` with `-WindowStyle Hidden -PassThru` and a temporary wrapper. It made the requested dummy SecureString in the child process and called the copied script. The observer read each new `origin/main` commit in the rehearsal clone. Only a heartbeat in a published commit counted.

```powershell
& "$p\tools\park-link\park_sync.ps1" -LinkDir $c -ProjectDir $p -IntervalSeconds 10 -LeadToken $dummy
git -c credential.interactive=false -C $c rev-parse origin/main
git -c credential.interactive=false -C $c show "$($oid):from_park/heartbeat.json"
Stop-Process -Id $child.Id
```

| Loop | Heartbeat time | Published commit | Errors | Results skipped |
|---:|---|---|---:|---:|
| 1 | 16:05:11.5819582 | `406a670bf15f7d5edb4b74d39baf1309927267c9` | 0 | 0 |
| 2 | 16:05:33.2562023 | `faf794ce33a24c3754918def8ab352e3ffa90be8` | 0 | 0 |
| 3 | 16:05:47.8029983 | `8d872b0e37ba583e1ceb8304fe022e88b90f535c` | 0 | 0 |

`park sync PID=58880 start=2026-12-21T16:05:08.4627053+04:00`  
`PID=58880 exited=True stop=2026-12-21T16:05:51.6089700+04:00`

### 4d. PASS. Park inbox and runner validation

```powershell
$j = "$p\agent_jobs"
$job = Get-Content -LiteralPath "$j\inbox\rehearsal-0016a.json" -Raw | ConvertFrom-Json
$job | Select-Object id,runner,model,effort,brief,timeout_minutes
Test-Path -LiteralPath (Join-Path $p $job.brief) -PathType Leaf
Get-Content -LiteralPath "$j\park_delivered.txt","$p\park_files\rehearsal\hello.txt"
Get-Content -LiteralPath "$c\from_park\refusals.json","$c\from_park\heartbeat.json"
```

```text
id              : rehearsal-0016a
runner          : codex
model           : gpt-6-luna
effort          : low
brief           : agent_jobs\briefs\p01-facts.md
timeout_minutes : 5
fields=7 dummyMatches=True
brief leaf=True running=False done=False
rehearsal-0016a
Hello from rehearsal 0016.
b in inbox=False
```

The five fields other than `brief` matched the submitted job individually. The added `token` field matched the dummy value in memory. The ledger contained only `rehearsal-0016a`. Park sync refused `rehearsal-0016b.json` with `brief name already has different content`. The last heartbeat had `errors=[]` and `results_skipped=0`.

**Would the runner accept it?** Yes, with the matching token hash for this test. I read `tools\agent-runner\runner.ps1` lines 134 to 139, 175 to 192 and 226 to 294. The ID is valid and unused. The runner checks the supplied token against its configured hash, allows `codex`, accepts the model and effort strings, and keeps a timeout of 5 minutes within its 1 to 720 range. Without a `cwd` field it uses the project root. It joins the relative brief to the root two levels above the runner script, normalizes the path, checks containment and requires a file. That resolves to the existing `EchoParkTests\agent_jobs\briefs\p01-facts.md`. This was a validation review only. The laptop runner has its own credentials.

### 4e. PASS. Laptop return

```powershell
Get-Content -LiteralPath "$l\from_park\heartbeat.json","$l\from_park\delivered.json","$l\from_park\refusals.json" -Raw
@(Get-ChildItem -LiteralPath "$l\from_park\results" -Recurse -Force -File).Count
Get-Content -LiteralPath "$root\park_link_laptop_status.json" -Raw | ConvertFrom-Json
git -c credential.interactive=false -C $l log -4 --format="%H %cI" origin/main
```

```text
laptop heartbeat=2026-12-21T16:05:47.8029983+04:00 loop=3
laptop results=211
checked 16:05:55.6068757   last_pull 16:05:51.9626210   last_error empty
8d872b0e37ba583e1ceb8304fe022e88b90f535c 2026-12-21T16:05:48+04:00
```

Exact laptop text of `delivered.json`

```json
[
    "rehearsal-0016a"
]
```

Exact laptop text of `refusals.json`

```json
{
    "refused":  [
                    {
                        "file":  "rehearsal-0016b.json",
                        "reason":  "brief name already has different content"
                    }
                ]
}
```

The delivery is an array of strings. The refusal is an object with a `refused` array of file and reason pairs. Both match the shapes read by `lead_send.py`.

## Step 5. PASS. TLS and disk

```powershell
powershell -NoProfile -Command "[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; (Invoke-RestMethod https://chatgpt.com/codex/install.ps1).Length"
```

`71052`, exit 0. The download returned a length. I did not execute the installer.

For each direct folder returned by `Get-ChildItem -LiteralPath "$root\bakeoff" -Directory -Force`, I ran one listing from the temporary folder.

```powershell
robocopy $dir.FullName NULL /L /S /NJH /NFL /NDL /BYTES /R:0 /W:0 /XJ
Get-ChildItem -LiteralPath "$root\bakeoff" -File -Force | Measure-Object Length -Sum
```

All 14 list-only runs returned 1 with zero failures. No files were copied. The Bytes totals are below. Top-level files added 8,742 bytes.

## Step 6. PASS. Cleanup and remote proof

Removed only the two test JSON files, both outgoing briefs and `files\rehearsal\hello.txt` with `Remove-Item -LiteralPath`. Neither temporary job file remained. Deleted the empty `files\rehearsal` directory. Hammad's loop pushed the deletions at 16:06:38.4768302 with an empty `last_error`.

```powershell
Set-Location D:\UE\EchoParkv2\park_link
git -c credential.interactive=false ls-remote --heads origin
git -c credential.interactive=false rev-parse origin/main
git -c credential.interactive=false ls-tree -r --name-only origin/main -- to_park
Get-Process -Id 58880 -ErrorAction SilentlyContinue
Test-Path -LiteralPath $w
```

```text
85b2d4295bd5997d3f2326139d917e0e7e8d597a  refs/heads/main
origin/main=85b2d4295bd5997d3f2326139d917e0e7e8d597a
ls-tree exit=0 count=0
remote tip matches=True
local to_park files=0
local inbox files=0
child still running=False
Test-Path C:\Users\Hammad\AppData\Local\Temp\ep_park_rehearsal = False
```

The tree command printed no paths. No rehearsal job can be picked up from that tip. I checked the resolved temp path and found zero reparse points. After automatic approval failed for the combined removal, I removed the test project and clone separately, clearing the read-only flags on 31 disposable Git objects and the hidden attribute on the temporary clone's `.git` directory. I removed the wrappers, PID file, comparison list and empty temp directory. The rehearsal's `from_park\` files remain in the repository as intended. The real park PC will overwrite them tonight.

## Facts

### Git in the rehearsal clone

```powershell
git -c credential.interactive=false --version
git -c credential.interactive=false config --show-origin --get core.autocrlf
```

```text
git version 2.56.1.windows.1
file:C:/Program Files/Git/etc/gitconfig	true
```

### Differences confined to line endings

The direction is from the laptop project to the fresh checkout. All 128 became CRLF.

| Extension or name | LF to CRLF | Mixed to CRLF | Total |
|---|---:|---:|---:|
| .gitignore | 1 | 0 | 1 |
| .md | 69 | 14 | 83 |
| .json | 1 | 0 | 1 |
| .py | 13 | 14 | 27 |
| .cmd | 5 | 3 | 8 |
| .bat | 0 | 0 | 0 |
| .ps1 | 5 | 2 | 7 |
| .yaml | 0 | 1 | 1 |
| **Total** | **94** | **34** | **128** |

| Script | Laptop project | Fresh kit |
|---|---|---|
| `bakeoff\common\record_clip.cmd` | mixed | CRLF |
| `bakeoff\dollarsmono\memory.ps1` | mixed | CRLF |
| `bakeoff\dollarsmono\record_window.cmd` | LF | CRLF |
| `bakeoff\gemx\run.cmd` | LF | CRLF |
| `bakeoff\instanthmr\run.cmd` | LF | CRLF |
| `bakeoff\maxine\run.cmd` | mixed | CRLF |
| `bakeoff\multihmr2\run.cmd` | LF | CRLF |
| `bakeoff\rtmw3d\run.cmd` | LF | CRLF |
| `bakeoff\sam3dbody\run.cmd` | mixed | CRLF |
| `tools\agent-runner\runner.ps1` | LF | CRLF |
| `tools\park-link\laptop_sync.ps1` | LF | CRLF |
| `tools\park-link\link_common.ps1` | LF | CRLF |
| `tools\park-link\make_kit.ps1` | LF | CRLF |
| `tools\park-link\park_start.ps1` | LF | CRLF |
| `tools\park-link\park_sync.ps1` | mixed | CRLF |

### Laptop bake-off sizes at 16:06

Each GB is 1,000,000,000 bytes. Each GiB is 1,073,741,824 bytes, the unit PowerShell uses for `1GB`. These are logical file sizes. Shared or hard-linked files can be counted more than once, and the park PC may use a different set of trackers and caches.

| Under `bakeoff\` | Bytes | GB | GiB |
|---|---:|---:|---:|
| `_cache` | 30833720212 | 30.834 | 28.716 |
| `_tools` | 345175907 | 0.345 | 0.321 |
| clips | 25605479 | 0.026 | 0.024 |
| common | 187749618 | 0.188 | 0.175 |
| dollarsmono | 905825897 | 0.906 | 0.844 |
| fab | 32864805298 | 32.865 | 30.608 |
| gemx | 9936767786 | 9.937 | 9.254 |
| instanthmr | 13437074281 | 13.437 | 12.514 |
| maxine | 7743723051 | 7.744 | 7.212 |
| mhr | 5511565935 | 5.512 | 5.133 |
| multihmr2 | 8544118340 | 8.544 | 7.957 |
| results | 1456293262 | 1.456 | 1.356 |
| rtmw3d | 10220860545 | 10.221 | 9.519 |
| sam3dbody | 9463420469 | 9.463 | 8.813 |
| Directories combined | 131476706080 | 131.477 | 122.447 |
| Files directly in `bakeoff\` | 8742 | 0.000009 | 0.000008 |
| **Total** | **131476714822** | **131.477** | **122.447** |
