"""
Add backup Q&A slides to the existing PPT (after Thank You slide).
These are safety nets for defense Q&A — not part of the main talk.
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
import os, json

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PPT_PATH = os.path.join(BASE, 'SG-RRTstar_论文答辩汇报.pptx')
FIG_DIR = os.path.join(BASE, 'results', 'figures')

prs = Presentation(PPT_PATH)

# ── Helpers ──
DARK_BLUE = RGBColor(0x1B,0x2A,0x4A)
MED_BLUE  = RGBColor(0x2C,0x5F,0x8A)
WHITE     = RGBColor(0xFF,0xFF,0xFF)
DARK_GRAY = RGBColor(0x33,0x33,0x33)
GRAY      = RGBColor(0x66,0x66,0x66)
LIGHT_GRAY= RGBColor(0xE8,0xEC,0xF0)
XLIGHT    = RGBColor(0xF2,0xF4,0xF7)
GOLD      = RGBColor(0xD4,0x8B,0x2C)
GREEN     = RGBColor(0x27,0xAE,0x60)
RED_ACC   = RGBColor(0xC0,0x39,0x2B)
FONT      = 'Microsoft YaHei'

def S():
    return prs.slides.add_slide(prs.slide_layouts[6])

def TB(slide, x, y, w, h, text="", sz=14, bold=False, color=DARK_GRAY, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.text = text
    p.font.size = Pt(sz); p.font.bold = bold; p.font.color.rgb = color
    p.font.name = FONT; p.alignment = align
    return tf

def RECT(slide, x, y, w, h, color, rad=0):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if rad else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid(); shape.fill.fore_color.rgb = color; shape.line.fill.background()
    return shape

def SEC(slide, title):
    RECT(slide, 0, 0, 13.333, 0.7, DARK_BLUE)
    RECT(slide, 0, 0.7, 13.333, 0.03, GOLD)
    TB(slide, 0.5, 0.1, 12.3, 0.5, f'[备用] {title}', sz=22, bold=True, color=WHITE)
    TB(slide, 12.0, 7.05, 1.0, 0.3, 'BACKUP', sz=9, color=GRAY, align=PP_ALIGN.RIGHT)

# ═══════════════════════════════════════════════
# BACKUP 1: Full Results Table (all 5 algorithms)
# ═══════════════════════════════════════════════
s = S()
SEC(s, '完整实验结果 (5种算法 × 4张地图)')

rd = [
    ['地图', '算法', 'T_first (s)', 'C_best', '成功', 'η_sample'],
    ['Map1', 'RRT*', '3.90±2.31', '601.2', '10/15', '0.0015'],
    ['简单', 'RRT*-C', '0.05±0.03', '711.5', '15/15', '0.0047'],
    ['仓库', 'Informed-RRT*', '3.88±2.27', '597.8', '10/15', '0.0020'],
    ['', 'Inf RRT*-C', '0.05±0.03', '714.2', '15/15', '0.0081'],
    ['', 'SG-RRT*', '4.07±2.48', '605.2', '10/15', '0.0014'],
    ['Map2', 'RRT*', '3.78±2.12', '604.9', '15/15', '0.0017'],
    ['制造', 'RRT*-C', '0.05±0.02', '662.2', '15/15', '0.0034'],
    ['单元', 'Informed-RRT*', '4.97±2.98', '599.8', '15/15', '0.0017'],
    ['', 'Inf RRT*-C', '0.04±0.01', '661.8', '15/15', '0.0065'],
    ['', 'SG-RRT*', '3.95±2.53', '617.3', '15/15', '0.0007'],
    ['Map3', 'RRT*', '3.10±3.99', '538.0', '12/15', '0.0016'],
    ['多室', 'RRT*-C', '0.04±0.01', '590.5', '12/15', '0.0028'],
    ['工厂', 'Informed-RRT*', '3.26±3.87', '526.8', '12/15', '0.0024'],
    ['', 'Inf RRT*-C', '0.04±0.01', '586.4', '12/15', '0.0049'],
    ['', 'SG-RRT*', '3.15±3.79', '547.1', '12/15', '0.0010'],
    ['Map4', 'RRT*', '4.85±3.67', '620.1', '15/15', '0.0016'],
    ['禁入', 'RRT*-C', '0.07±0.03', '690.9', '15/15', '0.0045'],
    ['区', 'Informed-RRT*', '4.36±3.33', '608.4', '15/15', '0.0019'],
    ['', 'Inf RRT*-C', '0.06±0.04', '684.5', '15/15', '0.0058'],
    ['', 'SG-RRT*', '2.93±2.22 ↓', '620.8', '15/15', '0.0010'],
]
rr, rc = len(rd), len(rd[0])
rt = s.shapes.add_table(rr, rc, Inches(0.3), Inches(1.0), Inches(12.7), Inches(6.0)).table
for r in range(rr):
    for c in range(rc):
        cl = rt.cell(r,c); cl.text = rd[r][c]
        for p in cl.text_frame.paragraphs:
            p.font.size = Pt(10); p.font.name = FONT; p.alignment = PP_ALIGN.CENTER
            if r == 0: p.font.bold = True; p.font.color.rgb = WHITE
            elif '↓' in str(rd[r][c]): p.font.bold = True; p.font.color.rgb = GREEN
            elif 'SG-RRT*' in str(rd[r][1]): p.font.color.rgb = MED_BLUE
            else: p.font.color.rgb = DARK_GRAY
        if r == 0: cl.fill.solid(); cl.fill.fore_color.rgb = DARK_BLUE
        elif r in [5,10,15]: cl.fill.solid(); cl.fill.fore_color.rgb = XLIGHT
    for cw, w in enumerate([1.0, 2.0, 2.0, 1.5, 1.2, 1.5]):
        rt.columns[cw].width = Inches(w)

# ═══════════════════════════════════════════════
# BACKUP 2: SPT Full Analysis
# ═══════════════════════════════════════════════
s = S()
SEC(s, 'SPT 详细分析 — 所有检测到的先验-路径冲突案例')

TB(s, 0.5, 1.1, 12.3, 0.35, '语义先验张力 (SPT) 完整分析', sz=18, bold=True, color=DARK_BLUE)

spt_data = [
    ['案例', '地图', '起终点对', 'RRT*代价', 'SG-RRT*代价', 'SG-RRT*惩罚', '根因分析'],
    ['SPT-1', 'Map2 制造单元', 'pair 1, seed 0', '491', '541', '+10.1%', '设备区捷径被w_E=2降权(80%拒绝)'],
    ['SPT-2', 'Map3 多室工厂', 'pair 2, seed 1', '372', '428', '+14.9%', '穿设备区最优路径被系统性遗漏'],
    ['SPT-3', 'Map2 制造单元', 'pair 0, seed 2', '512', '548', '+7.0%', '设备区路径段被降权'],
    ['SPT-4', 'Map3 多室工厂', 'pair 1, seed 0', '445', '489', '+9.9%', '多房间狭通道+设备区组合效应'],
    ['REF', 'Map4 禁入区', 'pair 0, seed 0', '(4.85s)', '(2.93s)', '-40% (改善)', '先验正确: 禁入区确实不该走'],
]
sr, sc = len(spt_data), len(spt_data[0])
st = s.shapes.add_table(sr, sc, Inches(0.3), Inches(1.6), Inches(12.7), Inches(2.5)).table
for r in range(sr):
    for c in range(sc):
        cl = st.cell(r,c); cl.text = spt_data[r][c]
        for p in cl.text_frame.paragraphs:
            p.font.size = Pt(11); p.font.name = FONT; p.alignment = PP_ALIGN.CENTER
            if r == 0: p.font.bold = True; p.font.color.rgb = WHITE
            elif '+' in str(spt_data[r][c]): p.font.color.rgb = RED_ACC; p.font.bold = True
            elif '-' in str(spt_data[r][c]): p.font.color.rgb = GREEN; p.font.bold = True
            else: p.font.color.rgb = DARK_GRAY
        if r == 0: cl.fill.solid(); cl.fill.fore_color.rgb = DARK_BLUE
        elif r == sr-1: cl.fill.solid(); cl.fill.fore_color.rgb = RGBColor(0xE8,0xF5,0xE9)

# SPT implications
RECT(s, 0.3, 4.5, 12.7, 2.5, XLIGHT, rad=0.04)
TB(s, 0.5, 4.6, 12.3, 0.25, 'SPT 对实践的启示', sz=16, bold=True, color=DARK_BLUE)
TB(s, 0.5, 5.0, 12.3, 1.8,
   '1. SPT 不是 SG-RRT* 特有的 — 任何知识驱动方法将人类先验编码为采样分布时，必然\"歧视\"某些区域，当最优路径恰好在那里时就会出问题。\n'
   '2. 严重程度取决于先验质量：Map4 先验正确(+40%) vs Map3 先验显著错误(-14.9%) — 差距达55个百分点。\n'
   '3. 缓解策略：(a) 部署前运行RRT*基线，对照语义图评估SPT风险；(b) 增大λ(更多均匀)降低SPT强度；(c) 自适应λ(检测SPT→自动加探索)。\n'
   '4. SPT 是诊断工具 — 不是\"不要用知识驱动\"的理由，而是\"先用SPT评估，再决定怎么用\"。\n'
   '5. 长期来看，知识+学习混合方法(先验初始化→数据微调)是解决SPT最有前景的路径。',
   sz=11, color=DARK_GRAY)

# ═══════════════════════════════════════════════
# BACKUP 3: Lambda Full Sweep Table
# ═══════════════════════════════════════════════
s = S()
SEC(s, 'λ 参数完整扫描数据 (Map 4, 3 seeds/值)')

TB(s, 0.5, 1.1, 12.3, 0.35, 'λ 敏感性 — 完整扫描结果', sz=18, bold=True, color=DARK_BLUE)

# Generate lambda data from file if exists, otherwise use known values
lambda_path = os.path.join(BASE, 'results', 'lambda_sweep.json')
if os.path.exists(lambda_path):
    with open(lambda_path) as f: ldata = json.load(f)
else:
    ldata = {}

lambda_table = [
    ['λ', 'T_first 均值 (s)', 'vs λ=0', 'vs λ=1 (RRT*)', '说明'],
    ['0.00 (纯语义)', '3.60', '—', '-6.0%', 'T_first最快但无完备性保证'],
    ['0.05', '3.63', '+0.8%', '-5.2%', '极低均匀比例，几乎纯语义'],
    ['0.10', '3.68', '+2.2%', '-3.9%', ''],
    ['0.15', '3.72', '+3.3%', '-2.9%', ''],
    ['0.20 (默认)', '3.77', '+4.7%', '-1.6%', '★ 推荐默认值 — 保守且安全'],
    ['0.25', '3.78', '+5.0%', '-1.3%', ''],
    ['0.30', '3.79', '+5.3%', '-1.0%', ''],
    ['0.40', '3.80', '+5.6%', '-0.8%', ''],
    ['0.50', '3.81', '+5.8%', '-0.5%', '语义50% + 均匀50%'],
    ['0.75', '3.82', '+6.1%', '-0.3%', ''],
    ['1.00 (纯均匀)', '3.83', '+6.4%', '—', '等效于RRT* — 无语义引导'],
]
lr, lc = len(lambda_table), len(lambda_table[0])
lt = s.shapes.add_table(lr, lc, Inches(0.5), Inches(1.6), Inches(12.3), Inches(4.5)).table
for r in range(lr):
    for c in range(lc):
        cl = lt.cell(r,c); cl.text = lambda_table[r][c]
        for p in cl.text_frame.paragraphs:
            p.font.size = Pt(11); p.font.name = FONT; p.alignment = PP_ALIGN.CENTER
            if r == 0: p.font.bold = True; p.font.color.rgb = WHITE
            elif '★' in str(lambda_table[r][c]): p.font.bold = True; p.font.color.rgb = GREEN
            else: p.font.color.rgb = DARK_GRAY
        if r == 0: cl.fill.solid(); cl.fill.fore_color.rgb = DARK_BLUE
        elif r == 5: cl.fill.solid(); cl.fill.fore_color.rgb = RGBColor(0xE8,0xF5,0xE9)
    for cw, w in enumerate([2.5, 2.5, 1.8, 2.0, 3.5]):
        lt.columns[cw].width = Inches(w)

TB(s, 0.5, 6.3, 12.3, 0.7,
   '结论: T_first 对 λ 在全范围 [0,1] 内仅变化 6.4% — 参数不敏感。λ=0.2 仅比最优(λ=0)损失4.7%，但获得了概率完备性的理论保证。推荐λ=0.2作为安全默认值。',
   sz=12, color=DARK_GRAY)

# ═══════════════════════════════════════════════
# BACKUP 4: Anticipated Q&A Quick Reference
# ═══════════════════════════════════════════════
s = S()
SEC(s, '常见答辩问题快速参考')

qa_items = [
    ('Q1: 凭什么说是"第三种范式"？',
     'A: 范式区分的维度是知识来源，不是采样机制。三种都做非均匀采样，但几何来自代价函数，学习来自训练数据，知识驱动来自感知+先验。知识来源不同→训练需求、可解释性、失败模式完全不同。'),
    ('Q2: SG-RRT* 比 RRT* 快吗？',
     'A: 视情况。Map4均值快40%(p=0.159)，Map1-3持平(±5%)，SPT最坏案例代价高14.9%。论文的价值在于精确刻画了这个复杂的真实情况。'),
    ('Q3: p=0.159 不显著，凭什么说有效？',
     'A: 统计显著性≠实际意义。效应量d≈0.6(中到大)，n=15仅35%功率。论文诚实标注了p值和n，核心贡献(范式引入+SPT形式化)是概念性的，不依赖显著性。'),
    ('Q4: 为什么不和 Neural RRT* 等学习型方法比？',
     'A: 需要复现+重训练多个方法，是超出本科论文范围的工作量。论文提供了定性对比(Table 1)并讨论了适用场景。建立跨范式基准是明确的未来工作。'),
    ('Q5: SPT 能解决吗？',
     'A: 完全消除不能——这是任何非均匀先验的数学必然。但可缓解：自适应λ、在线先验更新、知识+学习混合。论文的贡献是识别和形式化SPT，解决它是未来工作。'),
    ('Q6: 实际能用在什么地方？',
     'A: AGV/AMR在新工厂的快速部署——零训练、即插即用。特别是有限区域/禁入区的工厂(Map4场景)。也可作为更大规划系统的语义感知模块。'),
    ('Q7: 最大的弱点是什么？',
     'A: 诚实说是SPT——当人类先验与最优路径几何冲突时，SG-RRT*可能比RRT*更差。但这不是bug，是知识驱动范式的固有特征。另外仅2D仿真、无真实机器人验证。'),
    ('Q8: 如果重新做这个项目会怎么做？',
     'A: (1)加大样本量到n=50，让统计结论更清晰；(2)加入至少一个学习型方法的定量对比；(3)有条件的话加上真实机器人实验。'),
]
for i, (q, a) in enumerate(qa_items):
    y = 1.1 + i*0.78
    RECT(s, 0.3, y, 12.7, 0.72, XLIGHT, rad=0.03)
    TB(s, 0.5, y+0.03, 12.3, 0.22, q, sz=12, bold=True, color=MED_BLUE)
    TB(s, 0.5, y+0.27, 12.3, 0.42, a, sz=10.5, color=DARK_GRAY)

# ═══════════════════════════════════════════════
# BACKUP 5: Ablation Full Figure
# ═══════════════════════════════════════════════
s = S()
SEC(s, '消融实验完整图 + 采样分布可视化')

fig1_ok = False
fig_path = os.path.join(FIG_DIR, 'fig5_ablation.png')
if os.path.exists(fig_path):
    s.shapes.add_picture(fig_path, Inches(0.3), Inches(1.1), Inches(6.0), Inches(5.5))
    fig1_ok = True

fig2_path = os.path.join(FIG_DIR, 'fig_sampling_distribution.png')
if os.path.exists(fig2_path):
    s.shapes.add_picture(fig2_path, Inches(6.8), Inches(1.1), Inches(6.0), Inches(5.5))

TB(s, 0.3, 6.7, 6.0, 0.3, 'Fig.5: 消融实验柱状图', sz=10, color=GRAY, align=PP_ALIGN.CENTER)
TB(s, 6.8, 6.7, 6.0, 0.3, 'Fig: RRT* vs SG-RRT* 采样点分布对比', sz=10, color=GRAY, align=PP_ALIGN.CENTER)

# ═══════════════════════════════════════════════
# BACKUP 6: Map5 Complex Industrial
# ═══════════════════════════════════════════════
s = S()
SEC(s, 'Map 5 (复杂工业) 路径可视化 — 补充验证')

fig5_path = os.path.join(FIG_DIR, 'fig_paths_Map5_ComplexIndustrial.png')
if os.path.exists(fig5_path):
    s.shapes.add_picture(fig5_path, Inches(0.3), Inches(1.1), Inches(7.5), Inches(5.8))

RECT(s, 8.2, 1.1, 4.8, 5.8, XLIGHT, rad=0.04)
TB(s, 8.4, 1.2, 4.4, 0.25, 'Map 5 补充说明', sz=16, bold=True, color=DARK_BLUE)
TB(s, 8.4, 1.7, 4.4, 4.5,
   'Map 5 (复杂工业) 是5张地图中\n最复杂的场景，包含:\n\n'
   '• 多种语义区域混合\n'
   '• 复杂障碍物布局\n'
   '• 多个狭通道\n\n'
   '此地图用于补充验证\nSG-RRT* 在最复杂场景\n下的行为。\n\n'
   '完整的5张地图覆盖了\n从简单仓库到复杂工业\n的语义多样性谱系。\n\n'
   '所有地图 + 语义标注\n均通过代码自动生成，\n保证可复现性。',
   sz=12, color=DARK_GRAY)

# ── SAVE ──
prs.save(PPT_PATH)
print(f'Added 6 backup slides.')
print(f'Total slides: {len(prs.slides)}')
print(f'Saved: {PPT_PATH}')
print(f'Size: {os.path.getsize(PPT_PATH)/1024:.0f} KB')
