# Job 0011 | GEM-X Body Pose | 21 Dec 2026

Native Windows 11, RTX 5060 Laptop 8151 MiB, driver 591.91. No editor changes, accounts, system installs, or Docker. Read README and INSTALL, PRETRAINED_MODELS, MODEL_OVERVIEW and DEMO in docs. No submodules requested. Used the [source snapshot](https://github.com/NVlabs/GEM-X/tree/4aef1452e5df171deff4f293c08e643eb450981e) because the job forbids Git writes. Apache 2.0 with OpenMDW-1.1 exceptions in ATTRIBUTIONS.md.

PowerShell from project root. Use the same shell for the rest of this file.

```powershell
New-Item -ItemType Directory -Force bakeoff/gemx/third_party/GEM-X,bakeoff/gemx/models/soma,bakeoff/gemx/out,bakeoff/_cache/gemtmp
Set-Location D:\UE\EchoParkv2\bakeoff\gemx
$base="D:\UE\EchoParkv2\bakeoff\_cache"
$env:UV_CACHE_DIR="$base\uv"
$env:UV_PYTHON_INSTALL_DIR="$base\python"
$env:PIP_CACHE_DIR="$base\pip"
$env:HF_HOME="$base\hf"
$env:TORCH_HOME="$base\torch"
$env:HF_HUB_DISABLE_IMPLICIT_TOKEN="1"
$env:HF_HUB_OFFLINE="1"
$env:TEMP=$env:TMP="$base\gemtmp"
$env:CUDA_CACHE_PATH="$base\gemtmp\cuda"
$env:TORCHINDUCTOR_CACHE_DIR="$base\gemtmp\inductor"
$env:TRITON_CACHE_DIR="$base\gemtmp\triton"
$env:WARP_CACHE_PATH="$base\gemtmp\warp"
$env:MPLCONFIGDIR="$base\gemtmp\mpl"
$env:TORCH_ALLOW_TF32_CUBLAS_OVERRIDE="0"
$py=".venv\Scripts\python.exe"
curl.exe -q -fsSL https://codeload.github.com/NVlabs/GEM-X/tar.gz/4aef1452e5df171deff4f293c08e643eb450981e -o third_party/gem.tar.gz
tar.exe -xzf third_party/gem.tar.gz -C third_party/GEM-X --strip-components=1
uv venv --python 3.12 .venv
uv pip install --python $py torch==2.11.0+cu128 torchvision==0.26.0+cu128 --index https://download.pytorch.org/whl/cu128 --offline
uv pip install --python $py -e third_party/GEM-X nvidia-ml-py onnxruntime-gpu
uv pip install --python $py --offline onnxruntime-gpu==1.22.0
Copy-Item ../rtmw3d/models/yolox-m.onnx models
foreach($f in 'LICENSE','body_config.json','body_s240000.ckpt'){curl.exe -q -fsSL --retry 3 "https://huggingface.co/nvidia/GEM-X/resolve/b111f2dcf3ebcf57965fd53499cb645dfa5ba25c/$f" -o "models/$f" -w "$f %{http_code} %{size_download}\n"}
foreach($f in 'LICENSE','SOMA_neutral.npz','SOMA_template_rig.usda','SOMA_procedural_transforms.json','correctives_model.pt'){curl.exe -q -fsSL --retry 3 "https://huggingface.co/nvidia/SOMA-X/resolve/v0.3.3/$f" -o "models/soma/$f" -w "$f %{http_code} %{size_download}\n"}
Get-FileHash models/body_s240000.ckpt
```

Remove both --offline flags on a fresh machine. Local uv Python 3.12.16, PyTorch 2.11.0+cu128, torchvision 0.26.0+cu128, transformers 5.3.0, py-soma-x 0.3.3, Warp 1.20.1, usd-core 26.11, cholespy 2.2.0. Pin ONNX Runtime GPU to the same CUDA 12 build as the other bake-off detector instead of the initially resolved 1.32.0. Without the RTMW3D cache, extract end2end.onnx from [OpenMMLab YOLOX-m HumanArt](https://download.openmmlab.com/mmpose/v1/projects/rtmposev1/onnx_sdk/yolox_m_8xb8-300e_humanart-c2c7a14a.zip) as models/yolox-m.onnx.

Both Hugging Face repositories were public. GEM-X checkpoint 3,538,753,341 bytes, SHA256 e244d27f2834eb6382c5f6b9cbf2a38681b685514a1b2e86f8f3d2592d614959 matched Hub LFS. The [GEM-X card](https://huggingface.co/nvidia/GEM-X/blob/b111f2dcf3ebcf57965fd53499cb645dfa5ba25c/README.md) explicitly assigns the **weights** to the [NVIDIA Open Model License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/) and describes commercial use. Its root file LICENSE (models/LICENSE) contains Apache 2.0 text. [SOMA-X v0.3.3](https://huggingface.co/nvidia/SOMA-X/tree/v0.3.3) revision d281db2d01553f7230c56e764cec00fe27ef23f7 has LICENSE (models/soma/LICENSE) and card both identifying Apache 2.0. No hand, motion or separate backbone weights needed.

## Running the variants

The default goes through the stock pose-image API (gem.pose.api.load_pose_predictor with body_config, then PosePredictor.predict). I cast the neural model on CPU before transfer to avoid allocating FP32 weights on the GPU first. CUDA autocast uses FP16. The original FP32 camera, SOMA MID mesh with correctives, FK and projection stay enabled. Torch reports 884,460,050 learned model parameters. No ONNX or TensorRT Body Pose export found in this revision. The 2025 news item refers to original GEM. Hub onnx/vitpose.onnx is the Motion observation detector.

GEM's YOLOXONNX handles the cached YOLOX-m 640 input (BGR) on CUDA. I set score >0.70 and require the box bottom below 60% of frame height to reject the court mural. The frame 0 false box on c1 ended at y=629 of 1080 with score 0.799. This full-body framing assumption will miss subjects high in the image. No person count cap. Each detected rectangle becomes a square using upstream square_crops, side 1.2 times max(height,width/0.75). prepare_pose_batch crops normalized RGB at 256 square. All boxes share one frame. Only harness.Tracker carries state, assigning IDs by centre proximity. No whole-clip selection, gap filling or box smoothing.

From the project root in PowerShell (run.cmd sets its own cache paths, accepts absolute paths or paths relative to the caller, and accepts --max-frames):

```powershell
foreach($c in Get-ChildItem bakeoff/clips/*.mp4){foreach($v in 'gemx-body','gemx-body-single'){
$opt=@()
if($v -eq 'gemx-body' -and $c.BaseName -eq 'c1_solo'){$opt=@('--raw','bakeoff/results/samples/gemx_raw_frame.json')}
Get-Date
& bakeoff/gemx/run.cmd --clip $c.FullName --out "bakeoff/gemx/out/$v/$($c.BaseName)" --variant $v @opt
if($LASTEXITCODE){exit $LASTEXITCODE}
}}
```

The harness synchronizes CUDA and excludes the first 20 frames. Detection includes preprocessing and CPU box results. Pose includes crop, network, geometry, projection, 2D and 3D copy to host and common joint mapping. Total includes tracking. Video I/O, drawing, and frame 0 raw serialization are outside. by_count_ms gives the matched count subsets as [detect/frame, pose/frame, total/frame]. The process field is the PyTorch allocation peak including startup. It excludes ORT, Warp's external allocations and driver overhead. Whole-device NVML includes unrelated jobs. Default metadata flags shared runs. Use --alone only for a confirmed isolated run.

## Native setup observations

- A PowerShell byte cast failed on the UTF-8 README. Used curl.exe directly. The first large transfer appeared to restart during curl retries. Final HTTP 200 and hash verified. No auth needed.
- The default ORT CUDA detector startup was very slow with exhaustive convolution search. Constructed the session with HEURISTIC and verified CUDAExecutionProvider was first. ORT warns about some ops assigned to CPU. No CPU fallback for the whole session.
- SOMA warns that PyTorch sparse CSR checks are disabled and CSR is beta. Warp 1.20.1 reported its own CUDA toolkit 13.4 and driver API 13.1 on sm_120. First-use Warp builds took about 8.75 and 0.82 s, then were cached. No Linux renderer needed.
- The first solo batch run under heavy load took 758.7 ms/frame overall. Windows showed 3310 MiB dedicated and 1488 MiB shared GPU memory for that Python PID. Do not use that run to compare batching.

## Upstream pose-image cross-check

After the raw solo sample exists, from bakeoff/gemx in the setup shell:

```powershell
@'
import json,cv2
raw=json.load(open('../results/samples/gemx_raw_frame.json'))
im=cv2.VideoCapture('../clips/'+raw['clip']).read()[1]
cv2.imwrite('out/solo.png',im)
boxes=dict(instances=[dict(track_id=t,bbox=b) for t,b in zip(raw['tracks'],raw['batches'][0]['crops'])])
boxes['intrinsics']=[[1920,0,960],[0,1920,540],[0,0,1]]
json.dump(boxes,open('out/boxes.json','w'))
'@ | & $py -
$env:OMP_NUM_THREADS='4'
& .venv/Scripts/gem-infer.exe pose-image --task body --input out/solo.png --boxes out/boxes.json --release body --checkpoint models/body_s240000.ckpt --soma-assets models/soma --device cpu --output out/solo.pt
if(!$LASTEXITCODE){& $py -c "import torch; a=torch.load('out/solo.pt',map_location='cpu',weights_only=True);print(a.keys());print(a['frames'][0]['instances'][0]['joints_camera'].shape)"}
```

Supplied CLI boxes without intrinsics raised "Frame 0 needs supplied intrinsics" in gem/inference/inputs.py. Adding the explicit K above worked. Automatic body detection uses pose_intrinsics and the predictor API uses prepare_pose_batch, both defaulting to that estimate for these clips. On c1 frame 0, the CPU FP32 CLI differed from our CUDA FP16 predictor by 0.186 mm mean, 0.407 mm max across 77 pelvis-relative joint positions. This checks wiring. The clips have no ground-truth 3D poses.

## Precision probe

Use the first five detected boxes of c3_group frame 0. The separate processes include the same preprocessing, SOMA geometry, projection and CPU mapping, without detection. Each shape uses 20 warm-ups and 50 synchronized measurements on the same input. The compile case wraps the neural PoseModel only with the default torch.compile backend. No changes to the two bake-off variants.

```powershell
$env:TRITON_HOME="$base\gemtmp\triton"
$env:XDG_CACHE_HOME="$base\gemtmp\xdg"
$env:TORCHINDUCTOR_COMPILE_THREADS="1"
uv pip install --python $py --offline triton-windows==3.6.0.post26
foreach ($mode in 'fp16','fp32','compiled'){& $py -u probe.py $mode}
```

Probe files are out/probe_MODE.json. Remove --offline for the Triton wheel without the bake-off cache.

## Shared GPU and repeat measurements

The first full pass completed all eight outputs. Its metrics are also in out/shared-VARIANT-CLIP.json. When competing GPU processes started and stopped, Windows moved memory between dedicated and shared pools. The five-person single variant had outliers above two seconds after another job started. The solo variants use the same one-box code, yet averaged 758.7 and 259.5 ms including empty frames on the first pass. A ratio of these separate runs cannot isolate batching.

I interrupted a duplicate c4 batch attempt after severe contention. A temporary edit during batch-file execution caused a truncated RRIDE command error and the duplicate restarted. Stopped only that duplicate, restored run.cmd and ran both c4 variants to completion again in out/repeat. I used the same commands above with the extra repeat directory, checked exit codes, then copied the three completed files for each back to out/VARIANT/c4_hard. The wait for free GPU memory between repeats expired before c3. This did not affect the completed full pass. All timings are indicative. A quiet benchmark is still needed.

To compare like frames, from this directory with the setup environment:

```powershell
& $py -u compare.py
```

This writes out/matched.json. Both variants run separately on each of the first 50 frames of c3, c2 and c1 with their own detector call, tracker and harness timers. One model stays resident. The order reverses every frame. Both exclude 20 warm-ups and retain only frames with the expected count for both variants. Arrays are detector per frame, pose per person and total per frame in ms. This is separate from the full-clip metrics. No decoding, drawing, saving or access to later frames during inference.

## Job 0011 measurements on 21 Dec

Final full-clip means, ms. The first three columns of numbers after the count use only frames with that count after warm-up. The last column uses all timed frames, including misses. The rows include the completed repeats for c4. Peak values come from the same metrics files.

| Clip/variant | Boxes | Pose/person | Pose/frame | Total/frame | All counts total/frame |
|---|---:|---:|---:|---:|---:|
| c1 batch | 1 | 686.88 | 686.88 | 763.78 | 758.68 |
| c1 single | 1 | 191.47 | 191.47 | 261.03 | 259.48 |
| c2 batch | 2 | 89.65 | 179.31 | 248.68 | 248.68 |
| c2 single | 2 | 137.65 | 275.30 | 331.42 | 331.42 |
| c3 batch | 5 | 31.56 | 157.81 | 188.66 | 187.14 |
| c3 single | 5 | 119.34 | 596.69 | 647.18 | 632.17 |
| c4 batch | 2 | 332.37 | 664.74 | 847.90 | 874.82 |
| c4 single | 2 | 211.08 | 422.15 | 528.74 | 518.16 |

Saved three runs of compare.py. The first two were copied to out/matched-busy.json and out/matched-busy2.json before repeating. Here are the five-person total times (mean / median ms) for the same 30 frames. In each run a different GPU workload overlapped the five-person test. All three include severe contention. The report shows the final run's medians and the full clip numbers separately.

| Paired run | Batch | Single |
|---|---:|---:|
| 1 | 576.0 / 551.1 | 2004.0 / 1970.3 |
| 2 | 831.4 / 803.9 | 3121.2 / 3130.7 |
| 3 | 345.7 / 192.3 | 859.6 / 451.5 |

On five boxes the probe.py FP32 / FP16 / compiled FP16 process allocation peaks were 5236 / 3447 / 3447 MiB. Same order for pose-only time in ms below. FP32 was especially affected by paging. FP16 cut the observed five-box median by 76%, but this does not isolate arithmetic throughput.

| Boxes | FP32 mean / median | FP16 mean / median | Compiled FP16 mean / median |
|---|---:|---:|---:|
| 1 | 414.3 / 169.2 | 132.8 / 103.5 | 160.5 / 66.8 |
| 2 | 661.7 / 259.3 | 228.8 / 96.6 | 168.2 / 80.7 |
| 5 | 1178.6 / 689.4 | 163.8 / 163.8 | 362.8 / 139.9 |

Inductor warned that there were too few SMs for max_autotune_gemm. First compiled calls at B=5, 1, 2 took 99.8, 88.9 and 101.4 s including initialization and compilation. On c3 frame 0, FP16 and compiled FP16 pelvis-relative positions differed from FP32 by 0.20 and 0.16 mm mean over the five people and 17 mapped joints.

For quality, compared adjacent unit ankle-to-ToeEnd vectors by angle and measured 3D joint distance from the midpoint of the same ID's adjacent frames, in pelvis-relative metres. This was offline analysis only. Knee / ankle / tip distance p95 in mm was 54 / 78 / 83 solo, 31 / 40 / 42 duo, 49 / 65 / 71 group, 35 / 50 / 57 crossing. No adjacent shoulder-axis reversal over 90 degrees for continuing tracks. A missed detection resets the nearest-centre ID. Solo frames 58 and 61 had no detection, and group misses included rear dancers behind the lead. On matched group records the variants differed by 0.145 mm mean and 2.511 mm max per mapped joint. No ground truth was available to separate noise from genuine movement.
