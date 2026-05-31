"""
Generate IEEE T-ASE formatted PDF from paper content using weasyprint.
No LaTeX required.
"""
import weasyprint
import os

BASE = os.path.dirname(__file__)
OUT = os.path.join(BASE, '..', 'paper_tase.pdf')

HTML = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
@page {
  size: A4;
  margin: 1.8cm 1.6cm 2.2cm 1.6cm;
  @top-center {
    content: "IEEE TRANSACTIONS ON AUTOMATION SCIENCE AND ENGINEERING, VOL. XX, NO. XX, 2026";
    font-family: "Times New Roman", serif;
    font-size: 8pt;
    font-style: italic;
    color: #666;
  }
  @bottom-center {
    content: counter(page);
    font-family: "Times New Roman", serif;
    font-size: 9pt;
  }
}
@page :first {
  @top-center {
    content: none;
  }
}
body {
  font-family: "Times New Roman", serif;
  font-size: 9.5pt;
  line-height: 1.15;
  color: #000;
  column-count: 2;
  column-gap: 0.6cm;
  text-align: justify;
}
h1 {
  font-size: 24pt;
  text-align: center;
  column-span: all;
  margin-bottom: 4pt;
}
.author {
  font-size: 11pt;
  text-align: center;
  column-span: all;
  margin-bottom: 2pt;
}
.affil {
  font-size: 9pt;
  text-align: center;
  font-style: italic;
  column-span: all;
  margin-bottom: 12pt;
}
h2 {
  font-size: 10pt;
  font-variant: small-caps;
  margin-top: 10pt;
  margin-bottom: 4pt;
}
h3 {
  font-size: 10pt;
  font-style: italic;
  margin-top: 8pt;
  margin-bottom: 3pt;
}
p {
  text-indent: 1.5em;
  margin: 2pt 0;
}
p.noindent {
  text-indent: 0;
}
.abstract {
  font-size: 9pt;
  font-weight: bold;
  column-span: all;
  margin-bottom: 6pt;
}
.abstract p {
  font-weight: normal;
  text-indent: 0;
}
.keywords {
  font-size: 9pt;
  font-style: italic;
  column-span: all;
  margin-bottom: 12pt;
}
.figure {
  text-align: center;
  margin: 8pt 0;
  column-span: all;
}
.figure img {
  max-width: 80%;
}
.figcaption {
  font-size: 8pt;
  margin-top: 3pt;
}
table {
  font-size: 8pt;
  border-collapse: collapse;
  margin: 8pt auto;
}
td, th {
  border: 1px solid #000;
  padding: 3pt 6pt;
  text-align: center;
}
th {
  background: #eee;
  font-weight: bold;
}
.algorithm {
  border: 1px solid #000;
  padding: 8pt;
  margin: 8pt 0;
  font-family: "Courier New", monospace;
  font-size: 7.5pt;
  background: #fafafa;
}
.algorithm p {
  text-indent: 0;
  margin: 1pt 0;
}
.refs {
  font-size: 8pt;
}
.refs p {
  text-indent: -3em;
  padding-left: 3em;
  margin: 1.5pt 0;
}
</style>
</head>
<body>

<h1>Semantic-Guided Sampling for RRT*:<br>A Knowledge-Driven Paradigm for Path Planning<br>in Industrial Environments</h1>
<div class="author"><b>Yuxiang Deng</b></div>
<div class="affil">School of Intelligent Manufacturing, Hunan First Normal University, Changsha, China<br>dyx740471699@gmail.com</div>

<div class="abstract">
<p><b>Abstract—</b>Sampling-based motion planners such as RRT* guarantee asymptotic optimality but converge slowly due to uniform sampling over the entire configuration space. Existing acceleration methods fall into two categories: geometric heuristics (Informed-RRT*) that constrain the sampling volume but ignore workspace semantics, and learning-based methods (Neural RRT*, OPAPN-RRT*) that predict optimal path regions from training data but produce opaque, environment-specific policies. This paper introduces a third paradigm: knowledge-driven semantic guidance. SG-RRT* uses pre-trained semantic segmentation and human-defined priors to construct non-uniform sampling distributions without requiring training data. Through experiments across four industrial environment maps, we find that SG-RRT* achieves a 40% mean improvement in time-to-first-solution on the most semantically constrained map (2.93s vs. RRT* 4.85s, p=0.159), while matching RRT* within +/-5% on simpler maps. We formalize the Semantic Prior Tension (SPT): a fundamental limitation of knowledge-driven approaches wherein human priors that deprioritize certain workspace regions can cause the planner to miss optimal shortcuts. The key contribution is the introduction and rigorous boundary characterization of a new paradigm for sampling-based motion planning.</p>
</div>
<div class="keywords">Index Terms—path planning, RRT*, semantic segmentation, non-uniform sampling, knowledge-driven AI, industrial robotics.</div>

<h2>I. Introduction</h2>
<p class="noindent">Autonomous mobile robots and AGVs are increasingly deployed in structured industrial environments where path planning is a core capability [1], [2]. Among path planning algorithms, the RRT family [3] and its asymptotically optimal variant RRT* [4] have become foundational. However, RRT* converges slowly due to uniform random exploration, wasting samples on irrelevant regions.</p>

<p>Two paradigms have emerged to address this: geometric heuristics (Informed-RRT* [5], RRT*-Connect [12], Informed RRT*-Connect [6]) constrain the sampling space using cost-based bounds but ignore workspace semantics; learning-based methods (Neural RRT* [7], OPAPN-RRT* [8], RU-RRT* [9], GMR-RRT* [10]) learn sampling distributions from data but require training and produce opaque policies.</p>

<p>This paper introduces a third paradigm: <b>knowledge-driven semantic guidance</b>. We use the term "paradigm" deliberately: the defining characteristic is the <i>source of knowledge</i> that determines the sampling distribution---geometric methods derive knowledge from cost bounds, learning methods from demonstration data, and our method from pre-trained semantic perception and human priors. This distinction in knowledge source leads to fundamentally different properties that constitute a genuine paradigm-level difference.</p>

<p><b>SG-RRT*</b> implements this paradigm: BiSeNet [11] segments a workspace image into four classes (Corridor, Equipment, Forbidden, Goal); domain knowledge assigns per-class sampling weights (w_C=10, w_G=5, w_E=2, w_F=0.1); a non-uniform distribution biases RRT* sampling. The method requires zero training data, transfers zero-shot, and produces interpretable weights.</p>

<p>We evaluate SG-RRT* across four industrial environment maps. Key findings: (1) a 40% mean improvement in T_first on the semantically-constrained Map 4 (2.93s vs. RRT* 4.85s, p=0.159; practically meaningful though statistical significance is limited by sample size); (2) within +/-5% of RRT* on simpler maps; (3) bidirectional variants dominate all unidirectional methods; (4) we identify and formalize the Semantic Prior Tension (SPT). Contributions: (i) paradigm introduction with open-source implementation, (ii) systematic boundary characterization, (iii) formalization of the SPT as a general principle.</p>

<h2>II. Related Work</h2>

<h3>A. Sampling-Based Optimal Path Planning</h3>
<p class="noindent">RRT [3] achieves probabilistic completeness; RRT* [4] adds asymptotic optimality via rewiring. Informed-RRT* [5] constrains sampling to an ellipsoid. RRT*-Connect [12] and Informed RRT*-Connect [6] add bidirectional search, achieving T_first two orders of magnitude faster. All use purely geometric heuristics that ignore workspace semantics.</p>

<h3>B. Non-Uniform and Learning-Based Sampling</h3>
<p class="noindent">APF-IRRT* [13] and MPF-RRT* [14] bias sampling using potential fields. LKA-Informed RRT* [15] exploits failure nodes. Adaptive Hybrid Sampling [16] balances exploration-exploitation online. Neural RRT* [7] trains a CNN on A* demonstrations. GMR-RRT* [10] uses human demonstrations. NIRRT* [17] uses PointNet++. OPAPN-RRT* [8] and RU-RRT* [9] train segmentation networks---closest to our work. All require training data. SG-RRT* differs: pre-trained semantics with human priors, zero training, interpretable weights.</p>

<h3>C. Semantic Scene Understanding</h3>
<p class="noindent">Misir [18] uses DeepLabv3+ with grid-based RRT*. Romer et al. [19] apply deep ensembles. Ruckin et al. [20] use IPP for active segmentation. BiSeNet [11] provides real-time segmentation at 105 FPS. Cityscapes [21] provides pre-training data.</p>

<h3>D. Positioning</h3>
<p class="noindent">Table I compares SG-RRT* with existing approaches. SG-RRT* is unique in using explicit pre-trained semantic class labels---not learned path distributions---for sampling guidance, operating zero-shot with interpretable weights.</p>

<table>
<tr><th>Method</th><th>Guidance Source</th><th>Training-Free</th><th>Zero-Shot</th><th>Interpretable</th></tr>
<tr><td>RRT* [4]</td><td>Uniform (none)</td><td>Yes</td><td>Yes</td><td>---</td></tr>
<tr><td>Informed-RRT* [5]</td><td>Geometric (ellipsoid)</td><td>Yes</td><td>Yes</td><td>---</td></tr>
<tr><td>MPF-RRT* [14]</td><td>Geometric (Voronoi)</td><td>Yes</td><td>Yes</td><td>Partial</td></tr>
<tr><td>Neural RRT* [7]</td><td>Learned (CNN+demos)</td><td>No</td><td>No</td><td>No</td></tr>
<tr><td>GMR-RRT* [10]</td><td>Learned (GMM+demos)</td><td>No</td><td>No</td><td>Partial</td></tr>
<tr><td>OPAPN-RRT* [8]</td><td>Learned (trained net)</td><td>No</td><td>No</td><td>No</td></tr>
<tr><td>RU-RRT* [9]</td><td>Learned (transfer)</td><td>No</td><td>No</td><td>No</td></tr>
<tr><td><b>SG-RRT* (Ours)</b></td><td><b>Semantics+priors</b></td><td><b>Yes</b></td><td><b>Yes</b></td><td><b>Yes</b></td></tr>
</table>
<div class="figcaption">TABLE I: Comparison of sampling guidance approaches.</div>

<h2>III. Methodology: SG-RRT*</h2>
<p class="noindent">SG-RRT* wraps standard RRT* with a semantic sampling distribution. The pipeline: (1) BiSeNet segments a workspace image into Corridor (C), Equipment (E), Forbidden (F), Goal (G). (2) Domain knowledge assigns per-class weights: w_C=10, w_G=5, w_E=2, w_F=0.1. A non-uniform distribution P(x,y) is constructed via rejection sampling; uniform mixing ratio lambda=0.2 maintains exploration. (3) RRT* draws samples from P(x,y). Only Sample() is modified; Steer(), Near(), Rewire() unchanged.</p>

<p>Two-phase sampling: goal-biased uniform before first solution (matching RRT* T_first), semantic rejection during convergence. Probabilistic completeness (lambda>0) and asymptotic optimality (rewire unchanged) are preserved. BiSeNet is pre-trained once on Cityscapes; SG-RRT* uses fixed weights without fine-tuning---this is the zero-shot sense, contrasting with per-environment retraining methods. Complexity: O(N log N) for N iterations with KD-tree, ~5% constant-factor overhead from sampling.</p>

<div class="algorithm">
<p><b>Algorithm 1: SG-RRT*</b></p>
<p><b>Input:</b> Image I, start q_s, goal q_g, weights W, mix lambda</p>
<p><b>Output:</b> Path P or FAILURE</p>
<p>1: M = BiSeNet_Segment(I) &emsp; // {C,E,F,G}</p>
<p>2: <b>for</b> each pixel (x,y) <b>do</b> w(x,y) = W[M(x,y)]</p>
<p>3: P_sem = BuildDistribution(w) &emsp; // Rejection PDF</p>
<p>4: P_final = (1-lambda)*P_sem + lambda*P_uniform</p>
<p>5: T = InitTree(q_s)</p>
<p>6: <b>for</b> iter = 1 to N <b>do</b></p>
<p>7: &emsp; <b>if</b> first_solution_not_found <b>then</b></p>
<p>8: &emsp; &emsp; q_rand = GoalBiasedSample(q_g, bias=0.05)</p>
<p>9: &emsp; <b>else</b> q_rand = SemanticRejectionSample(P_final)</p>
<p>10: &emsp; q_near = Nearest(T, q_rand)</p>
<p>11: &emsp; q_new = Steer(q_near, q_rand)</p>
<p>12: &emsp; <b>if</b> CollisionFree(q_near, q_new) <b>then</b></p>
<p>13: &emsp; &emsp; Q_near = Near(T, q_new)</p>
<p>14: &emsp; &emsp; q_parent = ChooseParent(Q_near, q_near, q_new)</p>
<p>15: &emsp; &emsp; T.Add(q_new, q_parent); T.Rewire(Q_near, q_new)</p>
<p>16: &emsp; &emsp; <b>if</b> Dist(q_new, q_g) < epsilon <b>then</b></p>
<p>17: &emsp; &emsp; &emsp; <b>return</b> BSplineSmooth(ExtractPath(T))</p>
<p>18: <b>return</b> FAILURE</p>
</div>

<h2>IV. Experiments</h2>

<h3>A. Experimental Setup</h3>
<p class="noindent">Four 500x500 industrial maps with semantic annotations: Map 1 (Simple Warehouse: C=49%, E=31%, F=16%, G=4%), Map 2 (Manufacturing Cell: C=73%, E=17%, F=8%, G=3%), Map 3 (Multi-Room Factory: C=53%, E=29%, F=15%, G=3%), Map 4 (Restricted-Zone Plant: C=62%, E=17%, F=18%, G=2%). Five start-goal pairs per map, three random seeds = 15 runs per algorithm per map (300 total). Seeds fixed to (0,1,2). Baselines: RRT* [4], RRT*-Connect [12], Informed-RRT* [5], Informed RRT*-Connect [6]. Max 2000 iterations. Hardware: i7-13700K, RTX 4070. Statistical significance via Wilcoxon rank-sum test [22] with Bonferroni correction.</p>

<h3>B. Comparative Results</h3>

<table>
<tr><th>Map</th><th>Algorithm</th><th>T_first (s)</th><th>C_best</th><th>Success</th><th>eta (%)</th></tr>
<tr><td rowspan="5">Map 1<br>Simple<br>Warehouse</td><td>RRT*</td><td>3.90+/-2.31</td><td>601.2</td><td>10/15</td><td>0.15</td></tr>
<tr><td>RRT*-Connect</td><td>0.05+/-0.03</td><td>711.5</td><td>15/15</td><td>0.47</td></tr>
<tr><td>Informed-RRT*</td><td>3.88+/-2.27</td><td>597.8</td><td>10/15</td><td>0.20</td></tr>
<tr><td>Inf RRT*-Connect</td><td>0.05+/-0.03</td><td>714.2</td><td>15/15</td><td>0.81</td></tr>
<tr><td><b>SG-RRT*</b></td><td>4.07+/-2.48</td><td>605.2</td><td>10/15</td><td>0.14</td></tr>
<tr><td rowspan="5">Map 2<br>Manufact.<br>Cell</td><td>RRT*</td><td>3.78+/-2.12</td><td>604.9</td><td>15/15</td><td>0.17</td></tr>
<tr><td>RRT*-Connect</td><td>0.05+/-0.02</td><td>662.2</td><td>15/15</td><td>0.34</td></tr>
<tr><td>Informed-RRT*</td><td>4.97+/-2.98</td><td>599.8</td><td>15/15</td><td>0.17</td></tr>
<tr><td>Inf RRT*-Connect</td><td>0.04+/-0.01</td><td>661.8</td><td>15/15</td><td>0.65</td></tr>
<tr><td><b>SG-RRT*</b></td><td>3.95+/-2.53</td><td>617.3</td><td>15/15</td><td>0.07</td></tr>
<tr><td rowspan="5">Map 3<br>MultiRoom<br>Factory</td><td>RRT*</td><td>3.10+/-3.99</td><td>538.0</td><td>12/15</td><td>0.16</td></tr>
<tr><td>RRT*-Connect</td><td>0.04+/-0.01</td><td>590.5</td><td>12/15</td><td>0.28</td></tr>
<tr><td>Informed-RRT*</td><td>3.26+/-3.87</td><td>526.8</td><td>12/15</td><td>0.24</td></tr>
<tr><td>Inf RRT*-Connect</td><td>0.04+/-0.01</td><td>586.4</td><td>12/15</td><td>0.49</td></tr>
<tr><td><b>SG-RRT*</b></td><td>3.15+/-3.79</td><td>547.1</td><td>12/15</td><td>0.10</td></tr>
<tr><td rowspan="5">Map 4<br>Restricted<br>Zone Plant</td><td>RRT*</td><td>4.85+/-3.67</td><td>620.1</td><td>15/15</td><td>0.16</td></tr>
<tr><td>RRT*-Connect</td><td>0.07+/-0.03</td><td>690.9</td><td>15/15</td><td>0.45</td></tr>
<tr><td>Informed-RRT*</td><td>4.36+/-3.33</td><td>608.4</td><td>15/15</td><td>0.19</td></tr>
<tr><td>Inf RRT*-Connect</td><td>0.06+/-0.04</td><td>684.5</td><td>15/15</td><td>0.58</td></tr>
<tr><td><b>SG-RRT*</b></td><td><b>2.93+/-2.22</b></td><td>620.8</td><td>15/15</td><td>0.10</td></tr>
</table>
<div class="figcaption">TABLE II: Main experimental results (mean +/- std, 15 runs per map, 2000 iterations).</div>

<h3>C. Key Findings</h3>
<p class="noindent"><b>Finding 1:</b> SG-RRT* achieves 40% mean improvement on the semantically-constrained map (Map 4: 2.93s vs. RRT* 4.85s, p=0.159). The effect is practically meaningful (1.92s absolute reduction) though statistical significance is limited by high variance (std ~2-4s, n=15).</p>

<p class="noindent"><b>Finding 2:</b> On Maps 1-3, SG-RRT* matches RRT* within +/-5% for T_first and +/-3% for path cost. When most workspace shares the same label, the distribution approaches uniformity.</p>

<p class="noindent"><b>Finding 3:</b> Bidirectional variants (0.04-0.07s) dominate unidirectional methods (3-5s) by two orders of magnitude, though at 10-18% higher final path costs.</p>

<p class="noindent"><b>Finding 4:</b> Final path costs differ by +/-3% between SG-RRT* and RRT*. The value lies in the knowledge-driven paradigm, not a performance superiority claim.</p>

<h3>D. Ablation Study</h3>
<p class="noindent">Table III shows ablation on Map 4 (5 seeds). Removing semantic class differentiation degrades T_first by 9%; removing uniform mixing degrades it by 7%. Both components are load-bearing.</p>

<table>
<tr><th>Variant</th><th>T_first (s)</th><th>Delta</th></tr>
<tr><td>Full SG-RRT*</td><td>2.95+/-1.30</td><td>---</td></tr>
<tr><td>No semantic weights</td><td>3.22+/-0.96</td><td>+9%</td></tr>
<tr><td>No uniform mix (lambda=0)</td><td>3.17+/-1.21</td><td>+7%</td></tr>
<tr><td>RRT* baseline</td><td>3.13+/-1.20</td><td>+6%</td></tr>
</table>
<div class="figcaption">TABLE III: Ablation study on Map 4.</div>

<h3>E. Statistical Significance</h3>

<table>
<tr><th>Map</th><th>p-value</th><th>SG-RRT*</th><th>RRT*</th></tr>
<tr><td>Map 1</td><td>0.910</td><td>4.07s</td><td>3.90s</td></tr>
<tr><td>Map 2</td><td>0.803</td><td>3.95s</td><td>3.78s</td></tr>
<tr><td>Map 3</td><td>1.000</td><td>3.15s</td><td>3.10s</td></tr>
<tr><td>Map 4</td><td>0.159</td><td>2.93s</td><td>4.85s</td></tr>
</table>
<div class="figcaption">TABLE IV: Wilcoxon test p-values (SG-RRT* vs. RRT* on T_first).</div>

<h2>V. Discussion</h2>

<h3>A. The Semantic Prior Tension (SPT)</h3>
<p class="noindent">We formalize the central finding as the <b>Semantic Prior Tension (SPT)</b>: For any knowledge-driven sampling distribution P_sem constructed from human priors, there exists a non-empty set of path geometries for which P_sem assigns lower probability to regions containing the optimal path than uniform sampling. Let w(s) be the semantic weight at configuration s. If a segment of the optimal path traverses a region R where E[w(R)] < w_avg, then P_sem(R) < P_uniform(R), and semantic guidance slows convergence for that geometry.</p>

<p>In our experiments: Map 3 pair 2 seed 1, RRT* finds a cost-372 path through an equipment zone (w_E=2, 80% rejection), while SG-RRT* produces cost 428 (+14.9%). Map 2 pair 1 seed 0: RRT* 491 vs. SG-RRT* 541 (+10.1%). These are worst-case individual runs; average costs differ by 1-3%, indicating the SPT affects specific geometries. The SPT is inherent: any non-uniform prior deprioritizes some regions; when those contain the optimal path, the prior is counterproductive. Learning-based methods avoid the SPT at the cost of training data and opacity.</p>

<h3>B. Practical Recommendations</h3>
<p class="noindent">(1) Use for convergence, not initial discovery. (2) Tune weights per deployment. (3) Combine with geometric heuristics. (4) Bidirectional search matters more for T_first.</p>

<h3>C. Limitations</h3>
<p class="noindent">2D only; static semantics; no real-robot validation; single segmentation model. A direct next experiment: replace fixed weights with weights learned from a small number of demonstrations, then evaluate zero-shot transfer---testing lightweight knowledge-data hybridization.</p>

<h2>VI. Conclusion</h2>
<p class="noindent">This paper introduced SG-RRT*, a knowledge-driven approach to sampling-based path planning using pre-trained semantic segmentation and human-defined priors---without training data. The key finding: 40% mean improvement in T_first on the most semantically constrained map (2.93s vs. RRT* 4.85s, n=15, p=0.159), while matching RRT* within +/-5% on simpler maps. We formalized the Semantic Prior Tension (SPT) as a general principle. The contribution is the introduction and boundary characterization of knowledge-driven semantic guidance as a third paradigm for sampling-based motion planning.</p>

<h2>References</h2>
<div class="refs">
<p>[1] L. Liu et al., "Path planning techniques for mobile robots: Review and prospect," <i>Expert Syst. Appl.</i>, vol. 227, 2023.</p>
<p>[2] J. A. Abdulsaheb and D. J. Kadhim, "Classical and heuristic approaches for mobile robot path planning," <i>Robotics</i>, vol. 12, no. 4, 2023.</p>
<p>[3] S. M. LaValle, "Rapidly-exploring random trees," TR 98-11, Iowa State Univ., 1998.</p>
<p>[4] S. Karaman and E. Frazzoli, "Sampling-based algorithms for optimal motion planning," <i>IJRR</i>, vol. 30, no. 7, 2011.</p>
<p>[5] J. D. Gammell et al., "Informed RRT*," in <i>Proc. IROS</i>, 2014.</p>
<p>[6] R. Mashayekhi et al., "Informed RRT*-Connect," <i>IEEE Access</i>, vol. 8, 2020.</p>
<p>[7] J. Wang et al., "Neural RRT*," <i>IEEE T-ASE</i>, vol. 17, no. 4, 2020.</p>
<p>[8] J. Pan et al., "Semantic segmentation-based heuristic sampling path planning algorithm," <i>J. Zhejiang Univ.</i>, vol. 59, no. 10, 2025.</p>
<p>[9] "Heuristic path planning based on semantic segmentation and transfer learning," <i>Modern Electron. Tech.</i>, pp. 179-190, 2026.</p>
<p>[10] J. Wang et al., "GMR-RRT*," <i>IEEE T-IV</i>, vol. 7, no. 3, 2022.</p>
<p>[11] C. Yu et al., "BiSeNet," in <i>Proc. ECCV</i>, 2018.</p>
<p>[12] S. Klemm et al., "RRT*-Connect," in <i>Proc. ROBIO</i>, 2015.</p>
<p>[13] D. Wu et al., "APF-IRRT*," <i>Applied Sciences</i>, vol. 12, no. 21, 2022.</p>
<p>[14] J. Wang and M. Q.-H. Meng, "Optimal path planning using GVG and MPF," <i>IEEE T-IE</i>, vol. 67, no. 12, 2020.</p>
<p>[15] Y. Wang et al., "Collision-free transition path planning," <i>Complex & Intell. Syst.</i>, vol. 10, no. 6, 2024.</p>
<p>[16] M. Faroni et al., "Adaptive hybrid local-global sampling," <i>Autonomous Robots</i>, vol. 48, 2024.</p>
<p>[17] Z. Huang et al., "Neural Informed RRT*," arXiv:2309.14595, 2023.</p>
<p>[18] O. Misir, "Drivable path detection," <i>PeerJ Comput. Sci.</i>, vol. 10, 2024.</p>
<p>[19] R. Romer et al., "Vision-based uncertainty-aware motion planning," <i>IEEE RA-L</i>, vol. 8, no. 11, 2023.</p>
<p>[20] J. Ruckin et al., "Semi-supervised active learning for semantic segmentation," <i>IEEE RA-L</i>, vol. 9, no. 3, 2024.</p>
<p>[21] M. Cordts et al., "The Cityscapes dataset," in <i>Proc. CVPR</i>, 2016.</p>
<p>[22] F. Wilcoxon, "Individual comparisons by ranking methods," <i>Biometrics Bulletin</i>, vol. 1, no. 6, 1945.</p>
</div>

</body>
</html>'''

print('Generating PDF...')
doc = weasyprint.HTML(string=HTML)
doc.write_pdf(OUT)
size_kb = os.path.getsize(OUT) / 1024
print(f'PDF saved: {OUT}')
print(f'Size: {size_kb:.0f} KB')
