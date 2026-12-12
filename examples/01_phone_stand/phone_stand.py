"""Example 01 - Parametric phone stand (CadQuery).

Prints flat on its side profile, no supports needed.
Run:  .venv/bin/python examples/01_phone_stand/phone_stand.py
Out:  examples/01_phone_stand/phone_stand.stl
"""
import math
from pathlib import Path

import cadquery as cq

# ---------- parameters (mm / degrees) ----------
WIDTH = 70.0           # stand width (extrusion depth)
BASE_LEN = 90.0        # footprint length
THICK = 5.0            # wall thickness
BACK_ANGLE = 65.0      # backrest angle from horizontal
BACK_LEN = 95.0        # backrest length
LIP_HEIGHT = 12.0      # front lip that holds the phone
SLOT = 13.0            # gap for phone (phone + case thickness + clearance)
CABLE_SLOT_W = 14.0    # charging cable cut-out width (0 = none)
FILLET = 1.5           # edge rounding

# ---------- 2D side profile (XZ plane) ----------
a = math.radians(BACK_ANGLE)
# backrest starts behind the phone slot
x0 = THICK + SLOT + THICK
back_top = (x0 + BACK_LEN * math.cos(a), BACK_LEN * math.sin(a))

pts = [
    (0, 0),
    (BASE_LEN, 0),
    (BASE_LEN, THICK),
    back_top,                  # rear strut straight up to the backrest top
    (x0, THICK),               # backrest front face down to the slot floor
    (THICK, THICK),            # slot floor
    (THICK, LIP_HEIGHT),       # inside of lip
    (0, LIP_HEIGHT),           # top of lip
]

stand = (
    cq.Workplane("XZ")
    .polyline(pts).close()
    .extrude(-WIDTH)           # extrude along +Y
)

# Hollow the wedge: cut the triangle between backrest, base and strut,
# inset by THICK so every member stays THICK wide (saves ~60% material).
window = (
    cq.Workplane("XZ")
    .polyline([(x0, THICK), back_top, (BASE_LEN, THICK)]).close()
    .offset2D(-THICK)
    .extrude(-WIDTH)
)
stand = stand.cut(window)

# Cable cut-out through the slot floor and lip
if CABLE_SLOT_W > 0:
    cut = (
        cq.Workplane("XY")
        .center(THICK + SLOT / 2, WIDTH / 2)
        .rect(SLOT + 2 * THICK + 2, CABLE_SLOT_W)
        .extrude(LIP_HEIGHT + 1)
        .translate((-THICK, 0, -0.5))
    )
    stand = stand.cut(cut)

try:
    stand = stand.edges("|Y").fillet(FILLET)
except Exception:
    pass  # fillet can fail on sharp profiles; the part is still printable

out = Path(__file__).with_name("phone_stand.stl")
cq.exporters.export(stand, str(out), tolerance=0.05, angularTolerance=0.1)
print(f"wrote {out}")
