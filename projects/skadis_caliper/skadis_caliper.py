r"""SKADIS holder for a Mitutoyo 150 mm vernier caliper - two pins.

The caliper hangs flat in front of the board, jaws pointing down, like in the
user's photo. Two pins stick out of a small plate and both catch the SLIDER, so it
works with the jaws open or closed:

    UPPER pin: sits on the slider's top edge, just right of the small inside jaw
    LOWER pin: carries the slider's bottom edge, just right of the big outside jaw

          ▐▌ <- upper pin
      ┌┐  ▐▌ ┌──────────────┐
      │└──┴┴─┘   slider     │
    ══╪══════════════════════════════════════ beam ═══
      │       └┬──┬─────────┘
      │        │  ▐██▌ <- lower pin (lip at the tip)
      └        └┘

The caliper's weight sits to the right of the lower pin, so it pivots on it and
presses up into the upper pin: it can't fall off. Lips at both pin tips keep it
from sliding forward.

To hang it: top edge of the slider under the upper pin first, swing the bottom
over the lower pin's lip, let it drop.

Uses lib/skadis.py: hook in one slot, peg 40 mm below. Print upright as mounted
(plate on its bottom edge), no supports: pins have 45 deg undersides.
Run:  .venv/bin/python projects/skadis_caliper/skadis_caliper.py
"""
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
import skadis  # noqa: E402

OUT = Path(__file__).parent
NAME = "skadis_caliper"

# ---------- caliper (read off the user's photo via the mm scale - MEASURE) ----------
SLIDER_H = 26.7        # slider top edge (right of small jaw) to slider bottom edge (right of big jaw)
JAW_GAP_X = 12.9       # small jaw's right edge to big jaw's right edge, along the beam
CAL_T = 10.0           # caliper thickness at the slider (front to back), guess

# ---------- holder ----------
PLAY = 2.5             # extra height between the pins (>= LIP so it can be hung on)
LIP = 2.0              # lip height at the pin tips
LIP_T = 2.5            # lip thickness (y)
PIN_L = CAL_T + 3.0    # pin length in front of the plate, up to the lip
UP_W, UP_H = 4.0, 6.0  # upper pin (must fit right of the small jaw)
LO_W, LO_H = 8.0, 6.0  # lower pin
PLATE_T = 4.0
MARGIN = 3.0           # plate beyond the pins, left/right
ABOVE_SLOT = 10.0      # plate top above the upper slot's lowest point (<= 10, see lib/SKADIS.md)

# x: upper pin from 0 to UP_W; lower pin starts JAW_GAP_X further right (+0 margin:
# the caliper just slides left until both jaws touch the pins)
X_UP = 0.0
X_LO = JAW_GAP_X
Z_LO = 0.0                             # lower pin top
Z_UP = Z_LO + SLIDER_H + PLAY          # upper pin bottom (ridge)
Z_TOP = Z_UP + UP_H
Z_SLOT = Z_TOP - ABOVE_SLOT            # upper slot's lowest point
X0, X1 = X_UP - MARGIN, X_LO + LO_W + MARGIN
Z_BOT = min(Z_SLOT - skadis.PITCH_Z - 2, Z_LO - LO_H - 2)


def pin(x, w, h, z_top, lip_up):
    """Pin along +y from the plate front. Cross-section: flat top, 45 deg V bottom.
    The lip at the tip rises (lower pin) or hangs down (upper pin)."""
    v = w / 2
    sec = [(x, z_top), (x + w, z_top), (x + w, z_top - h + v), (x + w / 2, z_top - h), (x, z_top - h + v)]
    p = (cq.Workplane("XZ", origin=(0, PLATE_T - 0.01, 0)).polyline(sec).close()
         .extrude(-(PIN_L + LIP_T + 0.01)))
    if lip_up:
        lip = cq.Workplane("XY").box(w, LIP_T, LIP + 1, centered=False).translate(
            (x, PLATE_T + PIN_L, z_top - 1))
    else:   # hanging lip, its underside is a short 45 deg V like the pin
        lip = (cq.Workplane("XZ", origin=(0, PLATE_T + PIN_L, 0))
               .polyline([(x, z_top - h + v), (x + w, z_top - h + v), (x + w, z_top - h - LIP + v),
                          (x + w / 2, z_top - h - LIP), (x, z_top - h - LIP + v)]).close()
               .extrude(-LIP_T))
    return p.union(lip)


def build():
    plate = cq.Workplane("XY").box(X1 - X0, PLATE_T, Z_TOP - Z_BOT, centered=False).translate((X0, 0, Z_BOT))
    try:
        plate = plate.edges("|Y").fillet(2.0)
    except Exception:
        pass
    up = pin(X_UP, UP_W, UP_H, Z_TOP, lip_up=False)
    lo = pin(X_LO, LO_W, LO_H, Z_LO, lip_up=True)
    hx = (X0 + X1) / 2 - skadis.STEM_W / 2
    return plate.union(up).union(lo).union(skadis.hooks(hx, Z_SLOT)), hx + skadis.STEM_W / 2


def slider_dummy():
    """The slider seated: bottom on the lower pin, between the two jaws."""
    s = cq.Workplane("XY").box(60, CAL_T, SLIDER_H, centered=False).translate((X_UP, PLATE_T + 0.5, Z_LO))
    small_jaw = cq.Workplane("XY").box(8, 3.5, 18, centered=False).translate((X_UP - 8, PLATE_T + 0.5, Z_LO + SLIDER_H))
    big_jaw = cq.Workplane("XY").box(JAW_GAP_X - UP_W + 4, 3.5, 40, centered=False).translate(
        (X_LO - (JAW_GAP_X - UP_W + 4), PLATE_T + 0.5, Z_LO - 40))
    beam = cq.Workplane("XY").box(233, 3.5, 16, centered=False).translate((X_UP - 40, PLATE_T + 1.0, Z_LO + 6))
    return s, small_jaw, big_jaw, beam


def checks(part, slot_x):
    def vol(a, b):
        r = a.intersect(b)
        return r.val().Volume() if r.vals() else 0.0
    brd = skadis.board(slot_x, [Z_SLOT, Z_SLOT - skadis.PITCH_Z], width=X1 - X0 + 20, z_range=(Z_BOT - 10, Z_TOP + 30))
    s, sj, bj, beam = slider_dummy()
    res = {
        "seated in board (0)": vol(part, brd),
        "pulled 1 mm off (>0, lip holds)": vol(part.translate((0, 1, 0)), brd),
        "slider/jaws vs pins (0)": sum(vol(part, d) for d in (s, sj, bj)),
        "slider 0.5 lower (>0, rests on pin)": vol(part, s.translate((0, 0, -0.5))),
        "slider lifted PLAY (>0, upper pin stops it)": vol(part, s.translate((0, 0, PLAY + 0.3))),
        "slider 1 mm forward over lip (>0)": vol(part, s.translate((0, PIN_L - CAL_T, 0)).translate((0, 1, 0))),
    }
    for k, v in res.items():
        print(f"  {k:45s} {v:8.2f} mm3")
    # 2D side view relative to the upper slot: plate + both pins (with lips) as boxes
    zr = lambda z: z - Z_SLOT
    parts = skadis.hook_parts_2d(0) + [
        [(0, zr(Z_BOT)), (PLATE_T, zr(Z_BOT)), (PLATE_T, zr(Z_TOP)), (0, zr(Z_TOP))],
        [(PLATE_T, zr(Z_UP - LIP)), (PLATE_T + PIN_L + LIP_T, zr(Z_UP - LIP)),
         (PLATE_T + PIN_L + LIP_T, zr(Z_TOP)), (PLATE_T, zr(Z_TOP))],
        [(PLATE_T, zr(Z_LO - LO_H)), (PLATE_T + PIN_L + LIP_T, zr(Z_LO - LO_H)),
         (PLATE_T + PIN_L + LIP_T, zr(Z_LO + LIP)), (PLATE_T, zr(Z_LO + LIP))],
    ]
    ok, info = skadis.insertion_path(parts, [0, -skadis.PITCH_Z], wall_gap=10, dth=1.5, dstep=0.25)
    print(f"  tilt on/off board: {'OK' if ok else 'FAIL'} - {info}")
    v = list(res.values())
    assert v[0] == 0 and v[1] > 0 and v[2] == 0 and v[3] > 0 and v[4] > 0 and v[5] > 0 and ok
    return brd, (s, sj, bj, beam)


if __name__ == "__main__":
    part, slot_x = build()
    brd, dummies = checks(part, slot_x)
    bb = part.val().BoundingBox()
    print(f"  size {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm (W x D x H), "
          f"pins {Z_UP - Z_LO:.1f} mm apart")

    printed = part.translate((-bb.xmin, -bb.ymin, -bb.zmin))   # upright, as mounted
    cq.exporters.export(printed, str(OUT / f"{NAME}.stl"), tolerance=0.05, angularTolerance=0.1)

    asm = part.union(brd.translate((0, -0.01, 0)), clean=False)
    for d in dummies:
        asm = asm.union(d, clean=False)
    cq.exporters.export(asm.translate((80, 0, 0)), str(OUT / f"{NAME}_assembly.stl"),
                        tolerance=0.1, angularTolerance=0.2)
    print("  wrote", NAME + ".stl", "+ assembly")
