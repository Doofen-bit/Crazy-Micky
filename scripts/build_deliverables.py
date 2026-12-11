"""Create bounded report/proposal PDFs, editable Word files and figures (slides: build_presentation.py)."""
from pathlib import Path
import json, textwrap
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Image,Table,TableStyle,KeepTogether
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from docx import Document
from docx.shared import Inches,Pt
from pptx import Presentation
from pptx.util import Inches as PI,Pt as PP
from pptx.dml.color import RGBColor
from reportlab.pdfgen import canvas
from reportlab.graphics.shapes import Drawing,Rect,String,Line,Polygon
from PIL import Image as PILImage

ROOT=Path(__file__).resolve().parents[1];D=ROOT/'docs';F=D/'figures';F.mkdir(exist_ok=True)
URL='https://doofen-bit.github.io/Crazy-Micky/'
REPO='https://github.com/Doofen-bit/Crazy-Micky'
overview=pd.read_csv(ROOT/'results/overview.csv');overview['DEGs']=overview.up+overview.down
samples=pd.read_csv(ROOT/'results/samples.csv')
df=pd.read_csv(ROOT/'results/contrasts/SCN_zt16_resilient_vs_control.csv')
gene=df.loc[df.symbol=='Kcnk2'].iloc[0]
norm=pd.read_csv(ROOT/'results/normalized_counts.csv',index_col=0)
net=json.loads((ROOT/'site/data/networks/SCN_zt16_resilient_vs_control.json').read_text())
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#142c40','text.color':'#142c40'})
fig,ax=plt.subplots(figsize=(8,3.2),layout='constrained')
matrix=overview[overview.contrast=='resilient_vs_control'].pivot(index='region',columns='zt',values='DEGs').loc[['SCN','Hb'],[4,10,16,22]]
im=ax.imshow(matrix.values,cmap='GnBu',vmin=0,vmax=matrix.values.max(),aspect='auto')
for i in range(2):
 for j in range(4):ax.text(j,i,str(matrix.iloc[i,j]),ha='center',va='center',fontsize=21,weight='bold',color='white' if matrix.iloc[i,j]>500 else '#142c40')
ax.set_xticks(range(4),['ZT4','ZT10','ZT16','ZT22']);ax.set_yticks(range(2),['SCN','Hb']);ax.set_title('Resilient vs control: passing genes at common cutoffs',loc='left',pad=15)
fig.colorbar(im,ax=ax,label='DEG count',shrink=.8);fig.savefig(F/'context-summary.png',dpi=220);fig.savefig(F/'context-summary.pdf');plt.close(fig)
fig,ax=plt.subplots(figsize=(8,3.7),layout='constrained')
for ph,co,marker,offset in [('control','#596b85','o',-.18),('resilient','#007f79','^',0),('susceptible','#c25532','s',.18)]:
 means=[]
 for j,t in enumerate([4,10,16,22]):
  ss=samples[(samples.region=='SCN')&(samples.zt==t)&(samples.phenotype==ph)]
  vals=norm.loc[gene.ensembl_id,ss.sample_id_analysis].to_numpy()
  ax.scatter(j+offset+np.linspace(-.045,.045,len(vals)),np.log2(vals+1),s=28,c=co,marker=marker,alpha=.75)
  means.append(np.log2(vals.mean()+1))
 ax.plot(np.arange(4)+offset,means,c=co,ls={'control':'-','resilient':'--','susceptible':':'}[ph],label=ph.title())
ax.set_xticks(range(4),['ZT4','ZT10','ZT16','ZT22']);ax.set_ylabel('log2(normalized count + 1)');ax.set_ylim(0,None);ax.legend(ncol=3,frameon=False,loc='lower center');ax.set_title('Kcnk2 in SCN: individual samples and group means',loc='left')
fig.savefig(F/'kcnk2-profile.png',dpi=220);fig.savefig(F/'kcnk2-profile.pdf');plt.close(fig)

styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='BodyX',fontName='Helvetica',fontSize=10.1,leading=14.3,textColor=colors.HexColor('#233c4d'),spaceAfter=8))
styles.add(ParagraphStyle(name='HeadX',fontName='Helvetica-Bold',fontSize=16,leading=20,textColor=colors.HexColor('#103f59'),spaceAfter=12))
styles.add(ParagraphStyle(name='SubX',fontName='Helvetica-Bold',fontSize=11.5,leading=15,textColor=colors.HexColor('#007f79'),spaceBefore=10,spaceAfter=5))
styles.add(ParagraphStyle(name='SmallX',fontName='Helvetica',fontSize=8.3,leading=11.5,textColor=colors.HexColor('#536b7c'),spaceAfter=6))
styles.add(ParagraphStyle(name='TitleX',fontName='Times-Roman',fontSize=29,leading=32,textColor=colors.HexColor('#142c40'),spaceAfter=14))
def p(text,style='BodyX'):return Paragraph(text,styles[style])
def img(path,width=475,maxheight=300):
 w,h=PILImage.open(path).size;scale=min(width/w,maxheight/h);return Image(str(path),width=w*scale,height=h*scale)
def table(data,widths=None):
 t=Table([[p(str(x),'SmallX') for x in row] for row in data],colWidths=widths,hAlign='LEFT')
 t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e7f0f3')),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,-1),.3,colors.HexColor('#dce4eb')),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),5)]));return t
def footer(c,doc):
 c.setStrokeColor(colors.HexColor('#dce4eb'));c.line(48,42,A4[0]-48,42);c.setFont('Helvetica',8);c.setFillColor(colors.HexColor('#536b7c'));c.drawString(48,28,'STRESS ATLAS | Information Visualization | Fall 2026');c.drawRightString(A4[0]-48,28,str(doc.page))
def diagram():
 d=Drawing(495,150)
 for x,y,title,lines in [(0,80,'CONTEXT OVERVIEW + 3D BRAIN',['region x time / printed DEG counts','Click cell or brain region: set context']), (260,80,'SIDEWAYS VOLCANO',['up/down (log2FC) x confidence','Click point: select gene']), (0,0,'TIME PROFILE',['Every mouse + group means, linear','Zoomed axis with break mark']), (260,0,'GENE-GO NETWORK',['Red/blue genes - process boxes','Edge width = evidence strength'])]:
  d.add(Rect(x,y,235,66,rx=5,fillColor=colors.HexColor('#eef5f7'),strokeColor=colors.HexColor('#ccdce3')))
  d.add(String(x+12,y+48,title,fontName='Helvetica-Bold',fontSize=10,fillColor=colors.HexColor('#007f79')))
  for j,line in enumerate(lines):d.add(String(x+12,y+30-j*14,line,fontName='Helvetica',fontSize=9,fillColor=colors.HexColor('#233c4d')))
 for x1,y1,x2,y2 in [(235,113,258,113),(117,80,117,66),(377,80,377,66)]:
  d.add(Line(x1,y1,x2,y2,strokeColor=colors.HexColor('#007f79'),strokeWidth=1.5))
 d.add(String(170,70,'shared selections',fontName='Helvetica',fontSize=8,fillColor=colors.HexColor('#536b7c')))
 return d
def write_pdf(name,pages):
 flow=[]
 for i,page in enumerate(pages):
  if i:flow.append(PageBreak())
  flow.extend(page)
 SimpleDocTemplate(str(D/name),pagesize=A4,rightMargin=48,leftMargin=48,topMargin=42,bottomMargin=55).build(flow,onFirstPage=footer,onLaterPages=footer)
team='Yixuan Du (yd2927) · Yi Yao (yy5075) · Jinyu Zheng (jz6539)'
links=f'Repository: <link href="{REPO}" color="#007f79">{REPO}</link><br/>GitHub Pages: <link href="{URL}" color="#007f79">{URL}</link>'
status='Updated 24 November 2026 after the instructor discussion; feedback is incorporated in 4.4. Team review and personal reflection revision remain required before final submission.'
tasks=[['Task / audience','Successful use'],['Compare contexts','A non-biologist finds the brain region and time of day with the most changed genes, while checking how many mice each box compares.'],['Inspect a candidate','Select a gene; inspect direction, adjusted p-value and every individual sample across four times.'],['Explore relationships','Select a GO process to see its annotated genes highlighted in the volcano; distinguish membership from enrichment.']]
design=[['View','Encoding and linked behavior'],['Context overview','Region rows × time columns; lightness plus printed counts; shared scale. A see-through rotating 3D mouse-brain sketch marks where the SCN and habenula sit; clicking a region or a cell changes the context, retaining the gene.'],['Volcano','Turned sideways for lay readers: y = log2FC (up-regulated at the top, red; down-regulated at the bottom, blue), x = −log10 p-adj (more confident to the right). Cutoff lines, tinted zones and a selection ring add noncolor cues. Canvas handles ~16k genes; D3 provides scales and picking.'],['Time profile','Linear normalized counts (not log) on a y-axis zoomed to the data range, with an explicit axis-break mark. Individual animals use color + shape; group means use distinct line styles. No animal trajectories or inferred rhythm.'],['Gene–GO network','Deterministic bipartite node-link layout; genes red (up) or blue (down), rectangles are named processes. Edge width = annotation evidence: experimental (thick), inferred (medium), indirect via a sub-process (thin). A process click highlights its genes in the volcano. Bounded to 5 terms and 30 genes.'],['Plain-language layer','Illustrated primer (attack and divider; social-interaction arena; sampling times; sequencing); hover glossary; worded axes and day/night bands; three guided-story buttons; a closing takeaway with three data-derived facts. The page runs from simple to detailed.']]
report=[]
report.append([p('Stress, across time.','TitleX'),p('An interactive RNA-seq explorer','HeadX'),p(team),p(links,'SmallX'),p(status,'SmallX'),p('1. Problem, data and audience','SubX'),p('Stress-associated expression can vary with brain region and sampling time. We built a static D3 application for a general audience (classmates, science-curious readers and new lab members with little biology background) to compare contexts, inspect individual variability, and explore functional annotations. A plain-language layer (an illustrated experiment primer, hover glossary and three-step guided story) explains the biology before any chart is used. The interface supports investigation rather than making mechanistic or clinical claims.'),p('The public Narain et al. (2024) mouse dataset covers SCN and habenula (Hb), ZT4/10/16/22, and control/resilient/susceptible phenotypes. The supplied 180.4 MB archive contains 96 count files × 46,603 Ensembl genes. There are 11,159 genes with zero counts across all raw samples. After three documented exclusions, 93 tissues from 47 animals remain; all 24 region/time/phenotype cells are represented.'),p('Relevant fields: Ensembl ID (key), count (integer), region and phenotype (categorical), ZT (ordered sampling time), animal ID (pairing), source and corrected sample IDs (provenance), log2FC and adjusted p-value (model outputs). Group sizes are 3–5. Data are released under CC BY 4.0.'),p('2. Three user tasks','SubX'),table(tasks,[112,385]),p('3. Preparation that changes interpretation','SubX'),p('C01_E1 keeps the corrected raw ZT4 label, ignoring a stale processed ZT10 header. A15_A requires one analysis-only region swap: author-normalized columns match the opposite raw file across 35,364 genes with relative reconstruction error below 5 × 10<super>-15</super>. Source files remain immutable. Exclusions: L1R-E05_5, S1R-E05_5 and L2S-E05_1. Complete suffixes identify animals; different sampling times are different animals.')])
report.append([p('4. Four distinct, linked views','HeadX'),table(design,[95,402]),Spacer(1,12),img(D/'view-overview.png',width=245,maxheight=135),p('Actual final overview, default resilient/control comparison. All view screenshots and the responsive dashboard are included as separate PNG files. Numeric counts make the heatmap readable without relying on color alone.','SmallX'),p('Why this design','SubX'),p('A dashboard keeps context, gene evidence and annotations simultaneously available. A volcano alone conceals sample variability; a ranked bar chart alone conceals the joint distribution of effect and statistical evidence. The profile uses individual points instead of smooth curves or animal trajectories. A deterministic two-column network avoids unstable force-layout motion and has explicit membership semantics. Sparse network labels are supplemented by tooltips, keyboard focus and full process buttons.'),p('Interaction trace','SubX'),p('SCN/ZT16 cell → load its prepared contrast/network → click Kcnk2 → update all 47 SCN expression points and selection marks → select a process → highlight its annotated volcano points → switch Hb context while preserving the gene → reset to SCN/ZT16, resilient/control, .05/.5, no gene or process selected.'),p('Accessibility and empty states','SubX'),p('HTML controls, keyboard-activatable cells/nodes, visible focus, group shapes/line patterns, printed values, tooltips, and responsive layouts support exploration. Null adjusted p-values are omitted from the y-axis with a count. A filtered-out gene can still show expression. No-DEG and annotation-only states are explicit; a no-GO response is tested separately. A human accessibility/usability study has not been conducted.')])
report.append([p('5. Implementation and statistical contract','HeadX'),p('Read-only data audit → R/DESeq2 models → Python annotation/enrichment/export → relative JSON assets → D3 scales, Canvas volcano and SVG views → shared state and coordinated updates. Source modules: prepare_inputs.py, verify_label_provenance.py, run_analysis.R, export_site.py, app.js, styles.css and index.html. A rendered R Markdown workbench explains and displays the actual results.'),p('Eight models, 24 contrasts','SubX'),p('Classroom filtering is retained: any phenotype median raw count ≥10 within a region/time stratum. DESeq2 median-ratio factors are estimated across all included times within each region, then reused in each ~phenotype stratum model and expression profile. Each fit contains three phenotypes and yields three explicit contrasts. Effects are unshrunken; positive log2FC favors the first named group. Independent filtering uses α=.05 and retains NA values. Default exploration uses p-adj&lt;.05 and |log2FC|&gt;.5, unlike the classroom .1/1 defaults. Changing website cutoffs does not rerun independent filtering or model fitting.'),p('GO Biological Process','SubX'),p('org.Mm.eg.db 3.23.0 and GO.db 3.23.1 supply Ensembl and inherited GOALL BP membership. Python/SciPy implements one-sided hypergeometric tests with BH correction across all eligible terms per contrast, including zero overlaps. Background = GO-mapped genes with finite p-adj; foreground = those passing .05/.5. Eligible term sizes are 10–500 background genes. Enrichment remains fixed when exploration cutoffs change. Terms absent at q&lt;.05 trigger an annotation-only fallback, never invented enrichment.'),p('Verification and performance','SubX'),table([['Check','Observed result'],['Scientific invariants','96 raw files aligned; 93 included samples; unique IDs; full-rank models; all reverse contrasts negate log2FC and preserve p-values; normalized-mean signs agree.'],['Export validation','All normalized values reconstructed from raw counts/size factors; all 24 filters independently reconstructed; every exported contrast value and NA checked; GO p-values and BH verified.'],['Browser QA','Chromium: 24 contexts, linked selection, process clear, gene search, reset, CSV download, no-DEG/NA/no-selection/no-GO states. No JS errors or failed requests.'],['Delivery','Initial assets: 3.66 MB uncompressed; complete static site: ~88.5 MB. Expression chunks contain 256 genes and load on demand. 1440, 1366 and 390 px layouts verified.']],[110,387]),p('Limits of the checks: automated QA is not human user testing; no new biological experiment was performed. The code uses no browser-side statistical fitting.','SmallX')])
report.append([p('6. Demonstration findings and boundaries','HeadX'),img(F/'context-summary.png',maxheight=200),p('At common .05/.5 cutoffs, resilient/control yields SCN counts 9, 0, 779, 0 and Hb counts 24, 0, 225, 1 across ZT4/10/16/22. This is a property of our declared reanalysis, not an exact replication of the paper. The table of finite adjusted p-values is essential: available test counts differ across contexts.'),img(F/'kcnk2-profile.png',maxheight=205),p(f'Kcnk2 is a demonstration candidate in SCN/ZT16: log2FC={gene.log2FoldChange:.3f}, p-adj={gene.padj:.3g}. Inspecting the points shows how the group means relate to individual samples. In this context, {net["total_enriched"]} BP terms pass q&lt;.05; regulation of membrane potential has 63 foreground members and q={net["terms"][0]["padj"]:.3g}. GO terms overlap hierarchically and are not independent mechanisms.'),p('Interpretation limits','SubX'),p('Significance at one time but not another is not a formal time-by-phenotype interaction. Four time points do not prove rhythmicity. Small unequal n, male-only animals, bulk tissue composition, possible unmodeled batch effects and a single dataset limit generalization. Two brain regions from one animal are paired; no cross-region inferential model is fit. Normalization is within region, so between-region profiles should not be treated as absolute abundance comparisons.')])
report.append([p('7. Changes, responsibilities and reflection','HeadX'),p('Changes from the proposal','SubX'),p('The four-view D3 plan and full eligible coverage were retained. Metadata uncertainty was replaced by reproducible content matching. A15_A is corrected once and C01_E1 uses raw ZT4. Three-group stratum models and region-wide factors make analysis/export semantics explicit. Public GO BP replaced dependence on commercial pathway software. A bounded deterministic bipartite network and annotation fallback prevent empty enrichment from being represented as a discovery. Chunked assets meet the planned initial-load target. After a review for general audiences we added the plain-language layer (primer, glossary, guided story, worded axes, process names). The Nov 24 instructor discussion led to detailed primer scenes, a 3D brain locator, a sideways volcano (up on top), a linear zoomed profile axis, red/blue and evidence-weighted network edges, and a closing takeaway. Statistics were unchanged.'),p('AI and team responsibilities','SubX'),table([['Component','AI assistance / human responsibility'],['Data and statistics','Codex drafted audit/model/export/check scripts. Du and Zheng should review label evidence, normalization, contrasts, denominators and biological interpretation.'],['D3 and interaction','Codex implemented and tested the interface. Yao and the team should review encodings, accessibility, interactions and deployment.'],['Writing and presentation','Codex drafted the report and proposal; Claude revised the site for general audiences and drafted the slides and speaker script. All members must revise wording, add their own reflection, rehearse and understand the code. These are responsibilities, not claims of completed member work.']],[111,386]),p('Reflection: implementation observations; personal revision required','SubX'),p('The largest challenge was preserving meaning across data layers: filenames were insufficient evidence for sample identity, and missing adjusted p-values could not be treated as zeros. Content-level checks resolved the region swap. Linked visualization also required separating exploratory thresholds from precomputed enrichment. Inspecting individual samples made the volcano less easy to overinterpret. With more time, we would run a task-based study with non-biologist readers, review color/keyboard accessibility with users, add batch sensitivity analysis, and consider a preregistered interaction model. This paragraph summarizes implementation experience; each team member should replace or extend it with their own learning before submission.'),p('Submission schedule','SubX'),p('Nov 24: planned instructor discussion (not claimed completed). Nov 25: proposal. Dec 6: public visualization deadline. Dec 7 or 9: all members present. Dec 11: final report, source and public link. Public URL and repository are on page 1; publication is independently checked in audit/deployment.json.'),p('References and credits','SubX'),p('[1] Narain et al. (2024). Translational Psychiatry 14, 407. doi:10.1038/s41398-024-03100-w. [2] GIN data, doi:10.12751/g-node.jj57l9 (CC BY 4.0). [3] Love, Huber & Anders (2014), DESeq2. doi:10.1186/s13059-014-0550-8. [4] Bioconductor org.Mm.eg.db / GO.db, versions and source metadata archived. [5] D3.js 7.9.0, d3js.org (ISC). [6] Local gb_RNAseq_student.Rmd, Genomics and Bioinformatics classroom code. [7] OpenAI ChatGPT/Codex, https://chatgpt.com/; assisted implementation, verification and drafting. [8] Anthropic Claude; plain-language revision, slides and script. No article figures reused.','SmallX')])
# Final report is now written in Word by scripts/build_final_report.py (docs/Final_Report.docx/.pdf).

proposal=[
[p('Stress, across time.','TitleX'),p('Information Visualization proposal','HeadX'),p('4.1 Basic information and overview','SubX'),p(team),p(links,'SmallX'),p('A D3 visual analysis application for a general audience with no biology background to investigate stress-associated gene expression across brain regions and sampling times. The four-view prototype is implemented; this updated proposal records the plan and current evidence for instructor discussion, not instructor approval.'),p('4.2 Data and preparation','SubX'),p('Narain et al. (2024), doi:10.1038/s41398-024-03100-w; public CC BY 4.0 data at doi.gin.g-node.org/10.12751/g-node.jj57l9/. The 180.4 MB supplied archive includes 96 gene-count files with 46,603 Ensembl rows each. Main fields are integer counts, sample/animal ID, categorical region/phenotype, ordered ZT, and model statistics. All counts are nonnegative integers and gene order is identical; 11,159 genes are globally zero.'),p('The complete scope is SCN/Hb × ZT4/10/16/22 × control/resilient/susceptible. Three author exclusions leave 93 tissues, 47 animals and n=3–5 per cell. C01_E1 uses corrected ZT4. A15_A is mapped once to opposite analysis regions based on full-gene content matching. Raw and classroom files remain unchanged. Prepared DESeq2 contrasts and region-normalized gene chunks are used by the browser; NA remains missing.'),p('Known limitations: small male-mouse bulk-tissue dataset; tissue composition and possible batch effects; paired brain regions; different animals across times; changing tested universes. Annotation is not regulation, and a time profile is not proof of rhythmicity.'),p('4.3 Usage scenario and tasks','SubX'),p('A classmate with no biology background hears that ‘stress changes the brain at night’ and wants to check it. They read the 30-second experiment primer, compare contexts, choose a gene, inspect its individual mice, and see which processes the changed genes share; hover definitions explain each term. Successful use: stating which groups, region and time they compared, how many mice, and what the result can and cannot show.'),table(tasks,[112,385])],
[p('4.4 Visualization design and sketches','HeadX'),table(design,[95,402]),Spacer(1,10),diagram(),p('Annotated layout sketch (schematic; no data values). Core: four linked views, brain locator, search/reset, individual samples, keyboard access, honest empty states. Optional: user testing, batch sensitivity.','SmallX'),p('Instructor feedback (Nov 24) and our response','SubX'),p('(1) Abstract primer icons → detailed defeat and social-test scenes. (2) Region locations unclear → 3D brain locator. (3) Left/right volcano unintuitive → up-regulated on top. (4) Log axis hard to read → linear, zoomed axis with break mark. (5) Network → red/blue direction, edge width from GO evidence codes. (6) Memorable ending → closing takeaway.'),p('Encoding and alternative','SubX'),p('Position supports effect/significance comparison; hue plus shape and line style identifies phenotypes; lightness plus counts compares contexts. A node-link diagram meets the complex-layout requirement. We keep the standard volcano as the alternative: experts expect it, but our audience reads up = more. A zoomed linear axis exaggerates small differences, so we mark the break and state it in the caption. A fixed bipartite layout is easier to read than a moving force layout.'),p('Linked interaction','SubX'),p('Cell or brain region → volcano, profile, network update. Gene → profile and network. Process → its genes outlined in the volcano. Context change keeps the gene; Reset restores the default.')],
[p('4.5 Implementation design','HeadX'),p('<b>Raw counts + label evidence</b><br/>↓ prepare_inputs.py / verify_label_provenance.py<br/><b>R: DESeq2 + mouse annotation</b><br/>↓ run_analysis.R<br/><b>Python: GO hypergeometric/BH + chunked exports</b><br/>↓ export_site.py<br/><b>D3 application: shared state → overview / volcano / profile / network</b><br/>↓ GitHub Actions → public static GitHub Pages'),p('The browser consumes relative JSON assets. It does not fit models. Eight region/time three-group fits provide 24 contrasts. First load is ~3.66 MB; 256-gene expression chunks are cached on demand. app.js owns state and render functions; index.html/styles.css own layout and accessible controls. Model and browser checks are stored in audit/.'),p('4.6 AI and team responsibilities','SubX'),table([['Component','AI assistance','Team review'],['Audit / R / export','Draft parsing, statistical calls and checks','Du / Zheng: verify counts, labels, contrast directions, NA and annotation background'],['D3 / state / UI','Draft render/event code and test transitions','Yao / team: justify encodings; inspect values and accessibility'],['Documents / demo','Draft report, proposal, slides and notes','All: revise in own voice, understand code, contribute personal reflection']],[95,175,227]),p('4.7 Team responsibilities and schedule','SubX'),p('Proposed ownership: Du — questions, metadata, overview and integration; Zheng — classroom analysis adaptation and expression view; Yao — frontend architecture, volcano/network and deployment. Presentation roles: Du — the experiment and research question; Zheng — RNA-seq and GO analysis; Yao — visualization design, live interaction and course requirements. These assignments do not imply already-completed individual contributions.'),table([['Milestone','Plan / status'],['Nov 23–25','Implementation snapshot prepared; instructor discussion held Nov 24; six feedback items implemented; proposal revised for Nov 25.'],['By Dec 6','Review scientific choices, conduct team acceptance testing, publish and verify public GitHub Pages.'],['Dec 7 / 9','All members demonstrate tasks and justify design; rehearse failure/empty states.'],['By Dec 11','Revise reflection and final report (≤5 pages); submit report, source code and public URL.']],[105,392]),p('AI disclosure: OpenAI Codex assisted auditing, implementation, checks and drafts; Anthropic Claude assisted the plain-language revision, slides and script. External resources: Narain/GIN data, DESeq2, Bioconductor mouse GO annotations, D3.js 7.9.0 and local classroom code.','SmallX')]
]
write_pdf('Proposal_Updated.pdf',proposal)

# Editable Word versions mirror the PDF flowables one-to-one: headings, rich text, real tables,
# screenshots/figures and the layout sketch (rendered to PNG through a temporary PDF).
def flow_docx(name, pages):
 import re, html, tempfile
 import pymupdf
 from reportlab.graphics import renderPDF
 from reportlab.graphics.shapes import Drawing as RLDrawing
 from reportlab.platypus import Image as RLImage
 from docx.shared import RGBColor, Cm
 from docx.enum.text import WD_ALIGN_PARAGRAPH
 doc = Document(); sec = doc.sections[0]
 sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
 for side in ('left_margin', 'right_margin'): setattr(sec, side, Cm(1.7))
 sec.top_margin, sec.bottom_margin = Cm(1.5), Cm(1.9)
 normal = doc.styles['Normal']; normal.font.name = 'Calibri'; normal.font.size = Pt(10)
 normal.paragraph_format.space_after = Pt(4)
 fp = sec.footer.paragraphs[0]; fp.text = 'STRESS ATLAS | Information Visualization | Fall 2026'; fp.runs[0].font.size = Pt(8)
 tmp = Path(tempfile.mkdtemp())
 def runs(par, markup, size=None, color=None, bold=False):
  # Minimal inline-markup renderer for the ReportLab subset we use: <b>, <i>, <br/>, <link>, <font>.
  for tok in re.split(r'(<[^>]+>)', markup.replace('<br/>', '\n')):
   if not tok: continue
   if tok.startswith('<'):
    t = tok.lower()
    if t == '<b>': runs.b = True
    elif t == '</b>': runs.b = False
    elif t == '<i>': runs.i = True
    elif t == '</i>': runs.i = False
    elif t.startswith('<link'): runs.link = True
    elif t == '</link>': runs.link = False
    continue
   r = par.add_run(html.unescape(tok)); r.bold = bold or runs.b; r.italic = runs.i
   if size: r.font.size = Pt(size)
   if runs.link: r.font.color.rgb = RGBColor(0x00, 0x7F, 0x79); r.underline = True
   elif color: r.font.color.rgb = RGBColor.from_string(color)
 runs.b = runs.i = runs.link = False
 def emit(f, k=[0]):
  if isinstance(f, Paragraph):
   st = f.style.name
   if st == 'TitleX': doc.add_heading(re.sub('<[^>]+>', '', f.text), 0); return
   if st in ('HeadX', 'SubX'): doc.add_heading(html.unescape(re.sub('<[^>]+>', '', f.text)), 1 if st == 'HeadX' else 2); return
   par = doc.add_paragraph()
   if st == 'SmallX': runs(par, f.text, 8.5, '536B7C')
   else: runs(par, f.text)
  elif isinstance(f, Table):
   cells = f._cellvalues; t = doc.add_table(rows=len(cells), cols=len(cells[0])); t.style = 'Table Grid'
   for r_, row in enumerate(cells):
    for c_, v in enumerate(row):
     cell = t.cell(r_, c_); cell.text = ''
     items = v if isinstance(v, (list, tuple)) else [v]
     runs(cell.paragraphs[0], '<br/>'.join(getattr(x, 'text', str(x)) for x in items), 8.5, None, bold=(r_ == 0))
   if getattr(f, '_colWidths', None) and all(f._colWidths):
    for c_, wpt in enumerate(f._colWidths):
     for r_ in range(len(cells)): t.cell(r_, c_).width = Inches(wpt / 72)
   doc.add_paragraph()
  elif isinstance(f, RLImage):
   doc.add_picture(f.filename, width=Inches(f.drawWidth / 72)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
  elif isinstance(f, RLDrawing):
   k[0] += 1; pdf = tmp / f'd{k[0]}.pdf'; png = tmp / f'd{k[0]}.png'
   renderPDF.drawToFile(f, str(pdf)); pymupdf.open(pdf)[0].get_pixmap(dpi=220).save(png)
   doc.add_picture(str(png), width=Inches(f.width / 72))
  elif hasattr(f, '_content'):
   for g in f._content: emit(g)
 for i, page in enumerate(pages):
  if i: doc.add_page_break()
  for f in page: emit(f)
 doc.save(D / name)
flow_docx('Proposal_Updated_Editable.docx', proposal)

print('Created report, proposal, editable Word files and figures. Slides: scripts/build_presentation.py.')
