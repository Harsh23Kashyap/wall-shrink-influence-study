"""Compare results/rerun against results/eval by the PROTOCOL.md rule (maps.jsonl identical sha256) and write results/rerun.json."""
import hashlib
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ["maps.jsonl", "summary.json", "progress.jsonl"]


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def main():
    dest = os.path.join(PKG, "results", "rerun.json")
    if os.path.exists(dest):
        sys.exit(f"refusing to overwrite {dest}")
    first = {f: sha(os.path.join(PKG, "results", "eval", f)) for f in FILES}
    second = {f: sha(os.path.join(PKG, "results", "rerun", f)) for f in FILES}
    diffs = []
    for f in FILES:
        if first[f] != second[f]:
            diffs.append({"file": f, "sealed_sha256": first[f], "rerun_sha256": second[f]})
    with open(os.path.join(PKG, "results", "eval", "maps.jsonl")) as a, open(os.path.join(PKG, "results", "rerun", "maps.jsonl")) as b:
        ra, rb = a.read().splitlines(), b.read().splitlines()
    rows_differing = [json.loads(x)["seed"] for x, y in zip(ra, rb) if x != y]
    record = {
        "label": "clean rerun",
        "environment": "locked environment/.venv (CPython 3.13.14, from environment/uv.lock); no new build; "
                       "python -B -I, PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1, PYTHONHASHSEED=0; new output directory results/rerun/",
        "commands": [
            "cd ../../toolkit && python3 -m prt heavy -- env PYTHONDONTWRITEBYTECODE=1 "
            "PYTHONNOUSERSITE=1 PYTHONHASHSEED=0 ./environment/.venv/bin/python "
            "-B -I ./scripts/clean_rerun.py",
            "python3 -B validate/compare_rerun.py",
        ],
        "methods_rerun": ["G", "GI", "S", "SD", "SI", "SID", "SID5 (SID is the control)"],
        "compared": ["results/eval/maps.jsonl sha256 (protocol rule)", "results/eval/summary.json sha256", "results/eval/progress.jsonl sha256"],
        "sha256": {"sealed": first, "rerun": second},
        "rows_compared": f"{len(rb)} of {len(ra)}",
        "rows_differing": rows_differing,
        "excluded_fields": [],
        "tolerances": {"maps.jsonl": "exact (identical sha256)"},
        "matched": not diffs and len(ra) == len(rb),
        "differences": diffs,
    }
    with open(dest, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"matched": record["matched"], "differences": diffs, "rows": record["rows_compared"]}))


if __name__ == "__main__":
    main()
