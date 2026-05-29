# Anticipated Reviewer Questions & Preemptive Responses

> Use this to strengthen the paper BEFORE submission.
> Each question should be addressed somewhere in the manuscript.

---

## Q1: "SG-RRT* is slower than RRT*-Connect. Why should I care?"
**Severity**: HIGH | **Where to address**: Introduction (motivation) + Discussion

**Response**: RRT*-Connect and other bidirectional variants dominate in T_first, but this is orthogonal
to the contribution. SG-RRT* is about the *sampling distribution*, not the tree growth strategy.
It can be combined with bidirectional search (future work). The fair comparison is against
unidirectional RRT* and Informed-RRT*, where semantic guidance shows benefit on complex maps.

---

## Q2: "OPAPN-RRT* [8] already uses semantic segmentation to guide RRT. What's new?"
**Severity**: CRITICAL | **Where to address**: Related Work §B (detailed comparison) + Introduction (paradigm distinction)

**Response**: OPAPN learns to predict *where paths go* from training data. SG-RRT* uses pre-trained
segmentation to understand *what each region is*. The former needs labeled path demonstrations;
the latter works zero-shot. This is a paradigm-level difference (learning-driven vs knowledge-driven).
See Critical_Comparison.md for the full analysis.

---

## Q3: "The experiments are simulation-only. Where's the real robot?"
**Severity**: MEDIUM | **Where to address**: Discussion (Limitations)

**Response**: This is a methods paper introducing a new algorithm. Simulation validation is standard
for initial evaluation of path planning algorithms (cf. Neural RRT* [7], OPAPN [8], GMR-RRT* [10]
all use simulation). Real-robot validation is planned as future work. The simulation maps are
designed to be representative of real industrial environments.

---

## Q4: "What happens when the semantic segmentation is wrong?"
**Severity**: MEDIUM | **Where to address**: Methodology §B.3 (uncertainty handling) + Experiments §D (sensitivity) + Discussion (failure modes)

**Response**: We have two mechanisms: (1) confidence thresholding (τ=0.6) conservatively assigns
low-confidence pixels to Equipment zone, and (2) uniform mixing ratio λ=0.2 ensures exploration
continues regardless. Our failure mode analysis shows that even with degraded segmentation,
λ ensures a solution is found, though T_first may degrade to near-baseline. We recommend
monitoring segmentation confidence and adaptively adjusting λ.

---

## Q5: "Why four semantic classes? Why these specific weights?"
**Severity**: LOW | **Where to address**: Methodology §B.1 (class definitions) + Experiments §D (sensitivity)

**Response**: The four classes capture the primary functional zones in industrial workspaces.
Additional classes can be added for specific deployments. The weights (α,β,γ,ε)=(10,5,2,0.1) are
domain-informed defaults. Section 4.D shows performance is relatively insensitive to ±50% variation
in these values. Users can tune them for their specific environment.

---

## Q6: "You didn't compare against learning-based methods directly."
**Severity**: MEDIUM | **Where to address**: Discussion §A (Limitations)

**Response**: Acknowledged. A fair comparison would require re-implementing and re-training
Neural RRT* [7], OPAPN [8], and RU-RRT* [9] on our industrial maps, which is beyond scope.
Our contribution is the knowledge-driven paradigm, not a claim of absolute performance superiority.
We provide Table 1 for qualitative comparison across key dimensions.

---

## Q7: "How does this generalize to 3D or high-DOF planning?"
**Severity**: LOW | **Where to address**: Discussion §C (Future Work)

**Response**: The current work is 2D. Extension to higher dimensions requires projecting semantic
information from images to configuration space, which is non-trivial for manipulators. This is
discussed as future work. The core insight (semantic priors guide sampling) is dimension-agnostic.

---

## Q8: "The sample efficiency gain seems modest on simple maps."
**Severity**: LOW | **Where to address**: Experiments §B (Key Observations) + Discussion

**Response**: Correct, and this is expected. On simple maps where most of the free space is one
semantic class, the distribution is nearly uniform, and the KDE overhead dominates. The semantic
guidance is most valuable on complex, semantically rich environments (Maps 3-5). This heterogeneity
of benefit is an honest finding, not a weakness.

---

## Q9: "Is the KDE necessary? What about simpler approaches?"
**Severity**: LOW | **Where to address**: Methodology §C.2 (KDE justification) + Experiments §C (ablation)

**Response**: The ablation study (Table 4, Variant C vs D) shows that KDE smoothing contributes
~11% improvement in sampling efficiency over piecewise-constant class weights. The smooth transition
at class boundaries is the mechanism. Simpler approaches work but are less effective.

---

## Q10: "Why BiSeNet specifically? What about newer models?"
**Severity**: LOW | **Where to address**: Methodology §B.2

**Response**: BiSeNet is representative of lightweight real-time segmentation architectures.
Any model with similar speed-accuracy trade-off can substitute. The framework is model-agnostic.
We use BiSeNet because it has a well-known architecture, established benchmarks, and open-source
implementations — facilitating reproducibility.
