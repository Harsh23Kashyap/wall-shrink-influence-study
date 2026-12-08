# UI spec: wall building with an influence weight

## Audience and job
A games AI researcher, or the thesis advisor, who wants to know in one screen what the wall-building thesis claimed, what a separate implementation found when the influence term was scaled by 5, and then check single maps for themselves. The job: read the question and the tie, open one saved map, compare two wall variants on its gold, and export a case card a checker accepts.

## Visual direction
The research object is a wall drawn around a base on a tile grid, judged by which gold cells end up inside. The page reads as a siege engineer's plan sheet: warm parchment, dark iron-gall ink, hairline grid rules, and one plum ink used only where a wall encloses gold. Nothing glows, nothing is gradient. The tally squares are the one picture; everything else is type and rules.

## Type pairing
- Headings: Baskerville (system stack: Baskerville, "Libre Baskerville", Georgia, serif), weight 400 to 500.
- Text and controls: Gill Sans (system stack: "Gill Sans", "Gill Sans MT", Seravek, "Trebuchet MS", sans-serif).
- Seeds and figures: Menlo (ui-monospace, Menlo, monospace), tabular figures.

## Palette and contrast
Light: parchment #f4efe4, raised sheet #ebe4d6, ink #241c18 (14.6:1), muted ink #5e5249 (6.59:1), plum accent #771188 (8.25:1), rule #8a7f74 (3.41:1, lines only). Dark: #1d1820 page, #28222b sheet, paper text #ece4d8 (13.84:1), muted #b5a99c (7.58:1), plum light #d9a3e3 (8.56:1). All pairs in palette.json.

## Spacing
4px base scale: 4, 8, 12, 16, 24, 32, 48. Cards share one padding (16). Groups sit 8 apart inside, 32 between sections.

## Layout archetype
Siege plan split. First screen: question, the thesis result and our tie on the left; on the right one saved map's gold tally for SID and SID5 with one action (open the map bench). Then the paper half beside our half, each under a heading that names its setting. Then the map bench (one application view): seed list with a filter, seven-variant tally sheet, compare picker, step-through and export. Then one interval chart of paired gold differences with the tie band. Then closed disclosures.

## Signature visualisation
Gold tally rows: one square per nearby gold cell, filled in plum when the wall encloses it, hollow when it is left outside. It shows the endpoint (enclosed nearby gold over nearby gold) directly, map by map.

## Control states
Buttons and selects: 44px minimum, 2px plum focus ring with 2px offset, hover is a surface step, pressed is the accent filled, disabled is muted ink on the sheet. Selected seed carries aria-current and a left plum rule.

## Motion
One step-through of the 21 discordant maps, user-started, finite, pausable, stops when the tab is hidden. Under reduced motion the play button is hidden and Previous and Next remain. No entrance animations.

## Copy tone
Plain lab notebook: what was run, on how many maps, with what interval. Variant codes (G, GI, S, SD, SI, SID, SID5) are always next to their plain name once per section.

## References and the decision each informed
1. The thesis figures of walls over hand-drawn maps: the tally keeps the reader's eye on gold inside versus outside, as the figures do.
2. Survey and siege plan sheets: parchment ground, ink rules, one coloured ink.
3. Unslop signs list (Damir Sokolovsky, CC BY 4.0): no gradients, no uppercase tracked labels, one accent used for one meaning.
4. Forest-plot style interval charts: one chart, intervals against a zero line and a shaded tie band.
