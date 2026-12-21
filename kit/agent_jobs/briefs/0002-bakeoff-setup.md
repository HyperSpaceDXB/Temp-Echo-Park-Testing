# Job 0002: bake-off setup, test clips and shared harness

You are a local agent on Hammad's Windows 11 laptop, working in `D:\UE\EchoParkv2`. Read `AGENTS.md`, then `bakeoff\README.md` in full. This job prepares the ground for a short, throwaway comparison of body-tracking models. Later jobs depend on what you build here, so keep it simple and make sure it works.

One exception to `AGENTS.md` for this job and all bake-off jobs: follow the git rule in `bakeoff\README.md`. You are the only job running right now, so you do commit at the end (part F).

## A. Folders and tools

1. Create the folder layout from `bakeoff\README.md`.
2. Set the five cache environment variables from the README in every shell you use.
3. Portable ffmpeg: download a current static Windows x64 build (for example the "release essentials" zip from gyan.dev, or a BtbN build from GitHub) and unpack it so that `bakeoff\_tools\ffmpeg\bin\ffmpeg.exe` and `ffprobe.exe` exist. Do not add it to PATH. Record the version and the download address.
4. Create `bakeoff\common\.venv` with uv and Python 3.12, and install `opencv-python`, `numpy` and `nvidia-ml-py` (for GPU memory readings). Record versions.

## B. Camera facts

Using ffmpeg, list the DirectShow devices and the supported modes of the "ASUS FHD webcam" (resolutions, frame rates, pixel formats). Save the raw output in `bakeoff\results\camera_modes.txt` and put a three-line summary in your final message. Do not record video in this part.

## C. Test clips

Collect four short clips into `bakeoff\clips\`:

| File | Content |
|---|---|
| `c1_solo.mp4` | One person dancing, whole body in frame including feet, camera not moving |
| `c2_duo.mp4` | Two people dancing, whole bodies in frame, camera not moving |
| `c3_group.mp4` | Four or five people dancing roughly side by side, whole bodies in frame, camera not moving |
| `c4_hard.mp4` | Two or more people who cross in front of each other, spin, or turn their backs to the camera |

Rules:

- Source: Wikimedia Commons, through its public API (`https://commons.wikimedia.org/w/api.php`), or another source whose licence clearly allows reuse. Do not download from YouTube, TikTok, Instagram or any site that needs a login.
- Look at several frames of each candidate video before choosing it. Whole bodies must be visible for most of the clip, the camera must be fixed or nearly fixed, and the people should be at a size similar to guests standing 3 to 5 m from a camera. Reject clips with heavy cuts, overlays or stage smoke.
- Cut each clip to 10 to 15 seconds with ffmpeg, re-encode to H.264 at 1920x1080 (scale and pad if needed, never stretch), keep the source frame rate, remove audio.
- If you cannot find a good match for a row within a reasonable effort, take the best available and say what is wrong with it. A missing `c4_hard` is acceptable. Missing `c1_solo` or `c3_group` is not: keep looking.
- Write `bakeoff\clips\CLIPS.md`: for each clip the source page address, author, licence, original resolution and frame rate, the cut you took, the number of people, and one line on why it fits or where it falls short.

## D. Shared harness

Write `bakeoff\common\harness.py`, a small module that candidates import. It must provide:

- A clip reader that yields frames in order with their index (OpenCV).
- Timers for the three timing buckets in the README, with warm-up frames excluded, giving mean and 95th percentile.
- GPU memory sampling: the GPU total used before the run (baseline) and its peak during the run, read through NVML on a background thread, plus a way for a candidate to report its own process peak (for example from torch).
- An overlay writer that draws boxes, track ids and the skeleton from `kp2d` using the common joint names, in a different colour per track, and writes `overlay.mp4` through OpenCV or the portable ffmpeg.
- Writers for `poses.jsonl` and `metrics.json` that check the required fields and the joint names against the README, and fail loudly on a mistake.
- A simple tracker helper: left-to-right ids at the first frame, then nearest-box matching.
- A short usage example at the top of the file.

Keep it to one file with no dependencies beyond the common venv. Then write `bakeoff\common\selftest.py`, which runs the harness over `c1_solo.mp4` with a fake candidate (one fixed stick figure per frame, no model), and checks that the three output files are produced and valid. Run it and show the output.

## E. Webcam recorder

Write `bakeoff\common\record_clip.py` and `bakeoff\common\record_clip.cmd`. Running the `.cmd` with no arguments must: open the ASUS FHD webcam at the highest mode it supports up to 1920x1080, show a preview window with a 5 second countdown, record 20 seconds, and save `bakeoff\clips\webcam_<yyyyMMdd-HHmmss>.mp4` at the camera's real frame rate. Optional arguments: `--seconds`, `--camera`. Test that it opens the camera and records a 2 second file, check the file with ffprobe, then delete that test file. Do not leave the camera open.

## F. Finish

1. `.gitignore` has already been updated for the bake-off. Do not change it. Check that `git status --short` shows no media, model or environment files as untracked.
2. Commit the tracked bake-off files (`bakeoff\README.md`, `bakeoff\common\*.py`, `bakeoff\common\*.cmd`, `bakeoff\clips\CLIPS.md`, `bakeoff\results\camera_modes.txt`), `.gitignore`, `agent_jobs\briefs`, and your `docs\BUILD_LOG.md` entry. Commit message: `Job 0002: bake-off setup, clips and harness`.
3. Create the empty marker file `bakeoff\_setup_done.txt` as the very last step, only if parts A, C and D succeeded.

Your final message: follow `AGENTS.md`, and include the camera mode summary, the four clips with their licences, the self test output, and anything a later job must know.
