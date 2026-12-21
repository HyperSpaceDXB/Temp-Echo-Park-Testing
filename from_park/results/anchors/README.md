# Fixed laptop inputs for the park comparison

Job 0017 copied the original `poses.jsonl` and `metrics.json` for solo, duo,
group and crossing. Keep these inputs fixed when measuring another machine.

| Folder here | Source under `bakeoff/` | Purpose |
| --- | --- | --- |
| `maxine/bpe-contact` | Job 0009, `results/final/maxine/bpe-contact` | Frame-zero dancer IDs and boxes for counting misses and extra people. |
| `rtmw3d/rtmw-x-2d` | Job 0009, `results/final/rtmw3d/rtmw-x-2d` | 2D image alignment reference. |
| `sam3dbody` | Job 0012, `sam3dbody/out/sam3dbody` | Independent alignment reference from the full offline SAM 3D Body model. |

The references measure agreement. Neither supplies ground truth. No videos or park models are needed to read them.
