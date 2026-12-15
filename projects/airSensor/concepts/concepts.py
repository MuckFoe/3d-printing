"""Four rough enclosure concepts for the air sensor (no breadboard, soldered wires).

Not printable parts yet - just enough shape to compare. Each concept writes
concept_<X>_case.stl plus coloured dummy electronics (concept_<X>_<part>.stl,
for the renders). Units mm, Z up, front faces -Y.

  A  slim tower          sensors in a bottom chamber, display high, USB on the right side
  B  puck on a foot      display + ESP32 in a round puck, sensors in the vented foot
  C  desk wedge          display leans back 25 deg, sensors in a vented side wing
  D  wall mount          slim plate, display high, sensors in a vented chin
  E  tube                screen-only front, all vents in the back cap, flat underside for a shelf

Run:  .venv/bin/python projects/airSensor/concepts/concepts.py
"""
import math
from pathlib import Path

import cadquery as cq

OUT = Path(__file__).parent
T = 2.0                                   # wall
ESP = (51.5, 28.3, 1.6)                   # L x W x T
DISP_PCB, DISP_GLASS, WIN = 39.0, 36.0, 33.8
SA, SB = (15.0, 15.0), (25.0, 21.0)       # AHT20+BMP280, ENS160+AHT21
SLOT = 2.0


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def rbox(x0, x1, y0, y1, z0, z1, r):
    """Box with rounded vertical edges."""
    sk = cq.Sketch().rect(x1 - x0, y1 - y0).vertices().fillet(r)
    return cq.Workplane("XY").workplane(offset=z0).center((x0 + x1) / 2, (y0 + y1) / 2).placeSketch(sk).extrude(z1 - z0)


def rbox_y(x0, x1, y0, y1, z0, z1, r):
    """Box with rounded edges running along Y (front view corners rounded)."""
    sk = cq.Sketch().rect(x1 - x0, z1 - z0).vertices().fillet(r)
    return cq.Workplane("XZ").workplane(offset=-y0).center((x0 + x1) / 2, (z0 + z1) / 2).placeSketch(sk).extrude(-(y1 - y0))


def cyl_y(d, x, z, y0, y1):
    return cq.Workplane("XZ").workplane(offset=-y0).center(x, z).circle(d / 2).extrude(-(y1 - y0))


def slots(plane, centers, length, angle, cut_from, depth):
    """Rounded slots cut through a wall. plane: 'XZ' (front/back), 'YZ' (sides), 'XY' (top/bottom)."""
    out = None
    for c in centers:
        wp = cq.Workplane(plane).workplane(offset=cut_from).center(*c).slot2D(length, SLOT, angle=angle).extrude(depth)
        out = wp if out is None else out.union(wp)
    return out


# ---------- dummy electronics (placed via a transform) ----------
def esp32(usb_dir="+x"):
    """ESP32 lying in XY, components up (+z), pins down. USB end at +x. Origin = PCB centre bottom."""
    L, W, t = ESP
    parts = {
        "esp": box(-L / 2, L / 2, -W / 2, W / 2, 0, t)
        .union(box(L / 2 - 7.5, L / 2 + 1, -4.5, 4.5, t, t + 3.3))           # USB-C
        .union(box(-L / 2, -L / 2 + 25.5, -9, 9, t, t + 3.2)),              # module
        "pins": box(-L / 2 + 5.4, L / 2 - 7, -12.7 - 1.27, -12.7 + 1.27, -8.5, 0)
        .union(box(-L / 2 + 5.4, L / 2 - 7, 12.7 - 1.27, 12.7 + 1.27, -8.5, 0)),
    }
    return parts


def display():
    """Round display facing -Y, glass front at y=0, centre at x=z=0. Header tab points -z (down)."""
    return {
        "glass": cyl_y(DISP_GLASS, 0, 0, 0, 2.9),
        "dpcb": cyl_y(DISP_PCB, 0, 0, 2.9, 4.5).union(box(-9, 9, 2.9, 4.5, -DISP_PCB / 2 - 8, -15)),
    }


def sensor(size, color_key, pin=8.4):
    """Board in XZ facing -Y (chips toward y<0), at origin centre, header pins (or soldered wire stubs) +y."""
    w, h = size
    return {color_key: box(-w / 2, w / 2, 0, 1.6, -h / 2, h / 2).union(box(-w / 2 + 1, -w / 2 + 3.5, 1.6, 1.6 + pin, -h / 2 + 1, h / 2 - 1))}


def place(parts, loc):
    return {k: v.val().moved(loc) if hasattr(v, "val") else v.moved(loc) for k, v in parts.items()}


def merge(into, parts):
    for k, v in parts.items():
        v = cq.Workplane().add(v) if not isinstance(v, cq.Workplane) else v
        into[k] = into[k].union(v) if k in into else v


def L(x=0, y=0, z=0, rx=0, ry=0, rz=0):
    loc = cq.Location(cq.Vector(x, y, z))
    rot = cq.Location(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), rz) * cq.Location(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), ry) \
        * cq.Location(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), rx)
    return loc * rot


def display_window(case, x, z, y_front, wall=T):
    """Chamfered round window + collar on the inside."""
    cone = cq.Solid.makeCone(WIN / 2 + wall, WIN / 2, wall, pnt=cq.Vector(x, y_front, z), dir=cq.Vector(0, 1, 0))
    case = case.cut(cq.Workplane().add(cone)).cut(cyl_y(WIN, x, z, y_front - 1, y_front + wall + 1))
    collar = cyl_y(DISP_PCB + 4.2, x, z, y_front + wall, y_front + wall + 4.5).cut(
        cyl_y(DISP_PCB + 1, x, z, y_front, y_front + wall + 6)).cut(
        box(x - 11, x + 11, y_front, y_front + 10, z - 40, z))          # gap for the header tab (down)
    return case.union(collar)


# ======================================================================
def concept_a():
    """Slim tower 58 x 40 x 95 (+3 feet)."""
    W, D, H, F = 58.0, 40.0, 95.0, 3.0
    zdiv = F + 30.0
    case = rbox_y(0, W, 0, D, F, F + H, 6).cut(box(T, W - T, T, D - T, F + T, F + H - T))
    case = case.union(box(T, W - T, T, D - T, zdiv, zdiv + T))                       # divider
    case = case.cut(box(W - T - 8, W - T, D - T - 6, D - T, zdiv - 1, zdiv + T + 1))  # wire notch
    for x0 in (6, W - 12):
        case = case.union(box(x0, x0 + 6, 2, D - 2, 0, F + 1))                       # feet rails
    case = case.union(box(29, 31, T, 22, F + T, zdiv))                               # baffle A | B
    # front grille, side slots, top vents
    case = case.cut(slots("XZ", [(W / 2, F + 8 + 4 * i) for i in range(5)], W - 14, 0, 1, -(T + 2)))
    case = case.cut(slots("YZ", [(D / 2, F + 9 + 5 * i) for i in range(4)], D - 14, 0, -1, T + 2))
    case = case.cut(slots("YZ", [(D / 2, F + 9 + 5 * i) for i in range(4)], D - 14, 0, W - T - 1, T + 2))
    case = case.cut(slots("XY", [(W / 2 - 15 + 6 * i, D / 2) for i in range(6)], D - 14, 90, F + H - T - 1, T + 2))
    zd = F + 68.0
    case = display_window(case, W / 2, zd, 0)
    case = case.cut(rbox_y(W - T - 1, W + 1, 6, 15, zd - 22, zd - 13, 1.5))          # USB-C, right side
    parts = {"case": case}
    merge(parts, place(display(), L(W / 2, T, zd)))
    merge(parts, place(esp32(), L(W / 2 + 1.5, 13.0, zd - 17.5, rx=90)))            # PCB upright behind display
    merge(parts, place(sensor(SA, "sa"), L(16, T + 3, F + 14)))
    merge(parts, place(sensor(SB, "sb"), L(W - T - 3, 24, F + 17, rz=90)))           # on the right wall
    return parts, (W, D, H + F)


def concept_b():
    """Round puck (O66 x 30) on a hollow neck and a vented sensor foot."""
    R, PD = 33.0, 30.0
    FW, FD, FH = 64.0, 46.0, 26.0
    zc = FH + 12 + R
    yc0 = (FD - PD) / 2                                       # puck front y
    puck = cyl_y(2 * R, FW / 2, zc, yc0, yc0 + PD).cut(cyl_y(2 * R - 2 * T, FW / 2, zc, yc0 + T, yc0 + PD - T))
    puck = display_window(puck, FW / 2, zc, yc0)
    neck = rbox(FW / 2 - 10, FW / 2 + 10, FD / 2 - 7, FD / 2 + 7, FH - 1, zc - R + 3, 4).cut(
        rbox(FW / 2 - 8, FW / 2 + 8, FD / 2 - 5, FD / 2 + 5, FH - 2, zc - R + 4, 2.5))
    foot = rbox(0, FW, 0, FD, 0, FH, 8).cut(rbox(T, FW - T, T, FD - T, T, FH - T, 6))
    foot = foot.cut(rbox(FW / 2 - 8, FW / 2 + 8, FD / 2 - 5, FD / 2 + 5, FH - T - 1, FH + 1, 2.5))
    foot = foot.union(box(FW / 2 + 9, FW / 2 + 11, T, FD - T, T, FH - T))            # wall: cable channel | sensors
    foot = foot.cut(slots("XZ", [(FW / 2 - 6, 6 + 4 * i) for i in range(5)], FW - 34, 0, 1, -(T + 2)))
    foot = foot.cut(slots("YZ", [(FD / 2, 6 + 4 * i) for i in range(5)], FD - 18, 0, -1, T + 2))
    foot = foot.cut(rbox_y(FW / 2 + 13, FW / 2 + 25, FD - T - 1, FD + 1, 5, 12, 2))  # USB cable out the back
    case = puck.union(neck).union(foot)
    case = case.cut(slots("XY", [(FW / 2 - 12 + 6 * i, FD / 2) for i in range(5)], PD - 12, 90, zc + R - 4, 6))
    parts = {"case": case}
    merge(parts, place(display(), L(FW / 2, yc0 + T, zc)))
    merge(parts, place(esp32(), L(FW / 2, yc0 + 16, zc + 2, rx=90, ry=-90)))        # upright, USB down the neck
    merge(parts, place(sensor(SA, "sa"), L(10.5, T + 3, 12)))
    merge(parts, place(sensor(SB, "sb"), L(28, T + 3, 13)))
    return parts, (FW, FD, zc + R)


def concept_c():
    """Low wedge, display face leaning back 25 deg; sensors in a vented side wing."""
    W, D, H, LEAN = 70.0, 62.0, 52.0, 25.0
    WW, WH = 34.0, 26.0                                       # sensor wing (right)
    dy = H * math.tan(math.radians(LEAN))
    prof = [(0, 0), (D, 0), (D, H), (dy, H)]
    body = cq.Workplane("YZ").polyline(prof).close().extrude(W)
    inner = cq.Workplane("YZ").workplane(offset=T).polyline(
        [(T / math.cos(math.radians(LEAN)) + 1, T), (D - T, T), (D - T, H - T), (dy + T * 0.6, H - T)]).close().extrude(W - 2 * T)
    case = body.cut(inner)
    # display on the sloped face: build in a local frame then rotate
    s = H / math.cos(math.radians(LEAN))
    ux, uy = math.sin(math.radians(LEAN)), math.cos(math.radians(LEAN))     # along slope (y, z)
    yc, zc = 0.55 * s * ux, 0.55 * s * uy
    win = cq.Workplane().add(cq.Solid.makeCylinder(WIN / 2, 10, pnt=cq.Vector(W / 2, yc - 5 * uy, zc + 5 * ux),
                                                   dir=cq.Vector(0, uy, -ux)))
    case = case.cut(win)
    # wing
    wing = rbox(W - 6, W + WW, 14, D - 4, 0, WH, 6).cut(rbox(W, W + WW - T, 14 + T, D - 4 - T, T, WH - T, 4))
    case = case.union(wing)
    case = case.cut(slots("YZ", [((D) / 2, 6 + 4.5 * i) for i in range(4)], D - 26, 0, W + WW - T - 1, T + 2))
    case = case.cut(slots("XY", [(W + 6 + 5 * i, D / 2) for i in range(5)], D - 26, 90, WH - T - 1, T + 2))
    case = case.cut(slots("XZ", [(W + WW / 2 - 2, 6 + 4.5 * i) for i in range(4)], WW - 12, 0, -13, -(T + 2)))
    case = case.cut(slots("XY", [(W / 2 - 15 + 6 * i, D - 15) for i in range(6)], 18, 90, H - T - 1, T + 2))
    case = case.cut(rbox_y(W / 2 + 8, W / 2 + 20, D - T - 1, D + 1, 6, 13, 2))       # USB-C, back
    parts = {"case": case}
    d = display()
    for k, v in d.items():
        merge(parts, {k: v.val().moved(L(W / 2, 0, 0)).moved(
            cq.Location(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -LEAN)).moved(L(0, yc + T * uy * 0 + 2 * uy, zc - 2 * ux))})
    merge(parts, place(esp32(), L(W / 2 - 4, D - 20, T + 9, rz=0)))
    merge(parts, place(sensor(SA, "sa"), L(W + 8, 30, 13, rz=90)))
    merge(parts, place(sensor(SB, "sb"), L(W + WW - T - 3, 30, 13, rz=-90)))
    return parts, (W + WW, D, H)


def concept_d():
    """Wall mount 60 x 110 x 26, sensors in a vented chin."""
    W, D, H = 60.0, 26.0, 110.0
    zdiv = 30.0
    case = rbox_y(0, W, 0, D, 0, H, 8).cut(box(T, W - T, T, D - T, T, H - T))
    case = case.union(box(T, W - T, T, D - T, zdiv, zdiv + T))
    case = case.cut(box(W - T - 10, W - T, D - T - 6, D - T, zdiv - 1, zdiv + T + 1))   # cable notch at the back
    case = case.cut(slots("XZ", [(W / 2, 7 + 4 * i) for i in range(5)], W - 16, 0, 1, -(T + 2)))
    case = case.cut(slots("XY", [(W / 2 - 18 + 6 * i, D / 2) for i in range(7)], D - 12, 90, -1, T + 2))
    case = case.cut(slots("XY", [(W / 2 - 15 + 6 * i, D / 2) for i in range(6)], D - 12, 90, H - T - 1, T + 2))
    case = case.cut(slots("YZ", [(D / 2, 8 + 5 * i) for i in range(4)], D - 12, 0, -1, T + 2))
    case = case.cut(slots("YZ", [(D / 2, 8 + 5 * i) for i in range(4)], D - 12, 0, W - T - 1, T + 2))
    zd = 78.0
    case = display_window(case, W / 2, zd, 0)
    case = case.cut(rbox(W - 20, W - 8, D - 9, D - 2, -1, T + 1, 2))                  # USB-C cable out the bottom
    # keyholes on the back
    for x in (12, W - 12):
        kh = cq.Workplane("XZ").workplane(offset=-(D - T - 1)).center(x, H - 18).circle(4).extrude(-(T + 2)).union(
            cq.Workplane("XZ").workplane(offset=-(D - T - 1)).center(x, H - 14).slot2D(8, 4, 90).extrude(-(T + 2)))
        case = case.cut(kh)
    parts = {"case": case}
    merge(parts, place(display(), L(W / 2, T, zd)))
    merge(parts, place(esp32(), L(W / 2, 11.5, 64, rx=90, ry=-90)))
    merge(parts, place(sensor(SA, "sa"), L(14, T + 3, 14)))
    merge(parts, place(sensor(SB, "sb"), L(W - 18, T + 3, 17)))
    return parts, (W, D, H)


def concept_e():
    """Tube lying on its side: front = screen in a tapered 'lens', every vent in the back cap.

    Axis along Y. Upper half: ESP32 lying flat, USB-C out of the back cap.
    Lower half, rear 38 mm: sensor pocket split by a baffle - AHT20 left, ENS160
    right, boards standing along the axis with chips facing the baffle.
    A flat underside lets it sit on a shelf without rolling.
    """
    RO, RI = 35.0, 33.0                 # tube outer / inner radius
    LEN = 66.0                          # tube length (front face -> back opening)
    FR, TAPER = 27.0, 8.0               # front face radius, 45 deg taper length
    ZFLAT = -32.0                       # flat underside
    ZDIV = -5.0                         # divider top (ESP chamber above, sensors below)
    POCKET = 38.0                       # sensor pocket length from the back
    CAP = 2.5
    ESP_Z = 10.0                        # ESP32 PCB bottom

    def clip(s, zmin):
        return s.intersect(box(-50, 50, -10, LEN + 10, zmin, 50))

    outer = cq.Workplane().add(cq.Solid.makeCone(FR, RO, TAPER, pnt=cq.Vector(0, 0, 0), dir=cq.Vector(0, 1, 0))) \
        .union(cyl_y(2 * RO, 0, 0, TAPER, LEN))
    inner = cq.Workplane().add(cq.Solid.makeCone(FR - 0.8, RI, TAPER - 0.8, pnt=cq.Vector(0, T, 0), dir=cq.Vector(0, 1, 0))) \
        .union(cyl_y(2 * RI, 0, 0, TAPER + T - 0.8, LEN + 1))
    case = clip(outer, ZFLAT).cut(clip(inner, ZFLAT + T))
    case = display_window(case, 0, 0, 0)

    # divider (full length behind the display) + pocket front wall + baffle
    case = case.union(clip(cyl_y(2 * RI + 1, 0, 0, 14, LEN), -50).intersect(box(-40, 40, 14, LEN, ZDIV - T, ZDIV)))
    case = case.union(cyl_y(2 * RI + 1, 0, 0, LEN - POCKET - T, LEN - POCKET).intersect(box(-40, 40, -50, 50, -50, ZDIV)))
    case = case.union(box(-1, 1, LEN - POCKET, LEN, ZFLAT, ZDIV))
    for sx in (-1, 1):                                                   # wire notches, one per sensor
        case = case.cut(box(sx * 8 - 3, sx * 8 + 3, LEN - POCKET + 2, LEN - POCKET + 8, ZDIV - T - 1, ZDIV + 1))

    # back cap with all the vents
    cap = clip(cyl_y(2 * RO, 0, 0, LEN, LEN + CAP), ZFLAT)
    cap = cap.union(clip(cyl_y(2 * RI - 0.6, 0, 0, LEN - 3, LEN), ZFLAT + T + 0.3)
                    .cut(cyl_y(2 * RI - 3, 0, 0, LEN - 4, LEN)))               # locating lip
    usb_z = ESP_Z + ESP[2] + 1.65
    cap = cap.cut(rbox_y(-6.5, 6.5, LEN - 4, LEN + CAP + 1, usb_z - 4, usb_z + 4, 2))
    vents = []
    for z in (20.0, 24.5, 29.0):                                         # ESP exhaust, top
        half = math.sqrt(RI ** 2 - z ** 2) - 4
        vents.append((0, z, 2 * half))
    for z in (1.0, 5.5):                                                 # beside the USB port
        for sx in (-1, 1):
            vents.append((sx * 20, z, 14))
    for z in (-10.0, -14.5, -19.0, -23.5, -28.0 + 0.5):                  # sensor pocket, split by the baffle
        half = math.sqrt(RI ** 2 - z ** 2) - 4
        for sx in (-1, 1):
            vents.append((sx * (3 + (half - 3) / 2), z, half - 3))
    for x, z, ln in vents:
        if ln > SLOT + 1:
            cap = cap.cut(cq.Workplane("XZ").workplane(offset=-(LEN - 5)).center(x, z)
                          .slot2D(ln, SLOT).extrude(-(CAP + 6)))
    case = case.union(cap)

    parts = {"case": case}
    merge(parts, place(display(), L(0, T, 0)))
    merge(parts, place(esp32(), L(0, LEN - ESP[0] / 2, ESP_Z, rz=90)))
    yc = LEN - 4 - 12.5
    # wires soldered straight to the sensor pads (no header pins): 4 mm stubs
    merge(parts, place(sensor(SA, "sa", 4), L(-13, yc + 5, -17, rz=90)))
    merge(parts, place(sensor(SB, "sb", 4), L(13, yc, -17.6, rz=-90)))
    # sit it on the shelf: flat at z = 0
    for k in parts:
        parts[k] = parts[k].translate((RO, 0, -ZFLAT))
    return parts, (2 * RO, LEN + CAP, RO - ZFLAT)


CONCEPTS = {"A": concept_a, "B": concept_b, "C": concept_c, "D": concept_d, "E": concept_e}

if __name__ == "__main__":
    import sys
    for key, fn in ((k, CONCEPTS[k]) for k in (sys.argv[1:] or CONCEPTS)):
        parts, size = fn()
        print(f"concept {key}: {size[0]:.0f} x {size[1]:.0f} x {size[2]:.0f} mm")
        hits = {n: parts["case"].intersect(v).val().Volume() for n, v in parts.items() if n != "case"}
        print("   collisions:", {n: round(v, 1) for n, v in hits.items() if v > 0.05} or "none")
        for name, shape in parts.items():
            cq.exporters.export(shape, str(OUT / f"concept_{key}_{name}.stl"), tolerance=0.05, angularTolerance=0.1)
