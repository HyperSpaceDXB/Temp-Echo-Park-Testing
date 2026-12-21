# Park job p08: measure every tracker alone on the RTX 4090

Read `agent_jobs\briefs\park-common.md` first.

## Goal

The numbers of record for this project. The laptop's final job (0009) measured every tracker alone on an RTX 5060 and wrote `bakeoff\results\RESULTS.md`. Do the same here, on the GPU the attraction will really use, and write `bakeoff\results\RESULTS_PARK.md`.

Read `agent_jobs\briefs\0009-bakeoff-report.md`: this job is that brief, on this PC, with the differences below. Reuse what job 0009 left in the kit (`bakeoff\common\compare.py`, the `--detect-every` options, the result layout). If something from job 0009 is missing from the kit, say so and build only what you need.

## Differences from job 0009

- Only trackers whose folder has a `PARK_READY.txt` are measured. List the others as "not set up tonight".
- You must be the only job on the GPU. If `bakeoff\dollarsmono\RERUN_RUNNING.txt` exists, wait until it is gone (at most 45 minutes). Check `nvidia-smi` before every run and record what else holds video memory (Dollars MONO should be closed).
- Results go to `bakeoff\results\final_park\<candidate>\<variant>\<clip>\`. Videos stay there. For the lead, write the numbers into `RESULTS_PARK.md` and `bakeoff\results\final_park\comparison_park.json`, and save one grid still per clip as `bakeoff\results\stills\grid_park_<clip>.jpg` (under 2 MB).
- Order: step A (main variants on all four clips) for every ready tracker first. Then step B (FAB with rotations and contacts). Then step C (the detector on every frame against every 10th frame). Then E, F, G. Skip step D unless time is left.
- In step A add one thing the laptop could not show: for `fab-l`, `fab-s`, `instanthmr medium`, `rtmw3d-x` and `gemx-body`, the time per frame when all people of a frame go through the pose model as one batch, if the model allows it, against one person at a time.
- `RESULTS_PARK.md` has two extra parts:
  1. A table "Laptop against park" with, for each main variant: milliseconds per person and per frame for 5 people on the laptop (from `RESULTS.md`, or from the candidate's own results file if `RESULTS.md` did not come with the kit) and here.
  2. A table "How many people at what rate": for each main variant, the largest number of people it holds at 30 frames per second and at 60 frames per second on this GPU with the detector on every 10th frame, calculated from your measurements, with the formula shown. Remind the reader that Unreal will share this GPU in the real attraction and that this was measured without it.
- Dollars MONO's row comes from `bakeoff\results\dollarsmono_park.md` if it exists.
- Do not commit. There is no git repository in this folder that you should write to.

## Limits

- About 2.5 hours. Write `RESULTS_PARK.md` after step A already and extend it, so a first table reaches the lead early.
- Plain English, no em-dashes. No licences. No recommendation: state what was measured.

Your final message: follow `AGENTS.md`. Lead with the "How many people at what rate" table.
