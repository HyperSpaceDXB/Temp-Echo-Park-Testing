# Job 0006 | Multi-HMR 2.b | 21 Dec 2026

PowerShell, from the Echo Park project. Source trees are GitHub archives pinned to the SHA of each main branch. This avoids Git writes. Read both projects' installation notes before use. Only the Multi-HMR 2.b weights are needed. They include the DINOv3 backbone, so its architecture loads locally with pretrained=False. No account or form.

```powershell
$base='D:\UE\EchoParkv2\bakeoff'
$m="$base\multihmr2"
$repo="$m\third_party\multi-hmr2"
$py="$m\.venv\Scripts\python.exe"
$env:UV_CACHE_DIR="$base\_cache\uv"
$env:UV_PYTHON_INSTALL_DIR="$base\_cache\python"
$env:PIP_CACHE_DIR="$base\_cache\pip"
$env:HF_HOME="$base\_cache\hf"
$env:TORCH_HOME="$base\_cache\torch"
$env:HF_HUB_DISABLE_IMPLICIT_TOKEN="1"
$env:HF_TOKEN=$null
$env:PYTHONDONTWRITEBYTECODE="1"
$env:CUDA_CACHE_PATH="$base\_cache\mh2_cuda"
$env:TORCHINDUCTOR_CACHE_DIR="$base\_cache\mh2_inductor"
$env:TRITON_CACHE_DIR="$base\_cache\mh2_triton"
$env:TEMP="$base\_cache\mh2_temp"
$env:TMP=$env:TEMP
$env:XDG_CACHE_HOME="$m\models"
$env:PYTHONUTF8="1"
$sha="f066532d096034700e5ba8b7b1ca655729d3ea6e"
Set-Location $m
$env:ANNY_ROOT_DIR="$m\models\anny"
$env:ANNY_CACHE_DIR="$m\models\anny_cache"
$env:WARP_CACHE_PATH="$base\_cache\mh2_warp"
$env:TRITON_HOME="$base\_cache\mh2_triton"
New-Item -ItemType Directory -Force $env:TEMP,$repo,"$m\models","$m\out" | Out-Null
curl.exe -q -fsSL --retry 3 "https://codeload.github.com/naver/multi-hmr2/tar.gz/$sha" -o third_party\source.tar.gz
tar.exe -xf third_party\source.tar.gz -C $repo --strip-components=1
uv venv --python 3.12 .venv
uv pip install --python $py torch torchvision --index-url https://download.pytorch.org/whl/cu128
uv pip install --python $py -e $repo opencv-python-headless nvidia-ml-py
curl.exe -q -fsSL --retry 3 https://download.europe.naverlabs.com/ComputerVision/MultiHMR/multihmr2.pt -o models\multihmr2.pt
Get-FileHash models\multihmr2.pt | Format-List
New-Item -ItemType Directory -Force $env:ANNY_ROOT_DIR | Out-Null
Copy-Item -Recurse .venv\Lib\site-packages\anny\data $env:ANNY_ROOT_DIR
$dino="6876159a11b4df116f30f667f8c9888617df0751"
New-Item -ItemType Directory -Force third_party\dinov3 | Out-Null
curl.exe -q -fsSL --retry 3 "https://codeload.github.com/facebookresearch/dinov3/tar.gz/$dino" -o third_party\dino.tar.gz
tar.exe -xf third_party\dino.tar.gz -C third_party\dinov3 --strip-components=1
```

NAVER's Non-Commercial License covers the source and checkpoint. Exact text in [LICENSE.txt](https://github.com/naver/multi-hmr2/blob/f066532d096034700e5ba8b7b1ca655729d3ea6e/LICENSE.txt) and additional dataset and component terms in [NOTICE.txt](https://github.com/naver/multi-hmr2/blob/f066532d096034700e5ba8b7b1ca655729d3ea6e/NOTICE.txt), both under `third_party/multi-hmr2`. Anny 0.6.0 is Apache 2.0 (`.venv/Lib/site-packages/anny-0.6.0.dist-info/licenses/LICENSE`). Its wheel includes MakeHuman assets. Copy these into models/anny and keep generated blend shapes under models/anny_cache. DINOv3 code has its own `third_party/dinov3/LICENSE.md`.

## Windows details

Run the two additional installs in the same shell before starting run.cmd.

```powershell
uv pip install --python $py "triton-windows>=3.6,<3.7"
uv pip install --python $py pywin32
.\run.cmd --clip ..\clips\c1_solo.mp4 --out out\mhmr2\c1_solo --raw ..\results\samples\multihmr2_raw_frame.json
foreach ($v in 'mhmr2','mhmr2-512','mhmr2-compiled') {
    foreach ($clip in Get-ChildItem ..\clips\*.mp4 | Sort-Object Name) {
        $out="out\$v\$($clip.BaseName)"
        if (Test-Path "$out\metrics.json") {continue}
        Write-Output "$(Get-Date -Format T) $out"
        .\run.cmd --clip $clip.FullName --out $out --variant $v
        if ($LASTEXITCODE) {throw "Failed $out"}
    }
}
```

Python 3.12.16, torch 2.11.0+cu128 (CUDA 12.8), torchvision 0.26.0+cu128, NumPy 2.5.5, roma 1.8.1, Warp 1.20.1, OpenCV headless 5.1.0.95, pywin32 312, nvidia-ml-py 13.620.70, triton-windows 3.6.0.post26. RTX 5060 Laptop sm_120, driver 591.91. No TensorRT or ONNX Runtime. No system CUDA install. The file multihmr2.pt was 1,613,132,154 bytes, SHA256 FD2D9AB7010A5F590A3DB2480F5F476FD3EC6AFBBDE80BABBEC0D821BA9763D6.

- Upstream uses wget and remote torch.hub. Pre-fetch with curl and point only the hub architecture lookup at the pinned DINOv3 tree. No gated DINO weights. The optional rendering import warns that rendering packages are missing. Use the common overlay. No Linux OpenGL dependency.
- First Anny construction took about two minutes for the large cache. Keep models/anny_cache. A new PC must rebuild it. The Windows Python distribution here includes headers and import libraries.
- Initial checkpoint read raised UnpicklingError on argparse.Namespace. torch.serialization.get_unsafe_globals_in_checkpoint listed only that standard class. Allowed it just for the restricted weights_only=True CPU load. Zero missing or extra keys.
- The script uses the native array preprocessor and loaded DETR model directly. It keeps the full Anny topology, 0.4 confidence and 0.25 m pelvis NMS. It skips the export helper's extra body model and per-frame CUDA cache flush. FP16 autocast follows the release. The 512 run changes ImagePreproc and tracking normalization to 512. The learned location convention and checkpoint grid remain intact.
- The harness averages one total measurement per warmed frame. With no independent detector, that same time divided among the people supplies the amortized pose bucket. It includes the CPU tracker and joint mapping. Windows process counters sample every 200 ms and NVML every 20 ms. CUDA allocator peaks are separate.


## Compilation and timing checks

Installed triton-windows locally. A torch.compile CUDA cosine check returned [1.5403, 1.5403] on two ones. The real test compiles the encoder and the inner HPH decoder as in upstream api.py. Inductor warned "Not enough SMs to use max_autotune_gemm mode". The first 768 x 432 call took 55.59 s including compilation. No eager fallback. Keep the project-local Triton and Inductor caches.

Initial setup of the measurement helpers hit two issues. The InstantHMR comparison lacked a named pelvis, so the inspection used the hip midpoint for those records. A preliminary output check ran while a clip was still rendering and could not find its metrics.json. Run the final check only after the batch has closed its files.

The separate speed check below alternates the three clips and variants on the same model. It rotates the order by one slot each frame, uses a separate tracker per clip and variant, synchronizes through the harness timer and drops the first 20 frames of each stream. Each inference sees one current frame. The CSV under out contains timing and counts for this check only. The full clip outputs and their memory figures come from run.cmd above.


```powershell
& $py -u compare.py 288 mhmr2 mhmr2-512 mhmr2-compiled
Set-Location $base
.\multihmr2\run.cmd --clip clips\c2_duo.mp4 --out multihmr2\out\probe --max-frames 1
```

The last command checks the default variant and --max-frames from the parent folder. A one-frame run has no timed frames. The other full runs used all frames. For the speed check, the CSV column gpu_mb is device-wide MiB sampled before each round of nine inferences. The lower-use subset selects the same rounds with less than 4096 MiB for all variants. Every round had at least one other compute process. No test here establishes isolated GPU throughput.

[Timing summary](../results/multihmr2_timing.csv) combines that check's warmed frames 20 through 287 with the full per-clip harness runs (columns starting full_run). Hard was only in the full runs. exact_count_frames selects frames where detection count equalled the clip's known dancer count. There can still be false positives. ms_per_detection is summed time divided by total detections. The process peak column uses Windows dedicated memory. All times are ms. For the four stills use overlay frames solo 0, group 98, hard 229 and hard 231, all at default settings.

