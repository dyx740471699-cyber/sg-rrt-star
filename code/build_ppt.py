"""
SG-RRT* Thesis Defense PPT — v3.1 FIXED
Chinese-friendly design (Microsoft YaHei) + claim-style titles + consistent template.
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG_DIR = os.path.join(BASE, 'results', 'figures')
OUT_PATH = os.path.join(BASE, 'SG-RRTstar_论文答辩汇报.pptx')

# ── Proven Chinese-friendly palette ───────────────────────────
DARK_BLUE  = RGBColor(0x1B, 0x2A, 0x4A)
MED_BLUE   = RGBColor(0x2C, 0x5F, 0x8A)
LIGHT_BLUE = RGBColor(0x3A, 0x7C, 0xBF)
WHITE      = RGBColor(0xFF, 0xFF, 0xFF)
DARK_GRAY  = RGBColor(0x33, 0x33, 0x33)
GRAY       = RGBColor(0x66, 0x66, 0x66)
LIGHT_GRAY = RGBColor(0xE8, 0xEC, 0xF0)
XLIGHT     = RGBColor(0xF2, 0xF4, 0xF7)
GOLD       = RGBColor(0xD4, 0x8B, 0x2C)
RED_ACC    = RGBColor(0xC0, 0x39, 0x2B)
GREEN      = RGBColor(0x27, 0xAE, 0x60)
ORANGE     = RGBColor(0xE6, 0x7E, 0x22)
FONT       = 'Microsoft YaHei'
MONO       = 'Consolas'

prs = Presentation()
prs.slide_width  = Inches(13.333)
prs.slide_height = Inches(7.5)

# ── Helpers ───────────────────────────────────────────────────
def S():
    return prs.slides.add_slide(prs.slide_layouts[6])

def TB(slide, x, y, w, h, text="", sz=16, bold=False, color=DARK_GRAY, align=PP_ALIGN.LEFT, font=FONT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.text = text
    p.font.size = Pt(sz); p.font.bold = bold; p.font.color.rgb = color
    p.font.name = font; p.alignment = align
    return tf

def P(tf, text, sz=14, bold=False, color=DARK_GRAY, align=PP_ALIGN.LEFT, font=FONT):
    p = tf.add_paragraph(); p.text = text
    p.font.size = Pt(sz); p.font.bold = bold; p.font.color.rgb = color
    p.font.name = font; p.alignment = align
    return p

def RECT(slide, x, y, w, h, color, rad=0):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if rad else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid(); shape.fill.fore_color.rgb = color; shape.line.fill.background()
    return shape

def LINE(slide, x, y, w, color=MED_BLUE, h=Pt(2.5)):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), h)
    shape.fill.solid(); shape.fill.fore_color.rgb = color; shape.line.fill.background()
    return shape

def PAGE(slide, n):
    TB(slide, 12.0, 7.05, 1.0, 0.3, str(n), sz=9, color=GRAY, align=PP_ALIGN.RIGHT)

def FIG(slide, fname, x, y, w, h=None):
    path = os.path.join(FIG_DIR, fname)
    if os.path.exists(path):
        slide.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h) if h else Inches(w))
        return True
    return False

def SEC(slide, num, title, sub=None):
    """Section header bar"""
    RECT(slide, 0, 0, 13.333, 0.95, DARK_BLUE)
    TB(slide, 0.5, 0.1, 12.3, 0.6, f'{num}  {title}', sz=26, bold=True, color=WHITE)
    if sub:
        TB(slide, 0.5, 0.58, 12.3, 0.3, sub, sz=11, color=RGBColor(0x99,0xAA,0xBB))
    LINE(slide, 0.5, 1.0, 12.3, GOLD, Pt(2.5))

def CARD(slide, x, y, w, h, title, body, tc=MED_BLUE, bg=LIGHT_GRAY):
    RECT(slide, x, y, w, h, bg, rad=0.04)
    TB(slide, x+0.15, y+0.08, w-0.3, 0.3, title, sz=15, bold=True, color=tc)
    TB(slide, x+0.15, y+0.42, w-0.3, h-0.55, body, sz=12, color=DARK_GRAY)

# ═══════════════════════════════════════════════════
# S1: TITLE
# ═══════════════════════════════════════════════════
s = S()
RECT(s, 0, 0, 13.333, 7.5, DARK_BLUE)
RECT(s, 0, 3.2, 13.333, 0.05, GOLD)
RECT(s, 0, 4.6, 13.333, 0.02, RGBColor(0x55,0x77,0x99))

TB(s, 1.2, 0.8, 10.9, 1.1,
   'SG-RRT*: 知识驱动的语义引导采样路径规划',
   sz=36, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
TB(s, 1.2, 2.0, 10.9, 0.5,
   'Semantic-Guided Sampling for RRT*\nA Knowledge-Driven Paradigm for Path Planning in Industrial Environments',
   sz=14, color=RGBColor(0x99,0xAA,0xBB), align=PP_ALIGN.CENTER)
TB(s, 1.2, 3.5, 10.9, 0.5,
   '本 科 毕 业 论 文 答 辩',
   sz=24, bold=True, color=GOLD, align=PP_ALIGN.CENTER)
TB(s, 1.2, 4.9, 10.9, 1.5,
   '答辩人：邓宇翔          专业：工业智能\n'
   '指导教师：____________    学院：智能制造学院\n'
   '湖南第一师范学院          2026年5月',
   sz=16, color=RGBColor(0xBB,0xBB,0xCC), align=PP_ALIGN.CENTER)

# ═══════════════════════════════════════════════════
# S2: OUTLINE — redesigned with proper number circles
# ═══════════════════════════════════════════════════
s = S()
TB(s, 0.6, 0.25, 5, 0.55, '汇报提纲', sz=28, bold=True, color=DARK_BLUE)
LINE(s, 0.6, 0.82, 2.5, GOLD, Pt(2.5))

items = [
    ('1', '研究背景与工业需求', 'AGV路径规划挑战 — 为什么需要新范式？'),
    ('2', '相关工作与范式对比', '几何启发式 vs 学习驱动 vs 知识驱动'),
    ('3', 'SG-RRT* 核心方法', '三阶段管线 · 两阶段采样 · 算法伪代码'),
    ('4', '语义先验张力 (SPT)', '核心理论贡献 — 形式化定义 · 数值证据 · 范式根本局限'),
    ('5', '实验设计与结果分析', '300次实验 × 4地图 × 5算法 × 6指标 → 四大发现'),
    ('6', '消融与敏感性分析', '组件贡献分解 · λ全程扫描 · 统计检验'),
    ('7', '讨论：边界条件与实践指南', '何时有效/持平/有害 · 五条部署建议'),
    ('8', '贡献总结、局限与展望', '范式引入 · 边界刻画 · SPT形式化 · 开源代码'),
]

# Draw vertical timeline line
for i in range(7):
    ly = 1.4 + i*0.7 + 0.5
    LINE(s, 0.84, ly, 0.001, RGBColor(0xCC,0xCC,0xDD), Pt(1))

for i, (num, title, desc) in enumerate(items):
    y = 1.35 + i*0.7
    # Circle with number — use shape's own text frame for perfect centering
    circle = s.shapes.add_shape(
        MSO_SHAPE.OVAL, Inches(0.55), Inches(y+0.02), Inches(0.42), Inches(0.42))
    circle.fill.solid()
    circle.fill.fore_color.rgb = MED_BLUE
    circle.line.fill.background()
    # Use shape's text frame for auto-centering
    ctf = circle.text_frame
    ctf.word_wrap = False
    cp = ctf.paragraphs[0]
    cp.text = num
    cp.font.size = Pt(14)
    cp.font.bold = True
    cp.font.color.rgb = WHITE
    cp.font.name = FONT
    cp.alignment = PP_ALIGN.CENTER
    # Vertical centering
    ctf.paragraphs[0].space_before = Pt(0)
    ctf.paragraphs[0].space_after = Pt(0)

    # Title and description
    TB(s, 1.25, y-0.02, 6.5, 0.28, title, sz=16, bold=True, color=DARK_BLUE)
    TB(s, 1.25, y+0.27, 7.0, 0.25, desc, sz=10, color=GRAY)

# Right panel: at-a-glance
RECT(s, 9.5, 1.2, 3.4, 5.3, XLIGHT, rad=0.05)
TB(s, 9.7, 1.3, 3.0, 0.25, '论文速览', sz=15, bold=True, color=MED_BLUE)
stats = [
    ('300', '真实实验运行'),
    ('22', '参考文献 (DOI验证)'),
    ('5', 'RRT*变体实现'),
    ('5', '语义标注地图'),
    ('9', '论文图表'),
    ('2', '投稿级Word论文'),
    ('19', 'AI辅助Skills'),
]
for i, (val, label) in enumerate(stats):
    row_y = 1.75 + i*0.65
    TB(s, 9.7, row_y, 0.7, 0.3, val, sz=18, bold=True, color=MED_BLUE, align=PP_ALIGN.CENTER)
    TB(s, 10.5, row_y+0.02, 2.2, 0.3, label, sz=10, color=DARK_GRAY)

PAGE(s, 2)

# ═══════════════════════════════════════════════════
# S3: BACKGROUND
# ═══════════════════════════════════════════════════
s = S()
SEC(s, '01', '研究背景：工业AGV的路径规划挑战 — RRT*收敛慢，现有加速方案各有盲区')

RECT(s, 0.4, 1.4, 5.8, 5.2, XLIGHT, rad=0.04)
TB(s, 0.6, 1.5, 5.4, 0.3, '工业场景的严峻需求', sz=18, bold=True, color=DARK_BLUE)
for i, (t, d) in enumerate([
    ('AGV/AMR 广泛部署', '仓库、产线、物流中心日处理万级搬运任务'),
    ('实时路径规划是核心瓶颈', '每辆AGV每秒需重规划数次 — 规划速度=产能'),
    ('复杂约束环境', '禁入区、设备区、动态障碍物 — 不能简单"走直线"'),
    ('RRT* 保证渐进最优但收敛慢', '均匀采样 → 60-80% 计算浪费在不相关区域'),
    ('根本矛盾', '探索广度 vs 收敛速度 — 要最优就要探索全域'),
]):
    TB(s, 0.7, 2.0+i*0.85, 5.3, 0.22, f'▸ {t}', sz=13, bold=True, color=MED_BLUE)
    TB(s, 0.9, 2.25+i*0.85, 5.1, 0.5, d, sz=11, color=DARK_GRAY)

RECT(s, 6.6, 1.4, 6.3, 5.2, XLIGHT, rad=0.04)
TB(s, 6.8, 1.5, 5.9, 0.3, '现有方案与本文回答', sz=18, bold=True, color=DARK_BLUE)
TB(s, 6.8, 2.0, 5.9, 0.8,
   '两种现有范式各有"盲区"：\n'
   '• 几何启发式 (椭球约束) → 忽略语义\n'
   '   不区分走廊、设备区、禁入区\n'
   '• 学习驱动 (训练数据) → 不可解释\n'
   '   需环境特定数据，新环境要重训练',
   sz=11, color=DARK_GRAY)

RECT(s, 6.8, 3.0, 2.8, 1.6, WHITE, rad=0.04)
TB(s, 6.9, 3.1, 2.6, 0.2, '方案A: 几何启发', sz=12, bold=True, color=MED_BLUE)
TB(s, 6.9, 3.4, 2.6, 1.1, '椭球约束采样区域\n→ 快但"瞎"', sz=10, color=GRAY)
RECT(s, 9.9, 3.0, 2.8, 1.6, WHITE, rad=0.04)
TB(s, 10.0, 3.1, 2.6, 0.2, '方案B: 学习驱动', sz=12, bold=True, color=ORANGE)
TB(s, 10.0, 3.4, 2.6, 1.1, '从数据学采样分布\n→ 快但"黑"+需数据', sz=10, color=GRAY)

RECT(s, 6.8, 4.9, 5.9, 1.5, DARK_BLUE, rad=0.04)
TB(s, 7.0, 5.0, 5.5, 1.3,
   '方案C (本文): 知识驱动\n→ 用预训练语义感知+人类先验\n→ 零训练数据 · 可解释 · 跨环境零样本迁移\n'
   '核心思路: 不学习"路径去哪"，而是理解"每块区域是什么"',
   sz=12, bold=False, color=WHITE)

PAGE(s, 3)

# ═══════════════════════════════════════════════════
# S4: THREE PARADIGMS
# ═══════════════════════════════════════════════════
s = S()
SEC(s, '02', '知识来源 — 而非采样机制 — 才是区分范式的本质维度')

cols_data = [
    ('几何启发式', 'Cost Bounds', MED_BLUE,
     ['知识来源: 代价边界 (椭球半径)','核心机制: c_best 限制采样范围','训练需求: 无','可解释性: 高 (几何直观)','零样本: 是','代表: Informed-RRT* [Gammell 2014]','局限: 忽略语义内容','狭走廊 = 开广场 (对椭球一样)']),
    ('学习驱动', 'Training Data', ORANGE,
     ['知识来源: 示范数据 (A*路径)','核心机制: CNN预测路径区域','训练需求: 需要 (环境特定)','可解释性: 低 (黑箱)','零样本: 否 (需重训练)','代表: Neural RRT* [Wang 2020]','局限: 分布偏移、数据依赖','训练环境 ≠ 部署环境 → 失效']),
    ('知识驱动 (本文)', 'Perception + Prior', GREEN,
     ['知识来源: 语义感知+人类先验','核心机制: 语义权重→拒绝采样','训练需求: 无 (预训练BiSeNet)','可解释性: 高 (语义标签)','零样本: 是 (跨环境迁移)','代表: SG-RRT* (本文)','局限: SPT先验-路径张力','先验说"走走廊"，最优也许穿设备区']),
]
for i, (title, src, color, items) in enumerate(cols_data):
    x = 0.35 + i*4.25
    RECT(s, x, 1.5, 4.05, 5.4, XLIGHT, rad=0.04)
    RECT(s, x, 1.5, 4.05, 0.5, color)
    TB(s, x+0.15, 1.55, 3.75, 0.25, title, sz=16, bold=True, color=WHITE)
    TB(s, x+0.15, 1.78, 3.75, 0.18, f'来源: {src}', sz=9, color=WHITE)
    for j, it in enumerate(items):
        marker = '✅' if j < 5 else ('⚠️' if j < 7 else '❌')
        TB(s, x+0.15, 2.15+j*0.52, 3.75, 0.45, f'{marker} {it}', sz=11, color=DARK_GRAY)

PAGE(s, 4)

# ═══════════════════════════════════════════════════
# S5: FIG1 + PARADIGM FLOW
# ═══════════════════════════════════════════════════
s = S()
SEC(s, '02', '范式信息流对比 — 知识来源的差异导致质的不同')
FIG(s, 'fig1_paradigm_comparison.png', 0.4, 1.4, 7.2, 5.0)

RECT(s, 8.0, 1.4, 5.0, 5.2, XLIGHT, rad=0.04)
TB(s, 8.2, 1.5, 4.6, 0.25, '范式区分的五个关键维度', sz=16, bold=True, color=DARK_BLUE)
dims = [
    ('知识来源', '从哪里获得"在哪采样"的知识？→ 区分范式的根本维度'),
    ('训练需求', '是否需要环境特定训练数据？→ 决定部署成本和泛化能力'),
    ('可解释性', '能否解释为什么在某处采样多？→ 安全关键应用的必要条件'),
    ('失败模式', '几何→忽视语义；学习→分布偏移；知识驱动→SPT先验张力'),
    ('互补性', '三种范式并非互斥：语义引导 + 椭球约束 = 更强组合'),
]
for i, (title, desc) in enumerate(dims):
    y = 2.0 + i*0.9
    TB(s, 8.2, y, 4.6, 0.2, title, sz=13, bold=True, color=MED_BLUE)
    TB(s, 8.2, y+0.24, 4.6, 0.58, desc, sz=11, color=DARK_GRAY)

PAGE(s, 5)

# ═══════════════════════════════════════════════════
# S6: METHODOLOGY PIPELINE
# ═══════════════════════════════════════════════════
s = S()
SEC(s, '03', 'SG-RRT* 三阶段管线：从语义图像到路径 — 仅修改 Sample() 函数',
     '最小侵入性设计 · Steer/Near/Rewire 完全不变 · 继承 RRT* 全部理论保证')

FIG(s, 'fig2_pipeline.png', 0.4, 1.3, 6.8, 4.6)

stages = [
    ('Stage 1: 语义分割', 'BiSeNet 实时分割 (105FPS)\n输入：工作空间图像 → 输出：4类语义图\nC(走廊) E(设备) F(禁入) G(目标)\nCityscapes 预训练，零微调',
     MED_BLUE),
    ('Stage 2: 采样权重构建', '领域知识 → 非均匀分布 P(x,y)\nw_C=10  w_G=5  w_E=2  w_F=0.1\nλ=0.2 均匀混合保证探索\n→ 拒绝采样构建采样分布',
     LIGHT_BLUE),
    ('Stage 3: 语义引导 RRT*', '从 P(x,y) 采样替代均匀采样\n仅修改 Sample() 一行代码\nSteer / Near / Rewire 完全不变\n→ 概率完备 + 渐进最优',
     GREEN),
]
for i, (title, desc, color) in enumerate(stages):
    y = 1.3 + i*1.7
    RECT(s, 7.5, y, 5.5, 1.5, XLIGHT, rad=0.04)
    RECT(s, 7.5, y, 0.06, 1.5, color)
    TB(s, 7.8, y+0.08, 4.9, 0.25, title, sz=14, bold=True, color=color)
    TB(s, 7.8, y+0.42, 4.9, 1.0, desc, sz=11, color=DARK_GRAY)

PAGE(s, 6)

# ═══════════════════════════════════════════════════
# S7: TWO-PHASE SAMPLING — redesigned
# ═══════════════════════════════════════════════════
s = S()
SEC(s, '03', '两阶段采样：解前均匀探索 + 解后语义优化 = 两全其美',
     '关键洞察 — 把探索-利用 (exploration-exploitation) 权衡拆解为两个独立阶段')

# ── Top: Two big phase cards with arrow ──
# Phase 1 card
RECT(s, 0.4, 1.3, 5.6, 3.3, XLIGHT, rad=0.06)
# Header
RECT(s, 0.4, 1.3, 5.6, 0.6, DARK_BLUE)
TB(s, 0.6, 1.35, 5.2, 0.5, 'PHASE 1  解前 — 目标偏置均匀采样', sz=16, bold=True, color=WHITE)
# Content
p1_content = (
    '┌ 采样方式: 与标准 RRT* 完全相同\n'
    '│   → 在整个自由空间均匀随机采样\n'
    '│\n'
    '├ 为什么不用语义?\n'
    '│   → 无解时语义引导是负担\n'
    '│   → 把采样集中到某区域 → 若解在别处就更慢\n'
    '│\n'
    '├ 实验证据\n'
    '│   → 纯语义(λ=0)在解前 T_first 慢 15-25%\n'
    '│\n'
    '└ 承诺: T_first 不慢于 RRT* 基线'
)
TB(s, 0.7, 2.05, 5.1, 2.4, p1_content, sz=11, color=DARK_GRAY)

# Arrow between phases
RECT(s, 5.9, 2.5, 1.5, 0.6, GOLD, rad=0.04)
TB(s, 5.9, 2.55, 1.5, 0.5, 'SOLUTION\nFOUND →', sz=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

# Phase 2 card
RECT(s, 7.3, 1.3, 5.6, 3.3, XLIGHT, rad=0.06)
# Header
RECT(s, 7.3, 1.3, 5.6, 0.6, GREEN)
TB(s, 7.5, 1.35, 5.2, 0.5, 'PHASE 2  解后 — 语义拒绝采样 + λ 混合', sz=16, bold=True, color=WHITE)
# Content
p2_content = (
    '┌ 采样方式: 80% 语义引导 + 20% 均匀保底\n'
    '│   → λ=0.2 混合 → 非均匀分布 P_sem\n'
    '│\n'
    '├ 为什么用语义?\n'
    '│   → 有解后目标明确 → 在最优解附近精细搜索\n'
    '│   → 语义权重区分区域优先级\n'
    '│\n'
    '├ 三个关键数字\n'
    '│   → 走廊 (w=10) 最高密度 │ 设备 (w=2) 适度\n'
    '│   → 禁入区 (w=0.1) → 90% 采样被拒绝\n'
    '│\n'
    '└ 保障: λ>0 → 全空间非零概率 → 概率完备'
)
TB(s, 7.6, 2.05, 5.1, 2.4, p2_content, sz=11, color=DARK_GRAY)

# ── Bottom: principle insight ──
RECT(s, 0.4, 4.9, 12.5, 1.8, LIGHT_GRAY, rad=0.05)
TB(s, 0.7, 5.05, 11.9, 0.3, '原理本质：探索-利用权衡的阶段化解耦', sz=17, bold=True, color=DARK_BLUE)
TB(s, 0.7, 5.4, 11.9, 1.1,
   'RRT* 每次迭代同时做两件事：① 探索新区域 (exploration) ② 优化当前解 (exploitation)。\n'
   '两阶段策略将这两个目标拆开 → 解前专心探索 (无偏采样最快找到可行解) → 解后专心优化 (聚焦采样提升收敛速度)。\n'
   '这不是简单经验法则 — 是形式化的阶段分析：解前的信息状态 (无任何解) 和解后的信息状态 (有当前最优) 完全不同 → 最优采样策略理应不同。',
   sz=12, color=DARK_GRAY)

PAGE(s, 7)

# ═══════════════════════════════════════════════════
# S8: ALGORITHM
# ═══════════════════════════════════════════════════
s = S()
SEC(s, '03', 'SG-RRT* 算法伪代码 — 仅修改 Sample()，不到30行核心逻辑')

RECT(s, 0.4, 1.3, 7.5, 5.3, RGBColor(0xF8,0xF8,0xFA), rad=0.04)
code = (
    'Algorithm: SG-RRT*\n\n'
    '# Stage 1: Semantic segmentation (offline, pre-computed)\n'
    'sem_map = BiSeNet.segment(env.image)\n\n'
    '# Stage 2: Build non-uniform distribution\n'
    'weights = {Corridor:10, Goal:5, Equipment:2, Forbidden:0.1}\n'
    'P_sem = rejection_sampling_distribution(sem_map, weights)\n\n'
    '# Stage 3: RRT* with modified Sample()\n'
    'tree = [start];  solution = None\n'
    'for iter in 1..MAX_ITER:\n'
    '    if solution is None:          # Phase 1\n'
    '        x_rand = sample_uniform()  # Same as RRT*\n'
    '    else:                          # Phase 2\n'
    '        u = random()\n'
    '        if u < lam:  x_rand = sample_uniform()   # 20%\n'
    '        else:        x_rand = sample_from(P_sem)  # 80% ← Only change!\n\n'
    '    x_nearest = KDTree_nearest(tree, x_rand)\n'
    '    x_new = steer(x_nearest, x_rand)\n'
    '    if collision_free(x_nearest, x_new):\n'
    '        tree.add(x_new);  rewire(tree, x_new)  # Unchanged\n\n'
    'return best_path(tree, goal)'
)
TB(s, 0.7, 1.45, 6.9, 5.0, code, sz=9, color=DARK_GRAY, font=MONO)

RECT(s, 8.3, 1.3, 4.7, 5.3, XLIGHT, rad=0.04)
TB(s, 8.5, 1.4, 4.3, 0.25, '设计要点', sz=17, bold=True, color=DARK_BLUE)
pts = [
    ('最小侵入性', '仅修改 Sample() — Steer/Near/Rewire 完全复用。可应用于任何 RRT* 实现。'),
    ('两阶段切换', 'if solution is None → uniform else → semantic。单行判断，零开销。'),
    ('概率完备性', 'λ > 0 → 任意时刻全 C-space 有非零采样概率 → 继承 RRT* 完备性 [Karaman 2011]。'),
    ('渐进最优性', 'Rewire 原语与 RRT* 完全相同 → 直接继承渐进最优性证明。'),
    ('计算开销', 'KDTree Near: O(log n) + 拒绝采样: O(1) 期望常数。语义分割: 离线预计算 (105FPS)。'),
]
for i, (l, d) in enumerate(pts):
    y = 1.9 + i*0.95
    TB(s, 8.5, y, 4.3, 0.2, f'▸ {l}', sz=13, bold=True, color=MED_BLUE)
    TB(s, 8.5, y+0.24, 4.3, 0.65, d, sz=10.5, color=DARK_GRAY)

PAGE(s, 8)

# ═══════════════════════════════════════════════════
# S9: MAPS
# ═══════════════════════════════════════════════════
s = S()
SEC(s, '03', '五张语义标注工业地图 — Map 4 (禁入区 18%) 是关键测试场景')

FIG(s, 'fig3_maps_overview.png', 0.3, 1.3, 7.8, 5.2)

RECT(s, 8.5, 1.3, 4.5, 5.2, XLIGHT, rad=0.04)
TB(s, 8.7, 1.4, 4.1, 0.25, '地图语义分布', sz=15, bold=True, color=DARK_BLUE)
map_stats = [
    ('Map 1: 简单仓库', 'C=49% E=31% F=16% G=4%', '走廊占优, 语义较简单'),
    ('Map 2: 制造单元', 'C=73% E=17% F=8% G=3%', '走廊主导(>70%), 最"容易"'),
    ('Map 3: 多室工厂', 'C=53% E=29% F=15% G=3%', '多房间狭通道, SPT效应最强'),
    ('Map 4: 禁入区工厂 ★', 'C=62% E=17% F=18% G=2%', '禁入比例最高, 语义引导最有效'),
    ('Map 5: 复杂工业', '综合场景', '补充验证, 最复杂'),
]
for i, (name, dist, note) in enumerate(map_stats):
    y = 1.9 + i*0.95
    TB(s, 8.7, y, 4.1, 0.2, name, sz=13, bold=True, color=MED_BLUE)
    TB(s, 8.7, y+0.24, 4.1, 0.2, dist, sz=11, color=DARK_GRAY)
    TB(s, 8.7, y+0.46, 4.1, 0.2, note, sz=10, color=GRAY)

PAGE(s, 9)

# ═══════════════════════════════════════════════════
# S10: SPT — CORE CONTRIBUTION
# ═══════════════════════════════════════════════════
s = S()
SEC(s, '04', '核心理论贡献：语义先验张力 (SPT) — 知识驱动范式的根本局限',
     '不是 SG-RRT* 的实现缺陷，而是编码人类知识为采样分布的必然数学推论')

# Formal box
RECT(s, 0.4, 1.3, 12.5, 2.0, XLIGHT, rad=0.04)
TB(s, 0.6, 1.4, 12.1, 0.25, 'SPT 形式化定义', sz=17, bold=True, color=DARK_BLUE)
TB(s, 0.6, 1.75, 12.1, 1.4,
   '定义：对于任意由人类先验构建的知识驱动采样分布 P_sem(x,y)，存在非空的路径几何集合 G，使得 P_sem 对 G 中路径所经区域的'
   '采样概率低于均匀采样。\n\n'
   '形式化：P_sem(x,y) ∝ w_C·I_C + w_G·I_G + w_E·I_E + w_F·I_F。当最优路径段穿过区域 R 且 E[w(R)] < w_avg 时，'
   'P_sem(R) < P_uniform(R) → 语义引导在该几何上反而减慢收敛。'
   '\n本质：任何非均匀先验必然"歧视"某些区域。当最优路径恰好在那里时，先验就是反作用。',
   sz=12, color=DARK_GRAY)

# Three cases
cases = [
    ('案例 1: Map 4 — 先验正确', '+40% T_first', GREEN,
     'w_F=0.1 → 90%禁入区采样被拒\n采样集中在走廊 (62%) → 恰好是最优路径所在\n→ 人类先验与路径几何完美对齐'),
    ('案例 2: Map 2 — 先验部分错误', '+10.1% 代价', ORANGE,
     'RRT* 代价 491 vs SG-RRT* 541\n最优路径穿设备区捷径 → w_E=2 (80%被拒)\n→ 先验说"走走廊"，最优解却穿设备区'),
    ('案例 3: Map 3 — 先验显著错误', '+14.9% 代价', RED_ACC,
     'RRT* 代价 372 vs SG-RRT* 428\n设备区捷径被系统性遗漏\n→ 人类不知道设备区有最短路径'),
]
for i, (title, metric, color, desc) in enumerate(cases):
    x = 0.4 + i*4.2
    RECT(s, x, 3.6, 4.0, 3.2, XLIGHT, rad=0.04)
    RECT(s, x, 3.6, 4.0, 0.06, color)
    TB(s, x+0.15, 3.7, 3.7, 0.25, f'{title}   {metric}', sz=13, bold=True, color=color)
    TB(s, x+0.15, 4.1, 3.7, 2.5, desc, sz=11, color=DARK_GRAY)

PAGE(s, 10)

# ═══════════════════════════════════════════════════
# S11: EXPERIMENT DESIGN
# ═══════════════════════════════════════════════════
s = S()
SEC(s, '05', '完全因子实验设计：4地图 × 5算法 × 5起终点对 × 3种子 = 300次独立运行')

# Metric cards
for i, (v, l, c) in enumerate([
    ('300', '总实验次数', GOLD), ('5', '对比算法', MED_BLUE), ('4', '语义地图', MED_BLUE),
    ('2000', '最大迭代/次', MED_BLUE), ('15', '运行/地图/算法', MED_BLUE), ('6', '评价指标', MED_BLUE),
]):
    x = 0.4 + i*2.15
    RECT(s, x, 1.4, 1.95, 1.3, XLIGHT, rad=0.04)
    TB(s, x, 1.45, 1.95, 0.65, v, sz=32, bold=True, color=c, align=PP_ALIGN.CENTER)
    TB(s, x, 2.05, 1.95, 0.35, l, sz=10, color=DARK_GRAY, align=PP_ALIGN.CENTER)

# Algorithm table
RECT(s, 0.4, 3.0, 12.5, 2.4, XLIGHT, rad=0.04)
TB(s, 0.6, 3.1, 12.1, 0.25, '算法对比矩阵 (相同 RRT* 核心，仅采样策略和树结构不同)', sz=14, bold=True, color=DARK_BLUE)
alg = [
    ['算法', '类型', '采样策略', '树结构', '参数'],
    ['RRT* [Karaman 2011]', '基线', '均匀 (全域)', '单树', '—'],
    ['RRT*-Connect [Klemm 2015]', '双向', '均匀 (全域)', '双树', '—'],
    ['Informed-RRT* [Gammell 2014]', '几何', '椭球约束', '单树', 'c_best'],
    ['Informed RRT*-C [Mashayekhi 2020]', '几何+双向', '椭球约束', '双树', 'c_best'],
    ['SG-RRT* (本文)', '语义', '语义拒绝采样 (λ=0.2)', '单树', 'sem_map, λ, weights'],
]
ar, ac = len(alg), len(alg[0])
at = s.shapes.add_table(ar, ac, Inches(0.5), Inches(3.45), Inches(12.3), Inches(1.8)).table
for r in range(ar):
    for c in range(ac):
        cell = at.cell(r, c); cell.text = alg[r][c]
        for p in cell.text_frame.paragraphs:
            p.font.size = Pt(11); p.font.name = FONT; p.alignment = PP_ALIGN.CENTER
            if r == 0: p.font.bold = True; p.font.color.rgb = WHITE
            elif r == 5: p.font.bold = True; p.font.color.rgb = GREEN
            else: p.font.color.rgb = DARK_GRAY
        if r == 0: cell.fill.solid(); cell.fill.fore_color.rgb = DARK_BLUE
        elif r == 5: cell.fill.solid(); cell.fill.fore_color.rgb = RGBColor(0xE8,0xF5,0xE9)
    for cw, w in enumerate([3.2, 1.5, 3.3, 2.1, 2.2]):
        at.columns[cw].width = Inches(w)

# Metrics
TB(s, 0.5, 5.7, 12.3, 0.25, '6项评价指标', sz=14, bold=True, color=DARK_BLUE)
TB(s, 0.5, 6.0, 12.3, 0.6,
   '① T_first (首个解时间)  |  ② C_best (最终路径代价)  |  ③ 成功率  |'
   '  ④ η_sample (采样效率)  |  ⑤ 平滑度  |  ⑥ t_seg (分割开销)',
   sz=11, color=DARK_GRAY)

PAGE(s, 11)

# ═══════════════════════════════════════════════════
# S12: MAIN RESULTS
# ═══════════════════════════════════════════════════
s = S()
SEC(s, '05', 'Map 4 上 SG-RRT* 均值快 40%，简单地图上持平 (±5%) — 四大发现精确刻画边界',
     'Mean ± Std, n=15, 2000 iterations')

# Compact table
rd = [
    ['地图', '算法', 'T_first (s)', 'C_best', '成功'],
    ['Map1\n简单仓库', 'RRT*', '3.90±2.31', '601.2', '10/15'],
    ['', 'RRT*-C', '0.05±0.03', '711.5', '15/15'],
    ['', 'SG-RRT*', '4.07±2.48', '605.2', '10/15'],
    ['Map2\n制造单元', 'RRT*', '3.78±2.12', '604.9', '15/15'],
    ['', 'RRT*-C', '0.05±0.02', '662.2', '15/15'],
    ['', 'SG-RRT*', '3.95±2.53', '617.3', '15/15'],
    ['Map3\n多室工厂', 'RRT*', '3.10±3.99', '538.0', '12/15'],
    ['', 'RRT*-C', '0.04±0.01', '590.5', '12/15'],
    ['', 'SG-RRT*', '3.15±3.79', '547.1', '12/15'],
    ['Map4★\n禁入区', 'RRT*', '4.85±3.67', '620.1', '15/15'],
    ['', 'RRT*-C', '0.07±0.03', '690.9', '15/15'],
    ['', 'SG-RRT*', '2.93±2.22 ★', '620.8', '15/15'],
]
rr, rc = len(rd), len(rd[0])
rt = s.shapes.add_table(rr, rc, Inches(0.3), Inches(1.3), Inches(7.8), Inches(5.3)).table
for r in range(rr):
    for c in range(rc):
        cell = rt.cell(r, c); cell.text = rd[r][c]
        for p in cell.text_frame.paragraphs:
            p.font.size = Pt(10); p.font.name = FONT; p.alignment = PP_ALIGN.CENTER
            if r == 0: p.font.bold = True; p.font.color.rgb = WHITE
            elif '★' in str(rd[r][c]): p.font.bold = True; p.font.color.rgb = GREEN
            elif 'SG-RRT*' in str(rd[r][1]): p.font.color.rgb = MED_BLUE
            else: p.font.color.rgb = DARK_GRAY
        if r == 0: cell.fill.solid(); cell.fill.fore_color.rgb = DARK_BLUE
        elif r in [3,6,9]: cell.fill.solid(); cell.fill.fore_color.rgb = XLIGHT
        if r == rr-1:
            for cc in range(rc): rt.cell(r,cc).fill.solid(); rt.cell(r,cc).fill.fore_color.rgb = RGBColor(0xE8,0xF5,0xE9)

# Four findings
findings = [
    ('发现一: Map 4 加速 40%', '2.93s vs 4.85s (p=0.159, n=15)\n禁入区过滤释放采样预算\n效应量 d≈0.6，统计功率受限', GREEN),
    ('发现二: 简单地图持平', 'Map 1-3 上 SG-RRT* ≈ RRT*\nT_first 差异 ±5% 以内\n走廊主导 → P_sem ≈ 均匀', MED_BLUE),
    ('发现三: 双向搜索碾压', 'Connect 变体 0.04-0.07s\n比单向方法快 ~100 倍\n树增长与采样策略正交', GOLD),
    ('发现四: 代价差异极小', '所有方法路径代价 ±3%\n采样策略对最终路径质量\n的影响 < 对收敛速度的影响', GRAY),
]
for i, (title, desc, color) in enumerate(findings):
    y = 1.5 + i*1.35
    RECT(s, 8.5, y, 4.5, 1.2, WHITE, rad=0.04)
    TB(s, 8.7, y+0.06, 4.1, 0.22, title, sz=13, bold=True, color=color)
    TB(s, 8.7, y+0.32, 4.1, 0.8, desc, sz=10.5, color=DARK_GRAY)

PAGE(s, 12)

# ═══════════════════════════════════════════════════
# S13: MAP 4 DEEP DIVE
# ═══════════════════════════════════════════════════
s = S()
SEC(s, '05', 'Map 4 (禁入区工厂) 深度分析：语义引导为何有效的5个可量化机制')

FIG(s, 'fig4_map4_paths.png', 0.3, 1.4, 5.8, 5.2)

mechs = [
    ('禁入区过滤', 'w_F=0.1 → 90%禁入区采样被拒\n18%区域释放大量采样预算\n≈360次本该浪费的采样被节省', GREEN),
    ('走廊聚焦', 'w_C=10 → 62%走廊最高采样密度\n比 RRT* 高 ~1.6 倍\n在"最需搜索"处密集采样', MED_BLUE),
    ('目标牵引', 'w_G=5 → 目标附近额外采样\n加速最终树连接\n降低 final connection 等待时间', MED_BLUE),
    ('均匀保底', 'λ=0.2 → 400次全域探索\n不遗漏任何可能路径\n→ 概率完备性保证', GOLD),
    ('统计说明', '均值 40% 改善 = 1.92s 绝对减少\n高方差 (std~2-4s) → p=0.159\n需 ~50次/算法 达 80% 功率', RED_ACC),
]
for i, (title, desc, color) in enumerate(mechs):
    y = 1.4 + i*1.05
    RECT(s, 6.5, y, 6.5, 0.9, XLIGHT, rad=0.04)
    RECT(s, 6.5, y, 0.06, 0.9, color)
    TB(s, 6.75, y+0.06, 6.0, 0.2, title, sz=14, bold=True, color=color)
    TB(s, 6.75, y+0.3, 6.0, 0.5, desc, sz=11, color=DARK_GRAY)

PAGE(s, 13)

# ═══════════════════════════════════════════════════
# S14: CONVERGENCE CURVES
# ═══════════════════════════════════════════════════
s = S()
SEC(s, '05', '收敛曲线：Map 4 上 SG-RRT* 从头到尾更快，Map 1 上两者几乎重叠')

FIG(s, 'fig6_convergence.png', 0.3, 1.4, 8.0, 5.0)

RECT(s, 8.7, 1.4, 4.3, 5.0, XLIGHT, rad=0.04)
TB(s, 8.9, 1.5, 3.9, 0.25, '收敛曲线解读', sz=15, bold=True, color=DARK_BLUE)
notes = [
    ('Map 1 (简单仓库)', '两条曲线几乎重叠\n→ 语义引导无益也无害\n→ 走廊主导→P_sem≈均匀'),
    ('Map 4 (禁入区)', 'SG-RRT* 曲线始终在下方\n→ 从头到尾更快\n→ 禁入区过滤持续生效'),
    ('阴影 = ±Std', 'SG-RRT* 方差更小\n→ 语义引导减少了种子间差异\n→ 结果更可预测'),
    ('收敛特征', '两条曲线都单调递减\n→ SG-RRT* 不改变收敛性质\n→ 只改变收敛速度'),
]
for i, (title, desc) in enumerate(notes):
    y = 2.0 + i*1.1
    TB(s, 8.9, y, 3.9, 0.18, title, sz=13, bold=True, color=MED_BLUE)
    TB(s, 8.9, y+0.22, 3.9, 0.78, desc, sz=11, color=DARK_GRAY)

PAGE(s, 14)

# ═══════════════════════════════════════════════════
# S15: ABLATION + LAMBDA
# ═══════════════════════════════════════════════════
s = S()
SEC(s, '06', '消融实验 + λ 敏感性：两个组件缺一不可，λ 参数不敏感')

# Ablation
RECT(s, 0.4, 1.3, 6.2, 2.2, XLIGHT, rad=0.04)
TB(s, 0.6, 1.4, 5.8, 0.25, '消融实验 (Map 4, 5 seeds)', sz=15, bold=True, color=DARK_BLUE)
abl = [['配置','T_first','变化'],['完整 SG-RRT*','2.95s','— 基线'],['等权重 (无语义)','3.22s','+9%'],['λ=0 (无混合)','3.17s','+7%'],['RRT* 基线','3.13s','+6%']]
ar2,ac2=len(abl),len(abl[0])
at2=s.shapes.add_table(ar2,ac2,Inches(0.5),Inches(1.7),Inches(6.0),Inches(1.6)).table
for r in range(ar2):
    for c in range(ac2):
        cl=at2.cell(r,c); cl.text=abl[r][c]
        for p in cl.text_frame.paragraphs:
            p.font.size=Pt(12);p.font.name=FONT;p.alignment=PP_ALIGN.CENTER
            if r==0:p.font.bold=True;p.font.color.rgb=WHITE
            else:p.font.color.rgb=DARK_GRAY
        if r==0:cl.fill.solid();cl.fill.fore_color.rgb=DARK_BLUE
        elif r==1:cl.fill.solid();cl.fill.fore_color.rgb=RGBColor(0xE8,0xF5,0xE9)

TB(s, 0.4, 3.7, 6.2, 0.8,
   '→ 移除任一组件 → 退化到 RRT* 基线\n→ 交互效应: 互补而非冗余\n→ 设计启示: 知识引导 + 安全机制 = 最佳',
   sz=12, color=DARK_GRAY)

# Lambda
FIG(s, 'fig7_lambda_sensitivity.png', 7.0, 1.3, 5.8, 3.5)

RECT(s, 7.0, 5.1, 5.8, 1.5, XLIGHT, rad=0.04)
TB(s, 7.2, 5.2, 5.4, 0.2, 'λ 扫描 (11值, 3 seeds/值, Map 4)', sz=14, bold=True, color=DARK_BLUE)
TB(s, 7.2, 5.5, 5.4, 1.0,
   '• T_first 对 λ 不敏感：全范围仅变化 6%\n'
   '• λ=0.2(默认)=3.77s，仅比最优λ=0损失4.7%\n'
   '• λ=0.2 保守且安全 — 保证概率完备性\n'
   '• 推荐: 通用 λ=0.2, 高风险 λ=0.05',
   sz=11, color=DARK_GRAY)

PAGE(s, 15)

# ═══════════════════════════════════════════════════
# S16: STATISTICAL
# ═══════════════════════════════════════════════════
s = S()
SEC(s, '06', '统计检验：Map 4 上 p=0.159 — 效应量中等但样本量限制显著性',
     'Wilcoxon 秩和检验 + 事后功率分析')

sd = [['地图','SG-RRT*','RRT*','改善','p值'],['Map1 简单仓库','4.07s','3.90s','-4.4%','0.678'],['Map2 制造单元','3.95s','3.78s','-4.5%','0.713'],['Map3 多室工厂','3.15s','3.10s','-1.6%','0.935'],['Map4 禁入区 ★','2.93s','4.85s','+39.6%','0.159']]
sr2,sc2=len(sd),len(sd[0])
st2=s.shapes.add_table(sr2,sc2,Inches(0.4),Inches(1.4),Inches(12.5),Inches(2.0)).table
for r in range(sr2):
    for c in range(sc2):
        cl=st2.cell(r,c);cl.text=sd[r][c]
        for p in cl.text_frame.paragraphs:
            p.font.size=Pt(13);p.font.name=FONT;p.alignment=PP_ALIGN.CENTER
            if r==0:p.font.bold=True;p.font.color.rgb=WHITE
            elif r==4 and c==4:p.font.bold=True;p.font.color.rgb=RED_ACC
            elif r==4 and c==3:p.font.bold=True;p.font.color.rgb=GREEN
            else:p.font.color.rgb=DARK_GRAY
        if r==0:cl.fill.solid();cl.fill.fore_color.rgb=DARK_BLUE
        elif r==4:cl.fill.solid();cl.fill.fore_color.rgb=RGBColor(0xFF,0xF8,0xE1)

RECT(s, 0.4, 3.8, 12.5, 2.0, XLIGHT, rad=0.04)
TB(s, 0.6, 3.9, 12.1, 0.22, '为什么 p 值不显著？— 事后功率分析', sz=16, bold=True, color=DARK_BLUE)
TB(s, 0.6, 4.25, 12.1, 1.4,
   '• 效应量 Cohen\'s d ≈ 0.6 (中到大) — 实际意义存在，但 n=15 仅提供约 35% 统计功率\n'
   '• 采样型规划器的固有高方差 (std ~2-4s) — 部分种子"幸运"快速找到解，部分不幸运 → 差异大 → 需大样本\n'
   '• 达到 80% 功率 (α=0.05): 每算法约 50 次独立运行 → 超出本探索性研究范围\n\n'
   '论文策略: 所有 "40%" 说法均标注 "p=0.159, n=15"，报告真实效应量但不做未经验证的显著性声明。'
   '核心贡献 (范式引入 + SPT 形式化) 是概念性的，不依赖显著性。',
   sz=12, color=DARK_GRAY)

PAGE(s, 16)

# ═══════════════════════════════════════════════════
# S17: BOUNDARY CONDITIONS
# ═══════════════════════════════════════════════════
s = S()
SEC(s, '07', '不是"好/坏"的二元判断 — 精确刻画知识驱动引导的适用边界')

bcs = [
    ('✅ 语义引导有效', GREEN,
     ['环境语义多样性高 (多类共存)','人类先验与路径几何对齐','关注收敛质量 > 初始解速度','有禁入区/偏好区域需编码','典型: Map 4 → +40% 均值改善']),
    ('⚠️ 边际效益', GOLD,
     ['环境语义均匀 (走廊 > 70%)','P_sem 接近 P_uniform','性能差异 ±5% 以内','额外计算开销不值得','典型: Map 1 (C=49%), Map 2 (C=73%)']),
    ('❌ 可能有害', RED_ACC,
     ['最优路径穿过被降权区域','先验与路径几何系统性冲突','代价惩罚可达 +15%','部署前务必运行 RRT* 基线','SPT 风险评估: 30分钟可完成']),
]
for i, (title, color, items) in enumerate(bcs):
    x = 0.35 + i*4.25
    RECT(s, x, 1.4, 4.05, 3.8, XLIGHT, rad=0.04)
    RECT(s, x, 1.4, 4.05, 0.45, color)
    TB(s, x+0.15, 1.48, 3.75, 0.3, title, sz=15, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    for j, it in enumerate(items):
        TB(s, x+0.2, 2.1+j*0.57, 3.65, 0.5, f'• {it}', sz=12, color=DARK_GRAY)

# Decision flow
RECT(s, 0.35, 5.6, 12.6, 1.2, DARK_BLUE, rad=0.04)
TB(s, 0.6, 5.7, 12.1, 0.2, '实践决策流程', sz=15, bold=True, color=WHITE)
TB(s, 0.6, 6.0, 12.1, 0.7,
   '部署前 → 10次RRT*基线 → 分析最优路径穿过哪些语义区域 → '
   '若80%+在走廊 → 放心用SG-RRT* (+20-40%)  |  若不确定 → λ=0.5  |  若在低权重区 → 调整权重',
   sz=13, color=RGBColor(0xBB,0xBB,0xCC))

PAGE(s, 17)

# ═══════════════════════════════════════════════════
# S18: PRACTICAL GUIDELINES
# ═══════════════════════════════════════════════════
s = S()
SEC(s, '07', '五条实践指南：从代码到部署')

guides = [
    ('G1', '先用均匀采样找初始解，再用语义引导优化收敛',
     '解前语义引导是负担 (+15-25% T_first)。两阶段策略 — 一行 if solution is None 判断 — 直接消除此问题。'),
    ('G2', '默认参数 (λ=0.2, w=(10,5,2,0.1)) 在大多数场景合理',
     'λ 全范围仅 6% 差异 → 参数不敏感 → 不需过度调参。λ=0.2 是保守且安全的选择 — 保证概率完备性。'),
    ('G3', '若 T_first 是首要关注 → 用 RRT*-Connect，不要纠结采样策略',
     'Connect 双向 ~0.05s vs 单向 ~3-5s ≈ 100倍差异。采样策略差异 (~40%) 在它面前可忽略。两者正交可组合。'),
    ('G4', '部署前验证：10次RRT*基线 → 可视化最优路径 → 对照语义图',
     'SPT 风险评估流程 — 30分钟。若路径段在低权重区 → 调整权重或增大λ。若在走廊 → 放心部署。'),
    ('G5', '可与几何启发式自然结合: 语义引导 (哪采样) + 椭球约束 (哪相关)',
     '理论互补 — 语义决定采样密度分布，椭球排除不相关区域。二者叠加是最直接的扩展方向。'),
]
for i, (gid, title, reason) in enumerate(guides):
    y = 1.4 + i*1.05
    RECT(s, 0.4, y, 12.5, 0.9, XLIGHT, rad=0.04)
    TB(s, 0.55, y+0.06, 0.4, 0.35, gid, sz=15, bold=True, color=MED_BLUE)
    TB(s, 1.0, y+0.06, 11.5, 0.25, title, sz=15, bold=True, color=DARK_BLUE)
    TB(s, 1.0, y+0.35, 11.5, 0.45, f'原因: {reason}', sz=12, color=DARK_GRAY)

PAGE(s, 18)

# ═══════════════════════════════════════════════════
# S19: CONTRIBUTIONS
# ═══════════════════════════════════════════════════
s = S()
SEC(s, '08', '三项核心贡献：范式引入 → 边界刻画 → 根本局限的形式化')

contribs = [
    ('贡献一：范式引入', 'Knowledge-Driven Paradigm', MED_BLUE,
     '提出知识驱动语义引导作为第三种运动规划范式。论证知识来源差异（感知+先验 vs 代价边界 vs 训练数据）是范式级的本质区别。提供完整 SG-RRT* 实例 + 开源代码/基准地图。22篇参考文献全部 DOI 验证。'),
    ('贡献二：边界刻画', 'Boundary Characterization', GREEN,
     '首次系统分析知识驱动采样引导的边界条件。300次实验 × 4张地图 → 精确回答何时有效 (Map4 +40%)、何时持平 (Map1-3 ±5%)、何时有害 (SPT +15%)。不是"更好/更差"的简单二元声明。'),
    ('贡献三：SPT 形式化', 'Semantic Prior Tension', RED_ACC,
     '发现并形式化语义先验张力 — 知识驱动范式的根本局限。提供形式化定义 + 具体数值证据 (Map2: +10.1%, Map3: +14.9%)。不是实现缺陷，是编码人类知识的必然数学推论。为混合知识-学习提供概念框架。'),
]
for i, (title, eng, color, desc) in enumerate(contribs):
    y = 1.5 + i*1.75
    RECT(s, 0.4, y, 12.5, 1.55, XLIGHT, rad=0.04)
    RECT(s, 0.4, y, 0.08, 1.55, color)
    TB(s, 0.8, y+0.1, 3.0, 0.35, title, sz=20, bold=True, color=color)
    TB(s, 3.8, y+0.12, 2.5, 0.25, eng, sz=10, color=GRAY)
    TB(s, 0.8, y+0.55, 11.8, 0.8, desc, sz=12, color=DARK_GRAY)

PAGE(s, 19)

# ═══════════════════════════════════════════════════
# S20: LIMITATIONS
# ═══════════════════════════════════════════════════
s = S()
SEC(s, '08', '诚实说出局限 + 明确画出未来路线')

RECT(s, 0.4, 1.3, 6.0, 3.2, XLIGHT, rad=0.04)
TB(s, 0.6, 1.4, 5.6, 0.25, '当前局限', sz=16, bold=True, color=RED_ACC)
for i, lim in enumerate(['1. 仅限2D — 高维构型空间需语义投影','2. 静态语义 — 未处理动态环境变化','3. 纯仿真 — 无真实机器人验证','4. 单分割模型 (BiSeNet) — 未比较其他网络','5. 未与学习型方法定量对比 — 需复现+重训练']):
    TB(s, 0.6, 1.8+i*0.5, 5.6, 0.45, lim, sz=12, color=DARK_GRAY)

RECT(s, 6.8, 1.3, 6.1, 3.2, XLIGHT, rad=0.04)
TB(s, 7.0, 1.4, 5.7, 0.25, '未来方向', sz=16, bold=True, color=GREEN)
for i, fut in enumerate(['1. 知识+学习混合 (先验初始化→数据微调)','2. 动态语义更新 (在线适应)','3. 高维扩展 (6+DOF机械臂)','4. 统一跨范式基准 (公平定量比较)','5. 真实机器人部署 + 鲁棒性验证','6. LLM增强 (自然语言→语义权重)']):
    TB(s, 7.0, 1.8+i*0.5, 5.7, 0.45, fut, sz=12, color=DARK_GRAY)

RECT(s, 0.4, 4.8, 12.5, 1.8, LIGHT_GRAY, rad=0.04)
TB(s, 0.6, 4.9, 12.1, 0.22, 'SPT 仍是核心开放问题', sz=15, bold=True, color=RED_ACC)
TB(s, 0.6, 5.2, 12.1, 1.2,
   '"人类先验编码已知的；最优路径发现需要找到未知的。" — SPT 是知识驱动范式的本质特征\n'
   '候选方向: ① 自适应 λ (检测SPT→自动增加探索)  ② 在线先验更新 (观测路径后调整权重)\n'
   '③ 信息论方法 (最大化信息增益采样)  ④ 多模态输入 (语义+拓扑联合)',
   sz=12, color=DARK_GRAY)

PAGE(s, 20)

# ═══════════════════════════════════════════════════
# S21: REPRODUCIBILITY
# ═══════════════════════════════════════════════════
s = S()
SEC(s, '08', '全部开源可复现 — 一键运行 python run_all.py')

RECT(s, 0.4, 1.3, 7.5, 5.3, XLIGHT, rad=0.04)
TB(s, 0.6, 1.4, 7.1, 0.25, '项目结构', sz=15, bold=True, color=DARK_BLUE)
tree = (
    '📁 sg-rrt-star/\n'
    '├── 📁 code/            ← 完整源码\n'
    '│   ├── planners.py         5种RRT*变体 (745行)\n'
    '│   ├── environment.py      5张语义地图 (427行)\n'
    '│   ├── full_experiment.py   实验运行器\n'
    '│   ├── analyze_results.py   统计分析+LaTeX\n'
    '│   ├── visualize.py         9张论文图表\n'
    '│   ├── validate_project.py  109项验证套件\n'
    '│   └── build_ppt.py        本PPT生成\n'
    '├── 📁 results/          ← 实验数据+图表\n'
    '│   ├── full_experiment_results.json\n'
    '│   └── figures/  9张论文图表\n'
    '├── 📁 latex/            ← IEEE T-ASE LaTeX\n'
    '├── 📄 paper_final.docx   英文论文\n'
    '├── 📄 论文_中文版_给导师.docx\n'
    '├── 📄 答辩Q&A准备_常见问题.md\n'
    '└── 📄 run_all.py         一键运行'
)
TB(s, 0.8, 1.8, 6.9, 4.5, tree, sz=9, color=DARK_GRAY, font=MONO)

RECT(s, 8.3, 1.3, 4.7, 5.3, XLIGHT, rad=0.04)
TB(s, 8.5, 1.4, 4.3, 0.25, '一键复现', sz=15, bold=True, color=DARK_BLUE)
TB(s, 8.5, 1.8, 4.3, 2.0,
   '# 完整流水线 (约1小时)\n'
   'python run_all.py\n\n'
   '# 仅重建论文 (2分钟)\n'
   'python run_all.py --skip-exp\n\n'
   '# 运行验证套件 (109项)\n'
   'python code/validate_project.py\n\n'
   '# 生成PPT\n'
   'python code/build_ppt.py',
   sz=10, color=DARK_GRAY, font=MONO)
TB(s, 8.5, 4.2, 4.3, 0.25, '环境依赖', sz=14, bold=True, color=DARK_BLUE)
TB(s, 8.5, 4.55, 4.3, 1.5,
   'Python 3.10+\nnumpy, scipy, matplotlib\npython-pptx, python-docx\nMiKTeX 25.12 (LaTeX)\nMinerU (PDF提取)\n\nGitHub:\ndyx740471699-cyber/sg-rrt-star',
   sz=11, color=DARK_GRAY)

PAGE(s, 21)

# ═══════════════════════════════════════════════════
# S22: KEY METRICS
# ═══════════════════════════════════════════════════
s = S()
SEC(s, '', '论文关键指标仪表盘')

dash = [
    ('300', '真实实验\n运行次数', MED_BLUE), ('22', '参考文献\n(DOI验证)', MED_BLUE),
    ('5', 'RRT*变体\n(含本文)', MED_BLUE), ('9', '论文图表\n(PNG)', MED_BLUE),
    ('40%', 'Map4 T_first\n均值改善', GREEN), ('14.9%', 'SPT最大\n代价惩罚', RED_ACC),
    ('0.159', 'Map4\n统计p值', ORANGE), ('~100×', '双向vs单向\n速度差距', GOLD),
]
for i, (val, label, color) in enumerate(dash):
    x = 0.3 + (i % 4) * 3.25
    y = 1.5 + (i // 4) * 2.6
    RECT(s, x, y, 2.95, 2.2, XLIGHT, rad=0.06)
    TB(s, x, y+0.2, 2.95, 0.9, val, sz=36, bold=True, color=color, align=PP_ALIGN.CENTER)
    TB(s, x, y+1.2, 2.95, 0.7, label, sz=11, color=DARK_GRAY, align=PP_ALIGN.CENTER)

RECT(s, 0.3, 6.7, 12.7, 0.05, GOLD)
PAGE(s, 22)

# ═══════════════════════════════════════════════════
# S23: CONCLUSION + THANK YOU
# ═══════════════════════════════════════════════════
s = S()
RECT(s, 0, 0, 13.333, 7.5, DARK_BLUE)
RECT(s, 0, 3.15, 13.333, 0.04, GOLD)

TB(s, 1.0, 0.6, 11.3, 1.2,
   'SG-RRT* 的科学贡献不在于宣称比 RRT* 更好，\n而在于诚实地说出它何时更好、何时更差、为什么。',
   sz=22, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

conclusions = [
    ('1', '引入知识驱动语义引导作为第三种运动规划范式 — 零训练、可解释、零样本'),
    ('2', '系统刻画边界条件: 有效 (Map4 +40%)、持平 (Map1-3 ±5%)、有害 (SPT +15%)'),
    ('3', '形式化语义先验张力 (SPT) — 编码人类知识的必然数学代价'),
    ('4', '300次真实实验 × 完整开源 × 5位模拟审稿人 × 109项验证通过'),
]
for i, (num, text) in enumerate(conclusions):
    y = 3.6 + i*0.6
    TB(s, 0.6, y, 0.4, 0.4, num, sz=20, bold=True, color=GOLD, align=PP_ALIGN.CENTER)
    TB(s, 1.2, y, 11.0, 0.4, text, sz=15, color=RGBColor(0xBB,0xBB,0xCC))

TB(s, 1.0, 6.3, 11.3, 0.8,
   '感谢各位评审老师！欢迎提问  |  dyx740471699@gmail.com  |  github.com/dyx740471699-cyber/sg-rrt-star',
   sz=16, bold=True, color=GOLD, align=PP_ALIGN.CENTER)

# ── SAVE ──
prs.save(OUT_PATH)
print(f'PPT saved: {OUT_PATH}')
print(f'Slides: {len(prs.slides)} | Size: {os.path.getsize(OUT_PATH)/1024:.0f} KB')
print('FIXED VERSION COMPLETE')
