# Monocular human mesh recovery and parametric 3D pose models for live multi-person tracking (Echo Park, Dec 2026)

## Brief

Topic: monocular human mesh recovery (HMR) and parametric 3D pose models, meaning models that output joint rotations or body-model parameters (SMPL, SMPL-X, MHR, Anny, SOMA and similar), assessed for live multi-person full-body tracking from one RGB webcam.

Objective: a dense, sourced comparison of every serious option for getting accurate joint rotations for 4 to 5 people in real time on one RTX 5090 that also renders Unreal Engine 5.9. Criteria: accuracy, speed, causality (online use), temporal stability, feet quality, occlusion behaviour, deployment maturity, licence and cost. End with a ranked top 3 for Echo Park, plus the best "heavy quality" pick and the best "fast" pick.

Key questions covered below:
1. State of the art in December 2026 (SAM 3D Body and MHR, accelerated and distilled variants, Multi-HMR and Anny, CoMotion, PromptHMR, GVHMR, WHAM, TRAM, 4DHumans / HMR2.0, TokenHMR, CameraHMR, NLF, SMPLer-X / SMPLest-X, AiOS, BEV / ROMP / TRACE, Human3R, GENMO / GEM, BLADE, 2026 releases, Meshcapade).
2. Outputs, top-down vs one-shot multi-person, causality and window latency.
3. Accuracy (3DPW, EMDB, RICH, AGORA, AIST++, feet and contact).
4. Speed and what fits on the RTX 5090 shared with Unreal, and on the 8 GB RTX 5060 laptop.
5. Temporal stability, jitter, occlusion, back to camera, fast spins.
6. Real-time demos and deployments.
7. Skeleton conversion to the Unreal mannequin or a MetaHuman.
8. Licence and cost, and how to obtain a commercial licence.
9. Ranked shortlist.

Project constraints used throughout: one RGB webcam (1080p60 or 4K30), live only, 4 to 5 people side by side at an assumed 2.5 to 5 m, pose only (root travel discarded), feet must be planted with correct heel and toe direction, no fingers or face needed, studio lighting under our control, RTX 5090 32 GB shared with the UE 5.9 render, RTX 5060 Laptop 8 GB for development, Windows 11, no licence restriction during R&D but licence and cost recorded.

Method notes: web research only, done on 18 Dec 2026. The shared web-search budget ran out partway through, so the second half of the work relied on fetching known project pages, repositories and arXiv papers directly. Items I could not reach are listed under Gaps. No page I read contained instructions addressed to an AI. Numbers marked "my estimate" or "my judgement" are my own arithmetic or reasoning, not a source figure. Several fetched arXiv pages were truncated by the fetch tool; where a table was garbled I say so.

## 1. State of the art in December 2026: what exists and what changed in 2026

### Takeaway
The field has consolidated around Meta's SAM 3D Body (Nov 2025) and its MHR body model as the accuracy leader for single images. 2026 brought three things that matter for us: a training-free TensorRT acceleration (Fast SAM 3D Body, Mar 2026), a distilled real-time family with foot-contact heads (FAB, Nov 2026), and a tiny real-time MHR regressor built from SAM 3D Body labels (InstantHMR, Nov 2026). NAVER's one-shot Multi-HMR 2 (Jun 2026, Anny body model) and NVIDIA's GEM-X (Oct 2026, single person, commercial-friendly) are the other notable 2026 releases. Most video methods (GVHMR, PromptHMR video, TRAM, TRACE) remain offline and only serve as accuracy references.

### Cited Findings

Meta SAM 3D Body (3DB) and MHR
- SAM 3D Body checkpoints, dataset, web demo and paper were released 19 Nov 2025; backbones are DINOv3-H+ (840M parameters) and ViT-H (631M parameters); the model estimates body, feet and hand pose on the Momentum Human Rig (MHR) mesh; code and checkpoints are under the "SAM License" | Source: [facebookresearch/sam-3d-body](https://github.com/facebookresearch/sam-3d-body)
- The paper (arXiv 2602.15989) states that 3DB processes each person separately, takes a human crop resized to 512 x 512, and can use mask prompts (for example SAM2 masks) to separate people in close interaction | Source: [SAM 3D Body paper](https://arxiv.org/pdf/2602.15989)
- MHR code is Apache 2.0; the model has 45 identity parameters, 204 pose parameters ("joint angles and scalings") and 72 expression parameters; assets include an FBX rig and a TorchScript model; the repo includes MHR to SMPL / SMPL-X conversion tools | Source: [facebookresearch/MHR](https://github.com/facebookresearch/MHR)
- A third-party add-on describes the SAM 3D Body skeleton as 127 joints | Source: [Arcomade/BlendCap](https://github.com/Arcomade/BlendCap)
- No 2026 software or model updates are listed on the SAM 3D Body repo page; it showed 66 open issues when captured | Source: [facebookresearch/sam-3d-body](https://github.com/facebookresearch/sam-3d-body)

Accelerated and distilled SAM 3D Body variants (2026)
- Fast SAM 3D Body (arXiv 2603.15603, 16 Mar 2026; USC, UC San Diego / NVIDIA, Meta Reality Labs; listed as ECCV 2026) is a training-free acceleration of 3DB: up to 10.9x end-to-end speed-up (10.25x in another figure, an inconsistency in the paper itself), TensorRT FP16 with dynamic batching or CUDA Graph capture, and a learned feed-forward MHR to SMPL mapping said to be over 10,000x faster than iterative fitting | Source: [Fast SAM 3D Body paper](https://arxiv.org/html/2603.15603v1); [GitHub](https://github.com/yangtiming/Fast-SAM-3D-Body)
- FAB, "Fast and Accurate Body estimation" (Jinkun Cao, arXiv 2611.25801, submitted 20 Nov 2026) distils a ViT-L student (FAB-L) from a fine-tuned SAM 3D Body; variants FAB-S, FAB-L and FAB-H; outputs 2D keypoints, dense 2D and 3D body points, an MHR head, a fitted SMPL body and heel, toe, hand and knee contacts | Source: [arXiv abstract](https://arxiv.org/abs/2611.25801); [project page](https://www.jinkuncao.com/FAB); [noahcao/FAB](https://github.com/noahcao/FAB)
- InstantHMR (Adjel, Chalabi, Bonnet; LAAS report 26486 / HAL preprint) is a 20M to 32M parameter real-time MHR regressor trained on the SAM 3D Body annotations Meta released; v1.0 released 2026-11-06, v1.1 on 2026-11-08 (kinematic fit and video pose filters), PyTorch checkpoints 2026-11-10 | Source: [mohamdev/InstantHMR](https://github.com/mohamdev/InstantHMR); [README](https://raw.githubusercontent.com/mohamdev/InstantHMR/main/README.md)

NAVER LABS Europe: Multi-HMR, Multi-HMR 2 and Anny
- Multi-HMR (ECCV 2024) is a single-shot multi-person whole-body HMR model; a checkpoint with the Anny body model was released 2026-02-17 | Source: [naver/multi-hmr](https://github.com/naver/multi-hmr)
- Multi-HMR 2 (arXiv 2606.14841, 12 Jun 2026; Fiche, Weinzaepfel, Bregier, Baradel) is a one-shot DETR-style model with a ViT-Large encoder, 100 queries and heads for score, location, Anny body parameters and tracking features; it estimates camera field of view itself | Source: [Multi-HMR 2 paper](https://arxiv.org/html/2606.14841v1); [NAVER blog](https://europe.naverlabs.com/blog/multi-hmr-2-seeing-people-in-3d/); [naver/multi-hmr2](https://github.com/naver/multi-hmr2)
- Anny is an open parametric body model (code Apache 2.0, MakeHuman / MPFB2 assets CC0) with a 104-bone default rig and a 163-bone MakeHuman rig; v0.1 released 2025-11-05, latest listed v0.6.2 on 2026-10-26 (speed-ups, SMPL-H support) | Source: [naver/anny](https://github.com/naver/anny)

Other multi-person and online models
- CoMotion (Apple, ICLR 2025, arXiv 2504.12186) tracks and updates SMPL poses of many people online from each new frame, instead of matching detections over time | Source: [CoMotion paper](https://arxiv.org/html/2504.12186v1); [apple/ml-comotion](https://github.com/apple/ml-comotion)
- Human3R (arXiv 2510.06219, Oct 2025, Tuebingen / MPI) is an online, one-shot model that outputs world-frame multi-person SMPL-X, a dense scene and the camera path, built on CUT3R | Source: [Human3R paper](https://arxiv.org/html/2510.06219v1)
- ROMP, BEV and TRACE (Arthur151/ROMP, Apache 2.0) are one-stage multi-person SMPL methods; the newest dated news item on the repo is June 2023 (TRACE code) | Source: [Arthur151/ROMP](https://github.com/Arthur151/ROMP)
- AiOS (CVPR 2024) is a one-stage progressive multi-person SMPL-X pipeline; inference uses a NUM_PERSON setting that defaults to 1; the repo shows no releases or changelog | Source: [ttxskk/AiOS](https://github.com/ttxskk/AiOS)
- RAM, "Recover Any 3D Human Motion in-the-Wild" (arXiv 2603.19929, 2026) combines SAM2-based tracking, memory-augmented SMPL regression and a motion predictor for multi-person scenes | Source: [RAM paper](https://arxiv.org/html/2603.19929)
- DETRAM (arXiv 2607.09089, 10 Jul 2026; Lee, Park, Li, Iqbal, Pfister) unifies detection, tracking and mesh recovery with detection, tracking and prompt queries; no code link on the abstract page | Source: [DETRAM](https://arxiv.org/abs/2607.09089)

Video and world-grounded methods (mostly offline; accuracy references only)
- GVHMR uses an attention mask that lets each frame see frames on both sides within a 120-frame window, so it is not causal | Source: [GVHMR paper](https://arxiv.org/html/2409.06662v1); since 2025-03-08 the repo uses a SimpleVO instead of DPVO by default | Source: [zju3dv/GVHMR](https://github.com/zju3dv/GVHMR)
- WHAM uses uni-directional RNNs and the authors call it suitable for online inference | Source: [WHAM paper](https://arxiv.org/html/2312.07531v1); the OnlineHMR authors note that WHAM's global trajectory needs DPVO or DROID-SLAM, which use future frames, so the full system is offline; TRAM's global SLAM is also not online | Source: [OnlineHMR paper](https://arxiv.org/html/2603.17355v1)
- OnlineHMR (arXiv 2603.17355, CMU / UPenn, CVPR 2026) is a causal, streaming, world-grounded SMPL method built on TRAM with a key-value cache | Source: [OnlineHMR paper](https://arxiv.org/html/2603.17355v1); [CVPR 2026 poster page](https://cvpr.thecvf.com/virtual/2026/poster/37187)
- PromptHMR's video pipeline uses Detectron2, SAM2, DROID-SLAM, Metric3D, ViTPose and SPEC, and outputs world-coordinate multi-person results (offline reference) | Source: [yufu-wang/PromptHMR](https://github.com/yufu-wang/PromptHMR)
- NVIDIA GEM (formerly GENMO, ICCV 2025 Highlight) unifies motion estimation and generation with regression plus diffusion | Source: [GEM project page](https://research.nvidia.com/labs/dair/gem); GEM-X (model card release date 30 Oct 2026, GEM v1.1) outputs SOMA body parameters (77 joints) in world space from video, and its pipeline "detects and tracks one person" | Source: [nvidia/GEM-X model card](https://huggingface.co/nvidia/GEM-X/blob/main/README.md)

Single-person image regressors
- NLF (Neural Localizer Fields, NeurIPS 2024, Sarandi and Pons-Moll) predicts arbitrary query points in a canonical body volume and fits SMPL-family models afterwards | Source: [NLF paper](https://arxiv.org/html/2407.07532v2); [isarandi/nlf](https://github.com/isarandi/nlf)
- 4D-Humans (HMR2.0 plus PHALP tracking) supports multi-person tracklets from video; code MIT | Source: [shubham-goel/4D-Humans](https://github.com/shubham-goel/4D-Humans)
- CameraHMR (3DV 2025) repo now lists BEDLAM2 training and demo code | Source: [pixelite1201/CameraHMR](https://github.com/pixelite1201/CameraHMR)
- SMPLest-X: codebase released 2025-02-14, model 2025-02-17, accepted to TPAMI 2025-10-21 (TPAMI 2026 vol 48); the SMPLest-X-Huge weights are 8.2 GB; its FAQ says animating characters from the output is still in progress | Source: [wqyin/SMPLest-X](https://github.com/wqyin/SMPLest-X)
- PEAR (arXiv 2601.22693, 30 Jan 2026) is a single-image ViT-B regressor of SMPL-X body plus FLAME head running at about 100 fps on RTX 4090 in FP32 | Source: [PEAR paper](https://arxiv.org/html/2601.22693v1)

Meshcapade
- The Meshcapade home page currently lists text-to-motion, single-camera capture and instant avatar features; it does not mention a live or real-time capture product, an API, or engine plugins | Source: [meshcapade.com](https://meshcapade.com/)

### Inferences
- For a live mirror, the relevant group is per-frame (image) models plus our own causal filtering, or explicitly online multi-person trackers (CoMotion, Multi-HMR 2, Human3R, possibly RAM and DETRAM). Video smoothers that look ahead (GVHMR, PromptHMR video, TRACE, TRAM, and GEM-X as far as documented) are reference-only.
- Three of the strongest 2026 options (Fast SAM 3D Body, FAB, InstantHMR) share the SAM 3D Body / MHR lineage. That makes one MHR to Unreal retarget path serve all of them, but it also means they share the same training biases.

### Gaps
- I could not reach pages for TokenHMR, BLADE, SMPLer-X (original), BEV and TRACE details, SAT-HMR, or any Meshcapade real-time product, because the search budget ran out. From memory only [unverified]: TokenHMR (CVPR 2024, MPI) and CameraHMR are single-person crop regressors on SMPL; BLADE (CVPR 2025, NVIDIA) targets close-range perspective distortion for a single person; none of these was reported as a live multi-person system.
- No evidence found of a "SAM 3D Body 2" or of an official Meta real-time or video version as of Dec 2026 (absence of evidence, not confirmed absence).
- I did not confirm whether DETRAM or RAM have public code.

## 2. Outputs, top-down vs one-shot, causality and window latency

### Takeaway
Only a few options are both causal and multi-person out of the box: CoMotion, Multi-HMR 2 with its online tracker, and Human3R. The fastest accurate options (FAB, InstantHMR, Fast SAM 3D Body) are top-down per-frame models: causal by nature, needing a person detector and simple ID assignment, and adding zero look-ahead latency. Any smoothing we add decides the lag.

### Cited Findings

| Model | Body model / rotations | Multi-person design | Causal / online | Look-ahead | Source |
|---|---|---|---|---|---|
| SAM 3D Body | MHR (pose, shape, camera, skeleton params) | Top-down, one person per crop, optional mask prompts | Per frame | None | [paper](https://arxiv.org/pdf/2602.15989) |
| Fast SAM 3D Body | MHR, plus learned MHR to SMPL | Top-down; detector boxes, body and hand crops in one batched backbone pass | Per frame | None | [paper](https://arxiv.org/html/2603.15603v1) |
| FAB (S / L / H) | MHR head plus SMPL fit; heel, toe, hand, knee contacts (FAB-H has no contact output) | Top-down, one pass per person; YOLO11m one-class detector | Per-frame image model; contact refined by a causal 2-layer GRU per track | None for body; GRU causal | [project](https://www.jinkuncao.com/FAB), [paper](https://arxiv.org/html/2611.25801v1), [repo](https://github.com/noahcao/FAB) |
| InstantHMR | MHR, 70 keypoints 2D and 3D, mesh | Top-down; RF-DETR detector, then per person; default cap 4 people (configurable) | Per frame; optional one-euro or alpha-beta filters | Filters lag under half a frame per authors | [repo](https://github.com/mohamdev/InstantHMR) |
| Multi-HMR 2 | Anny (163 bone orientations, 6 shape params) | One-shot DETR, 100 queries | Online tracking from a bank of past-frame features (50 frames), Hungarian matching | None | [paper](https://arxiv.org/html/2606.14841v1) |
| Multi-HMR (v1) | SMPL-X (Anny checkpoint since Feb 2026) | One-shot | Per image | None | [repo](https://github.com/naver/multi-hmr) |
| CoMotion | SMPL pose parameters | Detection plus pose update of all tracks | Online, conditioned on past and present only | None | [paper](https://arxiv.org/html/2504.12186v1) |
| Human3R | SMPL-X, world frame, plus scene and camera | One-shot bottom-up | Online recurrent state; reset every 100 frames | None | [paper](https://arxiv.org/html/2510.06219v1) |
| WHAM | SMPL, contact probability | One tracked person per run | Uni-directional RNN (camera space online; global path needs SLAM) | None in camera space | [paper](https://arxiv.org/html/2312.07531v1), [OnlineHMR](https://arxiv.org/html/2603.17355v1) |
| GVHMR | SMPL-X local pose (21 x 3), toe / heel / hand stationary probabilities | One tracked person | Not causal, bidirectional within 120 frames | Up to 120 frames | [paper](https://arxiv.org/html/2409.06662v1) |
| NLF | Arbitrary points, then SMPL-family fit | Per crop | Per frame; optional 5-frame smoothing | 0 (or a few frames with the smoother) | [paper](https://arxiv.org/html/2407.07532v2) |
| GEM-X | SOMA, 77 joints, world space | Single person | Not stated (12-layer temporal Transformer) | Unknown | [model card](https://huggingface.co/nvidia/GEM-X/blob/main/README.md) |
| RAM | SMPL | Multi-person with SAM2 tracking | Called online, but memory window "centred at the current frame" | Unclear | [paper](https://arxiv.org/html/2603.19929) |
| ROMP / BEV | SMPL | One-stage multi-person | Per frame | None | [repo](https://github.com/Arthur151/ROMP) |

- CoMotion starts new tracks from detections that do not match existing tracks (max OKS below 0.2) and deletes tracks whose OKS moving average falls below 0.15, or when two tracks overlap for over 20 frames | Source: [CoMotion paper](https://arxiv.org/html/2504.12186v1)
- Multi-HMR 2 keeps queries above 0.4 confidence, ends tracks after 50 unmatched frames, and its tracking features are distilled from SAM2 and trained on still images only | Source: [Multi-HMR 2 paper](https://arxiv.org/html/2606.14841v1)
- InstantHMR's detector can run every N frames (--detector-stride), with each box following the 2D keypoints in between; depth per person comes from a supplied focal length | Source: [InstantHMR repo](https://github.com/mohamdev/InstantHMR)
- The ComfyUI SAM3D Body node falls back to single-person detection on the full frame unless boxes or SAM3 video tracks are supplied | Source: [ComfyUI docs](https://docs.comfy.org/de/built-in-nodes/SAM3DBody_Predict.md)

### Inferences
- Because guests stand on fixed marks and pose only is wanted, ID assignment for top-down models can be done by floor box position rather than a learned tracker (my judgement). This removes most of the advantage of one-shot trackers, except under heavy overlap.
- Top-down options cost roughly linearly in the number of people, softened by batching (my judgement). One-shot models (Multi-HMR 2, Human3R, ROMP) cost about the same for 1 or 5 people.

### Gaps
- Exact MHR joint count and rotation format not stated on the MHR repo page; the 127-joint figure comes from a third party.
- Multi-HMR 2 inference latency and its online tracker's added cost are not published in the parts I could read.

## 3. Accuracy (3DPW, EMDB, RICH, AGORA, dance, feet)

### Takeaway
SAM 3D Body is the single-image accuracy leader (3DPW PA-MPJPE about 33 mm, EMDB about 38 mm, RICH about 31 mm). FAB-L stays close (3DPW 32.7, RICH 27.8) while running in real time; Fast SAM 3D Body keeps 3DB-level PA-MPJPE but loses a few mm of MPJPE; InstantHMR medium, Multi-HMR 2 and CoMotion sit around 37 to 41 mm on 3DPW. On feet, FAB is the only real-time option with a published heel / toe contact evaluation, and its causal contact model matches or beats WHAM and GVHMR. No method reports AIST++ dance results in the sources I reached.

### Cited Findings

Camera-space accuracy in mm (PA-MPJPE / MPJPE / PVE where given; lower is better)

| Model | 3DPW | EMDB(-1) | RICH | Notes | Source |
|---|---|---|---|---|---|
| SAM 3D Body, ViT-H | 33.2 / 54.8 / 64.1 | 38.5 / 62.9 / 74.3 | 31.9 / 55.0 / 61.7 | single-image table | [paper](https://arxiv.org/pdf/2602.15989) |
| SAM 3D Body, DINOv3 | 33.8 / 54.8 / 63.6 | 38.2 / 61.7 / 72.5 | 30.9 / 53.7 / 60.3 | single-image table | [paper](https://arxiv.org/pdf/2602.15989) |
| Fast SAM 3D Body (GT boxes) | 30.4 / 59.5 / 68.9 | 37.3 / 64.3 / 74.4 | 33.8 / 58.8 / 64.2 | 3DB in same table: 33.8 / 54.8 / 63.6 on 3DPW | [paper](https://arxiv.org/html/2603.15603v1) |
| Fast SAM 3D Body (detected boxes) | 29.7 / 58.9 / 68.0 | 36.2 / 65.3 / 75.6 | 33.8 / 58.7 / 64.1 | 3DB same setting: 26.8 / 57.6 / 68.5 on 3DPW; column order partly inferred by the fetch tool | [paper](https://arxiv.org/html/2603.15603v1) |
| FAB-L | 32.7 / 53.1 | n/a | 27.8 / 45.5 | | [project](https://www.jinkuncao.com/FAB) |
| InstantHMR medium (fit 2) | 39.3 PA | 44.4 PA (EMDB-1) | n/a | 40.0 / 48.8 without fit | [repo](https://github.com/mohamdev/InstantHMR) |
| InstantHMR medium-commercial | 50.7 PA | 72.2 PA | n/a | trained only on commercially usable images | [repo](https://github.com/mohamdev/InstantHMR) |
| Multi-HMR 2.a (predicted camera) | 40.5 / 68.2 / 80.1 | 48.3 / 68.5 / 78.7 | n/a | 2.b: 41.8 / 65.2 / 78.1 on 3DPW | [paper](https://arxiv.org/html/2606.14841v1) |
| CoMotion (full image) | 37.3 / 60.0 | n/a | n/a | oracle crop 36.1 / 63.6 | [paper](https://arxiv.org/html/2504.12186v1) |
| NLF-L (no 3DPW train) | 37.3 / 60.3 | MPJPE 68.4 | n/a | with 3DPW train + fit + smooth: 32.6 / 53.2 | [paper](https://arxiv.org/html/2407.07532v2) |
| GVHMR (3DPW-trained) | 36.2 / 55.6 / 67.2 | 42.7 / 72.6 / 84.2 | 39.5 / 66.0 / 74.4 | offline | [paper](https://arxiv.org/html/2409.06662v1) |
| WHAM (ViT) | 37.8 / 60.8 / 72.5 | 53.4 / 87.3 / 102.9 | 46.2 / 84.1 / 95.5 | online in camera space | [paper](https://arxiv.org/html/2312.07531v1) |
| RAM | 34.1 / 53.0 | n/a | n/a | causality unclear | [paper](https://arxiv.org/html/2603.19929) |
| PromptHMR | 37.1 PA | n/a | 54.5 PA | as quoted in the FAB paper | [FAB paper](https://arxiv.org/html/2611.25801v1) |

- Fast SAM 3D Body claims on-par fidelity with 3DB and better results on LSPET | Source: [Fast SAM 3D Body paper](https://arxiv.org/html/2603.15603v1)
- Multi-HMR 2 on CMU-Panoptic reports N-MPJPE 81.5 vs 84.4 for Multi-HMR; Hi4D F1 100% and Harmony4D recall 97% (close interaction) | Source: [Multi-HMR 2 paper](https://arxiv.org/html/2606.14841v1)
- Tracking on PoseTrack21: CoMotion MOTA 71.4 / IDF1 79.5 (bug-fixed evaluation) vs 4DHumans 56.7 / 70.9 | Source: [CoMotion paper](https://arxiv.org/html/2504.12186v1); Multi-HMR 2.b MOTA 65.5 / IDF1 75.2 and CoMotion 70.1 / 79.5 in the Multi-HMR 2 table | Source: [Multi-HMR 2 paper](https://arxiv.org/html/2606.14841v1); RAM MOTA 74.4 / IDF1 85.9 | Source: [RAM paper](https://arxiv.org/html/2603.19929)
- World-space EMDB-2 WA-MPJPE through FAB's common pipeline: SAM 3D Body 56.0, Fast SAM 3D Body 56.3, FAB-H 55.4, FAB-L 57.1, NLF-L 60.4, FAB-S 61.9 (raw world methods: GVHMR 109.1, WHAM 148.8, TRAM 93.3) | Source: [FAB paper](https://arxiv.org/html/2611.25801v1)
- AGORA: NLF claims it outperforms prior work in SMPL-X prediction (numbers not in the part I read) | Source: [NLF paper](https://arxiv.org/html/2407.07532v2); AiOS reports AGORA and BEDLAM tables on its repo | Source: [AiOS](https://github.com/ttxskk/AiOS)

Feet and contact
- SAM 3D Body reports feet only as 2D PCK over 6 foot keypoints; no 3D foot metric or heel / toe split | Source: [SAM 3D Body paper](https://arxiv.org/pdf/2602.15989)
- FAB contact F1 (EMDB-2 static / RICH static / MOYO / RICH human-scene contact): FAB causal video model 0.69 / 0.89 / 0.87 / 0.97; WHAM 0.63 / 0.87 / 0.66 / 0.91; GVHMR 0.71 / 0.89 / 0.61 / 0.90 | Source: [FAB paper](https://arxiv.org/html/2611.25801v1)
- FAB says its dense head's 2D feet beat SAM 3D Body on COCO-WholeBody foot labels (no number given) | Source: [FAB paper](https://arxiv.org/html/2611.25801v1)
- Foot sliding on EMDB-2 (mm): FAB-L 6.8, SAM 3D Body 6.3, TRAM 13.9, GVHMR 3.4; these include FAB's offline world optimisation, so they are not live numbers | Source: [FAB paper](https://arxiv.org/html/2611.25801v1)
- GVHMR predicts stationary probabilities for toes and heels and uses them with IK in post-processing; foot sliding RICH 3.0, EMDB-2 3.5; WHAM 3.3 and 4.4 | Source: [GVHMR paper](https://arxiv.org/html/2409.06662v1)
- WHAM predicts foot-ground contact probability and uses it in a trajectory refiner; EFVE on EMDB-2 19.8 with refinement vs 20.9 without | Source: [WHAM paper](https://arxiv.org/html/2312.07531v1)

### Inferences
- PA-MPJPE differences of 5 to 7 mm between the SAM 3D Body family and InstantHMR / Multi-HMR 2 / CoMotion are real but probably smaller than the visual effect of jitter and foot sliding in a live mirror (my judgement). For Echo Park, feet behaviour and temporal stability may decide the winner more than PA-MPJPE.
- Planted feet are not solved by any per-frame model alone. The practical route is a per-foot contact signal (FAB's causal GRU, or our own heuristics on toe and heel velocity) driving foot-lock IK in Unreal (my judgement).
- 3DPW, EMDB and RICH contain mostly everyday motion; none of the reached sources tests dance, so spins and fast footwork remain untested.

### Gaps
- No AIST++ (dance) results found for any 2025 to 2026 HMR model in the reached sources.
- No camera-space EMDB number for FAB in the parts I read; no RICH number for InstantHMR or Multi-HMR 2.
- Human3R's own accuracy rows were cut off in the fetched page.
- CameraHMR, TokenHMR, SMPLer-X / SMPLest-X and BEV numbers not retrieved.

## 4. Speed: what runs live for 5 people on an RTX 5090 shared with Unreal, and on the 8 GB laptop

### Takeaway
Measured numbers make InstantHMR (about 3 ms per person plus detector) and FAB-S / FAB-L (64 / 39 fps for one person on an RTX 4070 Ti SUPER) the only sourced options that can plausibly hit 30 fps for 5 people while Unreal renders. Fast SAM 3D Body (about 65 ms per frame on an RTX 5090, single person) and original SAM 3D Body (8.5 fps body-only on a 4070 Ti SUPER) are not live for 5 people. Multi-HMR v1 ViT-S runs 29 ms per image on a V100 regardless of people count; Multi-HMR 2 has no published inference speed.

### Cited Findings
- FAB end-to-end, one person, RTX 4070 Ti SUPER with TensorRT engines: FAB-S 63.8 fps, FAB-L 39.2 fps, FAB-H 21.8 to 24.9 fps; SAM 3D Body's body-only eager-PyTorch path runs 8.5 fps on the same card, so FAB-L is about 4.6x faster | Source: [FAB project page](https://www.jinkuncao.com/FAB); [noahcao/FAB](https://github.com/noahcao/FAB)
- FAB's YOLO11m one-class detector runs at 246 fps; no multi-person or per-person batching numbers are given | Source: [FAB paper](https://arxiv.org/html/2611.25801v1)
- InstantHMR: model alone 0.70 ms (nano) to 0.98 ms (medium) on an RTX 4070 with TensorRT; full per-person stage 2.8 ms (fit 1) to 3.3 ms (fit 2); the RF-DETR medium detector at about 27 ms is the slow stage, with a nano detector or detector stride suggested for live use; about 5 ms per person on a Galaxy S23 NPU | Source: [InstantHMR repo](https://github.com/mohamdev/InstantHMR)
- Fast SAM 3D Body: about 65 ms per frame on an RTX 5090 in the humanoid teleoperation setting | Source: [paper](https://arxiv.org/html/2603.15603v1); [project page](https://yangtiming.github.io/Fast-SAM-3D-Body-Page). On an RTX 6000 Ada, per-crop throughput rose from about 2 fps to 8 to 10 fps, and per-frame throughput with detected boxes from 0.6 to 1.0 fps to 6.3 to 8.3 fps | Source: [paper](https://arxiv.org/html/2603.15603v1)
- The Fast SAM 3D Body paper describes original SAM 3D Body as taking several seconds per image (sub-fps) | Source: [paper](https://arxiv.org/html/2603.15603v1). This conflicts with FAB's figure of 8.5 fps body-only on a 4070 Ti SUPER | Source: [FAB project page](https://www.jinkuncao.com/FAB); the difference is probably body-only path vs full pipeline with hands, MoGe and SMPL fitting (my judgement).
- Multi-HMR v1 runtimes on V100-32GB: 896 ViT-L 126 ms, 672 ViT-L 74 ms, 672 ViT-B 43 ms, 672 ViT-S 29 ms | Source: [naver/multi-hmr](https://github.com/naver/multi-hmr)
- Multi-HMR 2 resizes input so the longest side is 768 px; no inference speed given; the first Anny model instantiation takes a few minutes and --compile adds a 5 to 30 s first compile | Source: [paper](https://arxiv.org/html/2606.14841v1); [repo](https://github.com/naver/multi-hmr2)
- CoMotion averages 176 ms per frame on a V100 on PoseTrack21 val (4DHumans 2163 ms, PARE 258 ms), input padded to 512 x 512 | Source: [CoMotion paper](https://arxiv.org/html/2504.12186v1)
- Human3R runs at about 15 fps with an 8 GB memory footprint (GPU not stated in the part read) | Source: [Human3R paper](https://arxiv.org/html/2510.06219v1)
- WHAM: core network about 200 fps; full pipeline about 9 fps online at batch 1 on an A100, excluding SLAM | Source: [WHAM paper](https://arxiv.org/html/2312.07531v1)
- GVHMR: network 280 ms for 1430 frames on an RTX 4090, but preprocessing (YOLOv8, ViTPose, ViT features, DPVO) about 32 ms per frame | Source: [GVHMR paper](https://arxiv.org/html/2409.06662v1)
- RAM reports 10.32 fps on PoseTrack21 vs 5.68 for CoMotion (GPU not stated) | Source: [RAM paper](https://arxiv.org/html/2603.19929)
- PEAR reports about 100 fps on an RTX 4090 in FP32 (single person) | Source: [PEAR paper](https://arxiv.org/html/2601.22693v1)
- The SAM 3D Body DINOv3 checkpoint is 2.1 GB and the MHR model file 696 MB, as mirrored for BlendCap | Source: [Blendcap/sam-3d-body](https://huggingface.co/Blendcap/sam-3d-body)

### Inferences (my estimates, not measured)
- 5 people, RTX 5090 shared with UE 5.9:
  - InstantHMR medium: about 15 ms of per-person work for 5 people on an RTX 4070, plus a detector that can run every few frames. On a 5090 this should leave large headroom for Unreal. Most likely to hold 60 fps.
  - FAB-S: about 16 ms end to end for one person on a 4070 Ti SUPER. With 5 crops batched on a much faster 5090, 30 fps for 5 people looks feasible. FAB-L (about 25 ms for one person on a 4070 Ti SUPER) for 5 people is borderline for 30 fps once Unreal shares the GPU; batching and CUDA graphs decide it. Must be measured.
  - Fast SAM 3D Body: 65 ms for one person on a 5090 already means about 15 fps. For 5 people it would likely be well under 15 fps. Not live at 30 fps.
  - Multi-HMR v1 / v2 one-shot ViT-L: cost does not grow with people; a 5090 should be several times faster than a V100, so 672 to 768 px ViT-L may reach 30 fps, but there is no published number for v2.
  - CoMotion: 176 ms on a V100 suggests perhaps 40 to 60 ms on a 5090, so around 15 to 25 fps. Borderline.
  - Human3R: 15 fps on its test GPU; not enough headroom for 5 people plus Unreal.
- GPU sharing: ML inference and the Unreal render compete for SMs and memory bandwidth on one GPU; plan for a sizeable throughput loss versus standalone numbers (my rule of thumb, not sourced). TensorRT engines and CUDA graphs help keep latency steady.
- RTX 5060 Laptop, 8 GB: InstantHMR (32M parameters, runs on a phone NPU) will fit easily. FAB-S and FAB-L should fit in FP16. SAM 3D Body / Fast SAM 3D Body weights are about 2.8 GB plus detector and MoGe, so they likely fit for single-person testing but will be slow. Human3R's 8 GB footprint will not fit alongside the Unreal editor.

### Gaps
- No source measures any of these models with 4 to 5 people per frame on an RTX 5090, or while a game engine renders on the same GPU.
- No measured RTX 5060 Laptop numbers for any HMR model.
- Multi-HMR 2 inference speed and VRAM unknown.

## 5. Temporal stability, jitter, occlusion, back to camera, spins

### Takeaway
Top-down per-frame models (SAM 3D Body family, FAB, InstantHMR, NLF) have no built-in temporal model, so live stability depends on causal filtering we add. FAB's own jerk measurement puts SAM 3D Body and FAB far smoother than WHAM, GVHMR, TRAM and GEM-X on EMDB-2, but after offline smoothing. Online multi-person trackers (CoMotion, Multi-HMR 2) keep identities, and CoMotion keeps updating hidden people, which suits the "bridge occlusions with prediction" requirement. Evidence on back-to-camera and fast spins is thin everywhere.

### Cited Findings
- Jerk on EMDB-2 (10 m/s^3, lower is smoother): FAB-L 5.3, SAM 3D Body 5.2, NLF-L 5.7, DuoMo 9.5, GVHMR 16.1, TRAM 18.6, WHAM 22.0, GEM-X 35.3. FAB smooths each track offline with a zero-phase Gaussian in its world pipeline, so these are not live-causal figures | Source: [FAB paper](https://arxiv.org/html/2611.25801v1)
- InstantHMR offers one-euro or alpha-beta pose filters tuned on 3DPW and EgoHumans; the authors report about a third less jitter, slightly lower error and under half a frame of lag; an alternative --smooth mode is steadier but lags on fast motion | Source: [InstantHMR repo](https://github.com/mohamdev/InstantHMR)
- CoMotion keeps updating poses for people not visible in the current frame so it can "snap" back when they reappear, but does not model long occlusions or re-identification; tracks can collapse into one identity and identity switches occur; the paper says 4DHumans sometimes jumps abruptly on truncated or hard poses while CoMotion is more temporally coherent | Source: [CoMotion paper](https://arxiv.org/html/2504.12186v1)
- Multi-HMR 2 authors say the DETR design is robust to heavy occlusion and close interaction (Hi4D, Harmony4D results) | Source: [Multi-HMR 2 paper](https://arxiv.org/html/2606.14841v1)
- SAM 3D Body handles people separately without modelling multi-person interaction; mask prompts improve close-interaction results; body aPCK 76.27 on back or side views in its SA-1B Hard breakdown; "inverted body" feet aPCK 72.19 vs 30.01 for CameraHMR | Source: [SAM 3D Body paper](https://arxiv.org/pdf/2602.15989)
- The OnlineHMR authors describe Human3R as online but with less accurate local motion and "unnatural jitter"; they propose an STFT-based jitter metric because Accel and Jitter depend on the action type | Source: [OnlineHMR paper](https://arxiv.org/html/2603.17355v1)
- Human3R performance degrades beyond its 4-frame training length; the authors reset the state every 100 frames | Source: [Human3R paper](https://arxiv.org/html/2510.06219v1)
- FAB limitations: failures on challenging poses such as yoga or gymnastics; favours speed over absolute accuracy | Source: [FAB paper](https://arxiv.org/html/2611.25801v1)
- GVHMR Accel on 3DPW 5.0 vs WHAM 6.6 (offline smoothing advantage) | Source: [GVHMR paper](https://arxiv.org/html/2409.06662v1)

### Inferences
- With fixed side-by-side marks, mutual occlusion should be partial and short. A top-down model plus a causal filter, a confidence gate and a short-horizon pose predictor (for example constant velocity in rotation space, or a small learned predictor) is the realistic design (my judgement).
- Fast spins and back-to-camera views are where single-image models tend to flip left and right. The SAM 3D Body family is reported to handle hard poses better than older models, but no source tests spins (my judgement from the aPCK numbers above).

### Gaps
- No user reports or issue threads on live jitter for FAB, InstantHMR or Fast SAM 3D Body were reachable (search budget exhausted); all three are weeks to months old.
- No quantitative back-to-camera or spin evaluation for any candidate.

## 6. Real-time demos and deployments

### Takeaway
The only sourced live systems are single-person: Fast SAM 3D Body drives a Unitree G1 humanoid from one RGB camera at about 65 ms per frame on an RTX 5090, and FAB retargets to a Unitree G1. InstantHMR is the most deployment-ready (ONNX graphs, TensorRT FP16, Windows support, multi-person CLI). I found no published 30 fps, 4 to 5 person HMR demo streaming into Unreal.

### Cited Findings
- Fast SAM 3D Body demo: vision-only teleoperation of a Unitree G1 from a single RGB stream (lifting a box, kneeling, squats, locomotion); the repo includes RealSense recording and publisher scripts; TensorRT is optional for YOLO-Pose, the MoGe encoder and the DINOv3 backbone; setup is via shell scripts (Linux-style) and Windows is not addressed | Source: [project page](https://yangtiming.github.io/Fast-SAM-3D-Body-Page); [GitHub](https://github.com/yangtiming/Fast-SAM-3D-Body)
- A tech blog describes Fast SAM 3D Body as usable with a webcam feed for real-time use | Source: [Korben](https://korben.info/en/fast-sam-3d-body-ai-3d-scan-65ms.html)
- FAB: TensorRT engines produce the quoted fps (docs/acceleration.md); needs Python 3.10+, PyTorch 2.4+ and CUDA; a motion retargeter maps to a Unitree G1; no webcam demo mentioned | Source: [noahcao/FAB](https://github.com/noahcao/FAB); [project page](https://www.jinkuncao.com/FAB)
- InstantHMR ships ONNX graphs; TensorRT FP16 via tensorrt-cu12 10.15; engine build takes about 2 minutes for the network and 4 to 10 minutes per fit graph, then cached; runs on Linux or Windows with NVIDIA driver 525+, Python 3.10 to 3.12; devices cuda, tensorrt, cpu, coreml | Source: [InstantHMR repo](https://github.com/mohamdev/InstantHMR)
- ROMP / simple_romp: pip-installable on Linux, Windows and Mac; exports fbx, glb and bvh; a third-party Blender add-on and a VMC protocol implementation exist | Source: [Arthur151/ROMP](https://github.com/Arthur151/ROMP)
- CoMotion: demo takes a video file or image folder, no webcam mode; a CoreML detection stage is provided for macOS | Source: [apple/ml-comotion](https://github.com/apple/ml-comotion)
- Multi-HMR 2: video input and online tracking supported; no webcam mode; rendering is slow (100 to 200 ms per frame); a hosted online demo exists | Source: [naver/multi-hmr2](https://github.com/naver/multi-hmr2)
- BlendCap: Blender add-on that turns video into retargeted animation with SAM 3D Body (offline, BVH export, single person; multi-person on roadmap) | Source: [Arcomade/BlendCap](https://github.com/Arcomade/BlendCap)
- ComfyUI has a built-in SAM3D Body prediction node with multi-person support via SAM3 video tracks | Source: [ComfyUI docs](https://docs.comfy.org/de/built-in-nodes/SAM3DBody_Predict.md)
- GEM-X is listed as running on Linux, Windows and macOS (A100 tested, Ampere listed) | Source: [nvidia/GEM-X model card](https://huggingface.co/nvidia/GEM-X/blob/main/README.md)

### Inferences
- Any choice will need our own glue: webcam capture, detector, batched TensorRT inference, causal filter, and a stream into Unreal (Live Link plugin or shared memory). That glue is the same for FAB, InstantHMR and Fast SAM 3D Body because they share MHR (my judgement).
- InstantHMR has the least engineering risk on Windows; FAB and Fast SAM 3D Body are Linux-first research code and may need porting work or WSL2 (my judgement).

### Gaps
- No community TensorRT or ONNX ports of FAB, Fast SAM 3D Body or Multi-HMR 2 were found (search budget exhausted).
- No Unreal Live Link plugin for SMPL, MHR or Anny driven by a live HMR model was found.

## 7. Skeleton conversion to Unreal (mannequin, MetaHuman)

### Takeaway
SMPL-family output is the easiest to retarget because many tools exist (24 joints, axis-angle). MHR provides an FBX rig and official MHR to SMPL / SMPL-X converters, and Fast SAM 3D Body adds a fast learned MHR to SMPL mapping. The likely Unreal path is to import the body model's FBX skeleton, drive it from live rotations, and use Unreal's IK Retargeter to the mannequin or MetaHuman, with foot-lock IK on top.

### Cited Findings
- SMPL pose data is 24 joints as axis-angle rotation vectors (N x 72) plus pelvis translation; SMPL-to-FBX (MIT) converts this to FBX via the Autodesk FBX SDK or loads it in Blender via an add-on; it targets the SMPL Unity model and AIST++ naming, not Unreal | Source: [softcat477/SMPL-to-FBX](https://github.com/softcat477/SMPL-to-FBX)
- GVHMR outputs SMPL-X local body pose as 21 joints x 3 values | Source: [GVHMR paper](https://arxiv.org/html/2409.06662v1)
- MHR ships an FBX rig (lod?.fbx) with blendshapes and has MHR to SMPL / SMPL-X conversion tools; no game-engine tools are listed | Source: [facebookresearch/MHR](https://github.com/facebookresearch/MHR)
- Fast SAM 3D Body replaces iterative MHR to SMPL fitting with a learned feed-forward mapping, over 10,000x faster, with claimed millimetre-level precision | Source: [Fast SAM 3D Body paper](https://arxiv.org/html/2603.15603v1)
- FAB outputs both MHR and SMPL meshes per person | Source: [noahcao/FAB](https://github.com/noahcao/FAB)
- BlendCap retargets SAM 3D Body output to Rigify, Auto-Rig Pro, CloudRig, Mixamo and custom rigs (FK and IK) with a bone-map editor, plus foot locking and smoothing passes (offline, in Blender) | Source: [Arcomade/BlendCap](https://github.com/Arcomade/BlendCap)
- Anny poses are one 4x4 transform per bone (104 or 163 bones), with a "-blender" orientation option; no FBX or game-engine export listed | Source: [naver/anny](https://github.com/naver/anny)
- simple_romp exports SMPL motion to fbx, glb and bvh and has a VMC protocol output | Source: [Arthur151/ROMP](https://github.com/Arthur151/ROMP)
- GEM-X outputs SOMA format (77 joints) | Source: [nvidia/GEM-X model card](https://huggingface.co/nvidia/GEM-X/blob/main/README.md)

### Inferences
- For a live mirror, converting MHR to SMPL is optional. Driving an MHR-skeleton skeletal mesh in Unreal directly and retargeting to the dancers avoids a lossy step (my judgement). Because MHR pose parameters include scalings, the per-joint scale channels should be ignored or fixed when driving a game skeleton.
- Unreal 5's IK Retargeter can run at runtime inside an Animation Blueprint, so a source skeleton (SMPL or MHR) can drive a mannequin or MetaHuman live [unverified for UE 5.9 specifically; based on general UE 5 knowledge].
- Foot quality in Unreal will depend on foot-lock IK fed by contact flags; FAB's heel and toe contacts map directly onto that (my judgement).

### Gaps
- No sourced live Unreal plugin for SMPL, MHR or Anny found; Meshcapade's plugin offerings could not be checked.
- MHR skeleton joint naming and rest pose relative to the UE mannequin not verified.

## 8. Licence and cost

### Takeaway
SAM 3D Body weights are under Meta's SAM License, which is royalty-free and does not forbid commercial use (with trade-control and weapons restrictions). Most high-accuracy derivatives (FAB weights, InstantHMR nano to medium, NLF, CoMotion) are research-only, and anything that outputs SMPL or SMPL-X needs a separate commercial body-model licence from Meshcapade / Max Planck Innovation, with no public price. The YOLO detectors used by SAM 3D Body tooling are AGPL-3.0.

### Cited Findings

| Item | Code | Weights | Body model | Commercial route | Source |
|---|---|---|---|---|---|
| SAM 3D Body | SAM License | SAM License | MHR (code Apache 2.0) | SAM License is royalty-free and grants use, reproduction, distribution and modification; prohibits ITAR, military, nuclear, espionage and weapons uses; requires trade-control compliance; ScanCode category "Proprietary Free" | [repo](https://github.com/facebookresearch/sam-3d-body), [SAM License text](https://scancode-licensedb.aboutcode.org/sam-2025-11-19.html), [MHR](https://github.com/facebookresearch/MHR) |
| Fast SAM 3D Body | MIT | uses 3DB weights (SAM License) | MHR; SMPL output needs an SMPL licence | SAM License for weights; SMPL via Meshcapade | [repo](https://github.com/yangtiming/Fast-SAM-3D-Body) |
| FAB | Apache 2.0, except SAM-derived files (SAM License) and DINOv3 files (DINOv3 License) | Research and non-commercial only | MHR plus SMPL fit | Not stated; would need agreement with the author and upstream rights holders [unverified] | [noahcao/FAB](https://github.com/noahcao/FAB) |
| InstantHMR | Apache 2.0 | SAM License; nano to medium non-commercial because of training-image terms; medium-commercial allowed | MHR | Use medium-commercial (lower accuracy) or negotiate | [repo](https://github.com/mohamdev/InstantHMR) |
| Multi-HMR 2 | Not stated on README | Not stated | Anny (Apache 2.0 code, CC0 assets) | Unknown | [repo](https://github.com/naver/multi-hmr2), [Anny](https://github.com/naver/anny) |
| Multi-HMR v1 | LICENSE.txt / NOTICE.txt (could not be fetched) | separate Anny checkpoint licence | SMPL-X needs registration | Unknown | [repo](https://github.com/naver/multi-hmr) |
| CoMotion | Apple sample code licence | Apple ML Research Model License: research only, excludes product development and commercial services | SMPL | None published | [model licence](https://raw.githubusercontent.com/apple/ml-comotion/main/LICENSE_MODEL.md) |
| GEM-X | Apache 2.0 | NVIDIA Open Model License, "ready for commercial or non-commercial use" | SOMA | Commercial allowed under that licence | [model card](https://huggingface.co/nvidia/GEM-X/blob/main/README.md) |
| NLF | MIT | Non-commercial research | SMPL family | Not stated | [repo](https://github.com/isarandi/nlf) |
| WHAM | MIT | "research purposes" per paper | SMPL | Not stated | [repo](https://github.com/yohanshin/WHAM), [paper](https://arxiv.org/html/2312.07531v1) |
| 4D-Humans | MIT | not stated | SMPL | Not stated | [repo](https://github.com/shubham-goel/4D-Humans) |
| ROMP / BEV / TRACE | Apache 2.0 | not stated | SMPL | Not stated | [repo](https://github.com/Arthur151/ROMP) |
| GVHMR | LICENSE not readable on page; paper CC BY-NC-SA 4.0 | not stated | SMPL-X | Not stated | [repo](https://github.com/zju3dv/GVHMR), [paper](https://arxiv.org/html/2409.06662v1) |

- SMPL licence: academic and non-commercial only; bars commercial products and services, "production of other artefacts for commercial purposes", redistribution and training commercial models; commercial licensing through Meshcapade, enquiries to smpl@max-planck-innovation.de; no price given | Source: [SMPL model licence](https://smpl.is.tue.mpg.de/modellicense.html)
- SMPL-X licence: academic research only; commercial licensing through Meshcapade.com, enquiries to smpl@max-planck-innovation.de; no price given | Source: [SMPL-X model licence](https://smpl-x.is.tue.mpg.de/modellicense.html)
- YOLO11m-pose (used in SAM 3D Body tooling) is AGPL-3.0; MoGe-2 is MIT | Source: [Blendcap/sam-3d-body](https://huggingface.co/Blendcap/sam-3d-body)
- Anny's "smplx" topology is non-commercial only, while its default topology and rig are Apache 2.0 / CC0 | Source: [naver/anny](https://github.com/naver/anny)

### Inferences
- For a commercial venue, the cleanest stack is SAM License weights plus MHR with no SMPL step, staying in MHR space end to end (my judgement). That favours Fast SAM 3D Body (with 3DB weights) and InstantHMR medium-commercial on licence grounds; FAB weights would need a licence from the author.
- The AGPL YOLO detector can be swapped for a permissively licensed detector (for example RF-DETR, which InstantHMR uses) [RF-DETR licence unverified], or covered by an Ultralytics enterprise licence [price unverified].

### Gaps
- Meshcapade's commercial SMPL / SMPL-X price is not public in any source I reached.
- Multi-HMR 2 and Multi-HMR v1 licence texts could not be fetched; from memory, Multi-HMR v1 was CC BY-NC-SA 4.0 [unverified].
- The MHR model-asset licence is not stated on the MHR repo page; MHR code is Apache 2.0.
- FAB's route to commercial weights is not stated.

## 9. Ranked shortlist for Echo Park

### Takeaway
Ranked for "how accurately and cleanly the dancers copy 4 to 5 guests live on one RTX 5090": (1) FAB-L with its causal heel / toe contact model, (2) InstantHMR medium, (3) Fast SAM 3D Body. Best heavy-quality pick: Fast SAM 3D Body (SAM 3D Body accuracy, TensorRT), with FAB-H as the fallback if it cannot hold frame rate. Best fast pick: InstantHMR. All three output MHR, so one Unreal retarget path serves the whole head-to-head.

### Cited Findings
- FAB-L: 3DPW PA-MPJPE 32.7, RICH 27.8; 39.2 fps for one person on an RTX 4070 Ti SUPER; causal contact GRU with best or near-best contact F1; MHR plus SMPL output; weights non-commercial | Source: [project](https://www.jinkuncao.com/FAB), [paper](https://arxiv.org/html/2611.25801v1), [repo](https://github.com/noahcao/FAB)
- InstantHMR medium: 3DPW PA-MPJPE 39.3 with fit; about 3 ms per person on an RTX 4070 with TensorRT; ONNX, Windows, built-in causal filters with under half a frame of lag; commercial variant available | Source: [repo](https://github.com/mohamdev/InstantHMR)
- Fast SAM 3D Body: 3DB-level PA-MPJPE (3DPW 29.7 to 30.4) at about 65 ms per frame for one person on an RTX 5090; MIT code, SAM License weights | Source: [paper](https://arxiv.org/html/2603.15603v1), [repo](https://github.com/yangtiming/Fast-SAM-3D-Body)
- Reserves: Multi-HMR 2 (one-shot, online tracking, robust to close interaction, Anny) | Source: [paper](https://arxiv.org/html/2606.14841v1); CoMotion (online multi-person, predicts through occlusion, research-only licence) | Source: [paper](https://arxiv.org/html/2504.12186v1)

### Inferences
1. FAB-L (try FAB-S if the 5-person frame rate falls short). Reason: closest to SAM 3D Body accuracy among real-time models, and the only one with a published causal heel and toe contact signal, which directly serves "planted feet". Risks: released Nov 2026, multi-person cost unmeasured, Linux-first, weights non-commercial (licence must be negotiated), AGPL YOLO detector.
2. InstantHMR medium (best "fast" pick). Reason: measured per-person cost an order of magnitude below anything else, Windows and TensorRT ready, causal filters included, multi-person CLI, commercial weights exist. Risks: about 6 to 7 mm worse PA-MPJPE than FAB-L on 3DPW, no foot-contact output, small new project.
3. Fast SAM 3D Body (best "heavy quality" pick). Reason: the accuracy ceiling of the field in TensorRT form, and the cleanest licence (SAM License plus MIT). Risks: likely well under 30 fps for 5 people on a shared 5090; its role in the head-to-head is to show what quality the faster two give up. If it cannot run live, swap in FAB-H (about 25 fps for one person on a 4070 Ti SUPER).
- Why the one-shot models are not in the top 3: Multi-HMR 2 and CoMotion are the natural answer to occlusion and tracking, but their 3DPW PA-MPJPE is 4 to 8 mm worse than FAB-L, CoMotion's licence has no commercial route, and Multi-HMR 2 has no published speed. Keep Multi-HMR 2 as the first substitute if the top-down models fail under overlap.
- Common design for all three: detector (or fixed boxes per floor mark), batched TensorRT inference, causal one-euro style filter, confidence gating with short-horizon prediction during occlusion, MHR skeleton in Unreal via Live Link, IK Retargeter to the dancer, foot-lock IK from contact flags.

### Gaps
- No candidate has been measured with 5 people on an RTX 5090 while Unreal renders; this is the first thing the head-to-head must measure.
- No dance-specific (AIST++) or spin evaluation exists for any shortlisted model.
- Keypoint-based alternatives (2D or 3D keypoints plus IK) are covered by another researcher and are not compared here.
