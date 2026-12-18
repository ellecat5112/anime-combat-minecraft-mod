#!/bin/bash
# Regenerates the Code Geass pack and installs it into src/main/resources.
# Usage: tools/codegeass/build.sh   (run from the repo root; needs python3, numpy and Pillow)
# The wiki dump in tools/codegeass/wiki is refreshed with wiki/fetch.py + wiki/parse.py.
set -e
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
OUT=$(mktemp -d)
cd "$ROOT/tools/codegeass/gen"
python3 content.py "$OUT"
R="$ROOT/src/main/resources"
rm -rf "$R/assets/codegeass" "$R/data/codegeass" "$R/animecombat/codegeass.json" "$R/animecombat/codegeass_mechs.json"
cp -r "$OUT"/* "$R/"
python3 - "$R" <<'P'
import json, os, sys
R = sys.argv[1]
ap = os.path.join(R, 'animecombat/armor.json')
sp = os.path.join(R, 'animecombat/codegeass_armor_sets.json')
a = json.load(open(ap))
a['sets'] = [x for x in a['sets'] if x.get('ns') != 'codegeass'] + json.load(open(sp))['sets']
json.dump(a, open(ap, 'w'), indent=2, ensure_ascii=False)
os.remove(sp)
print('armor sets:', len(a['sets']))
P
rm -rf "$OUT"
echo "Code Geass pack installed."
