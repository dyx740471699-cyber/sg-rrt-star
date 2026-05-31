"""Convert 论文通俗解读_学习指南.md to Word."""
from docx import Document
from docx.shared import Pt, Inches
import re, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD_PATH = os.path.join(BASE, '论文通俗解读_学习指南.md')
DOCX_PATH = os.path.join(BASE, '论文通俗解读_学习指南.docx')

doc = Document()
style = doc.styles['Normal']
style.font.name = 'Microsoft YaHei'
style.font.size = Pt(11)

def H1(text):
    p = doc.add_heading(text, level=1)
    for run in p.runs: run.font.name = 'Microsoft YaHei'

def H2(text):
    p = doc.add_heading(text, level=2)
    for run in p.runs: run.font.name = 'Microsoft YaHei'

def H3(text):
    p = doc.add_heading(text, level=3)
    for run in p.runs: run.font.name = 'Microsoft YaHei'

def P(text, bold=False, font='Microsoft YaHei', sz=11):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = font
    run.font.size = Pt(sz)
    run.bold = bold
    return p

def CodeBlock(text):
    for line in text.split('\n'):
        p = doc.add_paragraph()
        run = p.add_run(line)
        run.font.name = 'Consolas'
        run.font.size = Pt(8)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)

def Bullet(text, level=0):
    p = doc.add_paragraph(style='List Bullet')
    p.clear()
    run = p.add_run(text)
    run.font.name = 'Microsoft YaHei'
    run.font.size = Pt(10.5)
    if level > 0:
        p.paragraph_format.left_indent = Inches(0.5 * (level + 1))

def clean_line(text):
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    text = re.sub(r'\*(.+?)\*', r'\1', text)
    text = re.sub(r'`(.+?)`', r'\1', text)
    return text

with open(MD_PATH, encoding='utf-8') as f:
    lines = f.readlines()

i = 0
in_code = False
code_buf = []
in_table = False
table_rows = []
skipped_frontmatter = False

while i < len(lines):
    line = lines[i].rstrip()

    # Skip YAML frontmatter
    if not skipped_frontmatter and line.strip() == '---':
        i += 1
        while i < len(lines) and lines[i].strip() != '---':
            i += 1
        i += 1
        skipped_frontmatter = True
        continue

    # Code block
    if line.strip().startswith('```'):
        if in_code:
            CodeBlock('\n'.join(code_buf))
            code_buf = []
            in_code = False
        else:
            in_code = True
        i += 1
        continue

    if in_code:
        code_buf.append(line)
        i += 1
        continue

    # Table line
    if '|' in line and line.strip().startswith('|'):
        if not in_table:
            table_rows = []
            in_table = True
        if not re.match(r'^\|[\s\-:|]+\|$', line.strip()):
            cells = [c.strip() for c in line.split('|')[1:-1]]
            table_rows.append(cells)
        i += 1
        continue
    else:
        if in_table and table_rows:
            num_cols = max(len(r) for r in table_rows)
            tbl = doc.add_table(rows=len(table_rows), cols=num_cols)
            tbl.style = 'Light Grid Accent 1'
            for ri, row in enumerate(table_rows):
                for ci, cell_text in enumerate(row):
                    if ci < num_cols:
                        cell = tbl.cell(ri, ci)
                        cell.text = clean_line(cell_text)
                        for p in cell.paragraphs:
                            for run in p.runs:
                                run.font.name = 'Microsoft YaHei'
                                run.font.size = Pt(8.5)
            doc.add_paragraph()
            table_rows = []
            in_table = False
        # Process non-table line
        stripped = line.strip()

        if stripped.startswith('## '):
            H1(stripped[3:])
        elif stripped.startswith('### '):
            H2(stripped[4:])
        elif stripped.startswith('#### '):
            H3(stripped[5:])
        elif stripped.startswith('- ') or stripped.startswith('* '):
            Bullet(clean_line(stripped[2:]))
        elif re.match(r'^\d+\.\s', stripped):
            Bullet(clean_line(re.sub(r'^\d+\.\s', '', stripped)))
        elif stripped == '---':
            pass  # skip horizontal rules
        elif stripped.startswith('> '):
            P(clean_line(stripped[2:]), bold=False)
        elif stripped:
            P(clean_line(stripped))
        i += 1

doc.save(DOCX_PATH)
print(f'Saved: {DOCX_PATH}')
print(f'Size: {os.path.getsize(DOCX_PATH)/1024:.0f} KB')
