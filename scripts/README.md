# scripts

- `run_eval.py`: sealed evaluation over seeds 10000 to 10105; writes results/eval/ and refuses to overwrite. Imports the toolkit's `prt.integrity` for the seal check.
- `receipt.py`: wraps a command and writes a gzip run receipt.
- `clean_rerun.py`: runs `run_eval.py` unchanged into results/rerun/.
- `dev_slice.py`: development slice (seeds 100 to 129), now defaulting to budget 60; its saved outputs in results/dev-slice/ are from budget 100.
