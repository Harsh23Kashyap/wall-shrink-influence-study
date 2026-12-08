# Protocol: influence weight in shrinking wall building

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `prt seal`. Evaluation seeds 10000 to 10105 have not been run.

## Question

Does the printed influence-map weight limit how much nearby gold a shrinking wall encloses? The thesis (Chawan 2008, advisor Volper, pages 53 to 54) normalises influence so its size is mostly below one unit of wall cost.

## Hypothesis

Scaling the influence term by 5 (SID5) changes the enclosed nearby-gold fraction compared with thesis scale (SID), because a term that can exceed one unit of wall cost changes more removal choices. The development slice (30 maps) gave a mean difference of minus 0.010 (sd 0.157), so a tie is the expected outcome; the test is two-sided.

## Data

Seeded synthetic 40 by 40 grids from `src/walls.py` `make_map(seed)`: 5 barrier blobs of 15 to 40 random-walk cells at 4 to 14 cells from the start, 3 gold clusters of 4 to 8 cells at 8 to 16 cells from the start. Gold and barriers are impassable and never walled. No human data.

## Evaluation cohort

Seeds 10000 to 10105 (106 maps), fixed now. Maps with no gold within 18 cells of the start are excluded from gold endpoints (rule fixed now; the count is reported). Development slice used before the seal: seeds 0 to 29 (debugging) and 100 to 129 (baseline and power check); neither is in the cohort.

## Methods

Separate implementation of the thesis algorithms, segment budget 60, 4-connected movement:

- G: greedy growing, lowest f = c times u plus d, until the wall reaches 60 segments.
- S: shrinking from a box of half-width 15, highest f = c times (minus u) plus d, until the wall is at most 60.
- SI, SD, SID: shrinking with influence, with dynamic reference (bounding-box centre of the wall), and both.
- SID5: SID with the influence term multiplied by 5.
- GI: growing with the influence term added.

c is the grid diagonal (56.6). u is the net change in wall segments. Influence weights follow page 54.

## Control

SID at thesis scale, run on the same map, same budget, same start and same reference rule. It differs from SID5 only in the influence multiplier.

## Primary endpoint

Per-map paired difference in nearby-gold fraction (gold cells 4-adjacent to the interior divided by gold cells within 18 cells of the start), SID5 minus SID. Numerical target: classify as SID5 higher (95% interval lower bound at least plus 0.05), SID5 lower (upper bound at most minus 0.05), or tie (90% interval inside plus or minus 0.05).

## Analysis plan

- Independent unit: one map (one seed). No clustering; each seed produces an independent map.
- Precision floor: 95% interval half-width at most 0.03. Development sd 0.157 gives n = ceil((1.96 times 0.157 / 0.03) squared) = 106 maps, the smallest cohort that clears the floor at that sd.
- Discordant-pair floor: at least 10 maps where SID5 and SID differ; fewer is inconclusive (development slice: 7 of 30).
- Equivalence margin for a tie: plus or minus 0.05 on the 90% interval.
- Method: mean paired difference with a normal-approximation interval, `scripts/run_eval.py` `analyse`.
- Seeds: listed above; the algorithms have no other randomness.
- Inconclusive: half-width above 0.03, fewer than 10 discordant maps, or an interval that is neither a tie nor clears plus or minus 0.05.

## Secondary measures

- Mechanism check: paired difference in removal steps where the influence term changed the chosen node (SID5 minus SID). If it is not positive, the primary result cannot be credited to the weight.
- Paired gold-fraction differences SID minus G, SID minus S, SID minus SI, SI minus S, GI minus G; paired interior-area difference SID minus G; wall closure counts per variant (expected 106 of 106).

## Costs

About 3 minutes on one CPU core, under 1 MB of output. Run under `prt heavy`.

## Rerun tolerance

The algorithms are deterministic. A clean rerun must reproduce `results/eval/maps.jsonl` exactly (identical sha256); any difference is a failure to investigate.

## Failure handling

The runner exits without writing if the seal check fails or `results/eval/maps.jsonl` exists. A crash keeps the partial JSONL and progress file; a fix goes in `AMENDMENT-1.md` with a new run directory. Any open wall is reported and the map stays in the cohort.

## Validation scope

The result speaks to this implementation on these synthetic maps at budget 60. It does not reproduce the thesis maps or numbers and does not cover the GAMEON-NA 2008 paper text, which was not accessed. The budget was chosen on the development slice after budget 100 could not resolve the endpoint (identical gold fractions on 30 of 30 maps, 25 removal steps per run).

## Unrun

- The evaluation: `cd <workspace>/toolkit && python3 -m prt heavy -- python3 ./scripts/run_eval.py`
- Independent validation and clean rerun (later stages).
- Novelty search of later work on influence-guided wall building (quick depth).
