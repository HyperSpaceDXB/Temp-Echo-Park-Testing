# Job 0013: bake-off, Dollars MONO repeat capture on a quiet GPU

You are a local agent on Hammad's Windows 11 laptop, working in `D:\UE\EchoParkv2`. Read `AGENTS.md`, then `bakeoff\README.md` in full and follow it. This is throwaway test code.

## Goal

Job 0008a captured Dollars MONO's live mode while three other jobs shared the GPU, and its first clip was lost because the camera in the program started late. Repeat the capture now that the GPU is quiet, with all four clips valid, and finish the measurements that were left open.

Read first: `bakeoff\dollarsmono\LEAD_NOTES.md`, `bakeoff\dollarsmono\SETUP.md`, `bakeoff\results\dollarsmono.md`, `bakeoff\results\samples\DOLLARSMONO_OUTPUT.md`. Reuse the scripts job 0008a left in `bakeoff\dollarsmono\`.

**You never click, type or change anything in Dollars MONO, and you never start or stop it.** Its settings are saved from the first run (camera OBS Virtual Camera at 960x540, People Tracked 5, streaming to the Live Link plugin on UDP 12351 and to Unreal OSC on 39639). A person switches it to its Live tab while you wait.

## Steps

1. Create the file `bakeoff\dollarsmono\RERUN_RUNNING.txt` at once. **Delete it as your very last action, whatever happens**, also when you stop early. Another job waits for it to disappear.
2. Record what else is on the GPU (`nvidia-smi`, and the dedicated memory of every process that holds more than 200 MiB). If another bake-off tracker is running, say so in the results: the run is then not quiet.
3. Start a standby feed: play `bakeoff\clips\c2_duo.mp4` into the OBS virtual camera in an endless loop. Then create `bakeoff\dollarsmono\READY2.txt`.
4. Wait, for at most 30 minutes, until Live Link packets arrive on UDP 12351 for two subjects whose poses are changing. That means the program is on its Live tab and sees the feed. If the time runs out, write that to `bakeoff\results\dollarsmono.md` under a heading "Repeat run", delete the marker file and end the job.
5. Stop the standby feed and capture at once, in this order: `c2_duo`, `c3_group`, `c4_hard`, `c1_solo`, each with a 3 second hold and 3 loops, into `bakeoff\dollarsmono\out\live2\<clip>\`. Log both streams, record the window and sample the program's video memory, as in the first run.
6. Create `bakeoff\dollarsmono\CAPTURED2.txt` as soon as the fourth clip is captured.
7. Analyse and add a section "Repeat run on a quiet GPU" to `bakeoff\results\dollarsmono.md`. Keep the first run's numbers in the file and put the two runs side by side:
   - people streamed against people in the clip, time to first appearance, dropouts, likely identity swaps;
   - stream rate per subject;
   - delay per clip, with the same method as before and its uncertainty;
   - rotation steadiness, same measure as before;
   - c2_duo: how far the planted left foot drifts during clip frames 102 to 118, if positions are streamed;
   - the crossing in c4_hard (clip frames about 225 to 232): what each figure does, with one side-by-side still;
   - twelve new side-by-side stills in `bakeoff\results\stills\`, names starting `dollarsmono2_`. This time shift the window picture by the measured delay, so that source and figure show the same moment, and say so on the picture.
8. Delete `bakeoff\dollarsmono\RERUN_RUNNING.txt`.

## Limits

- Time budget: 30 minutes of waiting at most, then about 30 minutes of work.
- The window recordings can show a webcam picture. Keep them local. Never put them in `bakeoff\results\`.
- Follow the git rule in `bakeoff\README.md`: no git commands that write. Write only inside `D:\UE\EchoParkv2`.

Your final message: follow `AGENTS.md`. Lead with one line: was the GPU quiet, how many people were streamed in each clip, the stream rate and the delay.
