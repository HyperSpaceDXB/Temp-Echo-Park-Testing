# Park job p02: Dollars MONO live capture on the RTX 4090

Read `agent_jobs\briefs\park-common.md` first.

## Goal

Repeat the Dollars MONO live test on the target GPU. On the laptop it streamed 5 of 5 people at about 21 poses per second with a delay of 200 to 410 ms, while other jobs shared the GPU. Tonight's question: what are the rate and the delay here, alone on an RTX 4090?

Read `bakeoff\dollarsmono\SETUP.md`, `bakeoff\dollarsmono\LEAD_NOTES.md`, `bakeoff\results\dollarsmono.md` and `agent_jobs\briefs\0013-bakeoff-dollarsmono-rerun.md`. This job is that brief, on this PC, with these differences:

- Hammad installed Dollars MONO here and set it by hand. **You never click, type or change anything in it, and never start or stop it.** OBS Studio is installed here, which provides the OBS virtual camera. Do not start OBS.
- First rebuild the small tool environment in `bakeoff\dollarsmono\.venv` (see its SETUP.md) and run the three self-tests.
- **Status for the lead.** The lead cannot see `bakeoff\dollarsmono\`. Keep `bakeoff\results\dollarsmono_park_status.md` up to date: one new line per stage with the clock time, newest at the bottom. The stages, in these exact words at the start of the line: `STARTED`, `TOOLS READY`, `READY FOR HAMMAD` (the standby feed is running: Hammad can now choose the camera in Dollars MONO), `PACKETS SEEN` (with how many subjects), `CAPTURING <clip>` for each clip, `CAPTURED` (Hammad may close Dollars MONO), `DONE`. If something blocks you, write `BLOCKED:` and the reason in one plain sentence. The lead reads this file and tells Hammad what to do.
- Keep the standby feed running from `READY FOR HAMMAD` until the fourth clip is captured. Dollars MONO cannot open the camera when no feed is running.
- Marker files: create `bakeoff\dollarsmono\RERUN_RUNNING.txt` at the start and delete it as your very last action. Create `READY_PARK.txt` when the standby feed is running, and `CAPTURED_PARK.txt` when the fourth clip is captured.
- Wait up to 30 minutes for Live Link packets on UDP 12351 for two subjects whose poses change. If none came, write `BLOCKED: no packets from Dollars MONO after 30 minutes` to the status file, stop the feed and finish.
- Captures go to `bakeoff\dollarsmono\out\live_park\<clip>\`.
- Results go to `bakeoff\results\dollarsmono_park.md`, with the laptop's numbers beside tonight's. Stills are named `dollarsmono_park_*.jpg`, shifted by the measured delay.
- If the program offers it and the lead's notes say so, note which camera resolution was in use. You cannot see its settings yourself: read it off the window recording if it is legible, otherwise say unknown.
- Also sample the program's dedicated video memory and the GPU utilisation once a second during capture.

## Limits

- 30 minutes of waiting at most, then about 30 minutes of work. No other tracker job should be running: check, and say so in the results if one is.

Your final message: follow `AGENTS.md`. Lead with one line: people streamed per clip, stream rate, and delay, next to the laptop's numbers.
