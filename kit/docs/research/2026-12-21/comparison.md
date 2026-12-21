# How to choose the production tracker after review

Echo Park v2 | EP02-T | Proposed comparison only | 21 December 2026

No experiment has been run for this proposal. These are suggested acceptance criteria for discussion. The goal is a credible, responsive mirror for each guest. A model can score well on an aligned pose benchmark while turning the wrong way, losing a jump, sliding across the floor or following the wrong person.

## Comparison order

1. **Check use rights and practical input first.** Obtain appropriate evaluation and venue terms for the precise binaries, models and plugins. Confirm one device owner and a path for the original guest image. An unresolved licence keeps a candidate out of venue deployment. Use only authorised trials.
2. **Look for decisive failures quickly.** Show five different people making independent gestures in one shot. Check the tracker view, then the Unreal subjects. Reject duplicate streams, repeated reassignment or buffering that cannot fit an agreed limit. Inspect a 180-degree turn and a two-foot jump separately. The MONO trial can screen short excerpts. Do not score its scheduled pauses as tracking failures or count the trial as a continuous take.
3. **Compare tracking and rendering separately.** Feed each tracker identical consented material, paced at its real capture rate. Use a live-equivalent path for every product. Record the input frame IDs where possible. Evaluate both the delivered skeleton against the source and the same visible mannequin in the same scene. A bad retarget can make a good tracker look bad. Score the full product as delivered first. Then apply the same stage anchoring, mirroring and contact policy where the output permits.
4. **Compare at operating load.** Use the laptop to reject failures of geometry, identity or build compatibility. Run finalists again on the 4090 with the actual capture, key, light, representative scene, resolution and projector. Use a packaged executable with the editor closed. A time measured on the laptop cannot be scaled to a production promise. If the target scene is unavailable, report the substitute and stop short of production sign-off.
5. **Find the supported count.** Test 1, 2, 3, 4 and 5 distinct people. If the five-person case passes with remaining room and full bodies in shot, try six and above on options that allow it. MONO's advertised maximum is five. NVIDIA legacy documents eight active bodies. More people in the software than in the frame is not useful capacity. Select the highest quality setting for the occupied marks before the take. Avoid changing pose models midway.

## Two matched 30-second routines

Use performers who consent to a local comparison. Stage unusual or overlapping moves only within the space the venue team has cleared. Keep a local clip register with who can access the material, expiry, performer count, capture mode, consent status, calibration, crop and known occlusions. Diagnostic videos and pose traces need their own retention limits. Do not retain faces or biometric identities just to manage a 30-second slot.

| Time | Routine A measures fidelity | Routine B measures identity |
| --- | --- | --- |
| 0 to 4 s | Stand still, then each person raises a different hand on cue. | Enter separately in a different order from the previous take. Hold distinct starting poses. |
| 4 to 10 s | Alternate fast straight and bent arm sweeps, reach above head, turn head separately from trunk. | Neighbours reach across the same image region at different heights. One stays still. |
| 10 to 16 s | Lean and crouch, rise, then two-foot jump. | Stagger crouches and jumps so only one guest is airborne at a time. |
| 16 to 23 s | Side view, back view, return to front, complete a spin. | Two adjacent guests turn in opposite directions. One briefly hides a limb, then a torso, where practical. |
| 23 to 30 s | Heel raise, toe pivot, alternating knee lifts and a held finish. | A guest briefly leaves and returns. All finish with visibly different poses. |

Use different participants and heights, a group wearing similar colours, and a short freestyle take held out from tuning. Compare comfortable and tight framing. Include the shortest and outermost participants in the summary. Start with at least three repeats of both routines at four and five people on finalists. Vary order and positions. Record how many people, takes, frames and actual overlap events underlie every figure.

## Suggested decision thresholds

The following engineering targets are provisional. We have no audience data yet to validate them. Confirm them against the actual projection and a blind viewing with the experience team before using them as release requirements.

| Measure | Initial target | How to score |
| --- | --- | --- |
| Sustained participants | Five independent guests, with four reported separately | For each 30-second take, count the worst individual across all occupied marks. Keep missing guests in the count and record the failure. |
| Continuity | Zero wrong-person assignments, uncommanded 180-degree flips or duplicated guests in scored takes | Look at the avatar and the numbered pose stream during each overlap. Report bad frames, identity changes and recovery time. Deliberate handover after a reset is separate. |
| Fresh motion | 30 new pose samples/s per visible guest on p60, or 25 on p50 as an initial half-cadence target | Report observed unique source samples, p95 inter-sample interval and longest gap by guest. Exclude reused, predicted and interpolated poses. If a closed product hides source IDs, label this an estimate and check it externally. Track render cadence separately at the venue display rate. |
| Physical response | Aim for median at or below 80 ms and 95th percentile at or below 120 ms | Record the performer's movement and projected avatar in the same high-speed view for at least 30 sharp events, then expand the sample for final confidence. Include the slowest slot. Include wrists, landings and reversals as well as hand starts. |
| Guest-to-avatar skew | 95th percentile absolute difference within one input frame | Check timestamp pairs where available, otherwise compare matched visible events on the same projection. At true 60 Hz one frame is 16.7 ms. At 50 Hz it is 20 ms. A matched but slow pair still fails physical response. |
| Contacts and vertical motion | No erased or falsely added jumps. Initial planted-foot drift target at or below 2 cm for 95% of labelled contacts | On the avatar, measure maximum horizontal drift of the correct planted point through each stance. Score heel lifts and toe pivots at the appropriate contact. Mark take-off and landing frames, ground penetration, false planting and hip-height response. Compare in avatar scale. |
| Occlusion | Aim to recover the right guest within 250 ms of clear reappearance | Measure from the first unambiguous frame to sustained correct pose. Separate partial, complete and out-of-view cases. Count predicted or frozen time. An identity swap is still a failure even if corrected quickly. |
| Deployment | Packaged Windows build completes all runs without an editor, stalls, silent participant losses or an increasing queue | Include restarts, signal loss, an empty room, a newly occupied mark and a sustained run under render load. Log slow frames, measured GPU memory, CPU, capture drops and whether the side process recovers. |

### Measurement details

- Physical delay is the time between the same movement feature in the real performer and projected avatar. A 240 fps recording gives about 4.17 ms between observations. Validate the recording rate and watch for display scan-out, rolling shutter and projection flicker. Keep signed avatar-minus-video skew as well as its absolute value. Time stamps in the DeckLink delivery callback cannot measure the complete path alone.
- For detailed pose quality, annotate representative visible head, shoulders, elbows, wrists, hips, knees, ankles and toes. Compare 2D projections with the source, normalised by standing height. Separately score shoulder and hip heading, wrist reversals, side swaps, foot direction, complete turns and missed beats. Label occluded joints separately and show the error for both far and near guests. A clean image overlay can still have a wrong depth.
- Use synthetic mannequin motions with known transforms to validate axes, anatomical left/right, retargeting, twist and joint angles. Real RGB alone cannot certify centimetres of 3D accuracy for a hidden limb. If absolute accuracy is later required, a synchronised external reference would be a separate evaluation decision. The production design remains single-camera.
- Pacing matters. A model that consumes a whole clip before returning poses is unsuitable. For each sample record which frame it represents, when the most recent input arrived, when the pose became available and when UE presented it. Flag any future frames used. Keep real-time and throughput-only results separate. Give separate figures for the detector refresh and the lighter intervening frames.
- For commercial products with opaque timestamps, avoid attributing a processing time that cannot be observed. Report lack of visibility and measure the projected outcome. Record the signal path, filter settings, warm-up and cold start, codec, software versions and one- or multi-person mode for each result.

### Picking the winner

Screen on rights, identity, latency, full-motion preservation and packaged operation. For the remaining configurations, randomise anonymous side-by-side renders of the same motions. Have several reviewers separately judge faithfulness of timing, turns, arms, feet and weight transfer. Preserve the individual ratings and disagreements. Prefer the setup with the highest visible fidelity at the largest passing count. Include a lower-cost choice when reviewers cannot reliably tell the difference. If four pass and five fail, publish a four-person result with the specific failure, then reconsider framing, floor marks and settings before buying different hardware.

A few clean runs are a feasibility signal. Even zero swaps in 30 independent trials gives an approximate one-sided 95% upper bound of 9.5% for a per-trial failure probability, from 1 minus 0.05 raised to the power 1/30. Repeat clips are correlated, so final confidence must come from varied groups and conditions.

## Blank result record

| Tracker, version and operating mode | People | Distinct pose Hz, worst guest | Motion to screen p50 / p95 (ms) | Absolute skew p95 (ms) | Wrong guest events | Jumps missed / attempted | Stance drift p95 (cm) | UE frame p95 (ms) | Result |
| --- | ---: | --- | --- | --- | --- | --- | --- | --- | --- |
| Dollars MONO, Windows Full Body | 5 | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Untested |
| InstantHMR v1.1 medium-commercial fit 1 | 5 | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Untested |
| Maxine AR 1.2.1 legacy quality | 5 | Pending | Pending | Pending | Pending | Pending | Pending | Pending | Untested |

Duplicate each row for every guest count, take and host after approval. Keep separate records for the NVIDIA SOMA variant or substitutes. Capture and animation design considerations are in [the venue note](venue.md).
