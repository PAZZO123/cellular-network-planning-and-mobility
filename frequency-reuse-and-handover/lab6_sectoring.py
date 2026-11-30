"""
Lab task 6: split each hexagonal cell into three 120-degree sectors and work out which
co-channel neighbours can realistically interfere with a given sector.

Each site has three directional antennas pointing at 30, 150 and 270 degrees (sectors
alpha, beta, gamma). Same-group cells reuse the same frequencies in the same-direction
sector. A phone at the far edge of the centre site's alpha sector only receives
interference from co-channel alpha sectors whose beam points TOWARDS it, i.e. whose
bearing to the phone is within +-60 degrees of 30 degrees.

Run:  python lab6_sectoring.py
Output: printed interferer counts and S/I + figures/lab6_sectoring.png
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Wedge

from hexgrid import axial_to_xy, cells_within, frequency_group, hex_corners, ring_of

R = 1.0
BORESIGHT = {"alpha": 30, "beta": 150, "gamma": 270}
BEAM = 120
PATH_LOSS_EXP = 4


def first_tier(N):
    """The six nearest co-channel sites of the centre cell for cluster size N."""
    cands = [(q, r) for q, r in cells_within(N + 2) if (q, r) != (0, 0) and frequency_group(q, r, N) == frequency_group(0, 0, N)]
    d = sorted(cands, key=lambda c: math.dist((0, 0), axial_to_xy(*c, R)))
    return d[:6]


def in_beam(bearing_deg, boresight_deg, width=BEAM):
    diff = (bearing_deg - boresight_deg + 180) % 360 - 180
    return abs(diff) <= width / 2


def sector_interferers(N, sector="alpha"):
    """Co-channel same-sector antennas whose beam covers a phone at the edge of the centre sector."""
    b = math.radians(BORESIGHT[sector])
    phone = (R * 0.9 * math.cos(b), R * 0.9 * math.sin(b))     # near the cell edge, on the sector's axis
    hits = []
    for q, r in first_tier(N):
        x, y = axial_to_xy(q, r, R)
        bearing = math.degrees(math.atan2(phone[1] - y, phone[0] - x))
        hits.append(((q, r), in_beam(bearing, BORESIGHT[sector])))
    return hits


print(f"{'N':>3} {'Q':>6} {'omni: interferers':>18} {'S/I omni':>9} {'3-sector: interferers':>22} {'S/I 3-sector':>13}")
summary = []
for N in (3, 4, 7):
    Q = math.sqrt(3 * N)
    k = sum(1 for _, hit in sector_interferers(N) if hit)
    s_omni = 10 * math.log10(Q ** PATH_LOSS_EXP / 6)
    s_sect = 10 * math.log10(Q ** PATH_LOSS_EXP / k)
    summary.append((N, s_omni, s_sect, k))
    print(f"{N:>3} {Q:6.2f} {6:>18} {s_omni:8.1f} dB {k:>22} {s_sect:11.1f} dB")
print("\nSectoring cuts first-tier interferers from 6 to 2 for N = 4 and 7 (a 10*log10(3) = 4.8 dB gain);")
print("for N = 3 the sites are so close that a third one falls just inside the 120-degree beam edge (6 -> 3).")
print("With 3 sectors, N = 4 reaches about 18.6 dB, above the 18 dB target that needed N = 7 without sectors:")
print("7/4 = 1.75x more channels per cell (before the trunking-efficiency loss of splitting channels into sectors).")

# ---------------- figure ----------------
N = 7
SCOL = {"alpha": "#17A2C4", "beta": "#F28C18", "gamma": "#2E9E6A"}
fig, (ax, bx) = plt.subplots(1, 2, figsize=(15, 7), gridspec_kw={"width_ratios": [1.35, 1]})
hits = dict(sector_interferers(N))
for q, r in cells_within(5):
    x, y = axial_to_xy(q, r, R)
    g = frequency_group(q, r, N)
    corners = hex_corners(x, y, R)            # corners at 30, 90, ..., 330 degrees
    # sector alpha spans corners at 330, 30, 90 -> boresight 30; beta 90..210; gamma 210..330
    spans = {"alpha": [5, 0, 1], "beta": [1, 2, 3], "gamma": [3, 4, 5]}
    for name, idx in spans.items():
        co = g == 1 and name == "alpha"
        if (q, r) == (0, 0) and name == "alpha":
            fc, a = "#0B1F3D", 1.0                                  # the victim sector
        elif co and (q, r) in hits:
            fc, a = ("#D64541", 1.0) if hits[(q, r)] else ("#8A97AB", 0.9)
        else:
            fc, a = SCOL[name], 0.18
        ax.add_patch(Polygon([(x, y)] + [corners[i] for i in idx], closed=True, facecolor=fc, alpha=a, edgecolor="white", lw=0.6))
    ax.text(x, y - 0.55 * R if g == 1 else y, str(g) if g == 1 else "", ha="center", va="center", fontsize=8, color="#0B1F3D")
    if (q, r) in hits and g == 1:
        b = math.radians(30)
        ax.annotate("", xy=(x + 1.4 * R * math.cos(b), y + 1.4 * R * math.sin(b)), xytext=(x, y),
                    arrowprops=dict(arrowstyle="-|>", lw=1.8, color="#D64541" if hits[(q, r)] else "#8A97AB"))
ax.add_patch(Wedge((0, 0), 6.5 * R, 30 + 180 - 60, 30 + 180 + 60, facecolor="none", edgecolor="#D64541", lw=1.5, ls="--"))
ax.set_aspect("equal"); ax.set_xlim(-7.8, 7.8); ax.set_ylim(-7.8, 7.8); ax.axis("off")
ax.set_title("N = 7 with 3 sectors per site (α = 30°, β = 150°, γ = 270°)\nnavy = victim α sector; co-channel α sectors: red = beam points at it, grey = points away",
             fontsize=11, fontweight="bold", color="#0B1F3D")

labels = [str(s[0]) for s in summary]
xs = range(len(summary))
bx.bar([x - 0.2 for x in xs], [s[1] for s in summary], 0.4, color="#8A97AB", label="omni (6 interferers)")
bx.bar([x + 0.2 for x in xs], [s[2] for s in summary], 0.4, color="#17A2C4", label="3 sectors (interferers in beam)")
for x, s in zip(xs, summary):
    bx.text(x - 0.2, s[1] + 0.4, f"{s[1]:.1f}", ha="center", fontsize=10)
    bx.text(x + 0.2, s[2] + 0.4, f"{s[2]:.1f}\n({s[3]} int.)", ha="center", fontsize=9)
bx.axhline(18, color="#0B1F3D", ls="--", lw=1.2); bx.text(-0.45, 18.5, "18 dB target", fontsize=10, color="#0B1F3D")
bx.set_xticks(list(xs)); bx.set_xticklabels([f"N = {l}" for l in labels])
bx.set_ylabel("first-tier S/I (dB, path-loss exponent 4)")
bx.set_title("Sectoring buys about 4.8 dB: N = 4 with sectors beats\nthe target that needed N = 7 without them", fontweight="bold", color="#0B1F3D", fontsize=11)
bx.legend(frameon=False); bx.spines[["top", "right"]].set_visible(False)
fig.suptitle("Lab task 6: three 120° sectors per cell", fontweight="bold", color="#0B1F3D")
fig.tight_layout(rect=(0, 0, 1, 0.95))
os.makedirs("figures", exist_ok=True)
fig.savefig(os.path.join("figures", "lab6_sectoring.png"), dpi=130)
print("Saved figures/lab6_sectoring.png")
