#!/bin/bash
# Rebuild every artifact from the raw inputs in data/ (see README).
# Needs: data/bench_400_models, data/cases-sample-300, and `uv sync`.
set -euo pipefail
cd "$(dirname "$0")/.."
PY="uv run python"

$PY tools/filter_complex.py data/bench_400_models build/bench_100
$PY tools/scan_sim.py --catalog build/bench_100/catalog.csv --task scan2step --preset realistic build/scan_out_realistic
$PY tools/render_views.py --catalog build/bench_100/catalog.csv --task vision2step build/vision_out
$PY tools/case_stats.py data/cases-sample-300 build/code_cases_stats.csv
$PY tools/extract_steps.py --batch data/cases-sample-300 build/code_states
for m in 1 2 3; do  # single operations, then 2- and 3-operation chains, on the same 33 programs
  $PY tools/build_op_tasks.py data/cases-sample-300 build/code_states build/code_cases_stats.csv \
      build/op_tasks_c$m --chain $m --case-list tools/t3_cases.csv --jobs 8
done
$PY tools/export_harbor.py --bench build/bench_100 --scans build/scan_out_realistic --views build/vision_out \
    --ops build/op_tasks_c1 build/op_tasks_c2 build/op_tasks_c3 --out tasks
