import argparse, math, subprocess, sys, time
from pathlib import Path
from shared import FF, ROOT

def main():
    p = argparse.ArgumentParser(description="Log UDP and record the restored Dollars_MONO window during a 3 s hold and 3 loops.")
    p.add_argument("--clip",required=True,type=Path)
    p.add_argument("--dry-run","--self-test",action="store_true",help="check clip metadata and print plan without opening any devices or sockets")
    p.add_argument("--ports",default="39639-39643,12351")
    a = p.parse_args()
    clip = a.clip.resolve(strict=True)
    probe = FF.with_name("ffprobe.exe")
    duration = float(subprocess.check_output([probe,"-v","error","-show_entries","format=duration",
                                               "-of","csv=p=0",clip]))
    out = ROOT/"out/live"/clip.stem
    i=1
    while out.exists():
        i+=1
        out=out.parent/f"{clip.stem}_take{i}"
    stop = out/"stop"
    limit = math.ceil(3+3*duration)+45
    def command(name,*args):
        return [sys.executable,ROOT/(name+".py"),"--out",out,*args]
    jobs = [command(name,"--seconds",str(limit),"--stop-file",stop,"--ready",out/(name+".ready"))
            for name in ("udp_log","record_window")]
    jobs[0][2:2]=["--ports",a.ports]
    memory=["powershell.exe","-NoProfile","-File",ROOT/"memory.ps1",out]
    feed = command("feed_clip","--clip",clip,"--hold-seconds","3","--loops","3")
    print(f"{clip.name}: {3+3*duration:.3f} s planned, output {out}",flush=True)
    if a.dry_run:
        print(subprocess.list2cmdline(memory))
        for cmd in jobs+[feed]:
            assert cmd[1].is_file()
            print(subprocess.list2cmdline(cmd))
        print("DRY RUN only. Would signal",stop,"after feed.")
        return
    out.mkdir(parents=True, exist_ok=False)
    children = []
    feeder = None
    try:
        children.append(subprocess.Popen(memory,creationflags=subprocess.CREATE_NO_WINDOW))
        for job in jobs:
            children.append(subprocess.Popen(job))
        deadline = time.monotonic()+15
        while not all(job[-1].exists() for job in jobs):
            if any(c.poll() is not None for c in children) or time.monotonic()>deadline:
                raise RuntimeError("UDP or window startup failed")
            time.sleep(.05)
        feeder = subprocess.Popen(feed)
        while feeder.poll() is None:
            if any(c.poll() is not None for c in children):
                raise RuntimeError("recorder stopped early")
            time.sleep(.05)
        if feeder.returncode:
            raise RuntimeError("clip feed failed")
    finally:
        stop.touch()
        if feeder and feeder.poll() is None:
            feeder.terminate()
            feeder.wait()
        for child in children:
            try:
                child.wait(timeout=10)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()
        for job in jobs:
            job[-1].unlink(missing_ok=True)
        stop.unlink(missing_ok=True)
    if any(c.returncode for c in children):
        raise RuntimeError("logging or recording failed")
    if not (out/"udp_log.jsonl").stat().st_size:
        raise RuntimeError("no UDP received, check Sync Engines and UE port")
    print("Saved",out)

if __name__ == "__main__":
    main()
