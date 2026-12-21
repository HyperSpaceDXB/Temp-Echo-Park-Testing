# Echo Park body tracking proposal

**21 December 2026 | Research only | Awaiting Hammad's review**

[Open the six-page decision brief](output/pdf/Echo-Park-Tracking-Proposal.pdf)

**Test Dollars MONO first for the closest ready-made match. Use InstantHMR as the primary custom route. Keep NVIDIA Maxine's legacy 34-point tracker as the group-capacity alternative.** These are the three I would compare. The order reflects the fit to the job and strength of the evidence. Actual dance quality remains unranked until the same movements can be seen on the same stage.

The target is a live mirror for at least four to five different people. Each should recognise their own pose in a different Unreal mannequin while seeing the keyed video of themselves. If the five-person view and performance hold up, test beyond five where the tracker permits. Spend on software only when the benefit is visible. There is no purchase recommendation yet.

## The three choices

| Order for evaluation | Why it earns a place | Evidence about capacity | Cost and main uncertainty |
| --- | --- | --- | --- |
| **1. [Dollars MONO for Windows](https://www.dollarsmocap.com/mono)**, Full Body, Live Link | The [current Unreal guide](https://docs.dollarsmocap.com/ue-livelink/) documents separate subjects on the exact SKM_Manny_Simple skeleton and packaged startup. It is the shortest route to an on-screen comparison. | The vendor claims up to five with one camera. Its [12-second Warudo demo](https://www.youtube.com/watch?v=au-yuVAb8rI) shows four. The source view cuts off the shoes. Five-person timing, identity and foot quality remain unverified. | USD 119 advertised lifetime licence. The [trial](https://www.dollarsmocap.com/download) interrupts streaming every 20 seconds. Confirm public venue and plugin rights, camera sharing and subject stability. |
| **2. [InstantHMR v1.1](https://huggingface.co/momolesang/InstantHMR)**, medium-commercial fit 1, RF-DETR Nano, OC-SORT | Best control over who drives which dancer, frame timing, smoothing and custom foot contacts. Converts per-person body parameters into a controllable rig with heel and toe evidence. | Fit 1 runs once per person. The [demo](https://github.com/Naturalpad-studio/InstantHMR) defaults to four. Configure at least five. Its full pose stage took about 2.8 ms per person on an RTX 4070, excluding detection. That figure cannot predict 4090 performance under Unreal. | Royalty-free route under the [SAM conditions](https://raw.githubusercontent.com/Naturalpad-studio/InstantHMR/main/LICENSE-SAM) with the named commercial weights. The default medium model has additional restrictions. Largest custom engineering effort of the three. |
| **3. [NVIDIA Maxine AR SDK 1.2.1](https://docs.nvidia.com/maxine/ar/1.2.1/API/Architecture/using-ar-features.html)**, legacy 34-point Full Body quality mode with TrackPeople | Native Windows option with rotations, confidence and separate toe and heel points. Its support for more than five is worth testing. | NVIDIA specifies eight active people in legacy mode. Multi-person mode needs its own smoothing. The [1.27 ms Windows RTX 4090 figure](https://docs.nvidia.com/maxine/ar/1.2.1/WindowsARSDK/PerformanceReference.html) omits person count. | Verify runtime, model, detector and venue terms. [Section E](https://www.nvidia.com/content/dam/en-zz/Solutions/license-agreements/enterprise-software/product-specific-terms-for-nvidia-ai-products-2026-12-04-final.pdf) excludes commercial kiosks and systems serving multiple users from the relevant free RTX exception. Price for this deployment is unknown. |

**Fallbacks.** If MONO cannot hold five identities or stay aligned with video, favour the custom route. If Maxine cannot be licensed, the leading replacement is NVIDIA TAO BodyPose3DNet Accuracy plus our own constrained inverse kinematics, conditional on a supported Windows deployment path and clarified TAO terms. For the clearest low-cost independent control, use [MediaPipe Pose Landmarker Full](https://github.com/google-ai-edge/mediapipe/issues/6306#issuecomment-4673728357) with per-person tracks and a joint solver. Its model was designed around a single visible subject, and group footwork is a real risk. [Keypoint evidence](keypoints.md)

**If the best custom result still looks stiff.** Consider GEM-X Body Pose for an additional direct-rotation model with a higher compute risk. A small group may justify a heavier setting. Lock the selected model before each take. Do not let a new detection change everyone’s skeleton halfway through a dance. [Rotation evidence](mesh.md)

## Why this differs from the 18 December proposal

- **Dollars MONO was underestimated.** Its current vendor documentation and [June 2026 Windows release notes](https://www.dollarsmocap.com/download) establish a single-camera group mode, and a supported mapping to five Live Link subjects. The old single-person interpretation no longer fits the current product. The price alone does not establish better tracking.
- **FAB is a conditional research reference.** [FAB-S reports 33.8 fps at four people](https://github.com/noahcao/FAB/blob/main/docs/acceleration.md) on an otherwise idle RTX 4070 Ti SUPER. It predicts foot contacts. Its [weight restrictions](https://github.com/noahcao/FAB/blob/main/WEIGHTS_LICENSE#L121-L170) cover commercial development as well as deployment. New commercial assets or adequate permission would change its eligibility.
- **RTMW3D-L is a worthwhile technical alternative with uncertain rights.** The [published checkpoints](https://github.com/open-mmlab/mmpose/tree/main/projects/rtmpose3d) predict detailed 3D landmarks. The L variant has a small advantage over X on reported H3WB error. Code licensing, trained weights, depth conversion and camera calibration need separate checks. No evidence reviewed supports a guaranteed five-person 60 Hz result. [Details](keypoints.md)
- **NVIDIA has two different body features.** The newer SOMA-77 has attractive built-in contact correction. It requires stable input tracks and delays 3D output in temporal chunks. The published 21.9 ms number on a 4090 does not give the native delay in frames. Measure delay before allocating retargeting work. Do not transfer latency figures from NVIDIA's separate server product. [SDK notes](sdk.md)
- **Unreal's own markerless body solver** works on a [batch of recorded footage](https://dev.epicgames.com/documentation/metahuman/character-animation-from-mono-video-capture-in-unreal-engine-and-unreal-editor-for-fortnite?lang=en-US) and Epic lists [one performer in 5.9](https://dev.epicgames.com/documentation/metahuman/metahuman-5-9-release-notes-in-unreal-engine). Other live products either require more sensors or have insufficient published group evidence for this shortlist. [Commercial review](commercial.md)

## One camera limits what can be recovered

The [MOKOSE SHD60](https://www.mokose.com/products/mokose-3g-hd-sdi-camera-1080-60-50-30-25p1080-60-50i-hd-digital-cctv-security-camera-1-2-8-high-sensitivity-sensor-cmos) supports progressive 1920 x 1080 capture at up to 60 Hz. Hammad confirmed a DeckLink connection. The exact mode, card, lens, usable floor area and projector delay remain unknown. A single RGB view cannot resolve every hidden limb or straight-arm twist. Short predictions help continuity. They do not recover missing observations.

Two design choices affect all three options.

1. **One capture owner.** The [DeckLink input API](https://sdk-doc.blackmagicdesign.com/decklink-sdk/DeckLinkAPI/interfaces/idecklinkinput.html) reserves the active channel to one application. Split the same unkeyed feed for tracking and Unreal. Check guest-to-avatar alignment separately from the delay between a physical movement and its projection.
2. **One continuing identity per dancer.** Use starting marks if practical. Hold the guest-to-dancer assignment through crossings. Remove horizontal travel while preserving turns, hip height, jumps and toe pivots. Where an observation is ambiguous, maintain the assigned pose briefly instead of transferring control to another person.

At 7.5 m of visible width a 1.70 m person projects to about 435 pixels in height in a level pinhole view. Five equal lanes are only 384 pixels wide each. This example illustrates why adjacent arms can overlap. Actual room dimensions are unknown. See [framing, shared video and retargeting](venue.md) for four sample widths, mark placement and the packaged-build implications.

## What to decide at review

The decision now is whether these three justify a later comparison. Actual selection should favour the most convincing movement at the largest group size that meets agreed identity, delay and operational targets. The [proposed test plan and blank scorecard](comparison.md) cover two 30-second routines at one to five people, worst-guest results, fixed-mark motion, paid versus free comparisons and a live check on the actual venue PC. Its thresholds are proposed, unmeasured and open for review.

Before a venue test, the most valuable additional evidence would be the exact DeckLink model and a representative full-frame view with floor marks, the fitted lens and the current format. The laptop with its 8 GB RTX 5060 can assess feasibility later. No laptop benchmark certifies this venue.

## Resume record

On 21 December, Hammad confirmed in this conversation that paid options may be considered if they materially improve quality, the prior live milestone stands, and DeckLink connects the MOKOSE camera. The RTX 4090 replaces the older 5090 assumption. The milestone is one mannequin per guest on a fixed stage mark with a keyed guest image, in a packaged Windows build. The first release focuses on limbs, torso, head and feet. Finger and facial animation, countdown, recording and delivery are separate.

Hammad requested the research and shortlist only, with R&D deferred until review. This proposal does not authorise testing, purchases, account creation or implementation. It is independent of other jobs using this checkout. It does not incorporate their test results or change their status.

The technical appendices cover [commercial products](commercial.md), [direct rotation and mesh methods](mesh.md), [NVIDIA SDKs](sdk.md), [keypoint pipelines](keypoints.md), [the venue and Unreal](venue.md) and [future comparison criteria](comparison.md). Internal job EP02 combines the three specialist reviews and an independent selection review. All timing figures in this proposal are attributed to public sources or clearly labelled calculations.
