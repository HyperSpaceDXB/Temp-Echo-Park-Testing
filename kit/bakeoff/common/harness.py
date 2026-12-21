"""Add bakeoff/common to sys.path and import harness as h. See selftest.py.

with h.Run(clip, out, sync=torch.cuda.synchronize) as run:
    model = load_model()  # baseline sampled before loading
    tracker = h.Tracker()
    for i, image in run.frames():
        with run.time("total_per_frame"):
            with run.time("detect_per_frame"):
                boxes = detect(image)  # pixel xywh
            with run.time("pose_per_person", len(boxes)):
                people = infer(image, boxes)  # list of README dicts in box order
            for p, tid in zip(people, tracker.update(boxes), strict=True):
                p["track"] = tid
        run.write(i, image, people)
    run.finish(candidate=..., variant=..., runtime=..., ran_in="windows-native",
               added_delay_frames=0, other_gpu_jobs_running=True, output=...,
               vram_peak_mb_process=torch.cuda.max_memory_allocated()/2**20, notes="")

Use native JSON numbers. For one-pass models omit detect, time the whole batch
as pose, and explain in notes. Empty buckets are zero. Use sync=None only for
synchronous calls. NVML uses device 0 by default. Memory units are MiB.
"""
import json
import math
import threading
from contextlib import contextmanager
from pathlib import Path
from time import perf_counter

import cv2
import numpy as np
import pynvml as nv

EDGES = [('head', 'neck'), ('neck', 'pelvis'), ('l_shoulder', 'r_shoulder'),
         ('l_hip', 'r_hip')]
for side in ('l_', 'r_'):
    for root, chain in [('neck', 'shoulder elbow wrist'), ('pelvis', 'hip knee ankle'),
                        (side+'ankle', 'heel big_toe'), (side+'ankle', 'big_toe'),
                        (side+'shoulder', 'hip')]:
        for joint in chain.split():
            EDGES.append((root, side+joint))
            root = side+joint
JOINTS = {j for edge in EDGES for j in edge}
CONTACT = {'l_heel', 'r_heel', 'l_toe', 'r_toe', 'l_big_toe', 'r_big_toe'}
BUCKETS = ('detect_per_frame', 'pose_per_person', 'total_per_frame')


def check(ok, field):
    if not ok:
        raise ValueError(f'Missing or invalid {field}')


def number(x):
    return type(x) in (int, float) and math.isfinite(x)


def vector(v, n):
    return isinstance(v, (list, tuple)) and len(v) == n and all(map(number, v))


def validate_pose(row):
    check(isinstance(row, dict) and type(row.get('frame')) is int and row['frame'] >= 0, 'frame')
    check(isinstance(row.get('people'), list), 'people')
    seen = set()
    for p in row['people']:
        check(isinstance(p, dict) and type(p.get('track')) is int and p['track'] not in seen, 'track')
        seen.add(p['track'])
        check(vector(p.get('bbox_xywh'), 4) and min(p['bbox_xywh'][2:]) > 0, 'bbox_xywh')
        for key in ('kp2d', 'kp3d_m', 'contact'):
            if key != 'kp2d' and key not in p:
                continue
            check(isinstance(p.get(key), dict), key)
            for j, v in p[key].items():
                if key == 'contact':
                    ok = j in CONTACT and number(v) and 0 <= v <= 1
                else:
                    ok = j in JOINTS and vector(v, 3) and (key != 'kp2d' or 0 <= v[2] <= 1)
                check(ok, f'{key}.{j}')


def validate_metrics(m):
    for key in ('candidate', 'variant', 'clip', 'runtime', 'notes'):
        check(isinstance(m.get(key), str), key)
    check(m.get('ran_in') in ('windows-native', 'docker'), 'ran_in')
    check(type(m.get('other_gpu_jobs_running')) is bool, 'other_gpu_jobs_running')
    for key in ('frames', 'added_delay_frames'):
        check(type(m.get(key)) is int and m[key] >= int(key == 'frames'), key)
    check(vector(m.get('resolution'), 2) and all(type(n) is int and n > 0 for n in m['resolution']), 'resolution')
    for key in ('clip_fps', 'people_per_frame_mean', 'fps_end_to_end', 'vram_peak_mb_process',
                'vram_peak_mb_gpu_total', 'vram_baseline_mb_gpu_total'):
        check(number(m.get(key)) and m[key] >= 0, key)
    check(m['clip_fps'] > 0, 'clip_fps')
    for key in BUCKETS:
        stats = m['timing_ms'][key]
        for k in ('mean', 'p95'):
            check(number(stats.get(k)) and stats[k] >= 0, key+'.'+k)
    o = m['output']
    check(type(o.get('joint_count')) is int and o['joint_count'] >= 0, 'joint_count')
    check(isinstance(o.get('rotation_format'), str), 'rotation_format')
    for k in ('gives_rotations', 'has_heel_toe', 'has_contact', 'per_joint_confidence', 'causal'):
        check(type(o.get(k)) is bool, k)


def next_boxes(previous, image):
    """XYXY crops from the previous pose only, 1.2 times its width and height."""
    boxes = []
    for person in previous:
        points = np.asarray([p[:2] for p in person['kp2d'].values() if p[2] > 0])
        if len(points) < 2:
            continue
        lo, hi = points.min(0), points.max(0)
        pad = (hi-lo)*.1
        lo, hi = np.maximum(0, lo-pad), np.minimum(image.shape[1::-1], hi+pad)
        if np.all(hi-lo >= 1):
            boxes.append([*lo, *hi])
    return np.asarray(boxes, dtype=np.float32).reshape(-1, 4)


class Tracker:
    def __init__(self):
        self.previous = {}
        self.next_id = 1

    def update(self, boxes):
        centers = [(x+w/2, y+h/2) for x, y, w, h in boxes]
        ids = [None]*len(centers)
        used = set()
        for _, tid, i in sorted((math.dist(old, new), tid, i)
                                for tid, old in self.previous.items()
                                for i, new in enumerate(centers)):
            if ids[i] is None and tid not in used:
                ids[i] = tid
                used.add(tid)
        for i in sorted(range(len(ids)), key=centers.__getitem__):
            if ids[i] is None:
                ids[i] = self.next_id
                self.next_id += 1
        self.previous = dict(zip(ids, centers))
        return ids


def overlay(image, people):
    image = image.copy()
    for p in people:
        tid = p['track']
        color = tuple(map(int, cv2.cvtColor(np.uint8([[[(tid*67)%180, 210, 255]]]),
                                            cv2.COLOR_HSV2BGR)[0, 0]))
        x, y, w, h = map(round, p['bbox_xywh'])
        cv2.rectangle(image, (x, y), (x+w, y+h), color, 2)
        cv2.putText(image, str(tid), (x, max(28, y-5)), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 3)
        pts = {j: (round(u), round(v)) for j, (u, v, c) in p['kp2d'].items() if c > 0}
        for a, b in EDGES:
            if a in pts and b in pts:
                cv2.line(image, pts[a], pts[b], color, 3, cv2.LINE_AA)
        for pt in pts.values():
            cv2.circle(image, pt, 5, color, -1)
    return image


class Run:
    def __init__(self, clip, out, sync=None, gpu=0):
        self.clip, self.out = Path(clip), Path(out)
        self.sync, self.gpu = sync, gpu
        self.samples = {k: [] for k in BUCKETS}
        self.count = self.people = 0
        self.stop = threading.Event()
        self.error = None

    def memory(self):
        return nv.nvmlDeviceGetMemoryInfo(self.device).used / 2**20

    def sample(self):
        try:
            while not self.stop.wait(.02):
                self.peak = max(self.peak, self.memory())
        except Exception as e:
            self.error = e

    def __enter__(self):
        self.out.mkdir(parents=True, exist_ok=True)
        nv.nvmlInit()
        try:
            self.device = nv.nvmlDeviceGetHandleByIndex(self.gpu)
            self.baseline = self.peak = self.memory()
            self.cap = cv2.VideoCapture(str(self.clip))
            self.fps = self.cap.get(cv2.CAP_PROP_FPS)
            self.size = tuple(int(self.cap.get(k)) for k in (3, 4))
            check(self.cap.isOpened() and self.fps > 0, self.clip)
            self.video = cv2.VideoWriter(str(self.out/'overlay.mp4'),
                                         cv2.VideoWriter_fourcc(*'mp4v'), self.fps, self.size)
            check(self.video.isOpened(), 'overlay.mp4')
            self.file = (self.out/'poses.jsonl').open('w', encoding='utf8')
            self.thread = threading.Thread(target=self.sample, daemon=True)
            self.thread.start()
            return self
        except BaseException:
            self.__exit__()
            raise

    def __exit__(self, *exc):
        self.stop.set()
        if hasattr(self, 'thread') and self.thread.is_alive():
            self.thread.join()
        nv.nvmlShutdown()
        if hasattr(self, 'cap'):
            self.cap.release()
        if hasattr(self, 'video'):
            self.video.release()
        if hasattr(self, 'file'):
            self.file.close()

    def frames(self):
        while True:
            ok, image = self.cap.read()
            if not ok:
                break
            index = self.count
            yield index, image
            check(self.count == index+1, 'frame write')

    @contextmanager
    def time(self, bucket, people=1):
        check(bucket in BUCKETS and type(people) is int and people >= 0, bucket)
        if self.sync:
            self.sync()
        start = perf_counter()
        yield
        if self.sync:
            self.sync()
        ms = (perf_counter()-start)*1000
        n = people if bucket == 'pose_per_person' else 1
        if self.count >= 20 and n:
            self.samples[bucket].extend([ms/n]*n)

    def write(self, i, image, people):
        check(i == self.count and image.shape[1::-1] == self.size, 'frame index or size')
        row = dict(frame=i, people=people)
        validate_pose(row)
        self.file.write(json.dumps(row, allow_nan=False)+'\n')
        self.video.write(overlay(image, people))
        self.people += len(people)
        self.count += 1

    def finish(self, **metadata):
        check(self.count > 0, 'frames')
        check(len(self.samples['total_per_frame']) == max(0, self.count-20), 'total_per_frame count')
        self.stop.set()
        self.thread.join()
        if self.error:
            raise self.error
        timing = {k: dict(mean=float(np.mean(v)), p95=float(np.percentile(v, 95)))
                  if v else dict(mean=0, p95=0) for k, v in self.samples.items()}
        ms = timing['total_per_frame']['mean']
        metrics = dict(**metadata, clip=self.clip.name, frames=self.count, resolution=self.size,
                       clip_fps=self.fps, people_per_frame_mean=self.people/self.count,
                       timing_ms=timing, fps_end_to_end=1000/ms if ms else 0,
                       vram_peak_mb_gpu_total=max(self.peak, self.memory()),
                       vram_baseline_mb_gpu_total=self.baseline)
        validate_metrics(metrics)
        (self.out/'metrics.json').write_text(json.dumps(metrics, indent=2, allow_nan=False)+'\n',
                                             encoding='utf8')
        return metrics
