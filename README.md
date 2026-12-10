# Cellular Network Planning and Mobility

**CE80762 Mobile Communications · Group 2**

How does a mobile network serve thousands of users with a limited slice of radio spectrum, and keep each phone connected while it moves? This repository answers that question with three Python simulations, each tackling one part of the problem.

## 🎮 Live demos

| Project | Streamlit (online) | Offline HTML (no install) |
|---|---|---|
| 3.1 Frequency Reuse & Handover | [cellular-reuse.streamlit.app](https://cellular-reuse.streamlit.app) | [`web/index.html`](frequency-reuse-and-handover/web/index.html) |
| 3.2 Capacity Planning (Kigali) | [cellular-capacity.streamlit.app](https://cellular-capacity.streamlit.app) | [`web/index.html`](capacity-planning/web/index.html) |
| 3.3 Connection State Machine | [cellular-state.streamlit.app](https://cellular-state.streamlit.app) | [`web/index.html`](connection-state-machine/web/index.html) |

The offline pages run entirely in the browser and reproduce the Python results exactly.

## The three projects

| # | Folder | The problem it solves | Key ideas |
|---|---|---|---|
| 1 | [`frequency-reuse-and-handover/`](frequency-reuse-and-handover/) | **Reuse the same frequencies across many cells**, then **hand a moving phone from cell to cell** without bouncing back and forth | hexagonal clusters, co-channel reuse ratio Q = √(3N), ping-pong effect, hysteresis, time-to-trigger |
| 2 | [`capacity-planning/`](capacity-planning/) | **How many users can a fixed spectrum allocation serve?** How do cell splitting and sectoring raise that number? | channels per cell, system capacity vs reuse factor, coverage vs capacity, Erlang B trunking |
| 3 | [`connection-state-machine/`](connection-state-machine/) | **Model a phone's connection life cycle**: getting on the network, staying connected while moving, and failing when a handover comes too late | finite-state machine, 4-step random access (RACH), handover policy, radio link failure |

Together they cover the core of cellular network design: **share the spectrum (1, 2), then keep users connected as they move (1, 3).** Each folder has its own README with step-by-step results and figures.

## Key results

- **Handover rules (project 1).** On the same noisy walk, a naive rule makes **27** handovers (25 ping-pongs); 3 dB hysteresis cuts that to **5**; adding a 0.5 s time-to-trigger leaves **1** clean handover. Over-tuning (6 dB + 1.5 s) also gives 1 handover, but too late: the signal drops below the usable minimum first.
- **Capacity (project 2).** Covering Kigali (~730 km²) with 20 MHz and 1 km cells supports **16,017** simultaneous calls at N = 7. Shrinking cells to 0.25 km and using 60° sectors raises that to **593,472**.
- **State machine (project 3).** Over 200 random drives, the naive policy averages **54** handovers per drive (87 % ping-pong); hysteresis 3 dB + 500 ms TTT brings that down to **2.3** (2 % ping-pong), at the cost of more radio link failures from late handovers. See [REPORT.md](connection-state-machine/REPORT.md).

## Run it locally

Requires **Python 3.11+** (developed on 3.12). No network emulator is needed; everything is pure software simulation.

```bash
git clone https://github.com/PAZZO123/cellular-network-planning-and-mobility.git
cd cellular-network-planning-and-mobility

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
```

### Option 1: the original web pages, served by Streamlit (recommended for presenting)

```bash
streamlit run web_app.py
```

| Address | Page |
|---|---|
| http://localhost:8501 | the three projects |
| http://localhost:8501/reuse | 3.1 Frequency reuse and handover |
| http://localhost:8501/capacity | 3.2 Capacity planning |
| http://localhost:8501/state | 3.3 Connection state machine |

`web_app.py` shows each project's own `web/index.html` unchanged and full-window (Streamlit's header and menu are hidden), so the pages look and behave exactly like the offline HTML and reproduce the same numbers as the Python scripts.

> **Windows:** if `pip install` fails with *"Windows Long Path support"*, the repository path is too long for Streamlit's files. Create the virtual environment at a short path instead, e.g. `python -m venv C:\venvs\mc-demo` and `C:\venvs\mc-demo\Scripts\activate`, then install and run as above.

### Option 2: interactive Streamlit demos

```bash
streamlit run demo_reuse.py                          # http://localhost:8501
streamlit run demo_capacity.py --server.port 8502    # http://localhost:8502
streamlit run demo_state.py    --server.port 8503    # http://localhost:8503
```

Run each in its own terminal. The demos import the same modules as the scripts below, so the numbers match.

### Option 3: the step-by-step Python scripts

```bash
python frequency-reuse-and-handover/run_all.py   # ~45 s; add --steps or --labs to run one part
python capacity-planning/run_all.py              # ~10 s
python connection-state-machine/run_all.py       # ~1 min
```

Figures and CSV tables are written to each project's `figures/` folder (and transition logs to `connection-state-machine/logs/`). To change the inputs, edit the project's `config.py`.

### Option 4: offline HTML demos

Open `web/index.html` inside any project folder in a browser. Nothing to install.

## Repository layout

```
.
├── web_app.py                                         # Streamlit: the three web/ pages, unchanged
├── demo_reuse.py / demo_capacity.py / demo_state.py   # Streamlit apps
├── requirements.txt
├── frequency-reuse-and-handover/   # project 1: step scripts, labs, figures/, web/
├── capacity-planning/              # project 2: step scripts, ANALYSIS.md, figures/, web/
└── connection-state-machine/       # project 3: step scripts, REPORT.md, logs/, figures/, web/
```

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
