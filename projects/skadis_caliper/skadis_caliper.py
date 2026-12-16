r"""SKADIS holder for a Mitutoyo 150 mm vernier caliper - hangs straight down.

The caliper hangs vertically in front of the board, head at the top, beam and
depth rod pointing down, scale facing you. Two pins stick out of a small plate,
one on each side of the slider. The slider's two jaws rest on them:

              │ fixed head │
         big  ├───┐    ┌───┤  small
         jaw ─┤   │    │   ├─ jaw  (inside jaw)
              │   │    │   ▐██▌ <- right pin, under the small jaw
      ▐██▌ ───┘   │    │
       ^ left pin │beam│  slider (scale out)
         under    │    │
         the big  │    │
         jaw      │    │
                  └────┘  depth rod down

Both pins catch the SLIDER's jaws, which sit 12.9 mm apart in height (small jaw
higher), so the right pin is that much higher. The fixed head rests on the slider
(jaws close by gravity). The weight hangs below both pins, so it can't tip; a lip
at each pin tip stops it sliding forward. Lift up and out to take it.

Uses lib/skadis.py: hook in one slot, peg 40 mm below. Print upright as mounted
(plate on its bottom edge), no supports: the pins have 45 deg undersides.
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
SLIDER_W = 26.7        # slider width across the beam: edge under the small jaw to edge under the big jaw
JAW_STEP = 12.9        # small jaw's lower face sits this much higher than the big jaw's lower face
CAL_T = 10.0           # caliper thickness at the slider (front to back), guess

# ---------- holder ----------
SIDE_PLAY = 0.75       # per side between slider and pins
LIP, LIP_T = 2.0, 2.5  # lip at the pin tips: height, thickness (y)
PIN_L = CAL_T + 3.0    # pin length in front of the plate, up to the lip
PIN_W, PIN_H = 6.0, 6.0
PLATE_T = 4.0
MARGIN = 2.0           # plate around the pins
ABOVE_SLOT = 10.0      # plate top above the upper slot's lowest point (<= 10, see lib/SKADIS.md)

# x: slider from 0 to SLIDER_W (centred between the pins); z: big jaw's lower face = 0
X_L = -SIDE_PLAY - PIN_W               # left pin (big jaw)
X_R = SLIDER_W + SIDE_PLAY             # right pin (small jaw)
Z_L, Z_R = 0.0, JAW_STEP               # pin tops
Z_TOP = Z_R + LIP + 1.0
Z_SLOT = Z_TOP - ABOVE_SLOT            # upper slot's lowest point
X0, X1 = X_L - MARGIN, X_R + PIN_W + MARGIN
Z_BOT = min(Z_SLOT - skadis.PITCH_Z - 2, Z_L - PIN_H - MARGIN)


def pin(x, z_top, w=PIN_W, h=PIN_H):
    """Pin along +y from the plate front: flat top, 45 deg V underside, lip at the tip."""
    v = w / 2
    sec = [(x, z_top), (x + w, z_top), (x + w, z_top - h + v), (x + w / 2, z_top - h), (x, z_top - h + v)]
    p = (cq.Workplane("XZ", origin=(0, PLATE_T - 0.01, 0)).polyline(sec).close()
         .extrude(-(PIN_L + LIP_T + 0.01)))
    lip = cq.Workplane("XY").box(w, LIP_T, LIP + 1, centered=False).translate((x, PLATE_T + PIN_L, z_top - 1))
    return p.union(lip)


def build():
    plate = cq.Workplane("XY").box(X1 - X0, PLATE_T, Z_TOP - Z_BOT, centered=False).translate((X0, 0, Z_BOT))
    try:
        plate = plate.edges("|Y").fillet(3.0)
    except Exception:
        pass
    part = plate.union(pin(X_L, Z_L)).union(pin(X_R, Z_R))
    hx = (X0 + X1) / 2 - skadis.STEM_W / 2
    return part.union(skadis.hooks(hx, Z_SLOT)), hx + skadis.STEM_W / 2


def caliper_dummy():
    """Seated caliper, very rough: slider between the pins, jaws resting on them."""
    y0 = PLATE_T + 0.5
    slider = cq.Workplane("XY").box(SLIDER_W, CAL_T, 70, centered=False).translate((0, y0, Z_R - 70))
    big_jaw = cq.Workplane("XY").box(40, 3.5, 5, centered=False).translate((-40, y0, Z_L))
    small_jaw = cq.Workplane("XY").box(15, 3.5, 5, centered=False).translate((SLIDER_W, y0, Z_R))
    head = cq.Workplane("XY").box(SLIDER_W + 10, 3.5, 25, centered=False).translate((-5, y0, Z_R + 5))
    beam = cq.Workplane("XY").box(16, 3.5, 233, centered=False).translate((5, y0 + 1, Z_R + 30 - 233))
    return slider, big_jaw, small_jaw, head, beam


def checks(part, slot_x):
    def vol(a, b):
        r = a.intersect(b)
        return r.val().Volume() if r.vals() else 0.0
    brd = skadis.board(slot_x, [Z_SLOT, Z_SLOT - skadis.PITCH_Z], width=X1 - X0 + 20,
                       z_range=(Z_BOT - 10, Z_TOP + 30))
    slider, bj, sj, head, beam = caliper_dummy()
    jaws = bj.union(sj)
    res = {
        "seated in board (0)": vol(part, brd),
        "pulled 1 mm off (>0, lip holds)": vol(part.translate((0, 1, 0)), brd),
        "caliper vs holder (0)": sum(vol(part, d) for d in (slider, bj, sj, head, beam)),
        "jaws 0.5 lower (>0, rest on both pins)": min(vol(part, bj.translate((0, 0, -0.5))),
                                                      vol(part, sj.translate((0, 0, -0.5)))),
        "slider 1 mm sideways (>0, pins guide)": min(vol(part, slider.translate((SIDE_PLAY + 1, 0, 0))),
                                                     vol(part, slider.translate((-SIDE_PLAY - 1, 0, 0)))),
        "jaws slid forward onto lip (>0)": vol(part, jaws.translate((0, PIN_L - 1.0, 0))),
    }
    for k, v in res.items():
        print(f"  {k:42s} {v:8.2f} mm3")
    # side view relative to the upper slot: plate + pins (with lips) as boxes
    zr = lambda z: z - Z_SLOT
    ye = PLATE_T + PIN_L + LIP_T
    parts = skadis.hook_parts_2d(0) + [
        [(0, zr(Z_BOT)), (PLATE_T, zr(Z_BOT)), (PLATE_T, zr(Z_TOP)), (0, zr(Z_TOP))],
        [(PLATE_T, zr(Z_R - PIN_H)), (ye, zr(Z_R - PIN_H)), (ye, zr(Z_R + LIP)), (PLATE_T, zr(Z_R + LIP))],
        [(PLATE_T, zr(Z_L - PIN_H)), (ye, zr(Z_L - PIN_H)), (ye, zr(Z_L + LIP)), (PLATE_T, zr(Z_L + LIP))],
    ]
    ok, info = skadis.insertion_path(parts, [0, -skadis.PITCH_Z], wall_gap=10, dth=1.5, dstep=0.25)
    print(f"  tilt on/off board: {'OK' if ok else 'FAIL'} - {info}")
    v = list(res.values())
    assert v[0] == 0 and v[1] > 0 and v[2] == 0 and v[3] > 0 and v[4] > 0 and v[5] > 0 and ok
    return brd, (slider, bj, sj, head, beam)


if __name__ == "__main__":
    part, slot_x = build()
    brd, dummies = checks(part, slot_x)
    bb = part.val().BoundingBox()
    print(f"  size {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm (W x D x H), "
          f"pins {X_R - X_L - PIN_W:.1f} mm apart inside, right pin {JAW_STEP:.1f} mm higher")

    printed = part.translate((-bb.xmin, -bb.ymin, -bb.zmin))   # upright, as mounted
    cq.exporters.export(printed, str(OUT / f"{NAME}.stl"), tolerance=0.05, angularTolerance=0.1)

    asm = part.union(brd.translate((0, -0.01, 0)), clean=False)
    for d in dummies:
        asm = asm.union(d, clean=False)
    cq.exporters.export(asm.translate((80, 0, 0)), str(OUT / f"{NAME}_assembly.stl"),
                        tolerance=0.1, angularTolerance=0.2)
    print("  wrote", NAME + ".stl", "+ assembly")
