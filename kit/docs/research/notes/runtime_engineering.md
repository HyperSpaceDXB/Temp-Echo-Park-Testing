# Runtime engineering for live pose and mesh-recovery inference on Windows 11 with RTX 50-series (as of 18 Dec 2026)

## Brief

Topic: how to run pose and mesh-recovery neural networks live on Windows 11 with NVIDIA RTX 50-series GPUs (RTX 5090 desktop, 32 GB; RTX 5060 Laptop, 8 GB), as of 18 December 2026. Model choice is covered by other researchers; this file covers how to run any such model fast and reliably.

Objective: an engineering brief on the inference stack, the camera pipeline and the process design for a tracker that serves 4 to 5 people at 30 to 60 fps with low latency, running next to Unreal Engine 5.9 on the same GPU. It ends with a recommended stack and a latency budget.

Fixed project constraints: ONE RGB webcam (1080p60 or 4K30), live only, 4 to 5 full bodies side by side 2.5 to 5 m from the camera, need arms, legs, torso, head direction and feet, pose only (no travel), occlusion bridged by prediction and interpolation, lighting fully controllable, closed green room, no licence limits (but record licence and cost), single criterion is best result.

Key questions covered below: (1) framework support for Blackwell on Windows and the fastest way to run ViT crops and detectors; (2) optimisation (FP16/INT8, torch.compile, TensorRT, CUDA graphs, GPU preprocessing); (3) sharing one GPU with Unreal; (4) webcam pipeline and cameras; (5) process design, transport and latency measurement; (6) production hardening; (7) recommended stack and latency budget.

Method notes: web research only. The web search budget ran out part way through, so some planned checks (DALI, UE-side contention measurements, 2026 webcam latency tests, other webcam models) were not done and are listed under Gaps. Nothing was downloaded or run. No page contained instructions addressed to an AI. Items marked [unverified] have no source I could read. Items under "Inferences" are my own reasoning or arithmetic, not sourced facts. Nothing here is measured on the target hardware.

---

## 1. Framework support for RTX 50-series (Blackwell) on Windows, December 2026

### Takeaway
Everything needed is in place: Blackwell consumer GPUs are compute capability 12.0 (sm_120), supported by CUDA 12.8 and later, by TensorRT 10.15 and 11.5 on Windows, by PyTorch 2.14 and by ONNX Runtime 1.31 (CUDA 13.0 builds). For ViT crops the fastest practical route is a TensorRT engine (classic TensorRT, or TensorRT for RTX) fed from a native C++ or thin Python process. PyTorch eager or the ONNX Runtime CUDA EP are fine for prototyping only.

### Cited Findings
- Blackwell consumer support began with CUDA 12.8 and TensorRT 10.8 in January 2025. NVIDIA said Windows PyTorch updates for Blackwell RTX had been merged and PyPI packages would follow. — [NVIDIA blog, 30 Jan 2025](https://developer.nvidia.com/blog/new-ai-sdks-and-tools-released-for-nvidia-blackwell-geforce-rtx-50-series-gpus/)
- A PyTorch maintainer stated that CUDA 13 is not required for full RTX 5090 support, because sm_120 was already supported in CUDA 12.8. — [pytorch/pytorch #159779](https://github.com/pytorch/pytorch/issues/159779)
- PyTorch 2.14.0 and TorchVision 0.29.0 were released on 2 Sep 2026; a 2.14.1 release thread also exists (date not read). — [PyTorch 2.14.0 GA](https://dev-discuss.pytorch.org/t/pytorch-2-14-0-general-availability/3431), [2.14.1 thread](https://dev-discuss.pytorch.org/t/pytorch-release-2-14-1/3444.md)
- PyTorch 2.13 (8 Jul 2026) keeps CUDA 13.0 as the default build and removed the CUDA 12.8 and 12.9 builds; the page does not discuss Windows or Blackwell. — [PyTorch 2.13 blog](https://pytorch.org/blog/pytorch-2-13-release/)
- PyTorch 2.12 introduced CUDA 13.2 and deprecated CUDA 12.8 (title of the release thread; body not read). — [dev-discuss 2.12 CUDA thread](https://dev-discuss.pytorch.org/t/introducing-cuda-13-2-and-deprecating-cuda-12-8-release-2-12/3337)
- For the earlier 2.10 release, Windows x86 wheel variants covered CUDA 12.8 and 13.0. Which CUDA builds the 2.14 Windows wheels use was not confirmed. — [PyTorch 2.10 wheel variants](https://dev-discuss.pytorch.org/t/wheel-variants-for-pytorch-release-2-10-published/3305)
- PyTorch 2.13 notes say Python 3.15 wheels are Linux only and torch.compile is not supported on 3.15. — [PyTorch 2.13 blog](https://pytorch.org/blog/pytorch-2-13-release/)
- TensorRT 10.15.1 support matrix: CUDA 13.1 update 1 on Windows x64 (and 12.6 update 3 listed for Windows x64), Windows 10 and 11, Blackwell compute capability 12.0 listed (example device RTX PRO 6000 Blackwell), Python wheels 3.8 to 3.13. — [TensorRT 10.15.1 support matrix](https://docs.nvidia.com/deeplearning/tensorrt/latest/getting-started/support-matrix-10/10.15.1.html)
- TensorRT 11.5.0 (page updated 18 Nov 2026) uses CUDA 13.5, is the last release that supports Windows 10, removed weak-typing and other deprecated APIs in 11.0, and deprecates Python 3.8 and 3.9 bindings (removal after March 2027). — [TensorRT 11.5.0 release notes](https://docs.nvidia.com/deeplearning/tensorrt/latest/getting-started/release-notes-11/11.5.0.html)
- TensorRT 11.5.0 known issues touching our hardware: on RTX 5090, FP8 attention output Q/DQ can give wrong results when key length changes (workaround: remove that Q/DQ); on RTX PRO 6000 Blackwell a strongly typed FP16 ViT-Base was about 6 to 7 percent slower in 11.3.0 than 11.2.1 because of tactic selection on MLP fc2 MatMul. — [TensorRT 11.5.0 release notes](https://docs.nvidia.com/deeplearning/tensorrt/latest/getting-started/release-notes-11/11.5.0.html)
- TensorRT 10.16.0 and 10.16.1 release notes exist, so the 10.x branch is still maintained alongside 11.x (contents not read). — [TensorRT 10.16.1 notes](https://docs.nvidia.com/deeplearning/tensorrt/10.x.x/getting-started/release-notes-10/10.16.1.html)
- TensorRT for RTX (TensorRT-RTX): a compact library (about 200 MB) with ahead-of-time plus just-in-time compilation on the end user's RTX PC, typically under 30 seconds in total, supporting Turing through Blackwell, Windows x64 with WDDM driver only (TCC unsupported). Version 1.8 is marked latest in the docs navigation; 1.7 notes were updated 15 Oct 2026. — [TRT-RTX architecture](https://docs.nvidia.com/deeplearning/tensorrt-rtx/1.4/architecture/architecture-overview.html), [TRT-RTX 1.6 notes](https://docs.nvidia.com/deeplearning/tensorrt-rtx/latest/getting-started/release-notes-1/1.6.html), [TRT-RTX 1.7 notes](https://docs.nvidia.com/deeplearning/tensorrt-rtx/latest/getting-started/release-notes-1/1.7.html)
- TRT-RTX 1.7 known issues: ONNX NonMaxSuppression, NonZero and Multinomial layers are unsupported; the default cudaMallocAsync allocator can fail in CUDA in Graphics (CiG) mode; the workaround, a cudaMalloc-backed IGpuAllocator, disables CUDA Graph support; engines are not forward compatible across runtime versions. — [TRT-RTX 1.7 notes](https://docs.nvidia.com/deeplearning/tensorrt-rtx/latest/getting-started/release-notes-1/1.7.html)
- TRT-RTX 1.7 added weight placeholders (lower build memory), weights offloading (unload an inactive engine's weights and restore later), and smaller FP8/INT8 weight-only convolution engines. — [TRT-RTX 1.7 notes](https://docs.nvidia.com/deeplearning/tensorrt-rtx/latest/getting-started/release-notes-1/1.7.html)
- ONNX Runtime: v1.31.1 is the latest release seen (patch, tagged "26 Oct", year not shown on page); v1.31.0 matched CUDA Plugin EP v0.3.0 and improved MXFP4 on Blackwell consumer GPUs; PyPI and NuGet GPU packages have been built with CUDA 13.0 since 1.27 (CUDA 12.8 packages also exist). — [ORT GitHub latest](https://www.github.com/microsoft/onnxruntime/releases/latest), [ORT 1.31.0 notes](https://newreleases.io/project/github/microsoft/onnxruntime/release/v1.31.0), [ORT CUDA EP docs](https://onnxruntime.ai/docs/execution-providers/CUDA-ExecutionProvider.html)
- The built-in ORT TensorRT RTX EP is deprecated in favour of the standalone plugin EP (ABI) package. The plugin package `onnxruntime-ep-nv-tensorrt-rtx-cu13` 0.5.1 (30 Nov 2026) has a win_amd64 wheel (about 105 MB), bundles the TensorRT-RTX runtime, needs an RTX Ampere or later GPU, a driver with CUDA 13 support and onnxruntime 1.24 or newer; a cu12 variant also exists. — [ORT TRT-RTX EP docs](https://onnxruntime.ai/docs/execution-providers/TensorRTRTX-ExecutionProvider.html), [PyPI cu13 package](https://pypi.org/project/onnxruntime-ep-nv-tensorrt-rtx-cu13/), [EP ABI resources](https://nvidia.github.io/TensorRT-RTX-EP-ABI/resources.html)
- ORT TRT-RTX EP options: CUDA graph on by default, runtime cache path for JIT kernels (off by default), dynamic shapes supported with min/opt/max profile options, multi-profile option. CUDA graph is a poor fit when shapes change often. — [ORT TRT-RTX EP docs](https://onnxruntime.ai/docs/execution-providers/TensorRTRTX-ExecutionProvider.html)
- Windows ML: the NVIDIA TensorRT RTX EP is downloadable on demand through ExecutionProviderCatalog (needs Windows 11 24H2 or later, RTX 30 series or newer, driver 32.0.15.5585 or newer); DirectML is listed as legacy. The new Windows ML capabilities were described as experimental/preview in Oct 2026. Microsoft also ships "Nvidia TensorRT-RTX Execution Provider update" KB packages (for example 2.2607.0.0 in July 2026), so the EP version can change through Windows Update (KB contents not read). — [Windows ML supported EPs](https://learn.microsoft.com/en-in/windows/ai/new-windows-ml/supported-execution-providers), [Windows ML Oct 2026 blog](https://devblogs.microsoft.com/foundry-on-windows/build-on-winml-oct-7-26/), [KB5121777](https://support.microsoft.com/en-us/servicing/os/windows/ai-components/2026/07/kb5121777-nvidia-tensorrt-rtx-execution-provider-update)
- Measured on an RTX 5090 at 1080p inside Unreal NNE (style-transfer post-process): DirectML enqueue 5.7 ms versus TensorRT for RTX 3.8 ms (about 1.5x). — [NVIDIA blog on UE NNE TensorRT for RTX](https://developer.nvidia.com/blog/speed-up-unreal-engine-nne-inference-with-nvidia-tensorrt-for-rtx-runtime/)
- ViT throughput reference (no 5090 number found): ViTPose at 256x192 on one A100, batch 64: B 944 fps, L 411 fps, H 241 fps; COCO val AP 75.8, 78.3, 79.1. — [ViTPose paper](https://arxiv.org/pdf/2212.04246)
- Lightweight reference: RTMPose-m 2.29 ms and RTMPose-l 3.46 ms at 256x192, batch 1, TensorRT FP16 on a GTX 1660 Ti; with an RTMDet-nano detector the full pipeline was 4.3 to 4.6 ms on that GPU. — [RTMPose paper](https://arxiv.org/pdf/2303.07399.pdf)
- NVIDIA's own FP16 "3D Body Pose" NIM benchmark: about 6 ms per body on B200, 9.4 ms per body on RTX PRO 6000 Blackwell at 1080p; with 8 bodies no listed GPU reached real time (best 20.9 fps on B200); throughput per stream falls roughly as 1/n streams. RTX 4090 and 5090 were not in the table. — [NVIDIA Maxine Body Pose performance](https://docs.nvidia.com/nim/maxine/body-pose/latest/performance-results.html)
- torch.compile on Windows with CUDA needs a Triton port. The triton-windows project (v3.8.0-windows.post29, Sep 2026) states Triton 3.8 is guaranteed with PyTorch 2.14 and 2.15 and fixed sm120/121 misaligned-address issues; it describes itself as a fork with fixes not yet merged in official Triton 3.8. The official PyTorch Windows Inductor tutorial only covers CPU and XPU. — [triton-windows releases](https://github.com/triton-lang/triton-windows/releases), [PyTorch Inductor Windows tutorial](https://docs.pytorch.org/tutorials/unstable/inductor_windows.html)

### Inferences
- Fastest practical ViT path: export to ONNX, build a TensorRT engine in FP16 with a dynamic batch profile (min 1, opt 5, max 8), run it from a C++ or thin Python process with CUDA graphs and GPU preprocessing. The two engine providers to A/B are classic TensorRT 10.15/10.16 (or 11.5) and TensorRT for RTX 1.8. I found no ViT benchmark comparing them on a 5090, so choose by measurement.
- TensorRT-RTX has one practical advantage for this project: JIT compilation on the target RTX GPU means the same ONNX and package run on the 5060 laptop and the 5090 without per-GPU engine builds. It has one practical drawback: NMS is not supported inside the graph, so detector post-processing (NMS) must be done outside the engine or by an NMS-free detector.
- ViTPose A100 numbers (about 1 ms per crop for B, 2.4 ms for L at batch 64) suggest that a batch of 5 crops on a 5090 will take roughly 3 to 6 ms for a ViT-B class model and 8 to 15 ms for ViT-L class, once small-batch inefficiency is included. This is an estimate, not a measurement.
- Choose Python 3.12 (or 3.13) for any Python component: TensorRT wheels cover 3.8 to 3.13, the ORT EP package classifiers list up to 3.12, and PyTorch 3.15 wheels are Linux only.
- Treat TensorRT 11.x as new: weak typing was removed, so FP16 must be expressed in a strongly typed way, and there is an open FP16 ViT performance regression report and an RTX 5090 FP8 attention bug. Prefer 10.15/10.16 as primary unless 11.5 is measurably faster.
- NVIDIA's own 3D body NIM numbers are a warning: heavy mesh-recovery networks do not scale to 5 bodies at 30 fps on one GPU shared with a renderer unless they are batched and run in FP16 TensorRT.

### Gaps
- No measured TensorRT or ONNX numbers for ViT-based pose or mesh models on an RTX 5090 or 5060 Laptop were found.
- I could not confirm which CUDA versions the PyTorch 2.14 Windows wheels use, or any 2.14-specific Windows Blackwell issues.
- The TensorRT 11.5 support matrix page failed to load, so Windows and Blackwell support for 11.5 is inferred from the 10.15.1 matrix and the 11.5 release notes (which mention RTX 5090 issues, so it is supported in practice).
- ONNX Runtime 1.31 release year is inferred from context (2026), not shown on the page.
- Whether the Unreal NNE TensorRT for RTX plugin works with UE 5.9 is unknown; the blog covers UE 5.7 and needs a source build.

---

## 2. Optimisation: FP16, INT8, torch.compile, TensorRT builds, CUDA graphs, GPU preprocessing

### Takeaway
FP16 TensorRT with a dynamic-batch profile, CUDA graphs and GPU-side preprocessing is the baseline. INT8 and FP8 are optional extras with known 2026 bugs and need calibration against pose accuracy. Preprocessing libraries that are Linux only (CV-CUDA) are not usable natively; write the crop and resize step as a small CUDA kernel or use NPP/TensorRT-friendly ops.

### Cited Findings
- TRT-RTX: CUDA graphs are built in and on by default through ORT; hangs with concurrent contexts on one GPU were fixed by serialising graph capture (1.6); custom cudaMalloc allocators disable CUDA graphs. — [TRT-RTX 1.6 notes](https://docs.nvidia.com/deeplearning/tensorrt-rtx/latest/getting-started/release-notes-1/1.6.html), [ORT TRT-RTX EP docs](https://onnxruntime.ai/docs/execution-providers/TensorRTRTX-ExecutionProvider.html)
- ORT CUDA EP CUDA graph (preview) needs: no control flow, all nodes on CUDA EP, fixed shapes and addresses, IOBinding, no multithreaded Run(), slow first Run(). It also exposes `user_compute_stream`, `gpu_mem_limit`, and `prefer_nhwc`. — [ORT CUDA EP docs](https://onnxruntime.ai/docs/execution-providers/CUDA-ExecutionProvider.html)
- TRT-RTX dynamic shapes use min, opt and max profile options; multi-profile is available; a runtime cache (enabled by default in 1.8, per the architecture page) cuts JIT overhead on later loads; caches over about 100 MB may add serialisation overhead. — [ORT TRT-RTX EP docs](https://onnxruntime.ai/docs/execution-providers/TensorRTRTX-ExecutionProvider.html), [TRT-RTX architecture](https://docs.nvidia.com/deeplearning/tensorrt-rtx/1.4/architecture/architecture-overview.html), [TRT-RTX 1.7 notes](https://docs.nvidia.com/deeplearning/tensorrt-rtx/latest/getting-started/release-notes-1/1.7.html)
- TensorRT 11.5 notes list hardware compatibility mode (`kAMPERE_PLUS`), which lets one engine run on several Ampere-or-later GPUs. — [TensorRT 11.5.0 notes](https://docs.nvidia.com/deeplearning/tensorrt/latest/getting-started/release-notes-11/11.5.0.html)
- nvJPEG: backends include HYBRID (CPU Huffman), GPU_HYBRID, and HARDWARE (GPU hardware decoder, listed for Ampere A100/A30, Hopper, Ada and Blackwell on Windows and Linux; baseline single-scan JPEGs only). Output formats include planar/interleaved RGB and NV12 or YUY2 for matching chroma. GPU_HYBRID batched decode is used for batch sizes above 50, so it will not help for single webcam frames. The docs do not mention webcam MJPG quirks (such as missing Huffman tables). — [nvJPEG docs 13.0.2](https://docs.nvidia.com/cuda/archive/13.0.2/nvjpeg/index.html.md)
- CV-CUDA (Apache-2.0) offers 30+ GPU pre/post operators (resize, crop, normalise, reformat) with zero-copy interfaces to PyTorch, but the project states Linux only (native Windows unsupported, WSL2 only). — [NVIDIA CV-CUDA blog](https://developer.nvidia.com/blog/increasing-throughput-and-reducing-costs-for-computer-vision-with-cv-cuda-2/), [CV-CUDA GitHub](https://github.com/CVCUDA/CV-CUDA)
- TRT-RTX 1.7 limitations: timing cache is deprecated; engines are not forward compatible; Turing needs separate builds. Weight-only INT8/FP8 convolution engines are smaller. — [TRT-RTX 1.7 notes](https://docs.nvidia.com/deeplearning/tensorrt-rtx/latest/getting-started/release-notes-1/1.7.html)
- torch.compile with CUDA on Windows works through the triton-windows fork. — [triton-windows](https://github.com/triton-lang/triton-windows/releases)
- Microsoft's Windows ML team credits CUDA graphs among its llama.cpp optimisations (shows graphs are a standard latency tool on Windows). — [Windows ML Oct 2026 blog](https://devblogs.microsoft.com/foundry-on-windows/build-on-winml-oct-7-26/)

### Inferences
- Recommended build: ONNX with fixed crop size per model (for example 256x192 or 384x288), dynamic batch 1 to 8, FP16. If CUDA graphs are used, capture one graph per batch size actually used (1 to 5 people), or always pad to 5 or 8 crops (simpler; wastes a little GPU time). Padding to a fixed batch also keeps CUDA graphs valid.
- Do crop, affine warp, normalisation and layout conversion in one custom CUDA kernel (or in the ONNX graph's front end), reading the camera frame uploaded once. Use pinned host memory and one async upload on a dedicated stream. Never copy crops back to the CPU. Return only keypoints or joint rotations (tiny tensors).
- Use the GPU hardware JPEG decoder only if MJPG is needed; at 1080p60 over USB 3 it is better to take uncompressed YUY2/NV12 and skip decoding (see section 4).
- torch.compile is not needed in the production path if TensorRT is used; keep it only as a fallback for models that fail to export (custom ops).
- INT8: only worth it if FP16 is too slow. Heatmap and regression pose heads lose accuracy under naive INT8; if tried, calibrate on dance footage and compare joint error before accepting.
- DALI was not checked (fetch was rate limited); I believe it is Linux focused [unverified].

### Gaps
- No sourced figures for the accuracy cost of INT8 or FP8 on ViT pose models.
- No sourced Windows support statement for NVIDIA DALI.
- No confirmation that nvJPEG hardware decode accepts typical webcam MJPG frames.

---

## 3. Sharing one GPU with Unreal Engine (DX12)

### Takeaway
Windows time-slices the GPU between processes, and NVIDIA's recommended mechanism to run CUDA and DX12 work in parallel (CUDA in Graphics with driver priorities) is an in-process feature of NVIDIA's NVIGI SDK, not something a separate Python process gets. For a separate tracker process, the practical levers are a fixed inference rate, small batched kernels, an Unreal frame cap and measuring frame times with and without the tracker. Running inference inside Unreal via NNE gives better scheduling control but costs integration work.

### Cited Findings
- NVIGI runs inference and graphics in parallel using D3D async compute for D3D plugins and CUDA in Graphics (CiG) for CUDA plugins, with a driver interface for relative priority. CUDA with D3D12 is "optimised" from driver 575.00; CUDA requires hardware GPU scheduling, on by default in Windows 11. — [NVIGI GPU Scheduling for AI](https://docs.nvidia.com/nvigi-sdk/1.6.0/docs/nvigi_core/docs/GpuSchedulingForAI.html)
- NVIGI scheduling modes: prioritise graphics (maximise FPS), prioritise compute (minimise inference latency), balance (default); these are hints to the scheduling hardware and results vary. Modes can change at runtime. — [NVIGI GPU Scheduling for AI](https://docs.nvidia.com/nvigi-sdk/1.6.0/docs/nvigi_core/docs/GpuSchedulingForAI.html)
- CiG limitations: CiG contexts do not work with compute-only CUDA contexts (avoid multiple CUDA contexts); CUDA virtual memory and cudaMallocAsync are unsupported. GPU timestamps overstate AI cost when graphics runs in parallel; benchmark total frame time with the feature toggled. No measured numbers are given. — [NVIGI GPU Scheduling for AI](https://docs.nvidia.com/nvigi-sdk/1.6.0/docs/nvigi_core/docs/GpuSchedulingForAI.html)
- Unreal NNE plugin NNERuntimeTRT (TensorRT for RTX): inference can run synchronously from the CPU, or asynchronously through the Render Dependency Graph aligned with frame rendering (recommended for post-processing). Tiling a model over a frame spawns many inference tasks and causes frequent CUDA/graphics context switches; resize the input instead. It was demonstrated on UE 5.7 and needs an engine source build. — [NVIDIA blog on UE NNE TensorRT for RTX](https://developer.nvidia.com/blog/speed-up-unreal-engine-nne-inference-with-nvidia-tensorrt-for-rtx-runtime/)
- Hardware-accelerated GPU scheduling moves scheduling work to a GPU-side processor, lowering scheduling overhead and the latency for work to reach the GPU (no figures given). — [Microsoft DirectX blog on HAGS](https://devblogs.microsoft.com/directx/hardware-accelerated-gpu-scheduling/)
- WDDM guarantees preemption requests reach the GPU before a timeout (TDR) fires; long-running packets that cannot be preempted can delay high-priority work and eventually trigger TDR resets. — [Microsoft GPU preemption doc](https://learn.microsoft.com/en-gb/windows-hardware/drivers/display/gpu-preemption)
- A recent NVIDIA forum question describes out-of-memory faults and stutter when TensorRT/CUDA inference and heavy rendering share a GPU; it has no replies, so it gives no guidance. — [NVIDIA forum](https://forums.developer.nvidia.com/t/best-practices-for-balancing-local-vram-allocation-between-ai-inference-and-heavy-rendering/385767)
- TRT-RTX 1.7 weight offloading and weight-stripped engines reduce VRAM held by inactive engines. — [TRT-RTX 1.7 notes](https://docs.nvidia.com/deeplearning/tensorrt-rtx/latest/getting-started/release-notes-1/1.7.html)

### Inferences
- A separate CUDA process and the Unreal DX12 renderer will be time-sliced by the WDDM scheduler, with HAGS on. I found no source that measures the frame-pacing effect of this on an RTX 5090, so the effect must be measured. The NVIGI priority controls apply to NVIGI plugins in the game's own process, so they are not available to an external tracker unless the tracker is run through NVIGI or inside UE.
- Mitigations in order of effort: (1) cap Unreal at the display rate (for example t.MaxFPS 60) so the GPU has idle gaps; (2) run inference at a fixed rate (30 Hz) and let Unreal extrapolate; (3) keep each inference launch short and bounded (batch of 5 crops, CUDA graph) so that no long kernel blocks graphics; (4) pin the tracker's CPU threads to cores separate from the Unreal game and render threads and raise their priority; (5) if frame pacing still suffers, move inference into Unreal through NNE with RDG scheduling, or into an NVIGI-style CiG integration.
- Measure with Unreal Insights and a frame-time capture tool (PresentMon, Nsight Systems or GPUView) with the tracker on and off; the NVIGI page itself warns that GPU timers mislead and total frame time should be compared. Tool names here are my suggestion [unverified].
- VRAM planning (assumptions, not sourced): on the 32 GB 5090, Unreal at 4K with a rich venue scene probably needs 10 to 20 GB; the tracker (engines, activations, pinned buffers) should stay under 3 to 4 GB, so there is ample room for ViT-L/H class models. On the 8 GB 5060 Laptop, the same scene at reduced quality plus a ViT-B class model fits, but ViT-L/H class models need engine offloading, smaller crops or lower Unreal quality. Weight sizes in FP16 are about 2 bytes per parameter (for example ViT-B about 86M parameters, so about 0.2 GB; ViT-L about 0.6 GB; ViT-H about 1.3 GB; parameter counts from memory [unverified]).
- If CiG or NNE is used, avoid multiple CUDA contexts in the same process: NVIGI warns against it.

### Gaps
- No published measurements of Unreal frame pacing against a concurrent TensorRT process on RTX 50-series.
- No sourced Unreal 5.9 VRAM figures; no NVIDIA doc on setting a cross-process GPU priority for an external CUDA process on Windows (I found none).
- HAGS anecdotal freeze reports exist in a Microsoft blog comment thread (not verified, not relied on).

---

## 4. Webcam pipeline on Windows: capture APIs, formats, exposure, flicker, resolution, camera choices

### Takeaway
Use a USB 3 camera with uncompressed 1080p60 output and fixed manual exposure; skip MJPG decoding when possible. For the most predictable result, a global-shutter machine-vision USB3 camera (Basler ace 2 or FLIR/Teledyne Blackfly S class) beats any consumer webcam on exposure control, timestamps and rolling-shutter skew, at the cost of buying a lens and using a vendor SDK. Keep the lights flicker-free and the shutter short.

### Cited Findings
- OpenCV Windows backends: DSHOW defaults to uncompressed YUY2 and can hit USB bandwidth limits with several cameras, setting FOURCC to MJPG on DSHOW reduces bandwidth; MSMF may choose a compressed format. — [OpenCV forum thread](https://forum.opencv.org/t/the-msmf-backend-is-slow-to-acquire-the-initial-frame/24121)
- OpenCV MSMF can be very slow to open (about 2.9 s default, 5.7 s after setting width and height, versus about 1.0 to 1.4 s for DSHOW in one report). The OpenCV docs say MSMF tries hardware-accelerated transforms, and setting OPENCV_VIDEOIO_MSMF_ENABLE_HW_TRANSFORMS=0 can shorten initialisation. CAP_PROP_EXPOSURE and CAP_PROP_GAIN are documented only as "only for cameras that support", with no value scales. — [OpenCV forum thread](https://forum.opencv.org/t/the-msmf-backend-is-slow-to-acquire-the-initial-frame/24121), [OpenCV videoio flags](https://docs.opencv.org/4.x/d4/d15/group__videoio__flags__base.html)
- Media Foundation Source Reader can load decoders and do YUV to RGB conversion, but Microsoft says these conversions are not recommended for real-time rendering and the Source Reader does not manage timing. — [Microsoft Source Reader doc](https://learn.microsoft.com/en-us/windows/win32/medfound/source-reader)
- Independent latency example: a generic USB webcam at 30 fps measured 32 to 51.5 ms (average 41 ms) camera-to-host-timestamp on Linux with a QR-code-on-monitor method, with a 240 fps phone used to validate the display. Real-time kernel and CPU-direct USB ports made no significant difference. — [Measuring Camera Latency journal, Feb 2026](https://comicfans.github.io/2026/02/09/journal-on-camera-latency-measure.html)
- Elgato Facecam MK.2: Sony STARVIS 1/2.5" sensor, fixed focus f/2.4 lens, up to 84 degree field of view (Tom's Hardware quotes 82 degrees in text), 1080p at 60 or 30 fps uncompressed (needs USB 3.0 Type-C; USB 2.0 falls back to MJPEG), 720p and 540p up to 120 fps in the review, manual shutter speed and ISO through Camera Hub with settings saved to onboard memory, price $109.99 on the vendor site ($149.99 MSRP at launch). Review notes auto-exposure skews underexposed. Latency and flicker handling are not covered in the review. — [Tom's Hardware review](https://www.tomshardware.com/peripherals/webcams/elgato-facecam-mk2-review), [Elgato product page](https://www.elgato.com/us/en/p/facecam-mk2)
- Other consumer webcams (PC Gamer buying guide): Emeet Pixy (4K30 or 1080p60, 79 degree diagonal FOV, $90), Elgato Facecam Neo (1080p60, 77 degrees, $40), Yololiv Yolocam S3 (4K, 1080p60 only, 82 degrees, $200). The page gives no latency or manual exposure details. — [PC Gamer best webcams](https://www.pcgamer.com/best-webcams/)
- Machine-vision reference: Basler ace 2 a2a1920-160ucBAS, Sony IMX392, 1920x1200, 160 fps, global shutter, 3.45 micron pixels, 1/2.3 inch sensor (6.6 x 4.1 mm), USB 3.0 Micro-B, $505 at Edmund Optics (lens not listed with it). — [Edmund Optics](https://www.edmundoptics.com/p/basler-ace2-a2a1920-160ucbas-color-usb3-basic-camera/44060/)
- Teledyne FLIR Blackfly S USB3 family: 64 variants, about 0.4 to 24.5 MP, about 15 to 522 fps, $361 to $3,269, C or CS mount; the page gives no latency, timestamp or trigger details. — [Teledyne Blackfly S USB3](https://teledynevisionsolutions.com/products/blackfly-s-usb3)
- Flicker: with 50 Hz mains use 1/50 or 1/100 s shutter, with 60 Hz use 1/60 or 1/120 s. LED lights flicker at hundreds to thousands of hertz, so the mains-synchronous trick does not apply and the shutter speed must be tuned by eye until banding disappears. — [Sony support article on flicker](https://www.sony.co.in/electronics/support/articles/00122281)

### Inferences (arithmetic and reasoning, not sourced)
- USB bandwidth: 1080p60 YUY2 is 1920 x 1080 x 2 bytes x 60 = about 249 MB/s (about 2 Gbit/s), which fits USB 3 (5 Gbit/s). 4K30 YUY2 is about 498 MB/s (about 4 Gbit/s), too close to USB 3.0's practical limit, so 4K30 normally means compressed MJPG or NV12 and a decode step plus extra latency. For this project, 1080p60 uncompressed is the simplest low-latency mode; use 4K only if crops at 1080p are demonstrably too small.
- Pixels per person: five people side by side across about 5 m of width at about 3.5 m distance need a horizontal field of view of about 2 x atan(2.5/3.5), roughly 70 degrees, and about 90 degrees at 2.5 m. A person 1.8 m tall in a view about 3.4 m tall (82 degree horizontal, 16:9) fills about half the frame height, so about 570 px at 1080p and about 1150 px at 4K. Pose crops of 256x192 to 384x288 are already well covered by 1080p; 4K helps little for body pose but may help feet and head direction.
- A consumer webcam with 80 to 85 degree horizontal field of view covers five people at 3.5 m but not at 2.5 m; the project should fix the camera distance (about 3.5 to 4 m) and mark the boxes accordingly. Wide lenses give edge distortion; calibrate or undistort.
- A 1/2.3" machine-vision sensor (6.6 mm wide) needs a C-mount lens of about 3.8 mm for 82 degrees and about 3.3 mm for 90 degrees (f = 3.3 mm / tan(half-angle)). Check for a low-distortion lens.
- Exposure for dance: to freeze limbs use about 1/250 to 1/500 s with higher gain and strong light. This needs flicker-free lighting (DC or very high-frequency drivers); with ordinary LED panels the 1/100 s fallback (10 ms) will blur fast arms and legs. UAE mains is 50 Hz [unverified, general knowledge].
- Lock exposure, gain, white balance and focus manually; disable auto frame-rate drop (many webcams lower fps in low light), HDR, face tracking and digital noise reduction (temporal noise reduction can add frames of delay). Store settings in the camera where possible (Elgato does).
- Capture API: prefer native Media Foundation (asynchronous source reader, hardware transforms disabled if the format is uncompressed) or a vendor SDK; OpenCV is fine for prototyping with an explicit FOURCC and a one-frame buffer. I found no sourced head-to-head latency of MSMF versus DSHOW.
- A dedicated USB 3 controller port for the camera (not shared with other devices) avoids bandwidth contention.
- Machine-vision cameras give hardware timestamps, hardware trigger and raw Bayer output that can be debayered on the GPU; their USB3 cables have length limits, so keep the PC near the camera [unverified].

### Gaps
- No independent 2026 webcam latency tests were found; no data on Insta360, Obsbot, Logitech Brio or Razer models (search budget exhausted). The camera list above is therefore thin.
- No source for sensor readout times, so the rolling-shutter skew is not quantified.
- Facecam MK.2's lowest manual shutter time and whether the 84 degree figure is horizontal or diagonal are not confirmed.
- No sourced UVC exposure-unit behaviour in OpenCV on Windows (units differ by backend and camera); test on the actual camera.
- The project owner said camera specs are coming; none were available.

---

## 5. Process design: separate process versus in-engine, language, transport, timestamps, measurement

### Takeaway
Keep the tracker in a separate process (isolation, restart without restarting Unreal, free choice of Python or C++) and send small pose packets to a custom Unreal Live Link source or plugin, using shared memory or UDP loopback. Use one machine clock for all timestamps, and measure camera-to-screen latency with a high-speed phone camera.

### Cited Findings
- Live Link has two integration paths: a plugin Live Link source (ULiveLinkSourceFactory and ILiveLinkSource) for your own protocol, or a Message Bus endpoint sending UpdateSubject (skeleton hierarchy) and UpdateSubjectFrame (transforms and curves with time) to the built-in Message Bus Source. — [Epic: Live Link plugin development](https://dev.epicgames.com/documentation/unreal-engine/live-link-plugin-development-in-unreal-engine)
- The built-in Message Bus Source uses UDP Messaging by default, uses the first network adapter it finds (set a Unicast Endpoint on multi-adapter machines), and in packaged games UDP Messaging is off unless started with `-messaging` (shipping builds unsupported). — [Epic: Live Link in Unreal Engine](https://dev.epicgames.com/documentation/unreal-engine/live-link-in-unreal-engine)
- Live Link evaluation modes: Engine Time (smooth, buffered with a user delay), Latest (no interpolation or time sync), Timecode (needs a timecode provider); settings include Engine Time Offset and Max Frames Buffered. — [Epic: Live Link in Unreal Engine](https://dev.epicgames.com/documentation/unreal-engine/live-link-in-unreal-engine)
- Unreal NNE can run models in-process (CPU-synchronous or RDG-asynchronous) via the TensorRT for RTX runtime plugin. — [NVIDIA blog on UE NNE](https://developer.nvidia.com/blog/speed-up-unreal-engine-nne-inference-with-nvidia-tensorrt-for-rtx-runtime/)
- The latency measurement method used in a 2026 write-up: draw QR-coded timestamps on a monitor, film it with the camera under test, and validate with a 240 fps phone; decouple the timestamp from the camera because a camera-tied timestamp only measures one frame interval. — [Measuring Camera Latency journal](https://comicfans.github.io/2026/02/09/journal-on-camera-latency-measure.html)

### Inferences
- Separate process is the right default: a tracker crash or a driver hiccup does not take down the show; Python or C++ can be swapped; the project can compare three solutions behind one packet format.
- Language: a Python process (PyTorch/TensorRT Python bindings) is fine if the hot loop does only async GPU calls and the GIL is not contended; C++ (TensorRT C++ API plus Media Foundation or vendor SDK) removes jitter and packaging weight. Reasonable plan: develop in Python, move the capture and inference loop to C++ if jitter appears. Use separate threads for capture, inference and publishing, with a "latest frame wins" queue of length 1 (dropping stale frames reduces latency).
- Transport: pose for 5 people x about 30 joints x quaternion (4 floats) is under 3 KB, so one UDP datagram on loopback or a named shared-memory ring buffer is enough. Shared memory with a sequence number is the lowest latency (microseconds) but needs a custom Unreal plugin; UDP to Live Link Message Bus is the cheapest to build but the packaged-build restriction above applies, so for the venue's packaged build a custom Live Link source or a small plugin reading shared memory or a UDP socket is safer. OSC and ZeroMQ add little here [unverified]. Set Live Link to Latest (or a very small buffer) to avoid adding delay, and do smoothing and prediction in the tracker.
- Clock: tracker and Unreal run on one PC, so use QueryPerformanceCounter-based timestamps in both and no clock sync is needed. Stamp each packet with camera capture time (Media Foundation sample time or the SDK hardware timestamp, converted to QPC), inference-done time, and send time, so each stage's latency can be logged continuously.
- End-to-end test: have a person wave a hand or use a visible LED, film the guest and the screen together with a 240 fps phone, and count frames between the physical motion and the dancer's motion. Repeat for 100 events and report median and 95th percentile. Also log per-stage timestamps from the tracker.
- No sourced typical end-to-end budgets for comparable webcam-to-avatar systems were found; the budget in section 7 is built bottom-up.

### Gaps
- No source for latency budgets reported by similar systems (VTuber, mocap or AR mirror installations).
- No measurement of Live Link or custom-source latency inside UE 5.9; Epic's page does not state which thread evaluates Live Link.
- No source comparing shared memory, UDP, ZeroMQ and OSC performance for this use.

---

## 6. Production hardening on a venue PC

### Takeaway
Do not freeze PyTorch into one exe. Ship a pinned, locked environment (uv or a pre-built venv) or an ONNX/TensorRT-only runtime, run it under a supervisor that restarts on crash or camera loss, pin the GPU driver, and block surprise updates, including Windows Update delivery of GPU components.

### Cited Findings
- Bundling PyTorch typically adds hundreds of MB and full bundles can exceed 1 GB; the guide recommends exporting to ONNX and shipping ONNX Runtime where possible. PyInstaller has the largest hook ecosystem; Nuitka compiles to C (10 to 40 percent faster in some apps per that page); PyInstaller bundles trigger antivirus and SmartScreen warnings, and signing is not automatic. — [pydevtools: shipping Python apps](https://pydevtools.com/handbook/explanation/how-do-i-ship-a-python-application-to-end-users/)
- uv can pick the right PyTorch wheel variant for the hardware (PyTorch wheel variants). — [PyTorch 2.10 wheel variants](https://dev-discuss.pytorch.org/t/wheel-variants-for-pytorch-release-2-10-published/3305)
- Driver and OS prerequisites found: CUDA with D3D12 optimised from driver 575; CV-CUDA states driver r580+ for CUDA 13; Windows ML TRT-RTX EP needs driver 32.0.15.5585 or newer and Windows 11 24H2 or later; TRT-RTX supports WDDM only. — [NVIGI doc](https://docs.nvidia.com/nvigi-sdk/1.6.0/docs/nvigi_core/docs/GpuSchedulingForAI.html), [CV-CUDA GitHub](https://github.com/CVCUDA/CV-CUDA), [Windows ML EPs](https://learn.microsoft.com/en-in/windows/ai/new-windows-ml/supported-execution-providers), [TRT-RTX 1.6 notes](https://docs.nvidia.com/deeplearning/tensorrt-rtx/latest/getting-started/release-notes-1/1.6.html)
- Engines are tied to the runtime version (TRT-RTX engines not forward compatible; TensorRT hardware-compatibility mode exists), so engine caches must be rebuilt after any runtime or driver change. — [TRT-RTX 1.7 notes](https://docs.nvidia.com/deeplearning/tensorrt-rtx/latest/getting-started/release-notes-1/1.7.html), [TensorRT 11.5 notes](https://docs.nvidia.com/deeplearning/tensorrt/latest/getting-started/release-notes-11/11.5.0.html)
- Windows can deliver NVIDIA TensorRT-RTX EP updates as KB packages (several in 2026), so the Windows ML path can change under you. — [KB5103216](https://support.microsoft.com/en-us/servicing/os/windows/ai-components/2026/06/kb5103216-nvidia-tensorrt-rtx-execution-provider-update-version-2-2606-3-0), [KB5121777](https://support.microsoft.com/en-us/servicing/os/windows/ai-components/2026/07/kb5121777-nvidia-tensorrt-rtx-execution-provider-update)

### Inferences
- Packaging choice: for a single dedicated PC, a pinned uv-managed virtual environment (lockfile, Python 3.12) copied or synced onto the PC is simpler and more debuggable than PyInstaller; no antivirus or signing issues. If a frozen build is wanted, prefer shipping an ONNX plus TensorRT-only runtime (C++ or a small Python app) over a full PyTorch bundle. Embedded Python and conda-pack were not covered by the source I read.
- Auto-start and watchdog (suggestions, not sourced): start the tracker with a Windows Task Scheduler task at logon or as a service via a wrapper such as NSSM; the tracker publishes a heartbeat (sequence number and timestamp in each packet); a small supervisor restarts it if the heartbeat stalls and Unreal shows a "tracker lost" state (dancers hold last pose, then relax). Camera reconnect: detect no frame for 500 ms, close and reopen the device, re-apply manual exposure settings, rewarm the engine, and keep a log with rotation.
- Driver pinning: choose one NVIDIA driver (a branch that supports CUDA 13 and CiG, 580 or later), install it by hand, record the version, and block Windows Update from replacing it. Pin TensorRT, CUDA and ORT versions in a lockfile; cache engines per (GPU, driver, TensorRT version) and prebuild on the venue PC during setup, not at show start. Turn off sleep, Windows notifications and automatic updates on the venue PC.
- Keep a one-command known-good restore image of the PC.

### Gaps
- No source read on embedded Python, conda-pack, NSSM or Task Scheduler behaviour.
- No source on blocking driver replacement through Windows Update.

---

## 7. Recommended stack and latency budget

### Takeaway
Run a separate native tracker process: a single capture thread (uncompressed 1080p60 from a USB 3 camera, manual exposure), GPU preprocessing with a custom CUDA kernel, a TensorRT FP16 engine for a detector (or tracker-prior crops) and a batch-5 ViT-class pose or mesh engine with CUDA graphs, a small predictive filter, and a UDP or shared-memory feed into a custom Unreal Live Link source. Expect roughly 90 to 130 ms camera-to-pixel, of which the neural network is a small share.

### Cited Findings (items the recommendation rests on)
- TensorRT 10.15.1 Windows plus Blackwell support matrix and CUDA 13.1: [TensorRT 10.15.1 support matrix](https://docs.nvidia.com/deeplearning/tensorrt/latest/getting-started/support-matrix-10/10.15.1.html)
- TensorRT-RTX with ORT plugin package, Windows wheel, JIT portable across RTX GPUs: [PyPI plugin](https://pypi.org/project/onnxruntime-ep-nv-tensorrt-rtx-cu13/), [TRT-RTX architecture](https://docs.nvidia.com/deeplearning/tensorrt-rtx/1.4/architecture/architecture-overview.html)
- Throughput references: ViTPose [paper](https://arxiv.org/pdf/2212.04246), RTMPose [paper](https://arxiv.org/pdf/2303.07399.pdf), NVIDIA 3D body NIM [table](https://docs.nvidia.com/nim/maxine/body-pose/latest/performance-results.html)
- GPU scheduling guidance: [NVIGI](https://docs.nvidia.com/nvigi-sdk/1.6.0/docs/nvigi_core/docs/GpuSchedulingForAI.html), [Epic Live Link](https://dev.epicgames.com/documentation/unreal-engine/live-link-in-unreal-engine)
- Webcam latency reference of 26 to 51 ms at 30 fps: [journal](https://comicfans.github.io/2026/02/09/journal-on-camera-latency-measure.html)
- Licences and costs (from sources read): ONNX Runtime and PyTorch are open source; CV-CUDA is Apache-2.0 (Linux only) [CV-CUDA GitHub](https://github.com/CVCUDA/CV-CUDA); camera prices: Facecam MK.2 $109.99 [Elgato](https://www.elgato.com/us/en/p/facecam-mk2), Basler a2a1920-160uc $505 [Edmund Optics](https://www.edmundoptics.com/p/basler-ace2-a2a1920-160ucbas-color-usb3-basic-camera/44060/), Blackfly S $361 to $3,269 [Teledyne](https://teledynevisionsolutions.com/products/blackfly-s-usb3).

### Recommended stack (my synthesis)
1. Camera: 1080p60 uncompressed on a dedicated USB 3 port, manual shutter (target 1/250 to 1/500 s with flicker-free lights, fallback 1/100 s), fixed gain and white balance, fixed focus, lens about 80 to 90 degrees horizontal. Candidate A (low cost, quick): Elgato Facecam MK.2 class webcam. Candidate B (reference, best control): Basler ace 2 a2a1920-160uc or Blackfly S class global-shutter USB3 camera with a 3.3 to 4 mm C-mount lens.
2. Capture: Media Foundation (async) or vendor SDK, latest-frame-wins queue of 1, hardware timestamp converted to QPC.
3. Inference runtime: TensorRT FP16 engines, dynamic batch 1 to 8 (or padded fixed batch of 5) with CUDA graphs, one CUDA context, pinned memory, custom CUDA preprocessing kernel, no CPU round trips. A/B classic TensorRT 10.16 (or 11.5) versus TensorRT for RTX 1.8 through the ORT plugin EP, on both the 5060 and the 5090. ONNX Runtime CUDA EP and PyTorch 2.14 (CUDA 13.0, Python 3.12) as fallbacks and for export.
4. Detection: run a light detector (RTMDet-nano class, about 1 to 2 ms) every few frames, and track crops from the previous pose in between; avoid NMS inside TRT-RTX graphs.
5. Process and transport: tracker in its own process; pose packets by shared memory or UDP loopback to a custom Live Link source in a packaged Unreal build; Live Link in Latest mode; prediction and occlusion bridging in the tracker.
6. GPU sharing: UE capped at display rate, tracker at a fixed 30 or 60 Hz, tuned by measuring frame times with and without the tracker; fall back to in-engine NNE only if pacing fails.
7. Hardening: pinned uv environment (Python 3.12) or C++ runtime, supervisor with heartbeat, camera reconnect, pinned driver (580 or later), engine cache per GPU and driver, rotating logs.

### Latency budget (typical, ms; bottom-up estimates, NOT measured; targets for the head-to-head test)
| Stage | Typical | Basis |
|---|---|---|
| Exposure (mid-point at 1/250 s) | 2 | shutter 4 ms, arithmetic |
| Sensor readout and ISP | 8 to 16 | rolling shutter at 60 fps [unverified] |
| USB transfer, driver, wait for frame | 5 to 15 | within the 26 to 51 ms whole-chain webcam figure at 30 fps ([journal](https://comicfans.github.io/2026/02/09/journal-on-camera-latency-measure.html)) |
| Host upload and GPU preprocessing | 1 to 2 | 3 MB frame upload, one kernel [unverified] |
| Detector (when run) | 1 to 3 | RTMPose pipeline 4.3 ms on a GTX 1660 Ti includes detector ([RTMPose](https://arxiv.org/pdf/2303.07399.pdf)) |
| Pose or mesh network, batch 5 | 4 to 15 | ViT-B to ViT-L class, scaled from [ViTPose](https://arxiv.org/pdf/2212.04246); mesh models may be higher |
| Contention with Unreal rendering | 0 to 8 | unmeasured assumption |
| Filter, prediction, packet | 1 | assumption |
| Transport to Unreal | under 1 | same-PC loopback [unverified] |
| Wait for next Unreal tick (average half frame at 60 Hz) | 8 | arithmetic |
| Animation and render pipeline (1 to 2 frames) | 17 to 33 | assumption [unverified] |
| Display or projector scan-out | 10 to 30 | projector lag unknown [unverified] |
| Total | about 60 to 135, planning figure 100 | |

At 60 fps the GPU frame budget is 16.7 ms: the network share (4 to 15 ms) is large next to the Unreal frame, so if the Unreal scene costs more than about 10 ms, run inference at 30 Hz and extrapolate in the tracker.

### Inferences
- The largest controllable items are camera exposure and transfer, the Unreal render pipeline depth, and the display, not the neural network. Reducing Unreal's render-ahead and using a low-latency display or projector mode may save more than faster inference.
- Hit 30 Hz first, then 60; predictive filtering (extrapolating 1 to 2 frames) can hide 30 to 40 ms of the chain from the guest at the cost of overshoot on sudden stops.

### Gaps
- Every number in the budget table other than the cited references is an estimate and must be replaced with measurements from the three implemented solutions.
- Licences: CUDA, TensorRT and TensorRT-RTX are free NVIDIA downloads, but I did not read their licence terms or any commercial redistribution process [unverified]; verify with NVIDIA before shipping. Camera vendor commercial terms (Basler Pylon, Teledyne Spinnaker SDK licences) were not read.
