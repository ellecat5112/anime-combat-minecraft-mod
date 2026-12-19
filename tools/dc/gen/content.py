"""Generates the whole DC pack into an overlay folder that is copied over src/main/resources (see ../build.sh).

    python3 content.py <out_dir> [--universes "New Earth;Prime Earth"]

Writes:
  animecombat/dc.json             every character of the DC Database (33,800+ across every universe and continuity), their
                                  transformations, the grunts that guard the landmarks, weapons, relics, power rings and
                                  materials (read by JjkContent)
  animecombat/dc_evolution.json   weapon stages and transformations (read by PackEvolution)
  animecombat/dc_armor_sets.json  3D costume sets, merged into animecombat/armor.json by build.sh
  assets/dc                       skins, rigs, item models (weapons, relics, eggs, costumes), lang, VFX
  data/dc                         powers, races and their transformation lines, quests, questlines, Multiverse Archive
                                  cards (catalysts), bosses, recipes, summon functions and entity tags

Size: every character gets a power, a skin, an archive card and a spawn egg (one shared, tinted egg model). Quests and
questlines are written for the signature heroes and villains, bosses and their transformations; summon functions for
bosses, guardians and grunts.
"""
import hashlib
import json
import os
import random
import re
import sys

from PIL import Image

import kit
from kit import NS
from materials import build_atlas
import materials as M
import wikitext as W
import roster
from roster import SIGS, RACES, RACE_WORDS
from powers import A, T, CORPS, lantern_kit, template_kit, NEW_GOD
import wikigen
import weapons as WP
import beasts
import dc_armor
from dc_skins import paint
import core as armor_core

args = [a for a in sys.argv[1:] if not a.startswith('--')]
OUT = args[0] if args else '/tmp/dc_overlay'
UNIVERSES = None
if '--universes' in sys.argv:
    UNIVERSES = set(sys.argv[sys.argv.index('--universes') + 1].split(';'))
RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'src', 'main', 'resources')
LANG = {}
FILES = 0

# JjkContent keys characters by path only: stay clear of every other pack
OTHER_IDS = set()
for f in os.listdir(os.path.join(RES, 'animecombat')):
    if f.endswith('.json') and not f.startswith('dc') and '_' not in f.replace('.json', ''):
        try:
            OTHER_IDS |= {c['id'] for c in json.load(open(os.path.join(RES, 'animecombat', f))).get('characters', [])}
        except (ValueError, AttributeError):
            pass

# bosses that guard a landmark from tools/structures/dc.py (keep the two in step); each is the Prime Earth (else New Earth) version
GUARDIAN_IDS = {'ares': 'ares_dc'}   # Marvel's Ares already has the plain id
GUARDIANS = {'joker': 'arkham_asylum', 'lex_luthor': 'lexcorp_tower', 'ares': 'themyscira', 'black_manta': 'atlantis', 'deathstroke': 'titans_tower',
             'sinestro': 'oa', 'darkseid': 'apokolips_fire_pit', 'reverse_flash': 'star_labs', 'amanda_waller': 'belle_reve'}
CANON_UNIS = ('Prime Earth', 'New Earth', 'Earth-One', 'DC Extended Universe')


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


def skin(path, im):
    """Skins are saved with a 64-colour palette: the same look at a fifth of the size (tens of thousands of them)."""
    img(path, im.convert('RGBA').quantize(colors=64, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE))


def clean(s):
    return ' '.join(str(s).replace('"', "'").split())


def H(c):
    c = c.lstrip('#')
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def argb(c):
    r, g, b = H(c)
    v = (0xFF << 24) | (r << 16) | (g << 8) | b
    return v - (1 << 32)     # a signed int, as the item model's constant tint reads it


# ==================================================================================== item atlas first
atlas_path = os.path.join(OUT, f'assets/{NS}/textures/item/weapon/atlas.png')
os.makedirs(os.path.dirname(atlas_path), exist_ok=True)
ATLAS = build_atlas(atlas_path)
FILES += 1
ATLAS_MATS = set(M.MATERIALS)

# ==================================================================================== characters from the wiki
print('characters ...', flush=True)
WIKI = wikigen.build(OTHER_IDS, UNIVERSES)
print(f'{len(WIKI)} wiki characters', flush=True)

# guardians: the canonical version of each signature takes the plain id the structures expect
SIG_RX = {s['key']: s['alias'] for s in SIGS}
for key, struct in GUARDIANS.items():
    cands = [c for c in WIKI if c['sig'] == key]
    if not cands:
        raise SystemExit(f'no character for guardian {key}')
    cands.sort(key=lambda c: (CANON_UNIS.index(c['universe']) if c['universe'] in CANON_UNIS else 9,
                              0 if c['alias'] and re.search(SIG_RX[key], c['alias'].lower()) else 1, -c['grade']))
    g = cands[0]
    old = g['id']
    g['id'] = GUARDIAN_IDS.get(key, key)
    for fm in g['forms']:
        fm['id'] = g['id'] + fm['id'][len(old):]
    g['boss'] = True
    g['faction'] = 'hostile'
    g['structure'] = f'{NS}:{struct}'
    g['grade'] = max(g['grade'], 8)

# ==================================================================================== grunts (spawn at the landmarks and in the wild)
D = wikigen.graded
GRUNTS = [
    ('arkham_inmate', 'Arkham Inmate', 2, dict(outfit='casual', top='#E8781C', bottom='#E8781C', hair='#3A2A1A', style='short'),
     [A('shiv', 'Shiv', 'strike', 0), A('rush', 'Inmate Rush', 'dash', 0, distance=8)], ('#E8781C', '#1C1C22'), 'dark', 4, 'arkham_inmate_jumpsuit'),
    ('blackgate_inmate', 'Blackgate Inmate', 2, dict(outfit='casual', top='#D8C040', bottom='#D8C040', hair='#1C1C22', style='buzz'),
     [A('pipe_swing', 'Pipe Swing', 'strike', 0), A('tackle', 'Tackle', 'dash', 0, distance=7)], ('#D8C040', '#1C1C22'), 'river', 3, None),
    ('joker_henchman', 'Joker Henchman', 3, dict(outfit='super', suit='#6A2A8A', legs='#2A2A30', cowl='full', cowl_color='#F2F2F4', clown='#2AA84A'),
     [A('tommy_gun', 'Tommy Gun', 'barrage', 0, count=6), A('crowbar', 'Crowbar', 'strike', 0), A('laughing_gas', 'Laughing Gas', 'cone', 0,
                                                                                              effects='nausea:6:0,poison:3:0')],
     ('#6A2A8A', '#2AA84A'), 'swamp', 3, None),
    ('lexcorp_guard', 'LexCorp Guard', 3, dict(outfit='armor', suit='#2A2A30', accent='#2EB84A', glow_eyes='#7DFF8A'),
     [A('laser_rifle', 'LexCorp Laser Rifle', 'beam', 0, range=32), A('stun_baton', 'Stun Baton', 'strike', 0, effects='slowness:3:1')],
     ('#2A2A30', '#2EB84A'), 'plains', 3, 'lexcorp_security'),
    ('amazon_warrior', 'Amazon Warrior', 4, dict(outfit='knight', plate='#C8A040', trim='#B81C28', hair='#1C1C22', style='long'),
     [A('amazon_spear', 'Amazon Spear Thrust', 'strike', 0), A('bracer_block', 'Bracer Block', 'infinity', 0, duration=60, absorption=10),
      A('shield_bash', 'Shield Bash', 'repulse', 0, radius=3, knockback=2)], ('#C8A040', '#B81C28'), 'ocean', 2, 'amazon_battle_armor'),
    ('atlantean_soldier', 'Atlantean Soldier', 4, dict(outfit='knight', plate='#2A8A8A', trim='#E8B830', hair='#3A6A4A', style='short'),
     [A('trident_thrust', 'Trident Thrust', 'strike', 0), A('water_jet', 'Water Jet', 'beam', 0, range=20)], ('#2A8A8A', '#E8B830'), 'ocean', 3,
     'atlantean_war_armor'),
    ('parademon', 'Parademon', 3, dict(outfit='armor', suit='#4A4A3A', accent='#6A5A3A', glow_eyes='#F0A030'),
     [A('parademon_blast', 'Parademon Blast', 'projectile', 0, range=28), A('dive', 'Swarm Dive', 'dash', 0, distance=14)], ('#4A4A3A', '#F0A030'),
     'badlands', 4, 'parademon_armor'),
    ('belle_reve_guard', 'Belle Reve Guard', 3, dict(outfit='armor', suit='#3A3E34', accent='#22241E'),
     [A('rifle_burst', 'Rifle Burst', 'barrage', 0, count=5), A('flashbang', 'Flashbang', 'area_burst', 0, radius=4, effects='blindness:3:0')],
     ('#3A3E34', '#C8C8C0'), 'swamp', 3, 'task_force_x'),
]
GRUNT_IDS = [g[0] for g in GRUNTS]
for gid, gname, grade, gskin, abl, pal, where, weight, armor in GRUNTS:
    WIKI.append(dict(id=gid, name=gname, faction='hostile', grade=grade, health=30 + grade * 16, attack=round(3 + grade * 1.4, 1), armor=2 + grade,
                     speed=0.3, weapon=None, arch=None, skin=gskin, abilities=D(abl, grade), palette=pal, stages=('Recruit',), title=gname,
                     boss=False, spawn=dict(where=where, weight=weight, min=1, max=3), desc=f'A {gname.lower()}: the rank and file of the DC Universe.',
                     forms=[], held=False, tags=('dc/grunt',), slim=False, scale=1.0, wiki=None, universe='Prime Earth',
                     race='parademon' if gid == 'parademon' else ('amazon' if gid == 'amazon_warrior' else ('atlantean' if 'atlantean' in gid else None)),
                     corps=None, sig=None, alias=gname, real=gname, grunt_armor=armor))
ALL = WIKI

# ==================================================================================== VFX & abilities
SOUNDS = {
    'slash': 'minecraft:entity.player.attack.sweep', 'projectile': 'minecraft:entity.firework_rocket.blast', 'beam': 'minecraft:entity.warden.sonic_boom',
    'blink': 'minecraft:entity.enderman.teleport', 'dash': 'minecraft:entity.player.attack.knockback', 'area_burst': 'minecraft:entity.generic.explode',
    'self': 'minecraft:block.beacon.power_select', 'field': 'minecraft:block.respawn_anchor.charge', 'construct': 'minecraft:block.amethyst_block.resonate',
    'cone': 'minecraft:entity.player.attack.sweep', 'barrage': 'minecraft:entity.firework_rocket.blast', 'pull': 'minecraft:entity.evoker.cast_spell',
    'strike': 'minecraft:entity.player.attack.crit', 'infinity': 'minecraft:block.beacon.activate', 'repulse': 'minecraft:entity.generic.explode',
    'eruption': 'minecraft:entity.generic.explode', 'mark': 'minecraft:block.beacon.ambient', 'vortex': 'minecraft:entity.evoker.prepare_summon',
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
    if beh in ('area_burst', 'eruption', 'slam', 'repulse', 'domain', 'field', 'vortex', 'infinity', 'self', 'mark', 'construct'):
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
    key = hashlib.md5(f'{beh}|{c1.upper()}|{c2.upper()}|{ult}'.encode()).hexdigest()[:10]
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
    'codegeass:future_sight': ('spirit', 700, {'duration': 300}),
}
STAGE_REQ = [(20, 15), (45, 40), (75, 70)]
NO_DMG = ('self', 'infinity', 'summon', 'codegeass:future_sight', 'blink')


def behavior_id(b):
    return b if ':' in b else f'animecombat:{b}'


def build_ability(power, ab, palette, quest=True):
    res, cd, params = BASE.get(ab['behavior'], BASE['strike'])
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
    if quest and power.get('quests'):
        q = power['quests'][min(st, len(power['quests']) - 1)]
        out['unlock'] = [{'quest': f'{NS}:{power["id"]}/{q[0]}', 'hint': f"Complete the quest '{power['name']} — {q[1]}'."}]
    return out


def make_power(cid, name, desc, abilities, palette, stage_names, ally, boss, tags, target, target_text, quests):
    """The character's power and its Multiverse Archive card; with `quests`, its three-stage questline too."""
    power = {'id': cid, 'name': name, 'quests': [(['trial', 'awaken', 'final'][i], n) for i, n in enumerate(stage_names)] if quests else []}
    abl = [build_ability(power, a, palette, quests) for a in abilities]
    unlock = []
    if quests:
        unlock.append({'quest': f'{NS}:{cid}/trial', 'hint': f"Complete the quest '{name} — {stage_names[0]}'."})
    if boss:
        unlock.append({'boss': f'{NS}:{cid}', 'hint': f'Defeat {name}.'})
    pw = {'name': name, 'description': clean(desc), 'icon': 'minecraft:nether_star' if boss else 'minecraft:compass', 'requirements': {'stamina': 15},
          'tags': list(tags) + [f'tier/{min(5, 1 + len(stage_names))}'], 'abilities': abl, 'modes': []}
    if unlock:
        pw['unlock'] = unlock
    w(f'data/{NS}/animecombat/powers/{cid}.json', pw)
    if quests:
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
                objectives.append({'id': 'hunt', 'type': 'kill_entity', 'target': target, 'count': 15 * i,
                                   'description': f'Defeat {15 * i} {target_text}'})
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
    w(f'data/{NS}/animecombat/catalysts/{cid}_archive.json', {
        'name': f'Multiverse Archive: {name}', 'hint': f'Holds all of {name}. Found in the DC: Multiverse Archive creative tab.',
        'icon': 'minecraft:paper', 'requirements': {'stamina': 15},
        'unlocks': {'powers': [f'{NS}:{cid}'], 'abilities': [f'{NS}:{cid}/{a["id"]}' for a in abl], 'modes': []}})
    if boss:
        w(f'data/{NS}/animecombat/bosses/{cid}.json', {'name': name, 'description': clean(desc), 'entity': f'{NS}:{cid}', 'min_damage_share': 0.15,
                                                      'rewards': [{'type': 'stat_points', 'amount': 10}]})
    return abl


def summon_fn(cid, name, faction, boss, word):
    tag = 'animecombat_boss' if boss else (f'{NS}_ally' if faction == 'ally' else f'{NS}_summoned')
    w(f'data/{NS}/function/summon/{cid}.mcfunction',
      f'# Summons {name} ({faction}).\nsummon {NS}:{cid} ~ ~ ~ {{Tags:["{tag}","{NS}_summoned"],PersistenceRequired:1b}}\n'
      f'tellraw @s {{text:"{name} {word}.",color:"{"gold" if faction == "ally" else "dark_red"}"}}\n')


def item_model(path):
    w(f'assets/{NS}/models/item/{path}.json', {'parent': 'minecraft:item/generated', 'textures': {'layer0': f'{NS}:item/{path}'}})
    w(f'assets/{NS}/items/{path.split("/")[-1]}.json', {'model': {'type': 'minecraft:model', 'model': f'{NS}:item/{path}'}})


def recipe(rid, pattern, key, result, count=1):
    w(f'data/{NS}/recipe/{rid}.json', {'type': 'minecraft:crafting_shaped', 'category': 'misc', 'pattern': pattern, 'key': key,
                                        'result': {'id': result, 'count': count}})


# ==================================================================================== the shared spawn egg (tinted per character)
egg_base = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
egg_spot = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
pb, ps = egg_base.load(), egg_spot.load()
rnd = random.Random(7)
for y in range(2, 15):
    half = int(5.2 * (1 - ((y - 9.5) / 7.0) ** 2) ** 0.5 + 0.5) if abs(y - 9.5) < 7 else 0
    for x in range(8 - half, 8 + half):
        edge = x in (8 - half, 8 + half - 1) or y in (2, 14)
        v = 165 if edge else (255 if (x + y) % 5 else 235)
        pb[x, y] = (v, v, v, 255)
        if rnd.random() < 0.24 and not edge:
            ps[x, y] = (255, 255, 255, 255)
for y in range(3, 6):                       # a little shield in the corner: the DC egg
    for x in range(10, 14):
        if not (y == 5 and x in (10, 13)):
            ps[x, y] = (255, 255, 255, 255)
img(f'assets/{NS}/textures/item/egg/egg_base.png', egg_base)
img(f'assets/{NS}/textures/item/egg/egg_spots.png', egg_spot)
w(f'assets/{NS}/models/item/egg/egg.json', {'parent': 'minecraft:item/generated',
                                            'textures': {'layer0': f'{NS}:item/egg/egg_base', 'layer1': f'{NS}:item/egg/egg_spots'}})


def egg_item(eid, c1, c2):
    w(f'assets/{NS}/items/{eid}_spawn_egg.json', {'model': {'type': 'minecraft:model', 'model': f'{NS}:item/egg/egg',
                                                            'tints': [{'type': 'minecraft:constant', 'value': argb(c1)},
                                                                      {'type': 'minecraft:constant', 'value': argb(c2)}]}})


# ==================================================================================== weapons
print('weapons ...', flush=True)
EFFECT_TEXT = {
    'gun': 'Right-click: fire', 'slash': 'Right-click: a flying slash', 'chain': 'Right-click: lash out and yank a target',
    'execute': 'Kills weakened foes outright', 'flame': 'Sets targets alight', 'simple': 'A pure, honed edge',
    'festering': 'Its wounds rot and fester', 'cloud': 'Pure force: sends targets flying', 'explode': 'Each hit detonates',
    'lightning': 'Right-click: call down a bolt', 'freeze': 'Freezes what it strikes', 'nullify': 'Kryptonite: weakens Kryptonians',
}
for k, v in EFFECT_TEXT.items():
    LANG[f'{NS}.tool.effect.{k}'] = v
LANG[f'{NS}.label.weapon'] = 'DC Weapon'
LANG[f'{NS}.label.artifact'] = 'DC Artifact'
LANG[f'{NS}.evolve.player'] = '%s has evolved: %s!'
LANG[f'{NS}.evolve.mob'] = '%s: "%s"'
WEAPONS = list(WP.WEAPONS)
WEAPON_IDS = {x['id'] for x in WEAPONS}
ARCH_STATS = {'sword': (8, -2.4, 0.0, 'simple'), 'dagger': (6, -1.8, 0.0, 'simple'), 'gun': (5, -2.6, 0.0, 'gun'), 'rifle': (6, -2.8, 0.0, 'gun'),
              'laser': (6, -2.6, 0.0, 'gun'), 'spear': (8, -2.8, 1.0, 'simple'), 'axe': (10, -3.0, 0.0, 'simple'), 'club': (10, -3.2, 0.0, 'cloud'),
              'whip': (6, -2.2, 1.5, 'chain'), 'staff': (7, -2.4, 0.5, 'simple'), 'claw': (7, -1.8, 0.0, 'festering'), 'bow': (5, -2.6, 0.0, 'gun'),
              'shield': (6, -3.0, 0.0, 'cloud'), 'scythe': (9, -2.8, 1.0, 'execute'), 'batarang': (5, -1.6, 0.0, 'gun'),
              'boomerang': (5, -1.8, 0.0, 'gun'), 'ring': (4, -2.0, 0.0, 'lightning'), 'relic': (5, -2.4, 0.0, 'lightning')}
ARCH_WORDS = [(r'\bsword|blade|katana|saber|sabre|scimitar|cutlass|rapier', 'sword'), (r'\bdagger|knife|dirk|athame', 'dagger'),
              (r'\bscythe', 'scythe'), (r'\baxe\b|hatchet', 'axe'), (r'\bspear|lance|trident|javelin|halberd|glaive', 'spear'),
              (r'\bhammer|mace|club|maul|cudgel|bat\b', 'club'), (r'\bwhip|lash|chain', 'whip'), (r'\bstaff|rod|sceptre|scepter|wand|cane', 'staff'),
              (r'\bbow\b|crossbow|arrow', 'bow'), (r'\bshield\b', 'shield'), (r'\bboomerang', 'boomerang'), (r'\bbatarang', 'batarang'),
              (r'\bclaws?\b|gauntlet', 'claw'), (r'\brifle|cannon|blaster|ray gun|ray-gun|laser', 'laser'),
              (r'\bgun|pistol|revolver|handgun|shotgun', 'gun')]


def arch_of(text):
    t = (text or '').lower()
    for rx, a in ARCH_WORDS:
        if re.search(rx, t):
            return a
    return None


def add_weapon(wid, name, owner, arch, s, desc, wiki=None, label='weapon'):
    base = wid
    k = 2
    while wid in WEAPON_IDS:
        wid = f'{base}_{k}'
        k += 1
    WEAPON_IDS.add(wid)
    dmg, spd, reach, eff = ARCH_STATS.get(arch, ARCH_STATS['sword'])
    WEAPONS.append(WP.W(wid, name, owner, eff, WP.S(arch, name, lambda wid=wid, a=arch, s=s: WP.build_weapon(wid, a, s), dmg + (s % 3), spd, reach,
                                                     rarity='rare'), wiki=wiki or name, desc=desc, label=label))
    return wid


# shared street weapons: what a vigilante, a soldier or a thug carries (four makes of each kind)
STREET = {}
for arch in ('sword', 'dagger', 'gun', 'laser', 'spear', 'axe', 'club', 'whip', 'staff', 'claw', 'bow', 'shield', 'scythe'):
    STREET[arch] = []
    for i, make in enumerate(('Gotham', 'Metropolis', 'Bludhaven', 'Star City')):
        nm = f'{make} {arch.title() if arch != "laser" else "Blaster"}'
        STREET[arch].append(add_weapon(W.slug(nm), nm, None, arch, W.seed(nm), f'A {arch if arch != "laser" else "blaster"} of the kind sold in {make}.'))

# every Item page of the DC Database: weapons become weapons, everything else a relic
pages, _ = W.pages()
RESERVED_ITEMS = {f'{k}_lantern_ring' for k in CORPS} | {'mother_box', 'kryptonite', 'red_kryptonite', 'gold_kryptonite', 'blue_kryptonite',
                                                       'nth_metal', 'promethium'} | {p.id for s in dc_armor.SETS for p in s['pieces'].values()}
WEAPON_IDS |= RESERVED_ITEMS
ITEM_PAGES = sorted(t for t, v in pages.items() if (v['f'].get('_template') or '').startswith('Item'))
RELICS = []
for t in ITEM_PAGES:
    f = pages[t]['f']
    name = clean(re.sub(r'\s*\(.*?\)\s*$', '', t))
    if t in WP.BY_WIKI or W.slug(name) in RESERVED_ITEMS or re.search(r'kryptonite|power ring|mother box', name.lower()):
        continue
    ov = W.strip(f.get('Overview') or '')
    desc = (re.split(r'(?<=\.)\s', ov)[0] if ov else f'{name}, an artifact of the DC Multiverse.')[:220]
    owner = W.strip(f.get('CurrentOwner') or '').split(';')[0].strip()[:40]
    arch = arch_of(name) or arch_of(ov[:160])
    if arch:
        wid = add_weapon(W.slug(name)[:40] or W.slug(t)[:40] or f'artifact_{W.seed(t) % 100000}', name, None, arch, W.seed(t), desc + (f' Wielded by {owner}.' if owner else ''), t)
        WP.BY_WIKI[t] = wid
    else:
        rid = W.slug(name)[:40] or W.slug(t)[:40] or f'relic_{W.seed(t) % 100000}'
        while rid in WEAPON_IDS:
            rid += '_relic'
        WEAPON_IDS.add(rid)
        RELICS.append(dict(id=rid, name=name, desc=desc + (f' Held by {owner}.' if owner else ''), seed=W.seed(t), wiki=t))

items, evolution = [], {}
names = {c['id']: c['name'] for c in ALL}
for wp in WEAPONS:
    wid, stages = wp['id'], wp['stages']
    first = stages[0]
    items.append({'id': wid, 'kind': 'tool', 'damage': first['damage'], 'speed': first['speed'], 'reach': first['reach'], 'durability': 4000,
                  'effect': wp['effect'], 'label': f'{NS}.label.{wp.get("label", "weapon")}'})
    LANG[f'item.{NS}.{wid}'] = clean(first['name'])
    chain = ' > '.join(s['name'] for s in stages)
    LANG[f'item.{NS}.{wid}.desc'] = clean(wp['desc'] or 'A weapon of the DC Multiverse.') + (f' It evolves as its wielder grows: {chain}.'
                                                                                         if len(stages) > 1 else '')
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
WEAPON = {x['id']: x for x in WEAPONS}


def relic_icon(seed, c1, c2):
    """A 16x16 artifact: an orb, a tablet, a gem or a device, seeded per item."""
    rnd = random.Random(seed)
    a, b = H(c1), H(c2)
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    px = im.load()
    shape = seed % 4
    for y in range(16):
        for x in range(16):
            dx, dy = x - 7.5, y - 7.5
            if shape == 0:
                on = dx * dx + dy * dy < 30
            elif shape == 1:
                on = 3 <= x <= 12 and 2 <= y <= 13
            elif shape == 2:
                on = abs(dx) * 1.1 + abs(dy) * 0.8 < 6.5
            else:
                on = 2 <= x <= 13 and 4 <= y <= 11
            if on:
                c = b if rnd.random() < 0.18 else a
                shade = 1.15 - 0.03 * (x + y)
                px[x, y] = tuple(max(0, min(255, int(v * shade))) for v in c) + (255,)
    for _ in range(3):
        x, y = rnd.randint(5, 10), rnd.randint(5, 10)
        px[x, y] = (255, 255, 255, 255)
    return im


RELIC_COLOURS = [('#C8A040', '#F8E8A0'), ('#5A3A8A', '#C0A0FF'), ('#2A8A8A', '#A0F0F0'), ('#8A2A2A', '#F0A0A0'), ('#3A3E46', '#A8ACB8'),
                 ('#2E8A3A', '#A0F0B0'), ('#2A4AB0', '#A0C0FF'), ('#E8E4D8', '#C8A040')]
for r in RELICS:
    c1, c2 = RELIC_COLOURS[r['seed'] % len(RELIC_COLOURS)]
    items.append({'id': r['id'], 'kind': 'relic', 'rarity': 'rare', 'stack': 1, 'label': f'{NS}.label.artifact'})
    img(f'assets/{NS}/textures/item/relic/{r["id"]}.png', relic_icon(r['seed'], c1, c2))
    item_model(f'relic/{r["id"]}')
    LANG[f'item.{NS}.{r["id"]}'] = r['name']
    LANG[f'item.{NS}.{r["id"]}.desc'] = clean(r['desc'])

# ==================================================================================== power relics: the Lantern rings and the Mother Box
print('power relics ...', flush=True)
RELIC_POWERS = []
for corps, (rx, col, glow, emotion, label) in CORPS.items():
    kit_, pal = lantern_kit(corps, 7)
    pid = f'{corps}_lantern_ring'
    RELIC_POWERS.append(dict(id=pid, name=f'{label} Power Ring', power_name=f'{label} Ring', abilities=wikigen.graded(kit_, 7), palette=pal,
                             desc=f'A power ring of the {label} Corps, fuelled by {emotion.lower()}. It chooses its bearer.',
                             chosen=f'The {label} ring has chosen you. Your {emotion.lower()} is now your weapon.', col=col, glow=glow))
RELIC_POWERS.append(dict(id='mother_box', name='Mother Box', power_name='Mother Box', abilities=wikigen.graded(NEW_GOD, 7),
                         palette=('#5AC8F0', '#E8E4D8'), desc='A living New Genesis super-computer: Boom Tubes, healing and Astro-Force.',
                         chosen='The Mother Box pings warmly. It will open the Boom Tube for you.', col='#3A4A5A', glow='#5AC8F0'))
for rp in RELIC_POWERS:
    pid = rp['id']
    built = [build_ability({'id': pid, 'name': rp['name']}, a, rp['palette'], quest=False) for a in rp['abilities']]
    w(f'data/{NS}/animecombat/powers/{pid}.json', {'name': rp['power_name'], 'description': rp['desc'], 'icon': 'minecraft:emerald',
                                                   'requirements': {}, 'tags': ['dc/power_relic', 'tier/4'], 'abilities': built, 'modes': []})
    items.append({'id': pid, 'kind': 'power_relic', 'power': f'{NS}:{pid}', 'rarity': 'epic'})
    model = (WP.power_ring(pid, 'lantern_' + pid.split('_')[0]) if 'ring' in pid and ('lantern_' + pid.split('_')[0]) in M.MATERIALS
             else (WP.power_ring(pid, 'lantern_green') if 'ring' in pid else WP.mother_box()))
    w(f'assets/{NS}/models/item/relic/{pid}.json', model.export(ATLAS))
    w(f'assets/{NS}/items/{pid}.json', {'model': {'type': 'minecraft:model', 'model': f'{NS}:item/relic/{pid}'}})
    LANG[f'item.{NS}.{pid}'] = rp['name']
    LANG[f'item.{NS}.{pid}.desc'] = rp['desc']
    LANG[f'item.{NS}.{pid}.chosen'] = rp['chosen']
assert not (set(M.MATERIALS) - ATLAS_MATS), 'relics used materials missing from the atlas'

# Kryptonite (and its rarer colours), and Nth Metal
MATS = [('kryptonite', 'Green Kryptonite', 'A shard of Krypton, irradiated green. Kryptonians near anyone holding it weaken and sicken.', ('#2EB84A', '#A0FFB0')),
        ('red_kryptonite', 'Red Kryptonite', 'Unpredictable: no two pieces affect a Kryptonian the same way.', ('#C81A2A', '#FFA0A0')),
        ('gold_kryptonite', 'Gold Kryptonite', "Strips a Kryptonian's powers.", ('#E8C030', '#FFF0A0')),
        ('blue_kryptonite', 'Blue Kryptonite', 'Weakens Bizarros the way green Kryptonite weakens Kryptonians.', ('#2A6AE8', '#A0C8FF')),
        ('nth_metal', 'Nth Metal', 'The Thanagarian metal that defies gravity and harms magical beings.', ('#8A8E98', '#D8DCE4')),
        ('promethium', 'Promethium', 'A near-indestructible alloy; Deathstroke and Cyborg are built from it.', ('#5A5E68', '#C8CCD4'))]
for mid, mname, mdesc, (c1, c2) in MATS:
    items.append({'id': mid, 'kind': 'relic', 'rarity': 'rare' if 'kryptonite' in mid else 'uncommon', 'stack': 64, 'glint': mid != 'nth_metal'})
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    px = im.load()
    for y in range(16):
        for x in range(16):
            d = abs(x - 8) * 1.4 + abs(y - 8) * 0.8
            if d <= 6.5 and not (y < 3 or y > 13):
                px[x, y] = H(c2) + (255,) if (x * 3 + y) % 7 == 0 or d < 1.5 else H(c1) + (255,)
    img(f'assets/{NS}/textures/item/{mid}.png', im)
    item_model(mid)
    LANG[f'item.{NS}.{mid}'] = mname
    LANG[f'item.{NS}.{mid}.desc'] = mdesc
recipe('nth_metal', ['IGI', 'GEG', 'IGI'], {'I': 'minecraft:iron_ingot', 'G': 'minecraft:gold_ingot', 'E': 'minecraft:echo_shard'}, f'{NS}:nth_metal', 2)
recipe('promethium', ['NIN', 'IDI', 'NIN'], {'N': 'minecraft:netherite_scrap', 'I': 'minecraft:iron_ingot', 'D': 'minecraft:diamond'},
       f'{NS}:promethium', 2)

# ==================================================================================== races (the Races tab) and their transformation lines
print('races ...', flush=True)
LINES = {   # race -> transformation line stages: (id, name, modifiers, scale, effects)
    'kryptonian': [('solar_charged', 'Solar Charged', 'strength:1', 1.0), ('solar_flare', 'Solar Flare', 'strength:3,resistance:2', 1.0)],
    'daxamite': [('yellow_sun', 'Yellow Sun', 'strength:1', 1.0), ('daxam_might', "Daxam's Might", 'strength:2,resistance:1', 1.0)],
    'bizarro': [('me_am_strong', 'Me Am Strong', 'strength:2', 1.1), ('bizarro_supreme', 'Bizarro Supreme', 'strength:3,resistance:1', 1.2)],
    'amazon': [('champion', 'Champion of Themyscira', 'strength:1,resistance:1', 1.0), ('goddess', 'Goddess of Truth', 'strength:3,regeneration:1', 1.0)],
    'martian': [('shapeshifter', 'Shapeshifter', 'invisibility:0,speed:1', 1.0), ('burning', 'Burning Martian', 'strength:3,fire_resistance:0', 1.4)],
    'white_martian': [('hunter', 'White Martian Hunter', 'strength:2,speed:1', 1.2), ('true_form', 'True White Martian Form', 'strength:3', 1.6)],
    'atlantean': [('warrior_of_the_deep', 'Warrior of the Deep', 'dolphins_grace:1', 1.0), ('royal_blood', 'Royal Blood', 'strength:2,conduit_power:0', 1.0)],
    'tamaranean': [('starbolts', 'Starbolts', 'speed:1', 1.0), ('solar_nova', 'Solar Nova', 'strength:2,fire_resistance:0', 1.0)],
    'thanagarian': [('nth_metal', 'Nth Metal Harness', 'slow_falling:0,strength:1', 1.0), ('wingmaster', 'Wingmaster', 'strength:2,speed:2', 1.0)],
    'new_god': [('astro_force', 'Astro-Force', 'strength:2', 1.0), ('fourth_world', 'Fourth World', 'strength:3,resistance:2', 1.2)],
    'demon': [('hellfire', 'Hellfire', 'fire_resistance:0,strength:1', 1.1), ('demon_lord', 'Demon Lord', 'strength:3,resistance:1', 1.6)],
    'olympian': [('divine', 'Divine', 'strength:2,resistance:1', 1.0), ('god_of_olympus', 'God of Olympus', 'strength:3,resistance:2', 1.5)],
    'czarnian': [('bastich', 'Main Man', 'strength:2,regeneration:1', 1.0), ('last_czarnian', 'Last Czarnian', 'strength:3,regeneration:2', 1.1)],
    'gorilla': [('telepath', 'Telepathic Ape', 'strength:1', 1.3), ('gorilla_king', 'Gorilla King', 'strength:3,resistance:1', 2.0)],
    'vampire': [('night_stalker', 'Night Stalker', 'night_vision:0,speed:1', 1.0), ('vampire_lord', 'Vampire Lord', 'strength:2,regeneration:1', 1.1)],
    'metahuman': [('awakened', 'Awakened Metagene', 'strength:1,speed:1', 1.0), ('peak', 'Peak Metahuman', 'strength:2,speed:2,resistance:1', 1.0)],
}
RACE_INFO = {   # curated races: (name, group, colour, icon, modifiers, effects, traits)
    'kryptonian': ('Kryptonian', 'DC: Alien Races', '#3A7AF0', 'minecraft:nether_star', [('hp', 0.25), ('stamina', 6)],
                   ['minecraft:strength:0', 'minecraft:resistance:0'],
                   ['Yellow sun: stronger in daylight.', 'Green Kryptonite near you drains your strength.']),
    'amazon': ('Amazon', 'DC: Mystic and Divine', '#C8A040', 'minecraft:golden_sword', [('stamina', 5), ('defense', 3)], ['minecraft:strength:0'],
               ['Gifted by the gods of Olympus.', 'Raised on Themyscira, trained for war.']),
    'martian': ('Green Martian', 'DC: Alien Races', '#2EB84A', 'minecraft:emerald', [('spirit', 6)], ['minecraft:night_vision:0'],
                ['Shapeshifter and telepath.', 'Fire is your weakness.']),
    'atlantean': ('Atlantean', 'DC: Earth Peoples', '#2E8A8E', 'minecraft:trident', [('stamina', 4)],
                  ['minecraft:water_breathing:0', 'minecraft:dolphins_grace:0'], ['Born to the deep: breathe water and swim like a dolphin.']),
    'tamaranean': ('Tamaranean', 'DC: Alien Races', '#E8A040', 'minecraft:blaze_powder', [('spirit', 5)], ['minecraft:slow_falling:0'],
                   ['You absorb ultraviolet light and fly on emotion.']),
    'thanagarian': ('Thanagarian', 'DC: Alien Races', '#8A6A3A', 'minecraft:feather', [('stamina', 4)], ['minecraft:slow_falling:0'],
                    ['Winged warriors of Thanagar.']),
    'new_god': ('New God', 'DC: Mystic and Divine', '#5AC8F0', 'minecraft:end_crystal', [('hp', 0.2), ('spirit', 6)], ['minecraft:resistance:0'],
                ['Of New Genesis or Apokolips: near-immortal.']),
    'demon': ('Demon', 'DC: Mystic and Divine', '#C81A2A', 'minecraft:blaze_rod', [('spirit', 5)], ['minecraft:fire_resistance:0'],
              ['Born in Hell; holy and Nth Metal weapons burn.']),
    'olympian': ('Olympian', 'DC: Mystic and Divine', '#E8D080', 'minecraft:golden_apple', [('hp', 0.25), ('spirit', 5)], ['minecraft:strength:0'],
                 ['A god of Olympus.']),
}
RACE_PAGES = sorted(t for t, v in pages.items() if (v['f'].get('_template') or '').startswith('Race'))
race_defs, race_ids = [], set()


def race_key_of(text):
    t = text.lower()
    for rx, key in RACE_WORDS:
        if re.search(rx, t):
            return key
    return None


def mode_stage(line, i, sid, sname, eff, scale, races_for):
    stam, spir = STAGE_REQ[min(i + 1, 2)]
    return {'id': sid, 'name': sname, 'requirements': {'mode': 10 + 10 * i, 'stamina': stam - 10}, 'entry_cost': 25 + 15 * i, 'drain': 3 + 2 * i,
            'modifiers': [{'stat': 'stamina', 'add': 6 + 6 * i}, {'stat': 'spirit', 'multiply': round(0.15 + 0.15 * i, 2)}],
            'aura_vfx': vfx_ref('self', '#F0F0F0', '#C8C8D0', i > 0), 'scale': scale,
            'effects': [f'minecraft:{e}' for e in eff.split(',')],
            'unlock': [{'quest': f'{NS}:{line}/{sid}', 'hint': f"Complete the quest '{sname}' ({races_for} only)."}]}


def race_line(key, name, palette):
    line = f'race_{key}_line'
    stages = LINES[key]
    modes = [mode_stage(line, i, sid, sname, eff, scale, name) for i, (sid, sname, eff, scale) in enumerate(stages)]
    w(f'data/{NS}/animecombat/powers/{line}.json', {
        'name': f'{name} Transformations', 'description': f'The {name} transformation line: ' + ' > '.join(s[1] for s in stages) +
        '. Pick the line in the Races tab, then press Transform in combat.', 'icon': 'minecraft:beacon', 'requirements': {},
        'tags': ['dc/race_line', 'animecombat:hidden'], 'abilities': [], 'modes': modes})
    for i, (sid, sname, eff, scale) in enumerate(stages):
        q = {'name': sname, 'description': f'Awaken {sname}, a {name} transformation.',
             'requirements': {'stamina': 15 + 20 * i}, 'objectives': [
                 {'id': 'stat', 'type': 'reach_stat', 'target': 'animecombat:mode', 'count': 10 + 10 * i, 'description': f'Reach {10 + 10 * i} Mode'},
                 {'id': 'hunt', 'type': 'kill_entity', 'target': f'#{NS}:bosses' if i else f'#{NS}:enemies', 'count': 3 if i else 20,
                  'description': 'Defeat 3 DC bosses' if i else 'Defeat 20 DC villains'}],
             'rewards': [{'type': 'stat_points', 'amount': 6 + 4 * i}]}
        if i:
            q['prerequisites'] = [f'{NS}:{line}/{stages[i - 1][0]}']
        w(f'data/{NS}/animecombat/quests/{line}/{sid}.json', q)
    return f'{NS}:{line}'


def write_race(rid, name, group, colour, icon, desc, kit_, palette, modifiers, effects, traits, line_key):
    pid = f'race_{rid}'
    built = [build_ability({'id': pid, 'name': name}, a, palette, quest=False) for a in kit_[:6]]
    if built:
        w(f'data/{NS}/animecombat/powers/{pid}.json', {'name': f'{name} Physiology', 'description': clean(desc), 'icon': icon, 'requirements': {},
                                                       'tags': ['dc/race_power', 'tier/3'], 'abilities': built, 'modes': []})
    lines = [race_line(line_key, name, palette)] if line_key else []
    mods = []
    for stat, v in modifiers:
        mods.append({'stat': f'animecombat:{stat}', 'multiply': v} if isinstance(v, float) else {'stat': f'animecombat:{stat}', 'add': v})
    w(f'data/{NS}/animecombat/races/{rid}.json', {'name': name, 'description': clean(desc), 'group': group, 'color': colour, 'icon': icon,
                                                  'modifiers': mods, 'effects': effects, 'traits': traits,
                                                  'powers': [f'{NS}:{pid}'] if built else [], 'transformations': lines, 'tags': ['dc'], 'hidden': False})
    race_ids.add(rid)


for key, (name, group, colour, icon, mods, eff, traits) in RACE_INFO.items():
    r = RACES[key]
    write_race(key, name, group, colour, icon, f'{name}: ' + traits[0], wikigen.graded(r['kit'], 6), (colour, '#F0F0F0'), mods, eff, traits,
               key if key in LINES else None)
for key, r in RACES.items():
    if key in RACE_INFO:
        continue
    name = {'white_martian': 'White Martian', 'new_god': 'New God', 'czarnian': 'Czarnian', 'metahuman': 'Metahuman'}.get(key, key.replace('_', ' ').title())
    write_race(key, name, 'DC: Alien Races' if key not in ('metahuman', 'zombie', 'vampire', 'robot') else 'DC: Earth Peoples',
               '#8A8E96', 'minecraft:ender_eye', f'{name}: {", ".join(r["stages"])}.', wikigen.graded(r['kit'], r['grade']),
               ('#C8C8D0', '#F0F0F0'), [('stamina', 2 + r['grade'] // 2), ('spirit', r['grade'] // 2)], [], [f'Stages: {" > ".join(r["stages"])}.'],
               key if key in LINES else None)
# every other race page of the wiki
for t in RACE_PAGES:
    f = pages[t]['f']
    nm = clean(re.sub(r'\s*\(.*?\)\s*$', '', t))
    rid = W.slug(nm)[:40]
    if not rid or rid in race_ids or race_key_of(nm) in RACES and W.slug(race_key_of(nm)) in race_ids and race_key_of(nm).replace('_', ' ') in nm.lower():
        continue
    plist = [x for x in W.power_list(f.get('Powers')) if not x[4]]
    kit_ = []
    seen = set()
    for lvl, tpl, pname, pdesc, former in plist:
        k = template_kit(tpl, 5) if tpl else None
        for aid, anm, beh, st, extra in (k or []):
            if aid not in seen:
                seen.add(aid)
                kit_.append(A(aid, anm, beh, st, **extra))
    kit_ = wikigen.graded(kit_[:6], 5)
    planet = W.strip(f.get('HomePlanet') or '')
    ov = W.strip(f.get('Overview') or '')
    group = 'DC: Mystic and Divine' if re.search(r'demon|god|magic|angel|spirit|elf|fae|fairy|undead|ghost', (nm + ' ' + ov[:200]).lower()) else \
        ('DC: Alien Races' if planet and 'earth' not in planet.lower() else 'DC: Earth Peoples')
    rskin = W.strip(f.get('Skin') or '')
    colour = wikigen.colour(rskin.split()[0].lower() if rskin else '', '#8A8E96') if rskin else '#8A8E96'
    traits = []
    if planet:
        traits.append(f'Home: {planet[:60]}.')
    if f.get('Weaknesses'):
        traits.append(f'Weakness: {W.strip(f["Weaknesses"])[:80]}.')
    if plist:
        traits.append('Powers: ' + ', '.join(p[2] for p in plist[:5]) + '.')
    desc = (re.split(r'(?<=\.)\s', ov)[0] if ov else f'The {nm} of the DC Multiverse.')[:220]
    n = len(plist)
    write_race(rid, nm, group, colour, 'minecraft:ender_eye', desc, kit_, (colour, '#F0F0F0'), [('stamina', 1 + min(n, 4)), ('spirit', min(n, 4))],
               [], traits or [desc], None)
print(f'{len(race_ids)} races', flush=True)

# ==================================================================================== characters
print('character entities ...', flush=True)
characters, seen_ids = [], set()
TAGS = ('heroes', 'enemies', 'bosses', 'grunts', 'kryptonians', 'justice_league', 'bat_family', 'superman_family', 'teen_titans', 'rogues',
        'gotham_villains', 'lantern_corps', 'lanterns', 'amazons', 'atlanteans', 'martians', 'new_gods', 'demons', 'signature', 'beast_forms')
tag_ids = {k: [] for k in TAGS}
forms_table, min_stage = {}, {}
QUEST_UNIS = {'New Earth', 'Prime Earth', 'Earth-One', 'Earth-Two', 'DC Extended Universe', 'DCAU'}


def tags_for(c, eid):
    out = {'heroes' if c['faction'] == 'ally' else 'enemies'}
    for t in c['tags']:
        k = t.split('/')[-1]
        if k in tag_ids:
            out.add(k)
        if t.endswith('_lantern'):
            out.add('lanterns')
    r = c.get('race')
    if r in ('kryptonian', 'daxamite', 'bizarro'):
        out.add('kryptonians')
    out.update({'amazon': ['amazons'], 'atlantean': ['atlanteans'], 'martian': ['martians'], 'white_martian': ['martians'], 'new_god': ['new_gods'],
                'demon': ['demons']}.get(r, []))
    if c.get('sig'):
        out.add('signature')
    for t in out:
        tag_ids[t].append(f'{NS}:{eid}')


for c in ALL:
    c['name'] = clean(c['name'])
    while c['id'] in seen_ids or c['id'] in OTHER_IDS:
        c['id'] += '_dc'
    seen_ids.add(c['id'])
ARMOR_FOR = {}
for s in dc_armor.SETS:
    if s.get('who'):
        ARMOR_FOR.setdefault(s['who'], []).append(s)

n_quests = 0
for c in ALL:
    cid = c['id']
    wid = c['weapon']
    if not wid and c.get('arch') in STREET:
        wid = STREET[c['arch']][W.seed(cid) % 4]
    wp = WEAPON.get(wid)
    stage_names = list(c['stages'])
    max_stage = max([a['stage'] for a in c['abilities']] or [0])
    stage_names = stage_names[:max_stage + 1] if len(stage_names) > max_stage else stage_names + ['Mastery'] * (max_stage + 1 - len(stage_names))
    ally = c['faction'] == 'ally'
    quests = bool(c.get('sig') and (c['universe'] in QUEST_UNIS or c['grade'] >= 8)) or bool(c.get('structure'))
    n_quests += quests
    if not c['abilities']:
        c['abilities'] = wikigen.graded([A('punch', 'Punch', 'strike', 0), A('haymaker', 'Haymaker', 'dash', 0, distance=6)], c['grade'])
    make_power(cid, c['name'], c['desc'] or c['title'], c['abilities'], c['palette'], stage_names, ally, c['boss'], list(c['tags']),
               f'#{NS}:enemies' if ally else f'#{NS}:heroes', 'super-villains' if ally else 'heroes', quests)
    if wp and wp.get('owner') == c.get('sig') and quests:
        ev = evolution[f'{NS}:{wid}']['stages']
        for i in range(1, len(ev)):
            st_abs = [a for a in c['abilities'] if min(a['stage'], len(stage_names) - 1) == i]
            if st_abs and 'ability' not in ev[i]:
                ev[i]['ability'] = f'{NS}:{cid}/{st_abs[0]["id"]}'
    sc = c['scale'] or 1.0
    base = {'id': cid, 'name': c['name'], 'faction': c['faction'], 'model': 'humanoid', 'grade': c['grade'],
            'width': round(0.6 * max(1.0, sc * 0.8), 2), 'height': round(1.8 * sc, 2), 'scale': sc, 'health': float(c['health']),
            'attack': float(c['attack']), 'armor': float(c['armor']), 'speed': round(c['speed'], 3), 'follow': 40, 'power': f'{NS}:{cid}',
            'primary': c['palette'][0], 'secondary': c['palette'][1], 'ability_scale': 0.55}
    skin(f'assets/{NS}/textures/entity/{cid}.png', paint(c['skin'], seed=W.seed(cid) & 0xffff))
    if c.get('slim'):
        base['slim'] = True
    if c['boss']:
        base['boss'] = True
        tag_ids['bosses'].append(f'{NS}:{cid}')
    drops = []
    if wid and wid in WEAPON and (c['held'] or not c.get('sig')):
        base['held'] = f'{NS}:{wid}'
        drops.append({'item': f'{NS}:{wid}', 'chance': 0.25 if c['boss'] else 0.06})
    if c.get('corps') and c['corps'] in CORPS:
        drops.append({'item': f'{NS}:{c["corps"]}_lantern_ring', 'chance': 0.1 if c['boss'] else 0.02})
    if c.get('sig') in ARMOR_FOR and c.get('sig') and (c['universe'] in QUEST_UNIS or c['boss']):
        for st in ARMOR_FOR[c['sig']][:2]:
            for p in st['pieces'].values():
                drops.append({'item': f'{NS}:{p.id}', 'chance': 0.08 if c['boss'] else 0.03})
    if cid in GRUNT_IDS:
        tag_ids['grunts'].append(f'{NS}:{cid}')
        if c.get('grunt_armor'):
            for st in dc_armor.SETS:
                if st['id'] == c['grunt_armor']:
                    for p in st['pieces'].values():
                        drops.append({'item': f'{NS}:{p.id}', 'chance': 0.04})
        drops.append({'item': f'{NS}:kryptonite' if cid in ('lexcorp_guard', 'belle_reve_guard') else 'minecraft:iron_nugget', 'chance': 0.15})
    if drops:
        base['drops'] = drops
    if c['spawn']:
        base['spawn'] = c['spawn']
    if c.get('structure'):
        base['structure'] = c['structure']
    characters.append(base)
    tags_for(c, cid)
    LANG[f'entity.{NS}.{cid}'] = c['name']
    LANG[f'item.{NS}.{cid}_spawn_egg'] = f'{c["name"]} Spawn Egg'
    egg_item(cid, c['palette'][0], c['palette'][1])
    if c['boss'] or cid in GRUNT_IDS or c.get('sig'):
        summon_fn(cid, c['name'], c['faction'], c['boss'], 'joins you, ready to spar' if ally else 'appears')
    # ---- transformations: each form is its own entity; the base turns into the next form mid-fight
    prev = cid
    spec = dict(c['skin'] or {})
    for f in c['forms']:
        fid = f['id'][:72]
        while fid in seen_ids or fid in OTHER_IDS:
            fid += '_dc'
        seen_ids.add(fid)
        e = dict(base, id=fid, name=clean(f['name']), health=round(base['health'] * f['mult'], 1), attack=round(base['attack'] * f['mult'], 1),
                 armor=round(base['armor'] * min(1.5, f['mult']), 1), ability_scale=0.7)
        for k in ('spawn', 'structure', 'drops'):
            e.pop(k, None)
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
            tag_ids['beast_forms'].append(f'{NS}:{fid}')
        else:
            spec = dict(spec, **f['skin'])
            fs = f['scale'] or sc
            e.update(scale=fs, height=round(f['height'] or 1.8 * fs, 2), width=round(0.6 * max(1.0, fs * 0.8), 2))
            skin(f'assets/{NS}/textures/entity/{fid}.png', paint(spec, seed=W.seed(fid) & 0xffff))
        characters.append(e)
        forms_table[f'{NS}:{prev}'] = {'into': f'{NS}:{fid}', 'mob_health': f['at'], 'shout': f['shout']}
        if f['stage'] is not None and quests:
            min_stage[f'{NS}:{fid}'] = f['stage']
        tags_for(c, fid)
        LANG[f'entity.{NS}.{fid}'] = clean(f['name'])
        LANG[f'item.{NS}.{fid}_spawn_egg'] = f'{clean(f["name"])} Spawn Egg'
        egg_item(fid, c['palette'][1], c['palette'][0])
        if e.get('boss') or c.get('sig'):
            summon_fn(fid, clean(f['name']), c['faction'], e.get('boss', False), 'transforms before you')
        prev = fid
print(f'{len(characters)} entities, {n_quests} questlines', flush=True)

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
for s in dc_armor.SETS:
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
        LANG[f'item.{NS}.{p.id}.desc'] = f'The {SLOT_WORD[slot]} of {s["name"]}, modelled in 3D.'
        pieces.append({'id': p.id, 'kind': 'armor', 'slot': slot, 'asset': s['id'], 'rarity': rar, 'tier': tier, 'label': f'{NS}.armor_set.{s["id"]}'})
    bonus_names = [e.split(':')[1].replace('_', ' ').title() + ('' if a == 0 else ' ' + 'I' * (a + 1)) for e, a in s['bonus']]
    LANG[f'{NS}.armor_set.{s["id"]}'] = f'{s["name"]} — Full set: ' + (', '.join(bonus_names[:-1]) + ' and ' + bonus_names[-1]
                                                                       if len(bonus_names) > 1 else bonus_names[0])
    armor_sets.append({'id': s['id'], 'ns': NS, 'name': s['name'], 'bonus': [{'effect': e, 'amplifier': a} for e, a in s['bonus']], 'pieces': pieces})
w(f'assets/{NS}/looks/index.json', {'modes': {}, 'armor': {f'{NS}:{p["id"]}': f'armor/{p["id"]}' for s in armor_sets for p in s['pieces']}})

# ==================================================================================== pack files
ids = [i['id'] for i in items] + [f'{c["id"]}_spawn_egg' for c in characters] + [p['id'] for s in armor_sets for p in s['pieces']]
if len(ids) != len(set(ids)):
    seen, dup = set(), set()
    for x in ids:
        (dup if x in seen else seen).add(x)
    raise SystemExit(f'item ids used twice: {sorted(dup)[:20]}')
w(f'animecombat/{NS}.json', {'_comment': 'Generated by tools/dc/gen/content.py from the DC Database. Do not edit by hand.', 'gear_tab': 'arsenal',
                             'contracts': 'dc_contracts', 'characters': characters, 'items': items})
w(f'animecombat/{NS}_evolution.json', {'_comment': 'DC: weapon stages (unlocked by abilities for players, by health for mobs) and '
                                                   'transformations (a mob becomes its next form at mob_health).',
                                       'weapons': evolution, 'forms': forms_table, 'min_stage': min_stage})
w(f'animecombat/{NS}_armor_sets.json', {'_comment': 'DC costumes, merged into animecombat/armor.json by build.sh.', 'sets': armor_sets})

LANG.update({
    f'itemGroup.{NS}.characters': 'DC: Characters (every universe)',
    f'itemGroup.{NS}.arsenal': 'DC: Weapons, Relics, Rings & Costumes',
    f'itemGroup.{NS}.technique_scrolls': 'DC: Multiverse Archive',
    f'{NS}.kryptonite.near': 'Kryptonite! Your strength drains away...',
    f'{NS}.relic.already': 'The %s has already chosen you.',
    f'{NS}.relic.hint': 'Right-click: be chosen by it and gain its power.',
})
w(f'assets/{NS}/lang/en_us.json', dict(sorted(LANG.items())))

humanoids = sum(1 for c in characters if c['model'] == 'humanoid')
print(f'{len(characters)} entities ({humanoids} humanoid, {len(characters) - humanoids} beast forms), {len(forms_table)} transformations, '
      f'{len(race_ids)} races, {len(WEAPONS)} weapons, {len(RELICS)} relics, {len(RELIC_POWERS)} power relics, {len(armor_sets)} costume sets '
      f'({sum(len(s["pieces"]) for s in armor_sets)} pieces), {len(VFX_DONE)} VFX, {FILES} files')
