# 2. Capacity Planning

**Problem:** an operator holds a fixed amount of spectrum and must cover a fixed area. How many users can it serve at once, and how does that change with the reuse factor N, cell size, cell splitting and sectoring?

**Scenario:** covering the City of Kigali (about 730 km²) with a 20 MHz licence, 50 kHz duplex channels, and 1 km macrocells. Every input lives in [`config.py`](config.py); change one number there and every result follows.

**Run everything** (steps 1–7 in order, about 10 s): `python run_all.py`

**Interactive web version (for presenting):** open [`web/index.html`](web/index.html) in any browser, no installation needed. Change the spectrum, channel width, area, cell radius, cluster size N, antennas (omni, 3 × 120°, 6 × 60°) and the S/I target, and every figure updates live: channels, cells, calls, Q, S/I with a pass/fail, Erlangs, a coverage map, capacity vs N, cell splitting, the both-levers table and the trunking (Erlang B) table. With the default inputs it reproduces the Python results exactly (16,017 calls at N = 7; 593,472 with 60° sectors and 0.25 km cells).

| Step | Script | What it does | Status |
|---|---|---|---|
| 1–3 | `step1_3_capacity.py` (+ `config.py`, `capacity.py`) | Inputs; channels per cell for each N; cells needed and total capacity | done |
| 4 | `step4_q_vs_capacity.py` | Q and S/I for each N, beside capacity | done |
| 5 | `step5_cell_splitting.py` | Cell splitting: smaller R, same area | done |
| 6 | `step6_sectoring.py` | Sectoring discussion and numbers (with Erlang B trunking check) | done |
| 7 | `step7_summary.py` | Summary table, comparison charts and CSVs of every plan | done |
| 8 | [`ANALYSIS.md`](ANALYSIS.md) | Written analysis (300–500 words): dense urban vs rural | done |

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

## Step 6 result: sectoring

Replace each cell's single omni antenna with **3 directional antennas (120°)** or **6 (60°)**. One sector only "sees" the co-channel cells in front of it, so the first-tier interferers drop from **6 to 2 or 1**. Q is unchanged, but S/I = Q⁴ / interferers goes up, and a **smaller N passes 18 dB**.

![Sectoring](figures/step6_sectoring.png)

**A. S/I for every N and antenna option** (n = 4; bold = meets 18 dB)

| N | Q | Omni (6 interferers) | 120° (2) | 60° (1) |
|---|---|---|---|---|
| 1 | 1.73 | 1.8 dB | 6.5 dB | 9.5 dB |
| 3 | 3.00 | 11.3 dB | 16.1 dB | **19.1 dB** |
| 4 | 3.46 | 13.8 dB | **18.6 dB** | **21.6 dB** |
| 7 | 4.58 | **18.7 dB** | **23.4 dB** | **26.4 dB** |

**B. Smallest usable N per option, for Kigali with 1 km cells** (281 cells)

| Option | Smallest usable N | Channels per cell (per sector) | Channels in city | vs omni | Traffic carried at 2% blocking | vs omni |
|---|---|---|---|---|---|---|
| Omni | 7 | 57 (57) | 16,017 | 1.00× | 13,155 Erlangs | 1.00× |
| 120° | 4 | 99 (33) | 27,819 | **1.74×** | 20,759 Erlangs | **1.58×** |
| 60° | 3 | 132 (22) | 37,092 | **2.32×** | 25,115 Erlangs | **1.91×** |

**C. The cost: trunking efficiency.** Sectoring splits a cell's channels into separate pools, and a call in one sector cannot borrow a free channel from another. Small pools must keep more channels idle to hold blocking at 2% (Erlang B). At the same N = 7:

| Option | Channel pools per cell | Traffic per cell at 2% | Compared with omni |
|---|---|---|---|
| Omni | 1 × 57 | 46.8 Erlangs | 100% |
| 120° | 3 × 19 | 37.0 Erlangs | 79% |
| 60° | 6 × 9 | 26.1 Erlangs | 56% |

**Reading it:**

* **Sectoring raises capacity only by allowing a smaller N.** On its own it adds no channels; it divides the existing ones. The gain comes from the shorter reuse distance it makes safe: N = 7 → 4 (120°) or 3 (60°).
* **The real gain is smaller than the channel count suggests.** Counting channels, 60° sectors give 2.32×; counting the traffic actually carried at 2% blocking, they give 1.91×. Trunking takes part of the gain back.
* **Other costs:** 3 or 6 antennas and radios per site, and handovers between sectors of the same cell (intra-cell handover, see problem 1).
* **This matches the frequency-reuse project's lab 6**, where N = 4 with 3 sectors reached 18.6 dB.
* Sectoring and splitting are independent, so they can be combined (step 7 summarises both).

## Step 7 result: summary

Every combination of the three levers (4 values of N × 3 antenna options × 3 cell radii = 36 plans) is in [`figures/step7_all_plans.csv`](figures/step7_all_plans.csv). For each cell size and antenna option, the best plan that still meets 18 dB is in [`figures/step7_key_plans.csv`](figures/step7_key_plans.csv):

| Plan | N | S/I | Sites | Simultaneous calls | Gain | Traffic at 2% blocking | Gain | Calls per km² |
|---|---|---|---|---|---|---|---|---|
| **Baseline:** omni, R = 1 km | 7 | 18.7 dB | 281 | 16,017 | 1.00× | 13,155 E | 1.00× | 21.9 |
| Sectoring only: 120°, R = 1 km | 4 | 18.6 dB | 281 | 27,819 | 1.74× | 20,759 E | 1.58× | 38.1 |
| Sectoring only: 60°, R = 1 km | 3 | 19.1 dB | 281 | 37,092 | 2.32× | 25,115 E | 1.91× | 50.8 |
| Splitting only: omni, R = 0.5 km | 7 | 18.7 dB | 1,124 | 64,068 | 4.00× | 52,621 E | 4.00× | 87.8 |
| Splitting only: omni, R = 0.25 km | 7 | 18.7 dB | 4,496 | 256,272 | 16.00× | 210,485 E | 16.00× | 351.1 |
| Both: 120°, R = 0.5 km | 4 | 18.6 dB | 1,124 | 111,276 | 6.95× | 83,038 E | 6.31× | 152.4 |
| Both: 60°, R = 0.5 km | 3 | 19.1 dB | 1,124 | 148,368 | 9.26× | 100,458 E | 7.64× | 203.2 |
| Both: 120°, R = 0.25 km | 4 | 18.6 dB | 4,496 | 445,104 | 27.79× | 332,151 E | 25.25× | 609.7 |
| **Both: 60°, R = 0.25 km** | 3 | 19.1 dB | 4,496 | **593,472** | **37.05×** | 401,832 E | **30.55×** | 813.0 |

![Summary](figures/step7_summary.png)

**What the three charts say:**

* **(a) Capacity vs N.** Smaller N gives more capacity, but with omni cells only N = 7 meets 18 dB.
* **(b) Capacity vs Q.** Capacity falls as Q grows while S/I rises. Each antenna option lifts the S/I line, so it crosses 18 dB at a smaller Q (smaller N).
* **(c) Both levers.** The gains multiply. Splitting sets the number of cells (×4 per halving of R), sectoring sets how many channels each cell may use (×1.7 or ×2.3). Together they reach **37× the baseline** while every plan still meets 18 dB.

**The levers compared:**

| Lever | Capacity gain | Effect on S/I | Main cost |
|---|---|---|---|
| Smaller N alone | up to 7× | **breaks 18 dB** | not usable on its own |
| Sectoring | 1.7× to 2.3× (1.6× to 1.9× in traffic) | raises it | more antennas; trunking loss; intra-cell handovers |
| Cell splitting | 4× per halving of R | unchanged | many more sites, backhaul, handovers |
| Both | multiplies | meets 18 dB | both costs |

## Step 8: written analysis

The 486-word analysis of dense urban vs rural planning, and why splitting and sectoring are preferred once N is at its interference limit, is in **[ANALYSIS.md](ANALYSIS.md)**.
