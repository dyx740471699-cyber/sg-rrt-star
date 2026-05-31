# Phase 1: Research Question Brief & Methodology Blueprint

## Paper Title (Working)
**Semantic-Guided Adaptive Sampling for RRT* Path Planning in Industrial Environments**

## Research Questions

### Core Research Question
How can workspace semantic information be leveraged to guide the sampling distribution of RRT* for improved planning efficiency while maintaining interpretability and safety guarantees?

### Sub-Questions
1. Can lightweight semantic segmentation models provide meaningful spatial semantic information for RRT* with sufficiently low inference latency?
2. What is the optimal mapping strategy from semantic class spatial distributions to sampling probability distributions?
3. How much improvement does semantic-guided sampling offer over existing informed-sampling methods (Goal-Biased RRT*, Informed-RRT*, Informed RRT*-Connect) in terms of planning efficiency, path quality, and robustness?

## FINER Criteria Assessment

| Criterion | Score | Justification |
|-----------|-------|--------------|
| **Feasible** | ✅ | Validated via MATLAB/Python simulation. No physical robot required. |
| **Interesting** | ✅ | Cross-disciplinary: computer vision (semantic segmentation) + robotics (path planning). Novel intersection. |
| **Novel** | ✅ | Existing informed-sampling methods use geometric heuristics (ellipsoids, cost bounds). Semantic priors remain unexplored for sampling guidance in RRT*. |
| **Ethical** | ✅ | Pure algorithmic research, no human subjects, no dual-use concerns. |
| **Relevant** | ✅ | Industrial AGV and robot arm path planning in structured factory environments is a practical, high-demand problem. |

## Methodology Blueprint

| Dimension | Choice |
|-----------|--------|
| **Research Paradigm** | Positivist — quantitative simulation-based validation |
| **Method Type** | Quantitative experiment (controlled A/B testing) |
| **Simulation Environment** | MATLAB with Robotics Toolbox / Python with OMPL |
| **Scene Design** | 5 structured industrial maps (varying complexity: corridor density, equipment zones, forbidden regions) |
| **Baseline Algorithms** | (1) RRT* (Karaman & Frazzoli 2011), (2) RRT*-Connect, (3) Goal-Biased RRT*, (4) Informed-RRT*, (5) Informed RRT*-Connect |
| **Semantic Model** | Lightweight: YOLOv8-seg / BiSeNet / PP-LiteSeg (off-the-shelf, frozen weights, no fine-tuning) |
| **Evaluation Metrics** | Time to first solution, convergence rate (cost vs. samples), path length, path smoothness (curvature), sampling efficiency ratio (effective samples / total samples), semantic model inference latency |
| **Statistical Validation** | 50 runs per map per algorithm, Wilcoxon rank-sum test, mean ± std reporting |

## Proposed Algorithm Pipeline

```
Camera Image → Lightweight Semantic Segmentation → Semantic Heatmap → Sampling PDF
                                                                           ↓
Goal / Start ──────────────────────────────────────────────→ RRT* Planner → Smooth Path
```

### Sampling Distribution Construction
1. Run semantic segmentation → 4-class map: {Corridor, Equipment, Forbidden, Goal-Area}
2. Assign per-class sampling weights: w_corridor > w_goal-area > w_equipment > w_forbidden ≈ 0
3. Combine into a normalized probability density function over the configuration space
4. RRT* draws samples from this biased distribution (rejection sampling or inverse CDF)

### Key Property: Planner-Agnostic
The semantic guidance only modifies the sampling distribution, NOT the RRT* core (steer, connect, rewire remain untouched). This preserves:
- **Probabilistic completeness** (support of sampling distribution still covers entire free space)
- **Asymptotic optimality** (RRT* primitives unchanged)
- **Interpretability** (semantic classes are human-understandable)
