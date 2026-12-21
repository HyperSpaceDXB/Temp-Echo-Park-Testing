# RTMW3D bake-off (Job 0005)

RTMW3D runs natively on the RTX 5060 Laptop GPU. On 92 warmed group
frames with five detections, X averaged **22.2 ms/person and 147.9 ms/frame
on CUDA**, and **11.1 ms/person and 99.9 ms/frame with TensorRT pose**.
Frame p95 was 216.8 ms and 123.9 ms respectively. YOLOX stayed on CUDA.

## Timing and memory

Each cell is detector / pose per person / total in ms. Counts are actual
detections on the hard, duo and group clips (12, 340 and 92 timed frames).

| Pose model and provider | One crop | Two crops | Five crops |
|---|---:|---:|---:|
| X CUDA | 38.5 / 22.4 / 60.9 | 29.9 / 18.8 / 67.6 | 36.9 / 22.2 / 147.9 |
| L CUDA | 135.7 / 23.8 / 159.5 | 35.0 / 18.2 / 71.4 | 36.7 / 19.0 / 132.0 |
| 2D CUDA | 50.1 / 24.1 / 74.3 | 47.9 / 23.3 / 94.6 | 45.8 / 21.5 / 153.4 |
| X TensorRT | 54.7 / 11.2 / 65.9 | 37.8 / 9.7 / 57.2 | 44.4 / 11.1 / 99.9 |
| L TensorRT | 48.0 / 11.4 / 59.4 | 48.1 / 9.2 / 66.4 | 42.9 / 9.9 / 92.5 |
| 2D TensorRT | 29.7 / 6.2 / 36.0 | 29.2 / 6.1 / 41.5 | 29.9 / 6.1 / 60.3 |

The solo one-crop comparison took 25.5 ms/person and 76.5 ms/frame on
CUDA, and 266.4 ms/person and 522.0 ms/frame on CPU.
The X group's whole-GPU baseline/peak was 2,969/7,009 MiB on CUDA and
4,226/6,431 MiB with TensorRT pose. Windows sampled 934 MiB for the
CUDA X one-crop process and 1,118 MiB for the TensorRT X group process.
Other bake-off jobs shared the GPU. All three exports rejected a batch
of five crops. Timing excludes the first 20 frames. X group foot points
under the two providers differed by 1.6 px and 0.76 cm in relative Z at p95.

## Output and quality

- RTMW3D yields 133 points with per-joint scores, including heels and big
  toes. The harness exports 19 named joints. Inference is causal and
  outputs neither rotations nor foot contact. The overlay uses direct X/Y
  in image pixels.
- The 3D depth head gives nominal metres relative to the midpoint of the
  hips, with **7.55 mm per bin**. The adapter back-projects image X/Y using
  assumed camera intrinsics and a 5.14 m root distance, then subtracts
  pelvis XYZ. Axes point right, down and away from camera. Treat absolute
  body scale as low confidence. Relative depth can still jump on turns or
  under occlusion. [Decode and camera assumptions](../rtmw3d/SETUP.md#coordinates).
- On the planted left foot in the duo (frames 102 to 118), X's median
  frame-to-frame movement was **1.08 / 1.31 / 1.16 px** for ankle, heel and
  big toe. In the back-facing hard segment (53 to 79), the corresponding
  RMS spread was **2.57 / 2.18 / 8.64 px**. The obscured toe wandered far
  more than the heel and ankle. The reconstructed heel-to-toe direction
  changed by **15 degrees (X) and 46 degrees (L) per frame at p95**.
- During the hard clip's back-facing frames 38 to 79, shoulder, hip and ankle
  image ordering stayed correct in both 3D variants. During the side-on
  pass (101 to 150), X kept the near shoulder's depth order in 50/50 frames.
  L kept it in 44/50 and sometimes reversed depth by up to 25 cm. The
  nearer/farther ordering can flip while the image labels stay consistent.
  YOLOX detected the court mural on the outdoor clips and lost the rear
  dancer at the hard crossing. The shared tracker assigned a new ID on
  re-entry.
- RTMW-X 2D had no consistent visible alignment advantage. Its planted
  toe was a little closer to the visible tip in the duo, but it put the
  hidden right foot onto the planted left foot around frames 106 to 118.
  The three models gave similar visible outlines in the side-on pass.

The clean-PC risks were the overlapping CPU and GPU ONNX packages,
cuDNN DLL discovery, and the older export with bad toe labels. TensorRT
adds a 1.63 GB wheel and an eight-minute first X engine build on this
laptop. [Setup and exact commands](../rtmw3d/SETUP.md).

[Solo](stills/rtmw3d-c1_solo.jpg) | [Duo](stills/rtmw3d-c2_duo.jpg) |
[Group](stills/rtmw3d-c3_group.jpg) | [Crossing](stills/rtmw3d-c4_hard.jpg)
