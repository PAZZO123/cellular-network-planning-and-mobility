"""
Step 2: Idle -> Random Access -> Connected.

A. one clean attach (everything works first time)
B. one scripted attach that hits both problems: a missed preamble, then a lost contention
C. 10,000 attaches at light and heavy load: success rate, attempts and delay

Run:  python step2_random_access.py
Output: printed logs and table + figures/step2_random_access.png
"""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import config as cfg
from fsm import State
from machine import Device, collision_prob, detect_prob, random_access


def show(log):
    for e in log:
        print(f"  {e['t_ms']:>6.1f} ms  {e['id']:<3} {e['from']:<31} -> {e['to']:<31} {e['trigger']}")


rng = np.random.default_rng(cfg.SEED)

print("A. Clean attach to cell A")
a = Device("UE-1")
ra = random_access(a, "A", 0.0, rng, script=["hit", "win"])
show(a.log)
print(f"  -> connected after {ra['t_ms']:.0f} ms, {ra['attempts']} attempt\n")

print("B. Attach with a missed preamble and a lost contention")
b = Device("UE-1")
rb = random_access(b, "A", 0.0, rng, script=["miss", "hit", "lose", "hit", "win"])
show(b.log)
print(f"  -> connected after {rb['t_ms']:.0f} ms, {rb['attempts']} attempts "
      f"({rb['misses']} missed, {rb['collisions']} collision)\n")

print(f"C. 10,000 attaches each. Preamble detection: attempt 1 = {detect_prob(1):.0%}, 2 = {detect_prob(2):.0%}, "
      f"3 = {detect_prob(3):.0%}")
runs = {}
print(f"{'load':<22} {'P(collision)':>12} {'success':>8} {'mean attempts':>14} {'mean delay':>11} {'95th pct':>9} {'worst':>7}")
for label, k in [(f"light ({cfg.LIGHT_LOAD_PHONES} other phones)", cfg.LIGHT_LOAD_PHONES),
                 (f"heavy ({cfg.HEAVY_LOAD_PHONES} other phones)", cfg.HEAVY_LOAD_PHONES)]:
    res = [random_access(Device(), "A", 0.0, rng, other_phones=k) for _ in range(10_000)]
    ok = [r for r in res if r["success"]]
    d = np.array([r["t_ms"] for r in ok])
    runs[label] = d
    print(f"{label:<22} {collision_prob(k):>11.1%} {len(ok) / len(res):>8.2%} "
          f"{np.mean([r['attempts'] for r in res]):>14.2f} {d.mean():>8.1f} ms {np.percentile(d, 95):>6.0f} ms {d.max():>4.0f} ms")

# ---------------- figure ----------------
NAVY, BLUE, GREEN, RED, ORANGE = "#0B1F3D", "#17A2C4", "#2E9E6A", "#D64541", "#F28C18"
order = [State.IDLE, State.RA_PREAMBLE, State.RA_RESPONSE, State.RA_CONN_REQUEST, State.RA_CONTENTION, State.CONNECTED]
names = ["Idle", "Msg1 preamble", "Msg2 response", "Msg3 request", "Msg4 contention", "Connected"]
idx = {s.value: i for i, s in enumerate(order)}
fig, (ax, hx) = plt.subplots(1, 2, figsize=(15, 6.2), gridspec_kw={"width_ratios": [1.25, 1]})
for log, col, lab, off in [(a.log, GREEN, "A. clean attach", 0.08), (b.log, ORANGE, "B. miss + collision", -0.08)]:
    ts = [0.0] + [e["t_ms"] for e in log]
    ys = [0] + [idx[e["to"]] for e in log]
    ax.step(ts + [ts[-1] + 5], [y + off for y in ys] + [ys[-1] + off], where="post", color=col, lw=2.5, label=lab)
    for e in log:
        if e["id"] in ("T3", "T8"):
            ax.annotate(f"{e['id']}: {'preamble missed' if e['id'] == 'T3' else 'collision lost'}",
                        (e["t_ms"], 1 + off), xytext=(e["t_ms"] + 2, 2.6 if e["id"] == "T3" else 3.4),
                        color=RED, fontweight="bold", arrowprops=dict(arrowstyle="->", color=RED))
ax.set_yticks(range(len(order))); ax.set_yticklabels(names)
ax.set_xlabel("time (ms)"); ax.grid(alpha=0.3); ax.legend(loc="lower right", frameon=False)
ax.set_title(f"Two attaches: A connects in {ra['t_ms']:.0f} ms, B needs {rb['attempts']} attempts and {rb['t_ms']:.0f} ms",
             loc="left", fontweight="bold", color=NAVY, fontsize=11)
ax.spines[["top", "right"]].set_visible(False)
bins = np.arange(0, 140, 4)
for (label, d), col in zip(runs.items(), [BLUE, RED]):
    hx.hist(d, bins=bins, color=col, alpha=0.6, label=f"{label}: mean {d.mean():.0f} ms")
hx.set_xlabel("time from Idle to Connected (ms)"); hx.set_ylabel("attaches (of 10,000)")
hx.legend(frameon=False)
hx.set_title("10,000 attaches: more phones, more collisions, longer attach", loc="left", fontweight="bold",
             color=NAVY, fontsize=11)
hx.spines[["top", "right"]].set_visible(False)
fig.suptitle("Step 2: random access (4-step RACH) from Idle to Connected", fontsize=14, fontweight="bold", color=NAVY)
fig.tight_layout(rect=(0, 0, 1, 0.94))
os.makedirs("figures", exist_ok=True)
out = os.path.join("figures", "step2_random_access.png")
fig.savefig(out, dpi=130)
print(f"\nSaved {out}")
