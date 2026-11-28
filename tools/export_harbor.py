"""Export the three YetBetterCAD Bench tasks as Harbor task directories.

  python tools/export_harbor.py --bench build/bench_100 --scans build/scan_out \
      --views build/vision_out --ops build/op_tasks --out tasks

Writes one directory per task item:
  t1-scan-<model>     scan point cloud -> /workspace/answer.step   (reward: volume IoU)
  t2-views-<model>    four-view sheet  -> /workspace/answer.step   (reward: volume IoU)
  t3-fwd-<case>-kNN   before + one operation's code    -> letter (reward 1 / 0)
  t3-fwd2-<case>-kNN  before + 2 consecutive operations -> letter (reward 1 / 0)
  t3-fwd3-<case>-kNN  before + 3 consecutive operations -> letter (reward 1 / 0)
Reference answers live only in tests/ (verifier) and solution/ (oracle), never in the
agent image. Verification runs in a separate sandbox; the answer reaches it as an artifact.
"""
import argparse
import csv
import gzip
import json
import re
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent

CAD_DOCKERFILE = """\
FROM python:3.12.11-slim-bookworm

RUN apt-get update \\
    && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 libxrender1 libxext6 libsm6 libxcursor1 libxft2 libxinerama1 \\
    && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir --retries 10 --timeout 120 cadquery==2.8.0 scipy==1.15.3

WORKDIR /workspace
COPY inputs/ /workspace/inputs/
"""

MCQ_DOCKERFILE = """\
FROM python:3.12.11-slim-bookworm

WORKDIR /workspace
COPY inputs/ /workspace/inputs/
"""

CAD_TEST_SH = """\
#!/bin/bash
# Scores /workspace/answer.step against the reference by volume IoU (see grade.py).
set -uo pipefail
mkdir -p /logs/verifier
python3 /tests/grade.py /workspace/answer.step /tests/reference.step.gz /logs/verifier \\
    > /logs/verifier/grade.log 2>&1
[ -s /logs/verifier/reward.txt ] || echo 0 > /logs/verifier/reward.txt
"""

MCQ_TEST_SH = """\
#!/bin/bash
# Reward 1 if the first A-D letter in /workspace/answer.txt is the expected one.
set -uo pipefail
mkdir -p /logs/verifier
expected=$(tr -d '[:space:]' < /tests/expected.txt)
given=$(grep -o -m1 '[ABCD]' /workspace/answer.txt 2>/dev/null | head -n1 || true)
if [ -n "$given" ] && [ "$given" = "$expected" ]; then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi
echo "{\\"expected\\": \\"$expected\\", \\"given\\": \\"${given:-}\\"}" > /logs/verifier/metrics.json
"""

CAD_SOLVE_SH = """\
#!/bin/bash
# Oracle: write the reference solid as the answer.
python3 -c "import gzip, shutil; shutil.copyfileobj(gzip.open('/solution/reference.step.gz'), open('/workspace/answer.step', 'wb'))"
"""


def task_toml(category, tags, difficulty, answer, agent_timeout, verifier_timeout, cpus, memory_mb):
    tags = ", ".join(f'"{t}"' for t in tags)
    return f"""version = "1.0"
artifacts = ["{answer}"]

[metadata]
author_name = "YetBetterCAD Bench"
category = "{category}"
tags = [{tags}]
difficulty_explanation = "{difficulty}"

[verifier]
environment_mode = "separate"
timeout_sec = {verifier_timeout:.1f}

[agent]
timeout_sec = {agent_timeout:.1f}

[environment]
build_timeout_sec = 1800.0
cpus = {cpus}
memory_mb = {memory_mb}
"""


def write(path, text, executable=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    if executable:
        path.chmod(0o755)


def gz(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    # mtime=0 and no stored filename keep the archive byte-identical across exports
    with open(src, "rb") as f, open(dst, "wb") as raw, \
            gzip.GzipFile(filename="", fileobj=raw, mode="wb", compresslevel=9, mtime=0) as g:
        shutil.copyfileobj(f, g)


def cad_task(out, name, ref_step, inputs, instruction, category, tags, difficulty):
    d = out / name
    write(d / "task.toml", task_toml(category, tags, difficulty, "/workspace/answer.step",
                                     3600, 900, 4, 8192))
    write(d / "instruction.md", instruction)
    write(d / "environment" / "Dockerfile", CAD_DOCKERFILE)
    for src, dst in inputs:
        (d / "environment" / "inputs").mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, d / "environment" / "inputs" / dst)
    write(d / "tests" / "test.sh", CAD_TEST_SH, executable=True)
    shutil.copy2(HERE / "harbor_grade.py", d / "tests" / "grade.py")
    gz(ref_step, d / "tests" / "reference.step.gz")
    write(d / "solution" / "solve.sh", CAD_SOLVE_SH, executable=True)
    shutil.copy2(d / "tests" / "reference.step.gz", d / "solution" / "reference.step.gz")


def fmt_bbox(lo, hi):
    f = lambda v: ", ".join(f"{x:.3f}" for x in v)
    return f"min ({f(lo)}), max ({f(hi)})"


T1_TEXT = """# Scan to CAD

A machined part was scanned on a turntable with a structured-light 3D scanner. Rebuild it as a solid CAD model.

## Input

`/workspace/inputs/scan.ply` is a binary little-endian PLY point cloud with {n} points. Each vertex has:

- `x`, `y`, `z` (float32, millimetres)
- `nx`, `ny`, `nz` (float32, surface normal pointing toward the sensor)
- `view` (int16, index of the sensor position that captured it)
- `intensity` (float32, 0-1, relative signal quality of the point)

The part was scanned in two passes, the second with the part flipped over, and the views were registered into one cloud. Like a real scan it is imperfect:

- holes where the sensor could not see (deep pockets, narrow gaps, the faces resting on the turntable) or got no usable signal (shiny, dark or translucent surfaces, steep grazing angles);
- measurement noise that grows on weak-signal surfaces;
- small registration errors between views and between the two passes, so some surfaces appear slightly doubled;
- stray outlier points (reflection ghosts behind shiny surfaces, flying points at edges).

## Output

Write the reconstructed part as a STEP file to `/workspace/answer.step`.

- Keep the scan's coordinate system and units (mm). Do not move, rotate or scale the part.
- The file must contain closed solid geometry, not just surfaces.

## Tools

Python 3 with CadQuery 2.8 (OpenCASCADE), NumPy and SciPy are installed.

## Scoring

`reward = IoU^4 x (0.5 + 0.5 x topology)`. IoU is the voxel volume IoU between your solid and the reference, computed in place (no re-alignment). Topology compares the B-rep structure (face, edge, vertex and solid counts and the mix of surface types), so a bounding box scores close to 0.
"""

T2_TEXT = """# Views to CAD

Rebuild a mechanical part as a solid CAD model from a sheet of four rendered views.

## Input

`/workspace/inputs/views.png` shows the same part in four panels:

| Position | View | Camera |
| --- | --- | --- |
| top-left | FRONT | looking along +Y |
| top-right | RIGHT | looking along -X |
| bottom-left | TOP | looking along -Z (Y up on the page) |
| bottom-right | ISOMETRIC | camera at +X, -Y, +Z |

FRONT, RIGHT and TOP are orthographic and share one scale. Z is up in FRONT, RIGHT and ISOMETRIC. Dark lines are CAD edges and silhouettes; each panel has an axis triad.

The part's axis-aligned bounding box, in millimetres: {bbox}.

## Output

Write the part as a STEP file to `/workspace/answer.step`, in the same coordinate system and units (mm), with closed solid geometry.

## Tools

Python 3 with CadQuery 2.8 (OpenCASCADE), NumPy and SciPy are installed.

## Scoring

`reward = IoU^4 x (0.5 + 0.5 x topology)`. IoU is the voxel volume IoU between your solid and the reference, computed in place (no re-alignment). Topology compares the B-rep structure (face, edge, vertex and solid counts and the mix of surface types), so a bounding box scores close to 0.
"""


def export_t1_t2(bench, scans, views, out):
    rows = list(csv.DictReader(open(bench / "catalog.csv")))
    n = {"t1": 0, "t2": 0}
    for r in rows:
        mid, step = r["model_id"], bench / r["step"]
        tags = ["cad", "step", r["dataset"], f"faces-{r['faces']}"]
        if r["task"] == "scan2step":
            meta = json.loads((scans / mid / f"{mid}.json").read_text())
            cad_task(out, f"t1-scan-{mid}", step, [(scans / mid / f"{mid}.ply", "scan.ply")],
                     T1_TEXT.format(n=meta["stats"]["points"]), "cad-reverse-engineering",
                     tags + ["point-cloud"],
                     f"Reverse-engineer a {r['faces']}-face part from an occluded, noisy scan")
            n["t1"] += 1
        else:
            meta = json.loads((views / mid / f"{mid}_4view.json").read_text())
            cad_task(out, f"t2-views-{mid}", step, [(views / mid / f"{mid}_4view.png", "views.png")],
                     T2_TEXT.format(bbox=fmt_bbox(meta["bbox_min"], meta["bbox_max"])),
                     "cad-from-images", tags + ["vision"],
                     f"Model a {r['faces']}-face part from four rendered views")
            n["t2"] += 1
    return n


def mcq_task(out, name, item, ops_root, images, instruction):
    d = out / name
    write(d / "task.toml", task_toml("geometric-reasoning", ["cad", "mcq", item["role"], "vision", "code"],
                                     "Predict the effect of one CAD modeling operation" if item.get("chain", 1) == 1
                                     else f"Predict the effect of {item['chain']} consecutive CAD modeling operations",
                                     "/workspace/answer.txt", 900, 120, 1, 1024))
    write(d / "instruction.md", instruction)
    write(d / "environment" / "Dockerfile", MCQ_DOCKERFILE)
    for i, rel in enumerate(images, 1):
        dst = d / "environment" / "inputs" / f"image{i}.png"
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ops_root / rel, dst)
    write(d / "tests" / "test.sh", MCQ_TEST_SH, executable=True)
    write(d / "tests" / "expected.txt", item["answer"] + "\n")
    write(d / "solution" / "solve.sh",
          f"#!/bin/bash\n# Oracle: write the correct letter.\necho {item['answer']} > /workspace/answer.txt\n",
          executable=True)


def export_t3(ops_roots, out):
    """T3 items from one or more builds (single step, 2-step chains, ...), forward only."""
    n = {}
    for ops_root in ops_roots:
        for line in open(ops_root / "tasks.jsonl"):
            it = json.loads(line)
            if it["type"] != "op_forward_mcq":
                continue
            m = it.get("chain", 1)
            name = it.get("task") or f"t3-fwd-{it['case']}-k{it['step']:02d}"
            prompt = re.sub(r"Answer with a single letter\.\s*$", "", it["prompt"]).rstrip()
            title = "# Predict the result of a CAD operation" if m == 1 else f"# Predict the result of {m} CAD operations"
            images = "\n".join(f"- Image {i}: `/workspace/inputs/image{i}.png`" for i in range(1, len(it["images"]) + 1))
            text = (f"{title}\n\n{prompt}\n\n## Files\n\n{images}\n\n## Answer\n\n"
                    "Write a single letter (A, B, C or D) to `/workspace/answer.txt`.\n")
            mcq_task(out, name, it, ops_root, it["images"], text)
            n[m] = n.get(m, 0) + 1
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bench", type=Path, required=True)
    ap.add_argument("--scans", type=Path, required=True)
    ap.add_argument("--views", type=Path, required=True)
    ap.add_argument("--ops", type=Path, nargs="+", required=True, help="T3 builds (single step, chains)")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    if a.out.exists():
        shutil.rmtree(a.out)
    n = export_t1_t2(a.bench, a.scans, a.views, a.out)
    for m, c in sorted(export_t3(a.ops, a.out).items()):
        n["t3" if m == 1 else f"t3-chain{m}"] = c
    print(f"exported {sum(n.values())} tasks to {a.out}: {n}")


if __name__ == "__main__":
    main()
