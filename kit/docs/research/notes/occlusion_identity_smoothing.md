# Keeping live multi-person tracking stable: identity, occlusion bridging, smoothing and feet

## Brief

Topic: how to keep live, single-webcam, multi-person body tracking stable through occlusion, crossings and fast dance motion, as of 18 December 2026, for "Echo Park" at House of Hype (Unreal Engine 5.9, one RGB webcam, 4 to 5 guests side by side in marked boxes in a lit green room, 30 s live takes, pose only with each dancer pinned to its mark, RTX 5090 shared with rendering, no licence restriction but licence and cost must be recorded).

Objective: a sourced brief of the best causal, real-time techniques to (1) keep each guest bound to the right on-screen dancer for a 30 s take, (2) bridge moments when a person is partly or fully hidden, using prediction and interpolation, (3) remove jitter without visible lag, and (4) keep feet planted. Each technique with evidence, latency cost, implementation effort and licence, ending with a recommended combination.

Key questions covered below:
1. Identity: which trackers hold up in dance scenes (DanceTrack results), mask and 3D-aware trackers, and the simplest robust scheme for our fixed-slot setting.
2. Occlusion bridging in real time: classical filters, learned motion priors and predictors, occlusion-robust models; what runs at frame rate and what quality to expect over 0.2 to 2 s gaps.
3. Jitter and lag: One Euro, Savitzky-Golay, Kalman, learned smoothers, latency compensation, tuning, and what commercial live mocap tools do.
4. Feet: real-time contact detection, foot locking, avoiding sliding with a pinned root.
5. Combining evidence: 2D keypoints or masks to prompt or correct a mesh model; fusing trackers.
6. Dance-specific failure modes and capture-side fixes.
7. Recommended combination for our constraints (with a technique table).

Scope note: the choice of base pose or mesh model is covered by other researchers. This file is about the stabilisation layer that sits around whatever model is chosen. Offline methods appear only as a reference for the quality ceiling.

Method note: web research only, 18 December 2026. Several pages were read as stored copies dated October to December 2026. The web search budget ran out near the end, so a few planned checks (code licences on GitHub, a December 2026 face-based long-range tracking paper, an SCA 2026 filter comparison poster) were not done; these are listed under Gaps. No page contained instructions addressed to an AI.

Assumptions: guests stand 2.5 to 5 m away, camera fixed and calibrated once, floor visible, 60 fps capture. UAE mains frequency is 50 Hz [unverified, general knowledge], which matters for flicker.

---

## 1. Identity: keeping each guest bound to the right dancer

### Takeaway
Benchmark trackers have improved a lot on DanceTrack (the dance-specific MOT benchmark), from about 48 HOTA (ByteTrack) to about 68 to 70 HOTA (MeMoSORT, the SAMOFT add-on, MOTIP, MOTRv2) by 2025 to 2026, but even the best still swap identities regularly on free-roaming dancers. Our setting removes most of the hard part: guests start in known boxes, mostly stay there, the camera is fixed and the take is 30 s. The most robust scheme is a fixed-slot assigner (floor position of the feet plus appearance captured during the countdown, with hysteresis and gated re-acquisition), with a modern motion tracker or mask tracker only as a helper during overlaps.

### Cited Findings
- DanceTrack test results as tabulated in the MeMoSORT paper (HOTA / AssA / IDF1 / MOTA): ByteTrack 47.7 / 32.1 / 53.9 / 89.6; OC-SORT 55.1 / 40.4 / 54.9 / 92.2; Deep OC-SORT 61.3 / 45.8 / 61.5 / 92.3; Hybrid-SORT 62.2 HOTA; DiffMOT 62.3 / 47.2 / 63.0 / 92.8; UCMCTrack 63.6 / 51.3 / 65.0 / 88.9; TrackTrack (CVPR 2025) 66.5 / 52.9 / 67.8 / 93.6; MeMoSORT 67.9 / 54.3 / 68.0 / 93.4. No FPS column is given. Source: [MeMoSORT, arXiv 2508.09796, Aug 2025](https://arxiv.org/html/2508.09796v1)
- MeMoSORT replaces the linear Kalman motion model with an LSTM memory plus MLP compensation (with the physical model as fallback), and uses a motion-adaptive IoU that enlarges boxes according to speed. The authors call it simple, online, real-time and lightweight but give no FPS in the readable text; code and licence not found. Source: [MeMoSORT](https://arxiv.org/html/2508.09796v1)
- SAMOFT (10 May 2026) is a training-free add-on that uses SAM masks and dense optical flow inside an existing SORT-style tracker. On DanceTrack test: Hybrid-SORT + SAMOFT 68.2 HOTA / 71.5 IDF1 / 57.1 AssA; OC-SORT + SAMOFT 63.8 / 65.9 / 49.8 (a gain of +9.2 HOTA and +11.3 IDF1 over OC-SORT). The same table lists MOTIP (CVPR 2025) at 69.6 HOTA / 74.7 IDF1 / 60.4 AssA and MOTRv2 at 69.9 HOTA. Speed and code were not in the readable text. Source: [SAMOFT, arXiv 2605.09417](https://arxiv.org/html/2605.09417v1)
- Conflict: OC-SORT is listed at 55.1 HOTA in the MeMoSORT table and 54.6 HOTA in the SAMOFT table; small differences of this kind usually come from different detector or evaluation settings. Sources: [MeMoSORT](https://arxiv.org/html/2508.09796v1); [SAMOFT](https://arxiv.org/html/2605.09417v1)
- SAM 3.1 (released 27 March 2026 per the page) adds "Object Multiplex": up to 16 objects tracked in one forward pass with shared memory. Reported speed on one H100: about 16 fps (SAM 3) to about 32 fps (SAM 3.1) at medium object counts. Checkpoints (facebook/sam3.1) require an access request on Hugging Face; the licence was not named on the page. Source: [Labellerr, SAM 3 vs SAM 3.1](https://www.labellerr.com/blog/sam-3-vs-sam-3-1-performance-comparison/)
- CoMotion (Apple, ICLR 2025) does not match detections frame to frame. It updates every existing track directly from new image features (cross-attention plus GRU) and only uses a detector to start new tracks (a new track starts only if its OKS with all existing tracks is below 0.2). It can keep updating a partly visible person from cues such as visible feet, but it does not model long occlusions or re-identify. PoseTrack21 (after an evaluation fix): MOTA 71.4 / IDF1 79.5 versus 56.7 / 70.9 for 4DHumans. Body model SMPL. Source: [CoMotion paper](https://arxiv.org/html/2504.12186v1)
- CoMotion code and weights are at github.com/apple/ml-comotion, with separate LICENSE.md (code) and LICENSE_MODEL.md (weights) files whose terms I could not read; SMPL must be obtained separately from the SMPL website. Source: [ml-comotion GitHub](https://github.com/apple/ml-comotion)
- RAM ("Recover Any 3D Human Motion in-the-Wild", 2026, arXiv 2603.19929) builds identity on SAM2 with a Kalman-filter motion selector that fuses the mask score with a motion-consistency score, plus a moving-average memory instead of FIFO. Self-reported zero-shot results: PoseTrack18 HOTA 66.4 with 15 ID switches versus CoMotion 54.9 with 344 and reproduced 4DHumans 58.0 with 349; PoseTrack21 IDF1 85.9 versus CoMotion 79.5. Speed on PoseTrack21: RAM 10.32 FPS, CoMotion 5.68 FPS, 4DHumans 0.51 FPS (hardware not captured). No code link or licence found. Source: [RAM, arXiv 2603.19929](https://arxiv.org/html/2603.19929)
- PHALP (the tracker inside 4DHumans) needs Detectron2, a neural mesh renderer and SMPL; the fork page states no licence. Source: [PHALP GitHub](https://github.com/berkeleyvl/PHALP). Its speed as part of 4DHumans is about 0.5 FPS per the RAM comparison. Source: [RAM](https://arxiv.org/html/2603.19929)

### Inferences
- PHALP / 4DHumans are not usable live (about 0.5 FPS). CoMotion (about 6 FPS in RAM's measurement) and RAM (about 10 FPS) are also below frame rate as reported, though hardware is unknown and an RTX 5090 with TensorRT might change this. They are useful as ideas, not as drop-in live trackers.
- DanceTrack is much harder than our case: dancers there roam freely, cross often and look alike. Our guests are pinned to marks, start in known positions, and wear different clothes. The identity problem therefore reduces to "assign each detected body to one of 5 fixed slots each frame", which is a tiny assignment problem.
- Recommended simple scheme (fixed-slot assigner), all causal and costing well under 1 ms per frame on CPU:
  1. Calibrate once: a floor homography from the camera image to the room floor, and the 5 box centres on the floor.
  2. Lock-in during the 3-2-1 countdown: for each box, take the person whose foot point (midpoint of ankles or heels, projected through the homography) is inside the box; store an appearance template (colour histogram of torso and legs from the mask or box, optionally a ReID embedding) and body height in pixels.
  3. Each frame: build a cost matrix between detections and slots from (a) floor distance between the detection's foot point and the slot's predicted foot point, (b) IoU against the slot's predicted box (a motion-adaptive expanded IoU, as in MeMoSORT, for fast moves), (c) appearance distance to the template. Solve with Hungarian assignment. Gate: reject any pair beyond about 0.8 to 1.0 m of floor distance from the box centre.
  4. Hysteresis: a slot only changes owner after the new match has won for N consecutive frames (for example 6 to 10 frames at 60 fps), and an unmatched slot keeps its last owner in a "coasting" state rather than dropping.
  5. Re-acquire: when a coasting slot sees a detection inside its gate whose appearance matches, rebind and blend back (see section 2). Never let a slot steal a detection that is confidently matched to its neighbour.
  Because pose only is needed and dancers do not travel, a swap can only happen if two guests physically trade places; the floor gate plus appearance makes that detectable.
- For the overlap moments, the strongest evidence in 2026 is for mask-based association (SAMOFT gains of +6 to +9 HOTA; RAM's SAM2-based selector reaching 15 ID switches on PoseTrack18). A SAM 3.1 mask stream, if it fits the GPU budget alongside Unreal, is the best helper to separate two overlapping guests, and it can also feed mask prompts to a mesh model (section 5).

### Gaps
- No FPS for MeMoSORT, SAMOFT or MOTIP on a consumer GPU was found; SAM 3.1 speed is only reported on H100, not RTX 5090, and not with Unreal sharing the GPU.
- Code licences for MeMoSORT, SAMOFT, MOTIP, RAM and the CoMotion weights could not be confirmed (search budget ran out before GitHub checks). SAM 3 / 3.1 licence terms were not read [unverified].
- A December 2026 arXiv paper on face-based long-range human tracking (arXiv 2612.04681, seen in search results only) could not be read.
- I found no published evaluation of slot-based assignment for fixed-position multi-person capture; the scheme above is engineering inference.

---

## 2. Occlusion bridging in real time (prediction and interpolation)

### Takeaway
Short-horizon prediction is reliable only for a few hundred milliseconds: a strong lightweight predictor is about 10 mm off at 80 ms, about 46 mm at 320 ms and over 100 mm at 1 s on everyday motion, and dance is harder. So the realistic plan is: predict for up to about 0.3 s, then ease toward a held or neutral pose, and blend back on re-acquisition. Learned occlusion-robust models (MoRo, RAM's predictor-plus-gate, OnlineHMR) show that hidden joints can be filled far better than by naive holding, but the strongest ones are either not clearly causal or not shown at frame rate on our hardware, and one causal learned filter did not beat a plain filter on fast dance.

### Cited Findings
- siMLPe (a 0.14 M parameter MLP motion predictor) on Human3.6M, mean joint error: 9.6 mm at 80 ms, 21.7 mm at 160 ms, 46.3 mm at 320 ms, 57.3 mm at 400 ms, 75.7 mm at 560 ms, 109.4 mm at 1000 ms. Code at github.com/dulucas/siMLPe; licence not read. Source: [siMLPe, "Back to MLP"](https://ar5iv.labs.arxiv.org/html/2207.01567)
- FLK (Filter with Learned Kinematics, 2024) is a causal, frame-by-frame filter: an adaptive Kalman filter whose motion model is a GRU, a bone-length constraint step and an optional Butterworth low-pass (switched off for zero latency). Runtime about 14.4 ms per frame (GRU version) or 1.2 ms (no-prediction version) on an RTX 2070 Super. With 30% of frames dropped in bursts of at least 20 frames, FLK gave 129.8 mm MPJPE versus 135.4 mm raw and 137.6 mm for a causal SmoothNet. The authors note the GRU helps on gaps but not always on fast motion: on AIST (a dance dataset) the no-prediction version was better. Single-person only; code at github.com/PARCO-LAB/FLK, code licence not stated (paper is CC BY 4.0). Source: [FLK paper](https://iris.univr.it/retrieve/3f3d006d-ff45-462b-a3af-a2461b79fa82/2024_FLK.pdf)
- In the same study, linear Kalman filters of order 0 to 2 did poorly with missing frames (the 0th-order KF reached 105.2 mm versus 41.0 mm for FLK on a synthetic-noise test). Source: [FLK paper](https://iris.univr.it/retrieve/3f3d006d-ff45-462b-a3af-a2461b79fa82/2024_FLK.pdf)
- RAM (2026) has an explicit "Predictor" that forecasts the next motion state from a queue of past reconstructions and a "Combiner" that gates between predicted and image-based features, leaning on the prediction when visibility is poor; it runs at about 10 FPS (hardware not captured); no code found. Source: [RAM](https://arxiv.org/html/2603.19929)
- MoRo (Meta Reality Labs and ETH, 22 Jan 2026) is a masked generative transformer trained with whole-frame and per-joint masking to mimic occlusion. On EgoBody-Occ (severe occlusion) it reports PA-MPJPE 26.72 versus 35.00 for PromptHMR, about 31% better MPJPE on occluded joints, the lowest jitter, and about 70 FPS on one H200. It attends to local 60-frame windows; the paper does not say whether it is causal. Paper licence CC BY-NC-SA 4.0; code status not stated. Source: [MoRo, arXiv 2601.16079](https://arxiv.org/html/2601.16079v1)
- OnlineHMR (CVPR 2026) is fully causal (sliding-window ViT with a key-value cache, constant time per frame) and reports accuracy comparable to chunk-based methods on EMDB; it gives no FPS in the readable text and does not specifically address occlusion. Code via the project page; licence not stated. Sources: [OnlineHMR CVPR page](https://openaccess.thecvf.com/content/CVPR2026/html/Zhao_OnlineHMR_Video-based_Online_World-Grounded_Human_Mesh_Recovery_CVPR_2026_paper.html); [OnlineHMR arXiv](https://arxiv.org/html/2603.17355v1)
- CoMotion keeps updating partly visible people from local cues (for example only the feet) but does not handle long occlusions. Source: [CoMotion](https://arxiv.org/html/2504.12186v1)
- Commercial practice: the live webcam tool Mocap for Streamer scales its One Euro smoothing by the model's per-joint confidence ("Confidence power"), recommending higher values for joints often hidden (for example about 3 for hips), so low-confidence joints are smoothed much harder instead of jumping. Source: [Mocap for Streamer manual](https://akiya-research-institute.github.io/MocapForStreamer-Manual/en/advanced-filter-settings)

### Inferences
- The siMLPe error curve implies a practical bridging budget: 0 to 0.15 s, pure prediction is near invisible; 0.15 to 0.4 s, prediction is acceptable if damped; beyond about 0.5 s, any predictor is guessing (75 to 110 mm average error on everyday motion, more for dance), so the animation should converge to something calm rather than extrapolate.
- Recommended per-joint-group occlusion state machine (causal, under 1 ms per person, moderate effort):
  - Visible: use the measurement (filtered).
  - Partly hidden (some joint confidences below threshold): keep confident joints; for hidden joints, continue their last angular velocity with exponential damping (half-life about 100 ms), in rotation space (quaternion or 6D), clamped to joint limits. Optionally use a small learned predictor (siMLPe-class) conditioned on the visible joints.
  - Fully hidden, 0 to 0.3 s: damped extrapolation of the whole pose.
  - Fully hidden, 0.3 to 2 s: ease over 0.3 to 0.5 s toward a "hold" pose (the last confident pose, or a soft idle-dance loop so the dancer does not freeze), keeping the feet planted.
  - Re-acquired: require 2 to 3 consecutive confident frames, then slerp from the bridged pose to the measured pose over 150 to 250 ms to avoid a snap.
- RAM's predictor-plus-gate design is the learned version of the same idea and is worth copying in spirit (blend weight driven by visibility), even without its code.
- Because the FLK learned predictor did not help on AIST dance, a learned predictor should be treated as an option to A/B test, not a default.

### Gaps
- No real-time, causal, multi-person occlusion-infilling model with public code and measured RTX-class FPS was confirmed. HuMoR and RoHM were not re-checked in this session (search budget); both are generally optimisation-based or diffusion-based and run offline [unverified].
- No study measured how acceptable bridged dance poses look over 0.2 to 2 s gaps; the thresholds above are inference.

---

## 3. Jitter and lag

### Takeaway
The One Euro filter, applied per joint in rotation space and scaled by joint confidence, remains the standard for live avatars because it smooths hard at rest and opens up during fast motion, which suits dance. Add a 1 to 3 frame forward prediction to cancel pipeline lag. Learned causal smoothers (FLK, causal SmoothNet) reduce acceleration error further but cost 1 to 15 ms per person and showed mixed results on fast dance.

### Cited Findings
- One Euro tuning procedure from its authors: set beta to 0 and min cutoff to about 1 Hz; hold still and lower min cutoff until jitter is gone at acceptable lag; then move fast and raise beta (start near 0.001 or 0.0001, change by factors of 10) until fast-motion lag is acceptable. Rule: high-speed lag means raise beta; slow-speed jitter means lower min cutoff. Reference implementations are BSD (Python, JavaScript) and MIT (C, C++). Source: [1€ filter page, Casiez](https://gery.casiez.net/1euro/)
- Mocap for Streamer filters at three stages (2D joint positions, bone rotations, and root/face), with One Euro parameters per stage plus confidence-weighted smoothing. Source: [Mocap for Streamer manual](https://akiya-research-institute.github.io/MocapForStreamer-Manual/en/advanced-filter-settings)
- Move Live 2.0 (multi-camera commercial live markerless mocap) exposes a smoothing level from 0 to 5, where higher values add latency; total latency is about 100 ms; up to 4 actors; needs 4 to 8 cameras; licence via WIBU dongle under contract; Unreal Live Link plugin included. Source: [Move Live 2.0 documentation](https://docs.move.ai/knowledge/move-live-2.0-documentation)
- FLK, causal: on Ray3D+CPN keypoints, acceleration error (jitter) dropped from 15.8 (input) to 1.0 (FLK) versus 1.1 for a causal SmoothNet, with MPJPE roughly unchanged; zero-latency configuration; 1.2 to 14.4 ms per frame on an RTX 2070 Super. Source: [FLK paper](https://iris.univr.it/retrieve/3f3d006d-ff45-462b-a3af-a2461b79fa82/2024_FLK.pdf)
- SmoothNet's original design uses a non-causal window (T = 32 or 64 frames); FLK's authors had to build and tune a zero-latency variant to compare. FLK also beat Savitzky-Golay, Butterworth, moving average and EMA baselines on their metrics. Sources: [FLK paper](https://iris.univr.it/retrieve/3f3d006d-ff45-462b-a3af-a2461b79fa82/2024_FLK.pdf); [SmoothNet GitHub](https://github.com/cure-lab/SmoothNet)
- MoRo uses a small MLP smoother after its transformer and reports the lowest jitter among compared methods, but within a 60-frame window. Source: [MoRo](https://arxiv.org/html/2601.16079v1)
- Short-horizon prediction is accurate at small horizons (9.6 mm at 80 ms for siMLPe on Human3.6M), which is what latency compensation needs. Source: [siMLPe](https://ar5iv.labs.arxiv.org/html/2207.01567)

### Inferences
- Filter in the right space: filter joint rotations (quaternion via log map, or 6D) for the avatar, and separately filter 2D keypoints before any fitting. Keep quaternions in one hemisphere (q versus -q) before filtering, otherwise the filter produces spins.
- A first-order low-pass with cutoff fc has a time constant of 1/(2 pi fc): about 160 ms at 1 Hz, 32 ms at 5 Hz. With One Euro the slow cutoff only applies when the joint is nearly still, where lag is invisible; during dance moves the effective cutoff should rise to 5 to 10 Hz or more. Starting values to try at 60 fps on rotations: min cutoff 1.0 to 1.5 Hz, derivative cutoff 1 Hz, beta tuned with the authors' procedure (its magnitude depends on units, radians per second versus pixels per second). These are starting points, not sourced settings.
- Per-joint tuning: spine, pelvis and head need more smoothing (small true motion, visible tremor); wrists and ankles need less (fast true motion). Scale smoothing by joint confidence, as Mocap for Streamer does.
- Latency compensation: after filtering, extrapolate each joint rotation forward by the measured pipeline delay (exposure, transfer, inference, filter, render; likely 50 to 100 ms in total), capped at 2 to 3 frames and damped. This reuses the occlusion-bridging machinery.
- Savitzky-Golay and double exponential filters are reasonable alternatives but use a fixed window or trend gain and do not adapt to speed the way One Euro does; a causal Savitzky-Golay adds lag at the window end.

### Gaps
- A 2026 SCA poster from Bournemouth comparing live mocap filters was blocked by bot protection and could not be read.
- No vendor published exact One Euro parameters for dance; none were found for Rokoko Vision, Radical or Captury in this session.
- No head-to-head of One Euro versus FLK on dance data was found.

---

## 4. Feet: contact detection, locking and no sliding

### Takeaway
State-of-the-art video methods predict per-frame contact probabilities for toes and heels, then correct the root and solve IK so contact points stay fixed; this roughly halves foot sliding (GVHMR 6.8 mm to 3.0 mm with its post-process). WHAM shows the contact head can be causal (unidirectional RNN, network at 200 fps excluding preprocessing). For a pose-only, pinned dancer, the practical recipe is: contact probability (learned head or velocity-plus-height heuristic) with hysteresis, lock the foot target, let the pelvis shift a little to satisfy it, two-bone IK, and blend on release. Separately, foot orientation (heel and toe direction) is a known weak spot of mesh regressors and needs foot keypoints.

### Cited Findings
- WHAM outputs a foot-ground contact probability with the pose; when toe and heel contact probabilities exceed a threshold, it adjusts root velocity so those points stop sliding, then a learned trajectory refiner cleans up. It uses unidirectional RNNs (suited to online use); the network runs at 200 fps excluding detection, keypoints and identity. Foot sliding on EMDB: 4.4 mm (WHAM) versus 14.5 (SLAHMR) and 107.6 (DPVO + HMR2.0); 6.5 mm without trajectory refinement. Code "for research purposes". Source: [WHAM, arXiv 2312.07531](https://arxiv.org/html/2312.07531v2)
- GVHMR predicts stationary probabilities for hands, toes and heels; its post-process updates global translation so static joints stay fixed, then solves local pose with a CCD IK solver. Foot sliding on RICH 3.0 mm (6.8 mm without the post-process), EMDB 3.5 mm. Its attention window is symmetric over 120 frames, so it is not causal. Network 0.28 s for a 1430-frame video on an RTX 4090, but preprocessing 46 s. Source: [GVHMR, arXiv 2409.06662](https://arxiv.org/html/2409.06662v1)
- PromptHMR's video version also predicts contact probabilities and uses them in a post-process to reduce foot skating. Source: [PromptHMR](https://arxiv.org/html/2504.06397v2)
- Rokoko Studio moved foot locking to run live during capture, which they say reduces the sliding seen in raw mocap; the detection method is not described. Source: [Rokoko support](https://support.rokoko.com/hc/en-us/articles/41620261484945-Rokoko-Studio-Update-Real-time-Locomotion-Drift-Fix)
- HardMo (CVPR 2024) documents that mesh regressors often return feet in a rest-like pose (foot-ankle misalignment) because training data lacks foot diversity and foot keypoints; foot MPJPE was 88.1 for 4DHumans versus 34.9 for a model trained on hard cases. Source: [HardMo](https://openaccess.thecvf.com/content/CVPR2024/papers/Liao_HardMo_A_Large-Scale_Hardcase_Dataset_for_Motion_Capture_CVPR_2024_paper.pdf)
- Unreal forum threads show foot sliding after retargeting to MetaHuman and other skeletons is a common practical issue, separate from tracking. Source: [Unreal forums, MetaHuman mocap retargeting tips](https://forums.unrealengine.com/t/metahuman-mocap-retargeting-tips-best-practices-on-getting-good-results-without-foot-sliding/2723262)

### Inferences
- With a pinned root, sliding appears in two ways: (a) the guest shifts weight or sways and the pinned pelvis turns that into foot motion, and (b) leg pose noise moves the foot. Fix (a) by letting the pelvis move within a small radius (for example up to 10 to 20 cm from the mark) to satisfy the locked foot, which is the pose-only analogue of WHAM's root-velocity correction. Fix (b) with two-bone IK onto the locked target (Unreal Control Rig or Full Body IK), blending IK weight by contact probability.
- Real-time contact heuristic if no learned head is available: foot is in contact when heel or toe keypoint image speed is below a threshold (a few pixels per frame at 60 fps) and its height above the calibrated floor line is within a few centimetres, with hysteresis (enter after 2 to 3 frames, exit after 2 frames of clear motion or lift). The fixed camera and calibrated floor make the height test much more reliable than in in-the-wild video.
- Release: when contact ends, blend the foot from the locked position back to the tracked position over 80 to 150 ms to avoid a pop. On jumps both feet unlock.
- Heel and toe direction: use 2D foot keypoints (heel, big toe, small toe) to set foot yaw and pitch, rather than trusting the mesh model's foot rotation.
- Realistic quality: the best near-offline pipelines leave 3 to 4 mm of residual sliding. A causal live pipeline with good locking should look planted on screen; the main risk is wrong contact decisions during fast footwork (locking too long feels sticky, too short slides).
- Retargeting to the Unreal dancer skeleton must also preserve the contact: apply the lock after retargeting, on the dancer's own skeleton.

### Gaps
- arXiv 2511.22184 (a late-2025 paper on monocular capture and foot contact) and an October 2026 insole-fusion paper (arXiv 2610.19494) were found but could not be read (fetch rate limit); their content is unknown.
- No measured accuracy for a purely heuristic contact detector on dance video was found.
- WHAM code is research-only per its page; GVHMR's code licence was not stated on the page read [unverified]. Commercial use would need contact with the authors [unverified].

---

## 5. Combining evidence: 2D keypoints or masks with a mesh model, and fusing trackers

### Takeaway
Promptable mesh models now accept boxes and masks, and masks clearly help when people overlap; keypoint prompting is not part of PromptHMR. The most practical live fusion is: a fast, accurate 2D keypoint model gives per-joint confidence, foot keypoints and occlusion signals; a mesh model gives 3D rotations; a light fusion step uses 2D confidence to gate and correct the mesh output (confidence-gated blending plus targeted corrections such as foot direction), rather than full per-frame optimisation.

### Cited Findings
- PromptHMR (CVPR 2025) takes boxes (full, face-only or truncated), segmentation masks, an optional text description of body shape, and a two-person interaction flag; masks work better than boxes when people closely overlap; the image is encoded once per frame regardless of person count. Results: 3DPW PA-MPJPE 36.6 (image) / 35.5 (video), EMDB 41.0 / 40.1. Code "for research purposes". No speed in readable text. Source: [PromptHMR](https://arxiv.org/html/2504.06397v2)
- RAM fuses a mask tracker (SAM2 plus Kalman motion selector) with a temporal mesh regressor and a motion predictor, gated by visibility. Source: [RAM](https://arxiv.org/html/2603.19929)
- SAMOFT shows that adding mask and optical-flow cues to a box tracker (a form of tracker fusion) gives large gains on DanceTrack (+6 to +9 HOTA). Source: [SAMOFT](https://arxiv.org/html/2605.09417v1)
- Mocap for Streamer filters 2D keypoints before solving bone rotations and weights smoothing by keypoint confidence. Source: [Mocap for Streamer manual](https://akiya-research-institute.github.io/MocapForStreamer-Manual/en/advanced-filter-settings)

### Inferences
- Cheap, causal fusion options, in order of effort:
  1. Confidence gating: when a 2D joint's confidence drops, trust the occlusion bridge or the mesh model's prior-driven value for that joint, and raise smoothing; when 2D confidence is high and the mesh disagrees strongly in image space, flag or correct it.
  2. Targeted corrections: set foot yaw and pitch from 2D heel and toe keypoints; correct forearm and shin direction by rotating the parent bone so its projected end matches the 2D keypoint (one analytic step per bone, no optimisation loop).
  3. A few iterations of reprojection fitting per frame (SMPLify-style, warm-started from the regressor) on GPU. Cost perhaps a few ms per person with batching [unverified estimate], with more engineering risk.
- Feeding SAM 3.1 masks as prompts to a promptable mesh model is the most principled way to stop two overlapping guests from contaminating each other's pose, if the GPU budget allows.
- Fusing two trackers is best done at the association level (one cost matrix with motion, floor position, mask overlap and appearance terms), not by voting between two independent ID streams.

### Gaps
- No real-time numbers were found for keypoint-to-mesh refinement in 2026, and no paper was found that adds keypoint prompts to a promptable HMR model at frame rate (search budget ran out).

---

## 6. Dance-specific failure modes and capture-side fixes

### Takeaway
The documented weak spots are feet and hands returning to rest-like poses, motion blur on fast limbs, self-occlusion and overlapping people; left-right flips when a guest turns their back are a common practitioner complaint but were not quantified in sources read. Because Echo Park controls the room, most blur and noise problems can be engineered away: high frame rate, a fast shutter, bright flicker-free light and enough pixels per person.

### Cited Findings
- Move AI's camera guide: shutter at least 2x the frame rate as a minimum (1/120 at 60 fps, 1/240 at 120 fps) because inter-frame blur degrades keypoint detection; faster shutters help very fast moves at the cost of light; keep ISO low (100 to 800 excellent) because noise creates false edges; set the project frame rate to the mains frequency (50 fps in 50 Hz regions); subjects must be at least 256 pixels tall at the far edge; 4K gives more pixels per subject. Source: [Move AI ZCam E2 configuration guide](https://docs.move.ai/knowledge/zcam-e2-m4-mark-ii-camera-configuration-guide)
- Qualisys markerless guidance: subjects at least 500 pixels tall; if motion blur appears, disable auto-exposure and shorten exposure; use LED lights to avoid flicker; subjects should not blend into the background. Source: [Qualisys video settings](https://docs.qualisys.com/getting-started/content/19_video_in_qtm_series/19d_tips_and_tricks_for_markerless_capture/video_settings.htm)
- HardMo: foot and hand misalignment (rest-like poses) is a systematic HMR failure on hard poses. Source: [HardMo](https://openaccess.thecvf.com/content/CVPR2024/papers/Liao_HardMo_A_Large-Scale_Hardcase_Dataset_for_Motion_Capture_CVPR_2024_paper.pdf)
- DanceHMR (ByteDance, June 2026) targets hand self-occlusion, motion blur and truncation in dance video and reports about 43% lower hand jitter than GVHMR + HaMeR; it does not discuss spins or back views and gives no speed. Source: [DanceHMR, arXiv 2605.18102](https://arxiv.org/html/2605.18102)
- FLK's learned motion model did not help on fast dance (AIST). Source: [FLK paper](https://iris.univr.it/retrieve/3f3d006d-ff45-462b-a3af-a2461b79fa82/2024_FLK.pdf)

### Inferences
- Capture settings to start with: 60 fps (or 50 fps if 50 Hz LED flicker shows), exposure 1/500 s or shorter (dance limbs move much faster than the 2x-frame-rate minimum assumes), bright high-CRI flicker-free LED panels so gain stays low, and a global-shutter camera if available (rolling shutter skews fast arms). Lock exposure, white balance and focus; no auto modes during a take.
- Pixels per person: with 5 guests side by side across about 5 to 6 m at 1080p, a standing person is roughly 300 to 600 pixels tall depending on framing (simple geometry). That meets Move AI's 256 px minimum and is near Qualisys's 500 px target. 4K at 30 fps trades blur and latency for pixels; 1080p at 60 fps with a fast shutter is likely the better trade for dance.
- Green room contrast: ask guests (or supply bibs or tops) in colours that contrast with green and with each other, which also helps appearance-based slot matching. Avoid green clothing.
- Back to camera and spins: guard with a facing-direction track (pelvis yaw from the mesh plus the left-right order of shoulder and hip keypoints) and reject single-frame yaw jumps above about 90 degrees unless sustained for several frames.
- Floor work: if a guest kneels or sits, foot locking should switch off (or switch to knee contacts) when the pelvis drops below a height threshold.

### Gaps
- No quantitative 2025 to 2026 study on left-right flips under back-facing views was found in this session [unverified failure mode].
- No source gave an exact shutter speed for fast dance; 1/500 s is an inference.

---

## 7. Recommended combination for Echo Park

### Takeaway
Build one shared, causal stabilisation layer and use it in all three end-to-end candidates, so the head-to-head compares models rather than filters: (1) fixed-slot identity from floor position plus countdown appearance, with hysteresis, optionally helped by SAM 3.1 masks during overlaps; (2) a per-joint visibility state machine that predicts up to about 0.3 s, then eases to a held pose, then slerps back; (3) confidence-scaled One Euro on joint rotations plus 1 to 3 frames of damped forward prediction; (4) contact detection with hysteresis, foot locking via a small pelvis offset plus two-bone IK, and foot orientation from 2D foot keypoints; (5) capture at 50 or 60 fps with a 1/500 s shutter under flicker-free light.

### Cited Findings
Technique table. Latency means added end-to-end delay unless stated. Effort: S = days, M = 1 to 2 weeks, L = several weeks.

| Technique | Evidence | Added latency / compute | Effort | Licence and cost |
|---|---|---|---|---|
| Fixed-slot assigner (floor homography, Hungarian, gating, hysteresis, countdown appearance) | Engineering inference; motion-adaptive IoU idea from [MeMoSORT](https://arxiv.org/html/2508.09796v1) | 0 latency; under 1 ms CPU | S to M | Own code |
| Benchmark MOT trackers (OC-SORT, Deep OC-SORT, Hybrid-SORT, TrackTrack, MeMoSORT, MOTIP) | DanceTrack HOTA 55 to 70 ([MeMoSORT](https://arxiv.org/html/2508.09796v1), [SAMOFT](https://arxiv.org/html/2605.09417v1)) | 0 to 1 frame; FPS mostly unreported | S (SORT family) to L (MOTIP) | Open research code; specific licences not confirmed [unverified] |
| SAM 3.1 mask tracking for overlaps | About 32 FPS on H100 at medium object counts ([Labellerr](https://www.labellerr.com/blog/sam-3-vs-sam-3-1-performance-comparison/)); mask cues add +6 to +9 HOTA ([SAMOFT](https://arxiv.org/html/2605.09417v1)) | Heavy GPU load; may not fit alongside Unreal on one 5090 [unverified] | M | Meta licence with access request on Hugging Face; terms not read [unverified] |
| CoMotion / RAM 3D-aware tracking | PoseTrack21 IDF1 79.5 / 85.9 ([CoMotion](https://arxiv.org/html/2504.12186v1), [RAM](https://arxiv.org/html/2603.19929)) | About 6 / 10 FPS as reported | L | CoMotion: Apple code and model licences unread; RAM: no code found |
| Occlusion state machine with damped extrapolation in rotation space | Prediction error grows from about 10 mm at 80 ms to about 110 mm at 1 s ([siMLPe](https://ar5iv.labs.arxiv.org/html/2207.01567)) | 0 latency; negligible compute | S to M | Own code |
| Small learned predictor (siMLPe-class), trained on dance mocap | Same as above; 0.14 M parameters | Sub-ms on GPU [unverified] | M | Code public, licence unread [unverified] |
| FLK causal learned filter | Large jitter cut, better under dropped frames, not better on AIST dance ([FLK](https://iris.univr.it/retrieve/3f3d006d-ff45-462b-a3af-a2461b79fa82/2024_FLK.pdf)) | 0 latency; 1.2 to 14.4 ms per person on RTX 2070S | M | Code public, licence not stated |
| One Euro on rotations, confidence-scaled | Standard; tuning procedure from authors ([Casiez](https://gery.casiez.net/1euro/)); used live in [Mocap for Streamer](https://akiya-research-institute.github.io/MocapForStreamer-Manual/en/advanced-filter-settings) | Speed-dependent lag, small during fast motion; negligible compute | S | BSD / MIT reference code |
| Forward prediction of 1 to 3 frames (latency compensation) | Short-horizon prediction is accurate ([siMLPe](https://ar5iv.labs.arxiv.org/html/2207.01567)) | Removes 16 to 50 ms of perceived lag; risk of overshoot | S | Own code |
| Learned contact head (WHAM-style, causal) | FS 4.4 mm on EMDB, network 200 fps ([WHAM](https://arxiv.org/html/2312.07531v2)) | Small | M (depends on chosen model) | Research-only code |
| Heuristic contact (velocity plus floor height) with hysteresis | Inference; fixed calibrated floor makes it reliable | 2 to 3 frames to enter contact | S | Own code |
| Foot lock via pelvis offset plus two-bone IK (Unreal Control Rig / Full Body IK) | Root update plus IK cuts sliding from 6.8 to 3.0 mm in GVHMR ([GVHMR](https://arxiv.org/html/2409.06662v1)) | 0 latency | S to M | Unreal Engine EULA |
| Capture fixes (fps, shutter, ISO, light, pixel height) | [Move AI guide](https://docs.move.ai/knowledge/zcam-e2-m4-mark-ii-camera-configuration-guide), [Qualisys](https://docs.qualisys.com/getting-started/content/19_video_in_qtm_series/19d_tips_and_tricks_for_markerless_capture/video_settings.htm) | Shorter exposure reduces blur and slightly reduces latency | S | Hardware and lighting cost only |

### Inferences
- Recommended stack (all causal, all per frame):
  1. Capture: 1080p at 60 fps (or 50 fps if 50 Hz flicker shows), exposure 1/500 s or shorter, locked camera settings, flicker-free LED key and fill so gain stays low, contrasting non-green clothing.
  2. Detection and 2D keypoints with confidences, including heel and toe keypoints (model choice belongs to the other researchers).
  3. Identity: fixed-slot assigner locked during the countdown; floor-distance gate, Hungarian assignment, hysteresis of 6 to 10 frames, appearance check on re-acquisition. Add SAM 3.1 masks only for frames where two guests' boxes overlap, if the GPU budget allows, and pass the masks as prompts if the chosen mesh model accepts them.
  4. Mesh or 3D pose model per slot.
  5. Fusion: per-joint confidence gating; foot direction from 2D foot keypoints.
  6. Occlusion state machine: damped extrapolation up to about 0.3 s, ease to a held pose by about 0.8 s, hold for the rest of the gap, slerp back over 150 to 250 ms after 2 to 3 confident frames.
  7. Smoothing: confidence-scaled One Euro on joint rotations, tuned per joint group with the authors' procedure on recorded dance clips; then 1 to 3 frames of damped forward prediction to hide pipeline latency.
  8. Feet: contact probability (heuristic first, learned head if the chosen model provides one) with hysteresis; lock, small pelvis offset, two-bone IK in Control Rig after retargeting, blended release.
- Test protocol: record raw camera footage of real guest groups once (crossed arms, turns, jumps, one guest stepping in front of another), replay it through each candidate pipeline to tune filters deterministically, and use live runs for the final judging. Measure ID swaps per take, share of frames in bridged state, jitter (joint acceleration), end-to-end latency (LED flash test filmed with the screen), and foot slide in centimetres on the rendered dancer.
- Learned extras (FLK-type filter, siMLPe-type predictor trained on dance, MoRo-type infilling) should be A/B options, because evidence on fast dance is mixed and their licences are mostly research-only.

### Gaps
- None of the stabilisation methods above has been evaluated on a setup like ours (fixed slots, 5 people, single camera); all parameter values are starting points.
- The GPU budget on the RTX 5090 with Unreal rendering at the same time is unknown; SAM 3.1 or a learned filter per person may not fit.
- Licences: most learned components are research-only or unconfirmed; SMPL-based models need a commercial SMPL licence (generally via Meshcapade) [unverified in this session; covered by other researchers].
