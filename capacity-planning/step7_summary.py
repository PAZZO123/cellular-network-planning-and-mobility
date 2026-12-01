"""
Step 7: one summary of everything. Every combination of the three levers

    reuse factor N  x  antenna option (omni / 120 / 60 deg)  x  cell radius R

is computed, written to figures/step7_all_plans.csv, and the key plans are printed and
charted: capacity vs N, capacity vs Q, and what splitting and sectoring give together.

Run:  python step7_summary.py
Output: printed tables + figures/step7_all_plans.csv + figures/step7_summary.png
"""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import config as cfg
from capacity import erlang_capacity, plan, sir_db

n = cfg.PATH_LOSS_EXPONENT
erl_cache = {}


def erl(ch):
    if ch not in erl_cache:
        erl_cache[ch] = erlang_capacity(ch, cfg.GRADE_OF_SERVICE)
    return erl_cache[ch]


# ---- every combination ----
rows = []
for R in cfg.SPLIT_RADII_KM:
    for name, s, i in cfg.SECTOR_OPTIONS:
        for N in cfg.CANDIDATE_N:
            p = plan(cfg.TOTAL_SPECTRUM_MHZ, cfg.CHANNEL_BANDWIDTH_KHZ, N, cfg.COVERAGE_AREA_KM2, R)
            per_sector = p["channels_per_cell"] // s
            sir = sir_db(N, n, i)
            rows.append({"R_km": R, "antennas": name, "sectors": s, "interferers": i, "N": N,
                         "Q": p["Q"], "SIR_dB": round(sir, 1), "usable": sir >= cfg.MIN_SIR_DB,
                         "sites": p["cells"], "channels_per_cell": per_sector * s, "channels_per_sector": per_sector,
                         "capacity_channels": per_sector * s * p["cells"],
                         "erlangs_2pct": round(s * erl(per_sector) * p["cells"]),
                         "calls_per_km2": round(per_sector * s * p["cells"] / cfg.COVERAGE_AREA_KM2, 1)})
os.makedirs("figures", exist_ok=True)
with open(os.path.join("figures", "step7_all_plans.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(f"Wrote figures/step7_all_plans.csv ({len(rows)} plans: {len(cfg.SPLIT_RADII_KM)} radii x "
      f"{len(cfg.SECTOR_OPTIONS)} antenna options x {len(cfg.CANDIDATE_N)} values of N)")


def best(R, name):
    """Highest-capacity usable plan for one radius and antenna option."""
    return max((r for r in rows if r["R_km"] == R and r["antennas"] == name and r["usable"]),
               key=lambda r: r["capacity_channels"])


ref = best(cfg.SPLIT_RADII_KM[0], "omni")

# ---- key-plans table ----
print(f"\nKey plans for Kigali ({cfg.COVERAGE_AREA_KM2:g} km2, {cfg.TOTAL_SPECTRUM_MHZ:g} MHz, "
      f"S/I >= {cfg.MIN_SIR_DB:g} dB, {cfg.GRADE_OF_SERVICE:.0%} blocking)\n")
hdr = f"{'plan':<34} {'N':>2} {'S/I':>8} {'sites':>6} {'channels':>9} {'vs base':>8} {'Erlangs':>8} {'vs base':>8} {'per km2':>8}"
print(hdr); print("-" * len(hdr))
key = [("Baseline: omni, R = 1 km", 1.0, "omni")]
key += [(f"Sectoring only: {o}, R = 1 km", 1.0, o) for o, _, _ in cfg.SECTOR_OPTIONS[1:]]
key += [(f"Splitting only: omni, R = {R:g} km", R, "omni") for R in cfg.SPLIT_RADII_KM[1:]]
key += [(f"Both: {o}, R = {R:g} km", R, o) for R in cfg.SPLIT_RADII_KM[1:] for o, _, _ in cfg.SECTOR_OPTIONS[1:]]
summary = []
for label, R, o in key:
    b = best(R, o)
    summary.append((label, b))
    print(f"{label:<34} {b['N']:>2} {b['SIR_dB']:>5.1f} dB {b['sites']:>6,} {b['capacity_channels']:>9,} "
          f"{b['capacity_channels'] / ref['capacity_channels']:>7.2f}x {b['erlangs_2pct']:>8,} "
          f"{b['erlangs_2pct'] / ref['erlangs_2pct']:>7.2f}x {b['calls_per_km2']:>8.1f}")
with open(os.path.join("figures", "step7_key_plans.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["plan", "N", "SIR_dB", "sites", "capacity_channels", "gain_channels", "erlangs_2pct", "gain_erlangs", "calls_per_km2"])
    for label, b in summary:
        w.writerow([label, b["N"], b["SIR_dB"], b["sites"], b["capacity_channels"],
                    round(b["capacity_channels"] / ref["capacity_channels"], 2), b["erlangs_2pct"],
                    round(b["erlangs_2pct"] / ref["erlangs_2pct"], 2), b["calls_per_km2"]])
print("Wrote figures/step7_key_plans.csv")

# ---------------- figure ----------------
NAVY, GREEN, PINK, ORANGE = "#0B1F3D", "#2E9E6A", "#E9A4A0", "#F28C18"
OPT_COL = {"omni": "#17A2C4", "120 deg": ORANGE, "60 deg": "#7B5CC4"}
fig = plt.figure(figsize=(15, 10))
gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.05])

# (a) capacity vs N, omni, R = 1 km
ax = fig.add_subplot(gs[0, 0])
base = [r for r in rows if r["R_km"] == 1.0 and r["antennas"] == "omni"]
ax.bar([str(r["N"]) for r in base], [r["capacity_channels"] for r in base],
       color=[GREEN if r["usable"] else PINK for r in base], width=0.55)
for x, r in enumerate(base):
    ax.text(x, r["capacity_channels"] * 1.02 + 1500, f"{r['capacity_channels']:,}\n{r['SIR_dB']:.1f} dB",
            ha="center", fontsize=10, fontweight="bold", color=NAVY)
ax.set_ylim(0, max(r["capacity_channels"] for r in base) * 1.3)
ax.set_xlabel("cluster size N"); ax.set_ylabel("simultaneous calls in Kigali")
ax.set_title("(a) Capacity vs N (omni, R = 1 km): green = meets 18 dB", loc="left", fontweight="bold", color=NAVY, fontsize=11)
ax.spines[["top", "right"]].set_visible(False)

# (b) capacity vs Q (grey bars) with S/I vs Q for each antenna option (lines, right axis)
bx = fig.add_subplot(gs[0, 1])
bx.bar([r["Q"] for r in base], [r["capacity_channels"] for r in base], width=0.28, color="#D5DBE1")
for r in base:
    bx.text(r["Q"], 1500 if r["N"] > 1 else 80000, f"N={r['N']}\n{r['capacity_channels'] // 1000}k", ha="center", va="bottom",
            fontsize=9.5, fontweight="bold", color=NAVY)
bx.set_ylim(0, max(r["capacity_channels"] for r in base) * 1.3)
bx.set_xlabel("reuse ratio Q = D/R = sqrt(3N)"); bx.set_ylabel("simultaneous calls in Kigali (grey bars)")
sx = bx.twinx()
for o, _, _ in cfg.SECTOR_OPTIONS:
    pts = sorted((r for r in rows if r["R_km"] == 1.0 and r["antennas"] == o), key=lambda r: r["Q"])
    sx.plot([r["Q"] for r in pts], [r["SIR_dB"] for r in pts], color=OPT_COL[o], lw=2.5, label=o)
    for r in pts:
        sx.scatter(r["Q"], r["SIR_dB"], s=70, zorder=3, edgecolor=OPT_COL[o], lw=2,
                   facecolor=OPT_COL[o] if r["usable"] else "white")
sx.axhline(cfg.MIN_SIR_DB, color=NAVY, ls=":", lw=1.3)
sx.text(2.3, cfg.MIN_SIR_DB + 0.6, f"{cfg.MIN_SIR_DB:g} dB minimum", color=NAVY)
sx.set_ylim(0, 38); sx.set_ylabel("S/I at the cell edge (dB, lines)")
sx.legend(title="antennas (filled = meets 18 dB)", frameon=False, loc="upper right", ncol=3)
bx.set_title("(b) Capacity vs Q: bigger Q, less capacity but more S/I; sectoring lifts S/I",
             loc="left", fontweight="bold", color=NAVY, fontsize=11)
bx.spines[["top"]].set_visible(False); sx.spines[["top"]].set_visible(False)

# (c) both levers: best usable capacity for each radius x antenna option (log scale)
cx = fig.add_subplot(gs[1, :])
Rs = cfg.SPLIT_RADII_KM; opts = [o for o, _, _ in cfg.SECTOR_OPTIONS]; wd = 0.26
for k, o in enumerate(opts):
    vals = [best(R, o) for R in Rs]
    xs = [x + (k - 1) * wd for x in range(len(Rs))]
    cx.bar(xs, [v["capacity_channels"] for v in vals], wd, color=OPT_COL[o], label=f"{o}")
    for x, v in zip(xs, vals):
        cx.text(x, v["capacity_channels"] * 1.12, f"N={v['N']}\n{v['capacity_channels'] / ref['capacity_channels']:.1f}x",
                ha="center", fontsize=10, fontweight="bold", color=NAVY)
cx.set_yscale("log"); cx.set_ylim(8000, 2.5e6)
cx.set_xticks(range(len(Rs)))
cx.set_xticklabels([f"R = {R:g} km\n{best(R, 'omni')['sites']:,} sites" for R in Rs])
cx.set_ylabel("simultaneous calls in Kigali (log scale)")
cx.legend(title="antennas", frameon=False, loc="upper left")
cx.set_title("(c) Both levers together: best usable plan for each cell size and antenna option "
             "(gain vs omni, R = 1 km)", loc="left", fontweight="bold", color=NAVY, fontsize=11)
cx.spines[["top", "right"]].set_visible(False)

fig.suptitle("Step 7: capacity planning summary for Kigali (20 MHz, 50 kHz channels, S/I >= 18 dB)",
             fontsize=14, fontweight="bold", color=NAVY)
fig.tight_layout(rect=(0, 0, 1, 0.95), h_pad=2.5)
out = os.path.join("figures", "step7_summary.png")
fig.savefig(out, dpi=130)
print(f"Saved {out}")
