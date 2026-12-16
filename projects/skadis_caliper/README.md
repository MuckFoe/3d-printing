# SKADIS caliper holder (Mitutoyo 150 mm vernier) – two pins

The user's idea (marked on a photo, 2026-12-16): the caliper hangs flat in front of the
board, jaws down, on two pins that both catch the **slider**:

- **upper pin** sits on the slider's top edge, just right of the small inside jaw
- **lower pin** carries the slider's bottom edge, just right of the big outside jaw

The caliper's weight is to the right of the lower pin, so it pivots on it and presses up
into the upper pin. Lips at the pin tips stop it sliding forward. Jaw opening doesn't
matter: the caliper just slides left until the jaws touch the pins.

One part, 26.9 × 28 × 61 mm. Print **upright as mounted** (plate on its bottom edge), no
supports: the pins have 45° undersides. Board findings + hook code: [`lib/SKADIS.md`](../../lib/SKADIS.md).

**To hang it:** tilt the holder's bottom away from the board, hook it into a slot, swing the
bottom in (peg drops into the slot 40 mm below). Then put the caliper on: slider top under
the upper pin first, swing the bottom over the lower lip, let it drop.

## Sizes – read off the photo, not measured

| Parameter | Value | How to measure |
|---|---|---|
| `SLIDER_H` | 26.7 | slider top edge (right of small jaw) to slider bottom edge (right of big jaw). **The one that matters** – pins are this + 2.5 apart |
| `JAW_GAP_X` | 12.9 | small jaw's right edge to big jaw's right edge, along the beam. Uncritical |
| `CAL_T` | 10 | caliper thickness at the slider. Pins are 3 mm longer |

Range confirmed 0–150 mm.

## Checks (run by the script)

seated in board 0 mm³ · pulled 1 mm off hits (lip holds) · slider and jaws clear the pins ·
slider rests on the lower pin · lifting it hits the upper pin · sliding forward hits the lip ·
tilt-on path found (≤ 42°).
