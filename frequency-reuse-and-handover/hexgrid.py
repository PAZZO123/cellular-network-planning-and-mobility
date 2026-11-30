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


def hex_corners(x, y, R):
    """The six corner points of a pointy-top hexagon centred at (x, y)."""
    return [(x + R * math.cos(math.radians(60 * k - 30)), y + R * math.sin(math.radians(60 * k - 30))) for k in range(6)]
