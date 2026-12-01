"""
Handover policies. Every policy has the SAME shape, so the simulator can swap them:

    policy.reset()                         forget any running timer (called after a handover)
    policy.decide(serving, readings) -> target cell index, or None to stay

`serving` is the index of the serving cell; `readings` is this sample's RSRP (dBm) of every
cell. A policy may keep memory between calls (for example a time-to-trigger counter).

Step 3 uses one generic rule, MarginTTT: hand over to the strongest neighbour once it beats
the serving cell by more than `margin_db` for `ttt_samples` consecutive samples.
(Step 4 builds the two named policies of the practical session from it.)
"""


class MarginTTT:
    def __init__(self, margin_db, ttt_samples, name=None):
        self.margin_db = margin_db
        self.ttt_samples = ttt_samples
        self.name = name or f"margin {margin_db:g} dB, TTT {ttt_samples} samples"
        self.reset()

    def reset(self):
        self.candidate, self.streak = None, 0

    def decide(self, serving, readings):
        best = max((c for c in range(len(readings)) if c != serving), key=lambda c: readings[c])
        if readings[best] > readings[serving] + self.margin_db:
            self.streak = self.streak + 1 if best == self.candidate else 1
            self.candidate = best
            if self.streak >= self.ttt_samples:
                self.reset()
                return best
        else:
            self.reset()
        return None


# --- Step 4: the two policies of the practical session (problem 1, steps 9 and 12) ---------
# Same class, same input/output shape; only the two numbers differ, so they are
# interchangeable in the simulator.

def naive():
    """Hand over the moment any neighbour is stronger than the serving cell (no margin, no timer)."""
    return MarginTTT(0.0, 1, name="naive")


def hysteresis_ttt(hysteresis_db=None, ttt_samples=None):
    """Hand over only when a neighbour beats the serving cell by more than the hysteresis margin
    for the whole time-to-trigger. Defaults: the values chosen in problem 1 (3 dB, 5 samples = 500 ms)."""
    import config as cfg
    h = cfg.HYSTERESIS_DB if hysteresis_db is None else hysteresis_db
    t = cfg.TTT_SAMPLES if ttt_samples is None else ttt_samples
    return MarginTTT(h, t, name=f"hysteresis {h:g} dB + TTT {t * cfg.SAMPLE_MS} ms")


POLICIES = {"naive": naive, "hysteresis + TTT": hysteresis_ttt}
