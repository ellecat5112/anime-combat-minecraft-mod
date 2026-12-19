"""Generates the whole One Piece pack into an overlay folder that is copied over src/main/resources
(see ../build.sh).

    python3 content.py <out_dir>

Writes:
  animecombat/onepiece.json            characters (hand roster + rank and file + every wiki character and
                                       their transformations), weapons, Devil Fruits and materials (read by
                                       JjkContent; Devil Fruits by OnePiece.java)
  animecombat/onepiece_evolution.json  weapon stages and transformations (read by PackEvolution)
  animecombat/onepiece_mechs.json      every ship (rideable, sails on water) and the fleet lines (read by MechContent)
  animecombat/onepiece_armor_sets.json 3D outfit sets, merged into animecombat/armor.json by build.sh
  assets/onepiece                      rigs, textures, item models (weapons, fruits, ship keys, outfits), lang, VFX
  data/onepiece                        powers (characters, Devil Fruits, ship armaments), quests, questlines,
                                       Vivre Cards (catalysts), bosses, recipes, summon functions and entity tags
"""
import hashlib
import json
import os
import random
import re
import sys

import numpy as np
from PIL import Image

import kit
from kit import NS
from materials import build_atlas
import materials as M
import wikitext as W
import fruits as FR
import roster
from roster import C as ROSTER, SUMMONS, GRUNT_IDS
from powers import A
import wikigen
import weapons as WP
import ships as SH
import beasts
import op_armor
from op_skins import paint
import core as armor_core
from render import rig_scene, rot_x, rot_y

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/op_overlay'
RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'src', 'main', 'resources')
LANG = {}
FILES = 0

# JjkContent keys characters by path only and MechContent keys mechs by path only: stay clear of the other packs
OTHER_IDS, OTHER_MECHS = set(), set()
for pack in ('jjk', 'fma', 'bleach', 'sds', 'codegeass'):
    path = os.path.join(RES, 'animecombat', pack + '.json')
    if os.path.exists(path):
        OTHER_IDS |= {c['id'] for c in json.load(open(path))['characters']}
    path = os.path.join(RES, 'animecombat', pack + '_mechs.json')
    if os.path.exists(path):
        OTHER_MECHS |= {m['id'] for m in json.load(open(path))['mechs']}

# bosses that guard a landmark from tools/structures/one_piece.py (keep the two in step)
GUARDIANS = {'arlong': 'arlong_park', 'crocodile': 'alubarna_palace', 'enel': 'shandora', 'rob_lucci': 'tower_of_justice', 'sengoku': 'marineford',
             'kaido': 'onigashima'}


def w(path, obj):
    global FILES
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8') as f:
        if isinstance(obj, (dict, list)):
            json.dump(obj, f, indent=1 if path.startswith('animecombat/') else None, ensure_ascii=False,
                      separators=None if path.startswith('animecombat/') else (',', ':'))
        else:
            f.write(obj)
    FILES += 1


def img(path, im):
    global FILES
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    im.save(full, optimize=True)
    FILES += 1


def clean(s):
    return ' '.join(str(s).replace('"', "'").split())


# ==================================================================================== item atlas first
# (beast rigs register extra fx_ materials on the fly; the weapon atlas must not see them)
atlas_path = os.path.join(OUT, f'assets/{NS}/textures/item/weapon/atlas.png')
os.makedirs(os.path.dirname(atlas_path), exist_ok=True)
ATLAS = build_atlas(atlas_path)
FILES += 1
ATLAS_MATS = set(M.MATERIALS)

# ==================================================================================== fruits
print('fruits ...', flush=True)
FRUITS = FR.build()
FRUIT = {f['id']: f for f in FRUITS}
FRUIT_BY_TITLE = {f['title']: f for f in FRUITS}

# ==================================================================================== roster + wiki
print('characters ...', flush=True)
WEAPONS = list(WP.WEAPONS)
WEAPON_IDS = {x['id'] for x in WEAPONS}
ARCH_STATS = {'sword': (8, -2.4, 0.0, 'simple'), 'dagger': (6, -1.8, 0.0, 'simple'), 'gun': (5, -2.6, 0.0, 'gun'), 'rifle': (6, -2.8, 0.0, 'gun'),
              'slingshot': (4, -2.4, 0.0, 'gun'), 'cannon': (9, -3.2, 0.0, 'explode'), 'spear': (8, -2.8, 1.0, 'simple'),
              'trident': (8, -2.8, 1.0, 'simple'), 'axe': (10, -3.0, 0.0, 'simple'), 'club': (10, -3.2, 0.0, 'cloud'),
              'whip': (6, -2.2, 1.5, 'chain'), 'staff': (7, -2.4, 0.5, 'simple'), 'claw': (7, -1.8, 0.0, 'festering'),
              'bow': (5, -2.6, 0.0, 'gun'), 'explosive': (7, -2.8, 0.0, 'explode'), 'flask': (5, -2.4, 0.0, 'festering')}


def make_weapon(owner_id, owner_name, arch, s, wiki_title):
    """A procedural weapon for a wiki character (named after its wiki page when it has one)."""
    name = clean(re.sub(r'\s*\(.*?\)', '', wiki_title)) if wiki_title else f"{owner_name}'s {arch.title()}"
    wid = W.slug(name)[:40] if wiki_title else f'{owner_id}_{arch}'[:44]
    base = wid
    k = 2
    while wid in WEAPON_IDS:
        wid = f'{base}_{k}'
        k += 1
    WEAPON_IDS.add(wid)
    dmg, spd, reach, eff = ARCH_STATS.get(arch, ARCH_STATS['sword'])
    a = arch
    WEAPONS.append(WP.W(wid, name, owner_id, eff, WP.S(arch, name, lambda wid=wid, a=a, s=s: WP.build_weapon(wid, a, s), dmg + (s % 3), spd, reach),
                        wiki=wiki_title or name, desc=None))
    return wid


for c in ROSTER:
    if c['id'] in OTHER_IDS:
        c['id'] += '_op'
HAND_TITLES = {c['wiki'] for c in ROSTER}
HAND_IDS = {c['id'] for c in ROSTER}
SHIPS = SH.SHIPS
for sp in SHIPS:
    while sp['id'] in OTHER_MECHS or sp['id'] in HAND_IDS:
        sp['id'] += '_ship'
SHIP_IDS = {sp['id'] for sp in SHIPS}
RESERVED = HAND_IDS | OTHER_IDS | SHIP_IDS | set(FRUIT)
WIKI = wikigen.build(HAND_TITLES, RESERVED, FRUIT_BY_TITLE, WP.BY_WIKI, make_weapon)
ALL = ROSTER + WIKI
WEAPON = {x['id']: x for x in WEAPONS}
print(f'{len(ROSTER)} hand + {len(WIKI)} wiki characters, {len(WEAPONS)} weapons', flush=True)

# ==================================================================================== VFX & abilities
SOUNDS = {
    'slash': 'minecraft:entity.player.attack.sweep', 'projectile': 'minecraft:entity.firework_rocket.blast', 'beam': 'minecraft:entity.warden.sonic_boom',
    'blink': 'minecraft:entity.enderman.teleport', 'dash': 'minecraft:entity.player.attack.knockback', 'area_burst': 'minecraft:entity.generic.explode',
    'self': 'minecraft:block.beacon.power_select', 'field': 'minecraft:block.respawn_anchor.charge', 'construct': 'minecraft:block.stone.break',
    'cone': 'minecraft:entity.player.attack.sweep', 'barrage': 'minecraft:entity.firework_rocket.blast', 'pull': 'minecraft:entity.evoker.cast_spell',
    'strike': 'minecraft:entity.player.attack.crit', 'infinity': 'minecraft:block.beacon.activate', 'repulse': 'minecraft:entity.generic.explode',
    'eruption': 'minecraft:entity.generic.explode', 'mark': 'minecraft:block.beacon.ambient', 'vortex': 'minecraft:entity.evoker.prepare_summon',
    'slam': 'minecraft:entity.iron_golem.attack', 'domain': 'minecraft:entity.wither.spawn', 'swap': 'minecraft:entity.illusioner.mirror_move',
    'summon': 'minecraft:entity.evoker.prepare_summon', 'freeze_frame': 'minecraft:block.glass.break',
}


def vfx(beh, c1, c2, ult):
    if beh == 'onepiece:conquerors_haki':          # black-and-red lightning crackles outward; the camera shakes
        return {'parts': [
            {'type': 'sound', 'anchor': 'source', 'sound': 'minecraft:entity.warden.roar', 'volume': 1.0, 'pitch': 0.6, 'pitch_variance': 0.05},
            {'type': 'ring', 'anchor': 'source', 'offset': [0, 1.0, 0], 'start_radius': 0.5, 'end_radius': 14.0, 'duration': 14, 'segments': 48,
             'color': '#C83040'},
            {'type': 'ring', 'anchor': 'source', 'offset': [0, 0.2, 0], 'start_radius': 0.5, 'end_radius': 10.0, 'duration': 18, 'segments': 48,
             'color': '#1A0A20'},
            {'type': 'aura', 'anchor': 'source', 'radius': 1.4, 'height': 2.4, 'duration': 30, 'particle': 'minecraft:electric_spark', 'density': 8,
             'follow': True, 'color': '#C83040'},
            {'type': 'camera', 'anchor': 'source', 'shake': 0.8, 'shake_ticks': 14, 'fov_punch': 0.08, 'radius': 24, 'hitstop': 4}]}
    if beh == 'codegeass:future_sight':            # Observation Haki: a quiet pulse
        return {'parts': [
            {'type': 'sound', 'anchor': 'source', 'sound': 'minecraft:block.amethyst_block.chime', 'volume': 1.0, 'pitch': 0.8, 'pitch_variance': 0.05},
            {'type': 'ring', 'anchor': 'source', 'offset': [0, 1.6, 0], 'start_radius': 0.3, 'end_radius': 6.0, 'duration': 14, 'segments': 40,
             'color': '#A0C8F0'}]}
    parts = [{'type': 'sound', 'anchor': 'source', 'sound': SOUNDS.get(beh, 'minecraft:entity.player.attack.sweep'),
              'volume': 1.0, 'pitch': 0.8 if ult else 1.1, 'pitch_variance': 0.1}]
    if beh in ('slash', 'cone', 'strike', 'dash'):
        for k, roll in enumerate((-30, 30) if beh != 'strike' else (0,)):
            parts.append({'type': 'slash', 'anchor': 'target' if beh == 'strike' else 'source', 'delay': k, 'offset': [0, 1.1, 0],
                          'radius': 2.4 if ult else 1.6, 'arc': 170, 'roll': roll, 'duration': 4, 'segments': 24, 'thickness': 0.08,
                          'color': c2, 'glow_color': c1, 'edge_color': '#000000'})
    if beh in ('projectile', 'beam', 'barrage'):
        parts.append({'type': 'projectile', 'anchor': 'source', 'offset': [0, 1.4, 0], 'speed': 5.0 if beh != 'beam' else 9.0, 'lifetime': 6,
                      'head_particle': 'minecraft:end_rod', 'trail_particle': 'minecraft:electric_spark',
                      'trail_density': 3 if beh == 'beam' else 2, 'size': 0.6 if ult else 0.35, 'color': c1})
    if beh in ('area_burst', 'eruption', 'slam', 'repulse', 'domain', 'field', 'vortex', 'infinity', 'self', 'mark'):
        parts.append({'type': 'ring', 'anchor': 'source' if beh in ('self', 'infinity', 'field', 'domain', 'area_burst', 'mark') else 'target',
                      'offset': [0, 0.2, 0], 'start_radius': 0.5, 'end_radius': 6 if ult else 3.5, 'duration': 10, 'segments': 40, 'color': c1})
        parts.append({'type': 'aura', 'anchor': 'source', 'radius': 1.2, 'height': 2.2, 'duration': 30 if ult else 16,
                      'particle': 'minecraft:end_rod', 'density': 6, 'follow': True, 'color': c2})
    parts.append({'type': 'burst', 'anchor': 'target', 'offset': [0, 1, 0], 'particle': 'minecraft:crit', 'count': 20 if ult else 8,
                  'spread': 0.6, 'speed': 0.15, 'color': c2})
    parts.append({'type': 'camera', 'anchor': 'source', 'shake': 0.5 if ult else 0.15, 'shake_ticks': 10 if ult else 4,
                  'fov_punch': 0.06 if ult else 0.02, 'radius': 14})
    if ult:
        parts[-1]['hitstop'] = 3
    return {'parts': parts}


VFX_DONE = set()


def vfx_ref(beh, c1, c2, ult):
    """VFX are shared: one file per (behaviour, colours, ultimate), not one per ability."""
    key = hashlib.md5(f'{beh}|{c1}|{c2}|{ult}'.encode()).hexdigest()[:10]
    name = re.sub(r'[^a-z_]', '_', beh.split(':')[-1]) + '_' + key
    if name not in VFX_DONE:
        VFX_DONE.add(name)
        w(f'assets/{NS}/animecombat_vfx/fx/{name}.json', vfx(beh, c1.upper(), c2.upper(), ult))
    return f'{NS}:fx/{name}'


BASE = {
    'slash': ('stamina', 70, {'range': 6, 'count': 1, 'percent': 0.1, 'width': 1, 'knockback': 1.2}),
    'projectile': ('spirit', 45, {'range': 30}),
    'beam': ('spirit', 160, {'range': 40, 'width': 0.8, 'pierce': 1}),
    'blink': ('stamina', 40, {'distance': 12, 'radius': 0}),
    'dash': ('stamina', 60, {'distance': 10, 'knockback': 1.2}),
    'area_burst': ('spirit', 160, {'radius': 5, 'knockback': 0.8}),
    'self': ('spirit', 600, {}),
    'field': ('spirit', 400, {'range': 16, 'radius': 5, 'duration': 100, 'interval': 20, 'on_self': 1, 'follow': 1}),
    'construct': ('spirit', 120, {'shape': 'pillar', 'range': 16, 'height': 3, 'duration': 60, 'launch': 0.6}),
    'cone': ('stamina', 120, {'range': 5, 'angle': 70, 'knockback': 1.2}),
    'barrage': ('spirit', 200, {'count': 6, 'spread': 24, 'range': 24, 'knockback': 0.6}),
    'pull': ('spirit', 120, {'radius': 8, 'pull': 1.2}),
    'strike': ('stamina', 80, {'range': 4.5, 'chance': 0.3, 'crit': 2.0, 'knockback': 0.8}),
    'infinity': ('spirit', 400, {'duration': 120, 'radius': 3.5, 'absorption': 20}),
    'repulse': ('spirit', 120, {'range': 20, 'radius': 4.5, 'knockback': 3, 'launch': 0.6}),
    'eruption': ('spirit', 200, {'range': 30, 'radius': 4, 'launch': 0.5}),
    'mark': ('spirit', 120, {'range': 28, 'duration': 300, 'count': 1, 'spread': 10, 'effects': 'glowing:15:0'}),
    'vortex': ('spirit', 220, {'range': 24, 'radius': 5, 'duration': 50, 'pull': 0.4}),
    'slam': ('stamina', 100, {'distance': 8, 'radius': 5}),
    'domain': ('spirit', 1200, {'radius': 10, 'duration': 200, 'interval': 20, 'burnout': 400, 'barrier': 1}),
    'swap': ('spirit', 60, {'range': 24, 'others': 1}),
    'summon': ('spirit', 600, {'entity': 'minecraft:wolf', 'count': 2, 'duration': 400, 'health': 30}),
    'freeze_frame': ('spirit', 80, {'range': 10, 'duration': 40, 'freeze_seconds': 4}),
    # Observation Haki reuses the Code Geass future-sight executor; Conqueror's Haki is this pack's own (OnePieceExecutors.java)
    'codegeass:future_sight': ('spirit', 700, {'duration': 300}),
    'onepiece:conquerors_haki': ('spirit', 900, {'radius': 12, 'threshold': 0.3, 'stun': 80}),
}
STAGE_REQ = [(20, 15), (45, 40), (75, 70)]
NO_DMG = ('self', 'infinity', 'summon', 'codegeass:future_sight', 'blink')


def behavior_id(b):
    return b if ':' in b else f'animecombat:{b}'


def build_ability(power, ab, palette, quest=True):
    res, cd, params = BASE[ab['behavior']]
    params = dict(params)
    params.update(ab['params'])
    if ab['damage'] is not None and ab['behavior'] not in NO_DMG:
        params['damage'] = ab['damage']
        params['scale_' + (ab['resource'] or res)] = 0.012
    st = ab['stage']
    stam, spir = STAGE_REQ[min(st, 2)]
    resource = ab['resource'] or res
    cost = round((8 + ab['damage'] * 0.35) if ab['damage'] else 30, 1)
    if ab['ultimate']:
        cost = max(cost, 50)
    req = {'stamina': stam} if resource == 'stamina' else {'spirit': spir}
    if st >= 1:
        req = {'stamina': stam, 'spirit': spir}
    tags = [f'category/{["base", "awakened", "full_power"][min(st, 2)]}']
    if ab['ultimate']:
        tags.append('animecombat:ultimate')
    if 'haki' in ab['behavior'] or ab['id'].endswith('_haki'):
        tags.append('onepiece/haki')
    out = {'id': ab['id'], 'name': clean(ab['name']), 'requirements': req, 'costs': {resource: cost},
           'cooldown': ab['cooldown'] or (cd * (3 if ab['ultimate'] else 1)), 'behavior': behavior_id(ab['behavior']), 'params': params,
           'vfx': vfx_ref(ab['behavior'], palette[0], palette[1], ab['ultimate']), 'tags': tags}
    if quest:
        q = power['quests'][min(st, len(power['quests']) - 1)]
        out['unlock'] = [{'quest': f'{NS}:{power["id"]}/{q[0]}', 'hint': f"Complete the quest '{power['name']} — {q[1]}'."}]
    return out


def make_power(cid, name, desc, abilities, palette, stage_names, ally, boss, tags, target, target_text, icon='minecraft:compass'):
    power = {'id': cid, 'name': name, 'quests': [(['trial', 'awaken', 'final'][i], n) for i, n in enumerate(stage_names)]}
    abl = [build_ability(power, a, palette) for a in abilities]
    unlock = [{'quest': f'{NS}:{cid}/trial', 'hint': f"Complete the quest '{name} — {stage_names[0]}'."}]
    if boss:
        unlock.append({'boss': f'{NS}:{cid}', 'hint': f'Defeat {name} (/function {NS}:summon/{cid}).'})
    w(f'data/{NS}/animecombat/powers/{cid}.json', {
        'name': name, 'description': clean(desc), 'icon': icon, 'requirements': {'stamina': 15},
        'tags': list(tags) + [f'tier/{min(5, 1 + len(stage_names))}'], 'unlock': unlock, 'abilities': abl, 'modes': []})
    steps = []
    for i, (key, sname) in enumerate(power['quests']):
        stage_abs = [a for a in abilities if min(a['stage'], len(stage_names) - 1) == i]
        prev_abs = [a for a in abilities if min(a['stage'], len(stage_names) - 1) == i - 1]
        stam, spir = STAGE_REQ[min(i, 2)]
        if i == 0:
            objectives = [{'id': 'stat', 'type': 'reach_stat', 'target': 'animecombat:stamina', 'count': stam, 'description': f'Reach {stam} Stamina'}]
            if ally:
                objectives.append({'id': 'spar', 'type': 'trigger', 'target': f'{NS}:spar/{cid}', 'count': 1,
                                   'description': f'Spar with {name} until they yield'})
            else:
                objectives.append({'id': 'hunt', 'type': 'kill_entity', 'target': target, 'count': 10, 'description': f'Defeat 10 {target_text}'})
        else:
            objectives = [{'id': 'stat', 'type': 'reach_stat', 'target': 'animecombat:spirit', 'count': spir, 'description': f'Reach {spir} Spirit'}]
            for k, a in enumerate(prev_abs[:2]):
                objectives.append({'id': f'a{k}', 'type': 'use_ability', 'target': f'{NS}:{cid}/{a["id"]}', 'count': 8 + 4 * i,
                                   'description': f'Use {clean(a["name"])} {8 + 4 * i} times'})
            objectives.append({'id': 'hunt', 'type': 'kill_entity', 'target': target, 'count': 15 * i, 'description': f'Defeat {15 * i} {target_text}'})
        learn = ', '.join(clean(a['name']) for a in stage_abs) or sname
        quest = {'name': f'{name} — {sname}',
                 'description': f'Prove you can wield the power of {name}.' if i == 0 else f'Awaken {sname}. Unlocks: {learn}.',
                 'requirements': {'stamina': max(5, stam - 5)}, 'objectives': objectives,
                 'rewards': [{'type': 'stat_points', 'amount': 5 + 3 * i},
                             {'type': 'resource', 'resource': 'animecombat:spirit' if i else 'animecombat:stamina'}]}
        if i:
            quest['prerequisites'] = [f'{NS}:{cid}/{power["quests"][i - 1][0]}']
        w(f'data/{NS}/animecombat/quests/{cid}/{key}.json', quest)
        steps.append(f'{NS}:{cid}/{key}')
    w(f'data/{NS}/animecombat/questlines/{cid}.json', {
        'name': f'Path of {name}', 'description': f'Every stage of {name}: ' + ' > '.join(stage_names) + '.',
        'steps': steps, 'rewards': [{'type': 'stat_points', 'amount': 12}]})
    w(f'data/{NS}/animecombat/catalysts/{cid}_vivre_card.json', {
        'name': f'Vivre Card: {name}', 'hint': f'Holds all of {name}. Found in the One Piece: Vivre Cards creative tab.', 'icon': 'minecraft:paper',
        'requirements': {'stamina': 15}, 'unlocks': {'powers': [f'{NS}:{cid}'], 'abilities': [f'{NS}:{cid}/{a["id"]}' for a in abl], 'modes': []}})
    if boss:
        w(f'data/{NS}/animecombat/bosses/{cid}.json', {'name': name, 'description': clean(desc), 'entity': f'{NS}:{cid}', 'min_damage_share': 0.15,
                                                      'rewards': [{'type': 'stat_points', 'amount': 10}]})
    return abl


def egg(primary, secondary):
    from skins import H
    p, s = H(primary), H(secondary)
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    px = im.load()
    rnd = random.Random(primary + secondary)
    for y in range(2, 15):
        half = int(5.2 * (1 - ((y - 9.5) / 7.0) ** 2) ** 0.5 + 0.5) if abs(y - 9.5) < 7 else 0
        for x in range(8 - half, 8 + half):
            c = s if rnd.random() < 0.22 else p
            edge = x in (8 - half, 8 + half - 1) or y in (2, 14)
            px[x, y] = tuple(int(v * (0.65 if edge else 1)) for v in c[:3]) + (255,)
    return im


def summon_fn(cid, name, faction, boss, word):
    tag = 'animecombat_boss' if boss else (f'{NS}_ally' if faction == 'ally' else f'{NS}_summoned')
    w(f'data/{NS}/function/summon/{cid}.mcfunction',
      f'# Summons {name} ({faction}).\nsummon {NS}:{cid} ~ ~ ~ {{Tags:["{tag}","{NS}_summoned"],PersistenceRequired:1b}}\n'
      f'tellraw @s {{text:"{name} {word}.",color:"{"gold" if faction == "ally" else "dark_red"}"}}\n')


def icon(rig, tex, size=32, yaw=-35):
    """A 3D render of a rig, cropped square: item icons for ship keys."""
    im = rig_scene(rig, np.array(tex).astype(float)).render(160, view=rot_x(-12) @ rot_y(yaw), margin=0.04)
    bb = im.getbbox()
    if bb:
        im = im.crop(bb)
    side = max(im.size)
    sq = Image.new('RGBA', (side, side), (0, 0, 0, 0))
    sq.alpha_composite(im, ((side - im.size[0]) // 2, (side - im.size[1]) // 2))
    return sq.resize((size, size), Image.LANCZOS)


def item_model(path, tex):
    w(f'assets/{NS}/models/item/{path}.json', {'parent': 'minecraft:item/generated', 'textures': {'layer0': f'{NS}:item/{path}'}})


# ==================================================================================== weapons
print('weapons ...', flush=True)
EFFECT_TEXT = {
    'gun': 'Right-click: fire', 'slash': 'Right-click: a flying slash', 'chain': 'Right-click: lash out and yank a target',
    'execute': 'Kills weakened foes outright', 'flame': 'Sets targets alight', 'simple': 'A pure, honed edge',
    'nullify': 'Seastone: drains the power of Devil Fruit users', 'festering': 'Its wounds rot and fester', 'cloud': 'Pure force: sends targets flying',
    'explode': 'Each hit detonates', 'lightning': 'Right-click: call down a bolt', 'freeze': 'Freezes what it strikes',
}
for k, v in EFFECT_TEXT.items():
    LANG[f'{NS}.tool.effect.{k}'] = v
LANG[f'{NS}.label.weapon'] = 'One Piece Weapon'
LANG[f'{NS}.label.meito'] = 'Meito'
LANG[f'{NS}.evolve.player'] = '%s has evolved: %s!'
LANG[f'{NS}.evolve.mob'] = '%s: "%s"'
items, evolution = [], {}
names = {c['id']: c['name'] for c in ALL}
for wp in WEAPONS:
    wid, stages = wp['id'], wp['stages']
    first = stages[0]
    items.append({'id': wid, 'kind': 'tool', 'damage': first['damage'], 'speed': first['speed'], 'reach': first['reach'], 'durability': 4000,
                  'effect': wp['effect'], 'label': f'{NS}.label.{wp.get("label", "weapon")}'})
    LANG[f'item.{NS}.{wid}'] = clean(first['name'])
    owner = names.get(wp['owner']) if wp['owner'] else None
    chain = ' > '.join(s['name'] for s in stages)
    LANG[f'item.{NS}.{wid}.desc'] = clean(wp['desc'] or (f"{owner}'s weapon." if owner else 'A weapon of the Grand Line.')) + \
        (f' It evolves as its wielder grows: {chain}.' if len(stages) > 1 else '')
    cases = []
    for st in stages:
        model = st['fn']().export(ATLAS)
        w(f'assets/{NS}/models/item/weapon/{wid}_{st["id"]}.json', model)
        cases.append({'when': st['id'], 'model': {'type': 'minecraft:model', 'model': f'{NS}:item/weapon/{wid}_{st["id"]}'}})
    w(f'assets/{NS}/items/{wid}.json', {'model': {'type': 'minecraft:select', 'property': 'minecraft:custom_model_data', 'index': 0,
                                                    'cases': cases, 'fallback': cases[0]['model']}})
    evolution[f'{NS}:{wid}'] = {'stages': [
        {k: v for k, v in dict(id=st['id'], name=st['name'], damage=st['damage'], speed=st['speed'], reach=st['reach'],
                               mob_health=st['mob_health'], shout=st['shout'], rarity=st['rarity']).items() if v is not None}
        for st in stages]}
assert not (set(M.MATERIALS) - ATLAS_MATS), 'weapons used materials missing from the atlas'

# ==================================================================================== Devil Fruits
print('devil fruits ...', flush=True)
KIND_WORD = {'paramecia': 'Paramecia', 'logia': 'Logia', 'zoan': 'Zoan', 'ancient_zoan': 'Ancient Zoan', 'mythical_zoan': 'Mythical Zoan',
             'artificial_zoan': 'Artificial Zoan (SMILE)'}
fruit_users = {}
for c in ALL:
    if c.get('fruit'):
        fruit_users.setdefault(c['fruit'], []).append(c['name'])
for fr in FRUITS:
    fid = fr['id']
    abl = FR.fruit_abilities(fr, 8)
    pal = fr['colors']
    power = {'id': fid, 'name': fr['name'], 'quests': [('eat', 'Eat')]}
    built = [build_ability(power, a, pal, quest=False) for a in abl]
    users = fruit_users.get(fid, [])
    desc = clean(f"{KIND_WORD[fr['kind']]} Devil Fruit" + (f" ({fr['english']})" if fr['english'] else '') + '. ' +
                 (re.split(r'(?<=\.)\s', fr['desc'])[0][:220] if fr['desc'] else ''))
    w(f'data/{NS}/animecombat/powers/{fid}.json', {
        'name': fr['name'], 'description': desc + ' Granted by eating the fruit: one fruit per body, and the sea no longer welcomes you.',
        'icon': 'minecraft:apple', 'requirements': {}, 'tags': ['onepiece/devil_fruit', f'onepiece/{fr["kind"]}', 'tier/4'],
        'abilities': built, 'modes': []})
    items.append({'id': fid, 'kind': 'devil_fruit', 'power': f'{NS}:{fid}', 'fruit_type': fr['kind'], 'rarity': 'epic'})
    img(f'assets/{NS}/textures/item/fruit/{fid}.png', FR.icon(pal[0], pal[1], fr['kind'], W.seed(fid)))
    item_model(f'fruit/{fid}', None)
    w(f'assets/{NS}/items/{fid}.json', {'model': {'type': 'minecraft:model', 'model': f'{NS}:item/fruit/{fid}'}})
    LANG[f'item.{NS}.{fid}'] = fr['name']
    LANG[f'item.{NS}.{fid}.desc'] = desc + (f' Eaten by {", ".join(users[:3])}.' if users else '')
    LANG[f'item.{NS}.{fid}.kind'] = KIND_WORD[fr['kind']]
LANG.update({
    f'{NS}.fruit.eaten': 'You ate the %s! Its power is yours, but the sea has rejected you.',
    f'{NS}.fruit.second': 'Your body tears itself apart: no one can hold two Devil Fruits!',
    f'{NS}.fruit.already': 'You already hold the power of the %s.',
    f'{NS}.fruit.hint': 'Eat to gain its power. One fruit per body. Devil Fruit users sink in water.',
    f'{NS}.fruit.sinking': 'The sea drains your strength...',
    f'{NS}.haki.conqueror': '%s unleashes Supreme King Haki!',
    f'{NS}.haki.fainted': '%s was overwhelmed and fainted.',
})

# materials: Seastone (crafting, cuffs) and Cola (refuels ships like an Energy Filler)
MAT_ITEMS = [('seastone', 'Seastone', 'A sea-hardened stone that holds the power of the sea itself. Devil Fruit users go weak at its touch.',
              ('#5A6E78', '#A8C8D0'), 'relic'),
             ('cola', 'Cola', "Franky's fuel. Refills a ship's energy: right-click a ship you own, or hold it while aboard.", ('#3A1A10', '#E8E4D8'),
              'cola')]


def gem(c1, c2, shape):
    from skins import H
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    px = im.load()
    a, b = H(c1), H(c2)
    for y in range(16):
        for x in range(16):
            if shape == 'stone' and abs(x - 8) * 0.9 + abs(y - 9) * 1.1 <= 6:
                px[x, y] = b if (x * 3 + y * 5) % 7 == 0 else a
            if shape == 'bottle' and ((6 <= x <= 9 and 1 <= y <= 5) or (4 <= x <= 11 and 6 <= y <= 14)):
                px[x, y] = (200, 40, 40, 255) if 8 <= y <= 10 and 4 <= x <= 11 else (b if x in (5,) and y > 6 else a)
    return im


for mid, mname, mdesc, (c1, c2), kind in MAT_ITEMS:
    items.append({'id': mid, 'kind': kind, 'rarity': 'uncommon', 'stack': 64} if kind == 'relic' else
                 {'id': mid, 'kind': kind, 'rarity': 'uncommon'})
    img(f'assets/{NS}/textures/item/{mid}.png', gem(c1, c2, 'stone' if mid == 'seastone' else 'bottle'))
    item_model(mid, None)
    w(f'assets/{NS}/items/{mid}.json', {'model': {'type': 'minecraft:model', 'model': f'{NS}:item/{mid}'}})
    LANG[f'item.{NS}.{mid}'] = mname
    LANG[f'item.{NS}.{mid}.desc'] = mdesc


def recipe(rid, pattern, key, result, count=1):
    w(f'data/{NS}/recipe/{rid}.json', {'type': 'minecraft:crafting_shaped', 'category': 'misc', 'pattern': pattern, 'key': key,
                                        'result': {'id': result, 'count': count}})


recipe('seastone', ['PSP', 'SIS', 'PSP'], {'P': 'minecraft:prismarine_shard', 'S': 'minecraft:stone', 'I': 'minecraft:iron_ingot'},
       f'{NS}:seastone', 4)
recipe('cola', [' S ', 'GBG', ' G '], {'S': 'minecraft:sugar', 'G': 'minecraft:glass_pane', 'B': 'minecraft:cocoa_beans'}, f'{NS}:cola', 2)
recipe('seastone_cuffs', ['S S', 'SIS'], {'S': f'{NS}:seastone', 'I': 'minecraft:iron_ingot'}, f'{NS}:seastone_cuffs')

# ==================================================================================== ships (mechs)
print('ships ...', flush=True)
mechs, line_json, RIGS, mech_powers = [], [], {}, {}
SOUND = {'ship': 'ship', 'submarine': 'boat', 'train': 'train', 'jeep': 'car', 'boat': 'boat', 'blimp': 'ship'}
FAM_PAL = [('straw hat', ('#C8202C', '#E8C040')), ('marine|navy|world government', ('#F2F2F0', '#2A4A8A')),
           ('whitebeard', ('#F4F4F2', '#7A1A8A')), ('big mom|charlotte', ('#E890B0', '#F4F4F2')), ('beasts', ('#3A2A5A', '#8E1A1A')),
           ('heart', ('#F0C830', '#1C1C22'))]
for sp in SHIPS:
    sid = sp['id']
    r, meta = SH.build(sp)
    r.id = sid
    data, tex = r.export()
    RIGS[sid] = (data, tex, meta)
    w(f'assets/{NS}/rigs/{sid}.json', data)
    img(f'assets/{NS}/textures/entity/{sid}.png', tex)
    pal = next((p for rx, p in FAM_PAL if re.search(rx, sp['affiliation'].lower())), ('#8A5A30', '#E8E4D8'))
    pw = {'id': f'ship_{sid}', 'name': sp['name'], 'quests': []}
    abl, seen = [], set()
    for wpn in sp['weapons'][:4]:
        if wpn['id'] in seen:
            continue
        seen.add(wpn['id'])
        abl.append(build_ability(pw, dict(wpn, stage=0), pal, quest=False))
    mech_powers[sid] = abl
    w(f'data/{NS}/animecombat/powers/ship_{sid}.json', {
        'name': f'{clean(sp["name"])} Armaments', 'description': f'The guns mounted on the {clean(sp["name"])}. Fired from the helm (Use Ability keys 1-4).',
        'icon': 'minecraft:oak_boat', 'requirements': {}, 'tags': ['onepiece/ship_weapons', 'animecombat:hidden'], 'abilities': abl, 'modes': []})
    kind = sp['kind']
    h = meta['height']
    naval = kind in ('ship', 'submarine', 'boat')
    m = {'id': sid, 'name': clean(sp['name']), 'kind': kind, 'width': round(min(meta['width'], 8.0), 2), 'height': round(h, 2), 'scale': meta['scale'],
         'health': float(sp['health']), 'armor': 10.0 if naval else 6.0, 'toughness': 6.0, 'speed': sp['speed'], 'boost': 1.6, 'jump': 0.0,
         'flight': bool(sp['flight'] or meta.get('flying')), 'fly_speed': 0.3, 'step': 1.1, 'energy': 4000.0, 'drain': 0.05,
         'melee': 8.0, 'melee_reach': round(min(meta['width'], 8.0) + 1.6, 1), 'camera': round(max(5.0, h * 1.6 + 3), 1),
         'seat': [0.0, round(h * 0.45, 2), 0.0], 'passengers': 7 if kind in ('ship', 'submarine', 'train', 'blimp') else 1,
         'hide_pilot': kind in ('submarine', 'train'), 'weapons': [{'ability': f'{NS}:ship_{sid}/{a["id"]}', 'name': a['name']} for a in abl],
         'sound': SOUND.get(kind, 'ship')}
    mechs.append(m)
    LANG[f'entity.{NS}.{sid}'] = clean(sp['name'])

# lines: the Straw Hats' upgrade (Going Merry > Thousand Sunny), then one key per other ship
SHIP_BY_TITLE = {sp['wiki']: sp for sp in SHIPS}
lines, line_of = [], {}
for lid, lname, titles, rarity in SH.LINES:
    stages = [SHIP_BY_TITLE[t] for t in titles if t in SHIP_BY_TITLE]
    if stages:
        line_of.update({s['id']: (lid, i) for i, s in enumerate(stages)})
        lines.append(dict(id=lid, name=lname, rarity=rarity, ships=stages))
used = {l['id'] for l in lines}
for sp in SHIPS:
    if sp['id'] in line_of:
        continue
    lid = sp['id'] if sp['id'] not in used else sp['id'] + '_line'
    used.add(lid)
    line_of[sp['id']] = (lid, 0)
    lines.append(dict(id=lid, name=clean(sp['name']), rarity='epic' if sp['wiki'] in SH.HAND else 'rare', ships=[sp]))
for m in mechs:
    m['line'], m['stage'] = line_of[m['id']]

badge = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
bp = badge.load()
for x in range(21, 31):                       # a little ship's wheel in the corner
    for y in range(21, 31):
        d = ((x - 25.5) ** 2 + (y - 25.5) ** 2) ** 0.5
        if 3.2 <= d <= 4.6 or (d < 4.6 and (x == 25 or y == 25)):
            bp[x, y] = (160, 110, 50, 255)
img(f'assets/{NS}/textures/item/key_badge.png', badge)
for ln in lines:
    lid, ships_ = ln['id'], ln['ships']
    stages = [{'mech': ships_[0]['id']}]
    if len(ships_) > 1:
        pid = f'line_{lid}'
        power = {'id': pid, 'name': ln['name'], 'quests': [(['trial', 'awaken', 'final', 'apex'][i], s['name']) for i, s in enumerate(ships_)]}
        abl = []
        for i, s in enumerate(ships_[1:], 1):
            aid = W.slug(s['name'])[:40]
            ab = A(aid, f'Set Sail: {s["name"]}', 'self', min(i, 2), None, self_effects='speed:20:1,resistance:20:0', heal=10)
            built = build_ability(power, ab, ('#C8202C', '#E8C040'), quest=False)
            built['unlock'] = [{'quest': f'{NS}:{pid}/{power["quests"][i][0]}', 'hint': f"Complete the quest '{ln['name']} — {s['name']}'."}]
            abl.append(built)
            stages.append({'mech': s['id'], 'ability': f'{NS}:{pid}/{aid}'})
        w(f'data/{NS}/animecombat/powers/{pid}.json', {
            'name': ln['name'], 'description': 'Ship upgrade path: ' + ' > '.join(s['name'] for s in ships_) +
            ". Each quest upgrades the ship your Eternal Pose calls.", 'icon': 'minecraft:oak_boat', 'requirements': {'stamina': 10},
            'tags': ['onepiece/ship_line', f'tier/{min(5, len(ships_) + 1)}'],
            'unlock': [{'quest': f'{NS}:{pid}/trial', 'hint': f"Complete the quest '{ln['name']} — {ships_[0]['name']}'."}],
            'abilities': abl, 'modes': []})
        steps = []
        for i, s in enumerate(ships_):
            key = power['quests'][i][0]
            weap = mech_powers[s['id']][:2]
            objectives = [{'id': f'w{k}', 'type': 'use_ability', 'target': f'{NS}:ship_{s["id"]}/{a["id"]}', 'count': 10 + 6 * i,
                           'description': f"Fire the {s['name']}'s {a['name']} {10 + 6 * i} times"} for k, a in enumerate(weap)]
            objectives.append({'id': 'hunt', 'type': 'kill_entity', 'target': f'#{NS}:marines', 'count': 10 + 10 * i,
                               'description': f'Defeat {10 + 10 * i} Marines'})
            quest = {'name': f'{ln["name"]} — {s["name"]}',
                     'description': f'Sail the {s["name"]} into battle.' + (f' Unlocks the {ships_[i + 1]["name"]}.' if i + 1 < len(ships_) else ''),
                     'requirements': {'stamina': 10 + 10 * i}, 'objectives': objectives, 'rewards': [{'type': 'stat_points', 'amount': 4 + 3 * i}]}
            if i:
                quest['prerequisites'] = [f'{NS}:{pid}/{power["quests"][i - 1][0]}']
            w(f'data/{NS}/animecombat/quests/{pid}/{key}.json', quest)
            steps.append(f'{NS}:{pid}/{key}')
        w(f'data/{NS}/animecombat/questlines/{pid}.json', {'name': f'{ln["name"]}: Upgrade Path', 'description': ' > '.join(s['name'] for s in ships_),
                                                          'steps': steps, 'rewards': [{'type': 'stat_points', 'amount': 10}]})
    line_json.append({'id': lid, 'name': ln['name'], 'rarity': ln['rarity'], 'stages': stages})
    LANG[f'{NS}.mech_line.{lid}'] = ln['name']
    LANG[f'item.{NS}.{lid}_key'] = f'Eternal Pose: {ln["name"]}'
    cases = []
    for st in stages:
        data, tex, meta = RIGS[st['mech']]
        img(f'assets/{NS}/textures/item/mech/{st["mech"]}.png', icon(data, tex))
        w(f'assets/{NS}/models/item/mech/{st["mech"]}.json', {'parent': 'minecraft:item/generated',
                                                              'textures': {'layer0': f'{NS}:item/mech/{st["mech"]}', 'layer1': f'{NS}:item/key_badge'}})
        cases.append({'when': st['mech'], 'model': {'type': 'minecraft:model', 'model': f'{NS}:item/mech/{st["mech"]}'}})
    w(f'assets/{NS}/items/{lid}_key.json', {'model': {'type': 'minecraft:select', 'property': 'minecraft:custom_model_data', 'index': 0,
                                                      'cases': cases, 'fallback': cases[0]['model']}})
    rar = ln['rarity']
    core_item = {'epic': 'minecraft:diamond', 'rare': 'minecraft:gold_ingot'}.get(rar, 'minecraft:iron_ingot')
    recipe(f'key/{lid}', ['PCP', 'BKB', 'PBP'], {'P': 'minecraft:oak_planks', 'C': core_item, 'B': 'minecraft:oak_boat', 'K': 'minecraft:compass'},
           f'{NS}:{lid}_key')

# ==================================================================================== characters
print('character entities ...', flush=True)
characters, seen_ids = [], set(SHIP_IDS)
TAGS = ('straw_hats', 'emperors', 'marines', 'warlords', 'revolutionaries', 'pirates', 'fishmen', 'giants', 'minks', 'world_government',
        'beasts_pirates', 'big_mom_pirates', 'baroque_works', 'skypiea', 'wano', 'worst_generation', 'fruit_users', 'zoan_beasts', 'grunts',
        'enemies', 'heroes', 'non_canon')
tag_ids = {k: [] for k in TAGS}
TAG_OF = {'onepiece/straw_hat': 'straw_hats', 'onepiece/emperor': 'emperors', 'onepiece/marine': 'marines', 'onepiece/warlord': 'warlords',
          'onepiece/revolutionary': 'revolutionaries', 'onepiece/fishman': 'fishmen', 'onepiece/merfolk': 'fishmen', 'onepiece/giant': 'giants',
          'onepiece/mink': 'minks', 'onepiece/world_government': 'world_government', 'onepiece/beasts_pirates': 'beasts_pirates',
          'onepiece/big_mom': 'big_mom_pirates', 'onepiece/baroque_works': 'baroque_works', 'onepiece/skypiea': 'skypiea', 'onepiece/wano': 'wano',
          'onepiece/worst_generation': 'worst_generation', 'onepiece/non_canon': 'non_canon'}
AFF_TAG = [(r'straw hat pirates', 'straw_hats'), (r'marines|navy', 'marines'), (r'cipher pol|world government|cp\d|cp-0', 'world_government'),
           (r'beasts pirates', 'beasts_pirates'), (r'big mom pirates', 'big_mom_pirates'), (r'baroque works', 'baroque_works'),
           (r'revolutionary army', 'revolutionaries'), (r'pirates', 'pirates'), (r'seven warlords', 'warlords'), (r'wano', 'wano')]
forms_table, min_stage, skins_by_id = {}, {}, {}


def tags_for(c, eid):
    out = set()
    for t in c['tags']:
        if t in TAG_OF:
            out.add(TAG_OF[t])
    aff = (c.get('affiliation') or '').lower()
    for rx, t in AFF_TAG:
        if re.search(rx, aff):
            out.add(t)
    if c.get('fruit'):
        out.add('fruit_users')
    out.add('heroes' if c['faction'] == 'ally' else 'enemies')
    for t in out:
        tag_ids[t].append(f'{NS}:{eid}')


for c in ALL:
    c['name'] = clean(c['name'])
    while c['id'] in seen_ids:
        c['id'] += '_op'
    seen_ids.add(c['id'])
for c in ALL:
    cid = c['id']
    wid = c['weapon']
    wp = WEAPON.get(wid)
    stage_names = list(c['stages'])
    max_stage = max(a['stage'] for a in c['abilities'])
    stage_names = stage_names[:max_stage + 1] if len(stage_names) > max_stage else stage_names + ['Mastery'] * (max_stage + 1 - len(stage_names))
    ally = c['faction'] == 'ally'
    make_power(cid, c['name'], c['desc'] or c['title'], c['abilities'], c['palette'], stage_names, ally, c['boss'], list(c['tags']),
               f'#{NS}:enemies' if ally else f'#{NS}:heroes', 'pirates, Marines and other foes' if ally else 'pirates and their allies')
    if wp and wp.get('owner') == cid:
        ev = evolution[f'{NS}:{wid}']['stages']
        for i in range(1, len(ev)):
            st_abs = [a for a in c['abilities'] if min(a['stage'], len(stage_names) - 1) == i]
            if st_abs:
                ev[i]['ability'] = f'{NS}:{cid}/{st_abs[0]["id"]}'
    sc = c['scale'] or 1.0
    base = {'id': cid, 'name': c['name'], 'faction': c['faction'], 'model': 'humanoid', 'grade': c['grade'],
            'width': round(0.6 * max(1.0, sc * 0.8), 2), 'height': round(1.8 * sc, 2), 'scale': sc, 'health': float(c['health']),
            'attack': float(c['attack']), 'armor': float(c['armor']), 'speed': c['speed'], 'follow': 40, 'power': f'{NS}:{cid}',
            'primary': c['palette'][0], 'secondary': c['palette'][1], 'ability_scale': 0.55}
    skins_by_id[cid] = c['skin']
    img(f'assets/{NS}/textures/entity/{cid}.png', paint(c['skin'], seed=W.seed(cid) & 0xffff))
    if c.get('slim'):
        base['slim'] = True
    if c['boss']:
        base['boss'] = True
    drops = []
    if wid and c['held'] and wid in WEAPON:
        base['held'] = f'{NS}:{wid}'
        drops.append({'item': f'{NS}:{wid}', 'chance': 0.25 if c['boss'] else 0.08})
    if c.get('fruit') in FRUIT:
        drops.append({'item': f'{NS}:{c["fruit"]}', 'chance': 0.12 if c['boss'] else 0.03})   # the fruit is reborn when its user dies
    if cid in GRUNT_IDS:
        drops.append({'item': f'{NS}:seastone' if 'marine' in cid or cid == 'cp_agent' else 'minecraft:gold_nugget', 'chance': 0.2})
        tag_ids['grunts'].append(f'{NS}:{cid}')
    if drops:
        base['drops'] = drops
    if c['spawn']:
        base['spawn'] = c['spawn']
    if cid in GUARDIANS:
        base['structure'] = f'{NS}:{GUARDIANS[cid]}'
    characters.append(base)
    tags_for(c, cid)
    LANG[f'entity.{NS}.{cid}'] = c['name']
    LANG[f'item.{NS}.{cid}_spawn_egg'] = f'{c["name"]} Spawn Egg'
    img(f'assets/{NS}/textures/item/egg/{cid}_spawn_egg.png', egg(c['palette'][0], c['palette'][1]))
    summon_fn(cid, c['name'], c['faction'], c['boss'], 'joins you, ready to spar' if ally else 'appears')
    # ---- transformations: each form is its own entity; the base turns into the next form mid-fight
    prev = cid
    spec = dict(c['skin'] or {})
    for f in c['forms']:
        fid = f['id']
        while fid in seen_ids or fid in OTHER_IDS:
            fid += '_op'
        seen_ids.add(fid)
        e = dict(base, id=fid, name=clean(f['name']), health=round(base['health'] * f['mult'], 1), attack=round(base['attack'] * f['mult'], 1),
                 armor=round(base['armor'] * min(1.5, f['mult']), 1), ability_scale=0.7)
        e.pop('spawn', None)
        e.pop('structure', None)
        if f['boss'] or c['boss']:
            e['boss'] = True
        if f['rig']:
            plan, cols = f['rig']
            r, meta = beasts.build(fid, plan, cols, f['scale'] or 1.0)
            data, tex = r.export()
            w(f'assets/{NS}/rigs/{fid}.json', data)
            img(f'assets/{NS}/textures/entity/{fid}.png', tex)
            e.update(model='rig', width=round(min(meta['width'], 6.0), 2), height=round(min(meta['height'], 8.0), 2), scale=meta['scale'])
            e.pop('held', None)
            e.pop('slim', None)
            if meta.get('flying'):
                e['flying'] = True
            tag_ids['zoan_beasts'].append(f'{NS}:{fid}')
        else:
            spec = dict(spec, **f['skin'])
            fs = f['scale'] or sc
            e.update(scale=fs, height=round(f['height'] or 1.8 * fs, 2), width=round(0.6 * max(1.0, fs * 0.8), 2))
            img(f'assets/{NS}/textures/entity/{fid}.png', paint(spec, seed=W.seed(fid) & 0xffff))
        characters.append(e)
        forms_table[f'{NS}:{prev}'] = {'into': f'{NS}:{fid}', 'mob_health': f['at'], 'shout': f['shout']}
        if f['stage'] is not None:
            min_stage[f'{NS}:{fid}'] = f['stage']
        tags_for(c, fid)
        LANG[f'entity.{NS}.{fid}'] = clean(f['name'])
        LANG[f'item.{NS}.{fid}_spawn_egg'] = f'{clean(f["name"])} Spawn Egg'
        img(f'assets/{NS}/textures/item/egg/{fid}_spawn_egg.png', egg(c['palette'][1], c['palette'][0]))
        summon_fn(fid, clean(f['name']), c['faction'], e.get('boss', False), 'transforms before you')
        prev = fid

# ---- summons conjured by abilities (humanoid copies)
for s in SUMMONS:
    sid = s['id']
    of = next((x for x in characters if x['id'] == s['of']), None)
    if of is None or sid in seen_ids:
        continue
    seen_ids.add(sid)
    e = dict(of, id=sid, name=s['name'], faction='summon', health=round(of['health'] * 0.3, 1), attack=round(of['attack'] * 0.6, 1),
             ability_scale=0.35)
    for k in ('spawn', 'boss', 'drops', 'structure'):
        e.pop(k, None)
    characters.append(e)
    img(f'assets/{NS}/textures/entity/{sid}.png', paint(skins_by_id[of['id']], seed=W.seed(sid) & 0xffff))
    LANG[f'entity.{NS}.{sid}'] = s['name']
    LANG[f'item.{NS}.{sid}_spawn_egg'] = f'{s["name"]} Spawn Egg'
    img(f'assets/{NS}/textures/item/egg/{sid}_spawn_egg.png', egg(of['primary'], '#F0F0F0'))

for c in characters:
    w(f'assets/{NS}/models/item/egg/{c["id"]}_spawn_egg.json', {'parent': 'minecraft:item/generated',
                                                                'textures': {'layer0': f'{NS}:item/egg/{c["id"]}_spawn_egg'}})
    w(f'assets/{NS}/items/{c["id"]}_spawn_egg.json', {'model': {'type': 'minecraft:model', 'model': f'{NS}:item/egg/{c["id"]}_spawn_egg'}})
for k, v in tag_ids.items():
    w(f'data/{NS}/tags/entity_type/{k}.json', {'values': sorted(set(v))})

# ==================================================================================== armour
print('armour ...', flush=True)
SLOT_ORDER = ['helmet', 'chestplate', 'leggings', 'boots']
SLOT_WORD = {'helmet': 'headpiece', 'chestplate': 'top', 'leggings': 'lower half', 'boots': 'footwear'}
TIERS = {'rare': {'durability': 25, 'toughness': 1.0, 'knockback': 0.0, 'enchant': 15, 'repair': 'iron'},
         'epic': {'durability': 37, 'toughness': 3.0, 'knockback': 0.1, 'enchant': 15, 'repair': 'netherite'},
         'uncommon': {'durability': 18, 'toughness': 0.0, 'knockback': 0.0, 'enchant': 15, 'repair': 'iron'}}
armor_sets = []
for s in op_armor.SETS:
    rar = s['rarity']
    tier = dict(TIERS[rar], defense=list(s['defense']))
    pieces = []
    for slot in SLOT_ORDER:
        if slot not in s['pieces']:
            continue
        p = s['pieces'][slot]
        armor_core.emit(p, OUT)
        FILES += 5
        w(f'assets/{NS}/items/{p.id}.json', {'model': {'type': 'minecraft:model', 'model': f'{NS}:item/armor/{p.id}'}})
        LANG[f'item.{NS}.{p.id}'] = p.id.replace('_', ' ').title().replace('Cp0', 'CP0')
        LANG[f'item.{NS}.{p.id}.desc'] = f'The {SLOT_WORD[slot]} of {s["name"]}, modelled in 3D.'
        pieces.append({'id': p.id, 'kind': 'armor', 'slot': slot, 'asset': s['id'], 'rarity': rar, 'tier': tier, 'label': f'{NS}.armor_set.{s["id"]}'})
    w(f'assets/{NS}/equipment/{s["id"]}.json', {'layers': {}})
    bonus_names = [e.split(':')[1].replace('_', ' ').title() + ('' if a == 0 else ' ' + 'I' * (a + 1)) for e, a in s['bonus']]
    LANG[f'{NS}.armor_set.{s["id"]}'] = f'{s["name"]} — Full set: ' + (', '.join(bonus_names[:-1]) + ' and ' + bonus_names[-1]
                                                                       if len(bonus_names) > 1 else bonus_names[0])
    armor_sets.append({'id': s['id'], 'ns': NS, 'name': s['name'], 'bonus': [{'effect': e, 'amplifier': a} for e, a in s['bonus']], 'pieces': pieces})

# ==================================================================================== pack files
ids = [i['id'] for i in items] + [f'{l["id"]}_key' for l in line_json] + [f'{c["id"]}_spawn_egg' for c in characters] + \
    [p['id'] for s in armor_sets for p in s['pieces']]
dup = {x for x in ids if ids.count(x) > 1} if len(ids) != len(set(ids)) else set()
assert not dup, f'item ids used twice: {sorted(dup)[:20]}'
w(f'animecombat/{NS}.json', {'_comment': 'Generated by tools/onepiece/gen/content.py. Do not edit by hand.', 'gear_tab': 'arsenal',
                             'contracts': 'onepiece_contracts', 'characters': characters, 'items': items})
w(f'animecombat/{NS}_evolution.json', {'_comment': 'One Piece: weapon stages (unlocked by abilities for players, by health for mobs) and '
                                                   'transformations (a mob becomes its next form at mob_health).',
                                       'weapons': evolution, 'forms': forms_table, 'min_stage': min_stage})
w(f'animecombat/{NS}_mechs.json', {'_comment': 'Generated by tools/onepiece/gen/content.py: every ship of the wiki as a rideable vehicle and the '
                                               'Eternal Pose lines that call them.', 'mechs': mechs, 'lines': line_json})
w(f'animecombat/{NS}_armor_sets.json', {'_comment': 'One Piece outfits, merged into animecombat/armor.json by build.sh.', 'sets': armor_sets})

LANG.update({
    f'itemGroup.{NS}.characters': 'One Piece: Characters',
    f'itemGroup.{NS}.arsenal': 'One Piece: Weapons, Devil Fruits & Outfits',
    f'itemGroup.{NS}.technique_scrolls': 'One Piece: Vivre Cards',
    f'itemGroup.{NS}.knightmares': 'One Piece: Ships',
})
w(f'assets/{NS}/lang/en_us.json', dict(sorted(LANG.items())))

humanoids = sum(1 for c in characters if c['model'] == 'humanoid')
print(f'{len(characters)} entities ({humanoids} humanoid, {len(characters) - humanoids} beast forms), {len(forms_table)} transformations, '
      f'{len(FRUITS)} Devil Fruits, {len(WEAPONS)} weapons, {len(mechs)} ships in {len(line_json)} lines, {len(armor_sets)} outfit sets '
      f'({sum(len(s["pieces"]) for s in armor_sets)} pieces), {len(VFX_DONE)} VFX, {FILES} files')
