"""Paired 1, 2 and 5 person measurements on the same c3 frames."""
from run import h, cv2, torch, pose, load_model, ProcessVRAM
from native import ROOT
from time import perf_counter
from itertools import islice
import numpy as np
import sys,json


def now():
    torch.cuda.synchronize()
    return perf_counter()


variant,mode = sys.argv[1:3]
out = ROOT/'out'/'scaling'/f'{variant}-{mode}'
with h.Run(ROOT.parent/'clips/c3_group.mp4',out,sync=torch.cuda.synchronize) as run:
    monitor = ProcessVRAM()
    m = load_model(variant,mode)
    tracker = h.Tracker()
    rows = []
    for i,bgr in islice(run.frames(),120):
        row = {'frame': i}
        with run.time('total_per_frame'):
            t0 = now()
            rgb = cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB)
            boxes = m.detect(rgb)
            row['detect_ms'] = (now()-t0)*1000
            row['n'] = len(boxes)
            # Rotate the order. All three see the same detections and detector time.
            sizes = [1,2,5]
            for n in sizes[i%3:]+sizes[:i%3]:
                t = now()
                people = [pose(p) for p in m.predict(rgb,boxes=boxes[:n])]
                row[str(n)] = (now()-t)*1000
                if n==5:
                    group = people
            for p,tid in zip(group,tracker.update([p['bbox_xywh'] for p in group]),strict=True):
                p['track'] = tid
        run.write(i,bgr,group)
        if i>=20 and len(boxes)>=5:
            rows.append(row)
    assert len(rows)
    data = dict(variant=variant,mode=mode,frames=len(rows),peak_process_mib=monitor.finish(),
                other_gpu_jobs_running=monitor.other,baseline_gpu_mib=run.baseline,peak_gpu_mib=run.peak,detail=rows)
    for n in [1,2,5]:
        total = np.array([r['detect_ms']+r[str(n)] for r in rows])
        data[str(n)] = dict(mean_ms=float(total.mean()),p95_ms=float(np.percentile(total,95)),
                            pose_ms_person=float(np.mean([r[str(n)] for r in rows])/n))
    (out/'paired.json').write_text(json.dumps(data,indent=2))
    del data['detail']
    print(json.dumps(data))
