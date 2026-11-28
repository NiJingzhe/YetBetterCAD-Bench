"""Break down a Harbor job on the T3 (operation intuition) tasks.

  python tools/analyze_t3.py build/op_tasks/tasks.jsonl build/harbor-jobs/<job> [<job> ...]

Several jobs (e.g. a rerun of tasks whose agent setup failed) are merged; a task counts
once, from the first job where it was graded.

Prints accuracy overall, per number of chained operations, per operation role, which distractor kind
the model picked when wrong, exceptions, and token use.
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path


def main(items_path, jobs):
    items = {}
    for line in open(items_path):
        it = json.loads(line)
        kind = "fwd" if it["type"] == "op_forward_mcq" else "inv"
        items[it.get("task") or f"t3-{kind}-{it['case']}-k{it['step']:02d}"] = it
    acc = defaultdict(list)
    picked_wrong = Counter()
    exceptions = Counter()
    tokens = Counter()
    missing = []
    seen = set()
    trials = [t for job in jobs for t in sorted(Path(job).glob("t3-*__*"))]
    for trial in trials:
        name = trial.name.split("__")[0]
        if name in seen or name not in items:
            continue
        it = items[name]
        res = json.loads((trial / "result.json").read_text()) if (trial / "result.json").exists() else {}
        exc = (res.get("exception_info") or {}).get("exception_type")
        if exc:
            exceptions[exc] += 1
        reward_file = trial / "verifier" / "reward.txt"
        if not reward_file.exists():
            missing.append(name)
            continue
        seen.add(name)
        ok = float(reward_file.read_text()) >= 1
        given = json.loads((trial / "verifier" / "metrics.json").read_text()).get("given") or ""
        kind = name.split("-")[1]
        roles = sorted(set(it["role"].split("+")))
        for key in ["all", kind, f"ops:{it.get('chain', 1)}"] + [f"role:{r}" for r in roles]:
            acc[key].append(ok)
        if not ok:
            picked_wrong[it["options"].get(given, {}).get("kind", "no answer") if given else "no answer"] += 1
        traj = trial / "agent" / "trajectory.json"
        if traj.exists():
            fm = json.loads(traj.read_text()).get("final_metrics") or {}
            tokens["prompt"] += fm.get("total_prompt_tokens") or 0
            tokens["completion"] += fm.get("total_completion_tokens") or 0
            tokens["trials"] += 1

    def row(k):
        v = acc[k]
        return f"{k:<22} {sum(v):>4}/{len(v):<4} {100 * sum(v) / len(v):5.1f}%" if v else None

    print("accuracy (chance = 25%)")
    for k in ["all", "fwd", "inv"] + sorted(k for k in acc if k.startswith("ops:")) + \
            sorted(k for k in acc if k.startswith("role:")):
        r = row(k)
        if r:
            print("  " + r)
    print("wrong answers by the distractor picked:", dict(picked_wrong.most_common()))
    print("exceptions over all trials:", dict(exceptions),
          "| tasks never graded:", len(set(missing) - seen))
    if tokens["trials"]:
        print(f"tokens per trial: prompt {tokens['prompt'] / tokens['trials']:.0f}, "
              f"completion {tokens['completion'] / tokens['trials']:.0f}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
