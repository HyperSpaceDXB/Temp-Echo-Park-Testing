# Maxine on Windows, jobs 0008 and 0008b, 21 Dec 2026

Run from D:\UE\EchoParkv2 in PowerShell after job 0002. The shared interpreter is CPython 3.12.16. The RTX 5060 Laptop reports 12.0, driver 591.91. [Windows requirements](https://docs.nvidia.com/maxine/ar/1.2.1/WindowsARSDK/Windows.html) list 570.65 or later for x64. Visual Studio 2022 Community includes CMake 3.31.6-msvc6. No system install or change to PATH.

## Downloads

Read NVIDIA's [install guide](https://docs.nvidia.com/maxine/ar/latest/WindowsARSDK/InstalltheARSDK.html) and [feature guide](https://docs.nvidia.com/maxine/ar/latest/API/Architecture/using-ar-features.html). Use an existing authorised NGC_CLI_API_KEY in the process environment. Never put its value in a command. The downloader follows the bundled features/install_feature.ps1 package selection and layout, with immediate stop on HTTP errors and SHA-256 verification. Signed links stay in memory. A single command repeats the core and feature downloads.

```powershell
& bakeoff/common/.venv/Scripts/python.exe -B bakeoff/maxine/fetch.py
```

Core resource nvidia/maxine/ar_sdk_core 1.2.1.0_windows. Models and libraries from the [NGC Maxine collection](https://catalog.ngc.nvidia.com/orgs/nvidia/teams/maxine/collections/maxine_ar_sdk). The installer maps GPU 120 to sm100 on Windows. Body Detection and 3D Body Pose Estimation use 1.2.1.0. The newest compatible legacy Body Pose Estimation is 1.2.0.1. The original separate feature pass ran from the candidate directory, nesting the relative destination. The downloader now resolves third_party from its own location.

The source references are [BodyPose3DApp and legacy BodyTrackApp](https://github.com/NVIDIA-Maxine/AR-SDK-Samples/tree/b29540afd1a28ec6e375022fa5a30a756b1393a5/apps) under MIT. Retrieved the relevant files directly into third_party/samples. No bundled video or Git LFS needed for our clips. The upstream README suggests installing AI agent skills. Those instructions were ignored.

## Licence inspection

The SDK includes NVIDIA-Software-License-Agreement-2025.05.05.pdf and product-specific-terms-for-nvidia-ai-products-2025.05.05.pdf. The 3D feature also includes NVIDIA-Models-Community-License-2025-04-15.pdf. Body Detection includes NVIDIA-Open-Model-License-Agreements-24-10-2025.pdf and LICENSE-Apache2.0.pdf. No account creation or click-through appeared in the download. Check agreement before use.

For local text extraction only, from bakeoff/maxine with the five cache variables from bakeoff/README.md and TEMP and TMP set to third_party/tmp under this directory:

```powershell
uv pip install --python ../common/.venv/Scripts/python.exe --target third_party/pdf pypdf==7.4.2
```

pypdf reported incorrect object offsets in some PDFs and still extracted the licence text.

The two pose features carry the same Community Model License. The three feature archives match all 22 extracted files. After the initial separate download, I moved the feature folders, archives and 13 model files into the corrected third_party tree. The CUDA 12 and TensorRT 10 DLLs are bundled. No torch, ONNX Runtime or C++ sample build is needed by this Python ctypes port. CUDA and temporary caches for run.cmd are local.

## Runner status

Job 0008 stopped before loading the SDK. Hammad accepted NVIDIA's Software License Agreement on 21 Dec at 12:06 for this laptop test only. Job 0008b used the existing files without downloading anything. All 499 core and 22 feature files matched the size and CRC from their ZIP entries. The 12 engine packages still total 4,018,027,072 bytes and soma_0_0_1.glb is present. Bundled cudaRuntimeGetVersion returned 12080 (12.8) and getInferLibVersion returned 100900 (TensorRT 10.9.0).

```powershell
& bakeoff/maxine/run.cmd --help
foreach ($variant in 'bpe-contact','bpe-nocontact','legacy34') {
  & bakeoff/maxine/run.cmd --clip bakeoff/clips/c2_duo.mp4 --max-frames 90 --variant $variant --out "bakeoff/maxine/out/test/$variant"
  if ($LASTEXITCODE) { throw "Failed $variant" }
}
foreach ($variant in 'bpe-contact','bpe-nocontact','legacy34') {
  foreach ($clip in Get-ChildItem bakeoff/clips -Filter *.mp4) {
    & bakeoff/maxine/run.cmd --clip $clip.FullName --variant $variant --out "bakeoff/maxine/out/$variant/$($clip.BaseName)"
    if ($LASTEXITCODE) { throw "Failed $variant $clip" }
  }
}
```

## Job 0008b runtime checks

Both SOMA smoke tests gave two bodies on all 90 frames but zero live results. Flush returned all 90. The short run's delay field is a lower bound. Use full clips for latency. The GPU was heavily shared. The first contact smoke run took 2.30 seconds per frame at p95. NVML returned N/A for process memory under WDDM. The runner now samples Windows GPU Process Memory dedicated usage by PID about every 100 ms in the harness memory thread. Total memory is still sampled via NVML every 20 ms. The PID appears in nvidia-smi --query-compute-apps=pid,used_memory --format=csv. Inference uses a CUDA image and stream, with synchronization before timing, after detection and after pose.

Legacy initially failed harness validation with "Missing or invalid track". Both dancers got ID 0 in frame 0 with Temporal=0 and ProbationAge=10. Changed to Temporal=1 and ProbationAge=0 with TrackPeople=1. The same test then gave distinct IDs and all 90 frames. Mode 1 is full-body performance mode with batch size 8, built-in detection and no joint-angle postprocessing. Legacy 3D is in millimetres, with the same axis signs as SOMA. The original conversion would have inverted Y and Z. At the sample focal length of 800.79041 px, projecting the raw duo joints at frame 0 reproduced the legacy pixel coordinates to within 0.001 px.

For SOMA, the arm pivot maps to shoulder, forearm to elbow, hand to wrist, leg to hip, shin to knee, foot to ankle and ToeEnd approximates big toe. Neck1 and Head map to neck and head. Legacy uses nose as a head proxy. The 110-entry public SOMA template first failed the 78-entry rig check. Removing the 32 twist entries gave the same 77 public parent indices as the bundled GLB and SDK appendix.

The first contact solo run failed in NvAR_Run and then NvAR_CudaStreamDestroy with NvCV status -1700 (CUDA illegal address). Windows logged nvlddmkm event 153 at 12:33:32. The GPU was heavily shared. No cause established and no out-of-memory code returned. Waited over a minute, ran legacy, then retried in a fresh process at 12:35:25. It completed. No driver, editor or system setting changes.

## Timing and delay probes

The normal runs time synchronized input calls after the first 20. For legacy, detection is included in pose. For SOMA, upload is included in detection. The pose mean per person divides batch time by people sent, weighted by count. For exact headcounts, select rows of ready.json trace after the first 20 where people equals the requested count and average detect_ms + pose_ms. Whole-clip metrics include false detections. The last calls after end of input are timed separately. ready.json also records the sorted input IDs and boxes and the number matched exactly on output, including the drain. The SDK exposes Ready, without a source index. Pair it with the oldest pending frame as in BodyPose3DApp and cross-check against those boxes.

The early shared runs of contact solo and duo averaged 613.78 and 235.08 ms/frame. Legacy averaged 13.15, 12.83, 12.89 and 9.71 ms/frame. These six runs are under out/shared-first. Repeated them at a lower starting GPU load for the final outputs. All final runs started around 616 MiB. Another job started during legacy hard. The timings are indicative until job 0009.

| Variant | All solo | All duo | All group | All hard | Exact 1/2/5 samples after warm-up | Group process / GPU peak MiB |
|---|---:|---:|---:|---:|---|---|
| bpe-contact | 145.70 | 173.02 | 469.58 | 172.52 | 145 / 340 / 89 | 4640 / 5255 |
| bpe-nocontact | 145.36 | 173.23 | 462.09 | 172.00 | 145 / 340 / 89 | 4634 / 5249 |
| legacy34 | 8.64 | 8.73 | 8.84 | 9.83 | 268 / 340 / 256 | 804 / 1419 |

Means in ms/frame. The SOMA detector attached a second ID to the solo mural in 123 frames and a sixth to the group mural in 179 frames. On five-box frames detection averaged 22.92 ms with contact and 22.54 ms without. Five-box total p95 was 429.2 / 416.7 / 14.7 ms respectively. Both SOMA and legacy use native IDs. For group wrists and ankles the p95 magnitude of the second difference in pelvis-relative position was 59 / 59 / 179 mm, a motion and jitter proxy.

Run these separate probes from the project root. They skip overlays, file writes during inference and the final drain. The paced test puts frames into a FIFO at source rate. Only the next frame goes to inference. Fast reads the next frame as soon as the previous call completes. probe.json records arrival, start of processing and the actual pose call time separately, plus wall time from the corresponding pose input to Ready. No frames are dropped.

```powershell
foreach ($mode in 'paced','fast') {
  foreach ($v in 'bpe-contact','bpe-nocontact','legacy34') {
    & bakeoff/maxine/run.cmd --clip bakeoff/clips/c2_duo.mp4 --out "bakeoff/maxine/out/delay/$mode/$v" --variant $v --probe $mode --max-frames 360
    if ($LASTEXITCODE) { throw "Failed $v $mode" }
  }
}
```

| Duo mode | SDK fps | First input to output index | Last input to output index | First age ms | Median age ms |
|---|---:|---|---|---:|---:|
| Paced contact | 5.68 | 119 to 0 | 359 to 240 | 21309 | 21013 |
| Paced no contact | 5.66 | 119 to 0 | 359 to 240 | 21475 | 21059 |
| Paced legacy | 30.00 | 0 to 0 | 359 to 359 | 569 | 7.65 |
| Fast contact | 5.52 | 119 to 0 | 359 to 240 | 22123 | 21688 |
| Fast no contact | 5.62 | 119 to 0 | 359 to 240 | 21396 | 21312 |
| Fast legacy | 76.37 | 0 to 0 | 359 to 359 | 460 | 7.34 |

The paced source delivered 30 fps. The last frame waited 51.2 / 51.5 seconds in the input queue for SOMA. Ages above start at the pose call and exclude that queue. The separate marker test below measures the frame gap when the SDK itself can accept the full input rate. It passes every image with one recorded box and a new ID about once a second, empty box lists otherwise. It measures scheduling only. With the same track every fourth frame the SDK managed about 12.77 fps, with fresh IDs every fourth frame 29.04 / 30.00 fps. The gap stayed 119.

```powershell
foreach ($v in 'bpe-contact','bpe-nocontact') {
  foreach ($c in 'c2_duo','c1_solo') {
    $stride = if ($c -eq 'c2_duo') { 30 } else { 24 }
    & bakeoff/maxine/run.cmd --clip "bakeoff/clips/$c.mp4" --variant $v --out "bakeoff/maxine/out/delay/markers/$v/$c" --probe paced --sparse-boxes "bakeoff/maxine/out/bpe-contact/$c/ready.json" --isolated --stride $stride
  }
}
```

Duo marker calls averaged 29.999 fps for both settings. All 241 live results matched per run. Markers for frames 0, 30 through 240 appeared on calls indexed 119, 149 through 359. Median result ages were 3966.8 and 3966.7 ms.

The extra solo marker source ran at 23.975 fps, with heavy GPU contention. The SDK accepted only 4.17 / 1.96 fps. All 169 live results per setting still lagged by 119 frames. The 4963 ms figure at 24000/1001 fps is a conversion of the frame gap. Only the 30 fps marker test achieved the clip rate at the SDK.

For the stills use frames 110 (group) and 228 (hard) of the contact overlays. The foot panels show frame 90 of the duo, with raw camera depth from frames 70 through 90. legs.npy rows are frame, ID and the camera XYZ of joints 67 through 76 in order. For ID 1, take the last column (right ToeEnd Z), subtract the frame 70 value and multiply by 1000 for mm. The plain overlay shows only 2D. For a motion check on the group, measure frame-to-frame Euclidean displacements of pelvis-relative wrists and ankles on native tracks 1 through 5. Large steps can include real motion.

## Verbatim Community Model License, page 1, section 1.2

> Except as described in Section 1.3 below, if you receive access to NVIDIA Models for download, subject to the terms of this Agreement, NVIDIA grants you a limited, non-exclusive, revocable, non-transferable, non-sublicensable (except as expressly permitted in this Agreement), license to: (a) install, use and reproduce NVIDIA Models, (b) create Derivative Models (as defined below), and (c) distribute NVIDIA Models and Derivative Models with a copy of this Agreement, except that to exercise these grants in production you must use an NVIDIA Inference Microservice runtime (NVIDIA NIM) available through an NVIDIA AI Enterprise subscription, unless: (i) an NVIDIA Model is designated by NVIDIA for use with NVIDIA RTX or GeForce RTX GPUs if such NVIDIA Model or Derivative Model of such NVIDIA Model is: (a) used on a PC or workstation with NVIDIA RTX or GeForce RTX GPUs and (b) not used in a commercial kiosk, server or similar system used to service multiple users, or (ii) an NVIDIA Model is listed at https://docs.nvidia.com/models-ACE.pdf if such NVIDIA Model or Derivative Model of such NVIDIA Model is: (a) used locally on an end user device, (b) not used in a commercial kiosk, server or similar system used to service multiple users and (c) integrated with an application.
