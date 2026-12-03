"""compare_labels.py OLD NEW: how two labelled.jsonl files differ (same sample = same sample_id)."""
import json, sys, collections
def load(p): return {r["sample_id"]: r for r in map(json.loads, open(p))}
a, b = load(sys.argv[1]), load(sys.argv[2])
both = a.keys() & b.keys()
print(f"{sys.argv[1]}: {len(a)} samples, {sys.argv[2]}: {len(b)} samples")
print(f"  in both: {len(both)}   only in old (dropped): {len(a.keys()-b.keys())}   only in new (added): {len(b.keys()-a.keys())}")
flips = [(k, a[k]["label"], b[k]["label"], a[k]["task_id"]) for k in both if a[k]["label"] != b[k]["label"]]
print(f"  same sample, label changed: {len(flips)}  " + str(dict(collections.Counter(f'{x[1]} -> {x[2]}' for x in flips))))
print("  tasks with a changed label:", sorted({int(x[3]) for x in flips}))
ra = {k: a[k].get("reference_code") for k in a}; rb = {k: b[k].get("reference_code") for k in b}
print("  tasks whose reference solution changed:", sorted({int(a[k]['task_id']) for k in both if ra[k] != rb[k]}))
print("  label counts new:", dict(collections.Counter(r['label'] for r in b.values())), " tasks:", len({r['task_id'] for r in b.values()}))
