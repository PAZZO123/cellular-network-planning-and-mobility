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
| 3. Connection state machine | steps 1–7 of 8 done (state diagram and transition table, random access Idle → Connected, handover and radio link failure, the two policies, the A → B → C scenario, transition logs for both policies, counts over 200 drives) |

## Run it

```powershell
python -m pip install -r requirements.txt
python frequency-reuse-and-handover/step1_check_env.py
```

Each problem is built one step at a time; every step is its own script, so it can be run and explained on its own. Figures go into each folder's `figures/`.

## Requirements

Python 3.9+, NumPy, Matplotlib. These are pure software simulations; no network emulator is needed.
