"""Streamlit demo for Project 3.2 — Capacity planning for Kigali.
Run: streamlit run demo_capacity.py
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "capacity-planning"))

import numpy as np
import matplotlib.pyplot as plt
import streamlit as st
import capacity as cap
import config as cfg

st.set_page_config(page_title="3.2 Capacity Planning", layout="wide")
st.title("3.2  Capacity Planning · Kigali")
st.caption(f"Scenario: {cfg.TOTAL_SPECTRUM_MHZ:.0f} MHz licence · "
           f"{cfg.CHANNEL_BANDWIDTH_KHZ:.0f} kHz channels · "
           f"{cfg.COVERAGE_AREA_KM2:.0f} km² · R = {cfg.CELL_RADIUS_KM} km")

# ---------- controls ----------
c1, c2, c3 = st.columns(3)
with c1:
    N = st.selectbox("Cluster size N", cfg.CANDIDATE_N, index=len(cfg.CANDIDATE_N) - 1)
with c2:
    sectors = st.radio("Antennas", ["omni", "120° (×3)", "60° (×6)"], index=0, horizontal=True)
with c3:
    R = st.select_slider("Cell radius R (km)", options=[1.0, 0.5, 0.25], value=1.0)

interferers = {"omni": 6, "120° (×3)": 2, "60° (×6)": 1}[sectors]

# ---------- compute ----------
plan = cap.plan(cfg.TOTAL_SPECTRUM_MHZ, cfg.CHANNEL_BANDWIDTH_KHZ, N,
                cfg.COVERAGE_AREA_KM2, R)
SIR = cap.sir_db(N, interferers=interferers)

m1, m2, m3, m4 = st.columns(4)
m1.metric("Channels / cell", plan["channels_per_cell"])
m2.metric("Cells (sites)", f"{plan['cells']:,}")
m3.metric("Simultaneous calls", f"{plan['capacity']:,}",
          delta=f"{plan['capacity'] / 16017:.2f}× vs baseline")
m4.metric("S/I", f"{SIR:.1f} dB",
          delta="✅ ≥ 18 dB" if SIR >= 18 else "❌ < 18 dB",
          delta_color="normal" if SIR >= 18 else "inverse")

st.markdown("---")

# ---------- sweep: capacity vs N with current antenna option ----------
st.subheader("Capacity vs reuse factor (this antenna option)")
rows = []
for n in [1, 3, 4, 7, 9, 12]:
    p = cap.plan(cfg.TOTAL_SPECTRUM_MHZ, cfg.CHANNEL_BANDWIDTH_KHZ, n, cfg.COVERAGE_AREA_KM2, R)
    s = cap.sir_db(n, interferers=interferers)
    rows.append((n, p["capacity"], p["Q"], s, s >= 18))

fig, ax1 = plt.subplots(figsize=(10, 4))
ns = [r[0] for r in rows]
caps = [r[1] for r in rows]
cols = ["tab:green" if r[4] else "tab:red" for r in rows]
ax1.bar([str(n) for n in ns], caps, color=cols)
ax1.set_ylabel("Simultaneous calls")
ax1.set_xlabel("N")
ax2 = ax1.twinx()
ax2.plot([str(n) for n in ns], [r[3] for r in rows], "o-", color="navy")
ax2.axhline(18, ls=":", color="red", label="18 dB")
ax2.set_ylabel("S/I (dB)")
ax2.legend(loc="upper left")
st.pyplot(fig, use_container_width=True)

# ---------- sectoring + splitting summary ----------
st.subheader("Levers compared")
base_calls = cap.plan(cfg.TOTAL_SPECTRUM_MHZ, cfg.CHANNEL_BANDWIDTH_KHZ, 7,
                      cfg.COVERAGE_AREA_KM2, 1.0)["capacity"]

table = []
for label, n, sec, r in [
    ("Baseline omni, R=1 km",      7, "omni", 1.0),
    ("Sectoring 120°, R=1 km",     4, "120° (×3)", 1.0),
    ("Sectoring 60°, R=1 km",      3, "60° (×6)", 1.0),
    ("Splitting omni, R=0.5 km",   7, "omni", 0.5),
    ("Splitting omni, R=0.25 km",  7, "omni", 0.25),
    ("Both 60°, R=0.5 km",         3, "60° (×6)", 0.5),
    ("Both 60°, R=0.25 km",        3, "60° (×6)", 0.25),
]:
    p = cap.plan(cfg.TOTAL_SPECTRUM_MHZ, cfg.CHANNEL_BANDWIDTH_KHZ, n,
                 cfg.COVERAGE_AREA_KM2, r)
    table.append({"Plan": label, "N": n, "Sites": p["cells"],
                  "Calls": f"{p['capacity']:,}",
                  "Gain": f"{p['capacity'] / base_calls:.2f}×"})
st.dataframe(table, use_container_width=True, hide_index=True)

# ---------- Erlang B ----------
st.subheader("The trunking cost of sectoring")
pools, ch_per_pool, label = {
    "omni":      (1, cap.channels_per_cell(cap.total_channels(20, 50), 7), "omni, N=7"),
    "120° (×3)": (3, cap.channels_per_cell(cap.total_channels(20, 50), 7) // 3, "120°, N=7"),
    "60° (×6)":  (6, cap.channels_per_cell(cap.total_channels(20, 50), 7) // 6, "60°, N=7"),
}[sectors]
per_pool_traffic = cap.erlang_capacity(ch_per_pool, cfg.GRADE_OF_SERVICE)
st.write(f"**{label}** — {pools} pool(s) of {ch_per_pool} channels each at 2 % blocking → "
         f"**{per_pool_traffic:.1f} Erlangs** per pool "
         f"({per_pool_traffic * pools:.1f} E per site).")
