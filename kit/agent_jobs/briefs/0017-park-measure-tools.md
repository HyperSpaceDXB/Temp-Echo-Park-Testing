# Job 0017: make the measuring tools ready for the park PC, and prove them here

Read `AGENTS.md` first. Then `bakeoff\README.md`, `agent_jobs\briefs\0009-bakeoff-report.md`, `agent_jobs\briefs\park-common.md`, `agent_jobs\briefs\p08-measure.md`, and the three scripts job 0009 wrote: `bakeoff\common\measure.py`, `compare.py` and `grids.py`.

## Why

Tonight from 22:00 the same trackers are measured on the Echo Park PC (RTX 4090). Park job p08 is meant to reuse job 0009's tools. As they stand they will not work there:

- The park PC gets a **kit**: the project's files as git sees them, without the `out`, `models`, `third_party`, `.venv` and `_cache` folders, without videos, and without the `poses.jsonl` files under `bakeoff\results\final\` (they are git-ignored). The laptop's `run.json` and `metrics.json` under `results\final\` do travel. `measure.py` would find a valid `run.json`, try to validate a folder that has no poses, and stop.
- Park results must go to `bakeoff\results\final_park\`, never into `results\final\`.
- `compare.py` builds its roster of dancers from `results\final\maxine\bpe-contact\` and reads its references from `results\final\rtmw3d\rtmw-x-2d\` and `bakeoff\sam3dbody\out\sam3dbody\`. None of those poses exist on the park PC, and the park setup of Maxine is the legacy tracker only.
- Only trackers whose setup job succeeded are measured there. Each of them has an empty file `bakeoff\<candidate>\PARK_READY.txt`. Some variants can be missing even for a ready tracker.
- The project folder has another path there, and it is not a git repository.

The park agent has one night and nobody to ask. Give it tools that already work, proven on this laptop.

## Before you touch anything

Job 0009 may still be finishing. You may read everything now. Until `agent_jobs\done\0009-bakeoff-report\result.json` exists: run nothing on the GPU, and do not edit `measure.py`, `compare.py`, `grids.py` or anything under `bakeoff\results\`. Check once a minute. If it has not appeared after 45 minutes, stop and report.

## What to deliver

1. **Anchors that travel.** A folder `bakeoff\results\anchors\` with copies of the laptop pose files the comparison needs as fixed inputs, and a short `README.md` saying what each one is and which job made it:
   - the roster source: `results\final\maxine\bpe-contact\<clip>\` (`poses.jsonl` and `metrics.json`);
   - the two references: `results\final\rtmw3d\rtmw-x-2d\<clip>\` and `bakeoff\sam3dbody\out\sam3dbody\<clip>\` (`poses.jsonl` and `metrics.json`).
   No videos. Check with `git check-ignore` that nothing in `.gitignore` hides this folder, because the kit is built from what git sees. Every file must stay under 30 MB.
2. **Measuring on the park PC.** Either options on `measure.py` or a new `bakeoff\common\park_measure.py`, your choice, as long as `measure.py A` on this laptop still behaves exactly as it does now. On the park PC it must:
   - write to `bakeoff\results\final_park\<candidate>\<label>\<clip>\` and never read or write `results\final\`;
   - measure only candidates that have a `PARK_READY.txt`, and print which ones it skipped. A variant that fails is recorded and the run goes on;
   - keep job 0009's checks: wait while another Python process uses the GPU or `bakeoff\dollarsmono\RERUN_RUNNING.txt` exists, record what else is on the GPU, retry once;
   - offer the same phases (A the main variants on all clips, B FAB with rotations and contact, C the detector on every 10th frame, D the rest) and a way to run one candidate, or one variant and clip, on its own;
   - keep `HF_HUB_OFFLINE`, but say in the notes what to do if a model is only fetched at first use on a machine that has never run it.
3. **Comparing on the park PC.** Options on `compare.py` or a new `park_compare.py`. It reads the park runs from `results\final_park\`, takes the roster and the references from `results\anchors\`, tolerates missing candidates and variants, and writes `results\final_park\comparison_park.json` in the same shape as `results\final\comparison.json`. Add one table that job 0009 did not need: for every variant and clip measured in both places, the laptop's value and the park's value side by side for people missing, false person frames, alignment to the SAM 3D Body reference, jitter, milliseconds per frame, milliseconds per person and detector milliseconds. The laptop values come from `results\final\comparison.json`, which travels in the kit. A large difference in the first four means the park setup does not produce the same poses: flag it.
4. **Grid stills.** `grids.py` or a sibling must be able to make one labelled grid still per clip from `results\final_park\` (`bakeoff\results\stills\grid_park_<clip>.jpg`, under 2 MB each), from whatever variants exist there.
5. **Notes for the park agent:** `bakeoff\common\PARK_MEASURE.md`, one page, plain English, no em-dashes:
   - the exact commands in the order to run them, with the time each phase took on this laptop;
   - for `fab-s`, `fab-l`, `instanthmr medium`, `rtmw3d-x` and `gemx-body`: how to time "all people of a frame through the pose model as one batch" against "one person at a time" with the options that exist today (for example `gemx-body` against `gemx-body-single`), and for which trackers this cannot be done without new code;
   - which numbers in `metrics.json` and in the comparison file are the ones to report;
   - what the tools assume about the machine (paths, the portable ffmpeg under `bakeoff\_tools`, the Python of `bakeoff\common\.venv`) and how to rebuild `bakeoff\common\.venv` on a machine that does not have it.

## Prove it here

The GPU is free once job 0009 is done. Check `nvidia-smi` and `agent_jobs\runner_status.json` first.

- **Never create a file named `PARK_READY.txt` on this laptop.** The kit would carry it to the park PC, and a tracker would count as ready there without a setup. Test with another marker name through an option or an environment variable, and remove your test markers afterwards.
- Run the park tools for `instanthmr medium` on `c2_duo` and for `maxine legacy34` on `c3_group` into a test folder `bakeoff\results\final_parktest\`. Then run the park comparison on that folder.
- The comparison's presence, alignment and jitter numbers for these two runs must agree with `results\final\comparison.json`: same machine, same models, same anchors. Say how closely they agree and explain any difference.
- Simulate the park PC's missing files. Copy `park_link\kit\` to a temp folder outside the project, add your new files and the two test runs, and run the "which candidates are ready" step and the comparison there. Nothing may try to read `results\final\<...>\poses.jsonl` or `sam3dbody\out`.
- At the end delete `bakeoff\results\final_parktest\`, the temp copy and your test markers. Confirm that no `PARK_READY.txt` exists anywhere under `bakeoff\`.

## Rules

- Do not change `bakeoff\results\RESULTS.md`, anything under `results\final\`, or a candidate's `run.py`, unless a tool cannot work otherwise. Then say exactly what you changed and why.
- `park_link\` is read only for you. Do not touch `tools\park-link\`. Do not run `make_kit.ps1`.
- No licences in anything you write. Report what was measured.
- Commit your files when everything passes: `git add -- <your paths>` only, message `Job 0017: park-ready measuring tools`.

## Limits

60 minutes after job 0009 has finished. If time runs short, the order of importance is: anchors, measuring, comparing, notes, grid stills.

Your final message: follow `AGENTS.md`. Lead with one line: the commands the park agent runs, and whether the test numbers agreed with job 0009's.
