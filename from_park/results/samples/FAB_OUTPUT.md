# FAB-L output for Unreal | Job 0003

[Raw frame](fab_raw_frame.json) is the first detection (dancer) in frame 0 of c1_solo.mp4, 1920 x 1080, RGB input. Recreate with sample.py. The local config is described in ../../fab/SETUP.md. This is one eager PyTorch prediction with crop maps and contact features enabled, without SMPL or any video filter. All fields returned by FABPredictor for the dancer are in `person`. `decoder` adds human rig data and diagnostics before FABPredictor drops them. It excludes network activations such as transformer tokens. `fk_local` and `fk_global` are recalculated from this frame's parameters with FAB's own FK. The stock TensorRT output list omits the human rotations and parameters.

## How to read the file

`clip`, `frame` (zero-based), `variant`, `resolution` [width,height] and `K` [3,3] identify the input. Arrays have shape, dtype and nested data in row order. A scalar has shape []. BF16 decoder values are widened to float32 for JSON. Indices are zero-based. Left and right belong to the person. Image coordinates are original pixels from the top left. Camera positions are metres, +X right, +Y down, +Z away. K has rows [fx,0,cx], [0,fy,cy], [0,0,1]. FAB uses the diagonal for both focal lengths and the image centre (2202.907 px, 960, 540 here). Its default camera head uses the image centre for crop offsets even if a different principal point is passed.

`order` contains the complete ordered names or IDs, so an importer need not infer indices. `mhr70` comes from fab/metadata/mhr70.py. `rig` and `parameters` are from the public MHR TorchScript model. They refer to different things. Rig positions, keypoints and pose parameters have different lengths and orders.

## person

| Field | Shape | Meaning |
|---|---|---|
| backend | string | torch here |
| box | 4 | Detector box [x1,y1,x2,y2] before crop padding, px |
| cam_t | 3 | Translation added to the camera-oriented rig in metres. This is not the hip midpoint |
| mesh_mhr | 18439 x 3 | MHR vertices in camera space, in mesh order |
| keypoints3d | 70 x 3 | Camera positions, order.mhr70. Includes cam_t |
| keypoints2d_projected | 70 x 2 | Projection of keypoints3d through K, px |
| keypoints2d | 70 x 2 | Independent dense-head estimates in px, used in the overlay |
| crop_affine | 2 x 3 | Original [x,y,1] to 512-square crop px. Multiply result by 0.5 to index the 256 map |
| parts_crop | 256 x 256 | uint8 [row,column] part IDs. order.part_labels gives 0 background and 1 to 14 body parts |
| dense_surface | 468 x 3 | Learned surface points, camera axes and metre scale with arbitrary shared origin. order.surface_ids gives SMPL template vertex indices, not indices into mesh_mhr |
| dense_surface2d | 468 x 2 | Same order, original px |
| joints_h36m14 | 14 x 3 | Dense evaluation skeleton, metres relative to the mean of rows 2 and 3 |
| joints2d_h36m14 | 14 x 2 | Same order, original px. order.j14 is right ankle, knee, hip, left hip, knee, ankle, right wrist, elbow, shoulder, left shoulder, elbow, wrist, neck, head. Regressor indices [3,2,1,4,5,6,16,15,14,11,12,13,8,10] |
| keypoint_visibility | 84 x 3 | Probabilities [visible,occluded,outside crop] in mhr70 then j14 order. Human annotation semantics, not 3D error bounds |
| keypoint_visibility_rendered | 84 x 3 | Same order and classes, geometric visibility classifier |
| contact | 16 | Sigmoid probabilities. First 8 static (planted), next 8 any touch including sliding. Each block runs left heel, left toe, right heel, right toe, left hand, right hand, left knee, right knee |
| contact_logits | 16 | Before sigmoid, same order |
| contact_feat | 512 | FP16 latent features, no physical units |
| contact_pts | 12 x 3 | Dense 3D contact inputs plus cam_t, camera axes in metres. Different estimator from keypoints3d |
| contact_vis | 12 x 3 | FP16 visibility probabilities for those points, class order as above |
| contact_uv | 12 x 2 | Point locations in original px. All three 12-row arrays use order.contact_point_indices into mhr70, [13,14,15,16,17,18,19,20,11,12,62,41] |
| g1_q | 29 | Unitree robot revolute angles, radians clamped to URDF limits, order.g1. Six per leg L then R, three waist, seven per arm L then R |
| g1_root | 3 x 3 | Robot root rotation in camera axes. Robot outputs do not describe human bone rotations |

## decoder and forward kinematics

| Field | Shape | Meaning |
|---|---|---|
| pred_raw | 519 | Pose head plus initial estimate. Slices [0,6) root 6D, [6,266) body continuous, [266,311) shape, [311,339) scale, [339,447) hands, [447,519) expression before suppression |
| pred_pose_raw | 266 | First 266 entries above. Root uses two 3-vectors, Gram-Schmidt to first two **columns**, cross product for third. Body uses 23 six-vectors, 58 [sin,cos] pairs, then 6 length controls |
| pred_pose_rotmat | null | Unused placeholder |
| global_rot | 3 | Intrinsic ZYX Euler in radians from the 6D root, in the order returned by rotmat_to_euler("ZYX"). FAB passes these three numbers unchanged into slots 3 to 5 of model_params, even though the rig names them root_rx, root_ry, root_rz. Prefer the evaluated joint transforms |
| body_pose | 133 | Decoded controls before hand insertion. Triple rotations use XYZ radians, Rz Ry Rx on column vectors, single angles atan2(sin,cos). Hand slots 62 to 115 and jaw 130 to 132 zeroed. Last three dropped by FK. Slots 124 to 129 are flexible lengths in rig parameters. Exact scatter indices in fab/models/modules/mhr_utils.py compact_cont_to_model_params_body |
| shape | 45 | Identity blend coefficients for mesh skinning, unitless |
| scale | 28 | Latent proportions. scale_mean + scale @ scale_comps yields the 68 rig controls, not 28 bone lengths |
| hand | 108 | Left 54 then right 54 continuous coefficients. replace_hands_in_pose applies basis and mean, then 6D and sin/cos conversion, 27 angles per hand scattered into the rig |
| face | 72 | Expression coefficients forced to zero |
| mhr_model_params | 204 | order.parameters. [0,3) translation (global_trans times 10, zero here), [3,6) root, [6,136) decoded body with hands inserted, [136,204) scale controls. These are rig inputs, not consecutive joint Euler triples |
| pred_joint_coords | 127 x 3 | Camera-oriented joint positions in metres **before** cam_t, order.rig |
| joint_global_rots | 127 x 3 x 3 | Global rotation matrices in original MHR axes, **before** the Y/Z flip. No camera translation. order.rig |
| fk_local, fk_global | 127 x 8 each | Rig transforms relative to parent and in rig space respectively. [tx,ty,tz] cm, unit quaternion [x,y,z,w], uniform scale factor. order.rig |
| pred_vertices | 18439 x 3 | Camera-oriented mesh in metres before cam_t |
| faces | 36874 x 3 | Triangles of zero-based indices into pred_vertices or mesh_mhr |
| pred_keypoints_3d | 70 x 3 | Camera-oriented MHR70 in metres before cam_t |
| pred_cam | 3 | Raw crop [s,tx,ty]. PerspectiveHead negates s and ty. For corrected s, b = padded crop side in px times s. Depth = 2 fx / b metres, xy = corrected offsets plus twice the crop centre offset from the image centre divided by b |
| pred_keypoints_2d_depth | 70 | Per-keypoint camera depth in metres after cam_t |
| focal_length | scalar | fx in pixels |
| hand_box | 2 x 4 | Left then right detected [centre x, centre y, width, height] as fractions of the 512 crop |
| hand_logits | 2 x 2 | Two unnormalized hand presence class scores each, left then right |
| g1_rot6d | 6 | Two vectors converted to robot root matrix columns by fab/retarget/g1.py rot6d_to_matrix |

The path is fab/models/heads/mhr_head.py MHRHead.decode, mhr_forward, _fast_mhr_forward_fp32, then mhr_fast.py SubsetMHR.skeleton and fk_eager.py EagerSkeleton. The latter multiplies by the parameter transform, adds rest offsets, pre-multiplies the XYZ rotation by each joint's pre-rotation, exponentiates log2 scale, then composes along the hierarchy. Do not add rest rotations twice. The global state is still in the rig frame. With D = diag(1,-1,-1), camera position = D times global cm / 100 + cam_t. For a rotation with both bases re-expressed, use D R Dᵀ. To transform a vector still in its original joint basis into camera axes, use D R. This is upstream of any Unreal axis, rest-pose or centimetre conversion.

Rig landmarks include body_world 0, root 1, left upper leg through ball 2 to 8, right 18 to 24, spine 34 to 37, right clavicle through wrist 38 to 42, left 74 to 78, neck 110 and head 113. Use order.rig for twists and fingers. The 70 visual landmarks are separate, including heel and toe tips.

## What run.cmd keeps

JSONL uses 19 points. Neck 69, shoulders 5/6, elbows 7/8, wrists 62/41, hips 9/10, knees 11/12, ankles 13/14, heels 17/20, big toe tips 15/18 (left/right). Small toe tips 16/19 exist only in raw data. Pelvis is the hip midpoint, including mean visibility. Subtract it from MHR positions. Head comes from the hip-relative J14 row 13 and its own 2D prediction. Confidence uses visible probability. Four foot probabilities are contact[0:4]. The harness does not serialize rotations. No future frames, video GRU, SMPL fit or world transform are involved.

