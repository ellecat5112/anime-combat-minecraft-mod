#!/bin/bash
# Regenerates the Marvel pack and installs it into src/main/resources.
# Usage: tools/marvel/build.sh   (run from anywhere; needs python3, numpy and Pillow)
# Sizes: MARVEL_WIKI_LIMIT (default 4000) and MARVEL_VARIANT_LIMIT (default 3000), see gen/content.py.
# The Marvel Database dump in tools/marvel/wiki is refreshed with wiki/fetch.py then wiki/parse.py.
set -e
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
OUT=$(mktemp -d)
cd "$ROOT/tools/marvel/gen"
python3 content.py "$OUT"
R="$ROOT/src/main/resources"
# only the generated folders: the structures tool adds its own files under data/marvel (structure, worldgen, loot_table, tags/worldgen)
D="$R/data/marvel"
rm -rf "$R/assets/marvel" "$D/animecombat/powers" "$D/animecombat/quests" "$D/animecombat/questlines" "$D/animecombat/catalysts" \
  "$D/animecombat/bosses" "$D/animecombat/races" "$D/function/summon" "$D/tags/entity_type" "$D/recipe" "$R/animecombat/marvel.json" \
  "$R/animecombat/marvel_evolution.json" "$R/animecombat/marvel_mechs.json"
cp -r "$OUT"/* "$R/"
python3 - "$R" <<'P'
import json, os, sys
R = sys.argv[1]
ap = os.path.join(R, 'animecombat/armor.json')
sp = os.path.join(R, 'animecombat/marvel_armor_sets.json')
a = json.load(open(ap))
a['sets'] = [x for x in a['sets'] if x.get('ns') != 'marvel'] + json.load(open(sp))['sets']
json.dump(a, open(ap, 'w'), indent=2, ensure_ascii=False)
os.remove(sp)
print('armor sets:', len(a['sets']))
P
rm -rf "$OUT"
# give the regenerated effects their set pieces (domes, pillars, beams, impact frames...)
python3 "$ROOT/tools/vfx/enhance.py" marvel
echo "Marvel pack installed."
