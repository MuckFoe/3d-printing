# Homelab rack – device dimensions

> **⚠ Measure before printing.** Every size below comes from spec sheets or photos, not calipers, and they have already been wrong once (FRITZ!Box: the 200 mm pocket was too narrow). Measure each device and brick yourself and update this table before printing the next tray.
>
> **Open: measure the FRITZ!Box 7530 AX:** shell width and depth at the widest point, height, base footprint (W × D), and how high the shell's lower edge sits at the sides, rear rolls and front lip. The tray currently fits up to 210 × 153 mm.

Everything that goes into the rack, with the sizes used in `homelab_rack.py`.
All values in **mm**, written as **W × D × H as the device sits in the rack** (lying flat, ports facing the back).
Researched 2026-12-09. Manufacturer figures where available – **measure your own units before printing**, especially power bricks.

## Available space

| | Width | Height | Depth |
|---|---|---|---|
| Cubby / shelf space | 450 | 450 | 300 |

## Computers & network gear

| Device | W × D × H (in rack) | Weight | Ethernet port | Power | Notes / source |
|---|---|---|---|---|---|
| **Apple Mac mini (M6)** | 127 × 127 × 50 | 0.67 kg | rear, 1× (GbE / 10GbE option) | **internal PSU**, IEC C7 "figure-8" cord straight to the power bar | Same 5×5×2 in body as the M4. Air in through the bottom rim, out the back. Power button is **underneath, rear corner**. [Consumer Reports](https://www.consumerreports.org/electronics-computers/computers/apple-mac-mini-m6/m424309), [AppleInsider](https://appleinsider.com/inside/mac-mini/vs/m6-mac-mini-vs-m4-mac-mini-compact-powerhouses-compared) |
| **Lenovo ThinkCentre M900 Tiny** (×2) | 179 × 183 × 34.5 | ~1.3 kg | rear | external 65 W brick (slim tip) | Lenovo lists 34.5 × 182.9 × 179 (W×D×H, *standing*). [Lenovo datasheet](https://static.lenovo.com/shop/emea/content/pdf/ThinkCentre/MSeries/2015/M600/M900_M700_M600_DS_EN.pdf) |
| **Dell Wyse 5070** (slim) | 184 × 184 × 35.6 | 1.2 kg | rear | external 65 W / 90 W 19.5 V brick, 4.5 mm barrel | Extended chassis would be 56–66 mm thick – not this one. [Dell](https://www.dell.com/en-au/shop/cty/pdp/spd/wyse-5070-thin-client) |
| **AVM FRITZ!Box 7530 AX** | 208 × 152 × 45 (model uses this) | ~0.4 kg | rear: DSL, 4× GbE LAN (LAN 1 = WAN) | 12 V plug-in PSU, 5.5/2.5 barrel | WiFi antennas are internal → keep it on **top**, nothing metal above it. AVM's consumer page says 200 × 152 × 45, the AVM business page + dealers say 208 × 150 × 37 – a 202 mm pocket was **too narrow**, so 208 is the real width. **Shape:** stands on a dark base ~175 × 143 mm (4 feet, ~5 mm) – the white shell overhangs it 10–15 mm per side; rear corners are round rolls (~33 mm dia.) 5–8 mm above the table, front lip 14–20 mm up, ~40 mm tall at the rear. LED bars (also WLAN/DECT/WPS buttons) on top, ~18–47 mm behind the front edge, centre ~41 mm right of the middle. USB on the left side, TAE on the right side. (Photo estimates, [BoxMatrix](https://boxmatrix.info/wiki/7530AX-Casing)) [AVM](https://uk.fritz.com/products/fritzbox/fritzbox-7530-ax/technical-specifications/) |
| **D-Link DGS-105GL** 5-port switch | 100 × 64 × 24 | ~0.2 kg | 5× GbE, all on one long side | 5 V plug-in PSU | Metal case. Other D-Link sheets list 87 × 54 × 23 – check yours. [D-Link datasheet](https://edshop.edsystem.cz/fileshare/products/datasheet/dli/dgs-105gl_108gl%20datasheet%20en%20eu(393395).pdf) |

## Power supplies

| Brick | Count | Size (L × W × H) | Cable |
|---|---|---|---|
| Lenovo ThinkCentre Tiny 65 W slim tip (4X20E53336) | 2 | 105 × 44 × 28.5 | DC ~1.8 m, AC cord C5 "Mickey Mouse" |
| Dell 65 W / 90 W 19.5 V (Wyse 5070) | 1 | ≈ 105 × 45 × 28 (65 W), ≈ 128 × 51 × 30 (90 W) – **measure** | DC barrel 4.5 mm, AC cord C5 |
| FRITZ!Box 12 V plug-in | 1 | wall-wart (plugs straight into the bar) | barrel 5.5/2.5 |
| DGS-105GL 5 V plug-in | 1 | wall-wart (plugs straight into the bar) | barrel |
| Mac mini | – | built in | C7 cord |

→ the power bar needs **5 sockets** (3 bricks + 2 wall-warts) **+ 1** for the Mac mini = **6**. Wall-warts usually block the neighbouring socket – put them at the ends of the bar or on sockets that are rotated/spaced.

## Cables

| Cable | Count | Usable length |
|---|---|---|
| Ethernet patch, stiff | 10 | 180 mm total; ≈ 25–30 mm per plug + boot is rigid → ~120 mm bends |
| Ethernet patch, long | 2 | "rather not" – one may be needed for the switch → FRITZ!Box uplink |

Rule of thumb for these stiff 18 cm cables between two ports that **both face the back**: the cable makes a U-turn, so the two ports can be at most **~75 mm apart** (vertical or sideways). Diagonal is fine as long as the total offset stays under that.

## Printer

| Printer | Build volume | Largest part in this design |
|---|---|---|
| Anycubic Kobra S1 | 250 × 250 × 250 | 230 × 198 × 111 (hub tray) |

## Sources

- [Lenovo M900 Tiny datasheet](https://static.lenovo.com/shop/emea/content/pdf/ThinkCentre/MSeries/2015/M600/M900_M700_M600_DS_EN.pdf)
- [Lenovo Tiny 65 W adapter](https://support.lenovo.com/py/en/solutions/PD030941)
- [Dell Wyse 5070](https://www.dell.com/en-au/shop/cty/pdp/spd/wyse-5070-thin-client), [StorageReview Wyse 5070](https://www.storagereview.com/review/wyse-5070-client-review)
- [AVM FRITZ!Box 7530 AX specs](https://uk.fritz.com/products/fritzbox/fritzbox-7530-ax/technical-specifications/), [AVM power adapters](https://uk.fritz.com/service/knowledge-base/dok/FRITZ-Box-7530/434_Suitable-power-adapters-for-the-FRITZ-Box/)
- [D-Link DGS-105GL datasheet](https://edshop.edsystem.cz/fileshare/products/datasheet/dli/dgs-105gl_108gl%20datasheet%20en%20eu(393395).pdf)
- [Mac mini M6 – Consumer Reports](https://www.consumerreports.org/electronics-computers/computers/apple-mac-mini-m6/m424309), [AppleInsider M6 vs M4](https://appleinsider.com/inside/mac-mini/vs/m6-mac-mini-vs-m4-mac-mini-compact-powerhouses-compared)
- [Anycubic Kobra S1 – Tom's Hardware](https://www.tomshardware.com/3d-printing/anycubic-kobra-s1-review)
