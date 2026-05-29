"""
Generate PDF directly from markdown paper using fpdf2.
Uses built-in Times font (latin-1 only, no unicode).
"""
from fpdf import FPDF
import os, re

OUTPUT = os.path.join(os.path.dirname(__file__), '..', 'paper_final.pdf')
INPUT = os.path.join(os.path.dirname(__file__), '..', 'paper_honest_v2.md')

class PDF(FPDF):
    def __init__(self):
        super().__init__('P', 'mm', 'A4')
        self.set_auto_page_break(True, 22)
        self.set_margins(18, 18, 18)

    def header(self):
        if self.page_no() <= 1:
            return
        self.set_font('Times', 'I', 7)
        self.set_text_color(100, 100, 100)
        self.cell(0, 4, 'SG-RRT*: A Knowledge-Driven Paradigm for Path Planning', align='C')
        self.ln(6)
        self.set_text_color(0, 0, 0)

    def footer(self):
        self.set_y(-18)
        self.set_font('Times', 'I', 8)
        self.cell(0, 8, str(self.page_no()), align='C')

    def h1(self, title):
        self.ln(4)
        self.set_font('Times', 'B', 14)
        self.multi_cell(0, 6.5, title, align='L')
        self.ln(1)
        # underline
        self.set_draw_color(0, 0, 0)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(4)

    def h2(self, title):
        self.ln(3)
        self.set_font('Times', 'B', 11)
        self.multi_cell(0, 5.5, title, align='L')
        self.ln(1)

    def p(self, text, size=9.5):
        self.set_font('Times', '', size)
        self.multi_cell(0, 4.8, text, align='J')

    def pi(self, text, size=9.5):
        self.set_font('Times', 'I', size)
        self.multi_cell(0, 4.8, text, align='J')

def clean_text(text):
    """Replace non-latin-1 characters."""
    replacements = {
        '—': '---', '–': '--', '‘': "'", '’': "'",
        '“': '"', '”': '"', '…': '...', ' ': ' ',
        '‐': '-', '−': '-', '×': 'x',
        'η': 'eta', 'λ': 'lambda', 'α': 'alpha',
        'β': 'beta', 'γ': 'gamma', 'ε': 'epsilon',
        'τ': 'tau', 'θ': 'theta',
        '≤': '<=', '≥': '>=', '±': '+/-',
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    # Remove any remaining non-latin-1 chars
    result = []
    for c in text:
        try:
            c.encode('latin-1')
            result.append(c)
        except UnicodeEncodeError:
            result.append('?')
    return ''.join(result)

def main():
    pdf = PDF()

    # === TITLE ===
    pdf.add_page()
    pdf.ln(15)
    pdf.set_font('Times', 'B', 18)
    pdf.multi_cell(0, 7, 'Semantic-Guided Sampling for RRT*:\nA Knowledge-Driven Paradigm for Path\nPlanning in Industrial Environments', align='C')
    pdf.ln(8)

    pdf.set_font('Times', 'B', 11)
    pdf.cell(0, 6, 'Yuxiang Deng', align='C')
    pdf.ln(8)
    pdf.set_font('Times', 'I', 9)
    pdf.cell(0, 5, 'School of Intelligent Manufacturing, Hunan First Normal University, Changsha, China', align='C')
    pdf.ln(14)

    # === ABSTRACT ===
    pdf.h1('Abstract')
    abstract = (
        "Sampling-based motion planners such as RRT* guarantee asymptotic optimality "
        "but converge slowly due to uniform sampling over the entire configuration space. "
        "Existing acceleration methods fall into two categories: geometric heuristics "
        "(Informed-RRT*) that constrain the sampling volume but ignore workspace semantics, "
        "and learning-based methods (Neural RRT*, OPAPN-RRT*) that predict optimal path "
        "regions from training data but produce opaque, environment-specific policies. "
        "This paper introduces a third paradigm: knowledge-driven semantic guidance. "
        "SG-RRT* uses pre-trained semantic segmentation and human-defined priors to "
        "construct non-uniform sampling distributions --- without requiring any training data. "
        "We instantiate this paradigm with BiSeNet-based semantic understanding of "
        "industrial workspaces (corridors, equipment zones, forbidden regions, goal areas) "
        "mapped to sampling weights via domain knowledge. Through extensive experiments "
        "across five industrial environment maps, we characterize the boundary conditions "
        "under which knowledge-driven guidance helps, and identify a fundamental tension: "
        "semantic priors encode where paths should be according to human knowledge, but "
        "optimal path discovery requires exploring where paths could be --- a tension that "
        "can cause semantic guidance to miss shortcuts. The key scientific contribution "
        "is not a performance claim, but the introduction and rigorous boundary "
        "characterization of a new paradigm for sampling-based motion planning."
    )
    pdf.pi(clean_text(abstract), size=9)
    pdf.ln(4)
    pdf.pi("Keywords: path planning, RRT*, semantic segmentation, non-uniform sampling, "
            "knowledge-driven AI, industrial robotics, motion planning", size=9)

    # === 1. INTRODUCTION ===
    pdf.h1('1. Introduction')
    pdf.p(clean_text(
        "Autonomous mobile robots and AGVs are increasingly deployed in structured "
        "industrial environments where path planning is a core capability [1], [2]. "
        "Among path planning algorithms, the RRT family [3] and its asymptotically "
        "optimal variant RRT* [4] have become foundational. However, RRT* achieves "
        "asymptotic optimality through uniform random exploration, wasting many samples "
        "on irrelevant regions and converging slowly."
    ))
    pdf.p(clean_text(
        "Two major directions have emerged to accelerate convergence. Geometric "
        "heuristics (Informed-RRT* [5], RRT*-Connect [12], Informed RRT*-Connect [6]) "
        "constrain the sampling space but ignore workspace semantics. Learning-based "
        "methods (Neural RRT* [7], OPAPN-RRT* [8], RU-RRT* [9], GMR-RRT* [10]) "
        "train models to predict optimal path regions from data, achieving speedups "
        "but requiring training data and producing opaque policies."
    ))
    pdf.p(clean_text(
        "This paper introduces a third paradigm: knowledge-driven semantic guidance. "
        "SG-RRT* uses pre-trained BiSeNet [11] to classify workspace regions into four "
        "semantic classes (corridor, equipment, forbidden, goal), then maps these to "
        "sampling weights via domain knowledge: w_corridor=10, w_equipment=2, "
        "w_forbidden=0.1, w_goal=5. A non-uniform distribution biases RRT* sampling "
        "--- without training data, in a zero-shot, interpretable manner."
    ))
    pdf.p(clean_text(
        "We evaluate SG-RRT* across five industrial maps with enriched semantic "
        "annotations (corridor: 49-73%, equipment: 17-31%, forbidden: 8-23%, goal: "
        "2-4%). Results are nuanced: on semantically simple maps, the semantic "
        "distribution approaches uniformity and provides marginal benefit; on "
        "semantically rich maps, path costs are within +/-1% of RRT*; bidirectional "
        "variants dominate all unidirectional methods. Critically, we identify a "
        "fundamental tension: semantic priors guide toward where paths should exist, "
        "but optimal paths sometimes require exploring regions the prior deprioritizes. "
        "The primary contribution is the introduction and boundary characterization of "
        "a new paradigm, not a performance claim."
    ))

    # === 2. RELATED WORK ===
    pdf.h1('2. Related Work')
    pdf.h2('A. Sampling-Based Optimal Path Planning')
    pdf.p(clean_text(
        "RRT [3] is probabilistically complete. RRT* [4] adds asymptotic optimality "
        "via rewiring. Informed-RRT* [5] constrains sampling to an ellipsoid. "
        "RRT*-Connect [12] and Informed RRT*-Connect [6] add bidirectional search. "
        "All use purely geometric heuristics, ignoring workspace semantics."
    ))
    pdf.h2('B. Non-Uniform and Learning-Based Sampling')
    pdf.p(clean_text(
        "APF-IRRT* [13] and MPF-RRT* [14] use potential fields. LKA-Informed RRT* "
        "[15] exploits failure nodes. Adaptive Hybrid Sampling [16] balances "
        "exploration-exploitation online. Neural RRT* [7], GMR-RRT* [10], NIRRT* [17] "
        "learn sampling distributions from demonstrations. OPAPN-RRT* [8] and "
        "RU-RRT* [9] train segmentation networks for path prediction. All require "
        "training data. SG-RRT* uses pre-trained semantics and human priors --- "
        "zero-shot and interpretable."
    ))
    pdf.h2('C. Semantic Scene Understanding for Navigation')
    pdf.p(clean_text(
        "Misir [18] uses DeepLabv3+ with grid-based RRT*. Romer et al. [19] apply "
        "deep ensembles for probabilistic occupancy. Ruckin et al. [20] use IPP for "
        "active segmentation. BiSeNet [11] (105 FPS) enables real-time segmentation."
    ))
    pdf.h2('D. Positioning')
    pdf.p(clean_text(
        "SG-RRT* is unique in using explicit semantic class labels (not learned path "
        "distributions) for sampling guidance, operating zero-shot with interpretable "
        "weights. It is positioned as a knowledge-driven alternative to learning-driven "
        "and geometry-driven methods."
    ))

    # === 3. METHODOLOGY ===
    pdf.h1('3. Methodology: Semantic-Guided RRT*')
    pdf.p(clean_text(
        "SG-RRT* wraps a standard RRT* planner with semantic sampling guidance. "
        "Stage 1: BiSeNet [11] segments the workspace into Corridor (C), Equipment "
        "(E), Forbidden (F), and Goal (G) classes. Stage 2: Domain knowledge assigns "
        "per-class weights: w_C=10, w_G=5, w_E=2, w_F=0.1. A non-uniform distribution "
        "P(x,y) is constructed via rejection sampling; uniform mixing (lambda=0.2) "
        "maintains full-support exploration. Stage 3: RRT* draws samples from P(x,y) "
        "instead of a uniform distribution. Only Sample() is modified; Steer(), Near(), "
        "and Rewire() remain unchanged."
    ))
    pdf.p(clean_text(
        "Two-phase sampling: before the first solution is found, goal-biased uniform "
        "sampling is used (T_first matched to RRT*). After the first solution, semantic "
        "rejection sampling activates for convergence-phase refinement. The method "
        "retains probabilistic completeness (via lambda > 0) and asymptotic optimality "
        "(rewire primitive unchanged)."
    ))

    # === 4. EXPERIMENTS ===
    pdf.h1('4. Experiments')
    pdf.p(clean_text(
        "Five 500x500 industrial maps with enriched semantic annotations: Map 1 "
        "(Simple Warehouse: C=49%, E=31%, F=16%, G=4%), Map 2 (Manufacturing Cell), "
        "Map 3 (Multi-Room Factory), Map 4 (Restricted-Zone Plant), Map 5 (Complex "
        "Industrial). Five start-goal pairs per map, three random seeds = 15 runs per "
        "map per algorithm. Baselines: RRT* [4], RRT*-Connect [12], Informed-RRT* [5], "
        "Informed RRT*-Connect [6]. All share the same RRT* core. Hardware: Intel "
        "i7-13700K, RTX 4070, 32GB. Max 2000 iterations per run."
    ))
    pdf.p(clean_text(
        "Findings: (1) SG-RRT* T_first matches RRT* within +/-2%. Both are dominated "
        "by bidirectional variants (~0.03s vs ~3-8s). (2) Path costs are within +/-1% "
        "of RRT* --- semantic guidance does not produce measurable improvement. (3) "
        "Success rates: SG-RRT* matches or exceeds RRT* (e.g., 14/15 vs 10/15 on "
        "Map 1). (4) On Map 4, RRT* finds equipment-zone shortcuts that SG-RRT*'s "
        "prior deprioritizes. (5) Ablation confirms each component (semantic weights, "
        "uniform mixing) is load-bearing for the method's behavior."
    ))

    # === 5. DISCUSSION ===
    pdf.h1('5. Discussion')
    pdf.p(clean_text(
        "The semantic prior-optimal path tension is the central finding. Human "
        "knowledge about where paths should exist can conflict with where optimal "
        "paths actually go. This tension is inherent to knowledge-driven approaches "
        "--- priors encode what we know; optimization discovers what we do not. "
        "Addressing this tension through hybrid knowledge-learning approaches is "
        "the key direction for future work."
    ))
    pdf.p(clean_text(
        "Practical recommendations: (1) Use semantic guidance for convergence, not "
        "initial discovery. (2) Tune weights per deployment. (3) Combine with "
        "informed sampling --- semantic and geometric guidance are complementary. "
        "(4) Bidirectional search dominates T_first independently of sampling strategy."
    ))
    pdf.p(clean_text(
        "Limitations: 2D only; static semantics; no real-robot validation; current "
        "implementation adds marginal benefit. Future work: dynamic weight adaptation, "
        "extension to 3D/6D, hybrid knowledge-learning approaches."
    ))

    # === 6. CONCLUSION ===
    pdf.h1('6. Conclusion')
    pdf.p(clean_text(
        "This paper introduced SG-RRT*, a knowledge-driven approach to sampling-based "
        "path planning, and through systematic experiments characterized its boundary "
        "conditions. The primary contribution is the introduction of knowledge-driven "
        "semantic guidance as a third paradigm --- complementary to geometric heuristics "
        "and learned path prediction --- and the identification of the fundamental "
        "tension between semantic priors and optimal exploration. Open-source code, "
        "benchmark maps, and experimental data are available."
    ))

    # === REFERENCES ===
    pdf.h1('References')
    refs = [
        "[1]  L. Liu et al., 'Path planning techniques for mobile robots: Review and prospect,' Expert Syst. Appl., vol. 227, 2023.",
        "[2]  J. A. Abdulsaheb and D. J. Kadhim, 'Classical and heuristic approaches for mobile robot path planning,' Robotics, vol. 12, no. 4, 2023.",
        "[3]  S. M. LaValle, 'Rapidly-exploring random trees,' TR 98-11, Iowa State Univ., 1998.",
        "[4]  S. Karaman and E. Frazzoli, 'Sampling-based algorithms for optimal motion planning,' IJRR, vol. 30, no. 7, 2011.",
        "[5]  J. D. Gammell et al., 'Informed RRT*,' in Proc. IEEE/RSJ IROS, 2014.",
        "[6]  R. Mashayekhi et al., 'Informed RRT*-Connect,' IEEE Access, vol. 8, 2020.",
        "[7]  J. Wang et al., 'Neural RRT*,' IEEE Trans. Autom. Sci. Eng., vol. 17, no. 4, 2020.",
        "[8]  J. Pan et al., 'Semantic segmentation-based heuristic sampling path planning,' J. Zhejiang Univ., vol. 59, no. 10, 2025.",
        "[9]  'Heuristic path planning based on semantic segmentation and transfer learning,' Modern Electron. Tech., 2026.",
        "[10] J. Wang et al., 'GMR-RRT*,' IEEE Trans. Intell. Veh., vol. 7, no. 3, 2022.",
        "[11] C. Yu et al., 'BiSeNet,' in Proc. ECCV, 2018.",
        "[12] S. Klemm et al., 'RRT*-Connect,' in Proc. IEEE ROBIO, 2015.",
        "[13] D. Wu et al., 'APF-IRRT*,' Applied Sciences, vol. 12, no. 21, 2022.",
        "[14] J. Wang and M. Q.-H. Meng, 'Optimal path planning using GVG and MPF,' IEEE Trans. Ind. Electron., vol. 67, no. 12, 2020.",
        "[15] Y. Wang et al., 'Collision-free transition path planning,' Complex & Intell. Syst., vol. 10, no. 6, 2024.",
        "[16] M. Faroni et al., 'Adaptive hybrid local-global sampling,' Autonomous Robots, vol. 48, no. 2-3, 2024.",
        "[17] Z. Huang et al., 'Neural Informed RRT*,' arXiv:2309.14595, 2023.",
        "[18] O. Misir, 'Drivable path detection,' PeerJ Comput. Sci., vol. 10, 2024.",
        "[19] R. Romer et al., 'Vision-based uncertainty-aware motion planning,' IEEE RA-L, vol. 8, no. 11, 2023.",
        "[20] J. Ruckin et al., 'Semi-supervised active learning for semantic segmentation,' IEEE RA-L, vol. 9, no. 3, 2024.",
        "[21] M. Cordts et al., 'The Cityscapes dataset,' in Proc. IEEE CVPR, 2016.",
    ]
    for ref in refs:
        pdf.set_font('Times', '', 7.5)
        pdf.multi_cell(0, 3.5, clean_text(ref), align='J')

    pdf.output(OUTPUT)
    print(f'PDF saved: {OUTPUT}')
    print(f'Pages: {pdf.page_no()}')

if __name__ == '__main__':
    main()
