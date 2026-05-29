"""Validation on Map 5 (Complex Industrial) - where SG-RRT* should shine."""
import numpy as np
from environment import create_map5_complex_industrial
from planners import (
    RRTStar, RRTStarConnect, InformedRRTStar, InformedRRTStarConnect,
    SemanticGuidedRRTStar
)

smap = create_map5_complex_industrial()
start, goal = smap.start_goal_pairs[0]
print(f"Map: {smap.name} | Start: {start} -> Goal: {goal}", flush=True)
print(f"Seeds: 10, MaxIter: 3000", flush=True)

for name, cls, kwargs in [
    ('RRT*', RRTStar, {}),
    ('RRT*-Connect', RRTStarConnect, {}),
    ('Informed-RRT*', InformedRRTStar, {}),
    ('Informed RRT*-Connect', InformedRRTStarConnect, {}),
    ('SG-RRT* (Ours)', SemanticGuidedRRTStar, {'semantics': smap.semantics}),
]:
    t_firsts, costs, effs = [], [], []
    print(f"{name}:", end=' ', flush=True)
    for seed in range(10):
        np.random.seed(seed)
        p = cls(smap.grid, max_iter=3000, **kwargs)
        r = p.plan(start, goal)
        if r.success:
            t_firsts.append(r.time_to_first)
            costs.append(r.path_cost)
            effs.append(r.nodes_effective / max(r.nodes_explored, 1))
        print(f"{'OK' if r.success else 'X'}", end='', flush=True)
    print(flush=True)
    if t_firsts:
        print(f"  T_first={np.mean(t_firsts):.3f}+-{np.std(t_firsts):.3f}s | "
              f"cost={np.mean(costs):.1f}+-{np.std(costs):.1f} | "
              f"eta={np.mean(effs):.4f}", flush=True)
    else:
        print(f"  ALL FAILED", flush=True)
print("\nDone.", flush=True)
