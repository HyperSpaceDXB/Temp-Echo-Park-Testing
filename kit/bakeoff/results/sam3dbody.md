# SAM 3D Body offline reference | 21 Dec 2026

**Native Windows 11, RTX 5060 Laptop 8 GB. One dancer took 0.589 s/frame and five took 1.894 s/frame.** This is Fast SAM 3D Body with Meta DINOv3-H+, full body and hand refinement, 512 crops, BF16 backbone and FP32 decoder. MoGe2-L estimates the fixed lens from frame 0. YOLO11m-pose detects people every frame. No lookahead.

| Final run | Timed frames | Mean / p95 seconds per frame | Pose ms/person | PyTorch / whole GPU peak MiB |
|---|---:|---:|---:|---:|
| Solo, tallest box only | 80 | 0.589 / 0.612 | 574 | 2900 / 3598 |
| Solo, both detections | 268 | 0.926 / 0.968 | 454 | 3034 / 3832 |
| Duo | 340 | 0.922 / 0.961 | 452 | 3034 / 3832 |
| Group, all detections | 268 | 1.933 / 2.226 | 374 | 3576 / 5228 |
| Crossing | 340 | 0.915 / 0.970 | 457 | 3034 / 3836 |

All 1,296 source frames retained. Times include detection, pose and CPU transfer after 20 warm-up frames per run. No video I/O or drawing. GPU baseline 438 MiB. PyTorch counts allocated tensors only. Group frames with exactly five detections averaged 1.894 s (237 timed, p95 1.948 s). During GPU contention, the earlier every-third-frame pass averaged 2.708 s for five. The one-person control used the first 100 solo frames because the unfiltered detector always included a mural.

## Where comparisons can mislead

- [Solo 284](stills/sam3dbody_c1_solo_284.jpg). The fast kick blurs and the right big toe lands near the hip in the overlay. It jumps 308 pixels from 284 to 285. Ignore the mural track.
- [Duo 263](stills/sam3dbody_c2_duo_263.jpg). Both dancers stay detected throughout. The right dancer's feet flick up inside her skirt while her real feet remain planted. Her left toe jumps 76 pixels from 265 to 266.
- [Group 264](stills/sam3dbody_c3_group_264.jpg). A painted player near the hoop gets a skeleton. Six boxes occur on 34 frames. Match dancers by position and exclude extra boxes before scoring.
- [Crossing 229](stills/sam3dbody_c4_hard_229.jpg). Only one person survives overlap on 227-231 and 348-355. Track 2 returns as 3 after the first crossing. The foreground feet land on the shins at 229. Back to camera at 263, the torso stays aligned but the right foot slides inward off the leg.

Use visible joints as a reference and flag missed people, artwork and hidden feet separately. Agreement cannot establish 3D accuracy without ground truth.

The 70 landmarks include ankles, heels and both big and small toe tips. No foot contact or joint confidence. The common 19 points omit small toes. The raw output includes 127 global rig rotations. See [sample fields](samples/SAM3DBODY_OUTPUT.md) for the hand-refinement caveat. [Setup](../sam3dbody/SETUP.md) requires gated weights and a first-run Torch Hub download. No Docker or custom CUDA build was needed.

