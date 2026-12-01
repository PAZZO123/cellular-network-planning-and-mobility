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

SEED = 7
