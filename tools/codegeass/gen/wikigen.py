"""Turns the Code Geass wiki dump (tools/codegeass/wiki) into roster entries for every character the
hand-built roster does not already cover.

Everything a character gets comes from their page: allegiance, rank and occupation (side, outfit,
stats, sidearm), the hair, eye and skin colours in the infobox (skin), the Geass described under
Abilities (its behaviour: obedience, stopped time, mind reading, memory, foresight, cancelling, or
a generic gaze), a Code if the page says they carry one (immortality), and the Knightmare Frames in
the infobox (the first one that is in the pack becomes the frame they deploy mid-fight).
Alternate-continuity pages ("Name/Genesic Re;Code" etc.) are skipped: the main page covers them.
"""
import re

import wikitext as W
from roster import A

COLOURS = {
    'black': '#1C1C22', 'dark': '#2A2430', 'white': '#F2F2F4', 'silver': '#D8DCE4', 'grey': '#8A8A92', 'gray': '#8A8A92',
    'blond': '#E8D27A', 'blonde': '#E8D27A', 'golden': '#E8C040', 'gold': '#E8C040', 'yellow': '#E8D040', 'amber': '#E8A020',
    'orange': '#F07A1E', 'red': '#C8202C', 'crimson': '#9A1020', 'scarlet': '#D02020', 'pink': '#E890B0', 'magenta': '#C83A8A',
    'purple': '#6A3A9A', 'violet': '#7A4AC8', 'lavender': '#A890D8', 'blue': '#3A6AD0', 'navy': '#1E2A5A', 'cyan': '#3AB8D8',
    'teal': '#2E9AA0', 'turquoise': '#3AC8C0', 'green': '#2E8A4A', 'emerald': '#2E9A4A', 'brown': '#5A3A22', 'chestnut': '#6A3A1A',
    'auburn': '#8A3A1E', 'ginger': '#D06A22', 'tan': '#C8A070', 'hazel': '#8A6A3A', 'aqua': '#3AC8D8', 'maroon': '#6A1A2A',
    'platinum': '#E8E4D8', 'beige': '#D8C8A8', 'olive': '#6A7A3A', 'mint': '#8AE0B0', 'indigo': '#3A2A8A', 'peach': '#F0B890',
}
SKINS = {'dark': '#7A5234', 'tan': '#C8956A', 'brown': '#9A6A44', 'olive': '#C8A070', 'pale': '#F6E0CC', 'fair': '#F2D2B6'}


def colour(text, default):
    t = (text or '').lower()
    for w in re.split(r'[^a-z]+', t):
        if w in COLOURS:
            return COLOURS[w]
    return default


# ------------------------------------------------------------------------------ sides
SIDE = [  # (regex on allegiance text, side key)
    (r'black knight|united federation|japan liberation|kyoto|resistance|zero', 'bk'),
    (r'wzero|w-0|europia', 'eu'),
    (r'knights of the round', 'round'),
    (r'geass order|geass directorate', 'order'),
    (r'eunuch|chinese federation|high eunuch', 'chinese'),
    (r'glinda|britann|purist|special dispatch|camelot|imperial', 'brit'),
    (r'ashford|student council', 'ashford'),
]
SIDE_STYLE = {  # side -> (faction, outfit, jacket, trim, weapon, tag, spawn biome)
    'bk': ('ally', 'military', '#1E1E26', '#7A6AA8', 'black_knights_rifle', 'codegeass/black_knights', None),
    'eu': ('ally', 'military', '#3A4A6A', '#D8B040', 'officer_pistol', 'codegeass/europia', None),
    'round': ('hostile', 'round', '#E8E4DA', '#C8A040', 'officer_sabre', 'codegeass/knight_of_the_round', None),
    'order': ('hostile', 'royal', '#2A2A30', '#E0102A', 'combat_knife', 'codegeass/geass_order', 'dark'),
    'chinese': ('hostile', 'chinese', '#5A6A48', '#C04030', 'britannian_rifle', 'codegeass/chinese_federation', 'badlands'),
    'brit': ('hostile', 'military', '#3A4A6E', '#D8B040', 'britannian_rifle', 'codegeass/britannia', 'plains'),
    'ashford': ('ally', 'ashford', '#1E1E26', '#C8A040', None, 'codegeass/ashford', None),
    'civil': ('ally', 'suit', '#3A3A44', '#8A1A2A', None, 'codegeass/civilian', None),
}
ROYAL_RX = re.compile(r'\b(vi|li|el|zi|la|ne|me|rui|eu|mel|de|il)\b Britannia', re.I)

# ------------------------------------------------------------------------------ Geass
GEASS_KINDS = [  # (regex on the Geass text, behaviour, params, name)
    (r'canceller|cancel', 'codegeass:geass_canceller', dict(radius=12), 'Geass Canceller'),
    (r'stop(?:s|ping)? (?:the )?(?:time|perception)|absolute stop|freez\w* time|time', 'codegeass:time_freeze',
     dict(radius=12, duration=80, strain=3), 'Geass: Stopped Time'),
    (r'read\w* (?:the )?(?:mind|thought)|mind|thought|telepath', 'codegeass:mind_read', dict(radius=18, duration=300), 'Geass: Mind Reading'),
    (r'memor', 'codegeass:memory_rewrite', dict(radius=10, duration=300), 'Geass: Memory Rewrite'),
    (r'future|predict|foresee|precogn|prophe', 'codegeass:future_sight', dict(dodges=10, duration=400, strength=1), 'Geass: Foresight'),
    (r'obey|obedience|command|order\b|absolute', 'codegeass:absolute_obedience', dict(range=24, duration=500, order='obey'),
     'Geass: Absolute Obedience'),
    (r'link|connect|share', 'field', dict(radius=12, duration=240, interval=40, effects='strength:3:1,speed:3:1', on_self=1), 'Geass: Link'),
    (r'heal|life|revive', 'self', dict(heal=50, self_effects='regeneration:10:2'), 'Geass: Life'),
    (r'love|charm|attract|desire', 'codegeass:absolute_obedience', dict(range=20, duration=400, order='obey'), 'Geass: Love'),
    (r'illusion|vision|hallucin|percept|see', 'mark', dict(range=24, count=4, spread=50, effects='blindness:4:0,nausea:6:0'), 'Geass: Illusion'),
]


def geass_of(text):
    t = text.lower()
    for rx, beh, params, name in GEASS_KINDS:
        if re.search(rx, t):
            return beh, dict(params), name
    return 'mark', dict(range=24, count=3, spread=40, effects='glowing:10:0,weakness:8:1'), 'Geass'


# ------------------------------------------------------------------------------ kits
def kit_for(side, role, grade):
    d = 6 + grade * 2
    if role == 'round':
        return [A('round_sabre', 'Round Sabre', 'slash', 0, d + 4, range=5, count=2, width=1.2),
                A('knight_resolve', 'Knight\'s Resolve', 'self', 1, None, self_effects='strength:12:1,resistance:12:1'),
                A('round_charge', 'Round Charge', 'dash', 2, d + 18, ult=True, distance=14, knockback=2.0)]
    if role == 'soldier':
        return [A('rifle_burst', 'Rifle Burst', 'barrage', 0, max(5, d // 2), count=5, spread=8, range=32),
                A('evasive_roll', 'Evasive Roll', 'dash', 0, 6, distance=7, knockback=0.6),
                A('grenade', 'Grenade', 'projectile', 1, d, range=18, explode=1)]
    if role == 'officer':
        return [A('pistol_shot', 'Pistol Shot', 'projectile', 0, d, range=30),
                A('rally', 'Rally the Troops', 'field', 1, None, radius=10, duration=160, interval=40, effects='strength:3:0,speed:3:0', on_self=1),
                A('coordinated_fire', 'Coordinated Fire', 'barrage', 1, max(5, d // 2), count=8, spread=20, range=32)]
    if role == 'royal':
        return [A('royal_decree', 'Royal Decree', 'field', 0, None, radius=12, duration=200, interval=40, effects='strength:3:0,resistance:3:0',
                  on_self=1),
                A('royal_guard', 'Royal Guard', 'summon', 1, None, entity='codegeass:britannian_soldier' if side != 'bk' else
                  'codegeass:black_knights_soldier', count=2, duration=400)]
    if role == 'scientist':
        return [A('prototype', 'Prototype Device', 'beam', 0, d, range=24, width=0.5),
                A('field_test', 'Field Test', 'area_burst', 1, d + 6, radius=4, knockback=1.0)]
    if role == 'fighter':
        return [A('martial_arts', 'Martial Arts', 'strike', 0, d, range=3.5, knockback=1.0),
                A('evasive_roll', 'Evasive Roll', 'dash', 0, 6, distance=7, knockback=0.6),
                A('flurry', 'Flurry', 'cone', 1, d + 6, range=4, angle=90)]
    return [A('struggle', 'Struggle', 'strike', 0, max(4, d - 4), range=3.2),
            A('run', 'Run for It', 'dash', 0, 2, distance=8)]


def role_of(f, side, title):
    occ = (W.field(f, 'occupation') + ' ' + W.field(f, 'rank') + ' ' + W.field(f, 'title')).lower()
    if ROYAL_RX.search(title) or re.search(r'prince|princess|emperor|empress|royalty', occ):
        return 'royal'
    if side == 'round' or 'knight of' in occ:
        return 'round'
    if re.search(r'scientist|engineer|doctor|researcher|professor', occ):
        return 'scientist'
    if re.search(r'general|commander|captain|colonel|major|officer|lieutenant|admiral|leader|margrave|lord', occ):
        return 'officer'
    if re.search(r'soldier|pilot|private|sergeant|agent|assassin|military|terrorist|guard|knight', occ):
        return 'soldier'
    if re.search(r'martial|fighter|ninja|bodyguard', occ):
        return 'fighter'
    return 'civilian'


GRADE = {'royal': 4, 'round': 7, 'officer': 5, 'soldier': 3, 'scientist': 3, 'fighter': 4, 'civilian': 1}


def build(existing_titles, existing_ids, frame_titles):
    """Returns roster entries for every character page not in `existing_titles`."""
    p, ib, _ = W.pages()
    out = []
    used = set(existing_ids)
    frames = {t.lower(): t for t in frame_titles}
    for title in sorted(ib):
        v = ib[title]
        if v['template'] not in ('Character', 'Character V2') or title in existing_titles or '/' in title or '(' in title:
            continue
        f = v['fields']
        text = p[title]['text'] if title in p else ''
        cid = W.slug(title.replace('ō', 'o').replace('é', 'e'))
        if not cid or cid in used:
            cid = (cid or 'cg') + '_cg'
        if cid in used:
            continue
        used.add(cid)
        s = W.seed(cid)
        alleg = (W.field(f, 'allegiance') + ' ' + W.field(f, 'occupation')).lower()
        side = 'civil'
        for rx, k in SIDE:
            if re.search(rx, alleg):
                side = k
                break
        faction, outfit, jacket, trim, weapon, tag, spawn = SIDE_STYLE[side]
        role = role_of(f, side, title)
        grade = GRADE[role] + (s % 2)
        if role == 'royal':
            outfit, jacket, trim = 'royal', ['#F0ECE2', '#5A2A70', '#2A3A6A', '#8A1A2A'][s % 4], '#C8A040'
            weapon = 'officer_pistol'
        elif role == 'scientist':
            outfit, weapon = 'lab', None
        elif role == 'civilian' and side == 'civil':
            weapon = None
        elif role == 'officer' and weapon in ('britannian_rifle', 'black_knights_rifle'):
            weapon = 'officer_pistol'
        female = W.field(f, 'gender').lower().startswith('f')
        if female and outfit in ('suit',):
            outfit = 'dress'
        hair = colour(W.field(f, 'hair'), ['#1C1C22', '#5A3A22', '#E8D27A', '#8A3A1E'][s % 4])
        eyes = colour(W.field(f, 'eye'), '#3A2A1A')
        skin = SKINS.get((re.findall(r'[a-z]+', W.field(f, 'skin').lower()) or ['fair'])[0], '#F2D2B6')
        style = (['long', 'ponytail', 'bob', 'long'] if female else ['short', 'spiky', 'short', 'long'])[s % 4]
        spec = dict(outfit=outfit, jacket=jacket, trim=trim, top=jacket, bottom='#2A2A34', hair=hair, eyes=eyes, skin=skin, style=style,
                    dress=['#E8A8CC', '#3A5A8A', '#F2F0EA', '#6A2A4A'][s % 4], skirt=female, suit='#F2F2F4', accent=trim,
                    tie=['#8A1A2A', '#2A4AA0', '#2A2A2E'][s % 3])
        if side in ('round', 'royal') or role == 'royal':
            spec['cape'] = ['#2A2A6A', '#7A1A2A', '#2A5A3A', '#4A2A6A'][s % 4]
        # ------------------------------------------------------------- abilities
        abl = kit_for(side, role, grade)
        ab_text = W.strip(W.section(text, 'Abilities') or '')
        geass_text = W.strip(W.section(text, 'Geass', level=3) or '') or (ab_text if re.search(r'\bGeass\b', ab_text) else '')
        has_geass = bool(geass_text) and re.search(r'\b(his|her|their|a|the) Geass\b|Geass (?:allows|grants|gives|lets|enables)', geass_text)
        code = 'Code of Immortality' in v.get('cats', []) or bool(re.search(r'Code[- ](?:holder|bearer)|an immortal (?:man|woman|being|witch|girl|boy)',
                                                                            W.strip(text)[:4000], re.I))
        tags = [tag]
        if has_geass:
            beh, params, gname = geass_of(geass_text)
            abl.insert(0, A('geass', gname, beh, 0, None if beh != 'mark' else 8 + grade * 2, **params))
            tags.append('codegeass/geass')
            spec['geass'] = ['left', 'right', 'both'][s % 3]
            grade += 2
        if code:
            abl.insert(0, A('code', 'The Code', 'codegeass:code', 0, None, lives=2, duration=2400, regen=1))
            spec['sigil'] = True
            grade += 2
        # ------------------------------------------------------------- Knightmare
        pilot = None
        for link in re.findall(r'\[\[([^\]|#]+)', f.get('knightmare') or ''):
            t = frames.get(link.strip().lower())
            if t:
                pilot = (t, 0.5, None)
                break
        if pilot:
            abl.append(A('eject', 'Emergency Ejection', 'dash', 1, 4, distance=12))
        abl[-1]['ultimate'] = abl[-1]['ultimate'] or len(abl) > 3
        intro = W.strip(re.sub(r'(?s)^.*?\n(?=\'\'\'|[A-Z])', '', text.split('==')[0]))[:400]
        desc = (re.split(r'(?<=\.)\s', intro)[0] if intro else title)[:240]
        hp = 40 + grade * 16
        boss = grade >= 8
        stages = {'royal': ('Noble', 'Royal Authority'), 'round': ('Knight', 'Knight of the Round', 'Full Power'),
                  'officer': ('Officer', 'Commander'), 'soldier': ('Recruit', 'Veteran'), 'scientist': ('Researcher', 'Breakthrough'),
                  'fighter': ('Fighter', 'Master'), 'civilian': ('Civilian', 'Resolve')}[role]
        if has_geass:
            stages = ('Contractor', 'Geass', 'Runaway Geass')
        out.append(dict(id=cid, name=title, faction=faction, grade=min(10, grade), health=hp, attack=3 + grade, armor=2 + grade // 2,
                        speed=round(0.27 + (s % 5) * 0.01, 3), weapon=weapon, skin=spec, abilities=abl, palette=(jacket, trim),
                        stages=stages, title=title, boss=boss, spawn=dict(where=spawn, weight=1) if spawn and faction == 'hostile' and grade <= 5 else None,
                        desc=desc, held=weapon is not None, tags=tuple(tags), slim=female, scale=1.0, wiki=title, pilot=pilot, immortal=code,
                        forms=[]))
    return out
