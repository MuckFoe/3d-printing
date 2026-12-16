r"""IKEA SKADIS pegboard - shared hooks + insertion check for every SKADIS print.

Findings and sources: lib/SKADIS.md.  Import from a project script with
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
    import skadis

Coordinates (as mounted, looking at the board):
    x = right, z = up, y = out of the board toward you.
    Board front face at y = 0, back face at y = -BOARD_T.
    A part's back face lies on y = 0; its hooks reach into y < 0.

Side view (YZ) of the hook pair one SKADIS part uses:

         lip (behind board)
          ┌─┐
          │ │░░░░│          ░ = board, 5 mm
          │ └────┤  part    upper slot: hook. Stem rests on the slot bottom,
          │  stem│          the lip rises behind the board above the slot.
          └──────┤
             ░░░░│
             ░░░░│   40 mm (same column)
             ░░░░│
             ┌───┤          lower slot: short straight peg. Stops the part
             └───┤          rotating out; you tilt the part to put it in / take it out.
             ░░░░│

Both are YZ profiles extruded STEM_W in x, so print the part lying on its side
(the hook profile flat on the bed): layer lines then run along the hook, not across it.
"""
import math

import cadquery as cq

# ---------- board (IKEA spec + community measurements, see SKADIS.md) ----------
SLOT_W = 5.0          # slot width (x), ends are full semicircles r = 2.5
SLOT_H = 15.0         # slot height (z), end to end
BOARD_T = 5.0         # hardboard, measured 5.0 +- 0.2
PITCH_X = 40.0        # slot to slot in one row
PITCH_Z = 40.0        # slot to slot in one column (rows are 20 apart, every other row shifted 20)
ROW_STEP = 20.0

# ---------- hook (tune after the test print) ----------
STEM_W = 4.4          # hook width in x (slot 5.0 -> 0.3 per side)
STEM_L = 5.5          # stem length through the board (5.0 + 0.5, board can be 5.2)
STEM_H = 7.0          # stem height in z
LIP_T = 3.0           # lip thickness in y (behind the board)
LIP_OVER = 4.0        # how far the lip reaches above the slot top
LIP_CHAMFER = 2.0     # 45 deg on the lip's top back corner (lead-in)
PEG_L = 4.0           # lower peg length into the board
PEG_H = 7.0


def slot_floor(width=STEM_W):
    """How high a flat-bottomed part of `width` sits above the slot's lowest point
    (the slot ends are semicircles)."""
    r = SLOT_W / 2
    return r - math.sqrt(r * r - (width / 2) ** 2)


FLOOR = slot_floor()   # 1.31 mm for 4.4 wide


def hook_profile(zs):
    """YZ polygon (list of (y, z)) of the upper hook for a slot whose lowest point is at z = zs."""
    z0 = zs + FLOOR                       # stem bottom rests here
    top = zs + SLOT_H + LIP_OVER
    yb = -STEM_L                          # lip front face (bears on the board's back)
    yl = yb - LIP_T
    return [(0, z0), (0, z0 + STEM_H), (yb, z0 + STEM_H), (yb, top),
            (yl + LIP_CHAMFER, top), (yl, top - LIP_CHAMFER), (yl, z0)]


def peg_profile(zs):
    z0 = zs + FLOOR
    return [(0, z0), (0, z0 + PEG_H), (-PEG_L, z0 + PEG_H), (-PEG_L, z0)]


def _extrude_yz(pts, x0, w=STEM_W):
    # Workplane("YZ"): local x = global Y, local y = global Z, normal +X
    return cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(pts).close().extrude(w)


def hooks(x0, z_upper, with_peg=True):
    """Upper hook in the slot whose lowest point is at z_upper, plus a peg one
    column step lower. x0 = left edge of the hooks (slot centre at x0 + STEM_W/2).
    Hooks overlap 0.01 mm into y > 0 so they fuse with the part."""
    h = _extrude_yz([(y + (0.01 if y == 0 else 0), z) for y, z in hook_profile(z_upper)], x0)
    if with_peg:
        p = _extrude_yz([(y + (0.01 if y == 0 else 0), z) for y, z in peg_profile(z_upper - PITCH_Z)], x0)
        h = h.union(p)
    return h


def board(x_slot, z_slots, width=60.0, z_range=(-20.0, 90.0)):
    """A piece of board (for fit checks / assembly previews). x_slot = slot centre,
    z_slots = lowest points of the slots in that column."""
    b = (cq.Workplane("XY").box(width, BOARD_T, z_range[1] - z_range[0], centered=False)
         .translate((x_slot - width / 2, -BOARD_T, z_range[0])))
    for zs in z_slots:
        slot = (cq.Workplane("XZ").center(x_slot, zs + SLOT_H / 2)
                .slot2D(SLOT_H, SLOT_W, angle=90).extrude(-BOARD_T * 3)
                .translate((0, -BOARD_T * 2, 0)))
        b = b.cut(slot)
    return b


# ---------- 2D insertion check (separating axis test, no extra libraries) ----------

def _rects_board(z_slots, wall_gap, z_range=(-60.0, 140.0)):
    """Board material in YZ as rectangles, with the slots narrowed by FLOOR at both
    ends (a STEM_W-wide prism has to clear the round ends at its edges)."""
    out, z = [], z_range[0]
    for zs in sorted(z_slots):
        out.append([(-BOARD_T, z), (0, z), (0, zs + FLOOR), (-BOARD_T, zs + FLOOR)])
        z = zs + SLOT_H - FLOOR
    out.append([(-BOARD_T, z), (0, z), (0, z_range[1]), (-BOARD_T, z_range[1])])
    if wall_gap is not None:                       # the wall the board is mounted on
        yw = -BOARD_T - wall_gap
        out.append([(yw - 50, z_range[0]), (yw, z_range[0]), (yw, z_range[1]), (yw - 50, z_range[1])])
    return out


def _overlap(a, b, eps=1e-6):
    for poly in (a, b):
        n = len(poly)
        for i in range(n):
            (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
            nx, ny = y1 - y2, x2 - x1
            pa = [nx * x + ny * y for x, y in a]
            pb = [nx * x + ny * y for x, y in b]
            if max(pa) <= min(pb) + eps or max(pb) <= min(pa) + eps:
                return False
    return True


def insertion_path(parts, z_slots, wall_gap=10.0, dth=3.0, dstep=0.5):
    """Search for a way to take the part off the board (= put it on, reversed).

    parts: list of CONVEX YZ polygons of the part as mounted (hooks + body).
    Moves: rotate about the origin (y = 0, z = 0) in dth steps up to +-60 deg
    (positive = top of the part tips toward you) and translate in dstep steps.
    Returns (ok, path_info) - ok is True if a fully-in-front pose is reachable.
    """
    from collections import deque

    brd = _rects_board(z_slots, wall_gap)
    ys = range(int(-6 / dstep), int(30 / dstep) + 1)
    zs = range(int(-20 / dstep), int(30 / dstep) + 1)
    ths = range(-int(60 / dth), int(60 / dth) + 1)

    def place(i, j, k):
        th = math.radians(-k * dth)        # tip the top toward +y
        c, s = math.cos(th), math.sin(th)
        ty, tz = i * dstep, j * dstep
        return [[(y * c - z * s + ty, y * s + z * c + tz) for y, z in p] for p in parts]

    def free(i, j, k):
        for p in place(i, j, k):
            pymin = min(y for y, _ in p)
            if pymin >= 0:
                continue
            for b in brd:
                if _overlap(p, b):
                    return False
        return True

    def out(i, j, k):
        return all(min(y for y, _ in p) > 0.5 for p in place(i, j, k))

    STEPS = [(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if (a, b, c) != (0, 0, 0)]
    start = (0, 0, 0)
    if not free(*start):
        return False, "seated pose collides with the board"
    seen, q = {start: None}, deque([start])
    while q:
        cur = q.popleft()
        if out(*cur):
            path = []
            while cur:
                path.append(cur)
                cur = seen[cur]
            path.reverse()
            ks = [k * dth for _, _, k in path]
            return True, f"{len(path)} steps, tilt {min(ks):.0f}..{max(ks):.0f} deg"
        i, j, k = cur
        for d in STEPS:
            n = (i + d[0], j + d[1], k + d[2])
            if n in seen or n[0] not in ys or n[1] not in zs or n[2] not in ths:
                continue
            seen[n] = cur
            if free(*n):
                q.append(n)
    return False, f"no path ({len(seen)} poses tried)"


def hook_parts_2d(z_upper, with_peg=True):
    """Convex YZ pieces of the hooks (for insertion_path)."""
    z0 = z_upper + FLOOR
    top = z_upper + SLOT_H + LIP_OVER
    yb, yl = -STEM_L, -STEM_L - LIP_T
    parts = [
        [(yb, z0), (0, z0), (0, z0 + STEM_H), (yb, z0 + STEM_H)],                       # stem
        [(yl, z0), (yb, z0), (yb, top), (yl + LIP_CHAMFER, top), (yl, top - LIP_CHAMFER)],  # lip
    ]
    if with_peg:
        parts.append(peg_profile(z_upper - PITCH_Z))
    return parts
