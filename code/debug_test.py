"""Quick debug test to verify all planners work."""
import numpy as np
import time
from environment import create_map1_simple_warehouse
from planners import (
    RRTStar, RRTStarConnect, InformedRRTStar, InformedRRTStarConnect,
    SemanticGuidedRRTStar
)

smap = create_map1_simple_warehouse()
start, goal = smap.start_goal_pairs[0]
print(f"Start: {start}, Goal: {goal}")
print(f"Start free: {smap.grid[start[1], start[0]] == 0}")
print(f"Goal free: {smap.grid[goal[1], goal[0]] == 0}")
print(f"Distance: {np.sqrt((start[0]-goal[0])**2 + (start[1]-goal[1])**2):.0f}")

algorithms = {
    'RRT*': RRTStar(smap.grid, max_iter=2000),
    'RRT*-Connect': RRTStarConnect(smap.grid, max_iter=2000),
    'Informed-RRT*': InformedRRTStar(smap.grid, max_iter=2000),
    'Informed RRT*-Connect': InformedRRTStarConnect(smap.grid, max_iter=2000),
    'SG-RRT* (Ours)': SemanticGuidedRRTStar(smap.grid, smap.semantics, max_iter=2000),
}

for name, planner in algorithms.items():
    np.random.seed(42)
    t0 = time.perf_counter()
    result = planner.plan(start, goal)
    t1 = time.perf_counter()
    status = "OK" if result.success else "FAIL"
    print(f"{name:<25}: {status} | T_first={result.time_to_first:.3f}s | "
          f"cost={result.path_cost:.1f} | nodes={result.nodes_explored} | "
          f"total_time={t1-t0:.3f}s")
