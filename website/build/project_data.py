"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
VARIANTS = ["G", "GI", "S", "SD", "SI", "SID", "SID5"]
FIELDS = ["wall_segments", "interior_area", "nearby_gold", "gold_enclosed", "gold_fraction", "closed"]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def project_maps():
    rows = []
    for line in open(os.path.join(PKG, "results", "eval", "maps.jsonl")):
        r = json.loads(line)
        row = {"seed": r["seed"]}
        for v in VARIANTS:
            row[v] = {k: r[v][k] for k in FIELDS}
            if "influence_flips" in r[v]:
                row[v]["influence_flips"] = r[v]["influence_flips"]
        rows.append(row)
    return rows


def project_summary():
    s = json.load(open(os.path.join(PKG, "results", "eval", "summary.json")))
    keep = ("mean", "ci95", "ci90", "a_higher", "b_higher", "n")
    out = {"n_maps": s["n_maps"], "closed": s["closed"], "primary": {k: s["primary"][k] for k in keep + ("verdict",)},
           "mechanism_flips": {k: s["mechanism_flips"][k] for k in keep}}
    out["secondary"] = {name: {k: v[k] for k in keep} for name, v in s["secondary"].items()}
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["source_sha256"] = {"results/eval/maps.jsonl": sha256(os.path.join(PKG, "results", "eval", "maps.jsonl")),
                             "results/eval/summary.json": sha256(os.path.join(PKG, "results", "eval", "summary.json"))}
    data["variants"] = VARIANTS
    data["maps"] = project_maps()
    data["summary"] = project_summary()
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
