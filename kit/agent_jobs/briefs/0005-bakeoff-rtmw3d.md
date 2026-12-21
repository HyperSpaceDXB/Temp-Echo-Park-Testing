# Job 0005: bake-off candidate RTMW3D

You are a local agent on Hammad's Windows 11 laptop, working in `D:\UE\EchoParkv2`. Read `AGENTS.md`, then `bakeoff\README.md` in full and follow it. This is throwaway test code: make it work and measure it, do not polish it.

## Goal

Get the RTMW3D whole-body keypoint model running on this laptop and measure it on the test clips. This is our keypoint-based solution: it gives 3D points, not joint rotations, and we would solve the rotations ourselves in Unreal. We need its real speed, the quality of its 3D output, and above all the quality of its heel and toe points.

## What it is

- rtmlib: https://github.com/Tau-J/rtmlib, a small Python library that runs RTMPose-family models through ONNX Runtime with no other heavy dependencies. Its README links an ONNX file for RTMW3D-x.
- RTMW3D comes from the MMPose project `rtmpose3d`: https://github.com/open-mmlab/mmpose/tree/main/projects/rtmpose3d
- RTMW3D gives 133 whole-body keypoints (body, feet, face, hands) in 3D from one crop per person. A detector finds the people first.
- The 2D models RTMW-l and RTMW-x give the same 133 points in 2D and have the best published foot accuracy.
- Background: `docs\research\notes\keypoint_pipelines.md` and `docs\research\notes\verification_sdk_and_unreal.md`, section 2. Note that the weights carry non-commercial dataset terms.

## Steps

1. Read rtmlib's README before running anything. Create `bakeoff\rtmw3d\.venv` with uv and install rtmlib and a GPU build of ONNX Runtime that supports this GPU (RTX 5060 Laptop, 8 GB, driver 591.91). Confirm that inference really runs on the GPU and not on the CPU: check the active execution provider and the timings.
2. Put the ONNX models in `bakeoff\rtmw3d\models`. If rtmlib downloads them itself, point its cache there. Record each file's source address and SHA-256. The RTMW3D-x ONNX file that rtmlib links is hosted on a third-party Hugging Face account, not by the MMPose team: note that in `SETUP.md`. Load ONNX files only through ONNX Runtime. Do not spend time converting the official PyTorch checkpoints yourself.
3. Write `bakeoff\rtmw3d\run.cmd` using the shared harness, with these variants: `rtmw3d-x` (default), `rtmw3d-l` if an ONNX file for it can be found, and `rtmw-x-2d` (the 2D model, with no `kp3d_m`). Use the detector rtmlib recommends, and record which one.
4. Map the 133 keypoints to the common joint names, including `l_heel`, `r_heel`, `l_big_toe` and `r_big_toe`. There is no pelvis point: use the midpoint of the hips. There is no neck point: use the midpoint of the shoulders.
5. Run every clip in `bakeoff\clips\` with every variant. Try the TensorRT execution provider as well if it installs cleanly, and record the difference.

## Questions to answer in `bakeoff\results\rtmw3d.md`

Besides the five questions in the README:

- What exactly is the 3D output: units, coordinate system, relative to which point, and how is depth scaled? Is it metric or only proportional? Document how you converted it to metres relative to the pelvis, and how much you trust that conversion.
- Time for the detector and time per person, for 1, 2 and 5 people. Can the per-person crops be run as one batch?
- How stable are the heel and toe points when a foot is planted, compared with the ankle?
- How does the 3D output behave for a person side-on, or with their back to the camera? Do left and right swap?
- Is the 2D output of `rtmw-x-2d` visibly better aligned with the image than the 2D projection from RTMW3D?

## Limits

- Time budget: about 75 minutes. Write `bakeoff\rtmw3d\SETUP.md` as you go.
- Follow the git rule in `bakeoff\README.md`: no git commands that write.
- If `bakeoff\_setup_done.txt` does not exist, stop and say so.

Your final message: follow `AGENTS.md`. Lead with one line: does RTMW3D run on this laptop's GPU, and at how many milliseconds per person and per frame for 5 people.
