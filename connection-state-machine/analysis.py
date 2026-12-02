"""
Step 7: post-process a transition log into the counts the brief asks for.

A log is a list of rows with: t_s (seconds), id (T1..T12), cell (cell named in that row).
It can come straight from Device.log or be read back from a logs/*.csv file.

  handovers      completed handovers (T10)
  RLFs           radio link failures (T11 while connected + T12 mid-handover)
  ping-pongs     a handover back to the cell just left, after staying less than
                 PING_PONG_WINDOW_S on the cell in between
  outage         time with no connection after an RLF (from T11/T12 to the next T7)
"""
import csv

import config as cfg


def from_device(log):
    return [{"t_s": e["t_ms"] / 1000, "id": e["id"], "cell": e["cell"]} for e in log]


def from_csv(path):
    with open(path, newline="") as f:
        return [{"t_s": float(r["t_s"]), "id": r["transition"], "cell": r["cell"]} for r in csv.DictReader(f)]


def handovers(rows):
    """Completed handovers as (t_leave, source, t_arrive, target), pairing each T9 with its T10."""
    out, start = [], None
    for r in rows:
        if r["id"] == "T9":
            start = r
        elif r["id"] == "T10" and start is not None:
            out.append((start["t_s"], start["cell"], r["t_s"], r["cell"]))
            start = None
        elif r["id"] in ("T11", "T12"):
            start = None
    return out


def ping_pongs(hos, window_s=None):
    w = cfg.PING_PONG_WINDOW_S if window_s is None else window_s
    return [(prev, cur) for prev, cur in zip(hos, hos[1:])
            if cur[3] == prev[1] and cur[0] - prev[2] < w]


def counts(rows, window_s=None):
    hos = handovers(rows)
    rlf = [r for r in rows if r["id"] in ("T11", "T12")]
    outage = 0.0
    for r in rlf:
        back = next((x for x in rows if x["id"] == "T7" and x["t_s"] > r["t_s"]), None)
        outage += (back["t_s"] if back else rows[-1]["t_s"]) - r["t_s"]
    return {"handovers": len(hos), "ping_pongs": len(ping_pongs(hos, window_s)),
            "rlf": len(rlf), "rlf_connected": sum(r["id"] == "T11" for r in rlf),
            "rlf_mid_handover": sum(r["id"] == "T12" for r in rlf), "outage_s": round(outage, 2)}
