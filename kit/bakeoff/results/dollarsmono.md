# Dollars MONO live | 21 Dec 2026 | Job 0008a

**Five of five** in the usable group segment. Each subject sent 219 Live Link poses in 10.48 s (20.82 Hz). The lead dancer's arm delay was about **410 ms** (380 to 480 ms across sections). Three other jobs shared the GPU. All speeds are indicative. Use Live Link for multiple people. Only one OSC skeleton arrived.

Native Windows trial 261203, RTX 5060 Laptop. Python sent 1080p at source rate, held frame zero 3 s and played each clip three times. MONO accepted mirrored 960x540 after 720p failed. See [lead settings](../dollarsmono/LEAD_NOTES.md), [setup](../dollarsmono/SETUP.md) and [wire format, methods and samples](samples/DOLLARSMONO_OUTPUT.md). The UI's 60 FPS does not measure tracking. Internal inference time, lookahead and per-person compute cost are unknown.

## Presence and timing

Seconds start at the first send including the hold. B0 is the unsuffixed subject. Rates count arrival intervals in active runs. Memory is Windows dedicated usage for Dollars_MONO alone, sampled each second, median / peak in MiB.

|Take in order|Real people|Observed presence and first arrivals|Live Link Hz per subject|Delay in ms, section range|Memory (samples)|
|---|---:|---|---|---|---|
|c2 duo|2|Invalid. One unrelated frozen figure throughout. No dancer timing or stance measurement possible.|20.83 stale B0|Unavailable|437 / 437 (39)|
|c3 group|5|Clip first visible at 17.26. B0 already present, pelvis starts changing at 17.30. B1 and B2 at 17.63, B3 at 17.68, B4 at 17.74. All five present on every update after the pause.|20.82 each|410 (380 to 480)|454 / 454 (38)|
|c4 hard|2|B0 at 0.10, B1 at 0.25. B2 replaces B1 across silence. Three flagged present at 27.37 to 28.16, then B0 and B1.|20.74 to 21.00|About 200 (200 to 420), weak on turns|455 / 463 (38)|
|c1 solo|1|B0 at 0.10, false B1 on mural at 0.30. Both persist during playback whenever packets arrive.|21.25 each|200 (180 to 200)|455 / 455 (38)|

**Trial pauses.** The first duo packets arrived at 6.61 s. Subsequent measured silences were 27.40 to 38.23 (duo), 17.73 to 28.58 (group), 9.33 to 20.15 (hard), 0.80 to 11.65 (solo), with solo silent again after 32.45. Both protocols paused together. Complete runs lasted about 20.8 s on and 10.8 s off, a cycle near 31.6 s. No other gaps over 60 ms in the measured continuous group segment. Identity during silence is unknown.

**Crossing.** B0 stays closer and crosses in front both times visible in UDP. The other dancer changes slot between loops. B2 lingers nearly still for 0.79 s after B1 returns at the loop reset. No clear two-way swap at the crossing or in continuous group data. The extra slot could create a third dancer. Solo also needs a way to reject the mural.

## Mean rotation second difference, degrees per frame squared

Each cell gives native / 30 Hz. Both sides pooled. Real motion contributes to these values. Group elbows change most abruptly.

|Clip|Shoulder|Elbow|Hip|Knee|Ankle|
|---|---:|---:|---:|---:|---:|
|c3|9.27 / 4.10|14.84 / 6.59|1.97 / 0.90|3.06 / 1.40|2.73 / 1.24|
|c4|2.58 / 1.16|4.17 / 1.88|1.77 / 0.79|3.25 / 1.47|2.80 / 1.26|
|c1|5.70 / 2.63|8.63 / 3.94|4.16 / 1.92|6.02 / 2.80|4.91 / 2.23|

[12 paired stills](stills/) use the nearest window grab to each send, within 18 ms, with no delay correction. Moving figures verified in c1, late c3 and c4, including [back turn](stills/dollarsmono_c4_hard_060.jpg) and [crossing](stills/dollarsmono_c4_hard_228.jpg). Duo stills hide the unrelated webcam inset. Raw c2 and early c3 recordings contain that preview. Keep local. Repeat c2 with the camera showing the feed before GO to measure left foot drift at frames 102 to 118.

## Repeat run on a quiet GPU

Job 0013, 21 Dec 2026, 14:26 to 14:29 Dubai. **Five people still cost about 450 ms of delay.** The shared run measured 410 ms and the section ranges overlap. Freeing the GPU did not resolve the delay. All four clips were valid. The window retained a camera error banner, but its inset, figures and incoming poses followed the clips.

Only Dollars_MONO (PID 60552) appeared in five NVIDIA snapshots. Before standby the RTX 5060 used 83 of 8,151 MiB at 15% utilization and no process exceeded 200 MiB dedicated. During capture only MONO exceeded 200 MiB. Its median / peak MiB by clip were 364 / 368, 366 / 366, 366 / 370 and 366 / 366 in capture order (39, 38, 38, 38 samples). No other tracker was visible. Local evidence is in `out/live2/gpu.txt`, `dedicated.txt` and each clip's memory.csv.

### Presence and timing

The standby duo triggered capture after two subjects changed pose. Each feed held frame zero for 3 s then ran three loops. Times below start at the first hold frame. First arrival means the first present flag after feed start, which can include a blended prior pose. Counts are real people followed by extras. Rates pool intervals within active runs for each subject. Delay is in ms with the four-second section range in parentheses.

|Clip (people in source)|Shared subjects and first arrival (s)|Quiet subjects and first arrival (s)|Shared / quiet Hz per subject|Shared delay|Quiet delay|
|---|---|---|---|---|---|
|c2 duo (2)|Invalid, stale B0 at 6.61|2, B0 at 0.115 and B1 at 0.299|20.83 stale / 20.74 both|Unavailable|230 (160 to 310)|
|c3 group (5)|5, B0 moving at 17.30, rest 17.63 to 17.74|5, all at 9.43, already visible by 0.66|20.82 / 20.82 each|410 (380 to 480)|450 (410 to 490)|
|c4 hard (2)|2 plus brief duplicate, B0 at 0.10 and B1 at 0.25|2 plus brief duplicate, both at 1.13, visible by 0.37|20.74 to 21.00 / B0 20.56, B1 20.60, B2 20.41|200 (200 to 420)|260 (210 to 460)|
|c1 solo (1)|1 plus mural, B0 at 0.10, B1 at 0.30|1 plus mural, B0 at 0.096, B1 at 0.295|21.25 / 20.43 each|200 (180 to 200)|200 (190 to 210)|

**Dropouts and identity.** Both streams paused together again. Live Link gaps in seconds were c2 7.25 to 18.09, c3 start to 9.43 and 30.22 to end, c4 start to 1.13 and 21.92 to 32.74, c1 13.62 to 24.48. These match the trial cycle. Within active runs the longest present-subject interval was 59 ms. Duo slots reversed between standby and restart, then stayed consistent. All five group slots were present for 434 updates each with no pelvis step over 8 cm. The solo mural persisted again. No clear two-way swap or missing dancer during continuous playback after acquisition. Identity across silence cannot be established from packets. OSC again carried one 53-message bundle per update at about 30 Hz on 39639.

**Crossing, c4 frames 225 to 232.** [Frame 228, loop 3](stills/dollarsmono2_c4_hard_228.jpg) shows B0 striding left in the mirrored view in front of B1. B0 moved from X +35 to 0 cm. B1 nearly held its pose for 0.13 s around X +22 cm while hidden, then caught up moving right. At 228 their depths were -197 and -362 cm. Loop 1 showed the same hesitation. During the loop 2 trial gap the window showed B0 and B2 continuing through each other. As in the first run, the rear dancer changed slot at a loop boundary. This time B2 appeared at 15.405 s while B1 lingered almost stationary until 16.187 s (three present for 0.78 s versus 0.79 s before). B1 was back after the pause.

**Planted foot, c2 frames 102 to 118 inclusive.** The first run had no valid measurement. For the source-left dancer (B0), the person's left maps to mirrored foot_r and ball_r. Reconstructed 3D positions include pelvis travel and use the plugin hierarchy, since child offsets alone are constant. At +230 ms each loop supplied 12 poses. First-to-last ankle drift was **4.20, 4.22 and 5.72 cm**, ball drift 4.37, 4.41 and 5.48 cm. Median ankle step was 0.41, 0.34 and 0.59 cm respectively. Alignment matters near lift-off. At +160 and +310 ms the ankle drift ranges were 2.17 to 2.45 and 10.29 to 11.39 cm respectively. Scale is inferred, with no heel or contact signal.

**Delay method.** Same [mirrored arm correlation and plugin reconstruction](samples/DOLLARSMONO_OUTPUT.md) as before, using present packets after 3.6 s. RTMW3D X TRT track / Live Link slot in table order was 1/B0, 3/B2, 1/B0, 2/B0. Peak mean correlations were 0.89, 0.77, 0.55 and 0.87. The other duo dancer gave 280 ms (0.86). Treat c4 as rough, with wrists at 240 and 260 ms and horizontal pelvis at 170 ms. Section ranges measure sensitivity. Allow another source frame (33 or 42 ms) for sampling. These are feed-to-packet estimates including buffering and filtering. They exclude Unreal rendering.

### Rotation steadiness

Mean local rotation second difference in degrees per frame squared, native / interpolated 30 Hz. Same exclusions and pooling as before, including the brief duplicate and excluding the mural. Motion contributes to the values.

|Clip and run|Shoulder|Elbow|Hip|Knee|Ankle|
|---|---|---|---|---|---|
|c2 shared|Invalid|Invalid|Invalid|Invalid|Invalid|
|c2 quiet|1.54 / 0.68|3.10 / 1.37|1.07 / 0.48|2.24 / 1.00|2.00 / 0.89|
|c3 shared|9.27 / 4.10|14.84 / 6.59|1.97 / 0.90|3.06 / 1.40|2.73 / 1.24|
|c3 quiet|8.89 / 3.82|14.01 / 6.03|1.99 / 0.88|3.13 / 1.40|2.56 / 1.14|
|c4 shared|2.58 / 1.16|4.17 / 1.88|1.77 / 0.79|3.25 / 1.47|2.80 / 1.26|
|c4 quiet|2.53 / 1.12|4.14 / 1.84|1.69 / 0.76|3.21 / 1.44|2.74 / 1.23|
|c1 shared|5.70 / 2.63|8.63 / 3.94|4.16 / 1.92|6.02 / 2.80|4.91 / 2.23|
|c1 quiet|5.77 / 2.56|8.65 / 3.86|4.33 / 1.92|5.93 / 2.64|5.19 / 2.28|

### Delay-corrected stills

Each right panel uses the nearest window grab to source send time plus the measured clip delay (within 17 ms). Labels show the requested shift and actual grab offset. The displayed figures can lead or trail the UDP estimate.

- c2_duo frames [030](stills/dollarsmono2_c2_duo_030.jpg), [110](stills/dollarsmono2_c2_duo_110.jpg), [240](stills/dollarsmono2_c2_duo_240.jpg)
- c3_group frames [090](stills/dollarsmono2_c3_group_090.jpg), [150](stills/dollarsmono2_c3_group_150.jpg), [240](stills/dollarsmono2_c3_group_240.jpg)
- c4_hard frames [060](stills/dollarsmono2_c4_hard_060.jpg), [228](stills/dollarsmono2_c4_hard_228.jpg), [285](stills/dollarsmono2_c4_hard_285.jpg)
- c1_solo frames [090](stills/dollarsmono2_c1_solo_090.jpg), [150](stills/dollarsmono2_c1_solo_150.jpg), [240](stills/dollarsmono2_c1_solo_240.jpg)
