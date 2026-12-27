#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
root="$PWD"
py="${PYTHON:-python3}"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
(
  cd src/font-src
  "$py" build.py
  "$py" test.py ProofMono-v06.ttf
  "$py" render_test.py
)
"$py" src/serif-src/build_serif.py
"$py" src/serif-src/test_serif.py src/serif-src/ProofSerif-v03.ttf
"$py" src/serif-src/render_serif.py
"$py" src/font-src/subset_web.py src/font-src/ProofMono-v06.ttf "$tmp/ProofMono-v06.woff2"
"$py" src/font-src/subset_web.py src/serif-src/ProofSerif-v03.ttf "$tmp/ProofSerif-v03.woff2"
"$py" - "$tmp" <<'PY'
from pathlib import Path
from fontTools.ttLib import TTFont
import sys
p=Path(sys.argv[1])
for f in p.glob("*.woff2"):
    t=TTFont(f); t.flavor=None; t.save(f.with_suffix(".ttf"))
PY
"$py" src/font-src/test.py "$tmp/ProofMono-v06.ttf"
"$py" src/serif-src/test_serif.py "$tmp/ProofSerif-v03.ttf"
cp src/font-src/ProofMono-v06.ttf src/serif-src/ProofSerif-v03.ttf fonts/
cp src/font-src/ProofMono-v06.fea fonts/ProofMono.fea
cp src/serif-src/ProofSerif.fea fonts/
cp "$tmp/"*.woff2 fonts/
cp src/font-src/*preview.png src/serif-src/*preview.png previews/
