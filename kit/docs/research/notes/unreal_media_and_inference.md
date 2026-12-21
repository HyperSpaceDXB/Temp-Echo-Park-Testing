# Unreal Engine 5.9 media and inference for a live webcam attraction (as of 18 December 2026)

## Brief

Topic: the media and inference side of Unreal Engine 5.9 for Echo Park, a live webcam dance attraction at House of Hype (Dubai Mall). Virtual dancers copy 4 to 5 guests live from ONE RGB webcam (assume 1080p60 MJPG or 4K30). The production PC has one RTX 5090 (32 GB) shared by Unreal and the tracker. The dev laptop has an RTX 5060 Laptop (8 GB). Windows 11. No licence limits, but licence and cost must be recorded.

Objective: a sourced engineering brief that answers four things. (1) Who should own the webcam, Unreal or a tracker process, and how frames are shared with low latency. (2) How to key a guest filmed against green into a 3D scene in 5.9. (3) How to record a 30 second take to a video file at runtime from a packaged build. (4) Whether running pose models inside Unreal with NNE is a serious option on RTX 50 GPUs. It ends with a recommended design and alternatives.

Key questions covered below: 1 webcam capture in UE 5.9; 2 one camera with two consumers; 3 chroma key; 4 runtime recording; 5 NNE inference; 6 GPU sharing; 7 recommended design. Both cases are covered: tracker only, and tracker plus keyed guest video (not yet decided by the owner). Skeleton animation, Live Link and retargeting belong to another researcher and are not covered.

Method and limits: web search and fetch only. The web search budget ran out partway, so the later checks were done by fetching known pages only. Nothing was downloaded or run. No page contained instructions aimed at an AI. Claims I could not confirm are marked [unverified]. Some Epic doc pages carry a "5.9" header but contain text written for 5.7 or 5.8 (for example the Composure page, and the AVCodecs, NVENC and OpenCV API pages were 5.8); treat those as 5.8 or earlier unless re-checked on a 5.9 install.

Version baseline: UE 5.9 is released. Epic's release notes page exists, and the public announcement lists Unreal Assistant, MCP, a Web target and others, with no mention of NNE or Composure ([5.9 announcement](https://www.unrealengine.com/news/unreal-engine-5-9-is-now-available), [5.9 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)). I could not find an exact 5.9 release date on those pages [unverified].

---

## 1. Webcam capture in UE 5.9 (Media Framework, WmfMedia, alternatives)

### Takeaway
Unreal can open a webcam through Media Framework capture devices (Windows, via the WMF-based WmfMedia plugin), but the documentation gives no formats, frame rates or latency figures, and forum evidence shows format selection that does not persist and no exposure control. For a 1080p60 or 4K30 tracker feed, treat Unreal's built-in webcam path as unproven and test it on the real camera before relying on it.

### Cited Findings
- Capture devices in Media Framework are supported on Windows (WmfMedia) and Android; consoles are not supported. The technical reference does not name webcams or list formats, rates or latency. — [Media Framework technical reference (5.9)](https://dev.epicgames.com/documentation/unreal-engine/media-framework-technical-reference-for-unreal-engine)
- Workflow: create a Media Player and Media Texture, pick the camera under Capture Devices, copy the Media URL, call Open URL; at runtime use Enumerate Video Capture Devices and pass the URL to Open URL. — [Playing live video captures (5.9 docs)](https://dev.epicgames.com/documentation/unreal-engine/playing-live-video-captures-in-unreal-engine)
- The same page states that the Electra Media Player does not currently support Live Video Capture playback, so capture stays on WmfMedia. — [Playing live video captures](https://dev.epicgames.com/documentation/unreal-engine/playing-live-video-captures-in-unreal-engine)
- WmfMedia has a "Low Latency" playback option that reduces delay at some quality cost, Windows 8 or later only. "Hardware Accelerated Video Decoding" is Experimental and DX11 only, and Epic says not to ship with Experimental features. The 5.9 WmfMedia API page is about hardware video decoding shaders (NV12 to RGB) and lists no capture device classes. — [Media Framework technical reference](https://dev.epicgames.com/documentation/unreal-engine/media-framework-technical-reference-for-unreal-engine); [WmfMedia API page](https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/WmfMedia)
- Known problem (UE4.27, 2022 to 2023): a Logitech webcam opened at 640x480 in the Media Player, the 1920x1080 30 fps track choice reverted when the preview restarted, and a Logitech C922 exposed 338 formats on one track. No accepted fix is on the thread. Old evidence, not re-tested on 5.9. — [WMF webcam stream resolution](https://forums.unrealengine.com/t/wmf-webcam-stream-resolution/678854.md)
- A forum request (March 2023) says the built-in player sometimes cannot hold a steady 60 fps at 1080p from capture hardware even on an RTX 2080 Ti, and asks for OBS-style buffering. The poster used a third-party Spout plugin via OBS as a workaround. Single anecdote, old. — [Improvements for built-in Media Player](https://forums.unrealengine.com/t/improvements-for-built-in-media-player/815774)
- The engine OpenCV plugin is Beta and only "initializes OpenCV library to be used in engine"; the page (5.8) does not mention video capture. Dependents are lens distortion, LED wall calibration, MetaHuman calibration and nDisplay. — [OpenCV plugin index (5.8)](https://dev.epicgames.com/documentation/unreal-engine/API/PluginIndex/OpenCV)
- A third-party MediaPipe-based pose plugin (2022, UE 4.26 to 5.0) shows webcam trouble on Windows 11 in Dec 2025: a crash with a Logitech Brio that worked with an Elgato FaceCam MK.2, and an OpenCV MSMF "can't grab frame" error. It shows that camera and driver choice matters. — [Pose tracker plugin thread](https://forums.unrealengine.com/t/pose-tracker-plugin-for-unreal-engine/498410)
- 5.9 media items unrelated to webcams but showing where Epic's effort went: NDI metadata and tally, 4:4:4 SDI input for AJA and Blackmagic, `r.Media.HDR.PrecisionMode`. — [5.9 release notes, Media](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)

### Inferences
- A UVC webcam at 1080p60 or 4K30 will usually deliver MJPG; whether WmfMedia selects MJPG, and whether it decodes on the GPU or CPU, is not documented. Test on the real camera and measure glass-to-glass latency [unverified].
- Exposure, white balance and gain control through UE Media Framework is not documented. If the tracker owns the camera, those controls (UVC properties through OS or camera SDK) are available there. This favours the tracker owning the camera.
- Third-party capture-card routes (Media IO with AJA or Blackmagic) are for SDI or HDMI sources, not for a USB webcam, so they are not a webcam solution by themselves [inference, not researched in depth].

### Gaps
- No 5.9 documentation or test of WmfMedia at 1080p60 MJPG or 4K30, latency figures, or camera property control (exposure, focus, gain). The camera model is not yet known.
- Could not confirm whether Epic's OpenCV plugin exposes `cv::VideoCapture`.
- No 2026 third-party webcam capture plugin for 5.9 was found other than the Spout and NDI routes in section 2.

---

## 2. One camera, two consumers (sharing frames, latency and sync)

### Takeaway
Windows 11 24H2 has a user setting that lets several apps use one camera, but its default caps at 1440p 30 fps, it may hide some modes, and nothing documents how Unreal's WmfMedia path behaves with it. The lower-risk pattern is that one process owns the camera and forwards frames: a tracker owner with GPU shared textures (Spout DX12 or Texture Share) or shared memory to Unreal, tagging each frame with an ID and capture time so video and pose can be matched.

### Cited Findings
- Windows 11 multi-app camera: available on 24H2 and later. Enable it under Settings > Bluetooth & devices > Cameras > select camera > Advanced camera options > Multi-app camera. Apps like Teams and Zoom can then share the camera. You can choose resolution and frame rate; by default Windows picks the highest resolution up to 1440p that can stream at 30 fps. The list may not show every mode the camera supports. Windows Hello cannot use the camera while another app holds it in multi-app mode. — [Microsoft Support: camera settings in Windows 11](https://support.microsoft.com/en-us/kb/5016488)
- Reported rollout: build 26100.3321 (KB5052093), March 2025 update (the article's own dates are inconsistent). Supported cameras or drivers are not stated. — [Pureinfotech](https://pureinfotech.com/allow-multiple-apps-use-camera-windows-11/)
- The feature is an optional toggle; once on, brightness and other camera settings can only be changed from the Windows settings page. The block it removes comes from an error named "CameraReservedByAnotherApp". — [Windows Latest, Aug 2024](https://windowslatest.com/2024/08/21/windows-11-24h2-will-finally-allow-multiple-apps-to-use-your-camera-at-the-same-time)
- Microsoft's camera wiki (last edited July 2022) describes sharing mode in the Media Capture (WinRT) and Capture Engine (Win32) APIs, not DirectShow, and only for cameras in the video-camera or sensor-camera categories. For USB cameras the single record pin is shared. — [Windows-Camera wiki](https://github.com/microsoft/Windows-Camera/wiki)
- Epic Texture Share (5.9 docs): Beta. Sends and receives GPU data (textures, matrices, depth) between processes. The SDK supports DirectX 11 and 12 only. It keeps data in GPU memory instead of an expensive memory copy. Sync modes (connection, frame, texture) control blocking. Limits: 128 characters per item name, 100 items per process, 10 textures per item. No latency figures. Spout is not mentioned on the page. — [Texture Share in Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/texture-share-in-unreal-engine)
- Community Spout plugin for UE5 with DirectX 12: UE5_Spout2_DX12 v2.0.1 (forum post 15 March 2026) can send from a render target, game viewport or editor viewport, and its receiver uses GPU fence synchronisation. Open source, licence not named on the pages I read. — [UE5 Spout DX12 forum post](https://forums.unrealengine.com/t/spout-plugin-for-unreal-engine-5-with-directx-12-and-editor-workflow-support/2706365); [Spout forum](https://spout.discourse.group/t/ue5-spout2-dx12-v2-0-1-editor-workflow-support-and-major-improvements/700)
- Another open-source Spout plugin for UE 5.5 and newer, posted 24 Dec 2025; the author says it is not bug free. — [Spout-UE5 forum post](https://forums.unrealengine.com/t/plugin-open-source-spout-integration-for-unreal-engine-ue-5-5/2687366)
- Epic's NDI Media plugin (5.9): the sender can carry audio and "Fill and Key". Receiver bandwidth modes include Highest (default) and Lowest. Buffer counts and "Wait for Sync Event" trade latency against stability. Framelock does not work with NDI sources. — [NDI media reference (5.9)](https://dev.epicgames.com/documentation/unreal-engine/ndi-media-reference)
- 5.9 adds NDI metadata send and receive, which could carry a pose or frame ID next to video. — [5.9 release notes, Media](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)

### Inferences
- Option A, tracker owns camera: the tracker (separate process, native capture) gets the most controllable capture latency and full camera control, then publishes (a) pose with frame ID and timestamp over UDP or shared memory, and (b) for the keyed-video case, the frame itself over Spout DX12 or Texture Share (GPU to GPU, no CPU copy) or a CPU shared-memory ring buffer. Cost: one extra hop and probably one extra frame of buffering for the video path.
- Option B, Unreal owns camera: simplest for compositing, but then the tracker needs frames from Unreal (Spout sender from a render target), which couples tracking to the game thread and costs a GPU copy. It also depends on WmfMedia handling the camera well (section 1).
- Option C, Windows multi-app mode: avoids a custom forwarder, but the default cap (1440p at 30 fps), the incomplete mode list, and the lack of documentation on how WmfMedia or the tracker's capture API behave under it make 1080p60 and 4K30 uncertain [unverified]. Not suitable as the primary plan without a hands-on test.
- Option D, capture card or HDMI splitter: needs a camera with clean HDMI output, which a USB webcam may not have; not researched in depth [unverified].
- Sync: tag each captured frame with a monotonic ID and a QPC timestamp at the capture point. Send the same ID with the pose. In Unreal, hold dancer pose and keyed video in a small ring buffer and present the video frame whose ID matches the pose being applied, or delay the 3D dancers by the video latency so guest and dancer line up. This is design reasoning, not a sourced procedure.

### Gaps
- No measured latency for Spout DX12, Texture Share, NDI or shared memory with a 1080p60 or 4K feed; Epic and the Spout pages give no numbers.
- Licences of the community Spout plugins were not visible (check the GitHub repos); NDI SDK licence terms were not checked.
- No documentation found on how third-party capture APIs behave while Windows multi-app camera is on.

---

## 3. Chroma key in 5.9 (Composure versus Composite, Media Plate, Lumen scene)

### Takeaway
In 5.9 the supported path is the new Composure (implemented by the "Composite" plugin, Beta) with a Plate layer, a Color Keyer pass and composite meshes that act as holdouts, so a keyed guest can sit in a Lumen scene and receive scene lighting and shadows. It is Beta, with known limits on the shadow and reflection catcher, so keep a simple custom material keyer as a fallback.

### Cited Findings
- The new Composure was reintroduced in 5.7 as Experimental and is labelled Beta in the 5.9 release notes; it is meant to replace legacy Composure. Legacy Composure stays in the Virtual Production menu but is not maintained and is being phased out. The page header says 5.9 while the text says 5.7 Experimental, so the labels disagree. — [Composure docs](https://dev.epicgames.com/documentation/unreal-engine/composure); [5.8 Preview: Composure Beta thread, June 2026](https://forums.unrealengine.com/t/5-8-preview-composure-beta/2726062.md); [5.9 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)
- Architecture: a Composite Actor holds layers (Main Render, Plate, Scene Capture, Shadow Reflection Catcher, Single Light Shadow, Processing) and passes (including Color Keyer, Color Grade, Distortion, Post-Process Material, Render Target Extraction, Resample, Sharpen). The Plate layer takes a Texture2D or MediaTexture, usually from a Media Profile video input, and live video starts playing automatically. — [Composure docs](https://dev.epicgames.com/documentation/unreal-engine/composure)
- Recommended rendering mode is "3D with composite meshes": meshes act as holdout occluders in the main render and the projected plate adds indirect lighting and reflections to CG objects. The 2D mode composites scene-capture layers over the main render and loses plausible indirect light from the plate. — [Composure docs](https://dev.epicgames.com/documentation/unreal-engine/composure)
- Shadow and Reflection Catcher uses two captures, is the heaviest, and has known limits (for example reflections disappearing on colours with zero components). Single Light Shadow is faster, lower quality, directional lights only, no reflections. The page does not mention Lumen. — [Composure docs](https://dev.epicgames.com/documentation/unreal-engine/composure)
- Color Keyer properties: key colour or clean plate, despill strength, denoise method, alpha threshold, channel weights, vignette handling, chroma shift for 4:2:2 sources, visualisation. — [UCompositePassColorKeyer (5.8)](https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/Composite/UCompositePassColorKeyer)
- 5.9 compositing changes: new opt-in Chroma Projection keyer (`Composite.ColorKeyer.UseChromaProjection`; the RGB keyer stays default), masking, Ultimatte and clean-plate workflows, an RF-DETR Segmentation pass, better keying, blur and holdout edges, new Resample, Sharpen and Render Target Extraction passes, live editing in PIE. `GetDefaultSecondInput` and `bIsFirstPass` are deprecated. — [5.9 release notes, Compositing](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)
- The NNERuntimeORT plugin (Beta in 5.9) lists Composure among its dependents. — [NNERuntimeORT plugin index (5.9)](https://dev.epicgames.com/documentation/unreal-engine/API/PluginIndex/NNERuntimeORT)
- Epic's docs say the new Composure targets live-action work (previs, broadcast, simulcam), and the initial release has a fairly rigid graph structure. — [Composure docs](https://dev.epicgames.com/documentation/unreal-engine/composure)
- Legacy Composure documentation (header says 5.9, Beta) describes a Media Plate Element with chroma keying and a CG Matte used as a holdout mask. — [Compositing elements reference](https://dev.epicgames.com/documentation/unreal-engine/compositing-elements-reference-for-unreal-engine)
- Community tutorial for 5.8 new Composure: Composite Actor, keying, and projecting footage onto a cyclorama mesh (pre-recorded footage, not a live webcam). Quality and cost are not on the page. — [Community tutorial post](https://forums.unrealengine.com/t/community-tutorial-unreal-engine-5-8-new-composure-broadcast-style-3d-compositing-workflow/2872729)

### Inferences
- For a guest in a fixed green room with controlled light, a clean-plate key plus despill should be good enough on screen; edge quality at 1080p from a compressed MJPG source is the weak point (compression blocks on green edges). A higher quality source helps, and ChromaShift exists for subsampled sources.
- A simple fallback does not depend on Beta features: put the camera texture on a plane inside the scene with an Unreal material that keys (colour distance, despill, soft edge) and let the scene light it. Shadows and reflections of the guest would then be faked (blob shadow or silhouette). This is design reasoning, not a sourced procedure.
- Real guest shadows and reflections in a Lumen scene are limited with a 2D video of a person; the shadow catcher and composite mesh holdouts are Epic's answer and are heavier on the GPU. With 4 to 5 guests in one wide frame, you would probably crop the plate into one slot per dancer rather than key one wide plate [inference].
- If the final product shows only the dancers (tracker only), none of this is needed.
- A person mask from the tracker's own segmentation could replace chroma keying in hard cases; the 5.9 RF-DETR Segmentation pass suggests Epic's in-engine route [inference].

### Gaps
- No measured GPU cost or quality tests of the 5.9 Composite plugin with a live webcam plate; no confirmation that the Plate layer works with a WmfMedia capture device at 1080p60 or with a shared texture from Spout.
- No source states how holdout, the shadow catcher and Lumen interact (Lumen is not mentioned on the Composure page).
- Whether the Composite plugin is fit for a shipped build is not stated (Beta; Epic warns about shipping Beta features).

---

## 4. Recording a 30 second take at runtime in a packaged build

### Takeaway
No engine-native, documented way to record live gameplay to H.264 or H.265 with audio in a packaged build was found for 5.9. Epic's Movie Render Queue now runs in packaged builds but renders a Level Sequence (not a live view) and documents only image output at runtime. The practical options are a runtime recorder plugin (one is now free), an FFmpeg-based plugin, or an external capture process fed by Spout or NDI that does NVENC encoding and audio.

### Cited Findings
- Movie Render Queue in runtime (5.9 docs): renders can be started from Blueprints in packaged builds via MoviePipelineQueueEngineSubsystem (allocate job, assign Level Sequence, set a saved preset, render job). A custom config needs a base render pass plus an output format such as Deferred Pass plus PNG or JPG. Not available at runtime: Final Cut Pro XML, Object ID passes, WAV output (unless `-deterministicaudio` and `-audiomixer`). The page names no video encoder and no status label. — [Movie Render Queue in runtime (5.9)](https://dev.epicgames.com/documentation/unreal-engine/movie-render-queue-in-runtime-in-unreal-engine)
- 5.9 Movie Render Graph additions: a new APV MP4 node writes `.apv.mp4` (APV, not H.264), PSD output (Windows only plugin), quick render. — [5.9 release notes, Movie Render Pipeline](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)
- Media Capture: `UFileMediaCapture` (5.9) is configured with an image format, compression quality and async writing, so it writes image files; the page names no video codec. — [UFileMediaCapture (5.9)](https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/MediaIOCore/UFileMediaCapture)
- AVCodecs (5.8 docs, under Plugins/Experimental): encoder and decoder templates and configs for H.264, H.265, VP8, VP9, AV1 and an AAC audio encoder config; the NVENC module has FEncoderNVENC and a CUDA encoder class. Container muxing is not visible on the pages I read. — [AVCodecsCore (5.8)](https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/AVCodecsCore); [NVENC plugin (5.8)](https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/NVENC)
- Sequencer and Take Recorder are editor-only, and a UE4.27 thread reports `UMovieSceneCapture` does not export video in a packaged game. Old evidence. — [Record Screen on packaged games](https://forums.unrealengine.com/t/record-screen-on-packaged-games/638858)
- Runtime Video Recorder (third party, Fab): the author's post dated 18 June 2026 says the full version is now free from the author's site. It records MP4 with audio on Windows, Linux, Android and Oculus, uses hardware acceleration on Windows (Nvidia, AMD, Intel; encoder names not given), takes frames from the viewport (async screenshot), render targets or manual capture, and claims 30, 60 or 90 fps output. The post does not state packaged build support, but a 2024 forum reply says it works in packaged games. H.265 is not mentioned. — [Runtime Video Recorder thread](https://forums.unrealengine.com/t/marketplace-plugin-runtime-video-recorder-windows-linux-android-oculus/1736304); [Record Screen on packaged games](https://forums.unrealengine.com/t/record-screen-on-packaged-games/638858)
- UE_CaptureSubsystem (GitHub, MIT): FFmpeg-based runtime video and screenshot capture, "supports hardware encoding" (encoder not named), no audio mention, marked "Under Development", 26 commits. — [UE_CaptureSubsystem](https://www.Github.com/irajsb/UE_CaptureSubsystem)
- Spout and NDI can leave Unreal as video to an external program (for example OBS), as in the forum workaround above. NDI Media Output can send audio with the video. — [Improvements for built-in Media Player](https://forums.unrealengine.com/t/improvements-for-built-in-media-player/815774); [NDI media reference](https://dev.epicgames.com/documentation/unreal-engine/ndi-media-reference)
- Pixel Streaming: the 5.9 release notes list only fixes (a CORS black screen, no MJPEG fallback in editor); nothing about file recording. — [5.9 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)

### Inferences
- Reliability for a 30 s take delivered right after: an in-process plugin shares the GPU and render thread with the game, so a hitch drops frames in the file. An out-of-process encoder (OBS or FFmpeg fed by Spout or NDI, using NVENC on the 5090) isolates encoding from the game and can mux audio, but adds a process to supervise and a sync step. I found no study of either; this is reasoning.
- Audio: the take needs the song audio. Either capture it in-process (plugin) or record video only and mux the known song file in afterwards with FFmpeg (the song start time is known) [inference].
- "Record the live pose and re-render with Movie Render Queue at runtime" would give the best image quality (any resolution, no live frame drops) but is an offline render pass of recorded animation, not a re-track. It adds render time after the take, needs a Level Sequence of recorded animation, and the documented output is image sequences that still need encoding. The owner would have to confirm it fits "live only". Flagged as an alternative, not the default.
- Whether a 5090 can render the live view, run the tracker and run NVENC at once without hitches needs a test (section 6).

### Gaps
- No Epic documentation for a supported runtime H.264 or H.265 file writer with audio in 5.9.
- Could not confirm that the 5.9 AVCodecs encoders can be used at runtime in a shipping build, or whether they mux to MP4.
- Packaged-build behaviour, NVENC use and H.265 support for the third-party plugins are not confirmed (only forum claims). Licence terms of Runtime Video Recorder beyond the author's "free" post are not confirmed.
- No benchmark of OBS or FFmpeg via Spout from Unreal.

---

## 5. In-engine inference: NNE in 5.9 on RTX 50

### Takeaway
NNE is real and used by Epic features (MetaHuman Live Link, Composure, Neural Rendering), but the 5.9 documentation still marks it Beta, and Epic's ORT runtime page lists only CPU and DirectML. NVIDIA's TensorRT for RTX runtime for NNE was about 1.5x faster than DirectML on an RTX 5090 in NVIDIA's own style-transfer test, but needs an engine source change and was published for UE 5.7. I found no 2026 example of a multi-person pose model running in NNE. Treat NNE as a time-boxed spike candidate, not as the primary tracker.

### Cited Findings
- NNE overview (5.9 docs): marked Beta with a caution about shipping. Interfaces: CPU (`INNERuntimeCPU`), GPU with CPU-memory inputs and outputs (mainly for editor use), and RDG (`INNERuntimeRDG`) using RDG buffers. The page does not state zero-copy from textures and names only NNERuntimeORTCpu in a code example. — [NNE overview](https://dev.epicgames.com/documentation/unreal-engine/neural-network-engine-overview-in-unreal-engine)
- NNERuntimeORT plugin (5.9): Beta, ONNX Runtime based, accelerated by CPU and DirectML execution providers. Dependents include MetaHuman Animator, MetaHuman Live Link, Composure, Neural Rendering and NNEDenoiser. — [NNERuntimeORT plugin index](https://dev.epicgames.com/documentation/unreal-engine/API/PluginIndex/NNERuntimeORT)
- Epic forum staff advice (Sept 2025): the GPU runtime works in game mode with a performance cost; recommended runtimes are ORT CPU, ORT DirectML (DirectX only) and the RDG HLSL runtime (fewer operators); test opsets 18 and 21. An IREE user hit a 64-byte input alignment requirement. A poster noted UE 5.5 ships ONNX Runtime 1.17.1 (old). — [NNE course thread, page 13](https://forums.unrealengine.com/t/course-neural-network-engine-nne/1162628?page=13)
- Epic forum staff advice (Jan 2024) for running YOLO: start with NNERuntimeORTCpu, then a GPU runtime, then the RDG interface to feed camera images directly on the GPU. No FPS numbers and no pose-model details. — [I want to use yolov7 on unreal engine](https://forums.unrealengine.com/t/i-want-to-use-yolov7-on-unreal-engine/1623054)
- NVIDIA NNE TensorRT for RTX plugin (runtime name NNERuntimeTRT): on an RTX 5090 at 1080p, style transfer took 3.8 ms with TensorRT for RTX versus 5.7 ms with DirectML (about 1.5x), measured with Unreal Insights. It needs engine source edits (the neural profile runtime list is hard-coded) and an engine build; the page names the 5.7 binary release as compatible and states support from Turing to Blackwell. Fixed-size models need tiling, which adds per-frame tasks and CUDA/graphics context switches. Two execution paths: synchronous from the CPU, and asynchronous via RDG tied to the frame. Licence terms are not stated. Published 30 April 2026, modified 11 June 2026. — [NVIDIA blog, NNE inference with TensorRT for RTX](https://developer.nvidia.com/blog/speed-up-unreal-engine-nne-inference-with-nvidia-tensorrt-for-rtx-runtime/)
- Fab listing "NVIDIA NNE TensorRT for RTX Plugin": Windows x86, UE 5.7, dynamic shapes, RDG, CUDA Graph support, INT4, INT8, FP4 and FP8, claims 1.5x to 2x faster than DirectML. Price and last update not shown. — [Fab listing](https://www.fab.com/listings/ab269c0f-24cc-4486-a45a-212f34aa8024)
- TensorRT for RTX SDK: version 1.8 GA (build 1.8.2.18) on NVIDIA's page, under 200 MB, Turing through Blackwell "and beyond", runtime caching; use is under the "NVIDIA TensorRT for RTX License Agreement"; no price or redistribution terms on the page. — [NVIDIA TensorRT for RTX](https://developer.nvidia.com/tensorrt-rtx)
- The NVIDIA technical blog of 30 April 2026 announces the same plugin with a claim of about 1.5x over DirectML approaches. — [NVIDIA blog: DLSS 4.5, RTX and Unreal Engine 5](https://developer.nvidia.com/blog/?p=116210)
- Known NNE failure: on UE 5.8.4, MetaHuman Live Link video and audio sources failed on an RTX 3060 with ONNX Runtime error 6 in NNERuntimeORTDml; the poster links a possibly related report on an RTX 5090. Posted 26 Nov 2026, no Epic reply on the page. — [MetaHuman Live Link NNERuntimeORTDml failure](https://forums.unrealengine.com/t/title-metahuman-live-link-video-audio-sources-fail-to-start-on-ue-5-8-4-onnx-runtime-error-6-nneruntimeortdml-session-creation-failed-rtx-3060/2873593)
- Pose in Unreal examples found are old or third party: the NNEngine human pose demo (UE 4.26 or 5.0, ONNX Runtime, webcam instructions, no FPS) — [NNEngine demo](https://akiya-research-institute.github.io/NNEngine-API/en/demo-project-overview); the MediaPipe-based Pose Tracker plugin (2022, UE 4.26 to 5.0, up to 33 3D landmarks, single or multi-person not stated) — [Pose tracker plugin thread](https://forums.unrealengine.com/t/pose-tracker-plugin-for-unreal-engine/498410)
- 5.9 adds an experimental Guided Animation plugin with NVIDIA Kimodo as first pose generator and MetaHuman Animator automation; these are editor workflow tools, not real-time webcam pose tracking. — [5.9 announcement](https://www.unrealengine.com/news/unreal-engine-5-9-is-now-available)

### Inferences
- A multi-person pose pipeline (detector, tracker, pose model, foot keypoints, smoothing) needs pre and post-processing (non-maximum suppression, tracking, filtering) that NNE does not provide; in Unreal it would be custom C++ over raw tensors. The evidence shows no packaged solution.
- Operator coverage: the RDG HLSL runtime has fewer operators, so large transformer or newer models would need ORT (DirectML or TensorRT for RTX). Which operators a given pose model needs was not checked [unverified].
- Speed: the only RTX 5090 measurement found is a 1080p style-transfer net (3.8 ms with TensorRT for RTX). It says nothing about pose models. There is no sourced statement that 5 people at 30 to 60 fps with a large model works in NNE. An external TensorRT process on the same GPU is expected to be equal or faster than the same engine inside Unreal, since the NVIDIA plugin wraps TensorRT for RTX, but this needs a benchmark.
- Operational risk: a Beta runtime that needs engine source changes for the faster path, targets 5.7, and has fresh DirectML failure reports on 5.8.4 is a poor base for a venue that must run all day.
- Benefit if it works: no inter-process hop, so pose, camera frame and render live in one frame loop, which removes the sync problem in section 2.

### Gaps
- No evidence of an NNE pose model (RTMPose, ViTPose, YOLO-pose or similar) with benchmarks on RTX 50.
- Epic's 5.9 docs do not list CUDA or TensorRT runtimes inside the engine; I could not confirm whether any CUDA runtime ships in 5.9, nor IREE status and operator lists in 5.9 [unverified].
- Texture to tensor zero-copy is not documented by Epic, and NVIDIA's blog does not discuss it.
- NVIDIA plugin support for 5.8 or 5.9 is not stated (listing says 5.7). Plugin price and licence not shown.
- The RTX 5090 DirectML failure report was referenced but not read.

---

## 6. GPU sharing: heavy tracker and Unreal on one RTX 5090

### Takeaway
I found no public study or studio report on running a heavy tracker beside Unreal's renderer on one GPU. The only sourced hint is that mixing CUDA work and graphics work on the same GPU incurs context switches. Plan to measure, and budget VRAM and frame time explicitly.

### Cited Findings
- NVIDIA's NNE sample notes that tiling a model onto a bigger frame adds per-frame inference tasks and CUDA/graphics context switches; running inference through RDG ties it to the frame. — [NVIDIA blog, NNE TensorRT for RTX](https://developer.nvidia.com/blog/speed-up-unreal-engine-nne-inference-with-nvidia-tensorrt-for-rtx-runtime/)
- NVIDIA used Unreal Insights to time the NNE passes, so it is the tool to find contention on the Unreal side. — [same NVIDIA blog](https://developer.nvidia.com/blog/speed-up-unreal-engine-nne-inference-with-nvidia-tensorrt-for-rtx-runtime/)
- TensorRT for RTX builds engines ahead of time and finishes with a device-specific JIT step (15 to 30 seconds per the page) with a runtime cache, which matters for start-up and for keeping first-frame stalls out of the venue. — [NVIDIA TensorRT for RTX](https://developer.nvidia.com/tensorrt-rtx)
- The TensorRT for RTX plugin supports INT4, INT8, FP4 and FP8 reduced precision. — [Fab listing](https://www.fab.com/listings/ab269c0f-24cc-4486-a45a-212f34aa8024)
- Texture Share keeps shared data in GPU memory, avoiding a CPU copy. — [Texture Share](https://dev.epicgames.com/documentation/en-us/unreal-engine/texture-share-in-unreal-engine)

### Inferences
- Two processes on one GPU are time-sliced by the driver and share VRAM. The 5090 has 32 GB (project fact), so VRAM is probably fine for Unreal plus one tracker; the risk is frame pacing, because a long inference kernel can delay a render frame and the reverse. Mitigations that need testing: cap Unreal's frame rate below the display rate, run the tracker at a fixed cadence, use half precision or INT8 models, warm up engines before opening the attraction, and check Windows GPU scheduling and priority settings [all unverified, no source].
- On the 8 GB RTX 5060 Laptop, a full-size tracker plus a Lumen scene will not fit comfortably, so the dev machine should use reduced scalability settings and a smaller tracker model. The laptop cannot predict 5090 frame pacing [inference].
- Fallback idea if contention is bad: a second GPU in the same PC for the tracker (not part of the project constraints, so only a fallback).

### Gaps
- No public benchmarks or studio reports on frame pacing for Unreal plus a CUDA or TensorRT workload on one GPU; no VRAM figures for typical pose models.
- No documentation found for Windows GPU scheduling control in this setting.

---

## 7. Recommended design and alternatives

### Takeaway
Primary: the tracker process owns the camera and the GPU inference (TensorRT) and sends pose, with frame ID and capture timestamp, to Unreal. If the guest video stays, the tracker also forwards frames to Unreal over a GPU shared texture (Spout DX12 or Texture Share) and Unreal keys with the 5.9 Composite plugin (or a custom material keyer). A runtime recorder plugin or an external NVENC process records the take. Keep NNE as an experiment, not as the base.

### Cited Findings
The supporting facts are cited in sections 1 to 6; no new facts here. Licences and costs of the items mentioned are in the table at the end of this section.

### Inferences
Recommended design, case A (tracker only):
1. The tracker process owns the webcam with native capture, locked exposure and white balance, at the camera's best mode (1080p60 MJPG or 4K30, per the final camera). It runs the pose models on the 5090 and sends pose packets (frame ID, capture time) to Unreal. Unreal never opens the camera. Reason: capture control and latency are not documented for WmfMedia (section 1), and this removes the two-consumer problem.
2. Unreal renders the dancers and the venue; the recorder (below) writes the video.

Recommended design, case B (tracker plus keyed guest video):
1. As case A, and the tracker also publishes each camera frame (or a cropped, lower-resolution copy) to Unreal over a GPU shared texture: the Spout DX12 plugin or Epic Texture Share, with the same frame ID. A CPU shared-memory ring buffer is the fallback.
2. In Unreal, use the 5.9 Composite plugin (Plate layer fed by the shared texture, Color Keyer with clean plate, composite mesh holdout) and compare it with a plain material keyer on a plane, which does not depend on Beta features.
3. Align guest video and dancer pose by frame ID; if the dancer is meant to lead or lag the video, delay the video or the pose by the measured gap.

Recording, both cases:
- First choice to test: Runtime Video Recorder (free since June 2026 per the author's post; MP4 with audio; hardware encode) on the final back buffer or render target. Verify audio sync and dropped frames over repeated 30 s takes.
- Second choice: Spout or NDI out of Unreal to an external encoder (OBS or FFmpeg with NVENC) that also gets the song audio; encoding is isolated from the game thread.
- Third choice, only if the owner accepts a post-take render: record pose and music cue, then render with Movie Render Queue at runtime (supported in packaged builds per the 5.9 docs, image output documented) and encode the images with FFmpeg.

Alternatives for the head-to-head comparison:
- Alt 1, Unreal owns the camera via WmfMedia: simple compositing, weaker capture control, and it depends on resolving the format and latency problems in section 1. The tracker is fed through Spout from Unreal.
- Alt 2, Windows 11 multi-app camera mode: both Unreal and the tracker open the camera. Test whether 1080p60 and 4K30 are offered and whether camera settings can stay locked (settings can then only be changed from the Windows settings page).
- Alt 3, tracker inside Unreal with NNE and the TensorRT for RTX plugin (RDG path): one process, no sync problem, but Beta APIs, a custom engine build, and no public pose-model example (section 5). Worth a time-boxed spike to measure real latency and quality on the 5090, mainly if the team already builds the engine from source.

### Gaps
- Latency, frame pacing and quality for every path above are untested here; nothing was run.
- The camera model, final distance and whether the owner keeps the guest video are open; the design covers both cases.

### Licences and costs of items mentioned (as found)

| Item | Licence or cost found | How to obtain commercial terms |
|---|---|---|
| Unreal Engine 5.9 (NNE, Composure/Composite, Texture Share, NDI plugin, AVCodecs) | Engine licence terms not read in this research | Epic licence terms [unverified] |
| NVIDIA NNE TensorRT for RTX plugin | Price not shown on the Fab listing; blog gives no licence | Fab listing and NVIDIA licence text [unverified] |
| NVIDIA TensorRT for RTX SDK 1.8 | "NVIDIA TensorRT for RTX License Agreement"; no price or redistribution terms on the page | Read the linked agreement; contact NVIDIA |
| Runtime Video Recorder | Author post (18 June 2026) says the full version is free | Check the author's site terms [unverified] |
| UE_CaptureSubsystem | MIT per the GitHub sidebar; it wraps FFmpeg, whose licence (LGPL or GPL depending on the build) must be checked [unverified] | n/a |
| UE5 Spout DX12 and Spout-UE5 plugins | Open source; licence not named on pages read | Check the GitHub repos |
| NDI | Not checked | NDI SDK terms from NDI |
| NNEngine (third party, old) | Fab listing, price not shown | n/a |
