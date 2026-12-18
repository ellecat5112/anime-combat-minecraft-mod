#!/bin/bash
# Builds animecombat-0.1.0-bleach.jar from a base jar ($1) + generated Bleach overlay.
set -e
BASE=${1:-/tmp/jar/animecombat-0.1.0.jar}
OUTJAR=${2:-/home/user/bleach/build/animecombat-0.1.0-bleach.jar}
B=/home/user/bleach/build; rm -rf $B/jar && mkdir -p $B/jar && cd $B/jar
unzip -q "$BASE"
rm -rf assets/bleach data/bleach animecombat/bleach.json animecombat/bleach_evolution.json animecombat/bleach_armor_sets.json
cp -r /tmp/bleach_overlay/* .
cp /home/user/bleach/overlay/dev/animecombat/jjk/JjkContent.class dev/animecombat/jjk/
cp /home/user/bleach/overlay/dev/animecombat/client/look/Looks.class dev/animecombat/client/look/
mkdir -p dev/animecombat/bleach && cp /home/user/bleach/out/dev/animecombat/bleach/*.class dev/animecombat/bleach/
for c in /home/user/bleach/overlay-extra/*.class; do [ -e "$c" ] && cp "$c" "$(cat ${c%.class}.path)"; done 2>/dev/null || true
python3 - <<'P'
import json
d=json.load(open('fabric.mod.json'))
m=d['entrypoints']['main']
if 'dev.animecombat.bleach.BleachEvolution' not in m: m.append('dev.animecombat.bleach.BleachEvolution')
if 'Bleach' not in d['description']: d['description']+=' Includes the Naruto, Jujutsu Kaisen, Fullmetal Alchemist and Bleach packs.'
json.dump(d,open('fabric.mod.json','w'))
a=json.load(open('animecombat/armor.json'))
b=json.load(open('animecombat/bleach_armor_sets.json'))['sets']
a['sets']=[x for x in a['sets'] if x.get('ns')!='bleach']+b
json.dump(a,open('animecombat/armor.json','w'),indent=2,ensure_ascii=False)
import os; os.remove('animecombat/bleach_armor_sets.json')
print('armor sets:',len(a['sets']))
P
rm -f "$OUTJAR"; zip -q -r -X "$OUTJAR" .
ls -la "$OUTJAR"
