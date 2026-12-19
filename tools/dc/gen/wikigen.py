"""Turns the DC Database dump (tools/dc/wiki) into a character for every version of every character:
every Earth of the comics (New Earth, Prime Earth, Earth-One, Earth-Two, the Absolute Universe...),
every film and show (the DCEU, the Arrowverse, the DCAU, Smallville, Young Justice...) and every game
(Injustice, the Arkhamverse, DC Universe Online...).

Everything a character gets comes from their page: alignment (side), race (racial kit, skin, size),
the powers their page lists (each named power becomes an ability: `{{Energy Projection|Heat Vision}}`
becomes Heat Vision, a beam), their skills, their Lantern Corps (the corps' ring, and a form for every
other corps they joined: Black Lantern, Sinestro Corps...), their equipment (gadgets, trick arrows, guns,
blades), and their height, hair and eyes. A signature identity from roster.py adds its costume, its named
moves, its weapon and its transformations to every version that carries the name.
"""
import re

import wikitext as W
from powers import (A, T, PASSIVE, SKILL_TEMPLATES, behaviour, damage_for, template_kit, lantern_kit, corps_of, CORPS, BAT_GADGETS,
                    TRICK_ARROWS, NO_DAMAGE)
from roster import SIGS, RACES, RACE_WORDS

DYES = ['#8E1A1A', '#2A4A8A', '#2E6A3A', '#5A3A22', '#3A2A5A', '#1C1C22', '#E8E4D8', '#D2702A', '#C83A8A', '#2E8A8E', '#6A6A72', '#E8C030',
        '#C81A2A', '#1E3A9A', '#7A2AB0', '#2EB84A']
COLOURS = {
    'black': '#1C1C22', 'white': '#F2F2F4', 'silver': '#D8DCE4', 'grey': '#8A8A92', 'gray': '#8A8A92', 'blond': '#E8D27A', 'blonde': '#E8D27A',
    'strawberry blond': '#E0A060', 'golden': '#E8C040', 'gold': '#E8C040', 'yellow': '#E8D040', 'amber': '#E8A020', 'orange': '#F07A1E',
    'red': '#C8202C', 'auburn': '#8A3A1E', 'ginger': '#D06A22', 'pink': '#E890B0', 'magenta': '#C83A8A', 'purple': '#6A3A9A', 'violet': '#7A4AC8',
    'blue': '#3A6AD0', 'cyan': '#3AB8D8', 'teal': '#2E9AA0', 'green': '#2E8A4A', 'emerald': '#2E9A4A', 'brown': '#5A3A22', 'hazel': '#8A6A3A',
    'bald': None, 'no hair': None, 'white (formerly': '#F2F2F4', 'variable': '#5A3A22', 'none': None, 'dyed': '#C83A8A', 'platinum': '#E8E4D8',
    'reddish brown': '#7A3A1E', 'light brown': '#8A6A3A', 'dark brown': '#3A2414', 'strawberry': '#E0A060', 'salt and pepper': '#8A8A92',
}
SKIN_COLOURS = {'green': '#3A9A4A', 'blue': '#3A6AC8', 'red': '#C83A2A', 'orange': '#E8A040', 'grey': '#8A8E96', 'gray': '#8A8E96',
                'purple': '#7A3AA0', 'yellow': '#E8C040', 'white': '#E8E8EC', 'black': '#2A2A30', 'pink': '#E8A0B8', 'gold': '#E8C040',
                'silver': '#C8CCD4', 'metal': '#A8AEB6', 'translucent': '#C8E0F0', 'pale': '#F0ECE8', 'chalk': '#F4F4F2', 'brown': '#7A5A3A'}


def colour(v, default):
    t = W.strip(v or '').lower()
    for k in sorted(COLOURS, key=len, reverse=True):
        if k in t:
            return COLOURS[k] or default
    return default


def current(raw):
    """The part of a field before its 'Formerly' list."""
    return re.split(r"(?i)'''?\s*formerly|\{\{\s*formerly|formerly:", raw or '')[0]


# ------------------------------------------------------------------------------- identity
SIG_BY_KEY = {s['key']: s for s in SIGS}
KNOWN_UNIS = __import__('collections').Counter()
LANTERN_SIGS = {'green_lantern': None, 'sinestro': 'yellow', 'atrocitus': 'red', 'larfleeze': 'orange', 'saint_walker': 'blue',
                'star_sapphire': 'violet', 'mogo': 'green'}


def signature(alias, real):
    a, r = alias.lower().strip(), real.lower().strip()
    best = None
    for s in SIGS:
        if a and re.search(s['alias'], a):
            if s['real'] is None or re.search(s['real'], r) or best is None:
                best = s
                if s['real'] and re.search(s['real'], r):
                    return s
    return best


def race_of(f, cats, tpls):
    text = ' '.join([W.field(f, 'AlienRace'), W.field(f, 'Race'), ' '.join(tpls)]).lower()
    cs = ' '.join(c for c in cats if not c.endswith('Characters')).lower()
    for rx, key in RACE_WORDS:
        if re.search(rx, text):
            return key
    for rx, key in RACE_WORDS[:16]:
        if re.search(r'\b' + rx + r's?\b', cs) and key not in ('zombie',):
            return key
    return None


def grade_of(tpls, cats, sig, race, n_powers, skilled):
    g = 2 + min(2, n_powers // 3)
    s = set(tpls) | set(cats)
    if n_powers:
        g = max(g, 4)
    if s & {'Superhuman Strength', 'Energy Projection', 'Magic', 'Pyrokinesis', 'Cryokinesis', 'Electrokinesis', 'Telekinesis', 'Sorcery',
            'Energy Construct Creation', 'Superhuman Speed', 'Weather Manipulation'}:
        g = max(g, 6)
    if {'Superhuman Strength', 'Flight'} <= s and (s & {'Invulnerability', 'Superhuman Durability'}):
        g = max(g, 8)
    if s & {'Speed Force Conduit', 'Divine Empowerment', 'Cosmic Awareness', 'Immortality', 'Dimensional Travel', 'Chronokinesis'}:
        g = max(g, 7)
    if s & {'Reality Alteration', 'Omnipotence', 'Omniscience', 'Omnipresence'}:
        g = max(g, 10 if s & {'Omnipotence', 'Omniscience', 'Omnipresence'} else 9)
    if race and race in RACES:
        g = max(g, RACES[race]['grade'] - (0 if n_powers else 2))
    if skilled:
        g = max(g, 4)
    if sig:
        g = max(g, sig['grade'] - (1 if not n_powers and sig['grade'] >= 7 else 0))
    if any(re.search(r'children|kids|babies|infants', c, re.I) for c in cats):
        g = min(g, 3)
    return max(1, min(g, 10))


HERO_TEAMS = r'justice league|justice society|teen titans|titans|outsiders|bat family|batman family|superman family|green lantern corps|' \
             r'blue lantern|white lantern|legion of super-heroes|doom patrol|birds of prey|young justice|shazam family|marvel family|' \
             r'gotham city police|police|daily planet|s\.t\.a\.r\. labs|amazons|themyscira|atlantis|new genesis|freedom fighters|seven soldiers|' \
             r'all-star squadron|infinity,? inc|team arrow|flash family|wayne enterprises|watchmen|stormwatch|the authority'
VILLAIN_TEAMS = r'injustice|legion of doom|secret society|suicide squad|league of assassins|sinestro corps|red lantern|black lantern|' \
                r'orange lantern|apokolips|parademon|female furies|lexcorp|intergang|kobra|h\.i\.v\.e|rogues|court of owls|' \
                r'fearsome five|brotherhood of evil|crime syndicate|joker|penguin|black manta|reach|anti-monitor|qward|manhunters|darkseid|' \
                r'mafia|gang|cult|terrorist|criminal|assassin|mercenar'


def faction_of(f, cats):
    al = W.field(f, 'Alignment').lower()
    if al.startswith('good'):
        return 'ally'
    if al.startswith(('bad', 'evil', 'villain')):
        return 'hostile'
    aff = W.strip(current(f.get('Affiliation'))).lower() + ' ' + W.field(f, 'Occupation').lower()
    h, v = re.search(HERO_TEAMS, aff), re.search(VILLAIN_TEAMS, aff)
    if h and (not v or h.start() < v.start()):
        return 'ally'
    if v:
        return 'hostile'
    return 'ally' if any(c.endswith('Heroes') for c in cats) else 'hostile'


# ------------------------------------------------------------------------------- costume
EMBLEM_POOL = ['circle', 'diamond', 'star', 'stripe', 'flame', 'shield', 'hawk', 'eagle', 'atom', 'arrow', 'lightning', 'skull']


def skin_spec(name, alias, real, f, cats, race, faction, grade, female, s, sig, universe, powered, corps):
    hair_raw = W.field(f, 'Hair')
    hair = colour(hair_raw, ['#1C1C22', '#5A3A22', '#E8D27A', '#8A8A92', '#C8202C', '#3A2414'][s % 6])
    eyes = colour(W.field(f, 'Eyes'), '#3A2A1A')
    tone = '#F2D2B6'
    occ = (W.field(f, 'Occupation') + ' ' + W.strip(current(f.get('Affiliation')))).lower()
    unusual = W.field(f, 'UnusualSkinColour') or W.field(f, 'Skin')
    if unusual:
        tone = next((v for k, v in SKIN_COLOURS.items() if k in unusual.lower()), tone)
    elif s % 5 == 0:
        tone = ['#7A4E32', '#C89A70', '#5A3A2A', '#E8C0A0'][s % 4]
    col = DYES[s % len(DYES)]
    col2 = DYES[(s >> 4) % len(DYES)]
    if faction == 'hostile':
        col = ['#3A2A5A', '#1C1C22', '#5A1A1A', '#2E5A3A', '#6A6A72', '#8E1A1A', '#3A3A40', '#5A3A22'][s % 8]
    if sig:
        spec = dict(sig['costume'])
        for era, over in sig['era'].items():
            if era.lower() in universe.lower():
                spec.update(over)
                break
        spec = {k: v for k, v in spec.items() if v is not None}
    elif corps:
        rgb = CORPS[corps][1]
        spec = dict(outfit='lantern', suit=rgb, accent='#1C1C22', gloves='#F2F2F4' if s % 2 else rgb, emblem='lantern', emblem_color=CORPS[corps][2],
                    emblem_bg='#1C1C22', ring=rgb, cowl='domino' if s % 3 else None, cowl_color=rgb)
    elif powered and alias and alias.lower() != real.lower() and not re.search(r'^(mr|mrs|miss|doctor|dr|professor|captain|general)\b', alias.lower()):
        spec = dict(outfit='speed' if 'Superhuman Speed' in cats else 'super', suit=col, accent=col2,
                    emblem=EMBLEM_POOL[(s >> 2) % len(EMBLEM_POOL)] if s % 4 else None, emblem_color=col2, emblem_bg=None if s % 3 else col,
                    cape=col2 if s % 5 in (0, 1) else None, belt=['#E8C030', '#1C1C22', col2, None][(s >> 3) % 4],
                    gloves=col2 if s % 2 else None, boots=col2 if s % 3 else col, trunks=col2 if (s >> 5) % 6 == 0 else None,
                    cowl=['domino', 'full', None, 'helmet', 'domino', None, 'visor', 'hood'][(s >> 6) % 8], cowl_color=col2 if s % 2 else col,
                    bare_legs=female and s % 4 == 0)
    elif re.search(r'police|detective|officer|cop\b|swat|gcpd|sheriff', occ):
        spec = dict(outfit='military', suit='#1E2A5A', vest='#1C1C22', cowl=None)
    elif re.search(r'soldier|military|army|marine|mercenar|agent|checkmate|a\.r\.g\.u\.s|spyral|task force|commando|navy|air force', occ):
        spec = dict(outfit='military', suit=['#4A5A3A', '#3A3A40', '#5A5A4A', '#1C1C22'][s % 4], vest='#2A2C30')
    elif re.search(r'scientist|doctor|physician|researcher|s\.t\.a\.r|surgeon|chemist|engineer', occ):
        spec = dict(outfit='casual', top='#F2F2F4', bottom=['#2A3A5A', '#1C1C22', '#5A3A22'][s % 3], jacket_over='#F2F2F4', long_coat=True,
                    glasses=s % 2 == 0)
    elif re.search(r'businessman|businesswoman|ceo|executive|lawyer|politician|mayor|senator|president|banker|billionaire|reporter|journalist',
                   occ):
        spec = dict(outfit='suit', suit=['#2A2A34', '#3A3A44', '#1C1C22', '#5A4A3A'][s % 4], tie=col2)
    elif re.search(r'sorcer|wizard|witch|magician|mage|priest|monk|cultist|occult|mystic', occ) or race == 'demon':
        spec = dict(outfit='robe', robe=col, robe_trim=col2, cowl='hood' if s % 2 else None, cowl_color=col)
    elif re.search(r'king|queen|prince|princess|emperor|empress|royal|lord\b|ruler|monarch', occ) and 'former' not in occ:
        spec = dict(outfit='robe', robe=col, robe_trim='#E8C030', cowl='crown', cowl_color='#E8C030')
    elif re.search(r'warrior|knight|gladiator|soldier of|barbarian|viking|samurai', occ) or race in ('amazon', 'olympian', 'new_god', 'parademon'):
        spec = dict(outfit='armor', suit=['#8A8E96', '#D8A830', '#5A4A3A', '#3A3A44'][s % 4], accent=col)
    elif female:
        spec = dict(outfit=['dress', 'casual', 'casual'][s % 3], dress=col, top=col, bottom=col2, sleeve=str(2 + s % 9))
    else:
        spec = dict(outfit='casual', top=col, bottom=['#2A3A5A', '#1C1C22', '#5A3A22', '#8A6A3A'][s % 4], sleeve=str(3 + s % 9),
                    jacket_over=col2 if s % 5 == 0 else None)
    spec = {k: v for k, v in spec.items() if v is not None}
    style = 'bald' if re.search(r'bald|no hair|^none', hair_raw.lower()) else \
        ('long' if female and s % 3 else 'ponytail' if female else ['short', 'bangs', 'spiky', 'short'][s % 4])
    spec.setdefault('hair', hair)
    spec.setdefault('style', style)
    spec.setdefault('eyes', eyes)
    spec.setdefault('skin', tone)
    if race and race in RACES:
        for k, v in RACES[race]['skin'].items():
            if sig is None or k in ('skin',) and race in ('martian', 'white_martian', 'tamaranean'):
                spec[k] = v
    if re.search(r'beard', W.field(f, 'Other').lower()) or (not female and s % 11 == 0 and grade >= 3 and not sig):
        spec.setdefault('beard', hair)
    if 'glow_eyes' not in spec and grade >= 9 and faction == 'hostile' and not sig:
        spec['glow_eyes'] = '#E01A1A'
    return spec


# ------------------------------------------------------------------------------- equipment kits
GEAR = [  # (regex over Equipment + Weapons, abilities, weapon archetype)
    (r'utility belt|batarang|grapnel|bat-?suit|batsuit', BAT_GADGETS[:4], 'batarang'),
    (r'trick arrow|bow and arrow|compound bow|longbow|quiver|arrows', TRICK_ARROWS[:3], 'bow'),
    (r'lasso', [A('lasso', 'Lasso', 'freeze_frame', 0, None, range=12, duration=50)], 'whip'),
    (r'mother box', [A('mother_box_boom_tube', 'Boom Tube', 'blink', 0, None, distance=28)], None),
    (r'power battery|power ring|lantern ring', [], None),
    (r'cold gun|freeze gun|freeze ray|ice gun', [A('freeze_gun', 'Freeze Gun', 'beam', 0, None, range=34, freeze_seconds=4)], 'gun'),
    (r'heat gun|flamethrower|flame thrower', [A('flamethrower', 'Flamethrower', 'cone', 0, None, range=8, fire_seconds=6)], 'gun'),
    (r'boomerang', [A('boomerang', 'Boomerang', 'projectile', 0, None, range=30)], 'boomerang'),
    (r'sniper|rifle|assault rifle|machine gun|submachine|uzi|shotgun', [A('rifle_burst', 'Rifle Burst', 'barrage', 0, None, count=6, range=40)], 'rifle'),
    (r'pistol|revolver|handgun|gun\b|firearm|blaster|ray gun|laser gun', [A('pistol_shot', 'Pistol Shot', 'projectile', 0, None, range=32)], 'gun'),
    (r'katana|sword|sabre|saber|blade', [A('sword_slash', 'Sword Slash', 'slash', 0, None)], 'sword'),
    (r'knife|knives|dagger', [A('knife_throw', 'Knife Throw', 'projectile', 0, None, range=24)], 'dagger'),
    (r'staff|bo staff|quarterstaff|rod\b|wand', [A('staff_strike', 'Staff Strike', 'strike', 0, None, range=5)], 'staff'),
    (r'mace|hammer|club|bat\b', [A('heavy_blow', 'Heavy Blow', 'strike', 0, None, knockback=2.6)], 'club'),
    (r'axe', [A('axe_cleave', 'Axe Cleave', 'cone', 0, None, range=5)], 'axe'),
    (r'spear|trident|lance|javelin', [A('spear_thrust', 'Spear Thrust', 'strike', 0, None, range=6)], 'spear'),
    (r'shield', [A('shield_bash', 'Shield Bash', 'repulse', 0, None, radius=3, knockback=2.8)], 'shield'),
    (r'whip|chain', [A('whip_lash', 'Whip Lash', 'pull', 0, None, radius=7)], 'whip'),
    (r'grenade|explosive|bomb|c-4|dynamite', [A('grenade', 'Grenade', 'area_burst', 0, None, explode=2)], None),
    (r'armou?r|power suit|exo-?suit|warsuit', [A('armor_plating', 'Armor Plating', 'infinity', 0, None, duration=120, absorption=20)], None),
    (r'jet ?pack|rocket boots|anti-gravity', [A('jet_boost', 'Jet Boost', 'dash', 0, None, distance=16)], None),
    (r'claws?\b|gauntlet', [A('gauntlet_strike', 'Gauntlet Strike', 'slash', 0, None)], 'claw'),
    (r'scythe|sickle', [A('scythe_reap', 'Reap', 'cone', 0, None, range=6, angle=160)], 'scythe'),
    (r'cosmic staff|cosmic rod|gravity rod', [A('cosmic_blast', 'Cosmic Blast', 'beam', 0, None, range=36)], 'staff'),
]

STAGES = {'hero': ('Rookie Hero', 'Veteran Hero', 'Legend'), 'villain': ('Upstart', 'Super-Villain', 'Mastermind'),
          'civilian': ('Civilian', 'Seasoned', 'Unbreakable'), 'magic': ('Apprentice', 'Adept', 'Master of the Mystic Arts'),
          'speed': ('Speedster', 'Speed Force', 'Infinite Mass'), 'tech': ('Prototype', 'Upgraded', 'Mark Omega')}


def graded(abilities, grade):
    out = []
    for a in abilities:
        a = dict(a, params=dict(a['params']))
        if a['damage'] is None and a['behavior'] not in NO_DAMAGE:
            a['damage'] = damage_for(a['behavior'], grade, a['stage'], a['ultimate'])
        out.append(a)
    return out


def F(id, name, at, shout, skin=None, scale=None, mult=1.3, stage=None, height=None, boss=None, rig=None):
    """A transformation (a separate entity the character becomes at `at` health). `rig`: (body plan, colours) for a beast form."""
    return dict(id=id, name=name, at=at, shout=shout, skin={k: v for k, v in (skin or {}).items() if v is not None}, scale=scale, mult=mult,
                stage=stage, height=height, boss=boss, rig=rig)


def short_universe(u):
    u = re.sub(r'\s*\((?:TV Series|Film|Video Game|Comic)\)', '', u)
    return u[:32]


def build(existing_ids, universes=None):
    """A character for every Character Template page (in `universes`, when given)."""
    p, _ = W.pages()
    chars = []
    used_ids = set(existing_ids)
    KNOWN_UNIS.update(u.strip() for v in p.values() if v['f'].get('_template', '').startswith('Character')
                      for u in W.strip(v['f'].get('Universe') or '').split(';'))
    for title in sorted(p):
        v = p[title]
        f = v['f']
        if not f.get('_template', '').startswith('Character'):
            continue
        uni = W.title_universe(title)
        if KNOWN_UNIS[uni] < 3:
            uni = W.universe(f) or 'Unknown'
        if universes is not None and uni not in universes:
            continue
        cats = v['cats']
        alias = W.strip(f.get('MainAlias') or f.get('CurrentAlias') or '').split(',')[0].strip()[:40]
        real = W.strip(f.get('RealName') or f.get('Name') or '').split(',')[0].strip()
        real = re.sub(r'\s*\((?:legal|birth|real|former|current)[^)]*\)', '', real, flags=re.I)[:40]
        base_name = re.sub(r'\s*\([^)]*\)\s*$', '', title).strip()
        if not real or re.match(r'^(unknown|unrevealed|none)\b', real.lower()) or '"' in real or len(real) > 24:
            real = base_name
        who = alias or real or base_name
        if alias and real and alias.lower() != real.lower() and alias.lower() not in real.lower() and real.lower() not in alias.lower():
            name = f'{alias} ({real}, {short_universe(uni)})'
        else:
            name = f'{who} ({short_universe(uni)})'
        cid = W.slug(title)[:60] or W.slug(name)[:60]
        while cid in used_ids:
            cid += '_dc'
        used_ids.add(cid)
        s = W.seed(cid)
        female = W.field(f, 'Gender').lower().startswith('female')
        plist = [x for x in W.power_list(f.get('Powers')) if not x[4]]
        alist = [x for x in W.power_list(f.get('Abilities')) if not x[4]]
        tpls = [x[1] for x in plist if x[1]]
        sig = signature(alias, real) or signature(real, real)
        race = race_of(f, cats, tpls) or (sig['race'] if sig else None)
        if race == 'metahuman':
            race = None if plist else race
        faction = faction_of(f, cats)
        if sig and sig['faction'] and not W.field(f, 'Alignment'):
            faction = sig['faction']
        aff = W.strip(current(f.get('Affiliation')))
        corps = corps_of(aff.split(',')[0]) or corps_of(alias)
        if sig and sig['key'] not in LANTERN_SIGS:
            corps = None
        elif sig:
            corps = LANTERN_SIGS[sig['key']] or corps or 'green'
        if corps is None and not sig and re.search(r'power ring', (f.get('Equipment') or '').lower()):
            corps = corps_of(f.get('Equipment') or '') or ('green' if 'green' in (f.get('Equipment') or '').lower() else None)
        skilled = any(t in SKILL_TEMPLATES for t in [x[1] for x in alist])
        powered_tpls = [t for t in tpls if t not in PASSIVE]
        grade = grade_of(tpls, cats, sig, race, len(powered_tpls), skilled)
        abilities, used, used_names = [], set(), set()

        def add(a):
            aid = W.slug(a['id'])[:40]
            nm = a['name'].strip()[:48]
            if not aid or aid in used or nm.lower() in used_names or len(abilities) >= 14:
                return
            used.add(aid)
            used_names.add(nm.lower())
            abilities.append(dict(a, id=aid, name=nm))

        if sig:
            for a in sig['abilities']:
                add(a)
        palette = sig['palette'] if sig else None
        if corps:
            kit, pal = lantern_kit(corps, grade)
            for a in kit:
                add(a)
            palette = palette or pal
        if race and race in RACES and not sig:
            for a in RACES[race]['kit'][:4 if grade < 7 else 8]:
                add(a)
        # named powers first (Heat Vision, Omega Beams...), then the generic kits of the remaining templates
        generic, named = [], 0
        for lvl, tpl, nm, desc, _former in plist:
            if sig and named >= 4:
                break
            if tpl in PASSIVE and (not nm or nm == tpl):
                continue
            if tpl and nm and nm != tpl and len(nm) > 2 and not re.match(r'^(formerly|see|via|note)\b', nm, re.I):
                kit = T.get(tpl)
                default = (kit[0][2], kit[0][4]) if kit else None
                beh, extra = behaviour(nm, desc, default)
                st = 0 if lvl <= 1 else 1
                add(A(nm, nm, beh, st, None, **extra))
                named += 1
            elif tpl:
                generic.append(tpl)
            elif nm:
                beh, extra = behaviour(nm, desc)
                add(A(nm, nm, beh, 0 if lvl <= 1 else 1, None, **extra))
        for tpl in (generic if not sig else []):
            for aid, nm, beh, st, extra in (template_kit(tpl, grade) or []):
                add(A(aid, nm, beh, st, None, **extra))
        for lvl, tpl, nm, desc, _former in (alist if not sig else []):
            for aid, anm, beh, st, extra in (template_kit(tpl, grade) or [])[:2]:
                add(A(aid, anm, beh, st, None, **extra))
        gear_text = ' '.join(W.strip(current(f.get(k))) for k in ('Equipment', 'Weapons')).lower()
        arch = None
        for rx, kit, a_arch in GEAR:
            if re.search(rx, gear_text):
                for a in kit:
                    add(a)
                arch = arch or a_arch
                if len(abilities) >= 12:
                    break
        if len(abilities) < 2:
            add(A('punch', 'Punch', 'strike', 0, None))
            add(A('kick', 'Kick', 'cone', 0, None, range=4, angle=120) if s % 2 else A('tackle', 'Tackle', 'dash', 0, None, distance=8))
        # stages: base kit at 0, the rest climbs; the strongest at the top
        max_stage = 0 if grade <= 2 else (1 if grade <= 4 else 2)
        if len([a for a in abilities if a['stage'] == 0]) < 2:
            for a in abilities[:2]:
                a['stage'] = 0
        heavy = [a for a in abilities if a['behavior'] in ('domain', 'area_burst', 'eruption', 'beam') and a['stage'] == 0]
        if len(abilities) >= 6 and heavy and max_stage == 2:
            heavy[-1]['stage'] = 1 if len(heavy) == 1 else 2
        for a in abilities:
            a['stage'] = min(a['stage'], max_stage)
        abilities = abilities[:14]
        top = max(a['stage'] for a in abilities)
        if not any(a['ultimate'] for a in abilities):
            last = [a for a in abilities if a['stage'] == top and a['behavior'] not in ('blink', 'self', 'infinity', 'mark', 'codegeass:future_sight')]
            if last and grade >= 3:
                last[-1] = dict(last[-1], ultimate=True)
                abilities = [last[-1] if a['id'] == last[-1]['id'] else a for a in abilities]
        abilities = graded(abilities, grade)
        if sig:
            stage_names = list(sig['stages'])
        elif corps:
            label = CORPS[corps][4]
            stage_names = [f'{label} Recruit', f'{label} Honor Guard', f'{label} Champion']
        elif race and race in RACES:
            stage_names = list(RACES[race]['stages'])
        elif 'Superhuman Speed' in tpls or 'Speed Force Conduit' in tpls:
            stage_names = list(STAGES['speed'])
        elif 'Magic' in tpls or 'Sorcery' in tpls:
            stage_names = list(STAGES['magic'])
        elif not powered_tpls and not skilled:
            stage_names = list(STAGES['civilian'])
        else:
            stage_names = list(STAGES['hero' if faction == 'ally' else 'villain'])
        powered = bool(powered_tpls) or bool(sig) or bool(corps)
        spec = skin_spec(name, alias, real, f, cats, race, faction, grade, female, s, sig, uni, powered, corps)
        if not palette:
            pc = {'kryptonian': ('#E03A2A', '#3A7AF0'), 'martian': ('#E01A1A', '#3AE05A'), 'amazon': ('#E8C030', '#E01A2A'),
                  'atlantean': ('#2AC8C0', '#E8A020'), 'demon': ('#FF4A1A', '#3A0A0A'), 'new_god': ('#FF6A2A', '#3A3A48'),
                  'tamaranean': ('#5AF060', '#E8A040')}.get(race)
            if 'Pyrokinesis' in tpls:
                pc = ('#FF6A10', '#FFE080')
            elif 'Cryokinesis' in tpls:
                pc = ('#9AE0FF', '#FFFFFF')
            elif 'Electrokinesis' in tpls or 'Superhuman Speed' in tpls:
                pc = ('#F8E040', '#3A8AF0')
            elif 'Magic' in tpls:
                pc = ('#C060FF', '#F0D080')
            palette = pc or (spec.get('emblem_color', spec.get('suit', spec.get('hair', '#C8C8D0'))), '#F0F0F0')
        # transformations: the signature's, then every other corps this version joined, then beast and giant forms
        forms = []
        if sig:
            for fm in sig['forms']:
                forms.append(F(f'{cid}_{fm["suffix"]}', fm['name'].format(n=re.sub(r'^The ', '', name.split(' (')[0])), fm['at'], fm['shout'], fm['skin'], fm['scale'],
                               fm['mult'], fm['stage'], None, fm['boss'], fm['rig']))
        other_corps = []
        for c in cats:
            if c.endswith('members') and 'Former' not in c or c.endswith('Corps members'):
                k = corps_of(c)
                if k and k != corps and k not in other_corps:
                    other_corps.append(k)
        for k in other_corps[:2]:
            rgb, glow, emotion, label = CORPS[k][1:]
            sk = dict(outfit='lantern', suit=rgb, accent='#1C1C22', emblem='lantern', emblem_color=glow, emblem_bg='#1C1C22', ring=rgb,
                      lantern_eyes=rgb if k != 'black' else '#F2F2F4', glow_eyes=None, cape=None)
            if k == 'black':
                sk.update(skin='#8A8E96', veins='#3A3A48', suit='#101014')
            forms.append(F(f'{cid}_{k}_lantern', f'{name.split(" (")[0]} ({label})', 0.35, f'{emotion}!', sk, None, 1.6, 2 if grade >= 5 else 1,
                           None, grade >= 7))
        if 'Lycanthropy' in tpls and len(forms) < 3:
            forms.append(F(f'{cid}_werewolf', f'{name.split(" (")[0]} (Werewolf)', 0.4, 'AWOOOO!', {}, None, 1.7, 1, None, grade >= 6,
                           ('hound', ('#5A4A3A', '#3A2A1A'))))
        if 'Size Alteration' in tpls and grade >= 5 and len(forms) < 3 and not sig:
            forms.append(F(f'{cid}_giant', f'{name.split(" (")[0]} (Giant)', 0.4, 'Watch me grow!', {}, 3.0, 1.8, 1, None, grade >= 7))
        if 'Transformation' in tpls and grade >= 6 and len(forms) < 2 and not sig:
            forms.append(F(f'{cid}_transformed', f'{name.split(" (")[0]} (Transformed)', 0.35, 'Behold my true form!',
                           dict(glow_eyes=palette[0], lightning_aura=palette[0]), None, 1.7, 2 if grade >= 5 else 1, None, grade >= 8))
        for fm in forms:
            fm['stage'] = min(fm['stage'] if fm['stage'] is not None else 1, max_stage) if max_stage else None
        hcm = W.height_cm(f.get('Height'))
        scale = (sig['scale'] if sig and sig['scale'] else 1.0)
        if hcm and not (sig and sig['scale']):
            sc = hcm / 183.0
            scale = 1.0 if 0.85 < sc < 1.2 else max(0.4, min(4.0, sc))
        scale = round(scale, 2)
        overview = W.strip(f.get('Overview') or '')
        desc = (re.split(r'(?<=\.)\s', overview)[0] if overview else f'{who} of {uni}.')[:240]
        boss = faction == 'hostile' and grade >= 8
        tags = [f'dc/universe/{W.slug(uni)[:40]}'] + (list(sig['tags']) if sig else []) + ([f'dc/{race}'] if race else []) + \
            ([f'dc/{corps}_lantern'] if corps else [])
        chars.append(dict(id=cid, name=name, faction=faction, grade=grade, health=40 + grade * 44, attack=round(4 + grade * 1.7, 1), armor=2 + grade,
                          speed=0.3 + (0.08 if 'Superhuman Speed' in tpls or 'Speed Force Conduit' in tpls else 0) + (0.02 if grade >= 6 else 0),
                          weapon=(sig['weapon'] if sig else None), arch=arch, skin=spec, abilities=abilities, palette=palette,
                          stages=tuple(stage_names[:top + 1]), title=title, boss=boss, spawn=None, desc=desc, forms=forms[:3],
                          held=bool(sig and sig['weapon'] and sig['held']), tags=tuple(tags), slim=female, scale=scale, wiki=title, universe=uni,
                          race=race, corps=corps, sig=sig['key'] if sig else None, alias=alias, real=real))
    return chars
