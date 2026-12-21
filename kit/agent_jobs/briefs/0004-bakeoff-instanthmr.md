# Job 0004: bake-off candidate InstantHMR

You are a local agent on Hammad's Windows 11 laptop, working in `D:\UE\EchoParkv2`. Read `AGENTS.md`, then `bakeoff\README.md` in full and follow it. This is throwaway test code: make it work and measure it, do not polish it.

## Goal

Get InstantHMR running on this laptop and measure it on the test clips. InstantHMR is the lightest rung of our most accurate tracking solution: it should be fast enough for 5 people at once, at some cost in accuracy. We need its real speed here, how it looks, and exactly what it outputs.

## What InstantHMR is

- Code and models: https://github.com/mohamdev/InstantHMR (code Apache 2.0, weights under the SAM License). The README says Linux or Windows, Python 3.10 to 3.12, models shipped as ONNX, with a TensorRT option.
- Paper: https://arxiv.org/abs/2611.09195
- It takes a crop of one person and returns MHR body model parameters and 2D keypoints. A separate detector finds the people. It has a `--video` mode, a `--max-persons` option (default 4), an optional kinematic fit (`--fit 1` or `--fit 2`) and optional causal filters (`--pose-filter one-euro` or `alpha-beta`).
- Model sizes: nano, tiny, small, medium, and `medium-commercial` (the only one whose weights may be used commercially, and less accurate).
- Background, already checked against the sources: `docs\research\notes\verification_mesh_models.md`, section 2.

## Steps

1. Read the README before running anything. Clone into `bakeoff\instanthmr\third_party\InstantHMR`. Note the commit hash.
2. Create `bakeoff\instanthmr\.venv` with uv and install it the way the README describes for Windows. The GPU is an RTX 5060 Laptop (8 GB, driver 591.91), so check that the ONNX Runtime and TensorRT versions you install support RTX 50-series cards.
3. Download the models into `bakeoff\instanthmr\models` without logging in anywhere. If a download is gated, stop that part and report it.
4. Get it running with ONNX Runtime on the GPU first. Then try the TensorRT option. If TensorRT fails on this GPU, record why and carry on with ONNX Runtime.
5. Write `bakeoff\instanthmr\run.cmd` using the shared harness, with these variants: `medium` (default), `medium-commercial`, `nano`, and `medium-filtered` (medium with the one-euro filter on, for a visual comparison of jitter). Raise the person limit to 6. Use `--fit 2` unless it breaks real time, and say what you used.
6. Run every clip in `bakeoff\clips\` with every variant.

## Questions to answer in `bakeoff\results\instanthmr.md`

Besides the five questions in the README:

- Time per person for the model alone and for the full per-person stage, and time for the detector, with ONNX Runtime and with TensorRT.
- Time per frame for 1, 2 and 5 people.
- Which foot keypoints and joints does it output (ankle, heel, toe)? Print the joint name list from the code.
- How visible is the jitter without the filter, and what does the filter cost in lag?
- How much worse does `medium-commercial` look than `medium` on the same clips?
- How does it behave when people overlap or turn their backs?

## One extra deliverable: the output format

The Unreal side will be designed around these numbers, so document them exactly. Save the complete raw output for one person in one frame to `bakeoff\results\samples\instanthmr_raw_frame.json` (lists of numbers, with shapes), and write `bakeoff\results\samples\INSTANTHMR_OUTPUT.md` describing each field: name, shape, units, rotation representation, coordinate system, joint order and joint names. Say where the code turns MHR parameters into per-joint rotations or positions (forward kinematics), and whether per-joint local rotations can be read out directly.

## Limits

- Time budget: about 90 minutes. Write `bakeoff\instanthmr\SETUP.md` as you go.
- Follow the git rule in `bakeoff\README.md`: no git commands that write.
- If `bakeoff\_setup_done.txt` does not exist, stop and say so.

Your final message: follow `AGENTS.md`. Lead with one line: does InstantHMR run on this laptop, and at how many milliseconds per person and per frame for 5 people.
