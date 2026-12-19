#!/bin/bash
# Regenerates the Dragon Ball pack and installs it into src/main/resources.
# Usage: tools/dragonball/build.sh   (run from anywhere; needs python3, numpy and Pillow)
# The wiki dump in tools/dragonball/wiki is refreshed with wiki/fetch.py and wiki/parse.py.
set -e
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
OUT=$(mktemp -d)
cd "$ROOT/tools/dragonball/gen"
python3 content.py "$OUT"
R="$ROOT/src/main/resources"
# only the generated folders: other tools (structures) add their own files under data/dragonball
D="$R/data/dragonball"
rm -rf "$R/assets/dragonball" "$D/animecombat/powers" "$D/animecombat/quests" "$D/animecombat/questlines" "$D/animecombat/catalysts" \
  "$D/animecombat/bosses" "$D/animecombat/races" "$D/function/summon" "$D/tags/entity_type" "$D/recipe" "$R/animecombat/dragonball.json" \
  "$R/animecombat/dragonball_evolution.json" "$R/animecombat/dragonball_mechs.json"
cp -r "$OUT"/* "$R/"
python3 - "$R" <<'P'
import json, os, sys
R = sys.argv[1]
ap = os.path.join(R, 'animecombat/armor.json')
sp = os.path.join(R, 'animecombat/dragonball_armor_sets.json')
a = json.load(open(ap))
a['sets'] = [x for x in a['sets'] if x.get('ns') != 'dragonball'] + json.load(open(sp))['sets']
json.dump(a, open(ap, 'w'), indent=2, ensure_ascii=False)
os.remove(sp)
print('armor sets:', len(a['sets']))
P
rm -rf "$OUT"
# give the regenerated effects their set pieces (domes, pillars, beams, impact frames...)
python3 "$ROOT/tools/vfx/enhance.py" dragonball
echo "Dragon Ball pack installed."
