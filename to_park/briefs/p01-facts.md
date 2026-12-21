# Park job p01: facts about this PC and its camera

Read `agent_jobs\briefs\park-common.md` first.

## Goal

Collect the facts about the target machine that the design has been missing, and a first look at the real camera picture. Read-only, light, quick. Write everything to `bakeoff\results\park_facts.md` (plain English, no em-dashes), with the raw command output saved next to it in `bakeoff\results\park_facts_raw\`.

## Steps

Write `park_facts.md` within the first 5 minutes with steps 1 and 2, then extend it. Hammad is at the PC for about 20 minutes only, and the lead needs these facts while he is there.

**First line of `park_facts.md`, in capitals, if any of these is true:** the PC is set to sleep or hibernate on its own, a restart is pending (Windows Update or other), or the drive with the project folder has less than 120 GB free. Otherwise the first line says none of the three applies.

1. The PC: Windows edition and build, CPU model and core count, RAM, every disk with free space, GPU model, video memory, driver version (`nvidia-smi`), and what is using the GPU right now. Display setup: each connected display with resolution and refresh rate (the projector matters).
   - Read-only, change nothing: the active power plan and its sleep, hibernate, display-off and disk-off times (`powercfg`), whether a restart is pending, and the Windows Update active hours if you can read them.
   - How this session is connected: `$env:SESSIONNAME`, the output of `qwinsta`, and which remote desktop programs are running (AnyDesk, TeamViewer, Windows Remote Desktop). Is the desktop locked?
   - `git --version` and `git config --show-origin --get core.autocrlf`.
2. Software that matters to us, by reading the installed programs list only: Blackmagic Desktop Video version, OBS Studio version, Unreal Engine or Epic launcher if present, Visual C++ runtimes, any Python. Do not open any of them.
   - Dollars MONO: is it installed (look for `Dollars_MONO.exe` under `C:\Program Files\SunnyView\`), which version, and is it running right now. Do not start or stop it.
   - The OBS virtual camera: is it registered as a video device (it shows in the device listing of step 4). Do not start OBS. Is OBS or the Echo Park application running right now (process list only)?
3. The DeckLink card: its exact model name as Windows reports it (device manager information through PowerShell), and how many inputs it has.
4. Portable ffmpeg: download it into `bakeoff\_tools\ffmpeg` the way job 0002 did (see `docs\BUILD_LOG.md` and `bakeoff\README.md`). List the DirectShow video devices and, for each DeckLink or Blackmagic capture device, the modes it offers. Save the listing.
5. The camera picture. Hammad has closed the Echo Park application, so the DeckLink input should be free. If the device is busy, do not try to free it: report that and skip the rest of this step.
   - Find the mode that gives a picture (try 1080p60, 1080p59.94, 1080p50, 1080p30, 1080i50 and 1080i59.94). Do not change any Blackmagic setting.
   - Record 10 seconds to `bakeoff\clips\park_empty_room.mp4` and say which mode, pixel format and real frame rate you got (count frames and time them, do not trust the header).
   - Save three stills as JPEG under 2 MB to `bakeoff\results\stills\park_camera_1.jpg` to `_3.jpg`.
   - Describe what the camera sees in plain words: is the picture lit or dark at night, is the green screen in view, are floor marks visible and how many, roughly how much floor is in frame, is the picture sharp, is there visible noise or banding. If floor marks or anything of known size is visible, estimate the horizontal field of view and say how sure you are.
   - Over the 10 seconds, does brightness or colour drift (a sign of auto exposure or auto white balance)? Give the numbers.
6. Network: can this PC reach pypi.org, github.com, huggingface.co and nvidia's download hosts (one small request each), and how fast is a 100 MB download.

## Limits

- 25 minutes. This job may run next to others, it does not need the GPU.

Your final message: follow `AGENTS.md`. Lead with one line: CPU, RAM, GPU driver, DeckLink model, and the camera mode that works.
