# Job 0005 RTMW3D setup

Windows 11, RTX 5060 Laptop GPU, 8151 MiB reported by `nvidia-smi`, driver 591.91.
The driver reports CUDA 13.1 support. This candidate uses CUDA 12 user-space
libraries in its local Python environment.

From the project root in PowerShell:

```powershell
$env:UV_CACHE_DIR          = 'D:\UE\EchoParkv2\bakeoff\_cache\uv'
$env:UV_PYTHON_INSTALL_DIR = 'D:\UE\EchoParkv2\bakeoff\_cache\python'
$env:PIP_CACHE_DIR        = 'D:\UE\EchoParkv2\bakeoff\_cache\pip'
$env:HF_HOME              = 'D:\UE\EchoParkv2\bakeoff\_cache\hf'
$env:TORCH_HOME           = 'D:\UE\EchoParkv2\bakeoff\_cache\torch'
uv venv --python 3.12 bakeoff/rtmw3d/.venv
uv pip install --python bakeoff/rtmw3d/.venv/Scripts/python.exe rtmlib 'onnxruntime-gpu[cuda,cudnn]==1.22.0' nvidia-ml-py
uv pip uninstall --python bakeoff/rtmw3d/.venv/Scripts/python.exe onnxruntime
uv pip install --python bakeoff/rtmw3d/.venv/Scripts/python.exe --offline --reinstall-package onnxruntime-gpu --no-deps 'onnxruntime-gpu==1.22.0'
```

Versions at the run: Python 3.12.16, rtmlib 0.0.16, ONNX Runtime GPU
1.22.0, CUDA runtime 12.9.79, cuBLAS 12.9.2.10, cuDNN 9.29.0.40, OpenCV
5.1.0.95, NumPy 2.5.5 and nvidia-ml-py 13.620.70.

- rtmlib pulled in CPU ONNX Runtime 1.32.0. The CPU and GPU wheels share
  the same import path. The last two commands above left the GPU build
  as its sole owner.
- CUDA activated, but the first YOLOX convolution failed with
  `CUDNN_STATUS_SUBLIBRARY_LOADING_FAILED` for
  `cudnn_engines_tensor_ir64_9.dll`. `run.py` now registers the NVIDIA
  wheel bin directories for this process with the Windows DLL loader
  before calling `ort.preload_dlls(directory="")`. This fixed the first
  inference without changing PATH or installing the CUDA toolkit.
- The first profiled X run with `RTMW_PROFILE=1` printed
  `Counter({'CUDAExecutionProvider': 19448})` for 26 frames.
  Its active pose and detector provider lists both started with CUDA.
  Provider selection is checked again at startup on each run.
- With the CUDA provider, the detector's graph reports some CPU shape
  nodes. Sessions disable whole-run fallback and are synchronous because
  every call returns host arrays.

```powershell
bakeoff/rtmw3d/run.cmd --clip bakeoff/clips/c3_group.mp4 --out bakeoff/rtmw3d/out/rtmw3d-x/c3_group
bakeoff/rtmw3d/run.cmd --clip bakeoff/clips/c4_hard.mp4 --out bakeoff/rtmw3d/out/rtmw3d-l/c4_hard --variant rtmw3d-l
bakeoff/rtmw3d/run.cmd --clip bakeoff/clips/c2_duo.mp4 --out bakeoff/rtmw3d/out/rtmw-x-2d/c2_duo --variant rtmw-x-2d --max-frames 120
```

The CUDA runs use FP32 model weights and the ONNX Runtime CUDA provider
defaults for math precision. Set `RTMW_EP=cpu` for a CPU reference or
`RTMW_PROFILE=1` for a short ORT pose trace under the output folder.
Set `RTMW_LIMIT_PEOPLE=1` to time only the highest-scoring YOLOX box.
Normal runs keep every detection accepted by the rtmlib threshold.
The launcher sets process-local CUDA cache and temp directories under
`models`. The virtualenv, weights and TensorRT engines are also local.

```powershell
$env:RTMW_LIMIT_PEOPLE = '1'
$env:RTMW_EP = 'cuda'
bakeoff/rtmw3d/run.cmd --clip bakeoff/clips/c1_solo.mp4 --out bakeoff/rtmw3d/out/one-crop/cuda --max-frames 80
$env:RTMW_EP = 'cpu'
bakeoff/rtmw3d/run.cmd --clip bakeoff/clips/c1_solo.mp4 --out bakeoff/rtmw3d/out/one-crop/cpu --max-frames 80
Remove-Item Env:RTMW_LIMIT_PEOPLE,Env:RTMW_EP
```

The matched CUDA and CPU runs returned one crop for all 80 frames.
CUDA total mean was 76.50 ms against 521.97 ms on CPU. I fed a tensor of
five real group crops to each final ONNX export using ONNX Runtime.
Each raised `INVALID_ARGUMENT` for index 0, expected 1 and got 5.

The raw timing files are under `out/<variant>/<clip>/metrics.json`. Their
`timing_by_detected_count` field uses the same warm-up exclusion and splits
by actual box count, which matters for false positives on the court murals
and missed people at the hard crossing. `out/review/process-vram.csv` is
separate Windows dedicated GPU memory telemetry sampled with
`Get-Counter '\GPU Process Memory(*)\Dedicated Usage'` and keyed by Python
PID and output folder. NVML under WDDM provided whole-GPU memory and
reported process memory as unavailable. In the raw harness metrics a zero
process value means unavailable. Dedicated usage samples can miss short
peaks. The Unreal Editor and other bake-off GPU jobs remained active.

The local batch commands were `& bakeoff/rtmw3d/out/run-all.ps1 -Backend cuda`
and `& bakeoff/rtmw3d/out/run-all.ps1 -Backend trt`. The latter also reran
all four CUDA clips with the replacement 2D export before starting
TensorRT. TensorRT outputs use the `<variant>-trt` folder suffix. The
older 2D outputs are under `out/rtmw-x-2d-cocktail13-rejected`.

## TensorRT

ORT 1.22 lists TensorRT 10.9 in its
[compatibility table](https://onnxruntime.ai/docs/execution-providers/TensorRT-ExecutionProvider.html).
The first `uv pip install --index https://pypi.nvidia.com --only-binary ':all:' tensorrt-cu12-libs==10.9.0.34`
held the environment lock while waiting for the wheel. I stopped that
install and downloaded the Windows wheel directly.

```powershell
$file = 'tensorrt_cu12_libs-10.9.0.34-py2.py3-none-win_amd64.whl'
$wheel = "bakeoff/rtmw3d/third_party/$file"
curl.exe -fLsS --max-time 420 "https://pypi.nvidia.com/tensorrt-cu12-libs/$file" -o $wheel
Get-FileHash -LiteralPath $wheel
uv pip install --python bakeoff/rtmw3d/.venv/Scripts/python.exe --offline --no-deps $wheel
$env:RTMW_EP = 'trt'
bakeoff/rtmw3d/run.cmd --clip bakeoff/clips/c3_group.mp4 --out bakeoff/rtmw3d/out/rtmw3d-x-trt/c3_group
```

The 1,627,286,840-byte wheel SHA-256 was
`e43d38cc380d615bf8afab637c265f01a9452dc23deb9b9dd47b7662edf24531`.
The wheel supplies NVIDIA's proprietary TensorRT 10.9.0.34 runtime
libraries. It does not require the TensorRT Python bindings.
`RTMW_EP=trt` enables FP16 for the pose graph with CUDA available for
unsupported operations. YOLOX stays on CUDA across the comparison.
TensorRT engines and timing caches go under `models/trt-cache`.
The first X engine build took about eight minutes. Afterward the proof
trace counted 52 TensorRT partition calls across 26 frames with two
detections per frame and reported 12.21 ms/person after warm-up.
I updated the launcher to keep driver caches local while that proof was
still running. Python completed and wrote the proof outputs, then the
active CMD wrapper reported a syntax error as it exited. I restarted the
batch with the finalized launcher.

Validation after both batches:

```powershell
& bakeoff/common/.venv/Scripts/python.exe bakeoff/rtmw3d/out/review/validate.py
# Validated 24 runs and 7776 frames.
```

It checked the overlay frame counts, JSON schema, continuous frame indices,
all 19 joint mappings, pelvis centering and the absence of 3D fields from
the 2D variant. The TensorRT engine cache contained an SM120 FP16 engine
for each final export.

## Models

Download with `curl.exe --fail --location --retry 2 <URL> --output <file>`
into `bakeoff/rtmw3d/models`. For each ZIP, extract its `end2end.onnx`
with `tar.exe -xf <zip> -C bakeoff/rtmw3d/models --strip-components 3 <member>`
and rename it to the corresponding ONNX filename below. The exact member path
is shown by `tar.exe -tf <zip>`. Verify with `Get-FileHash`.
rtmlib receives local paths. ONNX Runtime loads each graph.

| Local file | Source | SHA-256 |
|---|---|---|
| rtmw3d-x.onnx | [Soykaf export](https://huggingface.co/Soykaf/RTMW3D-x/resolve/main/onnx/rtmw3d-x_8xb64_cocktail14-384x288-b0a0eab7_20240626.onnx) | `4a289c0e99d47eb595e99679d9d4a2d1def1b4241f9adcbafba44b9ff585ebcd` |
| rtmw3d-l.onnx | [RabbitDaisuke FP32 export](https://huggingface.co/RabbitDaisuke/rtmw3d-webgpu-onnx/resolve/main/onnx/rtmw3d-l-fp32.onnx) | `4e37e5e9043817c5ff387b61c44bb48af94ad42e4978c4e43780761c65582abc` |
| yolox-m.zip | [OpenMMLab YOLOX-m HumanArt+COCO](https://download.openmmlab.com/mmpose/v1/projects/rtmposev1/onnx_sdk/yolox_m_8xb8-300e_humanart-c2c7a14a.zip) | `a000224fd8ba283202bc62d4a5fcdfe353adb9f468777dbac1ea2ada2093adde` |
| yolox-m.onnx | end2end.onnx inside yolox-m.zip | `3dea6513388889f0fff4b77bf7a26013600321b9eb9ceb0e9a400a82572f5f23` |
| rtmw-x-2d-cocktail14.onnx | [warmshao FP16 RTMW-x Cocktail14 export](https://huggingface.co/warmshao/OmniAnimate/resolve/0bb5f210015c17e190c751f98b06b4ee6c69efc7/preprocess/rtmw-x_simcc-cocktail14_pt-ucoco_270e-384x288-f840f204_20231122.onnx) | `76af17cf59f424798e60363030a6be3543839de006e6ccb2574d92b462856d0e` |
| rtmw-x-2d.zip (rejected) | [OpenMMLab RTMW-x Cocktail13](https://download.openmmlab.com/mmpose/v1/projects/rtmw/onnx_sdk/rtmw-x_simcc-cocktail13_pt-ucoco_270e-384x288-0949e3a9_20230925.zip) | `e2635599f6d14152af4bb3e97f90881a782b003857514c76cc341794364ffbdd` |
| rtmw-x-2d.onnx (rejected) | end2end.onnx inside rtmw-x-2d.zip | `b2dd00cce207d3c1503e35cc77a82ecd7092dcbdfe4a3c692ec4cdc3cf40c804` |

YOLOX-m 640x640 is the [rtmlib Wholebody3d balanced preset detector](https://github.com/Tau-J/rtmlib/blob/main/rtmlib/tools/solution/wholebody3d.py).
The X ONNX is a third-party conversion from Soykaf that rtmlib links. The
Soykaf card identifies MMPose as upstream and gives no separate weight licence.
The L ONNX is a third-party conversion from RabbitDaisuke with SimCC decoding
inside the graph. The uploader labels it Apache-2.0 and publishes
[its checkpoint provenance and equivalence tests](https://huggingface.co/RabbitDaisuke/rtmw3d-webgpu-onnx/blob/main/reports/rtmw3d-l.json).
MMPose publishes PyTorch checkpoints for X and L. Both rtmlib and MMPose
code are Apache-2.0. rtmlib flags separate non-commercial training dataset
terms for models trained on COCO-WholeBody. The OpenMMLab 2D and detector
download entries do not state separate weight terms. We treated all weights
as internal test assets. [rtmlib commercial use statement](https://github.com/Tau-J/rtmlib#acknowledgement).

The older Cocktail13 X ONNX linked by rtmlib put both big-toe indices on
the head in the overlay. A CPU ONNX Runtime probe reproduced this on the
same solo crop, even though the ankle and heel indices landed near the
shoes. The upstream issue documents conflicting labels for these channels.
The official Cocktail14 X SDK filename returned 404 both on OpenMMLab
and on Tau-J's mirror. The public warmshao export identifies the
[Cocktail14 X checkpoint](https://github.com/open-mmlab/mmpose/blob/main/configs/wholebody_2d_keypoint/rtmpose/cocktail14/rtmw_cocktail14.yml)
in its filename and gives no separate weight licence. The artifact is
third-party. It expects raw pixels (0 to 255) in FP16 NHWC and returns
decoded crop-pixel X/Y and scores, all 133 points. A CPU ONNX Runtime
probe verified the standard ankle, heel and toe locations and rejected
externally normalized input for this graph. The 2D variant feeds RGB,
matching the training channel convention. [Upstream Cocktail13 label issue](https://github.com/open-mmlab/mmpose/issues/2771).

The two OpenMMLab ZIPs initially sat at zero bytes, then downloaded. An
attempt at the Tau-J mirror returned 404 because the mirror uses nested
paths. The final models and rejected checkpoint are listed above.

## Coordinates

The [X model config](https://github.com/open-mmlab/mmpose/blob/main/projects/rtmpose3d/configs/rtmw3d-x_8xb32_cocktail14-384x288.py)
and the [L model config](https://github.com/open-mmlab/mmpose/blob/main/projects/rtmpose3d/configs/rtmw3d-l_8xb64_cocktail14-384x288.py)
use a 288 x 384 crop, depth axis size 288, hip indices 11 and 12 for the
root, and a SimCC split ratio of 2. For X, argmax on each axis gives the
three bins. Divide X/Y by 2 for crop pixels and undo the affine to get
image pixels. Z is `(bin / 288 - 1) * 2.1744869` metres in the training
coordinate convention, positive away from the camera. L returns decoded
crop X/Y and relative Z; its graph already applies that scale. The
[upstream codec](https://github.com/open-mmlab/mmpose/blob/main/projects/rtmpose3d/rtmpose3d/simcc_3d_label.py)
records a mean root Z of 5.14388 m. Training depth is nominally metric.
Physical depth and person scale in an arbitrary monocular clip are estimates.

The `kp3d_m` adapter adds that mean root distance to each relative Z, then
applies the [upstream pinhole formula](https://github.com/open-mmlab/mmpose/blob/main/projects/rtmpose3d/rtmpose3d/pose_estimator.py):
`X=(u-cx)*Z/fx`, `Y=(v-cy)*Z/fy`. We place the principal point at the image
centre and scale the upstream default focal lengths in pixels by clip width
over 1024. Finally we subtract the mean camera XYZ of the hips. X points
right, Y down, Z away. This is an assumed-camera reconstruction. X/Y
physical sizes can be substantially wrong when the lens or person distance
differs from those assumptions. Pelvis-relative Z is independent of that
added root-distance constant. The overlay uses the direct decoded image X/Y
and is independent of the assumed camera. Restoring the pelvis offset
and projecting with the same intrinsics gives the same image points by
construction. The nose stands in for head and the shoulder midpoint
stands in for neck.
The joint score is the model's SimCC peak response (or the export's
decoded score) clipped to the harness's 0–1 range. It is not a calibrated
probability of accurate location or foot contact. Midpoint confidence
uses the lower contributing joint score.

For the foot checks, I picked the left dancer's left foot in fixed-camera
clips from raw frames before inspecting the predictions (`c2_duo` 102–118,
`c4_hard` 38–50 and 53–79, inclusive and zero-indexed). The foot is
visually planted or pivots slightly. The reported image movement includes
annotation ambiguity behind the trouser hem and any real pivot. The depth
movement is pelvis-relative, so body motion influences it. No motion-capture
or calibrated 3D truth was available.
