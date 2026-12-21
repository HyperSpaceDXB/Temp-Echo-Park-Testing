import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FF = ROOT.parent / "_tools/ffmpeg/bin/ffmpeg.exe"

def stamp():
    return dict(perf_counter=time.perf_counter(), utc=datetime.now(timezone.utc).isoformat())
