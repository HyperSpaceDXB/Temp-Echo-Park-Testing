# Job 0009: bake-off final measurements and report

You are a local agent on Hammad's Windows 11 laptop, working in `D:\UE\EchoParkv2`. Read `AGENTS.md`, then `bakeoff\README.md` in full and follow it. All the candidate jobs have finished. You are the only bake-off job that may use the GPU, so the timings you take are the numbers of record.

(This brief was revised on 21 Dec at 12:47 to cover the candidates that were added during the day, and at 14:04 to leave licences out.)

## Before you start

If the file `bakeoff\dollarsmono\RERUN_RUNNING.txt` exists, another job is using the GPU. Check every 30 seconds until it is gone, for at most 45 minutes. If it is still there after that, carry on and say so in the report.

## Goal

Measure every working candidate alone, one after the other, on the same clips. Then produce one comparison that a person can read in five minutes and trust.

## What exists

| Folder | What it is | How to treat it |
|---|---|---|
| `fab`, `instanthmr`, `rtmw3d`, `multihmr2`, `gemx`, `maxine` | Trackers with a `run.cmd` that uses the shared harness | Measure them |
| `sam3dbody` | Meta's full model, the offline quality reference | Do not run it again. Use its saved outputs if they exist |
| `dollarsmono` | A paid live program with its own window. It was measured from its network stream, not with the harness | Do not run it. Take its numbers from `bakeoff\results\dollarsmono.md` (use the "Repeat run on a quiet GPU" section if it exists) and mark its row "measured differently" |
| `mhr` | Facts about a body rig, not a tracker | Leave it out of the tables |

Read every `bakeoff\results\<name>.md` and every `bakeoff\<name>\SETUP.md` first. Do not repair a candidate that does not work: record it as not working, with the reason from its notes.

## Steps, in order of importance

Run strictly one thing at a time. Before each run, check with `nvidia-smi` that no other tracker is running. Record whether the Unreal Editor and Dollars MONO are open and how much video memory is in use before you start. Do not close anything. Results go to `bakeoff\results\final\<candidate>\<variant>\<clip>\`. If a run fails, retry once, then record the failure and move on.

**A. The main variants on all four clips**, each with the fastest runtime that works for it:
`fab-s` and `fab-l`, `instanthmr` `medium` and `medium-commercial`, `rtmw3d-x` and `rtmw-x-2d`, the fastest working Multi-HMR 2 variant, `gemx-body`, and Maxine `bpe-contact` and `legacy34`. Check each `metrics.json` and `poses.jsonl` against the README formats.

**B. FAB with what we need from it.** Job 0003 found that FAB's fast TensorRT export leaves out the joint rotations and the inputs of the contact model, and that only the PyTorch path gives both. Time `fab-s` and `fab-l` on `c2_duo` and `c3_group` through the path that does return rotations and contacts, and report it next to the fast path.

**C. What the person detector costs.** For `fab-s`, `instanthmr medium`, `rtmw3d-x` and `gemx-body`, on `c3_group`: time one run with the detector on every frame, and one where the detector runs on every 10th frame and the boxes in between come from the previous frame's keypoints, widened by 20 percent. Add a `--detect-every N` option to a candidate's script if it has none. If that takes more than 15 minutes for a candidate, skip it and say so. Report per-frame time and how many people were lost compared with the every-frame run.

**D. The remaining variants**, on `c3_group` only, if time is left.

**E. Comparison numbers.** Compute them from the `poses.jsonl` files and save them as `bakeoff\results\final\comparison.json`. Put the code in `bakeoff\common\compare.py`.
- Jitter: for each track and each of these joints (shoulders, elbows, wrists, hips, knees, ankles), the mean size of the second difference of `kp3d_m` over time, in millimetres per frame squared, resampled to 30 frames per second. Use `kp2d` in pixels divided by the box height for variants with no 3D.
- Image alignment: the mean distance, in pixels divided by the box height, between each variant's `kp2d` and the `kp2d` of `rtmw-x-2d` for the same person and frame, over the same joints. Match people between variants by box overlap. If saved outputs of `sam3dbody` exist, compute the same distance to them as a second yardstick.
- Dropouts: the share of frames in which a person who is visible at the start of the clip has no pose. Count false people too (the stock clips have a wall mural that several detectors take for a person).
- Planted feet: if a variant gives `contact`, the mean speed of the heel and toe points during frames marked as in contact, against frames not in contact.

**F. Pictures.** One side-by-side video per clip with the portable ffmpeg: a grid of the overlays of the main variant of each tracker, each tile labelled with its name and frames per second. Save as `bakeoff\results\final\grid_<clip>.mp4`, plus one still of each grid as JPEG in `bakeoff\results\stills\`.

**G. The report**, `bakeoff\results\RESULTS.md`. Write it section by section as results come in.
- One table, one row per variant: native or Docker, milliseconds per person, milliseconds per frame for 1, 2 and 5 people, frames per second for 5 people, added delay, video memory, jitter, image alignment, dropouts and false people, heel and toe, contact signal, and rotations or points only. Dollars MONO gets a row too, marked "measured differently". Leave licences out of the report: Hammad deals with them at a later step. The report is about tracking quality and speed only.
- For each of the five questions at the top of the README, a short paragraph that answers it across the candidates.
- The findings of steps B and C.
- A section "What surprised us" and a section "What we still do not know".
- No recommendation. State what was measured. The lead decides.
- Say plainly that the laptop GPU is an RTX 5060 with 8 GB, that the park PC has an RTX 4090, and that no laptop number can be read as a park number.

**H. Commit** everything that `.gitignore` lets through under `bakeoff\`, plus `agent_jobs\briefs` and `docs\BUILD_LOG.md`. Commit message: `Job 0009: bake-off results`. Do not add `docs\research\2026-12-21\` or anything under an `out` folder. You are the only job running, so the git rule in the README does not apply to this job.

## Limits

- Time budget: about 2.5 hours. If time runs short, finish A, E, F and G, and list what was skipped.
- Plain English, no em-dashes.

Your final message: follow `AGENTS.md`. Lead with the results table in compact form.
