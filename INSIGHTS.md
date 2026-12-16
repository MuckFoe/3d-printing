# 3D Printing – Insights & Learnings

Living log of what works (and what doesn't) for generating printable STL files with code.
Append new learnings at the bottom under **Log**, newest last.

## Toolchain (installed 2026-12-09, macOS arm64)

| Tool | How it's installed | Use it for |
|---|---|---|
| **CadQuery 2.8** (Python, OpenCascade B-rep kernel) | `.venv/` (uv, Python 3.12) | Default choice. Precise solids, fillets/chamfers, sketches, STEP + STL export |
| **OpenSCAD 2026.12.08** (dev snapshot) | `/Applications/OpenSCAD.app`, CLI symlink `~/.local/bin/openscad` | Quick CSG parts, Thingiverse-style parametric `.scad`, PNG previews |
| **trimesh + manifold3d** | `.venv/` | Mesh validation (`tools/check_stl.py`), mesh booleans/repair |
| Meshy MCP (AI text/image → mesh) | *not installed* – needs a Meshy account + API key | Organic shapes (figurines) that are impractical to code |

Re-create the Python env: `uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt`

## Workflow

1. Write a parametric script in `projects/<name>/` (real builds) or `examples/NN_name/` (demos) with all dimensions as constants at the top.
2. Build: `.venv/bin/python <folder>/name.py` → writes `name.stl` next to the script.
3. Validate: `.venv/bin/python tools/check_stl.py path.stl` → must say `PRINTABLE` (watertight, consistent winding, 1 body ideally).
4. Preview: `tools/render_preview.sh path.stl` → PNG next to the STL; look at it before declaring done.
5. Viewer: `tools/make_viewer.py <folder>` → interactive `viewer.html` + gallery `models.html`. Steps 2–5 in one go: `tools/build.sh <folder>`.
6. Slice in Bambu Studio / PrusaSlicer / OrcaSlicer (none installed yet).

## Learnings

### Environment
- No Homebrew on this Mac and no Rosetta → the old OpenSCAD 2021.01 release (Intel-only) won't run. Use the **dev snapshots** from `files.openscad.org/snapshots/` – they're universal (arm64) and include the fast **Manifold** backend.
- Always pass `--backend Manifold` to OpenSCAD: renders in milliseconds vs. minutes with CGAL.
- System python is 3.9 – too old for current CadQuery. Use the uv venv (3.12).

### CadQuery
- Export with `cq.exporters.export(shape, "x.stl", tolerance=0.05, angularTolerance=0.1)` – finer tolerance = smoother curves, more triangles.
- `Workplane("XZ").extrude(-W)` extrudes toward **+Y** (XZ normal points -Y). Easy to get backwards.
- Draw side profiles as 2D polylines in XZ, then extrude → the part prints lying flat on that profile's base with no supports.
- `offset2D(-t)` on a closed wire is an easy way to make a truss/window with uniform wall thickness `t`.
- Fillets can throw on sharp/complex edges – wrap in `try/except` so the build still produces an STL.
- Rounded-rect helper: `cq.Sketch().rect(w,h).vertices().fillet(r)` + `Workplane().placeSketch(...)`. Two sketches `.moved(Location)` to different z + `.loft()` gives chamfered/V-shaped rings (grooves, beads) cleanly.
- **Fit check in code, not by eye:** place the mating part in its assembled position and measure `a.intersect(b).val().Volume()`. Seated must be 0; a snap must give >0 a bit before seating (proves the bead has to push past the wall).
- Model each part in its **print orientation** (e.g. lid upside-down) and rotate only for the assembly check/preview.

### 3D viewer
- Embed STLs as base64 in the HTML: `fetch()` of a local `.stl` fails on `file://`, embedding makes it work by double-click. Three.js 0.160 from jsDelivr via importmap (needs internet).
- Three.js defaults to Y-up; set `camera.up.set(0,0,1)` **before** creating OrbitControls so Z-up printer models orbit naturally.
- A `<canvas>` with `position:fixed; inset:0` does **not** stretch; with `renderer.setSize(w,h,false)` it shows at its 2× pixel size and you only see the top-left quarter. Give it `width:100%; height:100%`.
- Lay multiple parts side by side on the bed (z = 0) and hide `*assembly*` STLs by default – they overlap the real parts.
- Claude's browser pane can't open `file://` here, and servers it launches can't read `~/Desktop` (macOS privacy). To check a viewer, copy it to the scratchpad and serve from there. `tools/serve.py` works from your own terminal.

### Printability rules of thumb (FDM, 0.4 mm nozzle)
- Walls ≥ 1.2 mm (3 perimeters); 2–5 mm for structural parts.
- Overhangs ≤ 45° from vertical print without supports; design profiles so they lie flat.
- Clearance for parts that fit together: 0.2–0.3 mm per side; for "a phone goes in here": +1–2 mm.
- Model must sit at z = 0 and be a single watertight body.
- Snap fits (PLA): interference 0.2–0.4 mm; use 45° bead/groove flanks so they print without supports and release by hand. Put beads on short segments (not a full ring) so the wall can flex; thinner lip wall = easier snap.
- Don't fill big solids: hollow/truss shapes cut material massively (phone stand 177 → 108 cm³ of geometry; slicer infill reduces real filament further).

## Log

- **2026-12-09 – Example 01 phone stand** (`examples/01_phone_stand/`): CadQuery side-profile extrusion + triangular window + cable slot. 90×70×84 mm, watertight, single body. First version was a solid wedge – the preview render made that obvious, so always render before shipping.
- **2026-12-09 – Example 02 snap box** (`examples/02_snap_box/`): base 64×44×32 mm + lid 64×44×8 mm. Lid lip (1.6 mm wall, 0.2 mm clearance) with 45° beads on the middle half of the long sides, snapping into a continuous groove 3 mm below the rim; 0.3 mm interference. Finger notch in the back rim. Intersection test: 0 mm³ seated, 4.3 mm³ 2 mm above seat → snap confirmed geometrically. Not yet test-printed – if too tight, lower `BEAD` to 0.4; if loose, raise to 0.6.
- **2026-12-09 – 3D viewer for every model**: `tools/make_viewer.py` + `tools/build.sh`; gallery at `models.html`. Checked in the browser for both examples.
- **2026-12-09 – Homelab rack** (`projects/homelab_rack/`, moved there from `examples/` on 2026-12-12): 5 stackable trays (230×198 footprint for a 250 bed) for Wyse 5070, Mac mini M6 + upright DGS-105GL, 2× M900 Tiny, FRITZ!Box on top; plus a power-brick caddy. Sizes + sources in `DEVICES.md`, cabling/power plan in `DESIGN.md`.
  - **Short stiff patch cables drive the layout**: with both ports facing back, an 18 cm cable U-turns, so ports can be at most ~75 mm apart. Rear-align every device (rear stops, not front stops) so all ports share one plane. Stand the switch upright so its ports spread vertically and reach the tiers above and below. Use the router's LAN ports as a second hub.
  - **Racking**: tall stacks on thin posts wobble sideways. 45° diamond-lattice side walls stiffen them, print without supports and still let air through. A shallow single diagonal would overhang too much to print.
  - **Socket gotcha**: chamfering the *cutting tool's* bottom edge makes the hole's mouth **narrower**, which gave a peg collision. For a lead-in, cut an extra cone (`cq.Solid.makeCone(r+0.8, r, 0.8)`) at the mouth.
  - Not yet printed. Verify the switch and power-brick sizes first: D-Link publishes two different DGS-105GL sizes.
- **2026-12-12 – Rack: devices in pockets.** Rear stops plus side rails alone let a device slide out the front. Each device now has a four-sided pocket: rear stops, side rails and front corner stops, with 1 mm play per side.
  - **Slide test in code:** nudge every device dummy ±2 mm in x and y. It must intersect the tray each time, and sit at 0 mm³ when centred.
  - A stop block standing on its own inside a floor window becomes a **separate floating body**. Put a floor cross-bar under it.
  - The Mac mini's body sits a few mm up on its round foot, so its rails need to be taller (12 mm).
- **2026-12-15 – FRITZ!Box slid in its tray; cap with traced icon.** (1) Check what a device actually *stands on*: the 7530 AX sits on a dark base ~25 mm narrower than its 200 × 152 shell, so low rails at the spec outline touch nothing. Fix: tall guides (22–30 mm) that grip the overhanging shell at its widest, mid-sides left open for side ports. (2) Spec sheets mix up variants (208 × 150 × 37 is the old 7530); BoxMatrix lists the casings separately. (3) **Turning line art into a cut-out:** PIL upscale ×4 bicubic → threshold → `scipy.ndimage.label` (4-connected) finds plate islands that closed lines would free → add 1.8 mm bridges to the nearest anchored region (1–3 per island by area) → gaussian blur → `contourpy` filled contours (OuterOffset) → RDP simplify → CadQuery polylines. Worked first time, one body. (4) Extras unioned into a tray after the socket cut must stay out of the post footprint, or they refill the sockets (the stack overlap check caught it).
- **2026-12-15 – Air sensor enclosure concepts** (`projects/airSensor/concepts/`): four rough concepts (tower, puck on a foot, wedge, wall mount), one STL per coloured part, rendered by `render.py` into `concepts.png`. **Colour renders:** write a .scad with `color("#hex") import("part.stl");` per part, so no union is needed. **Cutaways:** `intersection()` with a half-space cube only gets solid cut faces with `--render`. In preview mode the cut faces stay open and the shell looks like slivers. The Manifold backend keeps the colours in `--render`.
- **2026-12-15 – Air sensor concept E (tube, Ø70 × 68 mm):** a round Ø62 interior is tighter than it looks. Rectangular boards (ENS160 25 × 21) don't fit side by side in a half-circle, so the sensors stand along the axis with a baffle between them. Header pins sticking out 8.5 mm collide with the curved wall, so solder wires straight to the sensor pads. The round display's header tab reaches r ≈ 27.5 mm, so a tapered front can't start smaller than Ø54. Check fit with `case ∩ dummy` volume in code, because the renders can't show 0.5 mm overlaps.
- **2026-12-15 – Air sensor tube, printable** (`projects/airSensor/`): shell + **slide-out chassis** (back cap, divider, baffle, ESP32 cradle and sensor fins as one part) + display clamp. All wiring happens on the bench and only the display connects through a plug. Not printed yet.
  - **A chassis printed cap-down** must have every feature reachable from the cap. Posts that stick out of the divider need a 45° gusset running down toward the cap, otherwise their underside is a flat overhang.
  - **Holding a pinned DevKit without screws:** the header strips leave no PCB edge free along the long sides, so grip the short ends instead. A ledge plus a stop lip goes at the antenna end, and two snap lips go over the corners. At the USB end, the socket's 1 mm nose sits in a pocket in the cap, with a bigger recess outside for the plug's overmould. The nudge test (±1 mm on each axis must hit the chassis) proves it's held.
  - **Slide-path check:** move the chassis back along its slide axis by 1, 3, 10, 25, 45 and 60 mm. Each step must give 0 mm³ of overlap with the shell.
  - Shell rails and screw bosses start at the front wall and are clipped to the outer solid, so they grow out of the tapered front instead of starting in mid-air.
  - The HW-394 ESP32 board has **corner mounting holes**, seen in the photo. They're unused for now because their position is unmeasured.
- **2026-12-15 – M2 heat-set inserts instead of self-tapping screws** (user's kit: M2, knurl Ø3.22, lengths 2–6 mm, screws 6.5–11 mm incl. a 3.4 × 1.4 mm pan head). `insert_hole()` in `projects/airSensor/airSensor.py` cuts a Ø3.0 hole (about 0.2 under the knurl), 0.3 mm deeper than the insert, with a 0.4 mm lead-in chamfer and an optional Ø2.2 tip hole for longer screws. Keep at least 1.5 mm of wall around the insert. Use a shorter insert where a thin visible wall sits behind the boss (front wall: 3 mm insert, 1 mm skin left). The head recess is as deep as the head so it sits flush. Check the holes in code with `Shape.isInside(point)` probes (pocket open, wall solid, skin solid).
- **2026-12-15 – Pin headers belong in the fit check.** The black plastic strip of a pin header (about 2.5 mm) plus cut stubs, solder and wire bend take up about 6.5 mm behind a board. A flat board on a mount ignores that, and the ENS160's 20 mm pin row would have hit the fin. The fix: put the pin row at one end of the board, start the fin just behind it so the strip passes the fin's edge, and cut the wire notch in the divider right above the row. Right-angle display pins pointing sideways don't fit in a tube, so cut them after the bend and solder the wires to the stubs (no plug).
- **2026-12-15 – FRITZ!Box tray v2 did not fit (too narrow).** AVM's own pages disagree: consumer spec 200 × 152 × 45, business spec 208 × 150 × 37 (dealers too). I had picked 200, and the box did not fit. When official sources disagree, **design for the larger number** (or ask for a measurement) – a pocket that's too big gets a shim, one that's too small means a reprint. At 208 the shell is wider than the shared frame (IN_W 206), so only that tray trims its lips and notches the rear posts' inner faces above the base height. The posts stay put, so the stack and cap are unchanged. The fit-test dummy now models base + shell separately.
- **2026-12-16 – IKEA SKADIS pegboard** (findings in `lib/SKADIS.md`, shared code `lib/skadis.py`, first print `projects/skadis_caliper/`). Slots 5 × 15 with round ends, board 5 mm, 40 mm pitch (community value, not yet measured). Hook = L-hook in the upper slot + straight peg 40 mm below; print on the side so layers run along the hook. **Insertion check in code**: a pose search in the side view (separating-axis test, no shapely) proves the part can be tilted on. It showed the part must not reach more than ~10 mm above the upper slot, and it needs diagonal moves with ≤ 1.5° / 0.25 mm steps or it finds no path. Shared code for a family of prints lives in `lib/` (build.sh only runs scripts inside the project folder).
- **2026-12-16 – SKADIS caliper holder redone as two pins** (`projects/skadis_caliper/`). The user found the fitted sleeve too complex and marked two pin spots on a product photo instead. Two pins that both catch the *slider* (one above it right of the small jaw, one below it right of the big jaw) hold the caliper by leverage and don't care how far the jaws are open. **Reading sizes off a photo**: scale pixels by the printed mm scale on the tool itself (~11.6 px/mm in the crop). Horizontal pins print upright without supports if their cross-section has a 45° V underside.
- **2026-12-16 – Caliper holder turned vertical** (user: "it should hang down"). Same two pins, rotated with the caliper: each pin now sits under one slider jaw, the right pin 12.9 mm higher because the jaws are offset along the beam. Hanging below its supports makes it self-centring – no upper restraint needed. Ask how an object should *hang* (orientation) before designing, not only where it touches.
