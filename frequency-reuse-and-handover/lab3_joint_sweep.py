"""
Lab task 3: sweep the hysteresis margin and TTT together and find the combination
that minimises the handover count while keeping the serving cell's RSRP above an
acceptable minimum (default -100 dBm) for the whole walk.

This is, in miniature, what Mobility Robustness Optimization (MRO) does automatically
in a Self-Organizing Network: tune hysteresis and TTT per cell against ping-pong and
radio-link-failure statistics.

Run:  python lab3_joint_sweep.py [--min-rsrp -100]
Output: printed best settings + figures/lab3_joint_sweep.png
"""
import argparse
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from handover import ping_pongs, run_rule
from signals import SAMPLE_PERIOD_S, neighbour_trace, serving_trace


def sweep(cell_a, cell_b, margins, ttts, min_rsrp):
    """Handover count, ping-pongs, worst serving RSRP and last-handover time for every (margin, TTT)."""
    out = {}
    for h in margins:
        for ttt in ttts:
            serving, ho = run_rule(cell_a, cell_b, hysteresis_db=h, ttt_samples=ttt)
            srv = np.where(serving == 0, cell_a, cell_b)
            out[(h, ttt)] = {"ho": len(ho), "pp": ping_pongs(ho, serving), "min": float(srv.min()),
                             "last": ho[-1] * SAMPLE_PERIOD_S if ho else None, "ok": float(srv.min()) >= min_rsrp and len(ho) > 0}
    return out


def best_of(res):
    """Fewest handovers among the acceptable settings; ties broken by the earliest final handover,
    then the smallest margin and TTT (react as fast as possible)."""
    ok = [(v["ho"], v["last"], k[0], k[1]) for k, v in res.items() if v["ok"]]
    return min(ok) if ok else None


if __name__ == "__main__":
    import argparse as _a
    ap = _a.ArgumentParser(); ap.add_argument("--min-rsrp", type=float, default=-100.0); args = ap.parse_args()
    n = 300
    *_, cell_a = serving_trace(n)
    *_, cell_b = neighbour_trace(n)
    margins = np.round(np.arange(0, 6.5, 0.5), 1)
    ttts = list(range(1, 16))
    res = sweep(cell_a, cell_b, margins, ttts, args.min_rsrp)
    ho_count, last, h_best, ttt_best = best_of(res)
    print(f"Tried {len(res)} combinations ({len(margins)} margins x {len(ttts)} TTTs).")
    print(f"Acceptable (serving RSRP never below {args.min_rsrp:g} dBm): {sum(v['ok'] for v in res.values())}")
    print(f"Best: hysteresis {h_best:g} dB + TTT {ttt_best} samples ({ttt_best * SAMPLE_PERIOD_S:.1f} s) -> "
          f"{ho_count} handover at {last:.1f} s, worst serving RSRP {res[(h_best, ttt_best)]['min']:.1f} dBm")
    print("Our step-12 choice (3 dB, 5): ", {k: v for k, v in res[(3.0, 5)].items()})
    worst_ok = [k for k, v in res.items() if v["ho"] == 1 and not v["ok"]]
    print(f"Settings with 1 handover that FAIL the -100 dBm check (too late): {len(worst_ok)}, "
          f"e.g. {sorted(worst_ok)[-1] if worst_ok else None}")

    grid = np.array([[res[(h, ttt)]["ho"] for ttt in ttts] for h in margins])
    fig, ax = plt.subplots(figsize=(11, 6))
    im = ax.imshow(grid, origin="lower", aspect="auto", cmap="YlOrRd", vmin=0, vmax=12)
    for a, h in enumerate(margins):
        for b, ttt in enumerate(ttts):
            v = res[(h, ttt)]
            ax.text(b, a, str(v["ho"]), ha="center", va="center", fontsize=7, color="#0B1F3D")
            if not v["ok"]:
                ax.add_patch(plt.Rectangle((b - 0.5, a - 0.5), 1, 1, fill=False, hatch="///", edgecolor="#0B1F3D", lw=0))
    bi, bj = list(margins).index(h_best), ttts.index(ttt_best)
    ax.add_patch(plt.Rectangle((bj - 0.5, bi - 0.5), 1, 1, fill=False, edgecolor="#2E9E6A", lw=3))
    ax.set_xticks(range(len(ttts))); ax.set_xticklabels([f"{x}" for x in ttts])
    ax.set_yticks(range(len(margins))); ax.set_yticklabels([f"{m:g}" for m in margins])
    ax.set_xlabel("time-to-trigger (samples of 0.1 s)"); ax.set_ylabel("hysteresis margin (dB)")
    ax.set_title(f"Lab task 3: handovers for every margin × TTT (hatched = serving fell below {args.min_rsrp:g} dBm: too late)\n"
                 f"green box = best acceptable setting: {h_best:g} dB + TTT {ttt_best} → {ho_count} handover at {last:.1f} s",
                 fontweight="bold", color="#0B1F3D", fontsize=11)
    fig.colorbar(im, ax=ax, label="handovers (capped colour at 12)")
    fig.tight_layout()
    os.makedirs("figures", exist_ok=True)
    fig.savefig(os.path.join("figures", "lab3_joint_sweep.png"), dpi=130)
    print("Saved figures/lab3_joint_sweep.png")
