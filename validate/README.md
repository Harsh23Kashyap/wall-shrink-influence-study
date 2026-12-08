# validate

- `validate_eval.py`: standard-library validator that recomputes the reported numbers from results/eval/maps.jsonl and rejects planted corruptions. Pass an output path, for example `"$(mktemp -d)/validation.json"`, to avoid replacing results/extension-validation.json.
- `compare_rerun.py`: compares results/rerun with results/eval and writes results/rerun.json; refuses to overwrite an existing record.
