# Job 0008: bake-off candidate NVIDIA Maxine 3D Body Pose Estimation

You are a local agent on Hammad's Windows 11 laptop, working in `D:\UE\EchoParkv2`. Read `AGENTS.md`, then `bakeoff\README.md` in full and follow it. This is throwaway test code: make it work and measure it, do not polish it.

## Goal

Get the 3D Body Pose Estimation feature of NVIDIA's Maxine AR SDK running on this laptop and measure it on the test clips. It is our second solution: a closed SDK that returns joint rotations and corrects foot sliding itself. Nobody has published how good it is, and its 3D output arrives late by an amount NVIDIA does not state. That delay is the single most important number in this job, because guests watch the dancers copy them live.

## The key

The download needs an NGC API key. Hammad has put his key in the environment variable `NGC_CLI_API_KEY` for this session.

- Check that the variable is set, without ever printing it. Report only its length, whether it starts with `nvapi-`, and whether it contains a space. If it is not set, stop at once and say so. If it contains a space or the word `powershell`, it is not a key: Hammad pasted two lines at once and the wrong text went into the prompt. Stop at once and say exactly that, so he can set it again.
- If NGC refuses the key (401 or 403), stop and report the status code and the address that refused, without the key. A 403 on one collection usually means Hammad still has to press "Get Access" for that collection on the NGC website himself.
- Never write the key to a file, a log, a command line that gets logged, or your final message. Pass it only through the environment.
- Do not create accounts, and do not accept any licence prompt on Hammad's behalf. If a step asks for either, stop and report exactly what it asked.

## What it is

- Documentation: https://docs.nvidia.com/maxine/ar/latest/index.html
- Install page: https://docs.nvidia.com/maxine/ar/latest/WindowsARSDK/InstalltheARSDK.html. The AR SDK core package comes from NGC. Features are installed with `install_feature.ps1` (options `-gpu`, `-features`, `-ngc_org`, `-ngc_team`).
- The feature `NvAR_Feature_3DBodyPoseEstimation` returns, per body: 2D keypoints, 3D keypoints in camera coordinates in metres, local joint rotations as quaternions for 77 joints (a SOMA skeleton), a rest pose and a root pose. It does not find people itself: it needs tracked person boxes with stable ids, from the SDK's Body Detection feature or another detector. The focal length is optional. `EnableContact` (on by default) applies contact-driven IK. In 3D mode the output is delayed and a `Ready` flag says when a frame is available.
- The SDK also has a legacy "3D Body Pose Tracking" feature: 34 keypoints including heel and toes, built-in multi-person tracking of up to 8 people, and much faster.
- Background, already checked against the sources: `docs\research\notes\verification_sdk_and_unreal.md`, section 1.

Hints from a second desk review (`docs\research\2026-12-21\sdk.md`). They were not checked by us, so confirm each one before relying on it:

- The current Windows SDK is said to be version 1.2.1, with its documentation under `https://docs.nvidia.com/maxine/ar/1.2.1/`.
- NVIDIA's sample code is said to live at https://github.com/NVIDIA-Maxine/AR-SDK-Samples (MIT licence), and to need Visual Studio 2022 with Desktop C++, CMake 3.21 or newer, and Git LFS for its sample media.
- The samples are said to need the features `nvARBodyDetection` plus the pose feature. The new feature is `NvAR_Feature_3DBodyPoseEstimation` in `nvAR3DBodyPoseEstimation`. The legacy one is `NvAR_Feature_BodyPoseEstimation` in `nvARBodyPoseEstimation`.
- The Windows package is said to bundle its own CUDA and TensorRT runtime files and to need driver 570.65 or newer (this laptop has 591.91).

## Steps

1. Read the install page and the "using AR features" page before running anything.
2. Install the SDK core and the body features into `bakeoff\maxine\third_party\` (not system-wide, if the installer allows a target folder; if it insists on a system location, stop and report before proceeding). Record the SDK version.
3. Build what is needed. Visual Studio 2022 with the C++ workloads is installed. CMake is not on PATH: use the one that ships with Visual Studio, or a portable copy in `bakeoff\_tools\`.
4. Start from NVIDIA's body pose sample application. Write the smallest program that reads a clip frame by frame, feeds the feature, and writes our formats. A small C++ program that writes `poses.jsonl` and timing data directly is fine, with a Python wrapper using the shared harness for the overlay and `metrics.json`.
5. Write `bakeoff\maxine\run.cmd` with these variants: `bpe-contact` (3D Body Pose Estimation with contact on, the default), `bpe-nocontact`, and `legacy34` (the legacy tracker in multi-person mode).
6. Map joints to the common joint names. For the 77-joint skeleton, list all joint names and parents in `bakeoff\results\samples\MAXINE_OUTPUT.md`, and save one raw frame to `bakeoff\results\samples\maxine_raw_frame.json`.
7. Run every clip in `bakeoff\clips\` with every variant.

## Questions to answer in `bakeoff\results\maxine.md`

Besides the five questions in the README:

- **The delay.** How many frames pass between feeding a frame and `Ready` for that frame, in 3D mode? Is it fixed? Does any setting shorten it? Give it in frames and in milliseconds at the clip's frame rate, and set `added_delay_frames` in `metrics.json`.
- Time per frame for 1, 2 and 5 people, and video memory used. NVIDIA gives 21.9 ms on an RTX 4090 with no person count.
- Does the contact option visibly reduce foot sliding? What does it cost?
- Does the 77-joint skeleton have a heel joint, or only foot, toe base and toe end?
- How does it behave when people overlap or turn their backs? Does identity hold?
- What does the legacy tracker give in comparison: speed, quality, delay?
- Which licence text came with the download, and what does it say about use in a commercial venue? Quote the relevant sentence and give the file name. Do not interpret it.

## Limits

- Time budget: about 2.5 hours. Write `bakeoff\maxine\SETUP.md` as you go.
- Follow the git rule in `bakeoff\README.md`: no git commands that write.
- If `bakeoff\_setup_done.txt` does not exist, stop and say so.

Your final message: follow `AGENTS.md`. Lead with one line: does it run on this laptop, how many frames of delay does 3D mode add, and how many milliseconds per frame for 5 people.
