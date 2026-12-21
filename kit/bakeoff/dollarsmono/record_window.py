import argparse, ctypes as c, json, subprocess, time
from ctypes import wintypes as w
from pathlib import Path
import cv2, numpy as np
from shared import FF, ROOT, stamp

def main():
    p = argparse.ArgumentParser(description="Record Dollars_MONO client via PrintWindow and portable ffmpeg. Keep restored at fixed size.")
    p.add_argument("--seconds",type=float)
    p.add_argument("--out",type=Path,help="directory for window.mp4")
    p.add_argument("--ready",type=Path)
    p.add_argument("--stop-file",type=Path)
    p.add_argument("--self-test",action="store_true",help="record two seconds and check picture")
    a = p.parse_args()
    if a.self_test:
        a.seconds = 2
    if not a.seconds or a.seconds<=0:
        p.error("positive --seconds required")
    out = a.out or (ROOT/"out/test/window" if a.self_test else Path.cwd())
    out.mkdir(parents=True,exist_ok=True)
    path = out/"window.mp4"
    u,g = c.windll.user32,c.windll.gdi32
    u.SetProcessDPIAware()
    h = u.FindWindowW(None,"Dollars_MONO")
    def size():
        r = w.RECT()
        if not h or not u.IsWindowVisible(h) or u.IsIconic(h) or not u.GetClientRect(h,c.byref(r)):
            raise RuntimeError("Dollars_MONO must be open and restored")
        return r.right,r.bottom
    W,H = size()
    fps = 30
    frame = np.empty((H,W,4),np.uint8)
    proc = subprocess.Popen([FF,"-loglevel","error","-y","-f","rawvideo","-pixel_format","bgra",
        "-video_size",f"{W}x{H}","-framerate",str(fps),"-i","pipe:0","-vf","pad=ceil(iw/2)*2:ceil(ih/2)*2",
        "-c:v","libx264","-threads","3","-preset","ultrafast","-crf","18","-pix_fmt","yuv420p",path],stdin=subprocess.PIPE)
    dc = u.GetDC(h)
    mem = g.CreateCompatibleDC(dc)
    bm = g.CreateCompatibleBitmap(dc,W,H)
    old = g.SelectObject(mem,bm)
    n = 0
    start = time.perf_counter()
    try:
        with (out/"window_log.jsonl").open("w",buffering=1) as log:
            while n < round(a.seconds*fps):
                time.sleep(max(0,start+n/fps-time.perf_counter()))
                if a.stop_file and a.stop_file.exists():
                    break
                if size() != (W,H) or not u.PrintWindow(h,mem,3):
                    raise RuntimeError("window resized or PrintWindow failed")
                t = stamp()
                if g.GetBitmapBits(bm,frame.nbytes,frame.ctypes.data_as(c.c_void_p)) != frame.nbytes:
                    raise RuntimeError("bitmap read failed")
                if not n and frame[:,:,:3].std()<5:
                    raise RuntimeError("blank window")
                proc.stdin.write(frame)
                log.write(json.dumps(dict(**t,frame=n))+"\n")
                if not n and a.ready:
                    a.ready.touch()
                n += 1
    finally:
        g.SelectObject(mem,old)
        g.DeleteObject(bm)
        g.DeleteDC(mem)
        u.ReleaseDC(h,dc)
        proc.stdin.close()
        proc.wait()
    if proc.returncode:
        raise RuntimeError(f"ffmpeg exited {proc.returncode}")
    print(path, W,H,n,"frames",round(time.perf_counter()-start,3),"s")
    if a.self_test:
        cap = cv2.VideoCapture(str(path))
        assert cap.get(cv2.CAP_PROP_FRAME_COUNT)==n==60
        ok,f = cap.read()
        assert ok and f.std()>5
        print("PASS decoded, pixel std",round(f.std(),2))
        cap.release()

if __name__ == "__main__":
    main()
