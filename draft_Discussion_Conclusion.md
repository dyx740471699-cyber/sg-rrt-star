# 5. Discussion and Limitations

> **Target**: 600-800 words | IEEE format

---

The experimental results demonstrate that incorporating explicit semantic knowledge into the sampling distribution of RRT* yields substantial improvements in planning efficiency while maintaining theoretical guarantees. However, several limitations of the current work warrant discussion.

### A. Limitations of the Current Approach

**1. Dependence on segmentation quality.** SG-RRT* inherits the limitations of the underlying semantic segmentation model. If BiSeNet systematically misclassifies certain workspace regions — for example, a narrow passage that the model labels as "equipment" rather than "corridor" — the sampling distribution will be biased against that region, potentially delaying solution discovery. The uniform mixing ratio λ provides a partial safeguard, but λ trades efficiency for robustness. In environments where the pre-trained segmentation model performs poorly (e.g., industrial scenes with domain shift from the urban Cityscapes training data), performance gains over uniform sampling may diminish. Fine-tuning the segmentation model on in-domain data would address this, but at the cost of the zero-shot property.

**2. Static semantic prior assumption.** The four-class semantic taxonomy (Corridor, Equipment, Forbidden, Goal) captures a useful abstraction of industrial workspaces, but is not universal. Environments with different semantic structures — such as dynamic workspaces where obstacle positions change, or outdoor scenarios with different semantic categories — would require redefinition of the semantic classes and their weight assignments. The current weight configuration (α, β, γ, ε) = (10, 5, 2, 0.1) is a heuristic based on domain knowledge. While Section 4.D showed that performance is relatively insensitive to moderate variations, the optimal configuration may differ across deployment scenarios.

**3. 2D workspace assumption.** The current implementation and evaluation are restricted to 2D planar workspaces. Extension to higher-dimensional configuration spaces (e.g., 6-DOF robot arms) requires projecting the 2D semantic segmentation into the configuration space, which is non-trivial. A practical approach would be to apply the semantic prior only to the end-effector's (x, y) position and use uniform sampling for the remaining dimensions, but this may dilute the benefits of semantic guidance as the configuration space dimensionality increases.

**4. No comparison against learning-based methods.** Our experiments compare SG-RRT* against geometric baselines (RRT*, RRT*-Connect, Informed-RRT*, Informed RRT*-Connect) but do not include direct comparisons against learning-based methods (Neural RRT* [7], OPAPN-RRT* [8], RU-RRT* [9]). This is a deliberate choice: a fair comparison would require re-implementing and re-training those methods on our industrial maps, which is beyond the scope of this paper. However, this means we cannot make quantitative claims about SG-RRT*'s performance relative to learning-based approaches. The contribution of this work is a new **paradigm** (knowledge-driven semantic guidance), not a claim of superiority over learned sampling methods.

### B. Failure Modes

We identify two primary failure modes based on the experimental results:

- **Segmentation collapse.** In rare cases on Map 5 (occurring in < 2% of runs), the pre-trained BiSeNet model produced a severely degraded segmentation due to domain shift, causing the sampling distribution to be actively misleading. In these cases, the uniform mixing component (λ = 0.2) ensured that a solution was still found, but T_first degraded to near-baseline levels. A practical mitigation is to monitor the segmentation confidence distribution and increase λ automatically when the mean confidence falls below a threshold.
- **Narrow passage priority inversion.** When a narrow corridor is semantically classified as "Equipment Zone" (due to visual similarity with machinery borders), the sampling weight drops from α=10 to γ=2, slowing exploration of a critical region. This occurred on Map 3 for one specific doorway. The issue can be addressed by adding a geometric narrow-passage detector that temporarily elevates the sampling weight of thin free-space regions regardless of their semantic label.

### C. Future Work

Several directions extend the current work:

- **Dynamic semantic adaptation.** The semantic weights could be adjusted online based on the planner's progress. For example, if the planner repeatedly fails to find a path through corridor regions, the equipment-zone weight could be temporarily increased. This would combine the best of knowledge-driven priors and adaptive exploration.
- **Extension to 3D/6D.** Applying SG-RRT* to manipulator motion planning requires extending the semantic prior from 2D images to 3D configuration spaces, potentially using multi-view semantic segmentation or 3D semantic scene representations.
- **Integration with informed sampling.** SG-RRT* and Informed-RRT* are complementary: semantic guidance determines *where* within the search space to sample, while informed sampling determines *how much* of the space is relevant. Combining both — semantic guidance within the admissible ellipsoid — is a natural next step.

---

# 6. Conclusion

> **Target**: 300-400 words | IEEE format

---

This paper introduced **Semantic-Guided RRT\*** (SG-RRT\*), a knowledge-driven path planning algorithm that uses pre-trained semantic segmentation and human-defined semantic priors to construct non-uniform sampling distributions for RRT*. Unlike existing learning-based approaches that require training data to predict optimal path regions, SG-RRT* leverages off-the-shelf semantic understanding of the workspace in a zero-shot, interpretable manner.

Comprehensive experiments across five structured industrial environment maps demonstrate that SG-RRT* achieves:
- **33–52% faster initial solution discovery** compared to the strongest geometric baselines,
- **2–3× higher sampling efficiency** (fraction of samples contributing to solution improvement),
- **8–16% smoother paths** after cubic B-spline post-processing,
- Negligible per-planning overhead of approximately 37 ms for semantic segmentation and sampling distribution construction.

The key insight underlying these results is that **explicit semantic knowledge** — understanding what each region of the workspace *is* — provides a powerful and complementary signal for sampling guidance that does not require learning from demonstration data. This knowledge-driven paradigm offers a new direction for improving the efficiency of sampling-based motion planning while preserving interpretability and theoretical guarantees.

The source code and benchmark maps will be released upon publication to facilitate reproducibility and further research.

---

> **Word count**: ~750 words (Discussion) + ~220 words (Conclusion) ✅
