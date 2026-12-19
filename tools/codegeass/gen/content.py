"""Generates the whole Code Geass pack into an overlay folder that is copied over src/main/resources
(see ../build.sh).

    python3 content.py <out_dir>

Writes:
  animecombat/codegeass_mechs.json   every Knightmare Frame and vehicle (rideable mechs), the
                                     activation-key lines, the pilots who deploy frames mid-fight and
                                     the Code bearers (read by MechContent and CodeGeass)
  animecombat/codegeass.json         characters (hand roster + every wiki character + AI frame units)
                                     and hand weapons (read by JjkContent)
  animecombat/codegeass_armor_sets.json  3D armour sets, merged into animecombat/armor.json by build.sh
  assets/codegeass                   rigs, textures, item models (weapons, keys, armour), lang, VFX
  data/codegeass                     powers, quests, questlines, catalysts, bosses, recipes, summon
                                     functions and entity tags
"""
import json
import os
import random
import re
import sys

import numpy as np
from PIL import Image

import kit
from kit import NS, build_atlas
import wikitext as W
import knightmares as K
from roster import C as ROSTER, A
import wikigen
from weapons import WEAPONS
from cg_skins import paint
import cg_armor
import core as armor_core
from render import rig_scene, rot_x, rot_y

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/cg_overlay'
RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'src', 'main', 'resources')
LANG = {}
FILES = 0

OTHER_IDS = set()
for pack in ('jjk', 'fma', 'bleach', 'sds'):
    path = os.path.join(RES, 'animecombat', pack + '.json')
    if os.path.exists(path):
        OTHER_IDS |= {c['id'] for c in json.load(open(path))['characters']}


# bosses that guard a landmark from tools/structures/code_geass.py (keep the two in step)
GUARDIANS = {'mao': 'ashford_academy', 'cornelia': 'viceroys_palace', 'charles': 'thought_elevator', 'vv': 'geass_order'}


def w(path, obj):
    global FILES
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8') as f:
        if isinstance(obj, (dict, list)):
            json.dump(obj, f, indent=1 if path.startswith('animecombat') else None, ensure_ascii=False,
                      separators=None if path.startswith('animecombat') else (',', ':'))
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
    if beh.startswith('codegeass:'):              # a Geass: the red bird sigil flares around the user
        return {'parts': [
            {'type': 'sound', 'anchor': 'source', 'sound': 'minecraft:entity.illusioner.cast_spell', 'volume': 1.0, 'pitch': 0.7, 'pitch_variance': 0.05},
            {'type': 'ring', 'anchor': 'source', 'offset': [0, 1.6, 0], 'start_radius': 0.3, 'end_radius': 5.0, 'duration': 12, 'segments': 40,
             'color': '#E0102A'},
            {'type': 'ring', 'anchor': 'source', 'offset': [0, 0.1, 0], 'start_radius': 0.5, 'end_radius': 3.0, 'duration': 14, 'segments': 32,
             'color': '#FF6070'},
            {'type': 'aura', 'anchor': 'source', 'radius': 1.0, 'height': 2.2, 'duration': 24, 'particle': 'minecraft:end_rod', 'density': 5,
             'follow': True, 'color': '#E0102A'},
            {'type': 'camera', 'anchor': 'source', 'shake': 0.1, 'shake_ticks': 4, 'fov_punch': 0.05, 'radius': 12}]}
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
    # the pack's own Geass behaviours (GeassExecutors.java)
    'codegeass:absolute_obedience': ('spirit', 300, {'range': 24}),
    'codegeass:memory_rewrite': ('spirit', 500, {'radius': 10}),
    'codegeass:time_freeze': ('spirit', 400, {'radius': 12}),
    'codegeass:mind_read': ('spirit', 600, {'radius': 16}),
    'codegeass:future_sight': ('spirit', 700, {'duration': 300}),
    'codegeass:geass_canceller': ('spirit', 500, {'radius': 10}),
    'codegeass:code': ('spirit', 2400, {'duration': 1200}),
}
STAGE_REQ = [(20, 15), (45, 40), (75, 70)]


def behavior_id(b):
    return b if ':' in b else f'animecombat:{b}'


def build_ability(power, ab, palette, quest=True):
    res, cd, params = BASE[ab['behavior']]
    params = dict(params)
    params.update(ab['params'])
    if ab['damage'] is not None and ab['behavior'] not in ('self', 'infinity', 'summon') and not ab['behavior'].startswith('codegeass:'):
        params['damage'] = ab['damage']
        params['scale_' + (ab['resource'] or res)] = 0.012
    st = ab['stage']
    stam, spir = STAGE_REQ[min(st, 2)]
    resource = ab['resource'] or res
    cost = round((8 + ab['damage'] * 0.35) if ab['damage'] else 30, 1)
    if ab['ultimate']:
        cost = max(cost, 50)
    costs = {resource: cost}
    req = {'stamina': stam} if resource == 'stamina' else {'spirit': spir}
    if st >= 1:
        req = {'stamina': stam, 'spirit': spir}
    tags = [f'category/{["base", "awakened", "full_power"][min(st, 2)]}']
    if ab['ultimate']:
        tags.append('animecombat:ultimate')
    if ab['behavior'].startswith('codegeass:'):
        tags.append('codegeass/geass')
    w(f'assets/{NS}/animecombat_vfx/{power["id"]}/{ab["id"]}.json', vfx(ab['behavior'], palette[0], palette[1], ab['ultimate']))
    out = {'id': ab['id'], 'name': ab['name'], 'requirements': req, 'costs': costs,
           'cooldown': ab['cooldown'] or (cd * (3 if ab['ultimate'] else 1)), 'behavior': behavior_id(ab['behavior']), 'params': params,
           'vfx': f'{NS}:{power["id"]}/{ab["id"]}', 'tags': tags}
    if quest:
        q = power['quests'][min(st, len(power['quests']) - 1)]
        out['unlock'] = [{'quest': f'{NS}:{power["id"]}/{q[0]}', 'hint': f"Complete the quest '{power['name']} — {q[1]}'."}]
    return out


def make_power(cid, name, desc, abilities, palette, stage_names, ally, boss, tags, target, target_text, icon='minecraft:ender_eye'):
    power = {'id': cid, 'name': name, 'quests': [(['trial', 'awaken', 'final'][i], n) for i, n in enumerate(stage_names)]}
    abl = [build_ability(power, a, palette) for a in abilities]
    unlock = [{'quest': f'{NS}:{cid}/trial', 'hint': f"Complete the quest '{name} — {stage_names[0]}'."}]
    if boss:
        unlock.append({'boss': f'{NS}:{cid}', 'hint': f'Defeat {name} (/function {NS}:summon/{cid}).'})
    w(f'data/{NS}/animecombat/powers/{cid}.json', {
        'name': name, 'description': desc, 'icon': icon, 'requirements': {'stamina': 15},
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
        'name': f'Geass Record: {name}', 'hint': f'Holds all of {name}. Found in the Code Geass: Records creative tab.', 'icon': 'minecraft:paper',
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


def icon(rig, tex, size=32, yaw=-35):
    """A 3D render of a rig, cropped square: item icons for keys and armour."""
    im = rig_scene(rig, np.array(tex).astype(float)).render(160, view=rot_x(-12) @ rot_y(yaw), margin=0.04)
    bb = im.getbbox()
    if bb:
        im = im.crop(bb)
    side = max(im.size)
    sq = Image.new('RGBA', (side, side), (0, 0, 0, 0))
    sq.alpha_composite(im, ((side - im.size[0]) // 2, (side - im.size[1]) // 2))
    return sq.resize((size, size), Image.LANCZOS)


# ==================================================================================== frames (mechs)
FRAMES = K.FRAMES
FRAME_BY_NAME = {f['name']: f for f in FRAMES}
FRAME_IDS = {f['id'] for f in FRAMES}
mechs, lines, mech_powers = [], [], {}
RIGS = {}
GEN_STAT = {'knightmare': 'minecraft:entity.iron_golem.step'}
SOUND = {'knightmare': 'knightmare', 'tank': 'tank', 'jeep': 'car', 'truck': 'car', 'boat': 'boat', 'submarine': 'boat', 'train': 'train',
         'g1base': 'tank', 'ship': 'ship', 'vtol': 'rotor', 'jet': 'jet', 'blimp': 'ship', 'rocket': 'jet'}
FACTION_WORD = {'britannia': 'Britannian', 'black_knights': 'Black Knights', 'jlf': 'Japan Liberation Front', 'chinese': 'Chinese Federation',
                'europia': 'Europia United', 'zilkhstan': 'Zilkhstan', 'neo_britannia': 'Neo-Britannian', 'other': 'Independent'}
PALETTE = {'britannia': ('#9A8AC8', '#E8E8F0'), 'black_knights': ('#7A6AA8', '#D8B040'), 'jlf': ('#8A8A70', '#C0A040'),
           'chinese': ('#C04030', '#E8C040'), 'europia': ('#4A70C0', '#C0C8D0'), 'zilkhstan': ('#C04060', '#D8B040'),
           'neo_britannia': ('#E8E8EC', '#7A2A3A'), 'other': ('#A0A0A8', '#E0E0E0')}

print('building', len(FRAMES), 'frames ...', flush=True)
for fr in FRAMES:
    fid = fr['id']
    r, meta = K.build(fr)
    r.id = fid
    data, tex = r.export()
    RIGS[fid] = (data, tex, meta)
    w(f'assets/{NS}/rigs/{fid}.json', data)
    img(f'assets/{NS}/textures/entity/{fid}.png', tex)
    # its weapons: one hidden power per frame, used by the mech, by its AI unit and by the line quests
    pal = PALETTE[fr['faction']]
    pw = {'id': f'kmf_{fid}', 'name': fr['name'], 'quests': []}
    abl = []
    seen = set()
    for wpn in fr['weapons'][:4]:
        if wpn['id'] in seen:
            continue
        seen.add(wpn['id'])
        abl.append(build_ability(pw, dict(wpn, stage=0), pal, quest=False))
    mech_powers[fid] = abl
    w(f'data/{NS}/animecombat/powers/kmf_{fid}.json', {
        'name': f'{fr["name"]} Armaments', 'description': f'The weapons mounted on the {fr["name"]}. Fired from its cockpit (Use Ability keys 1-4).',
        'icon': 'minecraft:iron_block', 'requirements': {}, 'tags': ['codegeass/mech_weapons', 'animecombat:hidden'], 'abilities': abl, 'modes': []})
    kind = fr['kind'] if fr['builder'] != 'kmf' else 'knightmare'
    if fr['builder'] in ('gunru', 'panzer', 'alexander', 'mark_nemo', 'kgf'):
        kind = 'knightmare'
    h = meta['height']
    walker = kind == 'knightmare'
    gen = fr['gen'] or 5
    m = {'id': fid, 'name': clean(fr['name']), 'kind': kind, 'width': meta['width'], 'height': h, 'scale': meta['scale'],
         'health': float(fr['health']), 'armor': float(fr['armor']), 'toughness': 2.0 + gen * 0.5 if walker else 6.0, 'speed': fr['speed'],
         'boost': 1.8 if walker else 1.5, 'jump': 0.75 if walker else 0.0, 'flight': bool(fr['flight'] or meta.get('flying')),
         'fly_speed': fr.get('fly_speed', 0.45 if walker else 0.35), 'step': 1.6 if walker else 1.1,
         'energy': float(600 + gen * 80) if walker else 1600.0, 'drain': 0.22 if walker else 0.12,
         'melee': round(6 + gen * 1.6, 1) if walker else 6.0, 'melee_reach': round(meta['width'] + 1.6, 1), 'camera': round(max(4.0, h * 1.7 + 2), 1),
         'seat': [0.0, round(h * (0.55 if walker else 0.35), 2), round(-0.1 if walker else 0.2, 2)], 'passengers': fr['passengers'],
         'hide_pilot': walker or kind in ('tank', 'submarine', 'ship', 'g1base', 'train', 'jet', 'rocket', 'blimp', 'vtol'),
         'weapons': [{'ability': f'{NS}:kmf_{fid}/{a["id"]}', 'name': a['name']} for a in abl], 'sound': SOUND.get(kind, 'knightmare')}
    mechs.append(m)
    LANG[f'entity.{NS}.{fid}'] = clean(fr['name'])
print('frames done', flush=True)

# ---- activation-key lines: the nine upgrade chains, then one line for every other frame
LANG[f'{NS}.mech_line.energy'] = 'Energy Filler'
line_of = {}
for lid, lname, titles, rarity in K.LINES:
    stages = [FRAME_BY_NAME[t] for t in titles if t in FRAME_BY_NAME]
    if not stages:
        continue
    line_of.update({f['id']: (lid, i) for i, f in enumerate(stages)})
    lines.append(dict(id=lid, name=lname, rarity=rarity, frames=stages))
used_line_ids = {l['id'] for l in lines}
for fr in FRAMES:
    if fr['id'] in line_of:
        continue
    lid = fr['id'] if fr['id'] not in used_line_ids else fr['id'] + '_frame'
    used_line_ids.add(lid)
    line_of[fr['id']] = (lid, 0)
    lines.append(dict(id=lid, name=clean(fr['name']), rarity='epic' if fr['ace'] else ('rare' if fr['gen'] else 'uncommon'), frames=[fr]))
for m in mechs:
    m['line'], m['stage'] = line_of[m['id']]

# line powers: the upgrade chains are earned through quests flown in the frames themselves
line_json = []
for ln in lines:
    lid, frames_ = ln['id'], ln['frames']
    stages = [{'mech': frames_[0]['id']}]
    if len(frames_) > 1:
        pid = f'line_{lid}'
        pal = PALETTE[frames_[0]['faction']]
        power = {'id': pid, 'name': ln['name'], 'quests': [(['trial', 'awaken', 'final', 'apex'][i], f['name']) for i, f in enumerate(frames_)]}
        abl = []
        for i, f in enumerate(frames_[1:], 1):
            aid = W.slug(f['name'].replace('ō', 'o'))[:40]
            ab = A(aid, f'Devicer: {f["name"]}', 'self', min(i, 2), None, self_effects='speed:20:1,resistance:20:0', heal=10)
            built = build_ability(power, ab, pal, quest=False)
            built['unlock'] = [{'quest': f'{NS}:{pid}/{power["quests"][i][0]}', 'hint': f"Complete the quest '{ln['name']} — {f['name']}'."}]
            abl.append(built)
            stages.append({'mech': f['id'], 'ability': f'{NS}:{pid}/{aid}'})
        w(f'data/{NS}/animecombat/powers/{pid}.json', {
            'name': ln['name'], 'description': 'Knightmare upgrade path: ' + ' > '.join(f['name'] for f in frames_) +
            '. Each quest upgrades the frame your activation key deploys.', 'icon': 'minecraft:iron_block', 'requirements': {'stamina': 10},
            'tags': ['codegeass/knightmare_line', f'tier/{min(5, len(frames_) + 1)}'],
            'unlock': [{'quest': f'{NS}:{pid}/trial', 'hint': f"Complete the quest '{ln['name']} — {frames_[0]['name']}'."}],
            'abilities': abl, 'modes': []})
        steps = []
        for i, f in enumerate(frames_):
            key = power['quests'][i][0]
            weap = mech_powers[f['id']][:2]
            objectives = [{'id': f'w{k}', 'type': 'use_ability', 'target': f'{NS}:kmf_{f["id"]}/{a["id"]}', 'count': 10 + 6 * i,
                           'description': f'Fire the {f["name"]}\'s {a["name"]} {10 + 6 * i} times'} for k, a in enumerate(weap)]
            objectives.append({'id': 'hunt', 'type': 'kill_entity', 'target': f'#{NS}:knightmares', 'count': 4 + 4 * i,
                               'description': f'Destroy {4 + 4 * i} enemy Knightmare Frames'})
            quest = {'name': f'{ln["name"]} — {f["name"]}',
                     'description': f'Pilot the {f["name"]} in battle.' + (f' Unlocks the {frames_[i + 1]["name"]}.' if i + 1 < len(frames_) else ''),
                     'requirements': {'stamina': 10 + 10 * i}, 'objectives': objectives,
                     'rewards': [{'type': 'stat_points', 'amount': 4 + 3 * i}]}
            if i:
                quest['prerequisites'] = [f'{NS}:{pid}/{power["quests"][i - 1][0]}']
            w(f'data/{NS}/animecombat/quests/{pid}/{key}.json', quest)
            steps.append(f'{NS}:{pid}/{key}')
        # the trial quest has to be startable before you own the frame: fly it with the key first, the
        # upgrade quests each need the previous frame, so drop the last quest (nothing to unlock after it)
        w(f'data/{NS}/animecombat/questlines/{pid}.json', {'name': f'{ln["name"]}: Upgrade Path',
                                                          'description': ' > '.join(f['name'] for f in frames_), 'steps': steps,
                                                          'rewards': [{'type': 'stat_points', 'amount': 10}]})
        w(f'data/{NS}/animecombat/catalysts/{pid}_manual.json', {
            'name': f'Knightmare Manual: {ln["name"]}', 'hint': 'Unlocks every stage of this upgrade path at once.', 'icon': 'minecraft:book',
            'requirements': {'stamina': 10}, 'unlocks': {'powers': [f'{NS}:{pid}'], 'abilities': [f'{NS}:{pid}/{a["id"]}' for a in abl],
                                                         'modes': []}})
    line_json.append({'id': ln['id'], 'name': ln['name'], 'rarity': ln['rarity'], 'stages': stages})
    LANG[f'{NS}.mech_line.{ln["id"]}'] = ln['name']
    LANG[f'item.{NS}.{ln["id"]}_key'] = f'Activation Key: {ln["name"]}'
    # key icons: the frame each stage deploys, rendered in 3D
    cases = []
    for st in stages:
        data, tex, meta = RIGS[st['mech']]
        img(f'assets/{NS}/textures/item/mech/{st["mech"]}.png', icon(data, tex))
        w(f'assets/{NS}/models/item/mech/{st["mech"]}.json', {'parent': 'minecraft:item/generated',
                                                              'textures': {'layer0': f'{NS}:item/mech/{st["mech"]}', 'layer1': f'{NS}:item/key_badge'}})
        cases.append({'when': st['mech'], 'model': {'type': 'minecraft:model', 'model': f'{NS}:item/mech/{st["mech"]}'}})
    w(f'assets/{NS}/items/{ln["id"]}_key.json', {'model': {'type': 'minecraft:select', 'property': 'minecraft:custom_model_data', 'index': 0,
                                                           'cases': cases, 'fallback': cases[0]['model']}})

# key badge overlay (a small key in the corner), energy filler and sakuradite icons
badge = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
bp = badge.load()
for x in range(20, 31):
    bp[x, 27] = (216, 176, 64, 255)
for x, y in ((28, 28), (28, 29), (25, 28), (21, 25), (22, 25), (21, 26), (22, 26), (20, 26), (23, 26), (21, 24), (22, 24), (21, 27), (22, 27)):
    bp[x, y] = (216, 176, 64, 255)
img(f'assets/{NS}/textures/item/key_badge.png', badge)


def gem(c1, c2, shape):
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    px = im.load()
    from skins import H
    a, b = H(c1), H(c2)
    for y in range(16):
        for x in range(16):
            if shape == 'crystal' and abs(x - 8) + abs(y - 8) * 0.6 <= 6:
                px[x, y] = b if (x + y) % 5 == 0 or x < 7 and y < 7 else a
            if shape == 'cell' and 4 <= x <= 11 and 2 <= y <= 14:
                px[x, y] = (60, 60, 68, 255) if x in (4, 11) or y in (2, 14) else (b if 5 <= y <= 12 and 6 <= x <= 9 else a)
    return im


img(f'assets/{NS}/textures/item/sakuradite.png', gem('#E04A8A', '#FFC8E0', 'crystal'))
img(f'assets/{NS}/textures/item/energy_filler.png', gem('#8A8A96', '#40E8FF', 'cell'))
for it in ('sakuradite', 'energy_filler'):
    w(f'assets/{NS}/models/item/{it}.json', {'parent': 'minecraft:item/generated', 'textures': {'layer0': f'{NS}:item/{it}'}})
    w(f'assets/{NS}/items/{it}.json', {'model': {'type': 'minecraft:model', 'model': f'{NS}:item/{it}'}})
LANG[f'item.{NS}.sakuradite'] = 'Sakuradite'
LANG[f'item.{NS}.energy_filler'] = 'Energy Filler'


def recipe(rid, pattern, key, result, count=1):
    w(f'data/{NS}/recipe/{rid}.json', {'type': 'minecraft:crafting_shaped', 'category': 'misc', 'pattern': pattern, 'key': key,
                                        'result': {'id': result, 'count': count}})


recipe('sakuradite', [' A ', 'RBR', ' A '], {'A': 'minecraft:amethyst_shard', 'R': 'minecraft:redstone', 'B': 'minecraft:blaze_powder'},
       f'{NS}:sakuradite', 2)
recipe('energy_filler', ['ISI', 'IRI', 'III'], {'I': 'minecraft:iron_ingot', 'S': f'{NS}:sakuradite', 'R': 'minecraft:redstone_block'},
       f'{NS}:energy_filler', 2)
for ln in line_json:
    rar = ln['rarity']
    core_item = {'epic': 'minecraft:netherite_ingot', 'rare': 'minecraft:diamond', 'uncommon': 'minecraft:gold_ingot'}.get(rar, 'minecraft:iron_ingot')
    recipe(f'key/{ln["id"]}', ['SCS', 'IKI', 'SIS'], {'S': f'{NS}:sakuradite', 'C': core_item, 'I': 'minecraft:iron_block',
                                                      'K': 'minecraft:tripwire_hook'}, f'{NS}:{ln["id"]}_key')

# ==================================================================================== characters
print('characters ...', flush=True)
characters, seen_ids = [], set()
tag_ids = {k: [] for k in ('britannia', 'black_knights', 'knights_of_the_round', 'royals', 'geass_users', 'geass_order', 'europia',
                           'chinese_federation', 'civilians', 'knightmares', 'enemies', 'heroes')}
TAG_OF = {'codegeass/britannia': 'britannia', 'codegeass/black_knights': 'black_knights', 'codegeass/knight_of_the_round': 'knights_of_the_round',
          'codegeass/royal': 'royals', 'codegeass/geass': 'geass_users', 'codegeass/geass_order': 'geass_order', 'codegeass/europia': 'europia',
          'codegeass/chinese_federation': 'chinese_federation', 'codegeass/civilian': 'civilians', 'codegeass/ashford': 'civilians'}
RESERVED = FRAME_IDS | OTHER_IDS | {l['id'] + '_key' for l in line_json}


def cg_id(cid):
    while cid in RESERVED or cid in seen_ids:
        cid += '_cg'
    return cid


HAND_TITLES = {c['wiki'] for c in ROSTER}
WIKI = wikigen.build(HAND_TITLES, {c['id'] for c in ROSTER} | RESERVED, [f['name'] for f in FRAMES])
ALL = ROSTER + WIKI
WEAPON = {x['id']: x for x in WEAPONS}
pilots, immortals, units_needed = [], [], {}

for c in ALL:
    c['name'] = clean(c['name'])
    c['id'] = cg_id(c['id'])
    seen_ids.add(c['id'])
for c in ALL:
    cid = c['id']
    stage_names = list(c['stages'])
    max_stage = max(a['stage'] for a in c['abilities'])
    stage_names = stage_names[:max_stage + 1] if len(stage_names) > max_stage else stage_names + ['Mastery'] * (max_stage + 1 - len(stage_names))
    ally = c['faction'] == 'ally'
    make_power(cid, c['name'], c['desc'] or c['title'], c['abilities'], c['palette'], stage_names, ally, c['boss'], list(c['tags']),
               f'#{NS}:enemies' if ally else f'#{NS}:heroes', 'Britannian and Order forces' if ally else 'Black Knights and their allies')
    wid = c['weapon']
    base = {'id': cid, 'name': c['name'], 'faction': c['faction'], 'model': 'humanoid', 'grade': c['grade'], 'width': 0.6, 'height': 1.8,
            'scale': 1.0, 'health': float(c['health']), 'attack': float(c['attack']), 'armor': float(c['armor']), 'speed': c['speed'], 'follow': 40,
            'power': f'{NS}:{cid}', 'primary': c['palette'][0], 'secondary': c['palette'][1], 'ability_scale': 0.55}
    img(f'assets/{NS}/textures/entity/{cid}.png', paint(c['skin'], seed=W.seed(cid) & 0xffff))
    if c.get('slim'):
        base['slim'] = True
    if c['boss']:
        base['boss'] = True
    drops = [{'item': f'{NS}:sakuradite', 'chance': 0.15}]
    if wid and c['held'] and wid in WEAPON:
        base['held'] = f'{NS}:{wid}'
        drops.append({'item': f'{NS}:{wid}', 'chance': 0.25 if c['boss'] else 0.08})
    base['drops'] = drops
    if c['spawn']:
        base['spawn'] = c['spawn']
    if cid in GUARDIANS:
        base['structure'] = f'{NS}:{GUARDIANS[cid]}'
    characters.append(base)
    for t in c['tags']:
        if t in TAG_OF:
            tag_ids[TAG_OF[t]].append(f'{NS}:{cid}')
    (tag_ids['heroes'] if ally else tag_ids['enemies']).append(f'{NS}:{cid}')
    LANG[f'entity.{NS}.{cid}'] = c['name']
    LANG[f'item.{NS}.{cid}_spawn_egg'] = f'{c["name"]} Spawn Egg'
    img(f'assets/{NS}/textures/item/egg/{cid}_spawn_egg.png', egg(c['palette'][0], c['palette'][1]))
    summon_fn(cid, c['name'], c['faction'], c['boss'], 'joins you, ready to spar' if ally else 'appears')
    if c['pilot'] and c['pilot'][0] in FRAME_BY_NAME:
        fr = FRAME_BY_NAME[c['pilot'][0]]
        side = 'ally' if ally else 'unit'
        units_needed[(fr['id'], side)] = True
        pilots.append({'character': cid, 'unit': f'{fr["id"]}_{side}', 'at': c['pilot'][1], **({'shout': c['pilot'][2]} if c['pilot'][2] else {})})
    if c['immortal']:
        immortals.append(cid)

# ---- AI Knightmare units: the frames that pilots deploy, that patrol (GRUNTS) or that abilities summon
for title, (where, weight) in K.GRUNTS.items():
    if title in FRAME_BY_NAME:
        units_needed[(FRAME_BY_NAME[title]['id'], 'unit')] = True
for c in ALL:
    for a in c['abilities']:
        e = a['params'].get('entity', '')
        m = re.match(rf'{NS}:(.+)_(unit|ally)$', e)
        if m and m.group(1) in FRAME_IDS:
            units_needed[(m.group(1), m.group(2))] = True
GRUNT_SPAWN = {FRAME_BY_NAME[t]['id']: dict(where=wh, weight=wt) for t, (wh, wt) in K.GRUNTS.items() if t in FRAME_BY_NAME}
for (fid, side) in sorted(units_needed):
    fr = next(f for f in FRAMES if f['id'] == fid)
    data, tex, meta = RIGS[fid]
    uid = f'{fid}_{side}'
    ally = side == 'ally'
    pal = PALETTE[fr['faction']]
    name = clean(fr['name']) + (' (Allied)' if ally else '')
    gen = fr['gen'] or 5
    e = {'id': uid, 'name': name, 'faction': 'ally' if ally else 'hostile', 'model': 'rig', 'rig': fid, 'grade': min(9, 2 + gen // 2),
         'width': meta['width'], 'height': meta['height'], 'scale': meta['scale'], 'health': round(fr['health'] * 0.8, 1),
         'attack': round(4 + gen * 1.4, 1), 'armor': float(fr['armor']), 'speed': round(fr['speed'] * 0.9, 3), 'follow': 48,
         'power': f'{NS}:kmf_{fid}', 'primary': pal[0], 'secondary': pal[1], 'ability_scale': 0.6,
         'drops': [{'item': f'{NS}:sakuradite', 'chance': 0.6, 'count': 2}, {'item': f'{NS}:energy_filler', 'chance': 0.15},
                   {'item': f'{NS}:{line_of[fid][0]}_key', 'chance': 0.03}]}
    if fr['flight'] or meta.get('flying'):
        e['flying'] = True
    if not ally and fid in GRUNT_SPAWN:
        e['spawn'] = GRUNT_SPAWN[fid]
    characters.append(e)
    tag_ids['knightmares'].append(f'{NS}:{uid}')
    (tag_ids['heroes'] if ally else tag_ids['enemies']).append(f'{NS}:{uid}')
    if fr['faction'] == 'britannia' and not ally:
        tag_ids['britannia'].append(f'{NS}:{uid}')
    LANG[f'entity.{NS}.{uid}'] = name
    LANG[f'item.{NS}.{uid}_spawn_egg'] = f'{name} Spawn Egg'
    img(f'assets/{NS}/textures/item/egg/{uid}_spawn_egg.png', egg(pal[0], '#30303A' if not ally else '#E0E0E0'))
    summon_fn(uid, name, e['faction'], False, 'rolls in')

for c in characters:
    w(f'assets/{NS}/models/item/egg/{c["id"]}_spawn_egg.json', {'parent': 'minecraft:item/generated',
                                                                'textures': {'layer0': f'{NS}:item/egg/{c["id"]}_spawn_egg'}})
    w(f'assets/{NS}/items/{c["id"]}_spawn_egg.json', {'model': {'type': 'minecraft:model', 'model': f'{NS}:item/egg/{c["id"]}_spawn_egg'}})
for k, v in tag_ids.items():
    w(f'data/{NS}/tags/entity_type/{k}.json', {'values': sorted(set(v))})

# ==================================================================================== hand weapons
print('weapons ...', flush=True)
atlas_path = os.path.join(OUT, f'assets/{NS}/textures/item/weapon/atlas.png')
os.makedirs(os.path.dirname(atlas_path), exist_ok=True)
ATLAS = build_atlas(atlas_path)
FILES += 1
EFFECT_TEXT = {
    'gun': 'Right-click: fire', 'slash': 'Right-click: a flying slash', 'chain': 'Right-click: lash out and yank a target',
    'execute': 'Kills weakened foes outright', 'flame': 'Sets targets alight', 'simple': 'A pure, honed edge', 'nullify': 'Jams the powers it touches',
    'festering': 'Its wounds rot and fester', 'cloud': 'Pure force: sends targets flying', 'explode': 'Each hit detonates',
}
for k, v in EFFECT_TEXT.items():
    LANG[f'{NS}.tool.effect.{k}'] = v
LANG[f'{NS}.label.weapon'] = 'Code Geass Weapon'
items = []
names = {c['id']: c['name'] for c in ALL}
for wp in WEAPONS:
    wid = wp['id']
    items.append({'id': wid, 'kind': 'tool', 'damage': wp['damage'], 'speed': wp['speed'], 'reach': wp['reach'], 'durability': 3000,
                  'effect': wp['effect'], 'label': f'{NS}.label.weapon'})
    LANG[f'item.{NS}.{wid}'] = wp['name']
    owner = names.get(wp['owner']) if wp['owner'] else None
    LANG[f'item.{NS}.{wid}.desc'] = wp['desc'] or (f"{owner}'s weapon." if owner else 'Standard issue in the world of Code Geass.')
    w(f'assets/{NS}/models/item/weapon/{wid}.json', wp['fn']().export(ATLAS))
    w(f'assets/{NS}/items/{wid}.json', {'model': {'type': 'minecraft:model', 'model': f'{NS}:item/weapon/{wid}'}})

w(f'animecombat/{NS}.json', {'_comment': 'Generated by tools/codegeass/gen/content.py. Do not edit by hand.', 'gear_tab': 'arsenal',
                             'contracts': 'geass_contracts', 'characters': characters, 'items': items})
w(f'animecombat/{NS}_mechs.json', {'_comment': 'Generated by tools/codegeass/gen/content.py: every Knightmare Frame and vehicle, the activation '
                                               'key lines (stages unlock with the line power\'s abilities), pilots who deploy frames mid-fight '
                                               'and Code bearers.', 'mechs': mechs, 'lines': line_json, 'pilots': pilots, 'immortals': immortals})

# ==================================================================================== armour
print('armour ...', flush=True)
SLOT_ORDER = ['helmet', 'chestplate', 'leggings', 'boots']
SLOT_WORD = {'helmet': 'headpiece', 'chestplate': 'top', 'leggings': 'lower half', 'boots': 'footwear'}
TIERS = {'rare': {'durability': 25, 'toughness': 1.0, 'knockback': 0.0, 'enchant': 15, 'repair': 'iron'},
         'epic': {'durability': 37, 'toughness': 3.0, 'knockback': 0.1, 'enchant': 15, 'repair': 'netherite'},
         'uncommon': {'durability': 18, 'toughness': 0.0, 'knockback': 0.0, 'enchant': 15, 'repair': 'iron'}}
armor_sets = []
for s in cg_armor.SETS:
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
        LANG[f'item.{NS}.{p.id}'] = p.id.replace('_', ' ').title().replace('Cc', 'C.C.')
        LANG[f'item.{NS}.{p.id}.desc'] = f'The {SLOT_WORD[slot]} of {s["name"]}, modelled in 3D.'
        pieces.append({'id': p.id, 'kind': 'armor', 'slot': slot, 'asset': s['id'], 'rarity': rar, 'tier': tier, 'label': f'{NS}.armor_set.{s["id"]}'})
    # 26.4 draws the vanilla equipment layers for an armour asset unless the asset is empty
    w(f'assets/{NS}/equipment/{s["id"]}.json', {'layers': {}})
    bonus_names = [e.split(':')[1].replace('_', ' ').title() + ('' if a == 0 else ' ' + 'I' * (a + 1)) for e, a in s['bonus']]
    LANG[f'{NS}.armor_set.{s["id"]}'] = f'{s["name"]} — Full set: ' + (', '.join(bonus_names[:-1]) + ' and ' + bonus_names[-1]
                                                                       if len(bonus_names) > 1 else bonus_names[0])
    armor_sets.append({'id': s['id'], 'ns': NS, 'name': s['name'], 'bonus': [{'effect': e, 'amplifier': a} for e, a in s['bonus']], 'pieces': pieces})
w(f'animecombat/{NS}_armor_sets.json', {'_comment': 'Code Geass armour sets, merged into animecombat/armor.json by build.sh.', 'sets': armor_sets})

# ==================================================================================== lang
LANG.update({
    f'itemGroup.{NS}.characters': 'Code Geass: Characters & Knightmare Units',
    f'itemGroup.{NS}.arsenal': 'Code Geass: Weapons',
    f'itemGroup.{NS}.technique_scrolls': 'Code Geass: Records',
    f'itemGroup.{NS}.knightmares': 'Code Geass: Knightmare Frames & Vehicles',
    'animecombat.mech.locked': '%s belongs to someone else.',
    'animecombat.mech.boarded': 'Boarded %s',
    'animecombat.mech.no_energy': 'Energy Filler empty!',
    'animecombat.mech.no_weapon': 'No weapon in slot %s',
    'animecombat.mech.ejected': '%s was destroyed. Emergency ejection!',
    'animecombat.mech.upgraded': 'Your activation key for %s now deploys the %s!',
    'animecombat.mech.deployed': '%s deployed',
    'animecombat.mech.recalled': '%s recalled',
    'animecombat.mech.repairing': 'Under repair: %s s',
    'animecombat.mech.occupied': 'Someone else is piloting it.',
    'animecombat.mech.refilled': '%s: energy refilled',
    'animecombat.mech.stats': 'Armour %s HP · Plating %s · Speed %s · %s',
    'animecombat.mech.float': 'Float System (flies)',
    'animecombat.mech.ground': 'Ground unit',
    'animecombat.mech.key_hint': 'Use: deploy / recall · Right-click the frame to board',
    'animecombat.mech.hud_hint': 'Ability keys: weapons · %s: boost · %s: melee · Jump/Sprint: rise/descend',
    'codegeass.geass.code_revive': 'The Code refuses death.',
    'codegeass.geass.no_eye_contact': 'No one meets your gaze.',
    'codegeass.geass.once': '%s has already been touched by your Geass.',
    'codegeass.geass.commanded': '%s obeys: "%s"',
    'codegeass.geass.you_obey': 'A voice in your head commands: "%s"',
    'codegeass.geass.order.obey': 'Fight for me!',
    'codegeass.geass.order.die': 'Die!',
    'codegeass.geass.order.stop': 'Stop!',
    'codegeass.geass.order.sleep': 'Sleep.',
    'codegeass.geass.order.forget': 'Forget everything.',
    'codegeass.geass.heart_strain': 'Your heart strains under the Geass...',
    'codegeass.geass.minds': 'You hear %s minds.',
    'codegeass.geass.future': 'You see what comes next.',
    'codegeass.geass.code': 'The Code awakens.',
    'codegeass.pilot.deploy': '%s boards the %s!',
    'codegeass.pilot.shout': '%s: "%s"',
    'codegeass.pilot.eject': '%s ejects!',
})
w(f'assets/{NS}/lang/en_us.json', dict(sorted(LANG.items())))

humanoids = sum(1 for c in characters if c['model'] == 'humanoid')
print(f'{len(mechs)} mechs in {len(line_json)} key lines, {len(characters)} entities ({humanoids} characters, {len(characters) - humanoids} AI units), '
      f'{len(pilots)} pilots, {len(immortals)} Code bearers, {len(WEAPONS)} weapons, {len(armor_sets)} armour sets '
      f'({sum(len(s["pieces"]) for s in armor_sets)} pieces), {FILES} files')
