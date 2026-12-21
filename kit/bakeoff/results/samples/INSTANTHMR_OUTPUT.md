# InstantHMR output for Unreal

Source revision `6b187eada5cf1deac6a2eaa1a85edcad7bfba660`. [instanthmr_raw_frame.json](instanthmr_raw_frame.json) captures medium with fit 2 on CUDA, `c1_solo.mp4` frame 0, track 1. It contains every field of an upstream `HMRPrediction` and both computed camera-space properties. Each field has a `shape`, a `dtype`, and numeric `values`. The top-level metadata identifies the source clip, zero-based frame, harness track, variant, fit mode, and active execution providers.

## Per-person fields

| Field | Shape | Meaning and units |
|---|---:|---|
| `bbox` | 4 | RF-DETR's tight full-frame rectangle `[x1,y1,x2,y2]` in pixels, origin top left. |
| `confidence` | scalar | RF-DETR person detection score in [0,1]. |
| `joints_2d` | 70 × 2 | Image landmarks `[x,y]` in full-frame pixels, origin top left, ordering below. The fit graph exports fused network keypoints. |
| `joints_3d_local` | 70 × 3 | Body-centred MHR70 landmarks in metres, x right, y down, z forward. The origin is the MHR body origin. |
| `cam_trans` | 3 | Body-to-camera translation `[x,y,z]` in metres on the same axes. |
| `mhr_params` | 204 | MHR model parameters, channel layout below. |
| `shape_params` | 45 | Dimensionless identity blend-shape weights, in the body graph's blend-shape basis order. |
| `focal_length` | scalar | Pixels. With these weights and no supplied calibration, 1.05 × image diagonal. |
| `image_shape` | 2 | Frame `[height,width]` in pixels. The principal point used by the fit is `(width/2,height/2)`. |
| `vertices_local` | 18,439 × 3 | Body-centred posed mesh in metres and camera axes, MHR vertex order. |
| `joints_3d_cam` | 70 × 3 | `joints_3d_local + cam_trans`, with the optical centre as origin. |
| `vertices_cam` | 18,439 × 3 | `vertices_local + cam_trans`, with the optical centre as origin. |

`confidence` is a single value for the box. No exported field carries per-landmark confidence, foot contact, or an identity across frames. The fit weights its internal 2D targets with uncertainty computed from logits. The export keeps the fitted pose and the 2D coordinates. The 36,874 mesh triangles are a static `[36874,3]` array of zero-based vertex indices. `hmr.faces` reads them from the body graph's `mesh_faces` metadata as little-endian int32.

The raw ONNX fit graph adds a leading dimension of one to `mhr_params`, `shape_params`, `cam_trans`, and `joints_2d`. The body graph consumes the pose and shape with a leading person/batch dimension and emits `joints_3d` and `vertices`, exposed as the two `*_local` fields. All six ONNX outputs are float32. In the separate fit-0 graph, ONNX `joints_2d` is normalized in the crop and the Python API converts it to pixels. The One Euro pose filter changes MHR channels 3 through 67 before body evaluation and leaves the 2D network landmarks as emitted.

## MHR pose channels and forward kinematics

The slices below are zero-based and half-open.

| Slice | Meaning |
|---|---|
| `[0:3]` | Native rig root translation channels, in centimetres. The continuous head emits zero here and estimates placement in `cam_trans`. |
| `[3:6]` | Root Euler `[rx,ry,rz]` in radians. Extrinsic XYZ, with column-vector rotation `Rz @ Ry @ Rx` in the MHR rig axes. |
| `[6:130]` | Local angular controls in radians, including rigid hinges, shared controls, flexible rotation channels and fingers. The scalar layout follows MHR's parameter transform. |
| `[130:136]` | Flexible size translation controls for spine length, neck length, shoulder width, arm length, hip width and leg length. The parameter transform maps them to native per-joint translations in centimetres. |
| `[136:204]` | 68 native MHR scale controls after the head expands its 28 PCA coefficients. The rig maps these into joint channels. The joint log-scale produced by the transform is base 2. |

`training/train.py` decodes the head's internal 6D root representation to Euler angles before it emits the 204-vector. The two mesh fields in this sample each hold the full 18,439 vertices used by the desktop body graph.

`instanthmr/inference.py` calls `self.body.run` inside `InstantHMR.predict` after the optional pose filter. `training/mhr_body.py` is the Python source for the body graph. `MHRBody.skeleton` calculates `mhr_params @ parameter_transform.T` and reshapes the result to `[B,127,7]`. Each row carries centimetre offsets XYZ, Euler radians XYZ, and log2 scale. It adds the rig's rest offset, computes `q_local = joint_prerotation * euler_xyz_to_quat(angles)` in XYZW order, and applies `exp(log(2) * log_scale)`. The parent-chain compositions produce `[B,127,8]` global states `[tx,ty,tz,qx,qy,qz,qw,scale]`.

The full body graph skins the mesh, folds joints and selected vertices into the 70 landmarks, and converts MHR rig coordinates from x right, y up, z backward in centimetres by multiplying XYZ by `[0.01,-0.01,-0.01]`. The fit graph also performs internal FK in `training/kinematic_fit.py` to optimize pose against its 2D targets.

The published graphs and Python API return model channels and points. To obtain a local XYZW quaternion for every joint, expose `q` before the parent-chain compositions in `MHRBody.skeleton` and export it from the body graph, or compute it externally with that graph's parameter transform and pre-rotations. The local quaternion basis at that point is the MHR rig basis. Unreal retargeting also needs the joint hierarchy and rig bind orientations. The 70 landmark rows have no corresponding rotation rows.

## Landmark order

Both 2D and 3D use `JOINT_NAMES` in `instanthmr/skeleton.py`. Left and right refer to the person's own sides. The foot rows contain ankles, big and small toe tips, and heels on each side. The rig has foot, talocrural, subtalar, transversetarsal and ball bones on each side. The 70 landmarks combine rig positions and mesh vertices. The common bake-off output uses the average of the two hip points as the 3D origin because MHR70 has no pelvis row.

The common `poses.jsonl` uses 17 landmarks from this order and records `1.0` as the harness-required 2D confidence placeholder. It converts the raw box to `[x,y,width,height]` and adds the shared harness's nearest-box track ID.

```text
 0 nose
 1 left_eye
 2 right_eye
 3 left_ear
 4 right_ear
 5 left_shoulder
 6 right_shoulder
 7 left_elbow
 8 right_elbow
 9 left_hip
10 right_hip
11 left_knee
12 right_knee
13 left_ankle
14 right_ankle
15 left_big_toe_tip
16 left_small_toe_tip
17 left_heel
18 right_big_toe_tip
19 right_small_toe_tip
20 right_heel
21 right_thumb_tip
22 right_thumb_first_joint
23 right_thumb_second_joint
24 right_thumb_third_joint
25 right_index_tip
26 right_index_first_joint
27 right_index_second_joint
28 right_index_third_joint
29 right_middle_tip
30 right_middle_first_joint
31 right_middle_second_joint
32 right_middle_third_joint
33 right_ring_tip
34 right_ring_first_joint
35 right_ring_second_joint
36 right_ring_third_joint
37 right_pinky_tip
38 right_pinky_first_joint
39 right_pinky_second_joint
40 right_pinky_third_joint
41 right_wrist
42 left_thumb_tip
43 left_thumb_first_joint
44 left_thumb_second_joint
45 left_thumb_third_joint
46 left_index_tip
47 left_index_first_joint
48 left_index_second_joint
49 left_index_third_joint
50 left_middle_tip
51 left_middle_first_joint
52 left_middle_second_joint
53 left_middle_third_joint
54 left_ring_tip
55 left_ring_first_joint
56 left_ring_second_joint
57 left_ring_third_joint
58 left_pinky_tip
59 left_pinky_first_joint
60 left_pinky_second_joint
61 left_pinky_third_joint
62 left_wrist
63 left_olecranon
64 right_olecranon
65 left_cubital_fossa
66 right_cubital_fossa
67 left_acromion
68 right_acromion
69 neck
```

## Rig joint and parameter order

The MHR v1.2.2 public common rig supplies the ordered names and parent indices below. Its first 204 transform columns, all 127 joint offsets and all 127 pre-rotations exactly match the constants embedded in the shipped body ONNX. The sample does not contain the internal rig joint states. [MHR v1.2.2 common rig](https://github.com/facebookresearch/MHR/releases/tag/v1.2.2)

<details>
<summary>127 MHR rig joints in row order</summary>

```text
row parent name
  0     -1 body_world
  1      0 root
  2      1 l_upleg
  3      2 l_lowleg
  4      3 l_foot
  5      4 l_talocrural
  6      5 l_subtalar
  7      6 l_transversetarsal
  8      7 l_ball
  9      3 l_lowleg_twist1_proc
 10      3 l_lowleg_twist2_proc
 11      3 l_lowleg_twist3_proc
 12      3 l_lowleg_twist4_proc
 13      2 l_upleg_twist0_proc
 14      2 l_upleg_twist1_proc
 15      2 l_upleg_twist2_proc
 16      2 l_upleg_twist3_proc
 17      2 l_upleg_twist4_proc
 18      1 r_upleg
 19     18 r_lowleg
 20     19 r_foot
 21     20 r_talocrural
 22     21 r_subtalar
 23     22 r_transversetarsal
 24     23 r_ball
 25     19 r_lowleg_twist1_proc
 26     19 r_lowleg_twist2_proc
 27     19 r_lowleg_twist3_proc
 28     19 r_lowleg_twist4_proc
 29     18 r_upleg_twist0_proc
 30     18 r_upleg_twist1_proc
 31     18 r_upleg_twist2_proc
 32     18 r_upleg_twist3_proc
 33     18 r_upleg_twist4_proc
 34      1 c_spine0
 35     34 c_spine1
 36     35 c_spine2
 37     36 c_spine3
 38     37 r_clavicle
 39     38 r_uparm
 40     39 r_lowarm
 41     40 r_wrist_twist
 42     41 r_wrist
 43     42 r_pinky0
 44     43 r_pinky1
 45     44 r_pinky2
 46     45 r_pinky3
 47     46 r_pinky_null
 48     42 r_ring1
 49     48 r_ring2
 50     49 r_ring3
 51     50 r_ring_null
 52     42 r_middle1
 53     52 r_middle2
 54     53 r_middle3
 55     54 r_middle_null
 56     42 r_index1
 57     56 r_index2
 58     57 r_index3
 59     58 r_index_null
 60     42 r_thumb0
 61     60 r_thumb1
 62     61 r_thumb2
 63     62 r_thumb3
 64     63 r_thumb_null
 65     40 r_lowarm_twist1_proc
 66     40 r_lowarm_twist2_proc
 67     40 r_lowarm_twist3_proc
 68     40 r_lowarm_twist4_proc
 69     39 r_uparm_twist0_proc
 70     39 r_uparm_twist1_proc
 71     39 r_uparm_twist2_proc
 72     39 r_uparm_twist3_proc
 73     39 r_uparm_twist4_proc
 74     37 l_clavicle
 75     74 l_uparm
 76     75 l_lowarm
 77     76 l_wrist_twist
 78     77 l_wrist
 79     78 l_pinky0
 80     79 l_pinky1
 81     80 l_pinky2
 82     81 l_pinky3
 83     82 l_pinky_null
 84     78 l_ring1
 85     84 l_ring2
 86     85 l_ring3
 87     86 l_ring_null
 88     78 l_middle1
 89     88 l_middle2
 90     89 l_middle3
 91     90 l_middle_null
 92     78 l_index1
 93     92 l_index2
 94     93 l_index3
 95     94 l_index_null
 96     78 l_thumb0
 97     96 l_thumb1
 98     97 l_thumb2
 99     98 l_thumb3
100     99 l_thumb_null
101     76 l_lowarm_twist1_proc
102     76 l_lowarm_twist2_proc
103     76 l_lowarm_twist3_proc
104     76 l_lowarm_twist4_proc
105     75 l_uparm_twist0_proc
106     75 l_uparm_twist1_proc
107     75 l_uparm_twist2_proc
108     75 l_uparm_twist3_proc
109     75 l_uparm_twist4_proc
110     37 c_neck
111    110 c_neck_twist1_proc
112    110 c_neck_twist0_proc
113    110 c_head
114    113 c_jaw
115    114 c_teeth
116    114 c_jaw_null
117    114 c_tongue0
118    117 c_tongue1
119    118 c_tongue2
120    119 c_tongue3
121    120 c_tongue4
122    113 r_eye
123    122 r_eye_null
124    113 l_eye
125    124 l_eye_null
126    113 c_head_null

```

</details>

<details>
<summary>204 model channels in array order</summary>

```text
  0 root_tx
  1 root_ty
  2 root_tz
  3 root_rx
  4 root_ry
  5 root_rz
  6 spine0_rx_flexible
  7 spine_twist0
  8 spine0_ry_flexible
  9 spine_lean0
 10 spine0_rz_flexible
 11 spine_bend0
 12 spine1_rx_flexible
 13 spine_twist1
 14 spine1_ry_flexible
 15 spine_lean1
 16 spine1_rz_flexible
 17 spine_bend1
 18 spine2_rx_flexible
 19 spine2_ry_flexible
 20 spine2_rz_flexible
 21 spine3_rx_flexible
 22 spine3_ry_flexible
 23 spine3_rz_flexible
 24 neck_twist
 25 neck_lean
 26 neck_bend
 27 head_twist
 28 head_lean
 29 head_bend
 30 r_clavicle_rx
 31 r_clavicle_ry
 32 r_clavicle_rz
 33 r_uparm_twist
 34 r_uparm_ry
 35 r_uparm_rz
 36 r_elbow_bend
 37 r_lowarm_twist
 38 r_wrist_ry
 39 r_wrist_rz
 40 l_clavicle_rx
 41 l_clavicle_ry
 42 l_clavicle_rz
 43 l_uparm_twist
 44 l_uparm_ry
 45 l_uparm_rz
 46 l_elbow_bend
 47 l_lowarm_twist
 48 l_wrist_ry
 49 l_wrist_rz
 50 r_upleg_twist
 51 r_upleg_ry
 52 r_upleg_rz
 53 r_knee_bend
 54 r_lowleg_twist
 55 r_foot_bend
 56 r_foot_lean0
 57 r_foot_lean1
 58 r_ball_bend
 59 l_upleg_twist
 60 l_upleg_ry
 61 l_upleg_rz
 62 l_knee_bend
 63 l_lowleg_twist
 64 l_foot_bend
 65 l_foot_lean0
 66 l_foot_lean1
 67 l_ball_bend
 68 r_thumb0_ry
 69 r_thumb0_rz
 70 r_thumb1_rx
 71 r_thumb1_ry
 72 r_thumb1_rz
 73 r_thumb2_rz
 74 r_thumb3_rz
 75 r_index1_ry
 76 r_ring1_ry
 77 r_pinky1_ry
 78 r_middle1_ry
 79 r_index1_rz
 80 r_index2_rz
 81 r_index3_rz
 82 r_middle1_rz
 83 r_middle2_rz
 84 r_middle3_rz
 85 r_ring1_rz
 86 r_ring2_rz
 87 r_ring3_rz
 88 r_pinky1_rz
 89 r_pinky2_rz
 90 r_pinky3_rz
 91 r_index1_rx
 92 r_ring1_rx
 93 r_pinky1_rx
 94 r_middle1_rx
 95 l_thumb0_ry
 96 l_thumb0_rz
 97 l_thumb1_rx
 98 l_thumb1_ry
 99 l_thumb1_rz
100 l_thumb2_rz
101 l_thumb3_rz
102 l_index1_ry
103 l_ring1_ry
104 l_pinky1_ry
105 l_middle1_ry
106 l_index1_rz
107 l_index2_rz
108 l_index3_rz
109 l_middle1_rz
110 l_middle2_rz
111 l_middle3_rz
112 l_ring1_rz
113 l_ring2_rz
114 l_ring3_rz
115 l_pinky1_rz
116 l_pinky2_rz
117 l_pinky3_rz
118 l_index1_rx
119 l_ring1_rx
120 l_pinky1_rx
121 l_middle1_rx
122 l_foot_ry_flexible
123 l_subtalar_rz_flexible
124 l_talocrural_rx_flexible
125 l_ball_rx_flexible
126 r_foot_ry_flexible
127 r_subtalar_rz_flexible
128 r_talocrural_rx_flexible
129 r_ball_rx_flexible
130 spine_length_flexible
131 neck_length_flexible
132 shoulder_width_flexible
133 arm_length_flexible
134 hip_width_flexible
135 leg_length_flexible
136 scale_eye_width
137 scale_eye_height
138 scale_eye_depth
139 scale_spine_length
140 scale_neck_length
141 scale_shoulder_width
142 scale_uparms
143 scale_lowarms
144 scale_r_hands
145 scale_l_hands
146 scale_hip_width
147 scale_hip_height
148 scale_hip_depth
149 scale_uplegs
150 scale_lowlegs
151 scale_knee_knock
152 scale_ankle_height
153 scale_foot_length
154 scale_r_index1_length
155 scale_r_middle1_length
156 scale_r_ring1_length
157 scale_r_pinky1_length
158 scale_r_thumb1_length
159 scale_r_index1_offset
160 scale_r_middle1_offset
161 scale_r_ring1_offset
162 scale_r_pinky1_offset
163 scale_r_thumb1_offset
164 scale_r_index2_length
165 scale_r_middle2_length
166 scale_r_ring2_length
167 scale_r_pinky2_length
168 scale_r_thumb2_length
169 scale_r_index3_length
170 scale_r_middle3_length
171 scale_r_ring3_length
172 scale_r_pinky3_length
173 scale_r_thumb3_length
174 scale_r_index_null_tx
175 scale_r_middle_null_tx
176 scale_r_ring_null_tx
177 scale_r_pinky_null_tx
178 scale_r_thumb_null_tx
179 scale_l_index1_length
180 scale_l_middle1_length
181 scale_l_ring1_length
182 scale_l_pinky1_length
183 scale_l_thumb1_length
184 scale_l_index1_offset
185 scale_l_middle1_offset
186 scale_l_ring1_offset
187 scale_l_pinky1_offset
188 scale_l_thumb1_offset
189 scale_l_index2_length
190 scale_l_middle2_length
191 scale_l_ring2_length
192 scale_l_pinky2_length
193 scale_l_thumb2_length
194 scale_l_index3_length
195 scale_l_middle3_length
196 scale_l_ring3_length
197 scale_l_pinky3_length
198 scale_l_thumb3_length
199 scale_l_index_null_tx
200 scale_l_middle_null_tx
201 scale_l_ring_null_tx
202 scale_l_pinky_null_tx
203 scale_l_thumb_null_tx
```

</details>
