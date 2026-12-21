# Echo Park v2: the three solutions

Status: proposal by Claude, 18 Dec 2026. Waiting for Hammad's pick.

The evidence behind every line here is in `Webcam body tracking for Unreal.md` in this folder, with links to sources. The raw notes and the two independent checks are in `notes/`.

## The recommendation

Build three trackers from three unrelated model families, on top of one shared foundation in Unreal. Each tracker is swappable, so the comparison is between trackers and not between plumbing.

| | A. Mesh recovery ladder | B. NVIDIA Maxine SDK | C. Keypoints plus our own IK |
|---|---|---|---|
| Model family | Meta's SAM 3D Body (MHR body model) | NVIDIA's 3D Body Pose Estimation (SOMA skeleton) | OpenMMLab RTMW3D (133 whole-body keypoints) |
| What the tracker gives Unreal | Joint rotations, plus heel and toe contact | 77 joint rotations, root pose, built-in foot contact IK | 3D points including heel and toes. We solve the rotations |
| Adaptive ladder | FAB-L for 1 to 3 guests, FAB-S for 4 to 5, InstantHMR as the lightest rung | Quality mode, performance mode, then the legacy 34-point tracker | RTMW3D-x, then RTMW3D-l, then fewer detector runs |
| Best evidence | Best published accuracy of any live model: 32.7 mm on 3DPW. Only live model with a heel and toe contact signal | None published. Its case is the feature set | Best published foot keypoint scores. Most mature tooling |
| Speed evidence | FAB-L 39 fps for one person on an RTX 4070 Ti SUPER. InstantHMR about 3 ms per person | 19.2 ms on an RTX 5090 by NVIDIA's table. Person count not stated | A few ms per person on old GPUs |
| Runs on Windows | InstantHMR yes. FAB does not say | Yes, C++ | Yes |
| Biggest risk | FAB is four weeks old, one author, no Windows statement, one network pass per guest | Unknown output delay. No accuracy data. Closed box | Keypoints do not give bone twist, so limbs can look robotic |
| Licence today | FAB weights are research only. InstantHMR has commercial weights that are clearly less accurate | Free developer access. Production terms for a paying venue are unclear | Code is Apache 2.0. Weights carry non-commercial dataset terms |

## Why these three

**Three families, so one failure cannot sink the R&D.** The research first pointed at three models from the same family (FAB, InstantHMR, Fast SAM 3D Body). The independent check then showed that Fast SAM 3D Body runs at about 6.6 frames per second for one person. Its "65 ms" headline is the latency of a robot teleoperation demo. So it is not a live option. FAB and InstantHMR share one skeleton, which makes them rungs of one ladder, not two solutions. That frees two places for the strongest options from other families.

**A is the accuracy favourite.** It gives rotations directly, which is what a skeleton needs, and the ladder is exactly the adaptive behaviour you asked for: the most accurate model when few guests are in view, a lighter one as more join.

**B is the only ready-made SDK that returns rotations and corrects feet.** It is native C++ on Windows and tuned for RTX cards. Nobody has published how good it is, and the size of its output delay is unknown. A live mirror cannot tolerate much delay, so that number decides whether B survives.

**C is the safe, fast baseline, and it feeds the other two.** It will hold 5 people at 60 fps with room to spare. It also gives the best heel and toe points, which A and B can use for foot direction. Its ceiling is lower because keypoints cannot say how a straight arm is twisted.

## What all three share, built once

- The tracker process owns the webcam. It sends pose packets to Unreal, and sends the camera frame as a GPU shared texture for keying the guest into the scene. Frame IDs keep the guest's video and their dancer in step.
- Each guest is bound to a dancer by floor box, locked during the countdown. That removes most identity swaps.
- One smoothing and occlusion layer for all three trackers: filter the rotations, predict for about 0.3 seconds when a guest is hidden, ease into a held pose, blend back when they reappear.
- Feet are planted in Unreal from the tracker's contact signal, with IK on the dancer's own skeleton. No tracker alone gives planted feet.
- A Live Link source created from code, one subject per guest, runtime retargeting onto Manny and Quinn.
- The dancer stays on its mark but keeps the guest's turn, crouch, jump and steps in place.
- An adaptive governor picks the ladder rung at the countdown and holds it for the take. A model switch in the middle of a dance would be visible.
- A packaged Windows build, proven early.

## Reserves

- **Multi-HMR 2** (NAVER, non-commercial licence). It sees all people in one pass and was built for heavy overlap. First substitute if the per-guest approach breaks when dancers overlap.
- **Fast SAM 3D Body and Epic's markerless capture in UE 5.9.** Both are offline. They serve as quality references when scoring the three.
- **Commercial products.** None does live, single camera, 4 to 5 people with good feet. RADiCAL Live closed in July 2026, and Move AI's live product needs 4 to 8 cameras. Nothing found suggests a paid product beats the open models for this case.

## Honest limits

- Nobody has publicly shown 4 to 5 full-body avatars driven live from one webcam at high quality. Depth cameras or several cameras are the industry default. This is real R&D.
- Expect a convincing mirror, not studio motion capture. Arms, torso and head should hold up. Feet will be partly synthesised.
- Every speed figure for 5 people on the RTX 5090 is an estimate. Because all R&D happens on the 8 GB laptop, the laptop can prove quality on recorded clips and the cost per person. Five guests at full rate with the heavier models can only be proven on the park PC at the end.

## A short bake-off before anything permanent is built

So much is unmeasured that I recommend a throwaway test first, on this laptop: run each candidate tracker on the same clips, and record an overlay video, the time per person, the video memory used, the output delay, and how painful the install is on Windows. It settles the questions that could reorder the list: whether FAB runs on Windows or needs WSL2, how big NVIDIA's delay is, whether RTMW3D exports cleanly for RTX 50 cards, and which models really give heel and toe. Multi-HMR 2 joins the test as the reserve.

If a finalist fails the bake-off, a reserve takes its place before the design is locked. The bake-off code is thrown away. The design and the shared foundation do not depend on it, so they proceed in parallel.

## What I need from Hammad

1. **The pick.** These three, or a swap.
2. **Yes or no to the bake-off.**
3. **An NVIDIA developer account** when we reach solution B. The SDK download needs a free NVIDIA account and an NGC API key in your name. Claude cannot create accounts or accept licence terms for you.
4. **Three licence conversations, whenever you choose.** FAB's author for a commercial weights licence, NVIDIA for production terms at a paying venue, and a legal read of the dataset terms behind RTMW3D. None is needed for the R&D. Starting them early means the winner on screen is also one the park can run. Claude can draft the emails.
5. **Still pending from earlier:** the park camera specs, the park PC specs, and the current Echo Park project.

## After the pick

1. The preflight job inventories the laptop and sets up git.
2. The bake-off runs, if approved.
3. Claude writes the full design for the foundation and the three solutions. A fresh agent reviews it first. Hammad approves it.
4. Claude writes the implementation plan, with a model and effort level per task.
5. Agents build the foundation first, then the three trackers in parallel.
6. Head-to-head evaluation: synthetic renders from Unreal with known poses, real clips, latency filmed at 240 fps, and blind ratings.
