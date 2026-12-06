# Cross-course use statement: one public dataset, two final projects

**Projects:** "Stress Atlas" (Information Visualization, Fall 2026) and the RNA-seq final project for BIOL-SHU 261 Genomics and Bioinformatics (Fall 2026)
**Dataset:** Narain et al. (2024), *Translational Psychiatry*, doi:10.1038/s41398-024-03100-w. Public data: GIN, doi:10.12751/g-node.jj57l9 (CC BY 4.0)
**Website:** https://doofen-bit.github.io/Crazy-Micky/ · **Code:** https://github.com/Doofen-bit/Crazy-Micky

## 1. Purpose

Both projects use the same public mouse RNA-seq dataset, with the approval of both instructors. This statement records what the two projects share and what each course's deliverables contain, so that no work is submitted for credit twice.

## 2. Teams and overlap

| Course | Team members |
|---|---|
| Information Visualization | Yixuan Du (yd2927), Jinyu Zheng (jz6539), Yi Yao (yy5075) |
| Genomics and Bioinformatics (BIOL-SHU 261) | Yixuan Du (yd2927), Jinyu Zheng (jz6539), ▢ *third member, name and NetID* |

Yixuan Du and Jinyu Zheng are in both teams. Yi Yao is in the Information Visualization team only.

## 3. Approval

- Information Visualization: Prof. Xianbin Gu, approved on ▢ *date*
- Genomics and Bioinformatics: ▢ *instructor*, approved on ▢ *date*

## 4. Shared inputs (produced once, credited in both projects)

- The public dataset and its citation.
- The raw-count audit and label decisions: 96 count files, three author-listed exclusions, and the documented A15_A and C01_E1 label corrections.
- The differential-expression pipeline: DESeq2 adapted from the Genomics classroom RNA-seq code, giving 8 models and 24 comparisons.
- Gene Ontology annotation (org.Mm.eg.db, GO.db) and the hypergeometric enrichment results.

Each project cites these as shared inputs. Neither project presents them as work done only for that course.

## 5. Course-specific deliverables

**Information Visualization (graded only in Information Visualization)**
- Audience and task definition for readers with no biology background.
- Visualization design: four linked views (overview grid with a 3D brain locator, sideways volcano plot, per-mouse time profile, gene–process node-link diagram), encodings, plain-language layer, guided story and closing takeaway.
- D3 implementation, linked interaction, accessibility, automated browser tests, and the static GitHub Pages deployment.
- InfoVis proposal, final report and the 7-minute website presentation.

**Genomics and Bioinformatics (graded only in Genomics)**
- Biological rationale and interpretation of the DEG and functional-annotation results.
- Advanced analysis plots chosen for the Genomics report.
- The downstream validation proposal (hypothesis, expected outcome, workflow).
- The 25–30-minute Genomics presentation, the written report, and the R Markdown workbench (.Rmd and .html). A copy of the workbench is kept in this repository only for reproducibility; the InfoVis project does not claim it as InfoVis work.

## 6. How we keep the work separate

- No report text, slide or figure is submitted unchanged to both courses. Each course's documents are written for that course's questions.
- If the Genomics presentation shows the website, we present it as a supporting tool built for Information Visualization, not as Genomics analysis.
- Individual contributions are described separately in each course's report.
- AI assistance (OpenAI Codex, Anthropic Claude) is disclosed in `AI_USAGE.md` and in both reports, as each course's AI policy requires.

## 7. Confirmation

We confirm that this statement is accurate.

| Name | Course(s) | Signature | Date |
|---|---|---|---|
| Yixuan Du | InfoVis, Genomics | | |
| Jinyu Zheng | InfoVis, Genomics | | |
| Yi Yao | InfoVis | | |
| ▢ | Genomics | | |
