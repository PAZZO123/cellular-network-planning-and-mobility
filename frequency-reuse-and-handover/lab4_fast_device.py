"""
Lab task 4: model a faster-moving device (highway, high-speed rail) by increasing the
trend slope and random-walk variance, and see how the settings tuned for walking perform.

Fair comparison: the phone travels the SAME route at speed x1 (walking), x2, x4 and x8.
Covering the route k times faster means, per 0.1 s sample:
    trend slope        x k        (k times more distance per sample)
    random-walk step   x sqrt(k)  (shadowing variance grows with distance covered)
    samples            300 / k    (the route takes k times less time)
Measurement noise stays the same per sample.

One random walk can be lucky or unlucky, so each speed is repeated with 40 different
random seeds (a Monte Carlo test) and the results are averaged.

Run:  python lab4_fast_device.py [--runs 40]
Output: printed table + figures/lab4_fast_device.png
"""
import argparse
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from handover import ping_pongs, run_rule
from signals import SAMPLE_PERIOD_S, components

ap = argparse.ArgumentParser()
ap.add_argument("--runs", type=int, default=40)
args = ap.parse_args()
MIN = -100.0
SPEEDS = [1, 2, 4, 8]
SETTINGS = {"naive": (0.0, 1), "3 dB + TTT 0.5 s (walking-tuned)": (3.0, 5), "3 dB + TTT 1.0 s": (3.0, 10), "6 dB + TTT 1.5 s": (6.0, 15)}
MARGINS, TTTS = np.arange(0, 6.5, 1.0), [1, 2, 3, 5, 8, 10, 15]


def route(speed, seed):
    n = 300 // speed
    *_, a = components(n, -75.0, -0.08 * speed, 0.3 * np.sqrt(speed), 2.0, np.random.default_rng(1000 + seed))
    *_, b = components(n, -98.0, 0.05 * speed, 0.3 * np.sqrt(speed), 2.0, np.random.default_rng(2000 + seed))
    return a, b


def evaluate(a, b, h, ttt):
    serving, ho = run_rule(a, b, hysteresis_db=h, ttt_samples=ttt)
    srv = np.where(serving == 0, a, b)
    return len(ho), ping_pongs(ho, serving), len(ho) > 0 and srv.min() >= MIN


stats = {sp: {name: {"ho": [], "pp": [], "safe": []} for name in SETTINGS} for sp in SPEEDS}
safe_share = {sp: [] for sp in SPEEDS}
for sp in SPEEDS:
    for seed in range(args.runs):
        a, b = route(sp, seed)
        for name, (h, ttt) in SETTINGS.items():
            ho, pp, ok = evaluate(a, b, h, ttt)
            stats[sp][name]["ho"].append(ho); stats[sp][name]["pp"].append(pp); stats[sp][name]["safe"].append(ok)
        safe_share[sp].append(np.mean([evaluate(a, b, h, ttt)[2] for h in MARGINS for ttt in TTTS]))

print(f"Same route at 4 speeds, {args.runs} random walks each. 'safe' = at least one handover and serving never below {MIN:g} dBm.\n")
print(f"{'setting':<34}" + "".join(f"{f'x{sp} ({30 // sp:.0f} s)':>20}" for sp in SPEEDS))
for name in SETTINGS:
    cells = []
    for sp in SPEEDS:
        s = stats[sp][name]
        cells.append(f"{np.mean(s['ho']):.1f} HO, {100 * np.mean(s['safe']):.0f}% safe")
    row = "".join(f"{c:>20}" for c in cells)
    print(f"{name:<34}{row}")
print(f"{'share of all margin x TTT settings safe':<34}" + "".join(f"{100 * np.mean(safe_share[sp]):>19.0f}%" for sp in SPEEDS))

COL = {"naive": "#8A97AB", "3 dB + TTT 0.5 s (walking-tuned)": "#2E9E6A", "3 dB + TTT 1.0 s": "#F28C18", "6 dB + TTT 1.5 s": "#D64541"}
fig, (ax, bx) = plt.subplots(1, 2, figsize=(14, 5.2))
for name in SETTINGS:
    if name == "naive":
        continue
    ax.plot(SPEEDS, [100 * np.mean(stats[sp][name]["safe"]) for sp in SPEEDS], marker="o", lw=2.2, color=COL[name], label=name)
ax.plot(SPEEDS, [100 * np.mean(safe_share[sp]) for sp in SPEEDS], marker="s", lw=1.5, ls="--", color="#0B1F3D", label="all margin × TTT settings")
ax.set_xscale("log", base=2); ax.set_xticks(SPEEDS); ax.set_xticklabels(["walk", "x2", "x4", "x8"])
ax.set_ylim(0, 105); ax.set_ylabel(f"% of runs with no too-late handover"); ax.set_xlabel("speed")
ax.set_title("Long margins/timers stop being safe as speed grows", loc="left", fontweight="bold", color="#0B1F3D")
ax.legend(frameon=False, fontsize=9); ax.grid(color="#E2E8F0"); ax.spines[["top", "right"]].set_visible(False)
bx.plot(SPEEDS, [np.mean(stats[sp]["naive"]["ho"]) for sp in SPEEDS], marker="o", lw=2.2, color=COL["naive"], label="naive: handovers")
bx.plot(SPEEDS, [np.mean(stats[sp]["3 dB + TTT 0.5 s (walking-tuned)"]["ho"]) for sp in SPEEDS], marker="o", lw=2.2, color=COL["3 dB + TTT 0.5 s (walking-tuned)"], label="3 dB + TTT 0.5 s: handovers")
bx.set_xscale("log", base=2); bx.set_xticks(SPEEDS); bx.set_xticklabels(["walk", "x2", "x4", "x8"])
bx.set_ylabel("mean handovers per crossing"); bx.set_xlabel("speed")
bx.set_title("Faster crossing = fewer noise flips (less ping-pong)", loc="left", fontweight="bold", color="#0B1F3D")
bx.legend(frameon=False, fontsize=9); bx.grid(color="#E2E8F0"); bx.spines[["top", "right"]].set_visible(False)
fig.suptitle(f"Lab task 4: same route at higher speed ({args.runs} random walks per speed)", fontweight="bold", color="#0B1F3D")
fig.tight_layout(rect=(0, 0, 1, 0.94))
os.makedirs("figures", exist_ok=True)
fig.savefig(os.path.join("figures", "lab4_fast_device.png"), dpi=130)
print("\nSaved figures/lab4_fast_device.png")
