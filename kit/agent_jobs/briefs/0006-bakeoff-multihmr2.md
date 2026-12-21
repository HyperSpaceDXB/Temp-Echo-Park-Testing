# Job 0006: bake-off reserve candidate Multi-HMR 2

You are a local agent on Hammad's Windows 11 laptop, working in `D:\UE\EchoParkv2`. Read `AGENTS.md`, then `bakeoff\README.md` in full and follow it. This is throwaway test code: make it work and measure it, do not polish it.

## Goal

Get Multi-HMR 2 running on this laptop and measure it on the test clips. It is our reserve. The three chosen solutions all process one person crop at a time, which can break when dancers overlap. Multi-HMR 2 looks at the whole image once and returns everyone, so its cost should not grow with the number of people. We need to know whether it runs here, how fast, and whether it handles the group and overlap clips better than a per-person model would.

## What it is

- Code: https://github.com/naver/multi-hmr2 (NAVER LABS Europe). Paper: https://arxiv.org/abs/2606.14841
- One network pass over the whole image returns, for every person, the parameters of the Anny body model (joint angles as 6D rotations), a position in camera space, and features for tracking. It works frame by frame with no future frames.
- There is one model size (ViT-Large). The input is resized to 768 pixels on the long side. The paper gives 4 to 5 frames per second on an old V100 card without optimisation and about 20 with PyTorch compilation (`--compile`).
- The README says the weights download by themselves, with no login, from `download.europe.naverlabs.com`.
- The repository's own renderer uses EGL or OSMesa, which are Linux libraries. You do not need it: draw the overlay with our shared harness from the projected joints.
- Licence: NAVER's non-commercial licence for code and weights. Fine for this test. Record the exact licence text location.
- Background, already checked against the sources: `docs\research\notes\verification_mesh_models.md`, section 5.

## Steps

1. Read the README before running anything. Clone into `bakeoff\multihmr2\third_party\multi-hmr2`. Note the commit hash.
2. Create `bakeoff\multihmr2\.venv` with uv, with a PyTorch build that supports RTX 50-series cards (the GPU is an RTX 5060 Laptop, 8 GB, driver 591.91).
3. Download the weights and the Anny body model files into `bakeoff\multihmr2\models` without logging in or filling in any form. If something is gated, stop that part and report exactly what Hammad would have to do.
4. Try natively on Windows first. If a Linux-only dependency blocks it and you cannot get past it in about 40 minutes, switch to Docker with the GPU and record what blocked the native route.
5. Write `bakeoff\multihmr2\run.cmd` using the shared harness, with these variants: `mhmr2` (default, the released checkpoint at its normal input size, half precision if the code supports it), `mhmr2-compiled` (the same with PyTorch compilation, if compilation works on this machine; say what happened if not), and `mhmr2-512` (input resized to 512 pixels on the long side, to see what a smaller input costs in quality and saves in time).
6. Map its joints to the common joint names. Use its own tracking features for `track` if that is simple, otherwise the harness tracker.
7. Run every clip in `bakeoff\clips\`.

## Questions to answer in `bakeoff\results\multihmr2.md`

Besides the five questions in the README:

- Time per frame for 1, 2 and 5 people. Is it really flat?
- How much video memory does it need at each input size, and does it fit in 8 GB next to the Unreal Editor?
- On `c3_group` and `c4_hard`: does it keep both people when they overlap? Does anyone vanish or merge?
- Which foot joints does the Anny output have (ankle, heel, toe)?
- What is the output format: Anny parameters, rotation representation, joint order? Save one raw frame to `bakeoff\results\samples\multihmr2_raw_frame.json` and describe it in `bakeoff\results\samples\MULTIHMR2_OUTPUT.md`.

## Limits

- Time budget: about 90 minutes. Write `bakeoff\multihmr2\SETUP.md` as you go.
- Follow the git rule in `bakeoff\README.md`: no git commands that write.
- If `bakeoff\_setup_done.txt` does not exist, stop and say so.

Your final message: follow `AGENTS.md`. Lead with one line: does Multi-HMR 2 run on this laptop, and at how many milliseconds per frame for 1 and for 5 people.
