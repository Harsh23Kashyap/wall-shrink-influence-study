"""Independent validator for results/eval (PROTOCOL.md). Standard library only; reads raw outputs.

Usage: python3 validate/validate_eval.py [out_json]
"""
import copy
import hashlib
import json
import math
import os
import statistics
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = "results/eval/maps.jsonl"
SUMMARY = "results/eval/summary.json"
PROGRESS = "results/eval/progress.jsonl"
FREEZE = "results/freeze.json"
VARIANTS = ["G", "GI", "S", "SD", "SI", "SID", "SID5"]
SEEDS = list(range(10000, 10106))
BUDGET = 60
FIELDS = ["wall_segments", "interior_area", "area_per_segment", "nearby_gold", "gold_enclosed", "gold_fraction", "closed"]
TOL = 1e-9


def sha(rel):
    with open(os.path.join(PKG, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load_jsonl(rel):
    with open(os.path.join(PKG, rel)) as f:
        return [json.loads(line) for line in f if line.strip()]


def pair_stats(rows, a, b, key):
    d = [r[a][key] - r[b][key] for r in rows]
    n = len(d)
    m = sum(d) / n
    sd = statistics.stdev(d)
    se = sd / math.sqrt(n)
    return {"n": n, "mean": m, "sd": sd, "ci95": [m - 1.96 * se, m + 1.96 * se],
            "ci90": [m - 1.645 * se, m + 1.645 * se],
            "a_higher": sum(x > 0 for x in d), "b_higher": sum(x < 0 for x in d)}


def classify(p):
    """Primary rule as written in PROTOCOL.md (margin 0.05, floor 0.03, at least 10 discordant maps)."""
    half = (p["ci95"][1] - p["ci95"][0]) / 2
    if p["a_higher"] + p["b_higher"] < 10 or half > 0.03:
        return "inconclusive"
    if p["ci95"][0] >= 0.05:
        return "SID5 higher"
    if p["ci95"][1] <= -0.05:
        return "SID5 lower"
    if p["ci90"][0] > -0.05 and p["ci90"][1] < 0.05:
        return "tie"
    return "inconclusive"


def close(x, y):
    if isinstance(x, list):
        return len(x) == len(y) and all(close(a, b) for a, b in zip(x, y))
    return abs(x - y) <= TOL * max(1.0, abs(x), abs(y))


def stats_match(mine, theirs):
    return all(k in theirs and close(mine[k], theirs[k]) if k not in ("n", "a_higher", "b_higher")
               else theirs.get(k) == mine[k] for k in mine)


def check(rows, summary, progress):
    """Return (checks, recomputed). Every check is a dict with name, ok, detail."""
    out = []

    def add(name, ok, detail=""):
        out.append({"name": name, "ok": bool(ok), "detail": detail})

    seeds = [r.get("seed") for r in rows]
    add("row count is 106", len(rows) == 106, f"{len(rows)} rows")
    add("seeds are 10000 to 10105 in order, no duplicates", seeds == SEEDS,
        "" if seeds == SEEDS else f"first mismatch at index {next((i for i, (a, b) in enumerate(zip(seeds, SEEDS)) if a != b), min(len(seeds), 106))}")
    add("progress file lists the same seeds", [p.get("seed") for p in progress] == SEEDS
        and [p.get("done") for p in progress] == list(range(1, 107)), f"{len(progress)} progress rows")

    bad = []
    for r in rows:
        s = r.get("seed")
        for v in VARIANTS:
            x = r.get(v)
            if not isinstance(x, dict) or any(f not in x for f in FIELDS):
                bad.append(f"{s}/{v}: missing fields")
                continue
            if x["nearby_gold"] > 0 and not close(x["gold_fraction"], x["gold_enclosed"] / x["nearby_gold"]):
                bad.append(f"{s}/{v}: gold_fraction != gold_enclosed / nearby_gold")
            if x["wall_segments"] > 0 and not close(x["area_per_segment"], x["interior_area"] / x["wall_segments"]):
                bad.append(f"{s}/{v}: area_per_segment != interior_area / wall_segments")
            if not 0 <= x["gold_enclosed"] <= x["nearby_gold"]:
                bad.append(f"{s}/{v}: gold_enclosed outside 0..nearby_gold")
            if not 0 < x["wall_segments"] <= BUDGET:
                bad.append(f"{s}/{v}: wall_segments {x['wall_segments']} outside 1..{BUDGET}")
            if x["interior_area"] < 0:
                bad.append(f"{s}/{v}: negative area")
        if len({r[v]["nearby_gold"] for v in VARIANTS if isinstance(r.get(v), dict) and "nearby_gold" in r[v]}) != 1:
            bad.append(f"{s}: nearby_gold differs across variants on one map")
        for v in ("SID", "SID5"):
            x = r.get(v, {})
            if not ("influence_flips" in x and "steps" in x and 0 <= x["influence_flips"] <= x["steps"]):
                bad.append(f"{s}/{v}: influence_flips missing or above steps")
    add("per-row identities (fraction, area per segment, bounds, shared nearby gold)", not bad,
        f"{len(bad)} problems" + (f"; first: {bad[0]}" if bad else ""))
    if bad:
        return out, {}

    scored = [r for r in rows if r["G"]["nearby_gold"] > 0]
    rec = {"n_maps": len(rows), "n_scored": len(scored), "n_excluded_no_gold": len(rows) - len(scored),
           "closed": {v: sum(1 for r in rows if r[v]["closed"] is True) for v in VARIANTS}}
    rec["primary"] = pair_stats(scored, "SID5", "SID", "gold_fraction")
    rec["primary"]["verdict"] = classify(rec["primary"])
    rec["primary_endpoint"] = rec["primary"]["mean"]
    rec["mechanism_flips"] = pair_stats(rows, "SID5", "SID", "influence_flips")
    rec["secondary"] = {f"{a}_minus_{b}": pair_stats(scored, a, b, "gold_fraction")
                        for a, b in (("SID", "G"), ("SID", "S"), ("SID", "SI"), ("SI", "S"), ("GI", "G"))}
    rec["secondary"]["SID_minus_G_area"] = pair_stats(rows, "SID", "G", "interior_area")

    add("n_maps and n_scored match summary", summary.get("n_maps") == rec["n_maps"] and summary.get("n_scored") == rec["n_scored"],
        f"recomputed {rec['n_maps']} maps, {rec['n_scored']} scored")
    add("closure counts match summary", summary.get("closed") == rec["closed"], json.dumps(rec["closed"]))
    p = rec["primary"]
    add("primary endpoint recomputed matches summary", stats_match({k: p[k] for k in p if k != "verdict"}, summary.get("primary", {})),
        f"mean {p['mean']:+.4f}, 95% [{p['ci95'][0]:+.4f}, {p['ci95'][1]:+.4f}], discordant {p['a_higher']}+{p['b_higher']}")
    add("primary verdict by the protocol rule matches summary", summary.get("primary", {}).get("verdict") == p["verdict"], p["verdict"])
    add("mechanism check matches summary", stats_match(rec["mechanism_flips"], summary.get("mechanism_flips", {})),
        f"mean {rec['mechanism_flips']['mean']:+.2f}")
    for k, v in rec["secondary"].items():
        add(f"secondary {k} matches summary", stats_match(v, summary.get("secondary", {}).get(k, {})), f"mean {v['mean']:+.4f}")
    return out, rec


def corrupt_tests(rows, summary, progress):
    tests = []

    def run(name, mutated_rows):
        checks, _ = check(mutated_rows, summary, progress)
        tests.append({"name": name, "rejected": not all(c["ok"] for c in checks),
                      "failed_checks": [c["name"] for c in checks if not c["ok"]]})

    r = copy.deepcopy(rows)
    r[3], r[40] = r[40], r[3]
    run("reorder: swap rows 3 and 40", r)

    r = copy.deepcopy(rows)
    i = next(k for k, x in enumerate(r) if x["SID5"]["gold_enclosed"] < x["SID5"]["nearby_gold"])
    r[i]["SID5"]["gold_enclosed"] += 1
    r[i]["SID5"]["gold_fraction"] = r[i]["SID5"]["gold_enclosed"] / r[i]["SID5"]["nearby_gold"]
    run("score change: one SID5 map gains one enclosed gold cell, consistent fraction", r)

    r = copy.deepcopy(rows)
    r[10]["SID"]["gold_fraction"] = min(1.0, r[10]["SID"]["gold_fraction"] + 0.1)
    run("score change: one SID gold_fraction raised by 0.1 without its count", r)

    r = copy.deepcopy(rows)
    del r[50]
    run("membership change: drop seed 10050", r)

    r = copy.deepcopy(rows)
    r[50] = copy.deepcopy(r[49])
    r[50]["seed"] = 10050
    run("membership change: replace seed 10050 with a copy of 10049", r)

    r = copy.deepcopy(rows)
    i = next(k for k, x in enumerate(r) if x["SID5"]["gold_fraction"] != x["SID"]["gold_fraction"])
    r[i]["SID5"], r[i]["SID"] = r[i]["SID"], r[i]["SID5"]
    run(f"label flip: swap SID5 and SID on seed {r[i]['seed']}", r)
    return tests


def main():
    dest = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "extension-validation.json")
    rows, progress = load_jsonl(RAW), load_jsonl(PROGRESS)
    with open(os.path.join(PKG, SUMMARY)) as f:
        summary = json.load(f)
    checks, rec = check(rows, summary, progress)
    with open(os.path.join(PKG, FREEZE)) as f:
        frozen = json.load(f)["files"]
    drift = [p for p, h in frozen.items() if sha(p) != h]
    checks.append({"name": "sealed files unchanged since freeze.json", "ok": not drift, "detail": f"{len(frozen) - len(drift)} of {len(frozen)} match"})
    tests = corrupt_tests(rows, summary, progress)
    record = {"validator": "validate/validate_eval.py",
              "inputs": {p: sha(p) for p in (RAW, SUMMARY, PROGRESS, FREEZE)},
              "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
              "checks": checks, "corruption_tests": tests, "recomputed": rec}
    if os.path.exists(dest):
        sys.exit(f"refusing to overwrite {dest}")
    with open(dest, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": record["passed"], "failed": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_rejected": f"{sum(t['rejected'] for t in tests)} of {len(tests)}"}))


if __name__ == "__main__":
    main()
