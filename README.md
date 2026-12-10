# Cellular Network Planning and Mobility

**CE80762 Mobile Communications · Group 2**

> **🎮 Live Interactive Demos**
>
> * [🚀 **3.1 Frequency Reuse & Handover** (Streamlit)](https://cellular-reuse.streamlit.app)
> * [🚀 **3.2 Capacity Planning (Kigali)** (Streamlit)](https://cellular-capacity.streamlit.app)
> * [🚀 **3.3 Connection State Machine** (Streamlit)](https://cellular-state.streamlit.app)
>
> *Offline HTML copies are available in each project's `web/` folder.*

---

How does a mobile network serve thousands of users with a limited slice of radio spectrum, and keep each phone connected while it moves? This repository answers that question with three Python simulations. Each one tackles one part of the problem:

| # | Folder | The problem it solves | Key ideas |
|---|---|---|---|
| 1 | [`frequency-reuse-and-handover/`](frequency-reuse-and-handover/) | **Reuse the same frequencies across many cells**, then **hand a moving phone from cell to cell** without bouncing back and forth | hexagonal clusters, co-channel reuse ratio Q = √(3N), ping-pong effect, hysteresis, time-to-trigger |
| 2 | [`capacity-planning/`](capacity-planning/) | **How many users can a fixed spectrum allocation serve?** How do cell splitting and sectoring raise that number? | channels per cell, system capacity vs reuse factor, coverage vs capacity, dense urban vs rural |
| 3 | [`connection-state-machine/`](connection-state-machine/) | **Model a phone's connection life cycle**: getting on the network, staying connected while moving, and failing when a handover comes too late | finite-state machine, 4-step random access (RACH), handover policy, radio link failure |

Together they cover the core of cellular network design: **share the spectrum (1, 2), then keep users connected as they move (1, 3).**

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

## Run it locally

### 1. The interactive Streamlit demos
```bash
python -m pip install -r requirements.txt
pip install streamlit

streamlit run demo_reuse.py      # port 8501
streamlit run demo_capacity.py   # port 8502
streamlit run demo_state.py      # port 8503
2. The original step-by-step Python scripts
bash
python -m pip install -r requirements.txt
python frequency-reuse-and-handover/run_all.py
python capacity-planning/run_all.py
python connection-state-machine/run_all.py
All generated figures and CSVs go into each folder's figures/.

3. The offline HTML demos
Open the web/index.html file inside each project folder in any browser:

frequency-reuse-and-handover/web/index.html

capacity-planning/web/index.html

connection-state-machine/web/index.html

Requirements
Python 3.9+, NumPy, Matplotlib, Streamlit. These are pure software simulations; no network emulator is needed.
