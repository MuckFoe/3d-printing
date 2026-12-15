"""Stackable homelab rack (CadQuery).

One tray per device, all with the same 230 x 198 mm footprint. Four corner
posts carry the tray above: pegs on top of each post drop into sockets under
the next tray, so the stack self-aligns and the load goes post-on-post.
Every device is pushed against a REAR stop, so all network ports end up in one
plane at the back - that is what makes the stiff 18 cm patch cables work.

Stack, bottom -> top (see DESIGN.md for the cabling plan):
  1  Dell Wyse 5070 (slim)
  2  HUB: Mac mini (left) + D-Link DGS-105GL standing upright (right)
  3  Lenovo M900 Tiny A
  4  Lenovo M900 Tiny B
  5  FRITZ!Box 7530 AX   (top - nothing metal above the WiFi; tall guides grip its shell)
  6  cap with the hedgehog icon (igel_icon.png) cut through
Plus a caddy for the 3 laptop-style power bricks that stands next to the stack.

Prints: floor on the bed, posts up, no supports. Use PETG/ASA near warm PCs.
Run:  .venv/bin/python projects/homelab_rack/homelab_rack.py
"""
import math
from pathlib import Path

import cadquery as cq

OUT = Path(__file__).parent

# ---------- devices: W x D x H as they lie in the rack (mm) ----------
DEV = {
    "wyse":   (184.0, 184.0, 35.6),
    "mac":    (127.0, 127.0, 50.0),
    "m900":   (179.0, 183.0, 34.5),
    "fritz":  (208.0, 152.0, 45.0),   # AVM business sheet 208 x 150 x 37; consumer page says 200 x 152 x 45 - 200 did NOT fit
    "switch": (100.0, 64.0, 24.0),   # stands upright in the hub tray: 24 wide, 64 deep, 100 tall
}
BRICK = (105.0, 44.0, 28.5)         # power brick L x W x T (Lenovo Tiny 65 W) - measure yours

# ---------- tray frame ----------
IN_W = 206.0          # clear width between the side lips (FRITZ!Box 200 + 3 per side)
POST = 12.0           # square corner post
LIP_T, LIP_H = 4.0, 10.0   # side lips (also stiffen the floor like an L-beam)
FLOOR_T = 4.0
D = 198.0             # tray depth (front -> back)
STOP_Y = D - 3.0      # device backs end here -> common port plane
CLEAR_TOP = 3.0       # air gap between a device and the floor above
CORNER_R = 4.0
PEG_D, PEG_H, PEG_CH = 6.0, 4.0, 0.8
SOCKET_D, SOCKET_H = 6.6, 4.8       # 0.3 mm clearance per side
WIN_R = 6.0           # floor window corner radius
VELCRO = (22.0, 3.5)  # cable-tie / velcro slots in the rear band
TRUSS_T, TRUSS_M = 3.0, 5.0   # side truss wall thickness, member width
POCKET_GAP = 1.0      # clearance around each device in its pocket, per side
POCKET_H = 6.0        # pocket rim height above the floor

OUT_W = IN_W + 2 * POST              # 230
X_POST = IN_W / 2 + POST / 2         # post centre x (109)
POST_Y = (POST / 2, D - POST / 2)    # post centre y


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def rrect_prism(cx, cy, w, d, r, z0, h):
    sk = cq.Sketch().rect(w, d).vertices().fillet(r)
    return cq.Workplane().placeSketch(sk).extrude(h).translate((cx, cy, z0))


def tray(dev_h, extras=None, pegs=True):
    """Generic tray. Post height = device height + air gap."""
    post_h = FLOOR_T + dev_h + CLEAR_TOP          # = tier pitch
    t = rrect_prism(0, D / 2, OUT_W, D, CORNER_R, 0, FLOOR_T)

    # floor windows: 3 columns x 2 rows, leaving side bands, rails and front/rear bands
    xs = [(-91, -35), (-25, 25), (35, 91)]
    ys = [(16, 94), (104, 182)]
    for x0, x1 in xs:
        for y0, y1 in ys:
            t = t.cut(rrect_prism((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, WIN_R, -1, FLOOR_T + 2))

    # velcro slots in the rear band
    for sx in (-60, 60):
        t = t.cut(box(sx - VELCRO[0] / 2, sx + VELCRO[0] / 2, 188, 188 + VELCRO[1], -1, FLOOR_T + 1))

    # side lips
    for s in (-1, 1):
        x0 = s * IN_W / 2
        t = t.union(box(min(x0, x0 + s * LIP_T), max(x0, x0 + s * LIP_T), 0, D, 0, FLOOR_T + LIP_H))

    # corner posts (+ pegs on top, sockets underneath)
    for sx in (-1, 1):
        for py in POST_Y:
            px = sx * X_POST
            t = t.union(box(px - POST / 2, px + POST / 2, py - POST / 2, py + POST / 2, 0, post_h))
            if pegs:
                peg = (cq.Workplane().circle(PEG_D / 2).extrude(PEG_H)
                       .faces(">Z").edges().chamfer(PEG_CH).translate((px, py, post_h)))
                t = t.union(peg)
            # socket with a 0.8 mm lead-in cone at the mouth
            t = t.cut(cq.Workplane().circle(SOCKET_D / 2).extrude(SOCKET_H).translate((px, py, 0)))
            t = t.cut(cq.Workplane().add(cq.Solid.makeCone(SOCKET_D / 2 + 0.8, SOCKET_D / 2, 0.8))
                      .translate((px, py, -1e-3)))
    t = t.union(side_truss(post_h))
    if extras:
        t = extras(t)
    try:  # soften the outer vertical post edges
        t = t.edges("|Z").edges(cq.selectors.BoxSelector((-OUT_W, -1, 0.1), (OUT_W, D + 1, 1e3))) \
             .edges(">X or <X").fillet(1.0)
    except Exception:
        pass
    return t, post_h


def side_truss(post_h):
    """Side walls between front and rear posts with 45-degree diamond windows:
    stops the stack racking sideways, keeps air flowing, prints without supports."""
    y0, y1 = POST, D - POST
    z0, z1 = 6.0, post_h - 4.0
    hz = z1 - z0
    rows = max(1, round(hz / 45))
    a = (hz - (rows - 1) * TRUSS_M) / (2 * rows)        # half-diagonal of a diamond
    pitch = 2 * a + TRUSS_M * 2 ** 0.5
    n = int((y1 - y0 - TRUSS_M) // pitch)
    ys = [(y0 + y1) / 2 + (i - (n - 1) / 2) * pitch for i in range(n)]
    out = None
    for s in (-1, 1):
        xa, xb = sorted((s * OUT_W / 2, s * (OUT_W / 2 - TRUSS_T)))
        p = box(xa, xb, y0 - 0.01, y1 + 0.01, 0, post_h)
        for r in range(rows):
            zc = z0 + a + r * (2 * a + TRUSS_M)
            for yc in ys:
                dia = (cq.Workplane("YZ").polyline([(yc - a, zc), (yc, zc + a), (yc + a, zc), (yc, zc - a)])
                       .close().extrude(20).translate((xa - 5, 0, 0)))
                p = p.cut(dia)
        out = p if out is None else out.union(p)
    return out


def rear_stops(w, cx=0.0):
    """Two low blocks behind a device of width w: device back sits at STOP_Y."""
    def f(t):
        for s in (-1, 1):
            x = cx + s * (w / 2 - 14)
            t = t.union(box(x - 9, x + 9, STOP_Y, D, 0, FLOOR_T + 4))
        return t
    return f


def side_guides(w, d, cx=0.0, sides=(-1, 1), h=POCKET_H):
    """Rails left/right of a device (POCKET_GAP clearance) so it can't shift sideways."""
    def f(t):
        y1 = STOP_Y - 12
        y0 = STOP_Y - d + 12
        for s in sides:
            xi = cx + s * (w / 2 + POCKET_GAP)
            t = t.union(box(min(xi, xi + 3 * s), max(xi, xi + 3 * s), y0, y1, 0, FLOOR_T + h))
        return t
    return f


def front_stops(w, d, cx=0.0, h=POCKET_H - 1):
    """Floor cross-bar at the device's front edge + two stop blocks near its front
    corners (middle left free for buttons/USB). Device can't slide forward."""
    def f(t):
        yf = STOP_Y - d - POCKET_GAP
        t = t.union(box(-IN_W / 2, IN_W / 2, yf - 8, yf, 0, FLOOR_T))       # floor bar
        for s in (-1, 1):
            x = cx + s * (w / 2 - 16)
            t = t.union(box(x - 12, x + 12, yf - 3, yf, 0, FLOOR_T + h))
        return t
    return f


def pocket(name, cx=0.0, sides=(-1, 1), h=POCKET_H):
    """Four-sided pocket: rear stops, side rails, front stops."""
    w, d, _ = DEV[name]
    return chain(rear_stops(w, cx), side_guides(w, d, cx, sides, h), front_stops(w, d, cx, h - 1))


def chain(*fs):
    def f(t):
        for g in fs:
            t = g(t)
        return t
    return f


# ---------- hub tray: Mac mini + upright switch ----------
MAC_X = -IN_W / 2 + 2 + DEV["mac"][0] / 2      # Mac pushed to the left lip
SW_T, SW_D, SW_L = DEV["switch"][2], DEV["switch"][1], DEV["switch"][0]
SW_SLOT = SW_T + 0.8
SW_X0 = 67.0                                   # left inner face of the switch slot
CRADLE_T, CRADLE_H = 3.0, 45.0
MAC_POCKET_H = 12.0


def hub_extras(t):
    # Mac mini body sits a few mm above its round foot -> taller rails
    t = pocket("mac", MAC_X, h=MAC_POCKET_H)(t)
    y0 = STOP_Y - SW_D - 0.5
    x0, x1 = SW_X0, SW_X0 + SW_SLOT
    for xa, xb in ((x0 - CRADLE_T, x0), (x1, x1 + CRADLE_T)):
        wall = box(xa, xb, y0, D, 0, FLOOR_T + CRADLE_H)
        # velcro slot near the top to strap the switch upright
        wall = wall.cut(box(xa - 1, xb + 1, y0 + 20, y0 + 42, FLOOR_T + CRADLE_H - 10, FLOOR_T + CRADLE_H - 6))
        t = t.union(wall)
    t = t.union(box(x0 - CRADLE_T, x1 + CRADLE_T, y0 - 3, y0, 0, FLOOR_T + 10))       # front stop
    for xa, xb in ((x0, x0 + 1.5), (x1 - 1.5, x1)):                                     # rear tabs
        t = t.union(box(xa, xb, STOP_Y, D, 0, FLOOR_T + 6))
    return t



# ---------- FRITZ!Box tray ----------
# The 7530 AX is not a box: it stands on a dark base (~175 x 143 mm, 4 feet ~5 mm high) and
# its white shell overhangs that by 10-15 mm per side - the rear corners are round "rolls"
# (~33 mm dia.) floating 5-8 mm above the floor, the front lip sits 14-20 mm up.
# Low rails at the shell outline never touch it, so the box slid around. Instead tall
# guides catch the SHELL at its widest (1 mm play): rear corner posts at the rolls,
# side guides front + rear (mid-depth stays open for the side USB / TAE sockets),
# front stops at the lip corners. Rear port panel (|x| < 79) stays free.
# The shell is 208 wide, wider than IN_W (206): on this tray the side lips and the inner
# faces of the rear posts are trimmed back to the guide face (|x| = 105). The posts are only
# trimmed above FB_BASE_H + 4 (the narrow base passes below), so the peg sockets stay solid.
FB_GAP = 1.0
FB_REAR_H, FB_SIDE_H, FB_FRONT_H = 30.0, 26.0, 22.0   # above the tray floor
FB_BASE = (175.0, 143.0)   # dark base the box stands on
FB_BASE_H = 5.0            # shell overhang starts this high above the floor
X_WALL = OUT_W / 2 - TRUSS_T                           # inner face of the side truss (112)


def fritz_extras(t):
    w, d, _ = DEV["fritz"]
    xi = w / 2 + FB_GAP                                   # inner face of the side guides
    yf = STOP_Y - d - FB_GAP                              # front stop face
    big = 1e3
    for s in (-1, 1):
        def bx(x0, x1, y0, y1, h, z0=0.0):
            a, b = sorted((s * x0, s * x1))
            return box(a, b, y0, y1, z0, FLOOR_T + h)
        # make room for the shell: trim the lips between the posts, notch the rear posts
        t = t.cut(bx(IN_W / 2 - 1, xi, POST, D - POST, big, FLOOR_T))
        t = t.cut(bx(IN_W / 2 - 1, xi, D - POST - 1, D + 1, big, FLOOR_T + FB_BASE_H - 1))
        # rear: back stop behind each roll + side guide up to the (notched) post
        t = t.union(bx(82, IN_W / 2 + 0.5, STOP_Y, D, FB_REAR_H))
        t = t.union(bx(xi, X_WALL + 0.5, STOP_Y - 40, D - POST, FB_REAR_H))
        # front: side guide + stop in front of the lip corner
        t = t.union(bx(xi, X_WALL + 0.5, yf, yf + 32, FB_SIDE_H))
        t = t.union(bx(62, X_WALL + 0.5, yf - 4, yf, FB_FRONT_H))
    return t


def fritz_dummy(z):
    """Base on the floor + overhanging shell above it (the real shape, for the fit checks)."""
    w, d, h = DEV["fritz"]
    bw, bd = FB_BASE
    yc = STOP_Y - d / 2
    base = box(-bw / 2, bw / 2, yc - bd / 2, yc + bd / 2, z, z + FB_BASE_H)
    return base.union(device_block("fritz", 0, z + FB_BASE_H, h=h - FB_BASE_H))


TIERS = [  # (name, device height, extras)
    ("wyse",  DEV["wyse"][2],  pocket("wyse")),
    ("hub",   SW_L,            hub_extras),
    ("m900",  DEV["m900"][2],  pocket("m900")),
    ("m900",  DEV["m900"][2],  None),   # second M900 = same STL, printed twice
    ("fritz", DEV["fritz"][2], fritz_extras),
]


# ---------- top cap with a hedgehog window over the FRITZ!Box LEDs ----------
CAP_T = 3.0            # plate
CAP_RIM = (4.0, 9.0)   # perimeter rim width, height (stiffens the 230 mm span)
CAP_BOSS_H = 9.0       # corner blocks that hold the sockets
VENT_Y, VENT_L = 172.0, 30.0   # vent slots over the box's rear (centre y, length)
IGEL_W = 120.0         # hedgehog icon width on the cap (mm)
IGEL_PNG = OUT / "igel_icon.png"     # black line art on white; only the black lines are cut out
IGEL_BRIDGE = 1.8      # bridges across closed lines so no inner piece falls out (mm)
IGEL_UP = 4            # upsampling of the icon before tracing (smoother edges)


def _rdp(pts, eps):
    """Ramer-Douglas-Peucker polyline simplification."""
    import numpy as np
    if len(pts) < 3:
        return pts
    a, b = pts[0], pts[-1]
    ab = b - a
    n = np.hypot(*ab)
    d = (np.abs(ab[0] * (pts[:, 1] - a[1]) - ab[1] * (pts[:, 0] - a[0])) / n) if n > 1e-9 \
        else np.hypot(*(pts - a).T)
    i = int(np.argmax(d))
    if d[i] > eps:
        return np.vstack([_rdp(pts[:i + 1], eps)[:-1], _rdp(pts[i:], eps)])
    return np.vstack([a, b])


def igel_cutouts(width=IGEL_W, depth=10.0):
    """Trace the black lines of IGEL_PNG into solids (centred on 0,0, z 0..depth).
    Lines that enclose plate (body, head, ear, legs) would drop those pieces out,
    so thin bridges are added: each enclosed piece gets 1-3 of them."""
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    import contourpy
    im = Image.open(IGEL_PNG).convert("L")
    im = im.resize((im.width * IGEL_UP, im.height * IGEL_UP), Image.BICUBIC)
    dark = 1.0 - np.asarray(im, float) / 255.0
    line = dark > 0.5
    rows, cols = np.nonzero(line)
    mm = width / (cols.max() - cols.min() + 1)                 # mm per pixel
    cy, cx = (rows.min() + rows.max()) / 2, (cols.min() + cols.max()) / 2

    lab, n = ndimage.label(~line)                              # 4-connected: corner touches don't count
    border = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]).tolist()) - {0}
    anchored = np.isin(lab, list(border))
    bridges = np.zeros_like(line)
    yy, xx = np.mgrid[0:line.shape[0], 0:line.shape[1]]
    todo = [k for k in range(1, n + 1) if k not in border]
    while todo:
        dist, (iy, ix) = ndimage.distance_transform_edt(~anchored, return_indices=True)
        k = min(todo, key=lambda k: dist[lab == k].min())      # closest piece first
        piece = lab == k
        area = piece.sum() * mm * mm
        nb = 3 if area > 600 else 2 if area > 60 else 1
        avail = piece.copy()
        for _ in range(nb):
            dd = np.where(avail, dist, np.inf)
            p = np.unravel_index(np.argmin(dd), dd.shape)
            q = (iy[p], ix[p])
            v = np.subtract(q, p, dtype=float)
            L = np.hypot(*v) or 1.0
            u = v / L
            t = np.clip((yy - p[0]) * u[0] + (xx - p[1]) * u[1], -2, L + 2)
            dseg = np.hypot(yy - (p[0] + t * u[0]), xx - (p[1] + t * u[1]))
            bridges |= dseg <= IGEL_BRIDGE / mm / 2
            avail &= np.hypot(yy - p[0], xx - p[1]) > (np.sqrt(area) / 1.6) / mm   # spread them out
            if not avail.any():
                break
        anchored |= piece
        todo.remove(k)

    cut = ndimage.gaussian_filter((line & ~bridges).astype(float), 1.0)
    polys, offs = contourpy.contour_generator(z=cut, fill_type="OuterOffset").filled(0.5, 2.0)
    to_mm = lambda a: np.c_[(a[:, 0] - cx) * mm, -(a[:, 1] - cy) * mm]
    out = None
    for pts, off in zip(polys, offs):
        solid = None
        for j in range(len(off) - 1):
            r = _rdp(to_mm(pts[off[j]:off[j + 1]]), 0.06)
            if len(r) < 4:
                continue
            w = cq.Workplane().polyline([tuple(x) for x in r[:-1]]).close().extrude(depth)
            solid = w if solid is None else solid.cut(w)
        if solid is not None:
            out = solid if out is None else out.union(solid)
    return out


def cap():
    c = rrect_prism(0, D / 2, OUT_W, D, CORNER_R, 0, CAP_T)
    rw, rh = CAP_RIM
    ring = rrect_prism(0, D / 2, OUT_W, D, CORNER_R, 0, rh).cut(
        rrect_prism(0, D / 2, OUT_W - 2 * rw, D - 2 * rw, 1, -1, rh + 2))
    c = c.union(ring)
    for sx in (-1, 1):
        for py in POST_Y:
            px = sx * X_POST
            c = c.union(box(px - POST / 2, px + POST / 2, py - POST / 2, py + POST / 2, 0, CAP_BOSS_H))
            c = c.cut(cq.Workplane().circle(SOCKET_D / 2).extrude(SOCKET_H).translate((px, py, 0)))
            c = c.cut(cq.Workplane().add(cq.Solid.makeCone(SOCKET_D / 2 + 0.8, SOCKET_D / 2, 0.8))
                      .translate((px, py, -1e-3)))
    # hedgehog line art, turned 180 deg and centred in the free area between the front rim
    # and the vent slots: only its black lines are cut through
    y_mid = (CAP_RIM[0] + VENT_Y - VENT_L / 2) / 2
    c = c.cut(igel_cutouts(IGEL_W, CAP_T + 2).rotate((0, 0, 0), (0, 0, 1), 180).translate((0, y_mid, -1)))
    # vent slots over the rear half (the box breathes upwards)
    for i in range(-6, 7):
        x = i * 14.0
        c = c.cut(rrect_prism(x, VENT_Y, 6, VENT_L, 2.9, -1, CAP_T + 2))
    return c


# ---------- power-brick caddy ----------
N_SLOTS = 4                      # 3 bricks + 1 spare
SLOT_W = BRICK[2] + 1.5          # brick stands on its long edge
WALL, BASE = 2.4, 2.4
SLOT_L = BRICK[0] + 3.0
CAD_H = 32.0                     # side walls hold the lower ~70 % of a 44 mm tall brick
END_H, NOTCH_W = 14.0, 14.0


def caddy():
    w = N_SLOTS * SLOT_W + (N_SLOTS + 1) * WALL
    l = SLOT_L + 2 * WALL
    c = rrect_prism(0, 0, w, l, 3, 0, CAD_H)
    x = -w / 2 + WALL
    for _ in range(N_SLOTS):
        c = c.cut(box(x, x + SLOT_W, -SLOT_L / 2, SLOT_L / 2, BASE, CAD_H + 1))
        # lower the end walls to END_H and cut a cable notch in each end
        for ys in (-1, 1):
            y0 = ys * (SLOT_L / 2)
            ya, yb = sorted((y0, y0 + ys * (WALL + 1)))
            c = c.cut(box(x, x + SLOT_W, ya, yb, END_H, CAD_H + 1))
            c = c.cut(box(x + SLOT_W / 2 - NOTCH_W / 2, x + SLOT_W / 2 + NOTCH_W / 2, ya, yb, BASE + 3, CAD_H + 1))
        # vent/finger slot in the floor
        c = c.cut(rrect_prism(x + SLOT_W / 2, 0, SLOT_W - 10, SLOT_L - 30, 4, -1, BASE + 2))
        x += SLOT_W + WALL
    return c


# ---------- build ----------
def export(shape, name):
    cq.exporters.export(shape, str(OUT / f"{name}.stl"), tolerance=0.05, angularTolerance=0.1)


def device_block(name, cx, z, w=None, d=None, h=None):
    W, Dd, H = DEV[name]
    w, d, h = w or W, d or Dd, h or H
    return box(cx - w / 2, cx + w / 2, STOP_Y - d, STOP_Y, z, z + h)


if __name__ == "__main__":
    built, z, assembly, report = {}, 0.0, cq.Assembly(), []
    stack = []
    for name, h, ex in TIERS:
        if name not in built:
            built[name] = tray(h, ex)
            export(built[name][0], f"homelab_tray_{name}")
        t, pitch = built[name]
        stack.append((name, z, t, pitch))
        z += pitch
    total_h = z
    top = cap()
    export(top, "homelab_cap")
    stack.append(("cap", z, top, 0.0))
    cad = caddy()
    export(cad, "homelab_brick_caddy")

    # assembly preview: trays + device dummies + caddy next to the stack
    asm = None
    devices = []
    for name, z0, t, pitch in stack:
        placed = t.translate((0, 0, z0))
        asm = placed if asm is None else asm.union(placed, clean=False)
        zf = z0 + FLOOR_T
        if name == "cap":
            continue
        if name == "hub":
            devices.append(("mac", device_block("mac", MAC_X, zf)))
            sx = SW_X0 + SW_SLOT / 2
            devices.append(("switch", box(sx - SW_T / 2, sx + SW_T / 2, STOP_Y - SW_D, STOP_Y, zf, zf + SW_L)))
        elif name == "fritz":
            devices.append((name, fritz_dummy(zf)))
        else:
            devices.append((name, device_block(name, 0, zf)))
    # fit checks: devices must not touch any tray; pegs must not touch the tray above
    for dn, blk in devices:
        for name, z0, t, _ in stack:
            v = blk.intersect(t.translate((0, 0, z0))).val().Volume()
            assert v < 1e-3, f"{dn} collides with {name} tray ({v:.2f} mm3)"
    # slide test: nudged 2 mm in any direction, every device must hit its pocket
    for dn, blk in devices:
        for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            moved = blk.translate((dx, dy, 0))
            hit = sum(moved.intersect(t.translate((0, 0, z0))).val().Volume() for _, z0, t, _ in stack)
            assert hit > 1, f"{dn} can slide {dx:+},{dy:+} mm"
    print("slide test: every device is held in x and y (2 mm nudge always hits a stop)")
    for (n0, z0, t0, _), (n1, z1, t1, _) in zip(stack, stack[1:]):
        v = t0.translate((0, 0, z0)).intersect(t1.translate((0, 0, z1))).val().Volume()
        assert v < 1e-3, f"{n0}/{n1} trays overlap ({v:.2f} mm3)"
    print("fit check: devices and stacked trays collide 0 mm3")

    for _, blk in devices:
        asm = asm.union(blk, clean=False)
    cad_w = N_SLOTS * SLOT_W + (N_SLOTS + 1) * WALL
    asm = asm.union(cad.rotate((0, 0, 0), (0, 0, 1), 90).translate((OUT_W / 2 + 15 + SLOT_L / 2 + WALL, D - cad_w / 2 - 5, 0)),
                    clean=False)
    export(asm, "homelab_assembly")

    print(f"stack height {total_h:.1f} mm (+{PEG_H} mm pegs) of 450 available")
    for name, z0, _, pitch in stack:
        print(f"  {name:6s} z = {z0:6.1f} .. {z0 + pitch:6.1f}  (floor top {z0 + FLOOR_T:.1f})")
