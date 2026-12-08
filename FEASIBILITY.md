# Feasibility

Checked 2026-12-02.

- Tools: CPython 3.13.14 (through uv 0.11.31, Homebrew, aarch64 macOS), pytest 8.3.4.
- Install commands used: `cd environment && uv lock && uv sync`. Lockfile: `environment/uv.lock`.
- Inputs: none downloaded for the experiment. The thesis PDF (reading source) sits in the shared cache with sha256 adc4592efdecb97a01d42dcbf45df3ab87778e807d1933d6bd2c69acd49507f5. Maps are generated from seeds.
- Code: separate implementation in `src/walls.py`; the thesis prints pseudocode and a loop with no license, none of it copied.
- Preflight: 7 of 7 tests pass (`uv run --project . pytest -q ../tests`, 0.18 s). Development slice of 30 maps at budget 100 took one receipt-logged run (results/dev-slice-receipt.json.gz); the budget-60 check of 30 maps and 4 variants took 27 s of CPU.
- Cost estimate for the evaluation: 106 maps, 7 variants plus 2 instrumented reruns per map, about 1.5 s per map, so about 3 minutes on one core. Disk under 1 MB.
- Limits: no thesis maps, so numbers are not comparable to the thesis, only orderings.
