# Dollars MONO live output | Job 0008a

## Live Link, loopback UDP 12351

[Original JSON datagram](dollarsmono_raw_livelink.json) from the group after the pause. One UTF-8 object per slot per update. Names in order are DollarsMoCap_Body, DollarsMoCap_Body_1, DollarsMoCap_Body_2, DollarsMoCap_Body_3 and DollarsMoCap_Body_4 (B0 to B4). Check numeric present (0 or 1) even when bones are populated. Slots can be reused. No tracking UUID, sender time, frame counter, contact or per-joint confidence.

Each of 52 ordered entries has rotation (unit quaternion x,y,z,w) and position (x,y,z). No scale observed. The plugin accepts optional scale. The wire omits bone names and parents. The supplied 5.9 DollarsMoCapLiveLinkSource.cpp assigns this **Manny subset** by index. No separate root, spine_03, twist, IK or heel bones. The hierarchy below starts each branch at the stated parent. Each arrow goes from parent to child.

~~~text
0 pelvis -> 1 spine_01 -> 2 spine_02 -> 3 spine_04 -> 4 neck_01 -> 5 head
3 -> 6 clavicle_l -> 7 upperarm_l -> 8 lowerarm_l -> 9 hand_l
9 -> 10 thumb_01_l -> 11 thumb_02_l -> 12 thumb_03_l
9 -> 13 index_01_l -> 14 index_02_l -> 15 index_03_l
9 -> 16 middle_01_l -> 17 middle_02_l -> 18 middle_03_l
9 -> 19 ring_01_l -> 20 ring_02_l -> 21 ring_03_l
9 -> 22 pinky_01_l -> 23 pinky_02_l -> 24 pinky_03_l
3 -> 25 clavicle_r -> 26 upperarm_r -> 27 lowerarm_r -> 28 hand_r
28 -> 29 thumb_01_r -> 30 thumb_02_r -> 31 thumb_03_r
28 -> 32 index_01_r -> 33 index_02_r -> 34 index_03_r
28 -> 35 middle_01_r -> 36 middle_02_r -> 37 middle_03_r
28 -> 38 ring_01_r -> 39 ring_02_r -> 40 ring_03_r
28 -> 41 pinky_01_r -> 42 pinky_02_r -> 43 pinky_03_r
0 -> 44 thigh_l -> 45 calf_l -> 46 foot_l -> 47 ball_l
0 -> 48 thigh_r -> 49 calf_r -> 50 foot_r -> 51 ball_r
~~~

The receiver normalizes each quaternion and multiplies bind rotation by the transmitted local delta. It copies translations directly into Unreal transforms. Unreal convention is left-handed, Z up, centimetres. The 43.34 and 42.22 leg segments support that scale. With mirror on, root X increases toward screen right (source left), more negative Y means farther back. This is inferred from the dancers, with no camera calibration. B0 in c4 moved from about +166 to -129 cm in X. Child positions stayed constant. Feet rotate. Each ball has a field but its delta was effectively identity (vector norm below 0.000009), even when quaternion signs flipped. No independent toe flex demonstrated. Finger entries exist with enhanced hands off.

## Unreal OSC

[Raw datagram with base64 and decoded messages](dollarsmono_raw_osc.json) from the same group run. Only 39639 received packets, none on 39640 to 39643. About 30.08 bundles/s during the final group run. One pose per bundle, consistent with B0's location, no explicit subject name. Every sampled group bundle has 53 messages.

- /Dollars/Skeleton/pelvis has three floats, constant during the measured section. Use /Dollars/BoneControl/pelvis for motion.
- /Dollars/BoneControl/ has 51 suffixes in wire order below. Each has seven floats consistent with absolute XYZ in cm and quaternion XYZW. Head above pelvis, Z up, X lateral, negative Y depth. Units and rotation interpretation inferred from numeric values. No hierarchy or axis metadata. These names differ from Manny. The toe quaternion matches the foot on each side to float precision.
- /Dollars/Ext/Visibility has six unlabelled floats, unchanged throughout the measured group run. No verified per-bone confidence or foot contact.

~~~text
pelvis spine chest shoulder_l shoulder_r upperarm_l upperarm_r
lowerarm_l lowerarm_r hand_l hand_r neck head thigh_l thigh_r
calf_l calf_r foot_l foot_r toes_l toes_r
thumb1_l thumb2_l thumb3_l index1_l index2_l index3_l
middle1_l middle2_l middle3_l ring1_l ring2_l ring3_l little1_l little2_l little3_l
thumb1_r thumb2_r thumb3_r index1_r index2_r index3_r
middle1_r middle2_r middle3_r ring1_r ring2_r ring3_r little1_r little2_r little3_r
~~~

## Measurements

All times use perf_counter on one laptop. Presence timing includes the initial hold and trial interruptions. The group inset first showed the source at 12:18:03.355 Dubai time. B0 blended out of the stale pose. B1 to B4 arrived 0.37 to 0.47 s after that first visible frame. Only the uninterrupted final run was used for group pose measurements. The largest adjacent group root step was under 7 cm. At 34.78 s in c4, B0 and B1 had nearly equal X (25 and 21 cm) but depths of -199 and -360 cm. Both paths continued through the crossing. This checks continuity, not biometric identity.

Steadiness uses active Live Link samples after the hold, excluding the solo mural and invalid input. Include the brief c4 extra slot while marked present. Split on absence or gaps over 250 ms. For normalized local q form d[i] = inverse(q[i]) * q[i+1]. Average 2 acos(abs(dot(d[i], d[i+1]))) in degrees across available triples and sides. Shoulder through ankle use upperarm, lowerarm, thigh, calf and foot. For 30 Hz use shortest-path spherical interpolation at 1/30 s within each run before differencing. Native / resampled triples per side were 1085 / 1565 group, 1060 / 1527 hard and 441 / 623 solo. Interpolation itself smooths the result.

Delay uses RTMW3D X TRT tracks 2, 3 and 1 for c1, c3 and c4 against B0, B3 and B0 respectively. Reconstruct joint positions with the plugin bind rotations and local offsets. Compare wrist and elbow heights above the hip midpoint in pixels against hand and lowerarm Z above pelvis, reversing sides for mirror. Drop keypoints below 0.25. At each arrival minus candidate lag use the last sent frame. Maximize mean Pearson correlation over the four channels from -400 to 1000 ms in 10 ms steps. Peaks were 0.87, 0.79 and 0.54. Ranges show sensitivity across successive four-second sections with at least 32 packets, not confidence intervals. Include about one frame of sampling uncertainty. The c4 estimate is rough. Horizontal pelvis motion there peaks at 150 ms and both wrist channels at 200 to 220 ms. Delay includes camera buffering and any filtering. No live Unreal retargeting was tested.
