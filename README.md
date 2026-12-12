# 3D printing

Printable models generated from code (CadQuery / OpenSCAD). Every model ships with ready-to-print STLs, preview renders and an interactive 3D viewer.

## Projects

| Project | What it is |
|---|---|
| [Homelab rack](projects/homelab_rack/) | Stackable rack for a Mac mini, 2× ThinkCentre Tiny, Wyse 5070, FRITZ!Box and a 5-port switch |

![Homelab rack](projects/homelab_rack/homelab_assembly.png)

## Examples

Small demos of the toolchain:

| Example | What it shows |
|---|---|
| [01 Phone stand](examples/01_phone_stand/) | Side-profile extrusion with a window and a cable slot |
| [02 Snap box](examples/02_snap_box/) | Box with a snap-fit lid, fit checked in code |

## Layout

```
projects/<name>/     real builds: script, STLs, PNG previews, viewer.html, notes
examples/NN_name/    toolchain demos
tools/               build, validate, render and viewer scripts
models.html          gallery of every model (open locally)
INSIGHTS.md          everything learned so far: gotchas, techniques, print results
```

## Build

Needs Python 3.12 (for example via [uv](https://docs.astral.sh/uv/)) and, for the PNG previews, [OpenSCAD](https://openscad.org/).

```bash
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -r requirements.txt
tools/build.sh projects/homelab_rack
```

`tools/build.sh` builds the STLs and checks that they are printable (watertight, one body, on the bed). It also renders PNG previews and writes `viewer.html` plus the `models.html` gallery. Run it with no argument to rebuild everything.

The viewers embed their STLs, so they open by double-click once downloaded; they load Three.js from a CDN.
