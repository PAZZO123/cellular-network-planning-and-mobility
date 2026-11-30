# 3. Connection State Machine

**Problem:** describe exactly how a phone's radio connection moves through its life cycle:

- getting on the network from Idle through the 4-step random-access procedure (RACH)
- staying Connected
- handing over between cells A → B → C
- failing back to Idle when a handover is too late (radio link failure)

The same three-cell journey will be run under two handover policies (naive vs hysteresis plus time-to-trigger). For each, we count handovers, radio link failures and ping-pong events.

Status: not started.
