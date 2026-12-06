"""Build the Genomics & Bioinformatics (BIOL-SHU 261) final presentation: PPTX + PDF + speaker script (MD/DOCX).

Figures come from analysis/GB_Final_Figures.Rmd (run scripts/render_gb_figures.R first); numbers are read from results/.
Speakers: Yixuan Du (background, design, data), Jinyu Zheng (core in-class pipeline), Yiwen Xu (advanced analysis, proposal).
"""
from pathlib import Path
import json, re, subprocess, sys
import numpy as np
import pandas as pd
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

ROOT = Path(__file__).resolve().parents[1]
D, F, SL = ROOT / 'docs/gb', ROOT / 'docs/gb/figures', ROOT / 'docs/figures/slides'
URL = 'https://doofen-bit.github.io/Crazy-Micky/'

# ---------- numbers (read, never typed) ----------
ov = pd.read_csv(ROOT / 'results/overview.csv'); ov['n'] = ov.up + ov.down
get = lambda rid: ov.loc[ov.id == rid].iloc[0]
S16, H16 = get('SCN_zt16_resilient_vs_control'), get('Hb_zt16_resilient_vs_control')
SCN_OTHER = [int(get(f'SCN_zt{z}_resilient_vs_control').n) for z in (4, 10, 22)]
SUS_MAX = int(ov[ov.contrast == 'susceptible_vs_control'].n.max())
NUM = json.loads((ROOT / 'results/gb/gb_numbers.json').read_text())
go_s = pd.read_csv(ROOT / 'results/gb/go_enrichGO_SCN_zt16_resilient_vs_control.csv')
go_h = pd.read_csv(ROOT / 'results/gb/go_enrichGO_Hb_zt16_resilient_vs_control.csv')
t0 = go_s.iloc[0]; k_fg, n_fg = map(int, t0.GeneRatio.split('/')); k_bg, n_bg = map(int, t0.BgRatio.split('/'))
EXP = n_fg * k_bg / n_bg
rc = pd.read_csv(ROOT / 'results/contrasts/SCN_zt16_resilient_vs_control.csv')
sc = pd.read_csv(ROOT / 'results/contrasts/SCN_zt16_susceptible_vs_control.csv')
mp_up = int((rc[rc.symbol.isin(t0.geneID.split('/'))].log2FoldChange > 0).sum())
m = rc.merge(sc, on='ensembl_id', suffixes=('_R', '_S'))
sR = (m.padj_R < .05) & (m.log2FoldChange_R.abs() > .5); sS = (m.padj_S < .05) & (m.log2FoldChange_S.abs() > .5)
ro = m[sR & ~sS]; SAME = (np.sign(ro.log2FoldChange_R) == np.sign(ro.log2FoldChange_S)).mean() * 100
RATIO = (ro.log2FoldChange_S.abs() / ro.log2FoldChange_R.abs()).median(); R_CORR = np.corrcoef(ro.log2FoldChange_R, ro.log2FoldChange_S)[0, 1]
hb = pd.read_csv(ROOT / 'results/contrasts/Hb_zt16_resilient_vs_control.csv')
hs = hb[(hb.padj < .05) & (hb.log2FoldChange.abs() > .5)]; RIBO = hs[hs.symbol.fillna('').str.match(r'^Rp[ls]\d')]
TC = NUM['timecourse_mean_abs_lfc']; OVL = NUM['overlap']; RVS = NUM['rvs']; KC = NUM['kcnk2']

# ---------- palette & helpers (same visual language as the website) ----------
INK, MUTED, PAPER, LINE = '142C40', '536B7C', 'F4F7FA', 'DCE4EB'
TEAL, BLUE, NAVY, PURPLE, UPC, DOWNC, AMBER = '007F79', '2B6CB0', '103F59', '8E5BB0', 'D62F2F', '2B6CB0', 'E69F00'
TITLE_FONT, BODY_FONT = 'Georgia', 'Segoe UI'
rgb = RGBColor.from_string
prs = Presentation(); prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
SPEAKER_COLOR = {'Yixuan': TEAL, 'Jinyu': BLUE, 'Yiwen': PURPLE}


def text(slide, x, y, w, h, paras, size=18, color=INK, bold=False, font=BODY_FONT, align=None, anchor=MSO_ANCHOR.TOP, space=6, italic=False):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame
    tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(.04); tf.margin_top = tf.margin_bottom = Inches(.02)
    if isinstance(paras, str): paras = paras.split('\n')
    for j, line in enumerate(paras):
        p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
        if align: p.alignment = align
        p.space_after = Pt(space)
        for k2, part in enumerate(re.split(r'\*\*', line)):
            if not part: continue
            r = p.add_run(); r.text = part; f = r.font
            f.size = Pt(size); f.name = font; f.color.rgb = rgb(color); f.bold = bold or k2 % 2 == 1; f.italic = italic
    return tb


def box(slide, x, y, w, h, fill='FFFFFF', line=LINE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=.06):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = rgb(fill)
    if line: s.line.color.rgb = rgb(line); s.line.width = Pt(1)
    else: s.line.fill.background()
    s.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE: s.adjustments[0] = radius
    return s


def badge(slide, x, y, n, fill=TEAL, d=.42, size=15):
    s = box(slide, x, y, d, d, fill, None, MSO_SHAPE.OVAL); tf = s.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER; r = p.add_run(); r.text = str(n)
    r.font.size = Pt(size); r.font.bold = True; r.font.color.rgb = rgb('FFFFFF'); r.font.name = BODY_FONT
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE


def arrow(slide, x, y, w=.3, h=.3, fill=TEAL):
    box(slide, x, y, w, h, fill, None, MSO_SHAPE.RIGHT_ARROW)


def picture(slide, path, x, y, w=None, h=None, border=True):
    iw, ih = Image.open(path).size
    if w and h: s = min(w / iw, h / ih); w2, h2 = iw * s, ih * s; x += (w - w2) / 2; w, h = w2, h2
    elif w: h = w * ih / iw
    else: w = h * iw / ih
    pic = slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
    if border: pic.line.color.rgb = rgb(LINE); pic.line.width = Pt(1)
    return pic


def new_slide(kicker, title, speaker, dark=False):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid(); s.background.fill.fore_color.rgb = rgb(INK if dark else PAPER)
    n = len(prs.slides)
    if kicker: text(s, .6, .36, 9.8, .35, kicker.upper(), 12, '7FD1C9' if dark else TEAL, True)
    if title: text(s, .6, .66, 10.4, .9, title, 30, 'FFFFFF' if dark else INK, font=TITLE_FONT)
    if speaker:
        chip = box(s, 11.05, .36, 1.7, .38, SPEAKER_COLOR[speaker], None, radius=.5); tf = chip.text_frame
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER; r = p.add_run(); r.text = speaker
        r.font.size = Pt(12); r.font.bold = True; r.font.color.rgb = rgb('FFFFFF'); r.font.name = BODY_FONT; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    text(s, .6, 7.05, 9, .3, 'BIOL-SHU 261 Genomics & Bioinformatics · Final project · Du, Zheng, Xu · Fall 2026', 10, '9FB3C2' if dark else MUTED)
    text(s, 12.2, 7.05, .6, .3, f'{n:02}', 10, '9FB3C2' if dark else MUTED, align=PP_ALIGN.RIGHT)
    return s


def card(slide, x, y, w, h, heading, body, num=None, color=TEAL, hsize=18, bsize=16):
    box(slide, x, y, w, h); tx = x + .2
    if num is not None: badge(slide, x + .18, y + .18, num, color, .38, 13); tx = x + .68
    text(slide, tx, y + .17, w - (tx - x) - .15, .45, heading, hsize, INK, True)
    text(slide, x + .2, y + .72, w - .38, h - .82, body, bsize, MUTED, space=4)


def bullets(slide, x, y, w, h, items, size=17):
    text(slide, x, y, w, h, ['• ' + t for t in items], size, INK, space=10)


def takeaway(slide, msg, y=6.35):
    box(slide, .6, y, 12.1, .55, 'E7F2F0', None)
    text(slide, .8, y + .07, 11.7, .45, msg, 15, INK, anchor=MSO_ANCHOR.MIDDLE)


# ---------- slides + script (one list keeps them in sync) ----------
SCRIPT = []
def say(speaker, lines): SCRIPT.append((speaker, lines))

# 1 Title
s = new_slide('BIOL-SHU 261 · Final project', None, None, dark=True)
text(s, .6, 1.2, 12, 2.0, 'Night-time gene expression and resilience to chronic social stress', 40, 'FFFFFF', font=TITLE_FONT)
text(s, .6, 3.0, 11.5, 1.0, 'A re-analysis of mouse SCN and habenula RNA-seq across the day (Narain et al., 2024)', 20, 'D6E4EC')
text(s, .6, 4.4, 12, .5, 'Yixuan Du · Jinyu Zheng · Yiwen Xu', 20, '9FD3CD')
text(s, .6, 5.0, 12, .9, ['Background, design & data: Yixuan   ·   Core DEG pipeline: Jinyu   ·   Advanced analysis & validation proposal: Yiwen'], 14, 'B8CAD6')
say('Yixuan', ['Good morning. We are Yixuan, Jinyu and Yiwen. Our project re-analyses a public RNA-seq dataset to ask whether resilience to chronic social stress leaves a time-of-day-specific signature in two brain regions: the suprachiasmatic nucleus, or SCN, and the habenula. I will introduce why we chose this dataset, the question and the experimental design. Jinyu will take you through the core differential-expression pipeline we learned in class, and Yiwen will present our advanced analyses and our downstream validation proposal.'])

# 2 Why this dataset
s = new_slide('Dataset selection and rationale', 'Why this dataset?', 'Yixuan')
card(s, .6, 1.75, 3.85, 3.9, 'Stress → depression?', 'Chronic stress is a major risk factor for depression, but **many people exposed to severe stress never become depressed**. That ability is called **resilience**; its biology could guide prevention, not only treatment.', 1, TEAL)
card(s, 4.74, 1.75, 3.85, 3.9, 'Time of day matters', 'Disturbed sleep and daily rhythms are core symptoms of depression, and many brain genes change across the day. **When** a sample is collected can change what you find; most stress studies sample once.', 2, TEAL)
card(s, 8.88, 1.75, 3.85, 3.9, 'A rare design', 'This public dataset combines a classic stress model with **3 groups × 2 brain regions × 4 times of day**, and the raw counts are available: an ideal fit for the in-class DESeq2 pipeline.', 3, TEAL)
takeaway(s, 'Narain et al. (2024) Translational Psychiatry · raw data on GIN (CC BY 4.0) · we started from the raw count matrix')
say('Yixuan', ['Why this dataset? Chronic stress is one of the strongest risk factors for depression. But stress does not affect everyone in the same way: many people exposed to severe stress never develop depression. This ability to adapt is called resilience, and understanding its biology could point to ways to prevent depression, not only treat it.',
               'Our second reason is circadian rhythm. Disturbed sleep and daily rhythms are core symptoms of depression, and many genes in the brain change their expression across the day. So the time at which you collect a sample can change what you find, yet most stress studies sample at a single time point.',
               'This dataset is unusual: it combines a classic stress model with three groups, two brain regions and four times of day, and the authors released the raw counts. That made it a great fit for the pipeline we learned in class.'])

# 3 Regions and question
s = new_slide('Research question', 'Two brain regions, one question', 'Yixuan')
picture(s, SL / 'brain.png', .6, 1.7, w=5.6)
card(s, 6.6, 1.7, 6.1, 1.5, 'SCN · suprachiasmatic nucleus', 'The master circadian clock, just above the optic chiasm. Receives light input and synchronises daily rhythms.', None, AMBER, 16, 13.5)
card(s, 6.6, 3.35, 6.1, 1.5, 'Hb · habenula', 'Encodes negative outcomes and disappointment; habenula over-activity is linked to depression.', None, '2FA36B', 16, 13.5)
box(s, 6.6, 5.0, 6.1, 1.6, 'E7F2F0', None)
text(s, 6.8, 5.08, 5.8, 1.45, ['**Our question:** which genes differ between resilient, susceptible and stress-naive mice, in which region and at which time of day?', 'Is the resilient signature just a weaker form of the susceptible one, or something else?'], 14, INK, space=6)
text(s, .6, 5.6, 5.6, .8, '3D brain: schematic from our InfoVis website; positions approximate (Allen Mouse Brain Atlas).', 11, MUTED, italic=True)
say('Yixuan', ['The two regions were chosen for a reason. The SCN, at the base of the hypothalamus just above the optic chiasm, is the brain\'s master clock. It receives light information from the eyes and synchronises rhythms across the body. The habenula, deep in the dorsal thalamus, encodes negative outcomes and disappointment, and its over-activity has been linked to depression.',
               'The original study, by Narain and colleagues in Translational Psychiatry in 2024, asked how chronic social stress changes gene expression in these two regions across the day. Our question builds on theirs: which genes differ between resilient, susceptible and stress-naive mice, in which region, and at which time of day? And is the resilient signature simply a weaker version of the susceptible one, or something else?'])

# 4 Experimental design
s = new_slide('Experimental design', 'From social defeat to sequencing', 'Yixuan')
for j, k in enumerate([1, 2]):
    picture(s, SL / f'scene{k}.png', .6 + j * 3.15, 1.65, w=3.0)
picture(s, F / 'fig01_design.png', 6.95, 1.65, w=5.8)
bullets(s, .6, 3.75, 6.1, 3.0, ['**15 days** of chronic social defeat; controls never defeated', '**Social interaction test** sorts resilient (approach) vs susceptible (avoid)', 'Brains at **ZT4, ZT10** (light, rest) and **ZT16, ZT22** (dark, active)', 'SCN and Hb dissected and sequenced separately'], 15)
text(s, 6.95, 4.35, 5.8, 1.9, ['**Statistics note:** the two regions come from the **same animal** (paired); each time point uses **different animals**.', 'Adult male mice; n = 3–5 per group.'], 14, INK, space=6)
say('Yixuan', ['Here is the design. Adult male mice went through chronic social defeat stress for fifteen days. Each day, a test mouse was briefly attacked by a larger, aggressive mouse, and then housed next to it behind a perforated clear divider, so it could see and smell the aggressor without being attacked. Control mice were never defeated.',
               'After the stress period, a social interaction test measured how much time each mouse spent near an unfamiliar mouse kept behind a mesh enclosure. Mice that kept approaching were classified as resilient; mice that avoided it, as susceptible.',
               'Brains were then collected at four zeitgeber times: ZT4 and ZT10 in the light phase, when mice rest, and ZT16 and ZT22 in the dark, active phase. The SCN and habenula were dissected and sequenced separately. That gives two regions, times four times, times three groups: twenty-four groups with three to five mice each, as in this table.',
               'One design point matters for statistics: the two regions come from the same animal, so they are paired, but each time point uses different animals.'])

# 5 Data and preparation
s = new_slide('Data and preparation', 'Starting from raw counts, checking every label', 'Yixuan')
for j, (num, lab) in enumerate([('96', 'raw count files'), ('46,603', 'Ensembl genes each'), ('93', 'samples kept'), ('47', 'mice')]):
    text(s, .6 + j * 3.1, 1.7, 2.9, .8, num, 38, TEAL, font=TITLE_FONT); text(s, .6 + j * 3.1, 2.5, 2.9, .5, lab, 14, MUTED)
card(s, .6, 3.2, 3.85, 2.9, 'Author exclusions', 'Three samples listed by the authors (L1R-E05_5, S1R-E05_5, L2S-E05_1) were removed; no extra outcome-driven exclusions.', 1, TEAL, 17, 15)
card(s, 4.74, 3.2, 3.85, 2.9, 'C01_E1 time label', 'The correction sheet moves this control to ZT4; the raw files already carry ZT4, so we kept it and **did not apply the fix twice**.', 2, TEAL, 17, 15)
card(s, 8.88, 3.2, 3.85, 2.9, 'A15_A region swap', 'Checked by content, not file names: each author-normalised column reconstructs the **opposite** raw file across 35,364 genes. Labels swapped once.', 3, TEAL, 17, 15)
takeaway(s, 'Raw files were never edited; source IDs, corrected analysis IDs and animal IDs are kept separately.')
say('Yixuan', ['We started from the authors\' public raw gene-count files rather than FASTQ files, which the assignment allows. There are 96 count files, each with 46,603 Ensembl genes. Before any statistics we audited the sample labels, because a wrong label silently ruins a differential-expression analysis.',
               'Three things came up. First, the authors list three samples to exclude; we followed that, which leaves 93 samples from 47 mice. Second, a correction sheet moves one control animal, C01_E1, to ZT4. The raw files already carry ZT4, so we kept it and did not apply the correction twice. Third, for animal A15_A the two brain regions were swapped. Instead of trusting file names, we checked the content: each author-normalised column reconstructs the opposite raw file across 35,364 genes almost exactly, so we swapped the labels once. The raw files themselves were never edited.'])

# 6a QC: depth
lib = pd.read_csv(ROOT / 'analysis/input/samples.csv'); lib = lib[lib.inclusion.astype(str).str.lower() == 'true']
LMIN, LMED, LMAX = lib.library_counts.min() / 1e6, lib.library_counts.median() / 1e6, lib.library_counts.max() / 1e6
s = new_slide('Quality control', 'Sequencing depth: every library usable', 'Yixuan')
picture(s, F / 'fig01b_library_sizes.png', .6, 1.6, w=8.2)
bullets(s, 9.1, 1.8, 3.7, 4.4, [f'**{LMIN:.0f}–{LMAX:.0f} million** counted reads per sample (median {LMED:.0f} M)', 'No failed or very shallow libraries', 'Depth differs < 2× and is not tied to a group', 'DESeq2 size factors correct the remaining depth differences'], 15)
say('Yixuan', [f'Before modelling, we checked sequencing depth, a basic step from class. Every sample has between {LMIN:.0f} and {LMAX:.0f} million counted reads, with a median of {LMED:.0f} million. There are no failed or very shallow libraries, depth differs by less than two-fold, and it is not tied to any group or time point. The remaining differences in depth are exactly what DESeq2\'s size factors correct for, so all 93 samples can go into the analysis.'])

# 6 QC
s = new_slide('Quality control', 'PCA: no outliers, no obvious group separation', 'Yixuan')
picture(s, F / 'fig02_pca.png', .6, 1.6, w=8.2)
bullets(s, 9.1, 1.8, 3.7, 4.4, ['In-class steps: **VST + plotPCA**, per region', 'No extreme outlier samples → nothing removed beyond the authors\' list', 'Groups do **not** separate on PC1/PC2: stress effects are subtle in bulk tissue', '→ test **gene by gene** with DESeq2'], 15)
say('Yixuan', ['As a first quality check we used the in-class steps: a variance-stabilising transformation and PCA, separately for each region. Two things to notice. First, there are no extreme outlier samples, so we did not exclude anything beyond the authors\' list. Second, the samples do not separate cleanly by phenotype or by time on the first two components. That is common for bulk brain tissue, where stress effects are subtle compared with differences between individual animals. It tells us that group differences must be found gene by gene, with a proper statistical model. Jinyu will now show that model.'])

# 7 Pipeline
s = new_slide('Core analysis · in-class pipeline', 'The in-class pipeline, adapted to this dataset', 'Jinyu')
steps = [('Count matrix', 'provided by authors\n(class: from BAM)'), ('Filter', 'any group median\ncount ≥ 10'), ('Normalise', 'median-of-ratios,\nper region'), ('DESeq2', '~ phenotype in each\nregion × time (8 fits)'), ('Contrasts', '3 per fit\n= 24 comparisons'), ('Annotate', 'enrichGO\n(org.Mm.eg.db)')]
for j, (h, b) in enumerate(steps):
    x = .6 + j * 2.07
    box(s, x, 1.75, 1.8, 1.6); text(s, x + .08, 1.83, 1.64, .4, h, 15, INK, True, align=PP_ALIGN.CENTER)
    text(s, x + .08, 2.3, 1.64, 1.0, b, 12, MUTED, align=PP_ALIGN.CENTER, space=0)
    if j < 5: arrow(s, x + 1.81, 2.4, .24, .28, BLUE)
rows = [['', 'In class (Arabidopsis)', 'Our dataset (mouse)'], ['Groups', '2 (KCl vs KNO3)', '3: control, resilient, susceptible'], ['Strata', '1', '8 (2 regions × 4 times)'],
        ['DEG cutoff', 'adj. p < 0.1, |log2FC| > 1', 'adj. p < 0.05, |log2FC| > 0.5 (≈1.4×)'], ['Annotation', 'org.At.tair.db', 'org.Mm.eg.db (Ensembl IDs)']]
tbl = s.shapes.add_table(len(rows), 3, Inches(.6), Inches(3.75), Inches(12.1), Inches(2.3)).table
for r_, row in enumerate(rows):
    for c_, v in enumerate(row):
        cell = tbl.cell(r_, c_); cell.text = v; p = cell.text_frame.paragraphs[0]
        p.font.size = Pt(14); p.font.name = BODY_FONT; p.font.bold = r_ == 0 or c_ == 0; p.font.color.rgb = rgb('FFFFFF' if r_ == 0 else INK)
        cell.fill.solid(); cell.fill.fore_color.rgb = rgb(BLUE if r_ == 0 else ('FFFFFF' if r_ % 2 else 'EEF3F8'))
takeaway(s, 'Why a stricter p but smaller fold change: with 3–5 mice, a 2-fold cutoff would miss most plausible brain changes.', 6.3)
say('Jinyu', ['Thanks. We followed the in-class RNA-seq pipeline step by step, with a few adaptations. In class we built the count matrix from BAM files; here the counts were provided. We kept the same low-count filter: within each region and time, a gene is kept if at least one group has a median count of ten or more. Normalisation uses DESeq2\'s median-of-ratios size factors, estimated once per region so that all four time points are on the same scale.',
              'Then, for each of the eight region-by-time strata, we fit a DESeq2 model with phenotype as the factor. Unlike the class example, which had two groups, we have three, so one model gives three explicit contrasts: resilient versus control, susceptible versus control, and resilient versus susceptible. That is twenty-four comparisons.',
              'We called a gene a DEG when its adjusted p-value was below 0.05 and its absolute log2 fold change above 0.5, about 1.4-fold. That is stricter on p and looser on fold change than the class defaults of 0.1 and 1. With only three to five mice per group, a two-fold cutoff would miss most biologically plausible brain changes. Functional annotation uses clusterProfiler\'s enrichGO with the mouse database, as in class.'])

# 8 Dispersion + checks
s = new_slide('Core analysis · model check', 'Does the negative binomial model fit?', 'Jinyu')
picture(s, F / 'fig03_dispersion.png', .6, 1.6, h=5.1)
bullets(s, 7.4, 1.8, 5.3, 4.6, ['Gene-wise estimates (black) follow the fitted trend (red); final values (blue) shrink towards it', 'Same pattern in all 8 strata', '**Sanity checks** on every comparison: reversing a contrast flips every log2FC and keeps every p-value', 'Missing adjusted p-values (independent filtering) kept as **NA, never 0**'], 15)
say('Jinyu', ['This is the dispersion plot for one stratum, SCN at ZT16. Each black dot is one gene\'s own dispersion estimate, the red line is the fitted trend, and the blue dots are the final values after DESeq2 shrinks them towards the trend. Dispersion is high for low-count genes and decreases with expression, as expected, so the negative binomial model fits these data reasonably. We checked the same plot for all eight strata.',
              'We also ran sanity checks on every comparison. For example, reversing a contrast must flip the sign of every fold change and keep every p-value identical, and it does. Genes that DESeq2 filters out get a missing adjusted p-value, and we kept those as missing rather than treating them as zero.'])

# 9 DEG counts
s = new_slide('Core analysis · DEGs', 'Almost all DEGs appear at ZT16, in resilient mice', 'Jinyu')
picture(s, F / 'fig04_deg_counts.png', .6, 1.55, w=8.6)
bullets(s, 9.45, 1.75, 3.3, 4.5, [f'**SCN, resilient vs control:** {int(S16.n)} DEGs at ZT16 ({int(S16.up)} up, {int(S16.down)} down); {SCN_OTHER[0]}, {SCN_OTHER[1]}, {SCN_OTHER[2]} at other times', f'**Hb:** {int(H16.n)} DEGs at ZT16', f'**Susceptible vs control:** at most {SUS_MAX} DEGs anywhere'], 15)
takeaway(s, 'Time matters (ZT16, early active phase) and group matters (resilient, not susceptible). This agrees with the original paper.')
say('Jinyu', [f'Here is the big picture: the number of DEGs in all twenty-four comparisons, with up-regulated genes above zero and down-regulated genes below. Two patterns jump out. First, time matters. Almost all DEGs appear at ZT16, early in the active phase. In the SCN, resilient versus control gives {int(S16.n)} DEGs at ZT16, {int(S16.up)} up and {int(S16.down)} down, but only {SCN_OTHER[0]}, {SCN_OTHER[1]} and {SCN_OTHER[2]} at the other three times. The habenula shows the same peak, with {int(H16.n)}.',
              f'Second, the group matters. Susceptible mice barely differ from controls, with at most {SUS_MAX} DEGs in any comparison. So the large night-time difference belongs to resilient mice, which agrees with the original paper\'s main conclusion.'])

# 9b Robustness to cutoffs
ovj = json.loads((ROOT / 'site/data/overview.json').read_text())
def rob(key, reg):
    rows = [d for d in ovj if d['contrast'] == 'resilient_vs_control' and d['region'] == reg]
    c = lambda d: d['thresholds'][key]['up'] + d['thresholds'][key]['down']
    z = sum(c(d) for d in rows if d['zt'] == 16); o = sum(c(d) for d in rows if d['zt'] != 16); return z, o
CUTS = [('0.1:0', 'adj. p < 0.1 (no fold cutoff)'), ('0.05:0.5', 'adj. p < 0.05, |log2FC| > 0.5  (ours)'), ('0.05:1', 'adj. p < 0.05, |log2FC| > 1  (2-fold)'), ('0.01:0.5', 'adj. p < 0.01, |log2FC| > 0.5')]
s = new_slide('Core analysis · robustness', 'Does the ZT16 peak depend on our cutoffs?', 'Jinyu')
rows = [['Cutoff (resilient vs control)', 'SCN: ZT16 / other times', 'Hb: ZT16 / other times']]
for key, lab in CUTS:
    (sz, so), (hz, ho) = rob(key, 'SCN'), rob(key, 'Hb'); rows.append([lab, f'{sz} / {so}   ({sz / (sz + so):.0%} at ZT16)', f'{hz} / {ho}   ({hz / (hz + ho):.0%} at ZT16)'])
tbl = s.shapes.add_table(len(rows), 3, Inches(.6), Inches(1.75), Inches(12.1), Inches(3.2)).table
for r_, row in enumerate(rows):
    for c_, v in enumerate(row):
        cell = tbl.cell(r_, c_); cell.text = v; p = cell.text_frame.paragraphs[0]
        p.font.size = Pt(16); p.font.name = BODY_FONT; p.font.bold = r_ == 0 or (r_ == 2); p.font.color.rgb = rgb('FFFFFF' if r_ == 0 else INK)
        cell.fill.solid(); cell.fill.fore_color.rgb = rgb(BLUE if r_ == 0 else ('E7F2F0' if r_ == 2 else 'FFFFFF'))
(s2z, s2o), (h2z, h2o) = rob('0.05:1', 'SCN'), rob('0.05:1', 'Hb')
bullets(s, .6, 5.2, 12.1, 1.3, [f'**SCN:** the night-time peak holds at every cutoff ({s2z} vs {s2o} DEGs even at 2-fold)', f'**Hb:** the peak shrinks at 2-fold ({h2z} vs {h2o}): habenula changes are real but **small in size**'], 16)
say('Jinyu', [f'A fair question is whether this ZT16 peak is just a consequence of our cutoffs. So we recounted the DEGs under four different cutoffs. In the SCN, the night-time peak holds every time: about ninety-nine percent of DEGs fall at ZT16, and even with a strict two-fold cutoff there are {s2z} DEGs at ZT16 against {s2o} at all other times combined.',
              f'The habenula is more sensitive. With a two-fold cutoff its peak almost disappears, {h2z} versus {h2o}. That tells us the habenula changes are real but small in size, which is worth keeping in mind when we interpret them.'])

# 10 Volcano SCN
s = new_slide('Core analysis · volcano plot', 'SCN at ZT16: resilient vs control', 'Jinyu')
picture(s, F / 'fig05_volcano_SCN16.png', .6, 1.5, h=5.2)
bullets(s, 8.6, 1.8, 4.2, 4.6, [f'{int(S16.n)} DEGs: more up ({int(S16.up)}) than down ({int(S16.down)})', '**Kcnk2**: TREK-1 potassium channel', '**Lynx1**: modulates nicotinic acetylcholine receptors', '**Chrm5**: muscarinic receptor', 'Many top genes relate to **neuronal excitability**'], 15)
say('Jinyu', ['Let\'s zoom into SCN at ZT16 with the in-class EnhancedVolcano plot. The x-axis is the log2 fold change of resilient versus control, the y-axis is minus log10 of the adjusted p-value, and red points pass both cutoffs. More genes go up than down. Among the top hits are Kcnk2, a potassium channel called TREK-1; Lynx1, which modulates nicotinic acetylcholine receptors; and Chrm5, a muscarinic receptor. Several of the most significant genes relate to how neurons control their excitability, which we will see again in the GO analysis.'])

# 11 Volcano Hb
s = new_slide('Core analysis · volcano plot', 'Habenula at ZT16: fewer, more balanced changes', 'Jinyu')
picture(s, F / 'fig06_volcano_Hb16.png', .6, 1.5, h=5.2)
bullets(s, 8.6, 1.8, 4.2, 4.6, [f'{int(H16.n)} DEGs: {int(H16.up)} up, {int(H16.down)} down', 'Smaller effect sizes than the SCN', 'Different top genes from the SCN', '→ each region may respond in its own way'], 15)
say('Jinyu', [f'In the habenula at ZT16 there are fewer DEGs, {int(H16.n)}, split more evenly: {int(H16.up)} up and {int(H16.down)} down. The effect sizes are smaller than in the SCN, and the top genes are different, which already hints that the two regions respond in their own way.'])

# 12 Heatmap
s = new_slide('Core analysis · heatmap', 'Consistent across individual mice', 'Jinyu')
picture(s, F / 'fig07_heatmap_SCN16.png', .6, 1.45, h=5.45)
bullets(s, 6.2, 1.8, 6.5, 4.6, ['Top 40 SCN ZT16 DEGs; rows scaled (z-score); mice ordered control → resilient → susceptible', 'The **resilient** columns stand out consistently: not driven by one animal', 'For several genes the **susceptible** mice look intermediate, but those differences do not pass our cutoffs (next: Yiwen tests this)'], 15)
say('Jinyu', ['A volcano plot shows group averages, so we also checked individual mice with the in-class pheatmap. These are the top forty SCN ZT16 DEGs, scaled per gene, with mice ordered by group: control, resilient, then susceptible. The resilient columns stand out consistently, so the result is not driven by one animal. Interestingly, for several genes the susceptible mice look intermediate, between control and resilient, but those differences did not pass our cutoffs. Yiwen will test this properly.'])

# 13 GO
s = new_slide('Functional annotation · GO enrichment', 'Excitability in the SCN, translation in the habenula', 'Jinyu')
picture(s, F / 'fig08_go_SCN16.png', .6, 1.5, w=6.0)
picture(s, F / 'fig09_go_Hb16.png', 6.75, 1.5, w=6.0)
takeaway(s, f'SCN: {len(go_s)} terms; top "{t0.Description}" {k_fg}/{n_fg} DEGs vs ~{EXP:.0f} expected (adj. p {t0["p.adjust"]:.0e}); {mp_up}/{k_fg} up.  Hb: {len(go_h)} terms, led by {len(RIBO)} ribosomal genes, all down.', 6.2)
say('Jinyu', [f'Finally, functional annotation. We ran an over-representation test with enrichGO, using all genes tested in that comparison as the background. In the SCN at ZT16, {len(go_s)} Biological Process terms are enriched. The top term is regulation of membrane potential: {k_fg} of our {n_fg} annotated DEGs, where chance alone would predict about {EXP:.0f}, with an adjusted p-value around 5 times 10 to the minus 10. The other top terms, postsynaptic membrane potential, ion transport and postsynaptic signal transduction, tell the same story: neuronal excitability and synaptic signalling. And {mp_up} of those {k_fg} genes are up in resilient mice.',
              f'The habenula is very different. Its top terms are translation at the synapse and cytoplasmic translation, driven by {len(RIBO)} ribosomal protein genes, all down-regulated. Ribosomal genes need some caution, because they can also reflect tissue composition or RNA quality. Yiwen will now go beyond these standard plots.'])

# 14 Advanced 1
s = new_slide('Advanced analysis 1', 'Is the signature specific to the night?', 'Yiwen')
picture(s, F / 'fig10_timecourse_lfc.png', .6, 1.45, h=5.45)
for j, z in enumerate(['ZT4', 'ZT10', 'ZT16', 'ZT22']):
    hi = z == 'ZT16'; x = 5.6 + j * 1.8
    box(s, x, 1.8, 1.6, 1.4, 'E7F2F0' if hi else 'FFFFFF')
    text(s, x, 1.88, 1.6, .4, z, 15, INK, True, align=PP_ALIGN.CENTER)
    text(s, x, 2.3, 1.6, .7, f'{TC[z]:.2f}', 28, UPC if hi else MUTED, font=TITLE_FONT, align=PP_ALIGN.CENTER)
text(s, 5.6, 3.3, 7.1, .4, 'mean |log2FC| (resilient vs control) of the 779 SCN ZT16 DEGs', 13, MUTED)
bullets(s, 5.6, 4.0, 7.1, 2.4, ['Same genes, four times: the change is large **only at ZT16**', 'Caveat: significant at one time but not another ≠ a formal **time × phenotype interaction** test; that model is the next statistical step'], 15)
say('Yiwen', [f'Thanks. Our first question was: are these ZT16 genes changed only at night, or did we just have more statistical power at ZT16? To test this, we took the {int(S16.n)} SCN ZT16 DEGs and plotted their resilient-versus-control fold change at all four times, with genes sorted by their ZT16 fold change. The ZT16 column is strongly red and blue, while the other columns are pale. The average absolute log2 fold change is {TC["ZT16"]:.2f} at ZT16, but only {TC["ZT22"]:.2f} to {TC["ZT4"]:.2f} at the other times. So the signature really is specific to early night.',
              'One caveat we want to be honest about: a gene being significant at one time and not another is not a formal test of a time-by-phenotype interaction. A model with an interaction term would be the next statistical step.'])

# 15 Advanced 2
s = new_slide('Advanced analysis 2', 'Resilient-specific, or a shared stress response?', 'Yiwen')
picture(s, F / 'fig11_res_vs_sus.png', .6, 1.5, h=5.2)
bullets(s, 7.85, 1.75, 4.9, 4.7, [f'**{RVS["resilient only"]}** DEGs only in resilient, **{RVS["DEG in both"]}** in both, **{RVS["susceptible only"]}** only in susceptible', f'But {SAME:.0f}% of the resilient-only genes move the **same direction** in susceptible mice (r = {R_CORR:.2f})', f'…at about **{RATIO:.0%}** of the size, so they never pass the cutoff', 'Interpretation: one direction of change, **~3× stronger in resilient mice**'], 15)
say('Yiwen', ['Second: is the resilient signature unique, or a stronger version of a shared stress response? This scatter plot compares, for every gene in the SCN at ZT16, its change in resilient mice on the x-axis with its change in susceptible mice on the y-axis.',
              f'If we only count DEGs, the answer looks clear-cut: {RVS["resilient only"]} genes are DEGs only in resilient mice, {RVS["DEG in both"]} in both, and {RVS["susceptible only"]} only in susceptible mice. But the scatter tells a more careful story. {SAME:.0f} percent of those resilient-only genes move in the same direction in susceptible mice, with a correlation of {R_CORR:.2f}, just at about a third of the size, so they never pass the cutoff. Our interpretation is that both stressed groups change in the same direction at night, but the change is about three times stronger in resilient mice. That matches the intermediate pattern Jinyu showed in the heatmap.'])

# 16 Advanced 3
s = new_slide('Advanced analysis 3', 'Do the two regions share one night-time program?', 'Yiwen')
picture(s, F / 'fig12_overlap.png', .6, 1.6, h=4.6)
bullets(s, 7.6, 1.9, 5.1, 4.3, [f'Only **{OVL["shared"]}** genes are DEGs in both regions at ZT16', f'{OVL["SCN_only"]} SCN-only, {OVL["Hb_only"]} Hb-only', 'Different GO themes: **excitability** (SCN) vs **translation** (Hb)', '→ region-specific responses'], 16)
say('Yiwen', [f'Third: do the two regions share one night-time program? Only {OVL["shared"]} genes are DEGs in both the SCN and the habenula at ZT16; {OVL["SCN_only"]} are SCN-only and {OVL["Hb_only"]} habenula-only. Together with the different GO themes, this suggests that each region responds with its own program: excitability-related in the clock and translation-related in the habenula.'])

# 17 Candidate gene
s = new_slide('From results to a candidate', 'Why Kcnk2 (TREK-1)?', 'Yiwen')
picture(s, F / 'fig13_kcnk2.png', .6, 1.5, w=7.4)
card(s, 8.3, 1.5, 4.4, 1.45, 'Statistically strong', f'Top SCN ZT16 DEG: adj. p {KC["padj"]:.1e}, {2 ** KC["log2FoldChange"]:.1f}× higher in resilient', 1, PURPLE, 15, 13)
card(s, 8.3, 3.05, 4.4, 1.45, 'Biologically coherent', f'Member of the top GO term, "{t0.Description}"', 2, PURPLE, 15, 13)
card(s, 8.3, 4.6, 4.4, 1.6, 'Testable mechanism', 'TREK-1: background K⁺ channel that lowers excitability; TREK-1 knockout mice are depression-resistant (Heurteaux 2006)', 3, PURPLE, 15, 13)
text(s, .6, 5.15, 7.4, 1.1, 'Every mouse shown; lines = group means. In the SCN, resilient mice rise at ZT16 while controls dip; no such pattern in the habenula.', 13, MUTED, italic=True)
say('Yiwen', [f'To choose one gene for validation we combined three criteria: statistical strength, biological coherence and a testable mechanism. Kcnk2 meets all three. It is the most significant DEG in the SCN at ZT16, with an adjusted p-value of about 3 times 10 to the minus 6, and it is about {2 ** KC["log2FoldChange"]:.0f} times higher in resilient mice. It belongs to our top GO term. And it encodes TREK-1, a background potassium channel that makes neurons less excitable.',
              'TREK-1 is already known in depression research: mice lacking TREK-1 are resistant to depression-like behaviour. In our data, looking at every mouse, resilient mice rise at ZT16 in the SCN while controls dip, and there is no such pattern in the habenula.'])

# 18 Hypothesis
s = new_slide('Downstream validation proposal', 'A puzzle worth testing', 'Yiwen')
box(s, .6, 1.65, 5.9, 1.9, 'FFFFFF'); text(s, .8, 1.75, 5.5, 1.75, ['**Known:** globally, **less** TREK-1 is antidepressant (knockout, blockers).', '**Our data:** **more** Kcnk2 in the resilient SCN, only at night.'], 15, INK, space=8)
box(s, 6.8, 1.65, 5.9, 1.9, 'F2ECF6', None); text(s, 7.0, 1.75, 5.5, 1.75, ['**Hypothesis:** in resilient mice, raising TREK-1 in the SCN at night dampens clock-neuron excitability, stabilising daily rhythms under stress and supporting resilience.'], 15, INK)
for j, (h, b) in enumerate([('Real', 'Kcnk2 RNA and TREK-1 protein are higher in resilient SCN neurons at ZT16, not ZT4'), ('Functional', 'Resilient SCN neurons are less excitable at night'), ('Causal', 'Blocking SCN TREK-1 at night makes defeated mice more likely to become susceptible')]):
    card(s, .6 + j * 4.1, 3.85, 3.85, 2.25, f'Prediction {j + 1}: {h}', b, j + 1, PURPLE, 16, 15)
takeaway(s, 'If blocking instead increases resilience, the SCN rise is compensation, not cause: an informative result either way.', 6.3)
say('Yiwen', ['This gives us a real puzzle, which is why we think it is worth validating. Globally, less TREK-1 is antidepressant: knockout mice and TREK-1 blockers show antidepressant-like effects. But we see more Kcnk2 in the resilient SCN, specifically at night.',
              'Our hypothesis: in resilient mice, raising TREK-1 in the SCN at night dampens the excitability of clock neurons, which helps keep daily rhythms stable under stress and supports resilience. This makes three predictions. One, the increase is real at the RNA and protein level, in SCN neurons, at ZT16 but not at ZT4. Two, resilient SCN neurons are less excitable at night. Three, blocking TREK-1 in the SCN at night should make defeated mice more likely to become susceptible. If blocking it instead makes them more resilient, the SCN increase would be a compensation rather than a cause, which is also an informative result.'])

# 19 Workflow
s = new_slide('Downstream validation proposal', 'Workflow: confirm → function → cause', 'Yiwen')
wf = [('1 · Confirm', ['New cohort: social defeat + social interaction test', 'Collect SCN at ZT4 and ZT16', 'RT-qPCR (Kcnk2), RNAscope (which cells), Western blot (TREK-1)']),
      ('2 · Function', ['Brain slices at night (ZT16)', 'Patch-clamp SCN neurons', 'Resting membrane potential, firing rate: R vs S vs C']),
      ('3 · Cause', ['Local SCN TREK-1 blockade (spadin) or shRNA', 'Night (ZT16) vs day (ZT4) delivery as timing control', 'Outcome: social interaction ratio'])]
for j, (h, items) in enumerate(wf):
    x = .6 + j * 4.1
    box(s, x, 1.7, 3.8, 3.4); text(s, x + .2, 1.8, 3.4, .45, h, 18, PURPLE, True)
    text(s, x + .2, 2.35, 3.45, 2.7, ['• ' + t for t in items], 15.5, INK, space=8)
    if j < 2: arrow(s, x + 3.82, 3.2, .26, .3, PURPLE)
box(s, .6, 5.3, 12.1, 1.35, 'E7F2F0', None)
text(s, .8, 5.38, 11.7, 1.2, ['**Expected outcome:** TREK-1 higher in resilient SCN at ZT16 only → quieter SCN neurons at night → night-time blockade reduces resilience; day-time blockade has little effect.', 'Controls: time-matched controls, vehicle injections, susceptible group, and both sexes in a follow-up.'], 14, INK, space=6)
say('Yiwen', ['The workflow has three steps, and we focus on the logic. Step one, confirm. Run social defeat in a new cohort, classify mice with the social interaction test, and collect the SCN at ZT4 and ZT16. Measure Kcnk2 with RT-qPCR, use RNAscope in situ hybridisation to see which SCN cells express it, and use a Western blot for TREK-1 protein.',
              'Step two, function. In brain slices taken at night, record SCN neurons with patch-clamp and compare resting membrane potential and firing rate between resilient, susceptible and control mice.',
              'Step three, cause. Block TREK-1 locally in the SCN, using the blocker spadin or a short-hairpin RNA, and compare night-time with day-time delivery as a timing control. Then measure the social interaction ratio.',
              'Our expected outcome is higher TREK-1 in the resilient SCN at ZT16 only, quieter SCN neurons at night, and loss of resilience when TREK-1 is blocked at night but not during the day.'])

# 20 Limitations
s = new_slide('Interpretation', 'Limitations', 'Yiwen')
lims = [('Small groups', '3–5 mice per group; limited power, especially outside ZT16'), ('Males only', 'Sex differences in stress responses are well documented'), ('Bulk tissue', 'A change could reflect cell composition, not expression per cell'),
        ('Separate models', 'Each time fitted alone; no formal time × phenotype interaction'), ('One dataset', 'No independent replication yet; our settings differ from the paper'), ('Ribosomal signal', 'Hb translation terms may partly reflect technical factors')]
for j, (h, b) in enumerate(lims):
    card(s, .6 + (j % 3) * 4.1, 1.75 + (j // 3) * 2.3, 3.85, 2.05, h, b, j + 1, PURPLE, 17, 15.5)
say('Yiwen', ['Some limitations. Groups are small, three to five mice. Only males were studied, and stress responses are known to differ between sexes. Bulk tissue mixes many cell types, so a change could reflect cell composition. We fit each time point separately rather than a formal interaction model. We analysed one dataset with our own settings, so our numbers differ from the paper\'s, although the main pattern agrees. And the habenula ribosomal signal may partly be technical.'])

# 21 Conclusions
s = new_slide('Conclusions', 'Take-home messages', 'Yiwen')
for j, (h, b) in enumerate([('When', f'The stress signature is concentrated at **ZT16**, early in the active phase ({int(S16.n)} SCN and {int(H16.n)} Hb DEGs).'),
                            ('Who', 'It belongs mainly to **resilient** mice: the same direction as susceptible mice, about three times stronger.'),
                            ('What', 'SCN: **neuronal excitability** genes (Kcnk2/TREK-1). Hb: a separate, translation-related change.'),
                            ('Next', 'Test whether night-time SCN TREK-1 is a cause of resilience or a compensation.')]):
    y = 1.7 + j * 1.15
    badge(s, .6, y + .1, j + 1, PURPLE); text(s, 1.2, y, 1.4, .6, h, 20, PURPLE, True)
    text(s, 2.6, y + .05, 10.1, 1.0, b, 17, INK)
takeaway(s, 'When you sample matters as much as where. Thank you! Questions?', 6.35)
say('Yiwen', [f'To conclude: chronic social stress leaves a gene-expression signature that is concentrated at ZT16, early in the active phase, with {int(S16.n)} DEGs in the SCN and {int(H16.n)} in the habenula. It belongs mainly to resilient mice: susceptible mice change in the same direction but much less. In the SCN, the signature points to neuronal excitability, with Kcnk2 and TREK-1 as a strong candidate, while the habenula shows a separate, translation-related change. Our proposal tests whether night-time TREK-1 in the clock causes resilience or compensates for stress. The broader message: when you sample matters as much as where. Thank you, and we are happy to take questions.'])

# 22 References (shown during Q&A)
s = new_slide('References, tools and disclosures', None, None)
text(s, .6, .8, 12.1, 5.6, [
    'Narain P, et al. (2024) Nighttime-specific gene expression changes in suprachiasmatic nucleus and habenula are associated with resiliency to chronic social stress. Translational Psychiatry. Data: GIN doi:10.12751/g-node.jj57l9 (CC BY 4.0).',
    'Golden SA, et al. (2011) A standardized protocol for repeated social defeat stress in mice. Nature Protocols 6:1183–1191.',
    'Love MI, Huber W, Anders S (2014) DESeq2. Genome Biology 15:550 · Yu G, et al. (2012) clusterProfiler. OMICS 16:284–287 · Blighe K, EnhancedVolcano (Bioconductor) · Kolde R, pheatmap (CRAN) · org.Mm.eg.db / GO.db (Bioconductor).',
    'Heurteaux C, et al. (2006) Deletion of the background potassium channel TREK-1 results in a depression-resistant phenotype. Nature Neuroscience 9:1134–1141.',
    'Mazella J, et al. (2010) Spadin, a sortilin-derived peptide, targeting rodent TREK-1 channels: a new concept in the antidepressant drug design. PLoS Biology 8:e1000355.',
    'In-class pipeline: Genomics/gb_RNAseq_student.Rmd. Our workbench: analysis/Stress_RNAseq_Workbench.Rmd/.html and analysis/GB_Final_Figures.Rmd/.html.',
    '**AI use (per course policy):** OpenAI Codex (https://chatgpt.com/) drafted the data audit, DESeq2/export scripts and checks; Anthropic Claude (https://claude.ai/) drafted the figure notebook, these slides and the speaker script. We reviewed, ran and can explain all code and claims.',
    '**Cross-course use:** the same public dataset is used in our Information Visualization project (with both instructors\' approval); see Cross_Course_Statement.pdf. The 3D brain picture comes from that website: ' + URL], 12.5, INK, space=9)

assert len(prs.slides) == 24 and len(SCRIPT) == 23


# ---------- notes, timing, script documents ----------
WPM = 125
def secs(lines): return sum(len(l.split()) for l in lines) / WPM * 60 + 6
TIMES = [secs(lines) for _, lines in SCRIPT]
fmt = lambda v: f'{int(v // 60)}:{int(v % 60):02}'
for i, slide in enumerate(prs.slides):
    if i < len(SCRIPT):
        spk, lines = SCRIPT[i]
        slide.notes_slide.notes_text_frame.text = f'SPEAKER: {spk} · about {fmt(TIMES[i])}\n\n' + '\n\n'.join(lines)
    else:
        slide.notes_slide.notes_text_frame.text = 'Leave this slide up during Q&A.'
D.mkdir(parents=True, exist_ok=True)
pptx = D / 'GB_Final_Presentation.pptx'; prs.save(pptx)

total = sum(TIMES); by = {}
for (spk, _), t in zip(SCRIPT, TIMES): by[spk] = by.get(spk, 0) + t
titles = []
for sl in prs.slides:
    ts = [sh.text_frame.text for sh in sl.shapes if sh.has_text_frame and sh.text_frame.text.strip()]
    titles.append(ts[1] if len(ts) > 1 else ts[0])
md = ['# GB final presentation: speaker script', '',
      f'**Course:** BIOL-SHU 261 Genomics and Bioinformatics · **Date:** Tuesday, December 8, 2026, 11:15 AM · **Length:** 25–30 minutes + Q&A',
      f'**Estimated speaking time:** {fmt(total)} at a calm {WPM} words per minute (Yixuan {fmt(by["Yixuan"])}, Jinyu {fmt(by["Jinyu"])}, Yiwen {fmt(by["Yiwen"])}). Pauses, pointing at figures and transitions usually add 2–3 minutes, landing at about 26–28 minutes.', '',
      '**Slides:** `docs/gb/GB_Final_Presentation.pptx` (speaker notes contain this script). Each speaker advances their own slides.', '',
      '**Important:** this is a draft. The course AI policy says submitted work must not be copied and pasted from an AI. Each speaker must rewrite their part in their own words, check every claim against the figures, and be able to explain it in Q&A.', '']
for i, (spk, lines) in enumerate(SCRIPT):
    md += [f'## Slide {i + 1} · {titles[i]}', f'*Speaker: **{spk}** · about {fmt(TIMES[i])}*', ''] + [l for line in lines for l in (line, '')]
md += ['## Slide 24 · References, tools and disclosures', '*Leave on screen during Q&A.*', '']
md += ['## Likely Q&A (who answers)', '',
       '- **Why not start from FASTQ?** (Yixuan) The assignment allows counts or BAM. The authors provide audited gene counts, and our effort went into label checks and modelling.',
       '- **How did you prove the A15_A swap?** (Yixuan) Each author-normalised column reconstructs the opposite raw file across 35,364 genes, with a maximum relative error below 5 × 10⁻¹⁵ (docs/metadata-content-matching.json).',
       '- **Why fit each region × time separately instead of one big model?** (Jinyu) It keeps the in-class two-step logic (one stratum, one model) and avoids assuming equal dispersions across regions. The cost is no formal interaction test, which we list as a limitation.',
       '- **Why adj. p < 0.05 and |log2FC| > 0.5 rather than the class defaults?** (Jinyu) With n = 3–5, a 2-fold cutoff would leave almost no DEGs. We tightened p to compensate. The ZT16 pattern holds at |log2FC| > 1 as well (418 SCN DEGs).',
       '- **What is the background for enrichGO?** (Jinyu) All genes with a tested (non-NA) adjusted p-value in that comparison, not the whole genome.',
       '- **Could the ribosomal genes be an artefact?** (Jinyu) Possibly. Ribosomal protein genes can track RNA quality or composition, so we treat the habenula translation result as tentative.',
       '- **Isn\'t TREK-1 knockout antidepressant? Doesn\'t that contradict you?** (Yiwen) That is exactly the puzzle. The knockout is whole-brain and lifelong; we see a region- and time-specific increase. Our causal experiment distinguishes cause from compensation.',
       '- **Why spadin?** (Yiwen) It is a published TREK-1-blocking peptide with antidepressant-like effects in mice. Local SCN delivery plus day-versus-night timing tests the specific hypothesis.',
       '- **Is significance at ZT16 but not ZT4 a time effect?** (Yiwen) Not formally. Our fold-change heatmap supports it, but an interaction model is the proper test.',
       '- **How did you use AI?** (any) Codex drafted pipeline scripts; Claude drafted the figure notebook and slides. We reran everything, checked numbers against outputs, and rewrote the script ourselves; sources are cited on slide 24.']
(D / 'GB_Speaker_Script.md').write_text('\n'.join(md), encoding='utf-8')
subprocess.run([sys.executable, str(ROOT / 'scripts/md_to_docx.py'), str(D / 'GB_Speaker_Script.md')], check=True)
pdf = D / 'GB_Final_Presentation.pdf'
ps = f"$p=New-Object -ComObject PowerPoint.Application; $d=$p.Presentations.Open('{pptx}',$true,$false,$false); $d.SaveAs('{pdf}',32); $d.Close(); $p.Quit()"
try:
    subprocess.run(['powershell', '-NoProfile', '-Command', ps], check=True, timeout=240); print('PDF exported via PowerPoint')
except Exception as e:
    print('PDF export skipped:', e)
print(f'GB deck: {len(prs.slides)} slides · speaking ≈ {fmt(total)} · Yixuan {fmt(by["Yixuan"])}, Jinyu {fmt(by["Jinyu"])}, Yiwen {fmt(by["Yiwen"])}')
