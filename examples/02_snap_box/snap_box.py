"""Example 02 - Parametric box with snap-fit lid (CadQuery).

How the snap works: the lid has a lip that drops inside the box. Small
45-degree beads on the lip's long sides click into a groove that runs
around the inside of the box wall. Both parts print without supports:
  - box:  open side up
  - lid:  top face down on the bed, lip pointing up
Run:  .venv/bin/python examples/02_snap_box/snap_box.py
Out:  snap_box_base.stl, snap_box_lid.stl, snap_box_assembly.stl (preview only)
"""
from pathlib import Path

import cadquery as cq

# ---------- parameters (mm) ----------
IN_X, IN_Y, IN_Z = 60.0, 40.0, 30.0   # usable inner space of the box
WALL = 2.0               # side wall thickness
FLOOR = 2.0              # bottom thickness
CORNER_R = 4.0           # outer corner radius
LID_T = 2.0              # lid plate thickness
LIP_H = 6.0              # how far the lid lip goes into the box
LIP_WALL = 1.6           # lip thickness (thinner = springier)
CLEAR = 0.2              # gap between lip and box wall, per side
BEAD = 0.5               # bead height on the lip (snap interference = BEAD - CLEAR)
GROOVE_DEPTH = 3.0       # groove centre, measured down from the box rim
BEAD_SPAN = 0.5          # fraction of each long side that carries a bead
NOTCH_R = 6.0            # finger notch in the rim to pry the lid open (0 = none)

OUT_X, OUT_Y = IN_X + 2 * WALL, IN_Y + 2 * WALL
BOX_H = FLOOR + IN_Z
IN_R = CORNER_R - WALL                         # inner corner radius
LIP_X, LIP_Y = IN_X - 2 * CLEAR, IN_Y - 2 * CLEAR
LIP_R = max(IN_R - CLEAR, 0.5)


def rrect(w, h, r):
    """Rounded-rectangle sketch centred on the origin."""
    return cq.Sketch().rect(w, h).vertices().fillet(r)


def prism(w, h, r, z0, height):
    return cq.Workplane().placeSketch(rrect(w, h, r)).extrude(height).translate((0, 0, z0))


def diamond_ring(w, h, r, depth, zc):
    """A 45-degree 'V' ring that sticks out `depth` beyond a w x h rounded rect,
    centred at height zc. Used as both groove (cut) and bead (union)."""
    def lo(z0, a, b):
        return (
            cq.Workplane()
            .placeSketch(
                rrect(w + 2 * a, h + 2 * a, r + a).moved(cq.Location(cq.Vector(0, 0, z0))),
                rrect(w + 2 * b, h + 2 * b, r + b).moved(cq.Location(cq.Vector(0, 0, z0 + depth))),
            )
            .loft()
        )
    return lo(zc - depth, 0, depth).union(lo(zc, depth, 0))


# ---------- box ----------
box = prism(OUT_X, OUT_Y, CORNER_R, 0, BOX_H)
box = box.cut(prism(IN_X, IN_Y, IN_R, FLOOR, BOX_H))
box = box.cut(diamond_ring(IN_X, IN_Y, IN_R, BEAD + CLEAR, BOX_H - GROOVE_DEPTH))
if NOTCH_R > 0:
    notch = (
        cq.Workplane("XZ").center(0, BOX_H).circle(NOTCH_R)
        .extrude(WALL + 1).translate((0, OUT_Y / 2 + 0.5, 0))
        .intersect(prism(OUT_X, OUT_Y, CORNER_R, BOX_H - NOTCH_R / 2, NOTCH_R))
    )
    box = box.cut(notch)

# ---------- lid (modelled in print orientation: plate on z=0, lip up) ----------
lid = prism(OUT_X, OUT_Y, CORNER_R, 0, LID_T)
lip = prism(LIP_X, LIP_Y, LIP_R, LID_T, LIP_H).cut(
    prism(LIP_X - 2 * LIP_WALL, LIP_Y - 2 * LIP_WALL, max(LIP_R - LIP_WALL, 0.3), LID_T, LIP_H)
)
lid = lid.union(lip)
# beads only on the middle part of the long sides -> the lip can flex
bead = diamond_ring(LIP_X, LIP_Y, LIP_R, BEAD, LID_T + GROOVE_DEPTH)
keep = cq.Workplane().box(IN_X * BEAD_SPAN, OUT_Y + 4, 20).translate((0, 0, LID_T + GROOVE_DEPTH))
lid = lid.union(bead.intersect(keep))

# ---------- export ----------
here = Path(__file__).parent
opts = dict(tolerance=0.02, angularTolerance=0.1)
cq.exporters.export(box, str(here / "snap_box_base.stl"), **opts)
cq.exporters.export(lid, str(here / "snap_box_lid.stl"), **opts)

# assembled = lid flipped and seated on the rim
seated = lid.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, BOX_H + LID_T))
cq.exporters.export(box.union(seated.translate((0, 0, 25))), str(here / "snap_box_assembly.stl"), **opts)

# fit check: seated lid must touch nothing except the rim contact surface
def overlap(lift):
    """Volume where lid and box collide when the lid sits `lift` mm above seated."""
    return box.intersect(seated.translate((0, 0, lift))).val().Volume()


print(f"wrote STLs to {here}")
print(f"snap interference      : {BEAD - CLEAR:.2f} mm per side")
print(f"overlap seated         : {overlap(0):.4f} mm^3  (must be 0: lid rests freely)")
print(f"overlap 2 mm above seat: {overlap(GROOVE_DEPTH - 1):.4f} mm^3  (must be >0: bead must push past the wall = snap)")
