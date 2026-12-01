"""
Step 4: the naive and hysteresis-plus-TTT policies as interchangeable objects with the same
input/output shape (policies.py), checked against the practical session's own code.

  1. Re-run problem 1's two-cell traces through both policies here and through
     frequency-reuse-and-handover/handover.py: the handover samples must be identical.
  2. Same check on 200 random three-cell journeys against handover.run_rule_multi.
  3. Show how the two policies decide on problem 1's traces.

The check uses decisions only (an instant handover), exactly like problem 1. The state
machine's handover time and radio-link failure come into play from step 6.

Run:  python step4_policies.py
Output: printed checks + figures/step4_policies.png
"""
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import config as cfg
from policies import POLICIES

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frequency-reuse-and-handover"))
from handover import ping_pongs, run_rule, run_rule_multi  # noqa: E402  (problem 1's code)
from signals import neighbour_trace, serving_trace  # noqa: E402


def decide_all(policy, traces, start=0):
    """Apply a policy at every sample with instant handovers: (serving per sample, handover samples)."""
    policy.reset()
    serving, log, hos = start, [], []
    for t in range(len(traces[0])):
        tgt = policy.decide(serving, [tr[t] for tr in traces])
        if tgt is not None:
            serving = tgt
            hos.append(t)
        log.append(serving)
    return np.array(log), hos


# problem 1's own reference settings for each policy
REF = {"naive": (0.0, 1), "hysteresis + TTT": (cfg.HYSTERESIS_DB, cfg.TTT_SAMPLES)}

# ---- 1. problem 1's two-cell traces ----
a = serving_trace()[3]
b = neighbour_trace()[3]
print("1. Problem 1's traces (300 samples, cell A serving, phone moving to B)\n")
print(f"{'policy':<34} {'handovers':>9} {'ping-pongs':>10}  first handover  same as problem 1?")
results = {}
for key, make in POLICIES.items():
    pol = make()
    log, hos = decide_all(pol, [a, b])
    ref_log, ref_hos = run_rule(a, b, *REF[key])
    same = hos == ref_hos and np.array_equal(log, ref_log)
    results[key] = (pol.name, log, hos)
    print(f"{pol.name:<34} {len(hos):>9} {ping_pongs(hos, log):>10}  {hos[0] * cfg.SAMPLE_MS / 1000:>9.1f} s     "
          f"{'yes, identical' if same else 'NO'}")

# ---- 2. random three-cell journeys ----
print("\n2. 200 random three-cell journeys (A fades, B rises then fades, C rises)")
rng = np.random.default_rng(cfg.SEED)
t = np.arange(400)
agree = {k: 0 for k in POLICIES}
for _ in range(200):
    tr = [-70 - 0.12 * t, -110 + 0.2 * t - 0.0006 * t ** 2, -125 + 0.12 * t]
    tr = [x + np.cumsum(rng.normal(0, 0.3, len(t))) + rng.normal(0, 2, len(t)) for x in tr]
    for key, make in POLICIES.items():
        log, hos = decide_all(make(), tr)
        ref_log, ref_hos = run_rule_multi(tr, *REF[key])
        agree[key] += hos == ref_hos and np.array_equal(log, ref_log)
for key in POLICIES:
    print(f"   {key:<18} identical to problem 1's run_rule_multi in {agree[key]} of 200 journeys")

# ---------------- figure ----------------
NAVY, BLUE, PURPLE, ORANGE, GREEN, RED = "#0B1F3D", "#17A2C4", "#7B5CC4", "#F28C18", "#2E9E6A", "#D64541"
secs = np.arange(len(a)) * cfg.SAMPLE_MS / 1000
fig, axes = plt.subplots(3, 1, figsize=(14, 8.5), gridspec_kw={"height_ratios": [3, 0.6, 0.6]}, sharex=True)
ax = axes[0]
ax.plot(secs, a, color=BLUE, lw=1.5, label="cell A (serving at start)")
ax.plot(secs, b, color=PURPLE, lw=1.5, label="cell B")
for (key, (name, log, hos)), col, y in zip(results.items(), [RED, GREEN], [-66, -70]):
    for h in hos:
        ax.axvline(h * cfg.SAMPLE_MS / 1000, color=col, lw=1, alpha=0.6, ls="--" if key == "naive" else "-")
    ax.text(0.3, y, f"{name}: {len(hos)} handover{'s' if len(hos) > 1 else ''}, {ping_pongs(hos, log)} ping-pongs",
            color=col, fontweight="bold")
ax.set_ylabel("RSRP (dBm)"); ax.set_ylim(-110, -62); ax.grid(alpha=0.3)
ax.legend(loc="lower left", frameon=False)
ax.set_title("Problem 1's traces through both policies (vertical lines = handover decisions)", loc="left",
             fontweight="bold", color=NAVY)
ax.spines[["top", "right"]].set_visible(False)
for sx, (key, (name, log, _)) in zip(axes[1:], results.items()):
    sx.bar(secs, 1, width=cfg.SAMPLE_MS / 1000, align="edge", color=[BLUE if s == 0 else PURPLE for s in log])
    sx.set_yticks([]); sx.set_title(f"serving cell, {name} (blue = A, purple = B)", loc="left", fontsize=10, color=NAVY)
    for sp in sx.spines.values():
        sp.set_visible(False)
axes[-1].set_xlabel("time (s)")
fig.suptitle("Step 4: naive vs hysteresis + TTT, same interface, same results as the practical session",
             fontsize=14, fontweight="bold", color=NAVY)
fig.tight_layout(rect=(0, 0, 1, 0.95))
os.makedirs("figures", exist_ok=True)
out = os.path.join("figures", "step4_policies.png")
fig.savefig(out, dpi=130)
print(f"\nSaved {out}")
