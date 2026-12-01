# 3. Connection State Machine

**Problem:** describe exactly how a phone's radio connection moves through its life cycle:

- getting on the network from Idle through the 4-step random-access procedure (RACH)
- staying Connected
- handing over between cells A → B → C
- failing back to Idle when a handover is too late (radio link failure)

The same three-cell journey is run under two handover policies (naive vs hysteresis plus time-to-trigger). For each, we count handovers, radio link failures and ping-pong events.

| Step | Script | What it does | Status |
|---|---|---|---|
| 1 | `step1_state_diagram.py` (+ `fsm.py`) | States, allowed transitions and triggers, as a table and a diagram (including the RLF path) | done |
| 2 | (next) | Idle → Random Access (4 RACH steps) → Connected | to do |
| 3 | (next) | Connected → Handover → Connected, driven by a policy | to do |
| 4 | (next) | Naive and hysteresis + TTT policies as interchangeable functions | to do |
| 5 | (next) | Scripted three-cell scenario A → B → C (signal series) | to do |
| 6 | (next) | Run under each policy, time-stamped transition log | to do |
| 7 | (next) | Count handovers, radio link failures and ping-pongs per policy | to do |
| 8 | (next) | Short report (250–400 words) comparing the policies | to do |

## Step 1 result: the state machine

The machine is written as **data** in [`fsm.py`](fsm.py): an `Enum` of states and a table of every allowed transition with its trigger. The simulator built in later steps calls `fsm.check()` on every change, so it cannot make a move that is not in the table.

![State diagram](figures/step1_state_diagram.png)

**States (7):** Idle; the four RACH sub-states; Connected; Handover in progress.

| Id | From | To | Trigger |
|---|---|---|---|
| T1 | Idle | Msg1 preamble | phone needs a connection (switched on, data to send, or recovering after RLF) |
| T2 | Msg1 preamble | Msg2 response (TA) | Random Access Response received in the window: timing advance + uplink grant |
| T3 | Msg1 preamble | Msg1 preamble | no response: raise preamble power (power ramping) and retry |
| T4 | Msg1 preamble | Idle | maximum preamble attempts reached: random-access failure |
| T5 | Msg2 response (TA) | Msg3 connection request | timing advance applied; connection request sent on the granted resource |
| T6 | Msg3 connection request | Msg4 contention resolution | contention-resolution message received |
| T7 | Msg4 contention resolution | Connected | own identity echoed back: contention won, link set up |
| T8 | Msg4 contention resolution | Msg1 preamble | another phone's identity echoed (collision lost): back off, retry |
| T9 | Connected | Handover in progress | handover policy fires (naive, or hysteresis + TTT) for a target cell |
| T10 | Handover in progress | Connected | handover execution complete: target cell becomes the serving cell |
| T11 | Connected | Idle | **radio link failure**: serving RSRP below the RLF threshold for the RLF timer |
| T12 | Handover in progress | Idle | **radio link failure before the handover completes** (too-late handover) |

**The four RACH steps:**

1. **Msg1, preamble:** the phone picks one of the cell's random-access preambles and sends it. Two phones may pick the same one.
2. **Msg2, Random Access Response:** the base station answers with a **timing advance** (how much earlier the phone must transmit so its signal arrives in its time slot) and an uplink grant.
3. **Msg3, connection request:** the phone sends its request with its identity on the granted resource.
4. **Msg4, contention resolution:** the base station echoes the identity it decoded. The phone whose identity comes back has won; a phone that collided sees someone else's and starts again (T8).

**Failure paths (red):** T4 when random access gives up; T11 and T12 when the link is lost. T12 is the **too-late handover**: the serving signal dies before the handover to the new cell finishes, so the phone drops to Idle and must do random access all over again (T1).
