# Job 0003: bake-off candidate FAB

You are a local agent on Hammad's Windows 11 laptop, working in `D:\UE\EchoParkv2`. Read `AGENTS.md`, then `bakeoff\README.md` in full and follow it. This is throwaway test code: make it work and measure it, do not polish it.

## Goal

Get FAB running on this laptop and measure it on the test clips. FAB is the favourite for our most accurate tracking solution, but it is four weeks old, has one author and says nothing about Windows. Whether and how it runs here is the main thing we need to learn.

## What FAB is

- Code: https://github.com/noahcao/FAB (Apache 2.0, parts under the SAM and DINOv3 licences)
- Weights: Hugging Face `noahcao/FAB` (research and non-commercial use only). Files: `fab-s`, `fab-l` and `fab-h` models, a person detector, SMPL fitters, and a video contact model.
- Paper: https://arxiv.org/abs/2611.25801
- It takes an image, finds each person, and returns for each one: 2D and 3D keypoints, MHR body model parameters, and heel, toe, hand and knee contact signals. A small causal model smooths the contacts over time.
- Background, already checked against the sources: `docs\research\notes\verification_mesh_models.md`, section 1.

## Steps

1. Read FAB's README and install notes before running anything. Clone into `bakeoff\fab\third_party\FAB`. Note the commit hash.
2. Create `bakeoff\fab\.venv` with uv. The GPU is an RTX 5060 Laptop (8 GB, driver 591.91, CUDA 13.1 capable), so pick a PyTorch build that supports RTX 50-series cards.
3. Download the weights into `bakeoff\fab\models` without logging in. Some related assets are gated (the SAM 3D Body config on Hugging Face, the SMPL body model, possibly MHR assets). Do not log in and do not register anywhere. Use what works without them, and write down which features each missing asset blocks.
4. Try to run natively on Windows first. If a Linux-only dependency blocks it and you cannot get past it in about 40 minutes of effort, switch to Docker with the GPU, and record exactly what blocked the native route. A candidate that only runs in Docker is an important finding, not a failure.
5. Get `fab-s` and `fab-l` running. Try `fab-h` only if it works without the gated SAM 3D Body config and fits in memory. Use the fastest runtime the repository supports that works on this GPU (TensorRT if it builds, otherwise compiled or plain PyTorch) and say which you used.
6. Write `bakeoff\fab\run.cmd` using the shared harness, with `--variant fab-s` and `--variant fab-l` (default `fab-l`). Map FAB's keypoints to the common joint names, and fill `contact` from FAB's contact output.
7. Run every clip in `bakeoff\clips\` with both variants.

## Questions to answer in `bakeoff\results\fab.md`

Besides the five questions in the README:

- Does FAB process several people in one batch, or one network pass per person? What does the time per frame look like for 1, 2 and 5 people on the same clip?
- Is the contact signal available frame by frame in a live loop, and is it causal? Which contacts exist (heels, toes)?
- Which foot joints does it output (ankle, heel, toe)?
- Does it need the camera's field of view or focal length, and what happens if none is given?
- Which outputs need the gated assets, and which work without them?
- How much video memory do `fab-s` and `fab-l` use?

## One extra deliverable: the output format

The Unreal side will be designed around these numbers, so document them exactly. Save the complete raw output for one person in one frame to `bakeoff\results\samples\fab_raw_frame.json` (lists of numbers, with shapes), and write `bakeoff\results\samples\FAB_OUTPUT.md` describing each field: name, shape, units, rotation representation (axis-angle, 6D, quaternion, Euler order), coordinate system, joint order and joint names if the code exposes them. If the code has a forward-kinematics step that turns MHR parameters into per-joint rotations or positions, say where it is.

## Limits

- Time budget: about 2 hours. Write `bakeoff\fab\SETUP.md` as you go, so nothing is lost if the job is cut off.
- Follow the git rule in `bakeoff\README.md`: no git commands that write.
- If `bakeoff\_setup_done.txt` does not exist, stop and say so.

Your final message: follow `AGENTS.md`. Lead with one line: does FAB run on this laptop, natively or only in Docker, and at how many milliseconds per person for each variant.
