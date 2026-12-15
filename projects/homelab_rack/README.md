# Homelab rack

A 3D-printable, stackable rack for a small home server setup, sized to fit a 450 × 450 × 300 mm cubby.

![Assembled rack](homelab_assembly.png)

It holds, from bottom to top:

1. Dell Wyse 5070 (slim)
2. Mac mini (M4/M6) and a D-Link DGS-105GL switch standing upright
3. Lenovo ThinkCentre M900 Tiny
4. Lenovo ThinkCentre M900 Tiny
5. AVM FRITZ!Box 7530 AX (on top, so nothing blocks its WiFi)
6. A cap with a hedgehog cut into it

There is also a caddy for three laptop-style power bricks.

## How it works

- Each device has its own tray. Pegs on the corner posts lock each tray onto the one below.
- Every device sits in a pocket, pushed against a stop at the back. All network ports line up at the rear, so short 18 cm patch cables reach.
- The side walls are a 45° diamond lattice: stiff, airy, and they print without supports.

## Files

| File | What it is |
|---|---|
| `homelab_tray_*.stl` | Trays to print (print `homelab_tray_m900.stl` twice) |
| `homelab_cap.stl` | Top cap with the hedgehog |
| `homelab_brick_caddy.stl` | Power-brick holder |
| `homelab_assembly.stl` | Preview only, not for printing |
| `viewer.html` | Interactive 3D view; download it and open it in a browser |
| [`DEVICES.md`](DEVICES.md) | Device dimensions and sources |
| [`DESIGN.md`](DESIGN.md) | Layout, cabling and power plan, print settings |
| `homelab_rack.py` | Parametric CadQuery model |

## Printing

Built for a 250 × 250 mm bed (the largest tray is 230 × 198 × 111 mm).
0.2 mm layers, 4 walls, 25 % gyroid infill, no supports, parts as exported (floor on the bed).
PLA+ works if the cubby is ventilated; PETG is the safer choice if it runs warm.

## Changing sizes

All dimensions are constants at the top of `homelab_rack.py`. Rebuild with Python 3.12 and CadQuery:

```bash
pip install cadquery
python homelab_rack.py
```

The script also checks the fit: devices must not touch the trays, and a 2 mm nudge in any direction must hit a stop.
