"""One pilot table. Measure: balanced accuracy = mean(recall on correct, recall on incorrect).
Missing verdicts count as wrong. Labels: whatever 'label' is in the file (v1 original unless re-run)."""
import json, sys, collections
f = sys.argv[1] if len(sys.argv) > 1 else "outputs/judge_pilot.jsonl"
rows = [json.loads(l) for l in open(f)]
g = collections.defaultdict(list)
for r in rows: g[(r["judge"], r["prompt"])].append(r)
print(f"{'judge':6}{'prompt':11}{'n':>4}{'recall C':>10}{'recall I':>10}{'balanced':>10}{'plain acc':>10}{'missing':>9}{'cost $':>9}")
for (j, p), rs in g.items():
    c = [r for r in rs if r["label"] == "correct"]; i = [r for r in rs if r["label"] == "incorrect"]
    rc = sum(r["verdict"] == "correct" for r in c) / len(c)
    ri = sum(r["verdict"] == "incorrect" for r in i) / len(i)
    acc = sum(r["verdict"] == r["label"] for r in rs) / len(rs)
    miss = sum(r["verdict"] not in ("correct", "incorrect") for r in rs)
    print(f"{j:6}{p:11}{len(rs):4}{rc:10.0%}{ri:10.0%}{(rc+ri)/2:10.0%}{acc:10.0%}{miss:9}{sum(r['cost'] for r in rs):9.4f}")
