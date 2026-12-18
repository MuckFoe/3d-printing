"""Generate an interactive 3D viewer (viewer.html) for every STL in a folder,
plus a gallery (models.html) at the project root linking all viewers.

The STLs are embedded as base64, so viewer.html works by double-click
(file://) with no server. Three.js loads from a CDN (needs internet).

Usage: .venv/bin/python tools/make_viewer.py examples/02_snap_box
"""
import base64
import json
import sys
from pathlib import Path

import trimesh

ROOT = Path(__file__).resolve().parent.parent
COLORS = ["#4a7bd0", "#e07a3f", "#4caf7d", "#c45ab3", "#d4b13c", "#3fb5c4"]

VIEWER = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<style>
  :root{--bg:#f4f5f7;--panel:#ffffffee;--text:#1d2330;--muted:#6b7280;--line:#d9dde3}
  @media (prefers-color-scheme:dark){:root{--bg:#16181d;--panel:#22252ce6;--text:#e7e9ee;--muted:#9aa1ad;--line:#353a44}}
  html,body{margin:0;height:100%;background:var(--bg);color:var(--text);font:14px/1.4 -apple-system,system-ui,sans-serif;overflow:hidden}
  #c{position:fixed;inset:0;width:100%;height:100%;display:block}
  .panel{position:fixed;top:12px;left:12px;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 14px;max-width:min(340px,calc(100vw - 48px));backdrop-filter:blur(8px)}
  h1{font-size:15px;margin:0 0 8px}
  .part{display:flex;align-items:center;gap:8px;margin:6px 0}
  .sw{width:12px;height:12px;border-radius:3px;flex:none}
  .dim{color:var(--muted);font-size:12px;margin-left:auto;font-variant-numeric:tabular-nums;white-space:nowrap}
  .row{display:flex;gap:6px;flex-wrap:wrap;margin-top:10px}
  button{font:inherit;font-size:12px;background:transparent;color:var(--text);border:1px solid var(--line);border-radius:6px;padding:4px 8px;cursor:pointer}
  button.on{background:var(--text);color:var(--bg)}
  .hint{color:var(--muted);font-size:12px;margin-top:8px}
  a{color:inherit}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}</script>
</head><body>
<canvas id="c"></canvas>
<div class="panel">
  <h1>__TITLE__</h1>
  <div id="parts"></div>
  <div class="row">
    <button id="wire">Wireframe</button>
    <button id="grid" class="on">Bed grid</button>
    <button id="reset">Reset view</button>
  </div>
  <div class="hint">Drag to rotate · right-drag to pan · scroll to zoom · <a href="__GALLERY__">all models</a></div>
</div>
<script type="module">
import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {STLLoader} from 'three/addons/loaders/STLLoader.js';

const PARTS = __PARTS__;
const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({canvas, antialias:true, alpha:true});
renderer.setPixelRatio(devicePixelRatio);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, 1, 0.1, 5000);
// printer convention: Z is up
camera.up.set(0,0,1);
const controls = new OrbitControls(camera, canvas);
controls.enableDamping = true;
scene.add(new THREE.HemisphereLight(0xffffff, 0x667788, 1.6));
const sun = new THREE.DirectionalLight(0xffffff, 1.6); sun.position.set(1,-1.5,2); scene.add(sun);
const fill = new THREE.DirectionalLight(0xffffff, 0.5); fill.position.set(-2,1,1); scene.add(fill);

const loader = new STLLoader();
const meshes = [];
let x = 0; const GAP = 15;
for (const p of PARTS) {
  const buf = Uint8Array.from(atob(p.data), c => c.charCodeAt(0)).buffer;
  const geo = loader.parse(buf); geo.computeBoundingBox();
  const bb = geo.boundingBox;
  // lay parts side by side along X, each sitting on the bed (z=0)
  geo.translate(x - bb.min.x, -(bb.min.y + bb.max.y)/2, -bb.min.z);
  x += (bb.max.x - bb.min.x) + GAP;
  const mat = new THREE.MeshStandardMaterial({color:p.color, roughness:0.55, metalness:0.05, flatShading:false});
  const mesh = new THREE.Mesh(geo, mat); mesh.visible = p.visible; scene.add(mesh);
  const edges = new THREE.LineSegments(new THREE.EdgesGeometry(geo, 30), new THREE.LineBasicMaterial({color:0x000000, transparent:true, opacity:0.25}));
  mesh.add(edges);
  meshes.push(mesh);
  const row = document.createElement('label'); row.className='part';
  row.innerHTML = `<input type="checkbox" ${p.visible?'checked':''}><span class="sw" style="background:${p.color}"></span>${p.name}<span class="dim">${p.dims}</span>`;
  row.querySelector('input').onchange = e => { mesh.visible = e.target.checked; frame(); };
  document.getElementById('parts').appendChild(row);
}

const grid = new THREE.GridHelper(400, 40, 0x8890a0, 0xb0b6c2);
grid.rotation.x = Math.PI/2; grid.material.transparent = true; grid.material.opacity = 0.35; scene.add(grid);

function frame() {
  const box = new THREE.Box3();
  meshes.filter(m => m.visible).forEach(m => box.expandByObject(m));
  if (box.isEmpty()) return;
  const c = box.getCenter(new THREE.Vector3()), r = box.getSize(new THREE.Vector3()).length() / 2;
  grid.position.set(c.x, c.y, 0);
  controls.target.copy(c);
  const d = r / Math.sin(THREE.MathUtils.degToRad(camera.fov/2)) * 0.9;
  camera.position.copy(c).add(new THREE.Vector3(0.55, -1, 0.7).normalize().multiplyScalar(d));
  controls.update();
}
function toggle(id, fn){ const b=document.getElementById(id); b.onclick=()=>{b.classList.toggle('on'); fn(b.classList.contains('on'));}; }
toggle('wire', on => meshes.forEach(m => m.material.wireframe = on));
toggle('grid', on => grid.visible = on);
document.getElementById('reset').onclick = frame;

function resize(){ renderer.setSize(innerWidth, innerHeight, false); camera.aspect = innerWidth/innerHeight; camera.updateProjectionMatrix(); }
addEventListener('resize', resize); resize(); frame();
window.viewer = {THREE, scene, camera, controls, meshes, frame};  // for debugging in the console
renderer.setAnimationLoop(() => { controls.update(); renderer.render(scene, camera); });
</script></body></html>
"""

GALLERY = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>3D Models</title>
<style>
  :root{--bg:#f4f5f7;--card:#fff;--text:#1d2330;--muted:#6b7280;--line:#d9dde3}
  @media (prefers-color-scheme:dark){:root{--bg:#16181d;--card:#22252c;--text:#e7e9ee;--muted:#9aa1ad;--line:#353a44}}
  body{margin:0;background:var(--bg);color:var(--text);font:15px/1.5 -apple-system,system-ui,sans-serif;padding:24px 16px}
  h1{margin:0 0 16px;font-size:22px}
  .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:16px;max-width:1100px}
  a.card{display:block;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;color:inherit;text-decoration:none}
  a.card:hover{border-color:var(--muted)}
  img{width:100%;aspect-ratio:5/4;object-fit:cover;background:#f8f8f8;display:block}
  .t{padding:10px 12px}.t b{display:block}.t span{color:var(--muted);font-size:13px}
</style></head><body>
<h1>3D Models</h1><div class="grid">__CARDS__</div></body></html>
"""


def pretty(name: str) -> str:
    return name.split("_", 1)[-1].replace("_", " ").title() if name[:2].isdigit() else name.replace("_", " ").title()


def make_viewer(folder: Path) -> Path:
    stls = sorted(folder.glob("*.stl"))
    if not stls:
        raise SystemExit(f"no STL files in {folder}")
    parts = []
    for i, f in enumerate(stls):
        ext = trimesh.load_mesh(f).bounding_box.extents
        is_preview = "assembly" in f.stem
        parts.append({
            "name": f.stem + (" (preview, don't print)" if is_preview else ""),
            "dims": f"{ext[0]:.0f}×{ext[1]:.0f}×{ext[2]:.0f} mm",
            "color": COLORS[i % len(COLORS)],
            # assembly overlaps the real parts, so start with it hidden
            "visible": not is_preview,
            "data": base64.b64encode(f.read_bytes()).decode(),
        })
    gallery = Path(*([".."] * len(folder.resolve().relative_to(ROOT).parts))) / "models.html"
    html = (VIEWER.replace("__TITLE__", pretty(folder.name))
                  .replace("__GALLERY__", gallery.as_posix())
                  .replace("__PARTS__", json.dumps(parts)))
    out = folder / "viewer.html"
    out.write_text(html, encoding="utf-8")
    print(f"wrote {out}")
    return out


def make_gallery() -> Path:
    cards = []
    for v in sorted(ROOT.glob("projects/*/viewer.html")) + sorted(ROOT.glob("examples/*/viewer.html")):
        rel = v.parent.relative_to(ROOT).as_posix()
        pngs = sorted(p for p in v.parent.glob("*.png") if "assembly" in p.stem) or sorted(v.parent.glob("*.png"))
        img = f'<img src="{rel}/{pngs[0].name}" alt="">' if pngs else ""
        n = len(list(v.parent.glob("*.stl")))
        cards.append(f'<a class="card" href="{rel}/viewer.html">{img}<div class="t"><b>{pretty(v.parent.name)}</b>'
                     f'<span>{rel} · {n} STL file{"s" if n != 1 else ""}</span></div></a>')
    out = ROOT / "models.html"
    out.write_text(GALLERY.replace("__CARDS__", "\n".join(cards)), encoding="utf-8")
    print(f"wrote {out}")
    return out


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        make_viewer(Path(arg))
    make_gallery()
