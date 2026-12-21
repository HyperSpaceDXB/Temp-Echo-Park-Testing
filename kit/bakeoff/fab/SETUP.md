# Job 0003 | FAB | Windows native | 21 Dec 2026

Run PowerShell from D:\UE\EchoParkv2. Use this environment for every command below. The job prohibits Git writes. I used GitHub's source archive pinned to the commit below. It contains the working tree without Git metadata.

```powershell
$base='D:\UE\EchoParkv2\bakeoff'
$fab="$base\fab"
$repo="$fab\third_party\FAB"
$py="$fab\.venv\Scripts\python.exe"
$env:UV_CACHE_DIR="$base\_cache\uv"
$env:UV_PYTHON_INSTALL_DIR="$base\_cache\python"
$env:PIP_CACHE_DIR="$base\_cache\pip"
$env:HF_HOME="$base\_cache\hf"
$env:TORCH_HOME="$base\_cache\torch"
$env:HF_HUB_DISABLE_IMPLICIT_TOKEN="1"
$env:HF_TOKEN=$null
$env:PYTHONDONTWRITEBYTECODE="1"
$env:CUDA_CACHE_PATH="$base\_cache\fab_cuda"
$env:TORCHINDUCTOR_CACHE_DIR="$base\_cache\fab_inductor"
$env:TRITON_CACHE_DIR="$base\_cache\fab_triton"
$env:TEMP="$base\_cache\fab_temp"
$env:TMP=$env:TEMP
$sha="181e5bdc026cafa6144737a0a3984a13dfbb688f"
$env:FAB_HOME="$fab\models"
$env:FAB_WEIGHTS="$fab\models"
$env:PYTHONPATH="$repo"
New-Item -ItemType Directory -Force $env:TEMP,$repo,"$fab\models","$fab\out" | Out-Null
curl.exe -q -fsSL --retry 3 "https://codeload.github.com/noahcao/FAB/tar.gz/$sha" -o "$fab\third_party\fab.tar.gz"
tar.exe -xf "$fab\third_party\fab.tar.gz" -C $repo --strip-components=1
uv venv --python 3.12 "$fab\.venv"
uv pip install --python $py torch torchvision --index-url https://download.pytorch.org/whl/cu128
curl.exe -q -fsSL https://huggingface.co/noahcao/FAB/resolve/main/SHA256SUMS -o "$fab\models\SHA256SUMS"
Set-Location "$fab\models"
foreach ($line in (Get-Content SHA256SUMS | Sort-Object {if ($_ -match 'fab-h'){3} elseif($_ -match 'fab-l'){2}else{1}})) {
 $hash,$file=$line -split '\s+'
 if (!(Test-Path $file)) { curl.exe -q -fsSL --retry 3 --create-dirs "https://huggingface.co/noahcao/FAB/resolve/main/$file" -o "$file" }
 if ((Get-FileHash $file).Hash -ne $hash) {Write-Output "Failed $file"} else {Write-Output "Verified $file"}
}
Set-Location $base\..
& $py -c "import fab,os;print(fab.fetch_mhr_model(os.path.join(os.environ['FAB_HOME'],'sam-3d-body-dinov3','assets','mhr_model.pt')))"
```

FAB 1.0.0 from https://github.com/noahcao/FAB. Apache 2.0 with SAM and DINOv3 exceptions. The [weights](https://huggingface.co/noahcao/FAB) including detector, fitters and derived engines are for research and non-commercial use only. See WEIGHTS_LICENSE parts 1-5 including upstream SAM, DINOv3, YOLO and Embody 3D restrictions. No production use under those terms. The public Meta MHR v1.0.1 assets.zip worked through FAB's SHA-checked helper.

Anonymous request to facebook/sam-3d-body-dinov3/resolve/main/model_config.yaml returned 401. No account or licence click-through used. To run stock FAB, Hammad would need to accept Meta's SAM terms and obtain the config from Hugging Face. SMPL requires separate registration at smpl.is.tue.mpg.de and SMPL 1.1.0 for Python plus the other files in scripts/download_body_models.sh. Skipped registration and fit.

## Native setup

```powershell
uv pip install --python $py -r "$repo\requirements.txt" nvidia-ml-py
$src="$fab\models\unitree"
$uri="https://raw.githubusercontent.com/unitreerobotics/unitree_ros/157ff950351e5f535e03c5d85a16b7d594b3dbcc/robots/g1_description"
foreach ($ext in 'urdf','xml'){curl.exe -q -fsSL --create-dirs "$uri/g1_29dof.$ext" -o "$src\g1_29dof.$ext"; (Get-FileHash "$src\g1_29dof.$ext").Hash}
Copy-Item "$fab\local.yaml" "$fab\models\sam-3d-body-dinov3\model_config.yaml"
& $py -X utf8 -c "from scripts.build_g1 import build_urdf,frames,ET,Path; import os; b=Path(os.environ['FAB_HOME']); s=b/'unitree'; o=b/'g1'; o.mkdir(exist_ok=True); build_urdf(s,frames(ET.parse(s/'g1_29dof.xml').getroot()),o); f=o/'g1_29dof.urdf'; f.write_bytes(f.read_text().encode())"
(Get-FileHash "$fab\models\g1\g1_29dof.urdf").Hash
& "$fab\run.cmd" --variant fab-s --mode graph --clip "$base\clips\c1_solo.mp4" --out "$fab\out\probe" --max-frames 26
```

Used uv 0.13.9, CPython 3.12.16, torch 2.11.0+cu128, torchvision 0.26.0+cu128, timm 1.0.32, numpy 2.5.5, OpenCV headless 5.1.0.95, nvidia-ml-py 13.620.70, CUDA runtime 12.8, driver 591.91, capability 12.0. No system toolkit. FAB source is imported from PYTHONPATH. URDF source, XML and LF-normalized result match the three hashes in scripts/download_g1.sh. Only the URDF is needed for robot angle limits.

FABPredictor requires model_config.yaml even on S/L. local.yaml is a new inference configuration for this experiment, using the public FAB code, normalization in fab/model.py, decoder defaults, parameter shapes and key names in the public checkpoints. The gated file was never downloaded. Eight heads of width 64 are the public PromptableDecoder defaults. Exact equivalence to the author's settings cannot be verified. native.py avoids allocating and copying a discarded 840M teacher on S/L, shares one frozen MHR TorchScript module at load, then keeps the eager rig FAB uses. No changes in third_party/FAB.

The PyPI wheels-only probe could not resolve tensorrt-cu12-libs at the repository pin. NVIDIA's own index lists a native Windows wheel. I ran the export and build Python entry points directly because fab-build-trt wraps bash.

## Engine build and troubleshooting

```powershell
$wheel='tensorrt_cu12_libs-11.4.0.106-py3-none-win_amd64.whl'
curl.exe -q -fsSL --retry 2 "https://pypi.nvidia.com/tensorrt-cu12-libs/$wheel" -o "$fab\third_party\$wheel"
if ((Get-FileHash "$fab\third_party\$wheel").Hash -ne '5f04cc7c430aca714bc167827200a9ba87ea7e3977e09a19d2763cdc7fd00e05') {throw "bad TRT hash"}
uv pip install --python $py "$fab\third_party\$wheel" tensorrt-cu12-bindings==11.4.0.106 tensorrt-cu12==11.4.0.106 onnx==1.21.0 onnxscript==0.7.2 onnxruntime==1.30.0
```

The CPU ONNX Runtime package is sufficient for FAB's FP32 check. The exact Windows NVIDIA wheel and its published hash are above. Probing the installed builder's platform_has_fast_fp16 raised AttributeError in TensorRT 11.4. FAB's builder does not use this property. A missing Triton warning on importing torch's flop counter has no bearing on graph replay or TensorRT.

The default torch.onnx export was still matching patterns after 9 minutes. Inspected only this export process with project-local py-spy 0.4.4 (uv pip install --python $py py-spy). Two stack samples pointed to the expensive multi-output search in onnxscript/rewriter/_matcher.py. Stopped that one export. A diagnostic rerun with optimize=False passed FAB's FP32 checks but logged CastLike folding warnings. native.py now skips the sole multi-output rewrite rule SlicesSplit in the export process. The optimized S export passed in 80 seconds, with maximum 3D keypoint difference 2.94e-6 m on its check crop. No tolerances were changed. The export uses the repository's centre-box fallback on its demo image because Ultralytics is absent.

On the initial CUDA-first load, FAB-L hit heavy Windows GPU paging with other jobs active (45 group frames, 5515 ms/frame including a new graph at six people). Staging the predictor on CPU, dropping the unused hand branch and discarding the dense correction buffers after CSR conversion cut torch peak allocations from 2956 to 1678 MiB on that probe. Retest used the same 45 frames. Windows GPU Process Memory dedicated usage is sampled separately with PDH every 150 ms because torch cannot count TensorRT allocations. A 256 MiB test tensor registered 375.5 MiB including context. All measurements are indicative.

## Detector and repeatable engine commands

Run from the same PowerShell environment as above. These versions supplement the body export dependencies. Use the project's headless OpenCV as FAB recommends. A dry run of the full ModelOpt dependency resolver tried to replace CUDA torch with torch 2.16.0, so installed the small set of extras directly. ModelOpt and then lief were missing on the first attempts. Resolved an initial pulp 4.3.1 and setuptools 78.1.0 mismatch with the pins below. uv pip check only flags Ultralytics asking for opencv-python under its GUI package name. The headless cv2 module works here. No toolkit installation.

```powershell
$env:YOLO_CONFIG_DIR="$base\_cache\fab_yolo"
$env:MPLCONFIGDIR="$base\_cache\fab_mpl"
$env:CUPY_CACHE_DIR="$base\_cache\fab_cupy"
$env:YOLO_OFFLINE="True"
$env:YOLO_AUTOINSTALL="False"
uv pip install --python $py --no-deps ultralytics==8.4.211
uv pip install --python $py onnxslim==0.1.99 matplotlib polars psutil requests ultralytics-thop ultralytics-platform
uv pip install --python $py --no-deps nvidia-modelopt==0.48.0
uv pip install --python $py onnx-graphsurgeon==0.6.1 onnxconverter-common==1.16.0 polygraphy==0.53.6 ninja pulp==3.3.2 setuptools==80.9.0 pydantic regex rich
uv pip install --python $py lief==1.0.0 cppimport==26.4.17 mako==1.4.3 pybind11==3.1.0
uv pip install --python $py cupy-cuda12x==14.2.0
Set-Location $fab
& $py -X utf8 -u "$fab\native.py" detector --images "$repo\assets\demo"
```

The FP16 YOLO detector passed the upstream detector agreement check on both demo images. Body batch 1 exports were made before installing Ultralytics. The exporter will use the detector to select crops when it is available. Batch exports must pass their own FP32 comparison. This is the recipe for one model and batch size. Set $v and $n as needed. Run builds one at a time. The engine sidecars check the exact checkpoint path, length and modification time. Rebuild after changing GPU, weights or TensorRT. Keep the working files under models.

```powershell
$v='fab-s'
$n=1
$slug="nvidia-geforce-rtx-5060-laptop-gpu"
$body="$fab\models\export\$v-$n\body.onnx"
$engine="$fab\models\engines\$slug\$v\body-m1"
if($n -ne 1){$engine+="-b$n"}
$engine+=".engine"
if (!(Test-Path "$fab\models\export\$v-$n\agreement.json")){
 & $py -X utf8 -u "$fab\native.py" export --model $v --images "$repo\assets\demo" --batch $n --out "$body"
 if ($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
}
& $py -X utf8 -u "$fab\native.py" build --onnx "$body" --out "$engine" --prec bf16 --scope fullbb_all
```

I built six body engines. Approximate build times for batches 1, 2 and 5 were 219, 311 and 353 seconds for S and 292, 268 and 289 seconds for L. Allow extra time for ONNX export.

The first complete pass loaded all three body engines per process. On c1 FAB-L peaked at 4,584 MiB dedicated, with 8,082 MiB in use across the GPU. The mean was 415.0 ms/frame and p95 was 2,205.8 ms. ByCount in native.py now loads batch 1 first and adds batch 2 on seeing 2 to 4 boxes or batch 5 on seeing at least 5. The upstream dispatcher splits unmatched counts across available engines. On the repeat the same c1 pose file was produced with batches 1 and 2 resident, 2,898 MiB dedicated, 6,276 MiB across the GPU and 88.7 ms/frame (p95 110.5). Other GPU load also varied between runs. The first metrics and pose hashes are in out/pressure. The final runs use on-demand loading.

## Running

The tested engine set uses $v in 'fab-s','fab-l' and $n in 1,2,5. The body uses BF16 matrix operations and FP32 as specified by fullbb_all. The detector uses FP16 mixed precision. FABPredictor reports torch during its CPU construction. native.py then installs the verified GraphEngine and detector. Confirm the actual batch list and backend in metrics.json. A second TensorRT logger produces an upstream documented warning. The pose and detector use the GPU, including graph capture for new crop counts. The S and L defaults require the engine files. To run without the body engines pass --mode graph. Without detector.engine the code uses fab.yolo. Use --mode eager for plain PyTorch. FAB-H uses graph mode and the full teacher initialized once in BF16. Device memory use depends on the batch engines loaded. The local config and engines are for this comparison only.

```powershell
Set-Location $base
foreach ($v in 'fab-s','fab-l') {
    foreach ($clip in Get-ChildItem "$base\clips" -Filter *.mp4) {
        & ".\fab\run.cmd" --clip $clip.FullName --variant $v --out "$fab\out\$v\$($clip.BaseName)"
    }
    $env:PYTHONPATH="$repo;$base\common"
    & $py -X utf8 -u "$fab\scaling.py" $v trt
}
& "$fab\run.cmd" --variant fab-h --clip "$base\clips\c1_solo.mp4" --out "$fab\out\probe_h" --limit-people 1 --max-frames 24
& $py -X utf8 -u "$fab\sample.py"
& $py -X utf8 -u "$fab\contact_check.py"
```

scaling.py uses the first 120 frames of c3. It starts fresh, rotates the order of 1, 2 and 5 crops, synchronizes before and after each pass, and reuses detection time for all three. Only frames with five or more detections after frame 19 contribute. Each total is detection plus that pose pass, including CPU conversion, excluding tracking, drawing and I/O. See out/scaling/<variant>-trt/paired.json. Full clip runs use the shared harness timers including tracking and keep all detections. The NVML other-jobs flag counts other compute or graphics processes observed, conservatively true if querying fails.

H smoke test only, first detection on the solo clip. The stock body engine builder supports S/L only. No H contacts or visibility classifier. FAB-H ran for 24 frames on the first box, peaking at 2,678 MiB dedicated. With just four timed frames the 149.7 ms/frame mean is a smoke test only. The raw frame uses the PyTorch decoder and image detector with all available per-person fields, including the G1 head and optional contact features. The default TensorRT runs omit part maps, human joint rotations and optional intermediate features. The JSONL files before and after the memory change matched byte for byte on c1, c2 and c4 for each variant. On c3 the hashes changed. When there are seven boxes (two frames), available batches now give 5+1+1 instead of 5+2. Detection counts stayed the same. Raw PyTorch sample exports also varied at the file hash level. The measurements and pose checks use the final files.

contact_check.py uses FAB-L eager features from the tallest detection in each of the first 24 c1 frames. On CPU it recomputes features from the prefix only, passes the latest row and previous hidden state into the released ContactGRU and compares all 16 probabilities with a full forward pass after streaming. Maximum absolute difference was 5.96e-7. This check is outside the timings. fab/video.py uses a separate inference pass with a four-frame minimum. The measured paths use only the image head's planted heel and toe probabilities.
