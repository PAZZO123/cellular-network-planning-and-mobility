"""
Step 6: for each N compute Q = sqrt(3N) and print a summary table of N, Q, and
the number of distinct frequency groups visible in the step 4 layout.

Two extra columns help read the trade-off:
  D (R = 1 km)       how far away the nearest same-frequency cell is
  share of spectrum   each cell gets 1/N of all channels (more N = fewer channels per cell)

Run:  python step6_q_table.py [--radius 1.0]
Output: printed table + figures/step6_q_table.csv
"""
import argparse
import csv
import math
import os

from hexgrid import ij_for, layout

ap = argparse.ArgumentParser()
ap.add_argument("--radius", type=float, default=1.0, help="cell radius R in km")
args = ap.parse_args()

rows = []
for N in (1, 3, 4, 7):
    cells = layout(N, cluster_rings=2)
    i, j = ij_for(N)
    Q = math.sqrt(3 * N)
    rows.append({"N": N, "i": i, "j": j, "Q": round(Q, 3), "D_km": round(Q * args.radius, 3),
                 "groups_visible": len(set(cells.values())), "cells_in_layout": len(cells),
                 "spectrum_share_per_cell": f"1/{N} = {100 / N:.0f}%"})

head = f"{'N':>3} {'i':>2} {'j':>2} {'Q = sqrt(3N)':>13} {'D (R=' + str(args.radius) + ' km)':>14} {'groups visible':>15} {'cells':>6} {'spectrum per cell':>18}"
print(head); print("-" * len(head))
for r in rows:
    print(f"{r['N']:>3} {r['i']:>2} {r['j']:>2} {r['Q']:>13.3f} {r['D_km']:>11.3f} km {r['groups_visible']:>15} {r['cells_in_layout']:>6} {r['spectrum_share_per_cell']:>18}")

os.makedirs("figures", exist_ok=True)
out = os.path.join("figures", "step6_q_table.csv")
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(f"\nSaved {out}")
print("\nReading it: as N grows, Q (and the distance D to the nearest same-frequency cell) grows,")
print("so interference falls, but each cell gets a smaller share of the spectrum, so capacity falls.")
