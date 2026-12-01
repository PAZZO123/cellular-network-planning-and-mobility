"""
The connection state machine, written down as DATA: the states and every allowed transition
with its trigger. The simulator (later steps) may only move along a transition listed here,
so this table is both the documentation and the rule book.

    IDLE                no connection; the phone only listens to the network
    RANDOM_ACCESS       the 4-step RACH procedure, modelled as four sub-states:
      RA_PREAMBLE         Msg1  phone sends a random preamble on the RACH
      RA_RESPONSE         Msg2  base station answers: Random Access Response with
                                timing advance (TA) and an uplink grant
      RA_CONN_REQUEST     Msg3  phone sends its connection request (with its identity)
      RA_CONTENTION       Msg4  contention resolution: base station echoes the identity
                                it heard; the phone that sees ITS identity has won
    CONNECTED           active link to one serving cell
    HANDOVER            moving the link from the serving cell to a target cell
"""
from enum import Enum


class State(Enum):
    IDLE = "Idle"
    RA_PREAMBLE = "RA: Msg1 preamble"
    RA_RESPONSE = "RA: Msg2 response (TA)"
    RA_CONN_REQUEST = "RA: Msg3 connection request"
    RA_CONTENTION = "RA: Msg4 contention resolution"
    CONNECTED = "Connected"
    HANDOVER = "Handover in progress"


RANDOM_ACCESS = (State.RA_PREAMBLE, State.RA_RESPONSE, State.RA_CONN_REQUEST, State.RA_CONTENTION)

S = State
# (id, from, to, trigger)
TRANSITIONS = [
    ("T1", S.IDLE, S.RA_PREAMBLE, "phone needs a connection (switched on, data to send, or recovering after RLF)"),
    ("T2", S.RA_PREAMBLE, S.RA_RESPONSE, "Random Access Response received in the window: timing advance + uplink grant"),
    ("T3", S.RA_PREAMBLE, S.RA_PREAMBLE, "no response: raise preamble power (power ramping) and retry"),
    ("T4", S.RA_PREAMBLE, S.IDLE, "maximum preamble attempts reached: random-access failure"),
    ("T5", S.RA_RESPONSE, S.RA_CONN_REQUEST, "timing advance applied; connection request sent on the granted resource"),
    ("T6", S.RA_CONN_REQUEST, S.RA_CONTENTION, "contention-resolution message received"),
    ("T7", S.RA_CONTENTION, S.CONNECTED, "own identity echoed back: contention won, link set up"),
    ("T8", S.RA_CONTENTION, S.RA_PREAMBLE, "another phone's identity echoed (collision lost): back off, retry"),
    ("T9", S.CONNECTED, S.HANDOVER, "handover policy fires (naive, or hysteresis + time-to-trigger) for a target cell"),
    ("T10", S.HANDOVER, S.CONNECTED, "handover execution complete: target cell becomes the serving cell"),
    ("T11", S.CONNECTED, S.IDLE, "radio link failure: serving RSRP below the RLF threshold for the RLF timer"),
    ("T12", S.HANDOVER, S.IDLE, "radio link failure before the handover completes (too-late handover)"),
]

ALLOWED = {(f, t) for _, f, t, _ in TRANSITIONS}


def check(from_state, to_state):
    """Raise if a move is not in the table (the simulator calls this on every change)."""
    if (from_state, to_state) not in ALLOWED:
        raise ValueError(f"illegal transition {from_state.value} -> {to_state.value}")
    return next(tid for tid, f, t, _ in TRANSITIONS if f == from_state and t == to_state)
