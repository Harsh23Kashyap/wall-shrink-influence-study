"""Evaluation runner for PROTOCOL.md. Refuses to start if the seal is broken or results exist."""
import json
import math
import os
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402
import walls  # noqa: E402

SEEDS = range(10000, 10106)
BUDGET = 60
OUT = os.path.join(PKG, "results", "eval")


def paired(rows, a, b, key="gold_fraction"):
    d = [r[a][key] - r[b][key] for r in rows]
    n, m, sd = len(d), st.mean(d), st.stdev(d)
    se = sd / math.sqrt(n)
    return {"n": n, "mean": m, "sd": sd, "ci95": [m - 1.96 * se, m + 1.96 * se], "ci90": [m - 1.645 * se, m + 1.645 * se],
            "a_higher": sum(x > 0 for x in d), "b_higher": sum(x < 0 for x in d)}


def verdict(p, margin=0.05, floor=0.03):
    half = (p["ci95"][1] - p["ci95"][0]) / 2
    if p["a_higher"] + p["b_higher"] < 10 or half > floor:
        return "inconclusive"
    if p["ci95"][0] >= margin:
        return "SID5 higher"
    if p["ci95"][1] <= -margin:
        return "SID5 lower"
    if -margin < p["ci90"][0] and p["ci90"][1] < margin:
        return "tie"
    return "inconclusive"


def analyse(rows):
    scored = [r for r in rows if r["G"]["nearby_gold"] > 0]
    out = {"n_maps": len(rows), "n_scored": len(scored),
           "closed": {v: sum(r[v]["closed"] for r in rows) for v in walls.VARIANTS}}
    out["primary"] = paired(scored, "SID5", "SID")
    out["primary"]["verdict"] = verdict(out["primary"])
    out["mechanism_flips"] = paired(rows, "SID5", "SID", key="influence_flips")
    out["secondary"] = {f"{a}_minus_{b}": paired(scored, a, b) for a, b in
                        (("SID", "G"), ("SID", "S"), ("SID", "SI"), ("SI", "S"), ("GI", "G"))}
    out["secondary"]["SID_minus_G_area"] = paired(rows, "SID", "G", key="interior_area")
    return out


def main():
    problems = integrity.check_seal(PKG)
    if problems:
        sys.exit("seal check failed: " + "; ".join(problems))
    raw = os.path.join(OUT, "maps.jsonl")
    if os.path.exists(raw):
        sys.exit(f"refusing to overwrite {raw}")
    rows = []
    with integrity.open_new(raw) as f:
        for seed in SEEDS:
            r = walls.run_map(seed, BUDGET)
            rows.append(r)
            f.write(json.dumps(r) + "\n")
            f.flush()
            integrity.append_progress(os.path.join(OUT, "progress.jsonl"), {"seed": seed, "done": len(rows)})
    with integrity.open_new(os.path.join(OUT, "summary.json")) as f:
        json.dump(analyse(rows), f, indent=1)


if __name__ == "__main__":
    main()
