"""Generates the whole Seven Deadly Sins pack into an overlay folder that is copied over
src/main/resources (see ../build.sh).

    python3 content.py <out_dir>

Writes: assets/sds (item, weapon and armour models, rigs, skins, lang), data/sds (powers, quests,
questlines, catalysts, bosses, summon functions, entity tags), animecombat/sds.json (characters and
items), animecombat/sds_evolution.json (weapon stages and transformations) and
animecombat/sds_armor_sets.json (merged into animecombat/armor.json by build.sh).
"""
import json
import os
import random
import sys

import numpy as _np
from PIL import Image

import kit
from kit import NS
from materials import build_atlas
from weapons import WEAPONS as HAND_WEAPONS
from roster import C as ROSTER, SUMMONS
from creatures import CREATURES
import wikigen
import wikitext as W
from sds_skins import paint
from sds_armor import SETS as ARMOR_SETS
from render import rig_scene as _rig_scene, rot_x as _rx, rot_y as _ry

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sds_overlay'
RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'src', 'main', 'resources')
LANG = {}
FILES = 0

# ids already used by the other packs: character ids share one table in JjkContent
OTHER_IDS = set()
for pack in ('jjk', 'fma', 'bleach'):
    path = os.path.join(RES, 'animecombat', pack + '.json')
    if os.path.exists(path):
        OTHER_IDS |= {c['id'] for c in json.load(open(path))['characters']}


def w(path, obj):
    global FILES
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8') as f:
        if isinstance(obj, (dict, list)):
            json.dump(obj, f, indent=2, ensure_ascii=False)
        else:
            f.write(obj)
    FILES += 1


def img(path, im):
    global FILES
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    im.save(full)
    FILES += 1


def uid(cid):
    """An id free in every pack (JjkContent keys characters by path only)."""
    return cid + '_7ds' if cid in OTHER_IDS else cid


# ==================================================================================== roster
HAND_TITLES = {c['wiki'] for c in ROSTER} | {c['wiki'] for c in CREATURES} | {'Estarossa', 'Mael', 'Mael & Estarossa'}
for c in ROSTER:
    c['id'] = uid(c['id'])
for c in CREATURES:
    c['id'] = uid(c['id'])
HAND_IDS = {c['id'] for c in ROSTER} | {c['id'] for c in CREATURES}
WIKI_CHARS, WIKI_WEAPONS, WIKI_CREATURES = wikigen.build(HAND_TITLES, HAND_WEAPONS, HAND_IDS | OTHER_IDS)
ROSTER = ROSTER + WIKI_CHARS
WEAPONS = HAND_WEAPONS + WIKI_WEAPONS
WEAPON = {x['id']: x for x in WEAPONS}

# ==================================================================================== weapons
atlas_path = os.path.join(OUT, f'assets/{NS}/textures/item/weapon/atlas.png')
os.makedirs(os.path.dirname(atlas_path), exist_ok=True)
ATLAS = build_atlas(atlas_path)
FILES += 1

EFFECT_TEXT = {
    'slash': 'Right-click: a flying slash', 'freeze': 'Freezes what it strikes', 'chain': 'Right-click: lash out and yank a target',
    'execute': 'Kills weakened foes outright', 'flame': 'Sets targets alight', 'simple': 'A pure, honed edge',
    'nullify': 'Breaks the magic it touches', 'festering': 'Its wounds rot and fester', 'cloud': 'Pure force: sends targets flying',
    'lightning': 'Right-click: call down a bolt', 'spark': 'Right-click: snap a spark that ignites the air',
    'explode': 'Each hit detonates', 'exorcist': 'Bonus damage to demons and the undead',
}
for k, v in EFFECT_TEXT.items():
    LANG[f'{NS}.tool.effect.{k}'] = v
LANG[f'{NS}.label.sacred_treasure'] = 'Sacred Treasure'
LANG[f'{NS}.label.weapon'] = 'Seven Deadly Sins Weapon'
LANG[f'{NS}.evolve.player'] = '%s has evolved: %s!'
LANG[f'{NS}.evolve.mob'] = '%s: "%s"'

items, evolution = [], {}
all_names = {c['id']: c['name'] for c in ROSTER}
for wp in WEAPONS:
    wid, stages = wp['id'], wp['stages']
    first = stages[0]
    items.append({'id': wid, 'kind': 'tool', 'damage': first['damage'], 'speed': first['speed'], 'reach': first['reach'],
                  'durability': 4000, 'effect': wp['effect'], 'label': f'{NS}.label.{wp.get("label", "weapon")}'})
    LANG[f'item.{NS}.{wid}'] = first['name']
    owner = all_names.get(uid(wp['owner'])) if wp['owner'] else None
    chain = ' > '.join(s['name'] for s in stages)
    LANG[f'item.{NS}.{wid}.desc'] = (f"{owner}'s weapon. " if owner else '') + \
        (f'It evolves as its wielder grows: {chain}.' if len(stages) > 1 else 'It has a single form.')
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

# ==================================================================================== VFX & abilities (same scheme as the Bleach pack)
SOUNDS = {
    'slash': 'minecraft:entity.player.attack.sweep', 'projectile': 'minecraft:entity.blaze.shoot', 'beam': 'minecraft:entity.warden.sonic_boom',
    'blink': 'minecraft:entity.enderman.teleport', 'dash': 'minecraft:entity.player.attack.knockback', 'area_burst': 'minecraft:entity.generic.explode',
    'self': 'minecraft:block.beacon.power_select', 'field': 'minecraft:block.respawn_anchor.charge', 'construct': 'minecraft:block.stone.break',
    'cone': 'minecraft:entity.player.attack.sweep', 'barrage': 'minecraft:entity.arrow.shoot', 'pull': 'minecraft:entity.evoker.cast_spell',
    'strike': 'minecraft:entity.player.attack.crit', 'infinity': 'minecraft:block.beacon.activate', 'repulse': 'minecraft:entity.generic.explode',
    'eruption': 'minecraft:entity.generic.explode', 'mark': 'minecraft:entity.illusioner.cast_spell', 'vortex': 'minecraft:entity.evoker.prepare_summon',
    'slam': 'minecraft:entity.iron_golem.attack', 'domain': 'minecraft:entity.wither.spawn', 'swap': 'minecraft:entity.illusioner.mirror_move',
    'summon': 'minecraft:entity.evoker.prepare_summon', 'freeze_frame': 'minecraft:block.glass.break',
}


def vfx(beh, c1, c2, ult):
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
    if beh in ('area_burst', 'eruption', 'slam', 'repulse', 'domain', 'field', 'vortex', 'infinity', 'self'):
        parts.append({'type': 'ring', 'anchor': 'source' if beh in ('self', 'infinity', 'field', 'domain', 'area_burst') else 'target',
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
}
STAGE_REQ = [(20, 15), (45, 40), (75, 70)]


def build_ability(power, ab, palette):
    res, cd, params = BASE[ab['behavior']]
    params = dict(params)
    params.update(ab['params'])
    if ab['damage'] is not None and ab['behavior'] not in ('self', 'infinity', 'summon'):
        params['damage'] = ab['damage']
        params['scale_' + (ab['resource'] or res)] = 0.012
    st = ab['stage']
    stam, spir = STAGE_REQ[min(st, 2)]
    resource = ab['resource'] or res
    cost = round((8 + ab['damage'] * 0.35) if ab['damage'] else 30, 1)
    if ab['ultimate']:
        cost = max(cost, 50)
    costs = {resource: cost}
    if ab['ultimate']:
        costs['mode'] = 50
    req = {'stamina': stam} if resource == 'stamina' else {'spirit': spir}
    if st >= 1:
        req = {'stamina': stam, 'spirit': spir}
    tags = [f'category/{["base", "awakened", "full_power"][min(st, 2)]}']
    if ab['ultimate']:
        tags.append('animecombat:ultimate')
    q = power['quests'][min(st, len(power['quests']) - 1)]
    w(f'assets/{NS}/animecombat_vfx/{power["id"]}/{ab["id"]}.json', vfx(ab['behavior'], palette[0], palette[1], ab['ultimate']))
    return {'id': ab['id'], 'name': ab['name'], 'requirements': req, 'costs': costs, 'cooldown': ab['cooldown'] or (cd * (3 if ab['ultimate'] else 1)),
            'behavior': f'animecombat:{ab["behavior"]}', 'params': params, 'vfx': f'{NS}:{power["id"]}/{ab["id"]}', 'tags': tags,
            'unlock': [{'quest': f'{NS}:{power["id"]}/{q[0]}', 'hint': f"Complete the quest '{power['name']} — {q[1]}'."}]}


def make_power(cid, name, desc, abilities, palette, stage_names, ally, boss, tags, target, target_text):
    power = {'id': cid, 'name': name, 'quests': [(['trial', 'awaken', 'final'][i], n) for i, n in enumerate(stage_names)]}
    abl = [build_ability(power, a, palette) for a in abilities]
    unlock = [{'quest': f'{NS}:{cid}/trial', 'hint': f"Complete the quest '{name} — {stage_names[0]}'."}]
    if boss:
        unlock.append({'boss': f'{NS}:{cid}', 'hint': f'Defeat {name} (/function {NS}:summon/{cid}).'})
    w(f'data/{NS}/animecombat/powers/{cid}.json', {
        'name': name, 'description': desc, 'icon': 'minecraft:netherite_sword', 'requirements': {'stamina': 15},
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
                                   'description': f'Use {a["name"]} {8 + 4 * i} times'})
            objectives.append({'id': 'hunt', 'type': 'kill_entity', 'target': target, 'count': 15 * i, 'description': f'Defeat {15 * i} {target_text}'})
        learn = ', '.join(a['name'] for a in stage_abs) or sname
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
    w(f'data/{NS}/animecombat/catalysts/{cid}_scroll.json', {
        'name': f'Magic Scroll: {name}', 'hint': f'Holds all of {name}. Found in the Magic Scrolls creative tab.', 'icon': 'minecraft:paper',
        'requirements': {'stamina': 15}, 'unlocks': {'powers': [f'{NS}:{cid}'], 'abilities': [f'{NS}:{cid}/{a["id"]}' for a in abl], 'modes': []}})
    if boss:
        w(f'data/{NS}/animecombat/bosses/{cid}.json', {'name': name, 'description': desc, 'entity': f'{NS}:{cid}', 'min_damage_share': 0.15,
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


characters, seen_ids = [], set()
tag_ids = {k: [] for k in ('demons', 'goddesses', 'fairies', 'giants', 'holy_knights', 'commandments', 'sins', 'creatures', 'enemies', 'heroes')}
forms_table, min_stage = {}, {}
skins_by_id = {}

# ==================================================================================== creatures (rigs)
RIG_BY_ID = {}
for c in CREATURES:
    r, meta = c['build']()
    r.id = c['id']
    RIG_BY_ID[c['id']] = (r, meta, c)
for c in WIKI_CREATURES:
    RIG_BY_ID[c['id']] = (c['rig'], c['meta'], c)
roster_ids = {c['id'] for c in ROSTER}
for cid, (rig, meta, c) in RIG_BY_ID.items():
    if cid in roster_ids or cid in seen_ids:
        continue
    seen_ids.add(cid)
    name = ' '.join(c['name'].replace('"', "'").split())
    data, tex = rig.export()
    w(f'assets/{NS}/rigs/{cid}.json', data)
    img(f'assets/{NS}/textures/entity/{cid}.png', tex)
    abl = c['abilities'] or [dict(id='bite', name='Bite', behavior='strike', stage=0, damage=8, ultimate=False, resource=None, cooldown=None, params={})]
    top = max(a['stage'] for a in abl)
    stage_names = ['Wild', 'Enraged'][:top + 1]
    ally = c['faction'] in ('ally', 'summon')
    make_power(cid, name, f'The powers of {name}.', abl, c['palette'], stage_names, ally, c['boss'], ['sds/creature'],
               '#sds:heroes' if not ally else '#sds:demons', 'heroes' if not ally else 'demons')
    e = {'id': cid, 'name': name, 'faction': c['faction'], 'model': 'rig', 'grade': c['grade'], 'width': round(meta['width'], 2),
         'height': round(meta['height'], 2), 'scale': meta['scale'], 'health': float(c['health']), 'attack': float(c['attack']),
         'armor': float(c['armor']), 'speed': c['speed'], 'follow': 40, 'power': f'{NS}:{cid}', 'primary': c['palette'][0],
         'secondary': c['palette'][1], 'ability_scale': 0.55,
         'drops': [{'item': 'minecraft:bone', 'chance': 0.6, 'count': 2}, {'item': 'minecraft:experience_bottle', 'chance': 0.1 * c['grade']}]}
    if c.get('spawn') and not ally:
        e['spawn'] = c['spawn']
    if c['boss']:
        e['boss'] = True
    if meta.get('flying'):
        e['flying'] = True
    characters.append(e)
    tag_ids['creatures'].append(f'{NS}:{cid}')
    if c['faction'] == 'hostile':
        tag_ids['enemies'].append(f'{NS}:{cid}')
        if 'demon' in cid or cid in ('indura', 'chimera_indura', 'testament_beast', 'albion'):
            tag_ids['demons'].append(f'{NS}:{cid}')
    LANG[f'entity.{NS}.{cid}'] = name
    LANG[f'item.{NS}.{cid}_spawn_egg'] = f'{name} Spawn Egg'
    img(f'assets/{NS}/textures/item/egg/{cid}_spawn_egg.png', egg(c['palette'][0], c['palette'][1]))
    summon_fn(cid, name, c['faction'], c['boss'], 'appears' if not ally else 'comes to your side')

# ==================================================================================== characters
TAG_OF = {'sds/demon': 'demons', 'sds/goddess': 'goddesses', 'sds/fairy': 'fairies', 'sds/giant': 'giants', 'sds/holy_knight': 'holy_knights',
          'sds/commandment': 'commandments', 'sds/sin': 'sins'}
for c in ROSTER:
    c['name'] = ' '.join(c['name'].replace('"', "'").split())
    cid = c['id']
    if cid in seen_ids:
        cid = c['id'] = cid + '_2'
    seen_ids.add(cid)
    wid = c['weapon']
    wp = WEAPON.get(wid)
    stage_names = list(c['stages'])
    max_stage = max(a['stage'] for a in c['abilities'])
    stage_names = stage_names[:max_stage + 1] if len(stage_names) > max_stage else (stage_names + ['Mastery'] * (max_stage + 1 - len(stage_names)))
    ally = c['faction'] == 'ally'
    make_power(cid, c['name'], c['desc'] or c['title'], c['abilities'], c['palette'], stage_names, ally, c['boss'], list(c['tags']),
               '#sds:demons' if ally else '#sds:heroes', 'demons' if ally else 'heroes')
    if wp and wp.get('owner') and uid(wp['owner']) == cid:
        ev = evolution[f'{NS}:{wid}']['stages']
        for i in range(1, len(ev)):
            st_abs = [a for a in c['abilities'] if min(a['stage'], len(stage_names) - 1) == i]
            if st_abs:
                ev[i]['ability'] = f'{NS}:{cid}/{st_abs[0]["id"]}'
    rig = RIG_BY_ID.get(cid) if c['skin'] is None else None
    base = {'id': cid, 'name': c['name'], 'faction': c['faction'], 'model': 'rig' if rig else 'humanoid', 'grade': c['grade'],
            'width': 0.6 * max(1.0, c['scale'] * 0.8), 'height': round(1.8 * c['scale'], 2), 'scale': c['scale'], 'health': float(c['health']),
            'attack': float(c['attack']), 'armor': float(c['armor']), 'speed': c['speed'], 'follow': 40, 'power': f'{NS}:{cid}',
            'primary': c['palette'][0], 'secondary': c['palette'][1], 'ability_scale': 0.55}
    if rig:
        r, meta, _ = rig
        data, tex = r.export()
        w(f'assets/{NS}/rigs/{cid}.json', data)
        img(f'assets/{NS}/textures/entity/{cid}.png', tex)
        base.update(width=round(meta['width'], 2), height=round(meta['height'], 2), scale=meta['scale'])
    else:
        skins_by_id[cid] = c['skin']
        img(f'assets/{NS}/textures/entity/{cid}.png', paint(c['skin'], seed=W.seed(cid) & 0xffff))
    if c.get('slim'):
        base['slim'] = True
    if c['boss']:
        base['boss'] = True
    if wid and c['held']:
        base['held'] = f'{NS}:{wid}'
        base['drops'] = [{'item': f'{NS}:{wid}', 'chance': 0.25 if c['boss'] else 0.1}]
    if c['spawn']:
        base['spawn'] = c['spawn']
    characters.append(base)
    for t in c['tags']:
        if t in TAG_OF:
            tag_ids[TAG_OF[t]].append(f'{NS}:{cid}')
    (tag_ids['enemies'] if not ally else tag_ids['heroes']).append(f'{NS}:{cid}')
    LANG[f'entity.{NS}.{cid}'] = c['name']
    LANG[f'item.{NS}.{cid}_spawn_egg'] = f'{c["name"]} Spawn Egg'
    img(f'assets/{NS}/textures/item/egg/{cid}_spawn_egg.png', egg(c['palette'][0], c['palette'][1]))
    summon_fn(cid, c['name'], c['faction'], c['boss'], 'joins you, ready to spar' if ally else 'appears')
    # ---- transformations: each form is its own entity; the base turns into the next form mid-fight
    prev = cid
    spec = dict(c['skin'] or {})
    for f in c['forms']:
        fid = uid(f['id'])
        if fid in seen_ids:
            continue
        seen_ids.add(fid)
        spec = dict(spec, **f['skin'])
        sc = f['scale'] or base['scale']
        e = dict(base, id=fid, name=f['name'], health=round(base['health'] * f['mult'], 1), attack=round(base['attack'] * f['mult'], 1),
                 armor=round(base['armor'] * min(1.5, f['mult']), 1), scale=sc, height=round(f['height'] or 1.8 * sc, 2),
                 width=round(0.6 * max(1.0, sc * 0.8), 2), ability_scale=0.7)
        e.pop('spawn', None)
        if f['boss'] or c['boss']:
            e['boss'] = True
        characters.append(e)
        if c['skin'] is not None:
            img(f'assets/{NS}/textures/entity/{fid}.png', paint(spec, seed=W.seed(fid) & 0xffff))
        else:
            w(f'assets/{NS}/rigs/{fid}.json', data)
            img(f'assets/{NS}/textures/entity/{fid}.png', tex)
        forms_table[f'{NS}:{prev}'] = {'into': f'{NS}:{fid}', 'mob_health': f['at'], 'shout': f['shout']}
        if f['stage'] is not None:
            min_stage[f'{NS}:{fid}'] = f['stage']
        (tag_ids['enemies'] if not ally else tag_ids['heroes']).append(f'{NS}:{fid}')
        for t in c['tags']:
            if t in TAG_OF:
                tag_ids[TAG_OF[t]].append(f'{NS}:{fid}')
        LANG[f'entity.{NS}.{fid}'] = f['name']
        LANG[f'item.{NS}.{fid}_spawn_egg'] = f'{f["name"]} Spawn Egg'
        img(f'assets/{NS}/textures/item/egg/{fid}_spawn_egg.png', egg(c['palette'][1], c['palette'][0]))
        summon_fn(fid, f['name'], c['faction'], e.get('boss', False), 'transforms before you')
        prev = fid

# ---- summons conjured by abilities (humanoid copies)
for s in SUMMONS:
    sid = uid(s['id'])
    if sid in seen_ids:
        continue
    of = next(x for x in characters if x['id'] == uid(s['of']))
    seen_ids.add(sid)
    e = dict(of, id=sid, name=s['name'], faction='summon', health=round(of['health'] * 0.3, 1), attack=round(of['attack'] * 0.6, 1),
             ability_scale=0.35)
    for k in ('spawn', 'boss', 'drops'):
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

w(f'animecombat/{NS}.json', {'_comment': 'Generated by tools/sds/gen/content.py. Do not edit by hand.', 'gear_tab': 'sacred_treasures',
                             'contracts': 'demon_contracts', 'characters': characters, 'items': items})
w(f'animecombat/{NS}_evolution.json', {'_comment': 'Seven Deadly Sins: weapon stages (unlocked by abilities for players, by health for mobs) '
                                                   'and transformations (a mob becomes its next form at mob_health).',
                                       'weapons': evolution, 'forms': forms_table, 'min_stage': min_stage})

# ==================================================================================== armour
SLOT_ORDER = ['helmet', 'chestplate', 'leggings', 'boots']
SLOT_WORD = {'helmet': 'headpiece', 'chestplate': 'top', 'leggings': 'lower half', 'boots': 'footwear'}
TIERS = {'rare': {'durability': 25, 'toughness': 1.0, 'knockback': 0.0, 'enchant': 15, 'repair': 'iron'},
         'epic': {'durability': 37, 'toughness': 3.0, 'knockback': 0.1, 'enchant': 15, 'repair': 'netherite'},
         'uncommon': {'durability': 18, 'toughness': 0.0, 'knockback': 0.0, 'enchant': 15, 'repair': 'iron'}}
armor_sets = []
for make in ARMOR_SETS:
    s = make()
    rar = s.get('rarity', 'rare')
    tier = dict(TIERS[rar], defense=list(s['defense']))
    pieces = []
    for slot in SLOT_ORDER:
        if slot not in s['pieces']:
            continue
        r = s['pieces'][slot]
        pid = r.id
        rig, tex = r.export(tex_w=128)
        w(f'assets/{NS}/looks/rigs/armor/{pid}_3d.json', rig)
        img(f'assets/{NS}/textures/look/armor/{pid}_3d.png', tex)
        w(f'assets/{NS}/looks/armor/{pid}.json', {'layers': [{'kind': 'rig', 'rig': f'{NS}:rigs/armor/{pid}_3d',
                                                                'texture': f'{NS}:textures/look/armor/{pid}_3d.png', 'render': 'cutout'}]})
        ic = _rig_scene(rig, _np.array(tex).astype(float)).render(160, view=_rx(-12) @ _ry(-30), margin=0.04)
        bb = ic.getbbox()
        if bb:
            ic = ic.crop(bb)
        side = max(ic.size)
        sq = Image.new('RGBA', (side, side), (0, 0, 0, 0))
        sq.alpha_composite(ic, ((side - ic.size[0]) // 2, (side - ic.size[1]) // 2))
        img(f'assets/{NS}/textures/item/armor/{pid}.png', sq.resize((32, 32), Image.LANCZOS))
        w(f'assets/{NS}/models/item/armor/{pid}.json', {'parent': 'minecraft:item/generated', 'textures': {'layer0': f'{NS}:item/armor/{pid}'}})
        w(f'assets/{NS}/items/{pid}.json', {'model': {'type': 'minecraft:model', 'model': f'{NS}:item/armor/{pid}'}})
        LANG[f'item.{NS}.{pid}'] = pid.replace('_', ' ').title()
        LANG[f'item.{NS}.{pid}.desc'] = f'The {SLOT_WORD[slot]} of the {s["name"]}, modelled in 3D.'
        pieces.append({'id': pid, 'kind': 'armor', 'slot': slot, 'asset': s['id'], 'rarity': rar, 'tier': tier, 'label': f'{NS}.armor_set.{s["id"]}'})
    names = [e.split(':')[1].replace('_', ' ').title() + ('' if a == 0 else ' ' + 'I' * (a + 1)) for e, a in s['bonus']]
    LANG[f'{NS}.armor_set.{s["id"]}'] = f'{s["name"]} — Full set: ' + (', '.join(names[:-1]) + ' and ' + names[-1] if len(names) > 1 else names[0])
    armor_sets.append({'id': s['id'], 'ns': NS, 'name': s['name'], 'bonus': [{'effect': e, 'amplifier': a} for e, a in s['bonus']], 'pieces': pieces})
w(f'animecombat/{NS}_armor_sets.json', {'_comment': 'Seven Deadly Sins armour sets, merged into animecombat/armor.json by build.sh.', 'sets': armor_sets})

LANG[f'itemGroup.{NS}.characters'] = 'Seven Deadly Sins: Characters & Creatures'
LANG[f'itemGroup.{NS}.sacred_treasures'] = 'Seven Deadly Sins: Sacred Treasures & Weapons'
LANG[f'itemGroup.{NS}.technique_scrolls'] = 'Seven Deadly Sins: Magic Scrolls'
w(f'assets/{NS}/lang/en_us.json', dict(sorted(LANG.items())))

humanoids = sum(1 for c in characters if c['model'] == 'humanoid')
print(f'{len(characters)} entities ({humanoids} characters and forms, {len(characters) - humanoids} creatures), {len(forms_table)} transformations, '
      f'{len(WEAPONS)} weapons ({sum(len(x["stages"]) for x in WEAPONS)} models), {len(armor_sets)} armour sets '
      f'({sum(len(s["pieces"]) for s in armor_sets)} pieces), {FILES} files')
