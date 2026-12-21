# Echo Park v2: build log

Dated record of what was done, newest at the bottom. Times are Dubai time. The main Hyperspace chat can read this file to update its own notes.

## 18 Dec 2026

- 16:00. Surveyed the project, the laptop and the company notes. Wrote `docs/STATE.md`. (Claude, Echo Park chat)
- 16:00 to 17:05. Three rounds of questions with Hammad. Every answer is in `docs/QUESTIONS_AND_DECISIONS.md`, as decisions D1 to D25.
- 16:30 to 17:15. Research. Ten threads plus one on tooling, then two independent checks of the key claims, then the report. Notes are in `docs/research/notes/`, tooling notes in `docs/method/agent_tooling.md`, the report in `docs/research/Webcam body tracking for Unreal.md`.
- 17:30. Proposed the three solutions in `docs/research/THREE_SOLUTIONS.md`. Waiting for Hammad's pick.
- 17:30. Wrote the agent runner (`tools/agent-runner/`), `AGENTS.md`, `.gitignore` and the first job brief (`agent_jobs/briefs/0001-preflight.md`). A second agent reviewed the runner. It has not been run yet: Hammad starts it.

## 21 Dec 2026

- 10:04. Job 0001 (Codex). Initialized local main and Git LFS, committed the project baseline (5336b91), inventoried the laptop, cameras and UE 5.9, described 120 editor MCP toolsets and verified four Codex models. See docs/method/PC_PREFLIGHT.md for results and missing tools, including ffmpeg and the MCP proxy.

## 21 Dec 2026 (Claude, Echo Park chat)

- 10:20. Read the results of jobs 0000 and 0001. The runner works: the deliberate failure was recorded as failed, and the preflight finished in about 5 minutes.
- 10:20. Hammad accepted the three solutions (D26), approved the bake-off (D27) and gave the park hardware: a Mokose SHD60 SDI camera (D28) and an RTX 4090 (D29, replacing the RTX 5090 from 18 Dec).
- 10:24. Wrote the bake-off rules (`bakeoff/README.md`) and dispatched job 0002: folders, portable ffmpeg, test clips, shared harness, webcam recorder.

## 21 Dec 2026 (Codex, Job 0002)

- Created the bake-off folders and local uv 0.13.9 environment with Python 3.12.16, opencv-python 5.1.0.95, numpy 2.5.5 and nvidia-ml-py 13.620.70. No system installs or PATH changes.
- Installed portable ffmpeg and ffprobe 9.1-essentials_build-www.gyan.dev from https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip under bakeoff/_tools/ffmpeg.
- Listed DirectShow devices and ASUS modes in bakeoff/results/camera_modes.txt. The recorder test with --seconds 2 first produced 61 frames. After rounding the cutoff, ffprobe showed 60 frames of 1920x1080 H.264 in 1.999998 seconds. Closed the camera and deleted both test files.
- Reviewed frames and encoded four silent 1080p H.264 clips. See bakeoff/clips/CLIPS.md for sources, licences and limitations. Added the shared harness and recorder. The fake candidate passed on all 288 solo frames with 268 timed frames.

## 21 Dec 2026, later (Claude, Echo Park chat)

- 10:34. Job 0002 finished in 10 minutes (commit 589caf4). Read its harness and clip list. The clips are stock footage: two are dark with a moving camera, so they are harder than the green room will be.
- 10:36. Dispatched bake-off stage 2: jobs 0003 FAB (gpt-6.3-astra, high), 0004 InstantHMR (gpt-6.2-sol, high), 0005 RTMW3D (gpt-6.2-sol, medium). Queued 0010 MHR rig facts, then 0006 Multi-HMR 2 and 0011 GEM-X Body Pose.
- 10:38. Added GEM-X Body Pose as a late candidate after checking its README. Briefs 0007 (SAM 3D Body reference) and 0008 (Maxine) are written but wait for Hammad's Hugging Face token and NGC key.
- 10:36. Found three research notes in `docs/research/2026-12-21/` written by another thread. Left them untouched and recorded the leads in `docs/STATE.md`.

## 21 Dec 2026 (Codex, job EP02)

- 10:54. Completed the research-only proposal at Hammad's request. The confirmed venue setup is one MOKOSE SHD60 via DeckLink, an RTX 4090 and one stationary Unreal mannequin per guest with keyed video. R&D in this thread awaits his review.
- Saved the six-page PDF and seven Markdown files in docs/research/2026-12-21/. Shortlisted Dollars MONO, InstantHMR v1.1 medium-commercial fit 1 and the NVIDIA Maxine AR legacy 34-point tracker. Recorded evidence, rights questions, camera limits and a proposed comparison.
- Rendered and reviewed all six pages. Verified 47 PDF links against the notes and all 20 local link targets. No camera access, model runs, Unreal edits, installations or purchases for this review. Separate jobs in this checkout were left alone.

## 21 Dec 2026 (Codex, Job 0004)

- Installed InstantHMR source 6b187eada5cf1deac6a2eaa1a85edcad7bfba660 from its pinned GitHub archive with public weights and a local Windows uv environment. Verified ONNX Runtime CUDA and TensorRT 10.15.1.29 on the RTX 5060 Laptop GPU. TensorRT built three SM 12.0 engines.
- Ran all four variants on all four clips under both backends with fit 2 and a six-person cap. Validated 32 runs and decoded 10,368 overlay frames. Medium TensorRT averaged 9.1 ms for the graph per person, 12.9 ms for full pose per person and 134.2 ms per frame with five detections under shared GPU load.
- Added the shared-harness runner, setup and timing notes, four stills, the raw frame and the MHR/Unreal output contract. The staged pose uses native MHR Euler and hinge channels. The output notes contain the 70 landmark names and verified 127-joint rig order.

## 21 Dec 2026 (Codex, Job 0005)

- 11:33. Ran RTMW3D-X, RTMW3D-L and RTMW-X 2D natively with ONNX Runtime CUDA and TensorRT FP16 pose on the RTX 5060 Laptop GPU. All 24 full clip runs and 7,776 output frames validated. At five detections, X averaged 22.2 ms per person and 147.9 ms per frame on CUDA, and 11.1 and 99.9 ms with TensorRT pose. Recorded foot jitter, turn and crossing behaviour, ONNX sources and hashes, and install steps in bakeoff/results/rtmw3d.md and bakeoff/rtmw3d/SETUP.md.

## 21 Dec 2026, 11:40 check-in (Claude, Echo Park chat)

- 11:29 to 11:37. Hammad stopped the runner to set his NGC key and started it again. Jobs 0004 and 0005 had finished meanwhile (about 11:32 and 11:33) and were filed at 11:37. FAB kept running through the restart. Jobs 0006 and 0010 started at 11:37.
- 11:40. Read the InstantHMR and RTMW3D results and looked at two overlay stills: skeletons sit on the dancers, both detectors add one false person on the court hoop. Queued job 0008 (Maxine, gpt-6.3-astra, high, 180 minutes) after adding a check that the key was pasted correctly.
- 11:42. Read the second proposal in `docs/research/2026-12-21/` (not ours). Checked two of its points at the source: Dollars MONO now claims 5 people from one camera, and FAB's weights are non-commercial only. Recorded both in `docs/STATE.md`.

## 21 Dec 2026 (Codex, Job 0010)

- 11:45 Dubai time. Cloned Meta MHR v1.0.1 into the local bake-off folder and verified release commit 4998cec385b1aaa07abdefba71bfba2f83c7db32. Downloaded and unpacked the public release archive, recorded its SHA-256 and file inventory, and transcribed the applicable passages from the included license.
- Inspected all seven FBXs with ufbx and executed the released LOD1 TorchScript model on CPU. The 127 joint names, named hierarchy and rest transforms agree. Each foot ends at its ball joint and has no heel or toe-tip bone. All 90 identity probes left joint transforms unchanged.
- Saved bakeoff/results/mhr.md, bakeoff/results/samples/MHR_RIG.md and bakeoff/results/samples/mhr_joints.json. Verified 127 joint records and the 204-parameter map against the files. Used the bake-off local caches and environment. No tracker or Unreal import was run.

## 21 Dec 2026, 11:58 (Claude, Echo Park chat)

- 11:45. Job 0010 (MHR rig facts) finished in 8 minutes: 127 joints, a ball joint at each toe base, no heel or toe-tip joint. Job 0008 (Maxine) started and its key check passed.
- 11:50. Hammad installed the Dollars MONO trial and has it running. Read the maker's docs: Live Link plugin for Unreal 5.3 and higher with up to five subjects, one UDP port per person for the other plugins, headless mode for batch files and licensed users only.
- 11:53. Got computer use access to Dollars MONO in background mode. Its buttons cannot be pressed in the background (Unity window), so setting it up needs the whole screen later.
- 11:57. Queued job 0010b (Dollars MONO facts and capture tools, gpt-6.3-astra, medium, 75 minutes). It sorts ahead of GEM-X.

## 21 Dec 2026 (Codex, Job 0008)

- Downloaded and unpacked Windows Maxine AR 1.2.1.0, Body Detection and SOMA 3D 1.2.1.0 and legacy pose 1.2.0.1 in bakeoff/maxine/third_party. NGC hashes matched. No system installs, account creation, licence clicks or git writes.
- Prepared fetch.py, track.py, run.cmd and SETUP.md. Checked --help and synthetic queue timing only. Verified the 77 parent indices against the bundled GLB and NVIDIA appendix. Documented the rig and licence quotations in bakeoff/results/samples/MAXINE_OUTPUT.md, bakeoff/results/maxine.md and SETUP.md.
- Paused before executing the SDK. Its software agreement says use affirms agreement. Awaiting Hammad's confirmation of prior acceptance. No measured latency, timing, VRAM, quality results or raw frame. Do not benchmark the unverified wrapper in job 0009 until job 0008 resumes and validates it.

## 21 Dec 2026 (Codex, Job 0010b)

- Inspected running Dollars MONO 261203 (PID 60552). Skipped batch as required. No Player.log found. Recorded local settings, models, network, memory and UE5 plugin details in bakeoff/results/dollarsmono_facts.md.
- Built bakeoff/dollarsmono tools and SETUP.md. OBS readback passed at 1080p23.98 and 1080p30. UDP message, bundle, raw bytes and stop file passed. PrintWindow and portable ffmpeg recorded 60 nonblank frames of the restored Unity window. gdigrab showed an overlapping window.
- Checked all four combined commands by dry run only. No live tracking, app changes, UE installation or git writes. Both public UE5 ZIPs are in third_party. Live Link includes 5.9 C++ and Win64 editor binaries. Use UE OSC base port 39639 for the later capture.
- 11:59. Job 0008 (Maxine) stopped after installing SDK 1.2.1.0: the bundled agreement says use means acceptance, which is Hammad's to give. It also quoted the bundled terms on production and multi-user use.
- 12:01 to 12:06. Hammad stopped the runner, set his Hugging Face token and started the runner again. Running jobs carried on.
- 12:06. Hammad accepted NVIDIA's agreement for testing on this laptop (D35). Queued job 0008b (Maxine run and measure, gpt-6.3-astra, high, 150 minutes) and job 0012 (SAM 3D Body reference, brief 0007, gpt-6.3-astra, medium, 150 minutes).


## 21 Dec 2026 (Codex, Job 0003)

- Ran FAB-S and FAB-L natively on Windows 11 using project-local Python 3.12.16, torch 2.11.0+cu128 and TensorRT 11.4.0.106. Built a detector and six body engines from source archive 181e5bdc026cafa6144737a0a3984a13dfbb688f and SHA-checked public weights. No system installs, accounts, gated downloads, editor actions or Git writes.
- Validated all eight clip outputs (2,592 frames). Shared GPU means were 11.9 / 38.1 ms per detected person for pose and 41.0 / 111.2 ms per frame including detection for S / L. Clip process peaks were 2,754 / 3,828 MiB. Matched five-person means were 57.5 / 261.6 ms per frame. FAB-H ran a separate one-box smoke test.
- Added bakeoff/fab scripts and SETUP.md, bakeoff/results/fab.md, four stills, samples/fab_raw_frame.json and samples/FAB_OUTPUT.md. Checked 127 MHR transforms and streamed the causal contact GRU separately. The standard TensorRT export omits human rotations and GRU input features.
- SAM config access returned HTTP 401. Used an independent config derived from public code and tensor shapes. Stock equivalence unverified. SMPL assets skipped. Weights limited to research and non-commercial use.
- 12:10. Job 0003 (FAB) finished: native on Windows with TensorRT, FAB-S 11.9 ms and FAB-L 38.1 ms per person on the shared GPU. Job 0010b (Dollars MONO tools) had finished at 12:06.
- 12:12 to 12:20. First Dollars MONO capture. Hammad approved whole-screen control. Set People Tracked to 5, hands off, streaming to Unreal (39639) and the Live Link plugin (12351), camera OBS Virtual Camera at 960x540 (1280x720 failed to start). Job 0008a fed the four clips and logged the stream. The c2_duo take is not valid (camera not running yet), c3_group is valid from 12:18:00. Five of five dancers got a figure in the group clip. Program left on its Video tab. Notes: `bakeoff/dollarsmono/LEAD_NOTES.md`.

## 21 Dec 2026 (Codex, Job 0006)

- Ran Multi-HMR 2.b natively on Windows 11 with PyTorch CUDA 12.8 FP16 autocast, the Anny rig and the released feature tracker. Tested 768, 512 and compiled 768 on all four clips. Validated 12 runs and 3,888 frames.
- The alternating shared-GPU test averaged 327.7 / 318.0 / 338.1 ms for one / two / five dancers at default. Compiled averaged 293.9 ms on the group. Peak dedicated process memory was 2,190 MiB across variants. The editor was closed.
- Default lost the rear dancer for ten hard-clip frames and recovered the original ID. Saved timings, overlay stills, full raw sample, joint order and setup. See bakeoff/results/multihmr2.md and bakeoff/multihmr2/SETUP.md. No Git writes.

### 2026-12-21 | Job 0008a | Dollars MONO live capture

- Extended UDP logging to retain Live Link text and raw bytes alongside OSC. Added per-process memory sampling, take numbering and the file handshake. READY at 12:13:28, GO at 12:17:03, CAPTURED at 12:19:45 Dubai time. No interaction with MONO, Unreal or Git.
- Recorded four feeds, windows and packet logs. The camera started during group loop 2. The usable group run had 5 of 5 at 20.82 Hz each with about 410 ms lead arm delay on the shared GPU. Only OSC 39639 received data among the five OSC ports. Solo also tracked the mural. Hard showed a brief third slot.
- Wrote bakeoff/results/dollarsmono.md, samples/DOLLARSMONO_OUTPUT.md, two verified raw samples and 12 paired JPEGs. Raw duo and early group recordings contain an unrelated webcam preview. Duo stills mask it. Repeat duo with a working feed to measure stance drift. No new installs.

## 21 Dec 2026, 12:45 check-in (Claude, Echo Park chat)

- 12:25. Jobs 0006 (Multi-HMR 2) and 0008a (Dollars MONO first capture) finished. Jobs 0008b (Maxine run) and 0012 (SAM 3D Body reference) started.
- 12:45. Reviewed both results and looked at two Dollars MONO side-by-side stills. MONO streamed 5 of 5 people in the group clip at about 21 poses per second with about 410 ms delay, on a shared GPU. Multi-HMR 2 runs but at about 3 frames per second on the shared laptop GPU.
- 12:47. Wrote brief 0013 (Dollars MONO repeat run on a quiet GPU, with a standby feed so the first clip is not lost) and revised brief 0009 (report job: late candidates, FAB with rotations, the cost of the person detector, waits for the MONO repeat run). Neither is dispatched yet: they go out when GEM-X, the Maxine run and the SAM 3D Body reference are done.

### 2026-12-21 | Job 0008b | Maxine laptop bake-off

- Ran the installed AR SDK natively under Hammad's 12:06 acceptance for this laptop test. No new downloads, agreement prompts, installs or Git writes. Fixed duplicate legacy IDs, corrected camera axes and measured dedicated process memory using Windows counters. A CUDA -1700 error cleared on retry.
- Completed and validated 12 outputs (3,888 frames). All 1,640 live SOMA results lagged 119 frames. All 2,592 output box sets matched the queued source, including the flush. A 30 fps marker test confirmed the delay. The duo with full inference managed about 5.7 fps. Legacy returned each frame immediately after inference.
- Exact five-person means after warm-up were 417.3 ms with contact, 409.7 without and 8.8 legacy. Whole group means were 469.6, 462.1 and 8.8 ms. Shared GPU, indicative only. Saved setup, raw samples, four stills and bakeoff/results/maxine.md. Kept job 0008's licence quotations unchanged.

### 2026-12-21 | Job 0011 | GEM-X Body Pose bake-off

- Ran the body_s240000 checkpoint natively on Windows 11 with project-local Python 3.12.16, torch 2.11.0+cu128, SOMA 0.3.3 and the cached YOLOX-m detector. Used the GitHub archive at 4aef1452e5df171deff4f293c08e643eb450981e to comply with the no-Git-write rule. No login, system install, editor action or Git writes.
- Both FP16 variants completed all four clips. Validated 2,592 overlay frames and pose rows, eight metrics files, 77 SOMA parent links and a complete raw frame. Added bakeoff/gemx setup, runner and timing probes, bakeoff/results/gemx.md, four stills and samples/GEMX_OUTPUT.md plus samples/gemx_raw_frame.json.
- On 252 timed frames with five detections, batch averaged 31.6 ms/person for pose and 188.7 ms/frame including detection vs 119.3 and 647.2 sequentially. Peak FP16 PyTorch allocation was 3,447 MiB. The final alternating test gave 192.3 vs 451.5 ms median for five. The GPU was shared and Windows paged memory. Repeat alone in job 0009. Native torch.compile worked but added about 100 seconds on the first five-person call.
- No heel, contact or joint confidence. Foot direction jumped on the solo kick. Overlap caused missed boxes and new IDs. GEM-X model card assigns weights to the NVIDIA Open Model License despite its Apache 2.0 LICENSE file. SOMA assets ship with Apache 2.0 LICENSE.

## 21 Dec 2026, 14:01 check-in (Claude, Echo Park chat)

- 13:08. Job 0008b (Maxine run) finished. The new 3D feature is 119 frames late (about 4 seconds), fixed. The legacy 34-point tracker has no delay and took about 8.8 ms per frame for five people on the shared GPU.
- 13:42. Job 0011 (GEM-X Body Pose) finished: native, PyTorch only, 188.7 ms per frame for five people on the shared GPU.
- 14:01. Job 0012 (SAM 3D Body reference) has processed all four clips and is still writing up. Jobs 0013 and 0009 wait for it.
- 14:04. Hammad: leave licences for a later step, focus on tracking quality and the requirements (D36). Took the licence column out of brief 0009.
- 14:16. Hammad offered the Echo Park PC for tonight from 22:00: remote desktop, PC only, private GitHub repo as the link (D37 to D39). Plan in STATE.md section 6b.
- 14:16. Hammad corrected: the park PC already has OBS, so Dollars MONO is tested there too.
- 14:18. Dispatched job 0014 (link tools for the Echo Park PC: kit maker, two sync loops, the park start script, checklist; gpt-6.3-astra, high, 110 minutes). Added `park_link/` to `.gitignore`. Asked Hammad for the URL of an empty private GitHub repo.

## 2026-12-21 | Job 0007 (runner 0012) | SAM 3D Body

Ran Fast SAM 3D Body with Meta DINOv3 natively on Windows using project-local uv, torch 2.11.0+cu128 and the shared harness. Repeated all four clips after GPU contention eased. Verified 1,296 frames, 19 mapped points, overlays, metrics and a raw sample. Mean 0.589 s for one person (tallest solo detection) and 1.894 s for exactly five detections. Peak PyTorch allocation 3,576 MiB. Mural detections, occlusion and foot errors limit its use as a reference. See bakeoff/results/sam3dbody.md and bakeoff/sam3dbody/SETUP.md. No system installs or Git writes.
- 14:21. Wrote the briefs for tonight's park jobs (`agent_jobs/briefs/park-common.md`, `p01` to `p09`). Job 0012 (SAM 3D Body reference) is still running, so 0013 and 0009 are not dispatched yet.
- 14:24. Hammad created the link repo: https://github.com/HyperSpaceDXB/Temp-Echo-Park-Testing (D40).

## 21 Dec 2026, 14:29 (Claude, Echo Park chat)

- 14:20. Job 0012 (SAM 3D Body reference) finished: all four clips, 0.59 s per frame for one person and 1.9 s for five on this laptop.
- 14:25. Dispatched job 0013 (Dollars MONO repeat run) and job 0009 (final laptop measurement, waits for 0013's marker file). Hammad cloned the link repo to `park_link`.
- 14:26 to 14:30. Whole-screen control approved by Hammad. Clicked the Live tab in Dollars MONO: the camera started by itself on the standby feed, two figures for the duo clip. All four clips captured (`CAPTURED2.txt` at 14:29). Program back on its Video tab, control released.

## 2026-12-21 | Job 0013 | Dollars MONO quiet GPU repeat

Recorded all four OBS feeds after two moving Live Link subjects appeared. Only MONO appeared on the RTX 5060. Measured 20.4 to 20.8 Hz per active subject and about 230, 450, 260 and 200 ms delay for duo, group, hard and solo. Added the comparison, planted foot drift, crossing and 12 delay-corrected stills to bakeoff/results. Window recordings and temporary analysis scripts stayed in bakeoff/dollarsmono/out/live2. No Git writes or app controls used.

## 2026-12-21 | Job 0014 | Park link tools

Added the kit builder, two sync loops, launcher, shared PowerShell helpers and one-page guide in tools/park-link. Pinned uv 0.13.9 for Windows x64 and verified the official archive checksum. Startup keeps existing park reports and runs sync in the launch window. Only the runner opens a second window.

Windows PowerShell 5.1 tests used a bare local remote, two clones and a fake project under bakeoff/_cache/parklink_test. The last snapshot had 247 files, 148225085 bytes and zero exclusions present. All 10 MP4 hashes matched. The kit runner passed -SelfTest. Startup passed -DryRun and -WhatIf. Checked one delivery across rounds and restarts, five refusals, nested files, filtered results, log tail, status, heartbeat, duplicate instances and simultaneous commits. Both loops recovered after 62 seconds offline. No sign-in, external push, live runner launch, system install or main project Git write. Live park hardware and GitHub remain untested.

## 21 Dec 2026, 14:38 check-in (Claude, Echo Park chat)

- 14:35. Jobs 0013 (Dollars MONO repeat run) and 0014 (link tools) finished. MONO on a quiet GPU: same people counts, about 20.6 poses per second per person, delay 200 to 450 ms. The busy GPU was not the cause of the delay.
- 14:38. Added the final measurement videos and per-frame pose files to `.gitignore` (job 0009 would otherwise commit them and they would travel in the kit). Started an independent review of `tools/park-link/`.
- 14:52. The reviewer's report on `tools/park-link/` is in. Verdict: safe for the park PC itself, link not reliable enough unattended. One critical code finding (one locked file stops a whole sync round), eight important ones, some minor. Dispatched job 0015 with all of them (gpt-6.3-astra, high, 80 minutes). One finding is for Hammad: who can push to the link repo, and a token limited to that repo for the park PC.


## 2026-12-21 | Job 0015 | Park link review fixes

Fixed C1, I1 through I8 and all six minor findings in tools/park-link. The park loop now records step and file errors, takes shared snapshots, skips unchanged files and still tries to push. The heartbeat counts results skipped at 300 MB or 3000 files. The launcher checks the folder and free space (100 GB by default), preserves edits unless -RefreshKit is requested, tolerates a failed uv download and prepares waiting jobs for a new token. Published rejection reasons and delivered IDs. Added laptop size checks, Git diagnostics, kit safeguards and an operator checklist.

Ran powershell.exe -NoProfile -ExecutionPolicy Bypass -File bakeoff\_cache\parklink_test\exercise.ps1 -Outage on Windows PowerShell 5.1. Final run t402038 exited 0. The fresh kit had 295 files and passed runner.ps1 -SelfTest. Verified separate shared and exclusive writers, blocked paths, a timed-out GPU probe, startup refusals, preserved edits, a new-token runner pass, a real runner rejection, the 45 MB gate and 600-second Git settings. Both loops recovered after 62 seconds offline. The laptop received 3000 files, 314572800 bytes, with two skipped. Both clones ended even with origin/main and no heartbeat errors.

Used local test repositories and the runner's stub. Simulated the uv outage and GitHub refusal messages. No live park PC, GitHub sign-in, external push, system install, main repo Git write or access to the real park_link clone. The ignored test cache retains the final run and four intermediate directories. Automatic approval rejected cleanup of those four directories.

## 21 Dec 2026, 15:20 check-in (Claude, Echo Park chat)

- 15:08. Job 0015 (link tool fixes) finished: every review finding fixed, extended tests pass, README rewritten as the operator's page for tonight.
- 15:20. Asked the same reviewer for a second pass on the changed scripts. Job 0009 is still measuring.

## 21 Dec 2026, 15:39 second review pass and preparation for tonight (Claude, Echo Park chat)

- Reviewer's second pass on `tools/park-link/`: all earlier findings fixed or accepted, safe to run as the code stands. New points N1 to N4 handled without code changes (README, a rule for briefs, the lead's helper).
- `tools/park-link/README.md`: who can push, make and test the park PC's token today, `.codex` check, another drive if C: is short, stay connected until the MONO capture is done, restart with `-MinFreeGB 10`, fallback line for the Codex install.
- Park briefs `park-common.md`, `p01-facts.md`, `p02-dollarsmono.md` changed before the first kit build (not a git repository there, facts the lead needs early, a status file the lead can see).
- New: `tools/park-link/lead_send.py` and `agent_jobs/park_jobs.json` (the lead sends park jobs with them), tested against a fake link folder. New brief `agent_jobs/briefs/0016-park-link-rehearsal.md`, to be dispatched after the first push.

## 21 Dec 2026, 16:03 check-in (Claude, Echo Park chat)

- 15:43. First push of the kit to the link repo from Hammad's sync loop (344 files). No sync errors since.
- 16:02. Job 0016 dispatched: rehearsal of the park side on the laptop against the real repo.

## 21 Dec 2026, 16:10. Job 0016 (Codex)

- Rehearsed the README on a fresh GitHub clone. Both dry starts passed. One job arrived, the changed brief was refused, and three heartbeats had no errors. No runner started.
- Verified an empty remote to_park tree and removed the temp folder. Rehearsal from_park files remain. Laptop bakeoff measured 122.45 GiB. See tools/park-link/REHEARSAL_2026-12-21.md.

## 21 Dec 2026, 16:34 check-in (Claude, Echo Park chat)

- Job 0016 (rehearsal) read: all steps passed. Clean-up checked by me: nothing left under `to_park`. Facts recorded in `docs/STATE.md` section 6b (line endings, disk sizes, the laptop's machine name).
- README: the park PC needs about 110 GB free for the full set of tests.
- 16:33. Job 0017 dispatched: park-ready measuring tools (anchors, measuring into `results/final_park`, park comparison, notes), because job 0009's tools read files that the kit does not carry.

## 2026-12-21 | Job 0009 | Laptop bake-off

- Waited for the Dollars MONO lock from 14:25 to 14:31 Dubai. Ran the six harness trackers serially on the RTX 5060 Laptop with 8 GB. Unreal was closed and MONO stayed open after capture. All 63 retained starts showed 356 MiB in nvidia-smi. Repeated 15 measurements for possible outside GPU activity and four solo controls to select the tallest box.
- Added the every-tenth-frame detector test, FAB rotation copy and causal video contact path, run checks, comparison and grid tools. Included Multi-HMR 2 at 512 on all clips after it beat compiled 768 on the group. Used existing SAM poses and the quiet MONO measurements. No installs or editor changes.
- Validated 67 runs and 21,168 frames including saved SAM. Checked four labelled 2560x1200 videos, frame counts 288, 360, 288 and 360, and all 44 still tiles. Verified the 25 harness rows and 18 links in bakeoff/results/RESULTS.md. Whole group measured 111.29 fps for legacy34, 27.20 fps for InstantHMR medium with detection every tenth frame, and 18.57 fps for FAB-S TensorRT. MONO measured 20.82 Hz per subject and about 450 ms of group delay.
- Report and data are in bakeoff/results/RESULTS.md and bakeoff/results/final/comparison.json. MP4s and poses.jsonl stay local under the project ignore rules. No park measurements.

## 2026-12-21 | Job 0017 | Park measuring tools

- Waited for job 0009 to finish. Added park measurement, comparison, grid stills and the p08 commands in bakeoff/common/PARK_MEASURE.md. Copied 12 pairs of pose and metrics files from jobs 0009 and 0012 into results/anchors. All matched the sources and passed git check-ignore. Largest file 4,043,813 bytes.
- Ran park_measure.py A --test on the RTX 5060 Laptop. InstantHMR medium on c2_duo and Maxine legacy34 on c3_group produced byte-identical poses to job 0009. Presence, both alignments and jitter matched exactly. They took 49.98 and 9.09 ms/frame. Every test started with Dollars MONO open, Unreal closed, 356 MiB used and no other Python GPU user.
- Tested A --single on the group. Mean ms/frame at exactly five detections for batch (job 0009) and single (0017) were FAB-S 50.085 and 60.724, FAB-L 175.266 and 187.887 (211 frames each), GEM-X 189.252 and 415.130 (252 frames). Both FAB controls kept the FP16 detector and used only batch 1. These are separate laptop runs.
- Rehearsed outside the project on a copy of the 344-file kit plus the finished comparison baseline, new files and two test runs. Rebuilt the common environment locally with uv. Verified readiness, zero forbidden file accesses and identical comparisons without laptop poses or SAM output. Tested waits, retries and pose flags with simulated failures and score changes. All four grid stills built from the full laptop overlay set were below 2 MB.
- Checked 44 cached phase A runs and reproduced all 67 laptop comparison entries in memory without writing laptop results. Removed test outputs, temporary kit, rebuilt test environment and markers. Found zero PARK_READY.txt files under bakeoff. The live kit was left alone and needs a refresh before p08.

## 21 Dec 2026, 17:09 check-in (Claude, Echo Park chat)

- Job 0009 (final laptop measurement, 14:25 to 16:38) reviewed: six group rows of `RESULTS.md` checked against `metrics.json`, grid stills viewed. Summary and caveats in `docs/STATE.md` section 6.
- Job 0017 (16:33 to 16:51) reviewed: park-ready measuring tools and anchors. No `PARK_READY.txt` or test marker left on the laptop.
- `agent_jobs/briefs/p08-measure.md` rewritten around `park_measure.py`, `park_compare.py`, `park_grids.py`. `p04-setup-fab.md` leaves FAB-H out. `park-common.md` adds a 20 GB floor for free disk space.
- Kit prediction: 397 files, 79 MiB. Hammad asked to rebuild the kit.
