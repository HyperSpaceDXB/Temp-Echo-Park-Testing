"""Job 0009. Run with common's Python. Phase S isolates one crop on mural-heavy solo runs."""
import argparse
import csv
import datetime
import json
import math
import os
from pathlib import Path
import subprocess
import time

import harness as h

BASE = Path(__file__).resolve().parents[1]
FINAL = BASE / 'results/final'
CLIPS = dict(c1_solo=288, c2_duo=360, c3_group=288, c4_hard=360)
GROUP = ['c3_group']
MAIN = {
    'maxine': ['legacy34', 'bpe-contact'],
    'rtmw3d': ['rtmw-x-2d', 'rtmw3d-x'],
    'instanthmr': ['medium', 'medium-commercial'],
    'fab': ['fab-s', 'fab-l'],
    'multihmr2': ['mhmr2-compiled','mhmr2-512'],
    'gemx': ['gemx-body'],
}
EXTRA = {
    'instanthmr': ['nano', 'medium-filtered'], 'rtmw3d': ['rtmw3d-l'],
    'multihmr2': ['mhmr2'], 'maxine': ['bpe-nocontact'],
    'gemx': ['gemx-body-single'], 'fab': ['fab-h'],
}
STRIDE = {'fab': 'fab-s', 'instanthmr': 'medium', 'rtmw3d': 'rtmw3d-x', 'gemx': 'gemx-body'}
JOINTS = [s+j for s in ('l_', 'r_') for j in ('shoulder','elbow','wrist','hip','knee','ankle')]


def validate(folder, *, overlay=True):
    m = json.loads((folder/'metrics.json').read_text())
    h.validate_metrics(m)
    clip = folder.name
    h.check(m['clip'] == clip+'.mp4' and m['frames'] == CLIPS[clip], 'clip length')
    h.check(m['resolution'] == [1920,1080], 'size')
    h.check(abs(m['clip_fps']-(30 if CLIPS[clip] == 360 else 24000/1001)) < .002, 'fps')
    h.check(math.isclose(m['timing_ms']['total_per_frame']['mean']*m['fps_end_to_end'],1000), 'timing')
    with (folder/'poses.jsonl').open() as f:
        frames = []
        for i, line in enumerate(f):
            row = json.loads(line)
            h.validate_pose(row)
            h.check(i == row['frame'], 'frame order')
            for p in row['people']:
                h.check(('kp3d_m' in p) == (m['variant'] != 'rtmw-x-2d'), 'dimensions')
                h.check(('contact' in p) == m['output']['has_contact'], 'contact')
                h.check(all(j in p.get('kp3d_m',p['kp2d']) for j in JOINTS), 'limb joints')
            frames.append(row['people'])
    h.check(len(frames) == m['frames'], 'pose length')
    h.check(math.isclose(sum(map(len,frames))/len(frames),m['people_per_frame_mean']), 'people')
    if overlay:
        cap = h.cv2.VideoCapture(str(folder/'overlay.mp4'))
        try:
            h.check(cap.isOpened() and int(cap.get(h.cv2.CAP_PROP_FRAME_COUNT)) == len(frames), 'overlay')
        finally:
            cap.release()
    return m, frames


def snapshot():
    def query(kind, fields):
        return list(csv.reader(subprocess.check_output(
            ['nvidia-smi', '--query-'+kind+'='+fields, '--format=csv,noheader,nounits'],
            text=True).splitlines(), skipinitialspace=True))
    tasks = subprocess.check_output(['tasklist','/fo','csv','/nh'],text=True,errors='replace').lower()
    apps = [Path(row[1]).name for row in query('compute-apps','pid,process_name') if len(row)>1]
    gpu, driver, used, util = query('gpu','name,driver_version,memory.used,utilization.gpu')[0]
    return dict(before=datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
                gpu=gpu, driver=driver, used_mib=int(used), utilization=int(util), compute=apps,
                unreal='"unrealeditor.exe"' in tasks, mono='"dollars_mono.exe"' in tasks,
                mono_lock=(BASE/'dollarsmono/RERUN_RUNNING.txt').exists())


def jobs(phase):
    if phase in 'AD':
        for c, variants in (MAIN if phase=='A' else EXTRA).items():
            for v in variants:
                yield c,v,v,CLIPS if phase=='A' else GROUP,[]
    if phase=='B':
        for v in MAIN['fab']:
            yield 'fab',v,v+'-torch',['c2_duo','c3_group'],['--mode','graph','--video-contact']
    if phase=='C':
        for c,v in STRIDE.items():
            yield c,v,v+'-d10',GROUP,['--detect-every','10']
    if phase=='S':
        for c in ('fab','rtmw3d'):
            for v in MAIN[c]:
                yield c,v,v+'-one',['c1_solo'],['--tallest']


def measure(c,v,label,clip,extra,allow_lock,repeat=False,*,root=FINAL,fab_engines=None):
    folder = root/c/label/clip
    path = folder/'run.json'
    if path.exists():
        try:
            history = json.loads(path.read_text())
        except json.JSONDecodeError:
            if root == FINAL:
                raise
            print('Incomplete run history, starting again', path)
            history = []
        if repeat:
            history[-1]['excluded'] = ('First box sometimes selected mural. Repeated with tallest box.'
                                       if label.endswith('-one') and '--tallest' not in history[-1]['command']
                                       else 'Possible outside GPU load. Superseded by isolated repeat.')
        elif history and history[-1].get('valid'):
            try:
                validate(folder)
                return
            except Exception as exc:
                if root == FINAL:
                    raise
                print('Repeating incomplete park run', folder, exc)
                history[-1].update(valid=False, error=str(exc))
    else:
        history = []
    folder.mkdir(parents=True,exist_ok=True)
    env = dict(os.environ, HF_HUB_OFFLINE='1', HF_HUB_DISABLE_IMPLICIT_TOKEN='1', RTMW_EP='trt',
               RTMW_LIMIT_PEOPLE='0', RTMW_PROFILE='0', PYTHONUTF8='1')
    for key in ['HF_TOKEN','NGC_CLI_API_KEY']:
        env.pop(key,None)
    if fab_engines is not None:
        env['FAB_ENGINES'] = str(fab_engines)
    if c=='instanthmr':
        extra = ['--device','tensorrt','--fit','2',*extra]
    if c=='gemx':
        extra = ['--alone',*extra]
    cmd = [str(BASE/c/'run.cmd'),'--clip',str(BASE/'clips'/f'{clip}.mp4'),'--out',str(folder),
           '--variant',v,*extra]
    for attempt in range(2):
        info = snapshot()
        waiting = time.monotonic()
        while any('python' in name.lower() for name in info['compute']) or (info['mono_lock'] and not allow_lock):
            if root != FINAL and info['mono_lock'] and time.monotonic()-waiting >= 45*60:
                raise TimeoutError('MONO lock still present after 45 minutes. Resume once it clears.')
            print('Waiting for GPU',info,flush=True)
            time.sleep(30)
            info = snapshot()
        print(info,subprocess.list2cmdline(cmd),flush=True)
        info.update(command=cmd, RTMW_EP=env['RTMW_EP'] if c=='rtmw3d' else None,
                    RTMW_LIMIT_PEOPLE=env['RTMW_LIMIT_PEOPLE'] if c=='rtmw3d' else None)
        history.append(info)
        path.write_text(json.dumps(history,indent=2))
        start = time.monotonic()
        stdout = b''
        try:
            with subprocess.Popen(cmd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT) as proc:
                info['outside_python_seen'] = False
                while True:
                    try:
                        stdout,_ = proc.communicate(timeout=3)
                        break
                    except subprocess.TimeoutExpired:
                        names = subprocess.check_output(['nvidia-smi','--query-compute-apps=process_name',
                                                         '--format=csv,noheader'],text=True).splitlines()
                        if any('python' in n.lower() and not Path(n).is_relative_to(BASE) for n in names):
                            info['outside_python_seen'] = True
            info.update(seconds=round(time.monotonic()-start,2), exit_code=proc.returncode)
            h.check(proc.returncode==0, 'runner exit '+str(proc.returncode))
            m,_ = validate(folder)
            h.check((m['candidate'],m['variant'])==(c,v),'identity')
            if fab_engines is not None:
                h.check('batches [1]' in m['runtime'], 'single-person FAB engine')
            info['valid'] = True
            print('PASS',label,clip,m['frames'],round(m['timing_ms']['total_per_frame']['mean'],2),
                  'ms/frame',round(m['fps_end_to_end'],2),'fps',flush=True)
        except Exception as exc:
            if root == FINAL and 'exit_code' not in info:
                raise
            info.update(valid=False,error=str(exc))
            print('FAIL',label,clip,exc,stdout.decode('utf8','replace')[-1700:],flush=True)
        path.write_text(json.dumps(history,indent=2))
        if info['valid']:
            break
        if attempt==0:
            time.sleep(60 if b'out of memory' in stdout.lower() else 3)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('phases',nargs='+',choices=list('ABCDS'))
    parser.add_argument('--repeat',nargs='+',help='Only repeat listed variant/clip pairs after interference')
    parser.add_argument('--lock-expired',action='store_true')
    args=parser.parse_args()
    for phase in args.phases:
        for c,v,label,clips,extra in jobs(phase):
            for clip in clips:
                if not args.repeat or label+'/'+clip in args.repeat:
                    measure(c,v,label,clip,extra,args.lock_expired,bool(args.repeat))
