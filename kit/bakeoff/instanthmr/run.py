"""Run the upstream detector and fit graphs through the bake-off harness."""

import argparse
from dataclasses import fields
import json
import os
from pathlib import Path
import sys
from time import perf_counter

import cv2
import numpy as np
import onnxruntime as ort
import torch
import win32pdh

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE / "third_party" / "InstantHMR"), str(HERE.parent / "common")]

import harness as h
from instanthmr import JOINT_NAMES
from instanthmr.detector import PersonDetector
from instanthmr.inference import InstantHMR
from instanthmr.smoothing import PoseFilter

MAPPED = {"neck": "neck"}
for side in ("left", "right"):
    for joint in ("shoulder", "elbow", "wrist", "hip", "knee", "ankle", "heel", "big_toe"):
        upstream = "big_toe_tip" if joint == "big_toe" else joint
        MAPPED[f"{side[0]}_{joint}"] = f"{side}_{upstream}"
JOINTS = {key: JOINT_NAMES.index(name) for key, name in MAPPED.items()}
HIP_INDICES = [JOINTS["l_hip"], JOINTS["r_hip"]]
VARIANTS = {
    "medium": ("medium", None),
    "medium-commercial": ("medium-commercial", None),
    "nano": ("nano", None),
    "medium-filtered": ("medium", "one-euro"),
}
WARMUP = 20
MAX_PERSONS = 6


class TimedHMR(InstantHMR):
    def __init__(self, *args, **kwargs):
        self.model_ms = []
        super().__init__(*args, **kwargs)

    def _run_fit(self, feeds):
        # The upstream API returns CPU NumPy arrays. This excludes crop building
        # and the separate body graph, and includes the graph's host transfers.
        start = perf_counter()
        output = super()._run_fit(feeds)
        self.model_ms.append((perf_counter() - start) * 1000)
        return output


class Run(h.Run):
    """Sample dedicated process memory through Windows performance counters."""

    process_peak = 0.0
    process_memory_available = False
    _query = None
    _counters = ()

    def sample(self):
        next_process_sample = 0.0
        pid_prefix = f"pid_{os.getpid()}_"
        try:
            while not self.stop.wait(0.02):
                self.peak = max(self.peak, self.memory())
                if perf_counter() < next_process_sample:
                    continue
                next_process_sample = perf_counter() + 0.5
                try:
                    if self._query is None:
                        _, instances = win32pdh.EnumObjectItems(
                            None, None, "GPU Process Memory", win32pdh.PERF_DETAIL_WIZARD
                        )
                        instances = {name for name in instances if name.startswith(pid_prefix)}
                        if not instances:
                            continue
                        self._query = win32pdh.OpenQuery()
                        self._counters = [
                            win32pdh.AddCounter(
                                self._query,
                                win32pdh.MakeCounterPath(
                                    (None, "GPU Process Memory", name, None, 0, "Dedicated Usage")
                                ),
                            )
                            for name in sorted(instances)
                        ]
                    win32pdh.CollectQueryData(self._query)
                    size = sum(
                        win32pdh.GetFormattedCounterValue(counter, win32pdh.PDH_FMT_LARGE)[1]
                        for counter in self._counters
                    )
                    self.process_peak = max(self.process_peak, size / 2**20)
                    self.process_memory_available = True
                except win32pdh.error:
                    # WDDM may be between creating and publishing the counters.
                    if self._query is not None:
                        win32pdh.CloseQuery(self._query)
                        self._query = None
        except Exception as error:
            self.error = error
        finally:
            if self._query is not None:
                win32pdh.CloseQuery(self._query)

    def finish(self, **metadata):
        self.stop.set()
        self.thread.join()
        metadata["vram_peak_mb_process"] = self.process_peak
        metadata["vram_process_source"] = (
            "Windows GPU Process Memory Dedicated Usage" if self.process_memory_available else None
        )
        return super().finish(**metadata)


def args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clip", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--variant", choices=VARIANTS, default="medium")
    parser.add_argument("--max-frames", type=int)
    parser.add_argument("--detect-every", type=int, default=1)
    parser.add_argument("--device", choices=("cuda", "tensorrt"), default="cuda")
    parser.add_argument("--fit", choices=(1, 2), type=int, default=2)
    parser.add_argument("--raw-sample", type=Path)
    parser.add_argument("--project-3d", action="store_true", help="draw projected 3D for visual review")
    options = parser.parse_args()
    if options.detect_every < 1:
        parser.error("--detect-every must be positive")
    if options.max_frames is not None and options.max_frames < 1:
        parser.error("--max-frames must be positive")
    for name in ("clip", "out", "raw_sample"):
        if getattr(options, name) is not None:
            setattr(options, name, getattr(options, name).resolve())
    return options


def common_pose(person, track):
    x1, y1, x2, y2 = map(float, person.bbox)
    local = person.joints_3d_local
    pelvis = local[HIP_INDICES].mean(axis=0)
    return {
        "track": track,
        "bbox_xywh": [x1, y1, x2 - x1, y2 - y1],
        "kp2d": {key: [*person.joints_2d[i].tolist(), 1.0] for key, i in JOINTS.items()},
        "kp3d_m": {key: (local[i] - pelvis).tolist() for key, i in JOINTS.items()},
    }


def write_sample(path, opts, hmr, index, person, track):
    def shaped(value):
        array = np.asarray(value)
        return {"shape": list(array.shape), "dtype": str(array.dtype), "values": array.tolist()}

    result = {
        "clip": opts.clip.name,
        "frame": index,
        "track": track,
        "variant": opts.variant,
        "fit": hmr.n_crops,
        "network_providers": hmr.network.get_providers(),
        "body_providers": hmr.body.get_providers(),
        "prediction": {field.name: shaped(getattr(person, field.name)) for field in fields(person)},
    }
    for key in ("joints_3d_cam", "vertices_cam"):
        result["prediction"][key] = shaped(getattr(person, key))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, separators=(",", ":"), allow_nan=False) + "\n", encoding="utf8")
    print("Raw sample shapes", {key: value["shape"] for key, value in result["prediction"].items()})


def project_3d(poses, persons):
    projected = []
    for pose, person in zip(poses, persons, strict=True):
        xyz = person.joints_3d_cam
        height, width = person.image_shape
        pixels = xyz[:, :2] / xyz[:, 2:3] * person.focal_length + (width / 2, height / 2)
        projected.append({**pose, "kp2d": {key: [*pixels[j].tolist(), 1.0] for key, j in JOINTS.items()}})
    return projected


def stats(samples):
    if not samples:
        return {"mean": 0, "p95": 0}
    return {"mean": float(np.mean(samples)), "p95": float(np.percentile(samples, 95))}


def run(opts):
    # The upstream TensorRT code writes models/trt_cache relative to cwd.
    (HERE / "models").mkdir(exist_ok=True)
    os.environ["RF_HOME"] = str(HERE / "models" / "rfdetr")
    os.chdir(HERE)
    model, filter_name = VARIANTS[opts.variant]
    expected_provider = {"cuda": "CUDAExecutionProvider", "tensorrt": "TensorrtExecutionProvider"}[opts.device]
    with Run(opts.clip, opts.out, sync=torch.cuda.synchronize) as run:
        hmr = TimedHMR(
            HERE / "models" / f"instanthmr-{model}-fit{opts.fit}.onnx",
            device=opts.device,
            max_batch=MAX_PERSONS,
            pose_filter=PoseFilter(filter_name) if filter_name else None,
        )
        print("Network providers", hmr.network.get_providers(), "Body providers", hmr.body.get_providers())
        if hmr.provider != expected_provider or hmr.body.get_providers()[0] != "CUDAExecutionProvider":
            raise RuntimeError(f"requested {expected_provider} with CUDA body; refusing a fallback benchmark")
        detector = PersonDetector("medium", max_persons=MAX_PERSONS)
        if torch.device(detector.model.model.device).type != "cuda":
            raise RuntimeError(f"RF-DETR selected {detector.model.model.device}; expected CUDA")
        torch.cuda.synchronize()
        print(
            f"torch {torch.__version__}, CUDA {torch.version.cuda}, cuDNN {torch.backends.cudnn.version()},"
            f" ONNX Runtime {ort.__version__}, {torch.cuda.get_device_name()},"
            f" arch {torch.cuda.get_device_capability()}, detector {detector.model.model.device}"
        )
        tracker = h.Tracker()
        model_ms = []
        exact_count_ms = {n: [] for n in range(MAX_PERSONS + 1)}
        confirmed_counts = {n: 0 for n in range(MAX_PERSONS + 1)}
        sample_written = False
        draw_overlay = h.overlay
        for index, bgr in run.frames():
            with run.time("total_per_frame"):
                with run.time("detect_per_frame"):
                    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
                    if index % opts.detect_every == 0:
                        boxes, scores = detector(rgb)
                    else:
                        boxes = h.next_boxes(poses, rgb)
                        scores = np.ones(len(boxes), dtype=np.float32)
                with run.time("pose_per_person", len(boxes)):
                    hmr.model_ms.clear()
                    people = hmr.predict(rgb, boxes, scores, timestamp=index / run.fps)
                box_xywh = [(*b[:2], *(b[2:] - b[:2])) for b in boxes]
                tracks = tracker.update(box_xywh)
            poses = [common_pose(p, track) for p, track in zip(people, tracks, strict=True)]
            confirmed_counts[len(people)] += 1
            if index >= WARMUP:
                model_ms.extend(hmr.model_ms)
                exact_count_ms[len(people)].append(run.samples["total_per_frame"][-1])
            if opts.raw_sample and people and not sample_written:
                write_sample(opts.raw_sample, opts, hmr, index, people[0], tracks[0])
                sample_written = True
            if opts.project_3d:
                projected = project_3d(poses, people)
                h.overlay = lambda image, _: draw_overlay(image, projected)
            try:
                run.write(index, bgr, poses)
            finally:
                h.overlay = draw_overlay
            if index % 60 == 0:
                print(f"Frame {index}: {len(people)} people")
            if opts.max_frames is not None and run.count >= opts.max_frames:
                break
        if opts.raw_sample and not sample_written:
            raise RuntimeError("no person found for the raw sample")
        run.samples["model_per_person"] = model_ms
        runtime = f"ONNX Runtime {ort.__version__} {expected_provider}, PyTorch {torch.__version__} RF-DETR medium"
        if opts.device == "tensorrt":
            import tensorrt
            runtime += f", TensorRT {tensorrt.__version__}"
        metrics = run.finish(
            candidate="instanthmr", variant=opts.variant, runtime=runtime, ran_in="windows-native",
            added_delay_frames=0, other_gpu_jobs_running=True,
            output=dict(joint_count=70, gives_rotations=True,
                        rotation_format="MHR model parameter vector with rig Euler and hinge channels",
                        has_heel_toe=True, has_contact=False, per_joint_confidence=False, causal=True),
            notes="Other GPU workload may include Unreal or other candidates. "
                  "Model bucket is the crop-to-fit graph with host transfers. Pose bucket includes the full "
                  "mesh/body graph; total includes matching but excludes common-schema conversion and I/O. "
                  "3D points are centred at the midpoint between hips. "
                  "A zero process VRAM value with a null source means unavailable.",
            fit=hmr.n_crops, detector="rfdetr-medium", detector_stride=opts.detect_every, max_persons=MAX_PERSONS,
            overlay_source="projected 3D" if opts.project_3d else "network 2D",
            network_providers=hmr.network.get_providers(), body_providers=hmr.body.get_providers(),
            detected_people_counts=confirmed_counts,
            total_ms_by_people={
                n: {"frames": len(values), **stats(values)} for n, values in exact_count_ms.items() if values
            },
        )
        print(json.dumps({key: metrics[key] for key in (
            "frames", "detected_people_counts", "timing_ms", "total_ms_by_people",
            "vram_peak_mb_process", "vram_peak_mb_gpu_total", "vram_baseline_mb_gpu_total",
        )}))


if __name__ == "__main__":
    cv2.setNumThreads(1)
    run(args())
