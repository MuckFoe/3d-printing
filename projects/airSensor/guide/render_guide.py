"""Colour pictures for ASSEMBLY.md (exploded view, chassis, cutaway, back).

Run after airSensor.py:  .venv/bin/python projects/airSensor/guide/render_guide.py
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import airSensor as A  # noqa: E402

TMP = Path(tempfile.mkdtemp(prefix="airsensor_guide_"))
# openscad on PATH, else the Windows nightly install (winget OpenSCAD.OpenSCAD.Nightly)
OPENSCAD = shutil.which("openscad") or r"C:\Program Files\OpenSCAD (Nightly)\openscad.com"
COL = {
    "shell": "#e9ebef", "chassis": "#8fb3e0", "clamp": "#e07a3f",
    "esp_pcb": "#2b2b2b", "esp_module": "#b9bcc2", "esp_usb": "#b9bcc2", "esp_pins-1": "#222222", "esp_pins1": "#222222",
    "esp_plugs-1": "#1c1c1c", "esp_plugs1": "#1c1c1c", "esp_wires-1": "#d0a640", "esp_wires1": "#d0a640",
    "disp_glass": "#15171c", "disp_pcb": "#2a6fb0", "disp_plug": "#333333",
    "sens_a": "#8a2c8f", "sens_b": "#2f7fc4",
    "disp_hdr": "#222222", "disp_wires": "#d0a640", "sens_a_hdr": "#222222", "sens_b_hdr": "#222222",
}


def export_all(parts):
    for name, shp in parts.items():
        cq.exporters.export(shp, str(TMP / f"{name}.stl"), tolerance=0.05, angularTolerance=0.1)


def render(out, names, camera, cut=None, render_mode=False, size=(1100, 850)):
    lines = []
    for n in names:
        imp = f'import("{(TMP / (n + ".stl")).as_posix()}");'
        if cut and n in cut[0]:
            imp = f"intersection(){{ {imp} translate([-500,-500,-500]) cube([{cut[1]}+500,1000,1000]); }}"
        lines.append(f'color("{COL.get(n.split("@")[0], "#cccccc")}") {imp}')
    scad = TMP / "v.scad"
    scad.write_text("\n".join(lines))
    cmd = [OPENSCAD, "--backend", "Manifold", "--autocenter", "--viewall", "--projection", "p",
           "--colorscheme", "Tomorrow", "--imgsize", f"{size[0]},{size[1]}", "--camera", camera, "-o", str(out), str(scad)]
    if render_mode:
        cmd.insert(3, "--render")
    subprocess.run(cmd, check=True, capture_output=True)
    print("wrote", out)


if __name__ == "__main__":
    shell, chassis, clamp = A.make_shell(), A.make_chassis(), A.clamp_in_place()
    dm = A.dummies()
    disp = {k: v for k, v in dm.items() if k.startswith("disp")}
    onchassis = {k: v for k, v in dm.items() if not k.startswith("disp")}

    # assembled
    parts = {"shell": shell, "chassis": chassis, "clamp": clamp, **dm}
    export_all(parts)
    allp = list(parts)
    render(HERE / "4_cutaway.png", allp, "0,0,0,68,0,58,0", cut=(["shell", "chassis"], 0.0), render_mode=True)
    render(HERE / "5_back.png", ["shell", "chassis"], "0,0,0,62,0,150,0")
    render(HERE / "0_front.png", allp, "0,0,0,72,0,-28,0")

    # exploded along the tube axis: display + clamp forward, chassis backward
    ex = {"shell": shell,
          **{k: v.translate((0, -45, 0)) for k, v in disp.items()},
          "clamp": clamp.translate((0, -30, 0)),
          "chassis": chassis.translate((0, 70, 0)),
          **{k: v.translate((0, 70, 0)) for k, v in onchassis.items()}}
    export_all(ex)
    render(HERE / "1_exploded.png", list(ex), "0,0,0,70,0,-55,0", size=(1400, 800))

    # chassis alone with its parts: from above-left and from below
    ch = {"chassis": chassis, **onchassis}
    export_all(ch)
    render(HERE / "2_chassis_top.png", list(ch), "0,0,0,55,0,-130,0")
    render(HERE / "3_chassis_bottom.png", list(ch), "0,0,0,112,0,-25,0")
