# Gradescope submission: Stress Atlas (group submission)

**Team:** Yixuan Du (yd2927), Jinyu Zheng (jz6539), Yi Yao (yy5075)

**GitHub Pages URL (public, no sign-in):** https://doofen-bit.github.io/Crazy-Micky/

**Source code:** https://github.com/Doofen-bit/Crazy-Micky (branch `main`), also uploaded as `Stress_Atlas_Source_Code.zip`

## What is in the source code

- `site/`: the static website (`index.html`, `app.js`, `styles.css`, `methods.html`), D3.js 7.9.0 in `site/vendor/`, and the prepared data in `site/data/`.
- `scripts/`, `analysis/`: offline data preparation, DESeq2 analysis, GO evidence export, website export, validation and browser tests.
- `docs/`: proposal, final report, presentation script, cross-course statement, screenshots.
- `README.md`: how to run, reproduce and test. `AI_USAGE.md` and `DECISIONS.md` record AI assistance and design decisions.
- To stay under the upload size limit, the zip leaves out `results/contrasts/` and `results/qc/` (full DESeq2 tables and QC outputs, ~55 MB). The website does not need them; they are in the GitHub repository.

## Run locally

```powershell
python scripts/serve.py 8000
```

Then open http://localhost:8000. On Windows you can instead double-click `start_explorer.cmd`.

## Also attached

`docs/Cross_Course_Statement.pdf`: the same public dataset is used in BIOL-SHU 261 Genomics and Bioinformatics, with both instructors' approval. The statement lists shared inputs and the deliverables graded in each course.
