"""Generates the whole Bleach pack into an overlay folder that unzips over the mod jar.

    python3 content.py <out_dir>
"""
import json
import os
import random
import sys
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from materials import build_atlas  # noqa: E402
from zanpakuto import WEAPONS       # noqa: E402
from rigs import HOLLOWS            # noqa: E402
from roster import C as ROSTER      # noqa: E402
from skins import paint             # noqa: E402
import wikigen                      # noqa: E402

WIKI_CHARS, WIKI_WEAPONS, WIKI_HOLLOWS = wikigen.build({wikigen.norm_name(c['name']) for c in ROSTER},
                                                      {wikigen.norm_name(w_['name']): w_['id'] for w_ in WEAPONS})
ROSTER = ROSTER + WIKI_CHARS
WEAPONS = WEAPONS + WIKI_WEAPONS

NS = 'bleach'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/bleach_overlay'
LANG = {}
FILES = 0


def w(path, obj):
    global FILES
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    if isinstance(obj, (dict, list)):
        with open(full, 'w', encoding='utf-8') as f:
            json.dump(obj, f, indent=2, ensure_ascii=False)
    else:
        with open(full, 'w', encoding='utf-8') as f:
            f.write(obj)
    FILES += 1


def img(path, im):
    global FILES
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    im.save(full)
    FILES += 1


WEAPON = {x['id']: x for x in WEAPONS}

# ==================================================================================== weapons
atlas_path = os.path.join(OUT, f'assets/{NS}/textures/item/zanpakuto/atlas.png')
os.makedirs(os.path.dirname(atlas_path), exist_ok=True)
ATLAS = build_atlas(atlas_path)

EFFECT_TEXT = {
    'slash': 'Right-click: a flying slash of reiatsu',
    'freeze': 'Freezes what it strikes',
    'chain': 'Right-click: lash out and yank a target',
    'execute': 'Kills weakened foes outright',
    'flame': 'Sets targets alight',
    'simple': 'A pure, honed edge',
    'nullify': 'Breaks the techniques it touches',
    'festering': 'Its wounds rot and fester',
    'cloud': 'Pure force: sends targets flying',
    'lightning': 'Right-click: call down a bolt',
    'spark': 'Right-click: snap a spark that ignites the air',
    'explode': 'Each hit detonates',
    'exorcist': 'Bonus damage to Hollows and spirits',
}
for k, v in EFFECT_TEXT.items():
    LANG[f'{NS}.tool.effect.{k}'] = v
LANG[f'{NS}.label.zanpakuto'] = 'Zanpakuto'
LANG[f'{NS}.label.resurreccion'] = 'Arrancar Zanpakuto'
LANG[f'{NS}.label.quincy'] = 'Quincy Weapon'
LANG['bleach.evolve.player'] = '%s has evolved: %s!'
LANG['bleach.evolve.mob'] = '%s: "%s"'

items = []
evolution = {}
for wp in WEAPONS:
    wid = wp['id']
    stages = wp['stages']
    first = stages[0]
    label = 'quincy' if wid in ('kojaku', 'almighty_blade') else ('resurreccion' if any(s['id'] == 'resurreccion' for s in stages) else 'zanpakuto')
    items.append({'id': wid, 'kind': 'tool', 'damage': first['damage'], 'speed': first['speed'],
                  'reach': first['reach'], 'durability': 4000, 'effect': wp['effect'], 'label': label})
    LANG[f'item.{NS}.{wid}'] = first['name']
    owner = next((c for c in ROSTER if c['id'] == wp['owner']), None)
    chain = ' > '.join(s['name'] for s in stages)
    LANG[f'item.{NS}.{wid}.desc'] = (f"{owner['name']}'s weapon. " if owner else '') + \
        (f'It evolves as its wielder grows: {chain}.' if len(stages) > 1 else 'It has no release of its own.')
    cases = []
    for st in stages:
        model = st['fn']().export(ATLAS)
        mpath = f'{NS}:item/zanpakuto/{wid}_{st["id"]}'
        w(f'assets/{NS}/models/item/zanpakuto/{wid}_{st["id"]}.json', model)
        cases.append({'when': st['id'], 'model': {'type': 'minecraft:model', 'model': mpath}})
    w(f'assets/{NS}/items/{wid}.json', {'model': {
        'type': 'minecraft:select', 'property': 'minecraft:custom_model_data', 'index': 0,
        'cases': cases, 'fallback': cases[0]['model']}})
    evolution[f'{NS}:{wid}'] = {'stages': [
        {k: v for k, v in dict(id=st['id'], name=st['name'], damage=st['damage'], speed=st['speed'], reach=st['reach'],
                               mob_health=st['mob_health'], shout=st['shout'], rarity=st['rarity']).items() if v is not None}
        for st in stages]}

# ==================================================================================== VFX
SOUNDS = {
    'slash': 'minecraft:entity.player.attack.sweep', 'projectile': 'minecraft:entity.blaze.shoot',
    'beam': 'minecraft:entity.warden.sonic_boom', 'blink': 'minecraft:entity.enderman.teleport',
    'dash': 'minecraft:entity.player.attack.knockback', 'area_burst': 'minecraft:entity.generic.explode',
    'self': 'minecraft:block.beacon.power_select', 'field': 'minecraft:block.respawn_anchor.charge',
    'construct': 'minecraft:block.glass.break', 'cone': 'minecraft:entity.player.attack.sweep',
    'barrage': 'minecraft:entity.arrow.shoot', 'pull': 'minecraft:entity.evoker.cast_spell',
    'strike': 'minecraft:entity.player.attack.crit', 'infinity': 'minecraft:block.beacon.activate',
    'repulse': 'minecraft:entity.generic.explode', 'eruption': 'minecraft:entity.generic.explode',
    'mark': 'minecraft:entity.illusioner.cast_spell', 'vortex': 'minecraft:entity.evoker.prepare_summon',
    'slam': 'minecraft:entity.iron_golem.attack', 'domain': 'minecraft:entity.wither.spawn',
    'swap': 'minecraft:entity.illusioner.mirror_move', 'summon': 'minecraft:entity.evoker.prepare_summon',
    'freeze_frame': 'minecraft:block.glass.break',
}


def vfx(beh, c1, c2, ult):
    parts = [{'type': 'sound', 'anchor': 'source', 'sound': SOUNDS.get(beh, 'minecraft:entity.player.attack.sweep'),
              'volume': 1.0, 'pitch': 0.8 if ult else 1.1, 'pitch_variance': 0.1}]
    if beh in ('slash', 'cone', 'strike', 'dash'):
        for k, roll in enumerate((-30, 30) if beh != 'strike' else (0,)):
            parts.append({'type': 'slash', 'anchor': 'target' if beh == 'strike' else 'source', 'delay': k,
                          'offset': [0, 1.1, 0], 'radius': 2.4 if ult else 1.6, 'arc': 170, 'roll': roll,
                          'duration': 4, 'segments': 24, 'thickness': 0.08, 'color': c2, 'glow_color': c1, 'edge_color': '#000000'})
    if beh in ('projectile', 'beam', 'barrage'):
        parts.append({'type': 'projectile', 'anchor': 'source', 'offset': [0, 1.4, 0], 'speed': 5.0 if beh != 'beam' else 9.0,
                      'lifetime': 6, 'head_particle': 'minecraft:end_rod', 'trail_particle': 'minecraft:electric_spark',
                      'trail_density': 3 if beh == 'beam' else 2, 'size': 0.6 if ult else 0.35, 'color': c1})
    if beh in ('area_burst', 'eruption', 'slam', 'repulse', 'domain', 'field', 'vortex', 'infinity', 'self'):
        parts.append({'type': 'ring', 'anchor': 'source' if beh in ('self', 'infinity', 'field', 'domain', 'area_burst') else 'target',
                      'offset': [0, 0.2, 0], 'start_radius': 0.5, 'end_radius': 6 if ult else 3.5, 'duration': 10,
                      'segments': 40, 'color': c1})
        parts.append({'type': 'aura', 'anchor': 'source', 'radius': 1.2, 'height': 2.2, 'duration': 30 if ult else 16,
                      'particle': 'minecraft:end_rod', 'density': 6, 'follow': True, 'color': c2})
    parts.append({'type': 'burst', 'anchor': 'target', 'offset': [0, 1, 0], 'particle': 'minecraft:crit',
                  'count': 20 if ult else 8, 'spread': 0.6, 'speed': 0.15, 'color': c2})
    parts.append({'type': 'camera', 'anchor': 'source', 'shake': 0.5 if ult else 0.15, 'shake_ticks': 10 if ult else 4,
                  'fov_punch': 0.06 if ult else 0.02, 'radius': 14})
    if ult:
        parts[-1]['hitstop'] = 3
    return {'parts': parts}


# ==================================================================================== abilities
BASE = {  # behaviour: (resource, cooldown, base params)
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
STAGE_REQ = [(20, 15), (45, 40), (75, 70)]       # (stamina, spirit) needed per stage


def build_ability(power, ab, palette):
    res, cd, params = BASE[ab['behavior']]
    params = dict(params)
    for k, v in ab['params'].items():
        params[k] = v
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
    cooldown = ab['cooldown'] or (cd * (3 if ab['ultimate'] else 1))
    tags = [f'category/{["sealed", "release", "final"][min(st, 2)]}']
    if ab['ultimate']:
        tags.append('animecombat:ultimate')
    q = power['quests'][min(st, len(power['quests']) - 1)]
    vid = f'{NS}:{power["id"]}/{ab["id"]}'
    w(f'assets/{NS}/animecombat_vfx/{power["id"]}/{ab["id"]}.json', vfx(ab['behavior'], palette[0], palette[1], ab['ultimate']))
    return {
        'id': ab['id'], 'name': ab['name'], 'requirements': req, 'costs': costs, 'cooldown': cooldown,
        'behavior': f'animecombat:{ab["behavior"]}', 'params': params, 'vfx': vid, 'tags': tags,
        'unlock': [{'quest': f'{NS}:{power["id"]}/{q[0]}', 'hint': f"Complete the quest '{power['name']} — {q[1]}'."}],
    }


def quest_list(stage_names):
    keys = ['trial', 'release', 'final']
    return [(keys[i], n) for i, n in enumerate(stage_names)]


def make_power(cid, name, desc, abilities, palette, stage_names, ally, boss, tags, target='#bleach:hollows', target_text='Hollows'):
    power = {'id': cid, 'name': name, 'quests': quest_list(stage_names)}
    abl = [build_ability(power, a, palette) for a in abilities]
    unlock = [{'quest': f'{NS}:{cid}/trial', 'hint': f"Complete the quest '{name} — {stage_names[0]}'."}]
    if boss:
        unlock.append({'boss': f'{NS}:{cid}', 'hint': f'Defeat {name} (/function {NS}:summon/{cid}).'})
    w(f'data/{NS}/animecombat/powers/{cid}.json', {
        'name': name, 'description': desc, 'icon': 'minecraft:netherite_sword',
        'requirements': {'stamina': 15}, 'tags': list(tags) + [f'tier/{min(5, 1 + len(stage_names))}'],
        'unlock': unlock, 'abilities': abl, 'modes': []})
    # quests: one per stage
    steps = []
    for i, (key, sname) in enumerate(power['quests']):
        stage_abs = [a for a in abilities if min(a['stage'], len(stage_names) - 1) == i]
        prev_abs = [a for a in abilities if min(a['stage'], len(stage_names) - 1) == i - 1]
        objectives = []
        stam, spir = STAGE_REQ[min(i, 2)]
        if i == 0:
            objectives.append({'id': 'stat', 'type': 'reach_stat', 'target': 'animecombat:stamina', 'count': stam,
                               'description': f'Reach {stam} Stamina'})
            if ally:
                objectives.append({'id': 'spar', 'type': 'trigger', 'target': f'{NS}:spar/{cid}', 'count': 1,
                                   'description': f'Spar with {name} until they yield'})
            else:
                objectives.append({'id': 'hunt', 'type': 'kill_entity', 'target': target, 'count': 10,
                                   'description': f'Defeat 10 {target_text}'})
        else:
            objectives.append({'id': 'stat', 'type': 'reach_stat', 'target': 'animecombat:spirit', 'count': spir,
                               'description': f'Reach {spir} Spirit'})
            for k, a in enumerate(prev_abs[:2]):
                objectives.append({'id': f'a{k}', 'type': 'use_ability', 'target': f'{NS}:{cid}/{a["id"]}',
                                   'count': 8 + 4 * i, 'description': f'Use {a["name"]} {8 + 4 * i} times'})
            objectives.append({'id': 'hunt', 'type': 'kill_entity', 'target': target, 'count': 15 * i,
                               'description': f'Defeat {15 * i} {target_text}'})
        learn = ', '.join(a['name'] for a in stage_abs) or sname
        quest = {'name': f'{name} — {sname}',
                 'description': (f'Prove you can wield the power of {name}.' if i == 0 else
                                 f'Draw out {sname}. Unlocks: {learn}.'),
                 'requirements': {'stamina': max(5, stam - 5)},
                 'objectives': objectives,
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
        'name': f'Soul Scroll: {name}', 'hint': f'Holds all of {name}. Found in the Soul Scrolls creative tab.',
        'icon': 'minecraft:paper', 'requirements': {'stamina': 15},
        'unlocks': {'powers': [f'{NS}:{cid}'], 'abilities': [f'{NS}:{cid}/{a["id"]}' for a in abl], 'modes': []}})
    if boss:
        w(f'data/{NS}/animecombat/bosses/{cid}.json', {'name': name, 'description': desc, 'entity': f'{NS}:{cid}',
                                                      'min_damage_share': 0.15,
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
            c = p
            if rnd.random() < 0.22:
                c = s
            edge = x in (8 - half, 8 + half - 1) or y in (2, 14)
            px[x, y] = tuple(int(v * (0.65 if edge else 1)) for v in c[:3]) + (255,)
    return im


seen_ids = set()
characters = []
hollow_ids = []
arrancar_ids = []
enemy_ids = []

# ==================================================================================== hollows
HOLLOW_POWERS = {
    'hollow': [dict(id='devour', name='Devour', behavior='strike', stage=0, damage=14, ultimate=False, resource=None, cooldown=None, params={}),
               dict(id='cero', name='Cero', behavior='beam', stage=1, damage=26, ultimate=True, resource=None, cooldown=None, params={'range': 24})],
    'crawler_hollow': [dict(id='skitter', name='Skitter', behavior='dash', stage=0, damage=10, ultimate=False, resource=None, cooldown=None, params={}),
                       dict(id='acid_spit', name='Acid Spit', behavior='projectile', stage=1, damage=16, ultimate=True, resource=None, cooldown=None, params={'effects': 'poison:4:1'})],
    'adjuchas_wolf': [dict(id='pounce', name='Pounce', behavior='dash', stage=0, damage=22, ultimate=False, resource=None, cooldown=None, params={}),
                      dict(id='howl', name='Howl of Hueco Mundo', behavior='area_burst', stage=0, damage=12, ultimate=False, resource=None, cooldown=None, params={'effects': 'weakness:5:1'}),
                      dict(id='cero', name='Cero', behavior='beam', stage=1, damage=40, ultimate=True, resource=None, cooldown=None, params={})],
    'fishbone_d': [dict(id='crush', name='Crushing Grip', behavior='strike', stage=0, damage=24, ultimate=False, resource=None, cooldown=None, params={}),
                   dict(id='ground_pound', name='Ground Pound', behavior='slam', stage=1, damage=30, ultimate=True, resource=None, cooldown=None, params={})],
    'shrieker': [dict(id='leech_bomb', name='Leech Bombs', behavior='barrage', stage=0, damage=8, ultimate=False, resource=None, cooldown=None, params={'explode': 1}),
                 dict(id='shriek', name='Shriek', behavior='area_burst', stage=1, damage=18, ultimate=True, resource=None, cooldown=None, params={'effects': 'nausea:6:0'})],
    'grand_fisher': [dict(id='lure', name='The Lure', behavior='pull', stage=0, damage=10, ultimate=False, resource=None, cooldown=None, params={}),
                     dict(id='hair_lash', name='Hair Lash', behavior='slash', stage=0, damage=22, ultimate=False, resource=None, cooldown=None, params={'range': 8}),
                     dict(id='fisher_cero', name='Cero', behavior='beam', stage=1, damage=50, ultimate=True, resource=None, cooldown=None, params={})],
    'menos_grande': [dict(id='negacion', name='Negacion', behavior='infinity', stage=0, damage=None, ultimate=False, resource=None, cooldown=None, params={}),
                     dict(id='gillian_cero', name='Gillian Cero', behavior='beam', stage=1, damage=80, ultimate=True, resource=None, cooldown=None, params={'range': 60, 'width': 2.5, 'explode': 4})],
    'adjuchas_lizard': [dict(id='tail_sweep', name='Tail Sweep', behavior='cone', stage=0, damage=20, ultimate=False, resource=None, cooldown=None, params={'angle': 160}),
                        dict(id='venom', name='Venom Bite', behavior='strike', stage=0, damage=18, ultimate=False, resource=None, cooldown=None, params={'effects': 'poison:6:1'}),
                        dict(id='cero', name='Cero', behavior='beam', stage=1, damage=40, ultimate=True, resource=None, cooldown=None, params={})],
    'vasto_lorde': [dict(id='sonido', name='Sonido', behavior='blink', stage=0, damage=20, ultimate=False, resource=None, cooldown=None, params={}),
                    dict(id='claw_rend', name='Claw Rend', behavior='slash', stage=0, damage=34, ultimate=False, resource=None, cooldown=None, params={}),
                    dict(id='regen', name='High-Speed Regeneration', behavior='self', stage=1, damage=None, ultimate=False, resource=None, cooldown=None, params={'heal': 60}),
                    dict(id='horn_cero', name='Cero Oscuras', behavior='beam', stage=1, damage=100, ultimate=True, resource=None, cooldown=None, params={'width': 2, 'explode': 3})],
    'bat_hollow': [dict(id='dive', name='Dive', behavior='dash', stage=0, damage=10, ultimate=False, resource=None, cooldown=None, params={}),
                   dict(id='screech', name='Screech', behavior='cone', stage=1, damage=12, ultimate=True, resource=None, cooldown=None, params={'effects': 'blindness:3:0'})],
}

HOLLOW_SPECS = [fn() for fn in HOLLOWS]
_hand = {m['name'].lower() for _, m in HOLLOW_SPECS}
for h in WIKI_HOLLOWS:
    if h['meta']['name'].lower() in _hand or h['meta']['name'].lower().replace('the ', '') in _hand:
        continue
    rid = h['rig'].id
    abl = [dict(id='devour', name='Devour', behavior='strike', stage=0, damage=10 + h['meta']['grade'] * 3, ultimate=False, resource=None, cooldown=None, params={}),
           dict(id='cero', name='Cero', behavior='beam', stage=1, damage=20 + h['meta']['grade'] * 6, ultimate=False, resource=None, cooldown=None, params={})]
    used = {'devour', 'cero'}
    for st, nm, d in h['techs'][:4]:
        aid = wikigen.slug(nm)[:40]
        if not aid or aid in used:
            continue
        used.add(aid)
        beh, extra = wikigen.behaviour(nm, d)
        abl.append(dict(id=aid, name=nm[:48], behavior=beh, stage=1, damage=None if beh in ('self', 'infinity', 'summon') else 16 + h['meta']['grade'] * 5,
                        ultimate=False, resource=None, cooldown=None, params=extra))
    abl[-1]['ultimate'] = True
    HOLLOW_POWERS[rid] = abl
    HOLLOW_SPECS.append((h['rig'], h['meta']))
for rig, meta in HOLLOW_SPECS:
    data, tex = rig.export()
    if rig.id in seen_ids:
        continue
    seen_ids.add(rig.id)
    rid = rig.id
    meta['name'] = ' '.join(meta['name'].replace('"', "'").split())
    w(f'assets/{NS}/rigs/{rid}.json', data)
    img(f'assets/{NS}/textures/entity/{rid}.png', tex)
    boss = meta.get('boss', False)
    make_power(rid, meta['name'], f'The powers of the {meta["name"]}, a Hollow.', HOLLOW_POWERS[rid],
               (meta['secondary'], meta['primary']), ('Hunt', 'Evolve'), False, boss, ['bleach/hollow'])
    c = {'id': rid, 'name': meta['name'], 'faction': 'hostile', 'model': 'rig', 'grade': meta['grade'],
         'width': meta['width'], 'height': meta['height'], 'scale': meta['scale'], 'health': float(meta['health']),
         'attack': float(meta['attack']), 'armor': float(meta['armor']), 'speed': meta['speed'], 'follow': 40,
         'power': f'{NS}:{rid}', 'primary': meta['primary'], 'secondary': meta['secondary'], 'spawn': meta['spawn'],
         'drops': [{'item': 'minecraft:bone', 'chance': 0.8, 'count': 2}, {'item': 'minecraft:echo_shard', 'chance': 0.15 * meta['grade']}],
         'ability_scale': 0.55}
    if boss:
        c['boss'] = True
    if meta.get('flying'):
        c['flying'] = True
    # Hollows grow: a Hollow that feeds long enough becomes an Adjuchas
    if rid == 'hollow':
        c['evolve_into'] = 'adjuchas_wolf'; c['evolve_after'] = 6000
    if rid == 'adjuchas_wolf':
        c['evolve_into'] = 'vasto_lorde'; c['evolve_after'] = 12000
    characters.append(c)
    hollow_ids.append(f'{NS}:{rid}')
    enemy_ids.append(f'{NS}:{rid}')
    LANG[f'entity.{NS}.{rid}'] = meta['name']
    LANG[f'item.{NS}.{rid}_spawn_egg'] = f'{meta["name"]} Spawn Egg'
    w(f'data/{NS}/function/summon/{rid}.mcfunction',
      f'# Summons {meta["name"]} (hostile Hollow).\nsummon {NS}:{rid} ~ ~ ~ {{Tags:["{NS}_summoned"],PersistenceRequired:1b}}\n'
      f'tellraw @s {{text:"{meta["name"]} emerges from a Garganta.",color:"dark_red"}}\n')
    img(f'assets/{NS}/textures/item/egg/{rid}_spawn_egg.png', egg(meta['primary'], meta['secondary']))

# ==================================================================================== characters
for c in ROSTER:
    c['name'] = ' '.join(c['name'].replace('"', "'").split())
    cid = c['id']
    if cid in seen_ids:
        cid = c['id'] = cid + '_2'
    seen_ids.add(cid)
    wid = c['weapon']
    wp = WEAPON.get(wid)
    if c['stages']:
        stage_names = list(c['stages'])
    elif wp:
        stage_names = [s['name'].split('(')[-1].rstrip(')') if '(' in s['name'] else s['name'] for s in wp['stages']]
        stage_names = [n if n not in ('Sealed Cane',) else 'Sealed' for n in stage_names]
    else:
        stage_names = ['Trial', 'Awakening', 'Mastery']
    max_stage = max(a['stage'] for a in c['abilities'])
    stage_names = stage_names[:max_stage + 1] if len(stage_names) > max_stage else stage_names
    ally = c['faction'] == 'ally'
    tags = ['bleach/arrancar'] if 'bleach/arrancar' in c['tags'] else (['bleach/quincy'] if wid in ('kojaku', 'almighty_blade') else
                                                                      ['bleach/shinigami'])
    abl = make_power(cid, c['name'], c['desc'] or c['title'], c['abilities'], c['palette'], stage_names, ally, c['boss'], tags,
                     target='#bleach:hollows' if ally else '#bleach:enemies', target_text='Hollows' if ally else 'enemies')
    # weapon evolution hooks: stage i is reached when stage i's first ability unlocks
    if wp and wp.get('owner') == cid:
        ev = evolution[f'{NS}:{wid}']['stages']
        for i in range(1, len(ev)):
            st_abs = [a for a in c['abilities'] if min(a['stage'], len(stage_names) - 1) == i]
            if st_abs:
                ev[i]['ability'] = f'{NS}:{cid}/{st_abs[0]["id"]}'
    entry = {'id': cid, 'name': c['name'], 'faction': c['faction'], 'model': 'humanoid', 'grade': c['grade'],
             'width': 0.6, 'height': 1.8 if cid != 'sajin_komamura' else 2.6, 'scale': 1.0 if cid != 'sajin_komamura' else 1.4,
             'health': float(c['health']), 'attack': float(c['attack']), 'armor': float(c['armor']), 'speed': c['speed'],
             'follow': 40, 'power': f'{NS}:{cid}', 'primary': c['palette'][0], 'secondary': c['palette'][1],
             'ability_scale': 0.55}
    if c.get('slim'):
        entry['slim'] = True
    if cid == 'yammy_llargo':
        entry.update(height=2.6, scale=1.4)
    if c['boss']:
        entry['boss'] = True
    if wid and c['held']:
        entry['held'] = f'{NS}:{wid}'
        entry['drops'] = [{'item': f'{NS}:{wid}', 'chance': 0.25 if c['boss'] else 0.1}]
    if c['spawn']:
        entry['spawn'] = c['spawn']
    characters.append(entry)
    (enemy_ids if not ally else []).append(f'{NS}:{cid}')
    if 'bleach/arrancar' in c['tags']:
        arrancar_ids.append(f'{NS}:{cid}')
    LANG[f'entity.{NS}.{cid}'] = c['name']
    LANG[f'item.{NS}.{cid}_spawn_egg'] = f'{c["name"]} Spawn Egg'
    img(f'assets/{NS}/textures/entity/{cid}.png', paint(c['skin'], seed=hash(cid) & 0xffff))
    img(f'assets/{NS}/textures/item/egg/{cid}_spawn_egg.png', egg(c['palette'][0], c['palette'][1]))
    word = 'joins you, ready to spar' if ally else 'appears'
    w(f'data/{NS}/function/summon/{cid}.mcfunction',
      f'# Summons {c["name"]} ({c["faction"]}).\nsummon {NS}:{cid} ~ ~ ~ {{Tags:["{"animecombat_boss" if c["boss"] else NS + "_ally"}","{NS}_summoned"],PersistenceRequired:1b}}\n'
      f'tellraw @s {{text:"{c["name"]} {word}.",color:"{"gold" if ally else "dark_red"}"}}\n')

for c in characters:
    w(f'assets/{NS}/models/item/egg/{c["id"]}_spawn_egg.json', {'parent': 'minecraft:item/generated',
                                                                'textures': {'layer0': f'{NS}:item/egg/{c["id"]}_spawn_egg'}})
    w(f'assets/{NS}/items/{c["id"]}_spawn_egg.json', {'model': {'type': 'minecraft:model', 'model': f'{NS}:item/egg/{c["id"]}_spawn_egg'}})

w(f'data/{NS}/tags/entity_type/hollows.json', {'values': hollow_ids})
w(f'data/{NS}/tags/entity_type/arrancar.json', {'values': arrancar_ids})
w(f'data/{NS}/tags/entity_type/enemies.json', {'values': sorted(set(enemy_ids))})

w('animecombat/bleach.json', {'_comment': 'Generated by tools/bleach/gen/content.py. Do not edit by hand.',
                              'gear_tab': 'zanpakuto', 'contracts': 'hollow_contracts',
                              'characters': characters, 'items': items})
w('animecombat/bleach_evolution.json', {'_comment': 'Evolving Bleach weapons: stage order, stats, and the ability that unlocks each stage for players. Character mobs release at mob_health.',
                                        'weapons': evolution})

# ==================================================================================== armour
import numpy as _np                                   # noqa: E402
from armor import SETS as ARMOR_SETS                  # noqa: E402
from render import rig_scene as _rig_scene, rot_x as _rx, rot_y as _ry  # noqa: E402
SLOT_ORDER = ['helmet', 'chestplate', 'leggings', 'boots']
SLOT_WORD = {'helmet': 'headpiece', 'chestplate': 'top', 'leggings': 'lower half', 'boots': 'footwear'}
TIERS = {'rare': {'durability': 25, 'toughness': 1.0, 'knockback': 0.0, 'enchant': 15, 'repair': 'iron'},
         'epic': {'durability': 37, 'toughness': 3.0, 'knockback': 0.1, 'enchant': 15, 'repair': 'netherite'},
         'uncommon': {'durability': 18, 'toughness': 0.0, 'knockback': 0.0, 'enchant': 15, 'repair': 'iron'}}
EFFECT_NAME = lambda e: e.split(':')[1].replace('_', ' ').title()
armor_sets = []
for make in ARMOR_SETS:
    s = make()
    rar = s.get('rarity', 'rare')
    tier = dict(TIERS.get(rar, TIERS['rare']), defense=list(s['defense']))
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
        pname = pid.replace('_', ' ').title()
        LANG[f'item.{NS}.{pid}'] = pname
        LANG[f'item.{NS}.{pid}.desc'] = f'The {SLOT_WORD[slot]} of the {s["name"]}, modelled in 3D.'
        pieces.append({'id': pid, 'kind': 'armor', 'slot': slot, 'asset': s['id'], 'rarity': rar, 'tier': tier,
                       'label': f'{NS}.armor_set.{s["id"]}'})
    names = [EFFECT_NAME(e) + ('' if a == 0 else ' ' + 'I' * (a + 1)) for e, a in s['bonus']]
    LANG[f'{NS}.armor_set.{s["id"]}'] = f'{s["name"]} — Full set: ' + (', '.join(names[:-1]) + ' and ' + names[-1] if len(names) > 1 else names[0])
    armor_sets.append({'id': s['id'], 'ns': NS, 'name': s['name'], 'bonus': [{'effect': e, 'amplifier': a} for e, a in s['bonus']],
                       'pieces': pieces})
w(f'assets/{NS}/looks/index.json', {'modes': {}, 'armor': {f'{NS}:{p["id"]}': f'armor/{p["id"]}' for st in armor_sets for p in st['pieces']}})
w('animecombat/bleach_armor_sets.json', {'_comment': 'Bleach armour sets, merged into animecombat/armor.json by build.sh.', 'sets': armor_sets})

LANG[f'itemGroup.{NS}.characters'] = 'Bleach: Characters & Hollows'
LANG[f'itemGroup.{NS}.zanpakuto'] = 'Bleach: Zanpakuto & Weapons'
LANG[f'itemGroup.{NS}.technique_scrolls'] = 'Bleach: Soul Scrolls'
w(f'assets/{NS}/lang/en_us.json', dict(sorted(LANG.items())))

summary = (f'{len(characters)} characters ({len(hollow_ids)} Hollows), {len(WEAPONS)} weapons, '
           f'{sum(len(x["stages"]) for x in WEAPONS)} weapon models, {FILES} files')
summary += f', {len(armor_sets)} armour sets ({sum(len(s["pieces"]) for s in armor_sets)} pieces)'
print(summary)
