"""Build the Information Visualization final report as a Word document (docs/Final_Report.docx) and its PDF.

Sections follow Final_Report_Requirements: 1 Overview, 2 Data, 3 Goals and tasks, 4 Visualization, 5 Reflection.
Screenshots: docs/report_figures/ (captured from the running site). Numbers are read from results/ and site/data/.
"""
from pathlib import Path
import json, os, re, subprocess
import pandas as pd
from PIL import Image
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Cm, RGBColor

ROOT = Path(__file__).resolve().parents[1]; D = ROOT / 'docs'; RF = D / 'report_figures'
URL, REPO = 'https://doofen-bit.github.io/Crazy-Micky/', 'https://github.com/Doofen-bit/Crazy-Micky'
PAPER, GIN = 'https://doi.org/10.1038/s41398-024-03100-w', 'https://doi.gin.g-node.org/10.12751/g-node.jj57l9/'

# ---------- numbers ----------
ov = pd.read_csv(ROOT / 'results/overview.csv'); ov['n'] = ov.up + ov.down
rc = ov[ov.contrast == 'resilient_vs_control']; sc = ov[ov.contrast == 'susceptible_vs_control']
TOT, NIGHT, SUS = int(rc.n.sum()), int(rc[rc.zt == 16].n.sum()), int(sc.n.sum())
S16 = rc[(rc.region == 'SCN') & (rc.zt == 16)].iloc[0]; H16 = rc[(rc.region == 'Hb') & (rc.zt == 16)].iloc[0]
TESTED_MIN, TESTED_MAX = int(ov.tested_genes.min()), int(ov.tested_genes.max())
EDGES = sum(1 for _ in open(ROOT / 'results/annotation_edges.csv', encoding='utf-8')) - 1
data = ROOT / 'site/data'
FIRST = sum(os.path.getsize(data / f) for f in ['genes.json', 'samples.json', 'overview.json', 'manifest.json']) + \
    os.path.getsize(data / 'contrasts/SCN_zt16_resilient_vs_control.json') + os.path.getsize(data / 'networks/SCN_zt16_resilient_vs_control.json')
CHUNKS = len(os.listdir(data / 'expression'))
net = json.loads((data / 'networks/SCN_zt16_resilient_vs_control.json').read_text())
t0 = net['terms'][0]; EXP = t0['foreground_size'] * t0['term_background'] / t0['background_size']
strength = pd.Series([s for f in (data / 'networks').glob('*.json') for t in json.loads(f.read_text())['terms'] for s in t.get('strength', [])]).value_counts()

# ---------- composite figures ----------
def stack(paths, out, mode='h', gap=24, width=None):
    ims = [Image.open(p).convert('RGB') for p in paths]
    if mode == 'h':
        h = min(i.height for i in ims); ims = [i.resize((int(i.width * h / i.height), h)) for i in ims]
        canvas = Image.new('RGB', (sum(i.width for i in ims) + gap * (len(ims) - 1), h), 'white'); x = 0
        for i in ims: canvas.paste(i, (x, 0)); x += i.width + gap
    else:
        w = min(i.width for i in ims); ims = [i.resize((w, int(i.height * w / i.width))) for i in ims]
        canvas = Image.new('RGB', (w, sum(i.height for i in ims) + gap * (len(ims) - 1)), 'white'); y = 0
        for i in ims: canvas.paste(i, (0, y)); y += i.height + gap
    canvas.save(out); return out
FIG1 = stack([RF / 'r_view_overview.png', RF / 'r_view_volcano.png'], RF / 'fig_report_top.png')
FIG3 = stack([RF / 'r_view_expression.png', RF / 'r_view_network.png'], RF / 'fig_report_bottom.png')

# ---------- document helpers ----------
doc = Document(); sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(1.8); sec.top_margin = Cm(1.5); sec.bottom_margin = Cm(1.6)
st = doc.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(10); st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Calibri')
st.paragraph_format.space_after = Pt(4); st.paragraph_format.line_spacing = 1.05
for name, size, color in [('Title', 20, '142C40'), ('Heading 1', 13, '103F59'), ('Heading 2', 11, '007F79')]:
    s = doc.styles[name]; s.font.name = 'Calibri'; s.font.size = Pt(size); s.font.color.rgb = RGBColor.from_string(color); s.font.bold = True
    s.paragraph_format.space_before = Pt(8 if name != 'Title' else 0); s.paragraph_format.space_after = Pt(3)
    s.element.rPr.rFonts.set(qn('w:asciiTheme'), 'minorHAnsi') if s.element.rPr is not None else None
footer = sec.footer.paragraphs[0]; footer.text = 'Stress Atlas · Information Visualization final report · Fall 2026'; footer.runs[0].font.size = Pt(8)

def runs(par, text, size=None, color=None):
    for k, part in enumerate(re.split(r'\*\*', text)):
        if not part: continue
        for j, sub in enumerate(re.split(r'(?<!\*)\*(?!\*)', part)):
            if not sub: continue
            r = par.add_run(sub); r.bold = k % 2 == 1; r.italic = j % 2 == 1
            if size: r.font.size = Pt(size)
            if color: r.font.color.rgb = RGBColor.from_string(color)
    return par

def P(text, size=None, color=None, style=None, after=None):
    p = doc.add_paragraph(style=style); runs(p, text, size, color)
    if after is not None: p.paragraph_format.space_after = Pt(after)
    return p

def B(text): return P(text, style='List Bullet', after=1)

def H(text, level=1): doc.add_heading(text, level)

def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), hexcolor); tcPr.append(sh)

def T(rows, widths, size=8.5):
    t = doc.add_table(rows=len(rows), cols=len(rows[0])); t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for r, row in enumerate(rows):
        trPr = t.rows[r]._tr.get_or_add_trPr(); cs = OxmlElement('w:cantSplit'); trPr.append(cs)  # keep each row on one page
        for c, v in enumerate(row):
            cell = t.cell(r, c); cell.width = Cm(widths[c]); cell.text = ''
            p = cell.paragraphs[0]; p.paragraph_format.space_after = Pt(0); runs(p, f'**{v}**' if r == 0 else v, size)
            if r == 0: shade(cell, 'E7F0F3')
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t

def FIG(path, width_cm, caption):
    doc.add_picture(str(path), width=Cm(width_cm)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[-1].paragraph_format.space_after = Pt(1)
    c = P(caption, 8.5, '536B7C', after=6); c.alignment = WD_ALIGN_PARAGRAPH.CENTER

# ---------- title ----------
t = doc.add_paragraph(style='Title'); t.add_run('Stress Atlas: Stress, across time'); t.paragraph_format.space_after = Pt(2)
P('**Information Visualization final report** · Yixuan Du (yd2927), Jinyu Zheng (jz6539), Yi Yao (yy5075) · NYU Shanghai, Fall 2026', 9.5, after=1)
P(f'Website (GitHub Pages): {URL} · Source code: {REPO}', 9.5, '007F79', after=6)

# ---------- 1 Overview ----------
H('1. Overview')
FIG(FIG1, 17.2, 'Figure 1. The two top views of the live site in the default context (SCN, ZT16, resilient vs control): View 1, the region × time grid with the 3D brain locator, and View 2, the sideways volcano plot.')
P(f'**Stress Atlas** is an interactive D3 website that lets readers **with no biology background** explore a real, public mouse experiment on chronic social stress. After 15 days of social defeat, some mice stay sociable (*resilient*) and others avoid other mice (*susceptible*); a third group is never stressed (*control*). The authors measured the activity of about 46,000 genes in two brain regions, the SCN (the master clock) and the habenula, at four times of day. Our site asks one question: **which genes differ between these groups, and does it depend on brain region and time of day?**')
P(f'The page runs from simple to detailed: a purpose statement with three guiding questions, an illustrated 30-second experiment primer, a three-step guided story, four linked views, a hover glossary and a closing takeaway. The main pattern a reader can discover is that **{NIGHT / TOT:.0%} of the {TOT:,} gene changes in resilient mice occur at one moment, early night (ZT16)**, while susceptible mice show only {SUS} changed genes in total.')

# ---------- 2 Data ----------
H('2. Data')
H('2.1 Description, type and scale', 2)
P(f'Source: Narain et al. (2024), *Translational Psychiatry* ({PAPER}); raw data on GIN ({GIN}), CC BY 4.0.')
T([['Dataset', 'Type', 'Scale / cardinality'],
   ['Raw gene counts', 'Table (genes × samples), quantitative integers', f'96 files × 46,603 Ensembl genes; 93 samples kept'],
   ['Sample metadata', 'Table; categorical region and phenotype, ordinal time (ZT), IDs', '2 regions × 4 times × 3 groups = 24 groups; 47 mice; 3–5 per group'],
   ['Comparison results (derived)', 'Table per comparison; quantitative log2 fold change and adjusted p (with NA)', f'24 comparisons; {TESTED_MIN:,}–{TESTED_MAX:,} tested genes each'],
   ['Gene Ontology (derived)', 'Bipartite network: gene–process membership, plus evidence code', f'{EDGES:,} gene–process edges; enrichment over ~5,800 processes per comparison']],
  [3.6, 6.8, 7.0])
H('2.2 Preprocessing pipeline', 2)
P('All statistics run **offline**; the browser only filters and draws prepared results.')
B('**Label audit (Python):** applied the authors\' 3 documented exclusions, kept the corrected ZT4 label of sample C01_E1, and fixed a region swap for mouse A15_A once, proven by matching every gene\'s values. Raw files were never edited.')
B('**Differential expression (R, DESeq2):** low-count filter (any group median ≥ 10), region-wide normalization, one model per region × time with three groups → 24 comparisons. A gene is "changed" when adjusted p < 0.05 and |log2FC| > 0.5. Missing statistics stay missing, never zero.')
B(f'**Gene Ontology (R + Python):** mouse annotations (org.Mm.eg.db), hypergeometric enrichment with Benjamini–Hochberg correction, and direct-annotation evidence codes used for network edge widths.')
B(f'**Export (Python):** compact JSON: about {FIRST / 1e6:.1f} MB of data on first load; per-gene expression split into {CHUNKS} chunks of 256 genes loaded on demand.')

# ---------- 3 Goals and tasks ----------
H('3. Goals and tasks')
P('**Usage scenario.** A classmate with no biology training hears that "stress changes the brain at night" and wants to check it. They read the primer, follow the guided story, and should leave able to say which groups, region and time they compared, how many mice that involved, and what the result can and cannot show.')
T([['Task', 'Domain language', 'Abstract (visualization) language', 'Views'],
   ['T1 Compare', 'In which brain region and at what time of day do resilient (or susceptible) mice differ most from never-stressed mice?', 'Compare an aggregate value across a 2 × 4 categorical grid; locate extremes; switch the grouping', 'View 1'],
   ['T2 Inspect', 'Which genes changed, by how much and how surely? Is one gene consistent across individual mice and times?', 'Locate items in a 2D distribution of two quantitative attributes; select an item and look up its values across categories; spot outliers', 'Views 2 → 3'],
   ['T3 Explore', 'What do the changed genes do together?', 'Explore relationships in a bipartite network; find items that share neighbours; highlight them back in the scatter plot', 'Views 4 → 2']],
  [2.0, 5.9, 6.6, 1.9])

# ---------- 4 Visualization ----------
H('4. Visualization')
P('**Layout.** A single scrolling page: purpose and questions → experiment primer (Figure 2) → "Follow the story" buttons → control bar (comparison, confidence cutoff, fold-change cutoff, gene search, reset) → four linked views in a 2 × 2 dashboard (Figures 1 and 3) → glossary → caveats → takeaway.')
FIG(RF / 'r2_primer.png', 16.0, 'Figure 2. The experiment primer: each step is drawn as a scene (defeat and divider, social-interaction arena, sampling times and regions, sequencing) so a lay reader can see what was done before reading any chart.')
T([['View', 'Marks and channels', 'Why this design', 'Interaction'],
   ['1 · When and where?', 'Grid cells: position = region (row) × time (column); sequential lightness + printed number = count of changed genes; shared scale; night columns shaded. A rotating see-through 3D brain marks SCN and Hb.', 'Eight counts are compared at a glance; printed numbers mean colour is never the only cue. Most readers do not know where a "clock region" is, so the brain gives location meaning.', 'Click or keyboard-select a cell (or a brain region) to set the context; drag to turn the brain; tooltips give n and counts.'],
   ['2 · Which genes?', f'One point per gene (Canvas, ~16k): y = log2 fold change (up-regulated on top), x = −log10 adjusted p; hue = red up / blue down / grey not changed; dashed cutoffs, tinted zones, selection ring.', 'A volcano shows "how big" and "how sure" together. Turned sideways because lay readers expect up = more (instructor feedback).', 'Hover (nearest point); click or use the top-gene buttons to select a gene; download the table as CSV.'],
   ['3 · One gene through the day', 'Every mouse as a point: x = time (ordinal), y = normalized count (linear); colour + shape = group; mean lines with distinct dash patterns; night shading.', 'Shows individual variation, not only averages. Linear counts are easier to read than logs; the axis is zoomed but carries a break mark and a caption.', 'Hover a mouse for its ID and value; the selected gene persists when the context changes.'],
   ['4 · What do genes do?', f'Bipartite node-link (required complex layout): gene circles (red/blue) ↔ named process boxes; edge = annotation membership; edge width = evidence (experimental / inferred / indirect: {strength.get(3, 0):,} / {strength.get(2, 0):,} / {strength.get(1, 0):,} edges).', 'A fixed two-column layout is stable and readable (a force layout kept moving). Edge width shows how directly a gene is linked, without implying causation.', 'Click a gene → View 3; click a process → its genes are outlined in View 2.']],
  [2.3, 5.5, 5.1, 4.5], 8)
FIG(FIG3, 17.2, 'Figure 3. Linked state after the guided story: View 3 follows Kcnk2 in every mouse (zoomed linear axis with break mark); View 4 shows the selected process "regulation of membrane potential", whose genes are also outlined in View 2.')
P(f'**Linking.** One shared state object (region, time, comparison, cutoffs, gene, process) drives every view. Selecting a cell or brain region updates Views 2–4; selecting a gene updates Views 3–4 and survives context changes; selecting a process highlights its members in View 2; Reset restores the default. Changing the cutoffs only re-sorts stored results. The guided story sets this state in three steps and explains what to look at. Example: in SCN at ZT16, "{t0["name"]}" contains {t0["overlap_count"]} changed genes where chance predicts about {EXP:.0f}.')
FIG(RF / 'r4_takeaway.png', 13.5, 'Figure 4. The closing takeaway: three facts computed live from the exported results, followed by the caveats (one study, male mice, 3–5 per group).')
P('**Accessibility.** All controls are keyboard-operable; groups use shape and dash as well as colour; technical words carry hover definitions; the layout works at 390 px phone width. Automated Playwright tests cover all 24 comparisons, every linked transition, empty states and three screen widths.')

# ---------- 5 Reflection ----------
H('5. Reflection')
H('5.1 How the project developed from the proposal', 2)
T([['Stage', 'What changed', 'Why'],
   ['Initial discussion proposal (Nov 23)', 'Four linked views for biology undergraduates: standard volcano, log-scale profile, network labelled by GO IDs. (An even earlier plan covered only SCN at ZT16.)', 'We started from what the analysis produces and what a biology student would expect.'],
   ['Full coverage + label audit', 'Expanded to both regions, all four times and three groups (24 comparisons); resolved two label problems with content evidence.', 'The question is about where and when, so a single context could not answer it; wrong labels would silently corrupt every view.'],
   ['General-audience revision (Nov 23)', 'Plain-language primer, hover glossary, worded axes, process names instead of IDs, three-step guided story.', 'A review against the guideline showed the site was unreadable without biology training, and the presentation is peer-rated by classmates.'],
   ['Instructor meeting (Nov 24)', 'Detailed primer scenes; 3D brain locator; sideways volcano (up on top); linear zoomed profile with break mark; red/blue genes and evidence-weighted edges; closing takeaway.', 'Professor Gu found the icons abstract, the regions unplaceable, left/right unintuitive and logs hard to read, and asked for a memorable ending. Edge widths were added only after we confirmed GO evidence codes support them.'],
   ['Presentation preparation (Dec 6)', 'Purpose line with the three questions at the top; website-only 7-minute walkthrough.', 'The instructor advised presenting from the site and starting with who it is for.']],
  [3.3, 7.4, 6.7], 8)
H('5.2 How our visualization goals changed', 2)
P('Our goal moved from **"let biology students inspect an analysis"** to **"let anyone understand and check one finding"**. That changed what "correct" meant. A standard volcano plot and a log axis are correct for experts but misread by lay readers, so we chose sideways and linear encodings, then added safeguards so simplicity would not become distortion: the break mark and caption on the zoomed axis, every individual mouse shown, missing values never drawn as zero, and network edges described as membership rather than regulation. We also moved from a neutral tool towards a **guided story with a takeaway**, while keeping free exploration for readers who want it. Two planned items were dropped: a PCA view (kept as offline QC because it did not serve a reader task) and a formal user study (not done for lack of time).')
H('5.3 How our technical goals changed', 2)
B('**Still static and buildless, as planned.** All inference stays offline; the browser loads chunked JSON. We added a Canvas layer for the 16k-point volcano to keep interaction smooth.')
B('**3D without a library.** We rendered the brain as a Canvas point cloud (union of ellipsoids) instead of adding three.js, keeping the site dependency-free and usable offline. The trade-off: it is a schematic, not an atlas mesh, and the page says so.')
B('**New data step.** Evidence-weighted edges needed an extra R export of GO evidence codes and a script that writes three strength levels into the network files. Enrichment results were not changed.')
B('**Deployment and demo reliability.** GitHub Pages deploys failed intermittently ("artifact not found"), so we upgraded the Pages actions and added one automatic retry. A stale local demo caused by browser caching led to a no-cache local server and versioned asset links.')
B('**Testing grew with the features.** The Playwright suite now checks the brain click, sideways volcano, zoomed axis, edge widths and takeaway numbers, alongside statistical validation of all 24 comparisons.')
H('5.4 What we learned, challenges, and next steps', 2)
P('**Learned.** Designing for non-experts is mostly about removing hidden assumptions (where is the SCN? what does "up" mean?) without hiding uncertainty. A single shared state made four views easy to link and to test. Data checks mattered as much as design: two mislabelled samples would have changed every chart. **Challenges.** Balancing readability against accuracy (zooming an axis, naming processes); fitting a 3D locator into a static site; and unreliable deployment close to the deadline. We also learned to re-check our own claims: our Genomics analysis later showed that most "resilient-only" genes move the same way in susceptible mice at about a third of the size, so the 22-fold difference in changed-gene counts overstates the biological difference. With more time we would add this caveat to the takeaway. **Next steps:** a task-based study with non-biologist readers; a time × phenotype interaction model; an atlas-based brain mesh; and a more compact network layout on phones.')
H('Team and AI assistance', 2)
P(f'Main responsibilities: **Yixuan Du**: experiment framing, primer content, integration and presentation; **Jinyu Zheng**: RNA-seq analysis and data interpretation; **Yi Yao**: D3 views, interaction and deployment. OpenAI Codex helped draft the data pipeline, D3 code and tests; Anthropic Claude helped with the plain-language revision, feedback changes, documents and slides. We reviewed, tested and can explain all of it; details are in AI_USAGE.md. The same public dataset is also used in our Genomics course with both instructors\' approval (Cross_Course_Statement.pdf). Libraries: D3.js 7.9.0, DESeq2, Bioconductor annotation packages.')

out = D / 'Final_Report.docx'; doc.save(out)
pdf = out.with_suffix('.pdf')
ps = f"$w=New-Object -ComObject Word.Application;$w.Visible=$false;$d=$w.Documents.Open('{out}',$false,$true);$d.SaveAs([ref]'{pdf}',[ref]17);Write-Output ('pages: ' + $d.ComputeStatistics(2));$d.Close([ref]$false);$w.Quit()"
print(subprocess.run(['powershell', '-NoProfile', '-Command', ps], capture_output=True, text=True, timeout=300).stdout.strip())
print('wrote', out, 'and', pdf)
