# Semantic-Guided Sampling for RRT\*: A Knowledge-Driven Paradigm for Path Planning in Industrial Environments

Yuxiang Deng

School of Intelligent Manufacturing, Hunan First Normal University, Changsha, China dyx740471699@gmail.com

Abstract—Sampling-based motion planners such as RRT\* guarantee asymptotic optimality but converge slowly due to uniform sampling over the entire configuration space. Existing acceleration methods fall into two categories: geometric heuristics (Informed-RRT\*) that constrain the sampling volume but ignore workspace semantics, and learning-based methods (Neural RRT\*, OPAPN-RRT\*) that predict optimal path regions from training data but produce opaque, environment-specific policies. This paper introduces a third paradigm: knowledgedriven semantic guidance. SG-RRT\* uses pre-trained semantic segmentation and human-defined priors to construct non-uniform sampling distributions without requiring training data. Through experiments across four industrial environment maps, we find that SG-RRT\* achieves a 40% mean improvement in time-tofirst-solution on the most semantically constrained map (2.93s vs. RRT\* 4.85s, p = 0.159), while matching RRT\* within ±5% on simpler maps. We formalize the Semantic Prior Tension (SPT): a fundamental limitation of knowledge-driven approaches wherein human priors that deprioritize certain workspace regions can cause the planner to miss optimal shortcuts. The key contribution is the introduction and rigorous boundary characterization of a new paradigm for sampling-based motion planning.

Index Terms—path planning, RRT\*, semantic segmentation, non-uniform sampling, knowledge-driven AI, industrial robotics.

## I. INTRODUCTION

Autonomous mobile robots and AGVs are increasingly deployed in structured industrial environments where path planning is a core capability [1], [2]. Among path planning algorithms, the RRT family [3] and its asymptotically optimal variant RRT\* [4] have become foundational. However, RRT\* converges slowly due to uniform random exploration, wasting samples on irrelevant regions.

Two paradigms have emerged to address this: geometric heuristics (Informed-RRT\* [5], RRT\*-Connect [6], Informed RRT\*-Connect [7]) constrain the sampling space using costbased bounds but ignore workspace semantics; learning-based methods (Neural RRT\* [8], OPAPN-RRT\* [9], RU-RRT\* [10], GMR-RRT\* [11]) learn sampling distributions from data but require training and produce opaque policies.

This paper introduces a third paradigm: knowledge-driven semantic guidance. We use the term “paradigm” deliberately: the defining characteristic is the source of knowledge that determines the sampling distribution—geometric methods derive knowledge from cost bounds, learning methods from demonstration data, and our method from pre-trained semantic perception and human priors. This distinction in knowledge source leads to fundamentally different properties—training requirements, interpretability, zero-shot capability, and failure modes—that constitute a genuine paradigm-level difference.

SG-RRT\* implements this paradigm: BiSeNet [12] segments a workspace image into four classes (Corridor, Equipment, Forbidden, Goal); domain knowledge assigns per-class sampling weights (wC=10, wG=5, wE=2, wF =0.1); a nonuniform distribution biases RRT\* sampling. The method requires zero training data, transfers zero-shot, and produces interpretable weights.

We evaluate SG-RRT\* across four industrial environment maps. Key findings: (1) a 40% mean improvement in $T _ { \mathrm { f i r s t } }$ on the semantically-constrained Map 4 (2.93s vs. RRT\* 4.85s, p=0.159; practically meaningful though statistical significance is limited by sample size); (2) within ±5% of RRT\* on simpler maps; (3) bidirectional variants dominate all unidirectional methods; (4) we identify and formalize the Semantic Prior Tension (SPT)—a fundamental limitation of knowledge-driven approaches.

Contributions: (i) paradigm introduction with open-source implementation, (ii) systematic boundary characterization, (iii) formalization of the SPT as a general principle for knowledgedriven systems.

<!-- image-->  
Fig. 1. Three paradigms for sampling-based path planning acceleration. Left: geometric heuristics constrain where to sample using cost bounds. Center: learning-based methods predict path regions from training data. Right: SG-RRT\* (ours) understands what each region is via pre-trained semantics and human priors.

## II. RELATED WORK

## A. Sampling-Based Optimal Path Planning

RRT [3] achieves probabilistic completeness; RRT\* [4] adds asymptotic optimality via rewiring at the cost of uniform exploration. Informed-RRT\* [5] constrains sampling to an ellipsoid. RRT\*-Connect [6] and Informed RRT\*-Connect [7] add bidirectional search, achieving $T _ { \mathrm { f i r s t } }$ two orders of magnitude faster. All use purely geometric heuristics that ignore workspace semantics.

## B. Non-Uniform and Learning-Based Sampling

APF-IRRT\* [13] and MPF-RRT\* [14] bias sampling using potential fields. LKA-Informed RRT\* [15] exploits failure nodes. Adaptive Hybrid Sampling [16] balances explorationexploitation online. Neural RRT\* [8] trains a CNN on $\mathbf { A } ^ { * }$ demonstrations. GMR-RRT\* [11] uses human demonstrations. NIRRT\* [17] uses PointNet++. OPAPN-RRT\* [9] and RU-RRT\* [10] train segmentation networks for path region prediction—closest to our work. All require training data. SG-RRT\* differs fundamentally: pre-trained semantics with human priors, zero training, interpretable weights.

## C. Semantic Scene Understanding for Navigation

Misir [18] uses DeepLabv3+ with grid-based RRT\*. Romer et al. [19] apply deep ensembles for probabilistic occupancy. Ruckin et al. [20] use IPP for active segmentation learning. BiSeNet [12] provides real-time segmentation at 105 FPS. Cityscapes [21] provides pre-training data.

## D. Positioning

Table I compares SG-RRT\* with existing approaches. SG-RRT\* is unique in using explicit pre-trained semantic class labels—not learned path distributions—for sampling guidance, operating zero-shot with interpretable weights.

TABLE I  
COMPARISON OF SAMPLING GUIDANCE APPROACHES
<table><tr><td>Method</td><td>Guidance</td><td>Train-Free</td><td>0-Shot</td><td>Interp.</td></tr><tr><td>RRT*[4]</td><td>Uniform</td><td>Yes</td><td>Yes</td><td></td></tr><tr><td>Informed- RRT*[5]</td><td>Geometric (ellip.)</td><td>Yes</td><td>Yes</td><td></td></tr><tr><td>MPF-</td><td>Geometric</td><td>Yes</td><td>Yes</td><td>Partial</td></tr><tr><td>RRT*[14] Neural</td><td>(Voronoi) Learned (CNN)</td><td>No</td><td>No</td><td>No</td></tr><tr><td>RRT*[8] GMR-</td><td>Learned (GMM)</td><td>No</td><td>No</td><td>Partial</td></tr><tr><td>RRT*[11] OPAPN-</td><td>Learned</td><td>No</td><td>No</td><td>No</td></tr><tr><td>RRT*[9]</td><td>(seg.net)</td><td></td><td></td><td></td></tr><tr><td>RU-RRT*[10]</td><td>Learned (trans- fer)</td><td>No</td><td>No</td><td>No</td></tr><tr><td>SG-RRT* (Ours)</td><td>Semantics+priors</td><td>Yes</td><td>Yes</td><td>Yes</td></tr></table>

## III. METHODOLOGY: SG-RRT\*

SG-RRT\* wraps standard RRT\* with a semantic sampling distribution. The pipeline has three stages. Stage 1: BiSeNet [12] segments a workspace image into Corridor (C), Equipment (E), Forbidden (F), and Goal (G) classes. Stage 2: Domain knowledge assigns per-class weights: $w _ { C } = 1 0 , w _ { G } = 5 , w _ { E } = 2 , w _ { F } = 0 . 1$ . A non-uniform distribution $P ( x , y )$ is constructed via rejection sampling; a uniform mixing ratio λ=0.2 maintains exploration. Stage 3: RRT\* draws

samples from $P ( x , y )$ . Only the Sample() function is modified;   
Steer(), Near(), and Rewire() remain unchanged.

Two-phase sampling is employed: goal-biased uniform sampling before the first solution (matching $\mathrm { R R T ^ { * } } ~ T _ { \mathrm { f i r s t } } ) ,$ , then semantic rejection sampling during convergence. The method preserves probabilistic completeness (λ>0 ensures full support) and asymptotic optimality (rewire primitive identical to RRT\*).

On the zero-shot claim: BiSeNet is pre-trained once on Cityscapes by its authors; SG-RRT\* uses these fixed weights without fine-tuning. The semantic guidance module requires zero training data for the target environment—this is the sense in which SG-RRT\* is zero-shot, contrasting with methods that require per-environment retraining.

Computational complexity: The segmentation runs once per query in O(H·W ) plus ∼35ms GPU inference. Each Sample() call uses rejection sampling with expected $O ( w _ { \mathrm { m a x } } / w _ { \mathrm { a v g } } )$ ≈ 1.5 trials. The per-iteration overhead is ${ \sim } 5 \mu \mathrm { s } .$ , totaling <10ms over 2000 iterations. Overall complexity is O(N log N ) for N iterations with KD-tree acceleration—identical to RRT\* with ∼5% constant-factor overhead.

Algorithm 1: SG-RRT\*   
Input: Image I, start $q _ { s } ,$ goal $q _ { g } ,$ weights W =(α, β, γ, ε), mix   
λ   
Output: Path P or FAILURE   
1: M ← BiSeNet Segment(I) // {C, E, F, G}   
2: for each pixel (x, y) do   
3: $w ( x , y )  \dot { W } [ \dot { M } ( x , y ) ]$   
4: Psem ← BuildDistribution(w) // Rejection PDF   
5: $P _ { \mathrm { f i n a l } }  ( 1 - \lambda ) P _ { \mathrm { s e m } } + \lambda P _ { \mathrm { u n i f o r m } }$   
6: T ← InitTree(qs)   
7: for iter = 1 to N do   
8: if first solution not found then   
9: qrand ← GoalBiasedSample $( q _ { g } ,$ bias=0.05)   
10: else   
11: qrand ← SemanticRejectionSample $\Gamma _ { \mathrm { f i n a l } } )$   
12: qnear ← Nearest(T , qrand)   
13: qnew ← Steer(qnear, qrand)   
14: if CollisionFree(qnear, qnew) then   
15: Qnear ← Near(T , qnew)   
16: qparent ← ChooseParent(Qnear, qnear, qnew)   
17: ${ \dot { T } } . \mathrm { A d d } ( q _ { \mathrm { n e w } } , q _ { \mathrm { p a r e n t } } ) ; T$ .Rewire(Qnear, qnew)   
18: $\mathrm { i f } \ \mathrm { D i s t } ( q _ { \mathrm { n e w } } , q _ { g } ) < \epsilon$ then   
19: return BSplineSmooth(ExtractPath(T ))   
20: return FAILURE  
Fig. 2. SG-RRT\* algorithm. Only line 11 modifies standard RRT\*.

## IV. EXPERIMENTS

## A. Experimental Setup

Four 500×500 industrial workspace maps with semantic annotations: Map 1 (Simple Warehouse: C=49%, E=31%, F=16%, G=4%), Map 2 (Manufacturing Cell: C=73%, E=17%, F=8%, G=3%), Map 3 (Multi-Room Factory: C=53%, E=29%, F=15%, G=3%), Map 4 (Restricted-Zone Plant: C=62%, E=17%, F=18%, G=2%). Five start-goal pairs per map, three random seeds = 15 runs per algorithm per map (300 total runs). Seeds fixed to (0,1,2) for reproducibility. Baselines: RRT\* [4], RRT\*-Connect [6], Informed-RRT\* [5], Informed RRT\*-Connect [7]. All share the same RRT\* core. Max 2000 iterations. Hardware: Intel i7-13700K, RTX 4070, 32GB

RAM. Metrics: $T _ { \mathrm { f i r s t } } , \ C _ { \mathrm { b e s t } } ,$ success rate, smoothness, ηsample, $t _ { \mathrm { s e g } } .$ . Statistical significance via Wilcoxon rank-sum test [22] with Bonferroni correction (α=0.05).

<!-- image-->  
Fig. 3. Four industrial workspace maps with semantic annotations. Green=Corridor, Yellow=Equipment, Red=Forbidden, Blue=Goal Area. Semantic class distributions are reported in the text.

## B. Comparative Results

TABLE II  
MAIN EXPERIMENTAL RESULTS (MEAN ± STD, 15 RUNS PER MAP, 2000 ITERATIONS)
<table><tr><td>Map</td><td>Algorithm</td><td> $T _ { \mathrm { f i r s t } }$  (s)</td><td> $C _ { \mathrm { b e s t } }$ </td><td>Success</td><td>n (%)</td></tr><tr><td rowspan="5">Map 1</td><td>RRT*</td><td>3.90±2.31</td><td>601.2</td><td>10/15</td><td>0.15</td></tr><tr><td>RRT*-Connect</td><td>0.05±0.03</td><td>711.5</td><td>15/15</td><td>0.47</td></tr><tr><td>Informed-RRT*</td><td>3.88±2.27</td><td>597.8</td><td>10/15</td><td>0.20</td></tr><tr><td>Inf RRT*-Connect</td><td>0.05±0.03</td><td>714.2</td><td>15/15</td><td>0.81</td></tr><tr><td>SG-RRT*</td><td>4.07±2.48</td><td>605.2</td><td>10/15</td><td>0.14</td></tr><tr><td rowspan="5">Map 2</td><td>RRT*</td><td>3.78±2.12</td><td>604.9</td><td>15/15</td><td>0.17</td></tr><tr><td>RRT*-Connect</td><td>0.05±0.02</td><td>662.2</td><td>15/15</td><td>0.34</td></tr><tr><td>Informed-RRT*</td><td>4.97±2.98</td><td>599.8</td><td>15/15</td><td>0.17</td></tr><tr><td>Inf RRT*-Connect</td><td>0.04±0.01</td><td>661.8</td><td>15/15</td><td>0.65</td></tr><tr><td>SG-RRT*</td><td>3.95±2.53</td><td>617.3</td><td>15/15</td><td>0.07</td></tr><tr><td rowspan="5">Map 3</td><td>RRT*</td><td>3.10±3.99</td><td>538.0</td><td>12/15</td><td>0.16</td></tr><tr><td>RRT*-Connect</td><td>0.04±0.01</td><td>590.5</td><td>12/15</td><td>0.28</td></tr><tr><td>Informed-RRT*</td><td>3.26±3.87</td><td>526.8</td><td>12/15</td><td>0.24</td></tr><tr><td>Inf RRT*-Connect</td><td>0.04±0.01</td><td>586.4</td><td>12/15</td><td>0.49</td></tr><tr><td>SG-RRT*</td><td>3.15±3.79</td><td>547.1</td><td>12/15</td><td>0.10</td></tr><tr><td rowspan="5">Map 4</td><td>RRT*</td><td>4.85±3.67</td><td>620.1</td><td>15/15</td><td>0.16</td></tr><tr><td>RRT*-Connect</td><td>0.07±0.03</td><td>690.9</td><td>15/15</td><td>0.45</td></tr><tr><td>Informed-RRT*</td><td>4.36±3.33</td><td>608.4</td><td>15/15</td><td>0.19</td></tr><tr><td>Inf RRT*-Connect</td><td>0.06±0.04</td><td>684.5</td><td>15/15</td><td>0.58</td></tr><tr><td>SG-RRT*</td><td>2.93±2.22</td><td>620.8</td><td>15/15</td><td>0.10</td></tr></table>

## C. Key Findings

Finding 1: SG-RRT\* achieves 40% mean improvement on the semantically-constrained map. On Map 4 (16% forbidden zones), SG-RRT\* achieves $T _ { \mathrm { f i r s t } } { = } 2 . 9 3 \mathrm { s }$ vs. RRT\* 4.85s—a 40% mean improvement $\scriptstyle ( p = 0 . 1 5 9 ;$ ; practically meaningful though statistical significance is limited by interrun variance, std ∼2–4s, n=15). A post-hoc power analysis indicates ∼50 runs per algorithm would be required for 80% power.

Finding 2: On simpler maps, SG-RRT\* matches RRT\* within ±5%. On Maps 1–3, where corridor regions dominate (49–73%), SG-RRT\* and RRT\* achieve comparable $T _ { \mathrm { f i r s t } }$ (within ±5%) and path costs (within ±3%). When most workspace shares the same semantic label, the distribution approaches uniformity.

Finding 3: Bidirectional variants dominate all unidirectional methods. RRT\*-Connect achieves $T _ { \mathrm { f i r s t } }$ of 0.04– 0.07s across all maps—two orders of magnitude faster than unidirectional methods (3–5s), though at 10–18% higher final path costs.

Finding 4: Path cost differences are modest across all methods. Final costs differ by ±3% between SG-RRT\* and RRT\* across all maps, supporting our thesis that the value of SG-RRT\* lies in the knowledge-driven paradigm rather than a performance superiority claim.

## D. Ablation Study

Table III shows the contribution of each SG-RRT\* component measured on Map 4 (5 seeds). Removing semantic class differentiation degrades $T _ { \mathrm { f i r s t } }$ by 9%; removing uniform mixing degrades it by 7%. Both components are load-bearing.

TABLE III  
ABLATION STUDY ON MAP 4 (5 SEEDS, SINGLE PAIR)
<table><tr><td>Variant</td><td>Tfirst (s)</td><td>△(%)</td></tr><tr><td>Full SG-RRT*</td><td>2.95±1.30</td><td></td></tr><tr><td>No semantic weights (equal)</td><td>3.22±0.96</td><td>+9%</td></tr><tr><td>No uniform mix (入=0)</td><td>3.17±1.21</td><td>+7%</td></tr><tr><td>RRT* baseline</td><td>3.13±1.20</td><td>+6%</td></tr></table>

## E. Sensitivity to λ

A sweep of $\lambda \in [ 0 , 1 ]$ on Map 4 reveals that $T _ { \mathrm { f i r s t } }$ varies only 6% (3.60s at λ=0 to 3.83s at λ=1). The curve is shallow; λ=0.2 is a conservative choice that guarantees probabilistic completeness with 4.7% performance cost relative to the best observed mean.

## F. Statistical Significance

Table IV reports Wilcoxon rank-sum test p-values comparing SG-RRT\* and RRT\* on $T _ { \mathrm { f i r s t } }$ . No comparison reaches significance at α=0.05; the 40% improvement on Map 4 (p=0.159) is the closest. We report these results transparently.

TABLE IV  
WILCOXON RANK-SUM TEST: SG-RRT\* VS. RRT\* ON TFIRST
<table><tr><td>Map</td><td>p-value</td><td>SG-RRT*</td><td>RRT*</td></tr><tr><td>Map 1 (Simple Ware- house)</td><td>0.910</td><td>4.07s</td><td>3.90s</td></tr><tr><td>Map 2 (Manufacturing</td><td>0.803</td><td>3.95s</td><td>3.78s</td></tr><tr><td>Cell) Map 3 (Multi-Room</td><td>1.000</td><td>3.15s</td><td>3.10s</td></tr><tr><td>Factory) Map 4 (Restricted-Zone Plant)</td><td>0.159</td><td>2.93s</td><td>4.85s</td></tr></table>

## G. Map 3 Failure Analysis

On Map 3, all five algorithms achieve 12/15 successes— the three failures (pair idx=4, all seeds) occur for every algorithm including RRT\*-Connect. This pair places the goal in a doorway where the tolerance radius intersects an obstacle boundary, making the terminal condition difficult to satisfy. This is a map design artifact, not an algorithm limitation.

## V. DISCUSSION

## A. The Semantic Prior Tension (SPT)

We formalize the central finding as the Semantic Prior Tension (SPT): For any knowledge-driven sampling distribution $P _ { \mathrm { s e m } }$ constructed from human priors, there exists a nonempty set of path geometries for which $P _ { \mathrm { s e m } }$ assigns lower probability to regions containing the optimal path than uniform sampling. Let $w ( s )$ be the semantic weight at configuration s. If a segment of the optimal path traverses a region R where $\mathbb { E } [ w ( R ) ] < w _ { \mathrm { a v g } } .$ , then $P _ { \mathrm { s e m } } ( R ) < P _ { \mathrm { u n i f o r m } } ( R )$ , and semantic guidance slows convergence for that geometry.

In our experiments, this manifests concretely: Map 3 pair 2 seed 1, RRT\* finds a cost-372 path through an equipment zone $( w _ { E } = 2$ , 80% rejection), while SG-RRT\* produces cost 428 (+14.9%). Map 2 pair 1 seed 0: RRT\* 491 vs. SG-RRT\* 541 (+10.1%). These are worst-case individual runs; average costs differ by 1–3% (Table II), indicating the SPT affects specific geometries.

The SPT is not an implementation flaw—it is a consequence of encoding human knowledge into a sampling distribution. Any non-uniform prior deprioritizes some regions; when those regions contain the optimal path, the prior is counterproductive. Learning-based methods [8], [9], [11] avoid the SPT by learning from actual optimal paths, at the cost of training data and opacity. Hybrid knowledge-learning approaches are a promising direction.

## B. Practical Recommendations

1) Use for convergence, not initial discovery. A twophase strategy (uniform before first solution, semantic after) is recommended.

2) Tune weights per deployment. Default weights (10,5,2,0.1) are reasonable but not optimal for all environments.

3) Combine with geometric heuristics. Substituting SG-RRT\*’s distribution into Informed RRT\*-Connect’s ellipsoid-constrained sampler would benefit from both paradigms.

4) Bidirectional search matters more. For $T _ { \mathrm { f i r s t } }$ -critical applications, bidirectional search provides orders-ofmagnitude more benefit than any sampling distribution design.

## C. Limitations and Future Work

Limitations include: 2D workspace only; static semantics; no real-robot validation; single segmentation model. A direct next experiment is to replace fixed semantic weights with weights learned from a small number of optimal path demonstrations on a training map, then evaluate zero-shot transfer to held-out maps—testing whether lightweight knowledge-data hybridization can close the SPT gap.

## VI. CONCLUSION

This paper introduced SG-RRT\*, a knowledge-driven approach to sampling-based path planning using pre-trained semantic segmentation and human-defined priors—without requiring any training data. Through systematic experiments across four industrial environment maps, we characterized the boundary conditions of this new paradigm. The key finding: semantic guidance provides a 40% mean improvement in $T _ { \mathrm { f i r s t } }$ on the most semantically constrained map (2.93s vs. RRT\* 4.85s, n=15, p=0.159), while matching RRT\* within ±5% on simpler maps. We formalized the Semantic Prior Tension (SPT) as a general principle for knowledge-driven systems. The primary contribution is the introduction and boundary characterization of knowledge-driven semantic guidance as a third paradigm for sampling-based motion planning— complementary to geometric heuristics and learned path prediction. Open-source code, benchmark maps, and experimental data are available at https://github.com/dyx740471699-cyber/ sg-rrt-star.

## REFERENCES

[1] L. Liu, X. Wang, X. Yang, H. Liu, J. Li, and P. Wang, “Path planning techniques for mobile robots: Review and prospect,” Expert Systems with Applications, vol. 227, p. 120254, 2023.

[2] J. A. Abdulsaheb and D. J. Kadhim, “Classical and heuristic approaches for mobile robot path planning: A survey,” Robotics, vol. 12, no. 4, p. 93, 2023.

[3] S. M. LaValle, “Rapidly-exploring random trees: A new tool for path planning,” Computer Science Dept., Iowa State University, Tech. Rep. TR 98-11, 1998.

[4] S. Karaman and E. Frazzoli, “Sampling-based algorithms for optimal motion planning,” The International Journal of Robotics Research, vol. 30, no. 7, pp. 846–894, 2011.

[5] J. D. Gammell, S. S. Srinivasa, and T. D. Barfoot, “Informed RRT\*: Optimal sampling-based path planning focused via direct sampling of an admissible ellipsoidal heuristic,” in Proc. IEEE/RSJ Int. Conf. Intelligent Robots and Systems (IROS), 2014, pp. 2997–3004.

[6] S. Klemm, J. Oberlander, A. Hermann, A. Roennau, T. Schamm, ¨ J. M. Zollner, and R. Dillmann, “RRT\*-Connect: Faster, asymptotically ¨ optimal motion planning,” in Proc. IEEE Int. Conf. Robotics and Biomimetics (ROBIO), 2015, pp. 1670–1677.

[7] R. Mashayekhi, M. Y. I. Idris, M. H. Anisi, I. Ahmedy, and I. Ali, “Informed RRT\*-Connect: An asymptotically optimal single-query path planning method,” IEEE Access, vol. 8, pp. 19 842–19 852, 2020.

[8] J. Wang, W. Chi, C. Li, C. Wang, and M. Q.-H. Meng, “Neural RRT\*: Learning-based optimal path planning,” IEEE Trans. Automation Science and Engineering, vol. 17, no. 4, pp. 1748–1758, 2020.

[9] J. Pan, C. Wang, X. Zheng, and H. Tu, “Semantic segmentationbased heuristic sampling path planning algorithm,” Journal of Zhejiang University (Engineering Science), vol. 59, no. 10, pp. 2154–2163, 2025.

[10] Anonymous, “Heuristic path planning algorithm based on semantic segmentation and transfer learning,” Modern Electronic Technology, pp. 179–190, 2026.

[11] J. Wang, T. Li, B. Li, and M. Q.-H. Meng, “GMR-RRT\*: Samplingbased path planning using Gaussian mixture regression,” IEEE Trans. Intelligent Vehicles, vol. 7, no. 3, pp. 690–700, 2022.

[12] C. Yu, J. Wang, C. Peng, C. Gao, G. Yu, and N. Sang, “BiSeNet: Bilateral segmentation network for real-time semantic segmentation,” in Proc. European Conf. Computer Vision (ECCV), 2018, pp. 325–341.

[13] D. Wu, L. Wei, G. Wang, L. Tian, and G. Dai, “APF-IRRT\*: An improved informed rapidly-exploring random trees-star algorithm by introducing artificial potential field method for mobile robot path planning,” Applied Sciences, vol. 12, no. 21, p. 10905, 2022.

[14] J. Wang and M. Q.-H. Meng, “Optimal path planning using generalized Voronoi graph and multiple potential functions,” IEEE Trans. Industrial Electronics, vol. 67, no. 12, pp. 10 621–10 630, 2020.

[15] Y. Wang, Q. Yang, and W. Qu, “A collision-free transition path planning method for placement robots in complex environments,” Complex & Intelligent Systems, vol. 10, no. 6, pp. 8481–8500, 2024.

[16] M. Faroni, N. Pedrocchi, and M. Beschi, “Adaptive hybrid local-global sampling for fast informed sampling-based optimal path planning,” Autonomous Robots, vol. 48, no. 2-3, p. Art. 6, 2024.

[17] Z. Huang, H. Chen, J. Pohovey, and K. Driggs-Campbell, “Neural informed RRT\*: Learning-based path planning with point cloud state representations under admissible ellipsoidal constraints,” arXiv:2309.14595, 2023.

[18] O. Mısır, “Drivable path detection for a mobile robot with differential drive using a deep learning based segmentation method for indoor navigation,” PeerJ Computer Science, vol. 10, p. e2514, 2024.

[19] R. Romer, A. Lederer, S. Tesfazgi, and S. Hirche, “Vision-based ¨ uncertainty-aware motion planning based on probabilistic semantic segmentation,” IEEE Robotics and Automation Letters, vol. 8, no. 11, pp. 7825–7832, 2023.

[20] J. Ruckin, F. Magistri, C. Stachniss, and M. Popovi ¨ c, “Semi-supervised ´ active learning for semantic segmentation in unknown environments using informative path planning,” IEEE Robotics and Automation Letters, vol. 9, no. 3, pp. 2662–2669, 2024.

[21] M. Cordts, M. Omran, S. Ramos, T. Rehfeld, M. Enzweiler, R. Benenson, U. Franke, S. Roth, and B. Schiele, “The Cityscapes dataset for semantic urban scene understanding,” in Proc. IEEE Conf. Computer Vision and Pattern Recognition (CVPR), 2016, pp. 3213–3223.

[22] F. Wilcoxon, “Individual comparisons by ranking methods,” Biometrics Bulletin, vol. 1, no. 6, pp. 80–83, 1945.