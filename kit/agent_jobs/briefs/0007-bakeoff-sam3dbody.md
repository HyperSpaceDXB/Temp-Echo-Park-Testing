# Job 0007: bake-off quality reference, SAM 3D Body

You are a local agent on Hammad's Windows 11 laptop, working in `D:\UE\EchoParkv2`. Read `AGENTS.md`, then `bakeoff\README.md` in full and follow it. This is throwaway test code: make it work and measure it, do not polish it.

## Goal

Run Meta's SAM 3D Body on the test clips, not as a live candidate but as the best offline answer we can get. Two of our candidates (FAB and InstantHMR) are small, fast models taught by SAM 3D Body. We have no ground truth for our clips, so the teacher's output is the yardstick: the closer a fast model stays to it, the better. We also want to know how slow the teacher really is on this laptop.

## The token

The SAM 3D Body checkpoints on Hugging Face are gated: the account holder has to ask for access and accept Meta's SAM License on the model page. Hammad has done that himself and has put his Hugging Face token in the environment variable `HF_TOKEN` for this session.

- Check that `HF_TOKEN` is set, without ever printing it. Report only its length, whether it starts with `hf_`, and whether it contains a space. If it is not set, stop at once and say so. If it contains a space or the word `powershell`, it is not a token: two lines were pasted at once and the wrong text went into the prompt. Stop at once and say exactly that, so Hammad can set it again.
- Never write the token to a file, a log, a command line that gets logged, or your final message. Do not run `hf auth login` or anything else that stores the token on disk. Pass it only through the environment.
- Do not request access, accept terms or create accounts on Hammad's behalf. If a download is refused, stop and report exactly what the server said.

## What it is

- Original code: https://github.com/facebookresearch/sam-3d-body (SAM License). Checkpoints `facebook/sam-3d-body-dinov3` (the larger, better one) and `facebook/sam-3d-body-vith` on Hugging Face.
- Faster wrapper: https://github.com/yangtiming/Fast-SAM-3D-Body (MIT code, same weights). Its paper measures about 6.6 frames per second for one person on a large workstation card.
- Both return MHR body model parameters and keypoints for each person crop.
- Background, already checked against the sources: `docs\research\notes\verification_mesh_models.md`, sections 3 and 4.

## Steps

1. Read both READMEs before running anything. Use Fast SAM 3D Body if it installs on this machine. Fall back to the original repository if it does not. Clone into `bakeoff\sam3dbody\third_party\`. Note the commit hashes.
2. Create `bakeoff\sam3dbody\.venv` with uv, with a PyTorch build that supports RTX 50-series cards (the GPU is an RTX 5060 Laptop, 8 GB, driver 591.91).
3. Download the checkpoints into `bakeoff\sam3dbody\models` with the token from the environment. The video memory is small: use half precision, and if the larger checkpoint does not fit next to the Unreal Editor, use the `vith` one and say so.
4. Try natively on Windows first. If a Linux-only dependency blocks it and you cannot get past it in about 40 minutes, switch to Docker with the GPU and record what blocked the native route.
5. Write `bakeoff\sam3dbody\run.cmd` using the shared harness, with one variant `sam3dbody` (default). Speed does not matter here. Quality does: use the settings the authors recommend for best accuracy.
6. Map its keypoints to the common joint names.
7. Run every clip in `bakeoff\clips\`. If a clip would take more than 15 minutes, process every third frame and record that in `metrics.json` notes.

## Questions to answer in `bakeoff\results\sam3dbody.md`

- Does it run on this laptop, natively or only in Docker, and how many seconds per frame for 1 and for 5 people?
- How much video memory does it need?
- Looking at the overlays: where does it still fail (overlap, back to camera, feet, fast moves)? These are the cases no student model will get right either.
- Which keypoints does it output for the feet?
- Save one raw frame to `bakeoff\results\samples\sam3dbody_raw_frame.json` and describe the fields in `bakeoff\results\samples\SAM3DBODY_OUTPUT.md`.

## Limits

- Time budget: about 2 hours. Write `bakeoff\sam3dbody\SETUP.md` as you go.
- Follow the git rule in `bakeoff\README.md`: no git commands that write.
- If `bakeoff\_setup_done.txt` does not exist, stop and say so.

Your final message: follow `AGENTS.md`. Lead with one line: does it run on this laptop, and at how many seconds per frame.
