# Claims

Every sentence and number that will appear on the site or in the email, with its evidence label and source. Machine-readable copy: claims.json.

## C1

Multiplying the influence term by 5 did not change the nearby-gold fraction: over 106 of 106 maps the mean paired difference was +0.0072, 95% interval -0.0079 to +0.0223, a tie within plus or minus 0.05.

- Label: actual local execution
- Evidence: results/eval/summary.json#/primary/mean, results/eval/summary.json#/primary/ci95, results/eval/summary.json#/primary/ci90, results/eval/summary.json#/primary/verdict, results/extension-validation.json

## C2

The 90% interval was -0.0055 to +0.0199, inside the preregistered tie margin.

- Label: actual local execution
- Evidence: results/eval/summary.json#/primary/ci90

## C3

The 95% half-width was 0.015 against a floor of 0.03, and 21 maps were discordant against a floor of 10 (SID5 higher on 17, lower on 4).

- Label: actual local execution
- Evidence: results/eval/summary.json#/primary/ci95, results/eval/summary.json#/primary/a_higher, results/eval/summary.json#/primary/b_higher, PROTOCOL.md

## C4

The weight did change choices: SID5 had a mean of +22.0 more influence-changed removal steps per map, 95% interval +15.2 to +28.8.

- Label: actual local execution
- Evidence: results/eval/summary.json#/mechanism_flips

## C5

All 7 variants closed their walls on 106 of 106 maps.

- Label: actual local execution
- Evidence: results/eval/summary.json#/closed

## C6

Shrinking with influence and dynamic reference enclosed more nearby gold than greedy growing: +0.147, 95% interval +0.115 to +0.179.

- Label: actual local execution
- Evidence: results/eval/summary.json#/secondary/SID_minus_G

## C7

Compared with plain shrinking, SID was +0.189 (95% interval +0.157 to +0.220); the influence term alone gave +0.171 (+0.141 to +0.202) and the dynamic reference added +0.018 (+0.005 to +0.030).

- Label: actual local execution
- Evidence: results/eval/summary.json#/secondary/SID_minus_S, results/eval/summary.json#/secondary/SI_minus_S, results/eval/summary.json#/secondary/SID_minus_SI

## C8

Adding influence to greedy growing raised the gold fraction by +0.131 (95% interval +0.100 to +0.163).

- Label: actual local execution
- Evidence: results/eval/summary.json#/secondary/GI_minus_G

## C9

SID walls enclosed 110.6 fewer interior cells than greedy growing (95% interval 102.1 to 119.1 fewer) and were smaller on 106 of 106 maps.

- Label: actual local execution
- Evidence: results/eval/summary.json#/secondary/SID_minus_G_area

## C10

At a 100-segment budget the endpoint could not be resolved: SID5 and SID gave identical gold fractions on 30 of 30 development maps, so the design moved to 60 segments before the seal.

- Label: actual local execution
- Evidence: results/dev-slice/summary.json, BASELINE_FIDELITY.md, results/exposure-ledger.md

## C11

At 100 segments growing enclosed more nearby gold than shrinking on 12 of 30 development maps and less on 1; at 60 segments shrinking was higher on 19 of 30 and lower on 4, matching the thesis figures. The thesis does not report budget relative to gold distance, so this is a difference in setup.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md, results/dev-slice/budget60-check.txt

## C12

A separately written validator recomputed every reported number from the per-map file: 22 of 22 checks passed and 6 of 6 planted corruptions were rejected.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json

## C13

A clean rerun in the locked environment reproduced the per-map results byte for byte (identical sha256).

- Label: clean rerun
- Evidence: results/rerun.json

## C14

The maps are seeded synthetic 40 by 40 grids, not the thesis maps; no thesis maps or code were released.

- Label: actual local execution
- Evidence: PROTOCOL.md, SELECTION.md

## C15

Other multipliers, other budgets and a novelty search were not run.

- Label: unrun
- Evidence: PROTOCOL.md
