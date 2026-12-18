"""Turns the Bleach wiki pages (wiki/pages.json, wiki/infobox.json) into roster entries, evolving
weapons and Hollow rigs, for every character the hand-built roster does not already cover.

Everything a character gets comes from their page: race and rank (outfit, stats), hair and eye
colour (skin), release names (weapon stages), and the techniques listed under Powers & Abilities
(abilities, sorted into the stage they belong to).
"""
import json
import math
import os
import re
import unicodedata
import zlib

from models import Model
from rigs import Rig, mask_face, hollow_hole
import zanpakuto as Z
from roster import A

WIKI = os.path.join(os.path.dirname(__file__), '..', 'wiki')


def seed(s):
    return zlib.crc32(s.encode())


def fold(s):
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return s.replace('ß', 'ss')


def slug(title):
    t = fold(title).lower()
    t = t.replace('(zanpakuto spirit)', 'spirit').replace('(hollow)', 'hollow')
    t = re.sub(r"[^a-z0-9]+", '_', t).strip('_')
    return t


def norm_name(n):
    n = fold(n).lower().replace('"', '').replace("'", '')
    n = n.replace('ou', 'o').replace('uu', 'u')
    return ' '.join(sorted(w for w in re.split(r'[^a-z]+', n) if w and w not in ('chad',)))


def strip(s):
    s = re.sub(r'<ref[^>]*/>', '', s)
    s = re.sub(r'<ref[^>]*>.*?</ref>', '', s, flags=re.S)
    s = re.sub(r'\{\{translation\|([^|}]*)\|[^}]*\}\}', r'\1', s)
    s = re.sub(r'\{\{[Ww]\|([^|}]*)\}\}', r'\1', s)
    s = re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]', r'\1', s)
    s = re.sub(r"'''?", '', s)
    s = re.sub(r'<[^>]+>', '', s)
    for _ in range(3):
        s = re.sub(r'\{\{[^{}]*\}\}', '', s)
    return s.strip(' ,:;*')


# ------------------------------------------------------------------------------- colours
COLOURS = {
    'black': '#1C1C22', 'dark': '#2A2430', 'white': '#F2F2F4', 'silver': '#D8DCE4', 'grey': '#8A8A92', 'gray': '#8A8A92',
    'blond': '#E8D27A', 'blonde': '#E8D27A', 'golden': '#E8C040', 'gold': '#E8C040', 'yellow': '#E8D040',
    'orange': '#F07A1E', 'red': '#C8202C', 'crimson': '#9A1020', 'scarlet': '#D02020', 'pink': '#E890B0',
    'magenta': '#C83A8A', 'purple': '#6A3A9A', 'violet': '#7A4AC8', 'lavender': '#A890D8', 'blue': '#3A6AD0',
    'navy': '#1E2A5A', 'cyan': '#3AB8D8', 'teal': '#2E9AA0', 'turquoise': '#3AC8C0', 'green': '#2E8A4A',
    'brown': '#5A3A22', 'chestnut': '#6A3A1A', 'auburn': '#8A3A1E', 'ginger': '#D06A22', 'tan': '#C8A070',
    'brunette': '#4A2E1A', 'light-brown': '#8A6A4A', 'dark-brown': '#3A2414', 'light': '#D8D0C0', 'aqua': '#3AC8D8',
}


def colour_near(text, noun):
    """Finds the colour word right before 'hair'/'eyes' etc."""
    for m in re.finditer(r'((?:[A-Za-z-]+[ ,]+){0,4})' + noun, text):
        words = re.split(r'[ ,]+', m.group(1).lower().replace('-coloured', '').replace('-colored', ''))
        for w_ in reversed(words):
            w_ = w_.strip('-')
            if w_ in COLOURS:
                return COLOURS[w_]
            for k in COLOURS:
                if w_.endswith(k) and len(k) > 3:
                    return COLOURS[k]
    return None


def section(text, *names):
    for n in names:
        m = re.search(r'\n==\s*' + re.escape(n) + r'\s*==\s*\n', text)
        if m:
            nxt = re.search(r'\n==[^=]', text[m.end():])
            return text[m.end(): m.end() + (nxt.start() if nxt else len(text))]
    return ''


# ------------------------------------------------------------------------------- techniques
TRAIT = re.compile(r'(spiritual power|reiryoku|strength|durability|endurance|speed|reflexes|intellect|intelligence|'
                   r'expert|master|mastery|practitioner|swordsman|swordsmanship|combatant|specialist|proficient|'
                   r'expertise|genius|tactician|perception|sense|senses|stamina|agility|skill|skills|immense|enhanced|'
                   r'keen|high|great|longevity|knowledge|healer|marksman|marksmanship|leadership|vitality)', re.I)
TRAIT_END = re.compile(r'(expert|master|mastery|practitioner|awareness|proficiency|proficient|specialist|combatant|intellect|intelligence|swordsman|swordsmanship|marksman|marksmanship|strength|durability|endurance|speed|reflexes|spiritual power|perception|longevity|manipulation|sensing|reiatsu|expertise|skill|skills|agility|stamina|vitality|tactician|genius|knowledge)s?$|^(immense|enhanced|high|great|vast|keen|master|expert|skilled|average|incredible|tremendous|considerable|monstrous)\b')
SKIP = re.compile(r'^(shikai|bankai|shikai special ability|bankai special ability|resurrecci[oó]n|resurrección special ability|'
                  r'segunda etapa|quincy: vollst[aä]ndig|vollst[aä]ndig|zanpakut[oō]|spirit weapon|schrift|fullbring|'
                  r'hollow form|arrancar form|weakness|weaknesses|note|trivia)$', re.I)

KEYS = [  # (regex on name+description, behaviour, extra params)
    (r'hollow mask|hollowfi|zombie|form$|release$|armou?r', 'self', {'self_effects': 'strength:12:1,resistance:12:1'}),
    (r'heal|restor|regenerat|recover|cure|revers', 'self', {'heal': 40}),
    (r'barrier|shield|wall|defen[cs]e|block|protect|danku|negaci', 'infinity', {}),
    (r'shunpo|sonido|hirenkyaku|flash step|bringer light|teleport|vanish|blink|instant|flight|fly', 'blink', {}),
    (r'cero|beam|\bray\b|laser|lance|byakurai|\blight\b', 'beam', {}),
    (r'ice|frost|freez|snow|cold', 'construct', {'shape': 'spikes', 'block': 'minecraft:packed_ice', 'freeze_seconds': 5}),
    (r'fire|flame|burn|heat|blaze|ash|magma|lava', 'eruption', {'fire_seconds': 5}),
    (r'lightning|thunder|electric|spark|volt', 'projectile', {'effects': 'slowness:3:1'}),
    (r'poison|toxin|venom|gas|acid|rot|decay', 'field', {'effects': 'poison:6:1'}),
    (r'explo|bomb|blast|burst|detonat', 'area_burst', {'explode': 2}),
    (r'summon|creat\w* (?:a |an )?(?:army|beast|creature)|call|minion|clone|dog|wolf|bird', 'summon', {'entity': 'minecraft:wolf', 'count': 3}),
    (r'illusion|hypno|decei|mirror|invert|confus|swap', 'swap', {'effects': 'nausea:5:0'}),
    (r'gravit|pull|absorb|drain|devour|suck|steal', 'pull', {'lifesteal': 0.5}),
    (r'wind|storm|tornado|cyclone|whirl|vortex|spin', 'vortex', {}),
    (r'arrow|pfeil|shot|shoot|bullet|bala|projectil|throw|missile|needle', 'projectile', {}),
    (r'barrage|rain|storm|multiple|volley|countless|hundred|thousand', 'barrage', {'count': 8}),
    (r'bind|seal|trap|paralys|immobil|restrain|stop|freeze', 'freeze_frame', {}),
    (r'punch|fist|kick|strike|blow|smash|hakuda', 'strike', {}),
    (r'slam|crash|quake|earth|ground|stomp|shatter', 'slam', {}),
    (r'domain|field|area|zone|realm|world', 'field', {}),
    (r'slash|cut|blade|sword|getsuga|edge|cleave|sever', 'slash', {}),
    (r'mask|hollowf|transform|enhanc|power|boost|form|mode|armor|armour', 'self', {'self_effects': 'strength:12:1,resistance:12:1'}),
]


def behaviour(name, desc):
    text = (name + ' ' + desc[:300]).lower()
    for rx, beh, extra in KEYS:
        if re.search(rx, name.lower()):
            return beh, dict(extra)
    for rx, beh, extra in KEYS:
        if re.search(rx, text):
            return beh, dict(extra)
    return 'slash', {}


STAGE_RX = [
    (re.compile(r'bankai|segunda etapa|vollst[aä]ndig|letzt|final form|true form|shinuchi|second release|full release', re.I), 2),
    (re.compile(r'shikai|resurrecci|schrift|spirit weapon|fullbring|released|release|hollow form|mask', re.I), 1),
]


def techniques(text):
    """Return [(stage, name, description)] from the Powers & Abilities sections."""
    body = section(text, 'Powers & Abilities', 'Powers and Abilities', 'Abilities') + '\n' + \
        section(text, 'Former Powers & Abilities')
    if not body:
        return []
    out = []
    stage = 0
    for raw in body.split('\n'):
        line = raw.strip()
        hm = re.match(r'^(=+)\s*(.+?)\s*=+$', line)
        if hm:
            h = strip(hm.group(2))
            stage = 0
            for rx, st in STAGE_RX:
                if rx.search(h):
                    stage = st; break
            continue
        m = re.match(r"^([:*#]*)\s*'''+(.+?)'''+\s*:?\s*(.*)$", line)
        if not m:
            continue
        name = strip(m.group(2)).strip(" '")
        desc = strip(m.group(3))
        depth = len(m.group(1))
        lname = name.lower()
        for rx, st in STAGE_RX:
            if rx.search(lname) and len(name) < 40:
                stage = max(stage, st) if depth else st
                break
        if SKIP.match(lname) or len(name) < 3 or len(name) > 48:
            continue
        if re.search(r'special ability|zanpakut|^bankai|^shikai|^resurrec', lname):
            continue
        if depth == 0 and TRAIT.search(lname) and not re.search(r'shunpo|sonido|hirenkyaku|kid[oō]|cero|bala', lname):
            continue
        if TRAIT_END.search(lname):
            continue
        name = re.sub(r'\s*\(.*?\)\s*', ' ', name).strip()
        if not name or name.lower() in (n.lower() for _, n, _ in out):
            continue
        out.append((stage, name, desc))
    return out


def release_names(f):
    def clean(v):
        v = (v or '').strip()
        if not v or v.lower() in ('unknown', 'none', 'n/a', '-', 'unnamed', 'none known'):
            return None
        v = re.split(r'[,(;]| / ', v)[0].strip(' "\'')
        return v[:40] if v else None
    return {k: clean(f.get(k)) for k in ('shikai', 'bankai', 'resurrección', 'vollstandig', 'spirit weapon', 'fullbring', 'shinuchi')}


# ------------------------------------------------------------------------------- weapon models
ARCH = [
    ('trident', r'trident|three-pronged|fork'), ('scythe', r'scythe|sickle|kama'), ('spear', r'spear|lance|naginata|halberd|pike|yari'),
    ('whip', r'whip|chain|segment|lash|rope|thread|string'), ('axe', r'axe|cleaver'), ('hammer', r'hammer|mace|club|maul|cudgel'),
    ('bow', r'bow|arrow|pfeil|archer'), ('gun', r'gun|pistol|rifle|cannon|revolver'), ('claw', r'claw|gauntlet|fist|glove|knuckle'),
    ('fan', r'\bfan\b|folding'), ('staff', r'staff|cane|rod|stick|wand'), ('shield', r'shield'),
    ('dagger', r'dagger|knife|kunai|tant[oō]|wakizashi|short'), ('greatsword', r'large|giant|huge|massive|broad|enormous'),
    ('ring', r'ring|chakram|wheel|disc|hoop'), ('drill', r'drill|spiral|screw'),
]


def archetype(desc, race):
    d = desc.lower()
    for name, rx in ARCH:
        if re.search(rx, d):
            return name
    return 'bow' if race == 'quincy' and 'sword' not in d else 'katana'


def mat_from(desc, default='steel'):
    d = desc.lower()
    table = [('ice', 'ice'), ('frost', 'ice'), ('fire', 'flame'), ('flame', 'flame'), ('gold', 'gold'), ('bone', 'bone'),
             ('black', 'black_steel'), ('white', 'white_steel'), ('red', 'red_steel'), ('blood', 'red_steel'),
             ('blue', 'blue_steel'), ('green', 'green_steel'), ('purple', 'purple_steel'), ('pink', 'pink_steel'),
             ('lightning', 'reishi_blue'), ('light', 'reishi_white'), ('poison', 'poison'), ('wood', 'wood'),
             ('silver', 'silver'), ('crystal', 'ice_deep'), ('shadow', 'void'), ('dark', 'void'), ('water', 'ice_deep'),
             ('sand', 'gold_dark'), ('rust', 'rusted'), ('teal', 'teal_steel')]
    for k, v in table:
        if re.search(r'\b' + k, d):
            return v
    return default


WRAPS = ['wrap_black', 'wrap_red', 'wrap_blue', 'wrap_teal', 'wrap_purple', 'wrap_green', 'wrap_brown', 'wrap_grey',
         'wrap_orange', 'wrap_pink', 'wrap_yellow', 'wrap_lavender', 'wrap_white', 'wrap_crimson']
GUARDS = ['round', 'square', 'oval', 'cross', 'flower', 'bar', 'manji']
GMATS = ['gold', 'silver', 'iron', 'bronze', 'gold_dark', 'black_steel']


def build_weapon(name, arch, mat, stage, s, race):
    """One stage of a wiki weapon, built with the modelling kit. `s` seeds the details so every
    weapon is different (wrap colour, guard, proportions); stage grows and ornaments it."""
    m = Model(slug(name) + f'_{stage}')
    wrap = WRAPS[s % len(WRAPS)]
    guard = GUARDS[(s >> 4) % len(GUARDS)]
    gmat = GMATS[(s >> 8) % len(GMATS)]
    edge = {'black_steel': 'black_edge', 'red_steel': 'red_edge'}.get(mat, 'edge')
    grow = 1 + 0.18 * stage
    if stage == 0 and race in ('shinigami', 'arrancar', 'spirit', 'soul'):
        m.katana(wrap=wrap, guard=guard, guard_mat=gmat, blade_len=15 + (s % 4), pommel=gmat, size=2.6 + (s % 3) * 0.3)
        return m
    if stage == 0 and race == 'quincy':
        return Z.quincy_cross()
    if arch == 'katana' or arch == 'greatsword':
        width = (1.0 if arch == 'katana' else 2.6) * grow
        y = m.pommel(0, gmat)
        y = m.tsuka(y, 5, wrap, ends=gmat)
        y = m.tsuba(y, guard, gmat, 2.8 * grow)
        if arch == 'katana':
            m.blade(y, min(23, 16 * grow), width=width, mat=mat, edge=edge, curve=0.05)
        else:
            m.straight(y, min(23, 16 * grow), width, 0.4, mat, edge, tip=2.0, taper=0.8)
    elif arch == 'dagger':
        y = m.pommel(0, gmat); y = m.tsuka(y, 4, wrap, ends=gmat); y = m.tsuba(y, guard, gmat, 2.2)
        m.straight(y, 9 * grow, 1.2, 0.3, mat, edge, tip=1.6, taper=0.7)
    elif arch in ('spear', 'trident', 'staff'):
        m.grip = 6
        m.cbox(0, 9, 1.0, 18, 1.0, 'wood' if s % 2 else 'lacquer_black')
        m.cbox(0, 18.3, 1.6, 0.8, 1.6, gmat)
        if arch == 'spear':
            m.straight(18.7, 6 * grow, 1.4, 0.3, mat, edge, tip=2, taper=0.8)
        elif arch == 'trident':
            for dx in (-1.4, 0, 1.4):
                m.straight(18.7, (5 if dx else 6.5) * grow, 0.5, 0.3, mat, edge, tip=1.2)
            m.cbox(0, 19, 3.6, 0.6, 0.6, gmat)
        else:
            m.cbox(0, 20, 2.0, 2.0, 2.0, mat, tilt=45)
        m.ribbon(0.6, 18.3, 3, 'tassel_red' if s % 3 else 'tassel_white', dx=0.3, dy=-1.0, w=0.7)
    elif arch == 'scythe':
        m.grip = 5
        m.cbox(0, 9, 1.0, 18, 1.0, 'lacquer_black')
        for i in range(6):
            m.cbox(1 + i * 1.2, 17.5 - i * i * 0.15, 1.6, 0.8, 0.3, mat if i < 5 else edge, tilt=-(i // 2) * 22.5)
    elif arch == 'axe':
        m.grip = 5
        m.cbox(0, 8, 1.2, 16, 1.2, 'wood_dark')
        m.box(0.6, 12, -0.3, 0.6 + 4.5 * grow, 18, 0.3, mat)
        m.box(0.6 + 4.5 * grow, 11.5, -0.2, 1.4 + 4.5 * grow, 18.5, 0.2, edge)
    elif arch == 'hammer':
        m.grip = 5
        m.cbox(0, 8, 1.2, 16, 1.2, 'wood_dark')
        m.cbox(0, 17.5, 5 * grow, 3.6 * grow, 3.6, mat)
    elif arch == 'whip':
        y = m.pommel(0, gmat); y = m.tsuka(y, 5, wrap, ends=gmat); y = m.tsuba(y, guard, gmat, 2.6)
        for i in range(int(6 * grow)):
            m.cbox(0.3 * math.sin(i), y + 1.2 + i * 2.4, 1.3 - i * 0.07, 2.0, 0.35, mat)
            m.cbox(0.3 * math.sin(i) + 0.8, y + 1.7 + i * 2.4, 0.6, 0.6, 0.25, edge, tilt=-22.5)
    elif arch == 'bow':
        Z._bow(m, 7 * grow, 'quincy_blue' if mat in ('steel', 'reishi_white') else mat, wings=stage)
    elif arch == 'gun':
        m.grip = 3
        m.cbox(0, 3, 1.2, 5, 1.0, 'gun_black')
        m.cbox(2.4, 6.0, 6.0 * grow, 1.6, 1.0, 'gun_black')
        m.cbox(2.4 + 3 * grow, 6.3, 1.2, 0.8, 0.8, mat if mat != 'steel' else 'cero_blue')
    elif arch == 'claw':
        m.grip = 3
        m.cbox(0, 3, 3.0, 6, 2.4, mat if mat not in ('steel',) else 'iron')
        for i, dx in enumerate((-1.2, -0.4, 0.4, 1.2)):
            for k in range(int(3 * grow)):
                m.cbox(dx, 7 + k * 1.6, 0.45, 1.8, 0.45, 'claw' if k else edge)
    elif arch == 'fan':
        m.grip = 3
        m.cbox(0, 3, 1.0, 6, 0.6, 'lacquer_black')
        for i in range(7):
            m.cbox(-3 + i, 9 + 2 * math.sin(i / 6 * math.pi), 1.0, 6 * grow, 0.2, mat if i % 2 else 'paper', tilt=(i - 3) * 22.5 / 1.5)
    elif arch == 'shield':
        m.grip = 8
        m.cbox(0, 8, 8 * grow, 10 * grow, 0.8, mat)
        m.cbox(0, 8, 3, 3, 1.0, gmat, tilt=45)
    elif arch == 'ring':
        m.grip = 4
        m.cbox(0, 3, 1.0, 5, 1.0, wrap)
        for i in range(10):
            a = i * math.pi / 5
            m.cbox(3.5 * grow * math.cos(a), 10 + 3.5 * grow * math.sin(a), 1.6, 0.7, 0.4, mat, tilt=(i % 4) * 22.5)
    elif arch == 'drill':
        y = m.pommel(0, gmat); y = m.tsuka(y, 5, wrap, ends=gmat)
        for i in range(7):
            m.cbox(0, y + 1 + i * 2.2, 3.2 * grow - i * 0.42, 2.2, 3.2 * grow - i * 0.42, mat, tilt=(i % 2) * 45)
    if stage >= 2:                                     # Bankai / final form: spirit energy coils
        glow = {'ice': 'ice', 'flame': 'flame', 'void': 'void', 'poison': 'poison'}.get(mat, 'reishi_white')
        for i in range(6):
            m.cbox(1.8 * math.cos(i * 1.1), 9 + i * 2.6, 0.6, 1.2, 0.6, glow, tilt=(i % 4) * 22.5, cz=1.8 * math.sin(i * 1.1))
    return m


# ------------------------------------------------------------------------------- hollow rigs
HOLLOW_KIND = [('crawler', r'centipede|insect|spider|crawl|worm|caterpillar|bug|scorpion|beetle|ant\b'),
               ('serpent', r'snake|serpent|eel|tapeworm|lizard|dragon|fish|whale|leech'),
               ('flier', r'bird|bat|wing|fly|flying|crow|owl|parakeet'),
               ('beast', r'wolf|dog|lion|cat|bear|beast|tiger|boar|horse|bull|hamster|frog|toad|ape|gorilla|deer|four'),
               ('giant', r'giant|huge|menos|gillian|tower|enormous|massive|colossal')]


def hollow_rig(rid, desc, s):
    d = desc.lower()
    kind = 'biped'
    for k, rx in HOLLOW_KIND:
        if re.search(rx, d):
            kind = k; break
    body = ['hollow_black', 'hollow_grey', 'hollow_flesh', 'hollow_green', 'fur_brown', 'scale_purple', 'scale_teal', 'fur_grey'][s % 8]
    for word, matname in (('green', 'hollow_green'), ('purple', 'scale_purple'), ('brown', 'fur_brown'), ('grey', 'hollow_grey'),
                          ('gray', 'hollow_grey'), ('red', 'hollow_flesh'), ('blue', 'scale_teal'), ('black', 'hollow_black')):
        if re.search(r'\b' + word, d):
            body = matname; break
    eye = ['eye_yellow', 'eye_red', 'eye_purple'][(s >> 3) % 3]
    horns = (s >> 5) % 3 * 2
    snout = [0, 2, 4][(s >> 7) % 3]
    r = Rig(rid)
    if kind in ('biped', 'giant'):
        big = 1.0
        r.bone('hips', None, (0, 9, 0))
        r.ccube('hips', (0, 8, 0), (10, 5, 7), body)
        r.bone('torso', 'hips', (0, 6, 0), rot=[8 + s % 12, 0, 0], anim='breathe')
        r.ccube('torso', (0, -2, 0), (12 + s % 4, 14, 8 + s % 3), body)
        hollow_hole(r, 'torso', 0, -1, -4.6 - (s % 3) * 0.5, 3)
        r.bone('head', 'torso', (0, -9, -1), anim='head')
        mask_face(r, 'head', 0, -13, -2, 9, 8, 8, eye=eye, snout=snout, horns=horns)
        for side, an in ((1, 'arm_l'), (-1, 'arm_r')):
            n = 'arm_' + ('l' if side > 0 else 'r')
            r.bone(n, 'torso', (side * 7, -7, 0), anim=an, amp=0.8)
            r.ccube(n, (side * 8.5, 1, 0), (4, 16 + s % 5, 4), body)
            for k in range(3):
                r.ccube(n, (side * 8.5 - 1.4 + k * 1.4, 10.5 + s % 5, -1), (0.8, 2.6, 0.8), 'claw')
        for side, an in ((1, 'leg_l'), (-1, 'leg_r')):
            n = 'leg_' + ('l' if side > 0 else 'r')
            r.bone(n, 'hips', (side * 3, 11, 0), anim=an)
            r.ccube(n, (side * 3.2, 16, 0), (4.4, 10, 4.4), body)
            r.ccube(n, (side * 3.2, 22.5, -1), (5, 3, 6), 'bone')
        if (s >> 9) % 2:
            r.bone('tail', 'hips', (0, 9, 3.5), rot=[40, 0, 0], anim='tail')
            r.ccube('tail', (0, 9, 8), (2.5, 2.5, 9), body)
        meta = dict(width=1.0, height=2.3, scale=2.4 if kind == 'giant' else 1.0 + (s % 4) * 0.1)
        if kind == 'giant':
            meta.update(width=2.4, height=5.5)
    elif kind == 'beast':
        r.bone('body', None, (0, 9, 0), anim='breathe', amp=0.4)
        r.ccube('body', (0, 9, 0), (10 + s % 3, 9, 20 + s % 5), body)
        hollow_hole(r, 'body', 0, 10, -10.6 - (s % 5) / 2, 3)
        for i in range((s >> 2) % 5):
            r.ccube('body', (0, 3.6, -4 + i * 4), (1.2, 3, 1.2), 'bone_dark')
        r.bone('head', 'body', (0, 6, -10), anim='head')
        mask_face(r, 'head', 0, 5, -14, 8, 7, 7, eye=eye, snout=max(3, snout + 2), horns=horns)
        for (x, z, an) in ((3.6, -7, 'leg_l'), (-3.6, -7, 'leg_r'), (3.6, 7, 'leg_r'), (-3.6, 7, 'leg_l')):
            n = f'leg_{"f" if z < 0 else "b"}{"l" if x > 0 else "r"}'
            r.bone(n, 'body', (x, 12, z), anim=an, amp=0.9)
            r.ccube(n, (x, 17, z), (3.2, 10, 3.2), body)
            r.ccube(n, (x, 23, z - 0.6), (3.6, 2, 4.4), 'bone')
        r.bone('tail', 'body', (0, 6, 10), rot=[35, 0, 0], anim='tail', amp=0.6)
        r.ccube('tail', (0, 6, 14), (2.6, 2.6, 8), body)
        meta = dict(width=1.0, height=1.5, scale=1.0 + (s % 3) * 0.15)
    elif kind == 'crawler':
        r.bone('hips', None, (0, 15, 0))
        r.ccube('hips', (0, 13.5, 0), (10, 7, 7), body)
        r.bone('head', 'hips', (0, 13, -4), anim='head')
        mask_face(r, 'head', 0, 12.5, -8.5, 10, 8, 8, eye=eye, snout=snout)
        prev = 'hips'
        for i in range(3 + s % 4):
            n = f'seg{i}'
            r.bone(n, prev, (0, 14, 3.5 + i * 6.5), anim='tail', amp=0.35, phase=i * 0.6)
            r.ccube(n, (0, 13.6, 6.7 + i * 6.5), (9 - i * 0.6, 6.5 - i * 0.4, 6), body)
            prev = n
        for i in range(4 + s % 3):
            for side, an in ((1, 'leg_l'), (-1, 'leg_r')):
                n = f'leg{i}{"l" if side > 0 else "r"}'
                r.bone(n, 'hips', (side * 4.5, 15, -2 + i * 5.8), rot=[0, 0, -side * 35], anim=an if i % 2 == 0 else ('leg_r' if an == 'leg_l' else 'leg_l'), amp=0.7)
                r.ccube(n, (side * 4.5, 19, -2 + i * 5.8), (1.6, 8, 1.6), 'hollow_grey')
        meta = dict(width=1.2, height=1.1, scale=1.0 + (s % 3) * 0.2)
    elif kind == 'serpent':
        r.bone('head', None, (0, 14, -10), anim='head')
        mask_face(r, 'head', 0, 13, -14, 8, 7, 8, eye=eye, snout=max(2, snout), horns=horns)
        prev = 'head'
        for i in range(6):
            n = f'seg{i}'
            r.bone(n, prev, (0, 16 + i * 0.6, -8 + i * 6), anim='tail', amp=0.5, phase=i * 0.7)
            r.ccube(n, (0, 17 + i * 0.6, -5 + i * 6), (7 - i * 0.7, 7 - i * 0.7, 6), body)
            prev = n
        meta = dict(width=1.2, height=1.2, scale=1.0 + (s % 4) * 0.15)
    else:  # flier
        r.bone('body', None, (0, 12, 0), anim='bob', amp=0.6)
        r.ccube('body', (0, 12, 0), (6, 8, 5), body)
        r.bone('head', 'body', (0, 7, 0), anim='head')
        mask_face(r, 'head', 0, 5, -0.5, 6, 5, 5, eye=eye, teeth=True, stripe=False, horns=horns)
        for side, an in ((1, 'wing_l'), (-1, 'wing_r')):
            n = 'wing_' + ('l' if side > 0 else 'r')
            r.bone(n, 'body', (side * 3, 10, 0), anim=an, amp=1.0)
            r.ccube(n, (side * 9, 10, 1), (12, 0.4, 8), 'wing')
            r.ccube(n, (side * 9, 9.7, -2.6), (12, 0.8, 0.8), 'bone')
        meta = dict(width=0.8, height=1.0, scale=1.0 + (s % 3) * 0.2, flying=True)
    meta['kind'] = kind
    return r, meta


# ------------------------------------------------------------------------------- main build
def classify(v):
    f = v['fields']; race = (f.get('race') or '').lower(); tpl = v['template'] or ''
    if 'Zanpakutō Spirit' in tpl:
        return 'spirit'
    if 'arrancar' in race:
        return 'arrancar'
    if 'quincy' in race:
        return 'quincy'
    if 'shinigami' in race or 'Division' in tpl or tpl in ('Shinigami', 'Visored', 'Royal Guard') or f.get('shikai') or f.get('bankai'):
        return 'shinigami'
    if 'hollow' in race:
        return 'hollow'
    if 'fullbring' in race or tpl == 'Fullbringer' or f.get('fullbring'):
        return 'fullbringer'
    if 'bount' in race or tpl == 'Bount':
        return 'bount'
    if 'mod soul' in race or tpl == 'Mod Soul':
        return 'modsoul'
    if 'togabito' in race:
        return 'togabito'
    if 'human' in race:
        return 'human'
    if 'soul' in race or 'plus' in race or 'tōjū' in race or race:
        return 'soul'
    return None


EXTRA_NOBOX = {'Balgo Parks', 'Billy Banx Jr.', 'Bruno Bangnyfe', 'Ninny Spangcole', 'Gonzui'}
BASE_KITS = {
    'shinigami': [('Shunpo', 'blink', {}), ('Hado #31: Shakkaho', 'projectile', {'fire_seconds': 2}), ('Zanjutsu', 'slash', {})],
    'arrancar': [('Sonido', 'blink', {}), ('Bala', 'projectile', {}), ('Cero', 'beam', {})],
    'quincy': [('Hirenkyaku', 'blink', {}), ('Heilig Pfeil', 'projectile', {}), ('Blut Vene', 'self', {'absorption': 30})],
    'fullbringer': [('Bringer Light', 'blink', {}), ('Fullbring Strike', 'strike', {})],
    'bount': [('Doll Strike', 'projectile', {}), ('Soul Absorption', 'pull', {'lifesteal': 0.6})],
    'modsoul': [('Enhanced Leap', 'dash', {}), ('Mod Soul Kick', 'strike', {})],
    'human': [('Spirit Awareness', 'self', {'self_effects': 'speed:8:0'}), ('Desperate Punch', 'strike', {})],
    'soul': [('Spirit Strike', 'strike', {}), ('Reiatsu Flare', 'area_burst', {})],
    'spirit': [('Spirit Form', 'self', {'self_effects': 'strength:10:1'}), ('Spirit Blade', 'slash', {})],
    'togabito': [('Kushanada Chains', 'pull', {}), ('Hellfire', 'eruption', {'fire_seconds': 5})],
    'hollow': [('Devour', 'strike', {}), ('Cero', 'beam', {})],
}


def rank(v, kind):
    f = v['fields']; pos = (f.get('position', '') + ' ' + f.get('epithet', '') + ' ' + f.get('occupation', '') + ' ' + (v['template'] or '')).lower()
    cats = ' '.join(v['cats']).lower()
    if 'soul king' in pos or 'royal guard' in pos or 'royal guard' in cats:
        return 9
    if re.search(r'espada|captain-commander|captain|emperor|sternritter grandmaster|schutzstaffel', pos) or 'espada' in cats or 'captains' in cats:
        return 8 if not re.search(r'former|lieutenant|privaron|fracci', pos) else 6
    if re.search(r'lieutenant|sternritter|vice|fracci|privaron|leader|visored', pos) or 'sternritter' in cats or 'visored' in cats:
        return 6
    if re.search(r'seat|officer|exequias|numeros|n[uú]meros', pos):
        return 4
    return {'hollow': 3, 'arrancar': 4, 'quincy': 4, 'shinigami': 3, 'fullbringer': 4, 'bount': 4, 'spirit': 6, 'togabito': 6}.get(kind, 2)


def build(existing_names, existing_weapons=None):
    existing_weapons = existing_weapons or {}
    pages = json.load(open(os.path.join(WIKI, 'pages.json')))
    ib = json.load(open(os.path.join(WIKI, 'infobox.json')))
    chars, weapons, hollows = [], [], []
    seen = set(existing_names)
    for title in sorted(ib):
        v = ib[title]
        if v['template'] is None and title not in EXTRA_NOBOX:
            continue
        kind = classify(v) or ('human' if title in EXTRA_NOBOX else None)
        if not kind:
            continue
        if title.startswith('List of') or 'Unnamed' in title or 'Guardians' in title:
            continue
        name = v['fields'].get('name') or v['fields'].get('title') or title
        name = re.sub(r'\s*\(.*?\)', '', strip(name)).strip() or title
        if kind == 'spirit':
            name = re.sub(r'\s*\(.*?\)', '', title) + ' (Spirit)'
        nn = norm_name(name if kind != 'spirit' else title)
        if nn in seen or norm_name(title) in seen:
            continue
        seen.add(nn)
        cid = slug(title)
        text = pages[title]['text']
        f = v['fields']
        s = seed(cid)
        app = strip(section(text, 'Appearance'))[:3000]
        intro = strip(re.sub(r'^.*?\}\}\s*\n(?=\{\{translation|\'\'\')', '', text[:6000], flags=re.S))[:600]
        grade = rank(v, kind)
        rel = release_names(f)
        techs = techniques(text)
        female = (f.get('gender', '').lower().startswith('f'))
        desc = re.sub(r'\s+', ' ', intro.split('\n')[0])[:300] if intro else name
        # ---------------------------------------------------------------- hollows (rigs)
        if kind == 'hollow' and not rel.get('resurrección'):
            r, meta = hollow_rig(cid, app or intro, s)
            hollows.append(dict(rig=r, meta=dict(name=name, width=meta['width'], height=meta['height'], scale=meta['scale'],
                                                  health=60 + grade * 40, attack=5 + grade * 2, armor=2 + grade, speed=0.3,
                                                  grade=grade, flying=meta.get('flying', False), boss=grade >= 5,
                                                  spawn={'where': 'dark' if grade >= 4 else 'plains', 'weight': max(1, 6 - grade)},
                                                  primary='#18161C', secondary='#EEE8D8'),
                                techs=techs, desc=desc))
            continue
        # ---------------------------------------------------------------- weapon & stages
        stages = []
        if kind in ('shinigami', 'spirit'):
            if rel['shikai'] or rel['bankai']:
                stages = [('sealed', 'Sealed'), ('shikai', 'Shikai')] + ([('bankai', 'Bankai')] if rel['bankai'] else [])
        elif kind == 'arrancar':
            stages = [('sealed', 'Sealed'), ('resurreccion', 'Resurreccion')]
            if re.search(r'segunda etapa', text, re.I):
                stages.append(('segunda', 'Segunda Etapa'))
        elif kind == 'quincy':
            stages = [('sealed', 'Quincy Cross'), ('weapon', 'Spirit Weapon')]
            if rel['vollstandig']:
                stages.append(('vollstandig', 'Vollstandig'))
        elif kind == 'fullbringer' and rel['fullbring']:
            stages = [('base', 'Base'), ('fullbring', 'Fullbring')]
        wid = None
        if kind == 'spirit':
            base = norm_name(re.sub(r'\s*\(.*?\)', '', title))
            if base in existing_weapons:
                wid, stages = existing_weapons[base], []
        if stages:
            wid = cid + '_weapon'
            wname = (rel['shikai'] or rel['resurrección'] or rel['spirit weapon'] or rel['fullbring'] or (name + "'s Weapon"))
            wname = re.sub(r'\s+', ' ', wname)
            sh_desc = ''
            m = re.search(r"'''\[\[(?:Shikai|Resurrección|Spirit Weapon|Fullbring)[^\n]*", text)
            if m:
                sh_desc = strip(m.group(0))[:600]
            arch = archetype(sh_desc + ' ' + wname, kind)
            mat = mat_from(sh_desc)
            stage_defs = []
            for i, (sid, sname) in enumerate(stages):
                label = {'sealed': f'{wname} (Sealed)' if kind != 'quincy' else 'Quincy Cross',
                         'shikai': f'{wname} (Shikai)', 'bankai': f'{rel["bankai"] or wname} (Bankai)',
                         'resurreccion': f'{rel["resurrección"] or wname} (Resurreccion)', 'segunda': f'{wname} (Segunda Etapa)',
                         'weapon': f'{rel["spirit weapon"] or wname}', 'vollstandig': f'{rel["vollstandig"] or "Vollstandig"} (Vollstandig)',
                         'base': f'{wname} (Dormant)', 'fullbring': f'{wname} (Fullbring)'}[sid]
                dmg = round(4 + grade * 0.8 + i * (2 + grade * 0.5), 1)
                stage_defs.append(Z.S(sid, label, (lambda a=arch, mt=mat, st=i, wn=wname, sd=s, k=kind: build_weapon(wn, a, mt, st, sd, k)),
                                      dmg, -2.4 + 0.2 * i, 0.5 * i, [1.0, 0.65, 0.35][i],
                                      None if i == 0 else f'{["", "Release", "Final release"][i]}: {label}!',
                                      ['common', 'rare', 'epic'][i]))
            effect = {'construct': 'freeze', 'eruption': 'flame', 'field': 'festering', 'projectile': 'slash', 'beam': 'slash',
                      'pull': 'chain', 'vortex': 'cloud', 'swap': 'nullify'}.get(behaviour(sh_desc, sh_desc)[0], 'simple')
            weapons.append(dict(id=wid, name=wname, owner=cid, effect=effect, stages=stage_defs))
        # ---------------------------------------------------------------- abilities
        kit = BASE_KITS.get(kind, BASE_KITS['soul'])
        abilities = []
        used = set()
        for nm, beh, extra in kit:
            aid = slug(nm)
            used.add(aid)
            abilities.append(A(aid, nm, beh, 0, None if beh == 'self' else round(8 + grade * 2.5, 1), **extra))
        nst = max(1, len(stages))
        per_stage = {0: 2, 1: 4, 2: 4}
        count = {0: 0, 1: 0, 2: 0}
        for st, nm, d in techs:
            st = min(st, nst - 1) if stages else 0
            if count[st] >= per_stage[st]:
                continue
            aid = slug(nm)[:40]
            if not aid or aid in used:
                continue
            used.add(aid)
            beh, extra = behaviour(nm, d)
            base = 10 + grade * 3
            dmg = None if beh in ('self', 'infinity', 'summon') else round(base * [1.0, 1.7, 2.6][st], 1)
            if beh == 'self' and 'heal' not in extra and 'self_effects' not in extra:
                extra['self_effects'] = 'strength:10:1'
            abilities.append(A(aid, nm[:48], beh, st, dmg, **extra))
            count[st] += 1
        if stages:   # every release stage needs at least one ability to evolve the weapon
            for st in range(1, nst):
                if not any(a['stage'] == st for a in abilities):
                    nm = f'{stages[st][1]}: Released Strike'
                    abilities.append(A(slug(nm), nm, 'slash' if st == 1 else 'beam', st, round((10 + grade * 3) * (1.6 + st * 0.8), 1)))
        top = max(a['stage'] for a in abilities)
        last = [a for a in abilities if a['stage'] == top and a['behavior'] not in ('blink',)]
        if last:
            last[-1]['ultimate'] = True
        # ---------------------------------------------------------------- skin
        hair = colour_near(app, 'hair') or ['#1C1C22', '#5A3A22', '#E8D27A', '#8A8A92'][s % 4]
        eyes = colour_near(app, 'eyes') or '#3A2A1A'
        style = 'long' if (re.search(r'long[^.]{0,30}hair', app, re.I) or (female and s % 3 == 0)) else \
            'bald' if re.search(r'\bbald\b', app, re.I) else \
            'spiky' if re.search(r'spik', app, re.I) else \
            'ponytail' if re.search(r'ponytail|tied', app, re.I) else \
            'bob' if female else ['short', 'bangs', 'spiky'][s % 3]
        skin_tone = '#7A4E32' if re.search(r'dark[- ]skin|dark complexion|tanned|tan skin', app, re.I) else \
            '#F4F4F4' if re.search(r'pale|white skin', app, re.I) else '#F2D2B6'
        pos = (f.get('position', '') + ' ' + f.get('occupation', '')).lower()
        if kind == 'shinigami':
            outfit = 'captain' if re.search(r'(?<!vice-)captain(?! of the kid)', pos) and 'former' not in pos else \
                ('lieutenant' if 'lieutenant' in pos else 'shinigami')
            spec = dict(outfit=outfit)
        elif kind == 'arrancar':
            spec = dict(outfit='arrancar', mask=['jaw', 'helmet', 'lower', 'teeth', 'horn', 'crown', 'glasses_frag'][s % 7], open=bool(s % 2))
        elif kind == 'quincy':
            spec = dict(outfit='quincy')
        elif kind in ('spirit', 'togabito'):
            spec = dict(outfit='casual', top=['#3A2A5A', '#8E1420', '#2E4A3A', '#1C1C22', '#E8E4D8'][s % 5],
                        bottom=['#1C1C22', '#3A3A44', '#5A3A22'][s % 3], sleeve='9')
        else:
            spec = dict(outfit='student' if re.search(r'student|school', pos + app.lower()) else 'casual',
                        top=['#C8202C', '#3A6AD0', '#E8E4D8', '#2E8A4A', '#1C1C22', '#E8A040'][s % 6],
                        bottom=['#2A3A5A', '#1C1C22', '#5A3A22'][s % 3], sleeve=str(4 + s % 6))
        spec.update(hair=hair, eyes=eyes, style=style, skin=skin_tone)
        if re.search(r'glasses|spectacles', app, re.I):
            spec['glasses'] = True
        if re.search(r'eyepatch|eye patch', app, re.I):
            spec['eyepatch'] = True
        if re.search(r'beard', app, re.I):
            spec['beard'] = hair
        faction = 'hostile' if kind in ('arrancar', 'togabito', 'hollow') or \
            re.search(r'wandenreich|aizen|espada|bount|xcution|dark ones|kariya', (f.get('affiliation', '') + f.get('previous affiliation', '')).lower()) \
            else 'ally'
        if kind == 'quincy' and not re.search(r'wandenreich', (f.get('affiliation', '') + f.get('previous affiliation', '') + ' '.join(v['cats'])).lower()):
            faction = 'ally'
        palette = (hair, '#F0F0F0' if kind != 'arrancar' else '#E01020')
        tags = ('bleach/arrancar',) if kind == 'arrancar' else ()
        stage_names = [sn for _, sn in stages] or ['Trial', 'Awakening', 'Mastery'][:top + 1]
        if not stages and top == 0:
            stage_names = ['Trial']
        chars.append(dict(id=cid, name=name, faction=faction, grade=grade, health=40 + grade * 45, attack=4 + grade * 1.6,
                          armor=2 + grade, speed=0.32 + (0.04 if kind in ('arrancar', 'quincy') else 0), weapon=wid, skin=spec,
                          abilities=abilities, palette=palette, title=name, boss=grade >= 7 and faction == 'hostile',
                          spawn=dict(where='dark' if faction == 'hostile' else 'plains', weight=1 if grade >= 6 else 2) if grade < 9 else None,
                          stages=tuple(stage_names), desc=desc, held=bool(wid), tags=tags, slim=female, wiki=title, kind=kind))
    return chars, weapons, hollows
