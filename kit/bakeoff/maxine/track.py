"""Job 0008. DLL calls follow NVIDIA BodyPose3DApp and legacy BodyTrackApp."""
import argparse
from collections import deque, Counter
import ctypes as c
import json
import os
from queue import SimpleQueue
from threading import Thread
from pathlib import Path
import sys
from time import perf_counter, sleep
import numpy as np

ROOT = Path(__file__).resolve().parent
SDK = ROOT / 'third_party/ARSDK'
sys.path.insert(0, str(ROOT.parent / 'common'))
import harness as h

P, U, F = c.c_void_p, c.c_uint32, c.c_float
ref = c.byref

class Box(c.Structure):
    _fields_ = [('xywh', F*4), ('id', c.c_uint16)]

class Boxes(c.Structure):
    _fields_ = [('boxes', c.POINTER(Box)), ('count', c.c_uint8), ('capacity', c.c_uint8)]
    def __init__(self, n):
        assert 0 < n <= 255
        super().__init__((Box*n)(), 0, n)

class Image(c.Structure):
    _fields_ = [('fields', U*5), ('layout', c.c_ubyte*8), ('pixels', P),
                ('deletePtr', P), ('deleteProc', P), ('bytes', c.c_uint64)]

def cfg(s): return b'NvAR_Parameter_Config_'+s.encode()
def inp(s): return b'NvAR_Parameter_Input_'+s.encode()
def out(s): return b'NvAR_Parameter_Output_'+s.encode()

def call(func, *args, eof=False):
    rc = func(*args)
    if rc and not (eof and rc == -40):
        field = next((x for x in args if isinstance(x, bytes)), b'')
        raise RuntimeError(f'{func.__name__} {field!r}: NvCV status {rc}')
    return rc

def mapping(legacy):
    m = {'pelvis':0, 'neck':6 if legacy else 4, 'head':15 if legacy else 6}
    for i,side in enumerate(('l_', 'r_')):
        if legacy:
            m.update({side+k:v+i for k,v in dict(shoulder=20,elbow=22,wrist=24,
                      hip=1,knee=4,ankle=7,heel=13,big_toe=9).items()})
        else:
            m.update({side+k:v+28*i for k,v in dict(shoulder=12,elbow=13,wrist=14).items()})
            m.update({side+k:v+5*i for k,v in dict(hip=67,knee=68,ankle=69,big_toe=71).items()})
    return m

class Tracker:
    def __init__(self, size, fps, variant):
        self.legacy = variant == 'legacy34'
        self.map = mapping(self.legacy)
        self.wh = size
        os.environ['NV_AR_SDK_PATH'] = 'USE_APP_PATH'
        paths = [SDK/'bin', *(SDK/'features').glob('*/bin')]
        self.dirs = [os.add_dll_directory(str(p)) for p in paths]
        c.windll.kernel32.SetDefaultDllDirectories(0x1000)
        self.cv = cv = c.WinDLL(str(SDK/'bin/NVCVImage.dll'))
        self.ar = ar = c.WinDLL(str(SDK/'bin/nvARPose.dll'))
        self.stream = P()
        call(ar.NvAR_CudaStreamCreate, ref(self.stream))
        self.cpu, self.gpu, self.tmp = Image(), Image(), Image()
        call(cv.NvCVImage_Alloc, ref(self.gpu), *size, 5, 1, 0, 1, 1)
        self.modeldir = str(SDK/'bin/models').encode()
        def create(name, **options):
            handle = P()
            call(ar.NvAR_Create, name, ref(handle))
            call(ar.NvAR_SetString, handle, cfg('ModelDir'), self.modeldir)
            call(ar.NvAR_SetCudaStream, handle, cfg('CUDAStream'), self.stream)
            for k,v in options.items():
                call(ar.NvAR_SetU32, handle, cfg(k), U(v))
            if name == b'BodyDetection':
                call(ar.NvAR_SetF64, handle, cfg('FrameRate'), c.c_double(fps))
            call(ar.NvAR_Load, handle)
            call(ar.NvAR_SetObject, handle, inp('Image'), ref(self.gpu), c.sizeof(Image))
            return handle

        if self.legacy:
            self.pose = create(b'BodyPoseEstimation', BatchSize=8, Mode=1, Temporal=1,
                               FullBodyOnly=1, TrackPeople=1, MaxTargetsTracked=30,
                               ShadowTrackingAge=90, ProbationAge=0, PostprocessJointAngle=0)
            call(ar.NvAR_SetF32, self.pose, inp('FocalLength'), F(800.79041))
            n = 8
        else:
            self.pose = create(b'3DBodyPoseEstimation', Mode=1, EnableContact=variant=='bpe-contact')
            n = self.get(cfg('MaxBoxesPerFrame'))
            self.det = create(b'BodyDetection', Temporal=0, TrackingEnabled=1)
            self.inputs = Boxes(n)
            call(ar.NvAR_SetObject, self.det, out('TrackingBoundingBoxes'), ref(self.inputs), c.sizeof(Boxes))
            call(ar.NvAR_SetObject, self.pose, inp('TrackingBoundingBoxes'), ref(self.inputs), c.sizeof(Boxes))
        self.n = n
        k = self.get(cfg('NumKeyPoints'))
        assert k == (34 if self.legacy else 77)
        self.outputs = Boxes(30 if self.legacy else n)
        call(ar.NvAR_SetObject, self.pose, out('TrackingBoundingBoxes'), ref(self.outputs), c.sizeof(Boxes))
        self.data = {}
        for key,dim in [('KeyPoints',2), ('KeyPoints3D',3), ('KeyPointsConfidence',1),
                        ('JointAngles' if self.legacy else 'JointRotations',4)] + (
                        [] if self.legacy else [('RestPose',3),('RootPose',7)]):
            a = self.data[key] = np.zeros((n,7) if key=='RootPose' else (n,k,dim),np.float32)
            if dim == 1:
                call(ar.NvAR_SetF32Array, self.pose, out(key), P(a.ctypes.data), a.size)
            else:
                call(ar.NvAR_SetObject, self.pose, out(key), P(a.ctypes.data), 4*dim)
        print('capacity', n, 'joints', k, flush=True)

    def get(self, key):
        x = U()
        call(self.ar.NvAR_GetU32, self.pose, key, ref(x))
        return x.value

    def sync(self):
        call(self.ar.NvAR_CudaStreamSynchronize, self.stream)

    def step(self, image, box_override=None):
        ar = self.ar
        flush = image is None
        self.sync()
        t0 = mid = perf_counter()
        if not flush:
            assert image.flags.c_contiguous and image.dtype == np.uint8
            call(self.cv.NvCVImage_Init, ref(self.cpu), *self.wh, image.strides[0],
                 P(image.ctypes.data), 5, 1, 0, 0)
            call(self.cv.NvCVImage_Transfer, ref(self.cpu), ref(self.gpu), F(1), self.stream, ref(self.tmp))
            if not self.legacy:
                if box_override is None:
                    call(ar.NvAR_Run, self.det)
                else:
                    self.inputs.count = len(box_override)
                    for j,(tid,*rect) in enumerate(box_override):
                        self.inputs.boxes[j] = Box((F*4)(*rect),tid)
                self.sync()
                mid = perf_counter()
        if not self.legacy:
            call(ar.NvAR_SetU32, self.pose, inp('Flush'), U(flush))
        self.pose_at = perf_counter()
        rc = call(ar.NvAR_Run, self.pose, eof=flush)
        self.sync()
        ready = self.legacy or bool(self.get(out('Ready')))
        done = flush and (rc == -40 or self.get(out('StreamFlushed')))
        n = self.outputs.count if self.legacy else self.get(out('NumBodies')) if ready else 0
        assert n <= self.n
        end = perf_counter()
        return ready, done, n, (mid-t0)*1000, (end-mid)*1000

    def people(self, n):
        result = []
        for b in range(n):
            box = self.outputs.boxes[b]
            d = self.data
            uv = d['KeyPoints'][b]
            conf = d['KeyPointsConfidence'][b,:,0].clip(0,1)
            xyz = d['KeyPoints3D'][b].astype(float)
            xyz -= xyz[0]
            if self.legacy:
                # Camera axes match SOMA. Legacy distances are in millimetres.
                xyz *= 0.001
            result.append(dict(track=box.id, bbox_xywh=list(box.xywh),
                kp2d={j:[*uv[k].tolist(),float(conf[k])] for j,k in self.map.items()},
                kp3d_m={j:xyz[k].tolist() for j,k in self.map.items()}))
        return result

    def close(self):
        call(self.ar.NvAR_Destroy, self.pose)
        if not self.legacy:
            call(self.ar.NvAR_Destroy, self.det)
        for im in (self.tmp,self.gpu):
            self.cv.NvCVImage_Dealloc(ref(im))
        call(self.ar.NvAR_CudaStreamDestroy, self.stream)

class MemoryRun(h.Run):
    # WDDM reports N/A for NVML process memory. Sample Windows' dedicated bytes.
    def sample(self):
        class Value(c.Structure):
            _fields_ = [('status', U), ('bytes', c.c_int64)]
        class Item(c.Structure):
            _fields_ = [('name', c.c_wchar_p), ('value', Value)]
        pdh = c.WinDLL('pdh')
        query, counter = P(), P()
        self.process_peak = 0
        prefix = f'pid_{os.getpid()}_'
        try:
            call(pdh.PdhOpenQueryW, None, 0, ref(query))
            call(pdh.PdhAddEnglishCounterW, query, r'\GPU Process Memory(*)\Dedicated Usage', 0, ref(counter))
            tick = 0
            while not self.stop.wait(.02):
                self.peak = max(self.peak, self.memory())
                tick += 1
                if tick % 5 or pdh.PdhCollectQueryData(query):
                    continue
                size, count = U(), U()
                args = counter, 0x400, ref(size), ref(count)
                pdh.PdhGetFormattedCounterArrayW(*args, None)
                buf = c.create_string_buffer(size.value)
                if size.value and not pdh.PdhGetFormattedCounterArrayW(*args, buf):
                    items = c.cast(buf, c.POINTER(Item))[:count.value]
                    used = sum(x.value.bytes for x in items if x.name.startswith(prefix) and x.value.status <= 1)
                    self.process_peak = max(self.process_peak, used/2**20)
        except Exception as exc:
            self.error = exc
        finally:
            pdh.PdhCloseQuery(query)

def boxes(data):
    return sorted((b.id,*b.xywh) for b in data.boxes[:data.count])

def measure(run, tracker, args):
    frames = deque()
    delays = Counter()
    counts = Counter()
    raw = False
    fed = flush_calls = 0
    drained = False
    flush_ms = 0.
    trace, inputs, feet = [], [], []
    matches = 0
    legacy = tracker.legacy
    while not drained:
        if args.max_frames and fed >= args.max_frames:
            ok = False
        else:
            ok, image = run.cap.read() if not flush_calls else (False,None)
        if ok:
            frames.append(image)
            fed += 1
        elif legacy:
            break
        else:
            flush_calls += 1
            if flush_calls > fed + 256:
                raise RuntimeError('Exceeded drain limit')
        ready, drained, n, detect, pose = tracker.step(image if ok else None)
        if ok:
            n_in = n if legacy else tracker.inputs.count
            if not legacy:
                inputs.append(boxes(tracker.inputs))
            trace.append([fed-1, run.count if ready else None, n_in, detect, pose])
            if fed % 60 == 0 or (ready and not run.count):
                print('input',fed-1,'result',run.count if ready else None,flush=True)
            counts[n_in] += 1
            if fed > 20:
                run.samples['total_per_frame'].append(detect+pose)
                if not legacy:
                    run.samples['detect_per_frame'].append(detect)
                if n_in:
                    run.samples['pose_per_person'].extend([pose/n_in]*n_in)
        else:
            flush_ms += pose
        if ready:
            i = run.count
            assert frames
            if ok:
                delays[fed-1-i] += 1
            people = tracker.people(n)
            if not legacy:
                assert tracker.outputs.count == n
                matches += boxes(tracker.outputs) == inputs[i]
                for b,p in enumerate(people):
                    feet.append([i,p['track'],*tracker.data['KeyPoints3D'][b,67:77].flatten().tolist()])
            if n and not raw:
                sample = dict(frame=i, fed=fed, flushing=not ok, NumBodies=n,
                              TrackingBoundingBoxes=[dict(track=p['track'],bbox_xywh=p['bbox_xywh']) for p in people],
                              **{k:v[:n].tolist() for k,v in tracker.data.items()})
                (run.out/'raw_frame.json').write_text(json.dumps(sample,allow_nan=False,indent=1))
                raw = True
            run.write(i,frames.popleft(),people)
    assert run.count == fed and not frames
    stats = dict(input_counts=dict(counts), live_delays=dict(delays), flush_calls=flush_calls,
                 flush_ms=flush_ms, output_frames_from_flush=fed-sum(delays.values()))
    print(stats, flush=True)
    stats.update(trace_columns=['input','result','people','detect_ms','pose_ms'], trace=trace)
    if not legacy:
        stats.update(exact_box_matches=matches, input_boxes=inputs)
        np.save(run.out/'legs.npy',np.asarray(feet))
    (run.out/'ready.json').write_text(json.dumps(stats,indent=2))
    notes = ['Live calls after 20 inputs. Drain time separate in ready.json.',
             'Legacy includes detection in pose.' if legacy else 'Upload included in detection. No contact scores.']
    if not delays:
        notes.append('No live output before flush. Delay field is a lower bound.')
    notes.append('Process VRAM from Windows dedicated usage, sampled about every 100 ms.')
    metrics = run.finish(candidate='maxine',variant=args.variant,ran_in='windows-native',
        added_delay_frames=max(delays,default=fed),other_gpu_jobs_running=True,
        vram_peak_mb_process=run.process_peak,runtime='Maxine AR 1.2.1.0, CUDA 12.8, TensorRT 10.9, SM100, '+('legacy 1.2.0.1' if legacy else '3D 1.2.1.0'),
        output=dict(joint_count=34 if legacy else 77, gives_rotations=True,
            rotation_format='local XYZW quaternion',has_heel_toe=legacy,has_contact=False,
            per_joint_confidence=True,causal=legacy), notes=' '.join(notes))
    print('Frames',fed, 'delay',metrics['added_delay_frames'],'ms/frame',metrics['timing_ms']['total_per_frame'])

def probe(args):
    # No drawing, encoding, disk writes or frame skipping during the test.
    cap = h.cv2.VideoCapture(args.clip)
    fps = cap.get(h.cv2.CAP_PROP_FPS)
    tracker = Tracker(tuple(int(cap.get(i)) for i in (3,4)),fps,args.variant)
    trace, pending, gaps = [], deque(), Counter()
    matches = 0
    recorded = None
    if args.sparse_boxes:
        # Cadence control only. Replay one recorded box every N frames.
        recorded = json.loads(Path(args.sparse_boxes).read_text())['input_boxes']
    def source():
        i = 0
        while not args.max_frames or i < args.max_frames:
            ok, frame = cap.read()
            if not ok:
                break
            if not i:
                origin = perf_counter()
            if args.probe == 'paced':
                sleep(max(0,origin+i/fps-perf_counter()))
            yield perf_counter(), frame
            i += 1
    def feed():
        try:
            for item in source():
                fifo.put(item)
        finally:
            fifo.put(None)
    if args.probe == 'paced':
        fifo = SimpleQueue()
        producer = Thread(target=feed,daemon=True)
        producer.start()
        stream = iter(fifo.get,None)
    else:
        stream = source()
    try:
        for i,(arrival,frame) in enumerate(stream):
            if not i:
                start = arrival
            sent = perf_counter()
            override = None if recorded is None else (recorded[i][:1] if i%args.stride==0 else [])
            if override and args.isolated:
                override = [[1+i//args.stride,*override[0][1:]]]
            ready, _, n, det, pose = tracker.step(frame,override)
            returned = perf_counter()
            box_in = boxes(tracker.outputs if tracker.legacy else tracker.inputs)
            pending.append((i,box_in,tracker.pose_at))
            out_i = elapsed = None
            if ready:
                out_i, expected, then = pending.popleft()
                elapsed = (returned-then)*1000
                matches += boxes(tracker.outputs) == expected
                gaps[i-out_i] += 1
                if out_i == 0:
                    print('First ready at',i,flush=True)
            trace.append(dict(input=i, result=out_i, people=len(box_in), bodies=n,arrival_ms=(arrival-start)*1000,
                              feed_ms=(sent-start)*1000, pose_input_ms=(tracker.pose_at-start)*1000,
                              result_age_ms=elapsed,detect_ms=det,pose_ms=pose))
    finally:
        tracker.close()
        if args.probe=='paced':
            producer.join()
        cap.release()
    times = np.array([row['pose_input_ms'] for row in trace])
    stats = dict(clip=Path(args.clip).name,variant=args.variant,mode=args.probe,
                 clip_fps=fps,inputs=len(trace),live_delays=dict(gaps),exact_box_matches=matches,
                 sparse=recorded is not None, isolated=args.isolated, stride=args.stride if recorded else 1,
                 source_fps=(len(times)-1)*1000/trace[-1]['arrival_ms'],
                 actual_fps=(len(times)-1)*1000/(times[-1]-times[0]),
                 interval_ms_p50_p95=np.percentile(np.diff(times),[50,95]).tolist())
    print(stats,flush=True)
    dest = Path(args.out)
    dest.mkdir(parents=True,exist_ok=True)
    (dest/'probe.json').write_text(json.dumps(dict(**stats,trace=trace),indent=2))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--clip',required=True)
    parser.add_argument('--out',required=True)
    parser.add_argument('--variant',choices=['bpe-contact','bpe-nocontact','legacy34'],default='bpe-contact')
    parser.add_argument('--max-frames',type=int)
    parser.add_argument('--probe',choices=['paced','fast'])
    parser.add_argument('--sparse-boxes')
    parser.add_argument('--isolated',action='store_true')
    parser.add_argument('--stride',type=int,default=4)
    args = parser.parse_args()
    print('PID',os.getpid(),flush=True)
    if args.probe:
        sys.exit(probe(args))
    with MemoryRun(args.clip,args.out) as run:
        tracker = Tracker(run.size,run.fps,args.variant)
        try:
            measure(run,tracker,args)
        finally:
            tracker.close()
