import argparse
import dataclasses
import json
import sys
from itertools import islice
from pathlib import Path
import cv2
import numpy as np
import torch
import onnxruntime as ort
from gem.common.detectors import YOLOXONNX
from gem.common.detectors.tracks import square_crops
from gem.pose.api import body_config, load_pose_predictor

HERE = Path(__file__).resolve().parent
M = HERE / 'models'
sys.path.insert(0, str(HERE.parent / 'common'))
import harness as h

names = json.loads((M/'soma/SOMA_procedural_transforms.json').read_text())['public_rig_derivation']['main_joint_names'][1:]
assert len(names) == 77 and names[0] == 'Hips'
mapping = dict(pelvis='Hips', neck='Neck1', head='Head')
for prefix, side in [('l_', 'Left'), ('r_', 'Right')]:
    for label, part in zip('shoulder elbow wrist hip knee ankle big_toe'.split(),
                           'Arm ForeArm Hand Leg Shin Foot ToeEnd'.split()):
        mapping[prefix+label] = side+part
ids = {k:names.index(v) for k,v in mapping.items()}

def detector():
    # Use GEM's pre/postprocessing, avoiding a long cuDNN exhaustive search.
    d = YOLOXONNX.__new__(YOLOXONNX)
    d.input_size, d.score_thr, d.nms_thr = (640,640), .70, .45
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 2
    d.sess = ort.InferenceSession(str(M/'yolox-m.onnx'), opts,
        providers=[('CUDAExecutionProvider', {'cudnn_conv_algo_search':'HEURISTIC'})])
    assert d.sess.get_providers()[0] == 'CUDAExecutionProvider'
    d.sess.disable_fallback()
    return d

def boxes_for(d, image):
    xy, scores = d.detect(image)
    # Wide full-body dance shots. Reject high, floating detections on court scenery.
    return xy[(xy[:,2]>xy[:,0]) & (xy[:,3]>xy[:,1]) & (xy[:,3]>.60*image.shape[0])]

def load(precision='fp16', compile_model=False):
    torch.set_num_threads(2)
    p = load_pose_predictor(M/'body_s240000.ckpt', body_config(), soma_assets=M/'soma')
    if precision == 'fp16':
        p.model.half()
    p.cuda()
    if compile_model:
        p.model = torch.compile(p.model)
    return p

def raw(x):
    if dataclasses.is_dataclass(x):
        return {f.name:raw(getattr(x,f.name)) for f in dataclasses.fields(x)}
    if isinstance(x, dict):
        return {k:raw(v) for k,v in x.items()}
    if torch.is_tensor(x):
        return dict(shape=list(x.shape),dtype=str(x.dtype),values=x.cpu().tolist())
    return x

@torch.inference_mode()
def pose(p, image, xy, single, fp16=True, capture=None):
    people = []
    if not len(xy):
        return people
    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    crops = square_crops(xy)
    step = 1 if single else len(xy)
    for start in range(0,len(xy),step):
        boxes = crops[start:start+step]
        with torch.autocast('cuda', torch.float16, enabled=fp16):
            a = p.predict(rgb, boxes)
        if capture is not None:
            capture.append((boxes,a))
        xyz = a.joints_camera.cpu().numpy()
        uv = a.keypoints_2d.cpu().numpy()
        valid = a.projection_valid.cpu().numpy()
        if not np.isfinite(xyz).all():
            raise ValueError('Nonfinite 3D prediction')
        for j, (x1,y1,x2,y2) in enumerate(xy[start:start+step].tolist()):
            rel = xyz[j]-xyz[j,0]
            people.append(dict(bbox_xywh=[x1,y1,x2-x1,y2-y1],
                kp2d={k:uv[j,t].tolist()+[1.] for k,t in ids.items() if valid[j,t]},
                kp3d_m={k:rel[t].tolist() for k,t in ids.items()}))
    return people

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--clip', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--variant', choices=['gemx-body','gemx-body-single'],default='gemx-body')
    parser.add_argument('--max-frames', type=int)
    parser.add_argument('--detect-every', type=int, default=1)
    parser.add_argument('--raw', type=Path)
    parser.add_argument('--alone', action='store_true')
    args = parser.parse_args()
    if args.detect_every < 1:
        parser.error('--detect-every must be positive')
    with h.Run(args.clip,args.out,sync=torch.cuda.synchronize) as run:
        p = load()
        d = detector()
        tracker = h.Tracker()
        counts = {}
        for i,image in islice(run.frames(),args.max_frames):
            capture = [] if i==0 and args.raw else None
            with run.time('total_per_frame'):
                with run.time('detect_per_frame'):
                    xy = boxes_for(d,image) if i % args.detect_every == 0 else h.next_boxes(people,image)
                with run.time('pose_per_person',len(xy)):
                    people = pose(p,image,xy,args.variant.endswith('single'),capture=capture)
                tracks = tracker.update([r['bbox_xywh'] for r in people])
                for person, tid in zip(people, tracks, strict=True):
                    person['track'] = tid
            if capture:
                sample = dict(clip=args.clip.name,frame=i,variant=args.variant,tracks=tracks,
                    bbox_xyxy=xy.tolist(),batches=[dict(crops=boxes.tolist(),prediction=raw(a)) for boxes,a in capture])
                args.raw.write_text(json.dumps(sample,allow_nan=False)+'\n',encoding='utf8')
                print('raw',args.raw)
            run.write(i,image,people)
            if i >= 20:
                n = len(people)
                row = [run.samples['detect_per_frame'][-1],run.samples['pose_per_person'][-1]*n if n else 0,
                       run.samples['total_per_frame'][-1]]
                counts.setdefault(n,[]).append(row)
            if i%60 == 0:
                print(args.variant,args.clip.name,i,len(people),'allocated MiB',round(torch.cuda.memory_allocated()/2**20))
        stats = {n:dict(frames=len(rows),mean=np.mean(rows,axis=0).tolist(),
                        median=np.median(rows,axis=0).tolist(),
                        p95=np.percentile(rows,95,axis=0).tolist()) for n,rows in counts.items()}
        metrics=run.finish(candidate='gemx',variant=args.variant,
            runtime=f'torch {torch.__version__} fp16 + SOMA 0.3.3 fp32, ORT {ort.__version__} CUDA YOLOX-m',
            ran_in='windows-native',other_gpu_jobs_running=not args.alone,added_delay_frames=0,
            vram_peak_mb_process=torch.cuda.max_memory_allocated()/2**20,
            output=dict(joint_count=77,gives_rotations=True,rotation_format='3x3 global Hips + 76 local matrices',
                has_heel_toe=False,has_contact=False,per_joint_confidence=False,causal=True),
            notes='17 common joints. ToeEnd proxy, no heel. YOLOX-m score >0.70, box bottom >60% height. Process peak is PyTorch allocated only. by_count_ms arrays are detection, pose batch, total.',
            by_count_ms=stats, detector_stride=args.detect_every)
        print(metrics['timing_ms'],stats)

if __name__=='__main__':
    main()
