# GEM-X Body Pose | Job 0011 | 21 Dec 2026

**Native Windows 11, too slow for five live dancers on the RTX 5060 Laptop.** On full-clip frames with five detections, batched pose averaged **31.6 ms/person** or **157.8 ms/frame**. Detection and tracking brought this to **188.7 ms/frame** (5.3 fps, p95 205.2 ms). Pose alone used 4.7 times the 30 fps budget.

## Timings in milliseconds

Median columns give **pose/person, pose/frame, total/frame** from the last paired test (frames 20–49, alternating order). Full-run means use every exact-count frame after 20 warm-ups. Total includes YOLOX-m, tracking, crops, SOMA geometry, projection and CPU copy. CUDA synchronized, video I/O excluded.

| People | Batch median | Single median | Full-run mean total, batch / single |
|---|---:|---:|---:|
| [1 solo](stills/gemx_c1_solo_15.jpg) | 96.4 / 96.4 / 126.0 | 89.5 / 89.5 / 119.4 | 763.8 / 261.0 (266 frames) |
| [2 duo](stills/gemx_c2_duo_90.jpg) | 49.4 / 98.9 / 130.3 | 82.7 / 165.4 / 195.6 | 248.7 / 331.4 (340) |
| [5 group](stills/gemx_c3_group_46.jpg) | 32.6 / 163.0 / 192.3 | 84.8 / 424.1 / 451.5 | 188.7 / 647.2 (252) |

Batching cut median five-person latency 57%. **Shared GPU stalls skew means**, even for identical solo code. Two other paired tests averaged 576 and 831 ms batched for five. Remeasure alone. FP16 peaked at 3,444–3,447 MiB in PyTorch. Windows sampled 4,718 MiB dedicated for the process. GPU peaks reached 8,091 MiB.

**PyTorch only.** TensorRT news covers old GEM. Published ViTPose ONNX serves Motion. On five fixed crops, FP32 / FP16 / compiled FP16 medians were 689 / 164 / 140 ms, means 1,179 / 164 / 363 ms. FP16 saved 1,789 MiB. Compilation cost about 100 s for five and cut median latency 15%. Load varied too much to establish isolated gains.

## Pose and tracking

- Causal DINOv3 ViT-H/16+, one 256² crop per box. Python defaults to centred pinhole, focal length max(width,height). CLI box JSON needs explicit intrinsics.
- [Raw frame](samples/gemx_raw_frame.json) and [rig](samples/GEMX_OUTPUT.md). Hips plus 76 local rotation matrices, shape, translation and geometry in metres. Foot, ToeBase, ToeEnd (big toe proxy). No heel, contact or joint confidence.
- Across c1–c4, ankle-to-tip direction changed 22.6°, 8.7°, 18.8°, 14.0° per frame at p95. Toe deviations from the adjacent-frame midpoint reached 83, 42, 71, 57 mm at p95, including real movement. The solo kick showed a 70° foot jump at frame 281.
- Back turns looked plausible. Five tracks in 272/288 group frames. The [crossing](stills/gemx_c4_hard_225.jpg) lost the rear dancer at 226–231 and 349–355, changing ID twice.
- [Windows setup](../gemx/SETUP.md) needed public downloads, CUDA PyTorch, cached YOLOX-m, matching SOMA 0.3.3 data and Warp compilation. The box-bottom filter suppresses the mural but limits framing.
