# Real-time keypoint pipelines for live multi-person webcam body tracking (December 2026)

## Brief

Topic: real-time 2D and 3D body KEYPOINT estimation pipelines for Echo Park (House of Hype, Dubai Mall). One RGB webcam, 4 to 5 guests side by side at about 2.5 to 5 m, live only, each guest drives an Unreal 5.9 dancer like a mirror. Pose only (no root travel). Must be right: arms, legs, torso and spine, head direction, feet (heel and toe direction, no foot sliding). Fingers and face not needed. Production GPU: one RTX 5090 (32 GB) that also renders Unreal. Dev GPU: RTX 5060 Laptop (8 GB). Windows 11. Licences unrestricted for the R&D but must be recorded. Parametric mesh recovery (SMPL, SMPL-X, MHR) is out of scope here except where used as a keypoint source.

Objective: a sourced comparison of keypoint-based options and of the best full stack (person detector + tracker + 2D pose + 3D lifting, or direct 3D keypoints), covering accuracy, speed on 5090-class and 5060-class GPUs, foot keypoints, failure modes in dance, licence and cost, ending with a ranked top 3 of keypoint-based stacks.

Key questions: (1) strongest real-time 2D estimators in Dec 2026; (2) direct 3D keypoint models and 2D-to-3D lifters, causality and latency, 5 people at 30 to 60 fps; (3) benchmark accuracy, especially feet, and which keypoint sets include feet; (4) speed and scaling with number of people (top-down vs one-stage); (5) robustness in dance; (6) getting bone rotations from keypoints (brief); (7) Windows deployment maturity; (8) licence and cost; (9) ranked shortlist.

Method and caveats: web research only (search plus fetch of primary pages: arXiv, GitHub READMEs, vendor docs), done 18 Dec 2026. Several pages were served from fetch-tool caches with retrieval dates between Sept and Dec 2026. No page read contained instructions addressed to an AI. Where I give my own speed estimates for the 5090 or 5060 they are labelled as inference: I found no measured multi-person keypoint benchmark on an RTX 5090 or 5060.

## 1. 2D estimators: strongest real-time options in December 2026

### Takeaway
For a body-plus-feet task, the December 2026 leaders are the RTMW / RTMPose family (MMPose, Apache 2.0 code, 133 COCO-WholeBody keypoints including 6 foot points, very fast) and, for maximum accuracy, the new heavy top-down models: Sapiens2 (Meta, April 2026, 308 keypoints) and RF-Keypoint (arXiv 11 Dec 2026, beats Sapiens-2B on COCO and COCO-WholeBody at about 40x fewer FLOPs, but code and licence not yet confirmed). The fast one-stage models (RTMO, DETRPose, YOLO26-pose) output only the 17 COCO keypoints, so they have no heel or toe points out of the box.

### Cited Findings
**RTMPose (MMPose, 2023)**
- RTMPose-m: 75.8% AP on COCO, 90+ FPS on an Intel i7-11700 CPU and 430+ FPS on a GTX 1660 Ti. RTMPose-l: 67.0% AP on COCO-WholeBody at 130+ FPS. RTMPose-s 72.2% AP and 70+ FPS on Snapdragon 865. [arXiv 2303.07399](https://arxiv.org/abs/2303.07399)
- Model zoo figures quoted by a practitioner article (originally OpenMMLab 2023), per person crop: t 68.5 AP / 1.1 ms GPU; s 72.2 / 1.4 ms; m 75.8 / 2.3 ms; l 76.5 / 3.5 ms; x 78.8 AP at 384x288. [Fora Soft, May 2026, updated Nov 2026](https://www.forasoft.com/learn/ai-for-video-engineering/articles-ai/openpose-mediapipe-rtmpose-pose-tracking)

**RTMW and RTMW3D (MMPose, arXiv July 2024)**
- COCO-WholeBody v1.0, AP whole / body / foot: RTMW-l 384x288 70.1 / 76.1 / 79.3; RTMW-x 384x288 70.2 / 76.3 / 79.6; RTMW-l 256x192 66.2 / 74.3 / 76.3; RTMW-m 256x192 58.0 / 67.6 / 67.1. For comparison at 384x288: DWPose-l 66.5 / 72.2 / 70.4; RTMPose-l 64.8 / 71.2 / 69.3. The fetch tool warned that table headers were misaligned in the HTML, so the foot column mapping is inferred from header order. [arXiv 2407.08634](https://arxiv.org/html/2407.08634v1)
- CPU (ONNX Runtime, no flip) latency: RTMW-l 256x192 35.3 ms (7.9 GFLOPs); RTMW-l 384x288 47.6 ms (17.7 GFLOPs); HRNet-w48+DARK 150.8 ms. No GPU timing in the paper. [arXiv 2407.08634](https://arxiv.org/html/2407.08634v1)
- Ablation: adding PAFPN plus HEM raises foot AP from 71.5 to 74.8 on the RTMPose-l base. [arXiv 2407.08634](https://arxiv.org/html/2407.08634v1)

**DWPose (IDEA Research, 2023)**
- DWPose-l 384x288 whole-body AP 66.5, foot AP 70.4 (from the RTMW comparison table). RTMW beats it on every column except face. [arXiv 2407.08634](https://arxiv.org/html/2407.08634v1)

**ViTPose and ViTPose++ (2022, 2023)**
- ViTPose++ COCO val AP (256x192): S 75.8, B 77.0, L 78.6, H 79.4. Throughput: S 1,439 fps, B 944 fps, L 411 fps, H 241 fps on one A100 at batch 64. Trained with mixture-of-experts over COCO, AIC, MPII, COCO-WholeBody, AP-10K and APT-36K. [arXiv 2212.04246](https://ar5iv.labs.arxiv.org/html/2212.04246)
- ViTPose (original): 79.1 AP (H, val), 80.9 AP (G, test-dev). [Fora Soft](https://www.forasoft.com/learn/ai-for-video-engineering/articles-ai/openpose-mediapipe-rtmpose-pose-tracking)
- rtmlib now ships ViTPose variants alongside RTMPose, RTMW, RTMO and DWPose. [rtmlib GitHub](https://github.com/Tau-J/rtmlib)

**Sapiens and Sapiens2 (Meta)**
- Sapiens2 initial release 24 April 2026; sizes 0.1B, 0.4B, 0.8B, 1B, 1B-4K (1.607B params), 5B. The pose task predicts 308 whole-body keypoints. Most models are trained at 1024x768. The README gives no speed numbers, no lite variants and no COCO numbers. [Sapiens2 README](https://raw.githubusercontent.com/facebookresearch/sapiens2/main/README.md); release coverage: [MarkTechPost, 27 Apr 2026](https://www.marktechpost.com/2026/04/27/meta-ai-releases-sapiens2-a-high-resolution-human-centric-vision-model-for-pose-segmentation-normals-pointmap-and-albedo/)
- Sapiens (v1) 2B reference: 82.2 AP COCO and 74.5 AP COCO-WholeBody (as quoted by RF-Keypoint). [arXiv 2612.15952](https://arxiv.org/abs/2612.15952)

**RF-Keypoint (arXiv 2612.15952, submitted 11 Dec 2026)**
- Top-down pure ViT on a general web-pretrained backbone, native aspect ratio crops, Gaussian-mixture density per keypoint. Largest model: 82.4 AP COCO (vs Sapiens-2B 82.2) with about 40x fewer FLOPs; 75.9 AP COCO-WholeBody (vs Sapiens-2B 74.5). All models run in real time on a T4; the smallest reaches 61.0 COCO-WholeBody AP at about 1 ms per crop. Code, weights and licence are not stated on the abstract page. [arXiv 2612.15952](https://arxiv.org/abs/2612.15952)

**CIGPose (arXiv 2603.09418, March 2026)**
- CIGPose-x 67.0 COCO-WholeBody AP, 67.5 with UBody. No body or foot breakdown and no speed on the abstract page. Code at github.com/53mins/CIGPose; licence not stated. [arXiv 2603.09418](https://arxiv.org/abs/2603.09418). On whole-body AP this is below RTMW-x 384 (70.2).

**One-stage models (no per-person crop loop)**
- RTMO-l: 74.8% AP COCO val2017 at 141 FPS on one V100; about 9x faster than other one-stage methods with the same backbone. [arXiv 2312.07526](https://arxiv.org/abs/2312.07526)
- DETRPose (arXiv 2506.13027), latency on RTX A5500, TensorRT FP16, 640x640, COCO val: S 67.0 AP 2.39 ms; M 69.4 AP 3.47 ms; L 72.7 AP 4.66 ms; X 73.3 AP 7.36 ms. CrowdPose test AP X 75.1. In the same table: RTMO S 67.6 / 2.55 ms, M 71.0 / 3.51 ms, L 72.4 / 4.89 ms; ED-Pose R50 71.6 AP and GroupPose R50 71.5 AP at about 68 to 70 ms (measured at 800x1300, not directly comparable); YOLOv8-X-pose 67.3 / 5.23 ms; YOLO11-X-pose 67.2 / 4.93 ms. Code at github.com/SebastianJanampa/DETRPose; licence not stated in the paper. [arXiv 2506.13027](https://arxiv.org/html/2506.13027)
- YOLO26-pose (current Ultralytics docs): n 56.9, s 62.9, m 68.8, l 70.3, x 71.7 mAP pose 50-95; GPU latency 0.45 to 1.93 ms (RTX PRO 6000, TensorRT 11.5 FP16, excluding pre-processing and NMS). 17 COCO keypoints by default. The docs also link an "unreleased YOLO27 preview". [Ultralytics pose docs](https://docs.ultralytics.com/tasks/pose)
- RT-DETR-based pose: no separate official Ultralytics or Baidu RT-DETR pose model found this pass; DETRPose is the closest real-time DETR-style pose model I found.

**MediaPipe Pose Landmarker (BlazePose GHUM)**
- 33 landmarks including left/right heel (29, 30) and foot index or toe (31, 32); world landmarks in metres with hip-midpoint origin; `num_poses` option (default 1); Lite, Full and Heavy bundles with 256x256 landmarker input; listed platforms Web, Android, iOS, macOS, Python, Flutter, with no Windows GPU mention. [Google AI Edge docs](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker?tab=Python)
- A 2026 GitHub issue reports GPU giving no speed-up on macOS; a maintainer measured about 42 to 80 FPS on GPU vs 28 to 37 FPS on CPU (single person, heavy model, version 0.10.35). Support staff described parts of the pose stack as legacy. [mediapipe issue 6041](https://github.com/google-ai-edge/mediapipe/issues/6041)
- No COCO AP has been published for MediaPipe Pose. [Fora Soft](https://www.forasoft.com/learn/ai-for-video-engineering/articles-ai/openpose-mediapipe-rtmpose-pose-tracking)

**OpenPose, AlphaPose, MoveNet MultiPose**
- AlphaPose 73.3 AP COCO test-dev; OpenPose has no headline AP and sits below modern top-down models. [Fora Soft](https://www.forasoft.com/learn/ai-for-video-engineering/articles-ai/openpose-mediapipe-rtmpose-pose-tracking)
- MoveNet MultiPose: not re-checked this pass. [unverified] 17 keypoints, up to 6 people, TF Lite, aimed at mobile, not competitive in accuracy.

**NVIDIA Maxine Body Pose NIM (commercial, keypoint based)**
- Runs a pose model once per tracked body, so fps scales roughly as 1/N. Single body at 1080p: about 97 FPS on RTX PRO 6000 Blackwell Server, about 71 on L40S. At 8 bodies per frame no tested GPU reaches 30 FPS. RTX 4090 and 5090 are not benchmarked. [NVIDIA docs](https://docs.nvidia.com/nim/maxine/body-pose/latest/performance-results.html). Keypoint count and 3D output are not stated on that page.

### Inferences
- For feet, the only well-documented fast option is the COCO-WholeBody family (RTMW, DWPose, RTMPose whole-body) and successors. RTMW-x 384 has the best published foot AP I found (79.6). Sapiens2 (308 points) and RF-Keypoint likely match or beat it on overall accuracy, but foot AP and real speed are unpublished.
- One-stage models would need retraining on a foot-inclusive keypoint set (Halpe 26, or COCO-WholeBody body plus feet = 23) to meet the feet requirement. [unverified] Ultralytics pose training accepts custom keypoint counts.
- ED-Pose and GroupPose are set aside: about 70 ms per image at native resolution.

### Gaps
- No public foot AP for Sapiens2, RF-Keypoint, ViTPose++ whole-body (the page was cut off) or CIGPose.
- RF-Keypoint code release and licence unknown at 18 Dec 2026. [unverified inference from author names] the authors appear to be the Roboflow RF-DETR team.
- MoveNet MultiPose and AlphaPose were not re-checked for 2026 updates.

## 2. 3D keypoints: direct 3D models and 2D-to-3D lifters

### Takeaway
RTMW3D is the only mature, fast, multi-person direct 3D whole-body keypoint model with feet; it gives root-relative 3D in the same forward pass as 2D. MeTRAbs and NLF give stronger metric 3D but their weights are non-commercial and no speed is published. The best-known lifters (MotionBERT, MotionAGFormer-B/L, TCPFormer, PoseMamba) are trained on 243-frame bidirectional windows, which cannot be used live as published; they must be run causally (last-frame output) or retrained causal. Small causal lifters now exist (Dec 2026). Compute is not the bottleneck for 5 people.

### Cited Findings
- RTMW3D: trained on 14 2D datasets plus H3WB, UBody and DNA-rendering; x and y in SimCC space, z predicted as an offset from a root keypoint (root-relative); one inference gives both 2D and 3D. H3WB MPJPE: RTMW3D-l 0.056, RTMW3D-x 0.057 (normalised units, no unit stated) vs JointFormer 0.088. COCO-WholeBody foot AP: RTMW3D-l 77.1, RTMW3D-x 76.6. [arXiv 2407.08634](https://arxiv.org/html/2407.08634v1)
- rtmlib supports RTMW3D (133 keypoints, 3D). [rtmlib GitHub](https://github.com/Tau-J/rtmlib). RTMW3D is also packaged on Hugging Face under Apache 2.0 by a third party. [HF rbarac/rtmpose3d](https://huggingface.co/rbarac/rtmpose3d/blob/main/README.md)
- MeTRAbs: TensorFlow SavedModels plus an experimental PyTorch model (EfficientNetV2-L, 384 px, 28 datasets); many skeleton conventions selectable (COCO, SMPL, H36M named); returns per-detection 2D and 3D poses; code MIT, models non-commercial due to training-dataset licences; latest news entry Aug 2023; no FPS published. [MeTRAbs GitHub](https://github.com/isarandi/metrabs)
- NLF (NeurIPS 2024): code MIT, models "for noncommercial research use"; no speed figures on the README. [NLF GitHub](https://github.com/isarandi/nlf)
- BlazePose world landmarks: metres, hip-midpoint origin, 33 points with heel and toe. [Google AI Edge docs](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker?tab=Python)
- MotionAGFormer (WACV 2024): XS T=27, 2.2M params, 45.1 mm H36M MPJPE with detected 2D; S T=81, 4.8M, 42.5 mm; B T=243, 11.7M, 38.4 mm; L T=243, 19.0M, 38.4 mm (322M MACs per frame). MotionBERT T=243, 42.5M params, 39.2 mm (719M MACs per frame). The model predicts the whole sequence with temporal attention over all frames; no causal masking is described. [arXiv 2310.16288](https://ar5iv.labs.arxiv.org/html/2310.16288)
- TCPFormer and PoseMamba-L both use 243-frame windows. On a fitness benchmark with RTMPose 2D input: PA-MPJPE 70.89 mm (TCPFormer) and 71.14 mm (PoseMamba-L); with YOLO-Pose input 93.61 and 84.32 mm. PoseMamba-L is lighter (6.7M params, 115M MACs per frame vs 35.1M and 449M) with linear temporal cost. TCPFormer underestimates rapid motion amplitude. Distal joints (wrists, ankles) carry the largest errors. [arXiv 2611.02929, Nov 2026](https://arxiv.org/html/2611.02929)
- "Small Lifters Suffice" (arXiv 2612.08494, 8 Dec 2026): causal 0.63M-parameter GraphMLP variant with short history and a velocity head for short-horizon forecasting; shrinking GraphMLP 16x and VideoPose3D 39x barely changed cross-dataset error; label-free online adaptation at 5 to 51 ms per frame on one CPU thread; best causal cross-dataset error 85.5 mm; code "will be made publicly available". [arXiv 2612.08494](https://arxiv.org/abs/2612.08494)
- CAST (arXiv 2610.14856, Oct 2026): monocular video to joint rotations for a target skeleton of different topology; causal CAST-B runs at over 51 FPS on one A100 including image encoding; code github.com/fankewen/CAST, licence not stated, no accuracy numbers on the abstract page. [arXiv 2610.14856](https://arxiv.org/abs/2610.14856)
- OnlineHMR (March 2026) shows the field moving to causal, KV-cache video models, but it is mesh-based and out of scope here. [arXiv 2603.17355](https://arxiv.org/abs/2603.17355)

### Inferences
- Latency of a centred non-causal window is half the window: T=243 centred at 60 fps adds about 2 s; T=81 about 0.67 s; T=27 about 0.22 s. Live use therefore needs causal operation (predict the newest frame from a past-only window), which adds near zero latency but loses accuracy unless the model is retrained causally. Own arithmetic.
- Compute is trivial: MotionAGFormer-L at 322M MACs per frame for 5 people is about 1.6 GMAC per frame, small on an RTX 5090 (own estimate). Any of these lifters can run for 5 people at 60 fps; the limits are causality and dance accuracy, not speed.
- Standard lifters use the 17-joint Human3.6M skeleton, which has no heel or toe. For feet, either use RTMW3D's 133-point output directly or train a lifter on H3WB or other foot-inclusive 3D data.
- A causal lifter with a forecasting head (as in 2612.08494) matches the project's plan to bridge occlusion with prediction and interpolation.

### Gaps
- No published FPS for MeTRAbs, NLF or RTMW3D on any GPU. [unverified] my recollection is that NLF reports high batched throughput on an A100; not confirmed this pass.
- KTPFormer, D3DP and PoseFormerV2 were not re-checked. [unverified] D3DP uses diffusion with multiple hypotheses and is unlikely to be real time.
- No benchmark of any lifter on dance (AIST++) under causal operation was found.

## 3. Accuracy and foot keypoint sets

### Takeaway
Best published foot AP: RTMW-x 384x288 at 79.6 on COCO-WholeBody, well above DWPose-l (70.4) and RTMPose-l (69.3). Keypoint sets with feet: COCO-WholeBody 133 (heel, big toe, small toe per foot), Halpe 26 (same 6 foot points), BlazePose 33 (heel and one toe point per foot), Sapiens/Goliath 308. COCO 17 and Human3.6M 17 have no feet.

### Cited Findings
- Foot AP figures as listed in section 1. [arXiv 2407.08634](https://arxiv.org/html/2407.08634v1)
- RF-Keypoint largest model 82.4 AP COCO and 75.9 COCO-WholeBody; Sapiens-2B 82.2 / 74.5. [arXiv 2612.15952](https://arxiv.org/abs/2612.15952)
- rtmlib lists RTMPose models with 17, 21 (hand), 26 (Halpe) and 133 keypoints. [rtmlib GitHub](https://github.com/Tau-J/rtmlib)
- BlazePose: 33 landmarks with heel and foot index. [Google AI Edge docs](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker?tab=Python)
- Sapiens2: 308 whole-body keypoints. [Sapiens2 README](https://raw.githubusercontent.com/facebookresearch/sapiens2/main/README.md)
- RTMW3D H3WB MPJPE 0.056 (l). [arXiv 2407.08634](https://arxiv.org/html/2407.08634v1)
- Monocular lifters show the largest errors at wrists and ankles. [arXiv 2611.02929](https://arxiv.org/html/2611.02929)
- ViTPose++-H 79.4 COCO val; RTMO-l 74.8; DETRPose-X 73.3; YOLO26x-pose 71.7 mAP. [arXiv 2212.04246](https://ar5iv.labs.arxiv.org/html/2212.04246), [arXiv 2312.07526](https://arxiv.org/abs/2312.07526), [arXiv 2506.13027](https://arxiv.org/html/2506.13027), [Ultralytics docs](https://docs.ultralytics.com/tasks/pose)

### Inferences
- Three points per foot (heel, big toe, small toe) give foot pitch, yaw and some roll, plus a velocity signal for detecting a planted foot. Own reasoning. The Halpe 26 contents (6 foot points) are from general knowledge [unverified this pass].

### Gaps
- 3DPW numbers for keypoint-only pipelines were not collected. No published dance-specific foot accuracy for any model.

## 4. Speed and multi-person scaling on 5090 and 5060 class GPUs

### Takeaway
No measured RTX 5090 or 5060 numbers exist for these pipelines in the sources found. Published per-crop GPU latencies (about 1 to 4 ms on older or mid-range GPUs) and batching suggest a top-down stack for 5 people is comfortably real time on a 5090, even while Unreal renders. Top-down cost grows linearly with people; one-stage cost is flat.

### Cited Findings
- Two-stage top-down methods slow down as the number of people grows; RTMO is one-stage to avoid this. [arXiv 2312.07526](https://arxiv.org/abs/2312.07526)
- RTMPose per-crop GPU latency: s 1.4 ms, m 2.3 ms, l 3.5 ms (quoted model zoo, older GPU). [Fora Soft](https://www.forasoft.com/learn/ai-for-video-engineering/articles-ai/openpose-mediapipe-rtmpose-pose-tracking)
- ViTPose++ B 944 fps, L 411 fps, H 241 fps per crop on A100 at batch 64. [arXiv 2212.04246](https://ar5iv.labs.arxiv.org/html/2212.04246)
- YOLO26x-pose 1.93 ms per image (RTX PRO 6000, TensorRT FP16). [Ultralytics docs](https://docs.ultralytics.com/tasks/pose)
- DETRPose-X 7.36 ms, RTMO-L 4.89 ms per image (RTX A5500, TensorRT FP16). [arXiv 2506.13027](https://arxiv.org/html/2506.13027)
- RF-Keypoint smallest model about 1 ms per crop on a T4. [arXiv 2612.15952](https://arxiv.org/abs/2612.15952)
- NVIDIA Maxine: per-body cost about 6 ms (B200) to 38 ms (A10G), linear in bodies. [NVIDIA docs](https://docs.nvidia.com/nim/maxine/body-pose/latest/performance-results.html)
- rtmlib PoseTracker runs the detector every N frames and tracks in between, cutting detector cost. [rtmlib GitHub](https://github.com/Tau-J/rtmlib)

### Inferences (own estimates, unverified)
- RTX 5090, 5 people at 60 fps (16.7 ms frame): person detector (YOLOX / RTMDet / RF-DETR) about 2 to 4 ms, less if run every Nth frame; RTMW-x 384 or RTMW3D-x on a batch of 5 crops with TensorRT FP16 about 3 to 8 ms; causal lifter under 1 ms; filter and IK under 1 ms. Roughly 6 to 13 ms GPU time, which must share the GPU with Unreal (use a separate CUDA stream or process and measure). Sapiens2-0.4B at 1024x768 for 5 crops is likely tens of ms and may only reach 30 fps; 1B and above likely not real time for 5 people while rendering.
- RTX 5060 Laptop (8 GB): RTMW-l / RTMW3D-l for 5 people should reach 30 fps; Sapiens2 above 0.4B is unlikely to fit next to the Unreal editor.
- At 5 people the linear top-down cost is small in absolute terms; one-stage scaling matters only for much bigger groups.

### Gaps
- No public RTX 5090 or 5060 benchmark of RTMW, RTMW3D, Sapiens2, ViTPose++, MeTRAbs or NLF. Measuring these should be the first R&D step.

## 5. Robustness in dance

### Takeaway
Evidence specific to dance is thin. General findings: 2D detector errors propagate into 3D; self-occlusion and unusual poses are hardest; temporal lifters underestimate fast motion; raw keypoints jitter by a few pixels and need a causal filter; ankles and wrists carry the largest errors; heavy occlusion accuracy is still low for every model. Left/right swaps and back-to-camera are not quantified in the sources found.

### Cited Findings
- Floor-supported and inverted poses are hardest due to self-occlusion; 2D detector errors propagate into lifted 3D; YOLO-Pose input gave the largest errors; TCPFormer underestimates rapid motion; isolated misdetections cause spikes. [arXiv 2611.02929](https://arxiv.org/html/2611.02929)
- Raw keypoints jitter about 3 to 4 px on a still subject (illustrative, not measured); a One-Euro filter per keypoint is recommended; single-camera depth is an estimate. [Fora Soft](https://www.forasoft.com/learn/ai-for-video-engineering/articles-ai/openpose-mediapipe-rtmpose-pose-tracking)
- The One-Euro filter is causal and suits real time. [arXiv 2611.02929](https://arxiv.org/html/2611.02929)
- On OCHuman (heavy occlusion) DETRPose scores only 42 to 46 AP, so heavy-occlusion accuracy remains low even for modern models. [arXiv 2506.13027](https://arxiv.org/html/2506.13027)

### Inferences
- Side-by-side guests at 2.5 to 5 m mostly overlap when arms cross into a neighbour's box. Because the dancers are pose-only, tracking IDs can be bound to the marked floor boxes, which makes ID switches easy to detect and reject.
- [unverified, no source found] Back-to-camera views cause left/right confusion in 2D estimators; the usual fixes are temporal continuity checks on hip and shoulder lines and a lifter that sees history.
- Studio lighting with a short shutter (for example 1/500 s or faster) should cut motion blur, which helps every model.

### Gaps
- No paper or practitioner benchmark found that measures left/right swaps, back-to-camera or crossing on dance footage for RTMW, Sapiens2 or YOLO26.

## 6. From keypoints to bone rotations (brief)

### Takeaway
Keypoints fix swing (bone direction) but not twist around the bone axis for upper arm, forearm, thigh, shin and spine. Practical systems recover twist from extra points (hand and foot keypoints, shoulder and hip lines), from IK with joint limits and pole targets, or from a learned twist estimate (HybrIK style).

### Cited Findings
- HybrIK solves swing analytically from 3D joints; twist is not determined by keypoints and is regressed by a network from image cues; it improved 3DPW MPJPE by 13.2 mm over prior work. [arXiv 2011.14672](https://arxiv.org/abs/2011.14672)
- CAST predicts rotations for target skeletons by combining learned local rotations with corrections from predicted global bone directions; causal variant over 51 FPS on A100. [arXiv 2610.14856](https://arxiv.org/abs/2610.14856)

### Inferences
- With COCO-WholeBody 133: forearm twist from hand keypoints (wrist plus finger bases), foot yaw and roll from heel, big toe and small toe, head yaw from nose, eyes and ears, spine twist from shoulder line vs hip line. Upper arm and thigh twist remain underdetermined and need IK pole targets (elbow and knee positions) or a learned model.

### Gaps
- Not covered in depth; the Unreal researcher owns retargeting.

## 7. Deployment maturity on Windows

### Takeaway
rtmlib is the lightest route (Apache 2.0, no mmcv, ONNX Runtime / OpenVINO / TensorRT backends, PoseTracker for webcam) but has no tagged releases. MMPose itself has had no PyPI release since July 2024. Ultralytics is the most polished package (export to ONNX and TensorRT) but AGPL. MediaPipe Tasks lists no Windows GPU path. MeTRAbs is TensorFlow-first and unmaintained since 2023.

### Cited Findings
- rtmlib: Apache-2.0; backends opencv, onnxruntime, openvino, tensorrt; models RTMPose, RTMO, RTMW, DWPose, RTMW3D, ViTPose; detectors YOLOX, RF-DETR, RTMDet; PoseTracker with det_frequency; 96 commits, no releases listed; no explicit Windows statement. [rtmlib GitHub](https://github.com/Tau-J/rtmlib); a PyPI package exists (0.0.9 seen). [PyPI](https://pypi.org/project/rtmlib/0.0.9/)
- MMPose latest PyPI release 1.3.2 (July 2024). [Fora Soft](https://www.forasoft.com/learn/ai-for-video-engineering/articles-ai/openpose-mediapipe-rtmpose-pose-tracking)
- YOLO26-pose timings use TensorRT 11.5 FP16 (GPU) and ONNX Runtime 1.32 (CPU). [Ultralytics docs](https://docs.ultralytics.com/tasks/pose)
- MediaPipe Pose Landmarker platforms: Web, Android, iOS, macOS, Python, Flutter. [Google AI Edge docs](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker?tab=Python)
- MeTRAbs: TensorFlow SavedModel with an experimental PyTorch port; last news Aug 2023. [MeTRAbs GitHub](https://github.com/isarandi/metrabs)

### Inferences
- Plan for ONNX export of RTMW / RTMW3D and a TensorRT engine built per GPU (both target GPUs are Blackwell, so a recent TensorRT is needed [unverified version requirement]). Either a C++ ONNX Runtime / TensorRT runtime inside an Unreal plugin, or a separate Python process sending keypoints over shared memory or UDP, is workable.

### Gaps
- No first-hand report found of RTMW3D with TensorRT on Blackwell consumer GPUs.

## 8. Licence and cost

### Takeaway
Code licences are mostly permissive; the real constraint is model weights and their datasets. COCO-WholeBody-trained weights (RTMW, DWPose) may carry non-commercial dataset terms; MeTRAbs and NLF weights are explicitly non-commercial; Sapiens2 uses a custom royalty-free Meta licence with use restrictions (including biometric processing and surveillance); Ultralytics is AGPL or a paid Enterprise licence with no public price; OpenPose and AlphaPose are non-commercial with negotiated licences.

### Cited Findings
- MMPose / RTMPose, MediaPipe and ViTPose described as Apache 2.0. [Fora Soft](https://www.forasoft.com/learn/ai-for-video-engineering/articles-ai/openpose-mediapipe-rtmpose-pose-tracking)
- rtmlib is Apache-2.0 and warns that weights trained on COCO-WholeBody may carry non-commercial dataset terms. [rtmlib GitHub](https://github.com/Tau-J/rtmlib)
- Ultralytics YOLO26: AGPL-3.0; closed-source commercial use needs an Enterprise licence. [Ultralytics docs](https://docs.ultralytics.com/tasks/pose). Roboflow plans include a YOLO26 commercial licence for Roboflow cloud deployment; on own hardware it is an Enterprise add-on via sales; no prices published. [Roboflow](https://roboflow.com/model-licenses/yolo26). Ultralytics licence request: [ultralytics.com/license](https://www.ultralytics.com/license)
- Sapiens2 Licence: non-exclusive, worldwide, royalty-free; prohibits surveillance, biometric processing, re-identification, deepfakes and other uses; Meta may audit; no non-commercial clause. [Sapiens2 LICENSE](https://raw.githubusercontent.com/facebookresearch/sapiens2/main/LICENSE.md). Sapiens v1 reported as CC BY-NC 4.0. [Fora Soft](https://www.forasoft.com/learn/ai-for-video-engineering/articles-ai/openpose-mediapipe-rtmpose-pose-tracking)
- OpenPose: non-commercial; commercial via Carnegie Mellon technology transfer, fee not stated. AlphaPose: non-commercial, commercial terms by email. [Fora Soft](https://www.forasoft.com/learn/ai-for-video-engineering/articles-ai/openpose-mediapipe-rtmpose-pose-tracking)
- MeTRAbs: code MIT, models non-commercial due to datasets. [MeTRAbs GitHub](https://github.com/isarandi/metrabs). NLF: code MIT, models non-commercial research. [NLF GitHub](https://github.com/isarandi/nlf)
- COCO is CC-BY-4.0 and MPII BSD (as stated in the ViTPose++ paper). [arXiv 2212.04246](https://ar5iv.labs.arxiv.org/html/2212.04246)
- DETRPose, CIGPose, CAST, RF-Keypoint: licence not stated on the pages read. [arXiv 2506.13027](https://arxiv.org/html/2506.13027), [arXiv 2603.09418](https://arxiv.org/abs/2603.09418), [arXiv 2610.14856](https://arxiv.org/abs/2610.14856), [arXiv 2612.15952](https://arxiv.org/abs/2612.15952)
- NVIDIA Maxine NIM: governed by an NVIDIA EULA page, terms not read. [NVIDIA docs](https://docs.nvidia.com/nim/maxine/body-pose/latest/performance-results.html)

### Inferences
- Sapiens2's ban on "biometric processing" needs a legal read: live pose capture of identifiable guests could be argued either way. Ask Meta or counsel before production.
- RTMW / RTMW3D commercial path: Apache 2.0 code is fine; for weights, either accept the dataset-terms risk after legal review or retrain on commercially licensed data. MeTRAbs / NLF commercial use would need retraining or deals with every dataset owner, which is impractical.

### Gaps
- Ultralytics Enterprise price not published. [unverified] CMU's OpenPose commercial licence has commonly been quoted at about USD 25,000 per year; not confirmed this pass.
- Exact terms of COCO-WholeBody, Halpe, UBody, H3WB and DNA-rendering datasets not checked.

## 9. Ranked shortlist: top 3 keypoint-based stacks for Echo Park

### Takeaway
1) RTMW3D-x stack: direct 2D plus root-relative 3D, 133 points with feet, fast detector, floor-box tracker, causal filter and IK. 2) Accuracy-max 2D (Sapiens2-0.4B with 308 points, or RF-Keypoint if released, RTMW-x as fallback) feeding a small causal lifter trained on a foot-inclusive skeleton, then IK. 3) One-stage fast path: DETRPose or YOLO26-pose fine-tuned to body plus feet (23 or 26 points) with the same causal lifter, for the lowest and flattest latency. MeTRAbs / NLF stay as offline accuracy references only.

### Cited Findings
- Stack 1: RTMW3D foot AP 76.6 to 77.1, H3WB MPJPE 0.056, single pass 2D plus 3D [arXiv 2407.08634](https://arxiv.org/html/2407.08634v1); rtmlib support and PoseTracker [rtmlib GitHub](https://github.com/Tau-J/rtmlib); causal One-Euro filter [arXiv 2611.02929](https://arxiv.org/html/2611.02929).
- Stack 2: Sapiens2 308 keypoints [Sapiens2 README](https://raw.githubusercontent.com/facebookresearch/sapiens2/main/README.md); RF-Keypoint 75.9 COCO-WholeBody AP [arXiv 2612.15952](https://arxiv.org/abs/2612.15952); small causal lifters [arXiv 2612.08494](https://arxiv.org/abs/2612.08494); MotionAGFormer XS/S as compact lifters [arXiv 2310.16288](https://ar5iv.labs.arxiv.org/html/2310.16288).
- Stack 3: DETRPose-L 72.7 AP at 4.66 ms [arXiv 2506.13027](https://arxiv.org/html/2506.13027); YOLO26x-pose 71.7 mAP at 1.93 ms [Ultralytics docs](https://docs.ultralytics.com/tasks/pose); RTMO-l 74.8 AP [arXiv 2312.07526](https://arxiv.org/abs/2312.07526).

### Inferences (ranking rationale)
1. **RTMW3D-x stack (rank 1).** Detector (YOLOX or RF-DETR via rtmlib) every N frames; tracker IDs bound to the 5 floor boxes; RTMW3D-x 384x288 in TensorRT FP16 on a batch of 5 crops; One-Euro or Kalman filter per keypoint; short-horizon prediction to bridge occlusion; foot-contact detection from heel and toe velocity to pin planted feet; IK onto the Unreal skeleton. Why first: the only off-the-shelf model with feet, 3D and real-time speed in one pass; near-best published foot AP; Apache 2.0 code; easy Windows path. Risks: root-relative z is coarse (normalised units, per frame, no temporal model); dataset terms on weights; no dance validation.
2. **Heavy 2D plus causal lifter (rank 2).** Highest 2D fidelity (more foot and spine points in Sapiens2's 308 set) and a temporal lifter that smooths and resolves depth better than per-frame z. Why second: Sapiens2 speed for 5 people on a 5090 shared with Unreal is unproven; the lifter has to be trained causally on a foot-inclusive skeleton (H3WB or synthetic), which is real work; RF-Keypoint is days old with no confirmed code. Fallback 2D: RTMW-x 384.
3. **One-stage plus lifter (rank 3).** Lowest and most stable latency, cost flat with group size, very mature export (Ultralytics) or a clean TensorRT path (DETRPose). Why third: must be retrained for foot keypoints; body AP below the top-down heavy models; AGPL or paid licence for YOLO.
- Set aside, with reasons: ED-Pose and GroupPose (about 70 ms per image); OpenPose and AlphaPose (older, lower accuracy, restrictive licences); MediaPipe Pose Landmarker (no Windows GPU path stated, weak multi-person support, no published COCO AP, though it is a useful single-person feet baseline with 33 points); NVIDIA Maxine Body Pose NIM (below 30 FPS at 8 bodies on every tested GPU, benchmarked only on data-centre GPUs); MotionBERT, TCPFormer, PoseMamba-L and MotionAGFormer-B/L as published (243-frame bidirectional windows add about 2 s of centred latency at 60 fps; usable only after causal retraining); D3DP ([unverified] diffusion sampling, too slow); MeTRAbs and NLF kept only as offline accuracy references (non-commercial weights, no speed data, MeTRAbs unmaintained since 2023).

### Gaps
- All 5090 and 5060 timings in these notes are estimates; benchmark RTMW3D-x, RTMW-x, Sapiens2-0.4B and DETRPose-L with 5 people early in the R&D.
- Re-check in January 2027 whether RF-Keypoint code and weights are released and under what licence.
