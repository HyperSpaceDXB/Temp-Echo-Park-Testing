# Job 0010: bake-off, facts about the MHR body rig

You are a local agent on Hammad's Windows 11 laptop, working in `D:\UE\EchoParkv2`. Read `AGENTS.md`, then `bakeoff\README.md` in full and follow it. This job needs no GPU and runs no tracker. It is throwaway investigation: write down what you find, with evidence.

## Goal

Two of our tracker candidates (FAB and InstantHMR) output the parameters of Meta's MHR body model. To drive an Unreal mannequin from them, we need to know exactly what the MHR skeleton looks like. The research could not answer these questions from the paper or the README, so answer them from the released files.

## What it is

- Code: https://github.com/facebookresearch/MHR (Apache 2.0). Paper: https://arxiv.org/abs/2511.15586
- The release `v1.0.1` has an `assets.zip` (about 199 MB) with a LICENSE file inside. It is a public download with no login.
- The assets include rig files named like `lod0.fbx` to `lod6.fbx` ("rig with identity and expression blendshapes") and a TorchScript model (`mhr_model.pt`) that supports one level of detail.
- The paper says the skeleton has 127 joints and that the model has 204 model parameters (136 pose plus 68 skeleton scaling) and 45 identity parameters.
- Background, already checked against the sources: `docs\research\notes\verification_mesh_models.md`, section 4.

## Steps

1. Clone the repository into `bakeoff\mhr\third_party\MHR` and download `assets.zip` into `bakeoff\mhr\models`. Unpack it there. Record the commit hash, the file list with sizes, and the SHA-256 of the zip.
2. Read the LICENSE file that sits inside the assets. Copy its name and its key sentences on use, redistribution and commercial use into your notes, word for word, without interpreting them.
3. Create `bakeoff\mhr\.venv` with uv and install what you need to read the files (for example the MHR Python package, PyTorch CPU build, and an FBX reader. Blender is not installed and you should not install it system-wide. A portable Blender in `bakeoff\_tools\` is fine if nothing lighter can read the FBX files).
4. Write `bakeoff\results\samples\MHR_RIG.md` with:
   - The full joint list: index, name, parent index, parent name. Say which file you read it from, and whether the FBX files and the TorchScript model agree.
   - The foot chain on each side: every joint from the hip down, by name. Is there a heel joint? A toe base? A toe end? Where does the ankle joint sit relative to the floor in the rest pose?
   - The rest pose: T-pose, A-pose or something else? The units (centimetres or metres), the up axis and the forward axis, and the handedness. Give the rest-pose position of the pelvis, head, wrists and ankles as numbers.
   - The local axis convention of the bones: which local axis runs along the bone for the upper arm, forearm, thigh and shin.
   - How the 204 model parameters map to joints: which parameters are joint rotations, in which rotation representation and order, which are translations and which are scalings. Point to the code that does the forward kinematics (file and function).
   - How the 45 identity parameters change bone lengths, in one paragraph.
   - The levels of detail: vertex count for each FBX, and which one the TorchScript model uses.
   - Whether the FBX files hold a normal skinned mesh with a bone hierarchy that a game engine can import, as far as you can tell from reading them. Do not open the Unreal Editor and do not import anything into the Unreal project.
5. Save the joint list as data too: `bakeoff\results\samples\mhr_joints.json` (index, name, parent, rest-pose position and rotation).
6. Write `bakeoff\results\mhr.md`: a half-page summary of the answers and anything surprising.

## Limits

- Time budget: about 45 minutes. Write notes as you go.
- Follow the git rule in `bakeoff\README.md`: no git commands that write.
- If `bakeoff\_setup_done.txt` does not exist, stop and say so.

Your final message: follow `AGENTS.md`. Lead with one line: how many joints, and whether the rig has heel and toe joints.
Job 0016 deliberate mismatch.
