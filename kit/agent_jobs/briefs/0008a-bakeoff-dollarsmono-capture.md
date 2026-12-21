# Job 0008a: bake-off, Dollars MONO live capture on the four clips

You are a local agent on Hammad's Windows 11 laptop, working in `D:\UE\EchoParkv2`. Read `AGENTS.md`, then `bakeoff\README.md` in full and follow it. This is throwaway test code: make it work and measure it, do not polish it.

## Goal

Run the four test clips through Dollars MONO's **live** mode and record what it streams out and what its window shows. Job 0010b built the tools. Read `bakeoff\dollarsmono\SETUP.md` and `bakeoff\results\dollarsmono_facts.md` first.

**You never click, type or change anything in Dollars MONO, and you never start or stop it.** The lead (Claude) sets the program up by hand through screen control while you wait: Live mode, camera OBS Virtual Camera, multi-person capture for 5 people, face and hands off, streaming on to Unreal OSC (127.0.0.1, base port 39639) and to the Live Link plugin (JSON on UDP 12351).

## Handshake with the lead

1. Prepare first (step "Prepare" below). Then create the empty file `bakeoff\dollarsmono\READY.txt`.
2. Wait for `bakeoff\dollarsmono\GO.txt`. Check every 5 seconds, for at most 25 minutes. If it does not come, write why you stopped to `bakeoff\results\dollarsmono.md` and end the job.
3. When `GO.txt` appears, capture the clips in this order: `c2_duo`, `c3_group`, `c4_hard`, `c1_solo`.
4. After the first clip, check that UDP data arrived on at least one port. If nothing arrived, create `bakeoff\dollarsmono\PROBLEM.txt` with one line saying what is missing, wait up to 10 minutes for `bakeoff\dollarsmono\GO2.txt`, and try the first clip once more. If it fails again, stop and report.
5. When all four clips are captured, create the empty file `bakeoff\dollarsmono\CAPTURED.txt` at once, before any analysis. The lead uses it to put the program back to idle.

## Prepare

- The UDP logger must also listen on port 12351 and keep the Live Link JSON text as text (as well as the raw bytes). Extend `udp_log.py` and `capture_all.cmd` so one capture logs ports 39639 to 39643 and 12351 together.
- Each capture goes to `bakeoff\dollarsmono\out\live\<clip>\`. If that folder already exists from a dry run, use `out\live\<clip>_take2` and so on. Never overwrite a take.
- While a clip is captured, also sample the program's dedicated video memory once a second (the facts file shows the `Get-Counter` path that works) into the same folder.

## After the capture: what to work out

Write `bakeoff\results\dollarsmono.md`. Other jobs were using the GPU during this run, so say plainly that speed numbers are indicative.

1. **What it streams.** Save one raw sample of each stream to `bakeoff\results\samples\dollarsmono_raw_livelink.json` and `dollarsmono_raw_osc.json`. Describe them in `bakeoff\results\samples\DOLLARSMONO_OUTPUT.md`: subject names, the full bone list with hierarchy if given, which fields each bone has, units, coordinate system, whether the root position moves, whether feet and toes have their own rotations, and whether the bone names are those of Unreal's Manny skeleton.
2. **How many people.** For each clip, how many subjects were streamed over time, against the people really in the clip (c1: 1, c2: 2, c3: 5, c4: 2). How long until each person appears. Dropouts. Likely identity swaps (a subject's pose or root position jumping to where another subject was).
3. **Rate and pauses.** The message rate per subject while streaming, and the pause pattern of the trial (the maker says 10 seconds of pause in every 20).
4. **Steadiness.** For shoulders, elbows, hips, knees and ankles: the mean size of the frame-to-frame change of the change in rotation, in degrees per frame squared at the stream's own rate, and the same resampled to 30 per second. If positions are streamed: how far a planted foot drifts during a stance (use c2, frames 102 to 118 of the clip, the stance job 0005 used).
5. **Delay.** Estimate the delay between a clip frame being sent to the virtual camera and the matching pose arriving, by lining up a motion signal from both sides: for example the height of the lead person's wrists over time from the 2D keypoints job 0005 saved (`bakeoff\rtmw3d\out\`), against the matching arm bone in the stream, using the times in `feed_log.jsonl` and `udp_log.jsonl`. Give the number with its uncertainty, per clip. If the signal is too poor to trust, say so and do not give a number.
6. **Looks.** From `window.mp4`, check that the recording shows moving figures. Save into `bakeoff\results\stills\`, with names starting `dollarsmono_`: for each clip three side-by-side pictures of the source frame and the program's window at the same moment (use the logs to match times), chosen at moments with clear poses. For c4, include the crossing (around clip frames 225 to 232) and a back-turned moment (around frame 60).
7. **Cost.** Dedicated video memory of the program during capture, per clip.

## Limits

- Time budget after `GO.txt`: about 35 minutes. The capture comes first. If time runs short, finish items 1, 2, 3 and 6 and say what is left.
- Follow the git rule in `bakeoff\README.md`: no git commands that write.
- Write only inside `D:\UE\EchoParkv2`.

Your final message: follow `AGENTS.md`. Lead with one line: how many of the 5 people in the group clip it streamed, at what rate, and the estimated delay.
