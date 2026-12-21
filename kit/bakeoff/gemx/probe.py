"""Synchronized pose-only sensitivity check on the same real five boxes."""
import json
import sys
import time
import cv2
import numpy as np
import torch
from run import HERE, load, pose, h

def compare(mode):
    clip = 'c3_group'
    im = cv2.VideoCapture(str(HERE.parent/'clips'/f'{clip}.mp4')).read()[1]
    with (HERE/'out'/'gemx-body'/clip/'poses.jsonl').open() as f:
        people=json.loads(f.readline())['people']
    xy = np.array([p['bbox_xywh'] for p in people],np.float32)
    assert len(xy)==5
    xy[:,2:] += xy[:,:2]
    h.nv.nvmlInit()
    gpu=h.nv.nvmlDeviceGetHandleByIndex(0)
    def memory():
        return round(h.nv.nvmlDeviceGetMemoryInfo(gpu).used/2**20)
    baseline=memory()
    fp16=mode!='fp32'
    p=load('fp16' if fp16 else 'fp32',mode=='compiled')
    results={}
    for n in [5,1,2]:
        times=[]
        for i in range(70):
            torch.cuda.synchronize()
            start=time.perf_counter()
            rows=pose(p,im,xy[:n],False,fp16)
            torch.cuda.synchronize()
            times.append((time.perf_counter()-start)*1000)
            if i==0:
                print(mode,n,'first ms',round(times[0],2))
        stats=dict(mean=np.mean(times[20:]),median=np.median(times[20:]),p95=np.percentile(times[20:],95),
            first=times[0],baseline_mib=baseline,total_mib=memory(),
            torch_peak_mib=torch.cuda.max_memory_allocated()/2**20)
        print(mode,n,stats)
        results[n]=dict(stats=stats,times_ms=times,people=rows)
        (HERE/'out'/f'probe_{mode}.json').write_text(json.dumps(results,allow_nan=False))
    h.nv.nvmlShutdown()

if __name__=='__main__':
    assert sys.argv[1] in ('fp32','fp16','compiled')
    compare(sys.argv[1])
