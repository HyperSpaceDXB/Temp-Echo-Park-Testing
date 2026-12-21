"""Job 0009. Offline only. Run with common/.venv/Scripts/python.exe after measure.py."""
from collections import defaultdict
from functools import lru_cache
import json
import math
import numpy as np
from measure import BASE, FINAL, CLIPS, JOINTS, STRIDE, validate

DANCERS = dict(zip(CLIPS,[1,2,5,2]))
REF = BASE/'sam3dbody/out/sam3dbody'
GROUP = 'c3_group'


def iou(a,b):
    x,y,w,h = a
    u,v,s,t = b
    area = max(0,min(x+w,u+s)-max(x,u))*max(0,min(y+h,v+t)-max(y,v))
    return area/(w*h+s*t-area)


def match(left,right,gate=False):
    """Maximize total overlap with each box used at most once, allowing misses."""
    scores = []
    for x,y,w,h in left:
        row = []
        for u,v,s,t in right:
            score = iou((x,y,w,h),(u,v,s,t))
            if gate and score < .25 and (abs(y+h/2-v-t/2) > .35*h or abs(x+w/2-u-s/2) > .45*h):
                score = 0
            row.append(score)
        scores.append(row)

    @lru_cache(None)
    def solve(i,used):
        if i==len(left):
            return 0,()
        best = solve(i+1,used)
        for j,score in enumerate(scores[i]):
            if score >= .10 and not used & (1<<j):
                value,pairs = solve(i+1,used | (1<<j))
                best = max(best,(value+score,((i,j),)+pairs))
        return best
    return solve(0,0)[1]


def boxes(people):
    return [p['bbox_xywh'] for p in people]


def roster(clip,frames):
    # The BPE detector retained the initial IDs, including the return after the
    # first crossing. Its extra court boxes start later. Interpolate positions
    # only for the presence test, never poses for alignment or derivatives.
    starts = sorted(frames[0], key=lambda p:p['bbox_xywh'][0])
    assert len(starts)==DANCERS[clip]
    tracks = []
    for start in starts:
        seen = [(i,p['bbox_xywh']) for i,row in enumerate(frames) for p in row
                if p['track']==start['track']]
        indices,coords = zip(*seen)
        assert len(indices) >= len(frames)-6
        tracks.append(np.stack([np.interp(np.arange(len(frames)),indices,col)
                                for col in zip(*coords)],axis=1).tolist())
    return list(zip(*tracks))


def dancers(frames,expected):
    selected,missing,extras = [],[],[]
    ids = [[] for _ in expected[0]]
    for i,(row,slots) in enumerate(zip(frames,expected,strict=True)):
        pairs = dict(match(slots,boxes(row),True))
        selected.append([row[j] for j in pairs.values()])
        for k in range(len(slots)):
            ids[k].append(row[pairs[k]]['track'] if k in pairs else None)
            if k not in pairs:
                missing.append([i,k])
        extras.extend([i,p['track']] for j,p in enumerate(row) if j not in pairs.values())
    n = len(frames)*len(ids)
    return selected,dict(expected_person_frames=n,missing=len(missing),dropout=len(missing)/n,
        missing_by_initial_person=[seq.count(None) for seq in ids],
        missing_frame_and_person=missing,false_person_frames=len(extras),
        false_frames=len(set(i for i,_ in extras)),false_frame_and_track=extras,
        frames_with_dropout=len(set(i for i,_ in missing)),
        matched_ids_by_person=ids)


def mean(values):
    return float(np.mean(values)) if len(values) else None


def summary(values):
    return dict(n=len(values),mean=mean(values))


def alignment(rows,ref):
    values = []
    pairs = 0
    for row,target in zip(rows,ref,strict=True):
        for i,j in match(boxes(row),boxes(target)):
            a,b = row[i],target[j]
            pairs += 1
            for k in JOINTS:
                if k in a['kp2d'] and k in b['kp2d']:
                    values.append(math.dist(a['kp2d'][k][:2],b['kp2d'][k][:2])/b['bbox_xywh'][3])
    return dict(**summary(values),person_frames=pairs)


def motion(rows,fps,flat):
    key = 'kp2d' if flat else 'kp3d_m'
    tracks = defaultdict(list)
    speeds = defaultdict(list)
    prev = {}
    for i,row in enumerate(rows):
        for p in row:
            tid = p['track']
            tracks[tid].append((i,p))
            if tid in prev and 'contact' in p:
                for k,prob in p['contact'].items():
                    name = k if 'heel' in k else k[:2]+'big_toe'
                    if name not in p[key] or name not in prev[tid][key]:
                        continue
                    v = math.dist(p[key][name],prev[tid][key][name])*fps
                    state = 'on' if prob>=.5 else 'off'
                    speeds[('heel' if 'heel' in k else 'toe')+'_'+state].append(v)
            if tid in prev:
                for k in JOINTS:
                    if k.endswith(('wrist','ankle')) and k in p[key] and k in prev[tid][key]:
                        if not flat:
                            speeds['steps'].append(math.dist(p[key][k],prev[tid][key][k]))
        prev = {p['track']:p for p in row}
    pooled = []
    by_id = {}
    for tid,seq in tracks.items():
        by_id[tid] = {}
        for k in JOINTS:
            data = [(i,*p[key][k][:(2 if flat else 3)],p['bbox_xywh'][3]) for i,p in seq if k in p[key]]
            values = []
            if data:
                a = np.asarray(data,dtype=float)
                for run in np.split(a,np.where(np.diff(a[:,0])!=1)[0]+1):
                    if len(run)<3:
                        continue
                    times = run[:,0]/fps
                    grid = np.arange(math.ceil(times[0]*30-1e-8),math.floor(times[-1]*30+1e-8)+1)/30
                    pts = np.stack([np.interp(grid,times,c) for c in run[:,1:-1].T],axis=1)
                    change = np.linalg.norm(np.diff(pts,n=2,axis=0),axis=1)
                    values.extend(change/np.interp(grid[1:-1],times,run[:,-1]) if flat else change*1000)
            by_id[tid][k] = summary(values)
            pooled.extend(values)
    steps = speeds.pop('steps',[])
    return dict(jitter=dict(unit='box heights/frame^2' if flat else 'mm/frame^2',**summary(pooled)),
                by_track_joint=by_id,feet_m_s={k:summary(v) for k,v in speeds.items()},
                wrist_ankle_steps=len(steps),over_30cm=sum(s>.3 for s in steps))


def exact(folder,m,count):
    n = str(count)
    if m['candidate']=='maxine':
        trace = json.loads((folder/'ready.json').read_text())['trace'][20:]
        return summary([det+pose for _,_,num,det,pose in trace if num==count])
    if 'total_ms_by_count' in m:
        size,ms = m['total_ms_by_count'].get(n,(0,None))
        return dict(n=size,mean=ms)
    for key in ['total_ms_by_people','total_ms_by_detection_count','timing_by_detected_count','by_count_ms']:
        if key in m:
            r = m[key].get(n)
            if not r:
                return summary([])
            ms = r.get('total_per_frame',r)['mean']
            return dict(n=r['frames'],mean=ms[-1] if isinstance(ms,list) else ms)
    if m['candidate']=='sam3dbody':
        r=json.loads(m['notes'].split('Timings by detection count ')[1]).get(n)
        return dict(n=r['frames'],mean=r['mean_ms']) if r else summary([])
    raise ValueError(folder)


def score(folder, anchors, targets, *, overlay=True):
    clip = folder.name
    label = folder.parent.name
    m,frames = validate(folder, overlay=overlay)
    real,presence = dancers(frames,anchors)
    flat = m['variant']=='rtmw-x-2d'
    motion_data = motion(real,m['clip_fps'],flat)
    if presence['false_person_frames']:
        raw = motion(frames,m['clip_fps'],flat)
        motion_data['including_extras'] = raw
    if label.endswith('-torch'):
        assert m['rotation_sets_copied']==sum(map(len,frames))
    timing = m['timing_ms']
    out = dict(candidate=m['candidate'],variant=m['variant'],runtime=m['runtime'],
               frames=len(frames),output=m['output'],delay_frames=m['added_delay_frames'],
               mean_people=m['people_per_frame_mean'],pose_ms=timing['pose_per_person']['mean'],
               detector_ms=timing['detect_per_frame']['mean'],frame_ms=timing['total_per_frame']['mean'],
               p95_ms=timing['total_per_frame']['p95'],fps=m['fps_end_to_end'],
               exact_count_frame_ms=exact(folder,m,DANCERS[clip]),
               gpu_peak_mib=m['vram_peak_mb_gpu_total'],baseline_mib=m['vram_baseline_mb_gpu_total'],
               process_mib=m['vram_peak_mb_process'] or None,presence=presence,
               alignment={k:alignment(real,r) for k,r in targets.items()},**motion_data)
    print(clip,label,len(frames),'miss',presence['missing'],'extra',presence['false_person_frames'],
          'jitter',out['jitter']['mean'],'ms',round(out['frame_ms'],2),flush=True)
    return out


def report(results):
    for v in STRIDE.values():
        if GROUP not in results.get(v+'-d10', {}) or GROUP not in results.get(v, {}):
            continue
        test = results[v+'-d10'][GROUP]
        base = results[v][GROUP]
        def absent(r):
            return set(map(tuple,r['presence']['missing_frame_and_person']))
        lost = sorted(absent(test)-absent(base))
        test['versus_every_frame'] = dict(ms_saved=base['frame_ms']-test['frame_ms'],
            newly_missing=len(lost),recovered=len(absent(base)-absent(test)),
            distinct_people_affected=len(set(k for i,k in lost)),newly_missing_frame_and_person=lost)
    data = dict(method=dict(
        jitter='30 Hz linear interpolation within contiguous track segments, pooled second-difference norms. 2D divides by interpolated middle box height.',
        presence='BPE detector frame-zero boxes in left-edge order, tracked by original ID. Interpolate missing boxes. Maximum total IoU >=0.10 per pair. For IoU below 0.25 require center offset at most 0.45 horizontally and 0.35 vertically in anchor heights.',
        alignment='One-to-one maximum IoU on matched dancers, minimum 0.10, per joint Euclidean pixels / reference box height.',
        feet='Pelvis-relative metres per second, native adjacent same-ID steps, current point probability >=0.5 is on.',
        timing='Whole warmed clips. exact_count_frame_ms additionally restricts to detector counts equal to known cast size.',
        extras='Unmatched detections are excluded from primary motion and alignment. including_extras contains motion on all tracks where different.'),
        variants=results)
    return data


def compare():
    results = {}
    for clip in CLIPS:
        anchors = roster(clip,validate(FINAL/'maxine/bpe-contact'/clip)[1])
        refs = {'rtmw':FINAL/'rtmw3d/rtmw-x-2d'/clip,'sam':REF/clip}
        targets = {k:dancers(validate(f)[1],anchors)[0] for k,f in refs.items() if f.exists()}
        folders = sorted(f.parent for f in FINAL.glob('*/*/'+clip+'/metrics.json'))
        if (REF/clip).exists():
            folders.append(REF/clip)
        for folder in folders:
            results.setdefault(folder.parent.name,{})[clip] = score(folder, anchors, targets)
    data = report(results)
    (FINAL/'comparison.json').write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
    print('Validated',sum(map(len,results.values())),'runs',
          sum(m['frames'] for v in results.values() for m in v.values()),'frames')


if __name__=='__main__':
    compare()
