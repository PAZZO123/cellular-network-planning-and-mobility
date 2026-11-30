# 2. Capacity Planning

**Problem:** an operator holds a fixed amount of spectrum and must cover a fixed area. How many users can it serve at once, and how does that change with the reuse factor N, cell size, cell splitting and sectoring?

**Scenario:** covering the City of Kigali (about 730 km²) with a 20 MHz licence, 50 kHz duplex channels, and 1 km macrocells. Every input lives in [`config.py`](config.py); change one number there and every result follows.

| Step | Script | What it does | Status |
|---|---|---|---|
| 1–3 | `step1_3_capacity.py` (+ `config.py`, `capacity.py`) | Inputs; channels per cell for each N; cells needed and total capacity | done |
| 4 | (next) | Q for each N, beside capacity | to do |
| 5 | (next) | Cell splitting: smaller R, same area | to do |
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
