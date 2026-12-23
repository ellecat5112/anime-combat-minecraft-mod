"""Generates the whole Dragon Ball pack into an overlay folder that is copied over src/main/resources (see ../build.sh).

    python3 content.py <out_dir>

Writes:
  data/dragonball/animecombat/races        every race of the wiki (playable; NPC-only ones hidden)
  data/dragonball/animecombat/powers       transformation lines (modes = forms), racial powers, every character's power,
                                           the technique compendiums (every technique no character slot took)
  data/dragonball/animecombat/quests ...   a quest per form (race-gated), per character stage; questlines, catalysts, bosses
  animecombat/dragonball.json              characters (+ forms), weapons, Dragon Balls, foods, objects, armour pieces
  animecombat/dragonball_evolution.json    mob transformations (a character becomes its next form at low health)
  animecombat/dragonball_mechs.json        every spaceship and vehicle
  animecombat/dragonball_armor_sets.json   3D outfit sets, merged into animecombat/armor.json by build.sh
  assets/dragonball                        looks (hair, auras, bodies), rigs, textures, item models, VFX, lang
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
import races as R
import techniques as T
import looks as LK
import wikigen
import db_gear as G
import db_clothing as DBC
import weapons as OPW
import core as armor_core
from powers import A
from db_skins import paint
from render import rig_scene, rot_x, rot_y

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/db_overlay'
RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'src', 'main', 'resources')
LANG = {}
FILES = 0
GROUP = 'Dragon Ball'

OTHER_IDS, OTHER_MECHS = set(), set()
for pack in ('jjk', 'fma', 'bleach', 'sds', 'codegeass', 'onepiece'):
    path = os.path.join(RES, 'animecombat', pack + '.json')
    if os.path.exists(path):
        OTHER_IDS |= {c['id'] for c in json.load(open(path))['characters']}
    path = os.path.join(RES, 'animecombat', pack + '_mechs.json')
    if os.path.exists(path):
        OTHER_MECHS |= {m['id'] for m in json.load(open(path))['mechs']}

# bosses that guard a landmark built by tools/structures (keep the two in step)
GUARDIANS = {'Commander Red': 'red_ribbon_hq', 'Frieza': 'frieza_spaceship', 'Cell': 'cell_games_arena', 'Emperor Pilaf': 'pilaf_castle',
             'General White': 'muscle_tower', 'Dr. Gero': 'gero_lab', 'Nappa': 'saiyan_pod_crater', 'Dabura': 'babidi_spaceship',
             'Kid Buu': 'majin_buu_house', 'Dr. Myuu': 'm2_fortress', 'Beerus': 'beerus_planet', 'Jiren': 'tournament_of_power',
             'Broly': 'planet_vampa', 'Gomah': 'demon_palace', 'Towa': 'time_nest', 'Mechikabura': 'demon_volcano'}   # by wiki page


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


def sentence(s, n=240):
    s = clean(s or '')
    return (re.split(r'(?<=\.)\s', s)[0] if s else '')[:n]


# ==================================================================================== atlas
atlas_path = os.path.join(OUT, f'assets/{NS}/textures/item/weapon/atlas.png')
os.makedirs(os.path.dirname(atlas_path), exist_ok=True)
ATLAS = build_atlas(atlas_path)
FILES += 1
ATLAS_MATS = set(M.MATERIALS)
P, IB, _ = W.pages()

# ==================================================================================== VFX
SOUNDS = {
    'slash': 'minecraft:entity.player.attack.sweep', 'projectile': 'minecraft:entity.blaze.shoot', 'beam': 'minecraft:entity.warden.sonic_boom',
    'blink': 'minecraft:entity.enderman.teleport', 'dash': 'minecraft:entity.player.attack.knockback', 'area_burst': 'minecraft:entity.generic.explode',
    'self': 'minecraft:block.beacon.power_select', 'field': 'minecraft:block.respawn_anchor.charge', 'construct': 'minecraft:block.amethyst_block.break',
    'cone': 'minecraft:entity.player.attack.sweep', 'barrage': 'minecraft:entity.blaze.shoot', 'pull': 'minecraft:entity.evoker.cast_spell',
    'strike': 'minecraft:entity.player.attack.crit', 'infinity': 'minecraft:block.beacon.activate', 'repulse': 'minecraft:entity.generic.explode',
    'eruption': 'minecraft:entity.generic.explode', 'mark': 'minecraft:block.beacon.ambient', 'vortex': 'minecraft:entity.evoker.prepare_summon',
    'slam': 'minecraft:entity.iron_golem.attack', 'swap': 'minecraft:entity.illusioner.mirror_move', 'summon': 'minecraft:entity.evoker.prepare_summon',
    'freeze_frame': 'minecraft:block.glass.break',
}


def vfx(beh, c1, c2, ult):
    """Ki attacks: glowing beams with a charge ball, blasts, barrages of ki bullets, flashes and shockwaves."""
    parts = [{'type': 'sound', 'anchor': 'source', 'sound': SOUNDS.get(beh, 'minecraft:entity.player.attack.sweep'),
              'volume': 1.0, 'pitch': 0.8 if ult else 1.1, 'pitch_variance': 0.1}]
    if beh == 'beam':
        parts.append({'type': 'burst', 'anchor': 'source', 'offset': [0, 1.3, 0], 'particle': 'minecraft:end_rod', 'count': 16, 'spread': 0.3,
                      'speed': 0.05, 'color': c2})
        parts.append({'type': 'beam', 'anchor': 'source', 'offset': [0, 1.3, 0], 'delay': 3, 'length': 36 if ult else 26, 'width': 1.6 if ult else 0.9,
                      'duration': 16 if ult else 10, 'color': c1, 'core_color': c2, 'spiral': 1.0})
    if beh in ('projectile', 'barrage', 'eruption'):
        parts.append({'type': 'projectile', 'anchor': 'source', 'offset': [0, 1.4, 0], 'speed': 3.5 if beh == 'eruption' else 5.0, 'lifetime': 8,
                      'head_particle': 'minecraft:end_rod', 'trail_particle': 'minecraft:electric_spark', 'trail_density': 2,
                      'size': 1.6 if beh == 'eruption' else (0.6 if ult else 0.4), 'color': c1})
    if beh in ('slash', 'cone', 'strike', 'dash'):
        for k, roll in enumerate((-30, 30) if beh != 'strike' else (0,)):
            parts.append({'type': 'slash', 'anchor': 'target' if beh == 'strike' else 'source', 'delay': k, 'offset': [0, 1.1, 0],
                          'radius': 2.4 if ult else 1.6, 'arc': 170, 'roll': roll, 'duration': 4, 'segments': 24, 'thickness': 0.08,
                          'color': c2, 'glow_color': c1, 'edge_color': '#000000'})
    if beh in ('area_burst', 'eruption', 'slam', 'repulse', 'field', 'vortex', 'infinity', 'self', 'mark', 'pull'):
        parts.append({'type': 'ring', 'anchor': 'source' if beh in ('self', 'infinity', 'field', 'area_burst', 'mark', 'repulse', 'pull') else 'target',
                      'offset': [0, 0.2, 0], 'start_radius': 0.5, 'end_radius': 7 if ult else 4, 'duration': 10, 'segments': 40, 'color': c1})
        parts.append({'type': 'aura', 'anchor': 'source', 'radius': 1.0, 'height': 2.3, 'duration': 24 if ult else 14,
                      'particle': 'minecraft:end_rod', 'density': 8, 'follow': True, 'color': c1})
    if beh == 'blink':
        parts.append({'type': 'burst', 'anchor': 'source', 'offset': [0, 1, 0], 'particle': 'minecraft:end_rod', 'count': 10, 'spread': 0.4,
                      'speed': 0.1, 'color': c2})
    parts.append({'type': 'burst', 'anchor': 'target', 'offset': [0, 1, 0], 'particle': 'minecraft:crit', 'count': 22 if ult else 8,
                  'spread': 0.6, 'speed': 0.15, 'color': c2})
    parts.append({'type': 'camera', 'anchor': 'source', 'shake': 0.6 if ult else 0.15, 'shake_ticks': 10 if ult else 4,
                  'fov_punch': 0.06 if ult else 0.02, 'radius': 16})
    if ult:
        parts[-1]['hitstop'] = 3
        parts.append({'type': 'screen', 'anchor': 'source', 'effect': 'flash', 'duration': 5, 'intensity': 0.4, 'radius': 20})
    return {'parts': parts}


VFX_DONE = set()


def vfx_ref(beh, c1, c2, ult):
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
    'swap': ('spirit', 60, {'range': 24, 'others': 1}),
    'summon': ('spirit', 600, {'entity': 'minecraft:zombie', 'count': 2, 'duration': 400, 'health': 30}),
    'freeze_frame': ('spirit', 80, {'range': 10, 'duration': 40, 'freeze_seconds': 4}),
}
STAGE_REQ = [(20, 15), (45, 40), (75, 70)]
NO_DMG = ('self', 'infinity', 'summon', 'blink')


def build_ability(power_id, power_name, quests, ab, palette, quest=True):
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
    tags = [f'category/{["base", "awakened", "full_power"][min(st, 2)]}', 'dragonball/ki']
    if ab['ultimate']:
        tags.append('animecombat:ultimate')
    pal = ab.get('palette') or palette
    out = {'id': ab['id'], 'name': clean(ab['name']), 'requirements': req, 'costs': {resource: cost},
           'cooldown': ab['cooldown'] or (cd * (3 if ab['ultimate'] else 1)), 'behavior': f'animecombat:{ab["behavior"]}', 'params': params,
           'vfx': vfx_ref(ab['behavior'], pal[0], pal[1], ab['ultimate']), 'tags': tags}
    if quest:
        q = quests[min(st, len(quests) - 1)]
        out['unlock'] = [{'quest': f'{NS}:{power_id}/{q[0]}', 'hint': f"Complete the quest '{power_name} — {q[1]}'."}]
    return out


def make_power(cid, name, desc, abilities, palette, stage_names, ally, boss, tags, target, target_text, icon='minecraft:blaze_powder',
               scroll='Technique Scroll'):
    quests = [(['trial', 'awaken', 'final'][i], n) for i, n in enumerate(stage_names)]
    abl = [build_ability(cid, name, quests, a, palette) for a in abilities]
    unlock = [{'quest': f'{NS}:{cid}/trial', 'hint': f"Complete the quest '{name} — {stage_names[0]}'."}]
    if boss:
        unlock.append({'boss': f'{NS}:{cid}', 'hint': f'Defeat {name} (/function {NS}:summon/{cid}).'})
    w(f'data/{NS}/animecombat/powers/{cid}.json', {
        'name': name, 'description': clean(desc), 'icon': icon, 'requirements': {'stamina': 15},
        'tags': list(tags) + [f'tier/{min(5, 1 + len(stage_names))}'], 'unlock': unlock, 'abilities': abl, 'modes': []})
    steps = []
    for i, (key, sname) in enumerate(quests):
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
        learn = ', '.join(clean(a['name']) for a in stage_abs[:6]) or sname
        quest = {'name': f'{name} — {sname}',
                 'description': f'Prove you can wield the power of {name}.' if i == 0 else f'Awaken {sname}. Unlocks: {learn}.',
                 'requirements': {'stamina': max(5, stam - 5)}, 'objectives': objectives,
                 'rewards': [{'type': 'stat_points', 'amount': 5 + 3 * i},
                             {'type': 'resource', 'resource': 'animecombat:spirit' if i else 'animecombat:stamina'}]}
        if i:
            quest['prerequisites'] = [f'{NS}:{cid}/{quests[i - 1][0]}']
        w(f'data/{NS}/animecombat/quests/{cid}/{key}.json', quest)
        steps.append(f'{NS}:{cid}/{key}')
    w(f'data/{NS}/animecombat/questlines/{cid}.json', {
        'name': f'Path of {name}', 'description': f'Every stage of {name}: ' + ' > '.join(stage_names) + '.',
        'steps': steps, 'rewards': [{'type': 'stat_points', 'amount': 12}]})
    w(f'data/{NS}/animecombat/catalysts/{cid}_scroll.json', {
        'name': f'{scroll}: {name}', 'hint': f'Holds all of {name}. Found in the Dragon Ball: Technique Scrolls creative tab.',
        'icon': 'minecraft:paper', 'requirements': {'stamina': 15},
        'unlocks': {'powers': [f'{NS}:{cid}'], 'abilities': [f'{NS}:{cid}/{a["id"]}' for a in abl], 'modes': []}})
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
    w(f'assets/{NS}/items/{path.split("/")[-1]}.json', {'model': {'type': 'minecraft:model', 'model': f'{NS}:item/{path}'}})


def recipe(rid, pattern, key, result, count=1):
    w(f'data/{NS}/recipe/{rid}.json', {'type': 'minecraft:crafting_shaped', 'category': 'misc', 'pattern': pattern, 'key': key,
                                        'result': {'id': result, 'count': count}})


# ==================================================================================== races + transformation lines
print('races and transformations ...', flush=True)
RACES, LINES = R.build()
RACE_BY = {r['id']: r for r in RACES}
LOOK_INDEX = {}
img(f'assets/{NS}/textures/look/tint_white.png', LK.tint_texture())
QUEST_TARGET = {'saiyan': '#dragonball:villains', 'frieza_clan': '#dragonball:heroes'}
line_ids = set()
for l in LINES:
    lid = l['id']
    while lid in line_ids:
        lid += '_line'
    l['id'] = lid
    line_ids.add(lid)
    modes, steps = [], []
    who = ', '.join(RACE_BY[r]['name'] for r in l['races'][:6]) or 'anyone'
    for i, st in enumerate(l['stages']):
        sid = W.slug(st['name'])[:40] or f'stage_{i + 1}'
        tier = st['tier']
        look_key = st['look'] or 'power_up'
        aura = f'{NS}:transform/{lid}_{i + 1}_aura'
        enter = f'{NS}:transform/{lid}_{i + 1}_enter'
        w(f'assets/{NS}/animecombat_vfx/transform/{lid}_{i + 1}_aura.json', LK.aura_vfx(look_key, min(3.0, st['scale'])))
        w(f'assets/{NS}/animecombat_vfx/transform/{lid}_{i + 1}_enter.json', LK.enter_vfx(look_key, tier, min(3.0, st['scale'])))
        LOOK_INDEX[f'{NS}:{lid}#{i + 1}'] = LK.emit(look_key, lid, i + 1, w, img)
        mult = round(0.1 + 0.07 * tier, 2)
        stage = {'id': sid, 'name': clean(st['name']), 'requirements': {'mode': min(95, 5 + tier * 6), 'stamina': min(95, 10 + tier * 5)},
                 'entry_cost': 10 + tier * 4, 'drain': round(1 + tier * 0.6, 1),
                 'modifiers': [{'stat': 'stamina', 'add': 4 + tier * 3}, {'stat': 'spirit', 'multiply': mult}, {'stat': 'defense', 'add': tier},
                               {'stat': 'hp', 'multiply': round(mult * 0.5, 2)}],
                 'aura_vfx': aura, 'enter_vfx': enter,
                 'unlock': [{'quest': f'{NS}:form/{lid}/{sid}', 'hint': f"Complete the quest '{clean(st['name'])}' (Quests tab)."}]}
        if st['scale'] != 1.0:
            stage['scale'] = st['scale']
        if st['effects']:
            stage['effects'] = st['effects']
        modes.append(stage)
        desc = sentence(W.lead(P[st['wiki']]['text'], 400) if st['wiki'] in P else '') or f"The {clean(st['name'])} transformation."
        objectives = [{'id': 'mode', 'type': 'reach_stat', 'target': 'animecombat:mode', 'count': min(95, 5 + tier * 6),
                       'description': f'Reach {min(95, 5 + tier * 6)} Mode'},
                      {'id': 'hunt', 'type': 'kill_entity', 'target': '#dragonball:villains' if i % 2 == 0 else '#dragonball:bosses',
                       'count': 5 + tier * 2 if i % 2 == 0 else max(1, tier // 4), 'description': f'Defeat {5 + tier * 2} villains' if i % 2 == 0 else
                       f'Defeat {max(1, tier // 4)} Dragon Ball bosses'}]
        if i:
            objectives.append({'id': 'train', 'type': 'use_ability', 'target': f'{NS}:{lid}/{W.slug(l["stages"][0]["name"])[:40] or "stage_1"}',
                               'count': 1, 'description': 'Train in your previous form'} if False else
                              {'id': 'stat', 'type': 'reach_stat', 'target': 'animecombat:spirit', 'count': min(95, 10 + tier * 5),
                               'description': f'Reach {min(95, 10 + tier * 5)} Spirit'})
        quest = {'name': clean(st['name']), 'description': f'{desc} Open to: {who}.', 'requirements': {'stamina': min(90, 5 + tier * 4)},
                 'objectives': objectives, 'rewards': [{'type': 'stat_points', 'amount': 3 + tier}]}
        if i:
            quest['prerequisites'] = [f'{NS}:form/{lid}/{W.slug(l["stages"][i - 1]["name"])[:40] or f"stage_{i}"}']
        w(f'data/{NS}/animecombat/quests/form/{lid}/{sid}.json', quest)
        steps.append(f'{NS}:form/{lid}/{sid}')
    ldesc = l['desc'] or sentence(W.lead(P[l['wiki']]['text'], 400) if l['wiki'] in P else '') or f"The {l['name']} transformations."
    w(f'data/{NS}/animecombat/powers/{lid}.json', {
        'name': clean(l['name']), 'description': clean(ldesc) + ' Forms: ' + ' > '.join(clean(s['name']) for s in l['stages']) + '.',
        'icon': 'minecraft:nether_star', 'requirements': {}, 'tags': ['dragonball/transformation', 'animecombat:hidden'],
        'abilities': [], 'modes': modes})
    w(f'data/{NS}/animecombat/questlines/form_{lid}.json', {'name': f'Transformation: {clean(l["name"])}', 'description': f'Open to: {who}.',
                                                          'steps': steps, 'rewards': [{'type': 'stat_points', 'amount': 10}]})

# racial powers + race files
for r in RACES:
    rid = r['id']
    pid = f'{rid}_physiology'
    abl = []
    for k, tname in enumerate(r['abilities'][:4]):
        if tname in IB and T.kind(tname) == 'technique':
            a = T.ability(tname, 6, min(2, k // 2))
        else:
            beh, extra = ('self', {'heal': 40}) if re.search(r'regenerat|heal|zenkai|repair|potential|power', tname, re.I) else \
                ('pull', {'radius': 7, 'lifesteal': 0.6}) if re.search(r'absor', tname, re.I) else \
                ('blink', {'distance': 30}) if re.search(r'transmission|kai kai', tname, re.I) else ('beam', {'range': 40, 'width': 1.0})
            a = A(W.slug(tname)[:40], tname, beh, min(2, k // 2), T.damage_for(beh, 6, min(2, k // 2)), **extra)
        abl.append(build_ability(pid, r['name'], [], a, (r['color'], '#FFFFFF'), quest=False))
    if abl:
        w(f'data/{NS}/animecombat/powers/{pid}.json', {
            'name': f'{r["name"]} Physiology', 'description': f'What every {r["name"]} is born with. Granted by the race.', 'icon': 'minecraft:blaze_powder',
            'requirements': {}, 'tags': ['dragonball/racial'], 'abilities': abl, 'modes': []})
    mods = [{'stat': k, 'add': v} for k, v in r['modifiers'].items()]
    w(f'data/{NS}/animecombat/races/{rid}.json', {
        'name': r['name'], 'description': clean(r['desc'] or ' '.join(r['traits'])), 'group': GROUP, 'color': r['color'],
        'icon': 'minecraft:blaze_powder', 'modifiers': mods, 'effects': r['effects'], 'traits': r['traits'],
        'powers': [f'{NS}:{pid}'] if abl else [], 'transformations': [f'{NS}:{x}' for x in r['lines']], 'tags': ['dragonball'],
        'hidden': bool(r.get('hidden'))})
    LANG[f'race.{NS}.{rid}'] = r['name']
print(f'{len(RACES)} races, {len(LINES)} transformation lines', flush=True)

# ==================================================================================== weapons
print('weapons ...', flush=True)
WEAPONS = []          # dict(id, name, owner, effect, model_fn, damage, speed, reach, desc, wiki)
WEAPON_IDS = set()


def add_weapon(wid, name, fn, dmg, spd, reach, effect, owner=None, desc=None, wiki=None):
    base = wid
    k = 2
    while wid in WEAPON_IDS or wid in OTHER_IDS:
        wid = f'{base}_{k}'
        k += 1
    WEAPON_IDS.add(wid)
    WEAPONS.append(dict(id=wid, name=name, fn=fn, damage=dmg, speed=spd, reach=reach, effect=effect, owner=owner, desc=desc, wiki=wiki))
    return wid


WEAPON_OWNERS = {}
for t in T.all_of('weapon'):
    v = IB[t]
    desc = sentence(W.lead(P[t]['text'], 400) if t in P else '')
    us = W.users(v['fields'].get('user', ''))
    name = clean(re.sub(r'\s*\(.*?\)', '', t))
    if t in G.HAND_WEAPONS:
        fn, arch, dmg, spd, reach, eff = G.HAND_WEAPONS[t]
    else:
        arch = G.weapon_arch(t)
        dmg, spd, reach, eff = G.ARCH_STATS[arch]
        s = W.seed(t)
        fn = (lambda a=arch, s=s, n=W.slug(t)[:40]: OPW.build_weapon(n, a, s))
        dmg += s % 3
    wid = add_weapon(W.slug(t)[:40], name, fn, dmg, spd, reach, eff, desc=desc, wiki=t)
    for u in us[:6]:
        WEAPON_OWNERS.setdefault(u, wid)
for wid, name, fn, arch, dmg, spd, reach, eff, owner in G.EXTRA_HAND:
    WEAPON_OWNERS.setdefault(owner, add_weapon(wid, name, fn, dmg, spd, reach, eff, wiki=name))


def make_weapon(owner_id, owner_name, arch, s, wiki_title):
    dmg, spd, reach, eff = G.ARCH_STATS.get(arch, G.ARCH_STATS['sword'])
    wid = f'{owner_id}_{arch}'[:44]
    return add_weapon(wid, f"{owner_name}'s {arch.title()}", lambda wid=wid, a=arch, s=s: OPW.build_weapon(wid, a, s), dmg + s % 3, spd, reach, eff,
                      owner=owner_id)


# ==================================================================================== characters
print('characters ...', flush=True)
RESERVED = OTHER_IDS | {l['id'] for l in LINES} | {f'{r["id"]}_physiology' for r in RACES}
CHARS = wikigen.build(LINES, RESERVED, make_weapon)
for c in CHARS:
    if c['wiki'] in GUARDIANS:          # a landmark's guardian is fought there: always a hostile boss
        c['faction'], c['boss'] = 'hostile', True
for c in CHARS:
    if c['wiki'] in WEAPON_OWNERS and not c['weapon']:
        c['weapon'], c['held'] = WEAPON_OWNERS[c['wiki']], True
used_techs = {a.get('wiki') for c in CHARS for a in c['abilities']}

# every technique no character took goes into a compendium, so every technique of the wiki is learnable
left = [t for t in T.all_of('technique') if t not in used_techs]
by_beh = {}
for t in left:
    by_beh.setdefault(T.behaviour(t)[0], []).append(t)
BEH_NAME = {'beam': 'Energy Waves', 'projectile': 'Energy Spheres', 'barrage': 'Energy Barrages', 'strike': 'Rush Attacks', 'self': 'Power Ups',
            'repulse': 'Explosive Waves', 'infinity': 'Barriers', 'freeze_frame': 'Restraints', 'eruption': 'Great Ki Bombs', 'blink': 'Movement',
            'slash': 'Ki Blades', 'area_burst': 'Explosions', 'mark': 'Magic', 'construct': 'Ki Shaping', 'pull': 'Absorption', 'summon': 'Clones',
            'swap': 'Illusions', 'dash': 'Charges', 'field': 'Fields', 'vortex': 'Whirlwinds', 'slam': 'Ground Smashes', 'cone': 'Sweeps'}
compendiums = []
for beh, ts in sorted(by_beh.items()):
    for k in range(0, len(ts), 12):
        chunk = ts[k:k + 12]
        vol = k // 12 + 1
        cid = f'compendium_{beh}_{vol}'
        abl = [T.ability(t, 6, min(2, i // 4)) for i, t in enumerate(chunk)]
        ids = set()
        for a in abl:
            while a['id'] in ids:
                a['id'] += '_b'
            ids.add(a['id'])
        compendiums.append((cid, f'Martial Arts Compendium: {BEH_NAME.get(beh, beh.title())} {vol}', abl))
print(f'{len(CHARS)} characters, {len(left)} techniques in {len(compendiums)} compendiums, {len(WEAPONS)} weapons', flush=True)

# ==================================================================================== items: weapons
print('items ...', flush=True)
EFFECT_TEXT = {'gun': 'Right-click: fire', 'slash': 'Right-click: a flying slash', 'chain': 'Right-click: extend and yank a target',
               'execute': 'Kills weakened foes outright', 'flame': 'Sets targets alight', 'simple': 'A pure, honed edge', 'festering': 'Its wounds rot',
               'cloud': 'Pure force: sends targets flying', 'explode': 'Each hit detonates', 'lightning': 'Right-click: call down a bolt',
               'freeze': 'Freezes what it strikes'}
for k, v in EFFECT_TEXT.items():
    LANG[f'{NS}.tool.effect.{k}'] = v
LANG[f'{NS}.label.weapon'] = 'Dragon Ball Weapon'
items, evolution = [], {}
for wp in WEAPONS:
    wid = wp['id']
    items.append({'id': wid, 'kind': 'tool', 'damage': wp['damage'], 'speed': wp['speed'], 'reach': wp['reach'], 'durability': 4000,
                  'effect': wp['effect'], 'label': f'{NS}.label.weapon'})
    LANG[f'item.{NS}.{wid}'] = wp['name']
    LANG[f'item.{NS}.{wid}.desc'] = clean(wp['desc'] or 'A weapon of the Dragon Ball world.')
    model = wp['fn']().export(ATLAS)
    w(f'assets/{NS}/models/item/weapon/{wid}.json', model)
    w(f'assets/{NS}/items/{wid}.json', {'model': {'type': 'minecraft:model', 'model': f'{NS}:item/weapon/{wid}'}})
assert not (set(M.MATERIALS) - ATLAS_MATS), 'weapons used materials missing from the atlas'


def orb(c1, c2, stars=0, star_col=(216, 32, 32, 255), size=16):
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    px = im.load()
    a, b = tuple(int(c1[i:i + 2], 16) for i in (1, 3, 5)), tuple(int(c2[i:i + 2], 16) for i in (1, 3, 5))
    for y in range(size):
        for x in range(size):
            d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** 0.5
            if d < 6.6:
                t = min(1, max(0, (d - 1.5) / 5.5 + (y - 7.5) * 0.03))
                px[x, y] = tuple(int(b[i] * (1 - t) + a[i] * t) for i in range(3)) + (255,)
    spots = [(7, 7), (5, 6), (9, 9), (9, 5), (5, 9), (7, 4), (7, 10)]
    for k in range(stars):
        x, y = spots[k]
        px[x, y] = star_col
    px[5, 4] = (255, 255, 255, 255)
    return im


# Dragon Balls: every set of the wiki
BALL_SETS = [('earth', 'Earth Dragon Ball', 7, '#F89820', '#FFE080', 'entity.dragonball.shenron', 'Shenron', 10),
             ('namekian', 'Namekian Dragon Ball', 7, '#F8A040', '#FFF0A0', 'entity.dragonball.porunga', 'Porunga', 15),
             ('black_star', 'Black Star Dragon Ball', 7, '#8A7A7A', '#E8D8C8', 'entity.dragonball.black_star_shenron', 'Black Star Shenron', 20),
             ('super', 'Super Dragon Ball', 7, '#F8E8A0', '#FFFFF0', 'entity.dragonball.super_shenron', 'Super Shenron', 40),
             ('demon_realm', 'Demon Realm Dragon Ball', 3, '#C83A8A', '#F8B0E0', 'entity.dragonball.tamagami', 'Neva\'s Dragon', 20),
             ('cerealian', 'Cerealian Dragon Ball', 1, '#3AC8C0', '#C0FFF8', 'entity.dragonball.toronbo', 'Toronbo', 25),
             ('dark', 'Dark Dragon Ball', 7, '#3A1A4A', '#B070E0', 'entity.dragonball.dark_shenron', 'Dark Shenron', 25)]
for sid, sname, n, c1, c2, dragon_key, dragon_name, pts in BALL_SETS:
    LANG[dragon_key] = dragon_name
    wiki = sname if sname in P else 'Dragon Ball (object)'
    sdesc = sentence(W.lead(P[wiki]['text'], 400) if wiki in P else '')
    for star in range(1, n + 1):
        bid = f'{sid}_dragon_ball_{star}' if n > 1 else f'{sid}_dragon_ball'
        items.append({'id': bid, 'kind': 'dragon_ball', 'set': sid, 'star': star, 'count': n, 'dragon': dragon_key, 'points': pts, 'rarity': 'epic'})
        img(f'assets/{NS}/textures/item/{bid}.png', orb(c1, c2, min(star, 7), (20, 10, 20, 255) if sid in ('black_star', 'dark') else (216, 32, 32, 255)))
        item_model(bid)
        LANG[f'item.{NS}.{bid}'] = f'{sname} ({star}-Star)' if n > 1 else sname
        LANG[f'item.{NS}.{bid}.desc'] = sdesc or f'One of the {n} {sname}s.'
LANG.update({f'{NS}.wish.missing': 'You have %s of the %s Dragon Balls of this set.', f'{NS}.wish.hint': 'Gather all %s and use one: %s grants a wish.',
             f'{NS}.wish.granted': '%s rises! %s wished for power: +%s stat points.', f'{NS}.senzu.eaten': 'You ate the %s: fully restored!'})

# foods: healing items
FOOD_STATS = {'Senzu Bean': (1.0, 1000, []), 'Sacred Water': (0.5, 400, ['minecraft:strength:1']), 'Ultra Divine Water': (0.3, 600, ['minecraft:strength:2', 'minecraft:poison:1']),
              'Fruit of the Tree of Might': (1.0, 1000, ['minecraft:strength:2', 'minecraft:resistance:1']), 'Medi Bug': (0.6, 0, ['minecraft:regeneration:1']),
              'Paradise Herb': (0.4, 200, ['minecraft:regeneration:0']), 'Sleepy Grass': (0.2, 0, ['minecraft:slowness:2', 'minecraft:regeneration:2'])}
for t in T.all_of('food'):
    fid = W.slug(t)[:40]
    heal, restore, eff = FOOD_STATS.get(t, (0.3, 100, []))
    items.append({'id': fid, 'kind': 'senzu', 'heal': heal, 'restore': restore, 'effects': eff, 'rarity': 'rare' if t in FOOD_STATS else 'uncommon'})
    s = W.seed(t)
    col = '#5AAA3A' if 'Senzu' in t else ['#E8C040', '#C82020', '#F07A1E', '#E890B0', '#3AB8D8'][s % 5]
    img(f'assets/{NS}/textures/item/{fid}.png', orb(col, '#FFFFFF') if 'Senzu' not in t else orb('#3A8A2A', '#A0E070'))
    item_model(fid)
    LANG[f'item.{NS}.{fid}'] = clean(re.sub(r'\s*\(.*?\)', '', t))
    LANG[f'item.{NS}.{fid}.desc'] = sentence(W.lead(P[t]['text'], 400) if t in P else '') or 'Food of the Dragon Ball world.'
recipe('senzu_bean', [' S ', 'SGS', ' S '], {'S': 'minecraft:wheat_seeds', 'G': 'minecraft:golden_carrot'}, f'{NS}:senzu_bean', 2)

# objects and other balls: lore relics (the Dragon Radar, capsules, the Electric Rice Cooker, Blood Rubies...)
for t in T.all_of('object') + [x for x in T.all_of('ball') if x not in {b[1] for b in BALL_SETS} and x not in ('Dragon Ball (object)', 'Earth Dragon Ball')]:
    oid = W.slug(t)[:40]
    if oid in {i['id'] for i in items}:
        continue
    s = W.seed(t)
    items.append({'id': oid, 'kind': 'relic', 'rarity': 'rare', 'stack': 16, 'glint': 'ball' in T.kind(t)})
    cols = ['#F2F2F4', '#2A6AD0', '#C82020', '#E8C040', '#5A2A8A', '#3AC8C0', '#8A9098']
    img(f'assets/{NS}/textures/item/{oid}.png', orb(cols[s % 7], cols[(s >> 3) % 7]))
    item_model(oid)
    LANG[f'item.{NS}.{oid}'] = clean(re.sub(r'\s*\(.*?\)', '', t))
    LANG[f'item.{NS}.{oid}.desc'] = sentence(W.lead(P[t]['text'], 400) if t in P else '') or 'An object of the Dragon Ball world.'

# ==================================================================================== vehicles
print('vehicles ...', flush=True)
mechs, line_json = [], []
badge = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
img(f'assets/{NS}/textures/item/key_badge.png', badge)
for t in T.all_of('vehicle'):
    vid = W.slug(t)[:40]
    while vid in OTHER_MECHS or vid in OTHER_IDS:
        vid += '_db'
    s = W.seed(t)
    r, meta, kind, flying = G.vehicle(vid, t, s)
    data, tex = r.export()
    w(f'assets/{NS}/rigs/{vid}.json', data)
    img(f'assets/{NS}/textures/entity/{vid}.png', tex)
    name = clean(re.sub(r'\s*\(.*?\)', '', t))
    h = meta['height']
    mechs.append({'id': vid, 'name': name, 'kind': kind, 'width': meta['width'], 'height': h, 'scale': meta['scale'], 'health': 300.0, 'armor': 8.0,
                  'toughness': 4.0, 'speed': 0.5 if flying else 0.4, 'boost': 1.8, 'jump': 0.0, 'flight': flying, 'fly_speed': 0.45, 'step': 1.1,
                  'energy': 4000.0, 'drain': 0.05, 'melee': 6.0, 'melee_reach': round(meta['width'] + 1.6, 1), 'camera': round(max(5.0, h * 1.6 + 3), 1),
                  'seat': [0.0, round(h * 0.45, 2), 0.0], 'passengers': 3 if kind in ('spaceship', 'car', 'plane') else 1, 'hide_pilot': kind == 'spaceship',
                  'weapons': [], 'sound': 'ship' if kind in ('spaceship', 'boat') else 'car', 'line': vid, 'stage': 0})
    line_json.append({'id': vid, 'name': name, 'rarity': 'epic' if kind == 'spaceship' else 'rare', 'stages': [{'mech': vid}]})
    LANG[f'entity.{NS}.{vid}'] = name
    LANG[f'{NS}.mech_line.{vid}'] = name
    LANG[f'item.{NS}.{vid}_key'] = f'Hoi-Poi Capsule: {name}'
    img(f'assets/{NS}/textures/item/mech/{vid}.png', icon(data, tex))
    w(f'assets/{NS}/models/item/mech/{vid}.json', {'parent': 'minecraft:item/generated', 'textures': {'layer0': f'{NS}:item/mech/{vid}'}})
    w(f'assets/{NS}/items/{vid}_key.json', {'model': {'type': 'minecraft:model', 'model': f'{NS}:item/mech/{vid}'}})
    recipe(f'key/{vid}', ['ICI', 'CRC', 'ICI'], {'I': 'minecraft:iron_ingot', 'C': 'minecraft:copper_ingot', 'R': 'minecraft:redstone_block'},
           f'{NS}:{vid}_key')

# ==================================================================================== character entities + powers
print('character entities ...', flush=True)
characters, seen_ids = [], {m['id'] for m in mechs} | {i['id'] for i in items}
TAGS = ('heroes', 'villains', 'bosses', 'grunts', 'saiyans', 'namekians', 'frieza_race', 'androids', 'majin', 'demons', 'deities', 'angels',
        'z_fighters', 'frieza_force', 'red_ribbon_army', 'time_breakers', 'time_patrol', 'pride_troopers', 'fusions', 'dragons', 'enemies')
tag_ids = {k: [] for k in TAGS}
RACE_TAG = {'saiyan': 'saiyans', 'half_saiyan': 'saiyans', 'namekian': 'namekians', 'frieza_clan': 'frieza_race', 'android': 'androids',
            'bio_android': 'androids', 'majin_buu': 'majin', 'demon': 'demons', 'shinjin': 'deities', 'angel': 'angels', 'beerus_race': 'deities',
            'eternal_dragon': 'dragons'}
CAT_TAG = {'Z Fighters': 'z_fighters', 'Galactic Frieza Army': 'frieza_force', "Frieza's soldiers": 'frieza_force', 'Red Ribbon Army': 'red_ribbon_army',
           'Time Breakers': 'time_breakers', 'Time Patrol': 'time_patrol', 'Pride Troopers': 'pride_troopers', 'Fusion': 'fusions', 'Deities': 'deities',
           'Dragons': 'dragons'}
GRUNTS = {'cell_jr', 'saibamen', 'frieza_force_soldier', 'red_ribbon_army_soldier'}
forms_table, min_stage = {}, {}


def tags_for(c, eid):
    out = {'heroes' if c['faction'] == 'ally' else 'villains'}
    if c['faction'] != 'ally':
        out.add('enemies')
    if c['boss']:
        out.add('bosses')
    if c['race'] in RACE_TAG:
        out.add(RACE_TAG[c['race']])
    for cat in c['cats']:
        if cat in CAT_TAG:
            out.add(CAT_TAG[cat])
    if c['grade'] <= 3 and c['faction'] != 'ally':
        out.add('grunts')
    for t in out:
        tag_ids[t].append(f'{NS}:{eid}')


for c in CHARS:
    while c['id'] in seen_ids:
        c['id'] += '_db'
    seen_ids.add(c['id'])
for c in CHARS:
    cid = c['id']
    stage_names = list(c['stages'])
    max_stage = max(a['stage'] for a in c['abilities'])
    stage_names = stage_names[:max_stage + 1] + ['Mastery'] * max(0, max_stage + 1 - len(stage_names))
    ally = c['faction'] == 'ally'
    make_power(cid, c['name'], c['desc'] or c['name'], c['abilities'], c['palette'], stage_names, ally, c['boss'], list(c['tags']),
               '#dragonball:villains' if ally else '#dragonball:heroes', 'villains' if ally else 'heroes')
    sc = c['scale'] or 1.0
    base = {'id': cid, 'name': c['name'], 'faction': c['faction'], 'model': 'humanoid', 'grade': c['grade'],
            'width': round(0.6 * max(1.0, sc * 0.8), 2), 'height': round(1.8 * sc, 2), 'scale': sc, 'health': float(c['health']),
            'attack': float(c['attack']), 'armor': float(c['armor']), 'speed': c['speed'], 'follow': 40, 'power': f'{NS}:{cid}',
            'primary': c['palette'][0], 'secondary': c['palette'][1], 'ability_scale': 0.55}
    img(f'assets/{NS}/textures/entity/{cid}.png', paint(c['skin'], seed=W.seed(cid) & 0xffff))
    if c.get('slim'):
        base['slim'] = True
    if c['boss']:
        base['boss'] = True
    drops = []
    if c['weapon'] and c['held']:
        base['held'] = f'{NS}:{c["weapon"]}'
        drops.append({'item': f'{NS}:{c["weapon"]}', 'chance': 0.25 if c['boss'] else 0.08})
    if c['grade'] >= 6:
        drops.append({'item': f'{NS}:senzu_bean', 'chance': 0.15})
    if c['boss']:
        drops.append({'item': f'{NS}:earth_dragon_ball_{1 + W.seed(cid) % 7}', 'chance': 0.2})
    if drops:
        base['drops'] = drops
    if c['spawn']:
        base['spawn'] = c['spawn']
    if c['wiki'] in GUARDIANS:
        base['structure'] = f'{NS}:{GUARDIANS[c["wiki"]]}'
    characters.append(base)
    tags_for(c, cid)
    LANG[f'entity.{NS}.{cid}'] = c['name']
    LANG[f'item.{NS}.{cid}_spawn_egg'] = f'{c["name"]} Spawn Egg'
    img(f'assets/{NS}/textures/item/egg/{cid}_spawn_egg.png', egg(c['palette'][0], c['palette'][1]))
    summon_fn(cid, c['name'], c['faction'], c['boss'], 'joins you, ready to spar' if ally else 'appears')
    prev = cid
    for f in c['forms']:
        fid = f['id']
        while fid in seen_ids or fid in OTHER_IDS:
            fid += '_db'
        seen_ids.add(fid)
        e = dict(base, id=fid, name=clean(f['name']), health=round(base['health'] * f['mult'], 1), attack=round(base['attack'] * f['mult'], 1),
                 armor=round(base['armor'] * min(1.5, f['mult']), 1), ability_scale=0.7)
        for k in ('spawn', 'structure'):
            e.pop(k, None)
        fs = f['scale'] or sc
        e.update(scale=fs, height=round(1.8 * fs, 2), width=round(0.6 * max(1.0, fs * 0.8), 2))
        img(f'assets/{NS}/textures/entity/{fid}.png', paint(f['skin'], seed=W.seed(fid) & 0xffff))
        characters.append(e)
        forms_table[f'{NS}:{prev}'] = {'into': f'{NS}:{fid}', 'mob_health': max(0.05, f['at']), 'shout': f['shout']}
        min_stage[f'{NS}:{fid}'] = f['stage']
        tags_for(c, fid)
        LANG[f'entity.{NS}.{fid}'] = clean(f['name'])
        LANG[f'item.{NS}.{fid}_spawn_egg'] = f'{clean(f["name"])} Spawn Egg'
        img(f'assets/{NS}/textures/item/egg/{fid}_spawn_egg.png', egg(c['palette'][1], c['palette'][0]))
        summon_fn(fid, clean(f['name']), c['faction'], e.get('boss', False), 'transforms before you')
        prev = fid
for cid, name, abl in compendiums:
    make_power(cid, name, f'Every technique of this kind that no single fighter carries: {", ".join(a["name"] for a in abl[:6])}...', abl,
               ('#F8E060', '#FFFFFF'), ['Basics', 'Advanced', 'Secret'][:max(a['stage'] for a in abl) + 1], True, False, ['dragonball/compendium'],
               '#dragonball:villains', 'villains', icon='minecraft:book', scroll='Martial Arts Scroll')
for c in characters:
    w(f'assets/{NS}/models/item/egg/{c["id"]}_spawn_egg.json', {'parent': 'minecraft:item/generated',
                                                                'textures': {'layer0': f'{NS}:item/egg/{c["id"]}_spawn_egg'}})
    w(f'assets/{NS}/items/{c["id"]}_spawn_egg.json', {'model': {'type': 'minecraft:model', 'model': f'{NS}:item/egg/{c["id"]}_spawn_egg'}})
for k, v in tag_ids.items():
    w(f'data/{NS}/tags/entity_type/{k}.json', {'values': sorted(set(v))})

# ==================================================================================== armour
print('armour ...', flush=True)
SLOT_ORDER = ['helmet', 'chestplate', 'leggings', 'boots']
TIERS = {'rare': {'durability': 25, 'toughness': 1.0, 'knockback': 0.0, 'enchant': 15, 'repair': 'iron'},
         'epic': {'durability': 37, 'toughness': 3.0, 'knockback': 0.1, 'enchant': 15, 'repair': 'netherite'}}
armor_sets = []
look_armor = {}
SETS = G.build_sets()
covered = {s['wiki'] for s in SETS if s['wiki']}
for t in T.all_of('clothing'):
    if t in covered:
        continue
    pid, slot, p = G.clothing_piece(t, W.seed(t))
    s = G.new_set(pid, clean(re.sub(r'\s*\(.*?\)', '', t)), [('minecraft:resistance', 0)], [1, 3, 2, 1], 'rare', t)
    s['pieces'].update(DBC.build(t, pid) or {slot: p})  # hand-modelled from the wiki page where there is one
for s in SETS:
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
        LANG[f'item.{NS}.{p.id}'] = p.id.replace('_', ' ').title()
        LANG[f'item.{NS}.{p.id}.desc'] = f'Part of {s["name"]}, modelled in 3D.'
        pieces.append({'id': p.id, 'kind': 'armor', 'slot': slot, 'asset': s['id'], 'rarity': rar, 'tier': tier, 'label': f'{NS}.armor_set.{s["id"]}'})
        look_armor[f'{NS}:{p.id}'] = f'armor/{p.id}'
    # no equipment asset: an empty one is rejected by the game, and a missing one draws nothing (the 3D look does)
    bonus_names = [e.split(':')[1].replace('_', ' ').title() + ('' if a == 0 else ' ' + 'I' * (a + 1)) for e, a in s['bonus']]
    LANG[f'{NS}.armor_set.{s["id"]}'] = f'{s["name"]} — Full set: ' + (', '.join(bonus_names[:-1]) + ' and ' + bonus_names[-1]
                                                                       if len(bonus_names) > 1 else bonus_names[0])
    armor_sets.append({'id': s['id'], 'ns': NS, 'name': s['name'], 'bonus': [{'effect': e, 'amplifier': a} for e, a in s['bonus']], 'pieces': pieces})

# ==================================================================================== pack files
w(f'assets/{NS}/looks/index.json', {'modes': LOOK_INDEX, 'armor': look_armor})
ids = [i['id'] for i in items] + [f'{l["id"]}_key' for l in line_json] + [f'{c["id"]}_spawn_egg' for c in characters] + \
    [p['id'] for s in armor_sets for p in s['pieces']]
dup = {x for x in ids if ids.count(x) > 1} if len(ids) != len(set(ids)) else set()
assert not dup, f'item ids used twice: {sorted(dup)[:20]}'
w(f'animecombat/{NS}.json', {'_comment': 'Generated by tools/dragonball/gen/content.py. Do not edit by hand.', 'gear_tab': 'arsenal',
                             'contracts': 'dragonball_contracts', 'characters': characters, 'items': items})
w(f'animecombat/{NS}_evolution.json', {'_comment': 'Dragon Ball: mob transformations (a character becomes its next form at mob_health).',
                                       'weapons': evolution, 'forms': forms_table, 'min_stage': min_stage})
w(f'animecombat/{NS}_mechs.json', {'_comment': 'Generated by tools/dragonball/gen/content.py: every spaceship and vehicle of the wiki.',
                                   'mechs': mechs, 'lines': line_json})
w(f'animecombat/{NS}_armor_sets.json', {'_comment': 'Dragon Ball outfits, merged into animecombat/armor.json by build.sh.', 'sets': armor_sets})
LANG.update({
    f'itemGroup.{NS}.characters': 'Dragon Ball: Characters',
    f'itemGroup.{NS}.arsenal': 'Dragon Ball: Weapons, Dragon Balls & Outfits',
    f'itemGroup.{NS}.technique_scrolls': 'Dragon Ball: Technique Scrolls',
    f'itemGroup.{NS}.knightmares': 'Dragon Ball: Spaceships & Vehicles',
})
w(f'assets/{NS}/lang/en_us.json', dict(sorted(LANG.items())))
print(f'{len(characters)} entities, {len(forms_table)} mob transformations, {len(RACES)} races, {len(LINES)} transformation lines, '
      f'{len(WEAPONS)} weapons, {len(items)} items, {len(mechs)} vehicles, {len(armor_sets)} outfit sets '
      f'({sum(len(s["pieces"]) for s in armor_sets)} pieces), {len(VFX_DONE)} VFX, {FILES} files')
