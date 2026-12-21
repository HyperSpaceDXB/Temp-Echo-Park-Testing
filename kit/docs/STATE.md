# Echo Park v2: project state

Read this file first when picking the work up again. It says what the goal is, where things stand, and what comes next. Claude updates it at every step.

Last updated: Mon 21 Dec 2026, 17:09 Dubai time.

Labels: [H] Hammad said it. [S] read in a named source. [?] not verified yet.

## 1. The goal [H: 18 Dec 2026]

- Recreate Echo Park in Unreal Engine with accurate body tracking. This is an R&D project and it will evolve.
- First goal: a production ready project where dancers in the Unreal experience accurately mimic the pose of a person seen through a webcam. By extension, several dancers each mimic a different person on the same webcam.
- Support as many people as we can. The ideal is at least 4 to 5.
- Tracking quality as high as possible, using only free libraries, open source software, or our own Python or C++ code.
- Method: research in depth, find the 3 best solutions, document them, then implement all 3.
- Roles: Claude plans, sets the method and analyses. Local Codex agents and Claude (Opus) agents execute, each with a model and effort level that fits its task, as many in parallel as needed.
- Everything is written to disk so the work can pause and resume.
- No assumptions. Questions go to Hammad.

## 1a. Limits set in round 1 [H: 18 Dec]

- No limit on licences, and paying is possible for the right one. Best possible result is the only test.
- One webcam for now. Occlusion between people is handled with pose prediction and interpolation.
- Target machine: the park PC, dedicated to Echo Park. Its GPU is an RTX 4090 (24 GB), confirmed 21 Dec. On 18 Dec it was given as an RTX 5090. Development on this laptop (RTX 5060, 8 GB).
- Live tracking only. 30 second takes.
- Dancers copy limbs, torso, head and feet. No fingers or face for now.
- Pose only: dancers stay on their marks.
- Closed green room, studio lights tunable at will, projector and camera. Guests stand in a marked box facing the screen.

Added in round 2 [H: 18 Dec]:
- The guest's keyed video stays in the venue, next to the dancers. Unreal and the tracker share the one camera.
- One dancer per guest.
- On its mark a dancer still crouches, bends, jumps, turns around and steps in place. It only does not travel.
- Dancers are the Unreal mannequins for the first milestone.
- All R&D happens on this laptop. The park PC is tested at the end by remote build deployment.
- Today's Echo Park is an Unreal project. Access comes later.

Added in round 3 [H: 18 Dec]:
- A runner script on the laptop executes local work. Claude drops task files, the runner launches local Codex agents with the model and effort Claude sets.
- Local agents have full access on this laptop.
- Local git now. No remote yet.
- First milestone: dancers copy the guests live, plus the keyed guest video in the scene. Production ready means a packaged Windows build.
- Adaptive quality: best model for few guests, lighter model as more join.
- R&D camera: the laptop webcam for now.

Added 21 Dec [H]:
- The three solutions are accepted: A mesh recovery ladder (FAB, InstantHMR), B NVIDIA Maxine SDK, C RTMW3D keypoints plus our own IK.
- The throwaway bake-off is approved and runs first. Rules and formats: `bakeoff/README.md`.
- Park camera: Mokose SHD60, 3G / HD-SDI, 1080p60. SDI only, so the park PC needs a capture card. Which one is not known yet.

## 2. Where things stand

Phase 0: alignment.

| Step | Status |
|---|---|
| Survey the project, the PC and the company notes | Done 18 Dec |
| Round 1 questions (scope and limits) | Answered 18 Dec |
| Round 2 questions (the experience) | Answered 18 Dec, except dates |
| Round 3 questions (working method) | Answered 18 Dec |
| Research: tracking options and Unreal integration | Done 18 Dec. Report: `docs/research/Webcam body tracking for Unreal.md` |
| Proposal of the 3 solutions | Accepted by Hammad 21 Dec (D26) |
| Agent runner and git | Working since 21 Dec, 10:00. Job 0000 failed as intended, job 0001 (preflight, git) succeeded. Report: `docs/method/PC_PREFLIGHT.md` |
| Bake-off (throwaway) | Approved 21 Dec. Stage 1 done 10:34. Stage 2 running since 10:36: InstantHMR and RTMW3D done, the rest running or queued. See section 6 |
| Design doc, Hammad approves | Not started. Starts after the pick |
| Implementation plan | Not started |
| Build all 3 solutions | Not started |
| Test on the webcam and compare | Not started |

## 3. What is on disk today [S: read 18 Dec]

The Unreal project, `D:\UE\EchoParkv2`:
- Unreal Engine 5.9.0 (launcher build, CL 61469031), installed at `C:\Users\Hammad\Epic Games\UE_5.9`.
- A blank C++ project made from the Blank template. One module, `EchoParkv2`, with no code of ours yet. `Content` is empty: no characters, levels, animation assets or plugins of ours.
- The only plugin switched on in the `.uproject` is `ModelingToolsEditorMode`.
- Renderer settings: DX12, Lumen, ray tracing on, virtual shadow maps, Substrate on.
- Not a git repository.
- `.codex/config.toml` points Codex at the Unreal MCP server: `http://127.0.0.1:8000/mcp`.
- The editor log shows the engine's `ModelContextProtocol` plugin loaded, 32 toolsets registered, and the MCP server started on port 8000. A client connected at 15:30 Dubai time.
- Visual Studio toolchain in `.vsconfig`: MSVC 14.44, Windows 11 SDK 26100.

The PC (name: HyperSpace):
- Windows 11 25H2. Intel Core i7-14650HX (16 cores). 32 GB RAM.
- NVIDIA GeForce RTX 5060 Laptop GPU, 8 GB video memory, driver 591.91. Intel UHD graphics as the second adapter.
- Unreal and the tracking will share the one NVIDIA GPU.

Company context, from `D:\Hyperspace` (`HYPERSPACE_CONTEXT.md`, `House of Hype (HoH)/HOUSE_OF_HYPE_SUMMARY.md`, `Dev Team/DEV_TEAM_PORTFOLIO.md`):
- Echo Park today is the dance video maker in The Gates zone of House of Hype Dubai: pick a backdrop and a track, get a personalised video.
- An "Echo Park 2.0" concept was done in March 2026. Not read yet: its location is not in the notes. [?]
- Echo Park had frequent crashes in April 2025 (closed in Monday since). It is not covered by the PC agent dashboard.
- The team's current body games are web apps that use the team's own pose detection library, packaged with Electron on Windows game PCs.
- Echo Park is second in line, after Starmakers, for the re-skin automation that Desi made priority 1 on 20 Nov.

## 4. What this Claude chat can and cannot do [S: tested 18 Dec]

Can:
- Read and write files in `D:\UE\EchoParkv2` and `D:\Hyperspace`.
- Run Claude agents in the cloud, in parallel, with a model and effort level per agent. They can research the web and write code and documents into the two folders.
- Run Linux commands in a small sandbox on the PC (no GPU, no webcam, no Windows programs).

Cannot, until a bridge is set up:
- Start programs on the PC: no Unreal builds, no Python on Windows, no webcam, no Codex CLI.
- Reach the Unreal MCP server on `127.0.0.1:8000`.
- Type into terminals through screen control (clicking only).

Consequence: anything that must run on the PC (builds, the trackers, the webcam, the editor) is done by local Codex agents, started through the runner script (section 6a). Hammad chose this in round 3.

## 5. Questions and decisions

The running ledger is `docs/QUESTIONS_AND_DECISIONS.md`. Every question asked and every answer goes there, dated.

## 6. Next steps

1. Bake-off stage 1: done. Job 0002 left four test clips (`bakeoff/clips/CLIPS.md`), the shared harness (`bakeoff/common/harness.py`), a webcam recorder (`bakeoff/common/record_clip.cmd`) and portable ffmpeg.
2. Bake-off stage 2 is finished: every candidate job is in `agent_jobs/done/` and reviewed (0003 FAB, 0004 InstantHMR, 0005 RTMW3D, 0006 Multi-HMR 2, 0008 and 0008b Maxine, 0011 GEM-X, 0012 SAM 3D Body reference, 0010 MHR rig, 0010b and 0008a Dollars MONO). Summaries are in `bakeoff/results/`.
3. Bake-off stage 3 is finished: job 0009 (14:25 to 16:38) wrote `bakeoff/results/RESULTS.md`, `bakeoff/results/final/comparison.json`, four grid videos (`final/grid_<clip>.mp4`) and stills (`stills/grid_<clip>.jpg`), and committed (`5fc74a6`). The summary is below. The park numbers of tonight are still to come.
4. Check the results, then write the design doc. A fresh agent reviews it. Hammad approves it. Nothing permanent is built before that.
5. Waiting on Hammad: park PC CPU and RAM, the DeckLink model and signal mode, the lens and camera menu (all after the park closes on 21 Dec), the Hugging Face token, whether Dollars MONO joins the bake-off (needs his account), the current Echo Park project.

Laptop bake-off, final numbers (job 0009) [S: `bakeoff/results/RESULTS.md` and `final/comparison.json`; I checked six group rows against the runs' own `metrics.json` at 17:06 and they match; I looked at the group and crossing grid stills]. Group clip, five dancers, RTX 5060 laptop:
- Time for a frame with exactly five people: Maxine legacy 8.9 ms (112 per second). InstantHMR medium 83.9 ms with the detector on every frame and 35.9 ms (27.9 per second) with the detector on every 10th frame. FAB-S 50.1 ms. RTMW3D-X 70.6 ms, or 46.0 ms with the detector on every 10th frame. Multi-HMR 2 at 512: 142.8 ms. FAB-L 175.3 ms. GEM-X 189.3 ms. Maxine's new feature 427.5 ms and 119 frames late.
- Pose model per person: legacy 1.8 ms (detection included), InstantHMR 7.4, RTMW3D-X 8.1, FAB-S 9.1, Multi-HMR 27.6, GEM-X 31.8, FAB-L 34.5. Detector per frame: 46.9 ms for InstantHMR's (RF-DETR), about 30 ms for RTMW's and GEM-X's (YOLOX), 6 to 7 ms for FAB's own.
- Steadiness (jitter in mm per frame squared, lower is steadier): legacy 17.1, InstantHMR with our filter 20.5, FAB-L 20.6, GEM-X 22.2, InstantHMR 26.6, FAB-S 27.1, Multi-HMR 512 32.5, RTMW3D-X 48.7. But legacy made 65 jumps of over 30 cm in 5,740 wrist and ankle steps.
- Closeness to the SAM 3D Body reference in the picture (percent of body height, lower is closer): FAB-L 3.73, InstantHMR medium 3.81, GEM-X 3.96, FAB-S 4.01, RTMW3D-X 4.15, InstantHMR commercial 4.22, legacy 5.23, Multi-HMR 512 8.51. The reference makes its own mistakes.
- People: every tracker found the five dancers in at least 98.9 percent of dancer-frames. False people on the mural in 288 frames: RTMW 205, FAB 59, InstantHMR 30, legacy 12, GEM-X 0. Poses lost at the crossing: Multi-HMR 512 8, InstantHMR 10, FAB 11, RTMW 12, GEM-X 13, legacy 21.
- Detector on every 10th frame, boxes taken from the last pose in between: InstantHMR's group frame fell from 84.6 to 36.8 ms with no new misses. RTMW3D-X from 76.5 to 50.7 ms with 7 more misses. FAB-S hardly changed, its detector is cheap. GEM-X from 187.8 to 162.1 ms with 14 more misses.
- FAB with rotations and video contact (PyTorch path): 95 ms (S) and 271 ms (L) for five people. The fast path gives points and image contact only.
- Dollars MONO, measured differently: five of five people, 20.8 poses per second each, 450 ms delay with five people and 200 ms with one.
- Caveats. 28 of the 63 retained runs started before 15:08, while jobs 0014 and 0015 used the CPU. Job 0017 repeated InstantHMR medium on the duo clip alone and got 50.0 ms per frame against 62.4 ms, with identical poses [S: job 0017's message]. So laptop timings of rows with a heavy detector can be about 20 percent too slow. There is no 3D ground truth, the clips are stock clips and not the green room, and Unreal was not on the GPU.
- My reading for the three solutions, to be settled in the design doc after the park numbers:
  - A, the mesh ladder: InstantHMR medium is the working rung. It is accurate, gives rotations, heels and toes, and comes close to 30 frames per second for five people even on the laptop once the detector runs rarely. FAB-L is the closest to the reference and among the steadiest, but slow, and its fast path returns no rotations. FAB-S is no better than InstantHMR on quality and returns points only on its fast path.
  - B, Maxine: only the legacy tracker works live. By far the fastest and light on memory, but the least accurate, with rare large jumps and the longest loss at the crossing. It needs our smoothing and jump rejection.
  - C, RTMW3D plus our IK: a fast pose model, but the jumpiest 3D, relative depth only, and the detector that is fooled most easily. The most work for us for the least return on these clips.
  - Dollars MONO: complete and simple, but its delay on the laptop is two to four times our ceiling of 125 ms. Tonight's park test decides.
  - GEM-X and Multi-HMR 2: too slow on the laptop. Only a large gain on the RTX 4090 brings them back.

First findings from stage 2 that shape the design (rough numbers, to be confirmed by job 0009):
- The pose models are cheap: InstantHMR 9 to 13 ms per person, RTMW3D 10 to 11 ms per person with TensorRT on the laptop. The person detector is the expensive part, 30 to 70 ms per frame. Guests stand on marks, so the design should track boxes from the last pose and run the detector rarely.
- The MHR rig (what FAB and InstantHMR output) has 127 joints. Each foot ends in a ball joint at the toe base, with no heel or toe-tip joint. Rest pose is an A-pose in centimetres, +Y up, facing +Z, right-handed, ankles 7.39 cm above the floor. The FBX files match the model [S: job 0010].
- FAB runs natively with TensorRT: FAB-S 11.9 ms and FAB-L 38.1 ms per person, 57.5 and 261.6 ms per frame for five people on the shared laptop GPU. FAB-L is steadier. Both flip limbs now and then and struggle with occlusion. The fast TensorRT export leaves out the joint rotations and the inputs of the contact model: only the PyTorch path gives both [S: job 0003]. That weakens FAB's main advantage unless the export is extended.
- Dollars MONO, first capture with three other jobs on the GPU [S: job 0008a]: 5 of 5 people streamed in the group clip over Live Link, about 21 poses per second per person in every clip, delay about 410 ms in the group clip and about 200 ms with one or two people. Our target is under 75 ms and the ceiling 125 ms, so the delay is the open question for this product. Only the Live Link stream carries several people (the OSC stream carried one). At the crossing in the hard clip it kept two figures but the hidden one changed slot, and a third slot appeared for under a second. Its camera input tops out at 1280x720.
- Maxine [S: job 0008b]: the new 3D Body Pose Estimation feature returns each frame 119 frames late, about 4 seconds at 30 frames per second. The gap is fixed and no setting shortens it. It also took 98 ms per frame for one person and 417 ms for five on the shared laptop GPU. It cannot be used for a live mirror. The legacy 34-point tracker returns the current frame with no delay, took about 8.8 ms per frame for five people including detection, uses about 0.8 GB, and gives heels, toes, rotations and confidence. It is jumpier: 65 of 5,740 wrist and ankle steps over 30 cm against 2 for the new feature, and it lost the rear dancer at the crossings. So solution B means the legacy tracker plus our own smoothing, not the new feature.
- GEM-X Body Pose [S: job 0011]: native, PyTorch only. Five people batched: 31.6 ms per person, 188.7 ms per frame on the shared laptop GPU. Feet are unsteady, no heel, no contact, no confidence. Too slow here, and heavy even for the park PC.
- Dollars MONO repeat run on a quiet GPU [S: job 0013]: nothing else was on the GPU and the picture is the same. 2 of 2, 5 of 5, 2 of 2 and 1 of 1 people streamed (plus a brief duplicate in the hard clip and the false figure on the mural in the solo clip), 20.4 to 20.8 poses per second per person, delay 230 ms (duo), 450 ms (group), 260 ms (hard), 200 ms (solo). The planted ankle drifted 4.2 to 5.7 cm. So the delay is the program's own, not a side effect of a busy GPU, at least on the laptop. Tonight shows whether the RTX 4090 changes it.
- Multi-HMR 2 [S: job 0006]: native, cost nearly flat in the number of people as designed, but about 290 to 340 ms per frame on the shared laptop GPU, and it still lost the rear dancer for a few frames at crossings. It stays the reserve.
- InstantHMR gives 70 landmarks with heels and toes plus MHR rotations, but no foot-contact signal and no per-joint confidence. Its commercial weights are visibly worse than the standard ones (lost a high kick, pushed hidden feet through the floor).
- RTMW3D's depth is relative only, hidden toes wander, and foot direction jitters (15 degrees per frame at p95 for X). Solution C would need strong filtering on feet.
- Both detectors found a false person on the court mural or hoop in the stock clips. The green room has no such clutter, but the design should still gate detections by the floor marks.

The second proposal in `docs/research/2026-12-21/` (job "EP02", read 21 Dec): its README says it comes from another conversation with Hammad, is research only, and waits for his review. This chat did not write it and has not changed it. It ranks Dollars MONO first, InstantHMR with the commercial weights second, and Maxine's legacy 34-point tracker third. What this chat took from it:
- Dollars MONO: the vendor page now says "up to 5 people from a single camera in real time", USD 119 lifetime, trial pauses the stream 10 s in every 20 s and needs a login at each start [S: dollarsmocap.com/mono, read 21 Dec]. The 18 Dec research had it as single-person and said no commercial product fits. That was wrong for this product. Hammad installed the trial at 11:50 (D33). Its docs say the Unreal Live Link plugin supports Unreal 5.3 and higher, shows up to five subjects on the SKM_Manny_Simple skeleton, and works in a packaged build through a default Live Link preset [S: docs.dollarsmocap.com, read 21 Dec]. Headless mode is for batch files and licensed users only.
- GEM-X Body Pose: checked and added as job 0011.
- Maxine legacy 34-point tracker: already a variant in job 0008.
- InstantHMR commercial weights: already measured in job 0004.
- FAB licence: the weights are for "research and other non-commercial purposes only" [S: FAB WEIGHTS_LICENSE, read 21 Dec]. Evaluating them is a grey area and shipping them needs the author's written permission. No commercial route is offered in the licence. Told Hammad 21 Dec.
- NVIDIA licence for a paying multi-user venue. The documents that ship with the SDK say, as quoted by job 0008 in `bakeoff/results/maxine.md`: developer program software "is not for use, distribution or deployment in production", and the free allowance excludes "a commercial kiosk, server or other system used to service multiple users". So the venue needs a paid route from NVIDIA if solution B wins. Price and terms to get from NVIDIA in writing. [S: bundled licence PDFs via job 0008]

## 6b. Park PC night, 21 Dec from 22:00 (decided 14:16, D37 to D39)

Hammad offered the Echo Park PC (RTX 4090, DeckLink, the real camera) for tests tonight. Remote desktop only, nobody in the green room, internet on that PC, Codex CLI may be installed there, the Echo Park app may be closed for the tests. OBS is already installed on that PC, so Dollars MONO is installed and tested there too (Hammad, 14:15).

What the night should produce:
- Speed of each tracker on the RTX 4090, alone, with 1, 2 and 5 people (stock clips). These replace the laptop numbers as the numbers that set the quality ladder.
- The capture facts: DeckLink model and signal mode, a short recording and stills from the real camera (empty room), CPU, RAM, GPU driver, Windows build.
- Trackers to take: InstantHMR, FAB, RTMW3D, the Maxine legacy tracker, GEM-X, and Dollars MONO (live mode fed with the clips through the OBS virtual camera). Multi-HMR 2 only if time is left.
- Dollars MONO goes first, while Hammad is at the remote desktop: he installs it, signs in and sets it by hand (Live tab, camera OBS Virtual Camera at 960x540, Settings: People Tracked 5, Enhanced Hands off, Stream: Live Link (UE Plugin) on and Unreal Engine on), the capture job runs, then he closes it. Only then do the tracker setups and the measurement start, so MONO does not share the GPU with them.

How it works:
- A small private GitHub repo is the link. On the laptop it is cloned to `D:\UE\EchoParkv2\park_link` (ignored by the main repo). `to_park/` is written only by the laptop side, `from_park/` only by the park side. A sync loop runs on each machine.
- The park PC gets a copy of the project's scripts, briefs and clips from that repo, its own runner and its own lead token.
- Hammad at 22:00: remote login, install Git and Codex CLI, sign in to Codex and GitHub, set the NGC key, start the sync loop and the runner, close the Echo Park app. At the end: restart the Echo Park app and check it.
- To prepare this afternoon: the link tools (`tools/park-link/`), a review of them by a second agent, the kit snapshot, and the briefs for the park jobs. The link repo is `https://github.com/HyperSpaceDXB/Temp-Echo-Park-Testing` (D40). Hammad clones it to `park_link` himself, so that any GitHub sign-in happens in front of him.
- Link tools: job 0014 finished at 14:35 with all its local tests passing (`tools/park-link/`: `make_kit.ps1`, `laptop_sync.ps1`, `park_sync.ps1`, `park_start.ps1`, `link_common.ps1`, `README.md` with the operator's checklist). An independent reviewer agent is reading them (started 14:38). Fix what it finds through a follow-up job before Hammad runs anything. The kit is to be made after job 0009 has finished, so that it carries the measuring scripts. On the park PC the README puts the link clone in `%USERPROFILE%\park_link` and the project in `%USERPROFILE%\EchoParkTests`.
- Review and fixes (15:20): the reviewer found the scripts safe for the park PC but the link not reliable enough unattended (one locked file stopped a whole sync round, plus eight important gaps). Job 0015 fixed all findings and its extended tests pass (done 15:08). The same reviewer is doing a second pass on the changed scripts. Hammad runs the laptop-side commands from `tools/park-link/README.md` only after that pass is clean. Told Hammad at 14:53: check that only he can push to the link repo, and sign Git in on the park PC with a token limited to that repo.
- Park job file format (from `park_sync.ps1`): JSON without a token, fields `id`, `runner` ("codex"), `model`, `effort`, `brief` (file name only, the file must be in `to_park/briefs/`), `timeout_minutes`. A brief name that already exists in the park project with different content is refused, so a changed brief needs a new name. Refusals show up in `from_park/refusals.json`, runner rejections in `from_park/rejected/`, deliveries in `from_park/delivered.json`.
- Second review pass (15:39): every earlier finding is fixed or accepted, and the verdict is "safe to run tonight as the code stands". Four new points, none needing a code change. N1: the kit carries the park briefs, so a brief sent through `to_park/briefs` must be byte for byte the kit's copy or the park side refuses the job. N2: `park_start.ps1` asks for 100 GB free on a restart too (README: add `-MinFreeGB 10`). N3: the Codex install line could fail on old TLS settings (README has a fallback line). N4: wording. I checked N1 and N2 in the code myself (`park_sync.ps1` lines 48 to 54, `park_start.ps1` lines 77 to 80) [S].
- README changed (15:39) for those points and two more from the reviewer: how to check who can push to the link repo, and to make and test the park PC's token on the laptop today (`git -c credential.helper= ls-remote <repo>`), because the organisation may block such tokens or hold them for approval. Also: a `Test-Path $HOME\.codex` check in place of "a profile without Codex data", a folder on another drive if C: is short of space, stay connected until the Dollars MONO capture is done, choose the MONO camera only after the test feed runs, keep the laptop awake.
- Also checked (15:39) [S]: the runner already passes `--skip-git-repo-check`, so jobs run in the park project although it is not a git repository. Only the NGC key is needed on the park PC: InstantHMR, FAB, RTMW3D and GEM-X download without a token (their `SETUP.md`).
- Not proven yet [?]: line endings. The link scripts leave `core.autocrlf` alone, so a fresh Git for Windows on the park PC hands out text files with Windows line endings. Both copies of a brief change the same way, so the brief check should still pass. The rehearsal (job 0016) proves or disproves it.
- Park briefs changed (15:39), before the first kit build. `park-common.md`: the park project is not a git repository, so never init or commit there; `park_files\` holds files from the lead; the remote window may close. `p01-facts.md`: writes early, and its first line flags sleep, a pending restart or under 120 GB free; adds session type, power plan, autocrlf, and whether Dollars MONO and the OBS virtual camera are there. `p02-dollarsmono.md`: keeps `bakeoff\results\dollarsmono_park_status.md` with the stages STARTED, TOOLS READY, READY FOR HAMMAD, PACKETS SEEN, CAPTURING, CAPTURED, DONE or BLOCKED. That file is how the lead follows it, because the marker files in `bakeoff\dollarsmono\` are not synced.
- Rule for briefs: after the final kit build the park briefs are frozen. A changed brief gets a new file name (ending `-r2`) and a repeat run a new job id. A changed `park-common` travels as `to_park/files/park-common-r2.md` and arrives as `park_files\park-common-r2.md`.
- Lead's helper (tested 15:39 against a fake link folder): `python3 tools/park-link/lead_send.py <id>` from the project root in the VM sends one job from `agent_jobs/park_jobs.json`, brief first, then the job as tmp and rename. Options: `--list`, `--status`, `--dry-run`, `--as-id`, `--brief-as`. It refuses a brief that differs from the kit's copy and a job id that was used.
- Rehearsal: the brief `agent_jobs/briefs/0016-park-link-rehearsal.md` is written. On the laptop, in a temp folder, it follows the README's park steps on a fresh clone, runs `park_start.ps1 -DryRun`, then a real `park_sync.ps1` round trip against GitHub with two test jobs (one must arrive, one must be refused), checks line endings and how much disk the park PC needs, cleans up, and writes `tools/park-link/REHEARSAL_2026-12-21.md`. Dispatch it (`gpt-6.3-astra`, high, 50 minutes) as soon as `park_link_laptop_status.json` shows a push. Afterwards check myself that `park_link/to_park/inbox` is empty: a job file left there would run on the park PC at 22:00.
- To do before 22:00, in this order: (1) Hammad runs the three laptop lines from the README (asked 15:39); (2) dispatch job 0016, read its report, fix what it finds; (3) Hammad makes and tests the token and checks who can push; (4) when job 0009 is done, review the results (jobs 0014 and 0015 ran on the CPU until 15:08 while it measured, so early runs can carry some noise [?]), check `p08-measure.md` against what job 0009 really built (script names, options, where the reference poses are: `poses.jsonl` is ignored by git, so they are not in the kit and may have to travel through `to_park/files`), then ask Hammad to rebuild the kit; (5) at about 21:30 remind Hammad of the README's park section and ask when the PC has to be handed back.
- During the night: schedule several check-ins ahead at once, so one failed turn does not end the watch. Read `park_link/from_park/heartbeat.json` (its `computer` must not be the laptop's name, because the rehearsal leaves its own heartbeat there), `results/park_facts.md` (first line), `results/dollarsmono_park_status.md`, `done/<id>/last_message.md`, `refusals.json` and `rejected/`. `lead_send.py --status` shows most of it.
- Link is up (16:03) [S: `park_link_laptop_status.json`, `git log` in the clone]: Hammad ran the three laptop lines. First push at 15:43 (commit `5789071`, kit of 344 files), the loop has pulled every 20 seconds since without an error. The kit's copies of the park briefs, the README and the helper are the same bytes as the project's.
- Job 0016 (rehearsal) dispatched at 16:02, 50 minute limit. Next: read its report, and check myself that `park_link/to_park/` holds no rehearsal file.
- For p08 [S: `bakeoff/common/compare.py` line 10]: the comparison reads the SAM 3D Body reference from `bakeoff/sam3dbody/out/sam3dbody`. `out` folders are not in the kit, so the park PC will not have it. If p08 should compare against the reference, copy the reference's pose files into `park_link/to_park/files/` (they arrive under `park_files\`) and say so in a revised p08 brief.
- Rehearsal done (job 0016, 16:02 to 16:10), every step passed [S: `tools/park-link/REHEARSAL_2026-12-21.md`]. The README's clone and checkout lines work on a fresh clone. `park_start.ps1 -DryRun` passed twice (first start and restart). A real round trip over GitHub worked: one test job arrived with the token added, the deliberately mismatching one was refused with "brief name already has different content", three heartbeats were pushed, 211 result files came back to the laptop. I checked the clean-up myself at 16:30: nothing under `to_park` in the working tree or on `origin/main`.
- Line endings, now proven [S: same report]: the laptop's Git (2.56.1) has `core.autocrlf=true` in its system config. A fresh checkout turns 128 of the 344 kit files to Windows line endings (md, py, cmd, ps1, json, yaml). All six ps1 files still parse, and the brief check passes because both copies change the same way.
- Disk [S: same report]: the laptop's `bakeoff` folder holds 122.4 GiB: fab 30.6, `_cache` 28.7, instanthmr 12.5, rtmw3d 9.5, gemx 9.3, sam3dbody 8.8, multihmr2 8.0, maxine 7.2, mhr 5.1, results 1.4, dollarsmono 0.8. Tonight's set (without sam3dbody, multihmr2 and mhr) is about 100 GiB, so the park PC needs about 110 GB free. The README says so since 16:34. With less: drop GEM-X or FAB first, decided from p01's facts.
- The laptop's machine name is `HYPERSPACE`. The rehearsal left a heartbeat with that name and the time 16:05:47 in `from_park/`. Tonight a heartbeat only counts when it carries another name and a fresh time.
- Not covered by the rehearsal: the park PC itself (free space, installs, Codex login, the GitHub token) and a job really running through a runner there.
- Job 0017 dispatched at 16:33 (`gpt-6.3-astra`, high, 110 minutes including its wait for job 0009): park-ready measuring tools. Why: as job 0009 left them, `measure.py` and `compare.py` cannot run on the park PC. They read pose files that are not in the kit, they would mistake the laptop's `run.json` files for finished park runs, and the roster of dancers comes from a Maxine feature that is not set up there. The job delivers `bakeoff/results/anchors/` (roster and reference poses that travel in the kit), measuring into `results/final_park/` for trackers with a `PARK_READY.txt`, a park comparison with a laptop-against-park table, grid stills, and `bakeoff/common/PARK_MEASURE.md`. It tests them on the laptop GPU after job 0009.
- After job 0017: rewrite `p08-measure.md` around its commands (in place, before the final kit build), check that no `PARK_READY.txt` exists under `bakeoff/` on the laptop, then ask Hammad for the kit rebuild.
- Job 0017 done at 16:51 (commit `c323e39`) [S: its message, `bakeoff/common/PARK_MEASURE.md`]: `bakeoff/common/park_measure.py`, `park_compare.py`, `park_grids.py`, the notes `PARK_MEASURE.md`, and `bakeoff/results/anchors/` (22 MB, largest file 4 MB). Its two test runs gave pose files identical byte for byte to job 0009's. I checked at 17:09: no `PARK_READY.txt` and no test marker anywhere under `bakeoff/` on the laptop, and the test folder is gone.
- Park briefs finished (17:09): `p08-measure.md` rewritten around the new tools. `p04-setup-fab.md`: no FAB-H, engines for one and for five people. `park-common.md`: never let the drive fall under 20 GB free. Kit prediction: 397 files, 79 MiB, nothing refused, every file p08 needs is in it.
- Hammad asked at 17:09 to rebuild the kit (Ctrl+C in the sync window, `make_kit.ps1`, `laptop_sync.ps1`). When he has: compare the kit's briefs with the project's (`cmp`), and from then on the park briefs are frozen.
- Prepared so far (14:21): job 0014 is building the link tools (running since 14:18). The briefs for the park jobs are written and sit in `agent_jobs/briefs/`: `park-common.md` (rules for every job on that PC, read first), `p01-facts` (PC, DeckLink, a recording from the real camera), `p02-dollarsmono` (live capture, first, while Hammad is there), `p03` to `p07` (set up InstantHMR, FAB, RTMW3D, Maxine legacy, GEM-X), `p08-measure` (each tracker alone, writes `RESULTS_PARK.md`), `p09-wrapup`. Planned models: `gpt-6.3-astra` for all, high for p04, p06, p07 and p08, medium for the rest.
- Order tonight: p01 and p02 start together (p01 needs no GPU). When `from_park/results/dollarsmono_park_status.md` says READY FOR HAMMAD, tell Hammad to choose the camera in Dollars MONO. When it says CAPTURED, tell him to close it. Then p03 to p07, three at a time. Then p08 alone. Then p09. The lead sends each job with `tools/park-link/lead_send.py` at the right moment and reads progress in `park_link/from_park/`.

## 6a. How the runner works, for whoever resumes this

- `tools/agent-runner/runner.ps1` watches `agent_jobs/inbox`, runs each job with `codex exec`, and files results under `agent_jobs/done/<id>/`. `agent_jobs/runner_status.json` shows whether it is alive (it is rewritten every 2 seconds).
- Briefs live in `agent_jobs/briefs/`. The lead writes a job as `<id>.tmp` in the inbox and renames it to `<id>.json`.
- Each job carries a lead token. The runner is started with the token's SHA-256. The token itself exists only in the chat, on purpose. If a new session takes over and does not have it: make a new token, give Hammad the new hash, and he restarts the runner.
- Codex on this laptop is 0.177.4. Models that answered on 21 Dec: `gpt-6.3-astra` (the default), `gpt-6.2-sol`, `gpt-6.1-terra`, `gpt-6-luna`.
- Jobs run by `codex exec` do not load the project's `.codex/config.toml`, because the project is not trusted for exec runs. Agents reach the editor by calling `http://127.0.0.1:8000/mcp` directly. Hammad can run `codex exec --trust` once if native MCP tools are wanted.
- Facts about the laptop that matter: no system Python (use uv, which is installed), no ffmpeg, no CUDA toolkit, Docker Desktop on WSL2, Node 26, Claude Code 2.1, the editor holds about 2.7 GB of the 8 GB of video memory.

## 7. Rules for anyone working in this folder

- Never write passwords, keys or tokens into this folder. The editor log in `Saved/Logs` has a launcher login code on its command line: do not copy it anywhere.
- No em-dashes in documents meant for sharing. Plain writing.
- Licences are out of scope until Hammad says otherwise (D36, 21 Dec). Judge candidates on tracking quality and the requirements only, and leave licences out of reports to him. The licence facts found so far stay in this file and in `bakeoff/results/` for the later step.
- `D:\Hyperspace` has its own rules in its `CLAUDE.md`. This thread does not edit `HYPERSPACE_CONTEXT.md`, the root `CLAUDE.md`, or `Dev Team/My Agenda and Tasks/`.

## Change log

- 18 Dec 2026, 16:00: first version, after the survey of the project, the PC and the company notes.
- 18 Dec 2026, 16:20: round 1 answered. Limits added as section 1a. Research started at 16:30.
- 18 Dec 2026, 16:55: round 2 answered. All 11 research threads reported. Next: check key claims, write the report, ask round 3.
- 18 Dec 2026, 17:05: round 3 answered. Two checker agents are verifying key claims. Next: runner script and git, the research report, the three-solution proposal.
- 18 Dec 2026, 17:30: corrected the times in this log against the real clock (earlier entries ran 15 to 45 minutes fast). Research report written. Three-solution proposal written.
- 18 Dec 2026, 17:45: agent runner written and reviewed. Jobs 0000 and 0001 queued. Waiting for Hammad to start the runner and to pick the three solutions.
- 21 Dec 2026, 10:25: Hammad started the runner at 10:00 and both jobs behaved as intended. He accepted the three solutions, approved the bake-off, and gave the park hardware: Mokose SDI camera, RTX 4090 (not 5090). Bake-off stage 1 dispatched.
- 21 Dec 2026, 10:40: bake-off stage 1 finished at 10:34. Stage 2 dispatched at 10:36 (FAB, InstantHMR, RTMW3D running; Multi-HMR 2, MHR rig facts and GEM-X Body Pose queued). Replied to Hammad with the open asks. Noted a second thread writing research notes in `docs/research/2026-12-21/`.
- 21 Dec 2026, 11:43: Hammad confirmed a Blackmagic DeckLink and Windows 11 on the park PC (D30, D31) and set his NGC key (D32). InstantHMR and RTMW3D jobs finished. Maxine job queued. Read the second proposal (EP02) in `docs/research/2026-12-21/` and checked its Dollars MONO and FAB licence points at the source.
- 21 Dec 2026, 11:58: Hammad installed the Dollars MONO trial (D33). Read its docs, got computer use access to it, queued job 0010b for facts and capture tools. MHR rig job done. Maxine job running with a working key.
- 21 Dec 2026, 12:08: Hammad set his Hugging Face token and restarted the runner (D34), and accepted NVIDIA's agreement for testing (D35). Queued 0008b (Maxine run) and 0012 (SAM 3D Body reference).
- 21 Dec 2026, 12:22: FAB job done. First Dollars MONO capture done through computer use (see `bakeoff/dollarsmono/LEAD_NOTES.md`): five of five dancers tracked in the group clip. Its analysis is running.
- 21 Dec 2026, 12:48: check-in. Multi-HMR 2 and the Dollars MONO first capture reviewed. Briefs 0013 (MONO repeat run) and 0009 (revised report job) written for when the three running jobs finish.
- 21 Dec 2026, 14:01: check-in. Maxine run and GEM-X reviewed. Maxine's new feature is 119 frames late and is out for live use, its legacy tracker is fast and immediate. Waiting for the SAM 3D Body reference job before dispatching 0013 and 0009.
- 21 Dec 2026, 14:04: Hammad took licences out of scope for now (D36). The report job's brief no longer asks for a licence column.
- 21 Dec 2026, 14:16: Hammad offered the Echo Park PC for tests tonight from 22:00 (D37 to D39). Plan added as section 6b.
- 21 Dec 2026, 14:38: check-in. Dollars MONO repeat run reviewed (delay unchanged on a quiet GPU). Link tools built, review started. Final videos and per-frame poses added to `.gitignore`.
- 21 Dec 2026, 15:20: check-in. Link tools fixed by job 0015, second review pass running. Job 0009 still measuring (RESULTS.md has its first sections).
- 21 Dec 2026, 15:39: second review pass of the link tools is clean. README, three park briefs, the lead's send helper and the rehearsal brief (job 0016) written. Hammad asked to run the laptop side of the link.
- 21 Dec 2026, 16:03: check-in. Link up since 15:43 (Hammad ran the laptop lines). Rehearsal job 0016 dispatched. Job 0009 is in its last steps (comparison and grid videos exist).
- 21 Dec 2026, 16:34: check-in. Rehearsal of the park side passed on every step. Disk need for tonight about 110 GB. Job 0017 dispatched to make the measuring tools work on the park PC. Job 0009 still running.
- 21 Dec 2026, 17:09: check-in. Job 0009 done and reviewed: laptop results summarised in section 6 and reported to Hammad. Job 0017 done: measuring tools ready for the park PC. p08 rewritten. Hammad asked to rebuild the kit.
