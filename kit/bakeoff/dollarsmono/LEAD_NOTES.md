# Dollars MONO first capture, lead's notes (Claude, 21 Dec 2026)

What was set by hand in the program before and during the capture, and which takes are valid. Read this before using `out\live\`.

## Settings used

- Live mode, camera "OBS Virtual Camera", resolution 960x540. The resolution list tops out at 1280x720: there is no 1920x1080. With 1280x720 the program said "Camera failed to start" twice, once without a feed and once with the feeder running. 960x540 started at once.
- Settings, Capture tab: People Tracked 5 (slider from 1 to 5). Sensitivity left at the most sensitive end, as found. Enhanced Hands (Beta) switched off.
- With more than one person tracked the program fixes the mode to Full Body and switches face capture to "No FaceCap" by itself.
- Settings, Stream tab: Target IP 127.0.0.1. Unreal Engine on, port 39639. Live Link (UE Plugin) on, port 12351. Live Link Subject "DollarsMoCap". Everything else off.
- Mirror was on, as found. The picture and the figures are mirrored against the clip.
- The program showed 60 FPS in its status line throughout. That is its render rate, not the tracking rate.

## Timeline (Dubai time) and which takes are valid

- 12:17:03 `GO.txt` written. The c2_duo capture started at once, but the camera in the program was not running yet.
- About 12:18:00 the camera started (during the c3_group capture).
- **c2_duo: not valid.** The program showed a frozen picture from the laptop webcam for the whole take. Whatever was streamed is a frozen pose of one seated person.
- **c3_group: valid from about 12:18:00 only.** Use the feed log times to cut the start.
- **c4_hard and c1_solo: valid throughout.** The camera survived the change of feeder between clips.
- 12:20 the program was put back on its Video tab, which stops live tracking.

## What the lead saw on screen

- c3_group: five boxes in the camera picture and five figures, numbered 0 to 4, each in a different pose.
- c4_hard: two figures, numbered 0 and 1.
- c1_solo: two figures. One follows the dancer. The other is a false person on the wall mural, the same false detection the other trackers' detectors made on this clip.

## For the repeat run on a quiet GPU

- Start a standby feed first, select the camera, and only then start capturing, so that the first clip is not lost.
- Try 1280x720 again with the feeder already running at 1280x720, to see whether the failure is about the size of the feed.
- Three other bake-off jobs were using the GPU during this run.
