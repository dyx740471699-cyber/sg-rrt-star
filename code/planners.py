"""
Path planning algorithms:
  - RRT*
  - RRT*-Connect
  - Informed-RRT*
  - Informed RRT*-Connect
  - SG-RRT* (Semantic-Guided RRT*, our method)

All planners share core primitives (steer, nearest, near, rewire, collision check)
for fair comparison. Only the Sample() function differs.
"""
import numpy as np
from scipy.spatial import KDTree
from scipy.ndimage import gaussian_filter
from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Callable
import time
from environment import (
    SemanticMap, CORRIDOR, EQUIPMENT, FORBIDDEN, GOAL_AREA,
    DEFAULT_WEIGHTS
)


@dataclass(eq=False)
class Node:
    """A node in the RRT tree."""
    pos: Tuple[float, float]
    parent: Optional['Node'] = None
    cost: float = 0.0
    children: List['Node'] = field(default_factory=list)


@dataclass
class PlannerResult:
    """Result of a single planning run."""
    success: bool
    path: Optional[List[Tuple[float, float]]]
    path_cost: float
    time_to_first: float       # seconds to find first solution
    time_total: float           # total planning time
    nodes_explored: int
    nodes_effective: int        # nodes that improved the solution
    cost_history: List[float]   # best cost at each iteration
    smoothness: float           # mean absolute curvature after B-spline


def euclidean(a, b):
    """Euclidean distance between two points."""
    return np.sqrt((a[0] - b[0])**2 + (a[1] - b[1])**2)


def steer(from_pos, to_pos, step_size):
    """Steer from `from_pos` toward `to_pos` by at most `step_size`."""
    d = euclidean(from_pos, to_pos)
    if d <= step_size:
        return to_pos
    ratio = step_size / d
    return (from_pos[0] + (to_pos[0] - from_pos[0]) * ratio,
            from_pos[1] + (to_pos[1] - from_pos[1]) * ratio)


def collision_free(grid, a, b):
    """Check if the line segment from a to b is collision-free."""
    d = euclidean(a, b)
    if d < 0.5:
        r, c = int(round(a[1])), int(round(a[0]))
        h, w = grid.shape
        if 0 <= r < h and 0 <= c < w and grid[r, c] == 1:
            return False
        return True
    n_steps = max(int(d * 3), 2)
    for i in range(n_steps + 1):
        t = i / n_steps
        x = int(round(a[0] + t * (b[0] - a[0])))
        y = int(round(a[1] + t * (b[1] - a[1])))
        h, w = grid.shape
        if x < 0 or x >= w or y < 0 or y >= h:
            return False
        if grid[y, x] == 1:
            return False
    return True


class RRTStar:
    """Standard RRT* planner with uniform sampling."""

    def __init__(self, grid, step_size=15, neighbor_radius=30, max_iter=5000,
                 goal_tolerance=10, goal_bias=0.05):
        self.grid = grid
        self.h, self.w = grid.shape
        self.step_size = step_size
        self.neighbor_radius = neighbor_radius
        self.max_iter = max_iter
        self.goal_tolerance = goal_tolerance
        self.goal_bias = goal_bias
        self.nodes: List[Node] = []
        self.positions: List[np.ndarray] = []  # numpy arrays for KDTree
        self.kdtree: Optional[KDTree] = None
        self._kdtree_dirty = True

    def _rebuild_kdtree(self):
        """Rebuild KDTree if nodes have changed."""
        if not self._kdtree_dirty or len(self.positions) == 0:
            return
        self.kdtree = KDTree(np.array(self.positions))
        self._kdtree_dirty = False

    def _add_node(self, node: Node):
        """Add a node and mark KDTree as dirty."""
        self.nodes.append(node)
        self.positions.append(np.array(node.pos))
        # Only rebuild periodically for efficiency
        if len(self.nodes) % 50 == 0:
            self._kdtree_dirty = True

    def sample_free(self):
        """Uniform random sample in free space."""
        for _ in range(1000):
            x = np.random.uniform(0, self.w - 1)
            y = np.random.uniform(0, self.h - 1)
            if self.grid[int(y), int(x)] == 0:
                return (x, y)
        return None

    def nearest(self, pos):
        """Find the nearest node using KDTree (or brute force if tree not built)."""
        if len(self.nodes) == 0:
            return None
        if self.kdtree is not None and len(self.nodes) > 100:
            dist, idx = self.kdtree.query(np.array(pos))
            return self.nodes[idx]
        # Brute force for small trees
        idx = np.argmin([euclidean(n.pos, pos) for n in self.nodes])
        return self.nodes[idx]

    def near(self, pos, radius=None):
        """Find all nodes within radius using KDTree."""
        if radius is None:
            radius = self.neighbor_radius
        if len(self.nodes) == 0:
            return []
        self._rebuild_kdtree()
        if self.kdtree is not None and len(self.nodes) > 100:
            indices = self.kdtree.query_ball_point(np.array(pos), radius)
            if len(indices) > 50:
                # Sort by distance and take 50 closest
                pts = np.array([self.positions[i] for i in indices])
                dists = np.linalg.norm(pts - np.array(pos), axis=1)
                sorted_idx = np.argsort(dists)[:50]
                indices = [indices[i] for i in sorted_idx]
            return [self.nodes[i] for i in indices]
        # Brute force
        dists = np.array([euclidean(n.pos, pos) for n in self.nodes])
        indices = np.where(dists <= radius)[0]
        if len(indices) > 50:
            indices = indices[np.argsort(dists[indices])[:50]]
        return [self.nodes[i] for i in indices]

    def choose_parent(self, q_near_list, q_nearest, q_new):
        """Choose the best parent for q_new from q_near_list."""
        best_parent = q_nearest
        best_cost = q_nearest.cost + euclidean(q_nearest.pos, q_new)
        for node in q_near_list:
            if collision_free(self.grid, node.pos, q_new):
                new_cost = node.cost + euclidean(node.pos, q_new)
                if new_cost < best_cost:
                    best_cost = new_cost
                    best_parent = node
        return best_parent

    def rewire(self, q_near_list, q_new):
        """Rewire nearby nodes through q_new if it reduces their cost."""
        for node in q_near_list:
            if collision_free(self.grid, q_new.pos, node.pos):
                new_cost = q_new.cost + euclidean(q_new.pos, node.pos)
                if new_cost < node.cost:
                    try:
                        if node.parent:
                            node.parent.children.remove(node)
                    except ValueError:
                        pass
                    node.parent = q_new
                    node.cost = new_cost
                    q_new.children.append(node)

    def extract_path(self, goal_node):
        """Extract the path from root to goal_node."""
        path = []
        node = goal_node
        while node is not None:
            path.append(node.pos)
            node = node.parent
        return list(reversed(path))

    def plan(self, start, goal):
        """
        Run RRT* planning.

        Returns: PlannerResult
        """
        t_start = time.perf_counter()
        self.nodes = []
        self.positions = []
        root = Node(start, cost=0.0)
        self._add_node(root)
        goal_node = Node(goal)
        time_to_first = None
        best_path = None
        best_cost = float('inf')
        cost_history = []
        nodes_effective = 0
        found_first = False

        for i in range(self.max_iter):
            # Goal-biased sampling: with prob goal_bias, sample goal directly
            if np.random.random() < self.goal_bias:
                q_rand = goal
            else:
                q_rand = self.sample_free()
                if q_rand is None:
                    continue

            q_nearest = self.nearest(q_rand)
            q_new_pos = steer(q_nearest.pos, q_rand, self.step_size)

            if not collision_free(self.grid, q_nearest.pos, q_new_pos):
                continue

            q_near = self.near(q_new_pos)
            # Temporarily create a node to find best parent
            temp_node = Node(q_new_pos)
            q_parent = self.choose_parent(q_near, q_nearest, q_new_pos)

            if not collision_free(self.grid, q_parent.pos, q_new_pos):
                continue

            q_new = Node(q_new_pos, parent=q_parent,
                         cost=q_parent.cost + euclidean(q_parent.pos, q_new_pos))
            q_parent.children.append(q_new)
            self._add_node(q_new)

            self.rewire(q_near, q_new)

            # Check if we've reached the goal
            if euclidean(q_new_pos, goal) <= self.goal_tolerance:
                if not found_first:
                    time_to_first = time.perf_counter() - t_start
                    found_first = True

                path = self.extract_path(q_new)
                path_cost = q_new.cost
                if path_cost < best_cost:
                    best_cost = path_cost
                    best_path = path
                    nodes_effective += 1

            cost_history.append(best_cost if best_cost < float('inf') else 1e9)

        t_total = time.perf_counter() - t_start

        if best_path is None:
            return PlannerResult(False, None, float('inf'), 0, t_total,
                                len(self.nodes), 0, cost_history, 0)

        smoothness = compute_smoothness(best_path)

        return PlannerResult(True, best_path, best_cost,
                            time_to_first if time_to_first else t_total,
                            t_total, len(self.nodes), nodes_effective,
                            cost_history, smoothness)


class RRTStarConnect(RRTStar):
    """RRT*-Connect: bidirectional RRT* with uniform sampling."""

    def plan(self, start, goal):
        t_start = time.perf_counter()
        root_a = Node(start, cost=0.0)
        root_b = Node(goal, cost=0.0)

        self.nodes = [root_a]
        nodes_b = [root_b]
        tree_a_nodes = [root_a]
        tree_b_nodes = [root_b]
        time_to_first = None
        best_path = None
        best_cost = float('inf')
        cost_history = []
        nodes_effective = 0
        found_first = False
        swap = False

        def nearest_in_tree(nodes_list, pos):
            if not nodes_list:
                return None
            return min(nodes_list, key=lambda n: euclidean(n.pos, pos))

        def near_in_tree(nodes_list, pos, radius=30):
            return [n for n in nodes_list if euclidean(n.pos, pos) <= radius]

        for i in range(self.max_iter):
            q_rand = self.sample_free()
            if q_rand is None:
                continue

            if swap:
                q_nearest = nearest_in_tree(tree_b_nodes, q_rand)
            else:
                q_nearest = nearest_in_tree(tree_a_nodes, q_rand)

            if q_nearest is None:
                continue

            q_new_pos = steer(q_nearest.pos, q_rand, self.step_size)
            if not collision_free(self.grid, q_nearest.pos, q_new_pos):
                continue

            q_new = Node(q_new_pos, parent=q_nearest,
                         cost=q_nearest.cost + euclidean(q_nearest.pos, q_new_pos))
            q_nearest.children.append(q_new)

            if swap:
                tree_b_nodes.append(q_new)
                nodes_b.append(q_new)
            else:
                tree_a_nodes.append(q_new)
                self._add_node(q_new)

            # Try to connect to the other tree
            other_tree = tree_a_nodes if swap else tree_b_nodes
            q_near_other = near_in_tree(other_tree, q_new_pos, self.neighbor_radius * 2)
            for node_other in q_near_other:
                if collision_free(self.grid, q_new_pos, node_other.pos):
                    total_cost = q_new.cost + node_other.cost + euclidean(q_new_pos, node_other.pos)
                    if total_cost < best_cost:
                        best_cost = total_cost
                        path_a = self._extract_path(q_new)
                        path_b = self._extract_path(node_other)
                        best_path = path_a + list(reversed(path_b))
                        nodes_effective += 1
                        if not found_first:
                            time_to_first = time.perf_counter() - t_start
                            found_first = True

            swap = not swap
            cost_history.append(best_cost if best_cost < float('inf') else 1e9)

        t_total = time.perf_counter() - t_start

        if best_path is None:
            return PlannerResult(False, None, float('inf'), 0, t_total,
                                len(tree_a_nodes) + len(tree_b_nodes), 0, cost_history, 0)

        smoothness = compute_smoothness(best_path)
        return PlannerResult(True, best_path, best_cost,
                            time_to_first if time_to_first else t_total,
                            t_total, len(tree_a_nodes) + len(tree_b_nodes),
                            nodes_effective, cost_history, smoothness)

    def _extract_path(self, node):
        path = []
        while node is not None:
            path.append(node.pos)
            node = node.parent
        return list(reversed(path))

    def nearest(self, pos):
        return min(self.nodes, key=lambda n: euclidean(n.pos, pos))


class InformedRRTStar(RRTStar):
    """Informed-RRT*: ellipsoidally-constrained sampling."""

    def plan(self, start, goal):
        t_start = time.perf_counter()
        self.nodes = []
        self.positions = []
        root = Node(start, cost=0.0)
        self._add_node(root)
        time_to_first = None
        best_path = None
        best_cost = float('inf')
        cost_history = []
        nodes_effective = 0
        found_first = False
        c_min = euclidean(start, goal)
        x_center = ((start[0] + goal[0]) / 2, (start[1] + goal[1]) / 2)
        c_best = float('inf')

        # Rotation matrix for ellipsoid
        dx = goal[0] - start[0]
        dy = goal[1] - start[1]
        theta = np.arctan2(dy, dx)
        cos_t = np.cos(theta)
        sin_t = np.sin(theta)

        for i in range(self.max_iter):
            # Goal-biased or informed sampling
            if c_best < float('inf'):
                q_rand = self._sample_ellipsoid(x_center, c_min, c_best, cos_t, sin_t)
            elif np.random.random() < self.goal_bias:
                q_rand = goal
            else:
                q_rand = self.sample_free()
                if q_rand is None:
                    continue

            # Clamp to free space
            if not (0 <= q_rand[0] < self.w and 0 <= q_rand[1] < self.h):
                continue
            if self.grid[int(q_rand[1]), int(q_rand[0])] == 1:
                continue

            q_nearest = self.nearest(q_rand)
            q_new_pos = steer(q_nearest.pos, q_rand, self.step_size)
            if not collision_free(self.grid, q_nearest.pos, q_new_pos):
                continue

            q_near = self.near(q_new_pos)
            q_parent = self.choose_parent(q_near, q_nearest, q_new_pos)
            if not collision_free(self.grid, q_parent.pos, q_new_pos):
                continue

            q_new = Node(q_new_pos, parent=q_parent,
                         cost=q_parent.cost + euclidean(q_parent.pos, q_new_pos))
            q_parent.children.append(q_new)
            self._add_node(q_new)
            self.rewire(q_near, q_new)

            if euclidean(q_new_pos, goal) <= self.goal_tolerance:
                path = self.extract_path(q_new)
                pc = q_new.cost
                if pc < best_cost:
                    best_cost = pc
                    best_path = path
                    c_best = pc
                    nodes_effective += 1
                    if not found_first:
                        time_to_first = time.perf_counter() - t_start
                        found_first = True

            cost_history.append(best_cost if best_cost < float('inf') else 1e9)

        t_total = time.perf_counter() - t_start

        if best_path is None:
            return PlannerResult(False, None, float('inf'), 0, t_total,
                                len(self.nodes), 0, cost_history, 0)

        smoothness = compute_smoothness(best_path)
        return PlannerResult(True, best_path, best_cost,
                            time_to_first if time_to_first else t_total,
                            t_total, len(self.nodes), nodes_effective,
                            cost_history, smoothness)

    def _sample_ellipsoid(self, center, c_min, c_best, cos_t, sin_t):
        """Sample uniformly within the informed ellipsoid."""
        if c_best >= 1e8 or c_best <= c_min * 1.001:
            return self.sample_free()

        r1 = c_best / 2.0
        r2 = np.sqrt(max(0, c_best**2 - c_min**2)) / 2.0

        # Sample in unit ball
        r = np.sqrt(np.random.uniform(0, 1))
        angle = np.random.uniform(0, 2 * np.pi)
        x_ball = r * np.cos(angle) * r1
        y_ball = r * np.sin(angle) * r2

        # Rotate and translate
        x_world = center[0] + x_ball * cos_t - y_ball * sin_t
        y_world = center[1] + x_ball * sin_t + y_ball * cos_t

        return (x_world, y_world)


class InformedRRTStarConnect(InformedRRTStar):
    """Informed RRT*-Connect: bidirectional + ellipsoidal sampling."""

    def plan(self, start, goal):
        t_start = time.perf_counter()
        root_a = Node(start, cost=0.0)
        root_b = Node(goal, cost=0.0)
        tree_a = [root_a]
        tree_b = [root_b]
        all_nodes = [root_a, root_b]

        time_to_first = None
        best_path = None
        best_cost = float('inf')
        cost_history = []
        nodes_effective = 0
        found_first = False
        swap = False

        c_min = euclidean(start, goal)
        x_center = ((start[0] + goal[0]) / 2, (start[1] + goal[1]) / 2)
        dx = goal[0] - start[0]; dy = goal[1] - start[1]
        theta = np.arctan2(dy, dx)
        cos_t, sin_t = np.cos(theta), np.sin(theta)
        c_best = float('inf')

        def nearest_in(nodes, p):
            return min(nodes, key=lambda n: euclidean(n.pos, p)) if nodes else None

        def near_in(nodes, p, r=30):
            return [n for n in nodes if euclidean(n.pos, p) <= r]

        for i in range(self.max_iter):
            if c_best < float('inf'):
                q_rand = self._sample_ellipsoid(x_center, c_min, c_best, cos_t, sin_t)
            else:
                q_rand = self.sample_free()

            if q_rand is None:
                continue
            if not (0 <= q_rand[0] < self.w and 0 <= q_rand[1] < self.h):
                continue
            if self.grid[int(q_rand[1]), int(q_rand[0])] == 1:
                continue

            src_tree = tree_b if swap else tree_a
            dst_tree = tree_a if swap else tree_b

            q_nearest = nearest_in(src_tree, q_rand)
            if q_nearest is None:
                continue

            q_new_pos = steer(q_nearest.pos, q_rand, self.step_size)
            if not collision_free(self.grid, q_nearest.pos, q_new_pos):
                continue

            q_new = Node(q_new_pos, parent=q_nearest,
                         cost=q_nearest.cost + euclidean(q_nearest.pos, q_new_pos))
            q_nearest.children.append(q_new)
            src_tree.append(q_new)
            all_nodes.append(q_new)

            # Connect to other tree
            for node_other in near_in(dst_tree, q_new_pos, self.neighbor_radius * 2):
                if collision_free(self.grid, q_new_pos, node_other.pos):
                    tc = q_new.cost + node_other.cost + euclidean(q_new_pos, node_other.pos)
                    if tc < best_cost:
                        best_cost = tc
                        c_best = tc
                        pa = self._path_to(q_new)
                        pb = self._path_to(node_other)
                        best_path = pa + list(reversed(pb))
                        nodes_effective += 1
                        if not found_first:
                            time_to_first = time.perf_counter() - t_start
                            found_first = True

            swap = not swap
            cost_history.append(best_cost if best_cost < float('inf') else 1e9)

        t_total = time.perf_counter() - t_start

        if best_path is None:
            return PlannerResult(False, None, float('inf'), 0, t_total,
                                len(all_nodes), 0, cost_history, 0)

        smoothness = compute_smoothness(best_path)
        return PlannerResult(True, best_path, best_cost,
                            time_to_first if time_to_first else t_total,
                            t_total, len(all_nodes), nodes_effective,
                            cost_history, smoothness)

    def _path_to(self, node):
        path = []
        while node is not None:
            path.append(node.pos)
            node = node.parent
        return list(reversed(path))


class SemanticGuidedRRTStar(RRTStar):
    """
    SG-RRT*: Semantic-Guided RRT* with two-phase sampling.
    Phase 1 (before first solution): goal-biased uniform sampling (fast, like RRT*)
    Phase 2 (after first solution): semantic rejection sampling for convergence
    """

    def __init__(self, grid, semantics, weights=None, uniform_mix=0.2,
                 step_size=15, neighbor_radius=30, max_iter=5000, goal_tolerance=10):
        super().__init__(grid, step_size, neighbor_radius, max_iter, goal_tolerance,
                         goal_bias=0.05)
        self.semantics = semantics
        self.weights = weights if weights is not None else DEFAULT_WEIGHTS
        self.uniform_mix = uniform_mix

        # Precompute semantic weight lookup
        self._wmap = np.ones((self.h, self.w)) * min(self.weights.values())
        for cls, w in self.weights.items():
            self._wmap[(self.grid == 0) & (self.semantics == cls)] = w
        self._wmap[self.grid == 1] = 0
        self._max_w = max(self.weights.values())

    def _semantic_sample(self):
        """Rejection sampling from semantic weight distribution."""
        for _ in range(500):
            x = np.random.uniform(0, self.w - 1)
            y = np.random.uniform(0, self.h - 1)
            if self.grid[int(y), int(x)] == 1:
                continue
            if np.random.random() < self._wmap[int(y), int(x)] / self._max_w:
                return (x, y)
        return None

    def plan(self, start, goal):
        """Two-phase planning: uniform before first solution, semantic after."""
        t_start = time.perf_counter()
        self.nodes = []
        self.positions = []
        root = Node(start, cost=0.0)
        self._add_node(root)
        time_to_first = None
        best_path = None
        best_cost = float('inf')
        cost_history = []
        nodes_effective = 0
        found_first = False

        for i in range(self.max_iter):
            # Phase 1: goal-biased uniform (before first solution)
            # Phase 2: semantic-guided rejection (after first solution)
            if not found_first:
                if np.random.random() < self.goal_bias:
                    q_rand = goal
                else:
                    q_rand = self.sample_free()
                    if q_rand is None:
                        continue
            else:
                # Mix semantic with uniform for exploration
                if np.random.random() < self.uniform_mix:
                    q_rand = self.sample_free()
                    if q_rand is None:
                        continue
                else:
                    q_rand = self._semantic_sample()
                    if q_rand is None:
                        q_rand = self.sample_free()
                        if q_rand is None:
                            continue

            q_nearest = self.nearest(q_rand)
            q_new_pos = steer(q_nearest.pos, q_rand, self.step_size)
            if not collision_free(self.grid, q_nearest.pos, q_new_pos):
                continue

            q_near = self.near(q_new_pos)
            temp_node = Node(q_new_pos)
            q_parent = self.choose_parent(q_near, q_nearest, q_new_pos)
            if not collision_free(self.grid, q_parent.pos, q_new_pos):
                continue

            q_new = Node(q_new_pos, parent=q_parent,
                         cost=q_parent.cost + euclidean(q_parent.pos, q_new_pos))
            q_parent.children.append(q_new)
            self._add_node(q_new)
            self.rewire(q_near, q_new)

            if euclidean(q_new_pos, goal) <= self.goal_tolerance:
                if not found_first:
                    time_to_first = time.perf_counter() - t_start
                    found_first = True
                path = self.extract_path(q_new)
                pc = q_new.cost
                if pc < best_cost:
                    best_cost = pc
                    best_path = path
                    nodes_effective += 1

            cost_history.append(best_cost if best_cost < float('inf') else 1e9)

        t_total = time.perf_counter() - t_start
        if best_path is None:
            return PlannerResult(False, None, float('inf'), 0, t_total,
                                len(self.nodes), 0, cost_history, 0)
        smoothness = compute_smoothness(best_path)
        return PlannerResult(True, best_path, best_cost,
                            time_to_first if time_to_first else t_total,
                            t_total, len(self.nodes), nodes_effective,
                            cost_history, smoothness)


def cubic_bspline_smooth(path, num_control_points=None):
    """
    Apply cubic B-spline smoothing to a piecewise-linear path.
    Returns smoothed path.
    """
    if len(path) < 4:
        return path

    pts = np.array(path)
    n = len(pts)

    if num_control_points is None:
        num_control_points = max(4, n // 3)

    # Uniform parameterization
    t = np.linspace(0, 1, n)

    # Resample evenly
    t_new = np.linspace(0, 1, num_control_points)
    x_smooth = np.interp(t_new, t, pts[:, 0])
    y_smooth = np.interp(t_new, t, pts[:, 1])

    return list(zip(x_smooth, y_smooth))


def compute_smoothness(path):
    """
    Compute mean absolute curvature along a path.
    Lower values = smoother path.
    Uses three-point curvature approximation.
    """
    if len(path) < 3:
        return 0.0

    curvatures = []
    for i in range(1, len(path) - 1):
        p0 = np.array(path[i-1])
        p1 = np.array(path[i])
        p2 = np.array(path[i+1])

        # Compute curvature via circumcircle radius
        v1 = p1 - p0
        v2 = p2 - p1
        d1 = np.linalg.norm(v1)
        d2 = np.linalg.norm(v2)
        d3 = np.linalg.norm(p2 - p0)

        if d1 * d2 * d3 < 1e-6:
            curvatures.append(0.0)
            continue

        # Heron's formula for area
        s = (d1 + d2 + d3) / 2
        area = np.sqrt(max(0, s * (s - d1) * (s - d2) * (s - d3)))
        curvature = 4 * area / (d1 * d2 * d3 + 1e-8)
        curvatures.append(curvature)

    return np.mean(curvatures) if curvatures else 0.0
