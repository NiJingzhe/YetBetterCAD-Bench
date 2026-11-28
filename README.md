# YetBetterCAD Bench

Do models have geometric intuition? YetBetterCAD Bench tests whether a model can turn a real industrial part into CAD, and whether it can read CAD code and see the shape it makes. The parts are real B-rep models with 136 to 5,885 faces, about 16× more than the median BenchCAD part.

The benchmark ships as 252 [Harbor](https://docs.harborframework.com) tasks in [`tasks/`](tasks/). The poster is in [`poster/YetBetterCAD_Bench_poster_A3.pdf`](poster/YetBetterCAD_Bench_poster_A3.pdf).

## Run it

Install [Harbor](https://docs.harborframework.com/getting-started/installation) and have Docker running, then evaluate an agent on every task with one command:

```bash
uv tool install harbor
harbor run --repo NiJingzhe/YetBetterCAD-Bench -a claude-code -m anthropic/claude-opus-5-5
```

Harbor clones the repo and runs every task in `tasks/`. T1 and T2 are agentic: the agent writes and runs CAD code. T3 is **not** agentic: the official protocol is one model call with the question and its images, no tools and no second turn. The model must write its reasoning and end with a line `Answer: X`. Use the `single-shot` agent in this repo (run from a checkout):

```bash
harbor run --repo NiJingzhe/YetBetterCAD-Bench -i "t1-*" -a claude-code -m anthropic/claude-opus-5-5   # scan -> STEP
harbor run --repo NiJingzhe/YetBetterCAD-Bench -i "t2-*" -a claude-code -m anthropic/claude-opus-5-5   # views -> STEP

git clone https://github.com/NiJingzhe/YetBetterCAD-Bench && cd YetBetterCAD-Bench
export OPENAI_API_KEY=...        # any OpenAI-compatible endpoint; OPENAI_BASE_URL to change it
PYTHONPATH=. harbor run -p tasks -i "t3-*" -a ybcad_agents.single_shot:SingleShotAgent \
    -m openai/gpt-6.2-sol --effort medium -n 8                                                       # operation intuition

harbor run -p tasks -a oracle -n 8                                                                   # check every task is solvable
```

Report each family separately: T1 and T2 rewards are in [0, 1] (see Scoring), T3 rewards are 1 or 0. `harbor view jobs` opens the results viewer.

## Tasks

| Family | Tasks | Agent gets | Agent writes | Reward |
| --- | --- | --- | --- | --- |
| `t1-scan-*` | 50 | simulated turntable scan, `scan.ply` | `/workspace/answer.step` | IoU⁴ × topology |
| `t2-views-*` | 50 | four-view sheet `views.png` and the bounding box | `/workspace/answer.step` | IoU⁴ × topology |
| `t3-fwd-*` | 80 | part before one operation + the operation's code, 4 candidate results | reasoning + `Answer: X` (single model call) | 1 / 0 |
| `t3-fwd2-*` | 38 | part before 2 consecutive operations + their code, 4 candidate results | reasoning + `Answer: X` (single model call) | 1 / 0 |
| `t3-fwd3-*` | 34 | part before 3 consecutive operations + their code, 4 candidate results | reasoning + `Answer: X` (single model call) | 1 / 0 |

**T1, scan → STEP.** Reverse engineering from a scan is everyday paid work. The input is a ray-traced simulation of a structured-light turntable scanner (`tools/scan_sim.py`, `realistic` preset): a 3-turn helical path from 10° to 75° elevation, then the part is flipped and scanned again (96 stops of a 320 × 240 depth sensor). Holes and errors come from the same causes as on a real scanner:

- **occlusion**: a point counts only if both camera and projector see it; deep pockets lose points to inter-reflection;
- **materials**: every B-rep face is matte, glossy, dark or translucent; glossy faces saturate in the specular direction, dark faces return too little light, translucent faces bias depth into the part;
- **signal**: return intensity falls with incidence angle and range under ambient light; noise grows as the signal weakens and points below a signal-to-noise threshold are lost;
- **registration**: every view carries a small rigid error, and the flipped second pass a larger one (0.05–0.2°, 0.05–0.2% of the diagonal), so surfaces appear slightly doubled;
- **outliers**: multipath ghosts behind shiny surfaces and flying points at depth edges (about 1% of points).

Median surface coverage is 74% (range 28–100%), so the model has to infer what the scanner missed and reject what it got wrong.

**T2, views → STEP.** Front, right and top views at one scale plus an isometric view, ray traced from the B-rep, with true CAD edges drawn as lines.

![T2 input](tasks/t2-views-m060/environment/inputs/views.png)

**T3, operation intuition.** T1 and T2 go from geometry to code; T3 goes back: given a part and the code of the next modeling operations, which of four parts do they produce? Each item comes from a real modeling program replayed cell by cell with SimpleCADAPI 2.3.0.post1. A question covers one operation (`t3-fwd`), two (`t3-fwd2`) or three consecutive operations (`t3-fwd3`); intermediate shapes are not shown. Every wrong option is the true program with one edit in one of the operations (parameter swap, cut ↔ union, flipped direction, rescaled value, fillet ↔ chamfer) that was actually executed, followed by the rest of the chain.

Each image shows two opposite isometric views, an X-ray wireframe with hidden edges dashed and, when the change is small, a DETAIL panel zoomed on the region the operations change (an orange box marks it in one view). A question is kept only if a person could answer it from the pictures:

- every distractor differs from the answer by more than 0.5% of volume (voxel IoU ≤ 0.995), and
- the change itself and every pair of options differ visibly in the shaded panels: after removing 1–2 px line shifts (morphological opening), a connected changed region must cover at least 0.6% of a panel.

Fillet and chamfer edits rarely pass this bar, so most T3 items are add / subtract operations. Answer letters are balanced within each family.

T3 is a single-shot test of intuition: with tools, an agent can diff the candidate images pixel by pixel and stop measuring geometric understanding. `ybcad_agents/single_shot.py` sends the instruction and images in one Chat Completions request; the letter on the reply's last `Answer: X` line is graded, and a reply without one scores 0.

![T3 forward options, three operations](tasks/t3-fwd3-0043-k02/environment/inputs/image2.png)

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
| T3 programs | 300 SimpleCADAPI modeling programs with rebuilt STEP | 290 replay to the rebuilt volume; 153 have ≥ 5 operations after de-duplication; 33 used (list in `tools/t3_cases.csv`): 80 single operations, 38 two-operation and 34 three-operation chains |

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
| `analyze_t3.py` | accuracy breakdown of a Harbor job on T3 |
| `../ybcad_agents/single_shot.py` | the single-call, no-tools agent for T3 |

## Rebuild

Put the raw inputs in `data/`, then:

```bash
uv sync
tools/rebuild_all.sh
```

Scanning all 50 parts takes about 4 minutes on an M-series laptop. Building T3 executes about 2,200 code variants and takes about an hour; a variant that hangs the kernel is killed after 60 s and skipped.
