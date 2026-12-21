# Echo Park | Laptop bake-off | 21 December 2026

The laptop has an **RTX 5060 Laptop GPU with 8 GB**. The park PC has an **RTX 4090**. No laptop number can be read as a park number.

## How to read the measurements

The solo, duo and group have one, two and five dancers. A fourth clip has two dancers crossing. Each clip is 12 seconds at 1080p. Solo and group run at 23.976 fps, duo and crossing at 30. The timings include detection, pose and transfer to the CPU. They skip the first 20 frames of each run and exclude video decoding, drawing and saving. The frame times include work on false detections. Pose time per person divides group pose time by the number of detections. Legacy and Multi-HMR include detection in that cost.

Added delay counts future input frames. Zero still leaves computation, capture, buffering and display time. The grid videos play at source speed, with each pose placed back on the frame it describes. Their labels give processing throughput. See [clip details](../clips/CLIPS.md) and [measurement code](../common/measure.py).

## What surprised us

InstantHMR medium took 46.9 ms just to find people in a group frame, over half its 84.6 ms total. Maxine BPE held results for exactly 119 inputs. At the source rates that adds 3.97 to 4.96 seconds even if processing keeps up. On the group, 169 poses per track could be returned during input and 119 frames came out only when the queue was drained.

## Dollars MONO, measured differently

The [quiet repeat](dollarsmono.md#repeat-run-on-a-quiet-gpu) measured 20.82 Live Link updates per second for each of five people. All five slots were present for 434 updates each during active streaming. Estimated feed-to-packet delay was 450 ms in the group (410 to 490 across sections), 200 ms solo, 230 ms duo and roughly 260 ms at the crossing. These include buffering and filtering. The internal processing time is unknown.

The solo mural persisted. A rear dancer hesitated for 0.13 seconds while hidden and a third slot lingered for 0.78 seconds at a loop change. Packet gaps exceeded ten seconds in some clips. The measured left ankle drifted 4.2 to 5.7 cm during the duo stance, sensitive to delay correction. The group elbow rotation second difference was 6.03 degrees per frame squared at 30 Hz. Rotation changes cannot be compared directly with the position changes below.
