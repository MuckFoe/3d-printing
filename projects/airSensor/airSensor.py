r"""Air sensor tube enclosure (CadQuery) - concept E made printable.

Front: just the round screen in a tapered 'lens'. Every vent is in the back.
Flat underside so it sits on a shelf.

Everything except the display lives on a slide-out CHASSIS (back cap + divider
+ baffle + ESP32 cradle + sensor fins). You wire it all on the bench (screen
wires soldered to its cut header pins), clamp the screen in the shell, slide
the chassis into the tube, two M2 screws, done.

    side section (front left)              back cap (from behind)
   ┌────────────────────────────────┐     .-'''''''''''-.
   │╲ disp  plug═══▶  ESP32 ════USB─┤    / ═════════════ \   ESP exhaust
   │ ▌ ┃            ▲cradle        ─┤   |  ═══  [USB]  ═══ |
   │╱  ┃  ═══════ divider ══════════┤   | o            ═══ |  o = button (optional)
   │     AHT20 | ENS160 (fins)     ─┤   |  ════   ┃  ════  |  sensor vents,
   └────────────────────────────────┘    \ ════   ┃  ════ /   split by the baffle
        flat underside                    '-----------'

Coordinates in use: tube axis = Y (front face at y = 0), centre of the circle at
x = z = 0, +x = right when you look at the screen, z up.

Parts (no supports):
  airSensor_shell    lens face on the bed
  airSensor_chassis  back cap outside face on the bed, everything grows up from it
  airSensor_clamp    flat bar, holds the display
Fasteners: 4x M2 heat-set inserts (OD 3.22: 2x 4 mm in the shell bosses,
2x 3 mm in the display-clamp bosses) and 4x M2 screws, 6.5 mm long incl. head
(longer ones up to 11 mm also fit the shell bosses).
Run:  .venv/bin/python projects/airSensor/airSensor.py
"""
import math
from pathlib import Path

import cadquery as cq

OUT = Path(__file__).parent

# ---------- electronics (mm) - estimates, see ENCLOSURE.md section 7 ----------
ESP = (28.3, 51.5, 1.6)           # PCB W x L x T
USB_SOCK = (9.0, 7.5, 3.3)        # W x L x H, sticks out 1 mm past the PCB end
DISP_PCB_D, DISP_GLASS_D, DISP_T = 39.0, 36.0, 4.5
DISP_WINDOW_D = 33.8
SA = (15.0, 15.0)                 # AHT20 + BMP280 board L x H (stands along the tube)
SB = (25.0, 21.0)                 # ENS160 + AHT21 board

# ---------- tube ----------
RO, RI = 35.0, 33.0               # outer / inner radius
LEN = 66.0                        # front face -> back opening
FT = 2.0                          # front wall
FR, TAPER = 27.0, 8.0             # flat front face radius, 45 deg taper length
ZFLAT = -32.0                     # flat underside (outer)
CAP = 3.0                         # back cap thickness
CLR = 0.4                         # chassis <-> tube clearance (radial)

# ---------- chassis ----------
ZDIV = -5.0                       # divider top
DIV_T = 2.0
DIV_Y0 = 12.0                     # divider front end (room behind the display for its wires)
ESP_ZB = 10.0                     # ESP32 PCB bottom
ESP_Y1 = LEN                      # PCB USB end touches the cap
ESP_Y0 = ESP_Y1 - ESP[1]
FIN_X = 11.6                      # sensor fin inner face (boards stick on it, chips face the baffle)
FIN_T = 1.6
FOAM = 1.05                       # foam tape between board and fin

# ---------- pin headers (typical sizes - measure and correct) ----------
HDR_STRIP = 2.5                   # black plastic strip behind the board
HDR_BACK = 4.0                    # behind the strip: pins cut to ~2 mm stubs + solder + wire bend
HDR_EDGE = 0.6                    # board edge -> plastic strip
# sensors stand along the tube; pin row is vertical at the FRONT end of each board
SENS = {
    "sens_a": dict(side=-1, L=SA[0], H=SA[1], y1=LEN - 6, zc=-17.0, pins=4),   # AHT20+BMP280, left
    "sens_b": dict(side=1, L=SB[0], H=SB[1], y1=LEN - 4, zc=-18.0, pins=8),    # ENS160+AHT21, right
}
# screen: right-angle header on the tab, pins cut after the bend, wires soldered on (no plug)
DISP_TAB = 8.0                    # tab sticks out past the round PCB (points UP in the tube)
DISP_ROW_R = 23.5                 # pin row distance from the screen centre
DISP_ROW_W = 18.0                 # 7 pins x 2.54 + strip ends
BOSS = (25.0, 15.6)               # chassis screw boss centre (x = +-25)

# ---------- M2 heat-set inserts + screws (user's kit) ----------
INS_D = 3.22                      # insert knurl diameter (measured)
INS_HOLE = 3.0                    # hole for it: ~0.2 under the knurl so the brass grips
INS_L_SHELL = 4.0                 # insert in the shell bosses (kit has 2..6 mm)
INS_L_CLAMP = 3.0                 # insert in the display-clamp bosses (thin front wall behind them)
SCREW_CLR = 2.4                   # M2 clearance hole
HEAD_D, HEAD_REC = 3.8, 1.5       # screw head 3.4 x 1.4 mm -> sits flush in the back cap
BUTTON = True                     # 7 mm hole for a panel push button in the cap
BUTTON_XZ = (21.0, 3.0)         # x > 0: right side seen from the front (left seen from the back), next to the VIN pin row

USB_ZC = ESP_ZB + ESP[2] + USB_SOCK[2] / 2


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl_y(d, x, z, y0, y1):
    return cq.Workplane("XZ").workplane(offset=-y0).center(x, z).circle(d / 2).extrude(-(y1 - y0))


def cone_y(r0, r1, y0, y1):
    return cq.Workplane().add(cq.Solid.makeCone(r0, r1, y1 - y0, pnt=cq.Vector(0, y0, 0), dir=cq.Vector(0, 1, 0)))


def above(z, s):
    return s.intersect(box(-60, 60, -20, LEN + 20, z, 60))


def prism_yz(pts, x0, x1):
    """Polygon in the YZ plane (y, z), extruded from x0 to x1."""
    return cq.Workplane("YZ").workplane(offset=x0).polyline(pts).close().extrude(x1 - x0)


def rrect_y(w, h, r, x, z, y0, y1):
    sk = cq.Sketch().rect(w, h).vertices().fillet(r)
    return cq.Workplane("XZ").workplane(offset=-y0).center(x, z).placeSketch(sk).extrude(-(y1 - y0))


def slot_y(x, z, length, y0, y1, w=2.0):
    return cq.Workplane("XZ").workplane(offset=-y0).center(x, z).slot2D(length, w).extrude(-(y1 - y0))


def disc_inner(r, y0, y1, zmin):
    return above(zmin, cyl_y(2 * r, 0, 0, y0, y1))


def insert_hole(x, z, y_mouth, ins_len, tip):
    """Hole for a heat-set insert pressed in along -Y from y_mouth: insert pocket
    (0.3 deeper than the insert, room for melted plastic), 0.4 mm lead-in chamfer,
    and an M2 clearance hole `tip` deep beyond it for longer screws."""
    h = cyl_y(INS_HOLE, x, z, y_mouth - ins_len - 0.3, y_mouth + 1)
    lead = cq.Solid.makeCone(INS_HOLE / 2, INS_HOLE / 2 + 0.4, 0.4, pnt=cq.Vector(x, y_mouth - 0.4, z), dir=cq.Vector(0, 1, 0))
    h = h.union(cq.Workplane().add(lead))
    if tip:
        h = h.union(cyl_y(2.2, x, z, y_mouth - ins_len - 0.3 - tip, y_mouth))
    return h


# ======================================================================
def make_shell():
    outer = above(ZFLAT, cone_y(FR, RO, 0, TAPER).union(cyl_y(2 * RO, 0, 0, TAPER, LEN)))
    inner = above(ZFLAT + FT, cone_y(FR - 0.83, RI, FT, TAPER + FT - 0.83)
                  .union(cyl_y(2 * RI, 0, 0, TAPER + FT - 0.83, LEN + 1)))
    s = outer.cut(inner)

    # display: chamfered window, collar open at the top for the header tab, clamp bosses at 45 deg
    s = s.cut(cone_y(DISP_WINDOW_D / 2 + FT, DISP_WINDOW_D / 2, -0.001, FT + 0.001))
    s = s.cut(cyl_y(DISP_WINDOW_D, 0, 0, -1, FT + 1))
    col_r = DISP_PCB_D / 2 + 0.5
    collar = cyl_y(2 * col_r + 3.2, 0, 0, FT, FT + DISP_T).cut(cyl_y(2 * col_r, 0, 0, FT - 1, FT + DISP_T + 1))
    collar = collar.cut(box(-11, 11, FT - 1, FT + DISP_T + 1, 0, 40))
    s = s.union(collar)
    for sx in (-1, 1):
        c = 25 * math.cos(math.radians(45))
        s = s.union(cyl_y(6.5, sx * c, sx * c, FT, FT + DISP_T))
        s = s.cut(insert_hole(sx * c, sx * c, FT + DISP_T, INS_L_CLAMP, tip=0))

    # rails that carry the chassis divider
    for sx in (-1, 1):
        # start at the front wall so the rail grows from the taper (no overhang)
        rail = box(30.0 if sx > 0 else -36, 36 if sx > 0 else -30.0, FT, LEN - 4, ZDIV - DIV_T - 2.2, ZDIV - DIV_T - 0.1)
        s = s.union(rail.intersect(outer))

    # screw bosses with M2 inserts (grow from the front taper, so they print without support)
    for sx in (-1, 1):
        bx, bz = sx * BOSS[0], BOSS[1]
        boss = cyl_y(8.0, bx, bz, FT, LEN).intersect(outer)
        s = s.union(boss)
        s = s.cut(insert_hole(bx, bz, LEN, INS_L_SHELL, tip=6.0))
    return s


def chassis_outline(y0, y1, zmin, r=RI - CLR):
    return disc_inner(r, y0, y1, zmin)


def make_chassis():
    # --- back cap with locating lip ---
    cap = above(ZFLAT, cyl_y(2 * RO, 0, 0, LEN, LEN + CAP))
    lip = chassis_outline(LEN - 3, LEN, ZFLAT + FT + CLR).cut(disc_inner(RI - CLR - 1.6, LEN - 4, LEN + 0.01, -60))
    for sx in (-1, 1):
        lip = lip.cut(cyl_y(9.5, sx * BOSS[0], BOSS[1], LEN - 5, LEN + 1))
    lip = lip.cut(box(-40, -29, LEN - 5, LEN + 0.01, ZDIV - DIV_T - 2.5, ZDIV - DIV_T)).cut(
        box(29, 40, LEN - 5, LEN + 0.01, ZDIV - DIV_T - 2.5, ZDIV - DIV_T))
    c = cap.union(lip)

    # --- divider, baffle ---
    div = chassis_outline(DIV_Y0, LEN, ZDIV - DIV_T).intersect(box(-40, 40, DIV_Y0, LEN, ZDIV - DIV_T, ZDIV))
    for sv in SENS.values():   # wire notch right above each pin row (also a small chimney)
        sx, ry = sv["side"], sv["y1"] - sv["L"] + HDR_EDGE + 1.27
        div = div.cut(box(min(sx * 17, sx * 25), max(sx * 17, sx * 25), ry - 5, ry + 5, ZDIV - 5, ZDIV + 1))
    c = c.union(div)
    c = c.union(box(-1, 1, DIV_Y0, LEN, ZFLAT + FT + CLR, ZDIV - DIV_T).intersect(chassis_outline(0, LEN + 1, -60)))

    # --- sensor fins (boards stick on the inner face with foam tape) ---
    # fins start just behind the pin row, so the header strip and wires pass the fin's front edge
    for sv in SENS.values():
        sx = sv["side"]
        x0, x1 = (FIN_X, FIN_X + FIN_T) if sx > 0 else (-FIN_X - FIN_T, -FIN_X)
        fy0 = sv["y1"] - sv["L"] + HDR_EDGE + 2.54 + 0.8
        fin = box(x0, x1, fy0, LEN, -27.5, ZDIV - DIV_T).intersect(chassis_outline(0, LEN + 1, -60))
        if LEN - 8 - (fy0 + 4) > 6:
            fin = fin.cut(box(x0 - 1, x1 + 1, fy0 + 4, LEN - 8, -22, -12))          # window: air
        c = c.union(fin)

    # --- ESP32 cradle ---
    # front: support wedge under the antenna end (between the pin rows) with a stop lip
    yf = ESP_Y0
    c = c.union(prism_yz([(yf - 1.5, ZDIV), (yf - 1.5, ESP_ZB + 1.2), (yf - 0.2, ESP_ZB + 1.2),
                          (yf - 0.2, ESP_ZB - 0.05), (yf + 4.0, ESP_ZB - 0.05),
                          (yf + 4.0 + (ESP_ZB - ZDIV), ZDIV)], -7.5, 7.5))
    # front side posts with snap lips over the PCB edge (45 deg gusset down to the divider)
    for sx in (-1, 1):
        x0, x1 = (ESP[0] / 2 + 0.3, ESP[0] / 2 + 2.3) if sx > 0 else (-ESP[0] / 2 - 2.3, -ESP[0] / 2 - 0.3)
        ztop = ESP_ZB + ESP[2] + 1.2
        c = c.union(prism_yz([(yf - 1.5, ZDIV), (yf - 1.5, ztop), (yf + 6, ztop),
                              (yf + 6 + (ztop - ZDIV), ZDIV)], x0, x1))
        lx0, lx1 = (ESP[0] / 2 - 0.6, x0 + 0.01) if sx > 0 else (x1 - 0.01, -ESP[0] / 2 + 0.6)
        c = c.union(prism_yz([(yf + 0.5, ESP_ZB + ESP[2] + 0.05), (yf + 0.5, ztop), (yf + 4.5, ztop),
                              (yf + 4.5, ESP_ZB + ESP[2] + 0.05)], lx0, lx1))
    # back: shelf under the USB end, side guides, socket pocket in the cap
    c = c.union(box(-7.5, 7.5, LEN - 5.5, LEN, ESP_ZB - 4, ESP_ZB - 0.05))
    for sx in (-1, 1):
        x0, x1 = (ESP[0] / 2 + 0.3, ESP[0] / 2 + 2.3) if sx > 0 else (-ESP[0] / 2 - 2.3, -ESP[0] / 2 - 0.3)
        c = c.union(box(x0, x1, LEN - 7, LEN, ESP_ZB - 4, ESP_ZB + ESP[2] + 2))
    c = c.cut(rrect_y(USB_SOCK[0] + 0.5, USB_SOCK[2] + 0.5, 1.0, 0, USB_ZC, LEN - 0.01, LEN + 1.2))   # socket nose
    c = c.cut(rrect_y(13.0, 8.0, 2.5, 0, USB_ZC, LEN + 1.2, LEN + CAP + 1))                           # plug overmould

    # --- vents (all in the cap) ---
    vents = []
    for z in (21.0, 25.0, 29.0):
        vents.append((0, z, 2 * (math.sqrt(RI ** 2 - z ** 2) - 3.5)))
    for z in (1.5, 5.5, 9.5):
        vents.append((-20.0, z, 12.0))
        if not BUTTON:
            vents.append((20.0, z, 12.0))
    for z in (-11.0, -15.0, -19.0, -23.0, -27.0):
        half = math.sqrt(RI ** 2 - z ** 2) - 3.5
        for sx in (-1, 1):
            vents.append((sx * (2.5 + (half - 2.5) / 2), z, half - 2.5))
    for x, z, ln in vents:
        if ln > 4:
            c = c.cut(slot_y(x, z, ln, LEN - 0.01, LEN + CAP + 1))
    if BUTTON:
        c = c.cut(cyl_y(7.0, *BUTTON_XZ, LEN - 1, LEN + CAP + 1))
    # M2 clearance holes with a recess for the screw heads
    for sx in (-1, 1):
        c = c.cut(cyl_y(SCREW_CLR, sx * BOSS[0], BOSS[1], LEN - 5, LEN + CAP + 1))
        c = c.cut(cyl_y(HEAD_D, sx * BOSS[0], BOSS[1], LEN + CAP - HEAD_REC, LEN + CAP + 1))
    return c


def make_clamp():
    c = cq.Workplane("XY").placeSketch(cq.Sketch().slot(50.0, 7.0)).extrude(2.5)
    for sx in (-25, 25):
        c = c.cut(cq.Workplane("XY").center(sx, 0).circle(SCREW_CLR / 2).extrude(3))
    return c


def clamp_in_place():
    return (make_clamp().rotate((0, 0, 0), (1, 0, 0), 90).rotate((0, 0, 0), (0, 1, 0), -45)
            .translate((0, FT + DISP_T + 2.5, 0)))


# ---------- dummies: fit check + assembly picture ----------
def dummies():
    d = {}
    d["esp_pcb"] = box(-ESP[0] / 2, ESP[0] / 2, ESP_Y0, ESP_Y1, ESP_ZB, ESP_ZB + ESP[2])
    zt = ESP_ZB + ESP[2]
    d["esp_module"] = box(-9, 9, ESP_Y0, ESP_Y0 + 25.5, zt, zt + 3.2)
    d["esp_usb"] = box(-USB_SOCK[0] / 2, USB_SOCK[0] / 2, ESP_Y1 + 1 - USB_SOCK[1], ESP_Y1 + 1, zt, zt + USB_SOCK[2])
    for sx in (-1, 1):   # header strips + pins, wires soldered and bent sideways
        px = sx * 12.7
        d[f"esp_pins{sx}"] = box(px - 1.27, px + 1.27, ESP_Y1 - 7 - 38.1 + 1.27, ESP_Y1 - 7 + 1.27, ESP_ZB - 8.5, ESP_ZB)
    g0 = FT
    d["disp_glass"] = cyl_y(DISP_GLASS_D, 0, 0, g0, g0 + DISP_T - 1.6)
    d["disp_pcb"] = cyl_y(DISP_PCB_D, 0, 0, g0 + DISP_T - 1.6, g0 + DISP_T).union(
        box(-9, 9, g0 + DISP_T - 1.6, g0 + DISP_T, 15, DISP_PCB_D / 2 + 8))
    yb = g0 + DISP_T
    d["disp_hdr"] = box(-DISP_ROW_W / 2, DISP_ROW_W / 2, yb, yb + HDR_STRIP, DISP_ROW_R - 1.3, DISP_ROW_R + 1.3)
    d["disp_wires"] = box(-DISP_ROW_W / 2, DISP_ROW_W / 2, yb + HDR_STRIP, yb + HDR_STRIP + HDR_BACK,
                          DISP_ROW_R - 2, DISP_ROW_R + 2)
    for name, sv in SENS.items():
        sx, y0, y1 = sv["side"], sv["y1"] - sv["L"], sv["y1"]
        xb = FIN_X - FOAM                                   # board back face (|x|)
        def bx(a, b):
            return (a, b) if sx > 0 else (-b, -a)
        d[name] = box(*bx(xb - 1.6, xb), y0, y1, sv["zc"] - sv["H"] / 2, sv["zc"] + sv["H"] / 2)
        row = sv["pins"] * 2.54
        d[name + "_hdr"] = box(*bx(xb, xb + HDR_STRIP + HDR_BACK), y0 + HDR_EDGE, y0 + HDR_EDGE + 2.54,
                               sv["zc"] - row / 2, sv["zc"] + row / 2)
    return d


def vol(a, b):
    try:
        return a.intersect(b).val().Volume()
    except Exception:
        return 0.0


def export(shape, name):
    cq.exporters.export(shape, str(OUT / f"{name}.stl"), tolerance=0.05, angularTolerance=0.1)


def to_bed(shape):
    bb = shape.val().BoundingBox()
    return shape.translate((-bb.xmin, -bb.ymin, -bb.zmin))


if __name__ == "__main__":
    shell, chassis, clamp = make_shell(), make_chassis(), clamp_in_place()
    print(f"outer: {2 * RO:.0f} W x {LEN + CAP:.0f} D x {RO - ZFLAT:.0f} H mm")

    bad = 0
    pairs = [("chassis", chassis, "shell", shell), ("clamp", clamp, "shell", shell), ("clamp", clamp, "chassis", chassis)]
    for name, dm in dummies().items():
        pairs += [(name, dm, "shell", shell), (name, dm, "chassis", chassis), (name, dm, "clamp", clamp)]
    for an, a, bn, b in pairs:
        v = vol(a, b)
        if v > 0.05:
            bad += 1
            print(f"  COLLISION {an} x {bn}: {v:.2f} mm3")
    esp = dummies()["esp_pcb"].union(dummies()["esp_usb"])
    for dx, dy, dz in ((0, -1, 0), (0, 1, 0), (-1, 0, 0), (1, 0, 0), (0, 0, -1), (0, 0, 1)):
        moved = esp.translate((dx, dy, dz))
        held = vol(moved, chassis) > 0.01
        print(f"  ESP32 nudge {dx:+} {dy:+} {dz:+}: {'held' if held else 'FREE'}")
    # chassis must slide out straight backwards
    stuck = [t for t in (1, 3, 10, 25, 45, 60) if vol(chassis.translate((0, t, 0)), shell) > 0.05]
    print("  chassis slides out:", "yes" if not stuck else f"NO, hits at {stuck} mm")
    print("fit check:", "OK" if bad == 0 else f"{bad} collisions")

    # print orientations
    export(to_bed(shell.rotate((0, 0, 0), (1, 0, 0), 90)), "airSensor_shell")         # lens face down
    export(to_bed(chassis.rotate((0, 0, 0), (1, 0, 0), -90)), "airSensor_chassis")    # cap face down
    export(make_clamp(), "airSensor_clamp")

    # assembly (use orientation, flat on z = 0) + exploded view
    lift = (RO, 0, -ZFLAT)
    asm = shell.union(chassis).union(clamp)
    for dm in dummies().values():
        asm = asm.union(dm)
    export(asm.translate(lift), "airSensor_assembly")
