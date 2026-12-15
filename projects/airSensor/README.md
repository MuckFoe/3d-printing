# Air sensor enclosure

A tube enclosure for the ESP32 + round GC9A01 display + AHT20/BMP280 + ENS160 air sensor. The front is only the screen, every vent is in the back, and it sits flat on a shelf.

- **Build guide:** [ASSEMBLY.md](ASSEMBLY.md) (parts list, wiring diagram, step-by-step)
- **3D model:** [viewer.html](viewer.html)
- **Design brief** (part sizes, heat rules): [ENCLOSURE.md](ENCLOSURE.md)
- Generator: [airSensor.py](airSensor.py) writes `airSensor_shell`, `airSensor_chassis` and `airSensor_clamp` (print orientation) plus `airSensor_assembly` (preview only) and runs a fit check
- Guide pictures: `guide/render_guide.py`, `guide/wiring.py`
- The five earlier concepts (A–E) are in [concepts/](concepts/)

Rebuild after changing sizes: `tools/build.sh projects/airSensor`, then `.venv/bin/python projects/airSensor/guide/render_guide.py`.
