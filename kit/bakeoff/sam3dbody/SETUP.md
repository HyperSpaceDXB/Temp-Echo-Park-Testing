# Job 0007, native Windows setup

From bakeoff/sam3dbody in PowerShell, set the five cache variables in ../README.md in the same shell. Set TEMP and TMP to the bakeoff/_cache folder and PYTHONUTF8 to 1.

Used GitHub codeload archives instead of git clone because concurrent jobs cannot run writing Git commands. Read both READMEs, Meta INSTALL and the Fast setup script. Extract each snapshot into third_party and rename the root to the repo name (leave the utils3d-moge suffix).

~~~powershell
New-Item -ItemType Directory third_party,models/assets
foreach ($item in @(
 "yangtiming/Fast-SAM-3D-Body d72aa36913a1673ace029d345f437561a85ec9e2",
 "facebookresearch/sam-3d-body b5c765a0d89d789985e186d396315e7590887b94",
 "microsoft/MoGe 7ff472ddecc2f05fa2efc5396337b3e0de5f7247",
 "EasternJournalist/utils3d-moge 62f09d58509485564e24d5d9f6aac9ee9ebc0c37")){
 $repo,$sha=$item.Split(" ")
 $name=$repo.Split("/")[1]
 curl.exe -fsSL "https://codeload.github.com/$repo/zip/$sha" -o "third_party/$sha.zip"
 tar -xf "third_party/$sha.zip" -C third_party
 if ($name -ne "utils3d-moge"){Rename-Item "third_party/$name-$sha" $name}
}
uv venv --python 3.12 .venv
uv pip install torch==2.11.0+cu128 torchvision==0.26.0+cu128 --index https://download.pytorch.org/whl/cu128
uv pip install ultralytics nvidia-ml-py yacs scikit-image einops timm dill pandas rich hydra-core roma joblib loguru optree fvcore pytorch-lightning webdataset
curl.exe -fsSL https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11m-pose.pt -o models/yolo11m-pose.pt
curl.exe -fsSL https://huggingface.co/microsoft/moge-2-vitl-normal/resolve/main/model.pt -o models/moge.pt
~~~

Meta code and weights use the SAM License. Fast has an MIT LICENSE. MoGe code is MIT with DINOv2 under Apache 2.0. The old Ruicheng/moge-2-vitl-normal URL returned 404 because the files moved to Microsoft (CC BY-NC-SA 4.0 per migration notice). Ultralytics YOLO11m-pose is AGPL-3.0. Internal evaluation only.

Download Meta files with approved access and HF_TOKEN already in the environment. Equivalent Python for .venv/Scripts/python, using an unredirected header to keep credentials on the original request only.

~~~python
import os, urllib.request as u, shutil
for path in ["model_config.yaml","assets/mhr_model.pt","model.ckpt"]:
    req=u.Request("https://huggingface.co/facebook/sam-3d-body-dinov3/resolve/main/"+path)
    req.add_unredirected_header("Authorization","Bearer "+os.environ["HF_TOKEN"])
    with u.urlopen(req) as r, open("models/"+path,"wb") as f:
        shutil.copyfileobj(r,f,1024*1024)
~~~

## Inference choices and issues

Python 3.12.16, torch 2.11.0+cu128, torchvision 0.26.0+cu128, CUDA runtime 12.8, ultralytics 8.4.251. No TensorRT, ONNX Runtime, Detectron2, native Momentum build, Triton, torch.compile or Docker required. Torch Hub fetches facebookresearch/dinov3 main on first use under TORCH_HOME/hub. The script uses the model shipped in assets/mhr_model.pt via TorchScript. Warnings about missing Momentum and Triton are expected. The checkpoint loader reports missing keys, including separately loaded MHR buffers, mask token, original hand components and prompt embeddings. Used the upstream non-strict load. The detector and intrinsics are passed explicitly even though estimator startup reports no detector and no FOV model attached. Replaced deprecated YOLO half=True with quantize=16.

Full 512 x 512 DINOv3 with the checkpoint BF16 backbone and FP32 multiperson decoder. Body decoder hand boxes, hand refinement, prompts and MHR correctives enabled. No optional segmentation masks. Kept all default intermediate predictions. Share the same fixed MHR module for both heads and suppress per-frame empty_cache. YOLO11m-pose at 640, threshold 0.5. MoGe2 ViT-L FP16 at level 9 on the first frame only, assuming fixed lens per clip. Release it before loading SAM. Its calibration cost is outside steady-state timings.

The group pilot with a saturated GPU took 9 to 11 seconds per subsequent frame (4 frames, 5 detections each, 7973 MiB GPU peak). The solo pilot stalled after frame 0 while two other jobs ran. Stopped that pilot and kept its raw frame. Waited for free memory before measuring. No editor changes.

~~~powershell
.\run.cmd --clip ../clips/c3_group.mp4 --out out/test --max-frames 4
.\run.cmd --clip ../clips/c1_solo.mp4 --out out/sam3dbody/c1_solo --sample ../results/samples/sam3dbody_raw_frame.json
~~~

## Reproducing the reference

Run from bakeoff/sam3dbody. The batch file sets the caches and clears HF_TOKEN for inference. The input and output paths are relative to the caller. The main pass keeps every detection. The one-person timing control takes the tallest person on the solo clip to avoid timing the mural as a second person. The earlier --max-det 1 test sometimes selected the mural instead of the dancer.

~~~powershell
.\run.cmd --clip ../clips/c1_solo.mp4 --out out/controls/solo_control --tallest --max-frames 100
foreach ($clip in 'c3_group','c1_solo','c2_duo','c4_hard'){
 .\run.cmd --clip "../clips/$clip.mp4" --out "out/sam3dbody/$clip"
}
~~~

The shared GPU group pilot projected over 15 minutes, so ran with --stride 3 and kept those outputs in out/shared/c3_group. Also stopped a slow shared crossing pilot. With more GPU memory available, a 96-frame group check took 1.91 seconds per frame after warm-up. That allowed full coverage. The final runs use stride 1. The GPU-sharing flag is an estimate from baseline above 1500 MiB or total peak over 2000 MiB above the PyTorch peak. Process VRAM is peak allocated tensor memory, excluding allocator reserves and CUDA driver overhead. The harness uses synchronized wall time, excludes I/O and drawing and skips the first 20 frames.

For the sample, add --sample ../results/samples/sam3dbody_raw_frame.json to a solo run. All arrays are preserved, including the mural detection. The run script defaults to the only variant, sam3dbody.
