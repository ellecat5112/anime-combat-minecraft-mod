"""Generates the whole Marvel pack into an overlay folder that is copied over src/main/resources
(see ../build.sh).

    python3 content.py <out_dir>

Writes:
  animecombat/marvel.json            characters (hand roster + the most prominent powered characters of the Marvel Database +
                                     every reality's variant of the main cast), weapons, origins, Infinity Stones (JjkContent)
  animecombat/marvel_evolution.json  weapon stages and transformations (PackEvolution)
  animecombat/marvel_mechs.json      battle suits, jets and starships (MechContent)
  animecombat/marvel_armor_sets.json 3D suits, merged into animecombat/armor.json by build.sh
  assets/marvel                      skins, rigs, item models (weapons, origins, stones, suits, keys), lang, VFX
  data/marvel                        powers, races and their transformation lines, quests, questlines, catalysts, bosses,
                                     recipes, summon functions and entity tags

Sizes: MARVEL_WIKI_LIMIT (default 4000) wiki characters with their own powers and MARVEL_VARIANT_LIMIT (default 3000)
reality variants of the main cast (they share that character's power and costume, recoloured for their reality).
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
import roster
from roster import C as ROSTER, GRUNT_IDS, GUARDIANS
from powers import A, damage_for
import wikigen
import weapons as WP
import vehicles as VH
import races as RC
import mv_armor
from mv_skins import paint
import core as armor_core
from render import rig_scene, rot_x, rot_y

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/marvel_overlay'
RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'src', 'main', 'resources')
LANG = {}
FILES = 0

# JjkContent keys characters by path only and MechContent keys mechs by path only: stay clear of the other packs
OTHER_IDS, OTHER_MECHS = set(), set()
for pack in ('jjk', 'fma', 'bleach', 'sds', 'codegeass', 'onepiece', 'dragonball', 'dc'):
    path = os.path.join(RES, 'animecombat', pack + '.json')
    if os.path.exists(path):
        OTHER_IDS |= {c['id'] for c in json.load(open(path))['characters']}
    path = os.path.join(RES, 'animecombat', pack + '_mechs.json')
    if os.path.exists(path):
        OTHER_MECHS |= {m['id'] for m in json.load(open(path))['mechs']}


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
atlas_path = os.path.join(OUT, f'assets/{NS}/textures/item/weapon/atlas.png')
os.makedirs(os.path.dirname(atlas_path), exist_ok=True)
ATLAS = kit.build_atlas(atlas_path) if hasattr(kit, 'build_atlas') else build_atlas(atlas_path)
FILES += 1
ATLAS_MATS = set(M.MATERIALS)

# ==================================================================================== roster + wiki
print('characters ...', flush=True)
RENAMED = {}
for c in ROSTER:
    if c['id'] in OTHER_IDS:
        RENAMED[c['id']] = c['id'] + '_mv'
        c['id'] += '_mv'
        for f in c['forms']:
            if f['id'] in OTHER_IDS:
                f['id'] += '_mv'
for k, v in list(roster.OWNER_BY_BASE.items()):
    roster.OWNER_BY_BASE[k] = RENAMED.get(v, v)
GUARDIANS = {RENAMED.get(k, k): v for k, v in GUARDIANS.items()}
GRUNT_IDS = {RENAMED.get(k, k) for k in GRUNT_IDS}
for wp in WP.WEAPONS:
    wp['owner'] = RENAMED.get(wp['owner'], wp['owner'])
HAND = {c['id']: c for c in ROSTER}
print('renamed (clash with other packs):', RENAMED)
VEHICLES = VH.VEHICLES
for v in VEHICLES:
    while v['id'] in OTHER_MECHS or v['id'] in HAND:
        v['id'] += '_vehicle'
VEHICLE_IDS = {v['id'] for v in VEHICLES}
ORIGIN_ITEMS = [(W.slug(o[1]), o) for o in RC.ORIGINS]
RESERVED = set(HAND) | OTHER_IDS | VEHICLE_IDS | {i for i, _ in ORIGIN_ITEMS} | {s[0] for s in RC.STONES} | {'infinity_gauntlet'} | \
    {wp['id'] for wp in WP.WEAPONS}
RESERVED |= {f['id'] for c in ROSTER for f in c['forms']}
WIKI, VARIANTS = wikigen.build(roster.HAND_TITLES, RESERVED, roster.OWNER_BY_BASE, HAND)
ALL = ROSTER + WIKI
WEAPONS = list(WP.WEAPONS)
WEAPON = {x['id']: x for x in WEAPONS}
print(f'{len(ROSTER)} hand + {len(WIKI)} wiki characters + {len(VARIANTS)} reality variants, {len(WEAPONS)} weapons', flush=True)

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
    if beh == 'marvel:snap':                       # the snap: a golden flash, then the world turns to ash
        return {'parts': [
            {'type': 'sound', 'anchor': 'source', 'sound': 'minecraft:block.amethyst_block.break', 'volume': 1.0, 'pitch': 0.5, 'pitch_variance': 0.0},
            {'type': 'sound', 'anchor': 'source', 'sound': 'minecraft:entity.wither.death', 'volume': 0.6, 'pitch': 1.6, 'pitch_variance': 0.05,
             'delay': 6},
            {'type': 'burst', 'anchor': 'source', 'offset': [0, 1.6, 0], 'particle': 'minecraft:end_rod', 'count': 60, 'spread': 0.4, 'speed': 0.4,
             'color': '#FFE070'},
            {'type': 'ring', 'anchor': 'source', 'offset': [0, 1.0, 0], 'start_radius': 0.5, 'end_radius': 24.0, 'duration': 24, 'segments': 64,
             'color': '#E8C040'},
            {'type': 'ring', 'anchor': 'source', 'offset': [0, 0.2, 0], 'start_radius': 0.5, 'end_radius': 18.0, 'duration': 30, 'segments': 64,
             'color': '#7A2AC8', 'delay': 4},
            {'type': 'aura', 'anchor': 'source', 'radius': 1.4, 'height': 2.4, 'duration': 40, 'particle': 'minecraft:electric_spark', 'density': 10,
             'follow': True, 'color': '#E8C040'},
            {'type': 'camera', 'anchor': 'source', 'shake': 1.0, 'shake_ticks': 20, 'fov_punch': 0.12, 'radius': 32, 'hitstop': 6}]}
    if beh == 'codegeass:future_sight':            # Spider-Sense / precognition: a quiet pulse
        return {'parts': [
            {'type': 'sound', 'anchor': 'source', 'sound': 'minecraft:block.amethyst_block.chime', 'volume': 1.0, 'pitch': 0.8, 'pitch_variance': 0.05},
            {'type': 'ring', 'anchor': 'source', 'offset': [0, 1.6, 0], 'start_radius': 0.3, 'end_radius': 6.0, 'duration': 14, 'segments': 40,
             'color': c1}]}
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
    if beh in ('area_burst', 'eruption', 'slam', 'repulse', 'domain', 'field', 'vortex', 'infinity', 'self', 'mark', 'pull', 'swap', 'freeze_frame'):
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


def mode_vfx(colour, level, enter):
    """A transformation's aura (looping while the form lasts) or its entry burst."""
    if enter:
        return {'parts': [
            {'type': 'sound', 'anchor': 'source', 'sound': 'minecraft:block.beacon.activate', 'volume': 1.0, 'pitch': 0.7 + 0.1 * level},
            {'type': 'ring', 'anchor': 'source', 'offset': [0, 0.2, 0], 'start_radius': 0.4, 'end_radius': 4.0 + 3 * level, 'duration': 14,
             'segments': 48, 'color': colour},
            {'type': 'burst', 'anchor': 'source', 'offset': [0, 1.0, 0], 'particle': 'minecraft:end_rod', 'count': 20 + 15 * level, 'spread': 0.6,
             'speed': 0.3, 'color': colour},
            {'type': 'camera', 'anchor': 'source', 'shake': 0.2 + 0.2 * level, 'shake_ticks': 8 + 4 * level, 'fov_punch': 0.04 * level, 'radius': 16}]}
    return {'parts': [{'type': 'aura', 'anchor': 'source', 'radius': 0.9 + 0.2 * level, 'height': 2.2, 'duration': 40,
                       'particle': 'minecraft:end_rod' if level < 2 else 'minecraft:electric_spark', 'density': 2 + 2 * level, 'follow': True,
                       'color': colour}]}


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
    # Spider-Sense and other precognition reuse the Code Geass future-sight executor; the Snap is this pack's own (Marvel.java)
    'codegeass:future_sight': ('spirit', 700, {'duration': 300}),
    'marvel:snap': ('spirit', 2400, {'radius': 16, 'fraction': 0.5, 'threshold': 2.0}),
}
STAGE_REQ = [(20, 15), (45, 40), (75, 70)]
NO_DMG = ('self', 'infinity', 'summon', 'codegeass:future_sight', 'blink', 'marvel:snap')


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
    out = {'id': ab['id'], 'name': clean(ab['name']), 'requirements': req, 'costs': {resource: cost},
           'cooldown': ab['cooldown'] or (cd * (3 if ab['ultimate'] else 1)), 'behavior': behavior_id(ab['behavior']), 'params': params,
           'vfx': vfx_ref(ab['behavior'], palette[0], palette[1], ab['ultimate']), 'tags': tags}
    if quest:
        q = power['quests'][min(st, len(power['quests']) - 1)]
        out['unlock'] = [{'quest': f'{NS}:{power["id"]}/{q[0]}', 'hint': f"Complete the quest '{power['name']} — {q[1]}'."}]
    return out


def make_power(cid, name, desc, abilities, palette, stage_names, ally, boss, tags, target, target_text, icon='minecraft:nether_star'):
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
                 'description': f'Prove you can wield the power of {name}.' if i == 0 else f'Reach {sname}. Unlocks: {learn}.',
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
    w(f'data/{NS}/animecombat/catalysts/{cid}_file.json', {
        'name': f'S.H.I.E.L.D. File: {name}', 'hint': f'Holds all of {name}. Found in the Marvel: S.H.I.E.L.D. Files creative tab.',
        'icon': 'minecraft:paper', 'requirements': {'stamina': 15},
        'unlocks': {'powers': [f'{NS}:{cid}'], 'abilities': [f'{NS}:{cid}/{a["id"]}' for a in abl], 'modes': []}})
    if boss:
        w(f'data/{NS}/animecombat/bosses/{cid}.json', {'name': name, 'description': clean(desc), 'entity': f'{NS}:{cid}', 'min_damage_share': 0.15,
                                                      'rewards': [{'type': 'stat_points', 'amount': 10}]})
    return abl


def simple_power(pid, name, desc, abilities, palette, icon, tags, unlock=None):
    """A power held whole (origins, stones, the Gauntlet, racial powers): no quests, granted at once."""
    power = {'id': pid, 'name': name, 'quests': [('grant', 'Granted')]}
    built = [build_ability(power, a, palette, quest=False) for a in abilities]
    out = {'name': name, 'description': clean(desc), 'icon': icon, 'requirements': {}, 'tags': tags, 'abilities': built, 'modes': []}
    if unlock:
        out['unlock'] = unlock
    w(f'data/{NS}/animecombat/powers/{pid}.json', out)
    return built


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
    """A 3D render of a rig, cropped square: item icons for vehicle keys."""
    im = rig_scene(rig, np.array(tex).astype(float)).render(160, view=rot_x(-12) @ rot_y(yaw), margin=0.04)
    bb = im.getbbox()
    if bb:
        im = im.crop(bb)
    side = max(im.size)
    sq = Image.new('RGBA', (side, side), (0, 0, 0, 0))
    sq.alpha_composite(im, ((side - im.size[0]) // 2, (side - im.size[1]) // 2))
    return sq.resize((size, size), Image.LANCZOS)


def item_model(path):
    w(f'assets/{NS}/models/item/{path}.json', {'parent': 'minecraft:item/generated', 'textures': {'layer0': f'{NS}:item/{path}'}})


def recipe(rid, pattern, key, result, count=1):
    w(f'data/{NS}/recipe/{rid}.json', {'type': 'minecraft:crafting_shaped', 'category': 'misc', 'pattern': pattern, 'key': key,
                                        'result': {'id': result, 'count': count}})


# ==================================================================================== weapons
print('weapons ...', flush=True)
EFFECT_TEXT = {
    'gun': 'Right-click: fire', 'slash': 'Right-click: a flying slash', 'chain': 'Right-click: lash out and yank a target',
    'execute': 'Kills weakened foes outright', 'flame': 'Sets targets alight', 'simple': 'A pure, honed edge',
    'nullify': 'Nullifies powers', 'festering': 'Its wounds rot and fester', 'cloud': 'Pure force: sends targets flying',
    'explode': 'Each hit detonates', 'lightning': 'Right-click: call down a bolt', 'freeze': 'Freezes what it strikes',
}
for k, v in EFFECT_TEXT.items():
    LANG[f'{NS}.tool.effect.{k}'] = v
LANG[f'{NS}.label.weapon'] = 'Marvel Weapon'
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
    LANG[f'item.{NS}.{wid}.desc'] = clean(wp['desc'] or (f"{owner}'s weapon." if owner else 'A weapon of the Marvel Universe.')) + \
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
recipe('captain_americas_shield', ['IVI', 'VRV', 'IVI'], {'I': 'minecraft:iron_ingot', 'V': 'minecraft:diamond', 'R': 'minecraft:red_dye'},
       f'{NS}:captain_americas_shield')
recipe('widows_bite', ['C C', 'R R'], {'C': 'minecraft:copper_ingot', 'R': 'minecraft:redstone'}, f'{NS}:widows_bite')
recipe('hawkeyes_bow', [' SI', 'S I', ' SI'], {'S': 'minecraft:stick', 'I': 'minecraft:iron_ingot'}, f'{NS}:hawkeyes_bow')


# ==================================================================================== origins, stones, the Gauntlet
print('origins, stones, races ...', flush=True)


def relic_icon(kind, c1, c2, seed):
    """16x16 icons for origin items and stones."""
    from skins import H
    a, b = H(c1), H(c2)
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    px = im.load()
    glass, dark = (210, 230, 240, 255), tuple(int(v * 0.55) for v in a[:3]) + (255,)
    for y in range(16):
        for x in range(16):
            dx, dy = x - 7.5, y - 7.5
            v = None
            if kind == 'vial':
                if 6 <= x <= 9 and 1 <= y <= 3:
                    v = (120, 90, 60, 255)
                elif 5 <= x <= 10 and 4 <= y <= 14:
                    v = a if y >= 7 else glass
                    if x in (5, 10) or y == 14:
                        v = dark if y >= 7 else (150, 170, 180, 255)
            elif kind == 'gem':
                if abs(dx) * 1.0 + abs(dy) * 0.8 <= 6:
                    v = b if (x + y) % 5 == 0 or (dx < 0 and dy < 0) else a
            elif kind == 'stone':
                if abs(dx) + abs(dy) * 1.25 <= 6.2:
                    v = (255, 255, 255, 255) if dx < -1 and dy < -1 and abs(dx) + abs(dy) < 4 else (b if (x * 3 + y) % 7 == 0 else a)
            elif kind == 'core':
                r = (dx * dx + dy * dy) ** 0.5
                if r <= 6.5:
                    v = (230, 250, 255, 255) if r < 2.5 else (a if r < 4.5 else (90, 94, 102, 255))
            elif kind == 'spider':
                if (dx / 2.2) ** 2 + (dy / 3.4) ** 2 <= 1 or (abs(abs(dx) - (2 + abs(dy) * 0.6)) < 0.8 and abs(dy) < 5 and abs(dx) < 7):
                    v = a if (dx / 2.2) ** 2 + (dy / 3.4) ** 2 <= 1 else (30, 30, 34, 255)
            elif kind in ('book', 'scroll'):
                if 2 <= x <= 13 and 2 <= y <= 13:
                    v = a if x > 3 else dark
                    if 6 <= x <= 10 and 6 <= y <= 9:
                        v = b
            elif kind == 'herb':
                if abs(dx) * 0.9 + abs(dy + 1) * 1.2 <= 5.5 and y < 13:
                    v = a if (x + y) % 4 else b
                elif x in (7, 8) and y >= 12:
                    v = (60, 120, 50, 255)
            elif kind == 'ring':
                r = (dx * dx + dy * dy) ** 0.5
                if 3.2 <= r <= 5.4:
                    v = a if (x + y) % 3 else b
            elif kind == 'helmet':
                if dy < 4 and (dx * dx + (dy + 1) ** 2) <= 36:
                    v = a if not (abs(dx) < 4 and 0 <= dy <= 2) else (30, 30, 40, 255)
            elif kind == 'ingot':
                if 2 <= x <= 13 and 5 <= y <= 11:
                    v = a if y > 6 else b
            else:   # star
                r = (dx * dx + dy * dy) ** 0.5
                import math
                ang = math.atan2(dy, dx)
                if r <= 2.5 + 4 * abs(math.cos(2.5 * ang)) ** 4:
                    v = b if r < 2.5 else a
            if v is not None:
                px[x, y] = tuple(v[:3]) + (255,)
    return im


ORIGIN_RECIPES = {
    'super_soldier_serum': ('minecraft:golden_apple', 'minecraft:glass_bottle'), 'radioactive_spider': ('minecraft:spider_eye', 'minecraft:glowstone_dust'),
    'gamma_bomb_core': ('minecraft:emerald', 'minecraft:tnt'), 'cosmic_ray_canister': ('minecraft:ender_eye', 'minecraft:blaze_powder'),
    'pym_particles': ('minecraft:redstone', 'minecraft:glass_bottle'), 'weapon_x_adamantium': ('minecraft:netherite_scrap', 'minecraft:iron_block'),
    'extremis_injector': ('minecraft:blaze_rod', 'minecraft:glass_bottle'), 'heart_shaped_herb': ('minecraft:amethyst_shard', 'minecraft:fern'),
    'goblin_formula': ('minecraft:fermented_spider_eye', 'minecraft:glass_bottle'), 'hellfire_contract': ('minecraft:blaze_powder', 'minecraft:paper'),
    'spark_of_the_power_cosmic': ('minecraft:nether_star', 'minecraft:diamond'), 'nova_centurion_helmet': ('minecraft:gold_block', 'minecraft:iron_helmet'),
    'book_of_the_vishanti': ('minecraft:enchanted_book', 'minecraft:gold_ingot'), 'crimson_gem_of_cyttorak': ('minecraft:redstone_block', 'minecraft:diamond'),
    'arc_reactor': ('minecraft:redstone_block', 'minecraft:copper_ingot'), 'symbiote_sample': ('minecraft:ink_sac', 'minecraft:slime_ball'),
    'phoenix_force_ember': ('minecraft:nether_star', 'minecraft:blaze_powder'), 'nega_bands': ('minecraft:gold_ingot', 'minecraft:lapis_lazuli'),
    'the_ten_rings': ('minecraft:prismarine_crystals', 'minecraft:gold_ingot'), 'the_darkhold': ('minecraft:book', 'minecraft:wither_skeleton_skull'),
}
ORIGIN_OF = {}
for iid, (oid, name, desc, colour, kind, grade, abl) in ORIGIN_ITEMS:
    pid = f'origin_{oid}'
    ORIGIN_OF[oid] = pid
    abilities = [A(W.slug(nm)[:40], nm, beh, st) for nm, beh, st in abl]
    for a in abilities:
        a['damage'] = damage_for(a['behavior'], grade, a['stage'])
    if abilities and not any(a['ultimate'] for a in abilities):
        last = [a for a in abilities if a['damage']]
        if last:
            last[-1]['ultimate'] = True
    simple_power(pid, name, desc + ' Granted by using the item.', abilities, (colour, '#FFFFFF'), 'minecraft:nether_star',
                 ['marvel/origin', 'tier/4'])
    items.append({'id': iid, 'kind': 'origin', 'power': f'{NS}:{pid}', 'group': 'origin', 'rarity': 'epic' if grade >= 8 else 'rare'})
    img(f'assets/{NS}/textures/item/origin/{iid}.png', relic_icon(kind, colour, '#FFFFFF', W.seed(iid)))
    item_model(f'origin/{iid}')
    w(f'assets/{NS}/items/{iid}.json', {'model': {'type': 'minecraft:model', 'model': f'{NS}:item/origin/{iid}'}})
    LANG[f'item.{NS}.{iid}'] = name
    LANG[f'item.{NS}.{iid}.desc'] = clean(desc)
    if iid in ORIGIN_RECIPES:
        core, side = ORIGIN_RECIPES[iid]
        recipe(f'origin/{iid}', ['SGS', 'GCG', 'SGS'], {'S': side, 'G': 'minecraft:gold_ingot', 'C': core}, f'{NS}:{iid}')

STONE_DROPS = {'space_stone': ('loki', 'red_skull'), 'mind_stone': ('ultron', 'loki'), 'reality_stone': ('malekith',), 'power_stone': ('ronan',),
               'time_stone': ('dormammu', 'kang'), 'soul_stone': ('red_skull',)}
for sid, name, colour, mat_, abl in RC.STONES:
    pid = f'stone_{sid}'
    abilities = [A(W.slug(nm)[:40], nm, beh, st, None, False, **p) for nm, beh, st, p in abl]
    for a in abilities:
        a['damage'] = damage_for(a['behavior'], 9, a['stage'])
    simple_power(pid, name, f'One of the six Infinity Stones. Hold all six and the Infinity Gauntlet\'s power is yours.', abilities,
                 (colour, '#FFFFFF'), 'minecraft:amethyst_shard', ['marvel/infinity_stone', 'tier/5'])
    items.append({'id': sid, 'kind': 'origin', 'power': f'{NS}:{pid}', 'group': 'stone', 'rarity': 'epic'})
    img(f'assets/{NS}/textures/item/stone/{sid}.png', relic_icon('stone', colour, '#FFFFFF', W.seed(sid)))
    item_model(f'stone/{sid}')
    w(f'assets/{NS}/items/{sid}.json', {'model': {'type': 'minecraft:model', 'model': f'{NS}:item/stone/{sid}'}})
    LANG[f'item.{NS}.{sid}'] = name
    holders = ', '.join(HAND[RENAMED.get(h, h)]['name'] for h in STONE_DROPS.get(sid, ()) if RENAMED.get(h, h) in HAND)
    LANG[f'item.{NS}.{sid}.desc'] = f'An Infinity Stone. Use it to take its power.' + (f' Carried by {holders}.' if holders else '')
gauntlet = [A(W.slug(nm)[:40], nm, beh, st, None, nm != 'Infinity Shield', **p) for nm, beh, st, p in RC.GAUNTLET]
for a in gauntlet:
    a['damage'] = damage_for(a['behavior'], 10, 2, True)
simple_power('infinity_gauntlet', 'Infinity Gauntlet', 'All six Infinity Stones, set in the gauntlet forged in Nidavellir. Snap your fingers and half '
             'of everything nearby turns to ash.', gauntlet, ('#E8C040', '#7A2AC8'), 'minecraft:golden_sword', ['marvel/infinity_stone', 'tier/5'])
LANG.update({
    f'{NS}.snap': '%s snapped their fingers.',
    f'{NS}.stone.gauntlet': 'All six Infinity Stones are yours. The Infinity Gauntlet answers your will.',
    f'{NS}.origin.gained': 'Your origin: %s. A new power awakens.',
    f'{NS}.origin.label': 'Marvel Origin',
    f'{NS}.origin.hint': 'Use it to gain its power.',
    f'{NS}.stone.gained': 'You hold the %s.',
    f'{NS}.stone.label': 'Infinity Stone',
    f'{NS}.stone.hint': 'Use it to take its power. Gather all six.',
})

# ==================================================================================== races and their transformation lines
for rc in RC.RACES:
    rid = rc['id']
    pid = f'race_{rid}'
    simple_power(pid, f'{rc["name"]} Physiology', rc['desc'], rc['abilities'], (rc['colour'], '#FFFFFF'), rc['icon'],
                 ['marvel/race', 'animecombat:hidden' if rc['hidden'] else 'tier/3'])
    lines = []
    for ln in rc['lines']:
        lpid = f'line_{ln["id"]}'
        lines.append(f'{NS}:{lpid}')
        modes, steps = [], []
        for i, st in enumerate(ln['stages']):
            qid = f'{NS}:{lpid}/{st["id"]}'
            vname = f'{ln["id"]}_{st["id"]}'
            w(f'assets/{NS}/animecombat_vfx/mode/{vname}_aura.json', mode_vfx(st['colour'] if st['colour'] != '#FFFFFF' else ln['colour'], i, False))
            w(f'assets/{NS}/animecombat_vfx/mode/{vname}_enter.json', mode_vfx(st['colour'] if st['colour'] != '#FFFFFF' else ln['colour'], i, True))
            mode = {'id': st['id'], 'name': st['name'], 'requirements': {'mode': round(st['req'] * 0.4), 'spirit': st['req']},
                    'entry_cost': 10 + 8 * i, 'drain': st['drain'], 'modifiers': st['mods'], 'aura_vfx': f'{NS}:mode/{vname}_aura',
                    'enter_vfx': f'{NS}:mode/{vname}_enter', 'unlock': [{'quest': qid, 'hint': f"Complete the quest '{ln['name']} — {st['name']}'."}]}
            if st['scale'] != 1.0:
                mode['scale'] = st['scale']
            if st['effects']:
                mode['effects'] = st['effects']
            modes.append(mode)
            tag, count, text = st['kill'] or (RC.VILLAINS[0], 10 * (i + 1), 'villains')
            objectives = [{'id': 'stat', 'type': 'reach_stat', 'target': 'animecombat:spirit', 'count': st['req'], 'description': f'Reach {st["req"]} Spirit'},
                          {'id': 'hunt', 'type': 'kill_entity', 'target': tag, 'count': count, 'description': f'Defeat {count} {text}'}]
            quest = {'name': f'{ln["name"]} — {st["name"]}', 'description': f'{rc["name"]} only. Reach the {st["name"]} form.',
                     'requirements': {'stamina': max(5, st['req'] - 10)}, 'objectives': objectives,
                     'rewards': [{'type': 'stat_points', 'amount': 5 + 4 * i}]}
            if i:
                quest['prerequisites'] = [f'{NS}:{lpid}/{ln["stages"][i - 1]["id"]}']
            w(f'data/{NS}/animecombat/quests/{lpid}/{st["id"]}.json', quest)
            steps.append(qid)
        burst = A('power_surge', f'{ln["name"]}: Power Surge', 'area_burst', 0, damage_for('area_burst', 6, 0))
        built = build_ability({'id': lpid, 'name': ln['name'], 'quests': [('x', 'x')]}, burst, (ln['colour'], '#FFFFFF'), quest=False)
        w(f'data/{NS}/animecombat/powers/{lpid}.json', {
            'name': ln['name'], 'description': clean(ln['desc']) + ' Climb it with the Transform key.', 'icon': rc['icon'],
            'requirements': {'spirit': 10}, 'tags': ['marvel/transformation', 'tier/4'],
            'unlock': [{'quest': steps[0], 'hint': f"Complete the quest '{ln['name']} — {ln['stages'][0]['name']}'."}],
            'abilities': [built], 'modes': modes})
        w(f'data/{NS}/animecombat/questlines/{lpid}.json', {'name': ln['name'], 'description': clean(ln['desc']), 'steps': steps,
                                                           'rewards': [{'type': 'stat_points', 'amount': 15}]})
    w(f'data/{NS}/animecombat/races/{rid}.json', {
        'name': rc['name'], 'description': clean(rc['desc']), 'group': 'Marvel', 'color': rc['colour'], 'icon': rc['icon'],
        'modifiers': rc['mods'], 'effects': rc['effects'], 'traits': rc['traits'], 'powers': [f'{NS}:{pid}'], 'transformations': lines,
        'tags': ['marvel'], 'hidden': rc['hidden']})

# ==================================================================================== vehicles (mechs)
print('vehicles ...', flush=True)
mechs, line_json, RIGS = [], [], {}
SOUND = {'walker': 'knightmare', 'jet': 'jet', 'vtol': 'rotor', 'blimp': 'ship', 'jeep': 'car', 'submarine': 'boat'}
for v in VEHICLES:
    vid = v['id']
    r, meta = VH.build(v)
    r.id = vid
    data, tex = r.export()
    RIGS[vid] = (data, tex, meta)
    w(f'assets/{NS}/rigs/{vid}.json', data)
    img(f'assets/{NS}/textures/entity/{vid}.png', tex)
    abl = simple_power(f'mech_{vid}', f'{clean(v["name"])} Armaments', f'The weapons of the {clean(v["name"])}. Fired from the pilot seat (Use Ability keys 1-4).',
                       v['weapons'][:4], ('#E8C040', '#40C8F0'), 'minecraft:iron_block', ['marvel/vehicle_weapons', 'animecombat:hidden'])
    kind = v['kind']
    h = meta['height']
    walker = kind == 'walker'
    m = {'id': vid, 'name': clean(v['name']), 'kind': kind, 'width': round(min(meta['width'], 8.0), 2), 'height': round(h, 2), 'scale': meta['scale'],
         'health': float(v['health']), 'armor': 14.0 if walker else 8.0, 'toughness': 6.0, 'speed': v['speed'], 'boost': 1.8 if walker else 1.6,
         'jump': 0.75 if walker else 0.0, 'flight': bool(v['flight'] or meta.get('flying')), 'fly_speed': 0.5 if kind == 'jet' else 0.35,
         'step': 1.6 if walker else 1.1, 'energy': 2000.0, 'drain': 0.12, 'melee': 14.0 if walker else 6.0,
         'melee_reach': round(min(meta['width'], 8.0) + 1.6, 1), 'camera': round(max(4.0, h * 1.6 + 3), 1),
         'seat': [0.0, round(h * (0.55 if walker else 0.4), 2), 0.0], 'passengers': v['passengers'],
         'hide_pilot': walker or kind in ('submarine', 'blimp', 'jet', 'vtol') and v['builder'] not in ('glider', 'surfboard', 'chariot'),
         'weapons': [{'ability': f'{NS}:mech_{vid}/{a["id"]}', 'name': a['name']} for a in abl], 'sound': SOUND.get(kind, 'jet'),
         'line': vid, 'stage': 0}
    mechs.append(m)
    LANG[f'entity.{NS}.{vid}'] = clean(v['name'])

badge = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
bp = badge.load()
for x in range(21, 31):                       # a little S.H.I.E.L.D. eagle-ish roundel in the corner
    for y in range(21, 31):
        d = ((x - 25.5) ** 2 + (y - 25.5) ** 2) ** 0.5
        if d <= 4.6:
            bp[x, y] = (40, 44, 52, 255) if d > 3.4 else (200, 204, 212, 255)
img(f'assets/{NS}/textures/item/key_badge.png', badge)
for v in VEHICLES:
    vid = v['id']
    line_json.append({'id': vid, 'name': clean(v['name']), 'rarity': v['rarity'], 'stages': [{'mech': vid}]})
    LANG[f'{NS}.mech_line.{vid}'] = clean(v['name'])
    LANG[f'item.{NS}.{vid}_key'] = f'Remote Summoner: {clean(v["name"])}'
    data, tex, meta = RIGS[vid]
    img(f'assets/{NS}/textures/item/mech/{vid}.png', icon(data, tex))
    w(f'assets/{NS}/models/item/mech/{vid}.json', {'parent': 'minecraft:item/generated',
                                                    'textures': {'layer0': f'{NS}:item/mech/{vid}', 'layer1': f'{NS}:item/key_badge'}})
    w(f'assets/{NS}/items/{vid}_key.json', {'model': {'type': 'minecraft:select', 'property': 'minecraft:custom_model_data', 'index': 0,
                                                      'cases': [{'when': vid, 'model': {'type': 'minecraft:model', 'model': f'{NS}:item/mech/{vid}'}}],
                                                      'fallback': {'type': 'minecraft:model', 'model': f'{NS}:item/mech/{vid}'}}})
    core_item = {'epic': 'minecraft:diamond_block', 'rare': 'minecraft:gold_block'}.get(v['rarity'], 'minecraft:iron_block')
    recipe(f'key/{vid}', ['IRI', 'RCR', 'IRI'], {'I': 'minecraft:iron_ingot', 'R': 'minecraft:redstone_block', 'C': core_item}, f'{NS}:{vid}_key')

# ==================================================================================== characters
print('character entities ...', flush=True)
characters, seen_ids = [], set(VEHICLE_IDS)
TAGS = ('heroes', 'villains', 'grunts', 'avengers', 'x_men', 'mutants', 'spider_family', 'street', 'fantastic_four', 'guardians', 'cosmic',
        'asgardians', 'mystic', 'wakanda', 'symbiotes', 'robots', 'hydra', 'kree', 'skrulls', 'inhumans', 'gamma', 'variants', 'mcu', 'ultimate',
        'vampires', 'demons', 'eternals', 'atlanteans')
tag_ids = {k: [] for k in TAGS}
TAG_OF = {'marvel/avengers': 'avengers', 'marvel/x_men': 'x_men', 'marvel/mutant': 'mutants', 'marvel/spider_family': 'spider_family',
          'marvel/street': 'street', 'marvel/fantastic_four': 'fantastic_four', 'marvel/guardians': 'guardians', 'marvel/cosmic': 'cosmic',
          'marvel/asgardian': 'asgardians', 'marvel/mystic': 'mystic', 'marvel/wakanda': 'wakanda', 'marvel/symbiote': 'symbiotes',
          'marvel/robot': 'robots', 'marvel/synthezoid': 'robots', 'marvel/cyborg': 'robots', 'marvel/hydra': 'hydra', 'marvel/kree': 'kree',
          'marvel/skrull': 'skrulls', 'marvel/inhuman': 'inhumans', 'marvel/gamma': 'gamma', 'marvel/variant': 'variants',
          'marvel/vampire': 'vampires', 'marvel/demon': 'demons', 'marvel/eternal': 'eternals', 'marvel/atlantean': 'atlanteans',
          'marvel/grunt': 'grunts'}
forms_table, min_stage, skins_by_id, eggs_of = {}, {}, {}, {}


def tags_for(tags, faction, eid, reality=None):
    out = {TAG_OF[t] for t in tags if t in TAG_OF}
    out.add('heroes' if faction == 'ally' else 'villains')
    if reality == 'Earth-199999':
        out.add('mcu')
    elif reality == 'Earth-1610':
        out.add('ultimate')
    for t in out:
        tag_ids[t].append(f'{NS}:{eid}')


STONE_HOLDERS = {}
for sid, holders in STONE_DROPS.items():
    for h in holders:
        STONE_HOLDERS.setdefault(RENAMED.get(h, h), []).append(sid)
ORIGIN_DROPS = {'spider_man': 'radioactive_spider', 'captain_america': 'super_soldier_serum', 'bruce_banner': 'gamma_bomb_core',
                'mister_fantastic': 'cosmic_ray_canister', 'ant_man': 'pym_particles', 'wolverine': 'weapon_x_adamantium',
                'black_panther': 'heart_shaped_herb', 'green_goblin': 'goblin_formula', 'ghost_rider': 'hellfire_contract',
                'silver_surfer': 'spark_of_the_power_cosmic', 'nova': 'nova_centurion_helmet', 'doctor_strange': 'book_of_the_vishanti',
                'juggernaut': 'crimson_gem_of_cyttorak', 'iron_man': 'arc_reactor', 'venom': 'symbiote_sample', 'phoenix': 'phoenix_force_ember',
                'captain_marvel': 'nega_bands', 'wenwu': 'the_ten_rings', 'scarlet_witch': 'the_darkhold', 'weapon_x_soldier': 'weapon_x_adamantium',
                'oscorp_guard': 'goblin_formula', 'aim_agent': 'extremis_injector'}
ORIGIN_DROPS = {RENAMED.get(k, k): v for k, v in ORIGIN_DROPS.items()}
for c in ALL:
    c['name'] = clean(c['name'])
    while c['id'] in seen_ids or c['id'] in OTHER_IDS:
        c['id'] += '_mv'
    seen_ids.add(c['id'])
for c in ALL:
    cid = c['id']
    wid = c['weapon']
    wp = WEAPON.get(wid)
    stage_names = list(c['stages']) or ['Rookie']
    max_stage = max(a['stage'] for a in c['abilities'])
    stage_names = stage_names[:max_stage + 1] if len(stage_names) > max_stage else stage_names + ['Mastery'] * (max_stage + 1 - len(stage_names))
    ally = c['faction'] == 'ally'
    make_power(cid, c['name'], c['desc'] or c['title'], c['abilities'], c['palette'], stage_names, ally, c['boss'], list(c['tags']),
               f'#{NS}:villains' if ally else f'#{NS}:heroes', 'villains' if ally else 'heroes')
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
    for sid in STONE_HOLDERS.get(cid, ()):
        drops.append({'item': f'{NS}:{sid}', 'chance': 0.2})
    if cid == 'thanos':
        drops += [{'item': f'{NS}:{s[0]}', 'chance': 0.1} for s in RC.STONES]
    if cid in ORIGIN_DROPS:
        drops.append({'item': f'{NS}:{ORIGIN_DROPS[cid]}', 'chance': 0.05 if cid in GRUNT_IDS else 0.15})
    if cid in GRUNT_IDS:
        drops.append({'item': 'minecraft:iron_nugget', 'chance': 0.3})
    if drops:
        base['drops'] = drops
    if c['spawn']:
        base['spawn'] = c['spawn']
    if cid in GUARDIANS:
        base['structure'] = f'{NS}:{GUARDIANS[cid]}'
    characters.append(base)
    tags_for(c['tags'], c['faction'], cid, c.get('reality'))
    LANG[f'entity.{NS}.{cid}'] = c['name']
    LANG[f'item.{NS}.{cid}_spawn_egg'] = f'{c["name"]} Spawn Egg'
    img(f'assets/{NS}/textures/item/egg/{cid}_spawn_egg.png', egg(c['palette'][0], c['palette'][1]))
    eggs_of[cid] = f'{NS}:item/egg/{cid}_spawn_egg'
    summon_fn(cid, c['name'], c['faction'], c['boss'], 'joins you, ready to spar' if ally else 'appears')
    # ---- transformations: each form is its own entity; the base turns into the next form mid-fight
    prev = cid
    spec = dict(c['skin'] or {})
    for f in c['forms']:
        fid = f['id']
        while fid in seen_ids or fid in OTHER_IDS:
            fid += '_mv'
        seen_ids.add(fid)
        e = dict(base, id=fid, name=clean(f['name']), health=round(base['health'] * f['mult'], 1), attack=round(base['attack'] * f['mult'], 1),
                 armor=round(base['armor'] * min(1.5, f['mult']), 1), ability_scale=0.7)
        for k in ('spawn', 'structure'):
            e.pop(k, None)
        if f['boss'] or c['boss']:
            e['boss'] = True
        spec = dict(spec, **f['skin'])
        fs = f['scale'] or sc
        e.update(scale=fs, height=round(f['height'] or 1.8 * fs, 2), width=round(0.6 * max(1.0, fs * 0.8), 2))
        img(f'assets/{NS}/textures/entity/{fid}.png', paint(spec, seed=W.seed(fid) & 0xffff))
        characters.append(e)
        forms_table[f'{NS}:{prev}'] = {'into': f'{NS}:{fid}', 'mob_health': f['at'], 'shout': f['shout']}
        if f['stage'] is not None:
            min_stage[f'{NS}:{fid}'] = f['stage']
        tags_for(c['tags'], c['faction'], fid)
        LANG[f'entity.{NS}.{fid}'] = clean(f['name'])
        LANG[f'item.{NS}.{fid}_spawn_egg'] = f'{clean(f["name"])} Spawn Egg'
        img(f'assets/{NS}/textures/item/egg/{fid}_spawn_egg.png', egg(c['palette'][1], c['palette'][0]))
        eggs_of[fid] = f'{NS}:item/egg/{fid}_spawn_egg'
        summon_fn(fid, clean(f['name']), c['faction'], e.get('boss', False), 'transforms before you')
        prev = fid

# ---- reality variants: another reality's version of a main-cast character, sharing its power, egg and costume
print('variants ...', flush=True)
by_id = {c['id']: c for c in characters}
for v in VARIANTS:
    vid = v['id']
    while vid in seen_ids or vid in OTHER_IDS:
        vid += '_mv'
    seen_ids.add(vid)
    of = by_id.get(v['owner'])
    if of is None:
        continue
    e = dict(of, id=vid, name=clean(v['name']), faction=v['faction'], health=round(of['health'] * 0.85, 1), attack=round(of['attack'] * 0.9, 1),
             ability_scale=0.5)
    for k in ('spawn', 'structure', 'boss', 'drops', 'held'):
        e.pop(k, None)
    if v['slim']:
        e['slim'] = True
    characters.append(e)
    img(f'assets/{NS}/textures/entity/{vid}.png', paint(v['skin'], seed=W.seed(vid) & 0xffff))
    tags_for(list(HAND[v['owner']]['tags']) + ['marvel/variant'], v['faction'], vid, v['reality'])
    LANG[f'entity.{NS}.{vid}'] = clean(v['name'])
    LANG[f'item.{NS}.{vid}_spawn_egg'] = f'{clean(v["name"])} Spawn Egg'
    eggs_of[vid] = eggs_of[of['id']]

for c in characters:
    eid = c['id']
    if eggs_of[eid] == f'{NS}:item/egg/{eid}_spawn_egg':
        w(f'assets/{NS}/models/item/egg/{eid}_spawn_egg.json', {'parent': 'minecraft:item/generated',
                                                                'textures': {'layer0': f'{NS}:item/egg/{eid}_spawn_egg'}})
    w(f'assets/{NS}/items/{eid}_spawn_egg.json', {'model': {'type': 'minecraft:model', 'model': eggs_of[eid]}})
for k, v in tag_ids.items():
    w(f'data/{NS}/tags/entity_type/{k}.json', {'values': sorted(set(v))})

# ==================================================================================== armour
print('armour ...', flush=True)
SLOT_ORDER = ['helmet', 'chestplate', 'leggings', 'boots']
SLOT_WORD = {'helmet': 'helmet', 'chestplate': 'suit top', 'leggings': 'leggings', 'boots': 'boots'}
TIERS = {'rare': {'durability': 25, 'toughness': 1.0, 'knockback': 0.0, 'enchant': 15, 'repair': 'iron'},
         'epic': {'durability': 37, 'toughness': 3.0, 'knockback': 0.1, 'enchant': 15, 'repair': 'netherite'},
         'uncommon': {'durability': 18, 'toughness': 0.0, 'knockback': 0.0, 'enchant': 15, 'repair': 'iron'}}
armor_sets = []
for s in mv_armor.SETS:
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
        LANG[f'item.{NS}.{p.id}'] = p.id.replace('_', ' ').title().replace('Mk', 'Mk').replace('Of', 'of')
        LANG[f'item.{NS}.{p.id}.desc'] = f'The {SLOT_WORD[slot]} of the {s["name"]}, modelled in 3D.'
        pieces.append({'id': p.id, 'kind': 'armor', 'slot': slot, 'asset': s['id'], 'rarity': rar, 'tier': tier, 'label': f'{NS}.armor_set.{s["id"]}'})
    bonus_names = [e.split(':')[1].replace('_', ' ').title() + ('' if a == 0 else ' ' + 'I' * (a + 1)) for e, a in s['bonus']]
    LANG[f'{NS}.armor_set.{s["id"]}'] = f'{s["name"]} — Full set: ' + (', '.join(bonus_names[:-1]) + ' and ' + bonus_names[-1]
                                                                       if len(bonus_names) > 1 else bonus_names[0])
    armor_sets.append({'id': s['id'], 'ns': NS, 'name': s['name'], 'bonus': [{'effect': e, 'amplifier': a} for e, a in s['bonus']], 'pieces': pieces})

# the look layer finds each piece's 3D look through the index (an empty equipment asset is rejected by the game, so none is written)
w(f'assets/{NS}/looks/index.json', {'modes': {}, 'armor': {f'{NS}:{p["id"]}': f'armor/{p["id"]}' for s in armor_sets for p in s['pieces']}})

# ==================================================================================== pack files
ids = [i['id'] for i in items] + [f'{l["id"]}_key' for l in line_json] + [f'{c["id"]}_spawn_egg' for c in characters] + \
    [p['id'] for s in armor_sets for p in s['pieces']]
seen, dup = set(), set()
for x in ids:
    if x in seen:
        dup.add(x)
    seen.add(x)
assert not dup, f'item ids used twice: {sorted(dup)[:20]}'
w(f'animecombat/{NS}.json', {'_comment': 'Generated by tools/marvel/gen/content.py. Do not edit by hand.', 'gear_tab': 'arsenal',
                             'contracts': 'marvel_contracts', 'characters': characters, 'items': items})
w(f'animecombat/{NS}_evolution.json', {'_comment': 'Marvel: weapon stages (unlocked by abilities for players, by health for mobs) and '
                                                   'transformations (a mob becomes its next form at mob_health).',
                                       'weapons': evolution, 'forms': forms_table, 'min_stage': min_stage})
w(f'animecombat/{NS}_mechs.json', {'_comment': 'Generated by tools/marvel/gen/content.py: Marvel battle suits, jets and starships.',
                                   'mechs': mechs, 'lines': line_json})
w(f'animecombat/{NS}_armor_sets.json', {'_comment': 'Marvel suits, merged into animecombat/armor.json by build.sh.', 'sets': armor_sets})

LANG.update({
    f'itemGroup.{NS}.characters': 'Marvel: Characters',
    f'itemGroup.{NS}.arsenal': 'Marvel: Weapons, Suits, Origins & Infinity Stones',
    f'itemGroup.{NS}.technique_scrolls': 'Marvel: S.H.I.E.L.D. Files',
    f'itemGroup.{NS}.knightmares': 'Marvel: Vehicles & Battle Suits',
})
w(f'assets/{NS}/lang/en_us.json', dict(sorted(LANG.items())))

print(f'{len(characters)} entities ({len(ROSTER)} main cast, {len(WIKI)} wiki, {len(VARIANTS)} variants), {len(forms_table)} transformations, '
      f'{len(WEAPONS)} weapons, {len(RC.RACES)} races, {len(ORIGIN_ITEMS)} origins, {len(RC.STONES)} stones, {len(mechs)} vehicles, '
      f'{len(armor_sets)} suits ({sum(len(s["pieces"]) for s in armor_sets)} pieces), {len(VFX_DONE)} VFX, {FILES} files')
