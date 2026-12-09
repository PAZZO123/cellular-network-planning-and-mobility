# 3. Connection State Machine

**Problem:** describe exactly how a phone's radio connection moves through its life cycle:

- getting on the network from Idle through the 4-step random-access procedure (RACH)
- staying Connected
- handing over between cells A → B → C
- failing back to Idle when a handover is too late (radio link failure)

The same three-cell journey is run under two handover policies (naive vs hysteresis plus time-to-trigger). For each, we count handovers, radio link failures and ping-pong events.

**Status: complete.** Steps 1–8 below; the report is in [REPORT.md](REPORT.md).

**Run everything** (steps 1–7 in order, about 1 min): `python run_all.py`

**Interactive web version (for presenting):** open [`web/index.html`](web/index.html) in any browser, no installation needed. Pick a handover policy (or set the margin and time-to-trigger), press Play or scrub through the 300 s drive, and watch the state diagram light up the current state and the last transition, with the signal chart, the serving-cell strip and the transition log following along. It also has a random-access lab (clean attach, missed preamble + collision, load slider with 4,000-attach statistics) and a "run 100 drives" comparison. It uses the exact signals of the scripted journey, so it reproduces the Python results (naive 34 handovers and no RLF; 3 dB + 500 ms 3 handovers and the RLF at 212.3 s); random-access timings use the browser's own random numbers.

| Step | Script | What it does | Status |
|---|---|---|---|
| 1 | `step1_state_diagram.py` (+ `fsm.py`) | States, allowed transitions and triggers, as a table and a diagram (including the RLF path) | done |
| 2 | `step2_random_access.py` (+ `config.py`, `machine.py`) | Idle → Random Access (4 RACH steps) → Connected | done |
| 3 | `step3_handover.py` (+ `policies.py`, `machine.simulate`) | Connected → Handover → Connected, driven by a policy; radio link failure | done |
| 4 | `step4_policies.py` (+ `policies.py`) | Naive and hysteresis + TTT policies as interchangeable objects, checked against problem 1 | done |
| 5 | `step5_scenario.py` (+ `scenario.py`) | Scripted three-cell scenario A → B → C (signal series saved as CSV) | done |
| 6 | `step6_run_policies.py` | Run under each policy, time-stamped transition logs in `logs/` | done |
| 7 | `step7_counts.py` (+ `analysis.py`) | Count handovers, radio link failures and ping-pongs per policy, from the logs and over 200 drives | done |
| 8 | [`REPORT.md`](REPORT.md) | Short report (250–400 words) comparing the policies, with state diagram, log excerpt and counts | done |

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

## Step 2 result: random access, Idle → Connected

[`machine.py`](machine.py) holds a `Device` that moves only along the table of step 1 and logs every move (time, transition id, cell, trigger). `random_access()` runs the four RACH steps with LTE-style timing from [`config.py`](config.py): Msg2 3 ms after the preamble, Msg3 6 ms later, Msg4 5 ms after that. Two things can go wrong:

| Problem | Model | What the phone does |
|---|---|---|
| **Preamble not heard** (weak signal, fading) | 30% miss chance on the first try; every retry is 2 dB louder (power ramping), so 70% → 81% → 88% … | waits the 10 ms response window, retries louder (T3) |
| **Collision** (another phone chose the same preamble) | 1 − (63/64)^k with k other phones in the same slot | sees another identity in Msg4, backs off 0–20 ms, retries (T8) |
| Too many attempts | limit of 10 preambles | gives up: random-access failure (T4) |

The timing advance is computed from the distance: at 1 km the signal's round trip is 6.67 µs = **13 LTE timing-advance steps**, so the phone transmits 6.67 µs early and its uplink lands inside its time slot.

**A. Clean attach:** connected in **14 ms** (T1 → T2 → T5 → T6 → T7).

**B. Scripted attach with both problems** (the log the simulator writes):

```
   0.0 ms  T1  Idle               -> Msg1 preamble   connection needed: preamble 1 sent at -104 dBm
  10.0 ms  T3  Msg1 preamble      -> Msg1 preamble   no Msg2 within 10 ms: preamble 2 at -102 dBm
  13.0 ms  T2  Msg1 preamble      -> Msg2 response   Msg2 received: timing advance 13 steps (6.67 us round trip), uplink grant
  19.0 ms  T5  Msg2 response      -> Msg3 request    Msg3 sent: connection request with identity UE-1
  24.0 ms  T6  Msg3 request       -> Msg4 contention Msg4 received: contention resolution
  36.5 ms  T8  Msg4 contention    -> Msg1 preamble   another phone's identity echoed (collision): backoff 13 ms, preamble 3
  39.5 ms  T2  Msg1 preamble      -> Msg2 response   Msg2 received: timing advance 13 steps ...
  45.5 ms  T5  Msg2 response      -> Msg3 request    Msg3 sent: connection request with identity UE-1
  50.5 ms  T6  Msg3 request       -> Msg4 contention Msg4 received: contention resolution
  50.5 ms  T7  Msg4 contention    -> Connected       own identity UE-1 echoed: contention won, connected to cell A
```

Connected after **51 ms and 3 attempts** (1 missed preamble, 1 collision).

**C. 10,000 attaches at each load:**

| Load | Collision chance | Success | Mean attempts | Mean delay | 95th percentile | Worst |
|---|---|---|---|---|---|---|
| Light (5 other phones) | 7.6% | 100.00% | 1.47 | 19.8 ms | 42 ms | 96 ms |
| Heavy (40 other phones) | 46.7% | 99.85% | 2.36 | 39.6 ms | 106 ms | 247 ms |

![Random access](figures/step2_random_access.png)

**Reading it:** the clean four steps take 14 ms. Missed preambles add 10-ms waits, and power ramping makes each retry more likely to be heard. Collisions are a **load** problem: with 64 preambles, 40 other phones give a 47% chance of a clash, doubling the average attach time, and 15 attaches in 10,000 fail outright. This is the same Idle → Connected path a phone must repeat after every radio link failure, which is why a too-late handover (T12) is costly.

## Step 3 result: handover and radio link failure

`simulate()` in [`machine.py`](machine.py) walks through a journey one measurement at a time (every 100 ms). What it does at each sample depends on the state:

| State | Check, in this order |
|---|---|
| **Connected** | 1. Has the serving cell been below **−110 dBm for 400 ms**? → radio link failure, Idle (T11). 2. Otherwise ask the **policy**; if it names a target → Handover (T9). |
| **Handover in progress** | 1. Have **300 ms** passed (report, preparation, command, access to target)? → Connected to the target (T10). 2. Otherwise, has the *source* cell been below −110 dBm for 400 ms? → radio link failure before the handover finished, Idle (**T12, too late**). |
| **Idle** | After a 200 ms cell reselection, random access (step 2) to the strongest cell. |

The policy is any object with `reset()` and `decide(serving, readings) → target or None` ([`policies.py`](policies.py)), so step 4 can swap policies without touching the simulator. Step 3 uses one generic rule: hand over when a neighbour beats the serving cell by **3 dB for 300 ms**.

The same policy is run on two 20-second walks from cell A towards cell B:

**A. Open street:** A fades smoothly while B grows.

```
 11.20 s  T9   Connected            -> Handover in progress  margin 3 dB, TTT 3 samples: B -92.5 dBm vs serving A -98.7 dBm -> hand over to B
 11.50 s  T10  Handover in progress -> Connected             handover A -> B complete (-89.8 dBm)
```

A timely handover with no loss of service.

**B. Street corner:** at 10.5 s the phone turns behind a building and A drops 20 dB at once.

```
 10.70 s  T9   Connected            -> Handover in progress  margin 3 dB, TTT 3 samples: B -91.6 dBm vs serving A -115.0 dBm -> hand over to B
 10.80 s  T12  Handover in progress -> Idle                  radio link failure during handover A -> B: source lost before completion (too-late handover)
 11.00 s  T1   Idle                 -> Msg1 preamble         connection needed: preamble 1 sent at -104 dBm
 11.01 s  T3   Msg1 preamble        -> Msg1 preamble         no Msg2 within 10 ms: preamble 2 at -102 dBm
   ...    T2, T5, T6 (random access, step 2)
 11.02 s  T7   Msg4 contention      -> Connected             own identity UE-1 echoed: contention won, connected to cell B
```

![Handover](figures/step3_handover.png)

**Reading it:** in case B the policy needed 300 ms to be sure (10.5 → 10.7 s) and the handover needed another 300 ms, but the link to A only survives 400 ms below −110 dBm. The phone lost A at 10.8 s, before the handover finished: a **too-late handover**. It fell to Idle and had to run random access again, leaving it **without service for about 300 ms** (it reached B anyway, but the hard way). A sudden drop like this is exactly where a cautious policy (big margin, long time-to-trigger) is dangerous, while in case A the same caution costs nothing. Step 4 turns this trade-off into the two named policies.

## Step 4 result: the two policies

Both policies are built from the same class in [`policies.py`](policies.py), so they have the same input and output and the simulator can swap them with one argument:

| Policy | Hands over when… | Settings |
|---|---|---|
| `naive()` | any neighbour is stronger than the serving cell, at this sample | margin 0 dB, 1 sample |
| `hysteresis_ttt()` | a neighbour beats the serving cell by **more than 3 dB** for **500 ms** in a row (the timer restarts if the condition breaks or the best neighbour changes) | 3 dB, 5 samples: the values chosen in problem 1 |

```python
policy = naive()            # or: policy = hysteresis_ttt()
target = policy.decide(serving, readings)   # cell index, or None to stay
```

**Checked against the practical session's own code** (problem 1's `handover.py`, imported directly):

| Check | Naive | Hysteresis + TTT |
|---|---|---|
| Problem 1's two-cell traces: handover samples and serving cell at every sample | **identical** (27 handovers, 25 ping-pongs) | **identical** (1 handover at 17.4 s, 0 ping-pongs) |
| 200 random three-cell journeys vs `run_rule_multi` | identical in **200 / 200** | identical in **200 / 200** |

![Policies](figures/step4_policies.png)

**Reading it:** on the same noisy traces, the naive policy flips between A and B 27 times while the two signals are close (12.9 s to 18.8 s), and 25 of those are ping-pongs straight back to the cell just left. Hysteresis + TTT waits until B is clearly and steadily better and hands over **once**. This is the decision logic only (instant handovers, as in problem 1). From step 6 the same two objects run inside the state machine, where every handover takes 300 ms and a late one can end in a radio link failure, so the cost of waiting can be measured too.

## Step 5 result: the three-cell scenario A → B → C

A car drives 3 km at 36 km/h (300 s, 3,001 samples) along a road past three masts 1.5 km apart, each 100 m from the road. [`scenario.py`](scenario.py) builds each cell's signal from four parts, all set in [`config.py`](config.py):

| Part | Model | Value |
|---|---|---|
| Path loss | RSRP = −70 dBm at 100 m, falling 10·n·log₁₀(d) | n = 3.5 (urban) |
| Shadowing (buildings) | log-normal, correlated along the road (Gudmundson model) | σ = 4 dB, changes over ~50 m |
| Fast fading / measurement noise | independent at every sample | σ = 2 dB |
| **Street corner** | at 2.12 km the road turns behind a building that blocks cell B | −18 dB, sudden |

The full series is saved as [`figures/step5_signals.csv`](figures/step5_signals.csv) (time, position, RSRP of A, B and C, strongest cell).

![Scenario](figures/step5_scenario.png)

**Two decision points are built in:**

| Boundary | Zone | Times the strongest cell flips | Time A/B or B/C within 3 dB | What it tests |
|---|---|---|---|---|
| **A → B** | 0.45–1.05 km | **57** | 13.6 s | **ping-pong**: a long, noisy overlap |
| **B → C** | 1.95–2.55 km | 3 | 0.8 s | **too-late handover**: at the corner B falls from −99.7 to −118.4 dBm in one sample (C is −104.6 dBm) |

**Coverage check:** each cell alone is below −110 dBm on 33–51% of the route, but the strongest cell never is (0 samples). So a phone that always sits on the right cell never needs to lose its link. Any radio link failure in step 6 is therefore caused by the **handover policy**, not by a coverage hole.

## Step 6 result: the journey under each policy

The full state machine (random access, handover taking 300 ms, radio-link-failure check) is driven through the step 5 journey twice. Everything is the same except the policy, including the random seed for random access. Every state change is written to a CSV log with time, position, transition id, cell and trigger:

* [`logs/naive.csv`](logs/naive.csv): 73 transitions
* [`logs/hysteresis_TTT.csv`](logs/hysteresis_TTT.csv): 18 transitions

| Transition | Naive | Hysteresis 3 dB + TTT 500 ms |
|---|---|---|
| T1–T7 random access (attach, and reconnect after RLF) | 1 attach | 2 attaches (one is the reconnection) |
| T9 / T10 handover start / done | **34 / 34** | **3 / 3** |
| T11 / T12 radio link failure | 0 | **1** (T11 at the corner) |

**Log excerpt, naive** (the A–B overlap, then the corner):

```
  44.60 s  T9   Connected            -> Handover in progress  naive: B -95.0 dBm vs serving A -96.0 dBm -> hand over to B
  44.90 s  T10  Handover in progress -> Connected             handover A -> B complete (-100.1 dBm)
  45.00 s  T9   Connected            -> Handover in progress  naive: A -94.5 dBm vs serving B -97.1 dBm -> hand over to A
  45.30 s  T10  Handover in progress -> Connected             handover B -> A complete (-95.0 dBm)
   ... 30 more handovers between A and B until about 114 s ...
 211.70 s  T9   Connected            -> Handover in progress  naive: C -99.7 dBm vs serving B -100.8 dBm -> hand over to C
 212.00 s  T10  Handover in progress -> Connected             handover B -> C complete (-104.6 dBm)
```

**Log excerpt, hysteresis + TTT:**

```
  63.80 s  T9   Connected            -> Handover in progress  hysteresis 3 dB + TTT 500 ms: B -94.8 dBm vs serving A -100.2 dBm -> hand over to B
  64.10 s  T10  Handover in progress -> Connected             handover A -> B complete (-96.8 dBm)
  65.40 s  T9   Connected            -> Handover in progress  hysteresis 3 dB + TTT 500 ms: A -93.6 dBm vs serving B -102.3 dBm -> hand over to A
  65.70 s  T10  Handover in progress -> Connected             handover B -> A complete (-98.9 dBm)
  78.40 s  T9   Connected            -> Handover in progress  hysteresis 3 dB + TTT 500 ms: B -97.8 dBm vs serving A -105.3 dBm -> hand over to B
  78.70 s  T10  Handover in progress -> Connected             handover A -> B complete (-97.7 dBm)
 212.30 s  T11  Connected            -> Idle                  radio link failure: cell B below -110 dBm for 400 ms
 212.50 s  T1   Idle                 -> Msg1 preamble         connection needed: preamble 1 sent at -104 dBm
 212.51 s  T3   Msg1 preamble        -> Msg1 preamble         no Msg2 within 10 ms: preamble 2 at -102 dBm
   ...    T2, T5, T6 (random access)
 212.52 s  T7   Msg4 contention      -> Connected             own identity UE-1 echoed: contention won, connected to cell C
```

![Runs](figures/step6_runs.png)

**Reading it:**

* **A–B overlap:** naive hands over 32 times while the two signals are close (44–114 s): each one costs signalling and a short interruption. Hysteresis + TTT hands over 3 times. One of those is still a quick return (B at 63.8 s, back to A at 65.4 s), because a 4 dB shadowing swing can beat a 3 dB margin for 500 ms.
* **Corner (212 s):** B falls 18 dB at once. Hysteresis + TTT needs C to stay 3 dB better for 500 ms, but the link to B only survives 400 ms below −110 dBm. It fails at 212.3 s **before the timer even expires** (T11), and the phone has to run random access again to reach C: a **too-late handover**. Naive had already moved to C at 211.7 s, because C had just edged ahead of B; there is no time to wait when a policy never waits.
* This is one drive with one set of random values. Step 7 counts handovers, RLFs and ping-pongs from these logs, and repeats the drive many times so the comparison does not depend on luck.

## Step 7 result: handovers, radio link failures and ping-pongs

[`analysis.py`](analysis.py) reads a transition log (from memory or from `logs/*.csv`) and counts:

| Count | Definition |
|---|---|
| Handovers | completed handovers (each T9 paired with its T10) |
| Radio link failures | T11 (while connected) + T12 (mid-handover) |
| Ping-pongs | a handover **back to the cell just left**, after staying less than **2 s** on the cell in between (the "time of stay" test used in mobility robustness optimisation) |
| No service | time from each RLF to the next T7 (reconnected after random access) |

**A. The two step 6 logs, post-processed:**

| Policy | Handovers | Ping-pongs (2 s) | Ping-pongs (1 s) | RLFs | No service |
|---|---|---|---|---|---|
| Naive | 34 | **25** | 24 | 0 | 0 s |
| Hysteresis 3 dB + TTT 500 ms | 3 | 1 | 0 | **1** (T11, corner) | 0.22 s |

**B. 200 drives** of the same road, each with new shadowing and fading (same masts, same corner). Two in-between settings were added to see the trend:

| Policy | Handovers per drive | Ping-pongs per drive | Share that are ping-pongs | RLFs per drive | Drives with an RLF | No service per drive |
|---|---|---|---|---|---|---|
| Naive (0 dB, no timer) | 54.0 | **46.9** | 87% | **0.15** | **8%** | 0.03 s |
| Hysteresis only (3 dB, 100 ms) | 20.4 | 13.9 | 68% | 0.23 | 12% | 0.05 s |
| Hysteresis + TTT (3 dB, 200 ms) | 6.3 | 1.9 | 30% | 0.95 | 72% | 0.21 s |
| Hysteresis + TTT (3 dB, 500 ms) | **2.3** | **0.1** | 2% | **1.07** | **82%** | 0.23 s |

The table is also saved as [`figures/step7_counts.csv`](figures/step7_counts.csv).

![Counts](figures/step7_counts.png)

**Reading it:**

* **Ping-pong falls as caution grows.** Naive hands over 54 times on a road that needs 2 handovers; 87% are ping-pongs. A 3 dB margin cuts that to 20, and a 500 ms time-to-trigger to 2.3, almost all genuine.
* **Late handovers rise as caution grows.** Most RLFs happen at the corner (2.1–2.2 km). Naive and hysteresis-only react within 100 ms and usually finish the 300 ms handover inside the 400 ms the link survives, so only 8–12% of drives lose the link. With a TTT of 200 ms or more, decision + handover takes longer than the link survives: 72–82% of drives suffer a radio link failure there.
* **There is no free setting:** the margin and timer that stop ping-pong on the open road are the ones that make the corner fatal. Real networks tune these per cell (or per speed) for this reason.

## Step 8: report

The report comparing the two policies in terms of hysteresis margin and time-to-trigger (291-word discussion, plus the state diagram, a log excerpt and the counts) is in **[REPORT.md](REPORT.md)**.

*Simulator note (step 7):* while checking these counts I found that a handover finishing in the same 100 ms sample as the RLF timer expiring was counted as a failure. The handover now completes first (the phone is already on the target). This changed no result in steps 3 and 6. It is why naive shows few RLFs here.
