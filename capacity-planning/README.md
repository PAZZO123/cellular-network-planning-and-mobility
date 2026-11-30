# 2. Capacity Planning

**Problem:** an operator holds a fixed amount of spectrum and must cover a fixed area. How many users can it serve at once, and how does that change with the reuse factor N, cell size, cell splitting and sectoring?

**Scenario:** covering the City of Kigali (about 730 km²) with a 20 MHz licence, 50 kHz duplex channels, and 1 km macrocells. Every input lives in [`config.py`](config.py); change one number there and every result follows.

| Step | Script | What it does | Status |
|---|---|---|---|
| 1–3 | `step1_3_capacity.py` (+ `config.py`, `capacity.py`) | Inputs; channels per cell for each N; cells needed and total capacity | done |
| 4 | `step4_q_vs_capacity.py` | Q and S/I for each N, beside capacity | done |
| 5 | `step5_cell_splitting.py` | Cell splitting: smaller R, same area | done |
| 6 | (next) | Sectoring discussion and numbers | to do |
| 7 | (next) | Summary table and comparison charts | to do |
| 8 | (next) | Written analysis (300–500 words): dense urban vs rural | to do |

## Steps 1–3 result

**Formulas**

| Quantity | Formula | Value |
|---|---|---|
| Total channels | spectrum ÷ channel bandwidth | 20 MHz ÷ 50 kHz = **400** |
| Channels per cell | ⌊400 ÷ N⌋ (whole channels) | depends on N |
| Area of one cell | (3√3/2)·R² | **2.598 km²** for R = 1 km |
| Cells needed | ⌈730 ÷ 2.598⌉ (rounded up so the whole city is covered) | **281** |
| System capacity | cells × channels per cell | depends on N |

**Results**

| N | Channels per cell | Cells | Clusters | System capacity (simultaneous calls) | per km² |
|---|---|---|---|---|---|
| 1 | 400 | 281 | 281.0 | **112,400** | 154.0 |
| 3 | 133 | 281 | 93.7 | 37,373 | 51.2 |
| 4 | 100 | 281 | 70.2 | 28,100 | 38.5 |
| 7 | 57 | 281 | 40.1 | 16,017 | 21.9 |

The number of cells doesn't depend on N; only the way the 400 channels are shared among them does. A smaller N means each cell gets more channels, so capacity rises: N = 1 offers 7× the capacity of N = 7. But it also puts same-frequency cells right next to each other (step 4 adds the interference side).

## Step 4 result: capacity vs interference

Q = D/R = √(3N) says how far apart same-frequency cells are, measured in cell radii. To judge whether a Q is good enough, we turn it into the signal-to-interference ratio at the cell edge from the 6 nearest co-channel cells: **S/I = Q⁴ / 6** (path-loss exponent n = 4, as in a built-up city). The target is **18 dB**, the classic textbook figure.

![Capacity vs Q](figures/step4_capacity_vs_q.png)

| N | Capacity (calls) | vs N = 7 | Q = √(3N) | D (km) | S/I | Meets 18 dB? |
|---|---|---|---|---|---|---|
| 1 | 112,400 | 7.02× | 1.73 | 1.73 | 1.8 dB | no |
| 3 | 37,373 | 2.33× | 3.00 | 3.00 | 11.3 dB | no |
| 4 | 28,100 | 1.75× | 3.46 | 3.46 | 13.8 dB | no |
| 7 | **16,017** | 1.00× | 4.58 | 4.58 | **18.7 dB** | **yes** |

**Reading it:** capacity and S/I move in opposite directions. Every step down in N buys capacity but brings co-channel cells closer, and S/I collapses (N = 1 is only 1.8 dB, so a call would be mostly interference). With omni cells, **only N = 7 is usable**, so Kigali's real capacity with 1 km cells is **16,017 simultaneous calls**, not 112,400.

The rest of the project is about getting capacity back without breaking the 18 dB limit: **cell splitting** (step 5: more, smaller cells, same N) and **sectoring** (step 6: fewer interferers, which lets a smaller N pass).

## Step 5 result: cell splitting

Keep **N = 7** (the only reuse factor that met 18 dB) and make the cells smaller. Each cell still gets 57 channels, but the same 730 km² now holds more cells.

![Cell splitting](figures/step5_cell_splitting.png)

**A. Split the whole city**

| R (km) | Cell area | Cells (sites) | Capacity (calls) | Gain | Calls per km² | D (km) | S/I | Tx power vs 1 km cell |
|---|---|---|---|---|---|---|---|---|
| 1 | 2.598 km² | 281 | 16,017 | 1× | 21.9 | 4.58 | 18.7 dB | 0 dB |
| 0.5 | 0.650 km² | 1,124 | 64,068 | **4×** | 87.8 | 2.29 | 18.7 dB | −12 dB |
| 0.25 | 0.162 km² | 4,496 | 256,272 | **16×** | 351.1 | 1.15 | 18.7 dB | −24 dB |

**B. Split only the dense core** (Nyarugenge, about 134 km², to 0.5 km cells; the other 596 km² keep 1 km cells)

| Area | Cells | Calls | Calls per km² |
|---|---|---|---|
| Core, R = 0.5 km | 207 | 11,799 | 88 |
| Rest, R = 1 km | 230 | 13,110 | 22 |
| **Whole city** | **437** | **24,909 (1.56×)** | |

**Reading it:**

* **Halving R gives about 4× the capacity**, because cell area goes with R², so four times as many cells fit. Capacity ∝ 1/R².
* **Interference does not get worse.** The reuse distance D shrinks with R, so Q = D/R = √21 = 4.58 and S/I stays at 18.7 dB. Splitting is the one lever that adds capacity without touching the 18 dB limit.
* **Each smaller cell transmits less**: P_new = P_old·(R_new/R_old)⁴, so −12 dB per halving. Otherwise the small cells would reach into their co-channel neighbours.
* **The cost is sites.** Going from 281 to 4,496 base stations is a 16× bill for masts, power and backhaul, plus many more handovers for moving users (problem 1). That is why operators split **only where the traffic is**: splitting just the city centre adds 156 sites instead of 843 and puts 4× the capacity exactly where it is needed.
