# Homelab rack – design, cabling & power

Device sizes and sources: [DEVICES.md](DEVICES.md). Model: [homelab_rack.py](homelab_rack.py). 3D view: [viewer.html](viewer.html).

## Concept

A single column of **stackable trays**, one per device, all with the same **230 × 198 mm** footprint (fits the Kobra S1's 250 × 250 bed).

- **Four corner posts** per tray. A 6 mm peg on top of each post drops into a socket under the tray above (0.3 mm clearance + lead-in cone), so the stack self-aligns and the weight goes post on post.
- **Diamond-lattice side walls** (45° → no supports) keep the tower from racking sideways and still let air through.
- **Front and back are open.** Floors are open grids so heat can rise.
- **Every device is pushed back against a rear stop.** All network ports end up in one plane at the back. This is what makes the short, stiff cables work.
- **Each device sits in its own pocket** with 1 mm of play per side:
  - Rear: two low stops behind the device's back corners, low enough to leave its ports clear.
  - Left and right: 6 mm rails.
  - Front: two stop blocks near the front corners, on a floor cross-bar. The middle stays free for the power button and USB.
  - The **Mac mini** pocket has 12 mm rails, because the Mac's body sits a few mm up on its round foot.
  - The **switch** has its own upright cradle: side walls, a front stop, rear tabs and a velcro strap slot.
  - A slide test in the code checks this: nudging any device 2 mm in any direction always hits a stop.

```
   front view                              side view (ports → right)
  ┌────────────────────────┐ 284.6        ┌─────────────────────┐
  │  FRITZ!Box 7530 AX     │  ← top: nothing metal above the WiFi │ ▸ LAN ◂─┐
  ├────────────────────────┤ 232.6        ├─────────────────────┤         │
  │  M900 Tiny B           │              │                     │ ▸ ──────┘  (to FRITZ!Box)
  ├────────────────────────┤ 191.1        ├─────────────────────┤
  │  M900 Tiny A           │              │                     │ ▸ ──┐
  ├────────────────────────┤ 149.6        ├─────────────────────┤     │
  │ Mac mini     ┃switch┃  │              │        ┃ upright    │ ▸ ◂─┘
  │              ┃(up-  ┃  │  HUB tier    │        ┃ DGS-105GL  │ ▸ ◂── Mac mini
  │              ┃right)┃  │              │        ┃ 5 ports    │ ▸ ◂── (uplink, long cable → FRITZ!Box)
  ├────────────────────────┤  42.6        ├─────────────────────┤ ▸ ◂─┐
  │  Wyse 5070             │              │                     │ ▸ ──┘
  └────────────────────────┘   0          └─────────────────────┘
        230 wide                                  198 deep  + ~100 mm cable zone (300 total)
```

Total height **285 mm** of the 450 available → ~160 mm spare for a future tray, and the FRITZ!Box gets open air above it.

## Why this order (cabling)

The 18 cm cables are stiff. Between two ports that both face backwards the cable has to make a U-turn, so the two ports can be at most **≈ 75 mm apart**.
So the switch stands **upright** in the hub tier: its 5 ports then span ~75 mm of height instead of sitting in one row, and it can reach the tier below and the tier above.

| Link | Cable | Port offset (approx.) |
|---|---|---|
| Wyse 5070 → switch, bottom port | 18 cm | ~40 mm vertical ✅ |
| Mac mini → switch | 18 cm | same tier, ~70 mm sideways ✅ (Mac sits left, its Ethernet port is on the right half of its back) |
| M900 A → switch, top port | 18 cm | ~35 mm vertical ✅ |
| M900 B → FRITZ!Box LAN | 18 cm | ~50 mm vertical ✅ (the FRITZ!Box is a switch too: 4 LAN ports) |
| Switch → FRITZ!Box LAN (uplink) | **one long cable** | ~145 mm – too far for 18 cm |

The uplink is the only link that needs one of your long cables. Run it up the back right post and tie it into the velcro slots, so it stays tidy.
Everything ends up on one LAN: the unmanaged switch just extends the FRITZ!Box's ports. Spare ports: 1 on the switch, 2 on the FRITZ!Box.
Free 18 cm cables left: 6.

Which end of the switch points up doesn't matter. Turn it so its power jack is at the top end.

## Power

You need 6 sockets: Mac mini (C7 cord), 2× Lenovo brick, Dell brick, FRITZ!Box wall-wart, switch wall-wart.

- **Power bar**: lay it on the floor **behind the stack**, across the width. The ~100 mm deep cable zone behind the trays is there for it. Put the two wall-warts on the end sockets so they don't block neighbours.
- **Brick caddy** (`homelab_brick_caddy.stl`, 132 × 113 × 32 mm): stands on the floor **right of the stack** (there are 220 mm free there). It holds the 3 laptop-style bricks on edge, plus 1 spare slot. Cable notches are at both ends: the AC cord goes back to the bar, the DC lead goes to its PC.
- The DC leads (~1.8 m) are much too long. Coil the extra length and velcro it in the caddy or behind the stack.
- Use the **velcro slots in each tray's rear band** to tie Ethernet and DC leads to their own tier.

## Practical notes

- **Mac mini (M6) power button** is underneath, at a rear corner. The Mac is loose in its pocket and the hub tier has 50 mm of headroom, so you can tilt it to reach the button. It's easier to set *System Settings → Energy → Start up automatically after a power failure* once and leave it.
- **Heat**: the Wyse 5070 is fanless and sits at the bottom. The Mac mini pulls air in through its bottom rim, and the open floor grid lets it breathe. Leave the cubby open at the front, or at least at the back.
- **Dimensions to double-check before printing** (all are constants at the top of `homelab_rack.py`): the switch (D-Link publishes two different sizes) and your power bricks (`BRICK`). Edit, then run `tools/build.sh projects/homelab_rack`.

## FRITZ!Box tray v2 + hedgehog cap (2026-12-15)

The first FRITZ!Box tray let the box slide: the 7530 AX stands on a dark base (~175 × 143 mm, 4 feet) and its white shell overhangs that by 10–15 mm per side, so the 6 mm rails at the 200 × 152 outline touched nothing. v2 grips the shell where it is widest, with 1 mm play:

- **Rear corners:** L-shaped posts, 30 mm tall, around the two round "rolls" (back stop + side guide). The port panel between them (|x| < 79 mm) stays free.
- **Front corners:** side guides (26 mm) + front stops (22 mm) at the corners of the front lip; the middle of the front stays open.
- **Sides, mid-depth:** open, for the USB (left) and phone/TAE (right) sockets.

The **cap** sits on the FRITZ!Box tray's pegs, 3 mm above the box. Only the black lines of the hedgehog icon are cut through (`igel_icon.png`, a licensed stock image kept out of the repo – put any black-on-white line-art PNG there to rebuild the cap); the script adds 1.8 mm bridges so the body, head, ear and legs don't fall out. The WLAN, Fon/DECT and Connect/WPS LED bars are also the buttons: lift the cap to press them.

## Parts & printing

| STL | Qty | Size (mm) | Notes |
|---|---|---|---|
| `homelab_tray_wyse.stl` | 1 | 230 × 198 × 47 | bottom tier |
| `homelab_tray_hub.stl` | 1 | 230 × 198 × 111 | **Mac mini tray**: Mac pocket (left) + upright switch cradle (right) |
| `homelab_tray_m900.stl` | **2** | 230 × 198 × 46 | |
| `homelab_tray_fritz.stl` | 1 | 230 × 198 × 56 | top tier, v2: tall corner guides that catch the FRITZ!Box **shell** (see below) |
| `homelab_cap.stl` | 1 | 230 × 198 × 9 | lid on top of the FRITZ!Box tray; hedgehog line art cut through, vent slots at the back |
| `homelab_brick_caddy.stl` | 1 | 132 × 113 × 32 | |
| `homelab_assembly.stl` | – | preview only | trays + device dummies, not for printing |

- Print each tray **as modelled**: floor on the bed, posts up. No supports needed: the side windows are 45° diamonds and the velcro slots are short bridges.
- **PETG or ASA**, not PLA. PLA starts to creep around 50–55 °C, and a stack of PCs gets warm.
- 0.2 mm layers, 3 walls, 15–20 % gyroid infill.
- Stick small felt or rubber pads under the bottom tray's corners.
- Fit was checked in code: device dummies vs. trays and tray vs. tray in the stack both give 0 mm³ overlap.
