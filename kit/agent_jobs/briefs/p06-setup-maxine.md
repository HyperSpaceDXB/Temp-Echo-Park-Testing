# Park job p06-setup-maxine: set up the Maxine legacy tracker on the RTX 4090

Read `agent_jobs\briefs\park-common.md` first.

## Goal

Get NVIDIA Maxine's **legacy 34-point body tracker** running on this PC, so that the measurement job can time it on the RTX 4090. On the laptop it was by far the fastest tracker (about 8.8 ms per frame for five people, no delay), but jumpy. The newer 3D feature is 119 frames late and is not used for live work: set it up only if it costs under 10 extra minutes, for one comparison run.

The laptop jobs solved the hard parts:
- briefs: `agent_jobs\briefs\0008-bakeoff-maxine.md` and `0008b-bakeoff-maxine-run.md`
- setup notes: `bakeoff\maxine\SETUP.md`; scripts: `bakeoff\maxine\` (`fetch.py`, `track.py`, `run.cmd`)
- results: `bakeoff\results\maxine.md`, `bakeoff\results\samples\MAXINE_OUTPUT.md`

## The key and the agreement

- The NGC key is in the environment variable `NGC_CLI_API_KEY` if Hammad entered it at start. Check it as job 0008 did (length, starts with `nvapi-`, no spaces), never print it. If it is missing, stop and say so.
- Hammad accepted NVIDIA's Software License Agreement on 21 Dec for testing. That covers running the SDK here tonight. If a new agreement or account step appears, stop and report it.

## Steps

1. Check the driver version. The SDK needs 570.65 or newer on x64. If this PC's driver is older, stop and report: do not update it.
2. Download the SDK core and the body features for **this GPU** (an RTX 4090 needs different model packages from the laptop's RTX 5060) into `bakeoff\maxine\third_party\`, with the laptop's `fetch.py`, adapted as needed.
3. Make `run.cmd --variant legacy34` work, then prove it on `bakeoff\clips\c2_duo.mp4` with `--max-frames 90` into `bakeoff\maxine\out\park_smoke\`.
4. Write `bakeoff\maxine\SETUP_park.md` and `bakeoff\results\maxine_park.md` (smoke timings marked as shared-GPU, what differed, what broke). Save one still as `bakeoff\results\stills\maxine_park_smoke.jpg`.
5. Create the empty file `bakeoff\maxine\PARK_READY.txt` if `legacy34` passed.

## Limits

- 50 minutes. Other setup jobs run at the same time.

Your final message: follow `AGENTS.md`. Lead with one line: is legacy34 ready, and its smoke timing per frame.
