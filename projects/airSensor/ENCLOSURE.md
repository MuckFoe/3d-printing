# Air sensor: enclosure design brief

Everything needed to design a case: what the device is, every part with its size, how the parts are wired, and the rules for heat and airflow.

> **Measurement status.** No part has been measured with calipers yet. Each size is marked:
> - **E** = estimated from a photo (breadboard holes are 2.54 mm apart, so they work as a ruler), about ±1 mm
> - **T** = typical size for this kind of module, could be off by a few mm
> - **?** = guess only
>
> Measure everything in [section 7](#7-measurements-still-missing) before you finalise the CAD.

---

## 1. The idea

A small air-quality monitor for one room, built around a **round 1.28" colour display**.

- **Picture screen:** an illustrated valley that changes with the air. Clean air shows a lush, vibrant forest. As the air gets worse it fades over 32 steps through autumn and haze into a dead, smoggy wasteland. You can tell at a glance when to open a window.
- **Values screen:** CO₂ (big), a status word (Excellent to Very bad), TVOC, temperature, humidity and pressure, with a ring around the edge that goes from green to red.
- A **button** switches between the two screens. Home Assistant can switch them too.
- It runs **ESPHome** on an **ESP32** and reports everything to **Home Assistant** over Wi‑Fi (history, dashboards, "open a window" alerts).
- It's powered over **USB‑C** (5 V) and always on.

The case has two jobs that work against each other: show the round display nicely on the front, and **let room air reach the sensors without the electronics' heat reaching them** (see [section 5](#5-heat-and-airflow-rules-most-important)).

---

## 2. Parts overview

| # | Part | Board size (L × W) | Height | Status | Mounting holes |
|---|---|---|---|---|---|
| 1 | ESP32 DevKit, 30-pin (HW‑394, ESP‑32D module, USB‑C, CH340) | **51.5 × 28.3 mm** | ~13 mm incl. pins (see 3.1) | E | none |
| 2 | 1.28" round TFT, GC9A01, 240×240 | round PCB **Ø ≈ 39 mm** + header tab | ~5 mm + header | T | ? |
| 3 | AHT20 + BMP280 board (SimpleRobot, purple) | **≈ 15 × 15 mm** | ~3 mm + header | ? | 2 holes, Ø ≈ 2 mm (M2?) |
| 4 | ENS160 + AHT21 board (blue) | **≈ 25 × 21 mm** | ~3 mm + header | ? | 1–2 holes, Ø ≈ 2–3 mm |
| 5 | USB‑C cable | plug ~ 12 × 6.5 mm, overmould ~ 20–25 mm long | | T | |
| (6) | Breadboard (only for testing; not for inside the case) | ~ 84 × 55 × 9 mm | | T | |

Not used: the MQ gas sensor (dropped).

---

## 3. Parts in detail

### 3.1 ESP32 DevKit (30-pin, USB‑C)

```
        USB-C end                                          far end
        ┌──────────────────────────────────────────────────┐
  EN ▢  │ ● VIN  GND  D13  D12  D14  D27  D26  D25  ...  EN │  ← top pin row (15 pins)
 ┌──┐   │                                                  │
 │C │   │            ESP-32D module (metal can)    antenna │
 └──┘   │                                                  │
BOOT ▢  │ ● 3V3  GND  D15  D2   D4   D16  D17  D5 ... D23   │  ← bottom pin row (15 pins)
        └──────────────────────────────────────────────────┘
        |<-------------------- 51.5 mm ------------------->|   width 28.3 mm
```

| Feature | Size / position | Status |
|---|---|---|
| PCB | 51.5 × 28.3 × 1.6 mm | E |
| Pin rows | 2 × 15 pins, pitch 2.54 mm, rows **25.4 mm apart** (centre to centre) | E (standard) |
| First pin from USB end | ~ 7–8 mm | ? measure |
| Tallest part on top | metal module can ~ 3.2 mm, USB‑C socket ~ 3.3 mm | T |
| Header pins below PCB | plastic 2.5 mm + pin 6 mm (if pins point down) | T |
| **USB‑C socket** | centred on the short end, sticks out **~1 mm** past the PCB edge; opening for a cable plug needs **≥ 13 × 8 mm** | T |
| **BOOT button** | next to the USB‑C socket, on the **bottom-row side**; ~3 × 4 mm, pressed from the top | E |
| **EN (reset) button** | next to the USB‑C socket, on the **top-row side** | E |
| Antenna | far end from USB (PCB antenna at the end of the metal module): **keep metal and the display's metal back away** by ≥ 5 mm | T |
| LEDs | red power LED + blue LED (D2) near the USB end; may glow through a thin case | E |

> **BOOT is used as the screen-switch button.** The case needs either a hole and plunger above the BOOT button, or an external push button wired from **GPIO0 to GND** in parallel with BOOT. The external button is easier to place, and the firmware already handles it.

### 3.2 Round display: 1.28" GC9A01, 240×240

```
             ┌───────┐
         .-''         ''-.┌───┐
       .'   active area   '│ ▪ │ RST
      /      Ø 32.4        \ │ ▪ │ CS
     |                      |│ ▪ │ DC
     |        (front)       |│ ▪ │ SDA
      \                    / │ ▪ │ SCL
       '.                .'  │ ▪ │ GND
         '-..________..-'    │ ▪ │ VCC
                             └───┘  ← header tab, 7 pins, pitch 2.54
```

| Feature | Size | Status |
|---|---|---|
| Visible (active) area | **Ø 32.4 mm** | T (1.28" diagonal = 32.5 mm) |
| Glass outline | Ø ≈ 35.5–36 mm | T, measure |
| Round PCB | Ø ≈ 38–39 mm | T, measure |
| Header tab | sticks out ~ 6–8 mm from the circle, 7 pins in a vertical row | E, measure |
| Thickness | glass + PCB ≈ 4–5 mm, plus header pins | T |
| Outer ~5 px (≈ 0.7 mm) | hidden by the round edge, nothing important is drawn there | measured on screen |

- **Front window:** make it **Ø 33–34 mm** so the whole picture shows and the glass edge is covered. A 0.5–1 mm lip that holds the glass from the front works well.
- **Orientation:** the picture's "up" is set in firmware. If the display is mounted rotated (header tab not on the right), tell me the angle and I'll rotate it in software (0/90/180/270°).
- **Backlight:** always on (no backlight pin). It gets slightly warm, so keep it away from the sensors.

### 3.3 AHT20 + BMP280 (temperature, humidity, pressure)

| Feature | Value | Status |
|---|---|---|
| Board | ≈ 15 × 15 mm, purple | ? measure |
| Pins | 4 in a row, pitch 2.54: **VDD, SDA, GND, SCL** | photo |
| Holes | 2 (left and right of the chips), Ø ≈ 2 mm | ? measure |
| Sensor openings | AHT20 (small square, ~3 × 3 mm) and BMP280 (metal lid with a tiny hole) on the front side, **these must see room air** | photo |

This is the **main temperature and humidity sensor**, so it needs the most fresh air and the least heat.

### 3.4 ENS160 + AHT21 (air quality: eCO₂, TVOC)

| Feature | Value | Status |
|---|---|---|
| Board | ≈ 25 × 21 mm, blue | ? measure |
| Pins | 8 in a row, pitch 2.54: **VIN, 3V3, GND, SCL, SDA, ADD, CS, INT** (only 3V3, GND, SCL, SDA are used) | photo |
| Holes | 1–2, Ø ≈ 2–3 mm | ? measure |
| Sensor openings | ENS160 (small square chip with a gas opening) and AHT21 (square, with a round window on the back side of the board) | photo |

The ENS160 has a small **built-in heater** and gets warm. It's fine for it to warm its own board, but it **must not warm the AHT20 board**.

---

## 4. Wiring

### 4.1 Pin table

| From (part, pin) | To | Wire colour (suggested) |
|---|---|---|
| ESP32 **3V3** | power + (shared) | red |
| ESP32 **GND** | power − (shared) | black |
| Display **VCC** / **GND** | power + / − | red / black |
| Display **SCL** | ESP32 **D18** (GPIO18) | yellow |
| Display **SDA** | ESP32 **D23** (GPIO23) | green |
| Display **CS** | ESP32 **D5** (GPIO5) | white |
| Display **DC** | ESP32 **D16** (GPIO16) | blue |
| Display **RST** | ESP32 **D17** (GPIO17) | grey |
| AHT20+BMP280 **VDD** / **GND** | power + / − | red / black |
| AHT20+BMP280 **SDA** | ESP32 **D21** (GPIO21) | green |
| AHT20+BMP280 **SCL** | ESP32 **D22** (GPIO22) | yellow |
| ENS160+AHT21 **3V3** (not VIN) / **GND** | power + / − | red / black |
| ENS160+AHT21 **SDA** | ESP32 **D25** (GPIO25) | green |
| ENS160+AHT21 **SCL** | ESP32 **D26** (GPIO26) | yellow |
| (optional) external screen button | ESP32 **D0** (GPIO0, same as BOOT) ↔ **GND** | any |

Everything runs on **3.3 V**. Nothing may go to the ESP32's **VIN** pin (that's 5 V).

### 4.2 Diagram

```mermaid
flowchart LR
  USB[USB-C 5 V] --> ESP[ESP32 DevKit]
  ESP -- 3V3 --> P((+ 3.3 V))
  ESP -- GND --> N((− GND))
  P --> D[Round display GC9A01]
  P --> A[AHT20 + BMP280]
  P --> B[ENS160 + AHT21]
  N --> D
  N --> A
  N --> B
  ESP -- "SPI: D18 SCL, D23 SDA, D5 CS, D16 DC, D17 RST" --> D
  ESP -- "I²C bus A: D21 SDA, D22 SCL" --> A
  ESP -- "I²C bus B: D25 SDA, D26 SCL" --> B
  BTN[Screen button, optional] -- "GPIO0 ↔ GND" --> ESP
```

Plain-text version:

```
                    +3.3V ──┬───────────┬──────────────┬──────────────┐
                            │           │              │              │
 USB-C ═══ [ ESP32 ] 3V3 ───┘     Display VCC    AHT20 VDD     ENS160 3V3
                     GND ───┬───────────┬──────────────┬──────────────┐
                            │     Display GND    AHT20 GND     ENS160 GND
                            ┴
           D18 ───────────────── Display SCL
           D23 ───────────────── Display SDA
           D5  ───────────────── Display CS
           D16 ───────────────── Display DC
           D17 ───────────────── Display RST
           D21 ───────────────── AHT20+BMP280 SDA   ┐ I²C bus A
           D22 ───────────────── AHT20+BMP280 SCL   ┘
           D25 ───────────────── ENS160+AHT21 SDA   ┐ I²C bus B
           D26 ───────────────── ENS160+AHT21 SCL   ┘
           D0  ──[button]── GND   (optional, = BOOT)
```

Why two I²C buses: the AHT20 and the AHT21 have the same address (0x38), so they can't share one bus.

### 4.3 Wiring inside the case

- **No breadboard in the case.** Join the + and − wires with a small piece of perfboard (about 4 × 2 holes), solder joints with heat-shrink, or Wago-style mini connectors.
- **Dupont plugs need space:** a female Dupont housing is **14 mm long** and needs about **10 mm more** for the wire to bend. Allow **≥ 25 mm** behind each header row, or solder the wires directly (much flatter).
- **Wire lengths:** keep the I²C wires (sensor data) **under 20 cm**. 10 cm is plenty for a compact case.
- **Power draw:** about 150–300 mA in total at 5 V. Any phone charger works.

---

## 5. Heat and airflow rules (most important)

The ESP32 (Wi‑Fi), the display backlight and the ENS160 heater all make heat. A sensor in a warm pocket reads **2–5 °C too high** and the humidity reading drifts too.

1. **Separate sensor chamber.** Put both sensor boards in their own chamber, divided from the ESP32 and display by a wall. Ideally it's **below** the electronics, because warm air rises.
2. **Vents on two sides of the sensor chamber** (for example bottom and side) so room air flows through: slots about 1.5–2 mm wide, total open area **≥ 1–2 cm²**.
3. **Sensor fronts face the vents**, not the wall. Leave **≥ 3–5 mm** of air in front of each chip.
4. **Separate the two sensor boards by ≥ 15–20 mm**. Put the AHT20+BMP280 (main temperature) lowest and furthest from the ENS160 and the ESP32.
5. **ESP32 chamber needs its own small vent at the top**, so its heat leaves upward and doesn't drift into the sensors.
6. **No sealed or foam-filled sensor chamber.** The BMP280 needs pressure to equalise and the ENS160 needs real room air.
7. **Keep sensors out of the case's own heat path.** For example, don't mount the sensors directly behind the display.
8. **Antenna:** leave the far end of the ESP32 (away from USB) free of metal for Wi‑Fi.

Rough layout idea (side view):

```
   ┌─────────────────────────┐
   │  vent ░░░               │  ← top vent for ESP32 heat
   │   ┌─────────────┐       │
   │   │  ESP32      │       │
   │   └─────────────┘       │
   │  ◯ round display (front)│
   ├═════════ wall ══════════┤  ← divider
   │ [AHT20+BMP280]   [ENS160]│  ← sensor chamber, boards ≥ 15 mm apart
   │ ░░░ vents ░░░  ░░ vents │  ← bottom + side vents
   └─────────────────────────┘
```

---

## 6. Openings checklist

| Opening | Size | Notes |
|---|---|---|
| Display window | Ø 33–34 mm | glass held by a lip from the front |
| USB‑C | ≥ 13 × 8 mm | lined up with the ESP32 socket. The board must be held firmly so plugging in doesn't push it. |
| Screen button | for BOOT: plunger above the button, or a hole for an external 6 × 6 mm tact switch | |
| Reset (EN) | optional pinhole Ø 2 mm | handy for restarts without unplugging |
| Sensor-chamber vents | slots 1.5–2 mm, ≥ 1–2 cm² total, on 2 sides | |
| ESP32 top vent | a few slots | |

---

## 7. Measurements still missing

Please measure these with calipers (to 0.1 mm if you can):

**Display (most important, because the front depends on it)**
- [ ] Round PCB diameter
- [ ] Glass outer diameter, and the visible (lit) area diameter
- [ ] Total thickness: glass front to PCB back, and to the tips of the header pins
- [ ] Header tab: how far it sticks out past the circle, its width, and where the pins sit
- [ ] Mounting holes on the display PCB, if any: position and diameter
- [ ] Whether the pins point **backwards** (straight) or are **bent sideways** (right-angle header)

**ESP32**
- [ ] PCB length × width (to confirm 51.5 × 28.3)
- [ ] Height: PCB bottom → top of metal can, and PCB bottom → tips of header pins
- [ ] USB‑C socket: centre position on the short edge, height above the PCB, how far it sticks out
- [ ] BOOT and EN buttons: distance from the USB end and from the nearest long edge, button height

**AHT20 + BMP280 board**
- [ ] Board length × width × thickness (with parts)
- [ ] Mounting hole positions (from the board edges) and diameter
- [ ] Header pins: straight or right-angle, and their length

**ENS160 + AHT21 board**
- [ ] Board length × width × thickness (with parts)
- [ ] Mounting hole positions and diameter
- [ ] Header pins: straight or right-angle, and their length

**Your choices**
- [ ] Case style: desk stand (display tilted?) or wall mount?
- [ ] 3D printed? (Which printer and nozzle, so slot sizes match.)
- [ ] Screen button: plunger on BOOT, or an external button (which kind)?
- [ ] Wire joining: Dupont plugs (bigger case) or soldered (smaller case)?
- [ ] Maximum overall size you'd like
