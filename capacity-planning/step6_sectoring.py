"""
Step 6: sectoring. Replace each cell's single omni antenna with 3 (120 deg) or 6 (60 deg)
directional antennas. A sector only "sees" the co-channel cells in front of it, so the
first-tier interferers drop from 6 to 2 or 1. Same Q, higher S/I:

    S/I = Q^n / (number of interferers)

The higher S/I lets a SMALLER N pass the 18 dB limit, and a smaller N means more channels
per cell (step 2), so capacity rises. Sectoring does not add channels by itself: a cell's
channels are divided among its sectors.

The price is trunking efficiency: a few large channel pools carry more traffic than many
small ones at the same blocking (Erlang B), so part of the gain is given back.

Run:  python step6_sectoring.py
Output: printed tables + figures/step6_sectoring.png
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Wedge, Circle

import config as cfg
from capacity import erlang_capacity, plan, sir_db

base = {N: plan(cfg.TOTAL_SPECTRUM_MHZ, cfg.CHANNEL_BANDWIDTH_KHZ, N, cfg.COVERAGE_AREA_KM2, cfg.CELL_RADIUS_KM)
        for N in cfg.CANDIDATE_N}
n = cfg.PATH_LOSS_EXPONENT

# ---- A. S/I for every N and sectoring option ----
print(f"A. S/I (dB) at the cell edge, n = {n}; usable if >= {cfg.MIN_SIR_DB:g} dB\n")
print(f"{'N':>3} {'Q':>6} " + " ".join(f"{name + ' (' + str(i) + ' int.)':>16}" for name, _, i in cfg.SECTOR_OPTIONS))
sir = {}
for N in cfg.CANDIDATE_N:
    cells = []
    for name, s, i in cfg.SECTOR_OPTIONS:
        sir[(N, name)] = sir_db(N, n, i)
        mark = "ok" if sir[(N, name)] >= cfg.MIN_SIR_DB else "--"
        cells.append(f"{sir[(N, name)]:>10.1f} dB {mark}")
    print(f"{N:>3} {base[N]['Q']:>6.2f} " + " ".join(f"{c:>16}" for c in cells))

# ---- B. best usable plan per sectoring option ----
print(f"\nB. Smallest usable N for each option, and what Kigali gets (1 km cells, {base[1]['cells']} cells)\n")
print(f"{'option':>8} {'N':>3} {'S/I':>8} {'ch/cell':>8} {'ch/sector':>10} {'channels in city':>17} {'vs omni':>8} "
      f"{'Erl/cell @'+format(cfg.GRADE_OF_SERVICE, '.0%'):>13} {'Erlangs in city':>16} {'vs omni':>8}")
best = []
for name, s, i in cfg.SECTOR_OPTIONS:
    N = min(N for N in cfg.CANDIDATE_N if sir[(N, name)] >= cfg.MIN_SIR_DB)
    r = base[N]
    per_sector = r["channels_per_cell"] // s
    used = per_sector * s                                   # whole channels per sector
    erl_cell = s * erlang_capacity(per_sector, cfg.GRADE_OF_SERVICE)
    best.append(dict(name=name, sectors=s, interferers=i, N=N, sir=sir[(N, name)], ch_cell=used, ch_sector=per_sector,
                     channels=used * r["cells"], erl_cell=erl_cell, erlangs=erl_cell * r["cells"]))
for b in best:
    print(f"{b['name']:>8} {b['N']:>3} {b['sir']:>5.1f} dB {b['ch_cell']:>8} {b['ch_sector']:>10} {b['channels']:>17,} "
          f"{b['channels'] / best[0]['channels']:>7.2f}x {b['erl_cell']:>13.1f} {b['erlangs']:>16,.0f} "
          f"{b['erlangs'] / best[0]['erlangs']:>7.2f}x")

# ---- C. trunking loss at a fixed N ----
k = base[7]["channels_per_cell"]
print(f"\nC. Trunking loss alone (N = 7, {k} channels per cell, {cfg.GRADE_OF_SERVICE:.0%} blocking)")
for name, s, _ in cfg.SECTOR_OPTIONS:
    e = s * erlang_capacity(k // s, cfg.GRADE_OF_SERVICE)
    print(f"   {name:>8}: {s} x {k // s:>2} channels -> {e:5.1f} Erlangs per cell "
          f"({e / erlang_capacity(k, cfg.GRADE_OF_SERVICE):.0%} of omni)")

# ---------------- figure ----------------
NAVY, GREEN, PINK, ORANGE, BLUE = "#0B1F3D", "#2E9E6A", "#E9A4A0", "#F28C18", "#17A2C4"
fig = plt.figure(figsize=(15, 9.5))
gs = fig.add_gridspec(2, 3, height_ratios=[1, 1.1])

# top: the three antenna patterns
for c, (name, s, i) in enumerate(cfg.SECTOR_OPTIONS):
    ax = fig.add_subplot(gs[0, c])
    if s == 1:
        ax.add_patch(Circle((0, 0), 1, facecolor=BLUE, alpha=0.35, edgecolor=NAVY))
    else:
        w = 360 / s
        for j in range(s):
            ax.add_patch(Wedge((0, 0), 1, 90 + j * w - w / 2 + 2, 90 + j * w + w / 2 - 2,
                               facecolor=BLUE if j == 0 else "#D9EEF5", edgecolor=NAVY))
    # co-channel cells of the first tier (6 around), the ones this (highlighted) sector sees in red
    for j in range(6):
        a = math.radians(90 + 60 * j)
        x, y = 2.1 * math.cos(a), 2.1 * math.sin(a)
        seen = i == 6 or j == 0 or (i == 2 and j == 5)   # the ones in front of the highlighted sector
        ax.add_patch(Circle((x, y), 0.32, facecolor="#D64541" if seen else "#DDDDDD", edgecolor=NAVY, lw=0.8))
    ax.text(0, 0, "BS", ha="center", va="center", fontweight="bold", color=NAVY)
    ax.set_xlim(-2.7, 2.7); ax.set_ylim(-2.7, 2.7); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"{name}: {s} antenna{'s' if s > 1 else ''} per cell\n{i} co-channel interferer{'s' if i > 1 else ''} "
                 f"(red) seen by one sector", fontsize=12, fontweight="bold", color=NAVY)

# bottom-left: S/I grid
gx = fig.add_subplot(gs[1, 0])
Ns = cfg.CANDIDATE_N; opts = [o[0] for o in cfg.SECTOR_OPTIONS]
for yi, N in enumerate(Ns):
    for xi, o in enumerate(opts):
        v = sir[(N, o)]
        gx.add_patch(plt.Rectangle((xi, yi), 0.95, 0.9, color=GREEN if v >= cfg.MIN_SIR_DB else PINK))
        gx.text(xi + 0.475, yi + 0.45, f"{v:.1f} dB", ha="center", va="center", fontweight="bold",
                color="white" if v >= cfg.MIN_SIR_DB else NAVY)
gx.set_xlim(0, 3); gx.set_ylim(0, len(Ns))
gx.set_xticks([x + 0.475 for x in range(3)]); gx.set_xticklabels(opts)
gx.set_yticks([y + 0.45 for y in range(len(Ns))]); gx.set_yticklabels([f"N = {N}" for N in Ns])
gx.tick_params(length=0); [s.set_visible(False) for s in gx.spines.values()]
gx.set_title(f"S/I: green meets {cfg.MIN_SIR_DB:g} dB", loc="left", fontweight="bold", color=NAVY, fontsize=11)

# bottom-right: capacity, channels vs Erlangs
bx = fig.add_subplot(gs[1, 1:])
x = range(len(best)); wd = 0.38
ch = [b["channels"] / best[0]["channels"] for b in best]
er = [b["erlangs"] / best[0]["erlangs"] for b in best]
bx.bar([v - wd / 2 for v in x], ch, wd, color=GREEN, label="channels (simultaneous calls)")
bx.bar([v + wd / 2 for v in x], er, wd, color=ORANGE, label=f"traffic carried at {cfg.GRADE_OF_SERVICE:.0%} blocking (Erlangs)")
for v, b, c1, e1 in zip(x, best, ch, er):
    bx.text(v - wd / 2, c1 + 0.04, f"{b['channels']:,}\n{c1:.2f}x", ha="center", fontsize=10, fontweight="bold", color=NAVY)
    bx.text(v + wd / 2, e1 + 0.04, f"{b['erlangs']:,.0f} E\n{e1:.2f}x", ha="center", fontsize=10, fontweight="bold", color=NAVY)
bx.set_xticks(list(x)); bx.set_xticklabels([f"{b['name']}\nsmallest usable N = {b['N']}" for b in best])
bx.set_ylim(0, max(ch) * 1.3); bx.set_ylabel("Kigali capacity vs omni N = 7")
bx.legend(loc="upper left", frameon=False)
bx.spines[["top", "right"]].set_visible(False)
bx.set_title("Capacity gain from sectoring (1 km cells): smaller N becomes usable, trunking takes part of it back",
             loc="left", fontweight="bold", color=NAVY, fontsize=11)

fig.suptitle("Step 6: sectoring cuts interferers, so a smaller cluster size N meets 18 dB",
             fontsize=14, fontweight="bold", color=NAVY)
fig.tight_layout(rect=(0, 0, 1, 0.95), h_pad=2.5)
os.makedirs("figures", exist_ok=True)
out = os.path.join("figures", "step6_sectoring.png")
fig.savefig(out, dpi=130)
print(f"Saved {out}")
