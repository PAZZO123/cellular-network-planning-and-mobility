# Cellular Network Planning and Mobility

How does a mobile network serve thousands of users with a limited slice of radio spectrum, and keep each phone connected while it moves? This repository answers that question with three Python simulations. Each one tackles one part of the problem:

| # | Folder | The problem it solves | Key ideas |
|---|---|---|---|
| 1 | [`frequency-reuse-and-handover/`](frequency-reuse-and-handover/) | **Reuse the same frequencies across many cells**, then **hand a moving phone from cell to cell** without bouncing back and forth | hexagonal clusters, co-channel reuse ratio Q = √(3N), ping-pong effect, hysteresis, time-to-trigger |
| 2 | [`capacity-planning/`](capacity-planning/) | **How many users can a fixed spectrum allocation serve?** How do cell splitting and sectoring raise that number? | channels per cell, system capacity vs reuse factor, coverage vs capacity, dense urban vs rural |
| 3 | [`connection-state-machine/`](connection-state-machine/) | **Model a phone's connection life cycle**: getting on the network, staying connected while moving, and failing when a handover comes too late | finite-state machine, 4-step random access (RACH), handover policy, radio link failure |

Together they cover the core of cellular network design: **share the spectrum (1, 2), then keep users connected as they move (1, 3).**

CE80762 Mobile Communications · Group 2

## Team

| Name | Registration no. |
|---|---|
| MBABAZI Patrick Straton | 223019253 |
| HABAYIMANA Vincent | 223007703 |
| Silas HAKUZWIMANA | 223001019 |
| UMUHIRE Ange Sandrine | 223007061 |
| Magnifique NIRAGIRE | 223006785 |
| Aline NIYONIZERA | 223009117 |
| Ami Paradis ISHIMWE | 223014851 |
| Philippe MUGISHA | 223003227 |

## Progress

| Problem | Status |
|---|---|
| 1. Frequency reuse and handover | **complete**: procedure steps 1–14, lab tasks 1–6, interpretation paragraph |
| 2. Capacity planning | **complete**: steps 1–8 (capacity for Kigali, Q and S/I trade-off, cell splitting, sectoring with Erlang B, summary, written analysis) |
| 3. Connection state machine | **complete**: steps 1–8 (state machine with 4-step RACH, handover and radio link failure, naive vs hysteresis + TTT, A → B → C scenario, transition logs, counts over 200 drives, report) |

## Run it

```powershell
python -m pip install -r requirements.txt
```

Then **one command per project** runs all its steps in order (each folder has its own `run_all.py`):

```powershell
python frequency-reuse-and-handover/run_all.py     # 12 steps + 6 labs, about 45 s
python capacity-planning/run_all.py                # 5 scripts (steps 1-7), about 10 s
python connection-state-machine/run_all.py         # 7 steps, about 1 min
```

`run_all.py` works from any folder, prints a header before each script, and stops at the first failure. In problem 1, `--steps` or `--labs` runs only that part. Every step is also its own script, so it can be run and explained on its own (`python step3_handover.py` inside the folder). Figures go into each folder's `figures/`.

**Interactive web pages (for presenting):** open in any browser, nothing to install.

* Problem 1: [`frequency-reuse-and-handover/web/index.html`](frequency-reuse-and-handover/web/index.html)
* Problem 2: [`capacity-planning/web/index.html`](capacity-planning/web/index.html)
* Problem 3: [`connection-state-machine/web/index.html`](connection-state-machine/web/index.html)

## Requirements

Python 3.9+, NumPy, Matplotlib. These are pure software simulations; no network emulator is needed.
