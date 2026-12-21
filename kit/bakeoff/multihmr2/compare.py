"""Job 0006 follow-up timing only. Rotate the test order to spread changes in GPU load."""
from run import (HERE, BONES, load_model, ImagePreproc, FeatPelvisTracker, convert, h)
import sys, csv, os
import cv2
import torch
import numpy as np


@torch.inference_mode()
def check(frames, variants):
    torch.set_num_threads(4)
    h.nv.nvmlInit()
    gpu = h.nv.nvmlDeviceGetHandleByIndex(0)
    model, reg = load_model(False)
    dec = model.full_body_decoder
    ids = [dec.body_model.bone_labels.index(j) for j in BONES.values()]
    eager = (model.encoder, dec.decoder)
    nets = {v: eager for v in variants}
    if 'mhmr2-compiled' in variants:
        nets['mhmr2-compiled'] = tuple(torch.compile(module) for module in eager)
    clips = sorted((HERE.parent/'clips').glob('c[123]_*.mp4'))
    caps = [cv2.VideoCapture(str(c)) for c in clips]
    preprocess = {s:ImagePreproc(s,model.patch_size) for s in [768,512]}
    keys = [(c,v) for c in range(3) for v in variants]
    trackers = {k:FeatPelvisTracker() for k in keys}
    timers = {k:h.Run(clips[k[0]],HERE/'out',sync=torch.cuda.synchronize) for k in keys}
    rows = []
    with (HERE/'out'/'compare.csv').open('w',newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['frame','clip','variant','detections','ms','other_compute_pids_count','gpu_mb'])
        for i in range(frames):
            images = [cap.read()[1] for cap in caps]
            assert all(img is not None for img in images)
            others = sum(p.pid != os.getpid() for p in h.nv.nvmlDeviceGetComputeRunningProcesses(gpu))
            gpu_mb = round(h.nv.nvmlDeviceGetMemoryInfo(gpu).used/2**20)
            for c,v in keys:
                model.encoder, dec.decoder = nets[v]
                size = 512 if v == 'mhmr2-512' else 768
                timer = timers[c,v]
                timer.count = i
                with timer.time("total_per_frame"):
                    x = preprocess[size](cv2.cvtColor(images[c],cv2.COLOR_BGR2RGB)).unsqueeze(0)
                    with torch.autocast('cuda',dtype=torch.float16):
                        pred = model(x.cuda())[0].to('cpu')
                    people = convert(pred,i,trackers[c,v],ids,reg,size,images[c].shape[1::-1],x.shape[-1:-3:-1])
                if i >= 20:
                    ms = timer.samples["total_per_frame"][-1]
                    writer.writerow([i,clips[c].stem,v,len(people),ms,others,gpu_mb])
                    rows.append((c,v,len(people),ms))
            keys = keys[1:]+keys[:1]
            if i%20==19:
                stream.flush()
                print(i+1,'frames per clip and variant, other compute PIDs',others,'GPU MiB',gpu_mb)
    for cap in caps:
        cap.release()
    h.nv.nvmlShutdown()
    for c,v in sorted(keys):
        times = [ms for a,b,n,ms in rows if (a,b)==(c,v)]
        exact = [ms for a,b,n,ms in rows if (a,b)==(c,v) and n==[1,2,5][c]]
        print(v,clips[c].stem,'mean/median/p95',np.round([np.mean(times),*np.percentile(times,[50,95])],2),
              'exact count frames',len(exact),'mean',round(np.mean(exact),2) if exact else None)


if __name__=='__main__':
    check(int(sys.argv[1]),sys.argv[2:])
