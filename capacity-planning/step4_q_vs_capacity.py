"""
Step 4: compute Q = sqrt(3N) for each N and present it ALONGSIDE capacity, so the
interference-versus-capacity trade-off is visible in one place. The hexagon layouts
from the frequency-reuse project illustrate the spacing.

S/I (signal-to-interference) turns Q into something we can judge: is this N usable?

Run:  python step4_q_vs_capacity.py
Output: printed table + figures/step4_capacity_vs_q.png
"""
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon

import config as cfg
from capacity import plan

# reuse the hexagon geometry written for the frequency-reuse project
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frequency-reuse-and-handover"))
from hexgrid import axial_to_xy, cells_within, frequency_group, hex_corners  # noqa: E402

rows = [plan(cfg.TOTAL_SPECTRUM_MHZ, cfg.CHANNEL_BANDWIDTH_KHZ, N, cfg.COVERAGE_AREA_KM2, cfg.CELL_RADIUS_KM) for N in cfg.CANDIDATE_N]
print(f"{'N':>3} {'capacity':>10} {'vs N=7':>7} {'Q = sqrt(3N)':>13} {'D (km)':>7} {'S/I (n=4)':>10}  usable (>= {cfg.MIN_SIR_DB:g} dB)?")
for r in rows:
    ok = "yes" if r["SIR_dB"] >= cfg.MIN_SIR_DB else "no"
    print(f"{r['N']:>3} {r['capacity']:>10,} {r['capacity'] / rows[-1]['capacity']:>6.2f}x {r['Q']:>13.2f} {r['D_km']:>7.2f} {r['SIR_dB']:>8.1f} dB  {ok}")
best = max((r for r in rows if r["SIR_dB"] >= cfg.MIN_SIR_DB), key=lambda r: r["capacity"])
print(f"\nHighest capacity that still meets {cfg.MIN_SIR_DB:g} dB: N = {best['N']} -> {best['capacity']:,} simultaneous calls in Kigali.")
print("Smaller N packs same-frequency cells closer (smaller Q): more capacity, but the interference becomes unusable.")

# ---------------- figure ----------------
NAVY, ORANGE, RED, GREEN = "#0B1F3D", "#F28C18", "#D64541", "#2E9E6A"
PAL = ["#17A2C4", "#F28C18", "#2E9E6A", "#7B5CC4", "#D64541", "#3B6FD6", "#C99A06"]
fig = plt.figure(figsize=(15, 9))
gs = fig.add_gridspec(2, 4, height_ratios=[1, 1.15])
for k, r in enumerate(rows):
    ax = fig.add_subplot(gs[0, k]); N = r["N"]; W = 5.2
    for q, rr in cells_within(7):
        x, y = axial_to_xy(q, rr, 1.0)
        if abs(x) > W + 1 or abs(y) > W + 1:
            continue
        g = frequency_group(q, rr, N)
        ax.add_patch(Polygon(hex_corners(x, y, 1.0), closed=True, facecolor=PAL[(g - 1) % 7], alpha=1 if g == 1 else 0.3, edgecolor="white", lw=0.8))
    ax.add_patch(Circle((0, 0), math.sqrt(3 * N), fill=False, edgecolor=RED, lw=2, ls="--"))
    ax.set_xlim(-W, W); ax.set_ylim(-W, W); ax.set_aspect("equal"); ax.axis("off")
    col = GREEN if r["SIR_dB"] >= cfg.MIN_SIR_DB else RED
    ax.set_title(f"N = {N}:  {r['channels_per_cell']} ch/cell\nQ = {r['Q']:.2f},  S/I = {r['SIR_dB']:.1f} dB", fontsize=12, fontweight="bold", color=col)
bx = fig.add_subplot(gs[1, :])
xs = range(len(rows))
bars = bx.bar([str(r["N"]) for r in rows], [r["capacity"] for r in rows],
              color=[GREEN if r["SIR_dB"] >= cfg.MIN_SIR_DB else "#E9A4A0" for r in rows], width=0.5)
for x, r in zip(xs, rows):
    bx.text(x, r["capacity"] + 2000, f"{r['capacity']:,} calls", ha="center", fontsize=11, fontweight="bold", color=NAVY)
bx.set_ylabel("system capacity: simultaneous calls in Kigali"); bx.set_xlabel("cluster size N")
bx.set_ylim(0, max(r["capacity"] for r in rows) * 1.2)
qx = bx.twinx()
qx.plot([str(r["N"]) for r in rows], [r["SIR_dB"] for r in rows], color=NAVY, marker="o", lw=2.5, label="S/I (dB)")
qx.axhline(cfg.MIN_SIR_DB, color=NAVY, ls=":", lw=1.2)
qx.text(2.5, cfg.MIN_SIR_DB + 0.6, f"{cfg.MIN_SIR_DB:g} dB minimum S/I", ha="center", color=NAVY)
for x, r in zip(xs, rows):
    qx.text(x + 0.12, r["SIR_dB"] - 1.6, f"Q = {r['Q']:.2f}", color=NAVY, fontsize=10)
qx.set_ylabel("signal-to-interference S/I (dB)"); qx.set_ylim(0, 24)
bx.set_title("Capacity (bars: green = usable, pink = too much interference) vs Q and S/I (line)", loc="left", fontweight="bold", color=NAVY)
bx.spines[["top"]].set_visible(False)
fig.suptitle("Step 4: capacity vs reuse ratio for Kigali (top: same-frequency cells solid, red circle = reuse distance D)",
             fontsize=14, fontweight="bold", color=NAVY)
fig.tight_layout(rect=(0, 0, 1, 0.95), h_pad=3.0)
os.makedirs("figures", exist_ok=True)
out = os.path.join("figures", "step4_capacity_vs_q.png")
fig.savefig(out, dpi=130)
print(f"Saved {out}")
