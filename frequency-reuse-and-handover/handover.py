"""
Handover decision rules, applied sample by sample to two RSRP traces (cell A, cell B).

The phone always has one SERVING cell; the other is the NEIGHBOUR. At each sample the
rule looks at the two current measurements and decides whether to hand over. After a
handover the roles swap: the old serving cell becomes the neighbour.

Step 9 implements the naive rule. Steps 11 and 12 add a hysteresis margin and a
time-to-trigger, and this same function covers all three:

    naive               hysteresis = 0 dB, ttt = 1 sample
    hysteresis only     hysteresis = H dB, ttt = 1 sample
    hysteresis + TTT    hysteresis = H dB, ttt = T samples
"""
import numpy as np

CELL_NAMES = ("A", "B")


def run_rule(rsrp_a, rsrp_b, hysteresis_db=0.0, ttt_samples=1, start_cell=0, streak_log=None):
    """Walk through the traces and return (serving_cell_per_sample, handover_samples).

    A handover fires when the neighbour exceeds the serving cell by MORE than
    `hysteresis_db` for `ttt_samples` consecutive samples. The streak resets the
    moment the condition breaks. Pass a list as `streak_log` to record the streak
    counter at every sample (used to plot the TTT timer in step 12)."""
    traces = (np.asarray(rsrp_a), np.asarray(rsrp_b))
    serving, streak = start_cell, 0
    serving_log, handovers = [], []
    for t in range(len(traces[0])):
        neighbour = 1 - serving
        if traces[neighbour][t] > traces[serving][t] + hysteresis_db:   # entering condition
            streak += 1
            if streak >= ttt_samples:                                    # held long enough
                if streak_log is not None:
                    streak_log.append(streak)                            # show the timer reaching TTT
                serving, streak = neighbour, 0
                handovers.append(t)
                serving_log.append(serving)
                continue
        else:
            streak = 0                                                   # condition broke: start over
        if streak_log is not None:
            streak_log.append(streak)
        serving_log.append(serving)
    return np.array(serving_log), handovers


def naive_rule(rsrp_a, rsrp_b, start_cell=0):
    """Step 9: hand over whenever the neighbour's current value newly exceeds the serving
    cell's, with no margin and no timer."""
    return run_rule(rsrp_a, rsrp_b, hysteresis_db=0.0, ttt_samples=1, start_cell=start_cell)


def ping_pongs(handovers, serving_log, window_samples=10):
    """Handovers that return to the cell just left within `window_samples`
    (default 10 samples = 1 s): the ping-pong events operators count."""
    count = 0
    for k in range(1, len(handovers)):
        back_to = serving_log[handovers[k]]
        left = serving_log[handovers[k - 1] - 1] if handovers[k - 1] > 0 else None
        if back_to == left and handovers[k] - handovers[k - 1] <= window_samples:
            count += 1
    return count
