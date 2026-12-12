"""Validate an STL for 3D printing: watertight, volume, size, triangle count.

Usage: .venv/bin/python tools/check_stl.py path/to/model.stl [more.stl ...]
Exit code 1 if any file is not watertight or has inconsistent winding.
"""
import sys

import trimesh


def check(path: str) -> bool:
    m = trimesh.load_mesh(path)
    ext = m.bounding_box.extents
    ok = bool(m.is_watertight and m.is_winding_consistent and m.volume > 0)
    print(f"== {path}")
    print(f"   triangles     : {len(m.faces)}")
    print(f"   size (mm)     : {ext[0]:.2f} x {ext[1]:.2f} x {ext[2]:.2f}")
    print(f"   min z         : {m.bounds[0][2]:.3f}  (should be 0 -> sits on bed)")
    print(f"   volume (cm^3) : {m.volume / 1000:.2f}")
    print(f"   watertight    : {m.is_watertight}")
    print(f"   winding ok    : {m.is_winding_consistent}")
    print(f"   bodies        : {m.body_count}")
    print(f"   RESULT        : {'PRINTABLE' if ok else 'PROBLEM'}")
    return ok


if __name__ == "__main__":
    results = [check(p) for p in sys.argv[1:]]
    sys.exit(0 if results and all(results) else 1)
