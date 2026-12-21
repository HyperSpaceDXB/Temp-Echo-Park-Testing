# Park job p05-setup-rtmw3d: set up RTMW3D on the RTX 4090

Read `agent_jobs\briefs\park-common.md` first.

## Goal

Get RTMW3D running on this PC exactly as it ran on Hammad's laptop, so that the measurement job can time it on the RTX 4090. The laptop job already solved the hard parts. Do not start from zero:

- its brief: `agent_jobs\briefs\0005-bakeoff-rtmw3d.md`
- its setup notes, with every command and pitfall: `bakeoff\rtmw3d\SETUP.md`
- its scripts: `bakeoff\rtmw3d\` (`run.cmd`, `run.py` and helpers came with the kit)
- its results: `bakeoff\results\rtmw3d.md`

## Steps

1. Check the driver version with `nvidia-smi`. Pick package versions that this driver supports (see park-common.md: never update the driver).
2. Rebuild the environment, downloads and models under `bakeoff\rtmw3d\` by following the laptop's `SETUP.md`. Translate paths if the project folder differs. Build TensorRT engines here: engines from another GPU do not work.
3. Variants to make work: rtmw3d-x and rtmw-x-2d (rtmw3d-l if quick).
4. Prove it: run each variant on `bakeoff\clips\c2_duo.mp4` with `--max-frames 90` into `bakeoff\rtmw3d\out\park_smoke\`, check the outputs against the README formats, and confirm inference is on the GPU.
5. Write `bakeoff\rtmw3d\SETUP_park.md`: what differed from the laptop, what you had to change, package versions, how long engine builds took. Write `bakeoff\results\rtmw3d_park.md` with the smoke timings (marked as shared-GPU, indicative) and anything that broke. Save one still as `bakeoff\results\stills\rtmw3d_park_smoke.jpg`.
6. Create the empty file `bakeoff\rtmw3d\PARK_READY.txt` only if every listed variant passed its smoke run. If one did not, name it in the results file and still create the marker if at least the first variant works.

## Limits

- 50 minutes. Other setup jobs run at the same time and share the GPU and the network.
- Do not run the full clips: the measurement job does that alone.

Your final message: follow `AGENTS.md`. Lead with one line: which variants are ready, and the smoke timing per person.
