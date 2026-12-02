# Step 8: Report — naive vs hysteresis + time-to-trigger handover

## State machine

![State diagram](figures/step1_state_diagram.png)

Seven states: Idle, the four RACH sub-states (Msg1 preamble, Msg2 response with timing advance, Msg3 connection request, Msg4 contention resolution), Connected and Handover in progress. Twelve transitions, including radio link failure (RLF) back to Idle from Connected (T11) and mid-handover (T12). Full table: [README, step 1](README.md#step-1-result-the-state-machine).

## Log excerpt (hysteresis 3 dB + TTT 500 ms, street corner)

```
  78.40 s  T9   Connected            -> Handover in progress  B -97.8 dBm vs serving A -105.3 dBm -> hand over to B
  78.70 s  T10  Handover in progress -> Connected             handover A -> B complete (-97.7 dBm)
 212.30 s  T11  Connected            -> Idle                  radio link failure: cell B below -110 dBm for 400 ms
 212.50 s  T1   Idle                 -> Msg1 preamble         connection needed: preamble 1 sent at -104 dBm
 212.52 s  T7   Msg4 contention      -> Connected             own identity UE-1 echoed: contention won, connected to cell C
```

Full logs: [`logs/naive.csv`](logs/naive.csv), [`logs/hysteresis_TTT.csv`](logs/hysteresis_TTT.csv).

## Counts per policy (mean of 200 drives A → B → C)

| Policy | Handovers | Ping-pongs | RLFs | Drives with an RLF |
|---|---|---|---|---|
| Naive (0 dB, no timer) | 54.0 | 46.9 | 0.15 | 8% |
| Hysteresis 3 dB only | 20.4 | 13.9 | 0.23 | 12% |
| Hysteresis 3 dB + TTT 200 ms | 6.3 | 1.9 | 0.95 | 72% |
| Hysteresis 3 dB + TTT 500 ms | 2.3 | 0.1 | 1.07 | 82% |

## Discussion

The two policies fail in opposite ways, and the hysteresis margin and the time-to-trigger (TTT) set where each one sits.

The naive policy hands over the moment a neighbour is stronger. Where two cells overlap, shadowing and fast fading make the stronger cell flip many times a second. Naive follows every flip: 54 handovers per drive on a road that needs two, and 87% of them ping-pongs. Each one costs signalling, a short interruption and battery. Its one strength is speed. When the serving cell collapses at the street corner, naive has usually already left or reacts within 100 ms, so only 8% of drives lose the link.

The hysteresis margin removes flips smaller than the margin. A 3 dB margin cuts handovers from 54 to 20, but shadowing of about 4 dB still crosses it, so ping-pongs remain common (68%). The margin works on signal level: it ignores small differences but not brief large ones.

The TTT works on time. It demands that the neighbour stay better for the whole timer, which filters the short swings the margin lets through. With 500 ms, handovers fall to 2.3 per drive and ping-pongs nearly vanish. The cost is delay. At the corner, TTT plus the 300 ms handover is longer than the 400 ms the dying link survives, so the phone drops to Idle and must repeat random access. That is a too-late handover, and it happened in 82% of drives.

Neither setting is right everywhere. A long TTT and wide margin suit open roads with slow fading; short values suit corners, tunnels and fast users. This is why networks tune these parameters per cell and per speed, and why mobility robustness optimisation counts both ping-pongs and late handovers before adjusting them.

*Discussion: 291 words. All figures come from steps 1–7 of this folder ([README](README.md)).*
