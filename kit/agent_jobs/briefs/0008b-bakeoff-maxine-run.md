# Job 0008b: bake-off candidate NVIDIA Maxine, run and measure

You are a local agent on Hammad's Windows 11 laptop, working in `D:\UE\EchoParkv2`. Read `AGENTS.md`, then `bakeoff\README.md` in full and follow it. This is throwaway test code: make it work and measure it, do not polish it.

## Where things stand

Job 0008 installed the Maxine AR SDK 1.2.1.0 with the body features under `bakeoff\maxine\third_party\`, wrote `bakeoff\maxine\run.cmd` with three variants (`bpe-contact`, `bpe-nocontact`, `legacy34`), `bakeoff\maxine\track.py`, `bakeoff\maxine\SETUP.md`, `bakeoff\results\maxine.md` and `bakeoff\results\samples\MAXINE_OUTPUT.md`. It stopped before loading the SDK, because the bundled agreement says that using the software means accepting its terms, and that acceptance is Hammad's.

**Hammad accepted NVIDIA's Software License Agreement on 21 Dec 2026 at 12:06, for testing the SDK on this laptop for the bake-off.** You may now load and run the installed SDK. That is all his answer covers:

- If any new agreement, click-through or account step appears that is not already in `bakeoff\maxine\third_party\ARSDK\license\`, stop and report exactly what it asked.
- The NGC key is still in `NGC_CLI_API_KEY`. Never print it, never write it anywhere. You should not need new downloads. If you do, the same rules as in job 0008 apply.
- This is not approval for use in the venue. Do not describe it that way.

## Goal

Finish what job 0008 could not: run the three variants on the four clips and measure them. The full list of questions is in `agent_jobs\briefs\0008-bakeoff-maxine.md`, section "Questions to answer". Read that brief and job 0008's notes first. The most important number is still the delay of the 3D output in the new feature: how many frames pass between feeding a frame and getting its result, and whether that is fixed.

## Steps

1. Read `bakeoff\maxine\SETUP.md`, `bakeoff\results\maxine.md` and `bakeoff\results\samples\MAXINE_OUTPUT.md`. Check that the installed files are still complete.
2. Make `run.cmd` work for real on `bakeoff\clips\c2_duo.mp4` with `--max-frames 90`, one variant at a time. Fix what breaks. Confirm that inference runs on the GPU.
3. Run every clip in `bakeoff\clips\` with all three variants into `bakeoff\maxine\out\<variant>\<clip>\`, with `overlay.mp4`, `poses.jsonl` and `metrics.json` in the README formats. Set `added_delay_frames` from what you measured, not from the documentation.
4. Measure the delay properly: feed frames at the clip's own rate and also as fast as possible, and report the gap between the input frame index and the result's frame index in both cases, at the start of a clip and in steady state. Say whether any setting changes it.
5. Save one raw frame for the new feature and one for the legacy feature under `bakeoff\results\samples\` (`maxine_raw_frame.json`, `maxine_legacy_raw_frame.json`) and bring `MAXINE_OUTPUT.md` up to date with what the SDK really returns.
6. Save four still images to `bakeoff\results\stills\` (names starting with `maxine_`): the group clip, the crossing in the hard clip, and a contact on and off comparison of a planted foot.
7. Rewrite `bakeoff\results\maxine.md` with the measured answers. Keep the licence quotes job 0008 found, word for word, without interpreting them.

## Limits

- Time budget: about 2 hours. Update `bakeoff\maxine\SETUP.md` as you go.
- Other bake-off jobs share the GPU. Follow the out-of-memory rule in the README. Your timings are indicative. The final job measures each candidate alone.
- Follow the git rule in `bakeoff\README.md`: no git commands that write.

Your final message: follow `AGENTS.md`. Lead with one line: does it run on this laptop, how many frames of delay does the new feature add, and how many milliseconds per frame for 5 people in each variant.
