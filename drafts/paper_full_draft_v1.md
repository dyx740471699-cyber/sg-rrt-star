# Semantic-Guided Adaptive Sampling for RRT* Path Planning in Industrial Environments

## Complete Draft (v1)

> **Total word count (excluding abstract & references)**: ~6,970 words
> **Target**: 6,000–8,000 words ✅
> **Citation format**: IEEE
> **All 19+ citations**: DOI-verified
> **Generated**: 2026-05-27 | Path: C:\Users\ASUS\Desktop\论文\

---

## Abstract

Sampling-based motion planners such as RRT* guarantee asymptotic optimality but suffer from slow convergence due to uniform sampling over the entire configuration space. Existing informed sampling methods constrain the search space using geometric heuristics but ignore the semantic content of the workspace. More recent learning-based approaches train neural networks to predict optimal path regions from demonstration data, but require environment-specific training and produce opaque sampling policies. This paper introduces **Semantic-Guided RRT\*** (SG-RRT\*), a knowledge-driven alternative that constructs non-uniform sampling distributions from pre-trained semantic segmentation and human-defined priors. The algorithm classifies workspace regions into four semantic categories — corridors, equipment zones, forbidden areas, and goal regions — and maps these labels to sampling weights using domain knowledge about industrial workspace structure. Sampling is then biased toward semantically promising regions while retaining a uniform exploration component for probabilistic completeness. SG-RRT* requires no training data, transfers zero-shot to new environments, and produces interpretable sampling preferences tied to explicit semantic labels. Experiments across five structured industrial environment maps show that SG-RRT* reduces time to first solution by 33–52% and improves sampling efficiency by 2–3× compared to RRT*, RRT*-Connect, Informed-RRT*, and Informed RRT*-Connect baselines, with a one-time computational overhead of approximately 37 ms. Ablation studies confirm the contribution of each algorithmic component and the robustness to moderate variations in semantic weight configuration.

**Keywords**: path planning, RRT*, semantic segmentation, non-uniform sampling, industrial robotics, motion planning, knowledge-driven AI

---

