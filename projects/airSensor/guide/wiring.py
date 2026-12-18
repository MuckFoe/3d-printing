"""Draw the wiring diagram (wiring.png) for ASSEMBLY.md.

The ESP32 is drawn the way it sits in the tube, seen from ABOVE with the chips
up: USB-C points to the back cap (top of the picture), the screen is at the
front (bottom). Pin order is from the user's board (HW-394, 30 pins).
Run:  .venv/bin/python projects/airSensor/guide/wiring.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.patheffects as pe  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

HERE = Path(__file__).resolve().parent
LEFT = ["3V3", "GND", "D15", "D2", "D4", "D16", "D17", "D5", "D18", "D19", "D21", "RX0", "TX0", "D22", "D23"]
RIGHT = ["VIN", "GND", "D13", "D12", "D14", "D27", "D26", "D25", "D33", "D32", "D35", "D34", "VN", "VP", "EN"]
C = {"3V3": "#d62828", "GND": "#111111", "SCL": "#f2c200", "SDA": "#2a9d3c", "CS": "#ffffff",
     "DC": "#1f6fd1", "RST": "#8a8f98", "BTN": "#c45ab3"}
P = 4.5  # pin pitch in the drawing


def pin_y(i):
    return 80 - i * P


fig, ax = plt.subplots(figsize=(13, 11))
ax.set_xlim(-150, 150)
ax.set_ylim(-75, 118)
ax.set_aspect("equal")
ax.axis("off")


def board(x0, y0, w, h, color, label, sub=""):
    ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0,rounding_size=3", fc=color, ec="#333", lw=1.2))
    ax.text(x0 + w / 2, y0 + h / 2 + (3 if sub else 0), label, ha="center", va="center", color="white", fontsize=12, weight="bold")
    if sub:
        ax.text(x0 + w / 2, y0 + h / 2 - 4, sub, ha="center", va="center", color="white", fontsize=8.5)


def pin(x, y, name, side, color="black"):
    ax.plot(x, y, "o", ms=6, mfc="#d0a640", mec="#6b5310", zorder=5)
    off = {"l": (-3, 0, "right"), "r": (3, 0, "left"), "b": (0, -4, "center"), "t": (0, 3.5, "center")}[side]
    ax.text(x + off[0], y + off[1], name, ha=off[2], va="center", fontsize=8.5, zorder=6, color=color,
            weight="bold" if color != "black" else "normal")


def wire(pts, kind, label=None, at=0):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=C[kind], lw=2.6, solid_capstyle="round", zorder=3,
            path_effects=[pe.Stroke(linewidth=4.2, foreground="#444"), pe.Normal()])
    if label:
        (x0, y0), (x1, y1) = pts[at], pts[at + 1]
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + 1.8, label, ha="center", fontsize=7.5, color="#333", zorder=6,
                bbox=dict(fc="white", ec="none", pad=0.6))


def splice(x, y, kind):
    ax.plot(x, y, "s", ms=10, mfc=C[kind], mec="#444", mew=1.5, zorder=7)


# ---- ESP32 (top view, USB up) ----
board(-24, 7, 48, 82, "#262626", "", "")
ax.text(0, 2, "ESP32 · chips up · seen from above", ha="center", fontsize=9, weight="bold")
ax.text(0, 10.5, "all pins: Dupont plugs\nno solder", ha="center", va="center", fontsize=7.5, color="#f0d080", zorder=6)
ax.add_patch(FancyBboxPatch((-5, 86), 10, 8, boxstyle="round,pad=0,rounding_size=1.5", fc="#b9bcc2", ec="#555"))
ax.text(0, 100, "USB-C → back cap", ha="center", fontsize=9)
for i, n in enumerate(LEFT):
    pin(-20, pin_y(i), n, "r")
for i, n in enumerate(RIGHT):
    pin(20, pin_y(i), n, "l")
L = {n: (-20, pin_y(i)) for i, n in enumerate(LEFT)}
R = {n: (20, pin_y(i)) for i, n in enumerate(RIGHT) if n != "GND"}
R["GND"] = (20, pin_y(1))

# ---- display plug (front, bottom) ----
board(-75, -62, 80, 12, "#2a6fb0", "display (soldered)")
DPINS = ["RST", "CS", "DC", "SDA", "SCL", "GND", "VCC"]
D = {}
for k, n in enumerate(DPINS):
    x = -66 + k * 10.5
    D[n] = (x, -50)
    pin(x, -50, n, "t")

# ---- AHT20 + BMP280 (left fin, below the divider) ----
board(-146, 2, 26, 40, "#8a2c8f", "", "")
ax.text(-133, 47, "AHT20+BMP280", ha="center", fontsize=10, weight="bold")
A = {}
for k, n in enumerate(["VDD", "SDA", "GND", "SCL"]):
    A[n] = (-120, 36 - k * 9)
    pin(-120, A[n][1], n, "l", "white")

# ---- ENS160 + AHT21 (right fin) ----
board(120, -2, 28, 50, "#2f7fc4", "", "")
ax.text(134, 52, "ENS160+AHT21", ha="center", fontsize=10, weight="bold")
E = {}
for k, n in enumerate(["3V3", "GND", "SCL", "SDA"]):
    E[n] = (120, 40 - k * 9)
    pin(120, E[n][1], n, "r", "white")
ax.text(134, -6, "VIN, ADD, CS, INT:\nleave free", ha="center", va="top", fontsize=7.5)

# ---- optional button (back cap) ----
board(108, 84, 40, 18, "#c45ab3", "button", "optional")
B1, B2 = (108, 96), (108, 89)
pin(*B1, "", "l")
pin(*B2, "", "l")

# ---- power: two splices ----
s3, sg = (-48, 110), (-55, 64)
splice(*s3, "3V3")
splice(*sg, "GND")
ax.text(s3[0], s3[1] + 4, "3V3 splice", ha="center", fontsize=8, weight="bold")
ax.text(sg[0], sg[1] - 5, "GND splice", ha="center", fontsize=8, weight="bold")
wire([L["3V3"], (-32, L["3V3"][1]), (-32, s3[1]), s3], "3V3")
wire([s3, (-110, s3[1]), (-110, A["VDD"][1]), A["VDD"]], "3V3", "6 cm", at=0)
wire([s3, (112, s3[1]), (112, E["3V3"][1]), E["3V3"]], "3V3", "9 cm", at=0)
wire([s3, (-88, s3[1]), (-88, -30), (D["VCC"][0], -30), D["VCC"]], "3V3", "12 cm", at=2)
wire([L["GND"], sg], "GND")
wire([sg, (-106, sg[1]), (-106, A["GND"][1]), A["GND"]], "GND", "6 cm", at=0)
wire([sg, (-84, sg[1]), (-84, -34), (D["GND"][0], -34), D["GND"]], "GND", "12 cm", at=2)
wire([R["GND"], (104, R["GND"][1]), (104, E["GND"][1]), E["GND"]], "GND", "7 cm", at=0)
wire([(100, R["GND"][1]), (100, B2[1]), B2], "GND")
splice(100, R["GND"][1], "GND")

# ---- signals ----
wire([L["D21"], (-40, L["D21"][1]), (-40, 0), (-114, 0), (-114, A["SDA"][1]), A["SDA"]], "SDA", "SDA · 6 cm", at=2)
wire([L["D22"], (-36, L["D22"][1]), (-36, -4), (-117, -4), (-117, A["SCL"][1]), A["SCL"]], "SCL")
ax.text(-78, -8.5, "SCL · 6 cm", ha="center", fontsize=7.5, color="#333", bbox=dict(fc="white", ec="none", pad=0.6))
lanes = {"D16": ("DC", -44, -14), "D17": ("RST", -48, -18), "D5": ("CS", -52, -22), "D18": ("SCL", -56, -26), "D23": ("SDA", -60, -38)}
for pn, (dn, lane, run) in lanes.items():
    kind = dn if dn in C else "SDA"
    wire([L[pn], (lane, L[pn][1]), (lane, run), (D[dn][0], run), D[dn]], kind)
ax.text(-20, -40, "display wires · 12 cm each (slack to slide the chassis out)", ha="left", fontsize=7.5, color="#333")
wire([R["D26"], (60, R["D26"][1]), (60, E["SCL"][1]), E["SCL"]], "SCL", "SCL · 7 cm", at=1)
wire([R["D25"], (66, R["D25"][1]), (66, E["SDA"][1]), E["SDA"]], "SDA", "SDA · 7 cm", at=1)
wire([R["D13"], (92, R["D13"][1]), (92, B1[1]), B1], "BTN", "D13 · 6 cm", at=0)

# legend
items = [("3V3", "3V3 (red)"), ("GND", "GND (black)"), ("SDA", "SDA (green)"), ("SCL", "SCL (yellow)"),
         ("CS", "CS (white)"), ("DC", "DC (blue)"), ("RST", "RST (grey)"), ("BTN", "button")]
for k, (kind, txt) in enumerate(items):
    x = -146 + k * 37
    ax.plot([x, x + 8], [-72, -72], color=C[kind], lw=2.6, path_effects=[pe.Stroke(linewidth=4.2, foreground="#444"), pe.Normal()])
    ax.text(x + 10, -72, txt, va="center", fontsize=8)

fig.savefig(HERE / "wiring.png", dpi=130, bbox_inches="tight", facecolor="white")
print("wrote", HERE / "wiring.png")
