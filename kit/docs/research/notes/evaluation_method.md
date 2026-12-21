# Evaluation method for live body tracking without marker-based mocap (research notes, 18 Dec 2026)

## Brief

Topic: how to evaluate and compare three complete live body-tracking solutions (tracker plus Unreal Engine 5.9) head to head when no marker-based motion capture ground truth is available.

Project: "Echo Park" at House of Hype (Dubai Mall). One RGB webcam (1080p60 or 4K30), a closed green room with controllable studio light, 4 to 5 guests side by side 2.5 to 5 m away, each driving a virtual dancer that must copy the guest like a mirror. Live only, low latency, pose only (no travel). Arms, legs, torso, spine, head direction and feet (planted feet must not slide) matter; fingers and face do not. Occlusion gaps are bridged by prediction and interpolation. The production PC has an RTX 5090 shared with Unreal; the development laptop has an RTX 5060 Laptop (8 GB). No licence limits in the R&D, but licence and cost must be recorded because the venue is commercial.

Objective: a sourced, practical evaluation plan covering datasets with ground truth, metrics (accuracy, stability, identity, latency), cheap ways to make our own ground truth, repeatable tests on recorded clips and live, human judgement protocols, ending in an ordered test protocol. It must score both the raw tracker output and the final dancer motion in Unreal.

Key questions (section headings follow them): (1) public datasets, (2) metrics and what viewers perceive, (3) synthetic closed-loop testing in Unreal, (4) cheap real ground truth, (5) latency measurement, (6) repeatability and clip set, (7) human judgement, (8) recommended protocol.

Method notes: web research only (search and fetch). The search budget ran out partway, so some items are marked [unverified] or listed as gaps. No page contained instructions addressed to an AI. Many fetch results were produced by a summarising tool, so numbers are as that tool reported them; where sources disagree this is stated. Statements under "Inferences" are my own reasoning, not sourced facts.

---

## 1. Public datasets with 3D ground truth for dance and multi-person scenes

### Takeaway
No public set matches the Echo Park scene (4 to 5 people side by side, full body, fixed camera, dance). The closest are Harmony4D (two people, includes dancing, MIT on Hugging Face), Hi4D and CHI3D (pairs), and AIST++ (dance, CC BY 4.0). Most others are single-person or non-commercial. Use public sets only as a sanity check of the raw tracker, and rely on our own synthetic and multi-view clips for the real comparison.

### Cited Findings
Dance and multi-person sets:
- AIST++: 1,408 sequences, 9 synchronized views, 10.1M frames with 3D keypoints and camera parameters, 30 subjects, 10 genres. Annotations are CC BY 4.0 (Google). The 3D data comes from a multi-view estimation pipeline, not marker mocap, and no accuracy figure is given. The page does not say whether clips have one or several dancers. - [AIST++ facts](https://google.github.io/aistplusplus_dataset/factsfigures.html)
- Harmony4D (NeurIPS 2024 datasets track): 208 sequences, 1.66M images, 3.32M human instances, two subjects per sequence, 24 subjects, 5 scenes; wrestling, dancing, karate, MMA, fencing, hugging. 20 synchronized GoPros at 4K 60 fps. Ground truth is markerless: SfM calibration, Kalman forecast through occlusion, SAM masks, mask-conditioned 2D pose, RANSAC triangulation, SMPL fitting with interpenetration loss, manual checking. No ground-truth accuracy figure is given. - [Harmony4D paper](https://arxiv.org/html/2410.20294v1)
- Harmony4D licence: the Hugging Face dataset page lists MIT and 352 GB, no gating seen. The project site's CC BY-SA 4.0 notice covers the website only, and the paper states no dataset licence. - [HF dataset](https://huggingface.co/datasets/Jyun-Ting/Harmony4D), [project page](https://jyuntins.github.io/harmony4d)
- CMU news item of 27 Jan 2026 presents Harmony4D and a companion Contact4D (tracking identities, meshes, vertex-level contact, heavy occlusion). It does not say if the data is public. - [CMU XRTC](https://www.cmu.edu/xrtc/news/2026/jan/multiview4d.html)
- Hi4D (CVPR 2023): 40 people in 20 pairs, 100 clips, about 11K frames (over 6K with contact), multi-view volumetric capture giving 4D textured scans plus RGB. Interactions include dancing, hugging, posing, sports. Ground-truth error not quantified. Access by application form, approval by email. The GitHub code is MIT; the data licence was not found. - [Hi4D paper](https://arxiv.org/html/2303.15380), [Hi4D repo](https://github.com/yifeiyin04/Hi4D)
- CHI3D: lab-based 3D mocap, 631 multi-view sequences, about 2.5K contact events, 728,664 ground-truth 3D skeletons, SMPL-X and GHUM parameters for both people. Page says data is "for research purposes"; licence page not readable. - [CHI3D site](https://ci3d.imar.ro/)
- AIOZ-GDANCE: 16.7 hours, 7 dance styles, 16 music genres, group dance from in-the-wild video. 3D labels from a semi-automatic method with humans in the loop, so pseudo ground truth. Licence: non-commercial science, education or artistic projects only; commercial use prohibited; no commercial contact given. - [HF card](https://huggingface.co/datasets/aiozai/AIOZ-GDANCE), [licence file](https://huggingface.co/datasets/aiozai/AIOZ-GDANCE/raw/main/LICENSE)
- FineDance (ICCV 2023): over 14.6 hours, 346 song and dance pairs, 22 genres, 27 professional dancers, motion capture, SMPLH format; only 7.7 hours downloadable, via BaiduNetDisk. Licence text not read. - [FineDance repo](https://github.com/THUSIGSICLAB/FineDance)
- JRDB-Pose3D (Feb 2026): 54 sequences from a campus robot, about 5 to 10 people per frame with up to 35, consistent track IDs (about 5,022 tracks), per-keypoint occlusion labels. Pseudo ground truth (CameraHMR initialisation, PnP alignment, optimisation, manual correction). Cameras are five stereo pairs forming a panorama, so geometry differs from a fixed webcam. Licence not stated. - [JRDB-Pose3D](https://arxiv.org/html/2602.03064)
- M3GYM (CVPR 2025): 8 overhead fisheye cameras at 1080p 25 fps, 1 to 10 subjects per scene (mean about 5 to 6), over 50 subjects, 82 sessions of 40 to 60 minutes (fitness, yoga, pilates). Ground truth semi-automatic (several 2D detectors with voting, triangulation, constraints, manual check, SMPLify), not mocap. Overhead views; no licence stated. Fine-tuned methods still reach 112 to 135 mm MPJPE. - [M3GYM paper](https://openaccess.thecvf.com/content/CVPR2025/papers/Xu_M3GYM_A_Large-Scale_Multimodal_Multi-view_Multi-person_Pose_Dataset_for_Fitness_CVPR_2025_paper.pdf)

Single-person and synthetic benchmarks (the standard for a raw-tracker sanity check):
- 3DPW: 60 sequences, more than 51,000 frames, 7 actors, 18 clothing styles, 17 IMUs per single subject or 9 to 10 per person with two subjects, handheld phone camera. The paper's 26 mm figure comes from TotalCapture (marker ground truth); for 3DPW it only infers comparable accuracy. Licence: non-commercial scientific research only; commercial use (including video games and products) prohibited; sharing needs written permission. - [3DPW paper](https://virtualhumans.mpi-inf.mpg.de/papers/vonmarcardECCV18/vonmarcardECCV18.pdf), [3DPW licence](https://virtualhumans.mpi-inf.mpg.de/3DPW/license.html)
- EMDB (ICCV 2023): 81 sequences, 10 participants, 58 minutes, ground truth from body-worn electromagnetic sensors refined with images, expected error 2.3 cm position and 10.6 degrees angle, handheld iPhone, global camera poses. Access by online application; dataset licence not stated (the website is CC BY-SA 4.0). - [EMDB](https://eth-ait.github.io/emdb)
- RICH: 4K multi-view indoor and outdoor video, markerless mocap bodies, body and scene scans, vertex-level contact. Licence: non-commercial research, education or artistic use; commercial use needs a separate arrangement via ps-license@tue.mpg.de (the RICH home page gives ps-licensing@tue.mpg.de). - [RICH](https://rich.is.tue.mpg.de/), [RICH licence](https://rich.is.tue.mpg.de/license.html)
- BEDLAM2.0 (NeurIPS 2025 datasets track; licence page title dated 2025-12-05): 27,480 sequences at 1280x720 and 30 fps, 74.5 hours, SMPL-X ground truth, per-frame cameras, depth for about 44% of images, frame, self, person-person and scene occlusion (12.7% of images over 20% occluded), motions from AMASS, MOYO (yoga) and BEAT2 (gestures); no dance set mentioned. Custom licence: available for research, bans military, surveillance and defamatory uses, hair grooms non-commercial; commercial use not explicitly addressed. - [BEDLAM2 paper](https://arxiv.org/html/2511.14394v1); licence page was blocked by a bot check: [page](https://is.mpg.de/code/bedlam2-0-synthetic-humans-and-cameras-in-motion)
- UnrealPose-1M (Jan 2026): UE5 pipeline using MetaHumans, about one million frames, up to 255 tracked characters with persistent IDs, line-trace visibility, occlusion-aware masks. Released publicly; no licence stated. - [UnrealPose](https://arxiv.org/html/2601.00991v1)
- AMASS (base of many synthetic motions): standard licence is non-commercial and explicitly covers training networks for commercial use; commercial licensing by email to ps-license@tue.mpg.de. - [AMASS licence](https://amass.is.tue.mpg.de/license.html)
- Motion-X: annotations CC BY-NC-SA 4.0; sub-datasets keep their own terms (AMASS and GRAB custom academic; AIST++ and others CC-BY 4.0). - [Motion-X licence](https://motion-x-dataset.github.io/static/license/Motion-X%20License.pdf)

Benchmark protocol of recent monocular work: 3DPW, RICH and EMDB with MPJPE, PA-MPJPE, PVE, acceleration, jitter, foot sliding (WHAM); BEDLAM2.0 reports the same plus world-space errors. - [WHAM](https://arxiv.org/html/2312.07531v2), [BEDLAM2](https://arxiv.org/html/2511.14394v1)

### Inferences
- Whether a company may use non-commercial data for "internal evaluation" is a legal question the licences do not answer. 3DPW, RICH and AMASS allow non-commercial scientific research and prohibit use in a commercial product or service. Choosing which product to buy is arguably neither. Safe route: use CC BY or MIT sets (AIST++, Harmony4D) freely, and email the Max Planck licensing address before using 3DPW, RICH, EMDB or BEDLAM2.0, or skip them.
- The Echo Park scene is out of distribution for every public set (no 4 to 5 people side by side at 2.5 to 5 m from a fixed camera). Public sets rank solutions on generic accuracy only and cannot predict venue results.
- Sets whose ground truth is multi-view triangulation plus SMPL fitting (AIST++, Harmony4D, M3GYM, JRDB-Pose3D) carry error of unknown size, so small differences between solutions on them are not meaningful.
- Foot-level truth is the weak point in all of them, which matters because feet are a stated requirement.

### Gaps
- Licence text not found or not readable for Hi4D data, CHI3D, EMDB, FineDance, M3GYM, JRDB-Pose3D, UnrealPose, and the commercial clause of BEDLAM2.0.
- Whether AIST++ clips contain one or several dancers was not confirmed (I believe single dancer per clip, [unverified]).
- No 2026 dataset with 4 or more people dancing and 3D ground truth was found; coverage of 2026 releases is limited because the search budget ended early.

---

## 2. Metrics, and what viewers actually perceive

### Takeaway
Report a small set: root-aligned MPJPE and local joint-angle error (accuracy), velocity and acceleration error plus jitter (stability), foot sliding and contact error (feet), slot swaps and dropout (identity, occlusion), and latency. Published perceptual studies show MPJPE alone correlates only moderately with viewer ratings and velocity-based error correlates better, so human ratings must make the final call. None of the studies tested a live mirroring avatar.

### Cited Findings
- WHAM's reporting set: MPJPE, PA-MPJPE, PVE (mm), acceleration error (m/s^2), world-frame jitter (10 m/s^3), foot sliding during contact (mm; contacts from a probability threshold on toe and heel velocity), W-MPJPE100 and WA-MPJPE100 on 100-frame segments, root translation error. - [WHAM](https://arxiv.org/html/2312.07531v2)
- PoseTrack evaluates identity with MOT metrics (MOTA main, MOTP, precision, recall) computed per joint with global matching; PCKh counts a joint correct within 50% of head length; MOTA can go negative and ignores confidence. How identity switches are counted is only referenced to the MOT literature. - [PoseTrack](https://arxiv.org/pdf/1710.10000)
- 15 professional animators rated mocap clips (1 to 5 usability). Kendall tau with ratings: 0.73 for velocity distance versus ground truth, 0.55 for a bone-length consistency measure needing no ground truth, 0.29 for RMSE (the family MPJPE belongs to; not significant at their 0.01 level). Ground truth with 2 cm Gaussian noise was rated worst by animators yet scored well by RMSE. Single proprietary dataset, few stimuli. - [Evaluating the evaluators](https://arxiv.org/html/2410.14334v2)
- Subjective study of generated 3D animation (48 participants, 125 stimuli, ITU Double Stimulus Impairment Scale, 24 raters per stimulus): Spearman correlation with mean opinion 0.436 for MPJPE, 0.389 global translation, 0.267 smoothness, 0.255 velocity difference, 0.144 foot contact. All small to medium; authors say features should be combined. Distortions tested: foot skating, foot contact, smoothness, temporal twist, self-intersection. - [Quality assessment of 3D human animation](https://arxiv.org/html/2505.23301v1)
- Foot sliding: viewers could perceive very low levels, under 21 mm in most conditions; corrected animations were always preferred to sliding ones (record-level abstract only; participant count not seen). - [Perceptual evaluation of footskate cleanup](https://diglib.eg.org/items/74844741-a900-4f91-886f-b89bf331cf98/full)

### Inferences
- For Echo Park the question is "does the dancer copy the guest", so use root-relative and rotation-based metrics. PA-MPJPE (Procrustes) removes global rotation and scale, which would hide a dancer facing the wrong way; keep it secondary and add explicit body-yaw and head-yaw errors.
- Mean error is dominated by large errors, while perceptual studies suggest small high-frequency noise and sliding matter to viewers. Report median, p95 and the share of frames above a threshold.
- Suggested starting thresholds (my proposals, not standards): foot sliding under about 21 mm on planted frames (the perception figure above); joint angle error buckets at 10 and 20 degrees.
- Identity in Echo Park is simpler than general tracking: dancers sit on fixed marks, so define identity error as slot swaps and slot losses per minute, and also report IDF1 and HOTA for the raw tracker (definitions not fetched, [unverified]).
- Dropout under occlusion: fraction of frames where a ground-truth person has no output, longest gap, and error during gaps versus outside gaps.
- Score both layers: raw tracker output in its own skeleton, and final dancer bone rotations in Unreal after retargeting, smoothing and prediction. The difference exposes the Unreal-side contribution.

### Gaps
- No perceptual-metric study for a live mirroring avatar found.
- HOTA and IDF1 definitions and any pose-specific variants were not fetched.
- No source found for a foot-contact F1 definition beyond the WHAM contact approach.

---

## 3. Synthetic closed-loop testing with Unreal Engine

### Takeaway
Rendering known animations in UE with exact joint ground truth has been done for dataset generation (UnrealPose, Jan 2026: MetaHumans, occlusion-aware, many characters). I found no published closed-loop benchmark that feeds such renders to a live tracker and scores the avatar that follows. It is feasible and is the only source of exact ground truth for 1 to 5 people with controlled occlusion, but it has a domain gap and skeleton-mapping pitfalls.

### Cited Findings
- UnrealPose-Gen: UE5 Movie Render Queue offline pipeline; 3D joints read from the skeletal mesh component in world space then camera space; 2D joints projected; visibility by line trace from camera to joint; up to 255 characters with persistent IDs; any UE skeleton usable with a small code change; exports 17 COCO 2D and 16 common 3D joints. Online rendering during gameplay is untested. - [UnrealPose](https://arxiv.org/html/2601.00991v1)
- Pitfalls reported there: only five MetaHuman subjects, static cameras, frames with any off-image keypoint dropped, a 100 mm temporal filter, distal joints worse. Pretrained models not fine-tuned on synthetic data scored 62 mm MPJPE (PoseAug, from 2D) and about 99 to 104 mm (MeTRAbs; text and table disagree), so a domain gap exists even with root alignment. - [UnrealPose](https://arxiv.org/html/2601.00991v1)
- BEDLAM2.0 shows synthetic clips with SMPL-X ground truth and occlusion at scale, but lists no dance motions. - [BEDLAM2](https://arxiv.org/html/2511.14394v1)
- Animation sources: Mixamo allows characters and animations royalty-free for personal, commercial and non-profit projects, but is not available to Enterprise or Federated Adobe IDs or users with a China country code; nothing stated on redistribution or AI training. - [Mixamo FAQ](https://helpx.adobe.com/en/creative-cloud/faq/mixamo-faq.html)
- AIST++ annotations CC BY 4.0 (also listed as CC-BY 4.0 in Motion-X); Motion-X annotations CC BY-NC-SA 4.0; AMASS non-commercial with contact for commercial; FineDance is SMPLH, licence unread (section 1 links).
- OBS Studio's Virtual Camera can expose Program, Preview, a Scene or a single Source as a webcam; the page does not describe media-file sources. - [OBS guide](https://obsproject.com/kb/virtual-camera-guide)
- The MetaHuman product page states no licence terms. - [MetaHuman](https://www.unrealengine.com/en-US/metahuman)

### Inferences
- Closed-loop design: character A plays a known animation, rendered through a virtual camera matching the production webcam (resolution, fps, lens, green-room look). The video goes to the tracker as a virtual webcam. The solution drives dancer B. Score B's bone rotations against A's recorded rotations. If A and B share one rig (same MetaHuman body skeleton), retargeting error is zero by construction, so remaining error belongs to tracker plus Unreal smoothing and prediction.
- Add an independent check that avoids skeleton mapping: run one fixed external 2D pose detector on the source render and on a render of dancer B and compare 2D joints (a round-trip score). My suggestion, not a published method.
- Pitfalls: domain gap (CG skin, clothes, lighting; trackers may do better or worse than on real people); joint-definition differences (COCO, SMPL and MetaHuman hips and spine differ); source clips with their own foot sliding (clean with IK or pick foot-locked clips); occluded joints must be scored separately.
- Mixamo is the easiest dance source for licence, but if the company uses Adobe enterprise IDs access may be blocked per the FAQ. AIST++ (CC BY 4.0) and FineDance motions can be retargeted to MetaHuman bodies; check FineDance's licence first.
- Use synthetic runs to isolate single factors (number of people, spacing, distance, occlusion depth, spin speed, lighting) and real clips to check realism.

### Gaps
- No published closed-loop live-tracker benchmark in Unreal found (search limited).
- MetaHuman licence terms and the MetaHuman version for UE 5.9 not confirmed.
- A "Synthesized MetaHuman Dataset" (EURECOM) appeared in search results; not read.

---

## 4. Cheap real ground truth

### Takeaway
A calibrated 4 to 8 camera phone or GoPro rig processed with Pose2Sim (BSD-3, multi-person) is the best cheap real reference for dance, with expected error around 30 to 40 mm and a few degrees of joint angle in the best published cases. An inertial suit gives occlusion-free truth for one person but disagrees with optical by 5 to 18 degrees in studies and costs thousands. Heavy offline models give pseudo ground truth good for relative checks only.

### Cited Findings
- Pose2Sim 0.10.51 (PyPI, page retrieved 17 Dec 2026): BSD-3-Clause; `multi_person = true` tracks several people across views; at least 2 cameras, about 6 recommended; phones, webcams and GoPros work; frame rates under 60 Hz reduce accuracy on fast motion; sync by cross-correlating vertical keypoint speed (needs a sharp vertical movement); chessboard or ChArUco intrinsics; RTMPose default; outputs .trc and .mot for OpenSim; Windows supported. - [PyPI](https://pypi.org/project/pose2sim/)
- Pose2Sim accuracy (Part 2, Sensors 2022): versus marker-based on one participant, marker RMSE about 1.4 to 2.1 cm walking and running, mean joint angle error 3.0 to 4.1 degrees; but with 8 virtual cameras from a 68-camera studio, perfect calibration, OpenPose keypoints, walking, running and cycling only. The intro quotes 30 to 40 mm MPJPE for typical OpenPose triangulation. - [Pose2Sim Part 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC9002957/)
- OpenCap (PLoS Comput Biol 2023): two or more iOS devices, checkerboard, cloud processing; with two iPhones at about 45 degrees, mean joint angle error 4.5 degrees (range 1.7 to 10.3), marker error 32 mm; a third camera did not help and five cut marker error only to 29 mm; 10 healthy adults doing walking, squats, sit-to-stand, drop jumps; repeatability not measured. - [OpenCap](https://pmc.ncbi.nlm.nih.gov/articles/PMC10586693)
- OpenCap Monocular (Mar 2026 preprint): one phone, 4.8 degrees mean error, poor on jumping, sensitive to camera placement. - [OpenCap Monocular](https://arxiv.org/pdf/2603.24733)
- Five consumer webcams versus optical mocap in 15 stroke patients: joint angle RMSE roughly 2 to 5 degrees. - [Markerless MMC study](https://arxiv.org/html/2411.14992v1)
- Xsens versus Vicon (18 participants, 8 military-style tasks): mean RMSE 10.2 degrees flexion/extension, 9.3 ab/adduction, 17.8 axial rotation; lower-limb flexion 6.6 to 8.4 degrees; walking under 5 degrees; drift and upper-arm misalignment over long sessions; the optical reference has its own error. - [Mavor et al. 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7435666)
- Xsens prices (retailer blog estimates): hardware about $6,000 to $9,500 (Awinda), $7,500 to $12,000 (Link), software about $1.5K to $5K a year; no rental information. - [MoCap Online](https://mocaponline.com/blogs/mocap-news/xsens-motion-capture-suit-review-pricing-alternatives)
- Rokoko Smartsuit Pro II: vendor claims ±1 degree orientation accuracy and 200 fps; free recording, real-time streaming needs a subscription; $1,995 after a cut announced 13 Jun 2023 (may be outdated; current page lists no price). - [Rokoko product](https://www.rokoko.com/shop/smartsuit-pro), [Rokoko price notice](https://www.rokoko.com/insights/major-price-reduction-of-rokokos-full-performance-capture-bundle-same-quality-unbeatable-value)
- Heavy offline pseudo ground truth: Meta's SAM 3D Body (released 19 Nov 2025) recovers a full body mesh from a single image (body, feet, hands; Momentum Human Rig), reports 54.8 mm MPJPE on 3DPW; the SAM License does not exclude commercial use but has restrictions (no military uses, indemnity, acknowledgement in publications). - [SAM 3D](https://github.com/facebookresearch/sam-3d), [licence](https://github.com/facebookresearch/sam-3d/blob/main/LICENSE)
- Public datasets built with this recipe (multi-view 2D detection, triangulation, SMPL fit, manual cleaning): Harmony4D, M3GYM, JRDB-Pose3D, AIST++ (section 1).

### Inferences
- The reference error should be well below the differences to detect (a third or less). Pose2Sim with phones in a dance room will likely sit near 30 to 50 mm (OpenCap's 32 mm and the 30 to 40 mm triangulation quote; the 14 to 21 mm Pose2Sim figure used perfect calibration and 8 views, so it is optimistic). Differences between solutions smaller than that cannot be resolved against it.
- Phones filming 4 to 5 people at 60 fps with a ring of 6 to 8 cameras in the green room is feasible but needs time sync (flash or clap plus Pose2Sim's cross-correlation), calibration, and identity matching across views. Cameras at different heights and angles reduce person-to-person occlusion.
- Feet: Pose2Sim with a whole-body or lower-body model gives heel and toe points, but their accuracy is not documented in what I read. Treat reference feet as weak and add a physical check such as taped floor marks or a visible mark under each planted foot.
- IMU suits are practical only for one or two reference persons (one suit each) and add magnetometer risk near studio lights and metal; a rental price was not found. They help check angles of one reference dancer, not 5-person scenes.
- A heavy offline model as truth only ranks outputs relatively; its own error (about 55 mm on 3DPW) is comparable to what is being measured, so use it as a sanity ensemble, not the final arbiter.
- Cheapest strong combination: synthetic (exact) plus Pose2Sim multi-view for 1 and 2 dancers in real clothes, plus reference-free metrics on 3 and 5 person clips.

### Gaps
- FreeMoCap and EasyMocap: no accuracy validation or licence text obtained (a FreeMoCap search hit existed, but the fetched page did not cover it).
- Pose2Sim accuracy on dance, multi-person occlusion, and feet: not found.
- Xsens rental price and current Rokoko price not found.

---

## 5. Latency measurement

### Takeaway
Measure end to end (webcam exposure to the pixel change on screen) with an outside high-speed camera that sees both the guest and the screen, or with an LED time-code device in front of the webcam. Mirror-avatar studies report effects on performance and simultaneity above about 70 to 75 ms and falling agency and ownership above about 100 to 125 ms, so aim below about 75 ms.

### Cited Findings
- Mirror-avatar study (Dortmund, 2016): base latency 44.9 ms (SD 6.1), measured by filming a person moving one arm and their mirror avatar with a 400 fps camera and counting frames; delays up to 350 ms added with a FIFO buffer. Simultaneity judged "yes" in 88% of trials at 45 ms, 49% at 210 ms, 12% at 350 ms; motor performance and simultaneity affected above about 75 ms; agency and ownership declined above about 125 ms. Participants judged delay partly from their own motor error. - [Dortmund latency paper](https://cg.cs.tu-dortmund.de/publications/2016-latency.pdf)
- VR avatar study (Caserman et al. 2019): latencies 0 to 100 ms (search, reaching) and 0 to 200 ms (embodiment); reaching time worse above 69 ms; cybersickness rose above about 63 ms; body ownership began to fall above 101 ms and was significantly lower above 192 ms; simultaneity dropped above 116 ms; measured with the Friston and Steed frame-counting approach; base latency about 50 ms. - [Caserman 2019](https://www.kom.tu-darmstadt.de/papers/CMG19.pdf)
- A visuo-haptic study cites earlier work saying 20 to 50 ms asynchronies often go unnoticed and a 27 ms just-noticeable difference; different modality, indicative only. - [Sci Rep 2022](https://www.nature.com/articles/s41598-022-10543-y.pdf)
- Friston and Steed: tracker on a pendulum, virtual object following it, both filmed by an ordinary camera, cross-correlation of trajectories; mean error about 2.1 ms (max 9 ms); needs near-sinusoidal motion; no special hardware. - [Friston and Steed](https://discovery-pp.ucl.ac.uk/1418958/1/Friston%20Latency%20Measurement%20b.pdf)
- High-speed outside camera method (Hoover): a 1000 Hz camera watches input and output, latency is the frame count between matching states, 1 ms resolution; with a 30 Hz camera and 60 Hz display latency varied by about 17 ms due to clock beating, so averages hide variation. - [Hoover latency paper](https://cecas.clemson.edu/~ahoover/latency/presence.pdf)
- LED Gray-code device (Arduino, white and 850 nm IR LEDs) in the input camera's view with an external camera recording LEDs and display; claims sub-millisecond accuracy; external exposure about 2 ms or less; measured 135.2 ms (SD 16.8) for a USB 3 camera to a 60 Hz LCD in their setup. - [LED latency device](https://eprints.whiterose.ac.uk/179726/1/A-LED-Based-IRRGB-End-to-End-Latency-Measurement-Device-Paper.pdf)

### Inferences
- Phone-only method: put the guest-side action (a fast arm raise, a flashing LED, or a phone showing a running counter in front of the webcam) and the Echo Park screen in one frame of a 240 fps slow-motion phone video (4.2 ms per frame) and count frames from action to the dancer's reaction. Repeat 20 to 30 times, report median and p95. Phone slow-motion modes were not verified for the team's phones [unverified].
- Also log per-stage timestamps (capture, inference output, Unreal receive, bone applied). The outside-camera number is the truth; the stage numbers explain it.
- Camera frame period alone is 33 ms at 30 fps and 16.7 ms at 60 fps, plus display refresh (up to 16.7 ms at 60 Hz) and exposure, so 60 fps capture is probably needed to approach 75 ms; a 4K30 camera has a floor of about 50 ms before any inference.
- The studies concern watching your own body copied; in Echo Park the dancer is a different body, so tolerance may be somewhat larger [unverified]. Treat 75 ms as the goal and 125 ms as the ceiling.
- Prediction and interpolation can hide latency but may overshoot, so include fast direction changes in the latency test.

### Gaps
- No threshold study for "a different avatar mirroring the person" found.
- No figures for Unreal Live Link or webcam pipeline latency gathered.

---

## 6. Repeatability: clip set, pacing recorded video as live, automated scoring

### Takeaway
Build a fixed, versioned clip set from synthetic renders and real multi-view recordings, feed it to every solution through a virtual camera at the camera's real frame rate, run each clip several times, and score with a script that reads logged per-frame skeleton and bone data. Live runs are non-deterministic, so repeat and report spread.

### Cited Findings
- OBS Virtual Camera can present an OBS source or scene as a webcam to other applications. - [OBS guide](https://obsproject.com/kb/virtual-camera-guide)
- Pose2Sim syncs cameras from keypoint-speed cross-correlation and writes standard .trc and .mot files that scripts can read. - [Pose2Sim](https://pypi.org/project/pose2sim/)
- Prior benchmarks use fixed splits and protocols (3DPW, RICH, EMDB in WHAM; 100-frame segment alignment). - [WHAM](https://arxiv.org/html/2312.07531v2)
- UnrealPose-Gen renders through Movie Render Queue and exports per-frame joints, visibility and instance IDs, a model for the synthetic ground-truth export. - [UnrealPose](https://arxiv.org/html/2601.00991v1)

### Inferences
- Clip set (versioned, hashes and manifest): 1, 2, 3 and 5 people; easy, medium and hard dance (slow arm moves, mixed pop choreography, fast hip-hop with jumps and low moves even though the product is pose only); occlusion cases (partial arm cross, one person in front of another with 30 to 70% overlap, full occlusion for 0.5 s and 1 s); spins (quarter, half, full turns, slow and fast, back to camera); entering and leaving the box; difficult clothing (loose, black, reflective); and a short neutral pose at the start of every clip. 10 to 30 s each, matching the 30 s take.
- Pacing: feed frames at the exact capture rate through a virtual camera with a burned-in frame counter so dropped or duplicated frames show in the logs. For solutions that can read video files, use file input for a replay run and the virtual camera for the live-style run. If the virtual camera adds latency, calibrate it once.
- Log per frame: timestamp, raw tracker skeleton, slot IDs and confidence, dancer bone rotations in Unreal (Take Recorder or a logging component), and a flag for predicted or measured. Score in a Python script with fixed metric definitions, write one CSV and one HTML report per run, store software versions and settings.
- Run each clip at least 5 times per solution; report median and range. Keep the Unreal venue scene running because the GPU is shared.
- Run synthetic clips on both machines to see 5060 versus 5090 effects, but decide on the 5090 PC.

### Gaps
- No source on frame-accurate video injection into the specific products; this depends on each solution.

---

## 7. Human judgement protocols

### Takeaway
Use blind, randomised side-by-side viewing with the guest video next to the dancer render, rated on a 5-point impairment scale plus pairwise preference, with about 10 raters and repeated clips. Published procedures give a template.

### Cited Findings
- ITU DSIS: reference and test shown side by side, one question ("visual degradation") on a 1 to 5 scale from imperceptible to very annoying, short training first, 125 stimuli in about 30 minutes, 24 raters per stimulus. - [Quality assessment of 3D human animation](https://arxiv.org/html/2505.23301v1)
- Animator study: 4 to 5 second segments, one usability question on a 1 to 5 scale, 14 segments per participant including 2 calibration clips, 15 professionals. - [Evaluating the evaluators](https://arxiv.org/html/2410.14334v2)
- Foot sliding perceived below about 21 mm; corrected animations preferred. - [Footskate perception](https://diglib.eg.org/items/74844741-a900-4f91-886f-b89bf331cf98/full)

### Inferences
- Stimulus: per clip, one panel with the real guest video (or synthetic source render) and the dancer from each solution in random order, same camera and framing in Unreal, audio off, 5 to 10 s, solution identity hidden.
- Questions: (a) "how well does the dancer copy the person" (1 to 5), (b) "any unnatural movement: jitter, sliding feet, snapping" (1 to 5), (c) pick best and worst. Ask raters to mark when they notice an error.
- Raters: 8 to 12 people (team, staff, a few outsiders), 2 repeated clips to check self-consistency; medians per clip and a rank test across solutions (Friedman, or Bradley-Terry for pairwise) [statistical choice is my suggestion]. Only three solutions, so each rater can see all of them.
- Correlate human scores with the objective metrics on the same clips to learn which metrics matter, then use the metrics for fine tuning.
- Live trial with real guests: 10 to 20 short takes per solution with a one-question rating, recording the video for later scoring.

### Gaps
- No standard for mirror-copy ratings found; the minimum rater count is my estimate.

---

## 8. Recommended test protocol (ordered steps)

### Takeaway
Freeze the rules, build the synthetic closed loop, record real clips with a phone multi-view reference, run all solutions, score automatically, measure latency, confirm with human ratings, then decide on a weighted table and re-run the top two in the venue.

### Cited Findings
Each step rests on sources in sections 1 to 7; thresholds and weights are my proposals.

### Inferences (the protocol)
1. Freeze the contract. Fix camera (model, resolution, fps, lens, height, tilt), lighting, marks, PC (5090) and the Unreal venue scene. Define one skeleton mapping (COCO-17 plus feet, plus the dancer rig), the scored joints (arms, legs, torso and spine, head, feet), and the metrics: root-aligned MPJPE, local joint angle error, body and head yaw error, velocity and acceleration error, jitter, foot sliding and contact F1, slot swaps, slot losses, dropout length, gap error, latency.
2. Licence triage. Use freely only CC BY or MIT data (AIST++, Harmony4D). Email Max Planck licensing before using 3DPW, RICH, EMDB or BEDLAM2.0, or skip them. Keep a table of licence and cost per solution and dataset.
3. Synthetic closed loop in Unreal. Pick 8 to 12 dance clips (Mixamo if the account allows, or AIST++ and FineDance retargeted), cleaned for foot lock. Render 1, 2, 3 and 5 characters with different body shapes at 2.5, 3.5 and 5 m, with scripted occlusions and spins, 30 s each, in the production camera format. Export per-frame ground-truth bone rotations, 3D joints, visibility and instance IDs (UnrealPose style). Play each through a virtual camera.
4. Real clips with reference. Record the same clip classes with real people. For 1 and 2 people use a ring of 6 to 8 calibrated, synced phones or GoPros at 60 fps processed by Pose2Sim as reference. For 3 and 5 people record the same ring but score mostly with reference-free metrics, and with the reference where it is valid. Record the production webcam at the same time. Estimate the reference's own error with a held-out camera and reprojection error. Optional: one inertial suit on a reference dancer.
5. Run the three solutions. For each clip: one replay run and 3 to 5 live-style runs through the virtual camera with the Unreal scene running, logging raw tracker output and dancer bone rotations. Fix versions, settings and lighting. Repeat on the laptop as a secondary check.
6. Score automatically at two layers (raw tracker versus ground truth in tracker skeleton; final dancer bones versus ground truth), per clip class (people count, difficulty, occlusion, spins). Report median, p95, share of frames above thresholds (suggested 10 and 20 degrees, 50 and 100 mm, sliding over 21 mm) and the worst clip. Use AIST++ and Harmony4D only as a raw-tracker sanity table.
7. Latency. Measure end to end with 240 fps phone video or an LED timer, 20 to 30 repeats per solution at 1 and 5 people with the full scene running; log per-stage timings. Goal below about 75 ms, ceiling about 125 ms.
8. Human rating. Blind side-by-side rating of the same clips (section 7) plus a live guest trial.
9. Decision. Rank on a weighted table: human rating first, then arm and leg angle error, feet, jitter, identity and occlusion handling, latency, GPU headroom, licence and cost. Treat differences smaller than the reference error as ties. Re-run the top two on the 5090 PC in the venue room with real guest clothing before buying.

### Gaps
- Thresholds and weights are proposals, not sourced standards.
- Foot accuracy of any reference is not validated in what I read.

---

## Costs and licences recorded in this note (summary)
- AIST++ annotations: CC BY 4.0, free. Harmony4D: MIT on Hugging Face, free (paper has no licence statement; verify). Pose2Sim: BSD-3-Clause, free. OpenCap: free web platform (licence and cost not read). SAM 3D Body: SAM License, free, no explicit commercial ban, terms apply.
- 3DPW, RICH, AMASS: non-commercial; commercial licence by email to the Max Planck licensing address (ps-license@tue.mpg.de; ps-licensing@tue.mpg.de appears on the RICH home page); price unknown. AIOZ-GDANCE: non-commercial, no contact given. Motion-X annotations: non-commercial (CC BY-NC-SA 4.0).
- Mixamo: royalty-free for commercial projects but not for Enterprise or Federated IDs.
- IMU suits: Xsens roughly $6K to $12K hardware plus yearly software (retailer estimate); Rokoko Smartsuit Pro II $1,995 (2023 notice, possibly outdated), real-time streaming needs a subscription.

## Main things not verified
- Licence text for Hi4D data, CHI3D, EMDB, FineDance, M3GYM, JRDB-Pose3D, UnrealPose, MetaHuman; commercial clause of BEDLAM2.0 (page behind a bot check).
- FreeMoCap and EasyMocap accuracy and licence; Pose2Sim accuracy on dance, multi-person occlusion and feet.
- HOTA and IDF1 definitions; any perceptual study with a live mirroring avatar; any published closed-loop Unreal-to-live-tracker benchmark.
- 240 fps capability of the team's phones; current Xsens rental and Rokoko prices.
- Whether AIST++ clips are single dancer; 2026 datasets with several dancers and 3D ground truth (none found, search coverage cut short).
