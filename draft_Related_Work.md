# 2. Related Work

> **Target**: 1200-1600 words | IEEE format

---

This section reviews three bodies of literature that form the foundation for SG-RRT*: (A) sampling-based optimal path planning and informed sampling variants, (B) non-uniform and learning-based sampling strategies, and (C) the intersection of semantic scene understanding with robot motion planning.

## A. Sampling-Based Optimal Path Planning

Sampling-based planners construct a graph or tree by randomly sampling configurations and connecting them with collision-free edges. The **Rapidly-exploring Random Tree** (RRT) [3] achieves probabilistic completeness — it will find a solution if one exists, given enough samples — but makes no guarantee about solution quality. **RRT\*** [4] fundamentally advanced the field by proving that with an additional rewiring step, the algorithm is also **asymptotically optimal**: the solution cost converges almost surely to the global optimum as the number of samples goes to infinity. This guarantee, however, comes at the cost of requiring uniform sampling over the entire configuration space, which leads to slow convergence in practice.

The **informed sampling** paradigm emerged to address this efficiency gap. **Informed-RRT\*** [5] observes that once an initial solution is found, the subset of the state space that could possibly improve the current solution is contained within an ellipsoid defined by the start, goal, and current solution cost. By restricting subsequent sampling to this ellipsoid, Informed-RRT\* dramatically reduces the sampling volume while preserving asymptotic optimality. **RRT\*-Connect** [12] combines bidirectional tree growth with asymptotic optimality, finding initial solutions faster than unidirectional RRT\* through concurrent exploration from both start and goal. **Informed RRT\*-Connect** [6] merges both ideas — bidirectional growth within the admissible ellipsoid — achieving state-of-the-art performance among geometrically-guided sampling-based planners.

Despite their practical effectiveness, all geometrically-guided methods share a critical limitation: the sampling heuristic is purely **cost-based** and ignores the **semantic content** of the workspace. An ellipsoidal constraint treats every configuration within it equally, regardless of whether it lies in a wide corridor, a narrow passage, or near sensitive equipment. In structured industrial environments where workspace regions have distinct functional roles, this semantic agnosticism leaves substantial room for improvement.

## B. Non-Uniform and Learning-Based Sampling

Beyond geometric constraints, several approaches employ **non-uniform sampling distributions** to allocate samples where they are most valuable.

**Potential-field methods** bias sampling toward regions of low artificial potential. **APF-IRRT\*** [13] augments the Informed-RRT\* ellipsoid with artificial potential field gradients, attracting samples toward the goal while repelling them from obstacles. **MPF-RRT\*** [14] constructs multiple potential functions from a generalized Voronoi graph of the free space, producing a non-uniform distribution that concentrates samples near the medial axis where the optimal path is most likely to reside.

**Adaptive sampling strategies** adjust the sampling policy online based on real-time feedback from the planner. **LKA-Informed RRT\*** [15] introduces an Adaptive Sampling Control rate that switches between informed global sampling and local exploration, using failure nodes — configurations rejected by collision checking — to estimate obstacle distributions and steer subsequent samples toward critical narrow passages. The **Adaptive Hybrid Local-Global Sampling** framework [16] employs an online reward mechanism to balance exploration and exploitation, dynamically allocating samples between the global admissible ellipsoid and local neighborhoods of the current best solution.

**Learning-based methods** represent the most direct competitors to our approach. **Neural RRT\*** (NRRT\*) [7] trains a convolutional neural network on A\*-generated optimal paths to predict a probability distribution over the workspace; this distribution then serves as the non-uniform sampling distribution for RRT\*. The approach achieved substantial speedups but requires training data in the form of solved planning problems for each environment class. **GMR-RRT\*** [10] learns a Gaussian Mixture Model from human demonstrations of robot navigation, capturing trajectory preferences in a probability density function that guides RRT\* sampling. **NIRRT\*** [17] uses PointNet++ to process point cloud representations of the free space, classifying "guidance states" near the optimal path within the informed ellipsoid.

The closest prior works to SG-RRT\* are **OPAPN-RRT\*** [8] and **RU-RRT\*** [9], which both use semantic segmentation architectures to generate sampling distributions. OPAPN-RRT\* trains a lightweight MobileNetV2-based network (OPAPN) with global feature extraction and hybrid attention modules to predict binary optimal path regions from 2D map images. RRT dual-tree sampling is then biased toward the predicted regions with a probability threshold θ=0.7. The method achieves an 81% reduction in convergence time relative to baseline RRT. RU-RRT\* extends this idea with an improved network (RUNet) and a cross-dimensional transfer learning strategy that adapts 2D path prediction models for 3D planning tasks.

All learning-based methods, including OPAPN-RRT\* and RU-RRT\*, share a fundamental architectural choice: they **train a model to predict where paths should go** based on observed optimal paths or demonstrations. This design entails three inherent limitations: (i) the need for task-specific training data, which may be expensive or unavailable for novel industrial environments; (ii) opacity of the learned sampling preferences, which cannot be inspected or adjusted by a human operator; and (iii) potential distribution shift when the deployment environment differs from the training distribution. SG-RRT\* addresses all three by replacing learned path prediction with **pre-trained semantic understanding and human-defined priors**.

## C. Semantic Scene Understanding for Robot Navigation

The use of semantic information to guide robot behavior has been extensively explored in the navigation literature, though primarily for **local planning** and **traversability estimation** rather than global sampling-based planning.

For **local path planning**, several works integrate semantic segmentation into the planning cost. **Misir (2024)** [18] uses DeepLabv3+ with a ResNet50 backbone to segment drivable areas, then applies a perspective transformation to construct a grid-based RRT\* planner over the segmented free space. While this demonstrates the viability of a segmentation-to-planning pipeline, the approach uses grid decomposition rather than sampling distribution construction, and the segmentation result directly determines traversability rather than guiding a probabilistic sampler.

**Probabilistic semantic segmentation** has been applied to handle perception uncertainty in planning. **Romer et al. (2023)** [19] use deep ensembles of semantic segmentation networks to produce calibrated probabilistic occupancy maps, which are incorporated into a scenario-based chance-constrained RRT\* planner. The uncertainty-aware formulation is a key advance, but the focus is on safety under perceptual noise rather than sampling efficiency.

**Lightweight real-time segmentation** is critical for our application, where the segmentation inference must not dominate the planning time. **BiSeNet** [11] introduced the bilateral segmentation architecture with a spatial path (preserving high-resolution details) and a context path (providing large receptive field), achieving 68.4% mIoU on Cityscapes at 105 FPS. Subsequent work has further improved the speed-accuracy trade-off, but BiSeNet remains a representative and well-understood baseline for real-time semantic segmentation.

Notably, **Rückin et al. (2024)** [20] propose using informative path planning to guide data collection for semi-supervised semantic segmentation learning — the inverse of our pipeline, where semantic segmentation guides the path planner rather than vice versa.

## D. Positioning of SG-RRT*

Table 1 summarizes the positioning of SG-RRT* relative to existing approaches along four dimensions: whether the sampling distribution derives from scene semantics, whether training data is required, whether the method transfers zero-shot to new environments, and whether the sampling weights are explicitly interpretable.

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

> **Word count**: ~1,350 words ✅
