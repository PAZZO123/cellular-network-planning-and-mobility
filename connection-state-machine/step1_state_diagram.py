"""
Step 1: the complete state machine as a table and a diagram: states, allowed transitions,
and each transition's trigger, including the radio-link-failure (RLF) path back to Idle.

Run:  python step1_state_diagram.py
Output: printed transition table + figures/step1_state_diagram.png
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from fsm import RANDOM_ACCESS, TRANSITIONS, State

print(f"{len(State)} states ({len(RANDOM_ACCESS)} of them are RACH sub-states), {len(TRANSITIONS)} transitions\n")
print(f"{'id':<4} {'from':<31} {'to':<31} trigger")
print("-" * 140)
for tid, f, t, why in TRANSITIONS:
    print(f"{tid:<4} {f.value:<31} {t.value:<31} {why}")

# ---------------- diagram ----------------
NAVY, BLUE, GREEN, ORANGE, RED, GREY = "#0B1F3D", "#17A2C4", "#2E9E6A", "#F28C18", "#D64541", "#6B7785"
pos = {State.IDLE: (0, 4), State.RA_PREAMBLE: (3.4, 4), State.RA_RESPONSE: (6.6, 4),
       State.RA_CONN_REQUEST: (9.8, 4), State.RA_CONTENTION: (13, 4),
       State.CONNECTED: (13, 0), State.HANDOVER: (6.6, 0)}
label = {State.IDLE: "IDLE\nno connection", State.RA_PREAMBLE: "Msg1\npreamble",
         State.RA_RESPONSE: "Msg2\nresponse + TA", State.RA_CONN_REQUEST: "Msg3\nconnection\nrequest",
         State.RA_CONTENTION: "Msg4\ncontention\nresolution", State.CONNECTED: "CONNECTED\nserving cell",
         State.HANDOVER: "HANDOVER\nin progress"}
colour = {State.IDLE: GREY, State.CONNECTED: GREEN, State.HANDOVER: ORANGE}
W, H = 2.3, 1.35

fig, ax = plt.subplots(figsize=(15, 8.2))
ax.add_patch(FancyBboxPatch((3.4 - W / 2 - 0.35, 4 - H / 2 - 0.45), 13 - 3.4 + W + 0.7, H + 1.25,
                            boxstyle="round,pad=0.05,rounding_size=0.3", facecolor="#EAF6FA", edgecolor=BLUE, ls="--", lw=1.5))
ax.text(8.2, 4 + H / 2 + 0.5, "RANDOM ACCESS (4-step RACH)", ha="center", fontsize=12, fontweight="bold", color=BLUE)
for s, (x, y) in pos.items():
    c = colour.get(s, BLUE)
    ax.add_patch(FancyBboxPatch((x - W / 2, y - H / 2), W, H, boxstyle="round,pad=0.02,rounding_size=0.25",
                                facecolor=c, edgecolor=NAVY, lw=1.5))
    ax.text(x, y, label[s], ha="center", va="center", color="white", fontsize=11.5, fontweight="bold")


def arrow(a, b, tid, rad=0.0, colour=NAVY, start=None, end=None, text_at=None, ls="-"):
    p = FancyArrowPatch(start or pos[a], end or pos[b], connectionstyle=f"arc3,rad={rad}", arrowstyle="-|>",
                        mutation_scale=18, lw=2, color=colour, ls=ls, shrinkA=0, shrinkB=0)
    ax.add_patch(p)
    if text_at:
        ax.text(*text_at, tid, ha="center", va="center", fontsize=11, fontweight="bold", color=colour,
                bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor=colour))


hw = W / 2
arrow(None, None, "T1", start=(0 + hw, 4.2), end=(3.4 - hw, 4.2), text_at=(1.7, 4.55))
arrow(None, None, "T4", start=(3.4 - hw, 3.8), end=(0 + hw, 3.8), colour=RED, text_at=(1.7, 3.45))
arrow(None, None, "T2", start=(3.4 + hw, 4), end=(6.6 - hw, 4), text_at=(5.0, 4.35))
arrow(None, None, "T5", start=(6.6 + hw, 4), end=(9.8 - hw, 4), text_at=(8.2, 4.35))
arrow(None, None, "T6", start=(9.8 + hw, 4), end=(13 - hw, 4), text_at=(11.4, 4.35))
# T3: self-loop on Msg1 (power ramping)
arrow(None, None, "T3", start=(3.0, 4 + H / 2), end=(3.8, 4 + H / 2), rad=-1.6, colour=BLUE, text_at=(3.4, 5.55))
# T8: collision lost, back to Msg1 (under the RACH row)
arrow(None, None, "T8", start=(13 - 0.6, 4 - H / 2), end=(3.4 + 0.6, 4 - H / 2), rad=-0.18, colour=BLUE, text_at=(8.2, 2.35))
arrow(None, None, "T7", start=(13, 4 - H / 2), end=(13, 0 + H / 2), colour=GREEN, text_at=(13.45, 2.0))
arrow(None, None, "T9", start=(13 - hw, 0.25), end=(6.6 + hw, 0.25), colour=ORANGE, text_at=(9.8, 0.6))
arrow(None, None, "T10", start=(6.6 + hw, -0.25), end=(13 - hw, -0.25), colour=GREEN, text_at=(9.8, -0.6))
arrow(None, None, "T12", start=(6.6 - hw, 0), end=(0.2, 4 - H / 2), rad=-0.25, colour=RED, ls="--", text_at=(2.2, 1.0))
arrow(None, None, "T11", start=(13, 0 - H / 2), end=(-0.3, 4 - H / 2), rad=-0.42, colour=RED, ls="--", text_at=(8.4, -2.25))

ax.text(-1.2, -2.9, "red = failure paths (RA failure T4; radio link failure T11, T12, the too-late handover)    "
        "blue = RACH retries    numbers match the transition table", fontsize=10.5, color=NAVY)
ax.set_xlim(-1.5, 14.6); ax.set_ylim(-3.2, 6.1); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Step 1: connection state machine of a mobile device", fontsize=15, fontweight="bold", color=NAVY)
fig.tight_layout()
os.makedirs("figures", exist_ok=True)
out = os.path.join("figures", "step1_state_diagram.png")
fig.savefig(out, dpi=130)
print(f"\nSaved {out}")
