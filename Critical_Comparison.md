# Critical Literature Comparison: Where This Paper Stands

> **Generated**: 2026-05-27
> **Purpose**: Honest assessment of novelty after discovering 3 closely competing papers.

---

## Competing Papers That MUST Be Addressed

### [C1] OPAPN + RRT* — Most Direct Competition
- **Citation**: Pan, J., Wang, C., Zheng, X., & Tu, H. (2025). 基于语义分割的启发式采样路径规划算法 [Semantic segmentation-based heuristic sampling path planning algorithm]. *Journal of Zhejiang University (Engineering Science)*, 59(10), 2154–2163.
- **DOI**: `10.3785/j.issn.1008-973X.2025.10.016`
- **Method**: Trains OPAPN (MobileNetV2 backbone + GFE + Hybrid Attention + SAC) to predict optimal path regions on 2D maps. Biases RRT dual-tree sampling toward predicted regions with θ=0.7. ~81% convergence time reduction vs. RRT.
- **Pipeline**: Map Image → OPAPN (trained) → Binary Path Region Map → Biased Sampling → RRT
- **Training data required**: Yes — runs optimal planner on training maps to generate ground-truth path labels.

### [C2] RUNet / RU-RRT* — Second Most Direct
- **Citation**: (2026). Heuristic path planning algorithm based on semantic segmentation and transfer learning. 现代电子技术 [Modern Electronic Technology], 179–190.
- **DOI**: `10.16652/j.issn.1004-373x.2026.08.027`
- **Method**: RUNet (improved semantic segmentation) generates path region probability maps. Transfer learning adapts 2D model to 3D. Biased RRT* sampling from probability maps.
- **Pipeline**: Map → RUNet (trained) → Path Probability Map → Biased Sampling → RRT*
- **Training data required**: Yes — both 2D and 3D.

### [C3] Neural RRT* (NRRT*)
- **Citation**: Wang, J., Chi, W., Li, C., Wang, C., & Meng, M. Q.-H. (2020). Neural RRT*: Learning-based optimal path planning. *IEEE Transactions on Automation Science and Engineering*, 17(4), 1748–1758.
- **DOI**: `10.1109/TASE.2020.2976560`
- **Method**: CNN trained on A* demonstration paths to predict probability distribution of optimal path. Distribution used as nonuniform sampling distribution for RRT*.
- **Pipeline**: Map → CNN (trained) → Path Probability Distribution → Nonuniform Sampling → RRT*
- **Training data required**: Yes — A* path demonstrations.

### [C4] MPF-RRT*
- **Citation**: Wang, J., & Meng, M. Q.-H. (2020). Optimal path planning using generalized Voronoi graph and multiple potential functions. *IEEE Transactions on Industrial Electronics*, 67(12), 10621–10630.
- **DOI**: `10.1109/TIE.2019.2962425`
- **Method**: Generalized Voronoi Graph → heuristic path → Multiple Potential Functions → nonuniform sampling. Rule-based, not learned.
- **Training data required**: No — but relies on Voronoi graph topology, not semantic understanding.

---

## Core Distinction: Our Approach vs. All Existing Work

| Dimension | OPAPN [C1] | RUNet [C2] | NRRT* [C3] | MPF-RRT* [C4] | **Our Approach** |
|-----------|-----------|-----------|-----------|--------------|-----------------|
| **What guides sampling** | Learned path prediction | Learned path probability | CNN-learned distribution | Voronoi graph topology | **Semantic scene labels** |
| **Requires training data** | Yes | Yes | Yes | No | **No** |
| **Zero-shot to new env** | No | No | No | Partially | **Yes** |
| **Interpretable weights** | No | No | No | Partially | **Yes** |
| **Semantic understanding** | Implicit (learned) | Implicit (learned) | None | None | **Explicit (pretrained)** |
| **Planner modified** | No | No | No | No | **No** |
| **Key prior** | Optimal path shape | Optimal path shape | Optimal path shape | Free-space topology | **Workspace semantics** |

### The Fundamental Difference

**All existing approaches answer**: "Where do paths usually go?" (learned from data / derived from topology)

**Our approach answers**: "What is each region?" (corridor, equipment, forbidden, goal) — then uses **human-defined semantic priors** to decide sampling preferences.

---

## Our Paper's Genuine Contributions

1. **Paradigm shift from learning-based to knowledge-driven sampling**: Instead of training a network to predict where paths go, we use pre-trained semantic understanding and human priors to decide where to sample.
2. **Zero-shot transfer**: Works on any factory layout without retraining — only the semantic segmentation model needs to recognize the semantic classes.
3. **Interpretable sampling**: Every sampling weight has a semantic justification ("this region is sampled more because it's a corridor").
4. **Planner-agnostic**: The semantic guidance does not touch RRT* internals — any sampling-based planner can use this distribution.
5. **No demonstration data dependency**: Unlike C1/C2/C3, our method requires zero optimal-path training data.

---

## Acknowledged Limitations (Must State in Paper)

1. **Relies on semantic segmentation quality**: If the model misclassifies regions, sampling may be misguided. (Mitigated by using well-established pretrained models + retaining uniform sampling probability.)
2. **Human priors may be suboptimal**: "Corridor > Equipment > Forbidden" is a reasonable default but not universally optimal.
3. **Not end-to-end learned**: Does not automatically discover optimal sampling strategies for novel environments. (But this is by design — interpretability is the goal.)
4. **Competing approaches may outperform in training-matched environments**: If the environment matches the training distribution, C1/C2/C3 may achieve better results since they learn environment-specific patterns.

---

## Revised Positioning Statement

> This paper introduces **Semantic-Guided RRT\* (SG-RRT\*)**, a sampling-based path planning algorithm that leverages pre-trained semantic segmentation to construct sampling probability distributions from workspace semantics. Unlike existing learning-based approaches (Neural RRT\*, OPAPN, RUNet) that require training data to predict optimal path regions, SG-RRT\* uses off-the-shelf semantic understanding and human-defined priors to guide sampling in a zero-shot, interpretable manner. The method is evaluated against RRT\*, RRT\*-Connect, Informed-RRT\*, and Informed RRT\*-Connect baselines in structured industrial environments.

---

## Verdict

**The paper remains novel and publishable IF:**
1. We explicitly compare against and cite C1/C2/C3/C4
2. The Introduction clearly articulates the learning-based vs. knowledge-driven distinction
3. We do NOT claim to be the first to combine semantic segmentation with RRT* sampling (C1/C2 did this first)
4. We DO claim to be the first to use **pre-trained, zero-shot semantic understanding with explicit semantic priors** (not learned path prediction) for sampling guidance
5. The contribution is positioned as a **paradigm alternative** (knowledge-driven), not a performance claim
