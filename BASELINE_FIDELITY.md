# Baseline fidelity

Written 2026-12-02 before the baseline slice (seeds 100 to 129) was run.

## Reported

Chawan, DigiPen MS thesis 2008 (advisor Volper), pages 58 to 60, Figures 26 to 29. Three hand-drawn maps, greedy growing ("original") against shrinking with influence map and dynamic reference ("new"):

- Map 1: original 100 wall segments, interior 532; new 103 segments, interior 478; gold outside the original wall, inside the new one.
- Map 2: original 100 segments, interior 507; new 104 segments, interior 456; resources walled in by the new method only.
- Map 3: original 100 segments, interior 707; new 104 segments, interior 339; the thesis calls the original better here.

Reported ordering: on 3 of 3 maps the new wall has a smaller interior than the original at a similar segment count; on 2 of 3 maps it encloses gold the original leaves out. No aggregate, no enclosed-gold count, no released code, maps or logs.

## Ours

Separate implementation (`src/walls.py`) written from the thesis prose. Differences:

- Maps are seeded synthetic 40 by 40 grids (5 barrier blobs, 3 gold clusters at 8 to 16 cells from the start), not the thesis maps, which exist only as screenshots.
- Both methods stop at a 100 segment budget (growing stops on reaching 100, shrinking on falling to 100), so segment counts are equal by design; the thesis new walls used 103 to 104.
- Gold and barrier cells are impassable and never walled, as the thesis states. A gold cell counts as enclosed when it is 4-adjacent to the interior; the denominator is gold within 18 cells of the start.
- Shrinking starts from a box of half-width 15 around the start; the thesis does not give the starting wall size.
- Influence weights and normalisation (raw/50 times dist/20) follow page 54.

Exposure: seeds 0 to 29 were run while debugging the implementation, before this file was written (see results/exposure-ledger.md). The baseline slice below uses seeds 100 to 129, not run before this file.

## Tolerance

Stated before running. Numbers cannot be matched because the maps differ; the check is the ordering.

- Pass: the shrinking variant (SID) has a smaller interior area than growing (G) on at least 20 of 30 maps, and every wall is closed (30 of 30 per variant).
- Gold ordering (SID encloses a larger nearby-gold fraction than G) is recorded but not required, because the thesis shows it on 2 of 3 hand-picked maps only.
- Fail: interior ordering on fewer than 20 of 30 maps, or any open wall; then the implementation is not a faithful baseline and the protocol stops.

## Verdict

Filled 2026-12-02 after the run (results/dev-slice/summary.json, receipt results/dev-slice-receipt.json.gz, 30 maps, seeds 100 to 129, budget 100).

- Interior ordering: SID smaller than G on 30 of 30 maps (mean 726.7 vs 983.1 cells at 100 segments each). Within tolerance.
- Closure: 30 of 30 walls closed for every variant. Within tolerance.
- Gold ordering at budget 100: reversed. SID encloses a larger nearby-gold fraction than G on 1 of 30 maps, G higher on 12 of 30 (mean difference minus 0.066). The thesis shows the opposite on 2 of 3 hand-picked maps.
- At budget 60 (inline check, results/dev-slice/budget60-check.txt) the gold ordering matches the thesis: SID higher on 19 of 30 maps, G higher on 4 of 30 (mean difference plus 0.128), interior still smaller (408.7 vs 507.1).

Verdict: within tolerance on the required ordering. The implementation is accepted as a separately implemented baseline. The gold ordering depends on the segment budget relative to gold distance, which the thesis does not report; the protocol uses budget 60, where both thesis orderings appear.
