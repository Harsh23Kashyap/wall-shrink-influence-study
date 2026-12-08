"""Development slice: baseline ordering check and discriminating-power estimate. Seeds 100 to 129."""
import json
import math
import os
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
import walls  # noqa: E402

out_path = os.path.join(PKG, "results", "dev-slice", "maps.jsonl")
os.makedirs(os.path.dirname(out_path), exist_ok=True)
rows = []
with open(out_path, "x") as f:
    for seed in range(100, 130):
        r = walls.run_map(seed)
        rows.append(r)
        f.write(json.dumps(r) + "\n")

summary = {"n_maps": len(rows)}
for v in walls.VARIANTS:
    summary[v] = {
        "mean_area": st.mean(r[v]["interior_area"] for r in rows),
        "mean_segments": st.mean(r[v]["wall_segments"] for r in rows),
        "closed": sum(r[v]["closed"] for r in rows),
    }
summary["sid_area_smaller_than_g"] = sum(r["SID"]["interior_area"] < r["G"]["interior_area"] for r in rows)
scored = [r for r in rows if r["G"]["nearby_gold"] > 0]
summary["maps_with_nearby_gold"] = len(scored)
for a, b in (("SID", "G"), ("SID5", "SID"), ("SID", "SD")):
    d = [r[a]["gold_fraction"] - r[b]["gold_fraction"] for r in scored]
    sd = st.stdev(d)
    summary[f"{a}_minus_{b}"] = {
        "mean": st.mean(d), "sd": sd, "a_higher": sum(x > 0 for x in d), "b_higher": sum(x < 0 for x in d),
        "n_for_halfwidth_0.03": math.ceil((1.96 * sd / 0.03) ** 2) if sd > 0 else None,
    }
summary["mean_flips"] = {k: st.mean(r[k]["influence_flips"] for r in rows) for k in ("SID", "SID5")}
summary["mean_steps"] = {k: st.mean(r[k]["steps"] for r in rows) for k in ("SID", "SID5")}
with open(os.path.join(PKG, "results", "dev-slice", "summary.json"), "x") as f:
    json.dump(summary, f, indent=1)
print(json.dumps(summary, indent=1))
