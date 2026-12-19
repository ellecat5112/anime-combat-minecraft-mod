#!/bin/bash
# Regenerates the DC pack and installs it into src/main/resources.
# Usage: tools/dc/build.sh   (run from anywhere; needs python3, numpy and Pillow; about five minutes)
# The wiki dump in tools/dc/wiki is refreshed with wiki/fetch.py.
set -e
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
OUT=$(mktemp -d)
cd "$ROOT/tools/dc/gen"
python3 content.py "$OUT"
R="$ROOT/src/main/resources"
# only the generated folders: tools/structures adds its own files under data/dc (structures, worldgen, loot tables)
D="$R/data/dc"
rm -rf "$R/assets/dc" "$D/animecombat/powers" "$D/animecombat/quests" "$D/animecombat/questlines" "$D/animecombat/catalysts" \
  "$D/animecombat/bosses" "$D/animecombat/races" "$D/function/summon" "$D/tags/entity_type" "$D/recipe" "$R/animecombat/dc.json" \
  "$R/animecombat/dc_evolution.json"
cp -r "$OUT"/* "$R/"
python3 - "$R" <<'P'
import json, os, sys
R = sys.argv[1]
ap = os.path.join(R, 'animecombat/armor.json')
sp = os.path.join(R, 'animecombat/dc_armor_sets.json')
a = json.load(open(ap))
a['sets'] = [x for x in a['sets'] if x.get('ns') != 'dc'] + json.load(open(sp))['sets']
json.dump(a, open(ap, 'w'), indent=2, ensure_ascii=False)
os.remove(sp)
print('armor sets:', len(a['sets']))
P
rm -rf "$OUT"
# give the regenerated effects their set pieces (domes, pillars, beams, impact frames...)
python3 "$ROOT/tools/vfx/enhance.py" dc
echo "DC pack installed."
