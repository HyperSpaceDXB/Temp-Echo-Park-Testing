# Practitioner evidence: live full-body avatar puppeteering from a single webcam (as of 18 Dec 2026)

## Brief

Topic: what practitioners actually use and report, as of December 2026, for LIVE full-body avatar puppeteering from ONE RGB webcam (interactive installations, live events, full-body VTubing, dance mirrors), especially into Unreal Engine.

Objective: an evidence file of real projects and first-hand reports from 2025 and 2026 (tracking stack, number of people, quality, what went wrong, what they would choose again), then an independent top 3 of end-to-end solutions for Echo Park, each with its evidence and the strongest argument against it.

Echo Park constraints used throughout: UE 5.9; one RGB webcam (1080p60 or 4K30); live only, no second pass; 4 to 5 guests side by side at about 2.5 to 5 m; arms, legs, torso, spine, head direction and feet (heel and toe direction, no sliding) must be right; pose only, each dancer stays on its mark; occlusion bridged by prediction and interpolation; studio lighting; one RTX 5090 (32 GB) that also renders the scene; no licence limit but licence and cost must be recorded.

Key questions:
1. Documented installations and products where on-screen characters copy visitors live from one RGB camera.
2. First-hand 2025 to 2026 comparisons of open models, free SDKs and paid tools for live use.
3. Mesh-recovery models running live on RTX 4090 or 5090, and streaming into Unreal, Unity or Blender.
4. Failure reports for live single-camera multi-dancer mocap, and fixes that worked.
5. VTubing and VRChat community view of the best webcam full-body tool in late 2026.
6. Is one approach clearly ahead for our case, or is the target not achievable at high quality? Plus my independent top 3.

Method note: 41 web searches and fetches, stopped when the shared search budget ran out (see Gaps). Many search results returned only stored copies of pages; retrieval dates are given where the tool showed them. No page contained instructions addressed to an AI. Evidence from Reddit and YouTube could not be reached in this pass, so the "practitioner" layer is thinner than intended and leans on papers with stated hardware, vendor docs and trade press.

## Q1. Installations and products where characters copy visitors live from one RGB camera

### Takeaway
I found no documented 2025 to 2026 installation that drives 4 to 5 full-body 3D avatars live from a single RGB webcam at high quality. The documented multi-person live installations use depth cameras (Kinect, Orbbec), and the professional live markerless product (Move Live) uses 4 to 8 cameras and caps at 2 people. Single-RGB products that do exist (dance games, VTubing tools) are single-person or use the camera for scoring, not avatar puppeteering.

### Cited Findings
- Hokusai wave installation, Healthcare Pavilion, Expo 2025 Osaka (12 to 18 Aug 2025): visitor motion captured with a Kinect depth camera using skeleton tracking, up to six people at once, silhouettes and gestures drove forces on the wave. No problems or fixes described. [Utsubo case study, updated 24 Sep 2026](https://www.utsubo.com/blog/hokusai-interactive-installation)
- A TouchDesigner practitioner (Dean Cheesman, posted 17 Apr 2026) builds installations such as the NBA All-Star Game Experience and a large BetMGM installation on an Orbbec Femto Mega depth camera with point-cloud zones, not on RGB pose models. [Derivative community post](https://derivative.ca/community-post/tutorial/how-i-build-interactive-installations-depth-cameras-touchdesigner/74384)
- Move Live (Move AI), marketed for immersive installations and live events: 4 to 8 FLIR cameras, on-prem processing, up to 2 people at once, about 100 ms latency, UE5 plug-in, about 2 hours setup, walk-on walk-off use, price by contact only. Case studies: Nike Euro 2024 activations, Grimes at Coachella. [Move AI real-time page](https://move.ai/real-time); launch coverage [CG Channel, 27 Jun 2024](https://www.cgchannel.com/2024/06/move-ai-launches-aaa-quality-real-time-mocap-solution-move-live/)
- Just Dance 2026 Edition (Oct 2025) added phone-camera body control. Ubisoft Paris trained its own 3D pose model on a volunteer dance dataset; it compares the player to the coach for scoring and names body parts that are off. No avatar puppeteering, and the page does not give a player limit for camera mode. [Xbox Wire Brazil, 14 Oct 2025](https://news.xbox.com/pt-br/2025/10/14/just-dance-2026-edition-va-com-as-maos-livres-com-o-novo-controle-por-camera/)
- Nuitrack (3DiVi) UE5 plug-in: SkeletonJoints sample shows several skeletons, maximum 6 tracked and 2 recommended because not all sensors handle bigger groups well (post of 12 Jun 2024, UE 5.4). Latest changelog entry v2026.1 (6 Jul 2026) adds an "AI Beta" tracking engine for lying and seated poses and fixes for wide-angle 3D sensors; nothing about RGB-only input. [Epic forum thread](https://forums.unrealengine.com/t/full-body-tracking-for-ue5-in-real-time-and-3d-sensors-support-nuitrack-plugin-fab/1331349/55); [Nuitrack changelog](https://github.com/3DiVi/nuitrack-sdk/blob/master/CHANGELOG.md)
- Epic's own mono-video body capture (MetaHuman Animator Markerless Motion Capture, UE 5.8, experimental, Windows only) accepts webcam video but processes it OFFLINE in batch; Epic calls it not production ready. [Epic docs](https://dev.epicgames.com/documentation/fortnite/character-animation-from-mono-video-capture-in-unreal-engine-and-unreal-editor-for-fortnite). At Unreal Fest 2026 (17 to 18 Jun 2026) a reviewer saw a demo that "wasn't 100% real-time" with a slight delay, judged the body capture very good on large movements, and saw two people captured. [Inven Global, 19 Jun 2026](https://www.invenglobal.com/articles/22949/motion-capture-with-just-a-camera-the-evolution-of-metahuman)
- Event "AR mirror" vendors describe generative AI on live video at 25 fps but do not name the tracking hardware or people limits. [Mirror Experience, modified 23 Nov 2026](https://mirror-experience.com/ar-mirror-events/); [Trzy X, Dec 2025](https://trzyx.in/blog/ai-interactive-installations/)

### Inferences
- The industry default for reliable multi-person live body tracking in public installations is still depth sensing or multiple cameras. Echo Park's single-RGB, 5-person, full-body-with-feet target is ahead of what anyone has documented in public. Treat it as R&D, not as buying a known product.
- Epic's camera body capture being offline in UE 5.8 is a signal that Epic itself does not yet ship live mono body capture. I found nothing showing this changed in UE 5.9.

### Gaps
- No case study with numbers for a single-RGB multi-person avatar mirror (museum, theme park, arcade). Agency pages are marketing without tracking details.
- Could not reach Reddit, YouTube or Bilibili first-hand demos in this pass.

## Q2. First-hand comparisons of open models, free SDKs and paid tools (2025 to 2026)

### Takeaway
There is no independent head-to-head of these tools for LIVE multi-person use. The best independent comparison found (CalTennis, Jun 2026) covers offline video methods and finds no single winner, with feet the weakest part. Paid single-camera products are either offline cloud tools or rated only "fair" on webcam; none of the paid tools offers single-camera live multi-person streaming into UE.

### Cited Findings
- CalTennis benchmark (arXiv 2606.20542, 18 Jun 2026) compared PromptHMR, WHAM, GVHMR, TRAM and GENMO on large multi-view tennis data. No single model is best: PromptHMR best on pose and PA-MPJPE (84 mm), WHAM best on foot velocity (0.72 m/s versus 2.49 to 6.65 for others), GENMO most stable, GVHMR best runtime-accuracy trade-off, PromptHMR slowest. Foot contact was inconsistent across frames and views; feet and hands disagree most, especially under partial occlusion. [arXiv 2606.20542](https://arxiv.org/pdf/2606.20542)
- StraySpark indie comparison (24 Mar 2026), no test rig stated: Rokoko Video is real-time and local but body quality "fair" on a webcam alone; Move.ai and DeepMotion are cloud and offline (DeepMotion has a limited real-time mode, up to 4 people on Pro); Move.ai recently added two-person capture; multi-person capture called significantly harder. Recommends 1080p (4K did not help much), camera at chest height 2 to 3 m away, even front light. Prices: Rokoko Video Plus $20 per month, Pro $40; DeepMotion low double digits per month; Move.ai credit-based. [StraySpark blog](https://www.strayspark.studio/blog/ai-mocap-indie-developers-2026-comparison)
- NVIDIA Maxine AR SDK (docs updated 22 Sep 2026): current "3D Body Pose Estimation" gives 77 keypoints in 2D and 3D camera space, rest pose, root pose and joint rotations, and takes caller-provided tracking boxes; the legacy 34-keypoint tracker supported multiple people. People limit, RTX 50 support and commercial terms are not stated on the page. [NVIDIA Maxine AR docs](https://docs.nvidia.com/maxine/ar/index.html)
- RTMW (arXiv 2407.08634) is a real-time multi-person 2D and 3D whole-body family (RTMW3D for 3D); a Hugging Face packaging of rtmpose3d is Apache-2.0. [arXiv RTMW](https://arxiv.org/abs/2407.08634); [rtmpose3d model card](https://huggingface.co/rbarac/rtmpose3d/blob/main/README.md)
- CoMotion (Apple, ICLR 2025): online multi-person 3D tracking from a single monocular stream, designed to track through occlusion; claims state-of-the-art pose accuracy and better multi-person tracking over time, no FPS figures. Model weights are licensed exclusively for research and exclude use in any commercial product or service. [Apple ML research](https://machinelearning.apple.com/research/comotion-concurrent-3d-motion); [LICENSE_MODEL.md](https://github.com/apple/ml-comotion/blob/main/LICENSE_MODEL.md)
- Multi-HMR 2 (NAVER LABS, arXiv 2606.14841, 12 Jun 2026): one DETR-style model that detects people, recovers camera-space meshes and tracks them, with tracking distilled from SAM2 memory features; speed and licence not stated on the abstract page. [arXiv 2606.14841](https://arxiv.org/abs/2606.14841)

### Inferences
- The offline world-frame video models (GVHMR, WHAM, PromptHMR, TRAM, GENMO) are the ones that get compared, and they are the wrong class for us: they need windows of frames and estimate global travel we do not need.
- For a live mirror, the real choice is between (a) fast per-frame mesh recovery per person, (b) fast multi-person 2D/3D keypoints plus our own IK, and (c) a joint multi-person online mesh model. Nobody has published a live head-to-head of these three classes, which is exactly what Echo Park's three-way bake-off would produce.

### Gaps
- No found first-hand live test of DeepMotion real-time, RADiCAL Live (status in 2026 not confirmed), Dollars MoCap or Meshcapade in a multi-person single-webcam setting. Dollars MoCap multi-person claims could not be checked.
- Maxine commercial licence terms and people limit: [unverified].

## Q3. Mesh-recovery models live on RTX 4090 or 5090, and streaming into engines

### Takeaway
Live mesh recovery is now possible for one person on a 5090 (Fast SAM 3D Body, about 65 ms per frame, MIT code, SAM licence allows commercial use), and multi-person online mesh recovery exists at about 15 FPS (Human3R). Window-based video models run at about 5 Hz with a 0.2 s added delay on a 4090. No one has published 5 people at 30 FPS or more alongside a game render.

### Cited Findings
- Fast SAM 3D Body (arXiv 2603.15603, 16 Mar 2026, USC, NVIDIA and Meta Reality Labs authors): up to 10.9x end-to-end speed-up over SAM 3D Body (which took several seconds per image, sub-FPS), about 65 ms per frame on an RTX 5090 in a live humanoid teleoperation demo from one RGB stream, MHR-to-SMPL conversion over 10,000x faster. [arXiv abstract](https://arxiv.org/abs/2603.15603); [paper HTML](https://arxiv.org/html/2603.15603v1); [Korben, 17 Mar 2026](https://korben.info/en/fast-sam-3d-body-ai-3d-scan-65ms.html)
- Its repo: MIT licence, TensorRT build scripts for the YOLO pose detector, MoGe encoder and backbone, RealSense capture scripts, single and multi-view SMPL stream publishers; no plain webcam script listed; no per-person or multi-person timing given. [GitHub yangtiming/Fast-SAM-3D-Body](https://github.com/yangtiming/Fast-SAM-3D-Body)
- SAM 3D Body weights are under Meta's SAM License, which per a mirror's model card permits commercial use royalty-free with trade-control and weapons restrictions; the bundled YOLO11m-pose copy is AGPL-3.0 and MoGe-2 is MIT. A Blender add-on (BlendCap) installs these weights; 1,633 downloads in the prior month. [Blendcap/sam-3d-body](https://huggingface.co/Blendcap/sam-3d-body). The official Meta page should be checked before relying on this.
- Human3R (ICLR 2026, arXiv 2510.06219): reconstructs multiple humans plus scene online in one forward pass at 15 FPS with an 8 GB memory footprint (inference GPU not named in the visible text); uses SMPL-X, which needs registration. [arXiv HTML](https://arxiv.org/html/2510.06219v1); [GitHub fanegg/Human3R](https://github.com/fanegg/Human3R)
- SMPL is patented and owned by Max-Planck-Gesellschaft; Meshcapade holds the exclusive licence to sub-license it for commercial use, terms by contact. [Meshcapade SMPL page](https://meshcapade.com/smpl)
- GVHMR made live with sliding-window inference (Switch-JustDance, arXiv 2511.17925): about 200 ms per frame (about 5 Hz) on an RTX 4090 with i9-13900K, interpolated to 10 to 15 Hz output, about 0.2 s constant added delay. [arXiv 2511.17925](https://arxiv.org/pdf/2511.17925v2)
- Rerun hosts a SAM 3D Body example with single and multi-view video processing; Linux plus NVIDIA GPU, gated checkpoints, no speed figures. [Rerun example](https://rerun.io/examples/video-image/sam3d_body)

### Inferences
- 65 ms for one person on a dedicated 5090 means 5 people in a shared GPU will not reach 30 FPS by brute force. A per-person crop batch on TensorRT might land near 10 to 20 FPS for 5 people [unverified estimate], so extrapolation between frames will carry much of the "live" feel, and latency will be above Move Live's 100 ms.
- Streaming path into UE for any Python model is the same: publish per-person joint rotations (or SMPL/MHR parameters converted to the UE skeleton) over UDP or Live Link, retarget with IK Retargeter and fix feet in Control Rig. No mature off-the-shelf UE Live Link plug-in for SAM 3D Body was found.

### Gaps
- No public measurements of SAM 3D Body or Fast SAM 3D Body with 4 to 5 people per frame, or with UE rendering on the same GPU.
- Human3R speed GPU, CoMotion speed, Multi-HMR 2 speed and licence: not found.
- No reports of 4DHumans, NLF or PromptHMR community real-time ports found in this pass.

## Q4. Failure modes for live single-camera multi-dancer mocap, and fixes that worked

### Takeaway
Reported problems match the expected list: unstable legs, one leg dragging the other, flying limbs when the body leaves frame, foot sliding and foot contact inconsistency under occlusion, and latency from smoothing. The fixes that practitioners actually ship are foot locking or ground-contact physics, cropping and framing the full body, smoothing with a delay budget, and, in professional live work, more cameras.

### Cited Findings
- Webcam Motion Capture full-body mode (review 28 Mar 2024): leg tracking usable but initially unstable; at some angles moving one leg moved the other; a fixed-lens Logitech C270 limited range; the tool offers a foot lock when knees leave frame to stop limbs flying off. [MoguraVR](https://www.moguravr.com/webcam-motion-capture-full-tracking/). Version 1.10.5 (Jun 2025) targeted reduced limb distortion and hand-head clipping. [80.lv, 10 Jun 2025](https://80.lv/articles/full-body-motion-tracking-for-vtubers-using-only-your-webcam)
- Foot sliding fixes in shipping tools: DeepMotion "Ground Contact" and "Physics Correction", Cascadeur AutoPhysics (both offline). [StraySpark, 24 Mar 2026](https://www.strayspark.studio/blog/ai-mocap-indie-developers-2026-comparison)
- Foot contact is inconsistent across frames and views for all five benchmarked models; WHAM's contact-aware refinement gave much lower foot velocity error. [CalTennis, Jun 2026](https://arxiv.org/pdf/2606.20542)
- Smoothing costs latency: the streaming GVHMR pipeline added about 0.2 s; smoothed input improved stability while fast dynamic input exposed high-frequency limits. [Switch-JustDance](https://arxiv.org/pdf/2511.17925v2)
- Depth-sensor vendors themselves recommend 2 people even when 6 are supported, because of group reliability. [Nuitrack on Epic forum](https://forums.unrealengine.com/t/full-body-tracking-for-ue5-in-real-time-and-3d-sensors-support-nuitrack-plugin-fab/1331349/55)
- Multi-person online trackers designed for occlusion (CoMotion, Multi-HMR 2 via SAM2 memory) exist precisely because frame-by-frame detection loses identity during overlap. [Apple](https://machinelearning.apple.com/research/comotion-concurrent-3d-motion); [arXiv 2606.14841](https://arxiv.org/abs/2606.14841)

### Inferences
- Identity swaps are largely avoidable for Echo Park by design: because guests stay on marks, assign identity by floor box (fixed image regions with a little margin) instead of by a tracker. This turns a 5-person problem into 5 constrained single-person problems, and is the single biggest lever available.
- Feet need an explicit live contact model: detect contact from heel and toe keypoint height and velocity, then lock the foot in Control Rig (two-bone IK plus a floor plane known from the fixed camera) and blend out on lift. Every source points at feet as the weakest output.
- Mark spacing and camera height matter more than model choice for occlusion: side-by-side placement with at least about 1.2 m between box centres, camera high enough to see feet past front-row hands [assumption, not tested].

### Gaps
- No first-hand write-up of identity swaps or limb flips with 4 to 5 dancers from one webcam was found.

## Q5. VTubing and VRChat view of the best webcam full-body tools in late 2026

### Takeaway
The community webcam full-body tools are single-person, MediaPipe-class, and treated as "good enough for casual streaming". The VRChat community still regards webcam full-body tracking as a budget option behind IMU or lighthouse trackers. Nothing from this scene transfers to 5 people at feet-level quality.

### Cited Findings
- XR Animator 0.36.0 (released 17 Oct, year not shown on page, assumed 2026): MediaPipe 0.10.21 noted in 0.33.2, a new lite body model trading quality for speed, GPU or CPU inference setting, VMC output including over WebSocket; no multi-person mention. [GitHub releases](https://www.github.com/ButzYung/SystemAnimatorOnline/releases)
- Webcam Motion Capture: full-body mode, 199 yen per month, good enough for casual streaming. [MoguraVR](https://www.moguravr.com/webcam-motion-capture-full-tracking/)
- Mediapipe VR Fullbody Tracking (open source) and Driver4VR are the known webcam routes into SteamVR full-body tracking. [ju1ce GitHub](https://www.Github.com/ju1ce/Mediapipe-VR-Fullbody-Tracking); VRChat wiki lists tracking types. [VRChat wiki](https://wiki.vrchat.com/wiki/Guides:Types_of_tracking)
- MocapForAll (multi-webcam, VMC and UE plug-ins, $119.99) shows its last update over 3 years ago on Steam. [Steam](https://store.steampowered.com/app/1759710)

### Inferences
- The VTubing tools are useful as a quick baseline to show guests' quality floor, not as a candidate for 5 people.

### Gaps
- Could not reach r/vtubers or r/VRChat threads for late-2026 consensus; buyer's-guide pages found were SEO lists without testing.

## Q6. Is one approach clearly ahead, is the target achievable, and my independent top 3

### Takeaway
No approach is clearly ahead, and nobody has documented the exact target. My candid read: 4 to 5 people from one webcam with clean arms, torso and head is achievable live; correct heel and toe direction with truly planted feet for all 5, every frame, is not achievable from the tracker alone and must be partly synthesised in Unreal (contact detection plus IK foot locking). Expect "convincing mirror" quality, not mocap-studio quality, and latency of roughly 100 to 200 ms end to end [estimate].

### Cited Findings
- Professional live markerless needs 4 to 8 cameras and caps at 2 people, about 100 ms. [Move AI](https://move.ai/real-time)
- Epic's mono body capture is offline and experimental in UE 5.8. [Epic docs](https://dev.epicgames.com/documentation/fortnite/character-animation-from-mono-video-capture-in-unreal-engine-and-unreal-editor-for-fortnite)
- Fastest documented single-person mesh recovery on a 5090: about 65 ms. [Fast SAM 3D Body](https://arxiv.org/abs/2603.15603)
- Multi-person online mesh at 15 FPS, 8 GB. [Human3R](https://arxiv.org/html/2510.06219v1)
- Feet are the weakest output across state-of-the-art monocular models. [CalTennis](https://arxiv.org/pdf/2606.20542)

### Independent top 3 for Echo Park

All three share the same front and back end so the bake-off isolates the tracker: one fixed camera mounted high and central, 1080p60 (better than 4K30 for latency and motion blur, and the StraySpark source found 4K did not help much), fast shutter under studio light; identity by floor box (fixed crop per mark); per-person One Euro or Kalman filter with short constant-velocity prediction to bridge occlusion; streaming per-person bone rotations over UDP or Live Link into UE 5.9; IK Retargeter onto the dancers; Control Rig foot contact detection and foot locking on a known floor plane; roots pinned to marks (pose only).

1. Fast SAM 3D Body on per-box crops, TensorRT, batched (mesh recovery per person).
   - Evidence: about 65 ms per frame on an RTX 5090 live from one RGB stream; MHR body model with feet; MIT code with TensorRT scripts; SAM licence allows commercial use royalty-free ([arXiv](https://arxiv.org/abs/2603.15603), [GitHub](https://github.com/yangtiming/Fast-SAM-3D-Body), [licence note](https://huggingface.co/Blendcap/sam-3d-body)). Mesh recovery gives bone rotations including twist directly, the most natural output for retargeting.
   - Licence and cost: code MIT; weights SAM License (free, commercial allowed, verify on Meta's page); swap the AGPL YOLO11 detector, which is not needed if crops come from fixed boxes. If converting to SMPL, SMPL needs a Meshcapade commercial licence ([Meshcapade](https://meshcapade.com/smpl)); stay in MHR to avoid it.
   - Strongest argument against: 65 ms is for one person on a GPU doing nothing else. Five people plus the UE render on the same 5090 may fall to about 10 to 15 FPS [unverified], adding latency and forcing heavy prediction, and per-frame models jitter without temporal context.

2. RTMW / RTMPose whole-body 2D keypoints (with heel and toe points) at 60 FPS per box, lifted to 3D (RTMW3D), solved to the skeleton with IK in Unreal (keypoint pipeline). Use NVIDIA Maxine 3D Body Pose (77 keypoints, joint rotations, caller-provided boxes) as the drop-in alternative backbone inside the same slot.
   - Evidence: RTMW is built for real-time multi-person 2D and 3D whole-body pose ([arXiv](https://arxiv.org/abs/2407.08634)); Apache-2.0 packaging exists ([HF](https://huggingface.co/rbarac/rtmpose3d/blob/main/README.md)); Maxine takes boxes and outputs rotations ([NVIDIA](https://docs.nvidia.com/maxine/ar/index.html)). This class is what VTubing tools use, the only class proven at 30 to 60 FPS on modest hardware.
   - Licence and cost: RTMW/MMPose Apache-2.0, free; Maxine free SDK, commercial terms [unverified].
   - Strongest argument against: keypoints carry no bone roll and have depth ambiguity, so limb flips, wrist and foot twist and forward-backward arm errors appear, and the IK solve can look robotic next to a mesh model. Quality ceiling is lower even if latency is best.

3. A joint multi-person online model: Human3R first, with Multi-HMR 2 or CoMotion as fallbacks (scene-level mesh recovery with built-in temporal tracking).
   - Evidence: Human3R reconstructs multiple people online at 15 FPS in 8 GB ([arXiv](https://arxiv.org/html/2510.06219v1)); CoMotion and Multi-HMR 2 are designed to keep people through occlusion ([Apple](https://machinelearning.apple.com/research/comotion-concurrent-3d-motion), [arXiv](https://arxiv.org/abs/2606.14841)). One forward pass for everyone, so cost does not grow per person, and temporal memory may handle overlaps better than per-box models.
   - Licence and cost: Human3R uses SMPL-X (commercial licence via Meshcapade, price by contact); CoMotion weights research-only ([licence](https://github.com/apple/ml-comotion/blob/main/LICENSE_MODEL.md)), so a commercial deal with Apple would be needed and may not be obtainable; Multi-HMR 2 licence unknown (earlier NAVER releases were non-commercial [unverified]).
   - Strongest argument against: 15 FPS is a research number on an unnamed GPU, whole-image models give each of 5 small people fewer pixels than a crop would, and the licence path for production is the weakest of the three.

Paid tools that did not make my top 3, and why: Move Live (multi-camera only, 2 people); DeepMotion and Move One/Move.ai single camera (cloud and offline); Rokoko Video (webcam body rated "fair", single person); Epic markerless (offline). Sources as cited above.

### Inferences
- If forced to bet on a single winner: option 1 for visual quality per dancer, with option 2's 60 FPS keypoints kept running alongside as a low-latency fallback and as the source for foot contact detection. A hybrid of 1 and 2 is likely where the bake-off ends.
- The GPU budget is a real risk on one shared 5090: reserve tracking compute in TensorRT, cap the UE render resolution during takes, and measure frame time with both running from day one.

### Gaps
- No live 5-person benchmark of any of the three exists; all speed numbers for 5 people are my extrapolation.
- Exact SAM License text not read on Meta's own page; RADiCAL, Dollars MoCap, Meshcapade live products and Maxine commercial terms not verified.
- Reddit, YouTube, Bilibili and Epic forum practitioner reports from late 2026 not reached because the shared search budget ran out.
