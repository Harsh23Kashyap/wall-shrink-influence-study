# Influence weight in shrinking wall building

An independent study of "Wall-Building in RTS Games" (Chawan and Volper, GAMEON-NA 2008), read through Abhishek Chawan's 2008 DigiPen MS thesis, which Dmitri Volper advised. The thesis compares greedy growing walls with shrinking walls that use an influence map and a dynamic reference point. No code or maps were released, so this package is a separate implementation run on seeded synthetic grids.

## Question

Does the thesis-scale influence weight limit how much nearby gold a shrinking wall encloses?

## Finding

Multiplying the influence term by 5 (SID5) did not change the nearby-gold fraction compared with thesis scale (SID, the control). Over 106 of 106 maps (40 by 40 grids, 60-segment budget), the mean paired difference (SID5 minus SID) was +0.0072, with a 95% interval of -0.0079 to +0.0223. The 90% interval (-0.0055 to +0.0199) sits inside the preregistered tie margin of plus or minus 0.05, so the verdict is a tie. 21 maps differed (SID5 higher on 17, lower on 4). The weight did change choices: SID5 had a mean of 22.0 more influence-changed removal steps per map (95% interval +15.2 to +28.8). All 7 variants closed their walls on 106 of 106 maps.

Main limit: the maps all come from one synthetic generator, and the 60-segment budget was picked after development maps showed that 100 segments could not separate the variants.

## What was reproduced, extended and measured

- Reproduced (separate implementation, not the thesis numbers): greedy growing (G), growing with influence (GI), shrinking (S), shrinking with dynamic reference (SD), shrinking with influence (SI) and both (SID), in `src/walls.py`. Interior ordering SID smaller than G held on 30 of 30 development maps; gold ordering matched the thesis at budget 60 (SID higher on 19 of 30, G higher on 4 of 30) and was reversed at budget 100. See BASELINE_FIDELITY.md.
- Extended: SID5, the influence term times 5, preregistered in PROTOCOL.md and sealed in results/freeze.json before the evaluation seeds 10000 to 10105 were run.
- Measured: paired nearby-gold fraction, interior area and influence-changed removal steps. Full results in FINDINGS.md, claims in CLAIMS.md and claims.json.
- The website lets a reader filter the 106 maps, compare any two variants on one map, step through the 21 maps where SID5 and SID differ, and export a case card that `website/tools/check_export.py` checks.

## Install and run

Python 3.13 and uv 0.11 or later for the tests; the algorithms use only the standard library.

```
cd environment && uv sync --frozen && uv run --project . pytest -q ../tests
cd .. && python3 -B validate/validate_eval.py "$(mktemp -d)/validation.json"
```

The validator recomputes every reported number from results/eval/maps.jsonl without importing the producer code. The evaluation and clean rerun commands are in HANDOFF.md; `scripts/run_eval.py` expects the project toolkit for its seal check.

Site (Node 20 or later):

```
cd website && npm ci && npm run build && npm run check && npm run preview
```

`SITE_BASE` sets the base path (default `./`).

## Evidence labels

- Algorithms and evaluation: actual local execution, locally frozen.
- Validator: separately implemented local validation (22 of 22 checks, 6 of 6 planted corruptions rejected).
- Rerun: clean rerun (maps.jsonl, summary.json and progress.jsonl with identical sha256).
- Website: locally QA checked (38 of 38 checks), awaiting deployment.

## Limits

- Synthetic maps from one generator (5 barrier blobs, 3 gold clusters), not game maps and not the thesis maps.
- One budget (60), one multiplier (5), one grid size (40 by 40).
- The GAMEON-NA paper text was not accessed; the thesis was the source.
- The interpreter of the sealed run was not verified (bare python3); the rerun used CPython 3.13.14 and matched byte for byte.

## Licenses and credits

Our code is MIT (LICENSE). Data and source terms are in DATA_AND_LICENSES.md; third-party credits in THIRD_PARTY_NOTICES.md. The thesis is cited and paraphrased, not copied.

Built by Harsh Kashyap. Not affiliated with or endorsed by the paper's authors or DigiPen Institute of Technology.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
