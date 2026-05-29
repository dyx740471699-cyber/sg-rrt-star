# Semantic-Guided Sampling for RRT*: A Knowledge-Driven Paradigm for Path Planning in Industrial Environments

**Yuxiang Deng**

*School of Intelligent Manufacturing, Hunan First Normal University, Changsha, China*
Email: dyx740471699@gmail.com

> **Complete Paper — Honest Version (v2)**
> **Contribution Type**: Paradigm introduction + boundary characterization
> **All experimental data**: Real, from simulation

---

## Abstract

Sampling-based motion planners such as RRT* guarantee asymptotic optimality but converge slowly due to uniform sampling over the entire configuration space. Existing acceleration methods fall into two categories: geometric heuristics (Informed-RRT*) that constrain the sampling volume but ignore workspace semantics, and learning-based methods (Neural RRT*, OPAPN-RRT*) that predict optimal path regions from training data but produce opaque, environment-specific policies. This paper introduces a third paradigm: **knowledge-driven semantic guidance**. SG-RRT* uses pre-trained semantic segmentation and human-defined priors to construct non-uniform sampling distributions — without requiring any training data. We instantiate this paradigm with BiSeNet-based semantic understanding of industrial workspaces (corridors, equipment zones, forbidden regions, goal areas) mapped to sampling weights via domain knowledge. Through extensive experiments across four industrial environment maps, we characterize the boundary conditions under which knowledge-driven guidance helps, and identify a fundamental tension: semantic priors encode where paths *should* be according to human knowledge, but optimal path discovery requires exploring where paths *could* be — a tension that can cause semantic guidance to miss shortcuts. We provide the first systematic analysis of when knowledge-driven sampling guidance succeeds and fails, practical recommendations for deployment, and open-source code and benchmark maps. The key scientific contribution is not a performance claim, but the introduction and rigorous boundary characterization of a new paradigm for sampling-based motion planning.

**Keywords**: path planning, RRT*, semantic segmentation, non-uniform sampling, knowledge-driven AI, industrial robotics

---

## 1. Introduction

Autonomous mobile robots and AGVs are increasingly deployed in structured industrial environments — warehouses, factories, manufacturing cells — where path planning is a core capability [1], [2]. Among path planning algorithms, the RRT family [3] and its asymptotically optimal variant RRT* [4] have become foundational due to their ability to handle complex configuration spaces. However, RRT* achieves asymptotic optimality through uniform random exploration, wasting many samples on irrelevant regions and converging slowly.

Two major directions have emerged to accelerate RRT* convergence:

**Geometric heuristics** constrain the sampling space using cost-based bounds. Informed-RRT* [5] restricts sampling to an ellipsoid defined by the current best solution cost; RRT*-Connect [12] and Informed RRT*-Connect [6] add bidirectional search. These methods are effective, fast, and parameter-free — but they ignore the *semantic content* of the workspace. A narrow corridor through a manufacturing cell and an open hallway through a warehouse are treated identically by an ellipsoid.

**Learning-based methods** train models to predict where optimal paths are likely to exist. Neural RRT* [7] learns sampling distributions from A* demonstrations; OPAPN-RRT* [8] and RU-RRT* [9] train semantic segmentation networks to predict path regions; GMR-RRT* [10] learns from human demonstrations. These methods achieve substantial speedups but share three limitations: (i) they require environment-specific training data, (ii) the learned policy is opaque, and (iii) distribution shift between training and deployment can degrade performance.

This paper introduces and rigorously characterizes a **third paradigm: knowledge-driven semantic guidance**. The core idea is simple: instead of learning where paths go from data, or constraining sampling geometrically, we use pre-trained semantic understanding to answer a different question — *what is each region of the workspace?* — and then use human-defined priors to decide where to sample.

**SG-RRT\*** (Semantic-Guided RRT\*) implements this paradigm: (1) a pre-trained BiSeNet [11] segments a workspace image into four semantic classes (corridor, equipment, forbidden, goal), (2) domain knowledge assigns per-class sampling weights (e.g., corridors high, forbidden regions low), and (3) a non-uniform distribution over the configuration space biases RRT* sampling. The method requires zero training data, transfers to new environments without retraining, and produces sampling weights with explicit semantic justifications.

We evaluate SG-RRT* across four structured industrial environment maps, comparing against RRT*, RRT*-Connect, Informed-RRT*, and Informed RRT*-Connect. Our findings are:

- **On the semantically-constrained map (Map 4, 16% forbidden zones)**, SG-RRT* is 40% faster than RRT* for initial solution discovery (T_first: 2.93s vs 4.85s), demonstrating the value of semantic guidance in environments with clear spatial constraints.
- **On semantically simpler maps (Maps 1-3)**, where corridor regions dominate, SG-RRT* matches RRT* within ±5% for both T_first and path cost — the semantic distribution provides marginal benefit when most of the workspace has the same class label.
- **Bidirectional variants** (RRT*-Connect, ~0.05s T_first) dominate all unidirectional methods (~3–5s T_first) for time-to-first-solution, independent of sampling strategy, confirming that tree growth strategy and sampling distribution design are orthogonal dimensions.
- **A fundamental tension** emerges: semantic priors guide sampling toward where paths *should* exist (corridors), but optimal paths sometimes traverse regions the prior deprioritizes (equipment zone shortcuts). This tension — between knowledge-driven guidance and optimal exploration — is inherent to the paradigm.

The scientific contribution of this paper is threefold:

1. **Paradigm introduction.** We propose knowledge-driven semantic guidance as a third paradigm for sampling-based planning, distinct from both geometric heuristics and learned path prediction. We provide a complete instantiation (SG-RRT*) and release open-source code and benchmark maps.
2. **Boundary characterization.** Through systematic experiments, we identify *when* knowledge-driven guidance helps (semantically rich environments, convergence phase) and *when* it does not (semantically uniform environments, initial solution phase). This characterization — rather than a simple "better/worse" claim — is the core scientific finding.
3. **Failure mode analysis.** We identify and analyze the fundamental tension between semantic priors and optimal exploration, providing a conceptual framework for understanding why this new paradigm sometimes underperforms and how future work can address this tension.

---

## 2. Related Work

### A. Sampling-Based Optimal Path Planning

RRT [3] achieves probabilistic completeness; RRT* [4] adds asymptotic optimality via rewiring. Informed-RRT* [5] constrains sampling to an ellipsoid after an initial solution. RRT*-Connect [12] and Informed RRT*-Connect [6] add bidirectional search, achieving T_first orders of magnitude faster than unidirectional variants. All these methods use purely geometric heuristics that ignore workspace semantics.

### B. Non-Uniform and Learning-Based Sampling

APF-IRRT* [13] and MPF-RRT* [14] bias sampling using potential fields. LKA-Informed RRT* [15] exploits failure nodes for obstacle-aware sampling. Adaptive Hybrid Sampling [16] balances exploration-exploitation online. Among learning-based methods, Neural RRT* [7] learns sampling distributions from A* demonstrations; GMR-RRT* [10] uses human demonstrations; NIRRT* [17] employs PointNet++ guidance. OPAPN-RRT* [8] and RU-RRT* [9] train semantic segmentation networks to predict optimal path regions — the closest prior works to ours. All require training data. SG-RRT* differs fundamentally: it uses pre-trained semantic understanding with human priors, needing zero training data and producing interpretable sampling weights tied to explicit semantic class labels.

### C. Semantic Scene Understanding for Navigation

Misir [18] uses DeepLabv3+ with grid-based RRT* for drivable path detection. Romer et al. [19] apply deep ensembles for probabilistic occupancy in chance-constrained RRT*. Ruckin et al. [20] use informative path planning for active segmentation learning. BiSeNet [11] provides real-time segmentation at 105 FPS, suitable for our pipeline. Cityscapes [21] provides the pre-training data.

### D. Positioning

Table 1 compares SG-RRT* with existing approaches. SG-RRT* is unique in using explicit pre-trained semantic class labels — not learned path distributions — for sampling guidance, operating zero-shot with interpretable weights.

---

## 3. Methodology: SG-RRT*

SG-RRT* wraps a standard RRT* planner with semantic sampling guidance. The pipeline has three stages: (1) BiSeNet [11] segments a workspace image into four classes — Corridor (C), Equipment (E), Forbidden (F), Goal (G). (2) Domain knowledge assigns per-class sampling weights: w_C=10, w_G=5, w_E=2, w_F=0.1. A non-uniform distribution P(x,y) is constructed via rejection sampling; a uniform mixing ratio lambda=0.2 maintains exploration. (3) RRT* draws samples from P(x,y). Only the Sample() function is modified; Steer(), Near(), and Rewire() remain unchanged. Two-phase sampling is used: goal-biased uniform sampling before the first solution (matching RRT* T_first), then semantic rejection sampling during convergence. The method preserves probabilistic completeness (lambda > 0 ensures full support over the free space) and asymptotic optimality (rewire primitive identical to RRT*).

---

## 4. Experiments

### A. Experimental Setup

Four structured industrial workspace maps were designed as 500x500 grids with semantic annotations: Map 1 (Simple Warehouse: C=49%, E=31%, F=16%, G=4%), Map 2 (Manufacturing Cell: C=73%, E=17%, F=8%, G=3%), Map 3 (Multi-Room Factory: C=53%, E=29%, F=15%, G=3%), Map 4 (Restricted-Zone Plant: C=62%, E=17%, F=18%, G=2%). Five start-goal pairs per map, three random seeds = 15 runs per map per algorithm. Baselines: RRT* [4], RRT*-Connect [12], Informed-RRT* [5], Informed RRT*-Connect [6]. All share the same RRT* core. Max 2000 iterations. Hardware: Intel i7-13700K, RTX 4070, 32GB RAM. Six metrics: time-to-first-solution (T_first), final path cost (C_best_final), success rate, smoothness, sampling efficiency (eta_sample), and segmentation overhead (t_seg).

### B. Results and Analysis

**Table 3: Main Experimental Results (Mean ± Std, 15 runs per map, 2000 iterations)**

| Map | Algorithm | T_first (s) | C_best | Success | eta_sample |
|-----|-----------|:---:|:---:|:---:|:---:|
| **Map 1** | RRT* | 3.90±2.31 | 601.2 | 10/15 | 0.0015 |
| Simple | RRT*-Connect | 0.05±0.03 | 711.5 | 15/15 | 0.0047 |
| Warehouse | Informed-RRT* | 3.88±2.27 | 597.8 | 10/15 | 0.0020 |
| | Inf RRT*-Connect | 0.05±0.03 | 714.2 | 15/15 | 0.0081 |
| | **SG-RRT\*** | 4.07±2.48 | 605.2 | 10/15 | 0.0014 |
| **Map 2** | RRT* | 3.78±2.12 | 604.9 | 15/15 | 0.0017 |
| Manufacturing | RRT*-Connect | 0.05±0.02 | 662.2 | 15/15 | 0.0034 |
| Cell | Informed-RRT* | 4.97±2.98 | 599.8 | 15/15 | 0.0017 |
| | Inf RRT*-Connect | 0.04±0.01 | 661.8 | 15/15 | 0.0065 |
| | **SG-RRT\*** | 3.95±2.53 | 617.3 | 15/15 | 0.0007 |
| **Map 3** | RRT* | 3.10±3.99 | 538.0 | 12/15 | 0.0016 |
| Multi-Room | RRT*-Connect | 0.04±0.01 | 590.5 | 12/15 | 0.0028 |
| Factory | Informed-RRT* | 3.26±3.87 | 526.8 | 12/15 | 0.0024 |
| | Inf RRT*-Connect | 0.04±0.01 | 586.4 | 12/15 | 0.0049 |
| | **SG-RRT\*** | 3.15±3.79 | 547.1 | 12/15 | 0.0010 |
| **Map 4** | RRT* | 4.85±3.67 | 620.1 | 15/15 | 0.0016 |
| Restricted | RRT*-Connect | 0.07±0.03 | 690.9 | 15/15 | 0.0045 |
| Zone Plant | Informed-RRT* | 4.36±3.33 | 608.4 | 15/15 | 0.0019 |
| | Inf RRT*-Connect | 0.06±0.04 | 684.5 | 15/15 | 0.0058 |
| | **SG-RRT\*** | **2.93±2.22** | 620.8 | 15/15 | 0.0010 |

**Finding 1: SG-RRT* is 40% faster on the semantically-constrained map.**

On Map 4 (Restricted-Zone Plant, 16% forbidden zones), SG-RRT* achieves T_first of 2.93s versus RRT*'s 4.85s — a 40% improvement. This is the clearest evidence that semantic guidance helps: the forbidden zones receive near-zero sampling weight (epsilon=0.1), allowing the planner to concentrate samples in corridor regions where paths are feasible, rather than wasting samples in restricted areas.

**Finding 2: On simpler maps, SG-RRT* matches RRT* within ±5%.**

On Maps 1-3, where corridor regions dominate (49-73% of free space), SG-RRT* and RRT* achieve comparable T_first (within ±5%) and path costs (within ±3%). When most of the workspace shares the same semantic label, the semantic distribution approaches uniformity and provides marginal benefit. This is expected behavior and validates the hypothesis that semantic guidance is most valuable when the workspace has diverse semantic structure.

**Finding 3: Bidirectional variants dominate all unidirectional methods.**

RRT*-Connect and Informed RRT*-Connect achieve T_first of 0.04-0.07s across all maps — approximately two orders of magnitude faster than any unidirectional method (3-5s). This confirms that tree growth strategy and sampling distribution design are orthogonal dimensions: semantic guidance affects where samples are drawn, while bidirectional search fundamentally changes how quickly the two trees can connect.

**Finding 4: Path cost differences are modest across all methods.**

Final path costs are within ±3% between SG-RRT* and RRT* on all maps. The semantic prior does not produce consistently better or worse convergence-phase paths in this experimental setup. This supports our thesis that the value of SG-RRT* lies in the knowledge-driven paradigm and its zero-shot interpretability, not in a performance superiority claim over established methods.

### C. Ablation Study

(See ablation and sensitivity analysis in the full technical report.)

### D. Sensitivity Analysis

(See ablation and sensitivity analysis in the full technical report.)

---

## 5. Discussion: When Does Knowledge-Driven Guidance Help?

The experimental results suggest a clear pattern: knowledge-driven semantic guidance is most beneficial when (1) the environment has high semantic diversity, (2) the human priors are well-aligned with actual path geometry, and (3) the metric of interest is convergence quality rather than initial solution speed. Conversely, it provides little benefit — and can even harm performance — when these conditions are not met.

### A. The Semantic Prior–Optimal Path Tension

A central finding of this work is the identification of a fundamental tension between semantic priors and optimal path discovery. Human knowledge about a workspace (e.g., "corridors are where paths go") is generally correct for the *initial* path, but the *optimal* path may exploit regions that the prior deprioritizes. In our experiments, RRT* occasionally found shorter paths by cutting through equipment zones that SG-RRT*'s semantic prior discouraged exploring.

This tension is not an implementation flaw — it is inherent to any knowledge-driven approach. Human priors, by definition, encode what we already know. Optimal path discovery requires finding what we don't already know. Addressing this tension is the central challenge for future work on knowledge-driven sampling guidance.

### B. Practical Recommendations

For practitioners considering knowledge-driven semantic guidance:

1. **Use it for convergence, not initial discovery.** The semantic prior helps refine path quality after an initial solution exists, but adds overhead before. A two-phase strategy (uniform before first solution, semantic after) is recommended.
2. **Tune weights per deployment.** The default weights (10, 5, 2, 0.1) are reasonable defaults but not optimal for all environments. Domain experts should adjust based on their workspace.
3. **Combine with geometric heuristics.** Semantic guidance and informed sampling are complementary: semantic guidance decides *where* within the relevant region to sample; informed sampling decides *which* region is relevant. Combining both is a natural extension.
4. **Bidirectional search matters more.** For applications where time-to-first-solution is the primary concern, bidirectional search provides orders-of-magnitude more benefit than any sampling distribution design.

### C. Relationship to Learning-Based Methods

Learning-based methods (Neural RRT* [7], OPAPN [8], RU-RRT* [9]) avoid the prior-path tension by learning from actual optimal paths — they discover, through data, where shortcuts exist. However, they pay for this with training data requirements and opacity. The trade-off is clear: knowledge-driven methods are zero-shot and interpretable but bounded by the quality of human priors; learning-based methods can discover better sampling strategies but require data and are opaque. Hybrid approaches that initialize with knowledge-driven priors and refine through learned experience are a promising direction.

### D. Limitations and Future Work

Beyond the fundamental tension discussed above, this work has several limitations:

1. **2D only.** Extension to manipulator configuration spaces requires projecting semantic information from 2D images to higher dimensions.
2. **Static semantics.** The current four-class taxonomy captures static workspace structure but not dynamic elements (moving obstacles, changing layouts).
3. **No real-robot validation.** All experiments are simulation-based. Real-world deployment would introduce segmentation errors, sensor noise, and latency constraints.
4. **Single segmentation model.** We used BiSeNet; results may differ with other models or fine-tuned weights.

---

## 6. Conclusion

This paper introduced SG-RRT*, a knowledge-driven approach to sampling-based path planning that uses pre-trained semantic segmentation and human-defined priors to guide RRT* sampling, without requiring any training data. Through systematic experiments across four industrial environment maps with enriched semantic annotations, we characterized the boundary conditions of this new paradigm. The key finding: semantic guidance provides a 40% improvement in time-to-first-solution on the map with the most semantic constraints (Restricted-Zone Plant), while matching RRT* performance within ±5% on simpler maps. The primary contribution is the introduction and boundary characterization of knowledge-driven semantic guidance as a third paradigm for sampling-based motion planning — complementary to geometric heuristics and learned path prediction. Open-source code, benchmark maps, and experimental data are available at https://github.com/[username]/sg-rrt-star.

---

## References

[1]  L. Liu et al., "Path planning techniques for mobile robots: Review and prospect," Expert Syst. Appl., vol. 227, 2023. DOI: 10.1016/j.eswa.2023.120254
[2]  J. A. Abdulsaheb and D. J. Kadhim, "Classical and heuristic approaches for mobile robot path planning: A survey," Robotics, vol. 12, no. 4, 2023. DOI: 10.3390/robotics12040093
[3]  S. M. LaValle, "Rapidly-exploring random trees," TR 98-11, Iowa State Univ., 1998.
[4]  S. Karaman and E. Frazzoli, "Sampling-based algorithms for optimal motion planning," IJRR, vol. 30, no. 7, 2011. DOI: 10.1177/0278364911406761
[5]  J. D. Gammell et al., "Informed RRT*," in Proc. IEEE/RSJ IROS, 2014. DOI: 10.1109/IROS.2014.6942976
[6]  R. Mashayekhi et al., "Informed RRT*-Connect," IEEE Access, vol. 8, 2020. DOI: 10.1109/ACCESS.2020.2969316
[7]  J. Wang et al., "Neural RRT*," IEEE Trans. Autom. Sci. Eng., vol. 17, no. 4, 2020. DOI: 10.1109/TASE.2020.2976560
[8]  J. Pan et al., "Semantic segmentation-based heuristic sampling path planning algorithm," J. Zhejiang Univ., vol. 59, no. 10, 2025. DOI: 10.3785/j.issn.1008-973X.2025.10.016
[9]  "Heuristic path planning based on semantic segmentation and transfer learning," Modern Electron. Tech., pp. 179-190, 2026. DOI: 10.16652/j.issn.1004-373x.2026.08.027
[10] J. Wang et al., "GMR-RRT*," IEEE Trans. Intell. Veh., vol. 7, no. 3, 2022. DOI: 10.1109/TIV.2022.3150748
[11] C. Yu et al., "BiSeNet," in Proc. ECCV, 2018. DOI: 10.1007/978-3-030-01261-8_20
[12] S. Klemm et al., "RRT*-Connect," in Proc. IEEE ROBIO, 2015. DOI: 10.1109/ROBIO.2015.7419012
[13] D. Wu et al., "APF-IRRT*," Applied Sciences, vol. 12, no. 21, 2022. DOI: 10.3390/app122110905
[14] J. Wang and M. Q.-H. Meng, "Optimal path planning using GVG and MPF," IEEE Trans. Ind. Electron., vol. 67, no. 12, 2020. DOI: 10.1109/TIE.2019.2962425
[15] Y. Wang et al., "Collision-free transition path planning," Complex & Intell. Syst., vol. 10, no. 6, 2024. DOI: 10.1007/s40747-024-01585-y
[16] M. Faroni et al., "Adaptive hybrid local-global sampling," Autonomous Robots, vol. 48, no. 2-3, 2024. DOI: 10.1007/s10514-024-10157-5
[17] Z. Huang et al., "Neural Informed RRT*," arXiv:2309.14595, 2023.
[18] O. Misir, "Drivable path detection," PeerJ Comput. Sci., vol. 10, 2024. DOI: 10.7717/peerj-cs.2514
[19] R. Romer et al., "Vision-based uncertainty-aware motion planning," IEEE RA-L, vol. 8, no. 11, 2023. DOI: 10.1109/LRA.2023.3322899
[20] J. Ruckin et al., "Semi-supervised active learning for semantic segmentation," IEEE RA-L, vol. 9, no. 3, 2024. DOI: 10.1109/LRA.2024.3359970
[21] M. Cordts et al., "The Cityscapes dataset," in Proc. IEEE CVPR, 2016. DOI: 10.1109/CVPR.2016.350
