"""
Step 7: count handovers, radio link failures (RLF) and ping-pongs per policy.

  A. post-process the two step 6 logs (logs/*.csv), exactly as written
  B. repeat the journey 200 times (new shadowing and fading each drive, same road and
     corner) under four policy settings, so the comparison does not rest on one drive:
       naive                        0 dB, no timer
       hysteresis only              3 dB, 100 ms (one sample)
       hysteresis + short TTT       3 dB, 200 ms
       hysteresis + TTT (step 4)    3 dB, 500 ms

Run:  python step7_counts.py      (about a minute)
Output: printed tables + figures/step7_counts.csv + figures/step7_counts.png
"""
import csv
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import config as cfg
from analysis import counts, from_csv, from_device
from machine import Device, simulate
from policies import MarginTTT, hysteresis_ttt, naive
from scenario import journey

# ---- A. the step 6 logs ----
print(f"A. Counts from the step 6 logs (ping-pong = back to the cell just left within {cfg.PING_PONG_WINDOW_S:g} s)\n")
print(f"{'policy':<30} {'handovers':>9} {'ping-pongs':>10} {'(1 s window)':>12} {'RLF':>4} {'T11':>4} {'T12':>4} {'no service':>10}")
for name, path in [("naive", "logs/naive.csv"), ("hysteresis 3 dB + TTT 500 ms", "logs/hysteresis_TTT.csv")]:
    rows = from_csv(path)
    c, c1 = counts(rows), counts(rows, window_s=1.0)
    print(f"{name:<30} {c['handovers']:>9} {c['ping_pongs']:>10} {c1['ping_pongs']:>12} {c['rlf']:>4} "
          f"{c['rlf_connected']:>4} {c['rlf_mid_handover']:>4} {c['outage_s']:>8.2f} s")

# ---- B. 200 drives ----
SETTINGS = [("naive", naive),
            ("hysteresis 3 dB only", lambda: MarginTTT(cfg.HYSTERESIS_DB, 1, name="hysteresis 3 dB only")),
            ("hysteresis 3 dB + TTT 200 ms", lambda: hysteresis_ttt(cfg.HYSTERESIS_DB, 2)),
            ("hysteresis 3 dB + TTT 500 ms", hysteresis_ttt)]
n = cfg.MONTE_CARLO_DRIVES
res = {k: [] for k, _ in SETTINGS}
for d in range(n):
    J = journey(seed=1000 + d)
    for key, make in SETTINGS:
        dev, _ = simulate(J["traces"], cfg.CELL_NAMES, make(), np.random.default_rng(d), dev=Device())
        res[key].append(counts(from_device(dev.log)))
print(f"\nB. {n} drives of the same road (new shadowing and fading each time): mean per drive\n")
hdr = (f"{'policy':<30} {'handovers':>9} {'ping-pongs':>10} {'ping-pong %':>11} {'RLFs':>6} {'drives with RLF':>15} "
       f"{'no service':>10}")
print(hdr); print("-" * len(hdr))
summary = []
for key, _ in SETTINGS:
    r = res[key]
    ho = np.mean([x["handovers"] for x in r]); pp = np.mean([x["ping_pongs"] for x in r])
    rlf = np.mean([x["rlf"] for x in r]); share = np.mean([x["rlf"] > 0 for x in r])
    out = np.mean([x["outage_s"] for x in r])
    t12 = np.mean([x["rlf_mid_handover"] for x in r])
    summary.append(dict(policy=key, handovers=round(ho, 2), ping_pongs=round(pp, 2),
                        ping_pong_pct=round(100 * pp / ho, 1) if ho else 0.0, rlf=round(rlf, 3),
                        rlf_mid_handover=round(t12, 3), drives_with_rlf_pct=round(100 * share, 1),
                        outage_s=round(out, 3)))
    print(f"{key:<30} {ho:>9.1f} {pp:>10.1f} {100 * pp / ho:>10.0f}% {rlf:>6.2f} {share:>14.0%} {out:>8.2f} s")
os.makedirs("figures", exist_ok=True)
with open(os.path.join("figures", "step7_counts.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(summary[0])); w.writeheader(); w.writerows(summary)
print("\nWrote figures/step7_counts.csv")

# ---------------- figure ----------------
NAVY, RED, ORANGE, GREEN, BLUE = "#0B1F3D", "#D64541", "#F28C18", "#2E9E6A", "#17A2C4"
labels = ["naive\n0 dB\nno timer", "hysteresis\n3 dB\n100 ms", "hyst. + TTT\n3 dB\n200 ms",
          "hyst. + TTT\n3 dB\n500 ms"]
fig, axs = plt.subplots(1, 3, figsize=(15, 5.6))
panels = [("handovers", "ping_pongs", "Handovers per drive (orange part = ping-pongs)", "per drive"),
          ("rlf", None, "Radio link failures per drive", "per drive"),
          ("drives_with_rlf_pct", None, "Drives with at least one RLF", "% of 200 drives")]
for ax, (key, sub, title, unit) in zip(axs, panels):
    vals = [s[key] for s in summary]
    bars = ax.bar(range(4), vals, color=[BLUE, BLUE, GREEN, GREEN] if key == "handovers" else RED, width=0.6,
                  alpha=0.55 if sub else 0.85)
    if sub:
        ax.bar(range(4), [s[sub] for s in summary], color=ORANGE, width=0.6, label="ping-pongs")
        ax.legend(frameon=False)
    for x, v in enumerate(vals):
        txt = f"{v:.0f}%" if key == "drives_with_rlf_pct" else (f"{v:.1f}" if v >= 1 else f"{v:.2f}")
        if sub:
            txt += f"\n({summary[x][sub]:.1f} ping-pong)"
        ax.text(x, v + max(vals) * 0.02, txt, ha="center", fontsize=10, fontweight="bold", color=NAVY)
    ax.set_xticks(range(4)); ax.set_xticklabels(labels, fontsize=9.5)
    ax.set_ylim(0, max(vals) * 1.25 + 0.01); ax.set_ylabel(unit)
    ax.set_title(title, loc="left", fontweight="bold", color=NAVY, fontsize=11)
    ax.spines[["top", "right"]].set_visible(False)
fig.suptitle(f"Step 7: {n} drives A -> B -> C. More hysteresis and time-to-trigger: fewer handovers and ping-pongs, "
             "more late-handover failures", fontsize=13, fontweight="bold", color=NAVY)
fig.tight_layout(rect=(0, 0, 1, 0.93))
out = os.path.join("figures", "step7_counts.png")
fig.savefig(out, dpi=130)
print(f"Saved {out}")
