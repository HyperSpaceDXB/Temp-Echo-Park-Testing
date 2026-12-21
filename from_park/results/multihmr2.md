# Multi-HMR 2.b | Job 0006

**Runs natively on Windows 11. Keep as reserve.** IDs survived crossings, poses dropped out. Compiled group speed reached 3.4 fps in the alternating test against 24 fps video.

## Speed and memory on the RTX 5060 Laptop

Mean ms/frame by dancer count, frames 20–287. Clips and variants alternated with separate trackers to spread GPU contention. Times include preprocessing through CPU transfer, tracking and joint mapping.

| FP16 autocast | 1 solo | 2 duo | 5 group | Group p95 | Group ms/detection | Peak process MiB |
|---|---:|---:|---:|---:|---:|---:|
| mhmr2, 768 | 327.7 | 318.0 | 338.1 | 889.6 | 57.5 | 2,158 |
| mhmr2-compiled, 768 | 286.7 | 298.1 | 293.9 | 860.2 | 49.9 | 2,182 |
| mhmr2-512 | 303.6 | 298.3 | 301.4 | 820.9 | 58.4 | 2,190 |

Default group cost rose **3.2%** over solo. The network always uses 100 queries. Body decoding and tracking vary. Below 4 GiB device use (85 rounds), means were 208.9 / 195.5 / 198.9 ms. Separate full runs ranged from 198.0 solo to 568.8 group. All shared the GPU.

The [solo](stills/multihmr2_c1_solo_0.jpg) had extra detections on 274/288 frames. Exactly 1 / 2 / 5 detections gave 234.1 / 318.6 / 407.2 ms at default across 14 / 267 / 57 frames with unequal load. [Timing and memory](multihmr2_timing.csv).

About 2.1 GiB dedicated per process should fit beside the editor's recorded 2.7 GB on 8 GB. The editor was closed. Whole-device use reached 8,082 of 8,151 MiB with other jobs.

## Motion and overlap

- **Group.** Four IDs persisted. The rear dancer vanished on 93–94, 97–98 and 102, then recovered the same ID. [Frame 98](stills/multihmr2_c3_group_98.jpg) counts the mural instead. Frame 101 duplicates the rear dancer. At 512 the lead vanished on 104. Counts exceeded five on 224 frames at 768, 34 at 512 and 28 with InstantHMR medium.
- **Hard.** Default lost the rear pose on 227–230 and 350–355. [One body](stills/multihmr2_c4_hard_229.jpg) remains at the crossing. [Both IDs return](stills/multihmr2_c4_hard_231.jpg). No persistent merge. InstantHMR medium also lost ten frames and changed IDs. At 512 the gaps totalled eight frames. Shoulder, hip and ankle ordering held through the back turn on 38–79.
- **Feet.** The solo kick was missed and the right ankle jumped 471 px at 281. Median planted left ankle/heel/big-toe movement on duo 102–118 was 2.1/2.1/2.3 px at 768 and 3.0/3.0/3.6 at 512.

## Output and setup

Causal Anny output has 163 bones, internal 6D rotations and resolved 4 x 4 transforms. Ankle and toe pivots exist. Heels and toe tips come from mesh weights. Foot, toe, head and neck local rotations are fixed. No contact or joint confidence. [Format and order](samples/MULTIHMR2_OUTPUT.md) | [Raw frame](samples/multihmr2_raw_frame.json)

Anonymous setup needs CUDA PyTorch, DINOv3 code and an Anny cache build. Triton for Windows took 55.59 s on the cold first frame. [Setup and NAVER non-commercial licence for code and weights](../multihmr2/SETUP.md)
