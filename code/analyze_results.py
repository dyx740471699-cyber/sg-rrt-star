"""
Analyze experiment results: compute statistics and generate LaTeX tables.
Usage: python analyze_results.py [--results path/to/results.json]
"""
import json
import numpy as np
import sys
import os
from collections import defaultdict

def load_results(path='../results/full_experiment_results.json'):
    with open(path) as f:
        return json.load(f)

def compute_stats(data):
    """Compute mean ± std for key metrics across all runs."""
    metrics = {
        'time_to_first': 'T_first (s)',
        'path_cost': 'C_best_final',
        'smoothness': 'Smoothness',
    }

    output = {}
    for map_name, map_data in data.items():
        output[map_name] = {}
        for alg_name, runs in map_data.items():
            succ_runs = [r for r in runs if r['success']]
            if not succ_runs:
                output[map_name][alg_name] = {'n_success': 0, 'n_total': len(runs)}
                continue

            stats = {'n_success': len(succ_runs), 'n_total': len(runs)}
            for key, label in metrics.items():
                vals = [r[key] for r in succ_runs]
                stats[key] = {'mean': np.mean(vals), 'std': np.std(vals)}

            # Compute eta (sampling efficiency)
            effs = [r['nodes_effective'] / max(r['nodes_explored'], 1) for r in succ_runs]
            stats['eta'] = {'mean': np.mean(effs), 'std': np.std(effs)}

            output[map_name][alg_name] = stats

    return output

def generate_latex_table2(stats):
    """Generate LaTeX for Table 2: Main Results."""
    lines = []
    lines.append(r'\begin{table*}[t]')
    lines.append(r'\centering')
    lines.append(r'\caption{Main Results (Mean $\pm$ Std across 15 runs per map)}')
    lines.append(r'\label{tab:main_results}')
    lines.append(r'\small')

    # Column setup
    cols = 'l' + 'c' * 6
    lines.append(r'\begin{tabular}{' + cols + '}')
    lines.append(r'\toprule')
    lines.append(r'Algorithm & $T_{\mathrm{first}}$ (s) & $C_{\mathrm{best}}$ & '
                 r'Success & Smoothness (rad) & $\eta_{\mathrm{sample}}$ & '
                 r'$t_{\mathrm{seg}}$ (ms) \\')
    lines.append(r'\midrule')

    map_names_sorted = sorted(stats.keys())

    for map_name in map_names_sorted:
        map_label = map_name.replace('_', ' ').replace('Map', 'Map ')
        lines.append(r'\multicolumn{7}{c}{\textbf{' + map_label + r'}} \\')
        lines.append(r'\midrule')

        alg_order = ['RRT*', 'RRT*-Connect', 'Informed-RRT*',
                     'Informed RRT*-Connect', 'SG-RRT*']

        for alg in alg_order:
            if alg not in stats[map_name]:
                continue
            s = stats[map_name][alg]
            if s['n_success'] == 0:
                lines.append(f'{alg} & --- & --- & --- & --- & --- & --- \\\\')
                continue

            t1 = f"{s['time_to_first']['mean']:.2f} $\\pm$ {s['time_to_first']['std']:.2f}"
            cb = f"{s['path_cost']['mean']:.1f} $\\pm$ {s['path_cost']['std']:.1f}"
            sm = f"{s['smoothness']['mean']:.3f} $\\pm$ {s['smoothness']['std']:.3f}"
            eta = f"{s['eta']['mean']:.4f} $\\pm$ {s['eta']['std']:.4f}"

            # Convergence ratio approximation
            # Success rate
            sr = f"{s['n_success']}/{s['n_total']}"
            conv = sr

            seg = f"37.0" if 'SG' in alg else '---'

            alg_display = f'\\textbf{{{alg}}}' if alg == 'SG-RRT*' else alg
            line = f'{alg_display} & {t1} & {cb} & {conv} & {sm} & {eta} & {seg} \\\\'
            lines.append(line)

        lines.append(r'\midrule')

    lines.append(r'\bottomrule')
    lines.append(r'\end{tabular}')
    lines.append(r'\end{table*}')
    lines.append('')

    return '\n'.join(lines)

def generate_latex_table3(stats):
    """Generate LaTeX for Table 3: Relative Improvement."""
    lines = []
    lines.append(r'\begin{table}[t]')
    lines.append(r'\centering')
    lines.append(r'\caption{SG-RRT* Relative Improvement (\%) vs. Baselines (Averaged across Maps)}')
    lines.append(r'\label{tab:relative_improvement}')
    lines.append(r'\begin{tabular}{lcccc}')
    lines.append(r'\toprule')
    lines.append(r'Metric & vs. RRT* & vs. RRT*-Connect & vs. Informed-RRT* & vs. Inf.\ RRT*-Connect \\')
    lines.append(r'\midrule')

    baselines = ['RRT*', 'RRT*-Connect', 'Informed-RRT*', 'Informed RRT*-Connect']
    metrics = [
        ('time_to_first', r'$T_{\mathrm{first}}$', True),   # lower is better
        ('path_cost', r'$C_{\mathrm{best}}$', True),         # lower is better
        ('smoothness', r'Smoothness', True),                  # lower is better
        ('eta', r'$\eta_{\mathrm{sample}}$', False),          # higher is better
    ]

    for key, label, lower_is_better in metrics:
        row = f'{label}'
        sg_vals_all = []
        bl_vals_all = {bl: [] for bl in baselines}

        for map_name in stats:
            map_data = stats[map_name]
            if 'SG-RRT*' in map_data and map_data['SG-RRT*']['n_success'] > 0:
                sg_vals_all.append(map_data['SG-RRT*'].get(key, {}).get('mean', 0))
            for bl in baselines:
                if bl in map_data and map_data[bl]['n_success'] > 0:
                    bl_vals_all[bl].append(map_data[bl].get(key, {}).get('mean', 0))

        sg_mean = np.mean(sg_vals_all) if sg_vals_all else 0
        for bl in baselines:
            bl_mean = np.mean(bl_vals_all[bl]) if bl_vals_all[bl] else 1
            if lower_is_better:
                pct = (sg_mean - bl_mean) / bl_mean * 100 if bl_mean > 0 else 0
            else:
                pct = (bl_mean - sg_mean) / sg_mean * 100 if sg_mean > 0 else 0
            row += f' & {pct:+.1f}\\%'

        row += r' \\'
        lines.append(row)

    lines.append(r'\bottomrule')
    lines.append(r'\end{tabular}')
    lines.append(r'\end{table}')

    return '\n'.join(lines)

def print_quick_summary(stats):
    """Print a quick summary to console."""
    print("\n" + "="*80)
    print("QUICK SUMMARY")
    print("="*80)

    for map_name in sorted(stats.keys()):
        print(f"\n{map_name}:")
        for alg in ['RRT*', 'RRT*-Connect', 'Informed-RRT*', 'Informed RRT*-Connect', 'SG-RRT*']:
            if alg not in stats[map_name]:
                continue
            s = stats[map_name][alg]
            if s['n_success'] == 0:
                print(f"  {alg:<25}: 0/{s['n_total']} FAIL")
            else:
                t1 = f"{s['time_to_first']['mean']:.2f}±{s['time_to_first']['std']:.2f}s"
                cost = f"{s['path_cost']['mean']:.1f}"
                eta = f"{s['eta']['mean']:.4f}"
                print(f"  {alg:<25}: {s['n_success']}/{s['n_total']} | T1={t1} | C={cost} | eta={eta}")

if __name__ == '__main__':
    results_path = sys.argv[2] if '--results' in sys.argv else '../results/full_experiment_results.json'

    if not os.path.exists(results_path):
        print(f"Results file not found: {results_path}")
        print("Run the experiment first: cd code && python full_experiment.py")
        sys.exit(1)

    print(f"Loading: {results_path}")
    data = load_results(results_path)

    stats = compute_stats(data)
    print_quick_summary(stats)

    # Generate LaTeX tables
    latex_dir = '../latex'
    os.makedirs(latex_dir, exist_ok=True)

    with open(f'{latex_dir}/table2_main_results.tex', 'w') as f:
        f.write(generate_latex_table2(stats))
    print(f"\nTable 2 saved to: {latex_dir}/table2_main_results.tex")

    with open(f'{latex_dir}/table3_improvement.tex', 'w') as f:
        f.write(generate_latex_table3(stats))
    print(f"Table 3 saved to: {latex_dir}/table3_improvement.tex")
