# Dollars MONO live test | Job 0010b

The program was already running. No batch probe or live tracking run. See [local facts](../results/dollarsmono_facts.md) for the saved settings and plugin inventory.

## Later live run

1. Leave OBS Studio's virtual camera output off. The Python feeder publishes directly to the installed OBS Virtual Camera. Keep the Windows desktop unlocked. Restore Dollars_MONO and keep its size fixed, preferably unobstructed. Close any other listener on UDP 39639 through 39643 before the test.
2. In Dollars MONO choose Live, OBS Virtual Camera and 1920x1080. Use the source rate if selectable (23.976 for c1 and c3, 30 for c2 and c4). Check orientation because saved flipped was 1. The saved camID, resoID and mode numbers have no verified UI mapping. If the UI shows a placeholder before playback, check for the first frame during the hold.
3. Enable multi-person tracking and allow five people (multi and peopleTracked). Use body tracking, with hands and face off if available. Keep the skeleton and fps visible. Record any filter and floor choices for the comparison.
4. Under Sync Engines enable the Unreal Engine OSC target (syncUE), IP 127.0.0.1 and UE base port 39639. The logger listens through 39643. Live Link Plugin uses JSON on 12351. The separate LiveLink and OSC Tracker settings point to 11111 and 9000. Job 0008a added 12351 to the default logger. No Unreal plugin installation needed.
5. The lead must start live tracking in the UI when ready. The scripts never press the controls. Run one command per clip in PowerShell, checking the preview and UDP output after each. The [trial](https://www.dollarsmocap.com/download) pauses streaming for 10 seconds every 20 seconds. Expect gaps and compare timestamps across loops.

~~~powershell
Set-Location D:\UE\EchoParkv2\bakeoff\dollarsmono
.\capture_all.cmd --clip ..\clips\c1_solo.mp4
.\capture_all.cmd --clip ..\clips\c2_duo.mp4
.\capture_all.cmd --clip ..\clips\c3_group.mp4
.\capture_all.cmd --clip ..\clips\c4_hard.mp4
~~~

The command automatically adds _take2, _take3 and so on to preserve earlier takes. It waits for UDP and the first recorded window frame, holds frame zero for about three seconds, plays three full loops and signals both workers to stop. Empty UDP output returns an error. Use --dry-run to inspect the plan without starting workers.

- feed_log.jsonl uses loop 0 for the hold, then 1 through 3, frame index from 0. Expected totals including hold are 936 frames for c1/c3 and 1170 for c2/c4.
- udp_log.jsonl retains port, length and base64 for every received datagram. osc lists address, tags and args for decoded messages including bundles. Keep raw bytes for unusual OSC extensions.
- window.mp4 is silent H.264 at nominal 30 fps. Match its zero-based frame index to window_log.jsonl for actual grab times. All logs use the same Python time.perf_counter() clock on this laptop and UTC ISO timestamps. Feed timestamps follow send, UDP timestamps follow receive. Neither measures the app's internal processing time alone.

## Local setup and verification

The local .venv already exists. To recreate it in a fresh folder with the scripts, use these PowerShell commands. The project already supplies portable ffmpeg and ffprobe under ..\_tools\ffmpeg\bin (ffmpeg 9.1). The tools use CPU encoding and need no torch, CUDA, TensorRT, ONNX Runtime or separate weights.

~~~powershell
Set-Location D:\UE\EchoParkv2\bakeoff\dollarsmono
$env:UV_CACHE_DIR = 'D:\UE\EchoParkv2\bakeoff\_cache\uv'
$env:UV_PYTHON_INSTALL_DIR = 'D:\UE\EchoParkv2\bakeoff\_cache\python'
$env:PIP_CACHE_DIR = 'D:\UE\EchoParkv2\bakeoff\_cache\pip'
$env:HF_HOME = 'D:\UE\EchoParkv2\bakeoff\_cache\hf'
$env:TORCH_HOME = 'D:\UE\EchoParkv2\bakeoff\_cache\torch'
$env:TEMP = 'D:\UE\EchoParkv2\bakeoff\_cache\tmp'
$env:TMP = $env:TEMP
New-Item -ItemType Directory -Force $env:TEMP,third_party | Out-Null
uv venv --python 3.12 .venv
$py = '.\.venv\Scripts\python.exe'
uv pip install --python $py opencv-python-headless pyvirtualcam python-osc
curl.exe -fsSL https://kilimanjaro.dollarsmocap.com/DollarsMoCapLiveLink_UE5.3-5.9.zip -o third_party\DollarsMoCapLiveLink_UE5.3-5.9.zip
curl.exe -fsSL https://kilimanjaro.dollarsmocap.com/UE5/Dollars.zip -o third_party\Dollars.zip
~~~

Resolved Python 3.12.16, numpy 2.5.5, opencv-python-headless 5.1.0.95, pyvirtualcam 0.15.0 and python-osc 1.10.3. Plugin ZIPs are for inspection only.

~~~powershell
$py = '.\.venv\Scripts\python.exe'
& $py feed_clip.py --self-test
& $py feed_clip.py --self-test --clip ..\clips\c2_duo.mp4 --out out/test/duo
& $py udp_log.py --self-test
.\record_window.cmd --self-test
Get-ChildItem ..\clips\*.mp4 | ForEach-Object { .\capture_all.cmd --clip $_.FullName --dry-run }
~~~

- OBS backend sent 72 frames in 3.003 s and 90 in 3.000 s. DirectShow negotiated 1920x1080 NV12 at 23.98 and 30 fps. Over a 2.3 s read with endpoint rounding, ffmpeg returned 56 and 70 frames. Matching reduced grayscale images identified 55 and 69 distinct source frames.
- Private loopback test decoded /hip ,if [7, 1.25] standalone and bundled, and kept an opaque packet byte for byte. A separate ephemeral port test stopped on file creation.
- gdigrab by title showed an overlapping window. PrintWindow with client-only and full-content flags (3) worked even under overlap. The recorder sends BGRA frames to portable ffmpeg. Decoded 60 frames at 1280x720 in the two-second file. The thumbnail showed the Unity grid, side controls and video panel. Moving live content still needs verification. Avoid minimising, resizing or locking the desktop.
- Dry runs planned 39.036 or 39.000 seconds per clip. No live workers ran together.

Standalone examples for later use, each from this folder. All four commands accept --help.

~~~powershell
.\.venv\Scripts\python.exe feed_clip.py --clip ..\clips\c1_solo.mp4 --loops 3 --hold-seconds 3 --out out\manual
.\.venv\Scripts\python.exe udp_log.py --ports 39639-39643 --seconds 45 --stop-file out\manual\stop --out out\manual
.\record_window.cmd --seconds 45 --out out\manual
~~~

## Job 0008a, 21 Dec 2026

From bakeoff\dollarsmono with a fresh handshake, the exact command was .\.venv\Scripts\python.exe -u live.py. This one-shot watcher creates READY, waits for GO, runs capture_all.cmd in duo, group, hard, solo order and creates CAPTURED. Old flags remain as evidence. Do not reuse stale flags. memory.ps1 sums Dedicated Usage across the application's adapters once a second into memory.csv. Port 12351 packets include json_text and base64. The independent UDP self-test covers both. No new packages. The initial memory probe encountered a pre-existing stop directory, so the counter was verified under out/test/new.

The lead controlled MONO. See LEAD_NOTES.md for actual settings and the camera startup failure. The duo had UDP, so the no-data retry did not apply. Its preview and the beginning of the group preview contain unrelated webcam imagery. Keep raw files local. No valid stance data. These commands reproduce the measurements for these specific takes and slot assignments. The analysis selects the latest take, so recheck cutoffs and IDs before using it on another run.

~~~powershell
$py = '.\.venv\Scripts\python.exe'
& $py measure.py
& $py stats.py
& $py lag.py
& $py pairs.py c2_duo 2,30 2,110 2,240
& $py pairs.py c3_group 3,90 3,150 3,240
& $py pairs.py c4_hard 3,60 3,228 3,285
& $py pairs.py c1_solo 2,90 2,150 2,240
~~~
