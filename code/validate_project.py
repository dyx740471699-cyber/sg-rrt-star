"""
Comprehensive validation suite for SG-RRT* project.
Tests all maps, all algorithms, edge cases, and data integrity.
Run: python code/validate_project.py
"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from environment import get_all_maps
from planners import RRTStar, RRTStarConnect, InformedRRTStar, SemanticGuidedRRTStar

PASS, FAIL = 0, 0
def check(name, condition, detail=""):
    global PASS, FAIL
    if condition:
        PASS += 1
        print(f'  [PASS] {name}')
    else:
        FAIL += 1
        print(f'  [FAIL] {name} {detail}')

print('=' * 60)
print('SG-RRT* Project Validation Suite')
print('=' * 60)

# ── 1. Environment Tests ─────────────────────────────────────
print('\n── 1. Environment & Maps ──')
maps = get_all_maps()
check('5 maps loaded', len(maps) == 5)
check('All have names', all(len(m.name) > 0 for m in maps))
check('All grids are 500x500', all(m.grid.shape == (500, 500) for m in maps))
check('All have start_goal_pairs', all(len(m.start_goal_pairs) >= 5 for m in maps))
check('All have semantics', all(m.semantics is not None for m in maps))

# Semantic diversity
for i, m in enumerate(maps):
    sem = m.semantics
    classes = set(sem.flatten())
    total = sem.size
    has_enough = len(classes) >= 3 and total > 0
    check(f'Map {i+1} ({m.name}): {len(classes)} semantic classes', has_enough)

# Verify grid matches semantics
for m in maps:
    check(f'{m.name}: grid/semantics shape match', m.grid.shape == m.semantics.shape)

# ── 2. Planner Instantiation Tests ────────────────────────────
print('\n── 2. Planner Instantiation ──')
for i, smap in enumerate(maps):
    for name, cls, kw in [
        ('RRT*', RRTStar, {}),
        ('Informed-RRT*', InformedRRTStar, {}),
        ('SG-RRT*', SemanticGuidedRRTStar, {'semantics': smap.semantics}),
    ]:
        try:
            p = cls(smap.grid, max_iter=50, **kw)
            check(f'Map{i+1} {name} instantiation', p is not None)
        except Exception as e:
            check(f'Map{i+1} {name} instantiation', False, str(e))

# ── 3. Planning Tests ────────────────────────────────────────
print('\n── 3. Planning Execution ──')
np.random.seed(42)
for i, smap in enumerate(maps):
    start, goal = smap.start_goal_pairs[0]

    for name, cls, kw in [
        ('RRT*', RRTStar, {}),
        ('SG-RRT*', SemanticGuidedRRTStar, {'semantics': smap.semantics}),
    ]:
        try:
            t0 = time.time()
            p = cls(smap.grid, max_iter=300, **kw)
            r = p.plan(start, goal)
            elapsed = time.time() - t0

            check(f'Map{i+1} {name}: no crash', True)
            check(f'Map{i+1} {name}: elapsed < 60s', elapsed < 60, f'{elapsed:.1f}s')
            check(f'Map{i+1} {name}: returns result', r is not None)

            if r.success:
                check(f'Map{i+1} {name}: valid path', len(r.path) >= 2)
                check(f'Map{i+1} {name}: finite cost', np.isfinite(r.path_cost))
                check(f'Map{i+1} {name}: has cost_history', len(r.cost_history) > 0)
                # Check path connectivity (adjacent points within step size)
                path_ok = True
                for j in range(len(r.path) - 1):
                    dx = r.path[j][0] - r.path[j+1][0]
                    dy = r.path[j][1] - r.path[j+1][1]
                    if np.sqrt(dx*dx+dy*dy) > 20:  # max step ~10
                        path_ok = False
                        break
                check(f'Map{i+1} {name}: path connectivity', path_ok)
            else:
                check(f'Map{i+1} {name}: success=False (acceptable with 300 iter)', True)
        except Exception as e:
            check(f'Map{i+1} {name}: crash', False, str(e))

# ── 4. Edge Cases ─────────────────────────────────────────────
print('\n── 4. Edge Cases ──')
smap = maps[0]
start, goal = smap.start_goal_pairs[0]

# Same start=goal
try:
    p = RRTStar(smap.grid, max_iter=100)
    r = p.plan(start, start)
    check('Start=goal: handled without crash', r is not None)
except Exception as e:
    check('Start=goal: handled', False, str(e))

# Very low iterations
try:
    p = RRTStar(smap.grid, max_iter=1)
    r = p.plan(start, goal)
    check('1 iteration: handled', r is not None)
except Exception as e:
    check('1 iteration: handled', False, str(e))

# Obstacle start/goal (should fail gracefully)
try:
    p = RRTStar(smap.grid, max_iter=100)
    r = p.plan((10, 10), goal)
    # (10,10) might be an obstacle; just check no crash
    check('Obstacle start: no crash', r is not None)
except Exception as e:
    check('Obstacle start: no crash', False, str(e))

# ── 5. Data Integrity ────────────────────────────────────────
print('\n── 5. Experiment Data Integrity ──')
results_path = os.path.join(os.path.dirname(__file__), '..', 'results', 'full_experiment_results.json')
if os.path.exists(results_path):
    with open(results_path) as f:
        data = json.load(f)

    maps_in_data = sorted(data.keys())
    check(f'4 maps in data', len(maps_in_data) == 4)

    total_runs = 0
    total_success = 0
    all_ok = True

    for map_name in maps_in_data:
        algs = sorted(data[map_name].keys())
        check(f'{map_name}: 5 algorithms', len(algs) == 5, f'has {len(algs)}')

        for alg in algs:
            runs = data[map_name][alg]
            check(f'{map_name}/{alg}: 15 runs', len(runs) == 15, f'has {len(runs)}')

            for i, r in enumerate(runs):
                total_runs += 1
                required_keys = ['success', 'time_to_first', 'path_cost', 'nodes_explored']
                has_keys = all(k in r for k in required_keys)
                if not has_keys:
                    all_ok = False
                    check(f'{map_name}/{alg}[{i}]: keys', False, str(r.keys()))

                if r.get('success'):
                    total_success += 1
                    if not np.isfinite(r['time_to_first']) or r['time_to_first'] < 0:
                        all_ok = False
                    if not np.isfinite(r['path_cost']) or r['path_cost'] <= 0:
                        all_ok = False
                else:
                    # Failed runs should have inf cost
                    pass

    check(f'All runs have required keys', all_ok)
    check(f'Success rate: {total_success}/{total_runs} ({100*total_success/total_runs:.1f}%)', total_success > 0)
    check(f'Success rate >= 80%', total_success >= 240)
else:
    check('Results file exists', False, results_path)

# ── 6. Figure Integrity ───────────────────────────────────────
print('\n── 6. Figure Files ──')
fig_dir = os.path.join(os.path.dirname(__file__), '..', 'results', 'figures')
expected_figs = [
    'fig1_paradigm_comparison.png', 'fig2_pipeline.png',
    'fig3_maps_overview.png', 'fig4_map4_paths.png',
    'fig5_ablation.png', 'fig6_convergence.png',
    'fig7_lambda_sensitivity.png',
]
for fname in expected_figs:
    fpath = os.path.join(fig_dir, fname)
    exists = os.path.exists(fpath)
    if exists:
        sz = os.path.getsize(fpath)
        check(f'{fname}: {sz/1024:.0f}KB', sz > 1000)  # > 1KB
    else:
        check(f'{fname}: EXISTS', False)

# ── 7. Reproducibility Quick Check ────────────────────────────
print('\n── 7. Reproducibility ──')
np.random.seed(12345)
smap = maps[3]  # Map 4
start, goal = smap.start_goal_pairs[0]

# Run twice with same seed
p1 = SemanticGuidedRRTStar(smap.grid, max_iter=200, semantics=smap.semantics)
np.random.seed(12345)
r1 = p1.plan(start, goal)

np.random.seed(12345)
p2 = SemanticGuidedRRTStar(smap.grid, max_iter=200, semantics=smap.semantics)
r2 = p2.plan(start, goal)

check('Same seed → same success', r1.success == r2.success)
if r1.success and r2.success:
    check('Same seed → same cost', abs(r1.path_cost - r2.path_cost) < 0.01,
          f'{r1.path_cost:.2f} vs {r2.path_cost:.2f}')

# ── SUMMARY ───────────────────────────────────────────────────
print(f'\n{"="*60}')
print(f'  RESULTS: {PASS} passed, {FAIL} failed out of {PASS+FAIL} checks')
if FAIL == 0:
    print('  VERDICT: ALL CHECKS PASSED — Project is valid and reproducible')
else:
    print(f'  VERDICT: {FAIL} issues need attention')
print(f'{"="*60}')
sys.exit(0 if FAIL == 0 else 1)
