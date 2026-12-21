# Three tracker stacks compete to mirror five guests

As of December 2026, the three best end-to-end candidates for Echo Park are these. **(1) Open MHR mesh recovery:** FAB-L for few guests, FAB-S as more join, and InstantHMR as the lightest rung, all built on Meta's SAM 3D Body lineage. **(2) NVIDIA Maxine AR SDK 3D Body Pose Estimation:** 77-joint rotations with contact-driven foot IK, fed by our own floor-box tracker. **(3) RTMW3D whole-body keypoints:** 133 points including heel and toes, solved to bone rotations by our own IK. None of the three has been shown running 4 to 5 people live from one RGB camera on one GPU that also renders Unreal. No documented 2025 to 2026 installation does this either. The industry default for live multi-person capture is still depth sensors or 4 to 8 cameras, so Echo Park is R&D, not a product purchase. FAB has the strongest published accuracy for a real-time model (3DPW PA-MPJPE 32.7 mm) and the only causal heel and toe contact signal, but its weights are non-commercial. Maxine is the only vendor SDK that ships rotations, foot contact IK and a Windows C++ API, but its 3D-mode delay, per-person cost and production licence are all unpublished. RTMW3D is the fastest and most mature of the three, but keypoints do not fix bone twist. Expect a convincing mirror rather than mocap-studio motion. Arms, torso and head should hold up; planted feet must be partly synthesised in Unreal from contact signals and IK. All three plug into one shared foundation: the tracker owns the camera, frames carry IDs, guests bind to dancers by floor box, smoothing and occlusion bridging are causal, a custom Live Link source feeds runtime retargeting onto Manny and Quinn, and the keyed guest plate is aligned by frame ID. That way the head-to-head compares trackers, not plumbing. Every speed figure below for 5 people on the RTX 5090 is an estimate until our own hardware measures it.

## The finalists span three model lineages so one failure cannot sink the bake-off

The three solutions come from three unrelated model families: Meta's MHR mesh recovery, NVIDIA's SOMA skeleton, and OpenMMLab's COCO-WholeBody keypoints. That spreads both the technical risk and the licence risk. The mesh-recovery researcher's top three were FAB-L, InstantHMR and Fast SAM 3D Body. The independent checker then found that Fast SAM 3D Body's headline 65 ms is the latency of a one-operator robot teleoperation system on an RTX 5090. Its measured throughput is about **6.6 fps for one person on an RTX 6000 Ada**, and FAB's paper measured **6.7 fps on an RTX 4070 Ti SUPER** ([Fast SAM 3D Body paper](https://arxiv.org/html/2603.15603v1), [FAB paper](https://arxiv.org/html/2611.25801v1)). That removes it from live use. FAB and InstantHMR share the MHR skeleton, so they fit naturally as rungs of one adaptive ladder rather than as two separate solutions. The two freed slots go to the strongest options from other lineages: NVIDIA's SDK, which the SDK researcher ranked first among ready-made building blocks, and the RTMW3D keypoint stack, which the keypoint researcher ranked first among keypoint pipelines.

| | Solution 1: MHR mesh recovery | Solution 2: NVIDIA Maxine 3D Body Pose | Solution 3: RTMW3D keypoints plus IK |
|---|---|---|---|
| Adaptive ladder (few to many guests) | FAB-L, then FAB-S, then InstantHMR medium | High-quality mode, then high-performance mode, then legacy 34-point tracker | RTMW3D-x 384x288, then RTMW3D-l, then a longer detector stride |
| Output | MHR rotations, 2D and 3D keypoints, heel/toe/knee contacts (FAB) | 77 local joint quaternions, 3D joints in metres, root pose, contact IK | 133 root-relative 3D keypoints; rotations come from our own solver |
| Best accuracy evidence | 3DPW PA-MPJPE 32.7 mm (FAB-L), contact F1 up to 0.97 | No independent accuracy figures at all | COCO-WholeBody foot AP 76.6 to 77.1 |
| Best speed evidence | FAB-L 39.2 fps for 1 person on an RTX 4070 Ti SUPER; InstantHMR about 3 ms per person on an RTX 4070 | 19.2 ms on an RTX 5090 (person count unstated), plus a delay of unknown size | RTMPose-class crops at about 1 to 4 ms on older GPUs |
| Windows | InstantHMR yes; FAB not stated | Yes, C++ SDK | Yes, via rtmlib |
| Production licence | FAB weights non-commercial; InstantHMR medium-commercial allowed | Unclear; NVIDIA has to confirm | Code Apache 2.0; weights carry non-commercial dataset terms |
| Biggest risk | Licence, plus one network pass per person | Unknown delay and licence | No twist from keypoints, so limbs can look robotic |

Sources for the table are cited in the sections that follow.

## Solution 1: FAB leads on accuracy, with InstantHMR as the fast rung

### How it works end to end

The tracker process owns the webcam and finds people with a detector. It binds each one to a floor box and cuts one crop per guest. Each crop goes through one network pass that returns MHR body parameters. FAB adds 2D and 3D keypoints, dense surface points, an optional SMPL fit, and heel, toe, hand and knee contacts. The per-image contact head is a two-layer MLP, and the video path adds a **causal two-layer GRU per track** (`shared/contact_video.pt`) ([FAB paper](https://arxiv.org/html/2611.25801v1), [noahcao/FAB](https://github.com/noahcao/FAB)). FAB-L (DINOv3 ViT-L/16) and FAB-S (DINOv3 ViT-S+/16) are distilled from SAM 3D Body. FAB-H is not distilled: it is a light fine-tune of SAM 3D Body that runs as compiled PyTorch, not TensorRT. FAB runs **one network per person and frame**, with no documented cross-person batching ([FAB paper](https://arxiv.org/html/2611.25801v1)).

FAB ships a one-class YOLO11m person detector distilled from SAM 3 that runs at 246 fps ([FAB paper](https://arxiv.org/html/2611.25801v1)). InstantHMR is a 20M to 32M parameter regressor of the same MHR parameters, trained only on Meta's released SAM 3D Body annotations. It takes one 288x288 crop per person and pairs with an RF-DETR detector that can run every N frames (`--detector-stride`); between detector runs, each box follows the 2D keypoints. It also ships causal one-euro and alpha-beta pose filters ([mohamdev/InstantHMR](https://github.com/mohamdev/InstantHMR)).

Here is the adaptive ladder I recommend. Use **FAB-L for one to three guests, FAB-S for four to five, and InstantHMR medium** if FAB-S cannot hold frame rate while Unreal renders. FAB-H is not worth a rung. Its README scores on 3DPW (33.1 / 53.2 mm) are no better than FAB-L's (32.7 / 53.1 mm), it is slower, and the mesh researcher reported that it has no contact output ([FAB paper](https://arxiv.org/html/2611.25801v1)). That last point was not re-verified.

### Evidence for its accuracy

FAB-L scores **3DPW PA-MPJPE 32.7 mm and MPJPE 53.1 mm**, and RICH 27.8 / 45.5 mm. Both numbers come from models trained on those datasets' train splits, which flatters them against zero-shot results. FAB-S scores 37.7 / 59.8 mm on 3DPW ([FAB paper](https://arxiv.org/html/2611.25801v1)). For comparison, SAM 3D Body itself, the accuracy leader for single images, scores 33.2 to 33.8 mm PA-MPJPE on 3DPW ([SAM 3D Body paper](https://arxiv.org/pdf/2602.15989)).

On feet, FAB is the only real-time option with a published heel and toe contact evaluation. Its causal video contact model reaches **F1 of 0.69, 0.89, 0.87 and 0.97** on EMDB-2 static, RICH static, MOYO and RICH human-scene contact. WHAM scores 0.63, 0.87, 0.66 and 0.91, and GVHMR 0.71, 0.89, 0.61 and 0.90 ([FAB paper](https://arxiv.org/html/2611.25801v1)). FAB's low jerk figure (5.3 on EMDB-2) includes offline zero-phase smoothing, so it says nothing about live stability. The paper also admits failures on yoga and gymnastics poses ([FAB paper](https://arxiv.org/html/2611.25801v1)).

InstantHMR medium scores 40.0 / 39.4 / 39.3 mm PA-MPJPE on 3DPW (no fit, fit 1, fit 2). The **commercially licensable medium-commercial weights are clearly worse: 50.7 / 47.7 / 47.5 mm on 3DPW and 72.2 mm on EMDB-1** ([mohamdev/InstantHMR](https://github.com/mohamdev/InstantHMR), [InstantHMR paper](https://arxiv.org/html/2611.09195v2)). Its filters cut jitter by about a third and add under half a frame of lag, by the authors' account ([mohamdev/InstantHMR](https://github.com/mohamdev/InstantHMR)). No source tests any of these models on dance (AIST++), spins or back-to-camera views.

### Expected latency and people count

The measured figures are all for one person on mid-range cards. FAB-S runs at **63.8 fps and FAB-L at 39.2 fps end to end on an RTX 4070 Ti SUPER with TensorRT**, which is about 16 ms and 25 ms ([FAB paper](https://arxiv.org/html/2611.25801v1)). InstantHMR's model alone takes 0.70 to 0.98 ms, and its full per-person stage takes **2.8 to 3.3 ms on an RTX 4070** with TensorRT FP16. The RF-DETR medium detector, at about 27 ms, is the slow part, and that is what the detector stride is for ([mohamdev/InstantHMR](https://github.com/mohamdev/InstantHMR)). The demo's `--max-persons` defaults to 4 and must be raised to 5.

My estimates, not measurements: five InstantHMR crops cost about 17 ms of per-person work on an RTX 4070, so 60 fps for 5 guests on a 5090 looks likely. FAB-S for 5 guests at 30 fps looks feasible. FAB-L for 5 is borderline once Unreal shares the GPU, which is why the ladder steps down. Neither paper gives a multi-person or batched figure, so the switch points must come from our own measurements.

### What runs on the 8 GB laptop

InstantHMR is the easy case. It states "Linux or Windows" with NVIDIA driver 525+ and Python 3.10 to 3.12, ships ONNX graphs, and a TensorRT engine build takes minutes the first time ([mohamdev/InstantHMR](https://github.com/mohamdev/InstantHMR)). No independent Windows test report was found. FAB says nothing about Windows, Linux or WSL. It needs Python 3.10+, PyTorch 2.4+ and CUDA 12.8 wheels ([noahcao/FAB](https://github.com/noahcao/FAB)). Plan on WSL2 or porting work.

FAB-S and FAB-L should fit in FP16 on 8 GB (estimate). FAB-H is SAM 3D Body sized: the DINOv3 checkpoint is 2.1 GB and the MHR model 696 MB ([Blendcap/sam-3d-body](https://huggingface.co/Blendcap/sam-3d-body)). FAB-H uses compiled PyTorch, and torch.compile with CUDA on Windows depends on the triton-windows fork, which guarantees Triton 3.8 with PyTorch 2.14 and 2.15 ([triton-windows](https://github.com/triton-lang/triton-windows/releases)). FAB publishes no VRAM figure.

### Licence, cost and how to get a commercial licence

FAB code is Apache 2.0, except for files derived from SAM 3D Body (SAM License) and vendored DINOv3 code (DINOv3 License). The **weights are "research and non-commercial use only"** ([FAB on Hugging Face](https://huggingface.co/noahcao/FAB)). Downloading them also needs the gated SAM 3D Body config, which means accepting the SAM License, plus an SMPL registration if the SMPL fit is used ([noahcao/FAB](https://github.com/noahcao/FAB)). FAB's bundled detector is a YOLO11m model ([FAB paper](https://arxiv.org/html/2611.25801v1)), and Ultralytics YOLO is AGPL-3.0 unless an Enterprise licence is bought ([Ultralytics docs](https://docs.ultralytics.com/tasks/pose)). Whether that applies to FAB's distilled `detector.pt` is an inference to confirm; FAB says only that "detector upstream terms also apply".

A commercial route means asking the single author, Jinkun Cao, for a weights licence and confirming the upstream SAM and DINOv3 terms. No price or process is published.

InstantHMR code is Apache 2.0 apart from two training files. **Every weight file is under the SAM License.** The nano to medium weights are non-commercial because of their training images; medium-commercial is not ([mohamdev/InstantHMR](https://github.com/mohamdev/InstantHMR)). The SAM License is royalty-free, does not limit commercial use, requires redistribution under the same terms, and bans military, weapons and ITAR uses ([SAM License](https://raw.githubusercontent.com/facebookresearch/sam-3d-body/main/LICENSE)). MHR code is Apache 2.0, but the licence file inside the MHR assets zip has not been read ([facebookresearch/MHR](https://github.com/facebookresearch/MHR)). If you take FAB's SMPL output, SMPL requires a Meshcapade commercial licence at an unpublished price ([SMPL licence](https://smpl.is.tue.mpg.de/modellicense.html)). Staying in MHR end to end avoids that.

### Risks and unknowns

FAB was released on arXiv on 20 November 2026. It has a single author, 191 stars and its last push on 29 November ([FAB API](https://api.github.com/repos/noahcao/FAB)). InstantHMR has one contributor and no commits since 10 November ([InstantHMR API](https://api.github.com/repos/mohamdev/InstantHMR)). Neither has a webcam or multi-person speed record. Whether InstantHMR's 30 body keypoints include heel or toe points is unknown, and MHR heel and toe joints are not named in any source read ([MHR paper](https://arxiv.org/html/2511.15586)). Both models also share SAM 3D Body's training biases, which is exactly why the other two solutions come from different lineages.

### How it plugs into Unreal

MHR has a 127-joint skeleton ([MHR paper](https://arxiv.org/html/2511.15586)), and the MHR repo ships an FBX rig (`lod?.fbx`) plus MHR to SMPL converters ([facebookresearch/MHR](https://github.com/facebookresearch/MHR)). Import that rig as a hidden proxy skeleton. Drive it from MHR local rotations, ignoring the 68 bone-scale parameters. Then retarget the proxy onto Manny or Quinn with an IK Retargeter. One retarget asset serves FAB and InstantHMR alike, because both emit MHR. FAB's left and right contact probabilities travel as Live Link curves into foot locking (see the shared foundation).

## Solution 2: NVIDIA's SDK brings rotations and foot IK, but its delay and licence are open

### How it works end to end

The tracker process captures a frame and runs our own person detector and floor-box slot assigner. It then passes **tracked person boxes, each with a stable ID**, to `NvAR_Feature_3DBodyPoseEstimation`. The feature does not detect bodies itself, and NVIDIA warns that overlapping or ambiguous boxes can cause temporary identity swaps ([Using AR features](https://docs.nvidia.com/maxine/ar/latest/API/Architecture/using-ar-features.html)). Our slot assigner supplies exactly the stable IDs the SDK expects.

For each body, the SDK returns 2D keypoints, 3D keypoints in camera coordinates in metres, **local joint rotations as XYZW quaternions**, a rest pose and one root pose ([Appendix B](https://docs.nvidia.com/maxine/ar/latest/Appendices/B3DBodyPoseKeypointFormat.html)). `EnableContact` is on by default and adds contact correction and contact-driven IK. NVIDIA recommends keeping it on with a fixed camera, because switching it off "can increase visible drift and sliding" ([Properties](https://docs.nvidia.com/maxine/ar/latest/API/Architecture/properties.html), [Features](https://docs.nvidia.com/maxine/ar/latest/API/Architecture/features.html)). Focal length is optional: if it is unset or 0, the SDK derives it from the image size ([Properties](https://docs.nvidia.com/maxine/ar/latest/API/Architecture/properties.html)). Supplying a calibrated value is still the better choice.

In 3D mode **the output is delayed**. The application must read a `Ready` flag after each run, and the docs do not give the delay in frames or milliseconds ([Using AR features](https://docs.nvidia.com/maxine/ar/latest/API/Architecture/using-ar-features.html)).

The SDK offers a natural adaptive ladder. With `FullBodyOnly = 1` the feature supports both a high-quality and a high-performance mode ([Features](https://docs.nvidia.com/maxine/ar/latest/API/Architecture/features.html)). Below those sits the legacy 34-keypoint "3D Body Pose Tracking", which includes heel, big toe and small toe and supports multi-person tracking. NVIDIA's usage page says it "actively tracks only eight people" and that temporal mode is not supported for multiple people ([Using AR features](https://docs.nvidia.com/maxine/ar/latest/API/Architecture/using-ar-features.html), [Appendix B](https://docs.nvidia.com/maxine/ar/latest/Appendices/B3DBodyPoseKeypointFormat.html)). The pages read do not confirm that the legacy feature outputs joint rotations. NVIDIA recommends the new feature for new applications.

### Evidence for its accuracy

**There is none, independent or vendor-published.** No accuracy, jitter or multi-person stability report for the new feature turned up. Its case rests on its output design: rotations, a root pose and contact IK, which is the most complete live feature set of any SDK found.

The 77-joint SOMA skeleton has foot, toe base and toe end joints but **no heel joint**. That comes from NVIDIA's Kimodo `somaskel77` definition; the Maxine appendix gives only indices, so treating the two as the same skeleton is the checker's inference ([Kimodo skeleton](https://research.nvidia.com/labs/sil/projects/kimodo/docs/_modules/kimodo/skeleton/definitions.html)). Heel direction would therefore come from contact IK and toe points, or from a 2D foot keypoint side channel.

### Expected latency and people count

NVIDIA's Windows table lists **19.2 ms on an RTX 5090 and 21.9 ms on an RTX 4090** for 3D Body Pose Estimation, against 2.86 ms on the 5090 for the legacy tracker. It gives no input resolution, no person count and no laptop GPU ([Performance reference](https://docs.nvidia.com/maxine/ar/latest/WindowsARSDK/PerformanceReference.html)). The related Body Pose NIM, a separate batch microservice, scales roughly as 1/N with bodies, and at 8 bodies no tested GPU reached 30 fps ([NIM performance](https://docs.nvidia.com/nim/maxine/body-pose/latest/performance-results.html)). That is a warning sign, not a measurement of the SDK.

If 19.2 ms turns out to be per body, five guests would need about 96 ms of GPU time per frame. In that case the ladder must drop to the high-performance mode or the legacy tracker at four to five guests. The person count behind the figure is the single most important unknown for this solution.

### What runs on the 8 GB laptop

The Windows install page lists compute capability 12.0 (written "120"), which covers RTX 50-series Blackwell. That should include the RTX 5060 Laptop GPU, though this is an inference. Feature install needs a personal NGC API key and the `install_feature.ps1` script ([Install the AR SDK](https://docs.nvidia.com/maxine/ar/latest/WindowsARSDK/InstalltheARSDK.html)). No VRAM, driver or CUDA requirement is published, so whether the feature fits next to the Unreal editor on 8 GB must be measured.

### Licence, cost and how to get a commercial licence

Access runs through NGC. The 3D Body Pose Estimation collection offers the **free NVIDIA Developer Program ("Get Access") or a paid NVIDIA AI Enterprise subscription**, and the AR SDK collection also lists an "AI4M Restricted GA" programme ([3D Body Pose collection](https://catalog.ngc.nvidia.com/orgs/nvidia/maxine/collections/nvar3dbodyposeestimation/), [AR SDK collection](https://catalog.ngc.nvidia.com/orgs/nvidia/teams/maxine/collections/maxine_ar_sdk)). The collection page says the feature is available for commercial and non-commercial use, with models under the NVIDIA Open Model License.

Production terms are still unresolved, for three reasons. An older NGC page says downloads need AI Enterprise. The 2024 Maxine evaluation licence allows development, test and evaluation only ([Maxine evaluation licence](https://developer.download.nvidia.com/maxine/nvidia-maxine-evaluation-license-2024.12.06.pdf)). And NVIDIA's AI product terms say "community" SDKs may not be used in a commercial kiosk or multi-user system without a subscription ([Product-specific terms](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/)). Maxine now sits inside "NVIDIA AI for Media", which is Limited Availability, part of AI Enterprise, and has a 90-day free evaluation ([NVIDIA Maxine](https://developer.nvidia.com/maxine)). No AI Enterprise price was found.

The route is a written question to NVIDIA: does a Developer Program member's licence cover a paying attraction PC, or is AI Enterprise (or an AI for Media agreement) required, and at what price?

### Risks and unknowns

The delay size, the per-person cost, the VRAM need, the current SDK version (the docs page leaves it blank; NGC shows a stale 0.8.8.1 GA) and the production licence are all unknown. The SOMA rest pose comes in a "cumulative direct-rest form", so plotting it directly does not give a T-pose, and conversion to a T-pose rig needs SOMA-X orientation data ([Appendix B](https://docs.nvidia.com/maxine/ar/latest/Appendices/B3DBodyPoseKeypointFormat.html)). The SDK is closed, so when something misbehaves the only remedies are NVIDIA support or swapping the solution out.

### How it plugs into Unreal

NVIDIA ships no Unreal plugin. The SDK is plain C++ with CUDA-resident images ([AR-SDK-Samples](https://github.com/NVIDIA-Maxine/AR-SDK-Samples)). Wrap it in the tracker process, build a SOMA-77 proxy skeleton in Unreal from the Kimodo joint order, convert NVIDIA's local quaternions into Unreal's left-handed, Z-up frame once in the Live Link source, and retarget the proxy to Manny and Quinn. Because the SDK already applies contact IK, test whether Unreal-side foot locking still adds value or just fights the SDK.

## Solution 3: RTMW3D keypoints are fastest and most mature, with the lowest ceiling

### How it works end to end

rtmlib runs the stack without mmcv or mmpose. A person detector (YOLOX, RF-DETR or RTMDet) runs every N frames, and `PoseTracker` follows the crops in between ([rtmlib](https://github.com/Tau-J/rtmlib)). One RTMW3D pass per crop gives 2D keypoints plus a z value predicted as an **offset from a root keypoint**, so the 3D output is root-relative ([RTMW paper](https://arxiv.org/html/2407.08634v1)). The README itself does not state the coordinate frame, so confirm it in code. rtmlib lists RTMW3D at 133 keypoints ([rtmlib README](https://raw.githubusercontent.com/Tau-J/rtmlib/main/README.md)). Six of those should be foot points (heel, big toe and small toe per foot) under the COCO-WholeBody layout, but the checker could not confirm this from a primary page.

Our own solver then turns keypoints into rotations. Swing comes from bone directions. Twist comes from the hip and shoulder lines, the hand points for the forearms, the three foot points for foot yaw and roll, and the nose, eye and ear points for the head. Control Rig Full Body IK with elbow and knee pole targets cleans up the ends. HybrIK shows why this is hard: keypoints fix swing but not twist, and a network had to regress twist from image cues to cut 3DPW error by 13.2 mm ([HybrIK](https://arxiv.org/abs/2011.14672)). CAST, a causal model that maps monocular video to joint rotations for a different target skeleton at over 51 fps on an A100, is a candidate solver upgrade. Its licence is not stated ([CAST](https://arxiv.org/abs/2610.14856)).

Adaptive ladder: use **RTMW3D-x at 384x288 for few guests, RTMW3D-l as more join**, and lengthen the detector stride at five.

### Evidence for its accuracy

RTMW3D scores **COCO-WholeBody foot AP 77.1 (l) and 76.6 (x)**, and H3WB MPJPE 0.056 (l) and 0.057 (x) in normalised units, against 0.088 for JointFormer ([RTMW paper](https://arxiv.org/html/2407.08634v1)). The 2D sibling RTMW-x at 384x288 has the best published foot AP found, 79.6, well ahead of DWPose-l at 70.4 ([RTMW paper](https://arxiv.org/html/2407.08634v1)). No 3DPW number exists for a keypoint-to-rotation pipeline, so its accuracy cannot be compared directly with Solution 1. A fitness benchmark found monocular lifters carry their largest errors at wrists and ankles, and that 2D detector errors propagate into 3D ([fitness lifter benchmark](https://arxiv.org/html/2611.02929)).

### Expected latency and people count

No RTX 5090 or 5060 measurement exists. RTMPose crops take about **1.4 to 3.5 ms each** with TensorRT FP16 on a GTX 1660 Ti class card, and with an RTMDet-nano detector the full pipeline ran at 4.3 to 4.6 ms on that GPU ([RTMPose paper](https://arxiv.org/pdf/2303.07399.pdf)). The keypoint researcher estimates 6 to 13 ms of GPU time for 5 people at 60 fps on a 5090 with RTMW3D-x. Top-down cost grows linearly with people, but at five that stays small in absolute terms.

### What runs on the 8 GB laptop

Everything. RTMW3D-l for 5 people at 30 fps should fit next to a reduced-quality editor (estimate). rtmlib is pip-installable, with the latest PyPI release 0.0.16 dated 4 August 2026 ([PyPI rtmlib](https://pypi.org/pypi/rtmlib/json)). MMPose itself has had no PyPI release since July 2024.

### Licence, cost and how to get a commercial licence

MMPose and rtmlib code are Apache 2.0 ([MMPose LICENSE](https://raw.githubusercontent.com/open-mmlab/mmpose/main/LICENSE)). rtmlib's own README warns that weights trained on COCO-WholeBody **"have separate terms"** and tells users to check dataset terms before commercial use ([rtmlib README](https://raw.githubusercontent.com/Tau-J/rtmlib/main/README.md)). There is **no official ONNX for RTMW3D**: the only ONNX found is for RTMW3D-x, on a third-party Hugging Face account, with unverified provenance. The official checkpoints are `.pth` files dated 26 June 2024 ([rtmpose3d README](https://raw.githubusercontent.com/open-mmlab/mmpose/main/projects/rtmpose3d/README.md)). The software is free. Commercial clearance means either a legal review of the dataset terms or retraining on commercially licensed data.

### Risks and unknowns

Keypoints cannot fix upper-arm and thigh twist when a limb is straight. Depth sign is ambiguous for limbs pointing at the camera. The IK result can look robotic next to a mesh model. The root-relative z is per frame with no temporal model. Strong published lifters use 243-frame bidirectional windows, which would add about 2 seconds of latency at 60 fps; a causal lifter must be trained or adopted instead ([MotionAGFormer](https://ar5iv.labs.arxiv.org/html/2310.16288), [Small Lifters Suffice](https://arxiv.org/abs/2612.08494)). This solution's strength is as a fast, independent baseline and a source of foot points, even if it does not win.

### How it plugs into Unreal

The solver produces rotations for a proxy skeleton that copies the mannequin's own hierarchy, so the IK Retargeter step is near trivial. Heel and toe velocities give the foot-contact heuristic directly. Per-keypoint confidences become Live Link curves that gate the occlusion bridge.

## The shared foundation does most of the work that guests will notice

### The tracker owns the camera, and the keyed plate follows by frame ID

The tracker process should open the webcam, not Unreal. Unreal's capture path (WmfMedia) documents no formats, frame rates, latency or exposure control. Forum reports describe a 1080p selection that reverts when the preview restarts ([Media Framework reference](https://dev.epicgames.com/documentation/unreal-engine/media-framework-technical-reference-for-unreal-engine), [WMF webcam thread](https://forums.unrealengine.com/t/wmf-webcam-stream-resolution/678854.md)). Windows 11's multi-app camera mode defaults to the highest resolution up to 1440p that streams at 30 fps and may hide some modes, so it is a fallback, not the plan ([Microsoft Support](https://support.microsoft.com/en-us/kb/5016488)).

The tracker stamps each frame with a monotonic ID and a QueryPerformanceCounter time. It sends pose packets over shared memory or localhost UDP, and sends the frame itself to Unreal as a GPU shared texture. Two routes exist for the texture. Epic's Texture Share ships in 5.9 as Beta, works between processes for DX11 and DX12, and keeps data on the GPU ([Texture Share](https://dev.epicgames.com/documentation/unreal-engine/texture-share-in-unreal-engine)). The GPUbrainStorm UE5_Spout2_DX12 plugin (v2.0.1, March 2026) is the other route, though neither its licence nor 5.9 support is stated ([Spout DX12 post](https://forums.unrealengine.com/t/spout-plugin-for-unreal-engine-5-with-directx-12-and-editor-workflow-support/2706365)). Unreal then holds poses and frames in a small ring buffer and shows the video frame whose ID matches the pose being applied, so the guest and their dancer line up. That pairing is design reasoning from the media note, not a sourced procedure.

Keying uses the 5.9 Composure, implemented by the "Composite" plugin. The 5.9 release notes call it Beta; the doc page still says Experimental ([5.9 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes), [Composure docs](https://dev.epicgames.com/documentation/unreal-engine/composure)). The setup is a Plate layer, a Color Keyer with clean plate and despill, and composite meshes as holdouts. 5.9 adds an opt-in Chroma Projection keyer and an RF-DETR Segmentation pass. Legacy Composure is no longer maintained. Keep a plain material keyer on a plane as a fallback that depends on no Beta feature, and crop the wide plate into one card per slot.

Take 1080p60 uncompressed YUY2 rather than MJPG. At about 249 MB/s it fits USB 3, and it avoids compression blocks on the green edges (bandwidth arithmetic from the runtime note). Lock exposure, gain and white balance, aim for a 1/250 to 1/500 s shutter under flicker-free LED light, and keep ISO low. Move AI's camera guide asks for a shutter of at least twice the frame rate and subjects at least 256 px tall ([Move AI camera guide](https://docs.move.ai/knowledge/zcam-e2-m4-mark-ii-camera-configuration-guide)).

### Floor boxes turn a five-person problem into five single-person problems

Dance-specific multi-object trackers still swap identities. The best DanceTrack results sit near 68 to 70 HOTA (MeMoSORT 67.9, Hybrid-SORT plus SAMOFT 68.2, MOTRv2 69.9) ([MeMoSORT](https://arxiv.org/html/2508.09796v1), [SAMOFT](https://arxiv.org/html/2605.09417v1)). Echo Park can avoid most of that. Calibrate a floor homography once. During the 3-2-1 countdown, lock each slot to the person whose foot point falls in its box, and store a torso and leg colour template and the person's pixel height.

From then on, each frame runs a Hungarian assignment over three costs: floor distance, a motion-adaptive IoU (the MeMoSORT idea), and appearance. A gate rejects any match more than about 0.8 to 1.0 m from the box centre. A slot changes owner only after 6 to 10 consecutive frames. An unmatched slot keeps "coasting" instead of dropping. All of this is causal and costs under 1 ms on the CPU. It is engineering inference: no paper evaluates slot assignment for fixed positions. SAM 3.1 masks, about 32 fps on an H100 with up to 16 objects in one pass ([Labellerr](https://www.labellerr.com/blog/sam-3-vs-sam-3-1-performance-comparison/)), are an optional helper for frames where boxes overlap, if the GPU budget allows.

### Prediction holds for about 0.3 s, so the bridge must ease into a hold

The lightweight siMLPe predictor drifts **9.6 mm at 80 ms, 46.3 mm at 320 ms and 109.4 mm at 1 s** on everyday motion ([siMLPe](https://ar5iv.labs.arxiv.org/html/2207.01567)). Dance will be worse. So run a per-joint-group state machine in rotation space:

- **Visible:** use the filtered measurement.
- **Hidden, first 0.3 s:** extrapolate with damping (a half-life of about 100 ms).
- **Hidden, longer:** ease to a held pose by about 0.8 s.
- **Re-acquired:** wait for 2 to 3 confident frames, then slerp back over 150 to 250 ms.

These thresholds are the occlusion researcher's starting points, not sourced settings.

Smooth with a One Euro filter per joint on rotations, scaled by keypoint confidence, as the live tool Mocap for Streamer does ([Mocap for Streamer](https://akiya-research-institute.github.io/MocapForStreamer-Manual/en/advanced-filter-settings)). Tune it with the authors' procedure: lower the minimum cutoff until still poses stop jittering, then raise beta until fast moves stop lagging ([1€ filter](https://gery.casiez.net/1euro/)). Then add 1 to 3 frames of damped forward prediction to hide pipeline lag.

A learned causal filter (FLK) cut jitter sharply on general motion but did **not** beat its own no-prediction version on AIST dance ([FLK paper](https://iris.univr.it/retrieve/3f3d006d-ff45-462b-a3af-a2461b79fa82/2024_FLK.pdf)). Treat learned predictors as A/B options, not defaults.

To keep turns honest, track facing direction from pelvis yaw plus the left-right order of the shoulders and hips, and reject a single-frame yaw jump above about 90 degrees unless it persists. That guards against left-right flips when a guest turns their back, a failure no source quantified.

### Feet are planted in Unreal, from contact signals the tracker sends

Every source points to feet as the weakest output. In the CalTennis benchmark, foot contact was inconsistent across frames and views for all five models tested ([CalTennis](https://arxiv.org/pdf/2606.20542)). Mesh regressors often return rest-like feet ([HardMo](https://openaccess.thecvf.com/content/CVPR2024/papers/Liao_HardMo_A_Large-Scale_Hardcase_Dataset_for_Motion_Capture_CVPR_2024_paper.pdf)). The proven recipe is to predict contact, then correct with IK: GVHMR's post-process cut foot sliding on RICH **from 6.8 mm to 3.0 mm** ([GVHMR](https://arxiv.org/html/2409.06662v1)).

Contact comes from FAB's causal GRU in Solution 1 and from the SDK's contact IK in Solution 2. Elsewhere it comes from a heuristic: heel or toe image speed below a few pixels per frame, within a few centimetres of the calibrated floor line, with 2 to 3 frames of hysteresis.

In Unreal, the contact curves feed the IK Retargeter's Speed Plant IK Goals and Floor Constraint ops ([Retargeting op stack](https://dev.epicgames.com/documentation/unreal-engine/retargeting-operation-stack-in-unreal-engine-5-8); the page read carried the 5.8 slug). A Control Rig step after the retarget then holds each foot's world position while contact is high and blends out over 80 to 150 ms on lift. It lets the pelvis shift up to 10 to 20 cm to reach a held foot, and solves the legs with Two Bone IK or Full Body IK ([Full Body IK](https://dev.epicgames.com/documentation/unreal-engine/control-rig-full-body-ik-in-unreal-engine)). Apply the lock on the dancer's own skeleton, after retargeting. Viewers notice foot sliding under 21 mm in most conditions ([footskate perception](https://diglib.eg.org/items/74844741-a900-4f91-886f-b89bf331cf98/full)), so this layer cannot be skipped.

"Pose only" with crouch, bend, jump, turn and step in place needs specific root handling in the Live Link source:

- **Horizontal pelvis:** send its offset relative to a stance anchor at the midpoint of the planted feet, and re-anchor over about 0.5 s after a step. Weight shifts survive; travel does not.
- **Pelvis height:** send it normalised by the guest's standing leg length, so crouches scale to the dancer.
- **Pelvis yaw:** keep it, so the dancer turns with the guest.
- **Jumps:** both feet unlock. The leg chain cannot give height when the feet leave the floor, so I recommend taking the vertical rise of the tracker's camera-space pelvis relative to the standing baseline captured at countdown, scaled to the dancer. This is my inference and is untested.

### A custom Live Link source feeds runtime retargeting onto Manny and Quinn

Epic's 5.9 docs recommend a plugin Live Link source for a custom protocol ([Live Link plugin development](https://dev.epicgames.com/documentation/unreal-engine/live-link-plugin-development-in-unreal-engine)). The built-in Message Bus route uses UDP Messaging, which is off in packaged games unless started with `-messaging` and is unsupported in Shipping ([Live Link in Unreal](https://dev.epicgames.com/documentation/unreal-engine/live-link-in-unreal-engine)). An Epic staff member advised building a custom C++ source and creating it in game ([forum](https://forums.unrealengine.com/t/creating-a-new-live-link-source-on-game-start-up-packaged-game/2680349)).

So the design is: create the source from code at game start, publish one subject per slot (`Guest0` to `Guest4`) with a proxy skeleton matching the tracker's body model, convert axes and handedness once, and carry per-limb confidence and left and right contact as curves. Each dancer's Animation Blueprint then runs **Retarget Pose From Mesh**, which is still the documented runtime path in 5.9 ([Runtime IK Retargeting](https://dev.epicgames.com/documentation/unreal-engine/runtime-ik-retargeting-in-unreal-engine)), followed by the Control Rig foot lock and Dead Blending for guest-lost and guest-found transitions.

Stay off the Unreal Animation Framework. It is Experimental in 5.9 ([5.9 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)), and Epic staff advised against adopting it without strong reasons ([UAF forum](https://forums.unrealengine.com/t/general-questions-on-uaf/2729521)). If Live Link buffering adds visible lag, the fallback is a custom receiver plus a custom AnimNode that extrapolates to render time.

### One GPU, one governor, and a packaged build that must be proven on day one

Windows time-slices a separate CUDA process against Unreal's DX12 renderer. NVIDIA's parallel scheduling with priorities (CUDA in Graphics) is an in-process NVIGI feature, so an external tracker does not get it ([NVIGI scheduling](https://docs.nvidia.com/nvigi-sdk/1.6.0/docs/nvigi_core/docs/GpuSchedulingForAI.html)). The practical levers are these:

- TensorRT FP16 engines with a dynamic batch of 1 to 8 and CUDA graphs, with TensorRT 10.15 listing Windows and compute capability 12.0 ([TensorRT 10.15.1 matrix](https://docs.nvidia.com/deeplearning/tensorrt/latest/getting-started/support-matrix-10/10.15.1.html)).
- An A/B against TensorRT for RTX, which compiles just in time on each RTX GPU, so the same ONNX runs on the laptop and the 5090. It cannot run NMS inside the graph ([TRT-RTX 1.7 notes](https://docs.nvidia.com/deeplearning/tensorrt-rtx/latest/getting-started/release-notes-1/1.7.html)).
- Unreal capped at the display rate, the tracker at a fixed rate, and frame time measured with the tracker on and off.

In-engine inference through NNE stays a time-boxed spike only. It is Beta, and NVIDIA's faster TensorRT plugin targets 5.7 and needs an engine source build ([NVIDIA NNE blog](https://developer.nvidia.com/blog/speed-up-unreal-engine-nne-inference-with-nvidia-tensorrt-for-rtx-runtime/)).

For the adaptive quality policy, I recommend a governor in the tracker that **picks the ladder rung at the countdown**, from the number of bound slots and the measured frame-time headroom, and **locks it for the 30 s take**. A visible change of model in the middle of a dance would look worse than a slightly lighter model throughout. If headroom collapses mid-take, the governor lowers the inference rate and leans on extrapolation instead of switching models. This is a design recommendation, not a sourced practice.

For the packaged Windows build:

- Prove a code-created Live Link source in a packaged build in the first hour, and ship a Development build if Shipping causes trouble.
- Run the tracker under a supervisor with a heartbeat and camera reconnect, from a pinned `uv` environment on Python 3.12, with a pinned driver and engines cached per GPU, driver and TensorRT version.

Recording the take is outside milestone one, but note one correction now. The "Runtime Video Audio Recorder" on Fab costs **299 USD (Standard), with Perpetual by quote**. It is not free, and its 5.9 support is unconfirmed ([Unreal Solutions licensing](https://unrealsolutions.com/licensing)). No engine-native runtime MP4 writer was found for 5.9.

## Commercial products and one-shot models stay in reserve

No commercial product has verified evidence of live, single-RGB, 4 to 5 person tracking with good feet and an Unreal route. The market has split three ways. Live products need 4 to 8 cameras: Move Live caps at 2 to 4 actors at about 100 ms ([Move Live 2.0 docs](https://docs.move.ai/knowledge/move-live-2.0-documentation)). Single-camera products are upload-and-wait. Live single-camera tools track one person. The sector also consolidated in 2026: RADiCAL's portal closed on 6 July 2026 ([CG Channel](https://www.cgchannel.com/?p=175200)), and Oxford Metrics bought Move AI's assets for £525,000 in October 2026 ([Dealroom](https://dealroom.co/news/161110-oxford-metrics-buys-move-ai-for-525-000-cuts-profit-outlook/)).

| Candidate | Why it is out or in reserve | Licence and cost |
|---|---|---|
| Fast SAM 3D Body | About 6.6 fps for one person; 65 ms is a one-operator robot latency ([paper](https://arxiv.org/html/2603.15603v1)). Keep as an offline quality reference | Code MIT; weights under the SAM License |
| SAM 3D Body | Accuracy leader but sub-real-time; usable as pseudo ground truth at about 55 mm MPJPE ([paper](https://arxiv.org/pdf/2602.15989)) | SAM License, gated download |
| Epic MetaHuman Animator Markerless Motion Capture | Offline, Beta in 5.9, one performer, static camera, Windows only ([5.9 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)). Offline yardstick for single-person clips | Free on Fab ([UE 5.9 news](https://www.unrealengine.com/news/unreal-engine-5-9-is-now-available)) |
| Multi-HMR 2 (reserve 1) | One-shot, online, built for heavy occlusion; about 20 fps on a V100 when compiled, people count unstated; 3DPW PA-MPJPE 40.5 ([paper](https://arxiv.org/html/2606.14841v1)). First substitute if top-down models fail under overlap | NAVER non-commercial licence on code and weights ([LICENSE](https://raw.githubusercontent.com/naver/multi-hmr2/main/LICENSE.txt)) |
| CoMotion | Online multi-person, keeps updating hidden people; 176 ms per frame on a V100 ([paper](https://arxiv.org/html/2504.12186v1)) | Apple research-only model licence ([LICENSE_MODEL](https://raw.githubusercontent.com/apple/ml-comotion/main/LICENSE_MODEL.md)) |
| Human3R | Online multi-person at about 15 fps in 8 GB; jitter reported; state reset every 100 frames ([paper](https://arxiv.org/html/2510.06219v1)) | SMPL-X needs a Meshcapade licence |
| GEM-X | Single person, sequence-based, 2.0 fps in FAB's test ([model card](https://huggingface.co/nvidia/GEM-X)) | NVIDIA Open Model License, commercial allowed |
| PEAR, DETRAM, RAM | PEAR about 100 fps single-person SMPL-X ([PEAR](https://arxiv.org/html/2601.22693v1)); DETRAM has no code link; RAM's causality is unclear, at 10.32 fps ([RAM](https://arxiv.org/html/2603.19929)). Worth a look | Unchecked |
| Sapiens2 | 308 keypoints but no speed figure; licence bans "biometric processing" ([LICENSE](https://raw.githubusercontent.com/facebookresearch/sapiens2/main/LICENSE.md)) | Custom Meta licence; needs a legal read |
| RF-Keypoint | 75.9 COCO-WholeBody AP, days old, no confirmed code ([arXiv](https://arxiv.org/abs/2612.15952)) | Unknown |
| One-stage keypoints (RTMO, DETRPose, YOLO26-pose) | 17 COCO points, no feet unless retrained ([Ultralytics](https://docs.ultralytics.com/tasks/pose)) | YOLO is AGPL or a paid Enterprise licence |
| DeepMotion Real-Time SDK (commercial reserve) | Only commercial claim of real-time plus single camera plus multi-person, with no 2026 activity seen ([DeepMotion](https://deepmotion.com/animate-3d)) | Contact sales |
| Dollars MONO | Live webcam, but one skeleton per instance ([vvvv](https://vvvv.org/blog/2025/introducing-dollarsmocap)) | About 99 USD lifetime per an aggregator |
| Nuitrack AI, LIPSense | Built around depth sensors; RGB-only unconfirmed ([nuitrack.com](https://nuitrack.com/), [LIPS](https://www.lips-hci.com/post/lips-innozone-2026)) | 49.99 to 199 USD per sensor per year; LIPS free development trial |
| MediaPipe4U | Single-person baseline; free licence file expires every 30 to 60 days; UE up to 5.8 ([docs](https://opensource.labijie.com/Mediapipe4u-plugin/en/)) | Paid edition, price unreadable |
| Move Live, Captury, Vicon/Theia, Remocapp | Multi-camera only | Contract pricing |
| Move s2, Rokoko Vision 3.0, Flow Studio, RADiCAL | Upload-based, cloud or closed | Rokoko 10 to 50 USD per month |

## A head-to-head without mocap needs synthetic truth, a phone rig and blind raters

No public dataset matches the scene of 4 to 5 people side by side in front of a fixed camera, dancing. Public sets serve only as a sanity check on the raw tracker, and only the clearly licensed ones: AIST++ annotations are CC BY 4.0 ([AIST++](https://google.github.io/aistplusplus_dataset/factsfigures.html)), and Harmony4D is listed as MIT on Hugging Face ([Harmony4D](https://huggingface.co/datasets/Jyun-Ting/Harmony4D)). 3DPW, RICH and AMASS are non-commercial. Email Max Planck licensing before using them ([3DPW licence](https://virtualhumans.mpi-inf.mpg.de/3DPW/license.html), [AMASS licence](https://amass.is.tue.mpg.de/license.html)).

The comparison rests on four legs. The first gives exact truth; the other three test realism, speed and what people actually see.

**First, a synthetic closed loop in Unreal.** Render a Quinn or Manny performing known dance clips. Start with AIST++ motions retargeted to the mannequin, or Mixamo if the company's Adobe ID type allows it ([Mixamo FAQ](https://helpx.adobe.com/en/creative-cloud/faq/mixamo-faq.html)). Use 1, 2, 3 and 5 characters at production camera settings, with scripted overlaps and spins. Feed the render to each tracker as a virtual webcam ([OBS virtual camera](https://obsproject.com/kb/virtual-camera-guide)) and score the dancer's bones against the source bones. With one rig on both sides, retargeting error is zero by construction. UnrealPose-1M shows that UE5 export of joints, visibility and IDs is practical, and also that a domain gap exists: pretrained models scored 62 mm MPJPE or worse on its renders ([UnrealPose](https://arxiv.org/html/2601.00991v1)). This is also the only way to test 5-person scenes on the laptop, since its own webcam cannot frame a group.

**Second, real clips with a cheap multi-view reference.** Use a ring of 6 to 8 synced 60 fps phones or GoPros, processed with Pose2Sim (BSD-3, multi-person, Windows) ([Pose2Sim](https://pypi.org/project/pose2sim/)). Realistic reference error is about 30 to 50 mm: OpenCap reports 32 mm marker error with two iPhones ([OpenCap](https://pmc.ncbi.nlm.nih.gov/articles/PMC10586693)). Differences smaller than that count as ties.

**Third, latency.** Film the guest and the screen together with a 240 fps phone, or use an LED Gray-code timer ([LED latency device](https://eprints.whiterose.ac.uk/179726/1/A-LED-Based-IRRGB-End-to-End-Latency-Measurement-Device-Paper.pdf)). Repeat 20 to 30 times at 1 and 5 guests with the venue scene running, and report the median and 95th percentile. Mirror-avatar studies found simultaneity and motor performance suffer above about **75 ms**, and agency and ownership decline above about **125 ms** ([Dortmund study](https://cg.cs.tu-dortmund.de/publications/2016-latency.pdf)). The runtime researcher's bottom-up estimate is 60 to 135 ms with a 100 ms planning figure, so prediction will have to hide part of the chain.

**Fourth, blind human rating.** Show the guest video beside each solution's dancer, in random order with identities hidden. Score on a 1 to 5 impairment scale plus best and worst picks, with 8 to 12 raters. This matters because metrics mislead. Animators' ratings tracked velocity error (Kendall tau 0.73) far better than RMSE, the MPJPE family (0.29), and ground truth with 2 cm noise was rated worst while scoring well on RMSE ([Evaluating the evaluators](https://arxiv.org/html/2410.14334v2)).

Score both layers, raw tracker output and final dancer bones in Unreal, so the Unreal-side contribution shows. The automatic metrics are:

- root-aligned joint and angle error, plus explicit body-yaw and head-yaw error (PA-MPJPE hides a dancer facing the wrong way);
- jitter;
- foot slide on the rendered dancer, against the 21 mm threshold;
- slot swaps per minute;
- share of frames in the bridged state.

Run every ladder rung at 1 to 5 people, so the governor's switch points come from data. Epic's markerless plugin and SAM 3D Body can rank single-person clips as offline pseudo references, but their own error is close to what is being measured.

## What could not be verified and must be measured on our own hardware first

1. Throughput and latency of any candidate with 4 to 5 people per frame on an RTX 5090 while Unreal renders. No source measures this for any model.
2. Unreal frame pacing and VRAM when a separate TensorRT or CUDA process shares the RTX 5090, and whether TensorRT 10.x or TensorRT for RTX is faster for these models.
3. FAB on Windows, FAB VRAM, FAB batched multi-person cost, and the licence of FAB's bundled detector.
4. InstantHMR on Windows in practice (only the README claims it), and whether its keypoints include heel and toe.
5. The NVIDIA 3D-mode output delay, the person count and resolution behind the 19.2 ms figure, the VRAM need, the current SDK version, and support on the RTX 5060 Laptop.
6. Whether NVIDIA's Developer Program covers a paying attraction, or AI Enterprise is required, and at what price.
7. Heel and toe semantics in RTMW3D's keypoint config, the coordinate frame of its 3D output, and a working ONNX to TensorRT export on Blackwell.
8. MHR joint names, rest pose against the mannequin, heel and toe joints, and the licence file inside the MHR assets zip.
9. Dance behaviour of every candidate: spins, back-to-camera views, left-right flips and fast footwork. No source tests any of them on AIST++.
10. A code-created custom Live Link source working in a packaged (and Shipping) 5.9 build, and Live Link Engine Time against Latest latency.
11. The Composite plugin keying a live shared-texture plate at 1080p60, its GPU cost, and whether the Spout DX12 plugins or Texture Share work from the tracker process in 5.9.
12. Speed Plant IK Goals driven by live contact curves, and per-dancer retarget plus IK cost.
13. The laptop webcam's modes and exposure control, and the production camera's specification, distance, field of view and pixel height per guest. Specs are pending from the owner; arithmetic suggests about 70 degrees of horizontal field of view for 5 guests at about 3.5 m.
14. End-to-end camera-to-screen latency for each solution, including the projector or display.
15. The park PC's CPU, RAM and Windows version. These are pending from the owner.
16. The Unreal Engine royalty treatment of a location-based attraction under the 5.9 EULA, which applies a 5% royalty after the first 1M USD, and no seat below 10M USD company revenue ([UE 5.9 EULA](https://www.unrealengine.com/news/whats-changing-in-the-unreal-engine-eula-with-5-9)).
17. Runtime Video Audio Recorder support for 5.9 and packaged H.264 output, for the later recording step.

## Conclusion

Picking a model is the smaller half of this problem. The tracker shortlist will likely be settled within weeks of measurement, because the biggest open numbers are measurable on the first day with the real hardware: per-person cost on a shared 5090, NVIDIA's delay, and FAB's Windows behaviour. What decides whether guests believe the mirror is the foundation layer: floor-box identity, a 0.3 s prediction horizon that eases into a hold, contact-driven foot locking on the dancer's own skeleton, and a keyed plate aligned by frame ID. Every solution depends on that layer, and nobody ships it, so building it first is both the lowest-risk and the highest-leverage step. It also makes the three trackers swappable.

Licensing runs in the opposite direction from accuracy. The most accurate live model (FAB) has non-commercial weights. The model with commercial weights (InstantHMR medium-commercial) gives up about 8 mm on 3DPW and far more on EMDB. The vendor option (NVIDIA) has no published production terms. Since the owner will pay for the right one, the useful move is to start those three conversations (Jinkun Cao, NVIDIA, and a legal read of the COCO-WholeBody terms) in parallel with the bake-off, not after it. That way the winner on screen is also a winner the park can legally run. The most likely end state, which no source has demonstrated, is a hybrid: a mesh model for rotations, with whole-body keypoints alongside for feet, confidence and a low-latency fallback.
