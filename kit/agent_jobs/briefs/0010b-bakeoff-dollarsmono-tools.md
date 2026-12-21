# Job 0010b: bake-off, Dollars MONO facts and capture tools

You are a local agent on Hammad's Windows 11 laptop, working in `D:\UE\EchoParkv2`. Read `AGENTS.md`, then `bakeoff\README.md` in full and follow it. This is throwaway test code: make it work, do not polish it.

## Goal

Dollars MONO is a paid mocap program that Hammad installed today as a trial. Its maker says it tracks up to 5 people from one camera in real time and streams them to Unreal. We want to test that claim on our four clips, in its **live** mode, the same way a camera would feed it.

The program has no usable command line for live capture, and its buttons cannot be pressed by a script (it is a Unity program). So the test happens in two steps. This job is step one: collect facts and build the tools. Later the lead sets the program up by hand, and a second job runs the capture with your tools.

**This job must not start a capture, click in the program, change its settings, close it or start it.** Treat it as someone else's running program. The one exception is the headless probe in step 2, and only under the condition given there.

## What is known

Checked on the maker's pages on 21 Dec:

- Installed at `C:\Program Files\SunnyView\Dollars_MONO\Dollars_MONO.exe`. Hammad registered and is logged in. It is the trial: the stream pauses for 10 seconds in every 20, and file export is capped at 20 seconds per session.
- Its window has three modes: Live (camera), Video (a video file, "Fine result") and Batch.
- It exports to `C:\Users\Hammad\AppData\LocalLow\SunnyView\Dollars_MONO\` by default. That folder probably also holds its log.
- Streaming is switched on per target under "Sync Engines". The target address defaults to 127.0.0.1. With several people, the Unreal Live Link plugin shows up to five subjects in one source, numbered as in the program. The other plugins get one port per person, starting at the configured port (the docs give 39639 for person 0, 39640 for person 1).
- A camera can be an OBS virtual camera. The laptop has the "OBS Virtual Camera" device installed (see `bakeoff\results\camera_modes.txt`).
- Headless mode exists for batch files only: `Dollars_MONO.exe -batchmode -input <files> -out <folder> -face none -hands off -format bvh -report <json> -progress <file>`. The docs say it is for licensed users and needs "Remember me" at login. Exit code 2 means the licence is not enough.
- The Unreal plugins are on https://www.dollarsmocap.com/download (section "plugins"). The Live Link plugin is said to support Unreal 5.3 and higher.

## Steps

1. **Facts, read only.** Write them to `bakeoff\results\dollarsmono_facts.md`.
   - Program version, and whether it is running now (process list). If it is running, how much video memory it holds (`nvidia-smi`).
   - What is in the install folder: list the large files, and say which look like neural network models (names, sizes, formats). Which inference runtime does it ship (ONNX Runtime, TensorRT, DirectML, other)?
   - Its log file (a Unity `Player.log` in the LocalLow folder above): which GPU and runtime it reports, which cameras it lists, any error lines.
   - Where it stores settings (files in LocalLow, or the registry under `HKCU\Software\SunnyView`). List the **names** of the settings that have to do with: camera choice, capture mode, multi-person capture, streaming targets and ports, smoothing, floor or foot options. Give values only for those harmless settings. **Do not print, copy or store the value of anything that looks like an account, e-mail, login, session, token, key or licence.** For those, give the name only.
   - Which UDP or TCP ports the program has open right now, if it is running.
2. **Headless probe, only if the program is NOT running.** If it is running, skip this step and say so. If it is not running: run the headless command once on a copy of `bakeoff\clips\c1_solo.mp4` with `-out bakeoff\dollarsmono\out\batch`, a report file and a 10 minute limit. Record the exit code and the report. If it works, do the other three clips the same way (one clip per run) and describe the exported files: format, how many people per file, joint names, frame count and frame rate. If it returns 2, record that and move on.
3. **Tools.** Put them in `bakeoff\dollarsmono\` with their own `.venv` (uv). Each one gets a `--help` and a self-test you actually run.
   - `feed_clip.py`: plays a video file into the OBS virtual camera at the clip's own frame rate, 1920x1080, using `pyvirtualcam` (backend `obs`). Options: `--clip`, `--loops N`, `--hold-seconds S` (show the first frame for S seconds before playing, default 3). It writes `feed_log.jsonl`: one line per frame sent, with the loop number, the frame index, and the time (both `time.perf_counter()` and UTC). Self-test: feed 3 seconds and read the virtual camera back with OpenCV or ffmpeg to prove frames arrive at the right size and rate. If the virtual camera cannot be opened without OBS running, find out why, say so, and do not change any OBS settings outside this project.
   - `udp_log.py`: listens on UDP ports 39639 to 39643 on 127.0.0.1 (option `--ports`) and writes every datagram to `udp_log.jsonl`: receive time (`time.perf_counter()` and UTC), port, length, and the raw bytes as base64. When a datagram parses as an OSC message or bundle, also write the decoded addresses, type tags and arguments. It must run until stopped by a `--seconds` limit or a stop file. Self-test: send it a hand-made OSC packet. `feed_clip.py` and `udp_log.py` must use the same clock so their logs can be lined up.
   - `record_window.cmd`: records the window titled `Dollars_MONO` to an mp4 with our portable ffmpeg for `--seconds` seconds. Unity windows often record as black with `gdigrab`. Test it on the real window if the program is running, and use a method that gives a real picture (for example `ddagrab` with a crop). Say which method works and what it needs (window visible, not minimised).
   - `capture_all.cmd`: one command for the later job. For one clip: start the UDP log and the window recording, feed the clip (hold 3 seconds, then 3 loops), stop both, and leave everything in `bakeoff\dollarsmono\out\live\<clip>\`. Do not run it now beyond a dry run with no program attached.
4. **Unreal plugins.** If the download page offers the Unreal Live Link plugin and the OSC plugin without a login, download them into `bakeoff\dollarsmono\third_party\` and report: which Unreal versions the package has folders for (is 5.9 there?), whether it ships C++ source or only compiled files, its licence file if any, and the default port and message format if the source or docs show them. **Do not install anything into the Unreal project.** If a login is needed, stop this step and say so.
5. Write `bakeoff\dollarsmono\SETUP.md` with the exact commands, and what the lead has to set in the program by hand before the capture (camera, mode, multi-person, streaming), as far as the settings names tell you.

## Limits

- Time budget: about 60 minutes.
- Other bake-off jobs are using the GPU. This job should not need it.
- You may read outside the project folder (the install folder, LocalLow, the registry). You may write only inside `D:\UE\EchoParkv2`.
- Follow the git rule in `bakeoff\README.md`: no git commands that write.

Your final message: follow `AGENTS.md`. Lead with one line: is the program running, did the headless probe run and with what exit code, and are the three tools tested.
