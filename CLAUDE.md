# 3DPrinting

Generate printable STL files from code (CadQuery / OpenSCAD).

**Read [INSIGHTS.md](INSIGHTS.md) first** – it holds the toolchain, workflow and every learning so far.
When you learn something new (a gotcha, a working technique, a print result), append it to INSIGHTS.md.

## Quick commands
- **Full pipeline (use this):** `tools/build.sh projects/<name>` (or `examples/<NN_name>`) – builds STLs, validates, renders PNGs, writes the 3D viewer and refreshes the gallery. No argument = rebuild everything.
- Build only: `.venv/bin/python projects/<name>/<name>.py`
- Validate: `.venv/bin/python tools/check_stl.py <file>.stl` (must print `PRINTABLE`)
- Preview:  `tools/render_preview.sh <file>.stl` then view the PNG
- OpenSCAD: `openscad --backend Manifold -o out.stl in.scad`

## Conventions
- One folder per model. Real things the user wants to print go in `projects/<name>/`; `examples/NN_name/` holds only toolchain demos. Parameters as constants at the top of the script.
- **Measure first.** Before designing anything that holds a real object, ask the user to measure it with calipers: widest outer size, height, what it stands on (feet/base), where it overhangs, and port/button positions. Spec sheets and photos are only a fallback and they disagree (the FRITZ!Box pocket was built at 200 mm from AVM's page, but the real box was wider and did not fit). If you have to work without measurements, design for the largest published number and list what still needs measuring.
- Units are millimetres. Parts sit on z = 0 and should print without supports where possible.
- Never call a model done without running the validator and looking at the preview render.
- **Every model always gets a viewable 3D model:** `<folder>/viewer.html` (interactive, STLs embedded, opens by double-click) and a card in `models.html` at the project root. `tools/build.sh` does this automatically; if you build another way, run `.venv/bin/python tools/make_viewer.py <folder>`. Give the user the viewer path when a model is done.
