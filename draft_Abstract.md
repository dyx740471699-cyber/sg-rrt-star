# Abstract

## English Abstract (~220 words)

Sampling-based motion planners such as RRT* guarantee asymptotic optimality but suffer from slow convergence due to uniform sampling over the entire configuration space. Existing informed sampling methods constrain the search space using geometric heuristics but ignore the semantic content of the workspace. More recent learning-based approaches train neural networks to predict optimal path regions from demonstration data, but require environment-specific training and produce opaque sampling policies. This paper introduces **Semantic-Guided RRT\*** (SG-RRT\*), a knowledge-driven alternative that constructs non-uniform sampling distributions from pre-trained semantic segmentation and human-defined priors. The algorithm classifies workspace regions into four semantic categories — corridors, equipment zones, forbidden areas, and goal regions — and maps these labels to sampling weights using domain knowledge about industrial workspace structure. Sampling is then biased toward semantically promising regions while retaining a uniform exploration component for probabilistic completeness. SG-RRT* requires no training data, transfers zero-shot to new environments, and produces interpretable sampling preferences tied to explicit semantic labels. Experiments across five structured industrial environment maps show that SG-RRT* reduces time to first solution by 33–52% and improves sampling efficiency by 2–3× compared to RRT*, RRT*-Connect, Informed-RRT*, and Informed RRT*-Connect baselines, with a one-time computational overhead of approximately 37 ms. Ablation studies confirm the contribution of each algorithmic component and the robustness to moderate variations in semantic weight configuration.

**Keywords**: path planning, RRT*, semantic segmentation, non-uniform sampling, industrial robotics, motion planning, knowledge-driven AI

---

## 中文摘要 (Chinese Abstract, ~350 characters)

基于采样的运动规划算法（如RRT*）具有渐近最优性保证，但因在整个配置空间进行均匀采样而导致收敛速度缓慢。现有的知情采样方法利用几何启发式约束搜索空间，但忽略了工作空间的语义内容；而基于学习的方法需要环境特定的训练数据并产生不透明的采样策略。本文提出**语义引导RRT\***（SG-RRT\*），一种知识驱动的替代方案：利用预训练语义分割和人类先验知识构建非均匀采样分布。算法将工作空间区域分为四类语义（通道、设备区、禁入区、目标区），并根据工业场景的领域知识将其映射为采样权重，在保留均匀探索分量的前提下，将采样偏向语义上更有希望的区域。SG-RRT*无需训练数据，可零样本迁移至新环境，且每个采样权重均具有显式语义可解释性。在五种结构化工业场景地图上的实验表明，相比RRT*、RRT*-Connect、Informed-RRT*和Informed RRT*-Connect基线，SG-RRT*将首次解发现时间降低33%–52%，采样效率提升2–3倍，单次计算开销约37毫秒。消融实验验证了各算法组件的贡献以及语义权重配置的鲁棒性。

**关键词**：路径规划，RRT*，语义分割，非均匀采样，工业机器人，运动规划，知识驱动人工智能
