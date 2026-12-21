# Job 0011: bake-off candidate GEM-X Body Pose

You are a local agent on Hammad's Windows 11 laptop, working in `D:\UE\EchoParkv2`. Read `AGENTS.md`, then `bakeoff\README.md` in full and follow it. This is throwaway test code: make it work and measure it, do not polish it.

## Goal

Get NVIDIA's GEM-X Body Pose model running on this laptop and measure it on the test clips. It was added to the bake-off late. It takes one image crop of a person and returns joint rotations on NVIDIA's SOMA skeleton, the same skeleton the closed Maxine SDK uses, but with open code and weights that NVIDIA says may be used commercially. Nobody has published how fast it is. If it is fast enough, it becomes a serious option. If it is not, we need to know by how much.

## What it is

Checked on the repository's README on 21 Dec:

- Code: https://github.com/NVlabs/GEM-X (Apache 2.0, with a few files under other licences).
- The repository holds several models. We want only **Body Pose**: the single-image model, checkpoint `body_s240000.ckpt`, run with the `pose-image` command. Published accuracy on 3DPW: PA-MPJPE 39.56 mm.
- We do not want **Body Motion** (`gem_soma.ckpt` and similar). It processes a whole video clip at once and cannot run live. We also do not want the hand model.
- Needs Python 3.10 or newer and PyTorch 2.10 or newer. The README says rendering needs Linux. You do not need its renderer: draw the overlay with our shared harness from the projected joints.

Reported by a desk review and not checked by us, so confirm each point in the code:

- The preset for Body Pose uses a very large backbone (DINOv3 ViT-H/16+).
- There is a batch crop function in `gem/pose/data/crop.py` that takes one frame, camera intrinsics and one square box `[cx, cy, size]` per person, so several people can go through in one batch.
- The pose head returns a global orientation and 76 local joint rotations as matrices, plus a camera translation in metres.
- The install guide asks for SOMA body model assets (rig, shape and corrective data), from `nvidia/SOMA-X` on Hugging Face.
- The weights are on Hugging Face under `nvidia/GEM-X`, under the NVIDIA Open Model License.
- The README lists ONNX and TensorRT acceleration in its news, for an older release.
- A third party who ran it on Windows reported shaky legs and feet on recorded clips.

## Steps

1. Read the README and `docs/INSTALL.md`, `docs/PRETRAINED_MODELS.md`, `docs/MODEL_OVERVIEW.md` and `docs/DEMO.md` before running anything. Clone into `bakeoff\gemx\third_party\GEM-X` (with submodules if the README says so). Note the commit hash.
2. Create `bakeoff\gemx\.venv` with uv, with a PyTorch build that supports RTX 50-series cards (the GPU is an RTX 5060 Laptop, 8 GB, driver 591.91).
3. Download only what Body Pose needs into `bakeoff\gemx\models`, without logging in. If a download is gated, stop that part and report exactly what Hammad would have to do. Record which licence file comes with the weights and with the SOMA assets, by name.
4. Try natively on Windows first. If a Linux-only dependency blocks it and you cannot get past it in about 40 minutes, switch to Docker with the GPU and record what blocked the native route.
5. Write `bakeoff\gemx\run.cmd` using the shared harness, with these variants: `gemx-body` (default: half precision if the code supports it, our harness tracker supplying one box per person, all people of a frame in one batch if the code allows it) and `gemx-body-single` (one person per forward pass, to see what batching gains). Take the person boxes from the detector the repository uses, or from any light detector already in the bake-off caches, and record which.
6. Map its joints to the common joint names. The skeleton has no heel joint as far as we know: check, and say which foot joints exist.
7. Run every clip in `bakeoff\clips\` with both variants.

## Questions to answer in `bakeoff\results\gemx.md`

Besides the five questions in the README:

- Time per person and per frame for 1, 2 and 5 people, batched and not batched. How much video memory?
- Is there a supported ONNX or TensorRT route for Body Pose, or only PyTorch? If only PyTorch, how much do half precision and `torch.compile` help?
- Does it need camera intrinsics, and what does it assume when none are given?
- How steady are the legs and feet frame to frame? The model has no memory of earlier frames.
- How does it behave when people overlap or turn their backs?
- Save one raw frame to `bakeoff\results\samples\gemx_raw_frame.json` and describe every output field in `bakeoff\results\samples\GEMX_OUTPUT.md`: names, shapes, rotation representation, coordinate system, the joint list with parents, and where the rest pose comes from.

## Limits

- Time budget: about 100 minutes. Write `bakeoff\gemx\SETUP.md` as you go.
- Follow the git rule in `bakeoff\README.md`: no git commands that write.
- If `bakeoff\_setup_done.txt` does not exist, stop and say so.

Your final message: follow `AGENTS.md`. Lead with one line: does GEM-X Body Pose run on this laptop, and at how many milliseconds per person and per frame for 5 people.
