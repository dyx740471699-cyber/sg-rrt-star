"""
Generate convergence curves by running experiments with cost_history tracking.
Runs a quick set: 2 maps x 2 algorithms x 3 seeds.
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from environment import get_all_maps
from planners import RRTStar, SemanticGuidedRRTStar
import os, json

FIG_DIR = '../results/figures'
os.makedirs(FIG_DIR, exist_ok=True)

maps = get_all_maps()
target_maps = [maps[0], maps[3]]  # Map 1 (Simple), Map 4 (Restricted)
map_labels = ['Map 1: Simple Warehouse', 'Map 4: Restricted-Zone Plant']
CB = {'RRT*': '#E69F00', 'SG-RRT*': '#D55E00'}
MAX_ITER = 2000

fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))

for ax_idx, (smap, label) in enumerate(zip(target_maps, map_labels)):
    ax = axes[ax_idx]
    start, goal = smap.start_goal_pairs[0]

    for alg_name, cls, kw in [
        ('RRT*', RRTStar, {}),
        ('SG-RRT*', SemanticGuidedRRTStar, {'semantics': smap.semantics}),
    ]:
        all_costs = []
        for seed in range(3):
            np.random.seed(seed)
            p = cls(smap.grid, max_iter=MAX_ITER, **kw)
            r = p.plan(start, goal)
            if r.success and len(r.cost_history) > 0:
                ch = np.array(r.cost_history)
                ch[ch > 1e8] = np.nan  # Mark pre-solution as NaN
                all_costs.append(ch)

        if all_costs and len(all_costs) >= 1:
            # Average across seeds, skipping all-NaN columns
            min_len = min(len(c) for c in all_costs)
            costs_matrix = np.array([c[:min_len] for c in all_costs])
            # Only use columns that have at least one non-NaN value
            valid_cols = ~np.all(np.isnan(costs_matrix), axis=0)
            if not valid_cols.any():
                continue
            mean_costs = np.full(min_len, np.nan)
            std_costs = np.full(min_len, np.nan)
            mean_costs[valid_cols] = np.nanmean(costs_matrix[:, valid_cols], axis=0)
            std_costs[valid_cols] = np.nanstd(costs_matrix[:, valid_cols], axis=0)
            std_costs = np.where(np.isnan(std_costs), 0, std_costs)

            # First 1200 iterations are most informative
            plot_len = min(1200, min_len)
            x = np.arange(plot_len)
            ax.plot(x, mean_costs[:plot_len], color=CB[alg_name], linewidth=2, label=alg_name)
            ax.fill_between(x,
                           mean_costs[:plot_len] - std_costs[:plot_len],
                           mean_costs[:plot_len] + std_costs[:plot_len],
                           color=CB[alg_name], alpha=0.15)

    ax.set_xlabel('Iterations', fontsize=10)
    ax.set_ylabel('Best Path Cost', fontsize=10)
    ax.set_title(label, fontsize=11, fontweight='bold')
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)

plt.suptitle('Convergence Curves: RRT* vs SG-RRT* (Mean +/- Std, 3 seeds)', fontsize=12, fontweight='bold')
plt.tight_layout()
path = f'{FIG_DIR}/fig6_convergence.png'
plt.savefig(path, dpi=200, bbox_inches='tight', facecolor='white')
plt.close()
print(f'Saved: {path}')

# Also generate a p-value table as text
print('\n=== STATISTICAL ANALYSIS ===')
from scipy.stats import mannwhitneyu

with open('../results/full_experiment_results.json') as f:
    data = json.load(f)

print('\nTable X: Wilcoxon Rank-Sum Test P-Values (SG-RRT* vs RRT* on T_first)')
print('Map                   p-value    Significance    SG-RRT* mean    RRT* mean')
print('-' * 75)
for map_name in sorted(data.keys()):
    sg = [r['time_to_first'] for r in data[map_name]['SG-RRT*'] if r['success']]
    rrt = [r['time_to_first'] for r in data[map_name]['RRT*'] if r['success']]
    if len(sg) >= 3 and len(rrt) >= 3:
        stat, p = mannwhitneyu(sg, rrt, alternative='two-sided')
        sig = 'p<0.001' if p<0.001 else 'p<0.01' if p<0.01 else 'p<0.05' if p<0.05 else f'p={p:.3f}'
        print(f'{map_name:<25} {p:>8.4f}    {sig:<12} {np.mean(sg):>8.2f}s     {np.mean(rrt):>8.2f}s')
