#!/bin/bash
# Regenerates the One Piece pack and installs it into src/main/resources.
# Usage: tools/onepiece/build.sh   (run from anywhere; needs python3, numpy and Pillow)
# The wiki dump in tools/onepiece/wiki is refreshed with wiki/fetch.py (+ "fetch.py extras") and wiki/parse.py.
set -e
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
OUT=$(mktemp -d)
cd "$ROOT/tools/onepiece/gen"
python3 content.py "$OUT"
R="$ROOT/src/main/resources"
# only the generated folders: other tools (structures) add their own files under data/onepiece
D="$R/data/onepiece"
rm -rf "$R/assets/onepiece" "$D/animecombat/powers" "$D/animecombat/quests" "$D/animecombat/questlines" "$D/animecombat/catalysts" \
  "$D/animecombat/bosses" "$D/function/summon" "$D/tags/entity_type" "$D/recipe" "$R/animecombat/onepiece.json" \
  "$R/animecombat/onepiece_evolution.json" "$R/animecombat/onepiece_mechs.json"
cp -r "$OUT"/* "$R/"
python3 - "$R" <<'P'
import json, os, sys
R = sys.argv[1]
ap = os.path.join(R, 'animecombat/armor.json')
sp = os.path.join(R, 'animecombat/onepiece_armor_sets.json')
a = json.load(open(ap))
a['sets'] = [x for x in a['sets'] if x.get('ns') != 'onepiece'] + json.load(open(sp))['sets']
json.dump(a, open(ap, 'w'), indent=2, ensure_ascii=False)
os.remove(sp)
print('armor sets:', len(a['sets']))
P
rm -rf "$OUT"
# give the regenerated effects their set pieces (domes, pillars, beams, impact frames...)
python3 "$ROOT/tools/vfx/enhance.py" onepiece
echo "One Piece pack installed."
