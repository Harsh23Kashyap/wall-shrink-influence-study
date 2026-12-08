# Gap

## Demonstrated

Chawan's 2008 DigiPen MS thesis (advisor Volper), the full version of the GAMEON-NA 2008 paper, shows on 3 hand-built grid maps that a shrinking wall guided by an influence map and a moving reference point encloses gold that greedy growing leaves out (2 of 3 maps), with a smaller interior (478 vs 532, 456 vs 507, 339 vs 707 cells) and 3 to 4 more segments. Assumptions: resources and barriers are impassable, a fixed set of influence weights (ring 1 barrier +2, gold -4; ring 2 barrier +1, gold -2) and one normalisation (raw/50 times dist/20). Evidence is screenshots; no counts of enclosed gold and no aggregate over maps.

## Reproducible here

Both algorithms are small grid searches. A separate implementation from the thesis prose runs on seeded synthetic 40 by 40 maps in about 1 second per map for all variants on a laptop CPU. The thesis maps are not released, so only the orderings can be compared, not the numbers.

## Weakness

1. Three maps, chosen by the authors, no aggregate statistic.
2. No ablation: the effect of the shrinking direction, the influence term and the dynamic reference is never separated.
3. The influence term is normalised so that its size is below 1 for most cells, while the wall-cost term moves in whole units, both multiplied by the same constant. On our development slice the thesis-scale influence term changes the chosen removal in 5.3 of 25 steps on average at budget 100, and multiplying the term by 5 left the enclosed-gold fraction unchanged on 30 of 30 maps. Whether a stronger weight helps is not tested in the thesis.
4. The thesis does not state the size of the starting wall for shrinking or how the segment budget relates to resource distance; our development slice shows the gold ordering flips between budget 100 and budget 60.

## Prior work

The greedy growing baseline is Grimani, "Wall Building for RTS Games", AI Game Programming Wisdom 2 (2004), named by the thesis; not read here. The thesis itself lists a better influence map as future work (pages 60 to 61). No later work testing the influence weight was searched (quick depth).

## Outcomes

- Useful: on a pre-registered cohort of seeded maps, scaling the influence term by 5 raises the enclosed nearby-gold fraction by at least 0.05 over thesis scale (shows the term is under-weighted), or the 90% interval sits inside plus or minus 0.05 (a tie: the thesis weight is not the bottleneck, and the gain comes from the shrinking direction).
- Failure: the 95% interval is wider than plus or minus 0.03 (cohort too small), or walls are not closed.
