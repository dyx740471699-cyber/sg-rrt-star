"""Full experiment: 5 maps x 5 algorithms x 5 pairs x 3 seeds = 375 runs."""
import numpy as np
import json, os, time, sys
from collections import defaultdict
from pathlib import Path
from environment import get_all_maps

LOG_FILE = Path(__file__).parent.parent / 'experiment.log'

def elog(msg):
    """Log to both stdout and experiment.log."""
    print(msg, flush=True)
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(msg + '\n')
from planners import (
    RRTStar, RRTStarConnect, InformedRRTStar, InformedRRTStarConnect,
    SemanticGuidedRRTStar
)

N_PAIRS = 5
N_SEEDS = 3
MAX_ITER = 2000

print(f"Experiment started at {time.strftime('%Y-%m-%d %H:%M:%S')}", flush=True)

maps = get_all_maps()
algorithms = {
    'RRT*': (RRTStar, {}),
    'RRT*-Connect': (RRTStarConnect, {}),
    'Informed-RRT*': (InformedRRTStar, {}),
    'Informed RRT*-Connect': (InformedRRTStarConnect, {}),
    'SG-RRT*': (SemanticGuidedRRTStar, {}),
}

all_results = {}
total_runs = len(maps) * len(algorithms) * N_PAIRS * N_SEEDS
print(f"Config: {len(maps)} maps x {len(algorithms)} algs x {N_PAIRS} pairs x {N_SEEDS} seeds = {total_runs} runs", flush=True)
run_count = 0
start_time = time.time()

for smap in maps:
    print(f"\n{'='*60}", flush=True)
    print(f"Map: {smap.name}  ({smap.description})", flush=True)
    print(f"{'='*60}", flush=True)
    map_results = {}

    for alg_name, (AlgClass, base_kwargs) in algorithms.items():
        alg_runs = []
        print(f"  {alg_name:<25}:", end=' ', flush=True)

        for pair_idx in range(min(N_PAIRS, len(smap.start_goal_pairs))):
            start, goal = smap.start_goal_pairs[pair_idx]
            for seed in range(N_SEEDS):
                np.random.seed(seed)
                kwargs = {'grid': smap.grid, 'max_iter': MAX_ITER}
                if alg_name == 'SG-RRT*':
                    kwargs['semantics'] = smap.semantics

                try:
                    p = AlgClass(**kwargs)
                    r = p.plan(start, goal)
                except Exception as e:
                    print(f"\n    ERROR {alg_name} pair={pair_idx} seed={seed}: {e}", flush=True)
                    r = type('FakeResult', (), {
                        'success': False, 'time_to_first': 0, 'time_total': 0,
                        'path_cost': float('inf'), 'nodes_explored': 0,
                        'nodes_effective': 0, 'smoothness': 0
                    })()
                alg_runs.append({
                    'pair_idx': pair_idx, 'seed': seed,
                    'success': r.success,
                    'time_to_first': r.time_to_first,
                    'time_total': r.time_total,
                    'path_cost': r.path_cost,
                    'nodes_explored': r.nodes_explored,
                    'nodes_effective': r.nodes_effective,
                    'smoothness': r.smoothness,
                })
                run_count += 1

                # Progress
                elapsed = time.time() - start_time
                rate = run_count / elapsed if elapsed > 0 else 0
                eta = (total_runs - run_count) / rate if rate > 0 else 0
                if run_count % 15 == 0:
                    print(f"\n    [{run_count}/{total_runs} ETA={eta/60:.0f}min]", end='', flush=True)
                print(f"{'v' if r.success else 'x'}", end='', flush=True)

        succ = sum(1 for r in alg_runs if r['success'])
        t1 = [r['time_to_first'] for r in alg_runs if r['success']]
        avg_t = np.mean(t1) if t1 else 0
        print(f"  {succ}/{len(alg_runs)} T1={avg_t:.2f}s", flush=True)
        map_results[alg_name] = alg_runs

        # Save partial results after each algorithm
        try:
            saveable = {}
            for mname, mdata in all_results.items():
                saveable[mname] = {}
                for aname, runs in mdata.items():
                    saveable[mname][aname] = [{k: float(v) if isinstance(v, (np.floating, np.integer)) else v for k, v in r.items()} for r in runs]
            with open('../results/full_experiment_results.json', 'w') as f:
                json.dump(saveable, f, indent=2)
        except Exception:
            pass

        # Memory cleanup
        import gc; gc.collect()

    all_results[smap.name] = map_results

# Save
os.makedirs('../results', exist_ok=True)
with open('../results/full_experiment_results.json', 'w') as f:
    saveable = {}
    for mname, mdata in all_results.items():
        saveable[mname] = {}
        for aname, runs in mdata.items():
            saveable[mname][aname] = [{k: float(v) if isinstance(v, (np.floating, np.integer)) else v for k, v in r.items()} for r in runs]
    json.dump(saveable, f, indent=2)

print(f"\n\nDONE. {run_count} runs saved to ../results/full_experiment_results.json", flush=True)
print(f"Total time: {(time.time()-start_time)/60:.0f} min", flush=True)
