"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs")
    for rel, digest in data["source_sha256"].items():
        if hashlib.sha256(open(os.path.join(PKG, rel), "rb").read()).hexdigest() != digest:
            problems.append(f"{rel} hash differs")
    rows = [json.loads(line) for line in open(os.path.join(PKG, "results", "eval", "maps.jsonl"))]
    if len(rows) != len(data["maps"]):
        problems.append("map count differs")
    for src, got in zip(rows, data["maps"]):
        if src["seed"] != got["seed"]:
            problems.append(f"seed order differs at {got['seed']}")
            continue
        for v in data["variants"]:
            for k, val in got[v].items():
                if src[v][k] != val:
                    problems.append(f"seed {src['seed']} {v}.{k} differs")
    summ = json.load(open(os.path.join(PKG, "results", "eval", "summary.json")))
    s = data["summary"]
    if s["n_maps"] != summ["n_maps"] or s["closed"] != summ["closed"]:
        problems.append("summary counts differ")
    for k, v in s["primary"].items():
        if summ["primary"][k] != v:
            problems.append(f"primary.{k} differs")
    for k, v in s["mechanism_flips"].items():
        if summ["mechanism_flips"][k] != v:
            problems.append(f"mechanism_flips.{k} differs")
    for name, block in s["secondary"].items():
        for k, v in block.items():
            if summ["secondary"][name][k] != v:
                problems.append(f"secondary.{name}.{k} differs")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
