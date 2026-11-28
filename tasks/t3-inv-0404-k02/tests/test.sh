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
echo "{\"expected\": \"$expected\", \"given\": \"${given:-}\"}" > /logs/verifier/metrics.json
