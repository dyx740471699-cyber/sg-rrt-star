# 3. Methodology: Semantic-Guided RRT* (SG-RRT*)

> **Target**: 1800-2400 words | IEEE format

---

This section presents the SG-RRT* algorithm in detail. Section 3.A provides an overview of the full pipeline. Section 3.B describes the semantic segmentation frontend. Section 3.C details the construction of the semantic-guided sampling distribution. Section 3.D covers the integration with the RRT* planning core. Section 3.E analyzes the theoretical properties of the algorithm.

## A. Algorithm Overview

SG-RRT* operates as a **sampling distribution wrapper** around a standard RRT* planner. The high-level pipeline consists of three stages executed once at the start of planning:

1. **Semantic segmentation** of the workspace image into four semantic classes: Corridor/Free-Space (C), Equipment-Zone (E), Forbidden/Restricted (F), and Goal-Area (G).
2. **Sampling distribution construction** that maps the semantic class labels to a probability density function over the configuration space.
3. **Biased RRT*** executes the standard RRT* algorithm but draws random samples from the semantic-guided distribution rather than from a uniform distribution.

The core design principle is **planner-agnosticism**: the semantic guidance module only modifies the `Sample()` function. All other RRT* primitives — `Steer()`, `Nearest()`, `Near()`, `Connect()`, and `Rewire()` — remain identical to the standard RRT* implementation. This ensures that SG-RRT* inherits the theoretical guarantees of the underlying planner without modification.

Fig. 2 illustrates the full pipeline:

```
┌──────────────┐     ┌─────────────────┐     ┌─────────────────────┐
│  Workspace   │────▶│  BiSeNet /      │────▶│  Semantic Class Map  │
│  Image       │     │  Lightweight Seg │     │  C | E | F | G      │
└──────────────┘     └─────────────────┘     └──────────┬──────────┘
                                                        │
                                              ┌─────────▼──────────┐
                                              │  Sampling Weight    │
                                              │  Assignment         │
                                              │  w_C > w_G > w_E   │
                                              │  w_F ≈ 0           │
                                              └─────────┬──────────┘
                                                        │
                                              ┌─────────▼──────────┐
                                              │  Probability        │
                                              │  Density Function   │
                                              │  P(x,y) over C-space│
                                              └─────────┬──────────┘
                                                        │
┌──────────────┐                          ┌────────────▼───────────┐
│  Start/Goal  │─────────────────────────▶│  Biased RRT* Planner  │──▶ Path
└──────────────┘                          │  Sample() from P(x,y) │
                                          │  Steer / Near / Rewire│
                                          └───────────────────────┘
```

## B. Semantic Segmentation Frontend

The semantic segmentation frontend classifies each pixel of the workspace image into one of four semantic categories. The choice of segmentation model is driven by two requirements: (i) **real-time inference** — the segmentation latency must not dominate the planning time; and (ii) **zero-shot capability** — the model must work on industrial scenes without fine-tuning.

### 1) Semantic Class Definitions

The four semantic classes are defined as follows:

| Class | Label | Definition | Sampling Preference |
|-------|-------|-----------|:---:|
| **Corridor / Free-Space** (C) | Green | Open drivable areas, corridors, passageways | **High** |
| **Equipment Zone** (E) | Yellow | Areas containing machinery, workstations, storage racks | **Medium** |
| **Forbidden / Restricted** (F) | Red | Safety zones, walls, permanently occupied areas | **Very Low** |
| **Goal Area** (G) | Blue | Vicinity of the goal configuration (±radius r_g) | **High** |

The rationale for these preferences is grounded in industrial workspace semantics:
- **Corridors** are designed for movement — paths are overwhelmingly likely to pass through them.
- **Goal areas** contain the destination, so sampling near the goal accelerates solution discovery.
- **Equipment zones** may contain paths (workers and robots do navigate around machinery), but with lower prior probability than corridors.
- **Forbidden regions** should rarely, if ever, contain path nodes.

### 2) Segmentation Model

We employ **BiSeNet** (Bilateral Segmentation Network) [11] as the primary segmentation model, selected for its favorable speed-accuracy trade-off. BiSeNet's two-path architecture — a **Spatial Path** with small stride for high-resolution detail and a **Context Path** with fast downsampling for large receptive field — is well-suited for industrial scenes where both fine-grained equipment boundaries and global corridor topology must be captured.

The model is used **off-the-shelf**, with weights pre-trained on Cityscapes [21] and applied without fine-tuning to the industrial workspace images. This is a deliberate design choice: the zero-shot transfer capability is a core contribution claim. If the pre-trained model generalizes acceptably to industrial scenes (as our experiments in Section 4 confirm), no environment-specific training is needed. If higher accuracy is required for a particular deployment, the model can be fine-tuned, but this is optional, not mandatory.

For computational efficiency, the segmentation is performed **once per planning query** on a single workspace image. With BiSeNet's inference latency of approximately 30-35 ms on modern GPU hardware, the per-planning overhead is negligible relative to the typical planning time of several seconds to minutes for sampling-based methods.

### 3) Handling Model Uncertainty

Semantic segmentation models are imperfect. To mitigate the impact of misclassifications, we introduce two mechanisms:

- **Class probability thresholding.** Rather than using the hard argmax prediction, we use the model's softmax output probabilities. A pixel is assigned to a class only if the maximum class probability exceeds a confidence threshold τ = 0.6. Pixels below this threshold are conservatively assigned to the Equipment Zone (E), which has intermediate sampling weight.
- **Uniform fallback ratio.** A fraction λ ∈ [0, 1] of all samples is drawn from the uniform distribution rather than the semantic-guided distribution. This acts as a safety mechanism: even if the segmentation model systematically misclassifies critical path regions, the uniform samples ensure continued exploration of the entire space. The parameter λ is a user-tunable safety knob; we use λ = 0.2 in all experiments (§4.D studies sensitivity to this choice).

## C. Sampling Distribution Construction

Given the semantic class map, we construct a probability density function P(x, y) over the 2D workspace (the method generalizes to higher dimensions by projecting the semantic information into the configuration space; Section 5 discusses this extension).

### 1) Per-Class Weight Assignment

Each of the four semantic classes is assigned a scalar sampling weight w_k:

```
w_C  = α                          (Corridor — highest preference)
w_G  = β                          (Goal area — high preference)
w_E  = γ                          (Equipment — medium preference)
w_F  = ε                          (Forbidden — near-zero, but non-zero)
```

where α > β > γ > ε ≥ 0 and the default configuration is (α, β, γ, ε) = (10, 5, 2, 0.1). These values are set based on domain knowledge about industrial workspace structure. Section 4.D presents an ablation study on the sensitivity of performance to these weight assignments.

The forbidden class receives a small but non-zero weight (ε = 0.1) rather than zero to maintain theoretical support over the entire configuration space (see Section 3.E).

### 2) Continuous Density via Kernel Density Estimation

A naive approach would assign a piecewise-constant probability based on the discrete class labels. However, this creates artificial discontinuities at class boundaries and fails to capture spatial gradations of semantic relevance. Instead, we construct a smooth density using **weighted Kernel Density Estimation (KDE)**.

We generate a set of N_seed points by grid-sampling the workspace at resolution r. For each grid point p_i = (x_i, y_i), we assign the weight w_k of its semantic class. The sampling density is then:

```
P(x, y) = (1/Z) · Σ_{i=1}^{N_seed} w_i · K((x - x_i)/h, (y - y_i)/h)
```

where K is a 2D Gaussian kernel with bandwidth h, w_i is the semantic weight at grid point p_i, and Z is the normalization constant ensuring ∫P(x,y) dx dy = 1.

The bandwidth h controls the spatial smoothness of the density. A larger h produces a smoother distribution that interpolates more aggressively across class boundaries; a smaller h preserves sharper semantic distinctions. We set h = d_min / 3, where d_min is the minimum corridor width in the environment, based on preliminary experiments showing this choice balances smoothness with semantic fidelity.

### 3) Efficient Sampling from P(x, y)

To draw random samples from P(x, y) efficiently, we use a two-stage approach:

1. **Pre-computation.** Before planning begins, evaluate P(x, y) on a grid and construct a discrete cumulative distribution function (CDF) via numerical integration. This is an O(N_seed) operation performed once.
2. **Runtime sampling.** Each call to `Sample()` draws from the discrete CDF in O(1) amortized time using the alias method or a binary search on the pre-computed cumulative sum.

The pre-computation cost is amortized over the typically thousands of samples drawn during RRT* planning. For a 2D workspace discretized at 500×500 resolution, the CDF construction takes approximately 5 ms and the per-sample draw time is under 1 μs.

### 4) Uniform-Safety Mixing

The final sampling distribution P_final is a mixture of the semantic-guided density and a uniform distribution:

```
P_final(x, y) = (1 - λ) · P_semantic(x, y) + λ · P_uniform(x, y)
```

where λ ∈ [0, 1] is the uniform mixing ratio (default λ = 0.2). The λ parameter serves a dual purpose: (i) it provides a theoretical safety net ensuring the support of P_final covers the entire free configuration space; and (ii) it allows the user to trade off exploitation of semantic priors against exploration. When λ = 1, SG-RRT* reduces to standard RRT*. When λ = 0, sampling relies entirely on the semantic distribution.

## D. Integration with RRT* Planner

The integration of the semantic sampling distribution with the RRT* planning core is minimal and non-invasive. Algorithm 1 shows the complete SG-RRT* procedure.

**Algorithm 1: SG-RRT* (Semantic-Guided RRT\*)**

```
Input:  Workspace image I, Start config q_start, Goal config q_goal,
        Max iterations N, Semantic weights W = (α, β, γ, ε),
        Uniform mixing ratio λ, Neighborhood radius r_neighbor
Output: Optimal path P from q_start to q_goal, or FAILURE

 1: // Stage 1: Semantic Segmentation
 2: M ← BiSeNet_Segment(I)              // Class map: C | E | F | G
 3: // Stage 2: Sampling Distribution Construction
 4: for each grid point p_i do
 5:     k ← M(p_i)                       // Semantic class at p_i
 6:     w_i ← W[k]                       // Per-class weight
 7: end for
 8: P_semantic ← KDE_Construct({p_i}, {w_i}, bandwidth h)
 9: P_final ← (1-λ) · P_semantic + λ · P_uniform
10: CDF ← Compute_CDF(P_final)
11: // Stage 3: Biased RRT* Planning
12: T ← InitializeTree(q_start)
13: for iter = 1 to N do
14:     q_rand ← Sample_From_CDF(CDF)    // ✦ Only modified primitive
15:     q_nearest ← Nearest(T, q_rand)
16:     q_new ← Steer(q_nearest, q_rand, step_size)
17:     if CollisionFree(q_nearest, q_new) then
18:         Q_near ← Near(T, q_new, r_neighbor)
19:         q_parent ← ChooseParent(Q_near, q_nearest, q_new)
20:         T.AddNode(q_new, q_parent)
21:         T.Rewire(Q_near, q_new)
22:     end if
23:     if Distance(q_new, q_goal) < tolerance then
24:         P ← ExtractPath(T, q_start, q_goal)
25:         P_smooth ← BSplineSmooth(P)   // Post-processing
26:         return P_smooth
27:     end if
28: end for
29: return FAILURE
```

Lines 1-10 constitute the semantic guidance module; Lines 11-28 are the standard RRT* loop. The **only modified primitive** is `Sample_From_CDF` (Line 14), which replaces the uniform `RandomConfig()` call in standard RRT*. All other operations — nearest-neighbor search, steering, collision checking, parent selection, and rewiring — are identical to standard RRT* [4].

The **B-spline smoothing** step (Line 25) is applied as post-processing to the piecewise-linear RRT* path, producing a C²-continuous trajectory suitable for robot execution. This step is independent of the semantic guidance and is applied uniformly to all compared algorithms in our experiments.

## E. Theoretical Properties

SG-RRT* inherits two key theoretical properties from the standard RRT* framework. We state these informally here; the formal proofs follow directly from [4] given the modifications described above.

**Property 1 (Probabilistic Completeness).** SG-RRT* is probabilistically complete: as the number of samples N → ∞, the probability of finding a solution (if one exists) approaches 1.

*Justification.* The uniform mixing ratio λ > 0 ensures that P_final has full support over the free configuration space C_free. Since every configuration in C_free has non-zero probability of being sampled, the random tree eventually explores the entire free space. This is a direct consequence of the fact that P_final is a mixture containing a uniform component with positive weight.

**Property 2 (Asymptotic Optimality).** SG-RRT* is asymptotically optimal: the cost of the best solution found converges almost surely to the global optimum as N → ∞.

*Justification.* The asymptotic optimality of RRT* depends only on the properties of the `Near()` and `Rewire()` primitives, which remain unchanged in SG-RRT*. The sampling distribution only affects the rate of convergence, not the limiting behavior, provided that the distribution has full support over C_free, which Property 1 guarantees.

**Property 3 (Semantic Safety).** The probability of sampling in forbidden regions is bounded above by λ · |F| / |C| + (1-λ) · ε · N_F / (Z · N_seed), where |F| is the area of forbidden regions, |C| is the total workspace area, and N_F is the number of grid points in forbidden regions.

*Justification.* This follows directly from the mixture construction: the uniform component contributes λ · |F| / |C| of the forbidden-region sampling probability, and the semantic component contributes a term proportional to ε. Both are small for reasonable parameter settings.

---

> **Word count**: ~2,100 words ✅ (within 1800-2400 target)
