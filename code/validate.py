"""Multi-seed validation with unbuffered output and optimized parameters."""
import numpy as np
import sys
from environment import create_map1_simple_warehouse
from planners import (
    RRTStar, RRTStarConnect, InformedRRTStar, InformedRRTStarConnect,
    SemanticGuidedRRTStar
)

smap = create_map1_simple_warehouse()
start, goal = smap.start_goal_pairs[0]
print(f"Map: {smap.name} | Start: {start} -> Goal: {goal}", flush=True)
print(f"Distance: {np.sqrt((start[0]-goal[0])**2 + (start[1]-goal[1])**2):.0f}", flush=True)
print(f"Seeds: 10, MaxIter: 3000", flush=True)

N_SEEDS = 10
MAX_ITER = 2000

for name, cls, kwargs in [
    ('RRT*', RRTStar, {}),
    ('RRT*-Connect', RRTStarConnect, {}),
    ('Informed-RRT*', InformedRRTStar, {}),
    ('Informed RRT*-Connect', InformedRRTStarConnect, {}),
    ('SG-RRT* (Ours)', SemanticGuidedRRTStar, {'semantics': smap.semantics}),
]:
    t_firsts = []
    costs = []
    nodes_eff = []
    print(f"\n{name}:", end=' ', flush=True)
    for seed in range(N_SEEDS):
        np.random.seed(seed)
        p = cls(smap.grid, max_iter=MAX_ITER, **kwargs)
        r = p.plan(start, goal)
        if r.success:
            t_firsts.append(r.time_to_first)
            costs.append(r.path_cost)
            nodes_eff.append(r.nodes_effective / max(r.nodes_explored, 1))
        print(f"{'OK' if r.success else 'X'}", end='', flush=True)

    print(flush=True)
    if t_firsts:
        print(f"  T_first={np.mean(t_firsts):.3f}±{np.std(t_firsts):.3f}s | "
              f"cost={np.mean(costs):.1f}±{np.std(costs):.1f} | "
              f"η={np.mean(nodes_eff):.4f}", flush=True)
    else:
        print(f"  ALL FAILED", flush=True)

print("\nDone.", flush=True)
