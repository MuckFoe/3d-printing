"""Colour renders of the concepts: outside view + cutaway, combined into concepts.png.

Run after concepts.py:  .venv/bin/python projects/airSensor/concepts/render.py
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
COL = {"case": "#e9ebef", "glass": "#15171c", "dpcb": "#2a6fb0", "esp": "#2b2b2b",
       "pins": "#d0a640", "sa": "#8a2c8f", "sb": "#2f7fc4"}
TITLE = {"A": "A  Slim tower", "B": "B  Puck on a vented foot", "C": "C  Desk wedge", "D": "D  Wall mount", "E": "E  Tube (screen-only front, vents in the back)"}
VIEWS = {"E": ("out", "back", "cut")}
# camera rotations (OpenSCAD rot x, y, z): outside from front-left-above, cutaway from the cut side
CAM = {"out": "62,0,-32", "back": "62,0,150", "cut": "68,0,58"}


def scad(key, view, size):
    lines = []
    cut_x = size[0] / 2
    for part, c in COL.items():
        stl = HERE / f"concept_{key}_{part}.stl"
        if not stl.exists():
            continue
        imp = f'import("{stl}");'
        if part == "case" and view == "cut":
            imp = f"intersection(){{ {imp} translate([-500,-500,-500]) cube([{cut_x}+500,1000,1000]); }}"
        lines.append(f'color("{c}") {imp}')
    return "\n".join(lines)


def render(key, view, size, out):
    with tempfile.NamedTemporaryFile("w", suffix=".scad", delete=False) as f:
        f.write(scad(key, view, size))
    subprocess.run(["openscad", "--backend", "Manifold", "--autocenter", "--viewall"] + (["--render"] if view == "cut" else []) + ["--projection", "p",
                    "--colorscheme", "Tomorrow", "--imgsize", "900,900",
                    "--camera", f"0,0,0,{CAM[view]},0", "-o", str(out), f.name],
                   check=True, capture_output=True)


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    import trimesh
    keys = sys.argv[1:] or list(TITLE)
    tiles = []
    for k in keys:
        b = trimesh.load(HERE / f"concept_{k}_case.stl").bounds
        size = b[1] - b[0] + b[0] * 0  # extents; case starts near 0
        size = (b[1][0] + b[0][0], 0, 0)  # cut through the middle in x
        imgs = []
        for v in VIEWS.get(k, ("out", "cut")):
            p = HERE / f"concept_{k}_{v}.png"
            render(k, v, size, p)
            imgs.append(Image.open(p).convert("RGB"))
        tiles.append((k, imgs))
    # montage: one row per concept, outside | cutaway
    S = 520
    font = ImageFont.load_default(size=30) if hasattr(ImageFont, "load_default") else None
    ncol = max(len(i) for _, i in tiles)
    sheet = Image.new("RGB", (ncol * S, len(tiles) * (S + 44)), "white")
    d = ImageDraw.Draw(sheet)
    for r, (k, imgs) in enumerate(tiles):
        y = r * (S + 44)
        d.text((14, y + 6), TITLE[k] + "   (" + " | ".join({"out": "front", "back": "back", "cut": "cutaway"}[v] for v in VIEWS.get(k, ("out", "cut"))) + ")", fill="black", font=font)
        for c, im in enumerate(imgs):
            sheet.paste(im.resize((S, S)), (c * S, y + 44))
    name = "concepts.png" if not sys.argv[1:] else f"concepts_{''.join(keys)}.png"
    sheet.save(HERE / name)
    print("wrote", HERE / name)
