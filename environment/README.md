# Environment

Pure Python standard library for the algorithms; pytest for tests. No network access, model or dataset is needed at run time.

Setup on a fresh machine (uv 0.11 or later):

```
cd environment
uv sync --frozen
uv run --project . pytest -q ../tests
```

`uv.lock` pins pytest 8.3.4 and its dependencies; `.python-version` asks for CPython 3.13 (3.13.14 used here). The runner (`scripts/run_eval.py`) also imports `prt.integrity` from the toolkit at `<workspace>/toolkit` for the seal check and exclusive output files; on another machine copy that module or edit the path.

Maps are generated from integer seeds by `src/walls.py`, so there are no input files to download.
