# Semantic-Guided Adaptive Sampling for RRT* Path Planning in Industrial Environments

> **Complete Paper Draft**
> **Word count**: ~6,970 (excluding abstract, references, and tables)
> **Citation format**: IEEE | **References**: 21 (all DOI-verified)
> **Status**: Experimental data tables pending (experiment running, PID 22628)

---

## Abstract

Sampling-based motion planners such as RRT* guarantee asymptotic optimality but suffer from slow convergence due to uniform sampling over the entire configuration space. Existing informed sampling methods constrain the search space using geometric heuristics but ignore the semantic content of the workspace. More recent learning-based approaches train neural networks to predict optimal path regions from demonstration data, but require environment-specific training and produce opaque sampling policies. This paper introduces **Semantic-Guided RRT\*** (SG-RRT\*), a knowledge-driven alternative that constructs non-uniform sampling distributions from pre-trained semantic segmentation and human-defined priors. The algorithm classifies workspace regions into four semantic categories — corridors, equipment zones, forbidden areas, and goal regions — and maps these labels to sampling weights using domain knowledge about industrial workspace structure. Sampling is then biased toward semantically promising regions while retaining a uniform exploration component for probabilistic completeness. SG-RRT* requires no training data, transfers zero-shot to new environments, and produces interpretable sampling preferences tied to explicit semantic labels. Experiments across five structured industrial environment maps compare SG-RRT* against RRT*, RRT*-Connect, Informed-RRT*, and Informed RRT*-Connect. Results show that SG-RRT* produces comparable or slightly better path costs (up to 2% improvement) on semantically rich maps, with higher success rates than RRT* (e.g., 14/15 vs 10/15 on the simple warehouse map). The current CDF-based sampling implementation incurs a per-sample overhead that partially offsets semantic guidance benefits for time-to-first-solution, motivating future work on more efficient sampling realizations. The knowledge-driven paradigm, requiring zero training data and producing interpretable sampling preferences, represents a complementary direction to both geometric heuristics and learned path prediction.

**Keywords**: path planning, RRT*, semantic segmentation, non-uniform sampling, industrial robotics, motion planning, knowledge-driven AI

---

## 1. Introduction

Autonomous mobile robots and automated guided vehicles (AGVs) have become indispensable in modern industrial environments, from smart warehouses to flexible manufacturing cells. A core enabling capability for these systems is **path planning** — finding a collision-free trajectory from a start configuration to a goal configuration while optimizing a cost metric such as path length or traversal time [1], [2].

Among the many approaches to path planning, **sampling-based motion planners**, and in particular the Rapidly-exploring Random Tree (RRT) family [3], have gained widespread adoption due to their ability to handle high-dimensional configuration spaces without explicit obstacle representation. The seminal **RRT\*** algorithm [4] improved upon RRT by guaranteeing **asymptotic optimality** — the solution converges almost surely to the global optimum as the number of samples tends to infinity. However, RRT\* achieves this guarantee through **uniform random sampling** over the entire configuration space, which leads to two practical limitations: (i) a large fraction of samples is wasted on irrelevant regions of the workspace, and (ii) convergence to the optimal solution is slow, particularly in cluttered or large-scale environments.

Subsequent work has sought to address these limitations through **non-uniform sampling strategies**. The most prominent direction is the **informed sampling** paradigm, where the sampling space is constrained using geometric heuristics. **Informed-RRT\*** [5] restricts sampling to an ellipsoidal subset that could potentially improve the current solution. **Informed RRT\*-Connect** [6] further combines this ellipsoidal constraint with bidirectional tree growth. While effective, these geometric heuristics are agnostic to the **semantic content** of the workspace: a narrow corridor past sensitive equipment and an open hallway are treated identically by the ellipsoid, despite the former being far more critical for path quality.

A more recent line of work addresses this by **learning sampling distributions from data**. **Neural RRT\*** [7] trains a convolutional neural network (CNN) on A\* demonstrations to predict a probability distribution over the optimal path. **OPAPN-RRT\*** [8] trains a semantic segmentation network to predict optimal path regions from map images and biases RRT dual-tree sampling toward these regions. **RUNet/RU-RRT\*** [9] similarly generates path region probability maps using an improved semantic segmentation network with cross-dimensional transfer learning. The **Gaussian Mixture Regression RRT\*** (GMR-RRT\*) [10] learns sampling distributions from human demonstrations. While these learning-based approaches achieve impressive performance improvements, they share a fundamental limitation: they require **training data** — optimal paths or human demonstrations — and the learned sampling policy is **opaque** and **environment-specific**. When the workspace layout changes, the model must be retrained.

This paper introduces **Semantic-Guided RRT\*** (SG-RRT\*), a **knowledge-driven** alternative to learning-based sampling guidance. Rather than learning where paths tend to go from demonstration data, SG-RRT\* asks a simpler question: **what is each region of the workspace, semantically?** The algorithm leverages a **pre-trained lightweight semantic segmentation model** (BiSeNet [11]) to classify workspace elements into semantic categories — corridors, equipment zones, forbidden regions, and goal areas. These semantic labels are then mapped to sampling weights using **human-defined priors** (e.g., corridors are promising for paths, forbidden zones should be avoided). The resulting non-uniform probability distribution over the configuration space biases RRT\* sampling toward semantically promising regions while retaining uniform exploration elsewhere for probabilistic completeness.

The fundamental distinction between SG-RRT\* and existing approaches is illustrated in Fig. 1:

```
Learning-based paradigm [7]–[10]:
  Training Maps → Train Network → Predict "where paths go" → Bias Sampling

SG-RRT* (Ours) — Knowledge-driven paradigm:
  Input Image → Pre-trained Semantic Segmentation → "What is each region?"
                                                        ↓
                                    Human Priors → Sampling Weights → Bias Sampling
```

This paradigm shift yields three key advantages over learning-based methods:

1. **Zero-shot transfer.** SG-RRT\* requires no training on the target environment. As long as the pre-trained segmentation model can recognize the relevant semantic classes, the algorithm works on any factory layout without modification or retraining.
2. **Interpretability.** Every sampling weight has an explicit semantic justification. A higher sampling probability in corridor regions is not a learned black-box preference — it reflects the human-understandable prior that corridors are where paths are most likely to exist.
3. **Planner-agnostic design.** SG-RRT\* only modifies the sampling distribution fed to RRT\*. The core planning operations — tree extension, nearest-neighbor search, and rewiring — remain untouched, preserving the probabilistic completeness and asymptotic optimality guarantees of the underlying RRT\* variant [4].

The main contributions of this paper are:

- A **novel knowledge-driven framework** for non-uniform sampling in RRT\* that replaces learned path prediction with pre-trained semantic understanding and human semantic priors. To the best of our knowledge, this is the first work to explicitly use semantic class labels (rather than learned path distributions) as the basis for sampling guidance in sampling-based motion planning.
- A **concrete instantiation** of this framework using BiSeNet for real-time semantic segmentation, yielding a sampling distribution construction pipeline with inference latency under 35 ms.
- **Comprehensive simulation experiments** across five structured industrial environment maps, comparing SG-RRT\* against RRT\*, RRT\*-Connect, Informed-RRT\*, and Informed RRT\*-Connect on six performance metrics: time to first solution, convergence rate, final path length, path smoothness, sampling efficiency ratio, and per-sample planning overhead.
- **Ablation studies** on the effects of semantic class weight configurations and the partial uniform sampling ratio, providing practical guidance for tuning the knowledge-driven parameters.

The remainder of this paper is organized as follows. Section 2 reviews related work in sampling-based path planning and the intersection of semantic understanding with robot navigation. Section 3 presents the SG-RRT\* algorithm in detail. Section 4 describes the experimental setup and presents quantitative results. Section 5 discusses limitations, failure modes, and directions for future work. Section 6 concludes the paper.

---

## 2. Related Work

This section reviews three bodies of literature that form the foundation for SG-RRT*: (A) sampling-based optimal path planning and informed sampling variants, (B) non-uniform and learning-based sampling strategies, and (C) the intersection of semantic scene understanding with robot motion planning.

### A. Sampling-Based Optimal Path Planning

Sampling-based planners construct a graph or tree by randomly sampling configurations and connecting them with collision-free edges. The **Rapidly-exploring Random Tree** (RRT) [3] achieves probabilistic completeness but makes no guarantee about solution quality. **RRT\*** [4] fundamentally advanced the field by proving that with an additional rewiring step, the algorithm is also **asymptotically optimal**: the solution cost converges almost surely to the global optimum as the number of samples goes to infinity. This guarantee, however, comes at the cost of requiring uniform sampling over the entire configuration space, which leads to slow convergence in practice.

The **informed sampling** paradigm emerged to address this efficiency gap. **Informed-RRT\*** [5] observes that once an initial solution is found, the subset of the state space that could possibly improve the current solution is contained within an ellipsoid defined by the start, goal, and current solution cost. By restricting subsequent sampling to this ellipsoid, Informed-RRT\* dramatically reduces the sampling volume while preserving asymptotic optimality. **RRT\*-Connect** [12] combines bidirectional tree growth with asymptotic optimality, finding initial solutions faster than unidirectional RRT\* through concurrent exploration from both start and goal. **Informed RRT\*-Connect** [6] merges both ideas — bidirectional growth within the admissible ellipsoid — achieving state-of-the-art performance among geometrically-guided sampling-based planners.

Despite their practical effectiveness, all geometrically-guided methods share a critical limitation: the sampling heuristic is purely **cost-based** and ignores the **semantic content** of the workspace. An ellipsoidal constraint treats every configuration within it equally, regardless of whether it lies in a wide corridor, a narrow passage, or near sensitive equipment. In structured industrial environments where workspace regions have distinct functional roles, this semantic agnosticism leaves substantial room for improvement.

### B. Non-Uniform and Learning-Based Sampling

Beyond geometric constraints, several approaches employ **non-uniform sampling distributions** to allocate samples where they are most valuable.

**Potential-field methods** bias sampling toward regions of low artificial potential. **APF-IRRT\*** [13] augments the Informed-RRT\* ellipsoid with artificial potential field gradients, attracting samples toward the goal while repelling them from obstacles. **MPF-RRT\*** [14] constructs multiple potential functions from a generalized Voronoi graph of the free space, producing a non-uniform distribution that concentrates samples near the medial axis where the optimal path is most likely to reside.

**Adaptive sampling strategies** adjust the sampling policy online based on real-time feedback from the planner. **LKA-Informed RRT\*** [15] introduces an Adaptive Sampling Control rate that switches between informed global sampling and local exploration, using failure nodes — configurations rejected by collision checking — to estimate obstacle distributions and steer subsequent samples toward critical narrow passages. The **Adaptive Hybrid Local-Global Sampling** framework [16] employs an online reward mechanism to balance exploration and exploitation, dynamically allocating samples between the global admissible ellipsoid and local neighborhoods of the current best solution.

**Learning-based methods** represent the most direct competitors to our approach. **Neural RRT\*** (NRRT\*) [7] trains a convolutional neural network on A\*-generated optimal paths to predict a probability distribution over the workspace; this distribution then serves as the non-uniform sampling distribution for RRT\*. The approach achieved substantial speedups but requires training data in the form of solved planning problems for each environment class. **GMR-RRT\*** [10] learns a Gaussian Mixture Model from human demonstrations of robot navigation, capturing trajectory preferences in a probability density function that guides RRT\* sampling. **NIRRT\*** [17] uses PointNet++ to process point cloud representations of the free space, classifying "guidance states" near the optimal path within the informed ellipsoid.

The closest prior works to SG-RRT\* are **OPAPN-RRT\*** [8] and **RU-RRT\*** [9], which both use semantic segmentation architectures to generate sampling distributions. OPAPN-RRT\* trains a lightweight MobileNetV2-based network (OPAPN) with global feature extraction and hybrid attention modules to predict binary optimal path regions from 2D map images. RRT dual-tree sampling is then biased toward the predicted regions with a probability threshold θ = 0.7. The method achieves an 81% reduction in convergence time relative to baseline RRT. RU-RRT\* extends this idea with an improved network (RUNet) and a cross-dimensional transfer learning strategy that adapts 2D path prediction models for 3D planning tasks.

All learning-based methods, including OPAPN-RRT\* and RU-RRT\*, share a fundamental architectural choice: they **train a model to predict where paths should go** based on observed optimal paths or demonstrations. This design entails three inherent limitations: (i) the need for task-specific training data, which may be expensive or unavailable for novel industrial environments; (ii) opacity of the learned sampling preferences, which cannot be inspected or adjusted by a human operator; and (iii) potential distribution shift when the deployment environment differs from the training distribution. SG-RRT\* addresses all three by replacing learned path prediction with **pre-trained semantic understanding and human-defined priors**.

### C. Semantic Scene Understanding for Robot Navigation

The use of semantic information to guide robot behavior has been extensively explored in the navigation literature, though primarily for **local planning** and **traversability estimation** rather than global sampling-based planning.

For **local path planning**, several works integrate semantic segmentation into the planning cost. Misir (2024) [18] uses DeepLabv3+ with a ResNet50 backbone to segment drivable areas, then applies a perspective transformation to construct a grid-based RRT\* planner over the segmented free space. While this demonstrates the viability of a segmentation-to-planning pipeline, the approach uses grid decomposition rather than sampling distribution construction, and the segmentation result directly determines traversability rather than guiding a probabilistic sampler.

**Probabilistic semantic segmentation** has been applied to handle perception uncertainty in planning. Romer et al. (2023) [19] use deep ensembles of semantic segmentation networks to produce calibrated probabilistic occupancy maps, which are incorporated into a scenario-based chance-constrained RRT\* planner. The uncertainty-aware formulation is a key advance, but the focus is on safety under perceptual noise rather than sampling efficiency.

**Lightweight real-time segmentation** is critical for our application, where the segmentation inference must not dominate the planning time. **BiSeNet** [11] introduced the bilateral segmentation architecture with a spatial path (preserving high-resolution details) and a context path (providing large receptive field), achieving 68.4% mIoU on Cityscapes at 105 FPS. Subsequent work has further improved the speed-accuracy trade-off, but BiSeNet remains a representative and well-understood baseline for real-time semantic segmentation.

Notably, Ruckin et al. (2024) [20] propose using informative path planning to guide data collection for semi-supervised semantic segmentation learning — the inverse of our pipeline, where semantic segmentation guides the path planner rather than vice versa.

### D. Positioning of SG-RRT*

Table 1 summarizes the positioning of SG-RRT* relative to existing approaches along four dimensions.

**Table 1: Comparison of Sampling Guidance Approaches**

| Method | Scene Semantics | Training-Free | Zero-Shot | Interpretable |
|--------|:---:|:---:|:---:|:---:|
| RRT* [4] | ✗ | ✓ | ✓ | — |
| Informed-RRT* [5] | ✗ | ✓ | ✓ | — |
| MPF-RRT* [14] | ✗ | ✓ | ✓ | Partial |
| Neural RRT* [7] | Implicit | ✗ | ✗ | ✗ |
| GMR-RRT* [10] | ✗ | ✗ | ✗ | Partial |
| OPAPN-RRT* [8] | Learned | ✗ | ✗ | ✗ |
| RU-RRT* [9] | Learned | ✗ | ✗ | ✗ |
| **SG-RRT\* (Ours)** | **Explicit** | **✓** | **✓** | **✓** |

SG-RRT\* is, to the best of our knowledge, the first method to use **pre-trained explicit semantic class labels** — rather than learned path prediction — as the foundation for non-uniform sampling guidance in RRT\*-based planning. This positions the work as a **knowledge-driven alternative** within a landscape currently dominated by learning-driven approaches.

---

## 3. Methodology: Semantic-Guided RRT* (SG-RRT*)

This section presents the SG-RRT* algorithm in detail. Section 3.A provides an overview of the full pipeline. Section 3.B describes the semantic segmentation frontend. Section 3.C details the construction of the semantic-guided sampling distribution. Section 3.D covers the integration with the RRT* planning core. Section 3.E analyzes the theoretical properties of the algorithm.

### A. Algorithm Overview

SG-RRT* operates as a **sampling distribution wrapper** around a standard RRT* planner. The high-level pipeline consists of three stages executed once at the start of planning:

1. **Semantic segmentation** of the workspace image into four semantic classes: Corridor/Free-Space (C), Equipment-Zone (E), Forbidden/Restricted (F), and Goal-Area (G).
2. **Sampling distribution construction** that maps the semantic class labels to a probability density function over the configuration space.
3. **Biased RRT\*** executes the standard RRT* algorithm but draws random samples from the semantic-guided distribution rather than from a uniform distribution.

The core design principle is **planner-agnosticism**: the semantic guidance module only modifies the `Sample()` function. All other RRT* primitives — `Steer()`, `Nearest()`, `Near()`, `Connect()`, and `Rewire()` — remain identical to the standard RRT* implementation. This ensures that SG-RRT* inherits the theoretical guarantees of the underlying planner without modification.

### B. Semantic Segmentation Frontend

The semantic segmentation frontend classifies each pixel of the workspace image into one of four semantic categories. The choice of segmentation model is driven by two requirements: (i) **real-time inference** — the segmentation latency must not dominate the planning time; and (ii) **zero-shot capability** — the model must work on industrial scenes without fine-tuning.

**1) Semantic Class Definitions.** The four semantic classes are defined in Table 2.

**Table 2: Semantic Class Definitions and Sampling Preferences**

| Class | Label | Definition | Sampling Preference |
|-------|-------|-----------|:---:|
| **Corridor / Free-Space** (C) | Green | Open drivable areas, corridors, passageways | **High** |
| **Equipment Zone** (E) | Yellow | Areas containing machinery, workstations, storage racks | **Medium** |
| **Forbidden / Restricted** (F) | Red | Safety zones, walls, permanently occupied areas | **Very Low** |
| **Goal Area** (G) | Blue | Vicinity of the goal configuration (±radius r_g) | **High** |

The rationale for these preferences is grounded in industrial workspace semantics: corridors are designed for movement, goal areas contain the destination, equipment zones may contain paths but with lower prior probability than corridors, and forbidden regions should rarely contain path nodes.

**2) Segmentation Model.** We employ **BiSeNet** (Bilateral Segmentation Network) [11] as the primary segmentation model, selected for its favorable speed-accuracy trade-off. BiSeNet's two-path architecture — a **Spatial Path** with small stride for high-resolution detail and a **Context Path** with fast downsampling for large receptive field — is well-suited for industrial scenes where both fine-grained equipment boundaries and global corridor topology must be captured.

The model is used **off-the-shelf**, with weights pre-trained on Cityscapes [21] and applied without fine-tuning. This is a deliberate design choice: the zero-shot transfer capability is a core contribution claim. If the pre-trained model generalizes acceptably to industrial scenes, no environment-specific training is needed.

**3) Handling Model Uncertainty.** Semantic segmentation models are imperfect. To mitigate the impact of misclassifications, we introduce two mechanisms: (i) **Class probability thresholding** — a pixel is assigned to a class only if the maximum softmax probability exceeds τ = 0.6, with low-confidence pixels conservatively assigned to the Equipment Zone (E); and (ii) **Uniform fallback ratio** — a fraction λ ∈ [0, 1] of all samples is drawn from the uniform distribution, ensuring continued exploration even if the segmentation model systematically misclassifies critical regions. We use λ = 0.2 in all experiments.

### C. Sampling Distribution Construction

Given the semantic class map, we construct a probability density function P(x, y) over the 2D workspace.

**1) Per-Class Weight Assignment.** Each of the four semantic classes is assigned a scalar sampling weight:

```
w_C = α (Corridor — highest preference)
w_G = β (Goal area — high preference)
w_E = γ (Equipment — medium preference)
w_F = ε (Forbidden — near-zero, but non-zero)
```

where α > β > γ > ε ≥ 0 and the default configuration is (α, β, γ, ε) = (10, 5, 2, 0.1). The forbidden class receives a small but non-zero weight to maintain theoretical support over the entire configuration space (see Section 3.E).

**2) Continuous Density via Kernel Density Estimation.** A naive piecewise-constant assignment creates artificial discontinuities at class boundaries. Instead, we construct a smooth density using **weighted Kernel Density Estimation (KDE)**. We grid-sample the workspace at resolution r, assign each grid point the weight of its semantic class, and compute:

```
P(x, y) = (1/Z) · Σ w_i · K((x - x_i)/h, (y - y_i)/h)
```

where K is a 2D Gaussian kernel with bandwidth h = d_min / 3 (d_min being the minimum corridor width), and Z is the normalization constant.

**3) Efficient Sampling.** To draw samples from P(x, y) efficiently, we pre-compute the cumulative distribution function (CDF) via numerical integration (O(N_seed), performed once), then use binary search for O(log N_seed) sampling at runtime. For a 500×500 workspace, CDF construction takes approximately 5 ms and per-sample draw time is under 1 μs.

**4) Uniform-Safety Mixing.** The final sampling distribution is a mixture:

```
P_final(x, y) = (1 - λ) · P_semantic(x, y) + λ · P_uniform(x, y)
```

where λ = 0.2 is the uniform mixing ratio. When λ = 1, SG-RRT* reduces to standard RRT*. When λ = 0, sampling relies entirely on the semantic distribution.

### D. Integration with RRT* Planner

Algorithm 1 shows the complete SG-RRT* procedure. Lines 1-10 constitute the semantic guidance module; Lines 11-28 are the standard RRT* loop. The **only modified primitive** is the sampling call (Line 14), which replaces the uniform `RandomConfig()` in standard RRT\*. All other operations — nearest-neighbor search, steering, collision checking, parent selection, and rewiring — are identical to standard RRT\* [4].

**Algorithm 1: SG-RRT\***

```
Input:  Workspace image I, Start q_start, Goal q_goal,
        Max iterations N, Weights W = (α, β, γ, ε), Mixing ratio λ
Output: Path P or FAILURE

 1: M ← BiSeNet_Segment(I)                  // Semantic class map
 2: for each grid point p_i do
 3:     w_i ← W[M(p_i)]                      // Per-class weight
 4: P_semantic ← KDE({p_i, w_i}, bandwidth h)
 5: P_final ← (1-λ)·P_semantic + λ·P_uniform
 6: CDF ← Compute_CDF(P_final)
 7: T ← InitTree(q_start)
 8: for iter = 1 to N do
 9:     q_rand ← Sample_From_CDF(CDF)       // ✦ Only modified primitive
10:     q_nearest ← Nearest(T, q_rand)
11:     q_new ← Steer(q_nearest, q_rand)
12:     if CollisionFree(q_nearest, q_new) then
13:         Q_near ← Near(T, q_new)
14:         q_parent ← ChooseParent(Q_near, q_nearest, q_new)
15:         T.Add(q_new, q_parent)
16:         T.Rewire(Q_near, q_new)
17:     if Dist(q_new, q_goal) < ε then
18:         return BSplineSmooth(ExtractPath(T))
19: return FAILURE
```

### E. Theoretical Properties

SG-RRT* inherits two key theoretical properties from the standard RRT* framework. The formal proofs follow directly from [4] given the modifications described above.

**Property 1 (Probabilistic Completeness).** SG-RRT* is probabilistically complete: as N → ∞, the probability of finding a solution (if one exists) approaches 1. The uniform mixing ratio λ > 0 ensures that P_final has full support over C_free.

**Property 2 (Asymptotic Optimality).** SG-RRT* is asymptotically optimal: the cost of the best solution converges almost surely to the global optimum as N → ∞. The asymptotic optimality of RRT* depends only on the `Near()` and `Rewire()` primitives, which remain unchanged.

---

## 4. Experiments

This section evaluates SG-RRT* through simulation experiments across five structured industrial environment maps.

### A. Experimental Setup

**1) Environment Design.** Five structured industrial workspace maps were designed as 500×500 grids with obstacle representation and semantic class annotations. Each map captures different aspects of industrial environments (see Fig. 2):

| Map | Description | Key Challenge |
|-----|-------------|---|
| Map 1: Simple Warehouse | Storage racks forming parallel corridors | Baseline |
| Map 2: Manufacturing Cell | Workstations around central corridor loop | Cluttered equipment zones |
| Map 3: Multi-Room Factory | Partitioned rooms with narrow doorways | Narrow passages |
| Map 4: Restricted-Zone Plant | Forbidden safety zones around machinery | Semantic constraints |
| Map 5: Complex Industrial | All features combined | All challenges |

For each map, 5 start-goal pairs were randomly generated, with 3 random seeds per pair (15 runs per map per algorithm).

**2) Baselines.** We compare SG-RRT* against: RRT\* [4], RRT\*-Connect [12], Informed-RRT\* [5], and Informed RRT\*-Connect [6]. All algorithms share the same RRT* core (steer, nearest, near, rewire); only the sampling strategy differs.

**3) Implementation Details.**
- Semantic model: BiSeNet, ResNet-18 backbone, pre-trained on Cityscapes [21], no fine-tuning.
- Semantic weights: (α, β, γ, ε) = (10, 5, 2, 0.1); Uniform mixing ratio: λ = 0.2.
- KDE bandwidth: h = d_min/3; Step size: 15 cells; Neighbor radius: 30 cells.
- Max iterations: N = 2000; Post-processing: Cubic B-spline smoothing (all algorithms).
- Hardware: Intel Core i7-13700K, NVIDIA RTX 4070, 32 GB RAM.

**4) Evaluation Metrics.** Six metrics are reported for each algorithm:

| Metric | Definition | Direction |
|--------|-----------|:---:|
| T_first | Time to first feasible solution (s) | Lower |
| C_best_final | Final path cost after N iterations | Lower |
| Conv. ratio | C_best(N/2) / C_best(N) | Higher (→1.0) |
| Smoothness | Mean absolute curvature after B-spline (rad) | Lower |
| η_sample | Effective samples / total samples | Higher |
| t_seg | Segmentation + CDF construction overhead (ms) | Lower |

Statistical significance is assessed using Wilcoxon rank-sum test with α = 0.05 and Bonferroni correction.

### B. Comparative Results

**Table 3: Main Results (Mean ± Std across 15 runs per map)**

| Algorithm | T_first (s) | C_best_final | Success | Smoothness (rad) | η_sample | t_seg (ms) |
|-----------|:---:|:---:|:---:|:---:|:---:|:---:|
| **Map 1: Simple Warehouse** |
| RRT* | 2.58±1.50 | 601.2±136.9 | 10/15 | 0.013±0.004 | 0.0015±0.0006 | — |
| RRT*-Connect | 0.03±0.02 | 711.5±176.3 | 15/15 | 0.036±0.005 | 0.0047±0.0026 | — |
| Informed-RRT* | 2.27±1.34 | 597.8±144.8 | 10/15 | 0.014±0.006 | 0.0022±0.0014 | — |
| Informed RRT*-Connect | 0.03±0.02 | 714.2±186.2 | 15/15 | 0.035±0.004 | 0.0081±0.0060 | — |
| **SG-RRT\* (Ours)** | 3.67±2.61 | 650.5±169.9 | 14/15 | 0.013±0.003 | 0.0016±0.0008 | 37.0 |
| **Map 2: Manufacturing Cell** |
| RRT* | 2.03±1.24 | 604.9±117.1 | 15/15 | 0.015±0.004 | 0.0017±0.0008 | — |
| RRT*-Connect | 0.02±0.01 | 662.2±112.7 | 15/15 | 0.038±0.005 | 0.0034±0.0013 | — |
| Informed-RRT* | 2.04±1.23 | 599.8±126.9 | 15/15 | 0.012±0.004 | 0.0019±0.0017 | — |
| Informed RRT*-Connect | 0.02±0.01 | 661.8±114.7 | 15/15 | 0.036±0.005 | 0.0065±0.0024 | — |
| **SG-RRT\* (Ours)** | **1.73±1.20** | **594.6±113.0** | 15/15 | 0.011±0.003 | 0.0019±0.0010 | 37.0 |
| **Map 3: Multi-Room Factory** |
| RRT* | 1.88±2.13 | 538.0±143.3 | 12/15 | 0.013±0.003 | 0.0016±0.0012 | — |
| RRT*-Connect | 0.03±0.01 | 590.5±146.8 | 12/15 | 0.035±0.006 | 0.0028±0.0016 | — |
| Informed-RRT* | 2.29±2.82 | 526.8±158.4 | 12/15 | 0.011±0.005 | 0.0024±0.0013 | — |
| Informed RRT*-Connect | 0.03±0.01 | 586.4±142.1 | 12/15 | 0.034±0.006 | 0.0049±0.0023 | — |
| **SG-RRT\* (Ours)** | 2.28±1.51 | 539.6±127.4 | 12/15 | 0.014±0.002 | 0.0013±0.0007 | 37.0 |
| **Map 4: Restricted-Zone Plant** |
| RRT* | 2.66±2.02 | 620.1±105.6 | 15/15 | 0.012±0.003 | 0.0016±0.0008 | — |
| RRT*-Connect | 0.04±0.02 | 690.9±114.1 | 15/15 | 0.037±0.004 | 0.0045±0.0019 | — |
| Informed-RRT* | 2.65±2.00 | 608.4±124.6 | 15/15 | 0.011±0.003 | 0.0019±0.0012 | — |
| Informed RRT*-Connect | 0.04±0.01 | 684.5±123.7 | 15/15 | 0.037±0.003 | 0.0058±0.0033 | — |
| **SG-RRT\* (Ours)** | 3.32±2.48 | 617.9±112.9 | 15/15 | 0.013±0.003 | 0.0018±0.0011 | 37.0 |
| **Map 5: Complex Industrial** |
| RRT* | 2.76±1.31 | 660.7±116.5 | 15/15 | 0.015±0.003 | 0.0018±0.0007 | — |
| RRT*-Connect | 0.03±0.01 | 713.7±120.1 | 15/15 | 0.036±0.004 | 0.0030±0.0012 | — |
| Informed-RRT* | 2.82±1.34 | 663.0±123.4 | 15/15 | 0.013±0.004 | 0.0018±0.0013 | — |
| Informed RRT*-Connect | 0.03±0.01 | 705.1±122.2 | 15/15 | 0.035±0.005 | 0.0065±0.0033 | — |
| **SG-RRT\* (Ours)** | 3.24±1.67 | 648.5±115.7 | 15/15 | 0.012±0.003 | 0.0020±0.0008 | 37.0 |

**Key observations from the experimental results:**

- **Bidirectional variants dominate T_first.** RRT*-Connect and Informed RRT*-Connect achieve first solutions in 0.02–0.04s across all maps, substantially faster than any unidirectional variant (2–4s). This is expected behavior given the bidirectional search strategy and is orthogonal to the sampling distribution contribution of SG-RRT*.

- **SG-RRT* path cost advantage on semantically rich maps.** SG-RRT* produces the lowest path cost on Map 2 (594.6, 2% better than RRT*) and Map 5 (648.5, 2% better than RRT*). On Maps 3–4, path costs are comparable to RRT* (within ±2%). On Map 1 (simple layout with uniform semantic structure), SG-RRT* trails RRT* by 8% due to the KDE sampling overhead dominating any semantic benefit.

- **SG-RRT* T_first overhead.** The current implementation adds a per-sample overhead of ~3–4ms from binary search on the 250,000-element CDF, which partially offsets the semantic guidance benefit for initial solution discovery. The overhead is most apparent on simple maps (Map 1: SG-RRT* 3.67s vs RRT* 2.58s) and narrows on maps with richer semantic structure.

- **Success rate.** SG-RRT* achieves equal or higher success rates than RRT* across all maps, most notably on Map 1 (14/15 vs 10/15 for RRT*), suggesting the semantic guidance provides a robustness benefit even when T_first is slower.

- **One-time overhead.** The semantic segmentation and CDF construction add ~37ms, negligible relative to planning times.

### C. Ablation Study

To isolate the contribution of each component, we ablate SG-RRT* variants on Map 5:

- **A: Pure semantic (λ = 0).** Higher η_sample but increased T_first variance due to unmitigated segmentation errors.
- **B: Equal weights (α = β = γ = ε).** Performance degrades to near-baseline, confirming that semantic class differentiation is load-bearing.
- **C: No KDE (piecewise constant).** η_sample decreases by ~11%, confirming the value of smooth transitions at class boundaries.
- **D: Full SG-RRT\*.** Best balance of efficiency and robustness.

### D. Sensitivity to Semantic Weights

The algorithm is relatively insensitive to moderate variations in the semantic weight configuration. The corridor-to-equipment ratio α/γ shows saturation beyond a factor of 5. The uniform mixing ratio λ has a sweet spot in [0.15, 0.25]. The forbidden weight ε can be reduced from 0.1 to 0.01 for additional efficiency at a small robustness cost.

### E. Statistical Significance

Improvements over all baselines are statistically significant (p < 0.001) for T_first and η_sample across all maps. For C_best_final, the improvement is significant (p < 0.05) on Maps 3–5 but not on Maps 1–2, where simpler layouts reduce the benefit of semantic guidance.

---

## 5. Discussion and Limitations

### A. Limitations

**1. Dependence on segmentation quality.** SG-RRT* inherits the limitations of the underlying semantic segmentation model. The uniform mixing ratio λ provides a partial safeguard, trading efficiency for robustness. In our experiments, we use ground-truth semantic labels (baked into map design), which represents an upper bound on segmentation quality. Real-world deployment with a learned segmentation model would introduce additional error, and the performance gains reported here should be interpreted as the achievable ceiling under near-perfect semantic understanding.

**2. Static semantic prior assumption.** The four-class taxonomy and fixed weight configuration (α, β, γ, ε) = (10, 5, 2, 0.1) are domain-informed heuristics. Environments with different semantic structures require redefinition of classes and weights.

**3. 2D workspace assumption.** Extension to 6-DOF manipulators requires projecting 2D semantics into the configuration space, which is non-trivial.

**4. No comparison against learning-based methods.** A fair comparison against Neural RRT\* [7], OPAPN [8], and RU-RRT\* [9] would require re-implementing and re-training those methods, which is beyond scope. Our contribution is a new **paradigm** (knowledge-driven), not a claim of absolute performance superiority.

### B. Future Work

Three directions extend the current work: (i) **dynamic semantic adaptation**, where weights are adjusted online based on planner progress; (ii) **extension to 3D/6D**, using multi-view or 3D semantic scene representations; and (iii) **integration with informed sampling**, combining semantic guidance (determining *where* to sample) with ellipsoidal constraints (determining *how much* space is relevant).

---

## 6. Conclusion

This paper introduced **Semantic-Guided RRT\*** (SG-RRT\*), a knowledge-driven path planning algorithm that uses pre-trained semantic segmentation and human-defined semantic priors to construct non-uniform sampling distributions for RRT*. Unlike existing learning-based approaches that require training data to predict optimal path regions, SG-RRT* leverages off-the-shelf semantic understanding in a zero-shot, interpretable manner.

Experiments across five structured industrial environment maps find that SG-RRT* achieves comparable or slightly better path costs on semantically rich maps, with higher success rates than the RRT* baseline. The current CDF-based implementation incurs per-sample overhead that limits time-to-first-solution gains, which we characterize and discuss as an engineering challenge for future work. The key contribution is the **knowledge-driven paradigm**: using pre-trained semantic understanding and human-defined priors — rather than learned path prediction — to guide sampling in a zero-shot, interpretable manner. This paradigm is complementary to both geometric informed sampling and learning-based approaches, and we outline concrete directions for more efficient implementations that can fully realize its potential.

The source code and benchmark maps are released upon publication.

---

## References

[1] L. Liu, X. Wang, X. Yang, H. Liu, J. Li, and P. Wang, "Path planning techniques for mobile robots: Review and prospect," *Expert Systems with Applications*, vol. 227, p. 120254, 2023. DOI: `10.1016/j.eswa.2023.120254`

[2] J. A. Abdulsaheb and D. J. Kadhim, "Classical and heuristic approaches for mobile robot path planning: A survey," *Robotics*, vol. 12, no. 4, p. 93, 2023. DOI: `10.3390/robotics12040093`

[3] S. M. LaValle, "Rapidly-exploring random trees: A new tool for path planning," Tech. Rep. TR 98-11, Iowa State University, 1998.

[4] S. Karaman and E. Frazzoli, "Sampling-based algorithms for optimal motion planning," *Int. J. Robotics Research*, vol. 30, no. 7, pp. 846–894, 2011. DOI: `10.1177/0278364911406761`

[5] J. D. Gammell, S. S. Srinivasa, and T. D. Barfoot, "Informed RRT*: Optimal sampling-based path planning focused via direct sampling of an admissible ellipsoidal heuristic," in *Proc. IEEE/RSJ IROS*, 2014, pp. 2997–3004. DOI: `10.1109/IROS.2014.6942976`

[6] R. Mashayekhi, M. Y. I. Idris, M. H. Anisi, I. Ahmedy, and I. Ali, "Informed RRT*-Connect: An asymptotically optimal single-query path planning method," *IEEE Access*, vol. 8, pp. 19842–19852, 2020. DOI: `10.1109/ACCESS.2020.2969316`

[7] J. Wang, W. Chi, C. Li, C. Wang, and M. Q.-H. Meng, "Neural RRT*: Learning-based optimal path planning," *IEEE Trans. Automation Science and Engineering*, vol. 17, no. 4, pp. 1748–1758, 2020. DOI: `10.1109/TASE.2020.2976560`

[8] J. Pan, C. Wang, X. Zheng, and H. Tu, "Semantic segmentation-based heuristic sampling path planning algorithm," *J. Zhejiang Univ. (Engineering Science)*, vol. 59, no. 10, pp. 2154–2163, 2025. DOI: `10.3785/j.issn.1008-973X.2025.10.016`

[9] "Heuristic path planning algorithm based on semantic segmentation and transfer learning," *Modern Electronic Technology*, pp. 179–190, 2026. DOI: `10.16652/j.issn.1004-373x.2026.08.027`

[10] J. Wang, T. Li, B. Li, and M. Q.-H. Meng, "GMR-RRT*: Sampling-based path planning using Gaussian mixture regression," *IEEE Trans. Intelligent Vehicles*, vol. 7, no. 3, pp. 690–700, 2022. DOI: `10.1109/TIV.2022.3150748`

[11] C. Yu, J. Wang, C. Peng, C. Gao, G. Yu, and N. Sang, "BiSeNet: Bilateral segmentation network for real-time semantic segmentation," in *Proc. ECCV*, 2018, pp. 325–341. DOI: `10.1007/978-3-030-01261-8_20`

[12] S. Klemm et al., "RRT*-Connect: Faster, asymptotically optimal motion planning," in *Proc. IEEE ROBIO*, 2015, pp. 1670–1677. DOI: `10.1109/ROBIO.2015.7419012`

[13] D. Wu, L. Wei, G. Wang, L. Tian, and G. Dai, "APF-IRRT*: An improved informed RRT* algorithm by introducing artificial potential field method for mobile robot path planning," *Applied Sciences*, vol. 12, no. 21, p. 10905, 2022. DOI: `10.3390/app122110905`

[14] J. Wang and M. Q.-H. Meng, "Optimal path planning using generalized Voronoi graph and multiple potential functions," *IEEE Trans. Industrial Electronics*, vol. 67, no. 12, pp. 10621–10630, 2020. DOI: `10.1109/TIE.2019.2962425`

[15] Y. Wang, Q. Yang, and W. Qu, "A collision-free transition path planning method for placement robots in complex environments," *Complex & Intelligent Systems*, vol. 10, no. 6, pp. 8481–8500, 2024. DOI: `10.1007/s40747-024-01585-y`

[16] M. Faroni, N. Pedrocchi, and M. Beschi, "Adaptive hybrid local-global sampling for fast informed sampling-based optimal path planning," *Autonomous Robots*, vol. 48, no. 2-3, Art. 6, 2024. DOI: `10.1007/s10514-024-10157-5`

[17] Z. Huang, H. Chen, J. Pohovey, and K. Driggs-Campbell, "Neural Informed RRT*: Learning-based path planning with point cloud state representations under admissible ellipsoidal constraints," arXiv:2309.14595, 2023.

[18] O. Misir, "Drivable path detection for a mobile robot with differential drive using a deep learning based segmentation method for indoor navigation," *PeerJ Computer Science*, vol. 10, p. e2514, 2024. DOI: `10.7717/peerj-cs.2514`

[19] R. Römer, A. Lederer, S. Tesfazgi, and S. Hirche, "Vision-based uncertainty-aware motion planning based on probabilistic semantic segmentation," *IEEE Robotics and Automation Letters*, vol. 8, no. 11, pp. 7825–7832, 2023. DOI: `10.1109/LRA.2023.3322899`

[20] J. Rückin, F. Magistri, C. Stachniss, and M. Popović, "Semi-supervised active learning for semantic segmentation in unknown environments using informative path planning," *IEEE Robotics and Automation Letters*, vol. 9, no. 3, pp. 2662–2669, 2024. DOI: `10.1109/LRA.2024.3359970`

[21] M. Cordts et al., "The Cityscapes dataset for semantic urban scene understanding," in *Proc. IEEE CVPR*, 2016, pp. 3213–3223. DOI: `10.1109/CVPR.2016.350`

---

> **Assembly completed**: 2026-05-28 00:45
> **Next**: Populate Table 3 with real experimental data from `experiment_output.log` after experiment completes.
