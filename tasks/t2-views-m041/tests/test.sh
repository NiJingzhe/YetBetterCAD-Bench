#!/bin/bash
# Scores /workspace/answer.step against the reference by volume IoU (see grade.py).
set -uo pipefail
mkdir -p /logs/verifier
python3 /tests/grade.py /workspace/answer.step /tests/reference.step.gz /logs/verifier \
    > /logs/verifier/grade.log 2>&1
[ -s /logs/verifier/reward.txt ] || echo 0 > /logs/verifier/reward.txt
