import argparse, base64, json, select, socket, struct, time
from contextlib import ExitStack
from pathlib import Path
from pythonosc.osc_packet import OscPacket
from shared import ROOT, stamp

def b64(data):
    return base64.b64encode(data).decode("ascii")

def extra(x):
    return {"base64":b64(x)} if isinstance(x,bytes) else str(x)

def decode(data):
    messages = []
    for timed in OscPacket(data).messages:
        msg = timed.message
        offset = (msg.dgram.index(b"\0")+4) & ~3
        tags = msg.dgram[offset:].split(b"\0",1)[0].decode()
        messages.append(dict(address=msg.address, tags=tags, args=msg.params))
    return messages

def main():
    p = argparse.ArgumentParser(description="Log loopback UDP and decode OSC. Default ports 39639 through 39643 and 12351.")
    p.add_argument("--ports", nargs="+", default=["39639-39643,12351"], help="space/comma separated ports or ranges")
    p.add_argument("--seconds", type=float)
    p.add_argument("--stop-file", type=Path, help="default OUT/stop")
    p.add_argument("--out", type=Path)
    p.add_argument("--ready", type=Path)
    p.add_argument("--self-test", action="store_true", help="use a private ephemeral loopback port")
    a = p.parse_args()
    out = a.out or (ROOT/"out/test/udp" if a.self_test else Path.cwd())
    out.mkdir(parents=True,exist_ok=True)
    stop = a.stop_file or out/"stop"
    ports = set()
    for item in ",".join(a.ports).split(","):
        pair = list(map(int,item.split("-")))
        ports.update(range(pair[0],pair[-1]+1))
    if not ports or min(ports)<1 or max(ports)>65535:
        p.error("invalid ports")
    if a.self_test:
        ports, a.seconds = {0}, 0.5
    path = out/"udp_log.jsonl"
    with ExitStack() as stack:
        socks = {}
        for port in sorted(ports):
            s = stack.enter_context(socket.socket(socket.AF_INET,socket.SOCK_DGRAM))
            s.setsockopt(socket.SOL_SOCKET,socket.SO_RCVBUF,4*1024*1024)
            s.bind(("127.0.0.1",port))
            socks[s] = s.getsockname()[1]
        log = stack.enter_context(path.open("w",encoding="utf8",buffering=1))
        print("UDP ready",list(socks.values()),flush=True)
        if a.ready:
            a.ready.touch()
        if a.self_test:
            msg = b"/hip\0\0\0\0,if\0"+struct.pack(">if",7,1.25)
            bundle = b"#bundle\0"+struct.pack(">QI",1,len(msg))+msg
            packets = [msg,bundle,b"\xffraw",b'{"name":"Test"}']
            for data in packets:
                s.sendto(data,s.getsockname())
        end = time.perf_counter()+a.seconds if a.seconds is not None else float("inf")
        while time.perf_counter()<end and not stop.exists():
            for sock in select.select(list(socks),[],[],0.05)[0]:
                data = sock.recv(65535)
                row = dict(**stamp(),port=socks[sock],length=len(data),base64=b64(data))
                if row["port"] == 12351 or data.startswith(b"{"):
                    row["json_text"] = data.decode("utf8",errors="replace")
                elif data.startswith((b"/",b"#bundle\0")):
                    try:
                        osc = decode(data)
                        json.dumps(osc,default=extra,allow_nan=False)
                        row["osc"] = osc
                    except Exception as exc:
                        row["osc_error"] = type(exc).__name__
                log.write(json.dumps(row,default=extra)+"\n")
    if a.self_test:
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        assert [base64.b64decode(r["base64"]) for r in rows] == packets
        assert rows[0]["osc"] == rows[1]["osc"] == [dict(address="/hip",tags=",if",args=[7,1.25])]
        assert rows[-1]["json_text"].encode()==packets[-1]
        print("PASS JSON, message, bundle, raw",rows[0]["osc"])

if __name__ == "__main__":
    main()
