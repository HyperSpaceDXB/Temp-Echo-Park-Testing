# Echo Park | Laptop bake-off | 21 December 2026

**Five dancers.** Maxine legacy processed the group at 111.29 fps with no lookahead. Its wrists and ankles made 65 jumps over 30 cm in 5,740 steps. Maxine BPE made two but held each result for 119 frames. With detection every tenth frame, InstantHMR medium reached 27.20 fps and missed no group poses. Dollars MONO streamed all five at 20.82 Hz with about 450 ms of delay.

The laptop has an **RTX 5060 Laptop GPU with 8 GB**. The park PC has an **RTX 4090**. No laptop number can be read as a park number.

Watch the [solo](final/grid_c1_solo.mp4), [duo](final/grid_c2_duo.mp4), [group](final/grid_c3_group.mp4) and [crossing](final/grid_c4_hard.mp4) locally. The grids play at source speed, aligned to input frames. Labels show processing speed. See the [kick](stills/grid_c1_solo.jpg), [stance](stills/grid_c2_duo.jpg), [mural](stills/grid_c3_group.jpg) and [overlap](stills/grid_c4_hard.jpg).

## Measurements

**Win** means native Windows. **1, 2, 5** select solo, duo and group frames with exactly that many detections. **†** uses the tallest solo box to exclude the mural. **Group** includes all counts. **Pose** is group ms per detection, including detection for legacy and Multi-HMR. **Delay** counts future input frames. **MiB** is peak whole-GPU use across a row's runs. Dashes mean unavailable or untested.

| Variant | OS | Pose ms | 1 ms | 2 ms | 5 ms / fps | Group ms / fps | Delay | MiB | Jitter | Align R / S % | Miss % / extra | Heel / toe | Contact | Output |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| FAB-S TRT | Win | 9.1 | 18.4† | 27.8 | 50.1 / 19.97 | 53.8 / 18.57 | 0 | 3361 | 27.1 | 1.40 / 4.01 | 0.00 / 59 | both | image | points |
| FAB-S PyTorch | Win | 18.5 | - | 50.6 | 95.0 / 10.52 | 103.6 / 9.65 | 0 | 5751 | 27.1 | 1.40 / 4.02 | 0.00 / 59 | both | video | rotations |
| FAB-L TRT | Win | 34.5 | 42.1† | 73.0 | 175.3 / 5.71 | 187.1 / 5.35 | 0 | 4435 | 20.6 | 1.22 / 3.73 | 0.00 / 59 | both | image | points |
| FAB-L PyTorch | Win | 55.1 | - | 119.5 | 271.0 / 3.69 | 294.1 / 3.40 | 0 | 6351 | 20.6 | 1.22 / 3.74 | 0.00 / 59 | both | video | rotations |
| FAB-H | Win | 110.1 | - | - | 540.0 / 1.85 | 581.7 / 1.72 | 0 | 7467 | 19.2 | 1.33 / 3.67 | 0.00 / 59 | both | no | rotations |
| InstantHMR medium | Win | 7.4 | 50.4 | 62.4 | 83.9 / 11.91 | 84.6 / 11.82 | 0 | 1359 | 26.6 | 1.31 / 3.81 | 0.21 / 30 | both | no | rotations |
| InstantHMR medium-commercial | Win | 7.4 | 59.4 | 62.1 | 80.1 / 12.48 | 80.8 / 12.38 | 0 | 1357 | 29.2 | 1.67 / 4.22 | 0.21 / 30 | both | no | rotations |
| InstantHMR nano | Win | 7.1 | - | - | 81.7 / 12.24 | 82.8 / 12.08 | 0 | 1317 | 31.4 | 1.52 / 4.00 | 0.21 / 30 | both | no | rotations |
| InstantHMR filtered | Win | 6.0 | - | - | 64.1 / 15.61 | 64.5 / 15.49 | 0 | 1359 | 20.5 | 1.31 / 3.81 | 0.21 / 30 | both | no | rotations |
| RTMW3D-X | Win | 8.1 | 38.0† | 46.9 | 70.6 / 14.16 | 76.5 / 13.08 | 0 | 1725 | 48.7 | 0.78 / 4.15 | 0.21 / 205 | both | no | points |
| RTMW3D-L | Win | 6.9 | - | - | 66.4 / 15.06 | 70.2 / 14.25 | 0 | 1756 | 53.3 | 0.76 / 4.20 | 0.21 / 205 | both | no | points |
| RTMW-X 2D | Win | 6.3 | 38.0† | 43.1 | 63.7 / 15.70 | 67.4 / 14.84 | 0 | 1719 | 0.75% | self / 4.01 | 0.21 / 205 | both | no | 2D |
| Multi-HMR 2 compiled | Win | 25.4 | 140.6 | 141.4 | 148.6 / 6.73 | 149.3 / 6.70 | 0 | 2745 | 25.7 | 2.33 / 4.88 | 0.35 / 255 | both | no | rotations |
| Multi-HMR 2 | Win | 27.6 | - | - | 159.9 / 6.25 | 162.2 / 6.16 | 0 | 2761 | 25.7 | 2.33 / 4.88 | 0.35 / 255 | both | no | rotations |
| Multi-HMR 2 512 | Win | 27.6 | 130.9 | 132.0 | 142.8 / 7.00 | 142.6 / 7.01 | 0 | 2797 | 32.5 | 5.51 / 8.51 | 0.07 / 45 | both | no | rotations |
| GEM-X batch | Win | 31.8 | 129.4 | 124.5 | 189.3 / 5.28 | 187.8 / 5.32 | 0 | 5331 | 22.2 | 1.39 / 3.96 | 1.11 / 0 | toe end | no | rotations |
| GEM-X single | Win | 83.8 | - | - | 449.1 / 2.23 | 444.8 / 2.25 | 0 | 5325 | 22.2 | 1.39 / 3.96 | 1.11 / 0 | toe end | no | rotations |
| Maxine legacy34 | Win | 1.8 | 8.8 | 8.7 | 8.9 / 112.25 | 9.0 / 111.29 | 0 | 1411 | 17.1 | 2.08 / 5.23 | 0.00 / 12 | both | no | rotations |
| Maxine BPE contact | Win | 79.3 | 98.4 | 178.9 | 427.5 / 2.34 | 472.4 / 2.12 | 119 | 5371 | 8.5 | 1.62 / 4.05 | 0.00 / 179 | toe end | no | rotations |
| Maxine BPE off | Win | 79.6 | - | - | 418.0 / 2.39 | 474.1 / 2.11 | 119 | 5241 | 8.5 | 1.62 / 4.05 | 0.00 / 179 | toe end | no | rotations |
| FAB-S TRT /10 | Win | 9.0 | - | - | 47.6 / 20.99 | 48.9 / 20.43 | 0 | 3159 | 26.7 | 1.43 / 4.06 | 0.07 / 21 | both | image | points |
| InstantHMR medium /10 | Win | 5.9 | - | - | 35.9 / 27.85 | 36.8 / 27.20 | 0 | 1357 | 27.7 | 1.32 / 3.85 | 0.00 / 38 | both | no | rotations |
| RTMW3D-X /10 | Win | 8.4 | - | - | 46.0 / 21.75 | 50.7 / 19.74 | 0 | 1719 | 49.1 | 0.79 / 4.19 | 0.69 / 188 | both | no | points |
| GEM-X batch /10 | Win | 32.4 | - | - | 164.8 / 6.07 | 162.1 / 6.17 | 0 | 5339 | 21.6 | 1.33 / 3.88 | 2.08 / 0 | toe end | no | rotations |
| SAM 3D Body (saved) | Win | 374.4 | 589.3† | 922.4 | 1894.1 / 0.53 | 1932.9 / 0.52 | 0 | 5228 | 30.6 | 3.18 / self | 0.00 / 34 | both | no | rotations |
| Dollars MONO (measured differently) | Win | - | - | - | - | - / 20.82 Hz | 450 ms | 370 app | - | - | 0 active / 0 | ball only | no | rotations |

**Group quality.** Jitter averages second differences of shoulders, elbows, wrists, hips, knees and ankles in mm per frame² after linear resampling to 30 Hz within continuous tracks. Real motion contributes. The 2D row uses percent of box height. **Align R / S** measures pixel distance as a percentage of reference box height against RTMW-X 2D and saved SAM. Matches maximize box overlap one-to-one. RTMW variants share a detector.

**Miss / extra** gives the percentage of 1,440 expected dancer-frames missing and the count of unmatched poses. We followed starting boxes using Maxine BPE detector IDs, excluding later mural tracks. Four missing crossing boxes were interpolated for matching only. This favors the roster detector and cannot prove identity. [Full results](final/comparison.json) include every clip, sample counts, per-track values and motion with and without extras. The table excludes extras from motion and alignment.

## Five questions

**1. What runs?** All six harness trackers ran without Docker. Fast FAB-S/L, InstantHMR and RTMW used TensorRT pose graphs. Multi-HMR 2 at 512 beat compiled 768 on group speed. GEM-X used FP16 and Maxine its SDK. SAM is the saved offline run. MONO used Live Link.

**2. What fits in a frame?** Only legacy fit 33.3 ms at five people. It peaked at 1,411 MiB and its group 95th percentile was 15.0 ms. InstantHMR medium with sparse detection averaged 36.8 ms with a 68.9 ms 95th percentile. GEM-X batching cut 444.8 ms to 187.8 ms. FAB-H peaked at 7,467 MiB.

**3. What comes back?** FAB, InstantHMR and SAM expose 70 landmarks. InstantHMR rotation controls need rig decoding. RTMW gives 133 scored points with relative depth on 3D. Multi-HMR has 163 bones, mesh foot points and fixed local foot rotations. GEM-X and BPE give 77 joints, legacy 34. Toe end approximates the big toe. FAB-S/L, RTMW and Maxine supply visibility or joint scores. BPE exposes no contact scores. All harness paths except BPE are causal. MONO sends 52 transforms without confidence. Its lookahead is unknown.

**4. What breaks in motion?** The crossing cost BPE four poses, Multi-HMR 512 eight, InstantHMR and compiled Multi-HMR ten, FAB eleven, RTMW twelve, GEM-X and SAM thirteen, and legacy 21. On back turns [RTMW](rtmw3d.md) kept shoulder order but the hidden toe wandered. [InstantHMR medium-commercial](instanthmr.md) missed the kick and [FAB](fab.md) flipped shoulders. SAM also missed a blurred foot.

**5. What can break on a clean PC?** TensorRT engines need rebuilding. FAB needed a local decoder configuration, InstantHMR a matching CUDA body graph and RTMW the right cuDNN DLLs and toe labels. Maxine needs matched engines, GEM-X needs SOMA assets and Warp builds, Multi-HMR needs Anny and Windows Triton for compilation. SAM needs gated weights. MONO used a 960x540 virtual camera.

## FAB with rotations and contact

TensorRT returns image contact scores but omits human rotations and video contact features. PyTorch copied 127 rotation matrices per detection and ran the causal contact GRU on the CPU. Duo / group ms rose from 27.8 / 53.8 to 50.6 / 103.6 for S and from 73.0 / 187.1 to 119.5 / 294.1 for L. This includes the backend change.

Group speed in m/s with video contact on / off at a 0.5 threshold was 0.90 / 1.56 for S heels and 0.90 / 1.54 for toes. L measured 0.72 / 1.50 and 0.73 / 1.52. A planted foot can still move relative to the pelvis.

## Detection every tenth frame

Rows marked /10 detect on frames 0, 10, 20 and so on. Between detections, boxes span the previous pose's points plus 10% on each side. Losses compare the same dancer and frame.

- FAB-S fell from 53.8 to 48.9 ms. One dancer lost one frame. Extras fell from 59 to 21.
- InstantHMR medium fell from 84.6 to 36.8 ms. No new misses, three recovered. Extras rose from 30 to 38.
- RTMW3D-X fell from 76.5 to 50.7 ms. One dancer lost eight frames, one recovered. Total misses rose from three to ten.
- GEM-X fell from 187.8 to 162.1 ms. Two dancers lost 17 frames, three recovered. Total misses rose from 16 to 30.

## Dollars MONO, measured differently

The [quiet repeat](dollarsmono.md#repeat-run-on-a-quiet-gpu) recorded all five slots for 434 updates each during active streaming. Feed-to-packet delay was 450 ms for five (410 to 490 across sections), 200 ms solo, 230 ms duo and roughly 260 ms at the crossing. Memory is application-only. The solo mural persisted. A third slot lingered for 0.78 seconds at a loop change. Packet gaps exceeded ten seconds. Rotation jitter in degrees is not comparable to position jitter.

## What surprised us

BPE returned 169 of 288 group frames during input. The last 119 required draining the queue. This adds 3.97 to 4.96 seconds at the [source rates](../clips/CLIPS.md). InstantHMR filtering cut group jitter from 26.6 to 20.5 without changing 2D points. Detector time also changed from 46.9 to 34.0 ms, so the timing difference cannot be attributed to filtering.

## What we still do not know

There is no calibrated 3D truth or measured floor contact. Both references make mistakes. Green-room tracking and camera-to-screen delay with Unreal remain untested.

**Run record.** The MONO lock cleared after six minutes. All 63 retained runs started with Unreal closed, MONO open after capture and 356 MiB used in `nvidia-smi`. The harness sampled about 608 MiB after startup. We repeated 15 measurements for possible outside GPU load. [Run folders](final/) record checks and commands. Some adapters always flag sharing. [Timings](../common/measure.py) include detection, pose and CPU transfer after 20 warm-up frames, excluding drawing and video I/O. [Comparison code](../common/compare.py) and [grid code](../common/grids.py) use local poses and overlays.
