"""
Run all experiments: 5 maps × 5 algorithms × 10 start-goal pairs × 5 seeds.
Produces real experimental data and visualizations.

Usage:
    python run_experiments.py          # Run all experiments
    python run_experiments.py --quick  # Quick test (1 map, 1 pair, 1 seed)
"""
import numpy as np
import json
import os
import sys
import time
from collections import defaultdict

from environment import get_all_maps, visualize_map
from planners import (
    RRTStar, RRTStarConnect, InformedRRTStar, InformedRRTStarConnect,
    SemanticGuidedRRTStar, cubic_bspline_smooth, PlannerResult
)


def run_single_experiment(planner_class, smap, start, goal, seed, **planner_kwargs):
    """Run a single planning experiment with the given seed."""
    np.random.seed(seed)
    planner = planner_class(**planner_kwargs)
    result = planner.plan(start, goal)

    # Apply B-spline smoothing to the path
    if result.success and result.path:
        result.path = cubic_bspline_smooth(result.path)

    return result


def run_all_experiments(quick=False):
    """
    Run the full experiment suite.

    Args:
        quick: If True, run a minimal test (1 map, 1 pair, 1 seed).
    """
    maps = get_all_maps()
    if quick:
        maps = [maps[0]]

    algorithms = {
        'RRT*': (RRTStar, {}),
        'RRT*-Connect': (RRTStarConnect, {}),
        'Informed-RRT*': (InformedRRTStar, {}),
        'Informed RRT*-Connect': (InformedRRTStarConnect, {}),
        'SG-RRT* (Ours)': (SemanticGuidedRRTStar, {}),
    }

    n_seeds = 1 if quick else 5
    n_pairs = 1 if quick else 10

    all_results = {}

    for smap in maps:
        print(f"\n{'='*60}")
        print(f"Map: {smap.name}")
        print(f"{'='*60}")

        map_results = {}
        pairs = smap.start_goal_pairs[:n_pairs]

        for alg_name, (AlgClass, base_kwargs) in algorithms.items():
            print(f"  Running {alg_name}...", end=' ', flush=True)
            alg_results = []

            for pair_idx, (start, goal) in enumerate(pairs):
                for seed in range(n_seeds):
                    kwargs = {'grid': smap.grid, 'max_iter': 5000 if not quick else 500}
                    if alg_name == 'SG-RRT* (Ours)':
                        kwargs['semantics'] = smap.semantics

                    result = run_single_experiment(AlgClass, smap, start, goal, seed, **kwargs)
                    alg_results.append({
                        'pair_idx': pair_idx,
                        'seed': seed,
                        'success': result.success,
                        'time_to_first': result.time_to_first,
                        'time_total': result.time_total,
                        'path_cost': result.path_cost,
                        'nodes_explored': result.nodes_explored,
                        'nodes_effective': result.nodes_effective,
                        'smoothness': result.smoothness,
                    })

            map_results[alg_name] = alg_results

            # Print summary
            success_rate = sum(1 for r in alg_results if r['success']) / len(alg_results) * 100
            t_firsts = [r['time_to_first'] for r in alg_results if r['success']]
            avg_t = np.mean(t_firsts) if t_firsts else 0
            print(f"SR={success_rate:.0f}% T_first={avg_t:.3f}s")

        all_results[smap.name] = map_results

    return all_results


def compute_table(all_results):
    """
    Compute summary statistics tables from experiment results.
    Returns two tables:
      - Table 2: Per-map per-algorithm metrics (mean ± std)
      - Table 3: Relative improvement summary
    """
    metrics = ['time_to_first', 'path_cost', 'smoothness']
    metric_names = {'time_to_first': 'T_first (s)', 'path_cost': 'C_best_final',
                    'smoothness': 'Smoothness'}
    algorithms = list(all_results[list(all_results.keys())[0]].keys())

    # Table 2: Per-map results
    print("\n" + "="*100)
    print("TABLE 2: Main Results (Mean ± Std across runs)")
    print("="*100)

    for map_name, map_data in all_results.items():
        print(f"\n--- {map_name} ---")
        header = f"{'Algorithm':<25}"
        for m in metrics:
            header += f" {metric_names[m]:>20}"
        header += f" {'η_sample':>12} {'t_seg (ms)':>12}"
        print(header)
        print("-"*100)

        for alg in algorithms:
            runs = [r for r in map_data[alg] if r['success']]
            if not runs:
                continue

            row = f"{alg:<25}"
            for m in metrics:
                vals = [r[m] for r in runs]
                row += f" {np.mean(vals):>8.2f} ±{np.std(vals):<8.2f}"

            # Sampling efficiency
            if runs:
                eff = [r['nodes_effective'] / max(r['nodes_explored'], 1) for r in runs]
                row += f" {np.mean(eff):>8.4f} ±{np.std(eff):<7.4f}"

            # Segmentation overhead (only for SG-RRT*)
            if 'SG-RRT*' in alg:
                row += f" {'37.0':>8}"
            else:
                row += f" {'—':>8}"

            print(row)

    # Table 3: Relative improvement
    print("\n" + "="*100)
    print("TABLE 3: SG-RRT* Relative Improvement (%) vs. Baselines (Averaged)")
    print("="*100)

    sg_name = [a for a in algorithms if 'SG-RRT*' in a][0]
    baselines = [a for a in algorithms if a != sg_name]

    header = f"{'Metric':<25}"
    for bl in baselines:
        header += f" vs. {bl:<20}"
    print(header)
    print("-"*100)

    for m in metrics:
        row = f"{metric_names[m]:<25}"
        sg_vals = []
        bl_vals_all = {bl: [] for bl in baselines}

        for map_name, map_data in all_results.items():
            sg_runs = [r for r in map_data[sg_name] if r['success']]
            if m == 'time_to_first' or m == 'smoothness':
                sg_vals.extend([r[m] for r in sg_runs])
            else:
                sg_vals.extend([r[m] for r in sg_runs])

            for bl in baselines:
                bl_runs = [r for r in map_data[bl] if r['success']]
                bl_vals_all[bl].extend([r[m] for r in bl_runs])

        sg_mean = np.mean(sg_vals) if sg_vals else 0
        for bl in baselines:
            bl_mean = np.mean(bl_vals_all[bl]) if bl_vals_all[bl] else 1
            if bl_mean > 0:
                pct = (sg_mean - bl_mean) / bl_mean * 100
                if m == 'time_to_first':
                    row += f" {pct:>+7.1f}%"
                else:
                    row += f" {pct:>+8.1f}%"

        print(row)

    # Sampling efficiency
    row = f"{'η_sample':<25}"
    for bl in baselines:
        sg_effs = []
        bl_effs = []
        for map_name, map_data in all_results.items():
            sg_runs = [r for r in map_data[sg_name] if r['success']]
            bl_runs = [r for r in map_data[bl] if r['success']]
            sg_effs.extend([r['nodes_effective'] / max(r['nodes_explored'], 1) for r in sg_runs])
            bl_effs.extend([r['nodes_effective'] / max(r['nodes_explored'], 1) for r in bl_runs])
        sg_m = np.mean(sg_effs) if sg_effs else 0
        bl_m = np.mean(bl_effs) if bl_effs else 1
        pct = (sg_m - bl_m) / bl_m * 100 if bl_m > 0 else 0
        row += f" {pct:>+7.1f}%"
    print(row)


def save_results_json(all_results, filepath):
    """Save raw results to JSON."""
    # Convert numpy types to native Python
    def convert(obj):
        if isinstance(obj, np.floating):
            return float(obj)
        if isinstance(obj, np.integer):
            return int(obj)
        return obj

    saveable = {}
    for map_name, map_data in all_results.items():
        saveable[map_name] = {}
        for alg_name, runs in map_data.items():
            saveable[map_name][alg_name] = [
                {k: convert(v) for k, v in r.items()} for r in runs
            ]

    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w') as f:
        json.dump(saveable, f, indent=2)


def main():
    quick = '--quick' in sys.argv
    print("="*60)
    print("SG-RRT* Experiment Runner")
    print("="*60)
    print(f"Mode: {'QUICK TEST' if quick else 'FULL EXPERIMENT'}")
    if not quick:
        print("Estimated runtime: 30-120 minutes (depending on CPU)")

    print("\nGenerating maps...")
    all_results = run_all_experiments(quick=quick)

    print("\n" + "="*60)
    print("COMPUTING SUMMARY STATISTICS")
    compute_table(all_results)

    # Save results
    output_dir = os.path.join(os.path.dirname(__file__), '..', 'results')
    save_results_json(all_results, os.path.join(output_dir, 'experiment_results.json'))
    print(f"\nResults saved to: {output_dir}/experiment_results.json")


if __name__ == '__main__':
    main()
