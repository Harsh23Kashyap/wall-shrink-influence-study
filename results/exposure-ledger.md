# Exposure ledger

| When | Seeds | What was seen | Why |
|---|---|---|---|
| 2026-12-02, before BASELINE_FIDELITY.md | 0 to 2 | all metrics for G, GI, S, SD, SI, SID | implementation debugging |
| 2026-12-02, before BASELINE_FIDELITY.md | 0 to 29 | mean area, segments, gold fraction per variant; paired gold differences SID minus G, SID minus SD, GI minus G | debugging and design (gold placement moved from 5 to 11 cells to 8 to 16 cells after seeds 0 to 2 showed every variant enclosing all gold) |
| 2026-12-02, after BASELINE_FIDELITY.md | 100 to 129 | baseline slice and discriminating-power check | development slice |
| 2026-12-02, after the baseline slice | 100 to 129 | inline run at budget 60: G, SID, SID5, SID20 area, gold fraction, paired gold differences (results/dev-slice/budget60-check.txt) | discriminating-power check failed at budget 100 (SID5 minus SID identical on 30 of 30 maps, only 25 removal steps per run), so the design moved to budget 60 before the seal |

Evaluation seeds (10000 upward, see PROTOCOL.md) have not been run.
