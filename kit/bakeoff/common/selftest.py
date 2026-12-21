"""Run with common/.venv/Scripts/python.exe. Outputs stay in common/out/selftest."""
import json
from pathlib import Path

import cv2
import harness as h

ROOT = Path(__file__).resolve().parent
CLIP = ROOT.parent/'clips/c1_solo.mp4'
OUT = ROOT/'out/selftest'
BOX = [720, 110, 480, 880]
POINTS = {'head': [960, 170, 1], 'neck': [960, 265, 1], 'pelvis': [960, 575, 1]}
for side, sign in [('l_', 1), ('r_', -1)]:
    for name, dx, y in [('shoulder', 100, 280), ('elbow', 160, 370), ('wrist', 205, 480),
                        ('hip', 70, 575), ('knee', 95, 750), ('ankle', 120, 945)]:
        POINTS[side+name] = [960+sign*dx, y, 1]


def main():
    tracker = h.Tracker()
    assert tracker.update([BOX, [0, 0, 20, 30]]) == [2, 1]
    assert tracker.update([[10, 0, 20, 30], BOX]) == [1, 2]
    tracker = h.Tracker()
    with h.Run(CLIP, OUT) as run:
        expected = int(run.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        for i, image in run.frames():
            with run.time('total_per_frame'):
                with run.time('detect_per_frame'):
                    boxes = [BOX]
                with run.time('pose_per_person'):
                    person = dict(track=tracker.update(boxes)[0], bbox_xywh=BOX, kp2d=POINTS)
            run.write(i, image, [person])
        run.finish(candidate='fake', variant='stick', runtime='Python CPU',
                   ran_in='windows-native', other_gpu_jobs_running=True,
                   vram_peak_mb_process=0, added_delay_frames=0, notes='Harness test only',
                   output=dict(joint_count=len(POINTS), gives_rotations=False, rotation_format='',
                               has_heel_toe=False, has_contact=False, per_joint_confidence=False,
                               causal=True))
    metrics = json.loads((OUT/'metrics.json').read_text())
    h.validate_metrics(metrics)
    assert expected == metrics['frames'] > 20 and metrics['people_per_frame_mean'] == 1
    assert metrics['vram_peak_mb_gpu_total'] >= metrics['vram_baseline_mb_gpu_total'] > 0
    for key, values in run.samples.items():
        assert len(values) == expected-20
        assert metrics['timing_ms'][key]['p95'] == h.np.percentile(values, 95)
    print(f'metrics.json OK: {expected-20} timed frames, 20 warm-up, NVML baseline and peak')
    rows = (OUT/'poses.jsonl').read_text().splitlines()
    assert len(rows) == expected
    for i, line in enumerate(rows):
        row = json.loads(line)
        h.validate_pose(row)
        assert row == dict(frame=i, people=[person])
    print(f'poses.jsonl OK: {expected} ordered frames, {len(POINTS)} joints')
    video = cv2.VideoCapture(str(OUT/'overlay.mp4'))
    try:
        assert abs(video.get(5)-metrics['clip_fps']) < .01
        for i in range(expected):
            ok, frame = video.read()
            assert ok and frame.shape[:2] == (1080, 1920)
            assert frame[170, 960, 1] > 180
        assert not video.read()[0]
    finally:
        video.release()
    print(f'overlay.mp4 OK: decoded {expected} frames at 1920x1080 with stick figure')
    for validator, bad in [(h.validate_metrics, {**metrics, 'runtime': None}),
                           (h.validate_pose, dict(frame=0, people=[{**person, 'kp2d': {'nose': [1,2,1]}}]))]:
        try:
            validator(bad)
        except ValueError:
            continue
        raise AssertionError('accepted invalid input')
    print('PASS: tracking, output validation and rejection checks')


if __name__ == '__main__':
    main()
