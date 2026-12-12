#!/bin/zsh
# Render a PNG preview of an STL using OpenSCAD.  Usage: tools/render_preview.sh model.stl [out.png]
set -e
stl="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
out="${2:-${1%.stl}.png}"
tmp="$(mktemp -t preview).scad"
echo "import(\"$stl\");" > "$tmp"
openscad --backend Manifold --render --autocenter --viewall --colorscheme Tomorrow \
  --imgsize 1000,800 --camera 0,0,0,60,0,35,0 -o "$out" "$tmp" 2>/dev/null
rm -f "$tmp"
echo "wrote $out"
