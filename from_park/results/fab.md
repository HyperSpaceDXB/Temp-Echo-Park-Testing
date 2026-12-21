# FAB on Windows 11 | Job 0003 | 21 Dec 2026

**Both variants ran natively on the 8 GiB RTX 5060 Laptop.** S was faster. L gave steadier wrists and ankles. Neither sustained 24 fps with five people. The GPU was shared, so repeat alone before choosing. FAB-H also fit for a 24-frame, one-box PyTorch smoke test. H lacks contacts and visibility.

| Mean, ms | Pose/person | Detect/frame | Total/frame | Solo | Duo | Group | Crossing | Peak MiB, process / GPU |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S | 11.9 | 8.7 | 41.0 | 34.0 | 39.2 | 56.4 | 36.2 | 2,754 / 5,952 |
| L | 38.1 | 8.0 | 111.2 | 88.7 | 87.0 | 199.2 | 83.6 | 3,828 / 7,198 |

Clip columns give mean total ms/frame. Each variant processed 1,296 frames at 1080p. After 20 warm-up frames per clip, we timed 1,216 frames and 3,292 detections. Synchronized totals include tracking and CPU copies, excluding drawing and I/O. Peaks use Windows dedicated memory sampled every 150 ms and NVML GPU totals.

| Matched group frames, ms/frame (p95) | 1 person | 2 people | 5 people | Peak process MiB |
|---|---:|---:|---:|---:|
| S | 23.1 (32.7) | 30.6 (34.7) | 57.5 (85.5) | 3,134 |
| L | 51.3 (74.1) | 89.0 (126.2) | 261.6 (299.5) | 4,454 |

One FP16 TensorRT detector pass per image. Each BF16/FP32 TensorRT body pass batches 1, 2 or 5 crops. Other counts split across available engines. Matched test used the same 100 frames (c3, 20 to 119), rotating crop counts, including detection, excluding tracking. All three engines stayed resident. Full clips loaded only the batches needed. GPU load varied, especially on L.

**Quality.** Both tracked the [duo](stills/fab-s-c2_duo-90.jpg) throughout. Median wrist/ankle deviation from the adjacent-frame midpoint was 10.5/7.3 mm for S/L there and 28.6/21.5 mm in the [group](stills/fab-l-c3_group-0.jpg). This rough jitter measure includes real motion. Both counted the [mural](stills/fab-s-c1_solo-15.jpg) as a person throughout the solo and flipped shoulders during the kick around frame 282. The group had extra boxes on 57 frames. Both followed back turns but lost one dancer on 11 [crossing](stills/fab-l-c4_hard-228.jpg) frames. Nearest-box IDs changed after overlap.

**Live output.** The 70 landmarks include ankles, heels, big toes and small toes. JSONL keeps 19 joints, pelvis-relative metres, pixels and visible probability. No FOV required. By default the principal point is centred and focal length equals the image diagonal (2,203 px). S/L return planted and any-touch probabilities for each heel, toe, hand and knee immediately. JSONL keeps four planted foot values, zero lookahead. The optional causal GRU matched full-track probabilities within 0.000001 over 24 live steps. FAB's video script runs it later on tracks of at least four frames. It needs features absent from this TensorRT export.

**Integration.** The [raw frame](samples/fab_raw_frame.json) and [FK notes](samples/FAB_OUTPUT.md) include 204 MHR parameters and 127 joint transforms from PyTorch. Standard TensorRT export omits human rotations. [Setup](../fab/SETUP.md) required Windows-specific build fixes, public MHR and G1 assets and an independent config for all variants. The SAM config returned HTTP 401, so stock parity is unverified. Without registered SMPL assets we got no SMPL fit, SMPL mesh or hip-anchored dense surface. Released weights are for research and non-commercial use only. [Clip credits](../clips/CLIPS.md).
