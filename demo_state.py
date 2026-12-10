"""Streamlit demo for Project 3.3 — Connection state machine.
Run: streamlit run demo_state.py
"""
import sys, os, importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FSM_DIR = ROOT / "connection-state-machine"
REUSE_DIR = ROOT / "frequency-reuse-and-handover"

# Add folders so `import fsm`, `import machine`, `import policies`, `import signals` all resolve.
sys.path.insert(0, str(FSM_DIR))
sys.path.insert(0, str(REUSE_DIR))

import numpy as np
import matplotlib.pyplot as plt
import streamlit as st

# ---- Load connection-state-machine/config.py explicitly (avoid name clash with capacity/config.py)
def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod

cfg = _load(FSM_DIR / "config.py", "fsm_config")

# `machine.py` does `import config as cfg` — point that name at our loaded module first
sys.modules["config"] = cfg

from machine import Device, simulate, random_access
from policies import POLICIES
import signals as sig   # from frequency-reuse-and-handover

st.set_page_config(page_title="3.3 Connection State Machine", layout="wide")
st.title("3.3  Connection State Machine")
st.caption("Idle → RACH → Connected → Handover → … → RLF → Idle")

# ---------- step 2 : random access ----------
st.header("Step 2 · Random access (Idle → Connected)")
c1, c2, c3 = st.columns(3)
miss = c1.slider("Missed preamble (%)", 0, 100, 30)
coll = c2.slider("Collision (%)", 0, 100, 20)
with c3:
    st.write("**Clean attach** ≈ 14 ms.")
    st.write("**Each missed preamble** +10 ms.")
    st.write("**Each collision** +0–20 ms back-off.")

rng = np.random.default_rng(42)

# Build a reproducible script of outcomes
script = []
if miss > 0:
    script.append("miss")
script += ["hit"]
if coll > 0:
    script += ["lose", "hit"]
script += ["win"]

dev = Device()
res = random_access(dev, "A", 0.0, rng, other_phones=0, script=script)

st.markdown("**Live transition log:**")
st.table([{k: d[k] for k in ("t_ms", "id", "from", "to", "trigger")} for d in dev.log])
st.write(f"Result: **{'connected' if res['success'] else 'failed'}** "
         f"in {res['t_ms']:.1f} ms, {res['attempts']} attempts, "
         f"{res['misses']} misses, {res['collisions']} collisions.")

# ---------- step 3/4 : policies on a 3-cell journey ----------
st.header("Step 3–4 · Handover + radio link failure on a 3-cell drive")

policy_name = st.radio("Policy", list(POLICIES.keys()), horizontal=True)
scenario = st.radio("Drive scenario", ["open street", "street corner"], horizontal=True)

serving_full = sig.serving_trace()
neigh_full  = sig.neighbour_trace()
rsrp_A = serving_full[3].copy()
rsrp_B = neigh_full[3].copy() + 5.0
t = np.arange(300)
rsrp_B = rsrp_B + 10.0 * np.exp(-((t - 150) / 60.0) ** 2)
rsrp_C = np.linspace(-115, -80, 300) + 2.0 * np.random.default_rng(3).normal(size=300)

if scenario == "street corner":
    rsrp_A[105:] -= 20.0

traces = [rsrp_A, rsrp_B, rsrp_C]

policy = POLICIES[policy_name]()
dev2 = Device()
dev2, rec = simulate(traces, ["A", "B", "C"], policy,
                     rng=np.random.default_rng(cfg.SEED),
                     other_phones=cfg.LIGHT_LOAD_PHONES, dev=dev2)

handovers = sum(1 for d in dev2.log if d["id"] == "T9")
rlfs = sum(1 for d in dev2.log if d["id"] in ("T11", "T12"))

m1, m2, m3 = st.columns(3)
m1.metric("Handovers (T9)", handovers)
m2.metric("RLFs (T11 + T12)", rlfs,
          delta="⚠ too-late" if rlfs else "none",
          delta_color="inverse" if rlfs else "normal")
m3.metric("Samples connected", sum(1 for s in rec["serving"] if s is not None))

fig, ax = plt.subplots(figsize=(11, 4.5))
tt = np.arange(300) * 0.1
for name, tr in zip(["A", "B", "C"], traces):
    ax.plot(tt, tr, lw=1, label=f"cell {name}")
ax.axhline(cfg.RLF_THRESHOLD_DBM, ls=":", color="red",
           label=f"RLF threshold {cfg.RLF_THRESHOLD_DBM:.0f} dBm")
for d in dev2.log:
    if d["id"] in ("T9", "T10", "T11", "T12"):
        color = {"T9": "orange", "T10": "green", "T11": "red", "T12": "red"}[d["id"]]
        ax.axvline(d["t_ms"] / 1000, color=color, alpha=0.6, lw=0.8)
ax.set_xlabel("time (s)"); ax.set_ylabel("RSRP (dBm)")
ax.legend(loc="lower left"); ax.grid(alpha=0.3)
st.pyplot(fig, use_container_width=True)

st.markdown("**State-machine transition log (filtered):**")
interesting = [d for d in dev2.log
               if d["id"] in ("T1", "T7", "T9", "T10", "T11", "T12")]
if interesting:
    st.table([{k: d[k] for k in ("t_ms", "id", "from", "to", "trigger")} for d in interesting])
else:
    st.info("No handover or RLF occurred for this policy/scenario combination.")

st.caption("Switch policy → naive gives many handovers; hysteresis + TTT gives few but "
           "can lose the link when the corner drop is sudden (T12).")
