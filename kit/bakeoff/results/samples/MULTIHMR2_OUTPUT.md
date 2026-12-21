# Multi-HMR 2.b output | Job 0006

[Raw frame](multihmr2_raw_frame.json) is frame 0 of c1_solo at 768 x 432 with CUDA FP16 autocast. This is the full decoder output including the mesh, plus model labels, tracker IDs and the internal 6D tensor. The frame has one dancer (ID 0) and two false detections on court artwork (IDs 1 and 2). Confidence is per detection. The three scores round to 0.996, 0.849 and 0.409.

## Reading a frame

The top-level K is the 3 x 3 camera matrix for the network image. The focal length in this frame is 577.57 pixels and the principal point is (384, 216). The frame also records clip, zero-based frame number, variant and input_hw in height, width order. `persons` is a set of parallel arrays, with N = num_person = 3 in this sample.

| Field in persons | Shape | Meaning |
|---|---|---|
| conf | N x 1 | Sigmoid score. The decoder retains scores above 0.4 then suppresses pelvis duplicates closer than 0.25 m. |
| shape | N x 11 | Sigmoid outputs. Only the first six feed this Anny configuration, in phenotype_labels order (gender, age, muscle, weight, height, proportions). Local changes are zero. |
| bone_poses, rest_bone_poses | each N x 163 x 4 x 4 | Posed and rest homogeneous transforms in the body model. The upper 3 x 3 is orientation. These are resolved bone frames after forward kinematics. |
| transl_pelvis | N x 3 | Root in camera metres. The matrix translation of bone 0 alone does not contain camera placement. |
| j3d, j2d | N x 163 x 3 and N x 163 x 2 | Camera-space bone origins in metres and projections in network pixels. |
| v3d | N x 19158 x 3 | Full vertex array in camera metres, including unattached vertices. |
| trackfeat, track_id | N x 4096 and N | Appearance features and causal FeatPelvisTracker IDs, starting at 0. IDs can survive gaps. Missing bodies receive no pose. |

For the camera-space origin of bone j, subtract the root translation column from its posed translation column and add transl_pelvis. The maximum difference from j3d in the sample is 0.00052 m or less. Project with K and divide by depth. The maximum difference from j2d is 0.26 network pixels. Axes are right, down and away. The harness subtracts the camera pelvis from every 3D point, removes center padding and scales projections to original pixels. The 1080p clips need no padding at either tested size. Boxes enclose the 19 projected points. Confidence 1 in kp2d is a harness placeholder. There is no joint confidence or foot contact.

## Rotations and joint order

The released decoder predicts a residual plus an initial 6D orientation per bone. The top-level `rot6d_before_mask_and_nms` captures that sum for the three thresholded queries, **before** suppression and sorting. For this frame use rows **[1, 0, 2]** to match output persons [0, 1, 2], checked by reconstructing the root rotation. This mapping is frame-specific.

Reshape each six-vector row-major to 3 x 2 (two interleaved columns). Normalize column 1, subtract its component from column 2 and normalize that result. Their cross product is column 3. This is RoMa special_gramschmidt. Anny 0.6.0 interprets the decoder's root_relative inputs as local bone deltas with Blender orientation. The decoder sets the 95 entries listed in identity_indices to identity before evaluating Anny. These include both feet, all toes, neck and head. They follow parent motion but lack independent rotation estimates. The optional upstream pickle export puts camera translation into bone 0 of a copy of the resolved poses. The raw JSON preserves the decoder fields separately.

The full zero-based joint order for both matrix arrays, both joint arrays and the 6D bone axis is `bone_labels` in the JSON. The mapping uses the start of each bone, with left and right belonging to the person.

| Common name | Anny bone | Index or left / right |
|---|---|---|
| pelvis | root | 0 |
| neck | neck01 | 100 |
| head | head | 103 |
| shoulder | upperarm01.L/R | 50 / 76 |
| elbow | lowerarm01.L/R | 52 / 78 |
| wrist | wrist.L/R | 54 / 80 |
| hip | upperleg01.L/R | 2 / 22 |
| knee | lowerleg01.L/R | 4 / 24 |
| ankle | foot.L/R | 6 / 26 |
| heel, big_toe | Anny COCO vertex regressor | no direct heel or tip pivot |

The rig has toe chains (7 to 20 and 27 to 40), including toe1-1 and toe1-2 for the great toe. The harness uses the supplied Anny `data/keypoints/coco.pth` weights on v3d for both heels and big toe tips. These four landmarks inherit the foot orientation limitation.

Source locations in `bakeoff/multihmr2` are `third_party/multi-hmr2/src/multihmr2/models/detr_root_relative/decoder.py`, `api.py` in the multihmr2 package, `.venv/Lib/site-packages/anny/keypoints.py` and `run.py`. See [setup](../../multihmr2/SETUP.md) to capture the sample again.
