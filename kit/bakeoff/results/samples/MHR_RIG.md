# MHR rig findings

Job 0010, 21 December 2026. Source release [MHR v1.0.1](https://github.com/facebookresearch/MHR/releases/tag/v1.0.1), commit `4998cec385b1aaa07abdefba71bfba2f83c7db32`.

## Skeleton and index convention

The 127 indices below come from `mhr_model.pt` (`get_joint_names()` and `character_torch.skeleton.joint_parents`). `body_world` is the origin joint and `root` is the moving pelvis. Left and right labels refer to the model's own sides. [The JSON export](mhr_joints.json) uses zero-based indices and parent `-1` for the scene root. Its `rest_*` fields are world-space positions and orientations. Its `local_rest_*` fields are parent-space transforms. Positions use XYZ centimetres and rotations use unit quaternions in XYZW order. All rest scales are 1.

The seven FBXs have the same 127 joint names and the same named parent edges. The FBX node enumeration is identical across LODs and differs from the TorchScript indices. For example, ufbx lists `r_upleg` as the fourth bone, whereas TorchScript assigns it index 18. After matching by name, all FBX local translation offsets match exactly, and the largest differences are 0.00000717 cm in world position and 0.000000221 per world rotation matrix component. The FBX node transforms also match the skin-cluster bind matrices within 1.0e-13 cm and 2.4e-15 per orientation matrix component.

## Feet and rest pose

- Left main chain from the hip: `l_upleg` → `l_lowleg` → `l_foot` → `l_talocrural` → `l_subtalar` → `l_transversetarsal` → `l_ball`.
- Right main chain from the hip: `r_upleg` → `r_lowleg` → `r_foot` → `r_talocrural` → `r_subtalar` → `r_transversetarsal` → `r_ball`.
- The thigh has five direct twist children on each side, `l_upleg_twist0_proc` through `l_upleg_twist4_proc` and `r_upleg_twist0_proc` through `r_upleg_twist4_proc`. The shin has four direct twist children on each side, `l_lowleg_twist1_proc` through `l_lowleg_twist4_proc` and `r_lowleg_twist1_proc` through `r_lowleg_twist4_proc`. The full table spells out every name and parent.
- Each `*_ball` is a terminal toe-base / ball-of-foot joint at about `(±19.465, 2.082, 7.541)` cm. There is no heel joint, separate toe-end joint or per-toe joint. The `*_subtalar` pivot is inside the rearfoot at about `(±18.879, 3.997, -5.651)` cm. It is several centimetres forward of the back of the sole. Heel and toe-tip locations can exist as mesh landmarks.
- The `*_foot` origin and its `*_talocrural` child share the ankle location within 0.00006 cm in rest pose. The ankle is 7.389 cm above nominal floor `Y = 0`, or 7.447 cm above LOD1's lowest control point at `Y = -0.058584` cm. `compact_v6_1.model:59–79` maps the foot bend channel to `*_talocrural.rz`, and the ball bend channel to `*_ball.rz`.

The neutral rig is an **A-pose**, with each upper arm 47.78° below horizontal and each forearm 25.42° below horizontal and pointing forward. The FBX scene scale is 0.01 metres per unit, so both the FBX and the matching TorchScript coordinates are **centimetres**. The world basis is **right-handed** and **+Y up**. The released character faces **+Z**, with its anatomical left at **+X**. The eye-to-eye-tip vectors point toward +Z, the ball is at Z = +7.54 cm versus the ankle at Z = -6.19 cm, and the low sole spans Z ≈ -11.60 to +12.82 cm. The FBX global metadata separately reports ufbx's `right/up/front` as `+X/+Y/+Z`. The reader uses “front” for the backwards member of the scene basis. The character's heading is measured on the geometry in that basis. [ufbx coordinate-axis reference](https://ufbx.github.io/reference#ufbx_coordinate_axes)

These world positions come from TorchScript with all three inputs zero. The `c_head` row is a skeleton pivot. The top of the LOD1 mesh is at Y = 172.623 cm.

| Landmark | Joint | X (cm) | Y (cm) | Z (cm) |
| --- | --- | ---: | ---: | ---: |
| Pelvis | `root` | 0.000 | 92.399 | 0.000 |
| Head | `c_head` | 0.000 | 153.699 | 3.545 |
| Left wrist | `l_wrist` | 53.986 | 111.331 | 13.185 |
| Right wrist | `r_wrist` | -53.986 | 111.331 | 13.185 |
| Left ankle | `l_foot` | 18.000 | 7.389 | -6.188 |
| Right ankle | `r_foot` | -18.000 | 7.389 | -6.188 |

## Bone-local longitudinal axes

Transform the vector from the named joint to its next main-chain child by the inverse of the joint's world rest rotation. In all four limbs, **local +X is distal on the character's left, and local -X is distal on the character's right**. The forearm and shin align with X to numerical precision, and the upper arm and thigh have small measured offsets. The wrist twist joint is the forearm's direct child.

| Bone | Child | Left vector in bone-local XYZ (cm) | Right vector in bone-local XYZ (cm) |
| --- | --- | --- | --- |
| `*_uparm` | `*_lowarm` | (25.6801, -0.0463, 0.0003) | (-25.6801, 0.0463, -0.0003) |
| `*_lowarm` | `*_wrist_twist` | (27.0000, 0, 0) | (-27.0000, 0, 0) |
| `*_upleg` | `*_lowleg` | (41.9694, -0.7731, 0) | (-41.9694, 0.7731, 0) |
| `*_lowleg` | `*_foot` | (42.0583, 0, 0) | (-42.0583, 0, 0) |

## Model parameters and forward kinematics

The serialized transform has 889 rows (127 × 7) and 249 columns. The public accessors include 45 zero columns named `blend_0` through `blend_44` after the 204 usable model channels. The release's forward method supplies zeros for those extra columns, and the first 204 columns have 368 nonzero weights. Rebuilding those columns from `compact_v6_1.model` gives the same float32 matrix and order. Use the archived parameter order or the complete map below. The `[ParameterSets]` list order in the text file is for membership.

| Zero-based model indices | What the transform writes |
| --- | --- |
| 0–2 | Root XYZ translation, with weight 10. One input unit means 10 cm. |
| 3–129 | 127 rotation controls. Local Euler radians, including per-axis hinges and shared controls that fan out to several joints. |
| 130–135 | Six flexible size controls in the 136-entry pose block. They translate local joint offsets for spine length, neck length, shoulder width, arm length, hip width and leg length. |
| 136–203 | 68 skeleton scaling controls. 65 write local translation offsets. Indices 144 and 145 write uniform log2 scale at the right and left wrists. Index 151, `scale_knee_knock`, writes local Y Euler rotation at both shins. |

Each parameter column is weighted into local `[tx, ty, tz, rx, ry, rz, sc]`. A rotation triple is **extrinsic XYZ Euler**, so for column vectors the delta rotation is `Rz(rz) @ Ry(ry) @ Rx(rx)`. The local quaternion is `q_pre * q_delta` in XYZW order, the local translation is the rest offset plus the weighted translation in centimetres, and the local scale is `2^sc`. Parent composition produces global skeleton state `[x, y, z, qx, qy, qz, qw, scale]`.

Pinned source [`mhr/mhr.py`, `MHR.forward`](https://github.com/facebookresearch/MHR/blob/4998cec385b1aaa07abdefba71bfba2f83c7db32/mhr/mhr.py#L191) calls `Character.model_parameters_to_joint_parameters` and `Character.joint_parameters_to_skeleton_state` at lines 237–242. In the TorchScript archive, `code/__torch__/pymomentum/torch/character.py` contains the parameter transform and `Skeleton.joint_parameters_to_local_skeleton_state`. The same file's `Skeleton.local_skeleton_state_to_skeleton_state` calls `code/__torch__/pymomentum/backend/skel_state_backend.py` (`global_skel_state_from_local_skel_state_impl`) to compose parents. The Euler math is in `code/__torch__/pymomentum/quaternion.py` (`euler_xyz_to_quaternion`). The archive paths have a `tmp6gmwgx4w/` prefix.

CPU probes confirmed a `+0.1 root_tx` change moved pelvis and ankle by +1 cm in world X. `+0.1 scale_lowlegs` lowered the left ankle by 0.9882 cm and `+0.1 scale_r_hands` set the right wrist scale to 1.07177.

## What the 45 identity parameters do

The 45 PCA identity coefficients (20 body, 20 head, 5 hands) alter the neutral mesh through blendshape vertex offsets. Bone lengths stay fixed when only those coefficients vary. The released graph evaluates the identity mesh separately, and its skeleton path receives the 204 model parameters with 45 zero padding values. Probing each identity basis direction at -1 and +1 changed mesh coordinates by up to 3.192 cm across the 90 probes and changed every element of the skeleton state by exactly 0. Length changes come from the skeletal translation/scale controls in the 204-vector, for example `scale_uplegs` and `scale_lowlegs`. [MHR paper, identity space](https://arxiv.org/html/2511.15586v3#S3.SS3)

## Mesh LODs and game import evidence

These are FBX mesh control-point counts, before any importer splits vertices at normals, UVs or materials. TorchScript returns LOD1 with 18,439 control points and 36,874 triangles. Its serialized rest vertices match FBX LOD1 point-for-point in the same order, and its zero-input skinned vertices differ by at most 0.000046 cm per component.

| FBX | Control points | Triangles | Maximum influences per point |
| --- | ---: | ---: | ---: |
| `lod0.fbx` | 73,639 | 147,274 | 7 |
| `lod1.fbx` | 18,439 | 36,874 | 4 |
| `lod2.fbx` | 10,661 | 21,318 | 4 |
| `lod3.fbx` | 4,899 | 9,794 | 4 |
| `lod4.fbx` | 2,461 | 4,918 | 4 |
| `lod5.fbx` | 971 | 1,938 | 4 |
| `lod6.fbx` | 595 | 1,186 | 4 |

Each FBX contains a conventional skeletal mesh structure: a triangulated `body_mesh`, a 127-node bone hierarchy, one linear skin deformer with 127 bone-linked clusters (100 carrying weights), weights on every control point, and 117 blendshape channels. ufbx found no separate FBX bind-pose object. The skin clusters carry the bind matrices and those match the node rest transforms. This is consistent with files a game engine can read as skeletal meshes. Unreal import behavior and settings remain untested. The Momentum parameter matrix and neural pose correctives live in separate release files or in TorchScript.

## Release inventory and license

`bakeoff/mhr/models/assets.zip`: 198,943,157 bytes. SHA-256 `e4f4f205cd87c0fa106577ba1de4fc763e4eb197c924461d2ef7e6944e9d6b94`. Files inside the archive's `assets/` directory:

| File | Uncompressed bytes |
| --- | ---: |
| `compact_v6_1.model` | 31,179 |
| `corrective_activation.npz` | 3,313,540 |
| `corrective_blendshapes_lod0.npz` | 2,651,004,394 |
| `corrective_blendshapes_lod1.npz` | 663,804,298 |
| `corrective_blendshapes_lod2.npz` | 383,796,298 |
| `corrective_blendshapes_lod3.npz` | 176,364,298 |
| `corrective_blendshapes_lod4.npz` | 88,596,298 |
| `corrective_blendshapes_lod5.npz` | 34,956,298 |
| `corrective_blendshapes_lod6.npz` | 21,420,298 |
| `LICENSE.txt` | 11,358 |
| `lod0.fbx` | 30,376,016 |
| `lod1.fbx` | 7,884,560 |
| `lod2.fbx` | 4,354,768 |
| `lod3.fbx` | 2,181,136 |
| `lod4.fbx` | 1,289,120 |
| `lod5.fbx` | 932,048 |
| `lod6.fbx` | 661,456 |
| `mhr_model.pt` | 696,110,248 |

The following wording comes from `assets.zip → assets/LICENSE.txt`. The file has no clause headed “Commercial Use.” Section 3 includes “use, offer to sell, sell” in its grant.

```text
                                 Apache License
                           Version 2.0, January 2004

   2. Grant of Copyright License. Subject to the terms and conditions of
      this License, each Contributor hereby grants to You a perpetual,
      worldwide, non-exclusive, no-charge, royalty-free, irrevocable
      copyright license to reproduce, prepare Derivative Works of,
      publicly display, publicly perform, sublicense, and distribute the
      Work and such Derivative Works in Source or Object form.

   3. Grant of Patent License. Subject to the terms and conditions of
      this License, each Contributor hereby grants to You a perpetual,
      worldwide, non-exclusive, no-charge, royalty-free, irrevocable
      (except as stated in this section) patent license to make, have made,
      use, offer to sell, sell, import, and otherwise transfer the Work,
      where such license applies only to those patent claims licensable
      by such Contributor that are necessarily infringed by their
      Contribution(s) alone or by combination of their Contribution(s)
      with the Work to which such Contribution(s) was submitted.

   4. Redistribution. You may reproduce and distribute copies of the
      Work or Derivative Works thereof in any medium, with or without
      modifications, and in Source or Object form, provided that You
      meet the following conditions:

      (a) You must give any other recipients of the Work or
          Derivative Works a copy of this License; and

      (b) You must cause any modified files to carry prominent notices
          stating that You changed the files; and

      (c) You must retain, in the Source form of any Derivative Works
          that You distribute, all copyright, patent, trademark, and
          attribution notices from the Source form of the Work,
          excluding those notices that do not pertain to any part of
          the Derivative Works; and

      (d) If the Work includes a "NOTICE" text file as part of its
          distribution, then any Derivative Works that You distribute must
          include a readable copy of the attribution notices contained
          within such NOTICE file, excluding those notices that do not
          pertain to any part of the Derivative Works, in at least one
          of the following places: within a NOTICE text file distributed
          as part of the Derivative Works; within the Source form or
          documentation, if provided along with the Derivative Works; or,
          within a display generated by the Derivative Works, if and
          wherever such third-party notices normally appear. The contents
          of the NOTICE file are for informational purposes only and
          do not modify the License. You may add Your own attribution
          notices within Derivative Works that You distribute, alongside
          or as an addendum to the NOTICE text from the Work, provided
          that such additional attribution notices cannot be construed
          as modifying the License.

      You may add Your own copyright statement to Your modifications and
      may provide additional or different license terms and conditions
      for use, reproduction, or distribution of Your modifications, or
      for any such Derivative Works as a whole, provided Your use,
      reproduction, and distribution of the Work otherwise complies with
      the conditions stated in this License.
```

## Reproducing the inspection

Run from `D:\UE\EchoParkv2` in PowerShell. The probe scripts and intermediate per-LOD JSONs are in `bakeoff/mhr/out`. The setup uses a local CPU runtime, with the bake-off cache variables set in the same shell. The MHR release README's TorchScript path allows direct inspection without installing the MHR package or PyMomentum.

```powershell
$env:UV_CACHE_DIR = 'D:\UE\EchoParkv2\bakeoff\_cache\uv'
$env:UV_PYTHON_INSTALL_DIR = 'D:\UE\EchoParkv2\bakeoff\_cache\python'
$env:PIP_CACHE_DIR = 'D:\UE\EchoParkv2\bakeoff\_cache\pip'
$env:HF_HOME = 'D:\UE\EchoParkv2\bakeoff\_cache\hf'
$env:TORCH_HOME = 'D:\UE\EchoParkv2\bakeoff\_cache\torch'
$env:TEMP = 'D:\UE\EchoParkv2\bakeoff\mhr\out'
$env:TMP = $env:TEMP
New-Item -ItemType Directory -Force bakeoff/mhr/models,bakeoff/mhr/third_party,bakeoff/mhr/out
uv venv --python 3.12 bakeoff/mhr/.venv
$py = 'bakeoff/mhr/.venv/Scripts/python.exe'
uv pip install --python $py dulwich==1.2.22 numpy==2.5.5
& $py -c "from dulwich import porcelain; r=porcelain.clone('https://github.com/facebookresearch/MHR.git','bakeoff/mhr/third_party/MHR', branch='v1.0.1'); print(r.head().decode()); r.close()"
git -C bakeoff/mhr/third_party/MHR rev-parse HEAD 'v1.0.1^{commit}'
curl.exe -fL --retry 2 --silent --show-error --output bakeoff/mhr/models/assets.zip https://github.com/facebookresearch/MHR/releases/download/v1.0.1/assets.zip
Get-FileHash bakeoff/mhr/models/assets.zip
tar.exe -tf bakeoff/mhr/models/assets.zip
tar.exe -xf bakeoff/mhr/models/assets.zip -C bakeoff/mhr/models
Get-Content bakeoff/mhr/models/assets/LICENSE.txt
uv pip install --python $py --index-url https://download.pytorch.org/whl/cpu 'torch==2.9.1'
uv pip install --python $py ufbx==0.0.5
Get-ChildItem bakeoff/mhr/models/assets/lod*.fbx | ForEach-Object {
    & $py -u bakeoff/mhr/out/inspect_fbx.py $_.FullName
    if ($LASTEXITCODE -ne 0) { throw "FBX read failed: $($_.Name)" }
}
& $py -u bakeoff/mhr/out/inspect_torch.py
```

Setup ran on CPython 3.12.16, Torch 2.9.1+cpu, NumPy 2.5.5, ufbx 0.0.5 and Dulwich 1.2.22. The clone used Dulwich for this isolated checkout and `git rev-parse` verified its hash. The first clone printed a Python shutdown warning after reporting the correct HEAD. The reproduction command explicitly closes the repository. The first CPU wheel resolved to Torch 2.16.0+cpu, where `torch.jit.load` was absent. Pinning 2.9.1 restored it. The Windows ufbx binding exited with a native fault on the first direct probe, and its matrix helper rejected its own returned Matrix type in the next probe. The final probe keeps scene-backed references, transforms vertices with NumPy, writes its output and exits explicitly in a separate process for each FBX.

Key output from the final probes:

```text
lod0.fbx 127 73639 147274 [127] 117 []
lod1.fbx 127 18439 36874 [127] 117 []
lod2.fbx 127 10661 21318 [127] 117 []
lod3.fbx 127 4899 9794 [127] 117 []
lod4.fbx 127 2461 4918 [127] 117 []
lod5.fbx 127 971 1938 [127] 117 []
lod6.fbx 127 595 1186 [127] 117 []
Python 3.12.16 Torch 2.9.1+cpu device cpu outputs (1, 18439, 3) (1, 127, 8) faces (36874, 3)
Identity ±1 basis probes: state difference 0.0 mesh max delta across probes 3.1918210983276367
Public matrix (889, 249) same values: True
Compact file equations reproduce stored matrix 204 368 nonzero weights; max difference 0.0 first appearance is serialized order True
Identity columns nonzeros 0
```

## Full joint list

| Index | Name | Parent index | Parent name |
| ---: | --- | ---: | --- |
| 0 | `body_world` | -1 | scene root |
| 1 | `root` | 0 | `body_world` |
| 2 | `l_upleg` | 1 | `root` |
| 3 | `l_lowleg` | 2 | `l_upleg` |
| 4 | `l_foot` | 3 | `l_lowleg` |
| 5 | `l_talocrural` | 4 | `l_foot` |
| 6 | `l_subtalar` | 5 | `l_talocrural` |
| 7 | `l_transversetarsal` | 6 | `l_subtalar` |
| 8 | `l_ball` | 7 | `l_transversetarsal` |
| 9 | `l_lowleg_twist1_proc` | 3 | `l_lowleg` |
| 10 | `l_lowleg_twist2_proc` | 3 | `l_lowleg` |
| 11 | `l_lowleg_twist3_proc` | 3 | `l_lowleg` |
| 12 | `l_lowleg_twist4_proc` | 3 | `l_lowleg` |
| 13 | `l_upleg_twist0_proc` | 2 | `l_upleg` |
| 14 | `l_upleg_twist1_proc` | 2 | `l_upleg` |
| 15 | `l_upleg_twist2_proc` | 2 | `l_upleg` |
| 16 | `l_upleg_twist3_proc` | 2 | `l_upleg` |
| 17 | `l_upleg_twist4_proc` | 2 | `l_upleg` |
| 18 | `r_upleg` | 1 | `root` |
| 19 | `r_lowleg` | 18 | `r_upleg` |
| 20 | `r_foot` | 19 | `r_lowleg` |
| 21 | `r_talocrural` | 20 | `r_foot` |
| 22 | `r_subtalar` | 21 | `r_talocrural` |
| 23 | `r_transversetarsal` | 22 | `r_subtalar` |
| 24 | `r_ball` | 23 | `r_transversetarsal` |
| 25 | `r_lowleg_twist1_proc` | 19 | `r_lowleg` |
| 26 | `r_lowleg_twist2_proc` | 19 | `r_lowleg` |
| 27 | `r_lowleg_twist3_proc` | 19 | `r_lowleg` |
| 28 | `r_lowleg_twist4_proc` | 19 | `r_lowleg` |
| 29 | `r_upleg_twist0_proc` | 18 | `r_upleg` |
| 30 | `r_upleg_twist1_proc` | 18 | `r_upleg` |
| 31 | `r_upleg_twist2_proc` | 18 | `r_upleg` |
| 32 | `r_upleg_twist3_proc` | 18 | `r_upleg` |
| 33 | `r_upleg_twist4_proc` | 18 | `r_upleg` |
| 34 | `c_spine0` | 1 | `root` |
| 35 | `c_spine1` | 34 | `c_spine0` |
| 36 | `c_spine2` | 35 | `c_spine1` |
| 37 | `c_spine3` | 36 | `c_spine2` |
| 38 | `r_clavicle` | 37 | `c_spine3` |
| 39 | `r_uparm` | 38 | `r_clavicle` |
| 40 | `r_lowarm` | 39 | `r_uparm` |
| 41 | `r_wrist_twist` | 40 | `r_lowarm` |
| 42 | `r_wrist` | 41 | `r_wrist_twist` |
| 43 | `r_pinky0` | 42 | `r_wrist` |
| 44 | `r_pinky1` | 43 | `r_pinky0` |
| 45 | `r_pinky2` | 44 | `r_pinky1` |
| 46 | `r_pinky3` | 45 | `r_pinky2` |
| 47 | `r_pinky_null` | 46 | `r_pinky3` |
| 48 | `r_ring1` | 42 | `r_wrist` |
| 49 | `r_ring2` | 48 | `r_ring1` |
| 50 | `r_ring3` | 49 | `r_ring2` |
| 51 | `r_ring_null` | 50 | `r_ring3` |
| 52 | `r_middle1` | 42 | `r_wrist` |
| 53 | `r_middle2` | 52 | `r_middle1` |
| 54 | `r_middle3` | 53 | `r_middle2` |
| 55 | `r_middle_null` | 54 | `r_middle3` |
| 56 | `r_index1` | 42 | `r_wrist` |
| 57 | `r_index2` | 56 | `r_index1` |
| 58 | `r_index3` | 57 | `r_index2` |
| 59 | `r_index_null` | 58 | `r_index3` |
| 60 | `r_thumb0` | 42 | `r_wrist` |
| 61 | `r_thumb1` | 60 | `r_thumb0` |
| 62 | `r_thumb2` | 61 | `r_thumb1` |
| 63 | `r_thumb3` | 62 | `r_thumb2` |
| 64 | `r_thumb_null` | 63 | `r_thumb3` |
| 65 | `r_lowarm_twist1_proc` | 40 | `r_lowarm` |
| 66 | `r_lowarm_twist2_proc` | 40 | `r_lowarm` |
| 67 | `r_lowarm_twist3_proc` | 40 | `r_lowarm` |
| 68 | `r_lowarm_twist4_proc` | 40 | `r_lowarm` |
| 69 | `r_uparm_twist0_proc` | 39 | `r_uparm` |
| 70 | `r_uparm_twist1_proc` | 39 | `r_uparm` |
| 71 | `r_uparm_twist2_proc` | 39 | `r_uparm` |
| 72 | `r_uparm_twist3_proc` | 39 | `r_uparm` |
| 73 | `r_uparm_twist4_proc` | 39 | `r_uparm` |
| 74 | `l_clavicle` | 37 | `c_spine3` |
| 75 | `l_uparm` | 74 | `l_clavicle` |
| 76 | `l_lowarm` | 75 | `l_uparm` |
| 77 | `l_wrist_twist` | 76 | `l_lowarm` |
| 78 | `l_wrist` | 77 | `l_wrist_twist` |
| 79 | `l_pinky0` | 78 | `l_wrist` |
| 80 | `l_pinky1` | 79 | `l_pinky0` |
| 81 | `l_pinky2` | 80 | `l_pinky1` |
| 82 | `l_pinky3` | 81 | `l_pinky2` |
| 83 | `l_pinky_null` | 82 | `l_pinky3` |
| 84 | `l_ring1` | 78 | `l_wrist` |
| 85 | `l_ring2` | 84 | `l_ring1` |
| 86 | `l_ring3` | 85 | `l_ring2` |
| 87 | `l_ring_null` | 86 | `l_ring3` |
| 88 | `l_middle1` | 78 | `l_wrist` |
| 89 | `l_middle2` | 88 | `l_middle1` |
| 90 | `l_middle3` | 89 | `l_middle2` |
| 91 | `l_middle_null` | 90 | `l_middle3` |
| 92 | `l_index1` | 78 | `l_wrist` |
| 93 | `l_index2` | 92 | `l_index1` |
| 94 | `l_index3` | 93 | `l_index2` |
| 95 | `l_index_null` | 94 | `l_index3` |
| 96 | `l_thumb0` | 78 | `l_wrist` |
| 97 | `l_thumb1` | 96 | `l_thumb0` |
| 98 | `l_thumb2` | 97 | `l_thumb1` |
| 99 | `l_thumb3` | 98 | `l_thumb2` |
| 100 | `l_thumb_null` | 99 | `l_thumb3` |
| 101 | `l_lowarm_twist1_proc` | 76 | `l_lowarm` |
| 102 | `l_lowarm_twist2_proc` | 76 | `l_lowarm` |
| 103 | `l_lowarm_twist3_proc` | 76 | `l_lowarm` |
| 104 | `l_lowarm_twist4_proc` | 76 | `l_lowarm` |
| 105 | `l_uparm_twist0_proc` | 75 | `l_uparm` |
| 106 | `l_uparm_twist1_proc` | 75 | `l_uparm` |
| 107 | `l_uparm_twist2_proc` | 75 | `l_uparm` |
| 108 | `l_uparm_twist3_proc` | 75 | `l_uparm` |
| 109 | `l_uparm_twist4_proc` | 75 | `l_uparm` |
| 110 | `c_neck` | 37 | `c_spine3` |
| 111 | `c_neck_twist1_proc` | 110 | `c_neck` |
| 112 | `c_neck_twist0_proc` | 110 | `c_neck` |
| 113 | `c_head` | 110 | `c_neck` |
| 114 | `c_jaw` | 113 | `c_head` |
| 115 | `c_teeth` | 114 | `c_jaw` |
| 116 | `c_jaw_null` | 114 | `c_jaw` |
| 117 | `c_tongue0` | 114 | `c_jaw` |
| 118 | `c_tongue1` | 117 | `c_tongue0` |
| 119 | `c_tongue2` | 118 | `c_tongue1` |
| 120 | `c_tongue3` | 119 | `c_tongue2` |
| 121 | `c_tongue4` | 120 | `c_tongue3` |
| 122 | `r_eye` | 113 | `c_head` |
| 123 | `r_eye_null` | 122 | `r_eye` |
| 124 | `l_eye` | 113 | `c_head` |
| 125 | `l_eye_null` | 124 | `l_eye` |
| 126 | `c_head_null` | 113 | `c_head` |

## Full 204-parameter map

Every target shown is a local joint channel. The coefficient multiplies the named model input. Where several inputs target the same local channel, their weighted contributions add. `sc` is the log2 scale channel.

| Index | Model parameter | Weighted local joint channels |
| ---: | --- | --- |
| 0 | `root_tx` | `root.tx` × 10 |
| 1 | `root_ty` | `root.ty` × 10 |
| 2 | `root_tz` | `root.tz` × 10 |
| 3 | `root_rx` | `root.rx` × 1 |
| 4 | `root_ry` | `root.ry` × 1 |
| 5 | `root_rz` | `root.rz` × 1 |
| 6 | `spine0_rx_flexible` | `c_spine0.rx` × 1 |
| 7 | `spine_twist0` | `c_spine0.rx` × 0.01, `c_spine1.rx` × 0.12, `c_spine2.rx` × 0.22 |
| 8 | `spine0_ry_flexible` | `c_spine0.ry` × 1 |
| 9 | `spine_lean0` | `c_spine0.ry` × 0.22, `c_spine1.ry` × 0.14, `c_spine2.ry` × 0.11 |
| 10 | `spine0_rz_flexible` | `c_spine0.rz` × 1 |
| 11 | `spine_bend0` | `c_spine0.rz` × 0.16, `c_spine1.rz` × 0.42, `c_spine2.rz` × 0.06 |
| 12 | `spine1_rx_flexible` | `c_spine1.rx` × 1 |
| 13 | `spine_twist1` | `c_spine1.rx` × 0.07, `c_spine2.rx` × 0.42, `c_spine3.rx` × 0.16 |
| 14 | `spine1_ry_flexible` | `c_spine1.ry` × 1 |
| 15 | `spine_lean1` | `c_spine1.ry` × 0.08, `c_spine2.ry` × 0.23, `c_spine3.ry` × 0.22 |
| 16 | `spine1_rz_flexible` | `c_spine1.rz` × 1 |
| 17 | `spine_bend1` | `c_spine1.rz` × 0.22, `c_spine2.rz` × 0.13, `c_spine3.rz` × 0.01 |
| 18 | `spine2_rx_flexible` | `c_spine2.rx` × 1 |
| 19 | `spine2_ry_flexible` | `c_spine2.ry` × 1 |
| 20 | `spine2_rz_flexible` | `c_spine2.rz` × 1 |
| 21 | `spine3_rx_flexible` | `c_spine3.rx` × 1 |
| 22 | `spine3_ry_flexible` | `c_spine3.ry` × 1 |
| 23 | `spine3_rz_flexible` | `c_spine3.rz` × 1 |
| 24 | `neck_twist` | `c_neck.rx` × 1, `c_neck_twist1_proc.rx` × -0.5, `c_neck_twist0_proc.rx` × -1 |
| 25 | `neck_lean` | `c_neck.ry` × 1 |
| 26 | `neck_bend` | `c_neck.rz` × 1 |
| 27 | `head_twist` | `c_head.rx` × 1 |
| 28 | `head_lean` | `c_head.ry` × 1 |
| 29 | `head_bend` | `c_head.rz` × 1 |
| 30 | `r_clavicle_rx` | `r_clavicle.rx` × 1 |
| 31 | `r_clavicle_ry` | `r_clavicle.ry` × 1 |
| 32 | `r_clavicle_rz` | `r_clavicle.rz` × 1 |
| 33 | `r_uparm_twist` | `r_uparm.rx` × 1, `r_uparm_twist0_proc.rx` × -1, `r_uparm_twist1_proc.rx` × -0.75, `r_uparm_twist2_proc.rx` × -0.5, `r_uparm_twist3_proc.rx` × -0.25 |
| 34 | `r_uparm_ry` | `r_uparm.ry` × 1 |
| 35 | `r_uparm_rz` | `r_uparm.rz` × 1 |
| 36 | `r_elbow_bend` | `r_lowarm.rz` × 1 |
| 37 | `r_lowarm_twist` | `r_wrist_twist.rx` × 1, `r_lowarm_twist1_proc.rx` × 0.2, `r_lowarm_twist2_proc.rx` × 0.4, `r_lowarm_twist3_proc.rx` × 0.6, `r_lowarm_twist4_proc.rx` × 0.8 |
| 38 | `r_wrist_ry` | `r_wrist.ry` × 1 |
| 39 | `r_wrist_rz` | `r_wrist.rz` × 1 |
| 40 | `l_clavicle_rx` | `l_clavicle.rx` × 1 |
| 41 | `l_clavicle_ry` | `l_clavicle.ry` × 1 |
| 42 | `l_clavicle_rz` | `l_clavicle.rz` × 1 |
| 43 | `l_uparm_twist` | `l_uparm.rx` × 1, `l_uparm_twist0_proc.rx` × -1, `l_uparm_twist1_proc.rx` × -0.75, `l_uparm_twist2_proc.rx` × -0.5, `l_uparm_twist3_proc.rx` × -0.25 |
| 44 | `l_uparm_ry` | `l_uparm.ry` × 1 |
| 45 | `l_uparm_rz` | `l_uparm.rz` × 1 |
| 46 | `l_elbow_bend` | `l_lowarm.rz` × 1 |
| 47 | `l_lowarm_twist` | `l_wrist_twist.rx` × 1, `l_lowarm_twist1_proc.rx` × 0.2, `l_lowarm_twist2_proc.rx` × 0.4, `l_lowarm_twist3_proc.rx` × 0.6, `l_lowarm_twist4_proc.rx` × 0.8 |
| 48 | `l_wrist_ry` | `l_wrist.ry` × 1 |
| 49 | `l_wrist_rz` | `l_wrist.rz` × 1 |
| 50 | `r_upleg_twist` | `r_upleg.rx` × 1, `r_upleg_twist0_proc.rx` × -1, `r_upleg_twist1_proc.rx` × -0.75, `r_upleg_twist2_proc.rx` × -0.5, `r_upleg_twist3_proc.rx` × -0.25 |
| 51 | `r_upleg_ry` | `r_upleg.ry` × 1 |
| 52 | `r_upleg_rz` | `r_upleg.rz` × 1 |
| 53 | `r_knee_bend` | `r_lowleg.rz` × 1 |
| 54 | `r_lowleg_twist` | `r_foot.rx` × 1, `r_lowleg_twist1_proc.rx` × 0.2, `r_lowleg_twist2_proc.rx` × 0.4, `r_lowleg_twist3_proc.rx` × 0.6, `r_lowleg_twist4_proc.rx` × 0.8 |
| 55 | `r_foot_bend` | `r_talocrural.rz` × 1 |
| 56 | `r_foot_lean0` | `r_subtalar.rx` × 1 |
| 57 | `r_foot_lean1` | `r_transversetarsal.rx` × 1 |
| 58 | `r_ball_bend` | `r_ball.rz` × 1 |
| 59 | `l_upleg_twist` | `l_upleg.rx` × 1, `l_upleg_twist0_proc.rx` × -1, `l_upleg_twist1_proc.rx` × -0.75, `l_upleg_twist2_proc.rx` × -0.5, `l_upleg_twist3_proc.rx` × -0.25 |
| 60 | `l_upleg_ry` | `l_upleg.ry` × 1 |
| 61 | `l_upleg_rz` | `l_upleg.rz` × 1 |
| 62 | `l_knee_bend` | `l_lowleg.rz` × 1 |
| 63 | `l_lowleg_twist` | `l_foot.rx` × 1, `l_lowleg_twist1_proc.rx` × 0.2, `l_lowleg_twist2_proc.rx` × 0.4, `l_lowleg_twist3_proc.rx` × 0.6, `l_lowleg_twist4_proc.rx` × 0.8 |
| 64 | `l_foot_bend` | `l_talocrural.rz` × 1 |
| 65 | `l_foot_lean0` | `l_subtalar.rx` × 1 |
| 66 | `l_foot_lean1` | `l_transversetarsal.rx` × 1 |
| 67 | `l_ball_bend` | `l_ball.rz` × 1 |
| 68 | `r_thumb0_ry` | `r_thumb0.ry` × 1 |
| 69 | `r_thumb0_rz` | `r_thumb0.rz` × 1 |
| 70 | `r_thumb1_rx` | `r_thumb1.rx` × 1 |
| 71 | `r_thumb1_ry` | `r_thumb1.ry` × 1 |
| 72 | `r_thumb1_rz` | `r_thumb1.rz` × 1 |
| 73 | `r_thumb2_rz` | `r_thumb2.rz` × 1 |
| 74 | `r_thumb3_rz` | `r_thumb3.rz` × 1 |
| 75 | `r_index1_ry` | `r_index1.ry` × 1 |
| 76 | `r_ring1_ry` | `r_ring1.ry` × 1 |
| 77 | `r_pinky1_ry` | `r_pinky1.ry` × 1 |
| 78 | `r_middle1_ry` | `r_middle1.ry` × 1 |
| 79 | `r_index1_rz` | `r_index1.rz` × 1 |
| 80 | `r_index2_rz` | `r_index2.rz` × 1 |
| 81 | `r_index3_rz` | `r_index3.rz` × 1 |
| 82 | `r_middle1_rz` | `r_middle1.rz` × 1 |
| 83 | `r_middle2_rz` | `r_middle2.rz` × 1 |
| 84 | `r_middle3_rz` | `r_middle3.rz` × 1 |
| 85 | `r_ring1_rz` | `r_ring1.rz` × 1 |
| 86 | `r_ring2_rz` | `r_ring2.rz` × 1 |
| 87 | `r_ring3_rz` | `r_ring3.rz` × 1 |
| 88 | `r_pinky1_rz` | `r_pinky1.rz` × 1 |
| 89 | `r_pinky2_rz` | `r_pinky2.rz` × 1 |
| 90 | `r_pinky3_rz` | `r_pinky3.rz` × 1 |
| 91 | `r_index1_rx` | `r_index1.rx` × 1 |
| 92 | `r_ring1_rx` | `r_ring1.rx` × 1 |
| 93 | `r_pinky1_rx` | `r_pinky1.rx` × 1 |
| 94 | `r_middle1_rx` | `r_middle1.rx` × 1 |
| 95 | `l_thumb0_ry` | `l_thumb0.ry` × 1 |
| 96 | `l_thumb0_rz` | `l_thumb0.rz` × 1 |
| 97 | `l_thumb1_rx` | `l_thumb1.rx` × 1 |
| 98 | `l_thumb1_ry` | `l_thumb1.ry` × 1 |
| 99 | `l_thumb1_rz` | `l_thumb1.rz` × 1 |
| 100 | `l_thumb2_rz` | `l_thumb2.rz` × 1 |
| 101 | `l_thumb3_rz` | `l_thumb3.rz` × 1 |
| 102 | `l_index1_ry` | `l_index1.ry` × 1 |
| 103 | `l_ring1_ry` | `l_ring1.ry` × 1 |
| 104 | `l_pinky1_ry` | `l_pinky1.ry` × 1 |
| 105 | `l_middle1_ry` | `l_middle1.ry` × 1 |
| 106 | `l_index1_rz` | `l_index1.rz` × 1 |
| 107 | `l_index2_rz` | `l_index2.rz` × 1 |
| 108 | `l_index3_rz` | `l_index3.rz` × 1 |
| 109 | `l_middle1_rz` | `l_middle1.rz` × 1 |
| 110 | `l_middle2_rz` | `l_middle2.rz` × 1 |
| 111 | `l_middle3_rz` | `l_middle3.rz` × 1 |
| 112 | `l_ring1_rz` | `l_ring1.rz` × 1 |
| 113 | `l_ring2_rz` | `l_ring2.rz` × 1 |
| 114 | `l_ring3_rz` | `l_ring3.rz` × 1 |
| 115 | `l_pinky1_rz` | `l_pinky1.rz` × 1 |
| 116 | `l_pinky2_rz` | `l_pinky2.rz` × 1 |
| 117 | `l_pinky3_rz` | `l_pinky3.rz` × 1 |
| 118 | `l_index1_rx` | `l_index1.rx` × 1 |
| 119 | `l_ring1_rx` | `l_ring1.rx` × 1 |
| 120 | `l_pinky1_rx` | `l_pinky1.rx` × 1 |
| 121 | `l_middle1_rx` | `l_middle1.rx` × 1 |
| 122 | `l_foot_ry_flexible` | `l_foot.ry` × 1 |
| 123 | `l_subtalar_rz_flexible` | `l_subtalar.rz` × 1 |
| 124 | `l_talocrural_rx_flexible` | `l_talocrural.rx` × 1 |
| 125 | `l_ball_rx_flexible` | `l_ball.rx` × 1 |
| 126 | `r_foot_ry_flexible` | `r_foot.ry` × 1 |
| 127 | `r_subtalar_rz_flexible` | `r_subtalar.rz` × 1 |
| 128 | `r_talocrural_rx_flexible` | `r_talocrural.rx` × 1 |
| 129 | `r_ball_rx_flexible` | `r_ball.rx` × 1 |
| 130 | `spine_length_flexible` | `c_spine1.tx` × 2.21, `c_spine2.tx` × 2.23, `c_spine3.tx` × 3.71, `c_neck.tx` × 1.85, `c_neck_twist0_proc.tx` × 1.85 |
| 131 | `neck_length_flexible` | `c_neck_twist1_proc.tx` × 5, `c_head.tx` × 10 |
| 132 | `shoulder_width_flexible` | `r_uparm.tx` × -8.36, `r_uparm.ty` × -5.44, `r_uparm.tz` × -0.63, `l_uparm.tx` × 8.36, `l_uparm.ty` × 5.44, `l_uparm.tz` × 0.63 |
| 133 | `arm_length_flexible` | `r_lowarm.tx` × -5, `r_wrist_twist.tx` × -5, `r_lowarm_twist1_proc.tx` × -1, `r_lowarm_twist2_proc.tx` × -2, `r_lowarm_twist3_proc.tx` × -3, `r_lowarm_twist4_proc.tx` × -4, `r_uparm_twist1_proc.tx` × -1.25, `r_uparm_twist2_proc.tx` × -2.5, `r_uparm_twist3_proc.tx` × -3.75, `r_uparm_twist4_proc.tx` × -5, `l_lowarm.tx` × 5, `l_wrist_twist.tx` × 5, `l_lowarm_twist1_proc.tx` × 1, `l_lowarm_twist2_proc.tx` × 2, `l_lowarm_twist3_proc.tx` × 3, `l_lowarm_twist4_proc.tx` × 4, `l_uparm_twist1_proc.tx` × 1.25, `l_uparm_twist2_proc.tx` × 2.5, `l_uparm_twist3_proc.tx` × 3.75, `l_uparm_twist4_proc.tx` × 5 |
| 134 | `hip_width_flexible` | `l_upleg.tx` × 10, `r_upleg.tx` × -10 |
| 135 | `leg_length_flexible` | `l_lowleg.tx` × 5, `l_foot.tx` × 5, `l_lowleg_twist1_proc.tx` × 1, `l_lowleg_twist2_proc.tx` × 2, `l_lowleg_twist3_proc.tx` × 3, `l_lowleg_twist4_proc.tx` × 4, `l_upleg_twist1_proc.tx` × 1.25, `l_upleg_twist2_proc.tx` × 2.5, `l_upleg_twist3_proc.tx` × 3.75, `l_upleg_twist4_proc.tx` × 5, `r_lowleg.tx` × -5, `r_foot.tx` × -5, `r_lowleg_twist1_proc.tx` × -1, `r_lowleg_twist2_proc.tx` × -2, `r_lowleg_twist3_proc.tx` × -3, `r_lowleg_twist4_proc.tx` × -4, `r_upleg_twist1_proc.tx` × -1.25, `r_upleg_twist2_proc.tx` × -2.5, `r_upleg_twist3_proc.tx` × -3.75, `r_upleg_twist4_proc.tx` × -5 |
| 136 | `scale_eye_width` | `r_eye_null.tx` × 1, `l_eye_null.tx` × -1 |
| 137 | `scale_eye_height` | `r_eye_null.ty` × 1, `l_eye_null.ty` × 1 |
| 138 | `scale_eye_depth` | `r_eye_null.tz` × 1, `l_eye_null.tz` × 1 |
| 139 | `scale_spine_length` | `c_spine1.tx` × 2.21, `c_spine2.tx` × 2.23, `c_spine3.tx` × 3.71, `c_neck.tx` × 1.85, `c_neck_twist0_proc.tx` × 1.85 |
| 140 | `scale_neck_length` | `c_neck_twist1_proc.tx` × 5, `c_head.tx` × 10 |
| 141 | `scale_shoulder_width` | `r_uparm.tx` × -8.36, `r_uparm.ty` × -5.44, `r_uparm.tz` × -0.63, `l_uparm.tx` × 8.36, `l_uparm.ty` × 5.44, `l_uparm.tz` × 0.63 |
| 142 | `scale_uparms` | `r_lowarm.tx` × -10, `r_uparm_twist1_proc.tx` × -2.5, `r_uparm_twist2_proc.tx` × -5, `r_uparm_twist3_proc.tx` × -7.5, `r_uparm_twist4_proc.tx` × -10, `l_lowarm.tx` × 10, `l_uparm_twist1_proc.tx` × 2.5, `l_uparm_twist2_proc.tx` × 5, `l_uparm_twist3_proc.tx` × 7.5, `l_uparm_twist4_proc.tx` × 10 |
| 143 | `scale_lowarms` | `r_wrist_twist.tx` × -10, `r_lowarm_twist1_proc.tx` × -2, `r_lowarm_twist2_proc.tx` × -4, `r_lowarm_twist3_proc.tx` × -6, `r_lowarm_twist4_proc.tx` × -8, `l_wrist_twist.tx` × 10, `l_lowarm_twist1_proc.tx` × 2, `l_lowarm_twist2_proc.tx` × 4, `l_lowarm_twist3_proc.tx` × 6, `l_lowarm_twist4_proc.tx` × 8 |
| 144 | `scale_r_hands` | `r_wrist.sc` × 1 |
| 145 | `scale_l_hands` | `l_wrist.sc` × 1 |
| 146 | `scale_hip_width` | `l_upleg.tx` × 10, `r_upleg.tx` × -10 |
| 147 | `scale_hip_height` | `l_upleg.ty` × 10, `r_upleg.ty` × 10 |
| 148 | `scale_hip_depth` | `l_upleg.tz` × 10, `r_upleg.tz` × 10 |
| 149 | `scale_uplegs` | `l_lowleg.tx` × 10, `l_upleg_twist1_proc.tx` × 2.5, `l_upleg_twist2_proc.tx` × 5, `l_upleg_twist3_proc.tx` × 7.5, `l_upleg_twist4_proc.tx` × 10, `r_lowleg.tx` × -10, `r_upleg_twist1_proc.tx` × -2.5, `r_upleg_twist2_proc.tx` × -5, `r_upleg_twist3_proc.tx` × -7.5, `r_upleg_twist4_proc.tx` × -10 |
| 150 | `scale_lowlegs` | `l_foot.tx` × 10, `l_lowleg_twist1_proc.tx` × 2, `l_lowleg_twist2_proc.tx` × 4, `l_lowleg_twist3_proc.tx` × 6, `l_lowleg_twist4_proc.tx` × 8, `r_foot.tx` × -10, `r_lowleg_twist1_proc.tx` × -2, `r_lowleg_twist2_proc.tx` × -4, `r_lowleg_twist3_proc.tx` × -6, `r_lowleg_twist4_proc.tx` × -8 |
| 151 | `scale_knee_knock` | `l_lowleg.ry` × 1, `r_lowleg.ry` × 1 |
| 152 | `scale_ankle_height` | `l_subtalar.tx` × -10, `l_subtalar.ty` × -1, `l_subtalar.tz` × 1.17, `r_subtalar.tx` × 10, `r_subtalar.ty` × 1, `r_subtalar.tz` × -1.17 |
| 153 | `scale_foot_length` | `l_talocrural.tx` × 9.31, `l_talocrural.ty` × 1.61, `l_talocrural.tz` × 0.1, `l_ball.tx` × 10, `l_ball.ty` × 1.74, `l_ball.tz` × -0.11, `r_talocrural.tx` × -9.31, `r_talocrural.ty` × -1.61, `r_talocrural.tz` × -0.1, `r_ball.tx` × -10, `r_ball.ty` × -1.74, `r_ball.tz` × 0.11 |
| 154 | `scale_r_index1_length` | `r_index1.tx` × 1 |
| 155 | `scale_r_middle1_length` | `r_middle1.tx` × 1 |
| 156 | `scale_r_ring1_length` | `r_ring1.tx` × 1 |
| 157 | `scale_r_pinky1_length` | `r_pinky1.tx` × 1 |
| 158 | `scale_r_thumb1_length` | `r_thumb1.tx` × 1 |
| 159 | `scale_r_index1_offset` | `r_index1.tz` × 1 |
| 160 | `scale_r_middle1_offset` | `r_middle1.tz` × 1 |
| 161 | `scale_r_ring1_offset` | `r_ring1.tz` × 1 |
| 162 | `scale_r_pinky1_offset` | `r_pinky1.tz` × 1 |
| 163 | `scale_r_thumb1_offset` | `r_thumb1.tz` × 1 |
| 164 | `scale_r_index2_length` | `r_index2.tx` × 1 |
| 165 | `scale_r_middle2_length` | `r_middle2.tx` × 1 |
| 166 | `scale_r_ring2_length` | `r_ring2.tx` × 1 |
| 167 | `scale_r_pinky2_length` | `r_pinky2.tx` × 1 |
| 168 | `scale_r_thumb2_length` | `r_thumb2.tx` × 1 |
| 169 | `scale_r_index3_length` | `r_index3.tx` × 1 |
| 170 | `scale_r_middle3_length` | `r_middle3.tx` × 1 |
| 171 | `scale_r_ring3_length` | `r_ring3.tx` × 1 |
| 172 | `scale_r_pinky3_length` | `r_pinky3.tx` × 1 |
| 173 | `scale_r_thumb3_length` | `r_thumb3.tx` × 1 |
| 174 | `scale_r_index_null_tx` | `r_index_null.tx` × 1 |
| 175 | `scale_r_middle_null_tx` | `r_middle_null.tx` × 1 |
| 176 | `scale_r_ring_null_tx` | `r_ring_null.tx` × 1 |
| 177 | `scale_r_pinky_null_tx` | `r_pinky_null.tx` × 1 |
| 178 | `scale_r_thumb_null_tx` | `r_thumb_null.tx` × 1 |
| 179 | `scale_l_index1_length` | `l_index1.tx` × -1 |
| 180 | `scale_l_middle1_length` | `l_middle1.tx` × -1 |
| 181 | `scale_l_ring1_length` | `l_ring1.tx` × -1 |
| 182 | `scale_l_pinky1_length` | `l_pinky1.tx` × -1 |
| 183 | `scale_l_thumb1_length` | `l_thumb1.tx` × -1 |
| 184 | `scale_l_index1_offset` | `l_index1.tz` × -1 |
| 185 | `scale_l_middle1_offset` | `l_middle1.tz` × -1 |
| 186 | `scale_l_ring1_offset` | `l_ring1.tz` × -1 |
| 187 | `scale_l_pinky1_offset` | `l_pinky1.tz` × -1 |
| 188 | `scale_l_thumb1_offset` | `l_thumb1.tz` × -1 |
| 189 | `scale_l_index2_length` | `l_index2.tx` × -1 |
| 190 | `scale_l_middle2_length` | `l_middle2.tx` × -1 |
| 191 | `scale_l_ring2_length` | `l_ring2.tx` × -1 |
| 192 | `scale_l_pinky2_length` | `l_pinky2.tx` × -1 |
| 193 | `scale_l_thumb2_length` | `l_thumb2.tx` × -1 |
| 194 | `scale_l_index3_length` | `l_index3.tx` × -1 |
| 195 | `scale_l_middle3_length` | `l_middle3.tx` × -1 |
| 196 | `scale_l_ring3_length` | `l_ring3.tx` × -1 |
| 197 | `scale_l_pinky3_length` | `l_pinky3.tx` × -1 |
| 198 | `scale_l_thumb3_length` | `l_thumb3.tx` × -1 |
| 199 | `scale_l_index_null_tx` | `l_index_null.tx` × -1 |
| 200 | `scale_l_middle_null_tx` | `l_middle_null.tx` × -1 |
| 201 | `scale_l_ring_null_tx` | `l_ring_null.tx` × -1 |
| 202 | `scale_l_pinky_null_tx` | `l_pinky_null.tx` × -1 |
| 203 | `scale_l_thumb_null_tx` | `l_thumb_null.tx` × -1 |
