"""
Industrial workspace maps with semantic class annotations.
Each map is a 2D grid where each cell has:
  - occupancy: 0=free, 1=obstacle
  - semantic_class: 0=Corridor, 1=Equipment, 2=Forbidden, 3=Goal-Area
"""
import numpy as np
from dataclasses import dataclass
from typing import List, Tuple

@dataclass
class SemanticMap:
    """A workspace map with semantic class annotations."""
    name: str
    grid: np.ndarray          # 500x500, 0=free, 1=obstacle
    semantics: np.ndarray     # 500x500, semantic class labels
    start_goal_pairs: List[Tuple[Tuple[int,int], Tuple[int,int]]]
    description: str

# Semantic class constants
CORRIDOR = 0
EQUIPMENT = 1
FORBIDDEN = 2
GOAL_AREA = 3

CLASS_NAMES = {0: 'Corridor', 1: 'Equipment', 2: 'Forbidden', 3: 'Goal-Area'}

# Sampling weights per class
DEFAULT_WEIGHTS = {CORRIDOR: 10.0, GOAL_AREA: 5.0, EQUIPMENT: 2.0, FORBIDDEN: 0.1}


def _add_rect(map_grid, sem_grid, x, y, w, h, occ_val=1, sem_val=EQUIPMENT):
    """Add a rectangular region to the map."""
    map_grid[y:y+h, x:x+w] = occ_val
    sem_grid[y:y+h, x:x+w] = sem_val


def _add_corridor(sem_grid, x, y, w, h):
    """Mark a region as corridor (free space, no obstacle change needed)."""
    sem_grid[y:y+h, x:x+w] = CORRIDOR


def _add_forbidden(map_grid, sem_grid, x, y, w, h):
    """Add a forbidden zone (still free space but restricted)."""
    _add_rect(map_grid, sem_grid, x, y, w, h, occ_val=0, sem_val=FORBIDDEN)

def _add_goal_zone(sem_grid, x, y, w, h):
    """Mark a region as goal area (free space, high sampling preference)."""
    sem_grid[y:y+h, x:x+w] = GOAL_AREA

def _add_equipment_zone(map_grid, sem_grid, x, y, w, h):
    """Add an equipment zone (free space but deprioritized for sampling)."""
    _add_rect(map_grid, sem_grid, x, y, w, h, occ_val=0, sem_val=EQUIPMENT)


def create_map1_simple_warehouse():
    """
    Map 1 — Simple Warehouse: Open space with storage rack rows forming parallel corridors.
    Complexity: Low. Size: 500x500.
    """
    SIZE = 500
    grid = np.zeros((SIZE, SIZE), dtype=np.uint8)
    sem = np.full((SIZE, SIZE), CORRIDOR, dtype=np.uint8)

    # Outer walls
    grid[0:5, :] = 1; grid[-5:, :] = 1; grid[:, 0:5] = 1; grid[:, -5:] = 1
    sem[0:5, :] = FORBIDDEN; sem[-5:, :] = FORBIDDEN
    sem[:, 0:5] = FORBIDDEN; sem[:, -5:] = FORBIDDEN

    # Storage racks as equipment zones (horizontal rows)
    rack_positions = [80, 160, 240, 320, 400]
    for y_center in rack_positions:
        _add_rect(grid, sem, 30, y_center-12, 200, 24, occ_val=1, sem_val=EQUIPMENT)
        _add_rect(grid, sem, 270, y_center-12, 200, 24, occ_val=1, sem_val=EQUIPMENT)

    # Vertical corridors
    _add_corridor(sem, 230, 20, 40, 460)

    start_goal_pairs = [
        ((20, 20), (470, 470)),
        ((20, 250), (470, 250)),
        ((20, 470), (470, 20)),
        ((250, 20), (250, 470)),
        ((20, 130), (470, 380)),
        ((20, 50), (380, 50)),
        ((120, 20), (120, 470)),
        ((450, 20), (50, 470)),
        ((20, 380), (470, 130)),
        ((300, 20), (200, 470)),
    ]

    return SemanticMap("Map1_SimpleWarehouse", grid, sem, start_goal_pairs,
                       "Open space with storage rack rows forming parallel corridors")


def create_map2_manufacturing_cell():
    """
    Map 2 — Manufacturing Cell: Workstations around a central corridor loop.
    Complexity: Medium.
    """
    SIZE = 500
    grid = np.zeros((SIZE, SIZE), dtype=np.uint8)
    sem = np.full((SIZE, SIZE), CORRIDOR, dtype=np.uint8)

    # Outer walls
    grid[0:5, :] = 1; grid[-5:, :] = 1; grid[:, 0:5] = 1; grid[:, -5:] = 1
    sem[0:5, :] = FORBIDDEN; sem[-5:, :] = FORBIDDEN
    sem[:, 0:5] = FORBIDDEN; sem[:, -5:] = FORBIDDEN

    # Central open area (goal area)
    _add_corridor(sem, 180, 180, 140, 140)

    # Four workstations around the center
    ws_configs = [
        (100, 80, 100, 80),    # top-left
        (300, 80, 100, 80),    # top-right
        (100, 340, 100, 80),   # bottom-left
        (300, 340, 100, 80),   # bottom-right
    ]
    for x, y, w, h in ws_configs:
        _add_rect(grid, sem, x, y, w, h, occ_val=1, sem_val=EQUIPMENT)
        # Add surrounding equipment zone
        _add_rect(grid, sem, x-15, y-15, w+30, h+30, occ_val=0, sem_val=EQUIPMENT)
        _add_rect(grid, sem, x, y, w, h, occ_val=1, sem_val=EQUIPMENT)  # re-draw obstacle

    # Doorways (keep as corridor)
    door_configs = [(175, 240, 50, 20), (275, 240, 50, 20)]
    for x, y, w, h in door_configs:
        _add_corridor(sem, x, y, w, h)

    # Special equipment in corners
    _add_rect(grid, sem, 60, 60, 30, 30, occ_val=1, sem_val=FORBIDDEN)
    _add_rect(grid, sem, 410, 60, 30, 30, occ_val=1, sem_val=FORBIDDEN)

    start_goal_pairs = [
        ((10, 10), (480, 480)),
        ((10, 250), (480, 250)),
        ((10, 480), (480, 10)),
        ((250, 10), (250, 480)),
        ((10, 100), (400, 400)),
        ((50, 480), (450, 50)),
        ((480, 480), (10, 10)),
        ((480, 250), (10, 250)),
        ((100, 10), (400, 480)),
        ((200, 10), (300, 480)),
    ]

    return SemanticMap("Map2_ManufacturingCell", grid, sem, start_goal_pairs,
                       "Workstations around a central corridor loop")


def create_map3_multiroom_factory():
    """
    Map 3 — Multi-Room Factory: Partitioned rooms connected by narrow doorways.
    Complexity: Medium-High.
    """
    SIZE = 500
    grid = np.zeros((SIZE, SIZE), dtype=np.uint8)
    sem = np.full((SIZE, SIZE), CORRIDOR, dtype=np.uint8)

    # Outer walls
    grid[0:5, :] = 1; grid[-5:, :] = 1; grid[:, 0:5] = 1; grid[:, -5:] = 1
    sem[0:5, :] = FORBIDDEN; sem[-5:, :] = FORBIDDEN
    sem[:, 0:5] = FORBIDDEN; sem[:, -5:] = FORBIDDEN

    # Room partitions (walls)
    # Vertical walls
    for vx in [170, 330]:
        grid[40:220, vx:vx+10] = 1
        grid[280:460, vx:vx+10] = 1
        sem[40:220, vx:vx+10] = FORBIDDEN
        sem[280:460, vx:vx+10] = FORBIDDEN

    # Horizontal walls
    for hy in [240, 260]:
        grid[hy:hy+10, 40:170] = 1
        grid[hy:hy+10, 330:460] = 1
        sem[hy:hy+10, 40:170] = FORBIDDEN
        sem[hy:hy+10, 330:460] = FORBIDDEN

    # Doorways (clear the wall)
    doorways = [(170, 140, 10, 30), (170, 350, 10, 30),
                (330, 140, 10, 30), (330, 350, 10, 30),
                (100, 240, 30, 10), (370, 240, 30, 10),
                (100, 260, 30, 10), (370, 260, 30, 10)]
    for dx, dy, dw, dh in doorways:
        grid[dy:dy+dh, dx:dx+dw] = 0
        _add_corridor(sem, dx, dy, dw, dh)

    # Equipment in rooms
    equip_positions = [(60, 60, 70, 60), (60, 370, 70, 60),
                       (370, 60, 70, 60), (370, 370, 70, 60),
                       (200, 90, 100, 50), (200, 370, 100, 50)]
    for ex, ey, ew, eh in equip_positions:
        _add_rect(grid, sem, ex, ey, ew, eh, occ_val=1, sem_val=EQUIPMENT)

    # Forbidden central region
    _add_rect(grid, sem, 220, 220, 60, 60, occ_val=0, sem_val=FORBIDDEN)

    start_goal_pairs = [
        ((15, 15), (475, 475)),
        ((15, 250), (475, 250)),
        ((15, 475), (250, 250)),
        ((250, 15), (250, 475)),
        ((50, 50), (400, 400)),
        ((400, 50), (50, 400)),
        ((50, 475), (400, 15)),
        ((475, 15), (15, 475)),
        ((120, 190), (380, 310)),
        ((380, 50), (120, 450)),
    ]

    return SemanticMap("Map3_MultiRoomFactory", grid, sem, start_goal_pairs,
                       "Partitioned rooms connected by narrow doorways")


def create_map4_restricted_zone_plant():
    """
    Map 4 — Restricted-Zone Plant: Large floor with explicit forbidden safety zones.
    Complexity: High.
    """
    SIZE = 500
    grid = np.zeros((SIZE, SIZE), dtype=np.uint8)
    sem = np.full((SIZE, SIZE), CORRIDOR, dtype=np.uint8)

    # Outer walls
    grid[0:5, :] = 1; grid[-5:, :] = 1; grid[:, 0:5] = 1; grid[:, -5:] = 1
    sem[0:5,:] = FORBIDDEN; sem[-5:,:] = FORBIDDEN; sem[:,0:5] = FORBIDDEN; sem[:,-5:] = FORBIDDEN

    # Heavy machinery — forbidden zones (free space but restricted)
    forbidden_zones = [
        (100, 100, 80, 60),
        (320, 100, 80, 60),
        (100, 340, 80, 60),
        (320, 340, 80, 60),
        (220, 200, 60, 100),
    ]
    for fx, fy, fw, fh in forbidden_zones:
        _add_rect(grid, sem, fx, fy, fw, fh, occ_val=0, sem_val=FORBIDDEN)
        # Obstacle border around forbidden zone
        grid[fy-2:fy, fx-2:fx+fw+2] = 1
        grid[fy+fh:fy+fh+2, fx-2:fx+fw+2] = 1
        grid[fy:fy+fh, fx-2:fx] = 1
        grid[fy:fy+fh, fx+fw:fx+fw+2] = 1

    # Equipment lines (conveyor belts)
    for y_pos in [80, 420]:
        _add_rect(grid, sem, 150, y_pos-5, 200, 10, occ_val=1, sem_val=EQUIPMENT)

    # Goal area platforms
    goal_areas = [(30, 30, 60, 60), (410, 410, 60, 60)]
    for gx, gy, gw, gh in goal_areas:
        _add_corridor(sem, gx, gy, gw, gh)

    start_goal_pairs = [
        ((10, 10), (480, 480)),
        ((10, 250), (480, 250)),
        ((10, 480), (480, 10)),
        ((50, 180), (450, 320)),
        ((450, 50), (50, 450)),
        ((250, 10), (250, 480)),
        ((480, 10), (10, 480)),
        ((50, 50), (430, 430)),
        ((10, 400), (480, 100)),
        ((350, 480), (150, 20)),
    ]

    return SemanticMap("Map4_RestrictedZonePlant", grid, sem, start_goal_pairs,
                       "Large floor with explicit forbidden safety zones")


def create_map5_complex_industrial():
    """
    Map 5 — Complex Industrial: Dense layout combining all features.
    Complexity: High.
    """
    SIZE = 500
    grid = np.zeros((SIZE, SIZE), dtype=np.uint8)
    sem = np.full((SIZE, SIZE), CORRIDOR, dtype=np.uint8)

    # Outer walls
    grid[0:5,:] = 1; grid[-5:,:] = 1; grid[:,0:5] = 1; grid[:,-5:] = 1
    sem[0:5,:] = FORBIDDEN; sem[-5:,:] = FORBIDDEN; sem[:,0:5] = FORBIDDEN; sem[:,-5:] = FORBIDDEN

    # Central corridor loop
    _add_corridor(sem, 150, 150, 200, 200)

    # Four major equipment clusters at corners of the loop
    equip_configs = [
        (60, 50, 70, 80),     # top-left cluster
        (370, 50, 70, 80),    # top-right cluster
        (60, 370, 70, 80),    # bottom-left cluster
        (370, 370, 70, 80),   # bottom-right cluster
    ]
    for ex, ey, ew, eh in equip_configs:
        _add_rect(grid, sem, ex, ey, ew, eh, occ_val=1, sem_val=EQUIPMENT)
        # Buffer zone
        _add_rect(grid, sem, ex-10, ey-10, ew+20, eh+20, occ_val=0, sem_val=EQUIPMENT)
        _add_rect(grid, sem, ex, ey, ew, eh, occ_val=1, sem_val=EQUIPMENT)

    # Forbidden zones (safety areas around heavy machinery)
    forbidden_zones = [(200, 50, 100, 30), (200, 420, 100, 30),
                       (50, 200, 30, 100), (420, 200, 30, 100)]
    for fz in forbidden_zones:
        _add_rect(grid, sem, *fz, occ_val=1, sem_val=FORBIDDEN)

    # Narrow passage equipment
    _add_rect(grid, sem, 130, 240, 70, 20, occ_val=1, sem_val=EQUIPMENT)
    _add_rect(grid, sem, 300, 240, 70, 20, occ_val=1, sem_val=EQUIPMENT)

    # Internal walls
    grid[130:135, 130:370] = 1; sem[130:135, 130:370] = FORBIDDEN
    grid[365:370, 130:370] = 1; sem[365:370, 130:370] = FORBIDDEN

    # Doorways
    for dx in [200, 280]:
        grid[130:135, dx:dx+20] = 0; _add_corridor(sem, dx, 130, 20, 5)
        grid[365:370, dx:dx+20] = 0; _add_corridor(sem, dx, 365, 20, 5)

    # Goal area
    _add_corridor(sem, 220, 220, 60, 60)

    start_goal_pairs = [
        ((10, 10), (480, 480)),
        ((10, 250), (480, 250)),
        ((10, 480), (480, 10)),
        ((480, 480), (10, 10)),
        ((50, 150), (450, 350)),
        ((250, 10), (250, 480)),
        ((450, 10), (50, 480)),
        ((10, 350), (480, 150)),
        ((100, 480), (400, 20)),
        ((300, 480), (200, 20)),
    ]

    return SemanticMap("Map5_ComplexIndustrial", grid, sem, start_goal_pairs,
                       "Dense layout combining all features")


def _enrich_semantics(smap):
    """Post-process a map to add rich semantic annotations.
    Marks:
    - Goal areas (radius around each goal)
    - Equipment zones (areas near obstacles)
    - Forbidden zones (narrow passages, wall-adjacent areas)
    - Corridors everywhere else (default)
    """
    grid, sem = smap.grid, smap.semantics
    h, w = grid.shape

    # 1. Mark goal areas (circle around each goal position)
    for (gx, gy), _ in smap.start_goal_pairs:
        for dy in range(-15, 16):
            for dx in range(-15, 16):
                if dx*dx + dy*dy <= 225:  # radius 15
                    nx, ny = gx + dx, gy + dy
                    if 0 <= nx < w and 0 <= ny < h and grid[ny, nx] == 0:
                        sem[ny, nx] = GOAL_AREA

    # 2. Semantic zone assignment by distance to nearest obstacle
    from scipy.ndimage import distance_transform_edt, uniform_filter
    dist_to_obs = distance_transform_edt(grid == 0)

    # Forbidden: very close to obstacles (dist < 3) or in dense obstacle clusters
    dense_mask = uniform_filter((grid == 1).astype(float), size=25) > 0.3
    forb_mask = ((dist_to_obs < 4) | dense_mask) & (grid == 0) & (sem != GOAL_AREA)
    sem[forb_mask] = FORBIDDEN

    # Equipment: medium distance from obstacles (3-12 cells away)
    equip_mask = (dist_to_obs >= 4) & (dist_to_obs < 15) & (grid == 0) & (sem == CORRIDOR)
    sem[equip_mask] = EQUIPMENT

    return smap


def get_all_maps():
    """Return all five semantic maps with rich annotations."""
    maps = [
        create_map1_simple_warehouse(),
        create_map2_manufacturing_cell(),
        create_map3_multiroom_factory(),
        create_map4_restricted_zone_plant(),
        create_map5_complex_industrial(),
    ]
    return [_enrich_semantics(m) for m in maps]


def visualize_map(smap: SemanticMap, ax=None):
    """Visualize a semantic map with color coding."""
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches

    SIZE = smap.grid.shape[0]

    # Build RGB image
    img = np.ones((SIZE, SIZE, 3))
    colors = {
        CORRIDOR:  [0.2, 0.8, 0.2],    # Green
        EQUIPMENT: [1.0, 0.8, 0.2],    # Yellow/Amber
        FORBIDDEN: [1.0, 0.2, 0.2],    # Red
        GOAL_AREA: [0.2, 0.4, 1.0],    # Blue
    }

    for cls, color in colors.items():
        yy, xx = np.where((smap.grid == 0) & (smap.semantics == cls))
        img[yy, xx] = color

    # Obstacles in dark gray
    img[smap.grid == 1] = [0.3, 0.3, 0.3]

    if ax is not None:
        ax.imshow(img, origin='upper')
        ax.set_title(smap.name.replace('_', ' '))
        ax.axis('off')

        # Legend
        legend_patches = [
            mpatches.Patch(color=colors[CORRIDOR], label='Corridor'),
            mpatches.Patch(color=colors[EQUIPMENT], label='Equipment'),
            mpatches.Patch(color=colors[FORBIDDEN], label='Forbidden'),
            mpatches.Patch(color=colors[GOAL_AREA], label='Goal Area'),
            mpatches.Patch(color=[0.3, 0.3, 0.3], label='Obstacle'),
        ]
        ax.legend(handles=legend_patches, loc='upper right',
                  fontsize=6, ncol=5, framealpha=0.8)

    return img
