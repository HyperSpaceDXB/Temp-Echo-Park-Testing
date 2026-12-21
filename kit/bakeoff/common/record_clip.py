"""Record a DirectShow camera by name. Escape cancels the take."""
import argparse
from datetime import datetime
import math
from pathlib import Path
import re
import subprocess as sp

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FF = ROOT/'_tools/ffmpeg/bin/ffmpeg.exe'


def mode(source):
    listing = sp.run([FF, '-hide_banner', '-f', 'dshow', '-list_options', 'true', '-i', source],
                     capture_output=True, encoding='utf8', errors='replace').stderr
    options = []
    for fmt, value, w, h, fps in re.findall(
            r'(pixel_format|vcodec)=(\w+).*?max s=(\d+)x(\d+) fps=([\d.]+)', listing):
        if int(w) <= 1920 and int(h) <= 1080:
            options.append((int(w)*int(h), float(fps), w+'x'+h, '-'+fmt, value))
    if not options:
        raise RuntimeError('No supported DirectShow mode found.\n'+listing)
    return max(options)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--camera', default='ASUS FHD webcam')
    parser.add_argument('--seconds', type=float, default=20)
    args = parser.parse_args()
    if not math.isfinite(args.seconds) or args.seconds < 0.1:
        parser.error('seconds must be at least 0.1')
    source = 'video='+args.camera
    _, fps, size, flag, fmt = mode(source)
    print(args.camera, size, fps, fmt, flush=True)
    target = ROOT/'clips'/datetime.now().strftime('webcam_%Y%m%d-%H%M%S.mp4')
    temp = target.with_suffix('.partial.mp4')
    # Use camera timestamps for the take. Only the small preview runs at 10 fps.
    # Round to the nearest frame. DirectShow can timestamp frame 60 just before 2 s.
    graph = ('[0:v]setpts=PTS-STARTPTS,split[a][b];'
             f'[a]trim=start=5:duration={args.seconds-0.5/fps},setpts=PTS-STARTPTS[record];'
             '[b]fps=10,scale=800:450:force_original_aspect_ratio=decrease,'
             'pad=800:450:(ow-iw)/2:(oh-ih)/2[preview]')
    cmd = [FF, '-nostdin', '-n', '-loglevel', 'error', '-f', 'dshow', '-rtbufsize', '256M',
           flag, fmt, '-video_size', size, '-framerate', str(fps), '-i', source,
           '-filter_complex', graph, '-map', '[record]', '-an', '-c:v', 'libx264',
           '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-fps_mode', 'passthrough',
           '-t', str(args.seconds), temp, '-map', '[preview]', '-t', str(5+args.seconds),
           '-pix_fmt', 'bgr24', '-f', 'rawvideo', 'pipe:1']
    with sp.Popen(cmd, stdout=sp.PIPE) as proc:
        try:
            i = 0
            while data := proc.stdout.read(800*450*3):
                frame = np.frombuffer(data, np.uint8).reshape(450, 800, 3).copy()
                label = f'Starting in {5-i//10}' if i < 50 else f'REC {(i-50)/10:.1f}s'
                cv2.putText(frame, label, (24, 56), cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 0, 255), 3)
                cv2.imshow('Echo Park | Esc to cancel', frame)
                if cv2.waitKey(1) == 27:
                    return
                i += 1
            if proc.wait() or i <= 50:
                raise RuntimeError('Camera or encoder failed')
            temp.rename(target)
            print(target)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
            cv2.destroyAllWindows()
            temp.unlink(missing_ok=True)


if __name__ == '__main__':
    main()
