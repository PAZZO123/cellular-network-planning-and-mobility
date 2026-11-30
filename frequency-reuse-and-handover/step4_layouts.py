"""
Step 4: for N = 1, 3, 4 and 7, generate a layout covering at least two rings of
clusters and label every hexagon's frequency group (using the step 3 function).

Run:  python step4_layouts.py
"""
from collections import Counter

from hexgrid import base_cluster, layout, tiling_vectors

for N in (1, 3, 4, 7):
    cells = layout(N, cluster_rings=2)
    counts = Counter(cells.values())
    a, b = tiling_vectors(N)
    print(f"N = {N}:  base cluster {base_cluster(N)}")
    print(f"        clusters placed at m*a + n*b with a = {a}, b = {b}: 1 + 6 + 12 = 19 clusters")
    print(f"        {len(cells)} cells = 19 x {N};  cells per group: {dict(sorted(counts.items()))}")
    print(f"        every group used equally often: {len(set(counts.values())) == 1}\n")
