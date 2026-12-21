"""Save the full FABPredictor person plus the final human rig outputs it omits."""
import json
from pathlib import Path
import cv2
import numpy as np
import torch
from native import load_model,ROOT
from fab.predictor import default_K
from fab.metadata.mhr70 import mhr_names
from fab.contact_head import CONTACT_POINTS
from fab.body_parts import PART_NAMES


def array(v):
    if torch.is_tensor(v):
        if v.dtype == torch.bfloat16:
            v = v.float()
        v = v.detach().cpu().numpy()
    a = np.asarray(v)
    return dict(shape=list(a.shape),dtype=str(a.dtype),data=a.tolist())


@torch.inference_mode()
def save():
    video = ROOT.parent/'clips/c1_solo.mp4'
    cap = cv2.VideoCapture(str(video))
    ok,bgr = cap.read()
    cap.release()
    assert ok
    model = load_model('fab-l','eager',sample=True)
    extra = {}
    def capture(module,inputs,out):
        for k in ('pred_raw','pred_pose_raw','pred_pose_rotmat','global_rot','body_pose','shape',
                  'scale','hand','face','pred_joint_coords','joint_global_rots','mhr_model_params',
                  'pred_vertices','pred_keypoints_3d','pred_cam','pred_keypoints_2d_depth','focal_length',
                  'hand_box','hand_logits','g1_rot6d'):
            extra[k] = array(out[k][0]) if out.get(k) is not None else None
        extra['faces'] = array(out['faces'])
    handle = model.model.register_forward_hook(capture)
    people = model.predict(cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB))
    handle.remove()
    p = people[0]  # first detection is the dancer, the other is a mural
    head = model.model.head_pose
    mp = torch.tensor(extra['mhr_model_params']['data'],device='cuda')[None]
    joint, state = head.full_mhr.skeleton(mp)
    local = head.full_mhr.fk.local_state(joint)
    extra['fk_local'] = array(local[0])
    extra['fk_global'] = array(state[0])
    np.testing.assert_allclose(state[0,:,:3].cpu().numpy()*[.01,-.01,-.01],extra['pred_joint_coords']['data'],atol=1e-5)
    np.testing.assert_allclose(np.array(extra['pred_keypoints_3d']['data'])+p['cam_t'],p['keypoints3d'],atol=1e-5)
    result = dict(clip=video.name,frame=0,variant='fab-l',resolution=list(bgr.shape[1::-1]),
                  K=array(default_K(*bgr.shape[:2])),person={k:array(v) if not isinstance(v,str) else v for k,v in p.items()},
                  decoder=extra,order=dict(mhr70=mhr_names,j14=['r_ankle','r_knee','r_hip','l_hip','l_knee','l_ankle',
                  'r_wrist','r_elbow','r_shoulder','l_shoulder','l_elbow','l_wrist','neck','head'],
                  rig=model.rig_names,parameters=model.param_names[:mp.shape[-1]],g1=model.kin.revolute,
                  surface_ids=model.model.dense_head.surface_idx.tolist(),contact_point_indices=CONTACT_POINTS,
                  part_labels=['background']+PART_NAMES))
    out = ROOT.parent/'results/samples/fab_raw_frame.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(result,allow_nan=False,separators=(',',':'))+'\n',encoding='utf8')
    for sec in ['person','decoder']:
        print(sec,{k:(v['shape'] if isinstance(v,dict) else v) for k,v in result[sec].items()})
    print('order',{k:len(v) for k,v in result['order'].items()})
    print(out,out.stat().st_size)


if __name__=='__main__':
    save()
