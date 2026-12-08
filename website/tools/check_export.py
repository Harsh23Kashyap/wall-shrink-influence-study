"""Accept or reject a case card exported from the map bench. Usage: python3 tools/check_export.py <card.json> [data.json]"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load_data(path):
    for cand in [path, os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]:
        if cand and os.path.exists(cand):
            return json.load(open(cand))
    raise SystemExit("no data.json found")


def check(card, data):
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own sha256")
    if card.get("schema") != 1:
        problems.append("schema is not 1")
    if card.get("data_sha256") != data["data_sha256"]:
        problems.append("card data_sha256 does not match data.json")
    if card.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    ids = {c["id"] for c in data["claims"]}
    if not card.get("claim_ids") or not set(card["claim_ids"]) <= ids:
        problems.append("claim_ids missing or unknown")
    maps = {m["seed"]: m for m in data["maps"]}
    m = maps.get(card.get("seed"))
    if m is None:
        return problems + ["seed not in the evaluation cohort"]
    a, b = card.get("variant_a"), card.get("variant_b")
    if a not in data["variants"] or b not in data["variants"] or a == b:
        return problems + ["variant pair invalid"]
    for v in (a, b):
        rec = card.get("variants", {}).get(v)
        if rec is None:
            problems.append(f"variant {v} missing")
            continue
        for k in ("nearby_gold", "gold_enclosed", "gold_fraction", "interior_area", "wall_segments", "closed"):
            if rec.get(k) != m[v][k]:
                problems.append(f"{v}.{k} does not match the saved map")
    diff = m[a]["gold_fraction"] - m[b]["gold_fraction"]
    if abs(card.get("gold_fraction_difference", 1e9) - diff) > 1e-12:
        problems.append("gold_fraction_difference does not match")
    return problems


def main():
    card = json.load(open(sys.argv[1]))
    data = load_data(sys.argv[2] if len(sys.argv) > 2 else None)
    problems = check(card, data)
    for p in problems:
        print("REJECT", p)
    print("export check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
