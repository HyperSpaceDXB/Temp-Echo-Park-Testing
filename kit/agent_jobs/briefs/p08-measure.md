# Park job p08: measure every tracker alone on the RTX 4090

Read `agent_jobs\briefs\park-common.md` first. Then read `bakeoff\common\PARK_MEASURE.md`: it has the exact commands. Then `bakeoff\results\RESULTS.md`, the laptop's report, which yours mirrors.

## Goal

The numbers of record for this project: every tracker that was set up tonight, measured alone on the GPU the attraction will really use. Write `bakeoff\results\RESULTS_PARK.md`.

The tools are ready and were proven on the laptop (job 0017). Do not rebuild them:

- `bakeoff\common\park_measure.py` measures only trackers that have a `PARK_READY.txt`, writes to `bakeoff\results\final_park\`, waits while anything else uses the GPU, and skips runs that are already valid. So it can be started again after a stop.
- `bakeoff\common\park_compare.py` compares the park runs with the laptop's reference poses in `bakeoff\results\anchors\` and with the laptop's numbers in `bakeoff\results\final\comparison.json`. It writes `bakeoff\results\final_park\comparison_park.json`.
- `bakeoff\common\park_grids.py` makes one labelled still per clip.

If a tool fails here, fix the smallest thing that makes it work and say what you changed.

## Steps

0. You must be alone on the GPU. If another job is running (see `agent_jobs\runner_status.json`) or `bakeoff\dollarsmono\RERUN_RUNNING.txt` exists, wait, at most 45 minutes. Record `nvidia-smi` before you start: what else holds video memory. Dollars MONO and the Echo Park application should both be closed. If one is open, do not close it: say so in the report.
1. Rebuild `bakeoff\common\.venv` if it is missing, as `PARK_MEASURE.md` shows. Run `park_measure.py --ready` and write down which trackers are ready and which were not set up tonight.
2. Phase `A`, then `A --single`, then `park_compare.py`. **Now write the first `RESULTS_PARK.md`** with the parts below that you can already fill, so the lead has numbers early.
3. Phases `B` and `C`, `park_compare.py` again, then `park_grids.py`. Update the report.
4. If a variant failed in phase A, look at its `run.json` and at the tracker's `SETUP_park.md`. Fix what is quick, ten minutes at most per variant, run that label again with `--label` and `--clip`, and say what happened.
5. Check `laptop_vs_park` in `comparison_park.json`. Where a flag says the park poses differ from the laptop's, look at a still of that run before you trust its timing, and say what you see.
6. Only if time is left: phase `D`.

## What `RESULTS_PARK.md` must hold

Plain English, no em-dashes, no licences, no recommendation. State what was measured.

1. The PC in one line (GPU, driver, what else was on the GPU) and which trackers were measured.
2. The same measurement table as the laptop's `RESULTS.md`, for the park runs.
3. "Laptop against park": for each main variant, milliseconds per person and milliseconds per frame for five people on the laptop and here, and how many times faster the park PC is.
4. "How many people at what rate": for each main variant, the largest number of people it holds at 30 frames per second and at 60 frames per second on this GPU, once with the detector on every frame and once on every 10th frame. Calculate it from your measurements and show the formula (frame time is detector time plus people times pose time per person; check it against the measured frames with exactly 1, 2 and 5 people). Remind the reader that Unreal will share this GPU in the real attraction and that this was measured without it.
5. One batch against one person at a time, for FAB-S, FAB-L and GEM-X (the `-single` rows). InstantHMR and RTMW3D cannot batch without new code: say so, and do not write that code.
6. FAB with rotations and contact (phase B). What detecting on every 10th frame saves and what it loses (phase C).
7. Whether the park poses match the laptop's (`laptop_vs_park`), and anything that broke.
8. Dollars MONO's row from `bakeoff\results\dollarsmono_park.md`, if that file exists.

The grid stills go to `bakeoff\results\stills\grid_park_<clip>.jpg`, each under 2 MB. Videos stay in `final_park` and do not travel.

## Limits

- About 2.5 hours. The first report after step 2 matters most.
- Do not commit. This folder is not a git repository.

Your final message: follow `AGENTS.md`. Lead with the "How many people at what rate" table.
