# InstantHMR setup | Job 0004

Windows 11, GeForce RTX 5060 Laptop GPU (SM 12.0, 8,151 MiB), driver 591.91. The Unreal Editor was already running. The bake-off setup marker and four clips were present.

## Source and environment

- The original GitHub URL redirects to Naturalpad-studio/InstantHMR. Read its README at commit `6b187eada5cf1deac6a2eaa1a85edcad7bfba660` first. Downloaded that exact revision via GitHub's codeload ZIP and unpacked it to `third_party/InstantHMR` under this folder. The archive supplies the source tree without running a Git write. [Pinned README](https://github.com/Naturalpad-studio/InstantHMR/blob/6b187eada5cf1deac6a2eaa1a85edcad7bfba660/README.md)
- Set the five cache variables from the bake-off README before invoking uv. Ran `uv venv --python 3.12 bakeoff/instanthmr/.venv` from the project root. uv 0.13.9 selected CPython 3.12.16.
- The upstream Windows instructions use CUDA PyTorch, followed by its requirements file. Selected PyTorch's CUDA 12.8 wheels for Blackwell and ONNX Runtime 1.26.x compatibility. The upstream README's sample command uses CUDA 12.6. [PyTorch Blackwell support](https://pytorch.org/blog/pytorch-2.7/) · [ONNX Runtime CUDA requirements](https://onnxruntime.ai/docs/execution-providers/CUDA-ExecutionProvider.html#requirements)

```powershell
$rev = '6b187eada5cf1deac6a2eaa1a85edcad7bfba660'
$vendor = 'bakeoff/instanthmr/third_party'
New-Item -ItemType Directory -Force -Path $vendor,'bakeoff/instanthmr/models' | Out-Null
curl.exe -fLsS -o "$vendor/InstantHMR-$rev.zip" "https://codeload.github.com/Naturalpad-studio/InstantHMR/zip/$rev"
Expand-Archive -LiteralPath "$vendor/InstantHMR-$rev.zip" -DestinationPath $vendor
Rename-Item -LiteralPath "$vendor/InstantHMR-$rev" -NewName 'InstantHMR'

uv venv --python 3.12 bakeoff/instanthmr/.venv
uv pip install --python bakeoff/instanthmr/.venv/Scripts/python.exe --index-url https://download.pytorch.org/whl/cu128 torch==2.11.0 torchvision==0.26.0
```

The shared uv cache was busy with another job downloading the same torch wheel. The first install hit uv's 300-second lock timeout. Retried with `$env:UV_LOCK_TIMEOUT = '1200'`, leaving the shared download in place. Set `TEMP` and `TMP` to `bakeoff/_cache/uv-temp` for the retry and remaining installs.

```powershell
$py = 'bakeoff/instanthmr/.venv/Scripts/python.exe'
uv pip install --python $py -r bakeoff/instanthmr/third_party/InstantHMR/requirements.txt rfdetr==1.13.2 nvidia-ml-py pywin32 onnx
```

RF-DETR stays on the version tested here. The extra packages supply NVML for the shared harness, Windows process GPU memory counters, and ONNX graph inspection, respectively.

## Weights

The Hugging Face API reported `gated=False` and `private=False`. Downloaded `mhr-body.onnx` and fit 1 and fit 2 weights for medium, medium-commercial and nano into `models` anonymously using `curl.exe --fail --location`. [Pinned weights](https://huggingface.co/momolesang/InstantHMR/tree/fcde80ffe1181c946ef99251484c80083e8faede)

Downloaded the RF-DETR medium checkpoint into `models/rfdetr/rf-detr-medium.pth`. Its 404,992,918 bytes matched the RF-DETR package's expected MD5 `7223f764a87b863f02eb8d52bf0ce2ee`. The runner sets `RF_HOME` to that directory. Roboflow licences RF-DETR medium and the Python package under Apache 2.0. [Detector checkpoint](https://repo.roboflow.com/rfdetr/medium_coco/checkpoint_best_regular.pth) · [RF-DETR licence](https://github.com/roboflow/rf-detr#license)

Upstream licences the code under Apache 2.0 except `training/mhr_cont.py` and `training/assets/`, which are under the SAM License. All downloaded InstantHMR graphs, including the shared MHR body graph, are under the SAM License. The nano and medium weights carry an additional non-commercial restriction from their training data. Medium-commercial omits that additional restriction. [Upstream licensing](https://github.com/Naturalpad-studio/InstantHMR/blob/6b187eada5cf1deac6a2eaa1a85edcad7bfba660/README.md#licence)

## CUDA run

```powershell
Set-Location D:\UE\EchoParkv2\bakeoff\common
..\instanthmr\run.cmd --clip ..\clips\c1_solo.mp4 --out ..\instanthmr\out\smoke-cuda --max-frames 28 --raw-sample ..\results\samples\instanthmr_raw_frame.json
```

Both ONNX sessions selected CUDA. Runtime output showed Python 3.12.16, torch 2.11.0+cu128, torchvision 0.26.0+cu128, CUDA 12.8, cuDNN 9.19.0, ONNX Runtime 1.26.0 and RF-DETR 1.13.2 on CUDA. ORT's preload message said it reused the CUDA and cuDNN DLLs from torch. The 28-frame smoke test yielded one detection per frame and passed the harness checks.

The shared harness sampled total device memory via NVML. NVIDIA's process query returns `[N/A]` under Windows WDDM here. The runner samples per-process dedicated use from Windows GPU Process Memory counters every 0.5 seconds. Peak total includes Unreal and any other work on the laptop. Process dedicated use can exclude shared or nonresident allocations.

The smoke command also wrote the raw sample from solo frame 0. Verified its 12 fields, that all numbers are finite, and that each camera-space array is its local array plus `cam_trans`. ONNX inspection independently confirmed all six output names and shapes. The publicly downloadable MHR v1.2.2 common rig supplied the joint and parameter names. Its pose transform, offsets and pre-rotations matched the body ONNX exactly.

## TensorRT install

Fetched the Windows CUDA 12 libraries wheel from NVIDIA's public package index into `bakeoff/_cache/instanthmr-wheels` and checked the wheel's published SHA-256. The direct wheel supplies the dependency whose PyPI listing provides a source stub. No sign-in was used.

```powershell
$py = 'bakeoff/instanthmr/.venv/Scripts/python.exe'
$wheel = 'bakeoff/_cache/instanthmr-wheels/tensorrt_cu12_libs-10.15.1.29-py2.py3-none-win_amd64.whl'
uv pip install --python $py 'tensorrt-cu12==10.15.1.29' $wheel
& $py -c "import tensorrt as trt; print('TensorRT', trt.__version__)"
```

TensorRT imported as 10.15.1.29. The installed package contains `nvinfer_builder_resource_sm120_10.dll` for this laptop's Blackwell compute capability. ONNX Runtime advertises the TensorRT, CUDA, and CPU providers. [NVIDIA Windows prerequisites](https://docs.nvidia.com/deeplearning/tensorrt/10.x.x/installing-tensorrt/prerequisites.html)

```powershell
bakeoff\instanthmr\run.cmd --clip bakeoff\clips\c3_group.mp4 --out bakeoff\instanthmr\out\probe-tensorrt-medium --device tensorrt --max-frames 65
```

The probe selected TensorRT for the fit graph and CUDA for the MHR body graph. It created a 71,502,940-byte FP16 SM 12.0 engine in `models/trt_cache/instanthmr-medium-fit2` and completed all 65 frames. The 36 timed frames with exactly five detections averaged 98.70 ms. RF-DETR still ran in PyTorch on CUDA. The engine can be rebuilt automatically on a clean PC. Default Windows execution through `run.cmd` stays on the upstream CUDA provider unless `--device tensorrt` is passed.

`uv pip check --python bakeoff/instanthmr/.venv/Scripts/python.exe` checked 69 packages and reported all installed packages compatible.

## Bake-off runs

From the project root, the fit comparison ran `run.cmd --clip bakeoff/clips/c3_group.mp4 --out <folder> --max-frames 65 --fit <2 or 1>` with fit 2 followed by fit 1. Both used CUDA and RF-DETR medium. Fit 2 averaged 166.9 ms on five detections. Fit 1 averaged 1591.2 ms with 7906 MiB of total GPU use during heavy contention. A later recheck averaged 113.7 ms with fit 2 and 124.8 ms with fit 1. The detector alone exceeded the 23.98 or 30 fps frame budgets in the probes. The comparisons kept fit 2. These shared-load runs leave the relative cost of one crop and two crops unresolved.

```powershell
$candidate = 'bakeoff/instanthmr'
foreach ($device in 'cuda','tensorrt') {
    $root = if ($device -eq 'tensorrt') { "$candidate/out/tensorrt" } else { "$candidate/out" }
    foreach ($variant in 'medium','medium-commercial','nano','medium-filtered') {
        foreach ($clip in (Get-ChildItem bakeoff/clips -File -Filter '*.mp4' | Sort-Object Name)) {
            & "$candidate/run.cmd" --clip $clip.FullName --out "$root/$variant/$($clip.BaseName)" --variant $variant --device $device --fit 2
        }
    }
}
```

The runner limits detections to six, uses the source frame timestamp for One Euro, and sets one OpenCV thread. The harness sees frames in order and skips the first 20 for timings. The shared path records network 2D overlays. The optional `--project-3d` renders the 3D points with the returned camera translation and focal length for motion review.

For the filter still, repeated solo on CUDA with `--max-frames 230 --project-3d` once for `medium` and once for `medium-filtered`. Both completed all 230 frames. The standard overlays and pose timestamps remain available under `out/<variant>/<clip>` for CUDA and `out/tensorrt/<variant>/<clip>` for TensorRT.

```powershell
& bakeoff/common/.venv/Scripts/python.exe -u bakeoff/instanthmr/out/verify.py
```

The verification checked metrics, parsed and validated every JSONL pose, and decoded the overlays with portable ffprobe. CUDA and TensorRT each passed 16 runs and 5,184 frames. TensorRT produced cached SM 12.0 engines for medium (71,502,940 bytes), medium-commercial (71,724,964 bytes) and nano (45,848,308 bytes). Medium and medium-filtered use the same fit graph.
