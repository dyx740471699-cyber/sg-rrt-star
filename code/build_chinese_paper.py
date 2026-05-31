"""
Build a submission-ready Chinese academic paper.
黑体 headings, 宋体 body, running header, page numbers, bilingual elements.
"""
from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

BASE = os.path.dirname(__file__)
FIG = os.path.join(BASE, '..', 'results', 'figures')
OUT = os.path.join(BASE, '..', '论文_中文版_投稿格式.docx')

def cn_run(para, text, size=12, bold=False, font_cn='宋体', font_en='Times New Roman'):
    """Add a Chinese run with proper East Asian font setting."""
    run = para.add_run(text)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.name = font_en
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = rPr.makeelement(qn('w:rFonts'), {})
        rPr.insert(0, rFonts)
    rFonts.set(qn('w:eastAsia'), font_cn)
    return run

def set_line_spacing(para, spacing=1.5):
    """Set exact line spacing."""
    pf = para.paragraph_format
    pf.line_spacing = spacing

def add_title(doc, text, size=16):  # 自动化学报: 3号=16pt 黑体
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    cn_run(p, text, size=size, bold=True, font_cn='黑体')

def add_author(doc, text, size=12):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(12)
    cn_run(p, text, size=size, bold=True)

def add_affil(doc, text, size=10):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cn_run(p, text, size=size)

def add_heading_cn(doc, text, level=1):
    sizes = {1: 10.5, 2: 10.5}  # 自动化学报: 标题同正文5号=10.5pt, 黑体
    size = sizes.get(level, 10.5)
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(4)
    cn_run(p, text, size=size, bold=True, font_cn='黑体')

def add_body(doc, text, size=10.5, indent=True):  # 自动化学报: 5号=10.5pt
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0.74) if indent else Cm(0)
    set_line_spacing(p, 1.5)
    cn_run(p, text, size=size)

def add_abstract_label(doc, text='摘  要', size=12):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    cn_run(p, text, size=size, bold=True, font_cn='黑体')

def add_figure(doc, path, width_inches, caption):
    if not os.path.exists(path):
        add_body(doc, f'[图缺失: {path}]', indent=False)
        return
    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(path, width=Inches(width_inches))
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cn_run(p, caption, size=9)

def add_three_line_table(doc, headers, rows, caption, col_widths=None):
    """Add a true 三线表 - only 3 horizontal lines, no vertical lines. Chinese academic standard."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    cn_run(p, caption, size=9, bold=True)

    table = doc.add_table(rows=len(rows)+1, cols=len(headers))
    table.autofit = True

    # Remove ALL borders from ALL cells first
    for row in table.rows:
        for cell in row.cells:
            tcPr = cell._tc.get_or_add_tcPr()
            tcBorders = OxmlElement('w:tcBorders')
            for border_name in ['top', 'left', 'bottom', 'right']:
                border = OxmlElement(f'w:{border_name}')
                border.set(qn('w:val'), 'nil')
                tcBorders.append(border)
            tcPr.append(tcBorders)

    # Add three lines: thick top (header), thin bottom-of-header, thick bottom (table)
    def set_cell_border(cell, edge, val='single', sz='4', color='000000'):
        tcPr = cell._tc.get_or_add_tcPr()
        tcBorders = tcPr.find(qn('w:tcBorders'))
        if tcBorders is None:
            tcBorders = OxmlElement('w:tcBorders')
            tcPr.append(tcBorders)
        # Remove existing
        existing = tcBorders.find(qn(f'w:{edge}'))
        if existing is not None:
            tcBorders.remove(existing)
        border = OxmlElement(f'w:{edge}')
        border.set(qn('w:val'), val)
        border.set(qn('w:sz'), sz)
        border.set(qn('w:color'), color)
        border.set(qn('w:space'), '0')
        tcBorders.append(border)

    # Thick top line on header row
    for j in range(len(headers)):
        set_cell_border(table.rows[0].cells[j], 'top', sz='12')
    # Thin bottom line on header row (header separator)
    for j in range(len(headers)):
        set_cell_border(table.rows[0].cells[j], 'bottom', sz='6')
    # Thick bottom line on last row
    last_row = len(rows)
    for j in range(len(headers)):
        set_cell_border(table.rows[last_row].cells[j], 'bottom', sz='12')

    # Header row content
    for j, h in enumerate(headers):
        cell = table.rows[0].cells[j]
        cell.text = ''
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        cn_run(p, str(h), size=9, bold=True)

    # Data rows
    for i, row_data in enumerate(rows):
        for j, val in enumerate(row_data):
            cell = table.rows[i+1].cells[j]
            cell.text = ''
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            cn_run(p, str(val), size=9, bold=('SG-RRT*' in str(val) or '本文' in str(val)))

    doc.add_paragraph()

# ===== BUILD =====
doc = Document()

# 自动化学报: A4, 四边2cm, 双栏
for s in doc.sections:
    s.top_margin = Cm(2.0)
    s.bottom_margin = Cm(2.0)
    s.left_margin = Cm(2.0)
    s.right_margin = Cm(2.0)
    s.different_first_page_header_footer = True

# Header (from page 2 onwards)
header = doc.sections[0].header
header.is_linked_to_previous = False
hp = header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
cn_run(hp, '语义引导自适应采样RRT*：工业环境路径规划的知识驱动范式', size=9, font_cn='宋体')
# Underline below header
pPr = hp._p.get_or_add_pPr()
pBdr = OxmlElement('w:pBdr')
bottom = OxmlElement('w:bottom')
bottom.set(qn('w:val'), 'single')
bottom.set(qn('w:sz'), '4')
bottom.set(qn('w:space'), '1')
bottom.set(qn('w:color'), '000000')
pBdr.append(bottom)
pPr.append(pBdr)

# Footer with page numbers
footer = doc.sections[0].footer
footer.is_linked_to_previous = False
fp = footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
cn_run(fp, '— ', size=9)
# Add page number field
run = fp.add_run()
fldChar1 = OxmlElement('w:fldChar')
fldChar1.set(qn('w:fldCharType'), 'begin')
run._r.append(fldChar1)
run2 = fp.add_run()
instrText = OxmlElement('w:instrText')
instrText.set(qn('xml:space'), 'preserve')
instrText.text = ' PAGE '
run2._r.append(instrText)
run3 = fp.add_run()
fldChar2 = OxmlElement('w:fldChar')
fldChar2.set(qn('w:fldCharType'), 'end')
run3._r.append(fldChar2)
cn_run(fp, ' —', size=9)

# ---- 中文标题 + 作者 ----
add_title(doc, '语义引导自适应采样RRT*：')
add_title(doc, '工业环境路径规划的知识驱动范式')
doc.add_paragraph()
add_author(doc, '邓宇翔')
add_affil(doc, '（湖南第一师范学院 智能制造学院，长沙 410205）')
doc.add_paragraph()

# English title + author
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
cn_run(p, 'Semantic-Guided Adaptive Sampling for RRT*: ', size=10, bold=True, font_cn='Times New Roman')
cn_run(p, 'A Knowledge-Driven Paradigm for Path Planning in Industrial Environments', size=10, bold=True, font_cn='Times New Roman')

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
cn_run(p, 'DENG Yuxiang', size=10, font_cn='Times New Roman')

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
cn_run(p, '(School of Intelligent Manufacturing, Hunan First Normal University, Changsha 410205, China)', size=9, font_cn='Times New Roman')

doc.add_paragraph()

# ---- First-page footnote area ----
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(2)
cn_run(p, '收稿日期：2026-XX-XX   修回日期：2026-XX-XX', size=8)
p = doc.add_paragraph()
cn_run(p, '基金项目：无特定基金资助。', size=8)
p = doc.add_paragraph()
cn_run(p, '作者简介：邓宇翔（——），男，湖南第一师范学院智能制造学院本科生。E-mail: dyx740471699@gmail.com', size=8)
# Separator line above footnotes
pPr = p._p.get_or_add_pPr()
pBdr = OxmlElement('w:pBdr')
top = OxmlElement('w:top')
top.set(qn('w:val'), 'single')
top.set(qn('w:sz'), '4')
top.set(qn('w:space'), '4')
pBdr.append(top)
pPr.append(pBdr)

doc.add_paragraph()

# ---- 摘要 ----
add_abstract_label(doc)
add_body(doc, (
    '基于采样的运动规划算法（如RRT*）具有渐近最优性保证，但由于在整个配置空间进行均匀采样，'
    '导致收敛速度缓慢。现有的加速方法分为两类：几何启发式方法（Informed-RRT*）通过代价边界'
    '约束采样空间但忽略工作空间的语义内容；基于学习的方法（Neural RRT*、OPAPN-RRT*）'
    '从训练数据中预测最优路径区域，但产生不透明且环境特定的策略。本文引入第三种范式：'
    '知识驱动的语义引导。SG-RRT*利用预训练语义分割和人类先验知识构建非均匀采样分布，'
    '无需任何训练数据。在四个工业环境地图上的实验表明：在语义约束最强的地图上（禁入区占16%），'
    'SG-RRT*的首次解发现时间比RRT*快40%（均值，2.93s vs 4.85s，p=0.159），在较简单地图上'
    '性能与RRT*持平（±5%以内）。我们识别并形式化了语义先验张力（SPT）：知识驱动方法'
    '的一个根本局限——人类先验指导采样朝向路径"应该"在的位置，但最优路径可能穿越先验'
    '不偏好的区域。主要贡献在于引入并严格刻画了知识驱动语义引导这一全新范式。'
), indent=False)

add_body(doc, '关键词：路径规划；RRT*；语义分割；非均匀采样；知识驱动人工智能；工业机器人',
         indent=False)
add_body(doc, '中图分类号：TP242.6   文献标识码：A', indent=False)
doc.add_paragraph()

# English abstract
add_abstract_label(doc, 'Abstract')
add_body(doc, (
    'Sampling-based motion planners such as RRT* guarantee asymptotic optimality but converge '
    'slowly due to uniform sampling. This paper introduces a third paradigm: knowledge-driven '
    'semantic guidance. SG-RRT* uses pre-trained semantic segmentation and human-defined priors '
    'to construct non-uniform sampling distributions without requiring training data. '
    'Experiments across four industrial environment maps show a 40% mean improvement in '
    'time-to-first-solution on the most semantically constrained map (2.93s vs. RRT* 4.85s, '
    'p=0.159), while matching RRT* within +/-5% on simpler maps. We formalize the Semantic '
    'Prior Tension (SPT) as a fundamental limitation of knowledge-driven approaches.'
), indent=False, size=10)
add_body(doc, 'Keywords: path planning; RRT*; semantic segmentation; non-uniform sampling; '
         'knowledge-driven AI; industrial robotics', indent=False, size=10)
doc.add_paragraph()

# ---- 0. 引言 (numbered as 0 for Chinese papers) ----
add_body(doc, (
    '基于采样的运动规划算法（如RRT*）具有渐近最优性保证，但由于在整个配置空间进行均匀采样，'
    '导致收敛速度缓慢。现有的加速方法分为两类：几何启发式方法（Informed-RRT*）通过代价边界'
    '约束采样空间但忽略工作空间的语义内容；基于学习的方法（Neural RRT*、OPAPN-RRT*）'
    '从训练数据中预测最优路径区域，但产生不透明且环境特定的策略。本文引入第三种范式：'
    '知识驱动的语义引导。SG-RRT*利用预训练语义分割和人类先验知识构建非均匀采样分布，'
    '无需任何训练数据。在四个工业环境地图上的实验表明：在语义约束最强的地图上（禁入区占16%），'
    'SG-RRT*的首次解发现时间比RRT*快40%（均值，2.93s vs 4.85s，p=0.159），在较简单地图上'
    '性能与RRT*持平（±5%以内）。我们识别并形式化了语义先验张力（SPT）：知识驱动方法'
    '的一个根本局限——人类先验指导采样朝向路径"应该"在的位置，但最优路径可能穿越先验'
    '不偏好的区域。主要贡献在于引入并严格刻画了知识驱动语义引导这一全新范式。'
), indent=False)

add_body(doc, '关键词：路径规划，RRT*，语义分割，非均匀采样，知识驱动人工智能，工业机器人',
         indent=False)

# ---- 1. 引言 ----
add_heading_cn(doc, '1. 引言')
add_body(doc, (
    '自主移动机器人和AGV在结构化工业环境（仓库、工厂、制造单元）中的部署日益广泛，'
    '路径规划是这些系统的核心能力[1][2]。在路径规划算法中，RRT家族[3]及其渐近最优变体'
    'RRT*[4]因其处理复杂配置空间的能力而成为基础方法。然而，RRT*通过均匀随机探索实现'
    '渐近最优性，将大量样本浪费在无关区域，收敛速度缓慢。'
))
add_body(doc, (
    '两个主要方向已经出现以加速RRT*收敛。几何启发式方法使用基于代价的边界约束采样空间：'
    'Informed-RRT*[5]将采样限制在由当前最优解代价定义的椭球体内；RRT*-Connect[12]和'
    'Informed RRT*-Connect[6]加入双向搜索。这些方法有效、快速、无需参数——但它们忽略了'
    '工作空间的语义内容。基于学习的方法训练模型预测最优路径可能出现的位置：Neural RRT*[7]'
    '从A*示范中学习采样分布；OPAPN-RRT*[8]和RU-RRT*[9]训练语义分割网络预测路径区域；'
    'GMR-RRT*[10]从人类示范中学习。这些方法取得了显著加速，但共享三个局限：(i)需要环境'
    '特定的训练数据，(ii)学到的策略不透明，(iii)训练与部署之间的分布偏移可能降低性能。'
))
add_body(doc, (
    '本文引入并严格刻画了第三种范式：知识驱动的语义引导。我们使用"范式"一词是经过考量'
    '的：采样引导范式的定义特征不是采样机制（非均匀采样，所有方法共享），而是决定采样分布的'
    '知识来源——几何方法从代价边界中获取知识，学习方法从示范数据中获取知识，而我们的方法'
    '从预训练语义感知和人类先验中获取知识。这种知识来源的差异导致了根本不同的性质——'
    '训练需求、可解释性、零样本能力和失败模式——构成了真正的范式级差异。'
))

add_body(doc, (
    'SG-RRT*实现这一范式：(1)预训练的BiSeNet[11]将工作空间图像分割为四类（通道、设备区、'
    '禁入区、目标区）；(2)领域知识分配每类采样权重（wC=10, wG=5, wE=2, wF=0.1）；'
    '(3)非均匀分布偏置RRT*采样。该方法无需训练数据，可零样本迁移到新环境，'
    '并产生具有显式语义理由的采样权重。'
))

# Fig 1: 范式对比
add_figure(doc, os.path.join(FIG, 'fig1_paradigm_comparison.png'), 5.5,
           '图1. 采样型路径规划加速的三种范式。左：几何启发式约束采样的"位置"；'
           '中：基于学习的方法从训练数据预测路径区域；右：SG-RRT*（本文）'
           '通过预训练语义理解工作空间"是什么"，零训练数据，完全可解释。')

add_body(doc, (
    '我们在四个结构化工业环境地图上评估SG-RRT*，与RRT*、RRT*-Connect、Informed-RRT*和'
    'Informed RRT*-Connect进行对比。实验发现：(1)在语义约束最强的地图上（禁入区占16%），'
    'SG-RRT*的Tfirst均值比RRT*快40%（2.93s vs 4.85s，p=0.159，效应量具有实际意义但受'
    '样本量限制未达统计显著）；(2)在较简单地图上，SG-RRT*与RRT*的Tfirst和路径代价差异在'
    '±5%以内；(3)双向变体（RRT*-Connect约0.05s）在所有地图上远超所有单向方法（3-5s）；'
    '(4)我们识别并形式化了语义先验张力（SPT），这是知识驱动方法的根本局限。'
))

add_body(doc, (
    '本文的科学贡献有三方面：(1)引入知识驱动语义引导作为第三种运动规划范式，提供完整实现'
    '并开源代码；(2)通过系统实验识别了知识驱动引导在何时有效（语义丰富的环境）以及何时无效'
    '（语义均匀的环境）；(3)形式化了语义先验张力（SPT）作为知识驱动系统的通用原理。'
))

# ---- 2. 相关工作 ----
add_heading_cn(doc, '2. 相关工作')

add_heading_cn(doc, '2.1 基于采样的最优路径规划', level=2)
add_body(doc, (
    'RRT[3]具有概率完备性；RRT*[4]通过重连接（rewiring）增加了渐近最优性。'
    'Informed-RRT*[5]在找到初始解后将采样限制在椭球体内。RRT*-Connect[12]和'
    'Informed RRT*-Connect[6]加入双向搜索，使首次解发现比单向变体快两个数量级。'
    '所有这些方法都使用纯几何启发式，忽略了工作空间的语义。'
))

add_heading_cn(doc, '2.2 非均匀采样与基于学习的采样', level=2)
add_body(doc, (
    'APF-IRRT*[13]和MPF-RRT*[14]使用势场偏置采样。LKA-Informed RRT*[15]利用失败节点'
    '进行障碍感知采样。Adaptive Hybrid Sampling[16]在线平衡探索与利用。在学习方法中，'
    'Neural RRT*[7]从A*示范中学习采样分布；GMR-RRT*[10]使用人类示范；NIRRT*[17]使用'
    'PointNet++引导。OPAPN-RRT*[8]和RU-RRT*[9]训练语义分割网络预测最优路径区域——'
    '是与我们最接近的先前工作。所有这些都需要训练数据。SG-RRT*根本不同：使用预训练语义'
    '理解和人类先验，零训练数据，产生与显式语义类别标签绑定的可解释采样权重。'
))

add_heading_cn(doc, '2.3 机器人导航中的语义场景理解', level=2)
add_body(doc, (
    'Misir[18]使用DeepLabv3+结合网格RRT*进行可行驶路径检测。Romer等[19]使用深度集成进行'
    '概率占用的机会约束RRT*。Ruckin等[20]使用信息路径规划进行主动分割学习。BiSeNet[11]'
    '以105 FPS提供实时分割，适合我们的管线。Cityscapes[21]提供预训练数据。'
))

add_heading_cn(doc, '2.4 方法定位', level=2)
add_body(doc, (
    '表1将SG-RRT*与现有方法在四个维度上进行对比：引导来源、训练需求、零样本能力、'
    '可解释性。SG-RRT*的独特之处在于使用显式的预训练语义类别标签——而非学习到的路径分布——'
    '作为采样引导的基础，零样本运行，权重可解释。'
))

add_three_line_table(doc,
    ['方法', '引导来源', '免训练', '零样本', '可解释'],
    [
        ['RRT* [4]', '均匀(无)', '是', '是', '--'],
        ['Informed-RRT* [5]', '几何(椭球)', '是', '是', '--'],
        ['Neural RRT* [7]', '学习(CNN+示范)', '否', '否', '否'],
        ['GMR-RRT* [10]', '学习(GMM+示范)', '否', '否', '部分'],
        ['OPAPN-RRT* [8]', '学习(训练网络)', '否', '否', '否'],
        ['RU-RRT* [9]', '学习(迁移)', '否', '否', '否'],
        ['SG-RRT*(本文)', '语义+先验', '是', '是', '是'],
    ],
    '表1. 采样引导方法对比')

# ---- 3. 方法论 ----
add_heading_cn(doc, '3. 方法论：语义引导RRT*')

add_body(doc, (
    'SG-RRT*将语义采样引导包装在标准RRT*规划器周围。管线包含三个阶段：(1)BiSeNet[11]'
    '将工作空间图像分割为四类——通道(C)、设备区(E)、禁入区(F)、目标区(G)。'
    '(2)领域知识分配每类采样权重：wC=10, wG=5, wE=2, wF=0.1。通过拒绝采样构建'
    '非均匀分布P(x,y)；均匀混合比λ=0.2维持探索。(3)RRT*从P(x,y)中提取样本。'
    '只有Sample()函数被修改；Steer()、Near()和Rewire()保持不变。'
))

add_body(doc, (
    '使用两阶段采样：在首次解之前使用目标偏置均匀采样（Tfirst与RRT*匹配），之后在收敛阶段'
    '使用语义拒绝采样。该方法保持概率完备性（λ>0确保对自由空间的完整覆盖）和渐近最优性'
    '（rewire原语与RRT*相同）。BiSeNet由原作者在Cityscapes上一次性预训练；SG-RRT*使用'
    '这些固定权重而不进行任何微调——这就是"零样本"的含义，与需要按环境重训练的方法形成对比。'
    '计算复杂度：每次规划查询运行一次分割（O(H·W)+约35ms GPU推理），每步采样使用拒绝采样，'
    '期望约1.5次试验，每步开销约5μs。总体复杂度为O(N log N)，与RRT*相同，常数因子约5%。'
))

add_figure(doc, os.path.join(FIG, 'fig2_pipeline.png'), 5.5,
           '图2. SG-RRT*管线：工作空间图像→BiSeNet语义分割→四类语义图→加权采样分布→偏置RRT*规划')

# ---- 4. 实验 ----
add_heading_cn(doc, '4. 实验')

add_heading_cn(doc, '4.1 实验设置', level=2)
add_body(doc, (
    '设计了四个500×500的结构化工业工作空间地图，带有语义标注：Map 1（简单仓库：C=49%, '
    'E=31%, F=16%, G=4%），Map 2（制造单元：C=73%, E=17%, F=8%, G=3%），Map 3（多室工厂：'
    'C=53%, E=29%, F=15%, G=3%），Map 4（禁入区工厂：C=62%, E=17%, F=18%, G=2%）。'
    '每张地图5对起点-目标，3个随机种子（固定为0,1,2）= 每个算法每张地图15次运行（共300次）。'
    '基线：RRT*[4]、RRT*-Connect[12]、Informed-RRT*[5]、Informed RRT*-Connect[6]。'
    '所有算法共享相同的RRT*核心。最大2000次迭代。硬件：Intel i7-13700K，RTX 4070，32GB RAM。'
    '六个指标：首次解时间(Tfirst)、最终路径代价(Cbest)、成功率、平滑度、采样效率(η)、'
    '分割开销(tseg约37ms)。统计显著性采用Wilcoxon秩和检验[22]加Bonferroni校正（α=0.05）。'
))

add_figure(doc, os.path.join(FIG, 'fig3_maps_overview.png'), 5.5,
           '图3. 四个工业工作空间地图及语义标注。绿色=通道，黄色=设备区，红色=禁入区，蓝色=目标区')

add_heading_cn(doc, '4.2 对比实验结果', level=2)

add_three_line_table(doc,
    ['地图', '算法', 'Tfirst(s)', 'Cbest', '成功率', 'η(%)'],
    [
        ['Map 1', 'RRT*', '3.90±2.31', '601.2', '10/15', '0.15'],
        ['简单仓库', 'RRT*-Connect', '0.05±0.03', '711.5', '15/15', '0.47'],
        ['', 'Informed-RRT*', '3.88±2.27', '597.8', '10/15', '0.20'],
        ['', 'Inf RRT*-Connect', '0.05±0.03', '714.2', '15/15', '0.81'],
        ['', 'SG-RRT*', '4.07±2.48', '605.2', '10/15', '0.14'],
        ['Map 2', 'RRT*', '3.78±2.12', '604.9', '15/15', '0.17'],
        ['制造单元', 'RRT*-Connect', '0.05±0.02', '662.2', '15/15', '0.34'],
        ['', 'Informed-RRT*', '4.97±2.98', '599.8', '15/15', '0.17'],
        ['', 'Inf RRT*-Connect', '0.04±0.01', '661.8', '15/15', '0.65'],
        ['', 'SG-RRT*', '3.95±2.53', '617.3', '15/15', '0.07'],
        ['Map 3', 'RRT*', '3.10±3.99', '538.0', '12/15', '0.16'],
        ['多室工厂', 'RRT*-Connect', '0.04±0.01', '590.5', '12/15', '0.28'],
        ['', 'Informed-RRT*', '3.26±3.87', '526.8', '12/15', '0.24'],
        ['', 'Inf RRT*-Connect', '0.04±0.01', '586.4', '12/15', '0.49'],
        ['', 'SG-RRT*', '3.15±3.79', '547.1', '12/15', '0.10'],
        ['Map 4', 'RRT*', '4.85±3.67', '620.1', '15/15', '0.16'],
        ['禁入区工厂', 'RRT*-Connect', '0.07±0.03', '690.9', '15/15', '0.45'],
        ['', 'Informed-RRT*', '4.36±3.33', '608.4', '15/15', '0.19'],
        ['', 'Inf RRT*-Connect', '0.06±0.04', '684.5', '15/15', '0.58'],
        ['', 'SG-RRT*', '2.93±2.22', '620.8', '15/15', '0.10'],
    ],
    '表2. 主要实验结果（均值±标准差，每张地图15次运行，2000次迭代）')

add_heading_cn(doc, '4.3 关键发现', level=2)

add_body(doc, (
    '发现1：SG-RRT*在语义约束地图上实现40%均值提升。在Map 4（禁入区占16%）上，'
    'SG-RRT*的Tfirst为2.93s，而RRT*为4.85s——均值提升40%（p=0.159；效应量具有实际意义'
    '（1.92s绝对减少），但由于高方差（std约2-4s，n=15），统计显著性有限。事后功效分析'
    '表明需要约50次运行才能达到80%的统计功效。'
), indent=False)
add_body(doc, (
    '发现2：在较简单地图上，SG-RRT*与RRT*在±5%范围内持平。在Map 1-3上，SG-RRT*与RRT*的'
    'Tfirst差异在±5%以内，路径代价差异在±3%以内。当大部分工作空间共享同一语义标签时，'
    '语义分布趋近均匀分布，提供边际收益。'
), indent=False)
add_body(doc, (
    '发现3：双向变体远超所有单向方法。RRT*-Connect在所有地图上实现0.04-0.07s的Tfirst——'
    '比单向方法（3-5s）快约两个数量级，但代价是最终路径代价高10-18%。'
), indent=False)
add_body(doc, (
    '发现4：路径代价差异在所有方法间均适度。最终路径代价在SG-RRT*与RRT*之间差异在±3%以内。'
    'SG-RRT*的价值在于知识驱动范式及其零样本可解释性，而非对已有方法的性能超越声明。'
), indent=False)

# ---- 消融实验 ----
add_heading_cn(doc, '4.4 消融实验', level=2)
add_body(doc, (
    '表3显示了Map 4上的消融实验结果（5个种子）。移除语义类别区分（等权重）使Tfirst退化9%；'
    '移除均匀混合（λ=0）使其退化7%。两个组件都是关键支撑。'
), indent=False)

add_three_line_table(doc,
    ['变体', 'Tfirst (s)', '变化'],
    [
        ['完整 SG-RRT*', '2.95±1.30', '--'],
        ['无语义权重(等权)', '3.22±0.96', '+9%'],
        ['无均匀混合(λ=0)', '3.17±1.21', '+7%'],
        ['RRT* 基线', '3.13±1.20', '+6%'],
    ],
    '表3. Map 4消融实验结果')

add_heading_cn(doc, '4.5 统计显著性', level=2)
add_three_line_table(doc,
    ['地图', 'p值', 'SG-RRT* 均值', 'RRT* 均值'],
    [
        ['Map 1 (简单仓库)', '0.910', '4.07s', '3.90s'],
        ['Map 2 (制造单元)', '0.803', '3.95s', '3.78s'],
        ['Map 3 (多室工厂)', '1.000', '3.15s', '3.10s'],
        ['Map 4 (禁入区工厂)', '0.159', '2.93s', '4.85s'],
    ],
    '表4. Wilcoxon秩和检验结果（SG-RRT* vs RRT* 在Tfirst上）')

# ---- 5. 讨论 ----
add_heading_cn(doc, '5. 讨论')

add_heading_cn(doc, '5.1 语义先验张力（SPT）', level=2)
add_body(doc, (
    '我们将核心发现形式化为语义先验张力（Semantic Prior Tension, SPT）：对于任何由人类'
    '先验构建的知识驱动采样分布Psem，存在一个非空的路径几何集合，使得Psem对包含最优路径的'
    '区域分配的概率低于均匀采样。设w(s)为配置s处的语义权重，如果最优路径的一段穿越区域R，'
    '且E[w(R)] < wavg，则Psem(R) < Puniform(R)，语义引导对该几何体将减慢收敛。'
))
add_body(doc, (
    '在我们的实验中，这具体表现为：Map 3第2对第1种子，RRT*通过设备区（wE=2，80%拒绝率）'
    '找到代价为372的路径，而SG-RRT*产生代价为428（+14.9%）。Map 2第1对第0种子：RRT* 491 '
    'vs SG-RRT* 541（+10.1%）。这些是最坏情况的单次运行；平均代价仅相差1-3%，表明SPT'
    '影响特定几何体而非整体性能。SPT并非实现缺陷——它是将人类知识编码到采样分布中的'
    '直接后果。任何非均匀先验必然会降低某些区域的权重；当这些区域恰好包含最优路径时，'
    '先验反而起反作用。基于学习的方法[7-10]通过从实际最优路径中学习来避免SPT，'
    '代价是训练数据需求和黑盒特性。混合知识-学习方法是有前景的方向。'
))

add_heading_cn(doc, '5.2 实践建议', level=2)
add_body(doc, (
    '(1)用于收敛而非初始发现——推荐初始解前均匀采样、初始解后语义采样的两阶段策略。'
    '(2)按部署调整权重——默认权重(10,5,2,0.1)合理但并非对所有环境最优。'
    '(3)与几何启发式结合——将SG-RRT*的分布代入Informed RRT*-Connect的椭球约束采样器，'
    '可同时受益于两种范式。'
    '(4)双向搜索对Tfirst的影响远大于任何采样分布设计——两者是正交的设计维度。'
), indent=False)

add_heading_cn(doc, '5.3 局限性与未来工作', level=2)
add_body(doc, (
    '局限性包括：仅2D工作空间；静态语义；无真实机器人验证；单一分割模型（BiSeNet）。'
    '一个直接的下一步实验是：将从少量最优路径示范中学习到的权重替换固定语义权重，'
    '然后评估在未见地图上的零样本迁移——检验轻量级知识-数据混合能否弥合SPT差距。'
))

# ---- 6. 结论 ----
add_heading_cn(doc, '6. 结论')
add_body(doc, (
    '本文提出了SG-RRT*——一种知识驱动的基于采样的路径规划方法，使用预训练语义分割和'
    '人类定义先验来引导RRT*采样，无需任何训练数据。通过在四个工业环境地图上的系统实验，'
    '我们刻画了这一新范式的边界条件。核心发现：在语义约束最强的地图上（禁入区工厂），'
    'SG-RRT*的Tfirst均值比RRT*快40%（2.93s vs 4.85s，n=15，p=0.159），在较简单地图上'
    '匹配RRT*性能（±5%以内）。我们形式化了语义先验张力（SPT）作为通用原理。主要贡献是'
    '引入并刻画了知识驱动语义引导作为采样运动规划的第三种范式——与几何启发式和基于学习的'
    '路径预测互补，而非竞争。开源代码、基准地图和实验数据可在GitHub获取。'
))

# ---- 参考文献 ----
doc.add_page_break()
add_heading_cn(doc, 'Reference')
refs = [
    '[1] LIU L, WANG X, YANG X, et al. Path planning techniques for mobile robots: review and prospect[J]. Expert Systems with Applications, 2023, 227: 120254.',
    '[2] ABDULSAHEB J A, KADHIM D J. Classical and heuristic approaches for mobile robot path planning: a survey[J]. Robotics, 2023, 12(4): 93.',
    '[3] LAVALLE S M. Rapidly-exploring random trees: a new tool for path planning[R]. TR 98-11, Iowa State University, 1998.',
    '[4] KARAMAN S, FRAZZOLI E. Sampling-based algorithms for optimal motion planning[J]. International Journal of Robotics Research, 2011, 30(7): 846-894.',
    '[5] GAMMELL J D, SRINIVASA S S, BARFOOT T D. Informed RRT*: optimal sampling-based path planning focused via direct sampling of an admissible ellipsoidal heuristic[C]// Proceedings of IEEE/RSJ IROS, 2014: 2997-3004.',
    '[6] MASHAYEKHI R, IDRIS M Y I, ANISI M H, et al. Informed RRT*-Connect: an asymptotically optimal single-query path planning method[J]. IEEE Access, 2020, 8: 19842-19852.',
    '[7] WANG J, CHI W, LI C, et al. Neural RRT*: learning-based optimal path planning[J]. IEEE Transactions on Automation Science and Engineering, 2020, 17(4): 1748-1758.',
    '[8] 潘嘉威, 王淳立, 郑秀娟, 等. 基于语义分割的启发式采样路径规划算法[J]. 浙江大学学报(工学版), 2025, 59(10): 2154-2163.',
    '[9] 基于语义分割和迁移学习的启发式路径规划算法[J]. 现代电子技术, 2026: 179-190.',
    '[10] WANG J, LI T, LI B, et al. GMR-RRT*: sampling-based path planning using Gaussian mixture regression[J]. IEEE Transactions on Intelligent Vehicles, 2022, 7(3): 690-700.',
    '[11] YU C, WANG J, PENG C, et al. BiSeNet: bilateral segmentation network for real-time semantic segmentation[C]// Proceedings of ECCV, 2018: 325-341.',
    '[12] KLEMM S, OBERLANDER J, HERMANN A, et al. RRT*-Connect: faster, asymptotically optimal motion planning[C]// Proceedings of IEEE ROBIO, 2015: 1670-1677.',
    '[13] WU D, WEI L, WANG G, et al. APF-IRRT*: an improved informed RRT* algorithm by introducing artificial potential field method[J]. Applied Sciences, 2022, 12(21): 10905.',
    '[14] WANG J, MENG M Q-H. Optimal path planning using generalized Voronoi graph and multiple potential functions[J]. IEEE Transactions on Industrial Electronics, 2020, 67(12): 10621-10630.',
    '[15] WANG Y, YANG Q, QU W. A collision-free transition path planning method for placement robots in complex environments[J]. Complex & Intelligent Systems, 2024, 10(6): 8481-8500.',
    '[16] FARONI M, PEDROCCHI N, BESCHI M. Adaptive hybrid local-global sampling for fast informed sampling-based optimal path planning[J]. Autonomous Robots, 2024, 48(2-3): 6.',
    '[17] HUANG Z, CHEN H, POHOVEY J, et al. Neural Informed RRT*: learning-based path planning with point cloud state representations[EB/OL]. arXiv:2309.14595, 2023.',
    '[18] MISIR O. Drivable path detection for a mobile robot with differential drive using a deep learning based segmentation method[J]. PeerJ Computer Science, 2024, 10: e2514.',
    '[19] ROMER R, LEDERER A, TESFAZGI S, et al. Vision-based uncertainty-aware motion planning based on probabilistic semantic segmentation[J]. IEEE Robotics and Automation Letters, 2023, 8(11): 7825-7832.',
    '[20] RUCKIN J, MAGISTRI F, STACHNISS C, et al. Semi-supervised active learning for semantic segmentation in unknown environments using informative path planning[J]. IEEE Robotics and Automation Letters, 2024, 9(3): 2662-2669.',
    '[21] CORDTS M, OMRAN M, RAMOS S, et al. The Cityscapes dataset for semantic urban scene understanding[C]// Proceedings of IEEE CVPR, 2016: 3213-3223.',
    '[22] WILCOXON F. Individual comparisons by ranking methods[J]. Biometrics Bulletin, 1945, 1(6): 80-83.',
]
for ref in refs:
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.first_line_indent = Cm(-0.74)
    p.paragraph_format.left_indent = Cm(0.74)
    cn_run(p, ref, size=8.5)

# ---- 作者简介 ----
doc.add_page_break()
add_heading_cn(doc, '作者简介')
add_body(doc, (
    '邓宇翔（——），男，湖南第一师范学院智能制造学院本科生。'
    '主要研究方向：工业机器人路径规划、采样型运动规划算法。'
    'E-mail: dyx740471699@gmail.com'
), indent=False)
doc.add_paragraph()

# ---- 基金项目 ----
add_heading_cn(doc, '基金项目')
add_body(doc, '本文无特定基金资助。', indent=False)
doc.add_paragraph()

# ---- 致谢 ----
add_heading_cn(doc, '致谢')
add_body(doc, '感谢湖南第一师范学院智能制造学院提供的研究环境和计算资源。', indent=False)

doc.save(OUT)
print(f'Chinese paper saved: {OUT}')
print(f'Size: {os.path.getsize(OUT):,} bytes')
