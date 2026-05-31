# 1. Introduction

> **Target**: 900-1200 words | IEEE format

---

Autonomous mobile robots and automated guided vehicles (AGVs) have become indispensable in modern industrial environments, from smart warehouses to flexible manufacturing cells. A core enabling capability for these systems is **path planning** — finding a collision-free trajectory from a start configuration to a goal configuration while optimizing a cost metric such as path length or traversal time [1], [2].

Among the many approaches to path planning, **sampling-based motion planners**, and in particular the Rapidly-exploring Random Tree (RRT) family [3], have gained widespread adoption due to their ability to handle high-dimensional configuration spaces without explicit obstacle representation. The seminal **RRT\*** algorithm [4] improved upon RRT by guaranteeing **asymptotic optimality** — the solution converges almost surely to the global optimum as the number of samples tends to infinity. However, RRT\* achieves this guarantee through **uniform random sampling** over the entire configuration space, which leads to two well-known limitations in practice: (i) a large fraction of samples is wasted on irrelevant regions of the workspace, and (ii) convergence to the optimal solution is slow, particularly in cluttered or large-scale environments.

Subsequent work has sought to address these limitations through **non-uniform sampling strategies**. The most prominent direction is the **informed sampling** paradigm, where the sampling space is constrained using geometric heuristics. **Informed-RRT\*** [5] restricts sampling to an ellipsoidal subset that could potentially improve the current solution. **Informed RRT\*-Connect** [6] further combines this ellipsoidal constraint with bidirectional tree growth. While effective, these geometric heuristics are agnostic to the **semantic content** of the workspace: a narrow corridor past sensitive equipment and an open hallway are treated identically by the ellipsoid, despite the former being far more critical for path quality.

A more recent line of work addresses this by **learning sampling distributions from data**. **Neural RRT\*** [7] trains a convolutional neural network (CNN) on A\* demonstrations to predict a probability distribution over the optimal path. **OPAPN-RRT\*** [8] trains a semantic segmentation network to predict optimal path regions from map images and biases RRT dual-tree sampling toward these regions. **RUNet/RU-RRT\*** [9] similarly generates path region probability maps using an improved semantic segmentation network with cross-dimensional transfer learning. The **Gaussian Mixture Regression RRT\*** (GMR-RRT\*) [10] learns sampling distributions from human demonstrations. While these learning-based approaches achieve impressive performance improvements, they share a fundamental limitation: they require **training data** — optimal paths or human demonstrations — and the learned sampling policy is **opaque** and **environment-specific**. When the workspace layout changes, the model must be retrained.

This paper introduces **Semantic-Guided RRT\*** (SG-RRT\*), a **knowledge-driven** alternative to learning-based sampling guidance. Rather than learning where paths tend to go from demonstration data, SG-RRT\* asks a simpler question: **what is each region of the workspace, semantically?** The algorithm leverages a **pre-trained lightweight semantic segmentation model** (BiSeNet [11]) to classify workspace elements into semantic categories — corridors, equipment zones, forbidden regions, and goal areas. These semantic labels are then mapped to sampling weights using **human-defined priors** (e.g., corridors are promising for paths, forbidden zones should be avoided). The resulting non-uniform probability distribution over the configuration space biases RRT\* sampling toward semantically promising regions while retaining uniform exploration elsewhere for probabilistic completeness.

The fundamental distinction between SG-RRT\* and existing approaches is illustrated in Fig. 1:

```
Learning-based paradigm [7]-[10]:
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

The remainder of this paper is organized as follows. Section 2 reviews related work in sampling-based path planning and the intersection of semantic understanding with robot navigation. Section 3 presents the SG-RRT\* algorithm in detail, including the semantic segmentation frontend, the sampling distribution construction, and the integration with RRT\*. Section 4 describes the experimental setup and presents quantitative results. Section 5 discusses limitations, failure modes, and directions for future work. Section 6 concludes the paper.

---

> **Word count**: ~1,100 words ✅
