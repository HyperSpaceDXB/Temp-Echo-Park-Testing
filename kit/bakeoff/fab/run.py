import argparse
import json
from itertools import islice
from pathlib import Path
import cv2
import numpy as np
import torch
import harness as h
from native import load_model, ROOT
from vram import ProcessVRAM

IDX = dict(neck=69, l_shoulder=5, r_shoulder=6, l_elbow=7, r_elbow=8,
           l_wrist=62, r_wrist=41, l_hip=9, r_hip=10, l_knee=11, r_knee=12,
           l_ankle=13, r_ankle=14, l_heel=17, r_heel=20, l_big_toe=15, r_big_toe=18)


def pose(p):
    x,y,x2,y2 = p['box'].tolist()
    uv, xyz = p['keypoints2d'], p['keypoints3d']
    vis = p.get('keypoint_visibility', np.ones((84,3)))[:,0]
    root = xyz[9:11].mean(0)
    kp2 = {j: [*uv[k].tolist(),float(vis[k])] for j,k in IDX.items()}
    kp3 = {j: (xyz[k]-root).tolist() for j,k in IDX.items()}
    kp2['pelvis'] = [*uv[9:11].mean(0).tolist(),float(vis[9:11].mean())]
    kp3['pelvis'] = [0.,0.,0.]
    kp2['head'] = [*p['joints2d_h36m14'][13].tolist(),float(vis[83])]
    kp3['head'] = p['joints_h36m14'][13].tolist()
    row = dict(bbox_xywh=[x,y,x2-x,y2-y],kp2d=kp2,kp3d_m=kp3)
    if 'contact' in p:
        row['contact'] = dict(zip(('l_heel','l_toe','r_heel','r_toe'), p['contact'][:4].tolist()))
    return row


class VideoContact:
    """Copy body rotations on each replay and stream one GRU step per track."""
    def __init__(self, model, fps):
        from train import train_contact_video as tcv
        self.tcv, self.fps = tcv, fps
        weights = torch.load(ROOT/'models/shared/contact_video.pt',map_location='cpu',weights_only=False)
        tcv.VEL_WIN = float(weights.get('args',{}).get('vel_win',0))
        self.gru = tcv.ContactGRU(weights['d_in'],n_out=weights.get('n_out',8)).eval()
        self.gru.load_state_dict(weights['model'])
        self.tracks = {}
        self.copied = 0
        model.contact_feats = True
        graph = model.body_graph

        def with_rotations(*inputs):
            output = graph(*inputs)
            self.rot = output['joint_global_rots'].float().cpu().numpy()
            return output
        model.body_graph = with_rotations

    @torch.inference_mode()
    def step(self, frame, results, ids):
        if not results:
            return
        if self.rot.shape != (len(results),127,3,3) or not np.isfinite(self.rot).all():
            raise ValueError('invalid human joint rotations')
        self.copied += len(results)
        for p,tid in zip(results,ids,strict=True):
            history,state = self.tracks.get(tid,(dict(time=[],pts=[],logits=[],feat=[]),None))
            history['time'].append(frame/self.fps)
            for key in ('pts','logits','feat'):
                history[key].append(p['contact_'+key])
            # Only the last velocity window and the current GRU state are needed.
            while len(history['time']) > 2 and history['time'][1] <= frame/self.fps-self.tcv.VEL_WIN:
                for values in history.values():
                    values.pop(0)
            x,base = self.tcv.features({k:np.asarray(v) for k,v in history.items()},
                                       np.arange(len(history['time'])))
            y,state = self.gru(torch.from_numpy(x[-1:])[None],torch.from_numpy(base[-1:])[None],state)
            p['contact'] = y[0,0].sigmoid().numpy()
            self.tracks[tid] = history,state


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--clip',required=True)
    ap.add_argument('--out',required=True)
    ap.add_argument('--variant',choices=['fab-s','fab-l','fab-h'],default='fab-l')
    ap.add_argument('--max-frames',type=int)
    ap.add_argument('--limit-people',type=int)
    ap.add_argument('--tallest',action='store_true',help='Solo timing control only')
    ap.add_argument('--detect-every',type=int,default=1)
    ap.add_argument('--video-contact',action='store_true')
    ap.add_argument('--mode',choices=['graph','eager','compile','trt'],default=None)
    args = ap.parse_args()
    if args.mode is None:
        args.mode = 'graph' if args.variant == 'fab-h' else 'trt'
    if args.detect_every < 1:
        ap.error('--detect-every must be positive')
    if args.video_contact and (args.mode!='graph' or args.variant=='fab-h'):
        ap.error('video contact needs S or L with --mode graph')
    with h.Run(args.clip,args.out,sync=torch.cuda.synchronize) as run:
        monitor = ProcessVRAM()
        model = load_model(args.variant,args.mode)
        video = VideoContact(model,run.fps) if args.video_contact else None
        tracker = h.Tracker()
        counts = {}
        for i, bgr in islice(run.frames(),args.max_frames):
            with run.time('total_per_frame'):
                with run.time('detect_per_frame'):
                    rgb = cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB)
                    boxes = (model.detect(rgb) if i % args.detect_every == 0 else
                             h.next_boxes(people,rgb))
                    if args.tallest:
                        boxes = sorted(boxes,key=lambda b:b[3]-b[1],reverse=True)[:1]
                    boxes = boxes[:args.limit_people]
                with run.time('pose_per_person',len(boxes)):
                    results = model.predict(rgb,boxes=boxes)
                    if video:
                        ids = tracker.update([(x,y,u-x,v-y) for x,y,u,v in (p['box'].tolist() for p in results)])
                        video.step(i,results,ids)
                    people = [pose(p) for p in results]
                if not video:
                    ids = tracker.update([p['bbox_xywh'] for p in people])
                for p,tid in zip(people,ids,strict=True):
                    p['track'] = tid
            if i >= 20:
                counts.setdefault(len(people),[]).append(run.samples['total_per_frame'][-1])
            run.write(i,bgr,people)
        times = {n:[len(t),round(float(np.mean(t)),3)] for n,t in counts.items()}
        output = dict(joint_count=19,gives_rotations=args.mode!='trt',
                      rotation_format='MHR global 3x3 matrices in decoder' if args.mode!='trt' else '',
                      has_heel_toe=True,has_contact=args.variant!='fab-h',
                      per_joint_confidence=args.variant!='fab-h',causal=True)
        dedicated = monitor.finish()
        torch_peak = round(torch.cuda.max_memory_allocated()/2**20,2)
        method = 'Windows dedicated GPU memory, sampled 150 ms' if dedicated else 'torch peak allocated'
        runtime = f'torch {torch.__version__} CUDA {torch.version.cuda} BF16/FP32 {args.mode}'
        if args.mode == 'trt':
            import tensorrt
            runtime += f' TensorRT {tensorrt.__version__} batches {[1,*model.body_graph.batched]}'
        runtime += ' + FP16 TRT detector' if model.detector_backend == 'ultralytics' else ' + torch detector'
        m = run.finish(candidate='fab',variant=args.variant,
                  runtime=runtime,
                  ran_in='windows-native',added_delay_frames=0,other_gpu_jobs_running=monitor.other,output=output,
                  vram_peak_mb_process=dedicated or torch_peak,
                  detector_stride=args.detect_every, tallest_only=args.tallest,
                  rotation_sets_copied=video.copied if video else 0,
                  total_ms_by_count=times,
                  notes=f'Local decoder config. SMPL off. Detector stride {args.detect_every}. '
                        f'{"CPU ContactGRU + 127 rotations copied" if video else "Static contacts" if output["has_contact"] else "No contact head"}. '
                        f'Process = {method} including load. Torch peak {torch_peak} MiB. Other GPU processes via NVML. '
                        f'Box cap {args.limit_people}. Timed count -> [frames, mean ms/frame] {times}')
        print(json.dumps(m))


if __name__ == '__main__':
    main()
