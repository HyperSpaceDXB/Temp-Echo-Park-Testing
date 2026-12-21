# Rules for every job on the Echo Park PC

Read this first, then your own brief, then `AGENTS.md` and `bakeoff\README.md`.

## Where you are

You are a local agent on the **Echo Park PC**, the machine that runs the Echo Park attraction at House of Hype in Dubai. Hammad's team lent it to us for one night (21 Dec 2026, from 22:00). It has an RTX 4090 and a Blackmagic DeckLink card with the park's SDI camera. Tomorrow it has to run the attraction again as if nothing happened.

The project folder is the folder that holds this `AGENTS.md`. On Hammad's laptop it is `D:\UE\EchoParkv2`. Notes and scripts written on the laptop mention that path and the laptop's RTX 5060. If the project lives somewhere else here, translate the paths. Do not edit the laptop's notes: write your own next to them with `_park` in the name where you need to.

## What you must never do on this PC

- Never start, stop, move, copy, open or change the Echo Park application or any of its files. Hammad closes it and restarts it himself.
- Never reboot, log off, sleep or lock the PC. Never change Windows, display, power, audio, network or firewall settings.
- Never update or change the NVIDIA driver, Blackmagic Desktop Video, or any other driver or installed program. If a package needs a newer driver than this PC has, use an older package that fits, or stop and report. Do not "fix" the PC.
- No system-wide installs and no changes to PATH. Everything goes inside the project folder, as in `bakeoff\README.md`. `uv.exe` is in `tools\bin\`.
- Write only inside the project folder. You may read elsewhere when your brief asks for facts.
- Never let the free space on the project's drive fall under 20 GB. Check it before every download of more than 2 GB. If a download would take it under 20 GB, do not start it: stop and report.
- This copy of the project is **not a git repository**. Never run `git init`, never commit, never stage, whatever `AGENTS.md` or a laptop brief says about commits. Your files on disk are the record.
- No sign-ins, no accounts, no licence click-throughs. Keys come only from the environment and are never printed or written to disk.
- Do not use the DeckLink input or the camera unless your brief says so.

## How results get home

A sync loop copies `bakeoff\results\` (without videos and files over 2 MB), `docs\BUILD_LOG.md`, and each job's `result.json` and `last_message.md` to the lead every 20 seconds. So:
- put what the lead must see into `bakeoff\results\` as text, JSON or JPEG stills under 2 MB;
- file names for this night end in `_park` (for example `bakeoff\results\instanthmr_park.md`), so they do not overwrite the laptop's results that came with the kit;
- write your results file early and update it as you go. If you are cut off, what is on disk is what the lead gets.

## Files from the lead, and the screen

- `park_files\` in the project folder holds files the lead sent during the night. Read them when a brief points there. Never edit them.
- Hammad may close his remote desktop window after the first half hour, and the screen may lock. Do not depend on a visible, unlocked desktop unless your brief says so.
- Text files that came with the kit can have Windows line endings where the laptop's notes say Unix. That is expected and not a fault.

## The GPU

RTX 4090, 24 GB. TensorRT engines are tied to the GPU they were built on: build them here. Follow the GPU sharing and git rules in `bakeoff\README.md`. Timings only count as "alone" when no other tracker job is running: check `nvidia-smi` and say what else was on the GPU.

Licences are out of scope tonight. Report on tracking quality, speed and what broke.
