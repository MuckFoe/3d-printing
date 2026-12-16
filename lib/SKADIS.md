# IKEA SKADIS pegboard – findings

Everything we know about the board, for every print that hangs on it.
Shared code: [`lib/skadis.py`](skadis.py) (hooks, board dummy, insertion check).
Prints so far: [`projects/skadis_caliper/`](../projects/skadis_caliper/).

## Board

| What | Value | Source / status |
|---|---|---|
| Slot | 5 × 15 mm, ends are full semicircles (r 2.5) | IKEA spec, quoted on Printables/MakerWorld. Some boards measure 5.2 × 15.2 |
| Board thickness | 5.0 mm ± 0.2 | maker measurements |
| Slot pitch, one row | 40 mm | community value – **measure on your board** |
| Row step | 20 mm, every other row shifted 20 mm | community value – **measure** |
| Same column, slot to slot | 40 mm | follows from the above |
| Gap behind the board (to the wall) | unknown | **measure** – the hook lip swings behind the board when you tilt a part on |
| Board sizes | 36 × 56, 56 × 56, 76 × 56 cm | IKEA buying guide |

To measure on the real board (calipers): slot width and height, board thickness,
centre-to-centre of two neighbouring slots in a row, and of two slots in a column,
and the gap between the board's back and the wall.

## Hook design (what `skadis.hooks()` makes)

- **Upper slot: L-hook.** Stem 4.4 × 7 mm, 5.5 mm long (board 5.0–5.2 + play), then a
  3 mm lip that rises 4 mm above the slot top behind the board. 45° chamfer on the lip's
  top back corner. Published hooks use 4.2–4.94 mm stem widths; 4.4 is the middle.
- **Lower slot (40 mm below, same column): straight peg**, 4 mm long. Stops the part
  from rotating off. Together they mean the part can't be knocked off: it has to be
  tilted ~40° (bottom out) to come off.
- **A flat-bottomed stem doesn't reach the slot's lowest point**: the slot ends are
  semicircles, so a 4.4 mm wide stem rests 1.31 mm higher (`skadis.slot_floor()`).
  The 2D checks narrow each slot by that much at both ends.
- **Print orientation:** lying on the side (hook profile flat on the bed) gives the
  strongest hook, but only works if nothing else sticks out sideways at another x –
  pins in front become mid-air cantilevers then. Parts with front pins print **upright**:
  the stem's 8.5 mm underside is then a short overhang (light loads only, e.g. a caliper).
- **Keep prints simple** (user's preference): a plate with pins where the object hangs
  beats a fitted sleeve/holster that needs many measurements.

## Insertion check (`skadis.insertion_path`)

A part that fits on the board can still be impossible to put on. The check
searches poses (tilt ±60°, 0.25 mm moves) in the side view for a way from seated to
fully in front of the board, with the board, both slots and a wall 10 mm behind.

- **The part must not reach more than ~10 mm above the upper slot's lowest point**
  (for a 22 mm deep part). Higher, and its top corner hits the board face while you
  tilt the bottom out: at 13 mm there's no path any more. Put the upper hook at the
  part's top edge; anything that must stick up higher has to stand off the board.
- Searching with single-axis moves or 3° / 0.5 mm steps found nothing even for good
  shapes: the motion needs tilt and slide together. Use diagonal moves (26 neighbours)
  and ≤ 1.5° / 0.25 mm steps.

## To do / open

- Test-print one hook pair first and check fit on the real board (stem width, lip grip).
- Measure the pitch and the gap behind the board.
