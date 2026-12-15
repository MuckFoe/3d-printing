# Air sensor tube: build guide

![front](guide/0_front.png)

A Ø70 × 69 × 67 mm tube. The front is only the round screen, every vent is in the back, and it sits on a flat strip on a shelf.
**Everything except the screen sits on a slide-out chassis**, so you solder and test on the bench and only then slide it in.

![exploded](guide/1_exploded.png)

*Left to right: chassis with the ESP32 and both sensors (blue), shell (white), display clamp (orange), display.*

"Left" and "right" in this guide always mean **as seen when you look at the screen**.

---

## 1. What you need

| Qty | Item | Notes |
|---|---|---|
| 1 | `airSensor_shell.stl` | print lens face down (as exported) |
| 1 | `airSensor_chassis.stl` | print back cap down (as exported) |
| 1 | `airSensor_clamp.stl` | flat |
| 2 | M3 × 10 self-tapping screws | chassis → shell |
| 2 | M2 × 6 self-tapping screws | display clamp (or a dab of hot glue instead) |
| – | double-sided foam tape, ~1 mm | holds the two sensor boards |
| – | thin silicone wire, 26–28 AWG | red, black, green, yellow, white, blue, grey (about 1 m in total) |
| – | heat-shrink, 1.5–2 mm | splices and pin joints |
| 1 | 1×7 female Dupont housing + 7 crimp contacts | or cut 7 female jumper ends and glue them side by side |
| 1 | *(optional)* 7 mm momentary panel push button, normally open | goes in the back cap (screen switch) |

Tools: soldering iron, flush cutters, flat pliers, a small Phillips screwdriver.

**Printing:** PLA or PETG, 0.2 mm layers, 3 walls, 15 % infill, **no supports**. Everything is designed for 45° overhangs or less. The shell is 66 mm tall on a Ø54 face, so add a brim if your bed is not very sticky.

> **Measure first.** Every size here is an estimate from photos. Before printing, measure with calipers: ESP32 width and length (`ESP`), display PCB diameter (`DISP_PCB_D`), sensor board sizes (`SA`, `SB`). Change the constants at the top of [airSensor.py](airSensor.py), then run `tools/build.sh projects/airSensor`. It refuses to say `fit check: OK` if anything collides.

---

## 2. Prepare the boards

1. **Display:** the 7 header pins point sideways (right-angle header). With **flat pliers, bend all 7 pins straight back** (away from the glass), bending at the plastic strip. They now point the same way as the back of the display. This is where the 7-pin plug goes on.
2. **AHT20+BMP280 and ENS160+AHT21:** **cut the header pins short, leaving about 2 mm stubs on the back.** Inside the tube there is no room for 8 mm pins. You solder the wires to the stubs.
3. **ESP32:** leave its pins as they are. Wires are soldered to the pins from below.

## 3. Wiring

![wiring](guide/wiring.png)

The ESP32 is drawn the way it sits in the tube: chips up, USB-C toward the back. **The 3V3 pin row is on the left** and the VIN row on the right. Each sensor sits on the same side as its pins, so no wire crosses over the board.

| From (ESP32 pin) | To | Wire | Length |
|---|---|---|---|
| **3V3** (left row, 1st from USB) | 3V3 splice → display VCC, AHT20 VDD, ENS160 3V3 | red | 3 cm + 12 / 6 / 9 cm |
| **GND** (left row, 2nd) | GND splice → display GND, AHT20 GND | black | 3 cm + 12 / 6 cm |
| **GND** (right row, 2nd) | ENS160 GND (+ button, optional) | black | 7 cm |
| D16 | display DC | blue | 12 cm |
| D17 | display RST | grey | 12 cm |
| D5 | display CS | white | 12 cm |
| D18 | display SCL | yellow | 12 cm |
| D23 | display SDA | green | 12 cm |
| D21 | AHT20 SDA | green | 6 cm |
| D22 | AHT20 SCL | yellow | 6 cm |
| D25 | ENS160 SDA | green | 7 cm |
| D26 | ENS160 SCL | yellow | 7 cm |
| *(optional)* D13 | button, other leg to GND | purple | 6 cm |

Unused on the ENS160: VIN, ADD, CS, INT. Leave them free and **never connect anything to the ESP32's VIN** (that's 5 V).

**Order that keeps it easy:**

1. **Power harness first.** Strip about 8 mm on each wire. For 3V3, twist one short red wire (for the ESP32 pin) with the three red branch wires, solder, and cover with heat-shrink. Do the same for GND with one short black wire and two branches. This gives you two "octopus" leads.
2. **Display plug:** crimp or solder the 7 display wires (both power branches plus 5 signal wires) into the 7-pin female housing **in the display's pin order**: RST, CS, DC, SDA, SCL, GND, VCC (check against the labels on your display's tab). Mark pin 1 (RST) with a dot of marker on the housing.
3. **Sensors:** solder their wires to the 2 mm stubs. Slide heat-shrink over each joint.
4. **ESP32 last:** slide a short piece of heat-shrink over each wire, solder it to the pin from below, and shrink it. Bend the wires flat sideways, toward the side their board is on.
5. **Bench test before mounting anything.** Plug the display onto its bent pins, plug in USB-C, and check in the ESPHome log that the display and **both** sensors respond (I²C scan: 0x38 + 0x77 on bus A, 0x53 + 0x38 on bus B).

## 4. Mount everything on the chassis

![chassis top](guide/2_chassis_top.png)

1. **ESP32:** hold it chips up. **Push the USB-C socket into the small pocket in the back cap first**, then press the antenna end down between the two front posts until both edge lips click over the board. The board can't move in any direction now, and plugging in the cable pushes against the cap, not the board.
2. **Sensors** (below the divider): stick foam tape on the inside of each fin, the side facing the centre wall.
   - **AHT20+BMP280 on the left fin** (3V3-row side), as far back as it goes.
   - **ENS160+AHT21 on the right fin** (VIN-row side).
   - **Chips face the centre wall.** The cut pin stubs and wires go through the window in the fin.
   - Route the wires up through the notch in the divider next to that fin, to the ESP32 pins.

![chassis bottom](guide/3_chassis_bottom.png)

The centre wall keeps the warm ENS160 (it has a built-in heater) away from the AHT20, which is the main temperature sensor. Each one gets its own vents in the lower half of the back cap.

## 5. Display into the shell

1. Look into the open back of the shell. Drop the display in **glass first, header tab up** (away from the flat underside). The tab fits the gap at the top of the round collar.
2. Lay the clamp diagonally across the display's back and fix it with the two M2 screws. **Just snug, don't overtighten.** No M2 screws? Use two dabs of hot glue on the collar instead.

## 6. Close it

1. Hold the chassis just behind the shell, cap toward you. Reach into the tube and **push the 7-pin plug onto the display's bent pins**, checking the pin-1 mark against RST.
2. Slide the chassis in. **The divider rides on the two rails in the shell**, and the extra display wire folds into the space above the ESP32.
3. Fix the cap with the two M3 screws. You're done.

![cutaway](guide/4_cutaway.png)

![back](guide/5_back.png)

*Back cap: ESP32 exhaust at the top, USB-C in the middle, button (optional) and sensor vents split by the centre wall below.*

## 7. Firmware changes (in `airSensor/firmware/airsensor.yaml`)

- **Display rotation:** the tab now points up. If the picture is upside down or sideways, set `rotation:` (0 / 90 / 180 / 270) in the display block.
- **Button on D13:** the BOOT button is no longer reachable inside the case. If you fit the back button, change the `boot_btn` pin from `GPIO0` to `GPIO13` (keep `inverted: true` and `pullup: true`). Home Assistant can still switch screens either way.

## 8. Good to know

- Give it about **30 minutes after closing** before you trust the temperature. The ESP32 warms the upper half a little, and the lower sensor pocket takes a while to settle.
- If the temperature still reads 1–2 °C high, raise the tube on three small rubber feet or move it away from the wall, so the back vents get more air.
- Removing the chassis: undo the 2 screws and pull it straight out. The 12 cm display wires let it come all the way out, then pull the display plug off.

Parts generated by [airSensor.py](airSensor.py). Open [viewer.html](viewer.html) for the interactive 3D model.
