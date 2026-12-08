# Findings: influence weight in shrinking wall building

Scope: a separate implementation of the wall-building algorithms in Chawan's 2008 DigiPen MS thesis (advisor Dmitri Volper), run on 106 seeded synthetic 40 by 40 grids at a 60-segment budget. It does not reproduce the thesis maps or numbers. The GAMEON-NA 2008 paper text was not accessed.

## Primary result

Multiplying the influence term by 5 (SID5) did not change the nearby-gold fraction compared with thesis scale (SID). Over 106 of 106 maps, the mean paired difference (SID5 minus SID) was +0.0072, with a 95% interval of -0.0079 to +0.0223 and a 90% interval of -0.0055 to +0.0199. The 90% interval sits inside the preregistered tie margin of plus or minus 0.05, so the protocol verdict is a tie.

The result clears both preregistered floors. The 95% half-width is 0.015 against a floor of 0.03, and 21 maps were discordant against a floor of 10 (SID5 higher on 17, lower on 4).

## Control

The control is SID at thesis scale on the same map, budget, start cell and reference rule. It differs from SID5 only in the multiplier. All 7 variants closed their walls on 106 of 106 maps.

## Mechanism check

The weight did change choices. SID5 had more removal steps where the influence term changed the chosen node: mean +22.0 per map, 95% interval +15.2 to +28.8. Those changed choices moved the gold fraction by less than the 0.05 margin.

## Secondary results (paired, 106 maps)

- SID minus G gold fraction: +0.147 (95% interval +0.115 to +0.179).
- SID minus S: +0.189 (+0.157 to +0.220).
- SID minus SI: +0.018 (+0.005 to +0.030).
- SI minus S: +0.171 (+0.141 to +0.202).
- GI minus G: +0.131 (+0.100 to +0.163).
- Interior area, SID minus G: -110.6 cells (-119.1 to -102.1); SID was smaller on 106 of 106 maps.

On these maps the influence term gives most of the gold gain over plain shrinking (SI minus S +0.171), and the dynamic reference adds +0.018 on top (SID minus SI).

## What failed

At the first planned budget of 100 segments, the endpoint could not be resolved: SID5 and SID gave identical gold fractions on 30 of 30 development maps. The design moved to budget 60 before the seal. At budget 100 the gold ordering between shrinking and growing was also reversed from the thesis figures (SID higher on 1 of 30 development maps, G higher on 12 of 30). At budget 60 it matched (SID higher on 19 of 30, G higher on 4 of 30). The thesis does not report the budget relative to gold distance, so this is a difference in setup, not evidence against the thesis.

## Checks

- Independent validation (standard library, no import of the producer code) recomputed every reported number from results/eval/maps.jsonl: 22 of 22 checks passed, and 6 of 6 planted corruptions were rejected.
- A clean rerun in the locked environment (CPython 3.13.14) reproduced maps.jsonl, summary.json and progress.jsonl with identical sha256.

## Limits

- Synthetic maps from one generator with 5 barrier blobs and 3 gold clusters, not game maps and not the thesis maps.
- One budget (60), one multiplier (5) and one grid size (40 by 40).
- The budget was chosen after seeing development maps; evaluation seeds 10000 to 10105 were not used before the seal.
- The sealed run's receipt names bare python3, which resolves to CPython 3.14.6 on this machine, while the rerun used 3.13.14. Outputs matched byte for byte, but the interpreter of the sealed run was not verified.
- Pre-existing .pyc files could still have been read during the rerun.

## Unrun

- Other multipliers and budgets: not run.
- Novelty search of later work on influence-guided wall building: not done (quick depth).
- Comparison against the thesis maps: not possible, because no maps or code were released.
