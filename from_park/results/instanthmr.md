# InstantHMR | Job 0004

InstantHMR ran natively on Windows 11 and the RTX 5060 Laptop GPU with ONNX Runtime CUDA and TensorRT. The fastest measured five-detection run averaged **90.1 ms**, or 11.1 fps. The group clip runs at 23.98 fps.

## Timing

All 32 runs used fit 2, RF-DETR medium every frame, and a six-person cap. Mean milliseconds exclude 20 warm-up frames and video I/O. The stage columns use the group clip. The graph includes host transfers. Pose adds cropping and the CUDA body graph. Timings are indicative under shared GPU load.

| Runtime and variant | Graph/person | Full pose/person | Detector/frame | 1 person | 2 people | 5 people |
|---|---:|---:|---:|---:|---:|---:|
| ORT CUDA medium | 12.9 | 17.5 | 70.7 | 93.4 | 129.3 | 157.9 |
| ORT CUDA medium-commercial | 11.1 | 14.7 | 49.8 | 74.3 | 85.4 | 123.7 |
| ORT CUDA nano | 9.9 | 13.5 | 46.8 | 68.9 | 84.3 | 114.0 |
| ORT CUDA medium-filtered | 12.0 | 15.8 | 49.5 | 92.4 | 103.2 | 127.2 |
| TensorRT medium | 9.1 | 12.9 | 66.2 | 66.4 | 79.7 | 134.2 |
| TensorRT medium-commercial | 5.3 | 8.8 | 46.3 | 69.7 | 71.0 | 90.1 |
| TensorRT nano | 5.9 | 9.7 | 50.3 | 73.7 | 72.6 | 100.1 |
| TensorRT medium-filtered | 5.1 | 8.8 | 49.0 | 65.7 | 71.8 | 93.0 |

The count columns use solo, duo and group frames with exactly that many detections. Medium five-detection p95 was 201.0 ms on CUDA and 243.2 ms on TensorRT (239 timed frames per run). The short TensorRT probe averaged 98.7 ms. CUDA rechecks averaged 113.7 ms with fit 2 and 124.8 ms with fit 1. Detection alone exceeded the clip's frame budget, so the comparison kept fit 2.

Peak dedicated process VRAM was 792 MiB on CUDA, 752 MiB with cached TensorRT engines, and 1,398 MiB during a cold build. Peak device use was 8,019 MiB on CUDA and 7,293 MiB on TensorRT.

## Motion and output

- Medium followed visible legs and torso through back turns. The rear dancer disappeared on hard frames 227 to 230 and returned with a new track. The detector found six boxes on 28 group frames, including a court mural at frame 40. [Crossing](stills/instanthmr_crossing.jpg) · [Group](stills/instanthmr_group.jpg)
- Medium-commercial and nano lost the solo high kick. Commercial also put occluded duo feet below the floor. Commercial and medium differed by 25.9 px on solo, 13.6 on duo, 10.8 on group and 11.8 on hard, averaged over wrists and foot points. Solo frame 280 reached 400 px. [High-kick comparison](stills/instanthmr_commercial.jpg)
- One Euro left 2D pixel-identical. The projected 3D changes were subtle. Median wrist and foot second differences fell 20 to 31% across clips, though solo RMS rose from 113.9 to 116.9 mm/frame² around the large kick errors. Estimated lag was 9.4 to 10.2 ms (0.23 to 0.31 frame), with zero lookahead. [Projected 3D comparison](stills/instanthmr_filter.jpg)
- Causal output includes 70 2D and 3D landmarks with ankles, heels and both toe tips per side, a 204-channel MHR pose, 45 shape coefficients, camera translation and mesh. Local joint quaternions require rig decoding. The export omits foot contact and per-joint confidence. [Output contract and joint order](samples/INSTANTHMR_OUTPUT.md) · [Raw frame](samples/instanthmr_raw_frame.json)

## Setup

All weights downloaded anonymously. Clean Windows needs the CUDA 12.8 PyTorch wheel, ONNX Runtime 1.26, a Blackwell-capable driver and the pinned weights. TensorRT also needs NVIDIA's Windows libraries wheel and a first engine build. [Setup and commands](../instanthmr/SETUP.md)
