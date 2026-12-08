# Unslop review

Checklist: the signs list from unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screenshots looked at as images after the second QA run: desktop-home.png, tablet-text-200.png, phone-text-250.png (3 of 12).

## Signs found and fixed
- Copy and layout: the "Saved results loaded" status sat on top of the saved-example card and the heading at desktop and 200% text. Fix: the status is now a reserved line above the content, not positioned over it.
- Type: variant names in the tally sheet and the lead-ins in the paper half rendered at weight 700. Fix: weights limited to 400 and 500.

## Groups checked with no sign found
- Surfaces and color: one parchment surface and one raised sheet, hairline rules, no gradients, glows or blurred washes. Plum is used for enclosed gold, the SID5 row in the chart, the primary action and focus rings only.
- Type: sentence case labels, no wide tracking, tabular figures for seeds and fractions, no italic emphasis.
- Icons: none; the tally squares are data, one square per nearby gold cell.
- Spacing: steps on a 4px scale, one card padding.
- Copy: no greeting, no exclamation marks, every difference names what it is compared against.
- Components: one chart with one highlighted series and muted grid, no badges, no pills.
- Hero: question and finding on the left, one real saved map on the right, one action.
- Motion: one user-started step-through, no entrance animation, hidden under reduced motion.

## Rerun
QA after the fixes: 38 of 38 checks passed (qa/qa-report.json). Earlier reports are in qa/history.

## Not checked
- The phone 250% screenshot is 23925 pixels tall and was only readable at a reduced scale; QA's overflow and narrow-column checks passed on it, but line-level reading was not done.
