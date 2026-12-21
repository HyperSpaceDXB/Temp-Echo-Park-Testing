# Unreal animation pipeline for live multi-person body tracking (UE 5.9)

## Brief

Topic: how to drive several skeletal characters in Unreal Engine 5.9 from live webcam body tracking data, as of 18 December 2026 (UE 5.9.0 launcher build, Windows, DX12, Lumen and ray tracing on).

Objective: a sourced engineering brief for the Unreal side of Echo Park: get live pose data for up to 5 guests into the engine, turn it into clean bone rotations on arbitrary characters, keep feet planted while each dancer stays on its mark ("pose only"), let one guest drive one dancer or a whole crew, cover what changed from UE 5.6 to 5.9, and end with a recommended architecture plus 2 alternatives with trade-offs.

Key questions covered below, one section each:
1. Ingest: Live Link custom source versus custom UDP or shared-memory receiver; state of Live Link, Live Link Hub and Live Link anim nodes in 5.9.
2. Tracker output to skeleton: (a) body-model rotations (SMPL, SMPL-X, MHR) to Manny or MetaHuman; (b) 3D keypoints only.
3. Runtime retargeting in 5.9.
4. Feet, pose only, mirroring.
5. Smoothing and prediction in the anim graph versus the tracker.
6. Crews: one guest driving N dancers.
7. Animation framework status in 5.9 (ABP, UAF/AnimNext, Control Rig, Control Rig Physics).
8. Characters: Manny/Quinn versus MetaHuman, licence.
9. Performance of 5 to 15 characters with Lumen and RT on an RTX 5090 shared with a tracker.
10. Automation with the UE 5.9 Unreal MCP plugin.
11. Recommended architecture and 2 alternatives.

Method and limits of this note:
- Web research only, 18 Dec 2026. The shared web search budget for this research turn ran out part way through, so several planned searches (SMPL to UE converters, community webcam-to-UE repos, Leader Pose costs, Shipping-build messaging) were not run. Those points are marked [unverified] and listed under Gaps.
- Many Epic API reference pages (for example the FAnimNode_RetargetPoseFromMesh, URetargetComponent, ULiveLinkSourceSettings and ControlRigPhysics API pages) returned only an empty table of contents to the fetch tool, so engine API details come from the Python API page, the docs pages that did load, or from my own engine knowledge, which I mark [unverified].
- Statements marked [unverified, engine knowledge] are from my prior knowledge of the UE5 source and API up to mid 2026 and should be checked against the 5.9 source before building on them.
- No page I read contained instructions addressed to an AI.
- Out of scope (other researchers): media capture, chroma key, video recording, in-engine neural inference, choice of tracker model.

---

## 1. Ingest: Live Link custom source versus custom receiver

### Takeaway
Write an in-process C++ Live Link source (one subject per guest slot) that is fed by the tracker over shared memory or localhost UDP, and create it from code at startup instead of relying on editor presets or the message bus. This keeps Live Link's tooling and anim nodes while avoiding the packaged-build problems people report. A fully custom receiver plus custom AnimNode is the fallback if Live Link's buffering adds latency we cannot remove.

### Cited Findings
- Epic's UE 5.9 Live Link plugin development page gives two integration paths: write a UE plugin that adds a new Live Link Source (recommended for teams with their own streaming protocol), or add a Message Bus endpoint to the external software so the built-in Message Bus Source receives it. Source: [Live Link Plugin Development, UE 5.9](https://dev.epicgames.com/documentation/unreal-engine/live-link-plugin-development-in-unreal-engine)
- A custom source derives from `ILiveLinkSource` (overrides `ReceiveClient`, `IsSourceStillValid`, `RequestSourceShutdown`, plus `GetSourceType`, `GetSourceMachineName`, `GetSourceStatus`); a `ULiveLinkSourceFactory` subclass makes it appear in the editor UI and is discovered automatically. The Message Bus provider path uses `ILiveLinkProvider::CreateLiveLinkProvider`, `UpdateSubject` and `UpdateSubjectFrame` (transforms, named float curves, time or frame). Source: [Live Link Plugin Development, UE 5.9](https://dev.epicgames.com/documentation/unreal-engine/live-link-plugin-development-in-unreal-engine)
- In UE 5.9 a Live Link subject has static data (for example a skeleton) plus frames; evaluation modes are Engine Time (smooth), Latest (newest frame, no interpolation or sync) and Timecode (needs a timecode provider). Buffer settings: Valid Engine Time, Engine Time Offset, Valid Timecode Frame, Timecode Frame Offset, Timecode Frame Rate, Max Number of Frames to Buffer. Interpolation is set per subject. The Live Link Pose node in the AnimGraph takes a Subject Name and a Retarget Asset. Source: [Live Link in Unreal Engine, UE 5.9](https://dev.epicgames.com/documentation/unreal-engine/live-link-in-unreal-engine?lang=en-US)
- The Live Link Skeletal Animation component fires an On Live Link Updated event every update; presets can be applied at runtime with the Apply to Client node (usually on Begin Play), as the project's Default Live Link Preset, or via `LiveLink.Preset.Apply Preset=...` on the command line. Source: [Using Live Link Data, UE 5.9](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-live-link-data-in-unreal-engine)
- Live Link Hub is labelled Production-Ready in UE 5.8 (released 17 June 2026), adding live video feeds, IP device control and synchronized recording for mocap stages. Source: [UE 5.8 is now available](https://www.unrealengine.com/en-US/news/unreal-engine-5-8-is-now-available); [UE 5.8 Released forum post](https://forums.unrealengine.com/t/unreal-engine-5-8-released/2729274.md)
- Live Link Hub runs as a standalone application (from Tools > Live Link Hub or downloaded from the Epic Games store, also on machines without UE); editors with the Live Link Hub plugin enabled connect to it and see a "Live Link Hub" source. Source: [Live Link Hub Quick Start (UE 5.8 docs)](https://dev.epicgames.com/documentation/en-us/unreal-engine/live-link-hub-quick-start-in-unreal-engine)
- Packaged-build evidence is negative but anecdotal: a UE 5.6 user reported a game packaged with a Live Link Hub config would not open at all (Development and Shipping), with no Epic reply. Source: [Live Link Hub Packaging thread, May to June 2025](https://forums.unrealengine.com/t/live-link-hub-packaging/2530524)
- A community reply (Sep 2026) says many Live Link sources depend on editor-only functions that are stripped when packaging, so they fail in packaged builds. Source: [Can't get LiveLink to work in packaged project](https://forums.unrealengine.com/t/cant-get-livelink-to-work-in-package-project/2747380.md)
- An Epic staff member (Oct 2025) said that in-game use of MetaHuman Live Link sources was not directly supported, and that for complex inputs the route is to build a custom Live Link Source in C++ and create and control it in game from Blueprint. Source: [Creating a new Live Link source on game start up, packaged game](https://forums.unrealengine.com/t/creating-a-new-live-link-source-on-game-start-up-packaged-game/2680349)
- [unverified, engine knowledge] `ILiveLinkClient` exposes `AddSource`, `PushSubjectStaticData_AnyThread` and `PushSubjectFrameData_AnyThread`; the `_AnyThread` pushes are designed to be called from a network or worker thread. Frames for the Animation role use `FLiveLinkSkeletonStaticData` (bone names and parents) and `FLiveLinkAnimationFrameData` (one transform per bone, plus property values usable as curves). The core Live Link modules (LiveLink, LiveLinkInterface, LiveLinkAnimationCore) are runtime modules; the factory and source-panel UI are editor-side.
- [unverified, engine knowledge] UDP Messaging (the transport under the Message Bus source and Live Link Hub) is disabled by default in Shipping builds, which is a common cause of "works in editor, not in Shipping". An in-process custom source does not use the message bus.

### Inferences
- One subject per guest slot (for example `Guest0` to `Guest4`), stable for the whole take, with a fixed proxy skeleton as static data. Re-identification of who is in which slot belongs to the tracker; Unreal should never see subjects appear and vanish mid-take. When a guest is lost, keep pushing predicted frames plus a confidence curve near 0 so the anim graph can blend to a hold pose.
- Put per-frame metadata into Live Link property values (curves): per-joint or per-limb confidence, left and right foot contact probability, pelvis height above floor, "tracked" flag. These flow through the Live Link Pose node as anim curves and can drive retarget ops and Control Rig (see sections 4 and 5).
- Latency and jitter: Latest mode gives the lowest latency but steps visibly when the tracker runs at 30 to 60 Hz and the render at 60 Hz or more, and it passes through any arrival jitter. Engine Time mode with a small Engine Time Offset (roughly one tracker frame, 16 to 33 ms) gives interpolated, jitter-free motion at the cost of that offset. For a mirror effect at 60 Hz tracking, Engine Time with an offset of about 1 tracker frame is a reasonable start; measure both.
- Threading: run the socket or shared-memory reader on its own `FRunnable` thread and push with the `_AnyThread` calls; the anim graph reads on worker threads. Shared memory (a Windows named file mapping with a sequence counter) avoids socket overhead and is natural when the tracker is a separate process on the same PC; localhost UDP is simpler and lets the tracker move to another PC later. Either way the transport adds well under a millisecond on one machine [unverified, no measurement found].
- Custom receiver plus custom AnimNode (no Live Link): full control of timing (you can extrapolate to the exact render time using tracker timestamps and velocities), no buffer semantics to fight, and guaranteed to work in any build configuration. You lose the Live Link debug UI, Take Recorder integration, presets, and the Live Link Pose node with its retarget asset.
- Practical option for an attraction: ship a Development (not Shipping) packaged build, or run `-game` from an installed editor build, if Shipping causes trouble. The attraction is not distributed to the public, so Shipping-only optimisations matter less than reliability.

### Gaps
- I could not confirm from a 5.9 source that a code-created custom Live Link source works in a Shipping build, nor the exact Shipping messaging switch. This needs a 1-hour test on day one.
- No published latency or jitter measurements for Live Link Engine Time versus Latest versus a direct AnimNode were found.
- The 5.9 release notes page loaded only in part (210k characters, summarised in chunks); I found no Live Link or Live Link Hub entries for 5.9 in the parts I could read.

---

## 2. From tracker output to a skeleton

### Takeaway
Do not hand-map tracker output straight onto Manny or a MetaHuman. Drive a hidden "proxy" skeletal mesh whose skeleton matches the tracker's own body model exactly (same joints, same rest pose, rest bone frames aligned so the tracker's local rotations apply directly), then retarget proxy to characters with the IK Retargeter (section 3). Axis and handedness conversion happens once, in the Live Link source. For keypoint-only trackers, solve swing from bone directions, twist from extra keypoints (hips and shoulders, hand and foot points, face points), and let IK fix the ends.

### Cited Findings
- Epic's MetaHuman Markerless Motion Capture (Beta in 5.9, one performer, static camera, Windows only) switched its performer skeleton in 5.9 to "SMPL-FN" with a default retargeter `RTG_SMPLFN_MH` onto MetaHumans. Source: [UE 5.9 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)
- The 5.9 launch post says the updated SMPL-FN skeleton improves finger alignment when retargeting to MetaHumans and other rigs. Source: [UE 5.9 is now available](https://www.unrealengine.com/news/unreal-engine-5-9-is-now-available)
- That plugin processes recorded footage offline ("wait until all 5 passes are complete", "might be very long"), so it is not a live tracker; it is useful here only as a source of Epic-made SMPL-family skeleton and retarget assets. Source: [MetaHuman Animator Markerless Motion Capture plugin thread, June 2026](https://forums.unrealengine.com/t/epic-games-metahuman-animator-markerless-motion-capture-plugin/2729293.md)
- A forum post reports that this plugin has runtime modules (BodyTracker, Segmentation) that a game can call from code, with the licence for shipping them unresolved (no Epic reply as of Oct 2026). Source: [Licensing question thread, Oct 2026](https://forums.unrealengine.com/t/licensing-question-shipping-metahuman-animator-markerless-motion-capture-runtime-models-in-a-steam-game/2839692)
- Meshcapade publishes an Unreal/UEFN plugin with an SMPL-based skeleton `SK_MeshcapadeBody` and a retargeter `RTG_Meshcapade_to_FN` (SMPL body to Fortnite characters), built on UE 5.4. Source: [Meshcapade mc-uefn on GitHub](https://github.com/Meshcapade/mc-uefn)
- Vendors with live mocap Live Link plugins document real-time retargeting through a source skeleton and IK Retargeter (OptiTrack and Sony mocopi guides found by title; content not read). Source: [OptiTrack real-time retargeting quick start](https://docs.optitrack.com/plugins/optitrack-unreal-engine-plugin/unreal-engine-optitrack-live-link-plugin/quick-start-guide-real-time-retargeting-in-unreal-engine-with-live-link-content); [Sony mocopi UE retargeting](https://sony.net/Products/mocopi-dev/en/documents/ReceiverPlugin/UnrealEngine/Retargeting.html)
- [unverified, engine and SMPL knowledge] SMPL gives 24 joints (pelvis root plus 23) as axis-angle rotations local to the parent, relative to a T-pose rest where every joint frame is aligned with the world frame; the SMPL world is right-handed, Y up, metres. SMPL-X adds jaw, eyes and fingers (55 joints). UE is left-handed, Z up, centimetres, with X forward by convention for characters (and Manny's mesh faces +Y in the skeleton's component space).
- [unverified] MHR (Meta's Momentum Human Rig, used by Meta's SAM 3D Body released in late 2025) is a different parametric body with its own skeleton and pose parameters; I could not check its joint list or licence in this session.

### Inferences
(a) Tracker gives joint rotations of a body model:
- Build the proxy skeleton from the model's own joint tree, in the model's rest pose (T-pose for SMPL), with every bone's reference rotation set to identity in a common frame. Then a model local rotation maps to the proxy bone by a single change of basis: q_ue = C * q_model * C^-1, where C maps model axes to UE axes. Because SMPL is right-handed and UE is left-handed, C includes a reflection; for quaternions that becomes a sign flip on the components of the mirrored axis plus a component swap (for example Y-up to Z-up). Get this right once in the source, verify with three test poses (arm raised forward, arm raised sideways, knee lifted).
- Root: take the pelvis global orientation, remove the camera-relative tilt (the camera may be pitched), keep yaw relative to "facing the camera" so the dancer turns when the guest turns. Discard root translation for pose only (section 4).
- Rest pose differences (SMPL T-pose versus Manny's A-pose-like reference) are handled by giving each side a retarget pose in the IK Retargeter, not in code.
- Proportions: drive the proxy with fixed mean proportions and let the retargeter scale (Pelvis Motion op scaling, FK chains, IK goals). Per-guest shape (SMPL betas) is not needed for pose-only dancers, but betas can scale foot height and leg length if the tracker's pelvis height is used directly.
- Existing assets worth reusing: Meshcapade's SMPL skeleton and retargeter (made for UEFN and UE 5.4; licence to check), and Epic's SMPL-FN skeleton plus `RTG_SMPLFN_MH` from the MetaHuman markerless plugin. Whether SMPL-FN has the same joint order and rest frames as plain SMPL is [unverified].

(b) Tracker gives 3D keypoints only:
- Swing: for each bone, rotate the rest bone direction onto the observed parent-to-child keypoint direction (shortest-arc quaternion), parent first, down the chain.
- Twist (rotation about the bone axis), which bone directions do not give:
  - Pelvis frame: from left hip, right hip and spine or mid-shoulder points.
  - Chest frame: from left and right shoulder and neck points; spread the pelvis-to-chest difference over the spine bones.
  - Upper arm and thigh twist: from the bend plane at elbow and knee (child bone direction); ambiguous when the limb is straight, so hold the last good twist or blend to a neutral twist.
  - Forearm twist: needs hand keypoints (wrist, index base, pinky base); without them it is ambiguous.
  - Foot: heel to toe gives foot direction (required for "heel and toe direction"); big toe versus small toe gives roll. Keypoint sets with feet (for example COCO-WholeBody or Halpe-style heel, big toe, small toe) are needed; a 17-joint COCO body does not give foot direction [unverified which trackers output these; tracker researcher's topic].
  - Head: nose, eyes and ears give a head frame; the neck versus head split is ambiguous.
- Then IK clean-up: put wrist, ankle and head targets into Control Rig Full Body IK or Two Bone IK with pole vectors from elbow and knee points, so end positions match even when bone lengths differ.
- What stays ambiguous with one RGB camera: depth (forward or back) sign of limbs pointing at the camera, limb twist when straight, forearm pronation without hand points, spine curvature distribution, clavicle motion, and anything occluded. Body-model trackers (SMPL family) resolve these with learned priors; keypoint-only solving must use priors and filters of its own. This is a strong argument for a body-model tracker or a model that outputs both rotations and keypoints.

### Gaps
- Not able to search for open source converters (SMPL or SMPL-X to UE5 IK Rig, webcam keypoints to Live Link) because the search budget ran out. Known names from memory that should be checked: the SMPL-X Blender add-on and Meshcapade's Unreal tools [unverified].
- MHR joint layout and licence not checked.
- No source checked for SMPL-FN's definition.

---

## 3. Runtime retargeting in UE 5.9

### Takeaway
Runtime retargeting is mature in 5.9: the Retarget Pose From Mesh anim node (or the experimental Retarget Component) runs an IK Retargeter at runtime from a source mesh to a target mesh, and since 5.6 the retargeter is a stack of ops (pelvis, FK chains, IK with floor constraint, speed planting, One Euro filtering, pole vectors, and more). One hidden proxy per guest can feed any number of differently proportioned characters, each with its own retargeter asset.

### Cited Findings
- Runtime IK retargeting in 5.9: add a Retarget Pose From Mesh node to the target's Anim Blueprint, set its IK Retargeter asset, and either set a source mesh or enable Use Attached Parent (target mesh parented to the source). If the source is hidden, set its Visibility Based Anim Tick Option to Always Tick Pose and Refresh Bones. Epic names Live Link sessions as a use case. Source: [Runtime IK Retargeting, UE 5.9](https://dev.epicgames.com/documentation/en-us/unreal-engine/runtime-ik-retargeting-in-unreal-engine)
- The retarget ops stack (doc titled 5.8, metadata 5.9) includes: Pelvis Motion (formerly Root Phase, with Floor Constraint, pelvis rotation and translation, Scale Pelvis Translation), FK Chains (rotation modes Interpolated, One to One, One to One Reversed, None), Root Motion, Remap Curves and Copy Curves, Retarget Pose (must be first), Additive Pose, Pin Bones, Filter Bones (One Euro filter), Scale Source, Stretch Chains, Pole Vector Alignment, Copy Base Pose (T-pose versus A-pose alignment), and Run IK Rig with sub-ops Blend to Source, Offset Goals, Scale Goals, Floor Constraint (feet and toes), Speed Plant IK Goals (driven by a named speed curve, Spring or Move Towards blending), Stride Warp, plus experimental Relative IK Retarget and Body Intersect Goals (Spatially Aware Retarget Ops plugin). Ops have LOD thresholds. Source: [Retargeting Operation Stack](https://dev.epicgames.com/documentation/unreal-engine/retargeting-operation-stack-in-unreal-engine-5-8)
- In 5.6 the "Copy Curves" option on Retarget Pose From Mesh disappeared; the replacement is the Remap Curves op in the retargeter's op stack. Source: [UE 5.6 Retarget Pose From Mesh Copy Curves deleted, forum, Jul to Sep 2025](https://forums.unrealengine.com/t/ue-5-6-retarget-pose-from-mesh-copy-curves-option-deleted/2610107)
- 5.7 brought about 20% faster Full Body IK posing, a stretch limb solver in IK Rig, a Copy Local FK rotation mode, retarget stack profiling and a per-op LOD threshold. Source: [Tom Looman, UE 5.7 performance highlights, 12 Nov 2025](https://tomlooman.com/unreal-engine-5-7-performance-highlights/)
- 5.8 added retargeting updates including new foot definition options and Retarget Override Sets. Source: [UE 5.8 is now available](https://www.unrealengine.com/en-US/news/unreal-engine-5-8-is-now-available)
- `RetargetComponent` (PerformanceCaptureCore plugin, Python API 5.8, Experimental) retargets from a source skeletal mesh component (on the same or another actor) to a controlled mesh on its owner, using an IK Retargeter, with an optional custom retarget profile override and an option to make other meshes on the actor follow the controlled mesh as leader. Source: [Python API: RetargetComponent](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/RetargetComponent)
- Epic's MetaHuman runtime retargeting page (5.9) lists: same animation on two MetaHumans, Retarget Pose From Mesh with `RTG_MH_IKRig` under a parent mesh, the retarget component workflow (needs the experimental Performance Capture Core plugin), and Manny to MetaHuman via `RTG_UEFN_to_MetaHuman_nrw` (with a -2 cm body offset). Source: [MetaHuman runtime retargeting](https://dev.epicgames.com/documentation/en-us/metahuman/runtime-retargeting)
- Mocap Manager (Performance Capture Workflow plugin, 5.9 docs) manages performers created from Live Link animation subjects and characters with a Retarget Tuner for humanoid bipeds; it is a stage tool, not documented for packaged builds. Source: [Mocap Manager, UE 5.9](https://dev.epicgames.com/documentation/unreal-engine/mocap-manager-in-unreal-engine)

### Inferences
- Pipeline per guest: Live Link subject -> hidden proxy mesh (tracker skeleton) -> Retarget Pose From Mesh on each visible dancer. Every dancer can use a different retargeter asset (Manny, Quinn, MetaHuman body types, stylised characters) from the same proxy.
- Cost: FK-only retargeting is cheap; the Run IK Rig op is the expensive part and scales with the number of dancers. With 5 to 15 dancers on a desktop CPU this should be fine (animation runs on worker threads), but profile with the 5.7+ retarget stack profiling. [unverified: no published per-character cost found]
- Tick order matters: the target must evaluate after the source mesh. Parenting the target to the source (Use Attached Parent) or the Retarget Component handles this; for a source on another actor, add a tick prerequisite [unverified, engine knowledge].
- Prefer the anim node over the experimental Retarget Component for production, because the anim node lets you add Control Rig and blending after the retarget in the same graph.

### Gaps
- Per-dancer CPU cost of Retarget Pose From Mesh with IK ops not found.
- Could not read the 5.9 release notes' retargeting section (if any) in full.

---

## 4. Feet and "pose only", plus mirroring

### Takeaway
Remove the guest's travel in the Live Link source (pelvis horizontal position expressed relative to the stance, not the room), keep pelvis height from the leg chain, then lock feet with contact curves from the tracker: either the retargeter's Speed Plant IK Goals plus Floor Constraint ops, or a Control Rig foot-lock step after the retarget. Do mirroring in the source by swapping left and right joints and flipping the lateral axis.

### Cited Findings
- Retarget ops relevant to feet: Pelvis Motion with Floor Constraint and Scale Pelvis Translation; IK sub-ops Floor Constraint (keeps feet and hands above the floor, with foot and toe settings), Speed Plant IK Goals (plants IK goals when a named speed curve is low; Spring or Move Towards blend), Offset Goals, Blend to Source, Stride Warp. Source: [Retargeting Operation Stack](https://dev.epicgames.com/documentation/unreal-engine/retargeting-operation-stack-in-unreal-engine-5-8)
- 5.8 added "new foot definition options" in retargeting. Source: [UE 5.8 is now available](https://www.unrealengine.com/en-US/news/unreal-engine-5-8-is-now-available)
- Control Rig Full Body IK (5.9 docs, FullBodyIK plugin): effectors per limb end with position and rotation alphas; Root Behavior Pre Pull, Pin to Input or Free; Iterations, Mass Multiplier, Allow Stretch, Start Solve from Input Pose; per-bone stiffness, limits and preferred angles (example: pelvis stiffness 0.8, knee preferred angle 45, ankle limited to plus or minus 70). Built on the Position Based IK framework. Source: [Control Rig Full Body IK, UE 5.9](https://dev.epicgames.com/documentation/unreal-engine/control-rig-full-body-ik-in-unreal-engine)
- Retargeter Copy Base Pose op aligns resting poses (T versus A pose); Pole Vector Alignment keeps knee and elbow bend direction. Source: [Retargeting Operation Stack](https://dev.epicgames.com/documentation/unreal-engine/retargeting-operation-stack-in-unreal-engine-5-8)
- [unverified, engine knowledge] UE has a Mirror anim node driven by a Mirror Data Table (since UE 5.0) that swaps left and right bones and mirrors across an axis.

### Inferences
- "Pose only" root handling (in the Live Link source, before Unreal sees it):
  1. Compute a stance anchor in tracker space: the midpoint of the feet that are in contact (or the last planted foot if one is up; hold the last anchor while airborne).
  2. Send the pelvis horizontal offset relative to that anchor, not relative to the room. Weight shifts and hip sways survive; walking across the box does not move the dancer, because the anchor moves with the feet.
  3. Re-anchor slowly (for example over 0.5 s) when both feet re-plant somewhere new, so a step does not pop.
  4. Pelvis height: send height above the floor estimated from the leg chain (ankle or heel to pelvis with the knee angles), normalised by the guest's standing leg length, so crouches map to the dancer's own leg length rather than metres.
  5. Keep pelvis yaw so the dancer turns with the guest; the character actor itself never moves.
- Foot planting in Unreal: send left and right "foot speed" or "contact" curves from the tracker (contact detection is more reliable on the tracker side, where the heel and toe keypoints and their velocities are known). Remap them in the retargeter (Remap Curves) to the curve name the Speed Plant IK Goals op reads. Add Floor Constraint for penetration. If finer control is needed, add a Control Rig after the retarget that stores the world position of each foot when contact rises, holds it while contact is high, and blends out on release, then solves legs with Two Bone IK or FBIK (Root Behavior Pre Pull, pelvis stiffness) and lowers the pelvis if a held foot is out of reach.
- Lifted leg, crouch, turn: a lifted leg has contact 0 and is pure FK from the tracker; a crouch keeps both contacts high, pelvis height drops, IK bends knees to keep feet on the held positions; a turn on the spot will release and re-plant feet in sequence, so the hold must follow the tracker's contact flags rather than lock forever.
- Mirroring: for a true mirror effect (guest raises right hand, dancer on screen raises the hand on the same screen side), swap left and right joint data and negate the lateral axis in the source. Doing it in the source keeps one code path and lets a crew mix mirrored and unmirrored dancers by subscribing to two subjects (`Guest0` and `Guest0_Mirrored`), or use the Mirror node per dancer. Remember that the webcam preview may already be mirrored; define the convention once against tracker coordinates, not the preview.

### Gaps
- No public example found of Speed Plant IK Goals driven by live contact curves rather than baked speed curves; it should work because curves pass through the retargeter, but this is [unverified].
- Details of the 5.8 "new foot definition options" not read.

---

## 5. Smoothing and prediction: anim graph versus tracker

### Takeaway
Do the heavy filtering and the occlusion prediction in the tracker (it has per-joint confidence, velocities and identity), send clean, timestamped, slightly extrapolated poses, and use Unreal only for light per-bone filtering, Live Link interpolation, and short blends on events (guest lost, re-acquired, take start).

### Cited Findings
- Retargeter Filter Bones op applies a One Euro filter per selected bone chain (Epic's doc frames it for large creatures). Source: [Retargeting Operation Stack](https://dev.epicgames.com/documentation/unreal-engine/retargeting-operation-stack-in-unreal-engine-5-8)
- Live Link Engine Time mode interpolates between buffered frames; Latest takes the newest frame without interpolation. Source: [Live Link in Unreal Engine, UE 5.9](https://dev.epicgames.com/documentation/unreal-engine/live-link-in-unreal-engine?lang=en-US)
- Dead Blending (added in UE 5.3) is a drop-in replacement for Inertialization that extrapolates the outgoing pose with per-joint, per-axis half-lives estimated from source velocity; it gives better blends for very different poses or frequent transitions and can damp motion more. Source: [Daniel Holden, Dead Blending Node in Unreal Engine, 13 Aug 2023](https://www.theorangeduck.com/page/dead-blending-node-unreal-engine)
- An Epic staff member said (1 Oct 2025) Dead Blending has been stable and out of experimental since May 2024, and pointed to the BlendStack node for blending between animations. Source: [Stability of the Dead Blending node, forum](https://forums.unrealengine.com/t/stability-of-the-dead-blending-node-in-animation-workflows/2670429)
- UAF has a dead blending state and inertializer blend types in its API (UAFAnimGraph plugin), seen in API index titles only. Source: [FDeadBlendingState API](https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/UAFAnimGraph/FDeadBlendingState)

### Inferences
- Inertialization and Dead Blending are transition tools (triggered by a request, then decay). They are not continuous low-pass filters, so they do not remove per-frame jitter from a live stream. Use them for: guest lost (blend to a hold or idle pose), guest re-acquired (blend back to live), and slot reassignment.
- Continuous smoothing options in Unreal: Live Link Engine Time interpolation (removes frame-rate mismatch and arrival jitter), the Filter Bones One Euro op (per chain, cheap), and Speed Plant's spring for feet. Keep them light: every filter adds lag that guests will see.
- Prediction (bridging occlusions, compensating latency) needs the confidence and temporal context that only the tracker has; Unreal should receive already predicted joints plus a confidence curve, and should only extrapolate a few milliseconds to render time if a custom AnimNode is used.

### Gaps
- No measured latency figures for One Euro in the retargeter or for Engine Time offsets.
- No Epic guidance found on filtering live mocap specifically.

---

## 6. Crews: one guest drives N dancers

### Takeaway
One hidden proxy per guest, then one Retarget Pose From Mesh per dancer: this supports different characters, scale and mirroring per dancer. For identical dancers that share one skeleton and proportions, the Leader Pose approach is cheapest but allows no per-dancer variation. Per-dancer time delay needs a small C++ pose-history buffer, since Live Link offsets are per source, not per consumer.

### Cited Findings
- Retarget Pose From Mesh can take any source mesh, and each target ABP names its own IK Retargeter asset. Source: [Runtime IK Retargeting, UE 5.9](https://dev.epicgames.com/documentation/en-us/unreal-engine/runtime-ik-retargeting-in-unreal-engine)
- RetargetComponent supports a source on another actor and a per-component custom retarget profile, and can make other meshes on the actor follow the controlled mesh as leader. Source: [Python API: RetargetComponent](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/RetargetComponent)
- Engine Time Offset is a Live Link source buffer setting. Source: [Live Link in Unreal Engine, UE 5.9](https://dev.epicgames.com/documentation/unreal-engine/live-link-in-unreal-engine?lang=en-US)
- UE 5.9 adds experimental Mass Characters (significant characters are full Pawns, the rest light Mass entities using instanced skeletal meshes) and Mass Animation and Movement on instanced skinned meshes. Source: [UE 5.9 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)
- [unverified, engine knowledge] Leader Pose Component (formerly Master Pose) makes a follower mesh reuse the leader's bone transforms with no animation evaluation of its own; it needs a compatible skeleton and gives identical motion. Copy Pose From Mesh copies bone transforms by name inside an ABP, so nodes can be layered after it.

### Inferences
- Options and costs, per dancer:
  - Retarget Pose From Mesh from the guest proxy: one anim evaluation plus one retarget per dancer; any character, any scale; per-dancer profile (for example arm offsets, stride). Recommended default.
  - Copy Pose From Mesh from a first retargeted dancer: cheap and still allows per-dancer layers (mirror, additive style), but only between same-skeleton characters.
  - Leader Pose: near zero animation cost, no variation, same skeleton only. Good for background extras that should move in perfect unison.
  - Mass Characters with instanced skeletal meshes: experimental and aimed at crowds of hundreds; not needed for 15.
- Per-dancer variation:
  - Delay (canon or ripple effect): keep a ring buffer of proxy poses with timestamps (for example 2 s at 60 Hz) in a C++ component; a custom AnimNode samples it at now minus delay and interpolates. Alternative without C++: create extra Live Link subjects in the source that publish delayed copies (`Guest0_d100ms`), since the source already owns the history.
  - Scale: handled by each dancer's retargeter; actor scale also works for uniform scale.
  - Mirrored: subscribe to a mirrored subject or add a Mirror node.
- 15 dancers driven by 5 guests is 5 proxies plus 15 retargets: well within budget on a modern desktop CPU, provided IK ops are profiled [unverified].

### Gaps
- No published costs for Leader Pose, Copy Pose From Mesh or Retarget Pose From Mesh per character in 5.9.

---

## 7. Animation framework status in 5.9

### Takeaway
Build on Animation Blueprints, the IK Retargeter and Control Rig. UAF (AnimNext) is still Experimental in 5.9 and Epic told users in May 2026 not to adopt it without strong reasons. Control Rig Physics is Beta since 5.8 and is not needed for this use.

### Cited Findings
- UAF in 5.9 is labelled Experimental: a node-based runtime on which Motion Matching, Choosers, State Tree, Montages and Layer Stacks were rebuilt, with RigLogic support, an Anim Tree editor and debugger integration. Source: [UE 5.9 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)
- Epic staff (19 May 2026): not recommending UAF unless there are really good specific reasons, much of the core is changing, no docs or samples planned for 5.8, general availability about a year away, montages not supported. Source: [General questions on UAF, forum](https://forums.unrealengine.com/t/general-questions-on-uaf/2729521)
- 5.9 Sequencer Anim Mixer gains a UAF-based mode behind `Sequencer.AnimMixer.UseAnimOps` (off by default). Source: [UE 5.9 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)
- Control Rig Physics is Beta in 5.8 (modular physics rigs layered on animation); 5.8 also adds a particle-based Control Rig Dynamics solver said to be five times faster, and Direct Mesh Controls (Experimental). Source: [UE 5.8 is now available](https://www.unrealengine.com/en-US/news/unreal-engine-5-8-is-now-available)
- 5.9 adds the `a.AnimNode.ControlRig.LODThreshold` console variable to cap the Control Rig anim node's LOD threshold via scalability. Source: [UE 5.9 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)
- A user forum thread reports a 5.8 Control Rig Physics collision bug or limitation (title only, not read). Source: [UE 5.8 Control Rig Physics collision thread](https://forums.unrealengine.com/t/ue-5-8-control-rig-physics-collision-bug-limitation/2736755.md)
- UE 5.9 adds the experimental Guided Animation (GaiA) plugin with NVIDIA Kimodo as a pose generator in Sequencer, an offline authoring tool. Source: [UE 5.9 is now available](https://www.unrealengine.com/news/unreal-engine-5-9-is-now-available); [UE 5.9 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)

### Inferences
- Production-ready path for this project: ABP (Live Link Pose, Retarget Pose From Mesh, Control Rig node, Dead Blending, Mirror), IK Rig and IK Retargeter, Control Rig with FBIK or Two Bone IK. Custom C++ AnimNodes for anything special (pose history, extrapolation).
- Control Rig Physics could add secondary motion (clothing or hair jiggle) on stylised dancers later, but adds risk; keep it out of the first build.

### Gaps
- Live Link has no UAF node documented that I could find; not checked.

---

## 8. Characters: Manny and Quinn versus MetaHumans

### Takeaway
Start with Manny and Quinn (cheap, same skeleton family, Epic retargeters exist) and test MetaHumans for look. For 5 to 15 MetaHumans on screen the cost is mostly hair grooms, face rigs and skin shading, not the body skeleton; facial animation is not needed, so faces can stay static and grooms can use cards. MetaHuman use is free inside Unreal under the standard UE licence.

### Cited Findings
- MetaHuman is part of the standard Unreal Engine licence: free under 1 million USD revenue, above that standard UE terms apply; MetaHumans can be used with any engine or creative software (details in FAQ not extracted). Source: [MetaHuman licence page](https://www.metahuman.com/license)
- UE EULA with 5.9 (effective 10 Dec 2026): royalty unchanged (5% after first 1 million USD gross per product); companies under 10 million USD in gross revenue over 12 months need no seat; making only rendered video needs no seat; live interactive use (interactive experiences) at or above 10 million USD needs seats. Source: [What's changing in the UE EULA with 5.9](https://www.unrealengine.com/news/whats-changing-in-the-unreal-engine-eula-with-5-9)
- Epic's retargeters exist for Manny (UEFN) to MetaHuman (`RTG_UEFN_to_MetaHuman_nrw`) and MetaHuman to MetaHuman (`RTG_MH_IKRig`). Source: [MetaHuman runtime retargeting](https://dev.epicgames.com/documentation/en-us/metahuman/runtime-retargeting)
- Nanite for skinned meshes still lacks most MetaHuman needs (morph targets, grooms, cloth); Epic (31 Aug 2026) said the state has not changed much, with experimental Nanite translucency in 5.8 and hoped-for progress by Q1 2027. Source: [Status of skinned meshes and MetaHuman Nanite support, forum](https://forums.unrealengine.com/t/status-of-skinned-meshes-and-metahuman-and-nanite-support/2835575)

### Inferences
- Echo Park is a live interactive experience at a paying venue, so: under 10 million USD company revenue, no seat is needed; the 5% royalty question for a location-based attraction should be confirmed with Epic (the EULA page does not address LBE directly).
- The final product is a rendered video for the guest, but the engine runs live, so the "linear content only" seat exemption likely does not apply [inference].
- MetaHuman body skeletons share the UE5 mannequin bone naming for the main chain, so one proxy-to-Manny retargeter plus Epic's Manny-to-MetaHuman retargeter, or a direct proxy-to-MetaHuman retargeter, both work [unverified detail of 5.9 MetaHuman skeleton].

### Gaps
- No measured GPU cost found for N MetaHumans with Lumen on an RTX 5090.
- MetaHuman licence FAQ answers (LBE, other engines, AI restrictions) were not extracted.

---

## 9. Performance: 5 to 15 characters, Lumen and ray tracing, GPU shared with the tracker

### Takeaway
The GPU, not animation, is the risk: the tracker's inference and the Lumen/RT frame share one RTX 5090. Watch skinned-mesh ray tracing updates, groom strands, the GPU skin cache, and GPU contention spikes that turn into tracker latency. Animation CPU cost for 15 retargeted characters is modest. Profile with Unreal Insights, now drivable through the 5.9 Insights MCP.

### Cited Findings
- 5.7 moved Lumen toward hardware ray tracing at 60 Hz and put MegaLights in Beta. Source: [Tom Looman, UE 5.7 performance highlights](https://tomlooman.com/unreal-engine-5-7-performance-highlights/)
- 5.7: Full Body IK about 20% faster, retarget stack profiling, per-op LOD thresholds. Source: [Tom Looman, UE 5.7 performance highlights](https://tomlooman.com/unreal-engine-5-7-performance-highlights/)
- Nanite skinned meshes exist but are not suitable for MetaHumans yet (see section 8). A forum thread title reports a Nanite skeletal mesh not visible in the Lumen scene and without GPU skin cache (title only, not read). Source: [Status of skinned meshes forum](https://forums.unrealengine.com/t/status-of-skinned-meshes-and-metahuman-and-nanite-support/2835575); [Nanite skeletal mesh not visible in Lumen scene thread](https://forums.unrealengine.com/t/nanite-skeletal-mesh-isnt-visiable-in-lumen-scene-and-no-gpu-skin-cache/2729809)
- 5.9 adds experimental Performance Toolsets (link CPU and GPU stats back to assets) and Unreal Insights MCP (start, stop and analyse traces from an AI client). Source: [UE 5.9 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)
- 5.9 Control Rig LOD threshold cvar for scalability. Source: [UE 5.9 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)

### Inferences (checklist; all [unverified] against 5.9 measurements)
- Ray tracing: each skinned mesh in the RT scene needs a per-frame dynamic geometry (BLAS) update; 15 characters is fine on a 5090 but check `stat` RT counters, and drop dancers far from camera out of RT or use lower RT LODs.
- GPU skin cache: needed for RT of skinned meshes; check its memory limit when many characters with high-res LOD0 are on screen.
- Grooms: strand hair on 15 MetaHumans is the single largest risk; use card or mesh hair LODs.
- Faces: disable MetaHuman facial animation and RigLogic evaluation (face not needed), freeze face LOD.
- GPU sharing: run the tracker on a separate CUDA stream or process at a fixed rate; cap the UE frame rate (for example 60 fps locked) so rendering does not starve inference; measure end-to-end latency camera to screen with a flash or LED test. Consider NVIDIA Reflex or a low-latency present mode for the display path [unverified availability in 5.9].
- CPU: animation runs on worker threads; 5 proxies plus 15 retargets plus Control Rig is small. Use the retarget stack profiler.

### Gaps
- No public benchmark of N skinned characters with Lumen HWRT on an RTX 5090 found.
- No data on GPU contention between a CUDA or TensorRT tracker and UE's DX12 renderer on the same card.

---

## 10. Automation with the UE 5.9 Unreal MCP plugin

### Takeaway
Unreal MCP (Experimental in 5.9) can call engine toolsets and Python from an agent, but for this pipeline the reliable automation path is Python editor scripting (IK Rig, IK Retargeter, asset setup, level building) plus C++ for runtime pieces (Live Link source, custom AnimNodes). The AnimBlueprintToolset exists and can add nodes to anim graphs, but its scope is not documented in what I could read.

### Cited Findings
- Unreal MCP in 5.9 is Experimental, starts automatically at `http://127.0.0.1:8000/mcp`, supports Streamable HTTP and SSE only, binds to loopback with no authentication, runs tool calls one at a time on the game thread, and exposes tool-search meta-tools (`list_toolsets`, `describe_toolsets`, `describe_tools`, `call_tool`). In cooked builds only `AIRuntimeCallable` tools exist. Live Coding does not pick up new `UFUNCTION`s, so new C++ tools need an editor restart. Source: [Unreal MCP in Unreal Editor, UE 5.9](https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor)
- Toolsets named in that page: EditorToolset (EditorAppToolset, ObjectToolset, MaterialInstanceToolset), GASToolsets (experimental), AgentSkillToolset, runtime-callable toolsets for NavMesh, Scene Capture, Console, Widget Finder, Perf (CSV and GPU profiler, stats) and Input; editor subsystems such as LevelSequenceEditorSubsystem, PCGEditorSubsystem and WidgetBlueprintEditorSubsystem can act as toolsets. Custom toolsets: C++ (`UToolsetDefinition`, `UFUNCTION(meta=(AICallable))`, `UToolsetRegistry::RegisterToolsetClass`) or Python (`unreal.ToolsetDefinition`, registered from `init_unreal.py`); refresh with `ModelContextProtocol.RefreshTools`. Source: [Unreal MCP in Unreal Editor, UE 5.9](https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor)
- The 5.9 release notes contain a fix "AnimBlueprintToolset: Refused a singleton anim node written into the wrong kind of graph", which confirms the toolset writes anim nodes into ABP graphs. Source: [UE 5.9 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes)
- 5.9 also lists experimental Production Toolsets (source control, World Partition, Game Features, Input, Navigation, MetaSounds and more), Performance Toolsets, Unreal Insights MCP, and expanded Python APIs; agents can view viewport screenshots and build levels. Source: [UE 5.9 release notes](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes); [UE 5.9 is now available](https://www.unrealengine.com/news/unreal-engine-5-9-is-now-available)
- The Python API documents `IKRetargeter` (page seen in search, not read) and `RetargetComponent`. Source: [Python API IKRetargeter](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/IKRetargeter.html); [Python API RetargetComponent](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/RetargetComponent)

### Inferences
- Can be automated without a human (likely): creating levels and placing dancer actors on marks; building ABPs with the AnimBlueprintToolset (scope to verify); compiling C++ via Live Coding (existing UFUNCTIONs only); running automation tests; taking Scene Capture or viewport screenshots to check poses; profiling with Perf and Insights toolsets.
- Needs Python editor scripting (and possibly a small custom Python toolset): creating IK Rigs (chains, goals, solvers) and IK Retargeters (chain mapping, retarget poses, op stack) through the IK Rig and Retargeter controller APIs [unverified names: `IKRigController`, `IKRetargeterController`, available since 5.2], importing the proxy skeleton, configuring Live Link presets.
- Needs C++: the Live Link source (or custom receiver), the pose-history and extrapolation AnimNode, any root or "pose only" node, and runtime-callable tools if we want an agent to drive tests in a cooked build.
- A good verification loop: a pose-test map with recorded tracker frames replayed through the same Live Link source, Scene Capture screenshots per pose, and an automation test comparing bone directions against expected values.

### Gaps
- No list of AnimBlueprintToolset functions, no confirmation of an IK Rig or Retargeter toolset, and no SceneCaptureToolset details beyond its name.

---

## 11. Recommended architecture and 2 alternatives

### Takeaway
Recommended: tracker process -> shared memory or localhost UDP -> in-process C++ Live Link source (one subject per guest, body-model proxy skeleton, contact and confidence curves, pose-only root handling and mirroring done in the source) -> hidden proxy mesh per guest -> Retarget Pose From Mesh per dancer with a per-character IK Retargeter op stack (Pelvis Motion with floor constraint, FK chains, Run IK Rig with Floor Constraint and Speed Plant from contact curves, light Filter Bones) -> optional Control Rig foot lock -> Dead Blending on guest lost or found. Alternatives: a fully custom receiver and AnimNode (lowest latency, most code), or an off-the-shelf vendor Live Link path through Live Link Hub (fastest to prototype, least control).

### Cited Findings
- Building blocks and their status are cited in sections 1 to 10: custom Live Link sources ([Live Link Plugin Development](https://dev.epicgames.com/documentation/unreal-engine/live-link-plugin-development-in-unreal-engine)), evaluation modes ([Live Link in UE](https://dev.epicgames.com/documentation/unreal-engine/live-link-in-unreal-engine?lang=en-US)), runtime retargeting ([Runtime IK Retargeting](https://dev.epicgames.com/documentation/en-us/unreal-engine/runtime-ik-retargeting-in-unreal-engine)), op stack ([Retargeting Operation Stack](https://dev.epicgames.com/documentation/unreal-engine/retargeting-operation-stack-in-unreal-engine-5-8)), Full Body IK ([FBIK](https://dev.epicgames.com/documentation/unreal-engine/control-rig-full-body-ik-in-unreal-engine)), Live Link Hub Production-Ready in 5.8 ([UE 5.8 news](https://www.unrealengine.com/en-US/news/unreal-engine-5-8-is-now-available)), UAF not recommended yet ([UAF forum](https://forums.unrealengine.com/t/general-questions-on-uaf/2729521)).

### Inferences

Recommended architecture (A): "Live Link source + proxy + retarget"
1. Tracker (separate process, chosen by the tracking researchers) outputs per guest slot: body-model joint rotations (preferred) or keypoints, pelvis height, foot contact, per-joint confidence, timestamp; already filtered and with occlusion prediction.
2. Transport: Windows shared memory ring buffer (same PC) or localhost UDP.
3. In UE, a C++ plugin with an `ILiveLinkSource` created via `ILiveLinkClient::AddSource` at game start (no preset, no message bus). A receive thread converts axes and handedness, applies pose-only root handling and optional mirroring, keypoint-to-rotation solving if needed, and pushes frames for `Guest0..4` (plus optional `GuestN_Mirrored` and delayed variants) with curves.
4. Per guest: one hidden proxy SkeletalMeshComponent with the tracker's skeleton, ABP = Live Link Pose -> output; Always Tick Pose and Refresh Bones.
5. Per dancer: ABP = Retarget Pose From Mesh (source = guest proxy, retargeter per character) -> Control Rig (foot lock, pelvis adjust, ground) -> Dead Blending slot for lost or found -> output. Live Link in Engine Time mode with a small offset; tune versus Latest.
6. Characters: Manny and Quinn first; MetaHumans with card hair, static face.
7. Trade-offs: keeps Epic tooling (Live Link debugger, Take Recorder for capturing test takes, presets in editor), little custom anim code, every character type supported by assets. Risks: Live Link buffering adds a frame or so; Shipping-build behaviour must be tested day one; retargeter IK cost per dancer.

Alternative B: "Direct receiver + custom AnimNode"
- Same tracker and transport, but a C++ subsystem holds a lock-free latest-pose and history buffer per guest; a custom `FAnimNode` (or AnimInstance proxy) on each proxy or directly on each dancer reads it in `Evaluate_AnyThread`, extrapolates to render time, and applies per-dancer delay. Retargeting still via Retarget Pose From Mesh from the proxy, or a hand-written mapping if the proxy skeleton equals the character skeleton.
- Pros: lowest and most controllable latency, works in any build configuration, crew delay and prediction are natural. Cons: more C++ to write and maintain, no Live Link tooling, own debug views needed.

Alternative C: "Vendor Live Link and Live Link Hub"
- Use a commercial markerless tracker that already ships a Live Link plugin or Live Link Hub source (tracker researchers to name candidates); its subject drives the vendor's skeleton; retarget with an IK Retargeter or the Mocap Manager Retarget Tuner and RetargetComponent.
- Pros: fastest path to a working demo, Live Link Hub is Production-Ready since 5.8, vendor handles multi-person subjects. Cons: extra process hop and possible message-bus latency, the vendor decides filtering and skeleton (feet and contact data may be missing), packaged and Shipping support depends on the vendor plugin (forum reports of editor-only Live Link sources), and licence cost per seat or per venue.

Suggested head-to-head: implement A first (it reuses most of B's pieces), keep B's custom AnimNode ready as a drop-in if Live Link's buffering or Shipping behaviour disappoints, and use C as the baseline any custom pipeline must beat.

### Gaps
- No measured end-to-end latency for any of the three; this is the first thing to measure (LED or flash on camera, high-speed phone video of screen).
- Not verified: Live Link custom source in Shipping, AnimBlueprintToolset scope, per-dancer retarget cost, MetaHuman cost on a 5090 with Lumen and RT.
- Search budget ran out before checking community repos and SMPL converters; a follow-up search session is advised for those.
