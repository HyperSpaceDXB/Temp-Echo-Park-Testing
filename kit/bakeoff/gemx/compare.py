"""Alternate the order of two independent runs on each frame to limit GPU load bias."""
from run import HERE, detector, load, boxes_for, pose, h, torch, cv2, np, json

def compare():
    h.nv.nvmlInit()
    gpu = h.nv.nvmlDeviceGetHandleByIndex(0)
    def mem():
        return round(h.nv.nvmlDeviceGetMemoryInfo(gpu).used/2**20)
    base = mem()
    p = load()
    det = detector()
    report = dict(baseline_mib=base)
    for n,clip in [(5,'c3_group'),(2,'c2_duo'),(1,'c1_solo')]:
        path = HERE.parent/'clips'/f'{clip}.mp4'
        cap = cv2.VideoCapture(str(path))
        timers = [h.Run(path,HERE/'out',sync=torch.cuda.synchronize) for _ in range(2)]
        trackers = [h.Tracker(),h.Tracker()]
        samples = []
        for i in range(50):
            ok,image = cap.read()
            assert ok
            pair = {}
            for single in (i%2,1-i%2):
                run = timers[single]
                run.count = i
                with run.time('total_per_frame'):
                    with run.time('detect_per_frame'):
                        xy = boxes_for(det,image)
                    with run.time('pose_per_person',len(xy)):
                        people = pose(p,image,xy,single)
                    for row,tid in zip(people,trackers[single].update([r['bbox_xywh'] for r in people]),strict=True):
                        row['track']=tid
                if i>=20 and len(xy)==n:
                    pair['single' if single else 'batch']=[run.samples[b][-1] for b in h.BUCKETS]
            if len(pair)==2:
                samples.append(dict(frame=i,gpu_mib=mem(),**pair))
            if i%10==9:
                print(clip,i,mem())
        cap.release()
        stats={}
        for k in ['batch','single']:
            rows=np.array([s[k] for s in samples])
            stats[k]=dict(mean=rows.mean(axis=0).tolist(),median=np.median(rows,axis=0).tolist(),
                          p95=np.percentile(rows,95,axis=0).tolist())
        print(n,len(samples),stats)
        report[clip]=dict(stats=stats,samples=samples,torch_peak_mib=torch.cuda.max_memory_allocated()/2**20)
        (HERE/'out'/'matched.json').write_text(json.dumps(report,indent=2))
    h.nv.nvmlShutdown()
if __name__=='__main__':
    compare()
