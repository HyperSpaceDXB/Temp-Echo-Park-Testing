from pathlib import Path
import subprocess,time
def wait(name,seconds):
    end=time.monotonic()+seconds
    while not Path(name+'.txt').exists():
        left=end-time.monotonic()
        if left<=0: fail(name+' did not arrive within '+str(seconds//60)+' minutes.')
        time.sleep(min(left,5))
    print(name,time.ctime(),flush=True)
def fail(reason):
    Path('../results/dollarsmono.md').write_text('# Dollars MONO live test, job 0008a\n\nStopped. '+reason+'\n')
    raise SystemExit(reason)
Path('READY.txt').touch(exist_ok=False)
print('READY',time.ctime(),flush=True)
wait('GO',1500)
for i,c in enumerate(['c2_duo','c3_group','c4_hard','c1_solo']):
    for attempt in range(2):
        before=set(Path('out/live').glob(c+'*'))
        rc=subprocess.call(['capture_all.cmd','--clip','../clips/'+c+'.mp4'])
        new=set(Path('out/live').glob(c+'*'))-before
        if not new: fail('Capture did not start for '+c)
        folder=new.pop()
        udp=folder/'udp_log.jsonl'
        if not i and not (udp.exists() and udp.stat().st_size):
            if attempt: fail('No UDP on either duo take.')
            Path('PROBLEM.txt').write_text('No UDP received on 39639-39643 or 12351 during c2_duo.\n')
            wait('GO2',600)
            continue
        if rc and not all((folder/f).exists() and (folder/f).stat().st_size for f in ['window.mp4','feed_log.jsonl','window_log.jsonl']): fail('Capture incomplete for '+c)
        break
Path('CAPTURED.txt').touch(exist_ok=False)
print('CAPTURED',time.ctime())
