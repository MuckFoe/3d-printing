# Air sensor tube: build guide

![front](guide/0_front.png)

A Ø70 × 69 × 67 mm tube. The front is only the round screen, every vent is in the back, and it sits on a flat strip on a shelf.
**Everything except the screen sits on a slide-out chassis**, so you solder and test on the bench and only then slide it in.

![exploded](guide/1_exploded.png)

*Left to right: chassis with the ESP32 and both sensors (blue), shell (white), display clamp (orange), display. The screen is soldered to the chassis wiring.*

"Left" and "right" in this guide always mean **as seen when you look at the screen**.

---

## 1. What you need

| Qty | Item | Notes |
|---|---|---|
| 1 | `airSensor_shell.stl` | print lens face down (as exported) |
| 1 | `airSensor_chassis.stl` | print back cap down (as exported) |
| 1 | `airSensor_clamp.stl` | flat |
| 4 | M2 heat-set inserts (Ø3.2 knurl) | **2 × 4 mm** for the shell bosses, **2 × 3 mm** for the display-clamp bosses |
| 4 | M2 screws, head Ø3.4 × 1.4 mm | **6.5 mm long incl. head** (the shortest in your kit). Longer ones up to 11 mm also fit the shell bosses, but not the clamp |
| – | double-sided foam tape, ~1 mm | holds the two sensor boards |
| – | thin silicone wire, 26–28 AWG | red, black, green, yellow, white, blue, grey (about 1 m in total) |
| – | heat-shrink, 1.5–2 mm | splices and pin joints |
| 1 | *(optional)* 7 mm momentary panel push button, normally open | goes in the back cap (screen switch) |

Tools: soldering iron (also used for the inserts), flush cutters, flat pliers, a small Phillips screwdriver.

**Printing:** PLA or PETG, 0.2 mm layers, 3 walls, 15 % infill, **no supports**. Everything is designed for 45° overhangs or less. The shell is 66 mm tall on a Ø54 face, so add a brim if your bed is not very sticky.

> **Measure first.** Every size here is an estimate from photos. Before printing, measure with calipers: ESP32 width and length (`ESP`), display PCB diameter (`DISP_PCB_D`), sensor board sizes (`SA`, `SB`). Change the constants at the top of [airSensor.py](airSensor.py), then run `tools/build.sh projects/airSensor`. It refuses to say `fit check: OK` if anything collides.

---

## 2. Melt in the inserts

Do this right after printing, before anything else goes into the shell.

1. Stand the shell on its **lens face**, open back up. Set the iron to about 220 °C for PLA (240 °C for PETG).
2. **Shell bosses (2 × 4 mm inserts):** the two holes near the top of the open back. Put an insert on the hole, small end first, and press it straight down with the iron tip until its top is **flush** with the boss. Take the iron away and hold the insert flat for a few seconds with something cold (the flat side of pliers) while it sets.
3. **Display-clamp bosses (2 × 3 mm inserts):** the two small bosses at the corners of the round collar inside the front, reached through the open back. Press **gently and slowly**, because there's only a 2 mm front wall behind them and too much heat or force shows on the front. Stop when flush.
4. If an insert goes in crooked, heat it again and straighten it while the plastic is soft.

The holes are Ø3.0 for your Ø3.22 inserts, with a small lead-in chamfer and 0.3 mm extra depth for the melted plastic.

## 3. Prepare the boards

1. **Display:** the 7 header pins point sideways (right-angle header). **Don't bend them.** Snip each pin just after its bend, leaving a **~2 mm stub pointing back** (away from the glass). Leave the black plastic strip on. The display wires are soldered to these stubs. Pointing sideways, the pins wouldn't fit in the tube.
2. **AHT20+BMP280 and ENS160+AHT21:** **cut the header pins short, leaving about 2 mm stubs on the back.** Leave the black plastic strip on, because the mounts are designed around it. You solder the wires to the stubs.
3. **ESP32:** leave its pins as they are. Wires are soldered to the pins from below.

## 4. Wiring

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
2. **Display:** solder the 7 display wires (both power branches plus 5 signal wires) to the display's stubs, **in the display's pin order**: RST, CS, DC, SDA, SCL, GND, VCC (check against the labels on the tab). Put heat-shrink over each joint and bend the wires flat, pointing back.
3. **Sensors:** solder their wires to the 2 mm stubs. Slide heat-shrink over each joint.
4. **ESP32 last:** slide a short piece of heat-shrink over each wire, solder it to the pin from below, and shrink it. Bend the wires flat sideways, toward the side their board is on.
5. **Bench test before mounting anything.** Plug in USB-C and check in the ESPHome log that the display and **both** sensors respond (I²C scan: 0x38 + 0x77 on bus A, 0x53 + 0x38 on bus B).

## 5. Mount everything on the chassis

![chassis top](guide/2_chassis_top.png)

1. **ESP32:** hold it chips up. **Push the USB-C socket into the small pocket in the back cap first**, then press the antenna end down between the two front posts until both edge lips click over the board. The board can't move in any direction now, and plugging in the cable pushes against the cap, not the board.
2. **Sensors** (below the divider): stick foam tape on the inside of each fin, the side facing the centre wall.
   - **AHT20+BMP280 on the left fin** (3V3-row side), as far back as it goes.
   - **ENS160+AHT21 on the right fin** (VIN-row side).
   - **Chips face the centre wall.** The **pin row goes at the front end** (toward the screen). It sits just in front of the fin's front edge, so the plastic strip, stubs and wires pass beside the fin instead of pushing the board off it. The window further back in the longer right fin is only for air.
   - Check with your eyes that the board lies flat on the tape and the strip clears the fin edge.
   - Route the wires up through the notch in the divider next to that fin, to the ESP32 pins.

![chassis bottom](guide/3_chassis_bottom.png)

The centre wall keeps the warm ENS160 (it has a built-in heater) away from the AHT20, which is the main temperature sensor. Each one gets its own vents in the lower half of the back cap.

## 6. Display into the shell

1. Look into the open back of the shell. Drop the display in **glass first, header tab up** (away from the flat underside). The tab fits the gap at the top of the round collar.
2. Lay the clamp diagonally across the display's back and fix it with two **6.5 mm** M2 screws into the inserts. **Just snug, don't overtighten.** Longer screws would bottom out on the front wall.

## 7. Close it

1. Hold the chassis just behind the shell, cap toward you. The display is already wired to it, so let the display wires run into the tube without kinking.
2. Slide the chassis in. **The divider rides on the two rails in the shell**, and the extra display wire folds into the space above the ESP32.
3. Fix the cap with two M2 screws into the shell inserts. Their heads sit flush in the recesses. You're done.

![cutaway](guide/4_cutaway.png)

![back](guide/5_back.png)

*Back cap: ESP32 exhaust at the top, USB-C in the middle, button (optional) and sensor vents split by the centre wall below.*

## 8. Firmware changes (in `airSensor/firmware/airsensor.yaml`)

- **Display rotation:** the tab now points up. If the picture is upside down or sideways, set `rotation:` (0 / 90 / 180 / 270) in the display block.
- **Button on D13:** the BOOT button is no longer reachable inside the case. If you fit the back button, change the `boot_btn` pin from `GPIO0` to `GPIO13` (keep `inverted: true` and `pullup: true`). Home Assistant can still switch screens either way.

## 9. Good to know

- Give it about **30 minutes after closing** before you trust the temperature. The ESP32 warms the upper half a little, and the lower sensor pocket takes a while to settle.
- If the temperature still reads 1–2 °C high, raise the tube on three small rubber feet or move it away from the wall, so the back vents get more air.
- Removing the chassis: undo the 2 cap screws (the inserts make this repeatable as often as you like) and pull it straight out. The 12 cm display wires let it come all the way out. The screen stays wired, so lift it out of the shell together with the chassis (undo the clamp first).

Parts generated by [airSensor.py](airSensor.py). Open [viewer.html](viewer.html) for the interactive 3D model.
