# Maxine AR 1.2.1.0 output on Windows

## Measured fields, job 0008b

The JSON samples keep the SDK's array order, unrounded float values and native tracking IDs. Frame numbers are zero-based. The wrapper adds `frame`, `fed` (number of inputs submitted), `flushing` and the body count (legacy uses the box count). Boxes are pixel x, y, width and height. Arrays below are per person. Only the occupied slots are saved.

| Field | [3D Body Pose Estimation 1.2.1.0](maxine_raw_frame.json) | [Legacy Body Pose Estimation 1.2.0.1](maxine_legacy_raw_frame.json) |
|---|---|---|
| TrackingBoundingBoxes | Up to 50 tracked inputs from Body Detection, returned with delayed results | Integrated tracker, batch of 8 |
| KeyPoints | 77 pixel XY pairs | 34 pixel XY pairs |
| KeyPointsConfidence | 77 floats, stored as 77 by 1 | 34 floats, stored as 34 by 1 |
| KeyPoints3D | 77 camera XYZ points in metres | 34 camera XYZ points in millimetres |
| Rotations | JointRotations, 77 local XYZW quaternions | JointAngles, 34 XYZW quaternions |
| RestPose | 77 XYZ triples | Not requested |
| RootPose | XYZW then XYZ translation | Not requested |

Both samples show solo frame 0, with one person and ID 1. SOMA returned it on input 119 (fed 120), legacy on input 0 (fed 1). Neither needed a flush for that frame. The SOMA RootPose exactly matches the first JointRotations quaternion and the first KeyPoints3D position. All 111 sampled quaternions have unit length within 0.000001.

Camera axes are X right, Y down and positive Z away from the camera. The common JSON subtracts joint 0 and scales legacy by 0.001. Reprojecting legacy solo frame 0 with the sample focal length (800.79041 pixels) and centre (960,540) gave a maximum error below 0.001 pixel. Confidence can exceed 1 (1.008789 in the short SOMA duo test). Only the common JSON clamps it to [0,1]. Neither run supplied contact scores. The 2D points were identical with contact on and off across all four clips. The stills therefore include a plot of 3D toe depth.

Legacy indices follow BodyTrackApp. Joints 0 to 8 are pelvis, left and right hip, torso, left and right knee, neck, left and right ankle. Pairs at 9, 11 and 13 are big toes, small toes and heels. Index 15 is nose (head proxy). Left then right pairs at 16, 18, 20, 22, 24, 26, 28, 30 and 32 are eyes, ears, shoulders, elbows, wrists, pinky knuckles, middle tips, index knuckles and thumb tips.

## SOMA-77

Common joints use Hips, Neck1, Head, Arm, ForeArm, Hand, Leg, Shin, Foot and ToeEnd on the corresponding side. ToeEnd is a proxy for big toe. The SDK returns arrays, so the names and parents below come from rig data.

Names from the [NVIDIA SOMA-X template](https://github.com/NVlabs/SOMA-X/blob/01ab5b5c0876058bd27d34b1607d74b2e55e0cf4/assets/SOMA_template_rig.usda). The template has 110 entries. I excluded its 32 twist joints and retained the remaining order. Every parent matches the downloaded soma_0_0_1.glb node tree and [AR SDK Appendix B](https://docs.nvidia.com/maxine/ar/1.2.1/Appendices/B3DBodyPoseKeypointFormat.html). The SDK omits the virtual Root. Each index below is one less than the filtered rig index. There is no heel joint.

| Output | Joint | Parent | Parent joint |
|---:|---|---:|---|
| 0 | Hips | -1 | None |
| 1 | Spine1 | 0 | Hips |
| 2 | Spine2 | 1 | Spine1 |
| 3 | Chest | 2 | Spine2 |
| 4 | Neck1 | 3 | Chest |
| 5 | Neck2 | 4 | Neck1 |
| 6 | Head | 5 | Neck2 |
| 7 | HeadEnd | 6 | Head |
| 8 | Jaw | 6 | Head |
| 9 | LeftEye | 6 | Head |
| 10 | RightEye | 6 | Head |
| 11 | LeftShoulder | 3 | Chest |
| 12 | LeftArm | 11 | LeftShoulder |
| 13 | LeftForeArm | 12 | LeftArm |
| 14 | LeftHand | 13 | LeftForeArm |
| 15 | LeftHandThumb1 | 14 | LeftHand |
| 16 | LeftHandThumb2 | 15 | LeftHandThumb1 |
| 17 | LeftHandThumb3 | 16 | LeftHandThumb2 |
| 18 | LeftHandThumbEnd | 17 | LeftHandThumb3 |
| 19 | LeftHandIndex1 | 14 | LeftHand |
| 20 | LeftHandIndex2 | 19 | LeftHandIndex1 |
| 21 | LeftHandIndex3 | 20 | LeftHandIndex2 |
| 22 | LeftHandIndex4 | 21 | LeftHandIndex3 |
| 23 | LeftHandIndexEnd | 22 | LeftHandIndex4 |
| 24 | LeftHandMiddle1 | 14 | LeftHand |
| 25 | LeftHandMiddle2 | 24 | LeftHandMiddle1 |
| 26 | LeftHandMiddle3 | 25 | LeftHandMiddle2 |
| 27 | LeftHandMiddle4 | 26 | LeftHandMiddle3 |
| 28 | LeftHandMiddleEnd | 27 | LeftHandMiddle4 |
| 29 | LeftHandRing1 | 14 | LeftHand |
| 30 | LeftHandRing2 | 29 | LeftHandRing1 |
| 31 | LeftHandRing3 | 30 | LeftHandRing2 |
| 32 | LeftHandRing4 | 31 | LeftHandRing3 |
| 33 | LeftHandRingEnd | 32 | LeftHandRing4 |
| 34 | LeftHandPinky1 | 14 | LeftHand |
| 35 | LeftHandPinky2 | 34 | LeftHandPinky1 |
| 36 | LeftHandPinky3 | 35 | LeftHandPinky2 |
| 37 | LeftHandPinky4 | 36 | LeftHandPinky3 |
| 38 | LeftHandPinkyEnd | 37 | LeftHandPinky4 |
| 39 | RightShoulder | 3 | Chest |
| 40 | RightArm | 39 | RightShoulder |
| 41 | RightForeArm | 40 | RightArm |
| 42 | RightHand | 41 | RightForeArm |
| 43 | RightHandThumb1 | 42 | RightHand |
| 44 | RightHandThumb2 | 43 | RightHandThumb1 |
| 45 | RightHandThumb3 | 44 | RightHandThumb2 |
| 46 | RightHandThumbEnd | 45 | RightHandThumb3 |
| 47 | RightHandIndex1 | 42 | RightHand |
| 48 | RightHandIndex2 | 47 | RightHandIndex1 |
| 49 | RightHandIndex3 | 48 | RightHandIndex2 |
| 50 | RightHandIndex4 | 49 | RightHandIndex3 |
| 51 | RightHandIndexEnd | 50 | RightHandIndex4 |
| 52 | RightHandMiddle1 | 42 | RightHand |
| 53 | RightHandMiddle2 | 52 | RightHandMiddle1 |
| 54 | RightHandMiddle3 | 53 | RightHandMiddle2 |
| 55 | RightHandMiddle4 | 54 | RightHandMiddle3 |
| 56 | RightHandMiddleEnd | 55 | RightHandMiddle4 |
| 57 | RightHandRing1 | 42 | RightHand |
| 58 | RightHandRing2 | 57 | RightHandRing1 |
| 59 | RightHandRing3 | 58 | RightHandRing2 |
| 60 | RightHandRing4 | 59 | RightHandRing3 |
| 61 | RightHandRingEnd | 60 | RightHandRing4 |
| 62 | RightHandPinky1 | 42 | RightHand |
| 63 | RightHandPinky2 | 62 | RightHandPinky1 |
| 64 | RightHandPinky3 | 63 | RightHandPinky2 |
| 65 | RightHandPinky4 | 64 | RightHandPinky3 |
| 66 | RightHandPinkyEnd | 65 | RightHandPinky4 |
| 67 | LeftLeg | 0 | Hips |
| 68 | LeftShin | 67 | LeftLeg |
| 69 | LeftFoot | 68 | LeftShin |
| 70 | LeftToeBase | 69 | LeftFoot |
| 71 | LeftToeEnd | 70 | LeftToeBase |
| 72 | RightLeg | 0 | Hips |
| 73 | RightShin | 72 | RightLeg |
| 74 | RightFoot | 73 | RightShin |
| 75 | RightToeBase | 74 | RightFoot |
| 76 | RightToeEnd | 75 | RightToeBase |
