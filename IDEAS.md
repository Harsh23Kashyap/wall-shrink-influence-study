# Ideas

## Candidates

1. Multi-map ordering test: G versus SID on a seeded cohort, counting enclosed gold, the aggregate the thesis lacks.
2. Influence weight test: SID at 5 times the printed influence normalisation versus SID at thesis scale, paired per map. Mechanism: a larger term can outweigh one unit of wall cost, so it should change more removal choices and keep gold-adjacent cells inside.
3. Component ablation: S, SD, SI, SID, separating shrinking direction, dynamic reference and influence.
4. Influence-guided growing (GI): add the same term to the growing heuristic, to test whether influence without the shrinking direction encloses gold.

## Novelty check

Not searched (quick depth). The closest work met in the reading is the thesis itself, which names a better influence map as future work, and Grimani (2004), the source of the growing baseline (not read).

## Chosen hypothesis

Candidate 2, with candidates 1, 3 and 4 as secondary measures. Scaling the influence term by 5 (SID5) changes the enclosed nearby-gold fraction relative to thesis scale (SID) at a 60-segment budget. The mechanism check is the count of removal steps where the influence term changes the chosen node: it must be higher for SID5 than for SID, or a null result cannot be credited to the weight. Distinct outcomes: SID5 higher by 0.05 or more (term under-weighted); 90% interval inside plus or minus 0.05 (tie: weight is not the lever); SID5 lower by 0.05 or more (a stronger term pulls the wall inward past gold). The development slice (30 maps, mean difference minus 0.010, sd 0.157) points toward a tie; that slice is excluded from the evaluation cohort.
