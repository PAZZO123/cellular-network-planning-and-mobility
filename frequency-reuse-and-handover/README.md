# 1. Frequency Reuse and Handover

**Problem:** a network has only a limited set of frequencies, so it must reuse them in many cells without same-frequency cells interfering too much. A phone moving between cells must then be handed over at the right moment: not so eagerly that it bounces back and forth (ping-pong), and not so late that the call drops.

**Part A: reuse planner.** Hexagonal cells, frequency groups for cluster sizes N = 1, 3, 4, 7 (also 9, 12), and the reuse ratio Q = D/R = √(3N).

**Part B: handover simulator.** Noisy signal traces for a serving and a neighbour cell, and three decision rules: naive, hysteresis, and hysteresis plus time-to-trigger.

| Step | Script | What it does | Status |
|---|---|---|---|
| 1 | `step1_check_env.py` | Checks that NumPy and Matplotlib work | done |
| 2 | `step2_hex_centers.py` (+ `hexgrid.py`) | Centre coordinates of cells in rings around the origin, using axial coordinates (q, r) and radius R | done |
| 3 | `step3_frequency_groups.py` (+ `hexgrid.py`) | Frequency group 1..N for every cell, from axial coordinates and the tiling vectors from i, j | done |
| 4 | `step4_layouts.py` | Layouts of 19 clusters (centre + 2 rings) for N = 1, 3, 4, 7 | done |
| 5 | `step5_plot_layouts.py` | The four layouts side by side, at the same scale | done |
| 6 | `step6_q_table.py` | Summary table of N, Q and groups visible (+ CSV) | done |

### Step 2 result

![Hexagonal cells in two rings](figures/step2_hex_grid.png)

Two rings around the origin give 19 cells (1 + 6 + 12; in general 1 + 3k(k+1)). Every neighbouring pair of centres is exactly √3·R apart, which the script checks.

### Step 3 result

![Frequency groups for N = 7](figures/step3_groups_N7.png)

Walk *i* cells, turn 60°, walk *j* cells: that lands on the nearest cell with the same frequency group, and N = i² + ij + j². In axial coordinates this is the vector **a = (i, j)**; rotating it 60° gives **b = (−j, i + j)**. Two cells share a group exactly when their difference is a whole-number combination of a and b.

| N | i | j | groups used | nearest same-group distance D/R | √(3N) |
|---|---|---|---|---|---|
| 1 | 1 | 0 | 1 | 1.732 | 1.732 |
| 3 | 1 | 1 | 3 | 3.000 | 3.000 |
| 4 | 2 | 0 | 4 | 3.464 | 3.464 |
| 7 | 2 | 1 | 7 | 4.583 | 4.583 |
| 9 | 3 | 0 | 9 | 5.196 | 5.196 |
| 12 | 2 | 2 | 12 | 6.000 | 6.000 |

The measured distance matches the formula Q = D/R = √(3N) for every N, and for N ≥ 3 no cell shares a group with any of its six neighbours.

### Steps 4–6 result

![Reuse layouts for N = 1, 3, 4, 7](figures/step5_reuse_layouts.png)

Each layout is a centre cluster plus two rings of copies (1 + 6 + 12 = 19 clusters; 19 × N cells), placed at whole-number combinations of the tiling vectors a and b. Every group appears exactly 19 times. The panels share one scale, and the red circle (radius D) passes through the nearest cells reusing group 1.

| N | Q = √(3N) | D for R = 1 km | groups visible | share of spectrum per cell |
|---|---|---|---|---|
| 1 | 1.732 | 1.73 km | 1 | 100% |
| 3 | 3.000 | 3.00 km | 3 | 33% |
| 4 | 3.464 | 3.46 km | 4 | 25% |
| 7 | 4.583 | 4.58 km | 7 | 14% |

### Step 7 result (Part B begins)

![Serving-cell trace built from three parts](figures/step7_serving_trace.png)

RSRP[t] = start + slope·t + random walk[t] + noise[t], with one sample every 100 ms (300 samples = 30 s):

| Part | Physical meaning | Setting |
|---|---|---|
| Linear trend | path loss as the phone moves away | −75 dBm, −0.08 dB per sample (−24 dB in 30 s) |
| Random walk | slow shadowing by buildings and trees: each sample = previous + a small step, so it is correlated | step σ = 0.3 dB |
| Independent noise | fast fading and measurement error: a fresh value every sample | σ = 2 dB |

A fixed random seed makes every run identical, so the later handover comparisons are fair.

### Step 8 result

![Serving and neighbour traces crossing](figures/step8_both_traces.png)

The neighbour cell B starts at −98 dBm and rises 0.05 dB per sample, with its own random walk and noise (seed 2). It first becomes stronger at **12.9 s**. Between about 11 s and 21 s the two signals keep coming within ±3 dB of each other, and **"which cell is stronger" flips 27 times**. Each flip is a handover for a rule that switches the instant the neighbour edges ahead (step 9).

### Steps 9–10 result: the ping-pong effect

![Naive rule handovers](figures/step10_naive_handovers.png)

The naive rule ("hand over the moment the other cell is stronger") makes **27 handovers** in 30 seconds. The ideal for this walk is **1** (A → B once, at about 13 s). 25 of the 26 return handovers go back to the cell just left within 1 second; most are only 0.1 s apart. The phone walked in a straight line, so every extra handover came from noise and shadowing alone. Each one costs signalling and briefly interrupts data.

### Step 11 result: hysteresis margin

![Hysteresis rule and margin sweep](figures/step11_hysteresis.png)

The neighbour must now beat the serving cell by **more than 3 dB** (the green dashed line is the bar to beat). Handovers fall from **27 to 5**, and the first one comes 1 s later (13.9 s instead of 12.9 s). The sweep shows the count dropping fast up to about 2.5 dB, then flattening. **Even a 6 dB margin still leaves 3 handovers**: the two cells' noise combines (about 2.8 dB spread on their difference), so a single noisy spike can still jump the bar for one sample. A margin alone can't fully stop ping-pong, which is why step 12 adds a timer.

### Step 12 result: hysteresis + time-to-trigger

![Hysteresis plus TTT](figures/step12_hysteresis_ttt.png)

The neighbour must stay more than 3 dB ahead for **5 consecutive samples (0.5 s)**. The streak counter (lower panel) resets to 0 the moment the condition breaks. Seven brief spikes started the timer and were reset; only the sustained advantage from 17.0 s reached 5, giving **exactly 1 handover at 17.4 s and 0 ping-pongs**.

| Rule | Handovers | Ping-pongs | First handover |
|---|---|---|---|
| Naive | 27 | 25 | 12.9 s |
| Hysteresis 3 dB | 5 | 4 | 13.9 s |
| Hysteresis 3 dB + TTT 5 | **1** | **0** | 17.4 s |

**The price is delay.** The sweep shows that TTT = 2 is already enough to remove ping-pong here, but each extra sample of TTT delays the handover, and at TTT ≥ 6 it jumps to 20.7 s. The phone stays on a fading cell longer, which risks a **too-late handover** (checked in step 14).

### Steps 13–14 result: the three rules compared

![Three rules on the same walk](figures/step13_three_rules.png)

The strip under each panel shows the serving cell (navy = A, orange = B): it flickers under the naive rule, flickers less with hysteresis, and switches cleanly once with hysteresis + TTT.

| Rule | Handovers | Ping-pongs | Final handover | Lowest serving RSRP | Serving < −100 dBm before handover | Too-late risk |
|---|---|---|---|---|---|---|
| Naive | 27 | 25 | 18.8 s | −92.8 dBm | 0 samples | no |
| Hysteresis 3 dB | 5 | 4 | 15.8 s | −93.5 dBm | 0 samples | no |
| Hysteresis 3 dB + TTT 5 | **1** | **0** | 17.4 s | −95.7 dBm | 0 samples | **no** |
| *Over-tuned: 6 dB + TTT 15 (illustration)* | 1 | 0 | 23.9 s | **−103.3 dBm** | **7 samples** | **YES** |

The tuned rule (3 dB + 0.5 s) removes ping-pong without ever letting the serving signal fall below −100 dBm. Tuning harder buys nothing here and costs a lot: the over-tuned rule waits until 23.9 s (11 s after cell B became stronger), and the phone spends 7 samples below −100 dBm on a dying cell. That is the **too-late handover** risk, which in a real network can become a radio link failure (a dropped call).

## Summary

On one identical 30-second walk across a cell edge:
- the **naive** rule made **27 handovers** (the **ping-pong effect**)
- a **3 dB hysteresis** margin cut that to **5**, but noise spikes still jumped the margin
- adding a **0.5 s time-to-trigger** gave the ideal **1 handover with 0 ping-pongs**, while keeping the serving signal above −100 dBm

Over-tuning (6 dB, 1.5 s) delays the handover by 11 s and lets the serving signal fall below −100 dBm: a **too-late handover**. Hysteresis and TTT must be tuned to balance ping-pong against late handovers, which is what Mobility Robustness Optimization (MRO) automates in real networks.

Raw numbers: `figures/step6_q_table.csv` (Part A) and `figures/step14_summary.csv` (Part B).

**Trade-off (Part A):** a larger N pushes same-frequency cells further apart, so there is less co-channel interference. But it splits the spectrum among more cells, so each cell has fewer channels and capacity is lower. A smaller N is the reverse.
| 7 | `step7_serving_trace.py` (+ `signals.py`) | Serving-cell RSRP: 300 samples = trend + random walk + noise | done |
| 8 | `step8_neighbour_trace.py` | Neighbour-cell RSRP rising towards the phone; the two curves cross and stay close | done |
| 9–10 | `step9_10_naive_handover.py` (+ `handover.py`) | Naive rule (no margin, no timer): run, mark and count handovers | done |
| 11 | `step11_hysteresis.py` | Hysteresis-only rule (3 dB), plus a 0–6 dB margin sweep | done |
| 12 | `step12_hysteresis_ttt.py` | Hysteresis (3 dB) + time-to-trigger (5 samples), plus a TTT sweep | done |
| 13–14 | `step13_14_compare.py` | Stacked three-rule comparison, count table, too-late-handover check (+ CSV) | done |
| Lab tasks 1–6 | (next) | N = 9 and 12, three neighbours, parameter sweep, high speed, load-balancing bias, sectoring | to do |
