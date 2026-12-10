"""Streamlit demo for Project 3.1 — Frequency reuse + handover.
Run: streamlit run demo_reuse.py
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "frequency-reuse-and-handover"))

import numpy as np
import matplotlib.pyplot as plt
import streamlit as st
import hexgrid as hg
import handover as ho
import signals as sig

st.set_page_config(page_title="3.1 Reuse & Handover", layout="wide")
st.title("3.1  Frequency Reuse & Handover")
st.caption("Interactive demo — computations use the same modules as the Python scripts.")

# ---------- Part A : reuse planner ----------
st.header("Part A · Reuse planner")
col1, col2, col3 = st.columns([1, 1, 2])
with col1:
    N = st.select_slider("Cluster size N", options=hg.valid_cluster_sizes(12), value=7)
with col2:
    sectors = st.radio("Antennas", ["omni", "3 × 120°", "6 × 60°"], index=0)
with col3:
    R = 1.0
    Q = float(np.sqrt(3 * N))
    interferers = {"omni": 6, "3 × 120°": 2, "6 × 60°": 1}[sectors]
    SIR = 10 * np.log10(Q ** 4 / interferers)
    m1, m2, m3 = st.columns(3)
    m1.metric("Q = D/R", f"{Q:.2f}")
    m2.metric("D (R=1 km)", f"{Q:.2f} km")
    m3.metric("S/I", f"{SIR:.1f} dB",
              delta="✅ ≥ 18 dB" if SIR >= 18 else "❌ < 18 dB",
              delta_color="normal" if SIR >= 18 else "inverse")

# small layout plot of the selected N
if N == 1 or hg.ij_for(N):
    cells = hg.layout(N, cluster_rings=2)
    fig, ax = plt.subplots(figsize=(5, 5))
    for (q, r), g in cells.items():
        x, y = hg.axial_to_xy(q, r, 1.0)
        corners = hg.hex_corners(x, y, 1.0)
        ax.fill(*zip(*corners), color=plt.cm.tab20((g - 1) / max(N, 1)), edgecolor="white", lw=0.4)
        ax.text(x, y, str(g), ha="center", va="center", fontsize=6)
    ax.set_aspect("equal"); ax.axis("off"); ax.set_title(f"N = {N}, Q = {Q:.2f}, {sectors}")
    st.pyplot(fig, use_container_width=False)

# ---------- Part B : handover simulator ----------
st.header("Part B · Handover on one 30 s walk")

serving_full = sig.serving_trace()
neigh_full  = sig.neighbour_trace()
rsrp_a = serving_full[3]
rsrp_b = neigh_full[3]

preset = st.radio(
    "Handover rule",
    ["Naive", "Hysteresis 3 dB", "Hysteresis 3 dB + TTT 0.5 s", "Over-tuned 6 dB + 1.5 s"],
    horizontal=True,
)

rules = {
    "Naive":                          (0.0, 1),
    "Hysteresis 3 dB":                (3.0, 1),
    "Hysteresis 3 dB + TTT 0.5 s":    (3.0, 5),
    "Over-tuned 6 dB + 1.5 s":        (6.0, 15),
}
h_db, ttt = rules[preset]

streak_log = []
serving, handovers = ho.run_rule(rsrp_a, rsrp_b, hysteresis_db=h_db,
                                 ttt_samples=ttt, streak_log=streak_log)
pings = ho.ping_pongs(handovers, serving)
low_before = int((np.minimum(rsrp_a, rsrp_b)[np.arange(len(serving))] < -100).sum()) if False else None
# serving RSRP while connected:
serving_rsrp = np.where(serving == 0, rsrp_a, rsrp_b)
below = int((serving_rsrp < -100).sum())

c1, c2, c3 = st.columns(3)
c1.metric("Handovers", len(handovers))
c2.metric("Ping-pongs", pings)
c3.metric("Samples < −100 dBm", below,
          delta="⚠ too-late risk" if below > 0 else "ok",
          delta_color="inverse" if below > 0 else "normal")

fig, axes = plt.subplots(2, 1, figsize=(11, 6), sharex=True,
                         gridspec_kw={"height_ratios": [3, 1]})
t = np.arange(len(rsrp_a)) * 0.1
axes[0].plot(t, rsrp_a, label="cell A", color="tab:blue", lw=1)
axes[0].plot(t, rsrp_b, label="cell B", color="tab:orange", lw=1)
axes[0].axhline(-100, ls=":", color="red", label="−100 dBm")
for k, h in enumerate(handovers):
    axes[0].axvline(h * 0.1, color="green", alpha=0.6, lw=0.8)
axes[0].set_ylabel("RSRP (dBm)"); axes[0].legend(loc="lower left"); axes[0].grid(alpha=0.3)
axes[1].plot(t, serving, drawstyle="steps-post", color="navy")
axes[1].set_yticks([0, 1]); axes[1].set_yticklabels(["A", "B"])
axes[1].set_xlabel("time (s)"); axes[1].set_ylabel("serving")
axes[1].grid(alpha=0.3)
st.pyplot(fig, use_container_width=True)

st.caption(f"Rule: margin = {h_db} dB, TTT = {ttt} samples ({ttt*100} ms). "
           "Try the presets — watch handovers drop 27 → 5 → 1, then watch the over-tuned "
           "rule drop below −100 dBm (too-late).")
