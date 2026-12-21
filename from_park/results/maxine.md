# Maxine AR SDK 1.2.1.0 | Windows 11 | 21 Dec 2026

**Runs natively on the RTX 5060 Laptop. SOMA adds 119 frames.** That is 3,967 ms at 30 fps or 4,963 ms at 23.976 fps before any processing backlog. Legacy returns the current frame. For live copying, only legacy kept up on this laptop.

**Delay.** No Ready on inputs 0 to 118. Input 119 returned frame 0, 120 returned 1, and 359 returned 240 on the duo. All 1,640 live 3D results across eight runs had the same gap. Flush supplied the last 119 per clip. All 2,592 returned ID and box sets matched their queued inputs. Neither contact nor feed speed shortened the gap. No 3D window control found.

At a 30 fps duo source, 3D accepted 5.68/5.66 fps (on/off). Frame 0 took 21.31/21.47 s from pose submission. Unpaced it accepted 5.52/5.62 fps. Both tests kept the 119-frame gap throughout. A separate test feeding one marked box per second and empty boxes otherwise sustained 30 SDK calls/s and confirmed the same delay. Legacy gave zero frame gap both paced and unpaced.

**Indicative ms/frame** after 20 inputs, including detection. The first three columns select frames with exactly 1, 2 or 5 tracks in solo, duo and group. Peak dedicated process memory spans all four clips.

| Variant | 1 person | 2 people | 5 people | Pose ms/person at 5 | Peak MiB |
|---|---:|---:|---:|---:|---:|
| bpe-contact | 98.1 | 173.0 | 417.3 | 78.9 | 4,764 |
| bpe-nocontact | 97.9 | 173.2 | 409.7 | 77.4 | 4,760 |
| legacy34 | 8.6 | 8.7 | 8.8 | 1.8 incl. detection | 804 |

The [group](stills/maxine_c3_group_110.jpg) kept five IDs throughout. SOMA also tracked the mural for 179 frames and legacy gave a sixth box for 12. Whole-group means were 469.6, 462.1 and 8.8 ms respectively. On the [crossing](stills/maxine_c4_hard_228.jpg), the rear dancer disappeared at 227 to 230 with SOMA and 229 to 239 with legacy. Both recovered the ID and followed back turns. Legacy lost the rear dancer again at 350 through 359. Of 5,740 group wrist and ankle steps, 2 exceeded 30 cm with either SOMA setting versus 65 with legacy, including a 1.46 m wrist jump when a partial box recovered.

**Feet.** No visible reduction in sliding. Duo track 1's planted right ToeEnd varied 186 mm in camera depth over frames 70 to 90 with contact [on](stills/maxine_contact_on.jpg) and [off](stills/maxine_contact_off.jpg). The 2D points were identical. Contact ran 7.6 ms slower at five people on the shared GPU. [SOMA-77](samples/MAXINE_OUTPUT.md) gives local rotations, Foot, ToeBase and ToeEnd, no heel. Legacy gives 34 joints including heels and toes. Both return 2D, 3D, quaternions and confidence. Neither returned contact scores.

**Install.** [Setup and timings](../maxine/SETUP.md) cover NGC access, matched SM100 engines, local DLLs, the shared Python environment and one CUDA illegal-address failure that cleared on retry. Laptop testing only.

**Bundled licence text.** Both pose features include `NVIDIA-Models-Community-License-2025-04-15.pdf`. Section 1.2, page 1, includes "not used in a commercial kiosk, server or similar system used to service multiple users". [Setup](../maxine/SETUP.md) gives the entire sentence and the other filenames.

`product-specific-terms-for-nvidia-ai-products-2025.05.05.pdf`, page 2, section 1.2.10

> NVIDIA inference microservices (NVIDIA NIMs) designated by NVIDIA for use with NVIDIA RTX or GeForce RTX GPUs as Free SDKs may be used without the purchase of a Subscription or Services if such NIMs are: (a) used on a PC or workstation with NVIDIA RTX or NVIDIA GeForce RTX GPUs and (b) not used in a commercial kiosk, server or other system used to service multiple users.

Section 1.2.8

> Software offered as part of the developer program is not for use, distribution or deployment in production.
