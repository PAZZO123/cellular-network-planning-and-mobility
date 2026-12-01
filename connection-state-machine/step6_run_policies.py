"""
Step 6: drive the full state machine through the A -> B -> C journey under each policy and
write a time-stamped log of every state change (time, transition id, cell, trigger).

Same journey, same random seed for random access, only the policy differs.

Run:  python step6_run_policies.py
Output: logs/<policy>.csv, printed log excerpts + figures/step6_runs.png
"""
import csv
import os
from collections import Counter

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import config as cfg
from machine import Device, simulate
from policies import POLICIES
from scenario import journey

J = journey()
names = cfg.CELL_NAMES
os.makedirs("logs", exist_ok=True)
runs = {}
for key, make in POLICIES.items():
    policy = make()
    dev, rec = simulate(J["traces"], names, policy, np.random.default_rng(cfg.SEED), dev=Device("UE-1"))
    runs[key] = (policy.name, dev, rec)
    fname = os.path.join("logs", key.replace(" + ", "_").replace(" ", "_") + ".csv")
    with open(fname, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["t_s", "x_km", "transition", "from", "to", "cell", "trigger"])
        for e in dev.log:
            w.writerow([f"{e['t_ms'] / 1000:.3f}", f"{e['t_ms'] / 1000 * cfg.SPEED_M_S / 1000:.3f}",
                        e["id"], e["from"], e["to"], e["cell"], e["trigger"]])
    ids = Counter(e["id"] for e in dev.log)
    print(f"=== {policy.name}: {len(dev.log)} transitions -> {fname}")
    print("    by id: " + ", ".join(f"{k} x{v}" for k, v in sorted(ids.items(), key=lambda kv: int(kv[0][1:]))))
    late = [i for i, e in enumerate(dev.log) if e["id"] in ("T11", "T12")]
    head = dev.log[:late[0]] if late else dev.log
    show = [e for e in head if e["id"] in ("T9", "T10")][:6]
    if late:                                        # then the failure and its recovery
        i = late[0]
        show += [{"gap": True}] + dev.log[i: i + 7]
    else:
        show += [{"gap": True}] + [e for e in dev.log if e["id"] in ("T9", "T10")][-2:]
    for e in show:
        if e.get("gap"):
            print("    ...")
            continue
        print(f"    {e['t_ms'] / 1000:>7.2f} s  {e['id']:<3} {e['from']:<22.22} -> {e['to']:<22.22} {e['trigger'][:95]}")
    print()

# ---------------- figure ----------------
NAVY, RED, ORANGE, GREY = "#0B1F3D", "#D64541", "#F28C18", "#9AA5B1"
COL = ["#17A2C4", "#7B5CC4", "#2E9E6A"]
t = J["t_s"]
fig, axes = plt.subplots(5, 1, figsize=(15, 10), gridspec_kw={"height_ratios": [2.4, 0.5, 0.9, 0.5, 0.9]}, sharex=True)
ax = axes[0]
for c in range(3):
    ax.plot(t, J["traces"][c], color=COL[c], lw=0.8, label=f"cell {names[c]}")
ax.axhline(cfg.RLF_THRESHOLD_DBM, color=RED, ls=":", lw=1.3)
ax.set_ylim(-135, -55); ax.set_ylabel("RSRP (dBm)"); ax.grid(alpha=0.3)
ax.legend(loc="upper center", ncol=3, frameon=False)
ax.set_title("The same journey under both policies (dotted: RLF threshold)", loc="left", fontweight="bold", color=NAVY)
ax.spines[["top", "right"]].set_visible(False)
for k, (key, (name, dev, rec)) in enumerate(runs.items()):
    band, ev = axes[1 + 2 * k], axes[2 + 2 * k]
    cols = [ORANGE if s == "HANDOVER" else (GREY if srv is None else COL[srv])
            for s, srv in zip(rec["state"], rec["serving"])]
    band.bar(t, 1, width=cfg.SAMPLE_MS / 1000, align="edge", color=cols)
    band.set_yticks([]); [sp.set_visible(False) for sp in band.spines.values()]
    band.set_title(f"{name}: serving cell (orange = handover in progress, grey = idle / random access)",
                   loc="left", fontsize=10.5, color=NAVY, fontweight="bold")
    rows = {"T9": 3, "T10": 2, "T11": 1, "T12": 1, "T7": 0}
    for e in dev.log:
        if e["id"] in rows and not (e["id"] == "T7" and e["t_ms"] < 500):
            c = {"T9": ORANGE, "T10": "#2E9E6A", "T11": RED, "T12": RED, "T7": NAVY}[e["id"]]
            ev.plot(e["t_ms"] / 1000, rows[e["id"]], "|", color=c, ms=12, mew=2)
    ev.set_yticks(range(4)); ev.set_yticklabels(["T7 reconnect", "T11/T12 RLF", "T10 HO done", "T9 HO start"], fontsize=9)
    ev.set_ylim(-0.6, 3.6); ev.grid(axis="x", alpha=0.3)
    ev.spines[["top", "right"]].set_visible(False)
axes[-1].set_xlabel("time (s)  (A-B overlap around 45-105 s, corner at 212 s)")
fig.suptitle("Step 6: the state machine driven through A -> B -> C under each handover policy",
             fontsize=14, fontweight="bold", color=NAVY)
fig.tight_layout(rect=(0, 0, 1, 0.96))
os.makedirs("figures", exist_ok=True)
out = os.path.join("figures", "step6_runs.png")
fig.savefig(out, dpi=130)
print(f"Saved {out}")
