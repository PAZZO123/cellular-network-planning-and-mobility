"""
Step 3: Connected -> Handover in progress -> Connected, driven by a policy at every sample,
with the radio-link-failure check that can send the phone back to Idle.

A phone walks 20 s from cell A towards cell B. Same policy in both runs
(margin 3 dB held for 3 samples = 300 ms):

  A. open street: A fades smoothly, B grows -> a timely handover (T9, T10)
  B. street corner: at 10.5 s the phone turns behind a building and A drops 20 dB at once.
     The policy needs 300 ms to trigger and the handover 300 ms to complete, but the link to A
     dies after 400 ms below -110 dBm -> radio link failure mid-handover (T12), Idle, then
     random access to B. This is the too-late handover.

Run:  python step3_handover.py
Output: printed logs + figures/step3_handover.png
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import config as cfg
from machine import simulate
from policies import MarginTTT

N_SAMPLES = 200                       # 200 x 100 ms = 20 s
CORNER_SAMPLE, CORNER_DROP_DB = 105, 20.0


def two_cells(seed, corner=False):
    rng = np.random.default_rng(seed)
    t = np.arange(N_SAMPLES)
    a = -72 - 0.22 * t + rng.normal(0, 1.0, N_SAMPLES)       # moving away from A
    b = -116 + 0.22 * t + rng.normal(0, 1.0, N_SAMPLES)      # moving towards B
    if corner:
        a[CORNER_SAMPLE:] -= CORNER_DROP_DB                   # behind a building: A is shadowed
    return [a, b]


def show(log):
    for e in log:
        print(f"  {e['t_ms'] / 1000:>6.2f} s  {e['id']:<3} {e['from']:<31} -> {e['to']:<31} {e['trigger']}")


runs = {}
for key, corner in [("A. open street", False), ("B. street corner", True)]:
    traces = two_cells(seed=3, corner=corner)
    policy = MarginTTT(3.0, 3)
    dev, rec = simulate(traces, ["A", "B"], policy, np.random.default_rng(cfg.SEED))
    runs[key] = (traces, dev, rec)
    first = next(i for i, s in enumerate(rec["serving"]) if s is not None)
    no_service = sum(s is None for s in rec["serving"][first:]) * cfg.SAMPLE_MS
    print(f"{key} ({policy.name}): {len(dev.log)} transitions, no service for {no_service} ms after the first attach")
    show(dev.log)
    print()

# ---------------- figure ----------------
NAVY, BLUE, GREEN, RED, ORANGE, GREY, PURPLE = "#0B1F3D", "#17A2C4", "#2E9E6A", "#D64541", "#F28C18", "#9AA5B1", "#7B5CC4"
CELL_COL = [BLUE, PURPLE]
fig, axes = plt.subplots(2, 2, figsize=(15, 8.5), gridspec_kw={"height_ratios": [3, 1]}, sharex=True)
for col, (key, (traces, dev, rec)) in enumerate(runs.items()):
    ax, sx = axes[0, col], axes[1, col]
    t = np.arange(N_SAMPLES) * cfg.SAMPLE_MS / 1000
    for c, (tr, name) in enumerate(zip(traces, ["cell A", "cell B"])):
        ax.plot(t, tr, color=CELL_COL[c], lw=1.8, label=name)
    ax.axhline(cfg.RLF_THRESHOLD_DBM, color=RED, ls=":", lw=1.5)
    ax.text(8.1, cfg.RLF_THRESHOLD_DBM - 2.5, f"RLF threshold {cfg.RLF_THRESHOLD_DBM:g} dBm", color=RED, fontsize=10)
    for e in dev.log:
        if e["id"] in ("T9", "T10", "T11", "T12") or (e["id"] == "T7" and e["t_ms"] > 500):
            x = e["t_ms"] / 1000
            c = {"T9": ORANGE, "T10": GREEN, "T11": RED, "T12": RED, "T7": GREEN}[e["id"]]
            ax.axvline(x, color=c, lw=1.2, ls="--")
            lab = {"T9": "T9 handover starts", "T10": "T10 handover done", "T12": "T12 RLF (too late)",
                   "T11": "T11 RLF", "T7": "T7 re-connected (RACH)"}[e["id"]]
            ax.text(x + 0.05, -66 - 4 * ["T9", "T10", "T12", "T11", "T7"].index(e["id"]), lab, color=c,
                    fontsize=10, fontweight="bold", clip_on=True)
    ax.set_xlim(8, 14); ax.set_ylim(-130, -62); ax.set_ylabel("RSRP (dBm)"); ax.grid(alpha=0.3)
    ax.legend(loc="lower left", frameon=False)
    ax.set_title(key + (": timely handover" if col == 0 else f": A drops {CORNER_DROP_DB:g} dB at "
                 f"{CORNER_SAMPLE * cfg.SAMPLE_MS / 1000:g} s, handover too late"),
                 loc="left", fontweight="bold", color=NAVY, fontsize=11)
    ax.spines[["top", "right"]].set_visible(False)
    # state band
    colours = []
    for s, srv in zip(rec["state"], rec["serving"]):
        if s == "HANDOVER":
            colours.append(ORANGE)
        elif srv is None:
            colours.append(GREY if s == "IDLE" else "#C9D3DC")
        else:
            colours.append(CELL_COL[srv])
    sx.bar(t, 1, width=cfg.SAMPLE_MS / 1000, color=colours, align="edge")
    sx.set_xlim(8, 14); sx.set_yticks([]); sx.set_xlabel("time (s), zoomed on the handover (the run lasts 20 s)")
    sx.set_title("state: blue = on A, purple = on B, orange = handover, grey = idle / random access",
                 loc="left", fontsize=10, color=NAVY)
    for sp in sx.spines.values():
        sp.set_visible(False)
fig.suptitle(f"Step 3: Connected -> Handover -> Connected (policy: margin 3 dB for 300 ms; handover takes "
             f"{cfg.HANDOVER_TIME_MS} ms; RLF after {cfg.RLF_TIMER_MS} ms below threshold)",
             fontsize=13, fontweight="bold", color=NAVY)
fig.tight_layout(rect=(0, 0, 1, 0.95))
os.makedirs("figures", exist_ok=True)
out = os.path.join("figures", "step3_handover.png")
fig.savefig(out, dpi=130)
print(f"Saved {out}")
