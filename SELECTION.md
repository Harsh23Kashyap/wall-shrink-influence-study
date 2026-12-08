# Paper selection

Speed-first rule (1 Dec): at most 2 candidates, take the first that passes the gate. Checked 2026-12-02.

## Candidate 1: Wall-Building in RTS Games (GAMEON-NA 2008)

- Authors: Abhishek Chawan and Dmitri Volper, DigiPen Institute of Technology, Redmond (programme listing: "Institute of Technology, Redmond, U.S.A."). Volper is second author; Chawan was his MS student.
- Venue: GAMEON-NA 2008, McGill University, Montreal, proceedings pages 48 onward (EUROSIS contents: https://www.eurosis.org/cms/files/proceedings/GAMEON-NA/GAMEONNA2008contents.pdf).
- Authorship verified on: the DigiPen faculty page (selected publication), the EUROSIS programme (https://www.eurosis.org/cms/?q=node%2F579).
- Open access: the proceedings paper is print-only (the final programme lists printed proceedings at CAD 45); no free copy found. The full-length version of the same work is public: Abhishek P. Chawan, "RTS AI Wall Building Research and Improvements", MS thesis, DigiPen, Spring 2008, thesis advisor and committee chair Dmitri E. Volper, 62 pages: https://www.digipen.edu/sites/default/files/public/docs/theses/abhishek-p-chawan-digipen-master-of-science-in-computer-science-thesis-rts-ai-wall-building-research-and-improvements.pdf (sha256 adc4592efdecb97a01d42dcbf45df3ab87778e807d1933d6bd2c69acd49507f5). The thesis is the reading source; whether the 2008 paper matches it in every detail is not verified.
- Text license: thesis marked "Copyright 2007, DigiPen Institute of Technology and DigiPen (USA) Corporation. All rights reserved." Cite and paraphrase only; copy no text or figures into public files.
- Code: none released. The thesis prints pseudocode for the greedy growing algorithm (pages 42 to 44), the shrinking variant and heuristics (pages 49 to 50, 55) and a C# style influence-map loop (page 54). No LICENSE exists, so that loop is not copied; the mechanism is reimplemented.
- Data: none released. The three evaluation maps exist only as figures (pages 58 to 60). No human subjects, so no ethics concern; the reproduction uses seeded synthetic grid maps generated locally.
- Feasibility gate:
  - Authorship: pass (co-author, DigiPen).
  - Access: pass through the public thesis; the proceedings version is not open.
  - Artifact: no released code; a pure Python reimplementation (standard library plus numpy from pip) of a grid greedy algorithm is small.
  - Data: synthetic maps are public by construction once generated with recorded seeds; the original three maps are approximated from figures only.
  - Compute fit: grid of about 40 by 40 cells; one run takes well under one second on a CPU, so hundreds of seeded maps plus a clean rerun fit inside 15 minutes each.
  - Scale: the effect (shrinking plus influence encloses more gold at a cost in interior area) is claimed on maps of this size, so no scale-down is needed.
  - Result: pass, with two stated limits: the code is a separate implementation, and the reported numbers (3 maps, wall segments 100 vs 103 to 104, inner area 532/478, 507/456, 707/339) come from hand-picked maps that cannot be reloaded.
- Substance scores: scientific value 10/30 (heuristic comparison on 3 maps, no aggregate statistics); centrality 22/25 (his only selected publication on the official page, and it sits in his AI and algorithms teaching); headroom 16/20 (no multi-map evaluation, no measure of enclosed resources, the third map shows the method losing); scale invariance 13/15; application and fit 7/10. Total 68/100.

## Candidate 2: GameMosix: Game-Theoretic Middleware for CPU Sharing in Untrusted P2P Environment (PDCS 2004)

- Authors: Dmitri E. Volper, Jae C. Oh, Mina Jung; ISCA 17th International Conference on Parallel and Distributed Computing Systems, 2004, pages 448 to 454 (https://researchr.org/publication/VolperOJ04).
- Affiliation: Syracuse University (before the 2006 DigiPen start), so not tied to his current institution.
- Not examined further: candidate 1 passed first, as the speed-first rule requires. Noted here only as the runner-up from his record.

## Chosen paper

Chosen paper: Chawan and Volper, "Wall-Building in RTS Games", GAMEON-NA 2008, read through the public DigiPen MS thesis by Chawan (advisor Volper). It is the first candidate that passes the gate, it is the publication his own page lists, and its primary experiment (greedy growing wall versus shrinking wall with influence map on grid maps) runs in seconds on a CPU. The reproduction stage must label the implementation as a separate implementation and must not present synthetic-map numbers as the thesis numbers.
