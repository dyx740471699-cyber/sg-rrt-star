"""
Generate a clean Chinese Word document from paper_chinese.md.
Single column, 宋体+Times New Roman, suitable for advisor review.
"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os, re

INPUT = os.path.join(os.path.dirname(__file__), '..', 'paper_chinese.md')
OUTPUT = os.path.join(os.path.dirname(__file__), '..', '论文_中文版_给导师.docx')

doc = Document()
for s in doc.sections:
    s.top_margin = Cm(2.5)
    s.bottom_margin = Cm(2.5)
    s.left_margin = Cm(2.5)
    s.right_margin = Cm(2.5)

def add_text(text, size=12, bold=False, align=None, font_cn='宋体', font_en='Times New Roman'):
    p = doc.add_paragraph()
    if align: p.alignment = align
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.name = font_en
    # Set East Asian font
    from docx.oxml.ns import qn
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = rPr.makeelement(qn('w:rFonts'), {})
        rPr.insert(0, rFonts)
    rFonts.set(qn('w:eastAsia'), font_cn)

with open(INPUT, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Process markdown to Word
in_table = False
table_lines = []

for line in lines:
    stripped = line.strip()

    # Title
    if stripped.startswith('# ') and '语义引导' in stripped:
        title = stripped[2:].replace('**', '')
        add_text(title, size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
        doc.add_paragraph()
        continue

    # Author
    if stripped.startswith('**') and '邓' in stripped:
        add_text(stripped.replace('**', ''), size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
        continue

    # Affiliation
    if stripped.startswith('*') and '湖南' in stripped:
        add_text(stripped.replace('*', ''), size=10, align=WD_ALIGN_PARAGRAPH.CENTER)
        add_text('Email: dyx740471699@gmail.com', size=10, align=WD_ALIGN_PARAGRAPH.CENTER)
        doc.add_paragraph()
        continue

    # Section headers
    if stripped.startswith('## '):
        title = stripped[3:].replace('**', '')
        add_text(title, size=14, bold=True)
        continue

    # Subsection headers
    if stripped.startswith('### '):
        title = stripped[4:].replace('**', '')
        add_text(title, size=12, bold=True)
        continue

    # Keywords
    if stripped.startswith('**关键词**'):
        text = stripped.replace('**', '')
        add_text(text, size=10)
        doc.add_paragraph()
        continue

    # Table rows
    if stripped.startswith('|'):
        table_lines.append(stripped)
        continue
    elif table_lines and not stripped.startswith('|'):
        # Flush table
        if len(table_lines) >= 2:
            # Skip separator row
            data_rows = []
            for tl in table_lines:
                cells = [c.strip() for c in tl.split('|')[1:-1]]
                if '---' not in ''.join(cells):
                    data_rows.append(cells)
            if data_rows:
                ncols = max(len(r) for r in data_rows)
                table = doc.add_table(rows=len(data_rows), cols=ncols)
                table.style = 'Table Grid'
                for ri, row in enumerate(data_rows):
                    for ci, cell_text in enumerate(row):
                        if ci < ncols:
                            cell = table.rows[ri].cells[ci]
                            cell.text = cell_text.replace('**', '')
                            for p in cell.paragraphs:
                                for r in p.runs:
                                    r.font.size = Pt(9)
                                    r.font.name = 'Times New Roman'
                                    from docx.oxml.ns import qn
                                    rPr = r._element.get_or_add_rPr()
                                    rFonts = rPr.find(qn('w:rFonts'))
                                    if rFonts is None:
                                        rFonts = rPr.makeelement(qn('w:rFonts'), {})
                                        rPr.insert(0, rFonts)
                                    rFonts.set(qn('w:eastAsia'), '宋体')
                doc.add_paragraph()
        table_lines = []
        if stripped:
            text = re.sub(r'\*\*(.*?)\*\*', r'\1', stripped)
            text = re.sub(r'\[(\d+)\]', r'[\1]', text)
            if len(text) > 10:
                add_text(text, size=12)
        continue

    # Regular paragraphs
    if stripped and not stripped.startswith('#') and not stripped.startswith('>'):
        text = re.sub(r'\*\*(.*?)\*\*', r'\1', stripped)
        text = re.sub(r'\[(\d+)\]', r'[\1]', text)
        text = re.sub(r'\*(.*?)\*', r'\1', text)
        if len(text) > 15:
            add_text(text, size=12)
        elif len(text) > 3:
            add_text(text, size=12)

doc.save(OUTPUT)
print(f'Chinese Word saved: {OUTPUT}')
print(f'Size: {os.path.getsize(OUTPUT):,} bytes')
