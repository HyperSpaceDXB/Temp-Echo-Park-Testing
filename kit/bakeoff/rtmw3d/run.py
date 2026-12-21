"""RTMW bake-off adapter. Run with run.cmd from any directory."""
import argparse
from collections import Counter, defaultdict
import ctypes
from importlib.metadata import version
from itertools import islice
import json
import os
from pathlib import Path
import sys

import cv2
import numpy as np
import onnxruntime as ort
import pynvml as nv
from rtmlib import YOLOX
from rtmlib.tools.pose_estimation.post_processings import get_simcc_maximum3d
from rtmlib.tools.pose_estimation.pre_processings import bbox_xyxy2cs, top_down_affine

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
import harness as h

SIZE = (288, 384)
MEAN = np.array([123.675, 116.28, 103.53], dtype=np.float32)
STD = np.array([58.395, 57.12, 57.375], dtype=np.float32)
VARIANTS = ("rtmw3d-x", "rtmw3d-l", "rtmw-x-2d")
JOINTS = {
    "head": 0, "l_shoulder": 5, "r_shoulder": 6, "l_elbow": 7, "r_elbow": 8,
    "l_wrist": 9, "r_wrist": 10, "l_hip": 11, "r_hip": 12, "l_knee": 13,
    "r_knee": 14, "l_ankle": 15, "r_ankle": 16, "l_big_toe": 17,
    "r_big_toe": 20, "l_heel": 19, "r_heel": 22,
}


def model_path(name):
    path = HERE / "models" / f"{name}.onnx"
    if not path.is_file():
        raise FileNotFoundError(path)
    return str(path)


def providers(backend):
    cuda = ("CUDAExecutionProvider", {"cudnn_conv_algo_search": "HEURISTIC"})
    if backend == "cuda":
        return [cuda]
    if backend == "cpu":
        return ["CPUExecutionProvider"]
    dll_dir = Path(sys.prefix) / "Lib" / "site-packages" / "tensorrt_libs"
    # Keep the DLL directory registered for the life of the process.
    DLL_PATHS.append(os.add_dll_directory(str(dll_dir)))
    cache = HERE / "models" / "trt-cache"
    cache.mkdir(exist_ok=True)
    return [("TensorrtExecutionProvider", {
        "trt_fp16_enable": True, "trt_engine_cache_enable": True,
        "trt_engine_cache_path": str(cache), "trt_timing_cache_enable": True,
        "trt_timing_cache_path": str(cache), "trt_max_workspace_size": 1 << 30,
    }), cuda]


DLL_PATHS = []


def load_cuda_libraries():
    # cuDNN loads extra DLLs by name at the first convolution. Make its
    # wheel directories visible even to native LoadLibrary calls.
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    if not kernel32.SetDefaultDllDirectories(0x1000):
        raise ctypes.WinError(ctypes.get_last_error())
    nvidia = Path(sys.prefix) / "Lib" / "site-packages" / "nvidia"
    for directory in nvidia.glob("*/bin"):
        DLL_PATHS.append(os.add_dll_directory(str(directory)))
    ort.preload_dlls(directory="")


def check_provider(session, expected):
    active = session.get_providers()
    if active[0] != expected:
        raise RuntimeError(f"Expected {expected}, got {active}")
    session.disable_fallback()
    return active


class Pose:
    def __init__(self, variant, ep, out, profile):
        self.is_3d = variant != "rtmw-x-2d"
        self.decoded_3d = variant == "rtmw3d-l"
        self.model = variant if self.is_3d else "rtmw-x-2d-cocktail14"
        options = ort.SessionOptions()
        if profile:
            options.enable_profiling = True
            options.profile_file_prefix = str(out / "pose-ort")
        self.session = ort.InferenceSession(model_path(self.model), options, providers=ep)
        self.input = self.session.get_inputs()[0]
        self.batch_size = self.input.shape[0]

    def infer(self, image, boxes):
        # Each crop uses the MMPose RGB channel order. Detector input stays BGR.
        people = []
        width = image.shape[1]
        principal = np.asarray(image.shape[1::-1]) / 2
        focal = np.array([1145.04940459, 1143.78109572]) * (width / 1024)
        for box in boxes:
            center, scale = bbox_xyxy2cs(np.asarray(box), padding=1.25)
            crop, scale = top_down_affine(SIZE, scale, center, image)
            rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
            if self.is_3d:
                tensor = np.ascontiguousarray(((rgb - MEAN) / STD).transpose(2, 0, 1)[None])
            else:
                # This export normalizes and decodes inside the graph.
                tensor = rgb[None].astype(np.float16)
            # run() returns host arrays after GPU execution and copies complete.
            outputs = self.session.run(None, {self.input.name: tensor})
            points, scores = self.decode(outputs)
            pixels = points[:, :2] / SIZE * scale + center - 0.5 * scale
            kp2d = np.column_stack((pixels, np.clip(scores, 0, 1)))
            x1, y1, x2, y2 = box
            person = {"bbox_xywh": [x1, y1, x2 - x1, y2 - y1],
                      "kp2d": named(kp2d, confidence=True)}
            if self.is_3d:
                z = points[:, 2] + 5.14388
                camera = np.column_stack(((pixels - principal) / focal * z[:, None], z))
                camera -= camera[[11, 12]].mean(axis=0)
                person["kp3d_m"] = named(camera)
            people.append(person)
        return people

    def decode(self, outputs):
        if not self.is_3d:
            keypoints = outputs[0][0].astype(np.float32)
            return keypoints[:, :2], keypoints[:, 2]
        if self.decoded_3d:
            points, scores = outputs
        else:
            points, scores = get_simcc_maximum3d(*outputs)
            points /= 2
            # Depth uses its own 288-wide axis, not the 384-pixel image height.
            points[..., 2] = (points[..., 2] / (outputs[2].shape[-1] / 4) - 1) * 2.1744869
        return points[0], scores[0]


def named(points, confidence=False):
    mapped = {joint: points[index].tolist() for joint, index in JOINTS.items()}
    for name, indices in (("pelvis", [11, 12]), ("neck", [5, 6])):
        pair = points[indices]
        value = pair.mean(axis=0)
        if confidence:
            value[2] = pair[:, 2].min()
        mapped[name] = value.tolist()
    return mapped


def process_memory_mib(device):
    try:
        processes = nv.nvmlDeviceGetComputeRunningProcesses(device)
    except nv.NVMLError_NotSupported:
        return None
    for process in processes:
        if process.pid == os.getpid():
            if isinstance(process.usedGpuMemory, int) and 0 <= process.usedGpuMemory < 2**63:
                return process.usedGpuMemory / 2**20
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--clip", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--variant", choices=VARIANTS, default=VARIANTS[0])
    parser.add_argument("--max-frames", type=int)
    parser.add_argument("--detect-every", type=int, default=1)
    parser.add_argument("--tallest", action="store_true", help="Solo timing control only")
    args = parser.parse_args()
    if args.detect_every < 1:
        parser.error("--detect-every must be positive")
    if args.max_frames is not None and args.max_frames < 1:
        parser.error("--max-frames must be positive")
    backend = os.environ.get("RTMW_EP", "cuda").lower()
    if backend not in ("cuda", "trt", "cpu"):
        parser.error("RTMW_EP must be cuda, trt or cpu")
    crop_limit = int(os.environ.get("RTMW_LIMIT_PEOPLE", "0"))
    if crop_limit < 0:
        parser.error("RTMW_LIMIT_PEOPLE must be nonnegative")
    profile = os.environ.get("RTMW_PROFILE") == "1"
    cv2.setNumThreads(1)
    ort.set_default_logger_severity(3)
    if backend != "cpu":
        load_cuda_libraries()
    ep = providers(backend)
    first = ep[0][0] if isinstance(ep[0], tuple) else ep[0]
    with h.Run(args.clip, args.out) as run:
        # YOLOX is rtmlib's Wholebody3d balanced detector. Keep it on CUDA
        # during the TensorRT comparison to hold detection and inputs constant.
        detector = YOLOX(model_path("yolox-m"), backend="onnxruntime",
                         device="cpu" if backend == "cpu" else "cuda")
        det_ep = "CPUExecutionProvider" if backend == "cpu" else "CUDAExecutionProvider"
        if backend != "cpu":
            detector.session.set_providers(ep[-1:])
        print("detector providers:", check_provider(detector.session, det_ep), flush=True)
        pose = Pose(args.variant, ep, args.out.resolve(), profile)
        print("pose providers:", check_provider(pose.session, first), flush=True)
        print("pose input:", pose.input.shape, "outputs:",
              [(output.name, output.shape) for output in pose.session.get_outputs()], flush=True)
        tracker = h.Tracker()
        counts = Counter()
        by_count = defaultdict(lambda: defaultdict(list))
        peak = process_memory_mib(run.device)
        for i, image in islice(run.frames(), args.max_frames):
            with run.time("total_per_frame"):
                with run.time("detect_per_frame"):
                    if i % args.detect_every == 0:
                        boxes = [box.tolist() for box in detector(image)
                                 if box[2] > box[0] and box[3] > box[1]]
                    else:
                        boxes = h.next_boxes(people, image).tolist()
                    if args.tallest:
                        boxes = sorted(boxes,key=lambda b:b[3]-b[1],reverse=True)[:1]
                    if crop_limit:
                        boxes = boxes[:crop_limit]
                with run.time("pose_per_person", len(boxes)):
                    people = pose.infer(image, boxes)
            if i >= 20:
                for bucket in h.BUCKETS:
                    if people or bucket != "pose_per_person":
                        by_count[len(people)][bucket].append(run.samples[bucket][-1])
            for person, track in zip(people, tracker.update([p["bbox_xywh"] for p in people]), strict=True):
                person["track"] = track
            counts[len(people)] += 1
            if i % 20 == 0:
                memory = process_memory_mib(run.device)
                if memory is not None:
                    peak = max(peak or 0, memory)
            run.write(i, image, people)
        if profile:
            trace = Path(pose.session.end_profiling())
            events = json.loads(trace.read_text(encoding="utf-8"))
            print("pose kernel providers:", Counter(
                event["args"]["provider"] for event in events
                if event.get("cat") == "Node" and "provider" in event.get("args", {})
            ), flush=True)
        grouped_timing = {
            count: {"frames": len(samples["total_per_frame"]), **{
                bucket: {"mean": float(np.mean(values)), "p95": float(np.percentile(values, 95))}
                for bucket, values in samples.items()
            }}
            for count, samples in sorted(by_count.items())
        }
        memory_note = "Per-process VRAM unavailable via NVML/WDDM (0 is missing)." if peak is None else ""
        metrics = run.finish(
            candidate="rtmw3d", variant=args.variant,
            runtime=f"rtmlib {version('rtmlib')} + ORT {ort.__version__} {first}",
            ran_in="windows-native", added_delay_frames=0, other_gpu_jobs_running=True,
            vram_peak_mb_process=peak or 0,
            timing_by_detected_count=grouped_timing, detector_stride=args.detect_every, tallest_only=args.tallest,
            output=dict(joint_count=133, gives_rotations=False, rotation_format="",
                        has_heel_toe=True, has_contact=False, per_joint_confidence=True, causal=True),
            notes=(f"19 common joints exported. Pose model {pose.model}. Detector {det_ep}. "
                   f"People-count histogram: {dict(sorted(counts.items()))}. "
                   f"Pose input batch: {pose.batch_size}. "
                   f"Selection: {'tallest only' if args.tallest else crop_limit or 'all'}. {memory_note}"),
        )
        print(f"{metrics['frames']} frames; counts {dict(sorted(counts.items()))}; "
              f"timings {metrics['timing_ms']}; "
              f"VRAM baseline/peak {metrics['vram_baseline_mb_gpu_total']}/"
              f"{metrics['vram_peak_mb_gpu_total']} MiB", flush=True)


if __name__ == "__main__":
    main()
