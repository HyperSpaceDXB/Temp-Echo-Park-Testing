# Ready-made SDKs, open source apps, Unreal plugins and bridges for webcam body tracking into Unreal Engine (state of 18 Dec 2026)

## Brief

Topic: free or buyable ready-made building blocks (vendor SDKs, open source capture apps, Unreal plugins, bridges) that bring webcam body tracking into Unreal Engine, researched as of 18 Dec 2026.

Objective: a sourced inventory of things we could adopt instead of writing from scratch: for each, quality, people count, how data reaches Unreal, UE version support up to 5.9, licence and cost. It ends with a ranked top 3 of building blocks.

Project constraints (fixed by the owner, 18 Dec 2026): Echo Park at House of Hype, Dubai Mall. ONE RGB webcam (assume 1080p60 or 4K30), live only, low latency, 4 to 5 people side by side at about 2.5 to 5 m (distance is our assumption), full bodies. Must be right: arms, legs, torso, spine, head direction, feet (heel and toe direction, no foot sliding). No fingers or face needed. "Pose only": each dancer stays on its mark. Occlusion gaps bridged by prediction and interpolation. Lighting controllable. Production PC: one RTX 5090 (32 GB) that also renders UE 5.9. Dev laptop: RTX 5060 Laptop 8 GB. Windows 11. No licence restriction (research-only and paid are fine), but licence and cost must be recorded because the venue is commercial. Single criterion: best accuracy and cleanliness of the dancers copying the guests.

Key questions covered below: (1) NVIDIA Maxine AR SDK body tracking and other NVIDIA offerings; (2) MediaPipe in Unreal; (3) Unreal plugins on Fab/GitHub and skeleton receivers (Live Link, VMC, OSC); (4) open source capture apps; (5) open source bridges and examples; (6) Epic's own tooling up to UE 5.9; (7) ranked shortlist.

Method and limits of this research: web search and fetch only, nothing downloaded or run. The shared web search budget ran out part way through, so some planned searches (for example Orbbec, Azure Kinect, Pose AI details, other bridge repos, Maxine community reports) could not be run. Fetched pages are sometimes stored copies with the dates shown in each fetch note, so some statements may lag by weeks. No page contained instructions aimed at an AI. Things I could not confirm are marked [unverified].

Context facts used from the project brief (not web findings): the target hardware, the 4 to 5 people and the single webcam are from the owner.

---

## 1. NVIDIA Maxine AR SDK body tracking, and other NVIDIA offerings

### Takeaway
NVIDIA now ships two body features in the AR SDK: a legacy 34-keypoint tracker (with feet, multi-person, very fast) and a newer "3D Body Pose Estimation" (77-joint SOMA skeleton, joint rotations, root pose, contact-driven IK to reduce foot sliding, Blackwell compute capability 12.0 listed). The new one is the closest ready-made match to our needs, but it needs caller-supplied person boxes, has a modelled delay in 3D mode, has no Unreal plugin, and its commercial licence path is unclear and must be confirmed with NVIDIA.

### Cited Findings
Versions and status
- The AR SDK docs (page dated 22 Sep 2026) describe two body features: legacy "3D Body Pose Tracking" (34 keypoints in 2D and 3D with joint rotations, multi-person) and the newer "3D Body Pose Estimation" (77 keypoints in 2D and 3D camera coordinates, rest pose, root pose, joint rotations, caller-provided tracking boxes). The docs say new applications should use 3D Body Pose Estimation.; source: [NVIDIA AR SDK docs, latest](https://docs.nvidia.com/maxine/ar/latest/index.html)
- The docs page does not give an SDK version number; the NGC Windows AR SDK page showed version 0.8.8.1_GA with an "Updated" date of 3 Sep 2025 (older copy), and the NGC AR SDK collection page was updated 10 Sep 2026. A December 2026 version number is therefore [unverified].; source: [NGC Windows AR SDK](https://catalog.ngc.nvidia.com/orgs/nvidia/maxine/resources/maxine_windows_ar_sdk_ga/-), [NGC AR SDK collection](https://catalog.ngc.nvidia.com/orgs/nvidia/maxine/collections/maxine_ar_sdk/-)
- The old public GitHub repo (NVIDIA/MAXINE-AR-SDK) lists FaceTrack, BodyTrack, GazeRedirect and ExpressionApp samples and says body pose is 34 keypoints with joint angles, multi-person; its requirements text (Turing, Ampere, Ada, driver 511.65) is outdated relative to the new docs.; source: [MAXINE-AR-SDK repo](https://github.com/NVIDIA/MAXINE-AR-SDK)
- A newer sample repository exists: NVIDIA-Maxine/AR-SDK-Samples with FaceTrackApp, ExpressionApp, GazeRedirectionApp and a "legacy/BodyTrackApp"; the page did not describe a 3D body pose sample and named no licence type.; source: [AR-SDK-Samples](https://github.com/NVIDIA-Maxine/AR-SDK-Samples)
- The Maxine product has been folded into "NVIDIA AI for Media", marked "Limited Availability" and part of NVIDIA AI Enterprise; it offers a 90-day free evaluation licence, and lists 3D Body Pose as a single-camera, markerless, rig-free feature available on NGC.; source: [NVIDIA developer page](https://developer.nvidia.com/maxine)

Outputs, joints, feet
- Legacy keypoint set (34): includes pelvis, hips, knees, ankles, and per foot a big toe, small toe and heel, plus nose, eyes, ears, shoulders, elbows, wrists and a few hand points.; source: [Appendix B](https://docs.nvidia.com/maxine/ar/latest/Appendices/B3DBodyPoseKeypointFormat.html)
- New feature outputs 77 user-facing joints (SOMA-77, Hips is index 0). `KeyPoints` in image pixels, `KeyPoints3D` in camera coordinates in metres, `JointRotations` as local XYZW quaternions (alias `JointAngles`), `RestPose`, and one `RootPose` per body. The page does not name the 77 joints, so heel and toe joints are [unverified]; converting to a T-pose rig needs the SOMA-X orientation data.; source: [Appendix B](https://docs.nvidia.com/maxine/ar/latest/Appendices/B3DBodyPoseKeypointFormat.html)
- The same 77-joint SOMA skeleton is used by NVIDIA research model GEM-X, described as recovering body, hands and face from monocular video; GEM-X code is Apache 2.0 and the model falls under the NVIDIA Open Model License. The GEM-X page does not mention Maxine, so the link between them is my inference.; source: [GEM-X repo](https://github.com/NVlabs/gem-x)
- Contact correction and contact-driven IK (`EnableContact`, default on) are built into the new feature; the docs recommend keeping it on for fixed cameras and say turning it off can increase visible drift and sliding. This is directly relevant to the "planted feet that do not slide" requirement.; source: [Features page](https://docs.nvidia.com/maxine/ar/latest/API/Architecture/features.html)

Multi-person
- The new feature does not detect people. It expects caller-provided tracked body boxes, each with a stable tracking ID; if detection is needed, run the SDK Body Detection first. Heavy overlap or ambiguous boxes can cause temporary identity swaps. The page gives no numeric person limit for this feature; `MaxBoxesPerFrame` is a read-only value that the SDK reports.; source: [Using AR features](https://docs.nvidia.com/maxine/ar/latest/API/Architecture/using-ar-features.html)
- Legacy tracker: `MaxTargetsTracked` default 30; new targets beyond the limit are discarded. An "eight people" limit that some pages mention applies to the Eye Contact feature, not body pose.; source: [Properties](https://docs.nvidia.com/maxine/ar/latest/API/Architecture/properties.html)
- Modes: `FullBodyOnly` = 1 for full body only (supports high quality and high performance modes); `FullBodyOnly` = 0 handles upper body too but supports only high quality.; source: [Features page](https://docs.nvidia.com/maxine/ar/latest/API/Architecture/features.html)

Speed and stability
- Performance reference (latency in ms): 3D Body Pose Estimation 21.9 ms on RTX 4090 and 19.2 ms on RTX 5090; legacy tracker 1.27 ms (4090) and 2.86 ms (5090). The page does not say how many people or what resolution were measured, and gives no RTX 5060 figure.; source: [Performance reference](https://docs.nvidia.com/maxine/ar/latest/WindowsARSDK/PerformanceReference.html)
- In 3D mode the output is delayed, so the app must check a `Ready` flag per frame (2D mode returns keypoints without that delay). The size of the delay is not given for the SDK.; source: [Using AR features](https://docs.nvidia.com/maxine/ar/latest/API/Architecture/using-ar-features.html)
- I found no independent accuracy or jitter reports for the new feature. [unverified]

GPU and OS support
- Windows install page lists compute capabilities 75, 86, 89, 120 and 121 (121 is Windows on Arm). It does not use the word Blackwell. Compute capability 12.0 is RTX 50 desktop and laptop Blackwell, so RTX 5090 and 5060 Laptop are very likely covered; that mapping is my inference. Driver version not stated.; source: [Install the AR SDK](https://docs.nvidia.com/maxine/ar/latest/WindowsARSDK/InstalltheARSDK.html)
- Install: SDK core is a zip from the NGC "NVIDIA Augmented Reality SDK Collection"; features are installed with a script that needs an NGC API key.; source: [Install the AR SDK](https://docs.nvidia.com/maxine/ar/latest/WindowsARSDK/InstalltheARSDK.html)

C++ API
- Feature ID `NvAR_Feature_3DBodyPoseEstimation` (header `nvAR3DBodyPoseEstimation.h`); calls `NvAR_Create`, `NvAR_SetObject`, `NvAR_Load`, `NvAR_Run` and others; input is a GPU `NvCVImage` plus focal length and tracking boxes.; source: [Using AR features](https://docs.nvidia.com/maxine/ar/latest/API/Architecture/using-ar-features.html)
- Camera focal length is an input, so camera intrinsics for the webcam are needed.; source: [Features page](https://docs.nvidia.com/maxine/ar/latest/API/Architecture/features.html)

Licence and cost
- NGC AR SDK collection: the software is under the NVIDIA Software License Agreement and Product-Specific Terms for NVIDIA AI Products; models fall under the NVIDIA Community Model License or Open Model License. Access requires subscribing to one of three products: AI4M Restricted GA, NVIDIA AI Enterprise, or the NVIDIA Developer Program.; source: [NGC AR SDK collection](https://catalog.ngc.nvidia.com/orgs/nvidia/maxine/collections/maxine_ar_sdk/-)
- An older NGC page (updated Sep 2025) said access requires an NVIDIA AI Enterprise subscription and pointed to the licensing portal. The two NGC pages differ on how access works; a conflict to resolve with NVIDIA.; source: [NGC Windows AR SDK](https://catalog.ngc.nvidia.com/orgs/nvidia/maxine/resources/maxine_windows_ar_sdk_ga/-)
- A Maxine evaluation licence (dated 6 Dec 2024) allows only development, test and evaluation, no production and no commercial-ready products, no redistribution. It does not say how to get a production licence. Suitable for the R&D comparison, not for the venue.; source: [Maxine evaluation licence](https://developer.download.nvidia.com/maxine/nvidia-maxine-evaluation-license-2024.12.06.pdf)
- NVIDIA's general AI product terms: production use and distribution inside a customer product are allowed on infrastructure the customer owns or leases; trial and "not for resale" licences are evaluation only; SDKs designated "community" can be used without subscription on RTX PCs but not in a commercial kiosk or multi-user system. The page does not name Maxine, so whether an attraction PC counts as a "kiosk" is [unverified].; source: [Product-specific terms for AI products](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/)
- Price of an AI Enterprise licence: not found on the pages read. [unverified]

Other NVIDIA offerings
- Maxine 3D Body Pose NIM: streaming gRPC microservice outputting the same 77-joint ("Nova-77") pose per tracked body, up to 50 bodies per frame. It takes compressed video plus a tracked-box text file and uses a window of about 120 frames before the first result, so it is batch-style and not suited to live mirror use.; source: [NIM body pose basic inference](https://docs.nvidia.com/nim/maxine/body-pose/basic-inference.md)
- TAO BodyPoseNet: 18 keypoints per person, bottom-up multi-person, RGB input, deployed with DeepStream and TensorRT; last updated 12 Nov 2024; page says ready for commercial use. 18 keypoints implies no heel or toe points (my inference).; source: [BodyPoseNet on NGC](https://catalog.ngc.nvidia.com/orgs/nvidia/teams/tao/models/bodyposenet)
- DeepStream TAO apps repo includes BodyPose3DNet (MIT) but is marked as having ceased updates.; source: [deepstream_tao_apps](https://github.com/NVIDIA-AI-IOT/deepstream_tao_apps)
- Unreal 5.9 notes mention "NVIDIA Kimodo" as the first pose generator in an experimental Guided Animation plugin; this generates motion from text, paths or poses and is not tracking.; source: [UE 5.9 announcement](https://www.unrealengine.com/news/unreal-engine-5-9-is-now-available)
- I found no body pose tracking in Holoscan, RTX Kit or ACE within this research. [unverified, not searched in depth]

Unreal integration
- None of the NVIDIA pages mention an Unreal plugin. The SDK is plain C++ with CUDA-resident images, so it must be wrapped (own Unreal plugin or a separate process sending data over UDP or shared memory).; source: [AR-SDK-Samples](https://github.com/NVIDIA-Maxine/AR-SDK-Samples)

### Inferences
- With 4 to 5 people the work is: camera frame to GPU, person detection and tracking (SDK Body Detection or another detector) to give stable IDs, then 3D Body Pose Estimation per box. Because both Unreal and Maxine share the 5090, run Maxine in a separate process on its own CUDA stream and pass joint rotations to Unreal; this limits interference. The SDK's contact IK is the only ready-made foot-sliding mitigation I found in any SDK.
- The 3D mode delay and the 19.2 ms figure need to be measured with 5 boxes on the real PC before relying on it for a live mirror.
- Licence is the main risk. The evaluation licence is enough for the head-to-head test; a production deal would go through NVIDIA (AI Enterprise or an AI for Media arrangement). Asking NVIDIA now whether an attraction PC is covered is advisable.

### Gaps
- Exact current SDK version for Dec 2026, and release notes (not on the docs pages fetched).
- Names of the 77 SOMA joints (heel and toe confirmation).
- Any accuracy, jitter or multi-person stability reports; any Unreal wrapper by third parties; Maxine GitHub issue tracker (fetch was rate limited and not read).
- Price and exact licence applicable to a commercial attraction.

---

## 2. MediaPipe in Unreal (MediaPipe4U and others)

### Takeaway
MediaPipe4U is the only actively updated, packaged MediaPipe plugin found (UE 5.1 to 5.8, updated Aug 2026) but it is closed, not clearly multi-person, and its free licence key expires every 30 to 60 days. Older GitHub MediaPipe plugins are abandoned. MediaPipe's own Pose Landmarker does support multiple poses and 33 landmarks with heel and foot index, but I found no evidence of good multi-person quality.

### Cited Findings
- MediaPipe4U: Unreal plugin for body, finger and translation capture with ControlRig support, plus facial capture (52 ARKit blendshapes, Live Link), from webcams, video files, streams and Android devices; pure C++ with no external programs. The newest news entry is dated 20260811 and adds UE 5.7 and 5.8 support; the download section lists UE 5.1 to 5.8. UE 5.9 is not mentioned.; source: [MediaPipe4U repo](https://github.com/endink/Mediapipe4u-plugin)
- The MediaPipe4U docs say it is not free software; a free licence file exists but gives no commitments, and the licence file typically expires 30 to 60 days after a new release so it must be refreshed. Price of the paid edition and the free versus paid feature split were not readable. Multi-person, feet and mocap quality are not stated.; source: [MediaPipe4U docs](https://opensource.labijie.com/Mediapipe4u-plugin/en/)
- MediaPipe Pose Landmarker (Google): `num_poses` sets the maximum number of poses (default 1); 33 landmarks including left/right heel and foot index; 3D world landmarks in metres with hip-midpoint origin; lite, full and heavy models; live stream mode drops frames when busy; code samples Apache 2.0, page content CC BY 4.0.; source: [Pose Landmarker guide](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker)
- Abandoned GitHub plugins: liuyulvv/mediapipe-livelink (MIT, archived 15 Jun 2023, face blendshapes focus); zubEpty/UE5-Mediapipe-plugin (last update 5 Jan 2023); albertotrunk/ue5-motion-capture (a fork of wongfei/ue4-mediapipe-plugin, targets UE 5.1, experimental, builds MediaPipe with Bazel).; source: [mediapipe-livelink](https://github.com/liuyulvv/mediapipe-livelink), [UE5-Mediapipe-plugin](https://relatedrepos.com/gh/zubEpty/UE5-Mediapipe-plugin), [ue5-motion-capture](https://github.com/albertotrunk/ue5-motion-capture)
- Dollars MONO (SunnyView Tech): "full-body motion capture with finger tracking using a web camera or video files" for UE5, in a vendor forum post; no independent reports, price, UE version or multi-person information found. Whether it is MediaPipe based is [unverified].; source: [Epic forum thread](https://forums.unrealengine.com/t/ue5-body-tracking-asking-for-help/1814661/6), [dollarsmocap.com](https://dollarsmocap.com/)

### Inferences
- MediaPipe's foot landmarks are only heel and foot index (toe tip direction), which is thin for planted foot contact; its multi-person path is a detector-then-landmark pipeline whose stability in side-by-side dancers is untested here. I would treat MediaPipe4U as a single-person baseline and quick Unreal-side proof, not as a solution for 4 to 5 people.
- Free licence file expiry is a real operational problem for an installation; a paid licence would be needed.

### Gaps
- MediaPipe4U price, UE 5.9 support, multi-person behaviour (fetch of the paid version page failed).
- Dollars MONO details.
- No quality benchmark for MediaPipe on several people at once found.

---

## 3. Unreal plugins on Fab and GitHub, and skeleton receivers (Live Link, VMC, OSC)

### Takeaway
There is no Fab plugin that does live multi-person markerless body tracking from a webcam. What exists: skeleton receivers (VRM4U with VMC receive, officially UE 5.8; VMC4UE stale at UE 5.1; Epic's OSC plugin; Live Link's own message bus source), vendor-locked sources (Nuitrack, ZED, Remocapp, PoseAI), and Epic's offline markerless plugin. For us the receiver side is easy; the tracking side must come from outside Unreal.

### Cited Findings
Receivers and transports
- Live Link: common interface streaming animation from external sources; sources can be defined in plugins, and Epic recommends a custom plugin source if you have your own protocol. Built-in sources include the Message Bus Source (UDP Messaging). The page does not mention OSC as a Live Link source. UE 5.9 docs.; source: [Live Link in Unreal](https://dev.epicgames.com/documentation/unreal-engine/live-link-in-unreal-engine)
- Epic OSC plugin (UE 5.9 docs): send and receive OSC messages from C++ or Blueprint; OSC Server with bindings per address pattern. Status label not visible.; source: [OSC plugin overview](https://dev.epicgames.com/documentation/unreal-engine/osc-plugin-overview-for-unreal-engine)
- VRM4U (MIT): VMC protocol receiving, including multiple ports and an AnimNode; changelog says UE 5.8 officially supported (22 Jun 2026) and last changelog entry 12 Sep 2026; UE 5.9 not mentioned.; source: [VRM4U](https://github.com/ruyo/VRM4U)
- VMC4UE (MIT): receives VirtualMotionCapture data over OSC, multi-person since v0.4.0 (Dec 2019); last release v0.4.7 on 20 Nov 2022 supporting UE 4.26, 4.27, 5.0, 5.1. Effectively stale for 5.9.; source: [VMC4UE](https://github.com/HAL9HARUKU/VMC4UE)
- UE-OSC (MIT) third party plugin says it continues with UE5; no recent date visible.; source: [UE-OSC](https://github.com/monsieurgustav/UE-OSC)
- Community guide recommends VRM4U's VMC blueprints over VMC4UE and shows XR Animator streaming to UE 5.1.1 on port 35939.; source: [VMC in UE5](https://hackmd.io/@PendingReality/S10-ek6L2)

Plugins tied to specific sensors or services
- Nuitrack (Fab, free listing): real-time body tracking Blueprint nodes for UE5, UE 5.6 support listed; requires a paid Nuitrack AI subscription; the listing names depth sensors (Orbbec, RealSense, Kinect). Nuitrack's site prices the AI subscription at $49.99 per sensor per year and the Creative AI at $199 per sensor per year, and does not say whether a plain RGB webcam is supported or how many skeletons.; source: [Fab listing](https://www.fab.com/listings/3aa43609-7897-4357-89e8-491917dd70a4), [nuitrack.com](https://nuitrack.com/)
- Remocapp plugin (Fab, free listing): "works with any webcam", full body, fingers, face; engine versions and multi-person not stated; the service behind it is a separate product.; source: [Fab listing](https://www.fab.com/listings/dacb8ae5-c42c-431a-85e4-74e17de660ba)
- Rigel V2.7 (Gumroad, 80 EUR, Oct 2025): full-body mocap plugin for UE5; the capture method was not stated on the page.; source: [Epic forum post](https://forums.unrealengine.com/t/rigel-v2-7-released-full-body-motion-capture-plugin-for-body-fingers-and-face-available-on-gumroad-for-80/2667013.md)
- DEMoCap Live Link (Fab, free): needs VR trackers, not a webcam; supports any number of characters.; source: [Fab listing](https://www.fab.com/listings/54471976-2a34-41bf-bfea-fc92e6f2f17c)
- PoseAI / PoseCamera: phone app that streams skeleton data to Unreal and Unity, processing on the phone, Apache-2.0 API repo; no webcam mode mentioned, status unclear.; source: [PoseCameraAPI](https://github.com/PoseAI/PoseCameraAPI)
- TrakInect V2 (Fab): Kinect V2 only, tested on UE 5.4. Not relevant except as a reference.; source: [Fab listing](https://www.fab.com/listings/b43a2a4c-24c2-4933-935a-95906e9c9a45)
- ZED Live Link plugin (reference design only, needs a ZED stereo camera): Live Link source that streams skeleton data; UE 5.3 or later; BODY_38 skeleton; a "Max Number of Avatars" setting for multiple people; mono and multi-camera fusion senders; optional foot IK; remap assets and UE5 IK Retargeter for avatars. A good template for how a Live Link body source should look.; source: [ZED Live Link UE5](https://docs.stereolabs.com/livelink/livelink-ue5/), [ZED body tracking in UE5](https://docs.stereolabs.com/docs/integrations/unreal-engine-5/body-tracking)
- TechAnim Markerless Mocap (Fab, UE 5.8): batch tool around Epic's markerless plugin; offline.; source: [Epic forum post](https://forums.unrealengine.com/t/enter-reality-techanim-markerless-mocap/2835805)

### Inferences
- The least risky Unreal side is a custom Live Link source (or UDP receiver feeding an AnimNode) that carries one subject per dancer, following the ZED plugin's structure. VMC and OSC are fine for prototyping but VMC carries only bone rotations for a VRM-style humanoid and is single-protocol by design, so it limits what we can send (confidence per joint, foot contact flags).
- UE 5.9 compatibility of VRM4U, MediaPipe4U and Nuitrack is unconfirmed; source builds would be needed for those that are open (VRM4U).

### Gaps
- Orbbec and Azure Kinect plugins (not searched, budget ran out); Pose AI current status; whether Nuitrack supports RGB-only webcams; Fab prices for several listings (pages show "Free" or hide price); UE 5.9 status of every plugin above.

---

## 4. Open source capture apps that stream live skeletons from a webcam

### Takeaway
No open source app found combines live multi-person tracking with accurate feet and a Unreal-ready protocol. XR Animator streams VMC but looks single person and has a non-commercial licence. Sports2D is real-time and multi-person with feet but 2D only and has no streaming output. FreeMoCap v2 is alpha with real-time tracking. The rest are old, offline or single-person.

### Cited Findings
- XR Animator (ButzYung, SystemAnimatorOnline): MediaPipe-based webcam mocap for VRM/MMD avatars, web and Electron app; VMC protocol output in Electron mode; latest release 0.36.0 (17 Oct, year not shown on the page) with a faster lite body model and a GPU/CPU inference device setting; multi-person and feet not mentioned; licence CC BY-NC-SA 4.0 for the source code (non-commercial; would need a separate arrangement with the author).; source: [XR Animator repo](https://github.com/ButzYung/SystemAnimatorOnline), [releases](https://github.com/ButzYung/SystemAnimatorOnline/releases)
- Sports2D (David Pagnon): `sports2d --video_input webcam` runs live; multi-person via `nb_persons_to_detect`; built on RTMLib/RTMPose with YOLOX; default pose model is body_with_feet; outputs joint angles and 2D keypoints; v0.8.31 listed as newest; BSD-3-Clause; 2D only, depth should not be trusted; multi-person tracking over time still on its to-do list; no Unreal or UDP output mentioned.; source: [Sports2D](https://github.com/davidpagnon/Sports2D)
- Pose2Sim (perfanalytics): multi-camera 3D workflow with multi-person option, BSD-3-Clause; points to Sports2D for real-time single camera work. Not live.; source: [Pose2Sim](https://github.com/perfanalytics/pose2sim)
- FreeMoCap: AGPL-3.0 (authors open to other terms); v2.0.0-alpha.26 released 11 Nov (2026 per asset timestamps) with real-time tracking settings; a single-camera calibration bug was fixed in alpha.21; no Unreal mention; multi-person not mentioned.; source: [FreeMoCap](https://github.com/freemocap/freemocap), [releases](https://github.com/freemocap/freemocap/releases)
- MocapNET (FORTH): monocular 3D BVH output; v4 news dated 12 Jun 2025 reports 30 Hz on a laptop including hands and face; single person; FORTH licence; development was patchy 2023 to 2024.; source: [MocapNET](https://github.com/FORTH-ModelBasedTracker/MocapNET)
- EasyMocap (zju3dv): toolbox for markerless mocap from RGB video; latest dated update 3 Nov 2022; single-view multi-person not claimed; licence not named in page.; source: [EasyMocap](https://github.com/zju3dv/EasyMocap)
- ThreeDPoseTracker (Digital-Standard): Unity app, non-commercial only, author says it will not be updated.; source: [ThreeDPoseTracker](https://github.com/digital-standard/ThreeDPoseTracker)

### Inferences
- Sports2D's loop (detector every N frames, RTMPose with feet, tracking) is the nearest real-time multi-person open source reference, but it outputs 2D plus pseudo-metric scaling, so going from 2D to joint rotations for a 3D dancer needs a lifting or mesh recovery step from other researchers' topics.
- Licence note: XR Animator CC BY-NC-SA and FreeMoCap AGPL both carry strings for a commercial venue.

### Gaps
- Live fps for 4 to 5 people on a 5090 for any of these; ThreeDPoseTracker VMC support; OpenPose-style older tools (OpenPose licence not checked); newer 2026 apps not found because search budget ran out.

---

## 5. Open source bridges and examples (RTMPose, MediaPipe, SMPL, MHR into Unreal)

### Takeaway
I found no maintained, ready-made repository that streams RTMPose, SMPL or MHR output into UE 5 as a Live Link source. The inference library rtmlib is current and permissively licensed, and the Unreal-side patterns (ZED Live Link, VRM4U VMC receive, OSC, Message Bus) exist, so the bridge would be written by us from these parts.

### Cited Findings
- rtmlib (Tau-J): runs RTMPose, DWPose, RTMO, RTMW, RTMW3D and ViTPose without mmcv or mmpose; 26-keypoint Halpe26 body-with-feet models and a Body_with_feet solution; detectors YOLOX, RFDETR, RTMDet; PoseTracker runs detection every N frames; multi-person; Apache-2.0.; source: [rtmlib](https://github.com/Tau-J/rtmlib)
- MediaPipe-to-Unreal bridges on GitHub are old (2023) and mostly face-focused (see section 2).; source: [mediapipe-livelink](https://github.com/liuyulvv/mediapipe-livelink)
- NVIDIA GEM-X (SOMA-77, monocular video, Apache-2.0 code, NVIDIA Open Model License): research code, no stated real-time or multi-person capability; no Unreal bridge found.; source: [GEM-X](https://github.com/NVlabs/gem-x)
- UE's Neural Network Engine (NNE) is labelled Beta (UE 5.8 docs) and is a common API over neural network runtimes; the page names no runtimes or pose examples, so running a pose network inside Unreal is possible but unproven by these sources.; source: [NNE](https://dev.epicgames.com/documentation/unreal-engine/neural-network-engine-in-unreal-engine)
- No SMPL or MHR specific Unreal bridge was found in the sources read. [unverified]

### Inferences
- The shortest path with existing parts: external tracker process (Python rtmlib or C++ Maxine) to a UDP/shared-memory stream, to a small custom Live Link source plugin, to AnimGraph with IK Rig retargeting, copying the ZED plugin's structure. This is also where occlusion prediction and foot lock filters would live.

### Gaps
- Bridge repositories for RTMPose or SMPL into UE5 (searches blocked by the budget); the Epic NNE page did not state supported runtimes or GPU backends.

---

## 6. Epic's own tooling up to UE 5.9

### Takeaway
Epic has a markerless body solve from mono video (MetaHuman Animator Markerless Motion Capture, free on Fab), but it is offline, Beta in 5.9, one performer, static camera, Windows only. Live Link, Live Link Hub, Mocap Manager and Performance Capture are ingestion and recording tools that carry data from other sources and do not solve poses from video. Nothing from Epic meets the live, multi-person need.

### Cited Findings
- UE 5.9 release notes: Markerless Motion Capture (MetaHuman Animator plugin) turns single-camera video into full-body animation; it adds tilt correction and an SMPL-FN performer skeleton instead of SMPL-X; the notes state it is in Beta and "supports one performer, a static camera, and Windows only".; source: [UE 5.9 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)
- First release (June 2026, UE 5.8 or later): processing is local and offline, runs as batch passes, experimental at that time; Windows with DirectX 12; recommended hardware at least 16 physical cores and 8 GB VRAM GPU; multi-actor support untested; users report multi-passes can be very long.; source: [DigitalProduction](https://digitalproduction.com/2026/06/23/metahuman-gets-markerless-mocap/), [Epic forum thread](https://forums.unrealengine.com/t/epic-games-metahuman-animator-markerless-motion-capture-plugin/2729293.md)
- Epic documentation: generates body (or face and body) animation from standard video such as webcam footage; workflow goes through Capture Manager in Live Link Hub and the MetaHuman Performance Editor, exported as animation sequences; real-time face capture is described on a separate page.; source: [Mono video capture docs](https://dev.epicgames.com/documentation/fortnite/character-animation-from-mono-video-capture-in-unreal-engine-and-unreal-editor-for-fortnite)
- UE 5.9 announcement: the markerless plugin is free on Fab; the MetaHuman Animator pipeline can be driven by an AI agent or Python script.; source: [UE 5.9 announcement](https://www.unrealengine.com/news/unreal-engine-5-9-is-now-available)
- Live Link Hub: standalone application streaming animation from motion capture software into Unreal and UEFN, with recording and multi-editor streaming; the page names no webcam or markerless source.; source: [Live Link Hub](https://dev.epicgames.com/documentation/unreal-engine/live-link-hub-in-unreal-engine)
- Mocap Manager (part of the Performance Capture Workflow plugin): a panel to run a shoot; it works from Live Link subjects with the animation role and records takes; nothing about solving from video.; source: [Mocap Manager](https://dev.epicgames.com/documentation/unreal-engine/mocap-manager-in-unreal-engine)
- UE 5.9 status: the announcement and release notes pages refer to 5.9 as released; a 5.9 MegaJam Preview was published on 10 Nov 2026 (the forum also has a Preview 2 thread, date not read). The exact final release date was not found.; source: [UE 5.9 announcement](https://www.unrealengine.com/news/unreal-engine-5-9-is-now-available), [80.lv](https://80.lv/articles/unreal-engine-5-9-preview-is-out-it-was-built-with-ai/)
- Licence of the markerless plugin: free on Fab; terms not shown on pages read (MetaHuman licence terms presumably apply) [unverified].

### Inferences
- The Epic solver is useful as an offline reference for quality comparisons (and for its SMPL-FN skeleton convention), and Capture Manager/Live Link Hub are useful for takes, but not for the live mirror. Epic's markerless is a good "ground truth style" baseline for judging live solutions on recorded footage, even though the owner excluded offline passes from the product.
- Because the plugin could be driven by Python in 5.9, nothing in the notes suggests a live mode is coming; this is absence of evidence only.

### Gaps
- 5.9 Live Link or Live Link Hub changes (the 5.9 notes page was only partly readable); UE 5.9 final release date; commercial terms for the markerless plugin; any real-time body mode.

---

## 7. Ranked shortlist of building blocks (top 3) for our constraints

### Takeaway
1) NVIDIA Maxine AR SDK 3D Body Pose Estimation (with its own detection) as the primary tracker core, 2) rtmlib (RTMPose Halpe26 with feet, plus Sports2D as the live loop reference) as the open, no-licence-risk second core, 3) a custom Live Link source modelled on the ZED plugin, with VRM4U and Epic's OSC plugin as the quick receive path, as the Unreal-side block shared by both. MediaPipe4U and Epic's markerless plugin are baselines, not finalists.

### Cited Findings
- Rank 1, Maxine 3D Body Pose Estimation: only ready-made SDK found with 77-joint rotations, root pose, contact IK against foot sliding, multi-person boxes and Blackwell listed (cc 12.0). Cons: delayed 3D output, no person detection inside the feature, closed licence, no Unreal plugin.; source: [Appendix B](https://docs.nvidia.com/maxine/ar/latest/Appendices/B3DBodyPoseKeypointFormat.html), [Features](https://docs.nvidia.com/maxine/ar/latest/API/Architecture/features.html), [Install](https://docs.nvidia.com/maxine/ar/latest/WindowsARSDK/InstalltheARSDK.html)
- Rank 2, rtmlib plus Sports2D pattern: Apache-2.0 and BSD-3, real-time multi-person with feet, easy to run on the 5090 and the 5060 laptop; 2D keypoints so it needs a 3D lifting or IK stage.; source: [rtmlib](https://github.com/Tau-J/rtmlib), [Sports2D](https://github.com/davidpagnon/Sports2D)
- Rank 3, Unreal-side transport: Live Link custom source (Epic recommends it for custom protocols) with ZED plugin as template; VRM4U (MIT, UE 5.8) VMC receiver and Epic OSC plugin as fast route to a first dancer on screen.; source: [Live Link](https://dev.epicgames.com/documentation/unreal-engine/live-link-in-unreal-engine), [ZED Live Link](https://docs.stereolabs.com/livelink/livelink-ue5/), [VRM4U](https://github.com/ruyo/VRM4U)
- Baselines, not finalists: MediaPipe4U (single-person baseline, expiring free licence), Epic Markerless Mocap (offline, one performer).; source: [MediaPipe4U](https://github.com/endink/Mediapipe4u-plugin), [UE 5.9 notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)

### Inferences
- Maxine and rtmlib give two independent tracker cores to compare under the same Unreal receiver, which suits the head-to-head test. The ranking is my judgement from documentation only; no building block has been seen running in front of our camera setup.
- Licences to resolve before purchase: NVIDIA (AI Enterprise / AI for Media terms, kiosk wording), XR Animator and FreeMoCap if ever used, MediaPipe4U paid edition.

### Gaps
- No hands-on speed or accuracy numbers for 5 people on any option; no independent Maxine body quality reports; NVIDIA commercial price; several searches not run because the search budget was exhausted (listed in the Brief).
