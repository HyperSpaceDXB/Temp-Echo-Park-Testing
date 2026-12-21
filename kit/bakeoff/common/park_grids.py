"""One labelled park still per available clip, at the frames used by job 0009."""
import argparse
import json
import math

import cv2
import numpy as np

from grids import STILLS
from park_measure import RESULTS, completed, park_root

WIDTH, HEIGHT = 640, 400
INK, WHITE, MINT = (45, 29, 16), (255, 255, 255), (213, 230, 105)


def caption(image, text, x, y, color=WHITE):
    cv2.putText(image, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, .68, color, 2, cv2.LINE_AA)


def tile(folder, frame):
    metrics = json.loads((folder/'metrics.json').read_text(encoding='utf8'))
    cap = cv2.VideoCapture(str(folder/'overlay.mp4'))
    try:
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame)
        ok, image = cap.read()
        if not ok:
            raise ValueError('no overlay frame')
    finally:
        cap.release()
    card = np.full((HEIGHT, WIDTH, 3), INK, dtype=np.uint8)
    card[40:] = cv2.resize(image, (WIDTH, HEIGHT-40), interpolation=cv2.INTER_AREA)
    caption(card, f"{metrics['candidate']} / {folder.parent.name}", 14, 28)
    caption(card, f"{metrics['fps_end_to_end']:.1f} fps", 500, 28, MINT)
    return card


def build(root, dest, clip, frame):
    cards = []
    for folder in completed(root, clip):
        try:
            cards.append(tile(folder, frame))
        except (OSError, ValueError, KeyError, TypeError, cv2.error) as exc:
            print('SKIP', folder, exc)
    if not cards:
        print('SKIP no overlays', clip)
        return
    cols = math.ceil(math.sqrt(len(cards)))
    rows = math.ceil(len(cards)/cols)
    grid = np.full((rows*HEIGHT+48, cols*WIDTH, 3), INK, dtype=np.uint8)
    caption(grid, f'ECHO PARK   /   {clip}   /   frame {frame}', 14, 31, MINT)
    for i, card in enumerate(cards):
        y = 48 + (i//cols)*HEIGHT
        x = (i%cols)*WIDTH
        grid[y:y+HEIGHT, x:x+WIDTH] = card
    dest.mkdir(parents=True, exist_ok=True)
    path = dest/f'grid_park_{clip}.jpg'
    for quality in range(94, 29, -8):
        ok, jpg = cv2.imencode('.jpg', grid, [cv2.IMWRITE_JPEG_QUALITY, quality])
        if ok and jpg.nbytes < 2_000_000:
            path.write_bytes(jpg.tobytes())
            print(path, len(cards), 'tiles,', jpg.nbytes, 'bytes')
            return
    raise ValueError(f'Could not fit {clip} in 2 MB')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true', help='read and write inside final_parktest')
    root = park_root(parser.parse_args().test)
    for clip, frame in STILLS.items():
        build(root, (root if root.name == 'final_parktest' else RESULTS)/'stills', clip, frame)
