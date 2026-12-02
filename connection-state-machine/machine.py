"""
The simulator: a Device that moves between the states of fsm.py and logs every move.

Step 2 adds random access: Idle -> Msg1 -> Msg2 -> Msg3 -> Msg4 -> Connected, with the two
ways it can go wrong (preamble missed, contention lost) and the retry rules.
"""
import config as cfg
from fsm import State, check

LIGHT_SPEED_KM_PER_US = 0.299792458


class Device:
    def __init__(self, name="UE-1"):
        self.name = name
        self.state = State.IDLE
        self.serving = None
        self.log = []                      # one dict per transition

    def go(self, t_ms, to, trigger, cell=None):
        """Move to `to`, refusing any move that is not in the transition table."""
        tid = check(self.state, to)
        self.log.append({"t_ms": round(t_ms, 1), "id": tid, "from": self.state.value, "to": to.value,
                         "cell": cell if cell is not None else (self.serving or ""), "trigger": trigger})
        self.state = to


def detect_prob(attempt):
    """Chance the base station hears preamble number `attempt`. Every retry is POWER_RAMP_DB
    louder, so the miss probability falls by that factor each time (power ramping)."""
    miss = cfg.FIRST_MISS_PROB * 10 ** (-(attempt - 1) * cfg.POWER_RAMP_DB / 10)
    return 1 - miss


def collision_prob(other_phones):
    """Chance at least one of the other phones picked the SAME preamble out of 64."""
    return 1 - (1 - 1 / cfg.PREAMBLES_PER_CELL) ** other_phones


def timing_advance(distance_km):
    """Round-trip delay to the base station, as LTE timing-advance steps (and microseconds)."""
    us = 2 * distance_km / LIGHT_SPEED_KM_PER_US
    return round(us / cfg.TA_STEP_US), us


def random_access(dev, cell, t_ms, rng, other_phones=cfg.LIGHT_LOAD_PHONES, script=None):
    """Run the 4-step RACH from Idle. Returns a dict: success, t_ms when finished, attempts,
    misses, collisions.

    `script` (optional) forces the random outcomes in order, for a reproducible demo:
    "miss" (no Msg2), "hit" (Msg2 received), "lose" (contention lost), "win" (contention won)."""
    script = list(script) if script else None

    def outcome(kind):
        if script:
            return script.pop(0)
        if kind == "rar":
            return "hit" if rng.random() < detect_prob(attempt) else "miss"
        return "lose" if rng.random() < collision_prob(other_phones) else "win"

    attempt, misses, collisions = 1, 0, 0
    power = cfg.INITIAL_PREAMBLE_POWER_DBM
    dev.go(t_ms, State.RA_PREAMBLE, f"connection needed: preamble 1 sent at {power:.0f} dBm", cell)
    while True:
        if outcome("rar") == "miss":
            t_ms += cfg.RAR_WINDOW_MS
            misses += 1
            attempt += 1
            if attempt > cfg.PREAMBLE_MAX_ATTEMPTS:
                dev.go(t_ms, State.IDLE, f"no response after {cfg.PREAMBLE_MAX_ATTEMPTS} preambles: random-access failure", cell)
                return dict(success=False, t_ms=t_ms, attempts=attempt - 1, misses=misses, collisions=collisions)
            power += cfg.POWER_RAMP_DB
            dev.go(t_ms, State.RA_PREAMBLE, f"no Msg2 within {cfg.RAR_WINDOW_MS:g} ms: preamble {attempt} at {power:.0f} dBm", cell)
            continue
        t_ms += cfg.RAR_DELAY_MS
        ta, us = timing_advance(cfg.DEVICE_DISTANCE_KM)
        dev.go(t_ms, State.RA_RESPONSE, f"Msg2 received: timing advance {ta} steps ({us:.2f} us round trip), uplink grant", cell)
        t_ms += cfg.MSG3_DELAY_MS
        dev.go(t_ms, State.RA_CONN_REQUEST, f"Msg3 sent: connection request with identity {dev.name}", cell)
        t_ms += cfg.MSG4_DELAY_MS
        dev.go(t_ms, State.RA_CONTENTION, "Msg4 received: contention resolution", cell)
        if outcome("contention") == "lose":
            collisions += 1
            attempt += 1
            backoff = rng.uniform(0, cfg.BACKOFF_MAX_MS)
            t_ms += backoff
            dev.go(t_ms, State.RA_PREAMBLE, f"another phone's identity echoed (collision): backoff {backoff:.0f} ms, "
                                            f"preamble {attempt}", cell)
            if attempt > cfg.PREAMBLE_MAX_ATTEMPTS:
                dev.go(t_ms, State.IDLE, "attempt limit reached: random-access failure", cell)
                return dict(success=False, t_ms=t_ms, attempts=attempt - 1, misses=misses, collisions=collisions)
            continue
        dev.serving = cell
        dev.go(t_ms, State.CONNECTED, f"own identity {dev.name} echoed: contention won, connected to cell {cell}", cell)
        return dict(success=True, t_ms=t_ms, attempts=attempt, misses=misses, collisions=collisions)


def simulate(traces, names, policy, rng, start_cell=0, other_phones=cfg.LIGHT_LOAD_PHONES, dev=None):
    """Step 3: drive a Device through a whole journey, one measurement sample at a time.

    traces : list of RSRP arrays (one per cell, dBm), all the same length
    names  : cell names, e.g. ["A", "B", "C"]
    policy : any object with reset() and decide(serving, readings) (see policies.py)

    Each sample (every SAMPLE_MS), depending on the state:
      IDLE        once the reselection delay has passed, random access to the strongest cell
      CONNECTED   radio-link check first (T11), then ask the policy (T9)
      HANDOVER    radio-link check on the SOURCE cell (T12, too late); else finish after
                  HANDOVER_TIME_MS on the target (T10)
    Returns (device, per-sample record): serving cell index per sample (None = no service)
    and the state name per sample."""
    dev = dev or Device()
    n = len(traces[0])
    ms = cfg.SAMPLE_MS
    rlf_samples = cfg.RLF_TIMER_MS // ms
    ho_samples = cfg.HANDOVER_TIME_MS // ms
    serving_log, state_log = [], []
    low = 0                     # consecutive samples with the serving cell below the RLF threshold
    target = ho_end = None
    busy_until = 0              # sample index until which random access is still running
    idle_since = None

    # initial attach
    ra = random_access(dev, names[start_cell], 0.0, rng, other_phones)
    serving = start_cell
    busy_until = int(-(-ra["t_ms"] // ms))
    policy.reset()

    for t in range(n):
        t_ms = t * ms
        r = [tr[t] for tr in traces]
        if dev.state == State.IDLE:
            if t_ms >= idle_since + cfg.REESTABLISH_DELAY_MS:
                best = max(range(len(r)), key=lambda c: r[c])
                ra = random_access(dev, names[best], t_ms, rng, other_phones)
                if ra["success"]:
                    serving, low = best, 0
                    busy_until = int(-(-ra["t_ms"] // ms))
                    policy.reset()
                else:
                    idle_since = ra["t_ms"]
        elif t < busy_until:
            pass                                    # random access still finishing
        elif dev.state == State.CONNECTED:
            low = low + 1 if r[serving] < cfg.RLF_THRESHOLD_DBM else 0
            if low >= rlf_samples:
                dev.go(t_ms, State.IDLE, f"radio link failure: cell {names[serving]} below "
                                         f"{cfg.RLF_THRESHOLD_DBM:g} dBm for {cfg.RLF_TIMER_MS} ms", names[serving])
                dev.serving, idle_since, low = None, t_ms, 0
            else:
                tgt = policy.decide(serving, r)
                if tgt is not None:
                    target, ho_end = tgt, t + ho_samples
                    dev.go(t_ms, State.HANDOVER, f"{policy.name}: {names[tgt]} {r[tgt]:.1f} dBm vs serving "
                                                 f"{names[serving]} {r[serving]:.1f} dBm -> hand over to {names[tgt]}",
                           names[serving])
        elif dev.state == State.HANDOVER:
            low = low + 1 if r[serving] < cfg.RLF_THRESHOLD_DBM else 0
            if t >= ho_end:                         # on the target now: the source no longer matters
                old, serving, low = serving, target, 0
                dev.serving = names[serving]
                dev.go(t_ms, State.CONNECTED, f"handover {names[old]} -> {names[serving]} complete "
                                              f"({r[serving]:.1f} dBm)", names[serving])
                policy.reset()
            elif low >= rlf_samples:
                dev.go(t_ms, State.IDLE, f"radio link failure during handover {names[serving]} -> {names[target]}: "
                                         f"source lost before completion (too-late handover)", names[serving])
                dev.serving, idle_since, low = None, t_ms, 0
        connected = dev.state in (State.CONNECTED, State.HANDOVER) and t >= busy_until
        serving_log.append(serving if connected else None)
        state_log.append(dev.state.name if t >= busy_until or dev.state == State.IDLE else "RANDOM_ACCESS")
    return dev, {"serving": serving_log, "state": state_log}
