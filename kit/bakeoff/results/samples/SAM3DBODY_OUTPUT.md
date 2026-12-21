# SAM 3D Body raw frame

Job 0007. The JSON holds clip, zero-based frame, and people in detector order. This is c1_solo frame 0. The dancer is first. The second box covers the court artwork. Each person is the unfiltered dictionary from Fast SAM 3D Body process_one_image, with arrays converted to lists.

| Fields | Shape | Meaning |
|---|---|---|
| bbox, lhand_bbox, rhand_bbox | 4 each | Person and hand crops, pixel x1 y1 x2 y2 |
| focal_length, pred_cam_t | scalar, 3 | Estimated focal length in pixels and translation to camera space in metres |
| pred_keypoints_2d, pred_keypoints_3d | 70 x 2, 70 x 3 | MHR70 image pixels and local 3D metres in camera axes. Add pred_cam_t for camera position |
| pred_vertices, pred_joint_coords | 18439 x 3, 127 x 3 | Mesh vertices and rig joint positions in metres before camera translation |
| pred_global_rots | 127 x 3 x 3 | Global rig matrices. The full path updates joint positions after hand refinement without replacing these matrices. Treat them as pre-refinement in rig axes |
| global_rot | 3 | Root Euler XYZ angles in radians |
| body_pose_params, hand_pose_params | 133, 108 | MHR articulated body and hand controls |
| shape_params, scale_params, expr_params | 45, 28, 72 | Shape, scale and face coefficients. Face disabled |
| pred_pose_raw | 266 | Cleared to zero by the full path after hand refinement. Use the named parameters |
| mask | null | No segmentation input |

The common output uses the nose (0) for head, neck 69, shoulders 5/6, elbows 7/8, wrists 62/41, hips 9/10, knees 11/12 and ankles 13/14 (left/right). Big toe tips are 15/18, small toe tips 16/19 and heels 17/20. The shared format omits small toes. Pelvis is the hip midpoint. Subtract it from every 3D point for x right, y down, z away. Confidence 1 is a placeholder. No foot contact is predicted.

Source files in third_party/Fast-SAM-3D-Body/sam_3d_body are metadata/mhr70.py, sam_3d_body_estimator.py, models/heads/mhr_head.py and models/meta_arch/sam3d_body.py.
Captured during the pilot. A separate full run reproduced the dancer's pelvis-relative head position within 0.32 mm.
