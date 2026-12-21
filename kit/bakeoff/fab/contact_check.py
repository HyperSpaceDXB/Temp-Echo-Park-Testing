"""Causality check, separate from timed runs. First 24 frames of c1."""
import cv2
import torch
import numpy as np
from native import ROOT, load_model
from train import train_contact_video as tcv


@torch.inference_mode()
def check():
    model = load_model('fab-l','eager',sample=True)
    weights = torch.load(ROOT/'models/shared/contact_video.pt',map_location='cpu',weights_only=False)
    tcv.VEL_WIN = float(weights.get('args',{}).get('vel_win',0))
    gru = tcv.ContactGRU(weights['d_in'],n_out=weights.get('n_out',8)).eval()
    gru.load_state_dict(weights['model'])
    cap = cv2.VideoCapture(str(ROOT.parent/'clips/c1_solo.mp4'))
    fps = cap.get(cv2.CAP_PROP_FPS)
    track = dict(time=[],pts=[],logits=[],feat=[])
    states, streamed = None, []
    for i in range(24):
        ok,bgr = cap.read()
        assert ok
        people = model.predict(cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB))
        p = max(people,key=lambda p:p['box'][3]-p['box'][1])
        track['time'].append(i/fps)
        for key in ('pts','logits','feat'):
            track[key].append(p['contact_'+key])
        x,base = tcv.features({k:np.array(v) for k,v in track.items()},np.arange(i+1))
        y, states = gru(torch.from_numpy(x[-1:])[None],torch.from_numpy(base[-1:])[None],states)
        streamed.append(y[0,0].sigmoid())
    cap.release()
    # After streaming, compare to the original full-track evaluation on these same inputs.
    whole,_ = gru(torch.from_numpy(x)[None],torch.from_numpy(base)[None])
    a,b = torch.stack(streamed),whole[0].sigmoid()
    print('stream vs full track',tuple(a.shape),'max abs probability difference',float((a-b).abs().max()))
    torch.testing.assert_close(a,b,atol=1e-5,rtol=0)


if __name__=='__main__':
    check()
