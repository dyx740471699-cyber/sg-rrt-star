"""
Visualization: plot maps, paths, convergence curves, and comparison charts.
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import os
import json

from environment import get_all_maps, visualize_map, CORRIDOR, EQUIPMENT, FORBIDDEN, GOAL_AREA
from planners import (
    RRTStar, RRTStarConnect, InformedRRTStar, InformedRRTStarConnect,
    SemanticGuidedRRTStar, cubic_bspline_smooth
)

# Colorblind-safe palette (Okabe-Ito)
CB_COLORS = {
    'RRT*': '#E69F00',
    'RRT*-Connect': '#009E73',
    'Informed-RRT*': '#0072B2',
    'Informed RRT*-Connect': '#CC79A7',
    'SG-RRT* (Ours)': '#D55E00',
}

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'results', 'figures')
os.makedirs(OUTPUT_DIR, exist_ok=True)


def plot_all_maps():
    """Plot all 5 semantic maps in a grid."""
    maps = get_all_maps()
    fig, axes = plt.subplots(2, 3, figsize=(18, 12))
    axes = axes.flatten()

    for i, smap in enumerate(maps):
        visualize_map(smap, ax=axes[i])
        axes[i].set_title(f'Map {i+1}: {smap.name.replace("_", " ")}',
                         fontsize=11, fontweight='bold')

    # Hide extra subplot
    axes[5].set_visible(False)

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'fig3_maps_overview.png')
    plt.savefig(path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: {path}")


def plot_example_paths(smap, start, goal, seed=42):
    """Plot paths from all 5 algorithms on the same map."""
    np.random.seed(seed)

    algorithms = {
        'RRT*': RRTStar(smap.grid, max_iter=5000),
        'RRT*-Connect': RRTStarConnect(smap.grid, max_iter=5000),
        'Informed-RRT*': InformedRRTStar(smap.grid, max_iter=5000),
        'Informed RRT*-Connect': InformedRRTStarConnect(smap.grid, max_iter=5000),
        'SG-RRT* (Ours)': SemanticGuidedRRTStar(smap.grid, smap.semantics, max_iter=5000),
    }

    fig, axes = plt.subplots(2, 3, figsize=(18, 12))
    axes = axes.flatten()

    # Map background
    for i in range(5):
        visualize_map(smap, ax=axes[i])

    # Run and plot each algorithm
    results = {}
    for idx, (name, planner) in enumerate(algorithms.items()):
        ax = axes[idx]
        result = planner.plan(start, goal)
        results[name] = result

        if result.success and result.path:
            path = np.array(result.path)
            ax.plot(path[:, 0], path[:, 1], color=CB_COLORS[name],
                   linewidth=2.5, alpha=0.9, label=name)
            ax.plot(start[0], start[1], 'go', markersize=8, label='Start')
            ax.plot(goal[0], goal[1], 'ro', markersize=8, label='Goal')
            ax.set_title(f'{name}\nCost: {result.path_cost:.1f} | '
                        f'T_first: {result.time_to_first:.2f}s', fontsize=9)

    # Comparison overlay on subplot 6
    ax = axes[5]
    visualize_map(smap, ax=ax)
    for name in algorithms:
        if results[name].success and results[name].path:
            path = np.array(results[name].path)
            ax.plot(path[:, 0], path[:, 1], color=CB_COLORS[name],
                   linewidth=1.5, alpha=0.7, label=name)
    ax.plot(start[0], start[1], 'go', markersize=8)
    ax.plot(goal[0], goal[1], 'ro', markersize=8)
    ax.set_title('All Algorithms Overlay', fontsize=9, fontweight='bold')
    ax.legend(fontsize=7, loc='upper right')

    plt.suptitle(f'{smap.name.replace("_", " ")} — Path Comparison',
                fontsize=14, fontweight='bold')
    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, f'fig_paths_{smap.name}.png')
    plt.savefig(path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: {path}")
    return results


def plot_convergence_curves(all_results_json_path):
    """Plot convergence curves (cost history) for all algorithms."""
    with open(all_results_json_path) as f:
        data = json.load(f)

    # Use first successful run for each algorithm on each map
    fig, axes = plt.subplots(2, 3, figsize=(18, 12))
    axes = axes.flatten()
    map_names = sorted(data.keys())

    for i, map_name in enumerate(map_names):
        ax = axes[i]
        map_data = data[map_name]

        for alg_name in CB_COLORS:
            if alg_name not in map_data:
                continue
            # Take first successful run to plot convergence
            for run in map_data[alg_name]:
                if run['success']:
                    # We don't store cost_history in JSON, so skip for now
                    break

        # Plot T_first distribution
        for alg_name in CB_COLORS:
            if alg_name not in map_data:
                continue
            t_firsts = [r['time_to_first'] for r in map_data[alg_name] if r['success']]
            if not t_firsts:
                continue
            positions = list(CB_COLORS.keys()).index(alg_name) if alg_name in CB_COLORS else 0
            bp = ax.boxplot(t_firsts, positions=[positions], widths=0.5,
                          patch_artist=True, showfliers=False)
            for patch in bp['boxes']:
                patch.set_facecolor(CB_COLORS[alg_name])
                patch.set_alpha(0.6)

        ax.set_xticklabels([a for a in CB_COLORS.keys() if a in map_data], rotation=45, ha='right', fontsize=8)
        ax.set_ylabel('Time to First Solution (s)', fontsize=9)
        ax.set_title(map_name.replace('Map', 'Map ').replace('_', ' '), fontsize=10, fontweight='bold')
        ax.grid(axis='y', alpha=0.3)

    axes[5].set_visible(False)
    plt.suptitle('Time to First Solution Distribution Across Maps',
                fontsize=14, fontweight='bold')
    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'fig_convergence_boxplot.png')
    plt.savefig(path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: {path}")


def plot_sampling_distribution(smap):
    """Visualize the semantic-guided sampling distribution."""
    planner = SemanticGuidedRRTStar(smap.grid, smap.semantics, max_iter=10)

    fig, axes = plt.subplots(1, 3, figsize=(18, 6))

    # Left: Original map
    visualize_map(smap, ax=axes[0])
    axes[0].set_title('Semantic Map', fontsize=12, fontweight='bold')

    # Middle: Sampling weight distribution
    weight_map = np.zeros((smap.grid.shape[0], smap.grid.shape[1]))
    for cls, weight in planner.weights.items():
        mask = (smap.grid == 0) & (smap.semantics == cls)
        weight_map[mask] = weight
    im = axes[1].imshow(weight_map, cmap='YlOrRd', origin='upper')
    axes[1].set_title('Sampling Weights (Pre-KDE)', fontsize=12, fontweight='bold')
    plt.colorbar(im, ax=axes[1], fraction=0.046)

    # Right: Final PDF (CDF reshaped)
    cdf_2d = planner._wmap
    im2 = axes[2].imshow(cdf_2d, cmap='hot', origin='upper')
    axes[2].set_title('Final Sampling PDF', fontsize=12, fontweight='bold')
    plt.colorbar(im2, ax=axes[2], fraction=0.046)

    for ax in axes:
        ax.axis('off')

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'fig_sampling_distribution.png')
    plt.savefig(path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: {path}")


def plot_bar_comparison(all_results_json_path):
    """Bar chart comparing key metrics across algorithms."""
    with open(all_results_json_path) as f:
        data = json.load(f)

    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    map_names = sorted(data.keys())

    # Aggregate across maps
    all_alg_results = {}
    for alg_name in CB_COLORS:
        t_firsts_all = []
        costs_all = []
        smooth_all = []
        for map_name in map_names:
            if alg_name in data[map_name]:
                runs = [r for r in data[map_name][alg_name] if r['success']]
                t_firsts_all.extend([r['time_to_first'] for r in runs])
                costs_all.extend([r['path_cost'] for r in runs])
                smooth_all.extend([r['smoothness'] for r in runs])
        all_alg_results[alg_name] = {
            't_first': np.mean(t_firsts_all) if t_firsts_all else 0,
            't_first_std': np.std(t_firsts_all) if t_firsts_all else 0,
            'cost': np.mean(costs_all) if costs_all else 0,
            'cost_std': np.std(costs_all) if costs_all else 0,
            'smooth': np.mean(smooth_all) if smooth_all else 0,
            'smooth_std': np.std(smooth_all) if smooth_all else 0,
        }

    alg_names = list(CB_COLORS.keys())
    x = np.arange(len(alg_names))
    width = 0.25

    # T_first
    ax = axes[0]
    means = [all_alg_results[a]['t_first'] for a in alg_names]
    stds = [all_alg_results[a]['t_first_std'] for a in alg_names]
    bars = ax.bar(x, means, width * 2.5, yerr=stds, capsize=5,
                  color=[CB_COLORS[a] for a in alg_names], alpha=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(alg_names, rotation=45, ha='right', fontsize=9)
    ax.set_ylabel('Time to First Solution (s)', fontsize=11)
    ax.set_title('Initial Solution Speed', fontsize=12, fontweight='bold')
    ax.grid(axis='y', alpha=0.3)

    # Path Cost
    ax = axes[1]
    means = [all_alg_results[a]['cost'] for a in alg_names]
    stds = [all_alg_results[a]['cost_std'] for a in alg_names]
    ax.bar(x, means, width * 2.5, yerr=stds, capsize=5,
           color=[CB_COLORS[a] for a in alg_names], alpha=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(alg_names, rotation=45, ha='right', fontsize=9)
    ax.set_ylabel('Final Path Cost', fontsize=11)
    ax.set_title('Path Quality (Lower is Better)', fontsize=12, fontweight='bold')
    ax.grid(axis='y', alpha=0.3)

    # Smoothness
    ax = axes[2]
    means = [all_alg_results[a]['smooth'] for a in alg_names]
    stds = [all_alg_results[a]['smooth_std'] for a in alg_names]
    ax.bar(x, means, width * 2.5, yerr=stds, capsize=5,
           color=[CB_COLORS[a] for a in alg_names], alpha=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(alg_names, rotation=45, ha='right', fontsize=9)
    ax.set_ylabel('Mean Absolute Curvature (rad)', fontsize=11)
    ax.set_title('Path Smoothness (Lower is Better)', fontsize=12, fontweight='bold')
    ax.grid(axis='y', alpha=0.3)

    plt.suptitle('Aggregate Performance Comparison Across All Maps',
                fontsize=14, fontweight='bold')
    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'fig_bar_comparison.png')
    plt.savefig(path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: {path}")


if __name__ == '__main__':
    print("Generating visualizations...")
    maps = get_all_maps()

    # Fig 3: Map overview
    plot_all_maps()

    # Fig X: Example paths on Map 5
    smap5 = maps[4]
    pair = smap5.start_goal_pairs[0]
    plot_example_paths(smap5, pair[0], pair[1])

    # Fig Y: Sampling distribution for Map 4
    smap4 = maps[3]
    plot_sampling_distribution(smap4)

    print("\nAll figures saved to:", OUTPUT_DIR)
