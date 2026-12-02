"""
Every setting the connection simulator uses, in ONE place. Values follow LTE where a
simple figure exists; each is documented so it can be checked or changed.
"""

# --- Random access (RACH), step 2 -----------------------------------------------------
PREAMBLES_PER_CELL = 64          # LTE cells offer 64 random-access preambles
PREAMBLE_MAX_ATTEMPTS = 10       # give up after this many attempts (LTE preambleTransMax = 10)
POWER_RAMP_DB = 2.0              # each retry transmits 2 dB louder (power ramping step)
INITIAL_PREAMBLE_POWER_DBM = -104.0  # target received power of the first preamble
FIRST_MISS_PROB = 0.30           # chance the base station misses the FIRST preamble (weak, fading);
                                 # each 2 dB ramp makes a miss less likely (see machine.detect_prob)
RAR_DELAY_MS = 3.0               # Msg2 arrives about 3 ms after the preamble
RAR_WINDOW_MS = 10.0             # if no Msg2 within 10 ms, the preamble was missed
MSG3_DELAY_MS = 6.0              # Msg3 is sent 6 ms after Msg2 (uplink grant timing)
MSG4_DELAY_MS = 5.0              # Msg4 (contention resolution) about 5 ms after Msg3
BACKOFF_MAX_MS = 20.0            # after a lost contention, wait a random 0-20 ms
DEVICE_DISTANCE_KM = 1.0         # distance to the base station, sets the timing advance
TA_STEP_US = 0.52                # one LTE timing-advance step = 16 Ts = 0.52 microseconds

# Contending phones: other phones starting random access in the same RACH slot.
LIGHT_LOAD_PHONES = 5
HEAVY_LOAD_PHONES = 40

# --- Connected mode, handover and radio link failure (step 3) ---------------------------
SAMPLE_MS = 100                  # the phone measures every cell every 100 ms (as in problem 1)
HANDOVER_TIME_MS = 300           # from the decision to the phone being on the target cell:
                                 # measurement report, preparation, command, access to target
RLF_THRESHOLD_DBM = -110.0       # below this the serving link cannot be decoded reliably
RLF_TIMER_MS = 400               # radio link failure if the serving cell stays below the
                                 # threshold this long (plays the role of LTE timer T310)
REESTABLISH_DELAY_MS = 200       # after an RLF: time to pick a cell before random access starts

# --- Handover policies (step 4) ---------------------------------------------------------
# Hysteresis + time-to-trigger values chosen in problem 1 (frequency-reuse-and-handover, step 12).
HYSTERESIS_DB = 3.0
TTT_SAMPLES = 5                  # 5 x 100 ms = 500 ms

# --- Scripted three-cell scenario (step 5) ----------------------------------------------
# A straight road passes three base stations; the phone is in a car.
CELL_NAMES = ["A", "B", "C"]
CELL_X_KM = [0.0, 1.5, 3.0]      # base stations along the road, 1.5 km apart
CELL_Y_KM = 0.1                  # each mast stands 100 m from the road
ROUTE_KM = (0.0, 3.0)            # from next to A to next to C
SPEED_M_S = 10.0                 # 36 km/h city driving -> 300 s, 3,000 samples
RSRP_AT_100M_DBM = -70.0         # received power 100 m from a mast
PATH_LOSS_EXP = 3.5              # urban path-loss exponent for this route
SHADOW_SIGMA_DB = 4.0            # slow shadowing (buildings), log-normal, per cell
SHADOW_DECORR_M = 50.0           # shadowing changes over about 50 m (Gudmundson model)
FADING_SIGMA_DB = 2.0            # fast fading / measurement noise at every sample
CORNER_KM = 2.12                 # the road turns behind a building here...
CORNER_LOSS_DB = 18.0            # ...which blocks cell B from then on (a sudden drop)
SCENARIO_SEED = 11

# --- Counting (step 7) -------------------------------------------------------------------
# Ping-pong: a handover back to the cell just left, after staying less than this long on the
# cell in between (the "time of stay" test used in mobility robustness optimisation).
PING_PONG_WINDOW_S = 2.0
MONTE_CARLO_DRIVES = 200          # repeat the journey with new shadowing and fading each time

SEED = 7
