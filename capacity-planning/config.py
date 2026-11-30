"""
Step 1: every input the capacity planner uses, defined and documented in ONE place.
Change a number here and every step's results follow.

Scenario: an operator planning coverage for the City of Kigali.
"""

# --- Spectrum -------------------------------------------------------------------------
# The operator's licence: 20 MHz of paired spectrum (10 MHz uplink + 10 MHz downlink).
TOTAL_SPECTRUM_MHZ = 20.0

# One voice channel needs 25 kHz in each direction, so a duplex (two-way) channel uses
# 2 x 25 kHz = 50 kHz of the licence. (The classic FDMA figure used in Rappaport's examples.)
CHANNEL_BANDWIDTH_KHZ = 50.0

# --- Reuse factors to compare ---------------------------------------------------------
# Only N = i^2 + ij + j^2 tile a hexagonal grid (shown in frequency-reuse-and-handover).
CANDIDATE_N = [1, 3, 4, 7]

# --- Coverage area --------------------------------------------------------------------
# City of Kigali: about 730 km^2 (Nyarugenge + Gasabo + Kicukiro districts).
COVERAGE_AREA_KM2 = 730.0

# --- Cells ----------------------------------------------------------------------------
# Cell radius R = centre-to-corner distance of the hexagon. 1 km is a typical urban macrocell.
CELL_RADIUS_KM = 1.0

# --- Interference (used to read the trade-off) --------------------------------------
# Path-loss exponent n: signal power falls as distance^-n. About 4 in a built-up city.
PATH_LOSS_EXPONENT = 4
# Minimum acceptable signal-to-interference ratio at the cell edge. 18 dB is the classic
# analogue (AMPS) target; digital systems tolerate less, but we keep the textbook figure.
MIN_SIR_DB = 18.0

# --- Cell splitting (step 5) ----------------------------------------------------------
# Reuse factor kept fixed while splitting: the smallest N that meets MIN_SIR_DB (step 4).
SPLIT_N = 7
# Cell radii to compare: each split halves R (one big cell -> about four smaller ones).
SPLIT_RADII_KM = [1.0, 0.5, 0.25]
# Real operators split only where traffic is dense. Dense core: Nyarugenge district
# (Kigali's city centre), about 134 km^2; the rest of the city keeps 1 km cells.
DENSE_CORE_KM2 = 134.0
CORE_RADIUS_KM = 0.5

# --- Assumptions (stated so the results can be checked) -------------------------------
# * Channels are divided equally among the N cells of a cluster; a channel cannot be split,
#   so each cell gets floor(total / N) channels (left-over channels are reported, not used).
# * The number of cells is the area divided by one hexagon's area, ROUNDED UP: the whole area
#   must be covered, so a partly needed cell is still a cell.
# * "Capacity" means channels that can be in use at the same moment across the area
#   (simultaneous calls), ignoring blocking/trunking, which is a separate (Erlang) calculation.
