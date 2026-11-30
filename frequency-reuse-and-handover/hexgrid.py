"""
Hexagonal cell geometry, shared by every step of the frequency-reuse planner.

Coordinates
-----------
Each cell is identified by AXIAL coordinates (q, r): two integers that say
"how many steps along the q direction, then how many along the r direction"
from the centre cell (0, 0). A third coordinate s = -q - r is implied, which
makes distances easy:

    ring number (hex distance from the centre) = max(|q|, |r|, |s|)

Cells are drawn "pointy-top" (a corner points up). For a cell radius R
(centre to corner), the centre of cell (q, r) on the page is

    x = R * sqrt(3) * (q + r / 2)
    y = R * 1.5 * r

so neighbouring centres are always sqrt(3) * R apart.
"""
import math

# The six axial steps to the neighbours of any cell.
NEIGHBOUR_STEPS = [(1, 0), (1, -1), (0, -1), (-1, 0), (-1, 1), (0, 1)]


def ring_of(q, r):
    """Hex distance of cell (q, r) from the centre cell."""
    return max(abs(q), abs(r), abs(-q - r))


def cells_within(rings):
    """Axial coordinates of every cell up to `rings` rings from the centre (centre = ring 0)."""
    return [(q, r) for q in range(-rings, rings + 1) for r in range(-rings, rings + 1) if ring_of(q, r) <= rings]


def axial_to_xy(q, r, R):
    """Page coordinates of the centre of cell (q, r) for cell radius R."""
    return R * math.sqrt(3) * (q + r / 2), R * 1.5 * r


def hex_centers(rings, R):
    """Step 2 of the procedure: centre coordinates of all cells in `rings` rings around the origin.
    Returns a list of (q, r, x, y)."""
    return [(q, r, *axial_to_xy(q, r, R)) for q, r in cells_within(rings)]


# ---------------------------------------------------------------- frequency groups (step 3)
#
# How to find the nearest cell that reuses YOUR frequencies (the classic rule):
#   walk i cells in a straight line, turn 60 degrees counter-clockwise, walk j more cells.
# A cluster then holds N = i^2 + i*j + j^2 cells.
#
# In axial coordinates "i steps along q, then j steps along the 60-degree-rotated direction"
# is simply the vector a = (i, j). Rotating it by another 60 degrees gives b = (-j, i + j).
# The co-channel cells of the centre are exactly the cells m*a + n*b (m, n any integers),
# so two cells share a frequency group when their difference is such a combination.

def ij_for(N):
    """Smallest (i, j) with i >= j >= 0 and i^2 + i*j + j^2 == N, or None if N can't tile a hex grid."""
    for i in range(0, N + 1):
        for j in range(0, i + 1):
            if i * i + i * j + j * j == N:
                return i, j
    return None


def valid_cluster_sizes(limit):
    """All N <= limit that tile a hexagonal grid exactly (1, 3, 4, 7, 9, 12, 13, ...)."""
    return [n for n in range(1, limit + 1) if ij_for(n)]


def tiling_vectors(N):
    """The two co-channel offset vectors a, b (axial) for cluster size N."""
    i, j = ij_for(N)
    return (i, j), (-j, i + j)


def _class_key(q, r, N):
    """Which co-channel class (q, r) belongs to: writes (q, r) in the basis (a, b),
    multiplies by N to stay in integers, and reduces mod N."""
    i, j = ij_for(N)
    return (((i + j) * q + j * r) % N, (-j * q + i * r) % N)


_label_cache = {}


def frequency_group(q, r, N):
    """Step 3: frequency-group label 1..N for cell (q, r) in a cluster of size N.
    Labels are numbered outward from the centre cell (which is group 1)."""
    if N not in _label_cache:
        if not ij_for(N):
            raise ValueError(f"N = {N} is not of the form i^2 + ij + j^2")
        labels, rings = {}, 1
        while len(labels) < N:                      # look far enough out to meet every class once
            for cq, cr in sorted(cells_within(rings), key=lambda c: (ring_of(*c), math.atan2(*axial_to_xy(c[0], c[1], 1)[::-1]))):
                labels.setdefault(_class_key(cq, cr, N), len(labels) + 1)
            rings += 1
        _label_cache[N] = labels
    return _label_cache[N][_class_key(q, r, N)]


# ---------------------------------------------------------------- whole layouts (step 4)

def base_cluster(N):
    """One cluster: for each frequency group, the cell of that group closest to the centre.
    Together these N cells use every frequency exactly once."""
    best = {}
    for q, r in cells_within(N + 1):
        d = math.dist((0, 0), axial_to_xy(q, r, 1))
        g = frequency_group(q, r, N)
        if g not in best or d < best[g][0] - 1e-9:
            best[g] = (d, (q, r))
    return [best[g][1] for g in sorted(best)]


def layout(N, cluster_rings=2):
    """Step 4: cells covering `cluster_rings` rings of clusters around a centre cluster.
    The cluster copies sit at m*a + n*b; the a/b lattice is itself hexagonal, so 'rings of
    clusters' are counted with the same ring rule as cells. Returns {(q, r): group}."""
    a, b = tiling_vectors(N)
    cells = {}
    for m, n in cells_within(cluster_rings):
        oq, orr = m * a[0] + n * b[0], m * a[1] + n * b[1]
        for q, r in base_cluster(N):
            cells[(q + oq, r + orr)] = frequency_group(q + oq, r + orr, N)
    return cells


def hex_corners(x, y, R):
    """The six corner points of a pointy-top hexagon centred at (x, y)."""
    return [(x + R * math.cos(math.radians(60 * k - 30)), y + R * math.sin(math.radians(60 * k - 30))) for k in range(6)]
