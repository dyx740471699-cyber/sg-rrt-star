"""
Convert paper_honest_v2.md to a formatted Word document.
IEEE-style formatting: two-column, Times New Roman, proper headings.
"""
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
import re
import os

INPUT_MD = os.path.join(os.path.dirname(__file__), '..', 'paper_honest_v2.md')
OUTPUT_DOCX = os.path.join(os.path.dirname(__file__), '..', 'paper_final_v2.docx')

def add_heading_styled(doc, text, level=1):
    """Add a heading with IEEE-style formatting."""
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.name = 'Times New Roman'
        run.font.size = Pt(10) if level > 1 else Pt(12)
        run.font.color.rgb = RGBColor(0, 0, 0)
    return h

def add_para(doc, text, bold=False, italic=False, size=10, alignment=None, font_name='Times New Roman'):
    """Add a paragraph with IEEE formatting."""
    p = doc.add_paragraph()
    if alignment:
        p.alignment = alignment
    run = p.add_run(text)
    run.font.name = font_name
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    # Set East Asian font
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = rPr.makeelement(qn('w:rFonts'), {})
        rPr.insert(0, rFonts)
    rFonts.set(qn('w:eastAsia'), '宋体')
    return p

def add_para_rich(doc, segments):
    """Add a paragraph with mixed formatting. segments = list of (text, bold, italic)."""
    p = doc.add_paragraph()
    for text, bold, italic in segments:
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(10)
        run.bold = bold
        run.italic = italic
        rPr = run._element.get_or_add_rPr()
        rFonts = rPr.find(qn('w:rFonts'))
        if rFonts is None:
            rFonts = rPr.makeelement(qn('w:rFonts'), {})
            rPr.insert(0, rFonts)
        rFonts.set(qn('w:eastAsia'), '宋体')
    return p

def setup_page(doc):
    """Set up IEEE-style two-column page."""
    section = doc.sections[0]
    section.page_width = Cm(21.0)   # A4
    section.page_height = Cm(29.7)
    section.top_margin = Cm(1.9)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(1.6)
    section.right_margin = Cm(1.6)

def process_markdown(doc, text):
    """Process markdown-like text into Word formatting."""
    lines = text.split('\n')
    i = 0
    in_table = False
    table_rows = []
    in_code = False
    in_list = False

    while i < len(lines):
        line = lines[i]

        # Skip YAML frontmatter, HTML comments
        if line.strip().startswith('> **') or line.strip().startswith('> `'):
            i += 1
            continue

        # Title (first # heading)
        if line.startswith('# ') and 'Semantic-Guided' in line:
            title_text = line[2:].strip()
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(title_text)
            run.font.name = 'Times New Roman'
            run.font.size = Pt(18)
            run.bold = True
            i += 1
            continue

        # Author line
        if line.startswith('**') and ('Deng' in line or 'deng' in line.lower()):
            author_text = line.replace('**', '').strip()
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(author_text)
            run.font.name = 'Times New Roman'
            run.font.size = Pt(11)
            i += 1
            continue

        # Affiliation
        if line.startswith('*') and ('School' in line or 'University' in line or 'Hunan' in line):
            aff_text = line.replace('*', '').strip()
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(aff_text)
            run.font.name = 'Times New Roman'
            run.font.size = Pt(9)
            run.italic = True
            i += 1
            continue

        # Section headings
        if line.startswith('## '):
            heading_text = line[3:].strip()
            # Remove markdown formatting
            heading_text = heading_text.replace('**', '')
            add_heading_styled(doc, heading_text, level=1)
            i += 1
            continue

        if line.startswith('### '):
            heading_text = line[4:].strip().replace('**', '')
            add_heading_styled(doc, heading_text, level=2)
            i += 1
            continue

        # Abstract section
        if line.strip() == '## Abstract':
            add_heading_styled(doc, 'Abstract', level=1)
            i += 2  # skip blank line
            abstract_lines = []
            while i < len(lines) and lines[i].strip() and not lines[i].startswith('**Keywords'):
                if not lines[i].startswith('>'):
                    abstract_lines.append(lines[i].strip())
                i += 1
            abstract_text = ' '.join(abstract_lines)
            abstract_text = re.sub(r'\*\*(.*?)\*\*', r'\1', abstract_text)
            add_para(doc, abstract_text, size=9, italic=True)
            continue

        # Keywords
        if line.startswith('**Keywords'):
            kw_text = line.replace('**Keywords**', 'Keywords—').replace('**:', '')
            # Also get next line if it continues
            add_para(doc, kw_text.strip(), size=9, italic=True)
            i += 1
            continue

        # Table detection
        if line.strip().startswith('|') and '|' in line.strip()[1:]:
            table_rows.append([c.strip() for c in line.strip().split('|')[1:-1]])
            # Check if next line is separator
            if i+1 < len(lines) and '---' in lines[i+1]:
                i += 2  # skip separator
                continue
            i += 1
            # If next line is not a table row, flush the table
            if i >= len(lines) or not lines[i].strip().startswith('|'):
                if len(table_rows) >= 2:
                    # Create table
                    ncols = max(len(r) for r in table_rows)
                    table = doc.add_table(rows=len(table_rows), cols=ncols)
                    table.style = 'Table Grid'
                    for ri, row in enumerate(table_rows):
                        for ci, cell_text in enumerate(row):
                            if ci < ncols:
                                cell = table.rows[ri].cells[ci]
                                cell.text = cell_text
                                for para in cell.paragraphs:
                                    for run in para.runs:
                                        run.font.size = Pt(8)
                                        run.font.name = 'Times New Roman'
                    doc.add_paragraph()  # spacing
                table_rows = []
            continue

        # Code blocks
        if line.strip().startswith('```'):
            i += 1
            code_lines = []
            while i < len(lines) and not lines[i].strip().startswith('```'):
                code_lines.append(lines[i])
                i += 1
            i += 1  # skip closing ```
            if code_lines:
                code_text = '\n'.join(code_lines)
                p = doc.add_paragraph()
                run = p.add_run(code_text)
                run.font.name = 'Courier New'
                run.font.size = Pt(8)
            continue

        # List items
        if line.strip().startswith('- ') or line.strip().startswith('1. '):
            text = re.sub(r'^\s*[-*\d.]+\s*', '', line)
            text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
            p = doc.add_paragraph(style='List Bullet')
            run = p.add_run(text)
            run.font.name = 'Times New Roman'
            run.font.size = Pt(9)
            i += 1
            continue

        # Regular paragraph
        if line.strip() and not line.startswith('#') and not line.startswith('---'):
            text = line.strip()
            # Remove bold/italic markdown
            text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
            text = re.sub(r'\*(.*?)\*', r'\1', text)
            text = re.sub(r'`(.*?)`', r'\1', text)
            if len(text) > 20:  # Only add substantial paragraphs
                add_para(doc, text, size=10)
        i += 1


def main():
    doc = Document()
    setup_page(doc)

    with open(INPUT_MD, 'r', encoding='utf-8') as f:
        content = f.read()

    process_markdown(doc, content)

    doc.save(OUTPUT_DOCX)
    print(f'Word document saved: {OUTPUT_DOCX}')
    print(f'File size: {os.path.getsize(OUTPUT_DOCX):,} bytes')

if __name__ == '__main__':
    main()
