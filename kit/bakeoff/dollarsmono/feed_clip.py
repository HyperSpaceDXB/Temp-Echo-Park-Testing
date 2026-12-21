import argparse, json, subprocess, time
from pathlib import Path
import cv2, pyvirtualcam
import numpy as np
from shared import FF, ROOT, stamp

def main():
    p = argparse.ArgumentParser(description="Send a clip to OBS Virtual Camera at source fps.")
    p.add_argument("--clip", type=Path)
    p.add_argument("--loops", type=int, default=1)
    p.add_argument("--hold-seconds", type=float, default=3)
    p.add_argument("--out", type=Path)
    p.add_argument("--self-test", action="store_true", help="Read three seconds back through DirectShow")
    a = p.parse_args()
    if a.self_test:
        a.clip = a.clip or ROOT.parent / "clips/c1_solo.mp4"
        a.loops, a.hold_seconds = 1, 0
    if not a.clip or a.loops < 1 or a.hold_seconds < 0:
        p.error("provide --clip, positive loops and nonnegative hold")
    out = a.out or (ROOT/"out/test/feed" if a.self_test else Path.cwd())
    out.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(a.clip))
    fps = cap.get(cv2.CAP_PROP_FPS)
    if not fps or not cap.isOpened():
        p.error("cannot read clip or frame rate")
    size = (1920,1080)
    reader = None
    samples = []
    with pyvirtualcam.Camera(*size, fps, fmt=pyvirtualcam.PixelFormat.BGR, backend="obs") as cam, \
         (out/"feed_log.jsonl").open("w", buffering=1) as log:
        print(cam.device, size, fps, flush=True)
        n = 0
        def send(frame, loop, index):
            nonlocal n, start
            if not n:
                start = time.perf_counter()
            time.sleep(max(0, start+n/fps-time.perf_counter()))
            cam.send(frame)
            log.write(json.dumps(dict(**stamp(), loop=loop, frame=index))+"\n")
            n += 1
        start = 0
        for loop in range(1,a.loops+1):
            if loop > 1 and not cap.set(cv2.CAP_PROP_POS_FRAMES,0):
                raise RuntimeError("rewind failed")
            idx = 0
            while True:
                ok, frame = cap.read()
                if not ok:
                    break
                if frame.shape[1::-1] != size:
                    frame = cv2.resize(frame,size)
                if not n:
                    for _ in range(round(fps*a.hold_seconds)):
                        send(frame,0,0)
                send(frame,loop,idx)
                idx += 1
                if a.self_test:
                    if reader is None:
                        # DirectShow negotiates the size from the active producer.
                        reader = subprocess.Popen([FF,"-hide_banner","-nostats","-f","dshow","-i",
                            "video=OBS Virtual Camera","-t","2.3","-vf","scale=64:36,format=gray",
                            "-fps_mode","passthrough","-f","rawvideo","-y",out/"read.gray"],
                            stderr=subprocess.PIPE)
                    samples.append(cv2.resize(cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY),(64,36),interpolation=cv2.INTER_AREA))
                    if idx >= round(3*fps):
                        break
            if idx == 0 or (not a.self_test and idx < cap.get(cv2.CAP_PROP_FRAME_COUNT)):
                raise RuntimeError(f"incomplete loop {loop}: {idx}")
        time.sleep(max(0,start+n/fps-time.perf_counter()))
        print(f"sent {n} frames in {time.perf_counter()-start:.3f}s")
    cap.release()
    if reader:
        try:
            info = reader.communicate(timeout=5)[1].decode(errors="replace")
        except subprocess.TimeoutExpired:
            reader.kill()
            reader.wait()
            raise
        print(info)
        assert reader.returncode == 0 and "1920x1080" in info.split("Output #")[0]
        frames = np.fromfile(out/"read.gray",np.uint8).reshape(-1,36,64)
        ref = np.array(samples,dtype=float)
        ids = [int(np.argmin(np.abs(ref-f).mean(axis=(1,2)))) for f in frames]
        print(f"read {len(ids)} frames in 2.3s ({len(ids)/2.3:.2f} fps), matched {len(set(ids))} distinct source frames")
        assert abs(len(ids)-2.3*fps)<3 and len(set(ids))>0.7*len(ids) and ids[-1]>ids[0]

if __name__ == "__main__":
    main()
