import argparse, contextlib, gc, io, json, sys, time
from pathlib import Path
root=Path(__file__).resolve().parent
tp=root/'third_party'
sys.path[:0]=list(map(str,[root.parent/'common',tp/'Fast-SAM-3D-Body',tp/'MoGe',next(tp.glob('utils3d-moge-*'))]))
import torch, cv2, numpy as np
import harness as h
from ultralytics import YOLO
from moge.model.v2 import MoGeModel
from tools.build_fov_estimator import run_moge
from sam_3d_body import load_sam_3d_body, SAM3DBodyEstimator
from unittest.mock import patch
models=root/'models'
indices=dict(head=0,neck=69,l_shoulder=5,r_shoulder=6,l_elbow=7,r_elbow=8,l_wrist=62,r_wrist=41,
             l_hip=9,r_hip=10,l_knee=11,r_knee=12,l_ankle=13,r_ankle=14,l_big_toe=15,r_big_toe=18,l_heel=17,r_heel=20)

def convert(p,box):
    xy=p['pred_keypoints_2d']
    xyz=p['pred_keypoints_3d']
    pelvis=xyz[9:11].mean(0)
    kp2={k:[*xy[j].tolist(),1.] for k,j in indices.items()}
    kp2['pelvis']=[*xy[9:11].mean(0).tolist(),1.]
    kp3={k:(xyz[j]-pelvis).tolist() for k,j in indices.items()}
    kp3['pelvis']=[0.,0.,0.]
    return dict(bbox_xywh=box,kp2d=kp2,kp3d_m=kp3)

@torch.no_grad()
def main(a):
    torch.set_num_threads(6)
    tracker=h.Tracker()
    groups={}
    with h.Run(a.clip,a.out,sync=torch.cuda.synchronize) as run:
        if a.stride==3:
            run.video.release()
            run.video=cv2.VideoWriter(str(run.out/'overlay.mp4'),cv2.VideoWriter_fourcc(*'mp4v'),run.fps/3,run.size)
            assert run.video.isOpened()
        for i,image in run.frames():
            if i==0:
                print('Calibration')
                fov=MoGeModel.from_pretrained(str(models/'moge.pt')).eval().half().cuda()
                cam=torch.as_tensor(run_moge(fov,cv2.cvtColor(image,cv2.COLOR_BGR2RGB),'cuda')).float()
                print(cam)
                del fov
                gc.collect()
                torch.cuda.empty_cache()
                detector=YOLO(str(models/'yolo11m-pose.pt'))
                model,cfg=load_sam_3d_body(str(models/'model.ckpt'),device='cpu',mhr_path=str(models/'assets/mhr_model.pt'))
                model.head_pose_hand.mhr=model.head_pose.mhr
                est=SAM3DBodyEstimator(model.cuda(),cfg)
                print('Loaded',torch.cuda.memory_allocated()/2**20)
            with run.time('total_per_frame'):
                with run.time('detect_per_frame'):
                    det=detector.predict(image,device=0,quantize=16,imgsz=640,conf=.5,max_det=a.max_det,verbose=False)[0]
                    boxes=det.boxes.xyxy.cpu().numpy()
                    if a.tallest and len(boxes):
                        boxes=boxes[[np.argmax(boxes[:,3]-boxes[:,1])]]
                    wh=boxes.copy()
                    wh[:,2:]-=wh[:,:2]
                    wh=wh.tolist()
                with run.time('pose_per_person',len(boxes)):
                    rgb=cv2.cvtColor(image,cv2.COLOR_BGR2RGB)
                    with contextlib.redirect_stdout(io.StringIO()),patch.object(torch.cuda,'empty_cache',lambda:None):
                        raw=est.process_one_image(rgb,bboxes=boxes,cam_int=cam) if len(boxes) else []
                    people=[convert(p,b) for p,b in zip(raw,wh,strict=True)]
                for p,t in zip(people,tracker.update(wh),strict=True):p['track']=t
            if i>=20:groups.setdefault(len(people),[]).append(run.samples['total_per_frame'][-1])
            if i==0 and a.sample:
                Path(a.sample).write_text(json.dumps(dict(frame=0,clip=run.clip.name,people=raw),default=lambda x:x.tolist(),allow_nan=False))
            run.write(i,image,people)
            for _ in range(a.stride-1):run.cap.grab()
            if i<4 or i%20==0:print(i,len(people),time.strftime('%H:%M:%S'),torch.cuda.max_memory_allocated()/2**20)
            if a.max_frames and i+1>=a.max_frames:break
        stats={n:dict(frames=len(v),mean_ms=float(np.mean(v)),p95_ms=float(np.percentile(v,95))) for n,v in groups.items()}
        print(run.finish(candidate='sam3dbody',variant=a.variant,runtime=f'torch {torch.__version__} DINOv3 BF16, FP32 decoder',ran_in='windows-native',
            added_delay_frames=0,other_gpu_jobs_running=(run.baseline>1500 or run.peak>torch.cuda.max_memory_allocated()/2**20+2000),vram_peak_mb_process=torch.cuda.max_memory_allocated()/2**20,
            output=dict(joint_count=70,gives_rotations=True,rotation_format='MHR global 3x3 matrices',has_heel_toe=True,has_contact=False,per_joint_confidence=False,causal=True),
            notes=f'Frame stride {a.stride}, source frame = row index * {a.stride}. GPU sharing estimated from baseline and GPU peak vs PyTorch peak. YOLO11m-pose (max_det={a.max_det}, tallest={a.tallest}), MoGe2-L frame 0 focal {cam[0,0,0].item():.1f}px. Full 512. Process peak is PyTorch allocated. Timings by detection count {json.dumps(stats)}'))

    if a.stride==3:
        path=Path(a.out)/'poses.jsonl'
        rows=[json.loads(line) for line in path.read_text().splitlines()]
        for row in rows:row['frame']*=3
        path.write_text(''.join(json.dumps(r)+'\n' for r in rows))

parser=argparse.ArgumentParser()
parser.add_argument('--clip',required=True)
parser.add_argument('--out',required=True)
parser.add_argument('--variant',choices=['sam3dbody'],default='sam3dbody')
parser.add_argument('--max-frames',type=int)
parser.add_argument('--sample')
parser.add_argument('--stride',type=int,choices=[1,3],default=1)
parser.add_argument('--max-det',type=int,default=300)
parser.add_argument('--tallest',action='store_true')
main(parser.parse_args())





