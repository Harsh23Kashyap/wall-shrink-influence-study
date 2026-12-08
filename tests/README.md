# tests

`test_walls.py`: 7 pytest checks (seeded maps, budget and closure for growing and shrinking, influence signs, gold counting, verdict rules, runner refusal without a seal). Run from environment/ with `uv run --project . pytest -q ../tests`. One test skips once the protocol is sealed.
