#!/bin/zsh
# Full pipeline for one example: build STLs -> validate -> PNG previews -> 3D viewer + gallery.
# Usage: tools/build.sh projects/homelab_rack   (or examples/02_snap_box; no argument = rebuild everything)
set -e
cd "$(dirname "$0")/.."
PY=.venv/bin/python

dirs=("$@")
[[ ${#dirs} -eq 0 ]] && dirs=(projects/*/(N) examples/*/)

for d in $dirs; do
  d=${d%/}
  echo "### $d"
  for script in $d/*.py; do $PY "$script"; done
  # validate printable parts (assembly previews may legitimately be multi-body)
  $PY tools/check_stl.py ${(f)"$(ls $d/*.stl | grep -v assembly)"}
  for stl in $d/*.stl; do tools/render_preview.sh "$stl" >/dev/null; done
  $PY tools/make_viewer.py "$d"
done
echo "open: $PWD/models.html"
