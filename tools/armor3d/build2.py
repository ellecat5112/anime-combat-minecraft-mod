"""Batch 2: all armour (existing + new sets) plus new 3D weapons, and the data/lang they need."""
import sys, json, os, shutil, copy
sys.path.insert(0, '/tmp/gen')
import core, sets, sets2, weapons
OUT = sys.argv[1]; SRC = sys.argv[2] if len(sys.argv) > 2 else '/tmp/z/j'
shutil.rmtree(OUT, ignore_errors=True)
rigs = {}
for p in sets.PIECES:
    T, img = core.emit(p, OUT); rigs[p.id] = (core.rig_json(p, T), img)
for w in weapons.WEAPONS: weapons.emit_weapon(w, OUT)
# armor.json: drop model_only everywhere, append new sets
arm = json.load(open(f'{SRC}/animecombat/armor.json'))
for s in arm['sets']:
    for pc in s['pieces']: pc.pop('model_only', None)
tmpl = arm['sets'][0]['pieces'][0]['tier']
lang_armor = json.load(open(f'{SRC}/assets/animecombat_armor/lang/en_us.json'))
for ns_set in sets2.NEW_SETS:
    pieces = []
    for pid, slot, name, desc in ns_set['pieces']:
        pieces.append({'id': pid, 'kind': 'armor', 'slot': slot, 'asset': ns_set['id'], 'rarity': 'epic', 'tier': copy.deepcopy(tmpl),
                       'label': f"{ns_set['ns']}.armor_set.{ns_set['id']}"})
        lang_armor[f"item.{ns_set['ns']}.{pid}"] = name; lang_armor[f"item.{ns_set['ns']}.{pid}.desc"] = desc
        os.makedirs(f"{OUT}/assets/{ns_set['ns']}/items", exist_ok=True)
        json.dump({'model': {'type': 'minecraft:model', 'model': f"{ns_set['ns']}:item/armor/{pid}"}}, open(f"{OUT}/assets/{ns_set['ns']}/items/{pid}.json", 'w'), indent=2)
    names = {'minecraft:strength': 'Strength', 'minecraft:speed': 'Speed', 'minecraft:resistance': 'Resistance', 'minecraft:water_breathing': 'Water Breathing', 'minecraft:fire_resistance': 'Fire Resistance'}
    eff = [names[b['effect']] for b in ns_set['bonus']]
    lang_armor[f"{ns_set['ns']}.armor_set.{ns_set['id']}"] = f"{ns_set['name']} — Full set: {', '.join(eff[:-1])} and {eff[-1]}"
    arm['sets'].append({'id': ns_set['id'], 'ns': ns_set['ns'], 'name': ns_set['name'], 'bonus': ns_set['bonus'], 'pieces': pieces})
os.makedirs(f'{OUT}/animecombat', exist_ok=True)
json.dump(arm, open(f'{OUT}/animecombat/armor.json', 'w'), indent=2, ensure_ascii=False)
os.makedirs(f'{OUT}/assets/animecombat_armor/lang', exist_ok=True)
json.dump(lang_armor, open(f'{OUT}/assets/animecombat_armor/lang/en_us.json', 'w'), indent=2, ensure_ascii=False)
# weapons: register items
WSPEC = {'bound_blunt_cleaver': {'damage': 8, 'speed': -2.6, 'reach': 0.3, 'durability': 2200, 'effect': 'execute'},
         'zenin_heirloom_katana': {'damage': 8, 'speed': -2.2, 'reach': 0.5, 'durability': 2200, 'effect': 'simple'},
         'ishvalan_shamshir': {'damage': 7, 'speed': -1.8, 'reach': 0.3, 'durability': 2000, 'effect': 'simple', 'label': 'fma.label.weapon'},
         'briggs_battle_axe': {'damage': 10, 'speed': -3.0, 'reach': 1.0, 'durability': 2600, 'effect': 'freeze', 'label': 'fma.label.weapon'}}
NSPEC = {'mist_executioner_cleaver': {'archetype': 'greatsword', 'tier': 3, 'element': 'water', 'tag': 'heavy_t3'},
         'chakra_trident_kunai': {'archetype': 'kunai', 'tier': 3, 'element': 'lightning', 'tag': 'shurikenjutsu_t3'}}
packs = {ns: json.load(open(f'{SRC}/animecombat/{ns}.json')) for ns in ('jjk', 'fma')}
tools = json.load(open(f'{SRC}/animecombat/naruto_tools.json'))
langs = {ns: json.load(open(f'{SRC}/assets/{ns}/lang/en_us.json')) for ns in ('naruto', 'jjk', 'fma')}
for w in weapons.WEAPONS:
    langs[w.ns][f'item.{w.ns}.{w.id}'] = w.wname; langs[w.ns][f'item.{w.ns}.{w.id}.desc'] = w.desc
    if w.ns == 'naruto':
        s = NSPEC[w.id]
        tools['tools'].append({'id': w.id, 'archetype': s['archetype'], 'tier': s['tier'], 'element': s['element'], 'canon': True})
        tagf = f'{SRC}/data/naruto/tags/item/weapons/{s["tag"]}.json'; tag = json.load(open(tagf)); tag['values'].append(f'naruto:{w.id}')
        os.makedirs(f'{OUT}/data/naruto/tags/item/weapons', exist_ok=True)
        json.dump(tag, open(f'{OUT}/data/naruto/tags/item/weapons/{s["tag"]}.json', 'w'), indent=2)
    else:
        packs[w.ns]['items'].append(dict({'id': w.id, 'kind': 'tool'}, **WSPEC[w.id]))
for ns, d in packs.items(): json.dump(d, open(f'{OUT}/animecombat/{ns}.json', 'w'), indent=2, ensure_ascii=False)
json.dump(tools, open(f'{OUT}/animecombat/naruto_tools.json', 'w'), indent=2, ensure_ascii=False)
for ns, d in langs.items():
    os.makedirs(f'{OUT}/assets/{ns}/lang', exist_ok=True); json.dump(d, open(f'{OUT}/assets/{ns}/lang/en_us.json', 'w'), indent=2, ensure_ascii=False)
json.dump({k: v[0] for k, v in rigs.items()}, open('/tmp/rigs_cache.json', 'w'))
print('pieces', len(sets.PIECES), 'weapons', len(weapons.WEAPONS))
# look index: every armour item must be listed for the look layer to find it
for ns in ('naruto', 'jjk', 'fma'):
    idx = json.load(open(f'{SRC}/assets/{ns}/looks/index.json'))
    for s in arm['sets']:
        if s['ns'] != ns: continue
        for pc in s['pieces']: idx.setdefault('armor', {})[f'{ns}:{pc["id"]}'] = f'armor/{pc["id"]}'
    json.dump(idx, open(f'{OUT}/assets/{ns}/looks/index.json', 'w'), indent=2)
print('index updated')
