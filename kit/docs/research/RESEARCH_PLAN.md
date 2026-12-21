# Research plan: webcam body tracking for Unreal

Started Fri 18 Dec 2026, 16:30 Dubai time. Coordinated by Claude. Each thread is a separate research agent working in parallel.

## The question

Which are the 3 best end-to-end solutions for accurate, live, multi-person (4 to 5 people) full-body tracking from a single webcam that drives dancers in Unreal Engine 5.9 on an RTX 5090, as of December 2026, with no licence or cost restriction? For each: how it works, expected accuracy, latency and people count, licence and cost, risks, how it plugs into Unreal, and how to compare them head to head.

## Limits given to every researcher (from round 1, 18 Dec)

One RGB webcam. Live only. At least 4 to 5 people. Limbs, torso, head and feet (no fingers, no face). Pose only, dancers stay on their marks. Occlusion bridged with prediction and interpolation. Controllable studio lighting in a green room. Production PC with an RTX 5090 that also renders Unreal, development laptop with an RTX 5060 (8 GB). No licence limit and paid products allowed, but licence and cost recorded for everything. Best result is the only criterion.

## Threads

| # | Topic | Notes file in `docs/research/notes/` | Agent | Status |
|---|---|---|---|---|
| 1 | Real-time 2D and 3D keypoint pipelines | `keypoint_pipelines.md` | Opus, high | Notes saved 18 Dec |
| 2 | Human mesh recovery models (joint rotations) | `mesh_recovery_models.md` | Opus, extra high | Notes saved 18 Dec |
| 3 | Commercial single-camera live mocap products | `commercial_products.md` | Sonnet, high | Notes saved 18 Dec |
| 4 | Free SDKs, open source apps and existing Unreal plugins | `sdks_tools_plugins.md` | Sonnet, high | Notes saved 18 Dec |
| 5 | Unreal 5.9 animation pipeline: ingest, retargeting, feet, crews | `unreal_animation_pipeline.md` | Opus, high | Notes saved 18 Dec |
| 6 | Unreal 5.9 media and inference: webcam, camera sharing, chroma key, recording, NNE | `unreal_media_and_inference.md` | Sonnet, high | Notes saved 18 Dec |
| 7 | Runtime engineering on RTX 50-series: inference stack, camera pipeline, latency | `runtime_engineering.md` | Sonnet, high | Notes saved 18 Dec |
| 8 | Occlusion, identity, smoothing and foot contact | `occlusion_identity_smoothing.md` | Opus, high | Notes saved 18 Dec |
| 9 | Evaluation method without mocap ground truth | `evaluation_method.md` | Sonnet, high | Notes saved 18 Dec |
| 10 | Practitioner evidence and an independent top 3 | `practitioner_evidence.md` | Opus, high | Notes saved 18 Dec |

Separate from the report, for the working method:

| # | Topic | Notes file | Agent | Status |
|---|---|---|---|---|
| 11 | Agent tooling: Codex CLI, connecting local MCP servers to Claude, Unreal 5.9 MCP server, unattended build and test | `docs/method/agent_tooling.md` | Sonnet, high | Notes saved 18 Dec |

## Output

- Each thread saves its notes to the file above. Every notes file starts with its own brief, so a thread can be rerun from the file alone.
- Two independent checkers then re-read the primary sources for the key claims: `notes/verification_mesh_models.md` and `notes/verification_sdk_and_unreal.md`. Where they disagree with a research note, the check wins.
- The report writer read all twelve files and wrote `docs/research/Webcam body tracking for Unreal.md` (done 18 Dec, 17:15).
- Claude then proposes the 3 solutions in `docs/research/THREE_SOLUTIONS.md` for Hammad's pick.

## How to resume

If a notes file is missing or has no ranked shortlist at the end, that thread did not finish: rerun it. If all ten notes exist but the report does not, run the report writer. Update the Status column as threads finish.
