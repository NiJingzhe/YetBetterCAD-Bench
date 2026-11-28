# YetBetterCAD Bench

Do models have geometric intuition? YetBetterCAD Bench tests whether a model can turn a real industrial part into CAD, and whether it can read CAD code and see the shape it makes. The parts are real B-rep models with 136 to 5,885 faces, about 16× more than the median BenchCAD part.

The benchmark ships as 272 [Harbor](https://docs.harborframework.com) tasks in [`tasks/`](tasks/). The poster is in [`poster/YetBetterCAD_Bench_poster_A3.pdf`](poster/YetBetterCAD_Bench_poster_A3.pdf).

## Run it

Install [Harbor](https://docs.harborframework.com/getting-started/installation) and have Docker running, then evaluate an agent on every task with one command:

```bash
uv tool install harbor
harbor run --repo NiJingzhe/YetBetterCAD-Bench -a claude-code -m anthropic/claude-opus-5-5
```

Harbor clones the repo and runs every task in `tasks/`. Pick one task family with a glob, or run a local checkout with `-p`:

```bash
harbor run --repo NiJingzhe/YetBetterCAD-Bench -i "t1-*" -a claude-code -m anthropic/claude-opus-5-5   # scan -> STEP
harbor run --repo NiJingzhe/YetBetterCAD-Bench -i "t2-*" -a claude-code -m anthropic/claude-opus-5-5   # views -> STEP
harbor run --repo NiJingzhe/YetBetterCAD-Bench -i "t3-*" -a claude-code -m anthropic/claude-opus-5-5   # operation intuition
harbor run -p tasks -a oracle -n 8                                                                     # check every task is solvable
```

Report each family separately: T1 and T2 rewards are in [0, 1] (see Scoring), T3 rewards are 1 or 0. `harbor view jobs` opens the results viewer.

## Tasks

| Family | Tasks | Agent gets | Agent writes | Reward |
| --- | --- | --- | --- | --- |
| `t1-scan-*` | 50 | simulated turntable scan, `scan.ply` | `/workspace/answer.step` | IoU⁴ × topology |
| `t2-views-*` | 50 | four-view sheet `views.png` and the bounding box | `/workspace/answer.step` | IoU⁴ × topology |
| `t3-fwd-*` | 86 | part before one operation + the operation's code, 4 candidate results | letter in `/workspace/answer.txt` | 1 / 0 |
| `t3-inv-*` | 86 | part before and after one operation, 4 candidate code snippets | letter in `/workspace/answer.txt` | 1 / 0 |

**T1, scan → STEP.** Reverse engineering from a scan is everyday paid work. The input is a ray-traced turntable scan: a 3-turn helical path from 10° to 75° elevation, then the part is flipped and scanned again (96 stops of a 320 × 240 depth sensor). A point is kept only if the projector also sees it; flying pixels at depth jumps are dropped; deep pockets lose points to simulated inter-reflection. Median surface coverage is 80% (range 38–100%), so the model has to infer what the scanner missed.

**T2, views → STEP.** Front, right and top views at one scale plus an isometric view, ray traced from the B-rep, with true CAD edges drawn as lines.

![T2 input](tasks/t2-views-m060/environment/inputs/views.png)

**T3, operation intuition.** T1 and T2 go from geometry to code; T3 goes back. Each item is one step of a real modeling program, replayed cell by cell with SimpleCADAPI 2.3.0.post1. Forward: given the part before the step and the step's code, pick the result. Inverse: given the part before and after, pick the code. Every wrong option is the true program with one edit (parameter swap, cut ↔ union, flipped direction, rescaled value, fillet ↔ chamfer) that was actually executed, and it is kept only if its render differs visibly from the answer. Each image has an X-ray panel showing hidden edges. Answer letters are balanced (22 / 22 / 21 / 21).

![T3 forward options](tasks/t3-fwd-0452-k04/environment/inputs/image2.png)

### Scoring T1 and T2

`tests/grade.py` scores each answer as

```
reward = IoU^4 × (0.5 + 0.5 × topology)
```

- **IoU** is volume IoU on voxels (256 along the longest side of the two shapes' joint bounding box), compared in place: no re-alignment, so position, orientation and absolute size all count. Each solid is tessellated and voxelised by ray parity along X, Y and Z with a per-voxel majority vote; assemblies are voxelised solid by solid and combined, so touching solids do not cancel. No B-rep booleans are involved, so non-manifold or coincident geometry cannot break grading. Jobs (shape × solid × axis) run on a process pool; a task grades in 2–20 s. Accuracy: a 10 mm cube shifted by 2 mm scores 0.664 (analytic 0.667).
- **IoU⁴** makes the last few percent count: IoU 0.9 gives 0.66, IoU 0.95 gives 0.81.
- **Topology** in [0, 1] compares B-rep structure: face, edge, vertex and solid counts (similarity √(min/max), lenient to one-vs-two-face cylinders) and the mix of surface types (plane, cylinder, cone, sphere, torus, freeform). An answer that is just the bounding box scores 0.000–0.043 on the parts we tried.

`metrics.json` in the verifier logs records IoU, the topology breakdown for both shapes, Chamfer distance over the bounding-box diagonal, bounding-box error and volume error. A missing or unreadable answer scores 0.

Verification runs in a separate sandbox. The agent image never contains the reference; the answer file reaches the verifier as a Harbor artifact.

## Data

| Set | Source | Selection |
| --- | --- | --- |
| T1, T2 parts | 400-part pool from ABC, Fusion 360 Gallery, BenchCAD 1.0, BenchCAD 2.0 (100 each, stratified by complexity) | the 100 complex parts with ≥ 136 B-rep faces, split 50 / 50; 32 are multi-solid assemblies |
| T3 programs | 300 SimpleCADAPI modeling programs with rebuilt STEP | 290 replay to the rebuilt volume; 153 have ≥ 5 operations after de-duplication; 33 used, 2–3 steps each |

Two assemblies whose inner solids are fully enclosed (no scanner can see them) were moved from T1 to T2; see `SWAPS` in `tools/filter_complex.py`. The source datasets keep their own licenses.

## Repository layout

```
tasks/      Harbor tasks (generated by tools/export_harbor.py)
tools/      data pipeline
poster/     A3 poster: HTML source, fonts, figures, PDF
data/       raw inputs, not in git: bench_400_models/, cases-sample-300/
build/      intermediate outputs, not in git
```

| Script | Does |
| --- | --- |
| `filter_complex.py` | picks the 100 complex parts and assigns them to T1 / T2 |
| `scan_sim.py` | ray-traced scan simulation (Embree), writes PLY + coverage ground truth |
| `render_views.py` | four-view sheets, isometric and dual / X-ray renders |
| `case_stats.py` | B-rep statistics of the modeling programs' STEP files |
| `extract_steps.py` | replays a marimo `model.py` cell by cell, exports the solid after every operation |
| `build_op_tasks.py` | builds T3: executed code variants, visibility checks, balanced answers |
| `export_harbor.py` | writes `tasks/` |
| `harbor_grade.py` | the T1 / T2 grader copied into each task |

## Rebuild

Put the raw inputs in `data/`, then:

```bash
uv sync
tools/rebuild_all.sh
```

Scanning all 50 parts takes about 4 minutes on an M-series laptop. Building T3 executes about 2,200 code variants and takes about an hour; a variant that hangs the kernel is killed after 60 s and skipped.
