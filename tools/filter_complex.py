"""Select the 100 most face-rich 'complex' models and split them between the
scan and vision tasks (the code task uses its own data: cases-sample-300).

Usage: python tools/filter_complex.py data/bench_400_models build/bench_100
"""
import csv
import random
import shutil
import sys
from collections import defaultdict
from pathlib import Path

N_KEEP = 100
TASKS = ["scan2step", "vision2step", "codeqa"]
FINAL_TASKS = ["scan2step", "vision2step"]
# The bench models have no modeling code, so the "codeqa" third is dissolved afterwards
# (see below). The 3-way split is kept as an intermediate step so ids stay stable.
ENCLOSED_SOLIDS = 10  # assemblies this large hide inner solids from any scanner -> vision only
# Manual task swaps (by source STEP), applied after ids are assigned so ids stay stable.
# m002/m009 are assemblies whose inner solids are fully enclosed (scan coverage 18% / 49%):
# no scanner can see them, so they trade places with single-solid abc parts of similar size.
SWAPS = [
    ("models/abc/complex/091_0104_00002084_a0ea791f94cb4f918ead8b67_step_004.step",  # m002
     "models/abc/complex/075_0485_00009718_23288445a9f04d12b54766a5_step_000.step"),  # m073
    ("models/abc/complex/058_0014_00000281_5a6ef3285b89452ea6b390e7_step_002.step",  # m009
     "models/abc/complex/094_0285_00005711_cafe9c2a889d4198a6f9e326_step_009.step"),  # m044
]

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
rows = [r for r in csv.DictReader(open(src / "catalog.csv", encoding="utf-8-sig"))
        if r["complexity"] == "complex"]
rows.sort(key=lambda r: -int(r["faces"]))
# threshold = smallest face count that still yields exactly N_KEEP models
threshold = int(rows[N_KEEP - 1]["faces"])
assert int(rows[N_KEEP]["faces"]) < threshold, "tie at cutoff"
keep = [r for r in rows if int(r["faces"]) >= threshold]
print(f"face threshold >= {threshold}: kept {len(keep)} of {len(rows)} complex models")

# stratified split: within each dataset, sort by faces and deal round-robin
# (random start per block) so every task gets a similar source/complexity mix
rng = random.Random(0)
by_ds = defaultdict(list)
for r in keep:
    by_ds[r["dataset"]].append(r)
counts = {t: 0 for t in TASKS}
for ds in sorted(by_ds):
    group = sorted(by_ds[ds], key=lambda r: -int(r["faces"]))
    for i in range(0, len(group), 3):
        order = sorted(TASKS, key=lambda t: (counts[t], rng.random()))
        for r, t in zip(group[i:i + 3], order):
            r["task"] = t
            counts[t] += 1

ordered = sorted(keep, key=lambda r: (TASKS.index(r["task"]), r["dataset"], -int(r["faces"])))
by_src = {r["archive_step"]: r for r in ordered}
for a, b in SWAPS:
    by_src[a]["task"], by_src[b]["task"] = by_src[b]["task"], by_src[a]["task"]

# dissolve the codeqa third: big assemblies -> vision, the rest alternates so the
# two remaining tasks end up 50/50 (balanced per dataset by face-sorted dealing)
counts = {t: sum(r["task"] == t for r in keep) for t in FINAL_TASKS}
spill = sorted((r for r in ordered if r["task"] == "codeqa"), key=lambda r: (r["dataset"], -int(r["faces"])))
for r in spill:
    if int(r["solids"]) >= ENCLOSED_SOLIDS:
        r["task"] = "vision2step"
        counts["vision2step"] += 1
target = len(keep) // 2
for r in spill:
    if r["task"] == "codeqa":
        t = min(FINAL_TASKS, key=lambda t: (counts[t] >= target, counts[t]))
        r["task"] = t
        counts[t] += 1
TASKS = FINAL_TASKS

if dst.exists():
    shutil.rmtree(dst / "models", ignore_errors=True)
    shutil.rmtree(dst / "isometric", ignore_errors=True)
dst.mkdir(parents=True, exist_ok=True)
out_rows = []
for i, r in enumerate(ordered):
    mid = f"m{i:03d}"
    step_rel = Path("models") / r["task"] / f"{mid}_{r['dataset']}.step"
    img_rel = Path("isometric") / r["task"] / f"{mid}_{r['dataset']}.webp"
    for rel, srel in ((step_rel, r["archive_step"]), (img_rel, r["archive_image"])):
        (dst / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src / srel, dst / rel)
    out_rows.append({"model_id": mid, "task": r["task"], "dataset": r["dataset"],
                     "faces": r["faces"], "edges": r["edges"], "solids": r["solids"],
                     "score": r["score"], "sha256": r["sha256"],
                     "step": step_rel.as_posix(), "isometric": img_rel.as_posix(),
                     "source_step": r["archive_step"]})

with open(dst / "catalog.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out_rows[0]))
    w.writeheader()
    w.writerows(out_rows)
print("per task:", dict(counts))
for t in TASKS:
    c = defaultdict(int)
    for r in out_rows:
        if r["task"] == t:
            c[r["dataset"]] += 1
    print(f"  {t}: {dict(c)}")
