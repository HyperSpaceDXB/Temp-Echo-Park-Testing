# GEM-X Body Pose output | Job 0011

[Raw frame](gemx_raw_frame.json) contains c1_solo.mp4 frame 0, one detected dancer. This is the complete in-memory `PosePrediction` from the same `body` predictor as `pose-image`, including the neural head and mesh, before harness conversion. No temporal processing. The wrapper records `clip`, zero-based `frame`, `variant`, integer `tracks` and corresponding rectangle corners `bbox_xyxy` in source pixels. `batches` contains one entry per forward pass in that order. Each entry has `crops` (B rows of center x, center y, side length in pixels) and `prediction`. Every tensor stores `shape`, torch `dtype` and nested `values`. B is 1 here.

## Fields under prediction

| Name | Shape | Meaning |
|---|---|---|
| task, pose_release_id | strings | body, gem-pose-body-s240000-v1 |
| parameters.global_orient | B x 1 x 3 x 3 | Hips rotation into camera axes relative to the SOMA reference. |
| parameters.body_pose | B x 76 x 3 x 3 | Parent-local rotations in the order below, starting with Spine1. Joint j uses row j-1. |
| parameters.identity_coeffs | B x 128 | SOMA shape coefficients in the native PCA basis. Estimated again on every image. |
| parameters.scale_params | B x 57 | Dimensionless fixed global 1 followed by 56 learned local scale ratios. The adapter appends four ones for LeftFoot, RightFoot, LeftToeBase and RightToeBase. |
| camera_translation | B x 3 | Full camera XYZ of Hips in metres. Already included in both geometry arrays. |
| joints_camera | B x 77 x 3 | Public joints in metres, optical centre as origin, X right, Y down, Z away. |
| vertices_camera | B x 18056 x 3 | Posed MID mesh vertices in the same space. |
| faces | B x 36108 x 3 | Zero-based triangle vertex indices. |
| intrinsics | B x 3 x 3 | Pinhole K in pixels. Default fx = fy = max(W,H), principal point (W/2,H/2), zero skew. For this frame 1920 and (960,540). |
| keypoints_2d | B x 77 x 2 | Projected joints in original pixels, top left origin. u = fx X/Z + cx and v = fy Y/Z + cy. |
| keypoints_crop | B x 77 x 2 | Subtract crop centre from those pixels and divide by square side. Edges at +/-0.5. |
| projection_valid | B x 77 | Finite projection and depth above 0.05 m. Does not test occlusion or image bounds. Invalid pixels are NaN upstream and omitted by the adapter. |
| right_hand | null | Side flag unused for body. |
| head.parameters | same four fields as parameters | Same final tensors. The head converts internal 6D rotations to 3 x 3 matrices. |
| head.pred_cam | B x 3 | Crop camera [s,tx,ty] with final s clamped to at least 0.25. For crop [a,b,d], q = sd + 1e-9. Translation is [tx + 2(a-cx)/q, ty + 2(b-cy)/q, 2fx/q]. |
| head.auxiliary.body_pose, global_orient, identity_coeffs, scale_params | 6B x 76 x 3 x 3, 6B x 1 x 3 x 3, 6B x 128, 6B x 57 | Same parameters stacked by decoder layer, six successive batches for auxiliary supervision. |
| head.auxiliary.cam | 6B x 3 | Per-layer crop cameras before the final scale clamp. |
| head.token | B x 1024 | Final decoder body query feature. |
| head.joint_tokens | null | No separate per-joint tokens. |

## Rig and reference

The [GEM adapter](https://github.com/NVlabs/GEM-X/blob/4aef1452e5df171deff4f293c08e643eb450981e/gem/common/soma/body.py) uses py-soma-x 0.3.3, metre output and the historical T-pose orientation reference `SOMALayer.get_reference_pose(version="0.2.0")`. This selects `t_pose_world__v0.2.0` in `models/soma/SOMA_neutral.npz`. Its 78 orientation matrices include an identity virtual Root at index 0. The numbered output below omits Root. The source rig in `SOMA_template_rig.usda` uses centimetres, +Y up, +Z forward. Its bind and rest transforms plus the neutral shape data, predicted identity and scales determine the posed skeleton's bone lengths. The history entry stores rotations only. Keep GEM's `legacy_pose021` T-pose twist convention, reposing to bind pose, and `correctives_model.pt` for the mesh. The 32 procedural twists in the 110-joint template are internal.

Matrices are right-handed, stored by row, acting on column vectors. SOMA converts relative R to absolute local rotation as `O_parent.T @ R @ O_joint` for reference world orientations O. The predictor takes the matrix to axis-angle and back through SOMA. Preserve the reference when retargeting. The returned geometry is already in camera axes. Only subtract joint 0 to get the harness's pelvis-relative metres.

Harness mapping uses Hips, Neck1, Head, then Arm, ForeArm, Hand, Leg, Shin, Foot and ToeEnd per side for shoulder, elbow, wrist, hip, knee, ankle and big toe. Shoulder in SOMA starts the clavicle. ToeEnd is a generic tip proxy. ToeBase is the ball, Foot the ankle. There is no separate hallux, heel, ground contact or joint confidence. Harness confidence 1 is a placeholder.

## Public order and parents

Zero-based indices. Parent -1 denotes the omitted virtual Root. Cross-checked the NPZ reference parent IDs against the USDA paths and the public list in `SOMA_procedural_transforms.json`.

| Index | Joint | Parent index |
|---:|---|---:|
| 0 | Hips | -1 |
| 1 | Spine1 | 0 |
| 2 | Spine2 | 1 |
| 3 | Chest | 2 |
| 4 | Neck1 | 3 |
| 5 | Neck2 | 4 |
| 6 | Head | 5 |
| 7 | HeadEnd | 6 |
| 8 | Jaw | 6 |
| 9 | LeftEye | 6 |
| 10 | RightEye | 6 |
| 11 | LeftShoulder | 3 |
| 12 | LeftArm | 11 |
| 13 | LeftForeArm | 12 |
| 14 | LeftHand | 13 |
| 15 | LeftHandThumb1 | 14 |
| 16 | LeftHandThumb2 | 15 |
| 17 | LeftHandThumb3 | 16 |
| 18 | LeftHandThumbEnd | 17 |
| 19 | LeftHandIndex1 | 14 |
| 20 | LeftHandIndex2 | 19 |
| 21 | LeftHandIndex3 | 20 |
| 22 | LeftHandIndex4 | 21 |
| 23 | LeftHandIndexEnd | 22 |
| 24 | LeftHandMiddle1 | 14 |
| 25 | LeftHandMiddle2 | 24 |
| 26 | LeftHandMiddle3 | 25 |
| 27 | LeftHandMiddle4 | 26 |
| 28 | LeftHandMiddleEnd | 27 |
| 29 | LeftHandRing1 | 14 |
| 30 | LeftHandRing2 | 29 |
| 31 | LeftHandRing3 | 30 |
| 32 | LeftHandRing4 | 31 |
| 33 | LeftHandRingEnd | 32 |
| 34 | LeftHandPinky1 | 14 |
| 35 | LeftHandPinky2 | 34 |
| 36 | LeftHandPinky3 | 35 |
| 37 | LeftHandPinky4 | 36 |
| 38 | LeftHandPinkyEnd | 37 |
| 39 | RightShoulder | 3 |
| 40 | RightArm | 39 |
| 41 | RightForeArm | 40 |
| 42 | RightHand | 41 |
| 43 | RightHandThumb1 | 42 |
| 44 | RightHandThumb2 | 43 |
| 45 | RightHandThumb3 | 44 |
| 46 | RightHandThumbEnd | 45 |
| 47 | RightHandIndex1 | 42 |
| 48 | RightHandIndex2 | 47 |
| 49 | RightHandIndex3 | 48 |
| 50 | RightHandIndex4 | 49 |
| 51 | RightHandIndexEnd | 50 |
| 52 | RightHandMiddle1 | 42 |
| 53 | RightHandMiddle2 | 52 |
| 54 | RightHandMiddle3 | 53 |
| 55 | RightHandMiddle4 | 54 |
| 56 | RightHandMiddleEnd | 55 |
| 57 | RightHandRing1 | 42 |
| 58 | RightHandRing2 | 57 |
| 59 | RightHandRing3 | 58 |
| 60 | RightHandRing4 | 59 |
| 61 | RightHandRingEnd | 60 |
| 62 | RightHandPinky1 | 42 |
| 63 | RightHandPinky2 | 62 |
| 64 | RightHandPinky3 | 63 |
| 65 | RightHandPinky4 | 64 |
| 66 | RightHandPinkyEnd | 65 |
| 67 | LeftLeg | 0 |
| 68 | LeftShin | 67 |
| 69 | LeftFoot | 68 |
| 70 | LeftToeBase | 69 |
| 71 | LeftToeEnd | 70 |
| 72 | RightLeg | 0 |
| 73 | RightShin | 72 |
| 74 | RightFoot | 73 |
| 75 | RightToeBase | 74 |
| 76 | RightToeEnd | 75 |
