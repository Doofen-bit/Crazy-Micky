"""DRAFT of the Genomics & Bioinformatics (BIOL-SHU 261) written report, in the group's voice, as a Word file.

GB AI policy: submitted work must not be copied and pasted from an LLM. This file produces a DRAFT the team rewrites
in its own words; every section carries a Word comment saying so. Numbers are read from results/ at build time.
Output: docs/gb/GB_Written_Report_DRAFT.docx (+ a PDF preview).
"""
from pathlib import Path
import json, re, subprocess
import numpy as np
import pandas as pd
from PIL import Image
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Cm, RGBColor

ROOT = Path(__file__).resolve().parents[1]; D = ROOT / 'docs/gb'; F = D / 'figures'; RES = ROOT / 'results'

# ---------- numbers ----------
ov = pd.read_csv(RES / 'overview.csv'); ov['n'] = ov.up + ov.down
g = lambda rid: ov.loc[ov.id == rid].iloc[0]
S16, H16 = g('SCN_zt16_resilient_vs_control'), g('Hb_zt16_resilient_vs_control')
SCN_O = [int(g(f'SCN_zt{z}_resilient_vs_control').n) for z in (4, 10, 22)]
HB_O = [int(g(f'Hb_zt{z}_resilient_vs_control').n) for z in (4, 10, 22)]
SUS = ov[ov.contrast == 'susceptible_vs_control']; SUS_TOT, SUS_MAX = int(SUS.n.sum()), int(SUS.n.max())
RVS_H16 = g('Hb_zt16_resilient_vs_susceptible')
NUM = json.loads((RES / 'gb/gb_numbers.json').read_text()); TC, OVL, KC = NUM['timecourse_mean_abs_lfc'], NUM['overlap'], NUM['kcnk2']
gs = pd.read_csv(RES / 'gb/go_enrichGO_SCN_zt16_resilient_vs_control.csv'); gh = pd.read_csv(RES / 'gb/go_enrichGO_Hb_zt16_resilient_vs_control.csv')
t0 = gs.iloc[0]; k, n = map(int, t0.GeneRatio.split('/')); K, N = map(int, t0.BgRatio.split('/')); EXP = n * K / N
rc = pd.read_csv(RES / 'contrasts/SCN_zt16_resilient_vs_control.csv'); sc = pd.read_csv(RES / 'contrasts/SCN_zt16_susceptible_vs_control.csv')
MP_UP = int((rc[rc.symbol.isin(t0.geneID.split('/'))].log2FoldChange > 0).sum())
m = rc.merge(sc, on='ensembl_id', suffixes=('_R', '_S'))
sR = (m.padj_R < .05) & (m.log2FoldChange_R.abs() > .5); sS = (m.padj_S < .05) & (m.log2FoldChange_S.abs() > .5)
ro = m[sR & ~sS]; SAME = (np.sign(ro.log2FoldChange_R) == np.sign(ro.log2FoldChange_S)).mean() * 100
RATIO = (ro.log2FoldChange_S.abs() / ro.log2FoldChange_R.abs()).median(); RCORR = np.corrcoef(ro.log2FoldChange_R, ro.log2FoldChange_S)[0, 1]
hb = pd.read_csv(RES / 'contrasts/Hb_zt16_resilient_vs_control.csv'); hs = hb[(hb.padj < .05) & (hb.log2FoldChange.abs() > .5)]
RIBO = hs[hs.symbol.fillna('').str.match(r'^Rp[ls]\d')]
lib = pd.read_csv(ROOT / 'analysis/input/samples.csv'); lib = lib[lib.inclusion.astype(str).str.lower() == 'true']
LMIN, LMED, LMAX = lib.library_counts.min() / 1e6, lib.library_counts.median() / 1e6, lib.library_counts.max() / 1e6
ovj = json.loads((ROOT / 'site/data/overview.json').read_text())
def rob(key, reg):
    rows = [d for d in ovj if d['contrast'] == 'resilient_vs_control' and d['region'] == reg]
    c = lambda d: d['thresholds'][key]['up'] + d['thresholds'][key]['down']
    return sum(c(d) for d in rows if d['zt'] == 16), sum(c(d) for d in rows if d['zt'] != 16)
PCA = {'SCN': (37, 14), 'Hb': (33, 27)}  # percent variance on PC1/PC2, from fig02_pca.png (GB_Final_Figures.Rmd)

# ---------- composite figures ----------
def stack(paths, out, gap=30):
    ims = [Image.open(p).convert('RGB') for p in paths]; h = min(i.height for i in ims)
    ims = [i.resize((int(i.width * h / i.height), h)) for i in ims]
    c = Image.new('RGB', (sum(i.width for i in ims) + gap * (len(ims) - 1), h), 'white'); x = 0
    for i in ims: c.paste(i, (x, 0)); x += i.width + gap
    c.save(out); return out
VOL = stack([F / 'fig05_volcano_SCN16.png', F / 'fig06_volcano_Hb16.png'], F / 'report_volcanoes.png')
GO = stack([F / 'fig08_go_SCN16.png', F / 'fig09_go_Hb16.png'], F / 'report_go.png')
ADV = stack([F / 'fig11_res_vs_sus.png', F / 'fig12_overlap.png'], F / 'report_adv.png')
QC = stack([F / 'fig01b_library_sizes.png', F / 'fig02_pca.png'], F / 'report_qc.png')
HM = stack([F / 'fig07_heatmap_SCN16.png', F / 'fig10_timecourse_lfc.png'], F / 'report_heatmaps.png')

# ---------- document helpers ----------
doc = Document(); sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7); sec.left_margin = sec.right_margin = Cm(2.0); sec.top_margin = Cm(1.8); sec.bottom_margin = Cm(1.8)
st = doc.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(11); st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Calibri')
st.paragraph_format.space_after = Pt(5); st.paragraph_format.line_spacing = 1.1
for name, size, color in [('Title', 19, '142C40'), ('Heading 1', 14, '103F59'), ('Heading 2', 12, '007F79')]:
    s = doc.styles[name]; s.font.name = 'Calibri'; s.font.size = Pt(size); s.font.color.rgb = RGBColor.from_string(color); s.font.bold = True
    s.paragraph_format.space_before = Pt(10 if name != 'Title' else 0); s.paragraph_format.space_after = Pt(4)
hdr = sec.header.paragraphs[0]; r = hdr.add_run('DRAFT · rewrite in your own words before submitting (GB AI policy) · delete this header when done')
r.font.size = Pt(8.5); r.font.bold = True; r.font.color.rgb = RGBColor.from_string('C25532')
ftr = sec.footer.paragraphs[0]; ftr.text = 'BIOL-SHU 261 Genomics and Bioinformatics · Final project written report · Du, Zheng, Xu'; ftr.runs[0].font.size = Pt(8)
FIGN = [0]

def runs(par, text, size=None, color=None):
    out = []
    for k2, part in enumerate(re.split(r'\*\*', text)):
        if not part: continue
        for j, sub in enumerate(re.split(r'(?<!\*)\*(?!\*)', part)):
            if not sub: continue
            r = par.add_run(sub); r.bold = k2 % 2 == 1; r.italic = j % 2 == 1; out.append(r)
            if size: r.font.size = Pt(size)
            if color: r.font.color.rgb = RGBColor.from_string(color)
    return out

def P(text, size=None, color=None, style=None, after=None):
    p = doc.add_paragraph(style=style); runs(p, text, size, color)
    if after is not None: p.paragraph_format.space_after = Pt(after)
    return p

def B(text): return P(text, style='List Bullet', after=2)

def H(text, level=1, note=None):
    h = doc.add_heading(text, level)
    if note: doc.add_comment(h.runs, text=note, author='Draft note', initials='DN')

def T(rows, widths, size=9.5):
    t = doc.add_table(rows=len(rows), cols=len(rows[0])); t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for ri, row in enumerate(rows):
        trPr = t.rows[ri]._tr.get_or_add_trPr(); trPr.append(OxmlElement('w:cantSplit'))
        for ci, v in enumerate(row):
            cell = t.cell(ri, ci); cell.width = Cm(widths[ci]); cell.text = ''; p = cell.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
            runs(p, f'**{v}**' if ri == 0 else v, size)
            if ri == 0:
                tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:fill'), 'E7F0F3'); tcPr.append(sh)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)

def FIG(path, width_cm, caption):
    FIGN[0] += 1
    doc.add_picture(str(path), width=Cm(width_cm)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER; doc.paragraphs[-1].paragraph_format.keep_with_next = True
    c = P(f'**Figure {FIGN[0]}.** ' + caption, 9.5, '444444', after=8)
    return FIGN[0]

REWRITE = 'Draft text. Rewrite this section in your own words, check every number against the figures and the code workbench, and make sure each of us can explain it in Q&A (GB AI policy).'

# ---------- title ----------
t = doc.add_paragraph(style='Title'); t.add_run('Night-time gene expression changes associated with resilience to chronic social stress: a re-analysis of mouse SCN and habenula RNA-seq')
P('**Yixuan Du, Jinyu Zheng, Yiwen Xu** · BIOL-SHU 261 Genomics and Bioinformatics, Fall 2026 · Final project written report', 10, after=2)
P('Code workbench: GB_Final_Figures.Rmd/.html and Stress_RNAseq_Workbench.Rmd/.html (submitted with this report).', 10, '536B7C', after=10)

H('Abstract', 1, REWRITE)
P(f'Chronic stress is a major risk factor for depression, yet many stressed individuals stay resilient. We re-analysed a public bulk RNA-seq dataset (Narain et al., 2024) in which mice underwent 15 days of chronic social defeat, were classified as resilient or susceptible, and were sampled with stress-naive controls at four times of day in two brain regions, the suprachiasmatic nucleus (SCN, the master circadian clock) and the habenula (Hb). Using the in-class DESeq2 pipeline adapted to three groups and eight region × time strata (24 comparisons), we found that differential expression was concentrated at ZT16, early in the dark active phase, and almost entirely in resilient mice: {int(S16.n)} DEGs in the SCN and {int(H16.n)} in the Hb versus controls, against at most {SUS_MAX} DEGs in any susceptible comparison. Resilient-specific DEGs were not a separate programme: {SAME:.0f}% changed in the same direction in susceptible mice at about one third of the size. SCN DEGs were enriched for regulation of membrane potential and synaptic signalling; Hb DEGs for (down-regulated) ribosomal and synaptic translation genes. The top SCN gene, Kcnk2 (TREK-1), motivates our validation proposal: testing whether night-time TREK-1 in the SCN causes or compensates for resilience.')

# ---------- 1 Introduction ----------
H('1. Introduction', 1, REWRITE)
H('1.1 Background', 2)
P('Depression is one of the leading causes of disability worldwide, and chronic stress is among its strongest risk factors. Stress does not affect everyone equally: many people exposed to severe adversity never develop depression. This capacity, called **resilience**, is increasingly understood as an active biological process rather than simply the absence of damage (Russo et al., 2012). In mice, the **chronic social defeat stress (CSDS)** paradigm models this variation: after repeated defeat by a larger aggressive mouse, a subset of animals avoids social contact (*susceptible*), while others continue to approach an unfamiliar mouse (*resilient*) (Krishnan et al., 2007; Golden et al., 2011).')
P('Disrupted sleep and daily rhythms are core features of depression, and many brain transcripts oscillate over the day, so the time at which tissue is collected can change which differences are detected. Two brain regions link these themes. The **SCN** of the hypothalamus, just above the optic chiasm, is the master circadian pacemaker that synchronises rhythms across the body (Welsh et al., 2010). The **habenula** encodes negative outcomes and aversive experiences, and habenular hyperactivity has been linked to depression-like states (Hikosaka, 2010; Li et al., 2011).')
H('1.2 Dataset selection and rationale', 2)
P('We chose the dataset of Narain et al. (2024), *Translational Psychiatry*, because it combines CSDS with an unusually complete design: three groups (control, resilient, susceptible), two regions (SCN, Hb) and four sampling times (ZT4 and ZT10 in the light/rest phase; ZT16 and ZT22 in the dark/active phase), with raw gene counts publicly available (GIN, doi:10.12751/g-node.jj57l9, CC BY 4.0). Most stress transcriptomic studies sample once; this design lets us ask *when* stress-related differences appear. It also suits the in-class pipeline, which starts from a count matrix. The authors reported night-time-specific expression changes associated with resilience; we wanted to test whether that conclusion holds in an independent re-analysis with the methods we learned.')
H('1.3 Research question', 2)
P('**Which genes differ between resilient, susceptible and stress-naive mice, in which brain region and at which time of day, and is the resilient signature a weaker or stronger version of the susceptible one, or something distinct?**')

# ---------- 2 Methods ----------
H('2. Methods', 1, REWRITE + ' Methods should match exactly what the workbench code does.')
H('2.1 Data and label audit', 2)
P(f'We downloaded 96 raw gene-count files (46,603 Ensembl genes each). Before analysis we audited sample labels: (i) we removed the three samples the authors list for exclusion (L1R-E05_5, S1R-E05_5, L2S-E05_1); (ii) the authors\' correction sheet moves control animal C01_E1 to ZT4, which the raw files already reflect, so we did not apply it twice; (iii) for animal A15_A the two brain regions were swapped. We verified the swap by content: each author-normalised column reconstructs the opposite raw file across 35,364 genes with a maximum relative error below 5 × 10⁻¹⁵, and we swapped the labels once without editing the raw files. The final dataset has **93 samples from 47 mice**, with 3–5 mice per group (Figure 1). The two regions of one mouse are paired; different times use different mice.')
H('2.2 Differential expression (in-class pipeline)', 2)
P('We followed the in-class RNA-seq notebook (gb_RNAseq_student.Rmd), with adaptations listed in Table 1. Within each region × time stratum, genes were kept if any group had a median raw count ≥ 10. DESeq2 median-of-ratios size factors were estimated once per region and applied to all four strata of that region, so expression profiles are comparable across time. For each of the eight strata we fitted `~ phenotype` with three groups and extracted three explicit contrasts (resilient vs control, susceptible vs control, resilient vs susceptible): 24 comparisons. We used Wald tests with Benjamini–Hochberg (BH) adjustment, DESeq2 independent filtering (α = 0.05), and unshrunken log2 fold changes. A gene was called a **DEG** when adjusted p < 0.05 and |log2FC| > 0.5 (≈ 1.4-fold). Missing adjusted p-values were kept as missing.')
T([['Step', 'In class (Arabidopsis)', 'This project (mouse)'],
   ['Input', 'BAM files → count matrix', 'Authors\' raw count matrix (allowed by the assignment)'],
   ['Groups / strata', '2 groups, 1 stratum', '3 groups, 8 strata (2 regions × 4 times)'],
   ['DEG cutoff', 'adj. p < 0.1, |log2FC| > 1', 'adj. p < 0.05, |log2FC| > 0.5 (stricter p; smaller effects expected in brain with n = 3–5)'],
   ['Annotation', 'org.At.tair.db', 'org.Mm.eg.db (Ensembl IDs)']], [3.2, 5.6, 8.2])
P('*Table 1. Adaptations of the in-class pipeline.*', 9.5, '444444')
H('2.3 Quality control, visualisation and functional annotation', 2)
P('As in class, we inspected sequencing depth, variance-stabilised PCA (`vst` + `plotPCA`, per region), DESeq2 dispersion estimates (`plotDispEsts`), volcano plots (EnhancedVolcano) and DEG heatmaps (pheatmap, row z-scores of VST values). GO Biological Process over-representation used `clusterProfiler::enrichGO` with org.Mm.eg.db (BH adjustment, p < 0.05, q < 0.2, gene sets of 10–500 genes); the background universe was all genes with a tested adjusted p-value in that comparison.')
H('2.4 Advanced analyses', 2)
P('Using only standard tools (dplyr/ggplot logic, pheatmap): (a) for SCN ZT16 DEGs, a heatmap of their resilient-vs-control log2FC at all four times to test night specificity; (b) a gene-wise comparison of log2FC in resilient vs susceptible mice; (c) the overlap of ZT16 DEGs between regions; (d) per-mouse expression of the top candidate across time; and (e) DEG counts under four alternative cutoffs to test robustness.')
P('Software: R 4.6.1, DESeq2 1.52.0, clusterProfiler 4.20.3, EnhancedVolcano 1.30.0, pheatmap 1.0.13, org.Mm.eg.db 3.23.0, GO.db 3.23.1, ggplot2 4.0.3. All figures are reproduced by the submitted workbench.', 10, '444444')

# ---------- 3 Results ----------
H('3. Results', 1, REWRITE)
H('3.1 Design and quality control', 2)
FIG(F / 'fig01_design.png', 15.5, 'Mice per group after the authors\' three exclusions (93 samples, 47 mice). ZT = hours after lights on; ZT4/ZT10 light (rest) phase, ZT16/ZT22 dark (active) phase.')
P(f'All 93 libraries were usable, with {LMIN:.0f}–{LMAX:.0f} million counted reads (median {LMED:.0f} M; Figure 2, left); depth varied less than two-fold and was not associated with group. PCA of VST counts showed no outlier samples (Figure 2, right; SCN PC1 {PCA["SCN"][0]}%, PC2 {PCA["SCN"][1]}%; Hb PC1 {PCA["Hb"][0]}%, PC2 {PCA["Hb"][1]}%), and samples did not separate by phenotype or time on the first two components. This is typical of bulk brain tissue, in which inter-individual variation exceeds subtle group effects, and indicated that group differences had to be tested gene by gene. Dispersion estimates followed the expected decreasing trend with mean expression in all eight strata (results/qc, produced by run_analysis.R).')
FIG(QC, 16.5, 'Quality control. Left: counted reads per sample. Right: PCA of variance-stabilised counts (500 most variable genes), per region; colour = phenotype, shape = time.')
H('3.2 Differential expression is concentrated at ZT16 and in resilient mice', 2)
P(f'Across the 24 comparisons, DEGs were almost confined to ZT16 (Figure 3). Resilient vs control gave **{int(S16.n)} DEGs in the SCN at ZT16** ({int(S16.up)} up, {int(S16.down)} down) but only {SCN_O[0]}, {SCN_O[1]} and {SCN_O[2]} at ZT4, ZT10 and ZT22; the Hb showed the same peak (**{int(H16.n)}** at ZT16; {HB_O[0]}, {HB_O[1]}, {HB_O[2]} at other times). In contrast, susceptible mice barely differed from controls ({SUS_TOT} DEGs across all eight strata; at most {SUS_MAX} in any one). Resilient vs susceptible differed mainly in the Hb at ZT16 ({int(RVS_H16.n)} DEGs).')
FIG(F / 'fig04_deg_counts.png', 16.0, 'DEGs per comparison (adjusted p < 0.05, |log2FC| > 0.5). Bars above zero are up-regulated and below zero down-regulated in the first named group; numbers are totals.')
(s1, s1o), (h1, h1o) = rob('0.05:1', 'SCN'), rob('0.05:1', 'Hb'); (s0, s0o), (h0, h0o) = rob('0.1:0', 'SCN'), rob('0.1:0', 'Hb'); (s2, s2o), (h2, h2o) = rob('0.01:0.5', 'SCN'), rob('0.01:0.5', 'Hb')
P(f'Because cutoffs are a choice, we recounted DEGs under alternative thresholds (Table 2). The SCN night-time peak was robust (≥ 99% of DEGs at ZT16 under every cutoff). The Hb peak was weaker at a two-fold cutoff, indicating that habenular changes are real but small in size.')
T([['Cutoff (resilient vs control)', 'SCN: ZT16 / other times', 'Hb: ZT16 / other times'],
   ['adj. p < 0.1, no fold cutoff', f'{s0} / {s0o}', f'{h0} / {h0o}'],
   ['adj. p < 0.05, |log2FC| > 0.5 (ours)', f'{int(S16.n)} / {sum(SCN_O)}', f'{int(H16.n)} / {sum(HB_O)}'],
   ['adj. p < 0.05, |log2FC| > 1', f'{s1} / {s1o}', f'{h1} / {h1o}'],
   ['adj. p < 0.01, |log2FC| > 0.5', f'{s2} / {s2o}', f'{h2} / {h2o}']], [6.6, 5.2, 5.2])
P('*Table 2. Sensitivity of the ZT16 peak to the DEG cutoff.*', 9.5, '444444')
H('3.3 Top genes and consistency across individual mice', 2)
P(f'Volcano plots (Figure 4) show more up- than down-regulated genes in the SCN at ZT16, with top hits including **Kcnk2** (TREK-1 potassium channel; log2FC {KC["log2FoldChange"]:.2f}, adjusted p {KC["padj"]:.1e}), Lynx1 (a modulator of nicotinic acetylcholine receptors) and Chrm5 (muscarinic receptor M5). Hb changes were smaller and more balanced ({int(H16.up)} up, {int(H16.down)} down), with different top genes. A heatmap of the top 40 SCN ZT16 DEGs (Figure 6, left) shows that the difference is consistent across individual resilient mice rather than driven by one animal; susceptible mice often appear intermediate.')
FIG(VOL, 16.5, 'EnhancedVolcano plots for resilient vs control at ZT16 in the SCN (left) and habenula (right). Red points pass both cutoffs; the 12 most significant genes are labelled.')
H('3.4 Functional annotation', 2)
P(f'In the SCN at ZT16, **{len(gs)} GO Biological Process terms** were enriched (Figure 5, left). The top term, *{t0.Description}*, contained {k} of {n} annotated DEGs where {EXP:.0f} would be expected by chance (adjusted p = {t0["p.adjust"]:.1e}); {MP_UP} of these {k} genes were up-regulated in resilient mice. Related top terms (postsynaptic membrane potential, ion transport, postsynaptic signal transduction) point to **neuronal excitability and synaptic signalling**, including several potassium channels (Kcnk2, Kcnk3, Kcnq3, Kcnq5) and neurotransmitter receptors (Gabra1, Grm5, Grin2c). In the Hb, {len(gh)} terms were enriched, led by *translation at the synapse* and *cytoplasmic translation* (Figure 5, right), driven by {len(RIBO)} ribosomal protein genes that were **all down-regulated** in resilient mice.')
FIG(GO, 16.5, 'GO Biological Process enrichment (enrichGO dotplots) of ZT16 resilient-vs-control DEGs in the SCN (left) and habenula (right). Dot size = number of DEGs; colour = adjusted p.')
H('3.5 Advanced analyses', 2)
P(f'**Night specificity.** For the {int(S16.n)} SCN ZT16 DEGs, the mean absolute log2FC (resilient vs control) was {TC["ZT16"]:.2f} at ZT16 but only {TC["ZT4"]:.2f}, {TC["ZT10"]:.2f} and {TC["ZT22"]:.2f} at ZT4, ZT10 and ZT22 (Figure 6, right). The same genes were therefore changed mainly at early night, not merely detected with more power at ZT16.')
FIG(HM, 15.5, 'Left: top 40 SCN ZT16 DEGs (row z-scores; mice ordered control → resilient → susceptible). Right: log2FC (resilient vs control) of all SCN ZT16 DEGs at each time; grey = not tested.')
P(f'**Resilient vs susceptible.** Counting DEGs alone, {NUM["rvs"]["resilient only"]} SCN ZT16 genes were DEGs only in resilient mice, {NUM["rvs"]["DEG in both"]} in both and {NUM["rvs"]["susceptible only"]} only in susceptible mice. However, comparing fold changes gene by gene (Figure 7, left), {SAME:.0f}% of the resilient-only genes changed in the **same direction** in susceptible mice (r = {RCORR:.2f}), at a median of {RATIO:.0%} of the resilient effect size, too small to pass the cutoffs. **Regional overlap.** Only {OVL["shared"]} genes were ZT16 DEGs in both regions ({OVL["SCN_only"]} SCN-only, {OVL["Hb_only"]} Hb-only; Figure 7, right), consistent with region-specific responses.')
FIG(ADV, 16.5, 'Left: log2FC vs control in resilient (x) and susceptible (y) mice for all SCN ZT16 genes; colour = DEG status. Right: overlap of ZT16 resilient-vs-control DEGs between SCN and Hb.')
P(f'**Candidate gene.** Per-mouse Kcnk2 expression (Figure 8) shows resilient mice rising at ZT16 in the SCN while controls dip, with no comparable pattern in the Hb.')
FIG(F / 'fig13_kcnk2.png', 14.5, 'Kcnk2 (TREK-1) normalised counts for every mouse across the day; lines = group means.')

# ---------- 4 Interpretation ----------
H('4. Interpretation', 1, REWRITE)
P('**Timing matters.** Stress-associated transcriptional differences were concentrated at ZT16, early in the active phase, and largely absent during the rest phase. Studies that sample at a single (usually light-phase) time could miss them. This agrees with the central claim of Narain et al. (2024) in an independent re-analysis with our own settings.')
P('**Resilience is a stronger response, not merely an absence of change.** Resilient mice showed far more DEGs than susceptible mice. Our gene-wise comparison refines a naive "resilient-specific programme" reading: both defeated groups shift the same genes in the same direction at night, but the shift is about three times larger in resilient mice. This is consistent with the view that resilience involves active adaptations beyond those seen in susceptible animals (Krishnan et al., 2007; Russo et al., 2012), and it suggests the magnitude of a shared night-time response may distinguish outcomes.')
P('**Region-specific themes.** In the SCN, enrichment for membrane-potential regulation, ion channels and receptors suggests that resilient mice alter the excitability of clock neurons at night. In the Hb, the dominant signal was reduced ribosomal and synaptic translation genes. We interpret this cautiously: ribosomal protein transcripts can reflect technical factors (RNA quality, tissue composition), and the Hb signal weakened at stricter fold-change cutoffs.')
P('**Limitations.** Groups are small (3–5 mice), only males were studied, bulk tissue mixes cell types, and each time point was modelled separately; significance at one time but not another is not a formal time × phenotype interaction test. Our cutoffs and filtering differ from the original study, so DEG numbers are not directly comparable, although the main pattern agrees.')

# ---------- 5 Downstream validation proposal ----------
H('5. Downstream validation proposal', 1, REWRITE)
P(f'**Why Kcnk2.** Kcnk2 was the most significant SCN ZT16 DEG (≈ {2 ** KC["log2FoldChange"]:.1f}-fold higher in resilient mice), belongs to the top enriched GO term, and encodes TREK-1, a background two-pore-domain K⁺ channel that hyperpolarises neurons and lowers excitability. TREK-1 is already implicated in depression: TREK-1 knockout mice show a depression-resistant phenotype (Heurteaux et al., 2006), and the TREK-1 blocking peptide spadin has antidepressant-like effects (Mazella et al., 2010). This creates a puzzle: globally *less* TREK-1 is antidepressant, yet we observe *more* Kcnk2 in the resilient SCN, specifically at night.')
P('**Hypothesis.** In resilient mice, increased TREK-1 in SCN neurons at night dampens clock-neuron excitability, stabilising daily rhythms under stress and thereby supporting resilience.')
P('**Predictions and expected outcomes.** (1) Kcnk2 mRNA and TREK-1 protein are higher in SCN neurons of resilient mice at ZT16 but not at ZT4. (2) Resilient SCN neurons are less excitable at night (more negative resting potential, lower firing rate). (3) Blocking SCN TREK-1 at night makes defeated mice more likely to become susceptible. If instead blockade increases resilience, the SCN increase would be compensatory rather than causal; either result is informative.')
T([['Step', 'Approach', 'Readout and logic'],
   ['1. Confirm', 'New CSDS cohort; social interaction test; collect SCN at ZT4 and ZT16 from resilient, susceptible and control mice', 'RT-qPCR for Kcnk2; RNAscope to localise it to SCN cell types; Western blot for TREK-1. Confirms the RNA-seq result in independent animals and at protein level.'],
   ['2. Function', 'Acute SCN slices prepared at night (ZT16)', 'Patch-clamp: resting membrane potential and firing rate by group. Tests whether higher TREK-1 means quieter neurons.'],
   ['3. Cause', 'Local SCN delivery of spadin (or Kcnk2 shRNA) during defeat, at night (ZT16) vs day (ZT4); vehicle controls', 'Social interaction ratio. Night-time but not day-time blockade should reduce resilience if the hypothesis is right.']], [2.4, 6.4, 8.2])
P('*Table 3. Workflow of the proposed validation. Follow-up: include females, and test circadian behaviour (wheel-running) as a link between SCN excitability and resilience.*', 9.5, '444444')

# ---------- 6 Conclusion ----------
H('6. Conclusion', 1, REWRITE)
P(f'Re-analysing a public CSDS dataset with the in-class pipeline, we found that stress-associated gene expression differences in the SCN and habenula are concentrated at early night (ZT16) and belong mainly to resilient mice, whose changes resemble a stronger version of those in susceptible mice. In the SCN these changes point to neuronal excitability, with Kcnk2/TREK-1 as a testable candidate. When tissue is sampled matters as much as where.')

# ---------- References ----------
H('References', 1)
refs = ['Ashburner M, et al. (2000) Gene Ontology: tool for the unification of biology. Nature Genetics 25:25–29.',
        'Benjamini Y, Hochberg Y (1995) Controlling the false discovery rate. Journal of the Royal Statistical Society B 57:289–300.',
        'Blighe K, Rana S, Lewis M. EnhancedVolcano: publication-ready volcano plots. Bioconductor package.',
        'Golden SA, et al. (2011) A standardized protocol for repeated social defeat stress in mice. Nature Protocols 6:1183–1191.',
        'Heurteaux C, et al. (2006) Deletion of the background potassium channel TREK-1 results in a depression-resistant phenotype. Nature Neuroscience 9:1134–1141.',
        'Hikosaka O (2010) The habenula: from stress evasion to value-based decision-making. Nature Reviews Neuroscience 11:503–513.',
        'Kolde R. pheatmap: Pretty Heatmaps. CRAN package.',
        'Krishnan V, et al. (2007) Molecular adaptations underlying susceptibility and resistance to social defeat in brain reward regions. Cell 131:391–404.',
        'Li B, et al. (2011) Synaptic potentiation onto habenula neurons in the learned helplessness model of depression. Nature 470:535–539.',
        'Love MI, Huber W, Anders S (2014) Moderated estimation of fold change and dispersion for RNA-seq data with DESeq2. Genome Biology 15:550.',
        'Mazella J, et al. (2010) Spadin, a sortilin-derived peptide, targeting rodent TREK-1 channels: a new concept in the antidepressant drug design. PLoS Biology 8:e1000355.',
        'Narain P, et al. (2024) Nighttime-specific gene expression changes in suprachiasmatic nucleus and habenula are associated with resiliency to chronic social stress. Translational Psychiatry. Data: https://doi.gin.g-node.org/10.12751/g-node.jj57l9/',
        'Russo SJ, et al. (2012) Neurobiology of resilience. Nature Neuroscience 15:1475–1484.',
        'Welsh DK, Takahashi JS, Kay SA (2010) Suprachiasmatic nucleus: cell autonomy and network properties. Annual Review of Physiology 72:551–577.',
        'Yu G, et al. (2012) clusterProfiler: an R package for comparing biological themes among gene clusters. OMICS 16:284–287.',
        'Course material: gb_RNAseq_student.Rmd (BIOL-SHU 261 in-class RNA-seq pipeline).']
for r_ in refs: P(r_, 9.5, after=2)

H('AI use and other sources', 1, 'Required by the GB AI policy: name each tool, give a link, and describe in 1–2 sentences how it was used. Edit to match what you actually did.')
P('**OpenAI Codex** (https://chatgpt.com/): helped draft the data-audit, DESeq2 and export scripts and their consistency checks; we reviewed and ran all code. **Anthropic Claude** (https://claude.ai/): helped draft the figure notebook (GB_Final_Figures.Rmd), the presentation slides and a first draft of this report, which we then rewrote in our own words and checked against the outputs. **Cross-course use:** the same public dataset is used in our Information Visualization project with both instructors\' approval (see Cross_Course_Statement.pdf); no text or figures from that report are reused here.', 10)
H('Author contributions', 2, 'Edit to reflect who actually did what.')
P('Yixuan Du: dataset selection, experimental design, label audit and quality control. Jinyu Zheng: differential-expression pipeline, volcano/heatmap and GO analysis. Yiwen Xu: advanced analyses and the downstream validation proposal. All authors interpreted the results and wrote the report.', 10)

out = D / 'GB_Written_Report_DRAFT.docx'; doc.save(out)
pdf = out.with_suffix('.pdf')
ps = f"$w=New-Object -ComObject Word.Application;$w.Visible=$false;$d=$w.Documents.Open('{out}',$false,$true);$d.SaveAs([ref]'{pdf}',[ref]17);Write-Output ('pages: ' + $d.ComputeStatistics(2) + ', words: ' + $d.ComputeStatistics(0));$d.Close([ref]$false);$w.Quit()"
print(subprocess.run(['powershell', '-NoProfile', '-Command', ps], capture_output=True, text=True, timeout=300).stdout.strip())
print('wrote', out)
