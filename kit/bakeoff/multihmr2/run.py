import argparse
from collections import defaultdict
from itertools import islice
import json
import os
from pathlib import Path
import sys
from time import perf_counter
from unittest.mock import patch

import cv2
import numpy as np
import torch
import win32pdh as pdh
from anny.keypoints import KeypointsRegressor
from multihmr2.datasets.itw_image import ImagePreproc
from multihmr2.models.detr_root_relative.multi_hmr import DETRConfig, DETR_Root_Relative
from multihmr2.tracker import FeatPelvisTracker

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
import harness as h

class Run(h.Run):
    dedicated = 0

    def sample(self):
        query = None
        next_poll = 0
        try:
            while not self.stop.wait(.02):
                self.peak = max(self.peak, self.memory())
                if perf_counter() < next_poll:
                    continue
                next_poll = perf_counter()+.2
                try:
                    if not query:
                        obj = "GPU Process Memory"
                        names = {s for s in pdh.EnumObjectItems(None, None, obj, pdh.PERF_DETAIL_WIZARD)[1]
                                 if s.startswith(f"pid_{os.getpid()}_")}
                        if not names:
                            continue
                        query = pdh.OpenQuery()
                        counters = [pdh.AddCounter(query, pdh.MakeCounterPath(
                            (None, obj, s, None, 0, "Dedicated Usage"))) for s in names]
                    pdh.CollectQueryData(query)
                    used = sum(pdh.GetFormattedCounterValue(c, pdh.PDH_FMT_LARGE)[1] for c in counters)
                    self.dedicated = max(self.dedicated, used / 2**20)
                except pdh.error:
                    if query:
                        pdh.CloseQuery(query)
                        query = None
        except Exception as e:
            self.error = e
        finally:
            if query:
                pdh.CloseQuery(query)

BONES = dict(pelvis="root", neck="neck01", head="head")
FEET = {}
for side, long in [('l', 'left'), ('r', 'right')]:
    for joint, bone in dict(shoulder="upperarm01", elbow="lowerarm01", wrist="wrist",
                            hip="upperleg01", knee="lowerleg01", ankle="foot").items():
        BONES[side+"_"+joint] = bone+"."+side.upper()
    for key in ("heel", "big_toe"):
        FEET[side+"_"+key] = long+"_"+key


def load_model(compiled):
    hub = torch.hub.load
    def local(repo, name, **kw):
        assert repo == "facebookresearch/dinov3" and not kw['pretrained']
        return hub(str(HERE/"third_party"/"dinov3"), name, source="local", **kw)
    with patch("torch.hub.load", local):
        net = DETR_Root_Relative(DETRConfig())
    with torch.serialization.safe_globals([argparse.Namespace]):
        ckpt = torch.load(HERE/"models"/"multihmr2.pt", map_location="cpu", weights_only=True)
    missing, extra = net.load_state_dict(ckpt["model_state_dict"], strict=False)
    print("checkpoint missing", len(missing), missing[:3], "extra", len(extra), extra[:3])
    assert not set(missing).intersection(dict(net.named_parameters()))
    del ckpt
    reg = KeypointsRegressor.coco(net.full_body_decoder.body_model, list(FEET.values()))
    net.eval().cuda()
    if compiled:
        net.encoder = torch.compile(net.encoder)
        net.full_body_decoder.decoder = torch.compile(net.full_body_decoder.decoder)
    return net, reg


def convert(pred, i, tracker, ids, reg, size, wh, padded):
    p = pred.persons
    if not len(pred):
        p.track_id = torch.empty(0, dtype=torch.long)
        return []
    xyz = p.transl_pelvis.float()
    ijn = torch.cat([p.j2d[:, 0]/size, torch.log(1/xyz[:, 2:3].clamp_min(1e-5))], -1)
    p.track_id = tracker.track_next_frame(i, p.trackfeat.float(), xyz, ijn.float(),
                                          p.bone_poses[:, 0, :3, :3].float())
    feet = reg({"vertices": p.v3d.float()})
    pixels = feet @ pred.K.float().T
    uv = torch.cat([p.j2d[:, ids].float(), pixels[:, :, :2]/pixels[:, :, 2:]], 1).numpy()
    wh = np.array(wh)
    scaled = wh * size // wh.max()
    uv = (uv - (np.array(padded)-scaled)//2) * (wh/scaled)
    rel = (torch.cat([p.j3d[:, ids].float(), feet], 1)-xyz[:, None]).numpy()
    people = []
    for tid, points, coords in zip(p.track_id.tolist(), uv, rel, strict=True):
        lo = points.min(0)
        names = [*BONES, *FEET]
        people.append(dict(track=tid, bbox_xywh=[*lo.tolist(), *(points.max(0)-lo).tolist()],
                           kp2d={j: pt+[1.] for j, pt in zip(names, points.tolist())},
                           kp3d_m=dict(zip(names, coords.tolist()))))
    return people


def save_raw(path, args, pred, dec, rot, x):
    data = dict(clip=args.clip.name, frame=0, variant=args.variant, input_hw=list(x.shape[-2:]),
                bone_labels=dec.body_model.bone_labels, phenotype_labels=dec.body_model.phenotype_labels,
                identity_indices=dec._indices_to_discard,
                rot6d_before_mask_and_nms=rot[0].reshape(-1,163,6).cpu().tolist(),
                K=pred.K.tolist(),
                persons={k: v.tolist() if torch.is_tensor(v) else v for k,v in vars(pred.persons).items()})
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps(data,allow_nan=False)+'\n',encoding="utf8")


@torch.inference_mode()
def main(args):
    torch.set_num_threads(4)
    size = 512 if args.variant == 'mhmr2-512' else 768
    compiled = args.variant == 'mhmr2-compiled'
    with Run(args.clip, args.out, sync=torch.cuda.synchronize) as run:
        model, reg = load_model(compiled)
        dec = model.full_body_decoder
        pre = ImagePreproc(size, model.patch_size)
        tracker = FeatPelvisTracker()
        ids = [dec.body_model.bone_labels.index(name) for name in BONES.values()]
        if args.raw:
            rot = []
            hook = dec.mlp_pose.register_forward_hook(lambda mod, a, result: rot.append(result + dec.init_body_pose))
        by_count = defaultdict(list)
        shared = False
        for i, image in islice(run.frames(), args.max_frames):
            if i % 60 == 0:
                shared |= any(p.pid != os.getpid() for p in h.nv.nvmlDeviceGetComputeRunningProcesses(run.device))
            start = perf_counter()
            with run.time("total_per_frame"):
                x = pre(cv2.cvtColor(image, cv2.COLOR_BGR2RGB)).unsqueeze(0)
                with torch.autocast("cuda", dtype=torch.float16):
                    pred = model(x.cuda())[0].to("cpu")
                people = convert(pred, i, tracker, ids, reg, size, run.size, x.shape[-1:-3:-1])
            if i == 0:
                print("first frame", tuple(x.shape), len(pred), "people", round(perf_counter()-start,2), "s")
                if args.raw:
                    hook.remove()
                    save_raw(args.raw, args, pred, dec, rot, x)
            if i >= 20:
                ms = run.samples["total_per_frame"][-1]
                by_count[len(people)].append(ms)
                if people:
                    run.samples["pose_per_person"].extend([ms/len(people)]*len(people))
            run.write(i, image, people)
        groups = {n:dict(frames=len(v),mean=float(np.mean(v)),p95=float(np.percentile(v,95)))
                  for n,v in sorted(by_count.items())}
        m = run.finish(candidate="multihmr2", variant=args.variant, added_delay_frames=0,
            runtime=f"torch {torch.__version__} CUDA {torch.version.cuda} AMP fp16 " +
                    ("torch.compile" if compiled else "eager"), ran_in="windows-native",
            output=dict(joint_count=len(BONES)+len(FEET), gives_rotations=True,
                        rotation_format="6D internally, Anny 4x4 bone transforms",
                        has_heel_toe=True, has_contact=False, per_joint_confidence=False, causal=True),
            other_gpu_jobs_running=shared, vram_peak_mb_process=run.dedicated or torch.cuda.max_memory_allocated()/2**20,
            process_source="Windows dedicated" if run.dedicated else "torch allocated",
            torch_peak_allocated_mib=torch.cuda.max_memory_allocated()/2**20,
            torch_peak_reserved_mib=torch.cuda.max_memory_reserved()/2**20,
            total_ms_by_detection_count=groups,
            notes=f"Long edge {size}. One pass including CPU copy and FeatPelvisTracker. "
                  "No separate detector. Pose/person amortizes frame time over detections. "
                  "15 pivots plus Anny mesh heels and big toes. VRAM process source in process_source. "
                  "Sharing flag samples other NVML compute PIDs every 60 frames.")
        print(args.variant, args.clip.name, m['frames'], m['timing_ms'], 'counts', groups,
              'MiB', m['vram_peak_mb_process'], m['vram_peak_mb_gpu_total'], 'shared', shared)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--clip", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--variant", choices=["mhmr2","mhmr2-compiled","mhmr2-512"], default="mhmr2")
    parser.add_argument("--max-frames", type=int)
    parser.add_argument("--raw", type=Path)
    main(parser.parse_args())
