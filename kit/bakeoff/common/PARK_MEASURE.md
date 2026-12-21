# Park p08 | Measure one tracker at a time

Run PowerShell at the kit root on Windows. No Git or fixed drive is needed. Under `bakeoff`, check for four MP4s in `clips`, `results\anchors` and `results\final\comparison.json`. Job p01 supplies `_tools\ffmpeg\bin\ffmpeg.exe`. Stills use OpenCV directly. Maxine shares the common Python.

```powershell
$b = (Resolve-Path .\bakeoff).Path
$c = "$b\common"
$py = "$c\.venv\Scripts\python.exe"
$env:UV_CACHE_DIR = "$b\_cache\uv"
$env:UV_PYTHON_INSTALL_DIR = "$b\_cache\python"
$env:PIP_CACHE_DIR = "$b\_cache\pip"
$env:HF_HOME = "$b\_cache\hf"
$env:TORCH_HOME = "$b\_cache\torch"
if (!(Test-Path $py)) {
    .\tools\bin\uv.exe venv --python 3.12 "$c\.venv"
    .\tools\bin\uv.exe pip install --python $py numpy==2.5.5 opencv-python==5.1.0.95 nvidia-ml-py==13.620.70
}
nvidia-smi
& $py "$c\park_measure.py" --ready
& $py "$c\park_measure.py" A
& $py "$c\park_measure.py" A --single
& $py "$c\park_compare.py"
# Write the first bakeoff\results\RESULTS_PARK.md before continuing.
& $py "$c\park_measure.py" B C
& $py "$c\park_compare.py"
& $py "$c\park_grids.py"
```

**Laptop time.** Job 0009's retained `run.json` seconds, excluding repeats and waits, total A 37m46s (21m57s for the five park setups without BPE), B 4m49s (FAB rotations and contact), C 3m05s (group detection every tenth frame) and D 11m35s (extras). Job 0017 measured A `--single` in 4m27s. For a solo check when the detector sees the mural use `& $py "$c\park_measure.py" S` (tallest box, 2m00s). With spare time run `& $py "$c\park_measure.py" D` (reuses GEM-X single). Repeat comparison and grids after additions.

**Resume.** Only candidates with `PARK_READY.txt` run. Maxine defaults to legacy34. Append `--candidate instanthmr` to A for one tracker or `--label medium --clip c2_duo` for one run. Valid runs are skipped. Check the last `run.json` entry for GPU load, outside Python and failures after one retry. The runner waits for Python GPU users and the MONO lock. After a 45-minute lock timeout resume when clear. For first-use downloads follow the candidate setup, clearing `HF_HUB_OFFLINE` only in the setup process. Some launchers force offline mode. Retry the failed label offline.

**Group batching.** Compare each A label with its `-single` control on `c3_group` at five detections. GEM-X uses `gemx-body` and `gemx-body-single`. For fab-s and fab-l the control uses `FAB_ENGINES` with only the detector and batch-one engine. Verify the same detector and batches including 5 versus only 1 in `runtime`. InstantHMR medium fits each person separately (`--fit 2` means two crops per person), then batches body decoding. RTMW3D-X runs one crop per call. Both need new code or exports for batched pose.

**Report.** Under `bakeoff\results\final_park`, the warmed `metrics.json` means for `timing_ms` buckets `total_per_frame`, `pose_per_person` and `detect_per_frame` map to `frame_ms`, `pose_ms` and `detector_ms` in `comparison_park.json` under `variants[label][clip]`. Legacy includes detection in pose. Use `exact_count_frame_ms.mean` (check `n`) for 1/2/5 and batch tests, whole-group `fps`, `p95_ms`, `delay_frames`, `gpu_peak_mib`, `output` and the `-d10` row's `versus_every_frame`. Report `presence.dropout` and `alignment.{sam,rtmw}.mean` as percentages, `presence.missing` and `presence.false_person_frames` as counts, and `jitter.mean` with its unit. Check `laptop_vs_park[label][clip].flags` against the thresholds in `method`.
