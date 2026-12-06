"""Convert the simple Markdown used in docs/ (headings, tables, lists, quotes, **bold**, *italic*, `code`) to Word.

Usage: python scripts/md_to_docx.py docs/A.md [docs/B.md ...] [--pdf]
--pdf also exports a PDF through Microsoft Word (Windows), so the PDF matches the .docx exactly.
"""
import re, subprocess, sys
from pathlib import Path
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Cm

TEAL = RGBColor(0x00, 0x7F, 0x79)


def inline(par, text, italic=False, color=None, size=None):
    for tok in re.split(r'(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)', text):
        if not tok:
            continue
        if tok.startswith('**'):
            r = par.add_run(tok[2:-2]); r.bold = True
        elif tok.startswith('*'):
            r = par.add_run(tok[1:-1]); r.italic = True
        elif tok.startswith('`'):
            r = par.add_run(tok[1:-1]); r.font.name = 'Consolas'
        else:
            r = par.add_run(tok)
        if italic: r.italic = True
        if color: r.font.color.rgb = color
        if size: r.font.size = Pt(size)


def convert(md_path):
    lines = Path(md_path).read_text(encoding='utf-8').splitlines()
    doc = Document(); sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    for side in ('left_margin', 'right_margin'): setattr(sec, side, Cm(2.0))
    sec.top_margin = sec.bottom_margin = Cm(1.8)
    st = doc.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(10.5)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft JhengHei')
    st.paragraph_format.space_after = Pt(4)
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                cells = [c.strip() for c in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-{3,}:?', c) for c in cells): rows.append(cells)
                i += 1
            t = doc.add_table(rows=len(rows), cols=len(rows[0])); t.style = 'Table Grid'
            for r, row in enumerate(rows):
                for c, v in enumerate(row):
                    cell = t.cell(r, c); cell.text = ''
                    inline(cell.paragraphs[0], f'**{v}**' if r == 0 and v else v, size=9.5)
            doc.add_paragraph(); continue
        if line.startswith('# '):
            doc.add_heading(line[2:], 0)
        elif line.startswith('## '):
            doc.add_heading(line[3:], 1)
        elif line.startswith('### '):
            doc.add_heading(line[4:], 2)
        elif line.strip() == '---' or not line.strip():
            pass
        elif line.startswith('> '):
            p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(0.6)
            inline(p, line[2:], italic=True, color=TEAL)
        elif re.match(r'^\s*[-*] ', line):
            level = (len(line) - len(line.lstrip())) // 2
            p = doc.add_paragraph(style='List Bullet 2' if level else 'List Bullet')
            inline(p, re.sub(r'^\s*[-*] ', '', line))
        elif re.match(r'^\s*\d+\. ', line):
            level = (len(line) - len(line.lstrip())) // 3
            p = doc.add_paragraph(style='List Number 2' if level else 'List Number')
            inline(p, re.sub(r'^\s*\d+\. ', '', line))
        else:
            inline(doc.add_paragraph(), line.rstrip())
        i += 1
    out = Path(md_path).with_suffix('.docx'); doc.save(out)
    return out


def to_pdf(docx_paths):
    cmds = ['$w=New-Object -ComObject Word.Application;$w.Visible=$false']
    for d in docx_paths:
        d = Path(d).resolve(); pdf = d.with_suffix('.pdf')
        cmds.append(f"$d=$w.Documents.Open('{d}',$false,$true);$d.SaveAs([ref]'{pdf}',[ref]17);$d.Close([ref]$false)")
    cmds.append('$w.Quit()')
    subprocess.run(['powershell', '-NoProfile', '-Command', ';'.join(cmds)], check=True, timeout=300)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--pdf']
    outs = [convert(a) for a in args]
    for o in outs: print('wrote', o)
    if '--pdf' in sys.argv:
        to_pdf(outs); print('PDF exported via Word')
