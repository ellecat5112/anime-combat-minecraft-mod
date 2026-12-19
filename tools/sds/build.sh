#!/bin/bash
# Regenerates the Seven Deadly Sins pack and installs it into src/main/resources.
# Usage: tools/sds/build.sh   (run from the repo root; needs python3 + Pillow)
set -e
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
OUT=$(mktemp -d)
cd "$ROOT/tools/sds/gen"
python3 content.py "$OUT"
R="$ROOT/src/main/resources"
rm -rf "$R/assets/sds" "$R/data/sds" "$R/animecombat/sds.json" "$R/animecombat/sds_evolution.json"
cp -r "$OUT"/* "$R/"
python3 - "$R" <<'P'
import json, os, sys
R = sys.argv[1]
fm = os.path.join(R, 'fabric.mod.json')
d = json.load(open(fm))
if 'Seven Deadly Sins' not in d['description']:
    d['description'] = d['description'].replace(' and Bleach packs.', ', Bleach and Seven Deadly Sins packs.')
json.dump(d, open(fm, 'w'))
ap = os.path.join(R, 'animecombat/armor.json')
sp = os.path.join(R, 'animecombat/sds_armor_sets.json')
a = json.load(open(ap))
a['sets'] = [x for x in a['sets'] if x.get('ns') != 'sds'] + json.load(open(sp))['sets']
json.dump(a, open(ap, 'w'), indent=2, ensure_ascii=False)
os.remove(sp)
print('armor sets:', len(a['sets']))
P
rm -rf "$OUT"
# give the regenerated effects their set pieces (domes, pillars, beams, impact frames...)
python3 "$ROOT/tools/vfx/enhance.py" sds
echo "Seven Deadly Sins pack installed."
