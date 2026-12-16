# SKADIS caliper holder (Mitutoyo 150 mm vernier) – hangs straight down

The user's idea (2026-12-16): two pins where the slider's jaws sit (marked on a photo),
and the caliper **hangs vertically**: head at the top, beam and depth rod pointing down,
scale facing you.

- **left pin** under the slider's big outside jaw
- **right pin** under the slider's small inside jaw, 12.9 mm higher (that's where the jaw is)
- the slider body hangs between the pins (28.2 mm apart inside), the fixed head rests on
  the slider, so the jaws close by gravity
- the weight hangs below both pins, so it can't tip; lips at the pin tips stop it sliding forward

Jaw opening doesn't matter: both pins catch the slider. To take the caliper: lift up and out.

One part, 44 × 28 × 61 mm. Print **upright as mounted** (plate on its bottom edge), no
supports: the pins have 45° undersides. Board findings + hook code: [`lib/SKADIS.md`](../../lib/SKADIS.md).

**To hang the holder:** tilt its bottom away from the board, hook it into a slot, swing the
bottom in (the peg drops into the slot 40 mm below).

## Sizes – read off the photo, not measured

| Parameter | Value | How to measure |
|---|---|---|
| `SLIDER_W` | 26.7 | slider width across the beam: edge under the small jaw to edge under the big jaw. Pins are this + 1.5 apart |
| `JAW_STEP` | 12.9 | height step between the two jaws' lower faces, measured along the beam (small jaw's lower face to big jaw's lower face) |
| `CAL_T` | 10 | caliper thickness at the slider. Pins are 3 mm longer |

If `JAW_STEP` is off by a little, the caliper just hangs a few degrees tilted. Range confirmed 0–150 mm.

## Checks (run by the script)

seated in board 0 mm³ · pulled 1 mm off hits (lip holds) · caliper clears the holder ·
both jaws rest on their pins · slider can't shift sideways · sliding forward hits the lips ·
tilt-on path found (≤ 42°).
