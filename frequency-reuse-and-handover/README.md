# 1. Frequency Reuse and Handover

**Problem:** a network has only a limited set of frequencies, so it must reuse them in many cells without same-frequency cells interfering too much. A phone moving between cells must then be handed over at the right moment: not so eagerly that it bounces back and forth (ping-pong), and not so late that the call drops.

**Part A: reuse planner.** Hexagonal cells, frequency groups for cluster sizes N = 1, 3, 4, 7 (also 9, 12), and the reuse ratio Q = D/R = √(3N).

**Part B: handover simulator.** Noisy signal traces for a serving and a neighbour cell, and three decision rules: naive, hysteresis, and hysteresis plus time-to-trigger.

| Step | Script | What it does | Status |
|---|---|---|---|
| 1 | `step1_check_env.py` | Checks that NumPy and Matplotlib work | done |
| 2 | `step2_hex_centers.py` (+ `hexgrid.py`) | Centre coordinates of cells in rings around the origin, using axial coordinates (q, r) and radius R | done |
| 3–6 | (next) | Frequency groups for N, layouts for N = 1, 3, 4, 7, Q-vs-N table | to do |

### Step 2 result

![Hexagonal cells in two rings](figures/step2_hex_grid.png)

Two rings around the origin give 19 cells (1 + 6 + 12; in general 1 + 3k(k+1)). Every neighbouring pair of centres is exactly √3·R apart, which the script checks.
| 7–14 | (next) | Signal traces, three handover rules, comparison | to do |
| Lab tasks 1–6 | (later) | N = 9 and 12, three neighbours, parameter sweep, high speed, load-balancing bias, sectoring | to do |
