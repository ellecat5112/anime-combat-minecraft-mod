"""Turns the One Piece wiki dump (tools/onepiece/wiki) into roster entries and weapons for every
character the hand-built roster does not already cover: canon, anime-only, film, special, novel
and game characters alike.

Everything a character gets comes from their page: race and affiliation (outfit, side, spawn
place), bounty and rank (grade and stats), their Devil Fruit and its techniques (abilities, and for
a Zoan the Hybrid and Beast forms), the fighting styles that list them as a user, the Haki they use
(Armament, Observation, Supreme King), the Six Powers, the weapons they carry (from the weapon
categories and every Weapon Box page that names them as owner) and the hair colour and features in
their appearance section (skin).
"""
import re

import wikitext as W
from powers import A, behaviour, damage_for, haki, SIX_POWERS, FISHMAN_KARATE, ARCHETYPES
import fruits as FR

EXCLUDE_CATS = {'Mentioned Only Characters', 'Non-Canon Mentioned Only Characters', 'Multiple Characters Articles',
                'Non-Canon Multiple Characters Articles', 'Mentioned Only Frontier Agents'}

COLOURS = {
    'black': '#1C1C22', 'dark': '#2A2430', 'white': '#F2F2F4', 'silver': '#D8DCE4', 'grey': '#8A8A92', 'gray': '#8A8A92',
    'blond': '#E8D27A', 'blonde': '#E8D27A', 'golden': '#E8C040', 'gold': '#E8C040', 'yellow': '#E8D040', 'amber': '#E8A020',
    'orange': '#F07A1E', 'red': '#C8202C', 'crimson': '#9A1020', 'scarlet': '#D02020', 'pink': '#E890B0', 'magenta': '#C83A8A',
    'purple': '#6A3A9A', 'violet': '#7A4AC8', 'lavender': '#A890D8', 'blue': '#3A6AD0', 'navy': '#1E2A5A', 'cyan': '#3AB8D8',
    'teal': '#2E9AA0', 'turquoise': '#3AC8C0', 'green': '#2E8A4A', 'emerald': '#2E9A4A', 'brown': '#5A3A22', 'chestnut': '#6A3A1A',
    'auburn': '#8A3A1E', 'ginger': '#D06A22', 'tan': '#C8A070', 'hazel': '#8A6A3A', 'aqua': '#3AC8D8', 'maroon': '#6A1A2A',
    'platinum': '#E8E4D8', 'beige': '#D8C8A8', 'olive': '#6A7A3A', 'mint': '#8AE0B0', 'indigo': '#3A2A8A', 'peach': '#F0B890',
}


def colour_near(text, word, default):
    """The colour named right before `word` ("spiky black hair", "her long pink hair")."""
    for m in re.finditer(r'((?:[a-z-]+\s+){1,4})' + word, text.lower()):
        for w in reversed(re.split(r'[^a-z]+', m.group(1))):
            if w in COLOURS:
                return COLOURS[w]
    return default


# ------------------------------------------------------------------------------- classification
def race_of(cats):
    c = set(cats)
    for k, r in (('Giants', 'giant'), ('Fish-Men', 'fishman'), ('Non-Canon Fish-Men', 'fishman'), ('Merfolk', 'merfolk'),
                 ('Mink Tribe', 'mink'), ('Dwarves', 'dwarf'), ('Lunarians', 'lunarian'), ('Longarms', 'longarm'), ('Longlegs', 'longleg'),
                 ('Cyborgs', 'cyborg'), ('Toys', 'toy'), ('Animals', 'animal'), ('Non-Canon Animals', 'animal'), ('Skypieans', 'sky'),
                 ('Sky Island Natives', 'sky'), ('Human Hybrids', 'hybrid'), ('Living Weapons', 'cyborg')):
        if k in c:
            return r
    if any(x.endswith('Fish-Men') for x in c) or any('Merfolk' in x for x in c):
        return 'fishman'
    if any('Animals' in x or 'Pets' in x for x in c) and not any('Humans' in x for x in c):
        return 'animal'
    return 'human'


TITLES = [  # (regex over occupation + affiliation + epithet, grade)
    (r'pirate king|\bim\b|nerona imu|five elders|gorosei', 10),
    (r'four emperors|emperor|yonko|fleet admiral|supreme commander of the revolutionary', 9),
    (r'\badmiral\b|rocks pirates|god knights?|knights of god', 9),
    (r'seven warlords|warlord|vice admiral|all-star|calamit|sweet commander|commander of the revolutionary|chief of staff|cp0', 8),
    (r'worst generation|super rookie|first mate|division commander|headliner|tobiroppo|sweet general|officer agent|cp9|rear admiral', 7),
    (r'commodore|captain\b|commander|shinuchi|minister|general\b|samurai|swordsman|cipher pol', 5),
]


def grade_of(title, f, cats, race):
    txt = ' '.join(W.field(f, k) for k in ('occupation', 'affiliation', 'epithet')).lower()
    bounty = W.number(re.split(r',\s*(?=\d)|<br|;', f.get('bounty', '') or '0')[0])
    g = 2
    for rx, gr in TITLES:
        if re.search(rx, txt):
            g = max(g, gr)
            break
    if bounty >= 3e9:
        g = max(g, 9)
    elif bounty >= 1e9:
        g = max(g, 8)
    elif bounty >= 3e8:
        g = max(g, 7)
    elif bounty >= 1e8:
        g = max(g, 6)
    elif bounty >= 3e7:
        g = max(g, 5)
    elif bounty >= 5e6:
        g = max(g, 4)
    elif bounty > 0:
        g = max(g, 3)
    c = set(cats)
    if 'Supreme King Haki Users' in c:
        g = max(g, 8)
    elif 'Armament Haki Users' in c or 'Observation Haki Users' in c:
        g = max(g, 5)
    if any('Devil Fruit Users' in x for x in c) or f.get('dfname'):
        g = max(g, 4)
    if race == 'giant':
        g = max(g, 5)
    if 'Children' in c or 'Non-Canon Children' in c:
        g = min(g, 3)
    if race == 'animal':
        g = min(max(g, 2), 7)
    return min(g, 10)


ALLY = r'straw hat|heart pirates|red hair|whitebeard|sun pirates|revolutionary|kouzuki|nine red scabbards|mokomo|tontatta|galley-la|franky family|' \
       r'shandia|ryugu|roger pirates|ninja-pirate-mink-samurai|kuja|barto club|beautiful pirates|yonta maria|happo navy|new giant warrior|' \
       r'baratie|alabasta|arabasta|drum|sabaody|rocket man|going merry|thousand sunny|dadan|foosha|syrup|cocoyasi|zou|wano country \(|' \
       r'okobore|kozuki|spade pirates|kid pirates|on air pirates|hawkins|fire tank|bonney pirates|giant warrior|hachinosu'
HOSTILE = r'marines?\b|world government|cipher pol|cp\d|cp-0|beasts pirates|big mom pirates|charlotte family|baroque works|impel down|' \
          r'donquixote pirates|thriller bark|blackbeard|arlong|new fish-man|germa|world noble|knights of god|kurozumi|orochi|foxy pirates|' \
          r'krieg pirates|black cat pirates|buggy pirates|cross guild|gecko moria|caesar|mad treasure|seraphim|pacifista|god\'s army|' \
          r'enel|bellamy|macro pirates|wapol|vegapunk \(|neo marines|golden lion|shiki|gran tesoro|bounty hunters|fake straw hat|' \
          r'kuro|alvida|morgan|el drago|gild tesoro|douglas bullet|z\b|byrnndi world|underworld|rocks pirates|ido pirates|' \
          r'flying pirates|warlords|antagonist'


def faction_of(f, cats):
    aff = (W.field(f, 'affiliation') + ' ; ' + W.field(f, 'occupation')).lower()
    current = ';'.join(x for x in re.split(r';|,', aff) if 'former' not in x and 'defected' not in x and 'disbanded' not in x)
    a = re.search(ALLY, current)
    h = re.search(HOSTILE, current)
    if a and (not h or a.start() < h.start()):
        return 'ally'
    if h:
        return 'hostile'
    if any(c.endswith('Antagonists') and 'Former' not in c for c in cats):
        return 'hostile'
    return 'ally'


WEAPON_CATS = [  # (category word, archetype)
    ('Swordsmen', 'sword'), ('Blade Users', 'sword'), ('Dagger Users', 'dagger'), ('Pistol Users', 'gun'), ('Gunmen', 'gun'),
    ('Rifle Users', 'rifle'), ('Snipers', 'slingshot'), ('Gatling Gun Users', 'gun'), ('Bazooka Users', 'cannon'), ('Gun Barrel Users', 'cannon'),
    ('Cannon', 'cannon'), ('Trident Users', 'trident'), ('Spear Users', 'spear'), ('Lance Users', 'spear'), ('Halberd Users', 'halberd'),
    ('Axemen', 'axe'), ('Club Users', 'club'), ('Maul Users', 'club'), ('Staff Users', 'staff'), ('Whip Users', 'whip'), ('Flail Users', 'flail'),
    ('Scythe Users', 'scythe'), ('Claw Weapon Users', 'claw'), ('Fist Weapon Users', 'knuckle'), ('Shield Users', 'shield'),
    ('Archers', 'bow'), ('Shuriken Users', 'shuriken'), ('Explosive Users', 'explosive'), ('Flamethrower Users', 'flamethrower'),
    ('Dial Weapon Users', 'dial'), ('Chemical Weapon Users', 'flask'), ('Laser Weapon Users', 'laser'), ('Water Gun Users', 'gun'),
]
ARCH_KIT = {'sword': 'sword', 'dagger': 'sword', 'gun': 'gun', 'rifle': 'rifle', 'slingshot': 'gun', 'cannon': 'cannon', 'trident': 'spear',
            'spear': 'spear', 'halberd': 'spear', 'axe': 'axe', 'club': 'club', 'staff': 'staff', 'whip': 'whip', 'flail': 'club',
            'scythe': 'sword', 'claw': 'claw', 'knuckle': 'fist', 'shield': 'club', 'bow': 'bow', 'shuriken': 'gun', 'explosive': 'explosive',
            'flamethrower': 'explosive', 'dial': 'gun', 'flask': 'explosive', 'laser': 'rifle'}


def weapon_arch(cats):
    for cat, arch in WEAPON_CATS:
        if any(c == cat or c == 'Non-Canon ' + cat or c == 'One-Shot ' + cat for c in cats):
            return arch
    return None


STAGES = {'human': ('Rookie', 'Grand Line', 'New World'), 'fishman': ('Fish-Man', 'Fish-Man Karate', 'Ogi'),
          'mink': ('Mink', 'Electro', 'Sulong'), 'giant': ('Giant', 'Warrior of Elbaph', 'Legend of Elbaph'),
          'animal': ('Wild', 'Enraged', 'Rampage'), 'cyborg': ('Cyborg', 'Upgrade', 'General Mode')}

OUTFIT_DYES = ['#8E1A1A', '#2A4A8A', '#2E6A3A', '#5A3A22', '#3A2A5A', '#1C1C22', '#E8E4D8', '#D2702A', '#C83A8A', '#2E8A8E']

SPAWN_PLACE = [  # (regex over affiliation / residence / origin, spawn biome)
    (r'marine|world government|cipher|impel', 'plains'), (r'wano|onigashima|flower capital|kuri|ringo|udon|hakumai', 'mountain'),
    (r'drum|winter|sakura kingdom|punk hazard', 'frozen'), (r'alabasta|arabasta|sandy|baroque', 'badlands'),
    (r'skypiea|sky island|angel island|upper yard|birka', 'mountain'), (r'thriller bark|florian', 'dark'),
    (r'fish-man|ryugu|merfolk|sea forest|arlong', 'river'), (r'amazon lily|kuja|rusukaina|jaya|zou|mokomo|little garden|boin', 'jungle'),
    (r'dressrosa|green bit|tontatta', 'forest'), (r'whole cake|totto|big mom|charlotte', 'plains'), (r'water 7|enies|galley', 'river'),
    (r'pirates', 'river'),
]


def spawn_of(text, faction, grade):
    t = text.lower()
    for rx, where in SPAWN_PLACE:
        if re.search(rx, t):
            return dict(where=where, weight=1 if grade >= 5 else 2)
    return dict(where='plains' if faction == 'ally' else 'river', weight=1)


# ------------------------------------------------------------------------------- skins
def skin_spec(title, f, cats, race, faction, grade, female, app, s):
    hair = colour_near(app, 'hair', ['#1C1C22', '#5A3A22', '#E8D27A', '#8A8A92', '#C8202C', '#E8E4D8'][s % 6])
    eyes = colour_near(app, 'eyes', '#3A2A1A')
    aff = (W.field(f, 'affiliation') + ' ' + W.field(f, 'occupation')).lower()
    col = OUTFIT_DYES[s % len(OUTFIT_DYES)]
    col2 = OUTFIT_DYES[(s >> 4) % len(OUTFIT_DYES)]
    if re.search(r'marine', aff) and not re.search(r'former marine|marine \(former', aff):
        officer = re.search(r'admiral|commodore|captain|commander|lieutenant|chief', aff)
        spec = dict(outfit='marine_coat' if officer or grade >= 5 else 'marine',
                    suit=['#2A3A6A', '#1C1C22', '#5A5A62', '#E8E4D8', '#3A5A3A'][s % 5])
    elif re.search(r'cipher pol|cp\d|cp-0|cp0|baroque works|government agent|butler|secretary', aff):
        spec = dict(outfit='suit', suit='#1C1C22' if 'cp' in aff or 'cipher' in aff else col, tie=col2)
    elif re.search(r'world noble|celestial dragon', aff) and not re.search(r'world noble[^,;]*\(former', aff):
        spec = dict(outfit='celestial')
    elif re.search(r'germa', aff):
        spec = dict(outfit='germa', raid=col)
    elif re.search(r'wano|kouzuki|kurozumi|samurai|ninja|oniwabanshu|kozuki|flower capital', aff) or 'Samurai' in cats:
        spec = dict(outfit='kimono', kimono=col, obi=col2, pattern='#E8E4D8' if s % 3 == 0 else None)
    elif 'Pirate Captains' in cats or re.search(r'pirate captain|captain of', aff):
        spec = dict(outfit='coat', coat=col, top=['#F2F0EA', '#1C1C22', '#E8D8B0'][s % 3], bottom=['#2A3A5A', '#1C1C22', '#5A3A22'][s % 3],
                    hat=['tricorn', 'captain', None, 'bandana'][s % 4], hat_color=col2)
    elif female:
        spec = dict(outfit=['dress', 'swim', 'casual', 'dress'][s % 4], dress=col, top=col, bottom=col2, sleeve=str(2 + s % 6))
    elif re.search(r'pirate', aff):
        spec = dict(outfit=['casual', 'shirtless', 'vest', 'jacket'][s % 4], top=col, bottom=col2, vest=col2, jacket=col,
                    sash=col2 if s % 2 else None, hat=['bandana', None, 'cap', None][(s >> 3) % 4], hat_color=col2, sleeve=str(2 + s % 9))
    else:
        spec = dict(outfit='casual', top=col, bottom=['#2A3A5A', '#1C1C22', '#5A3A22', '#8A6A3A'][s % 4], sleeve=str(3 + s % 8))
    style = 'long' if (re.search(r'long[^.]{0,30}hair', app, re.I) or (female and s % 2 == 0)) else \
        'bald' if re.search(r'\bbald\b', app, re.I) else 'spiky' if re.search(r'spik', app, re.I) else \
        'ponytail' if re.search(r'ponytail', app, re.I) else 'bob' if female else ['short', 'bangs', 'spiky'][s % 3]
    tone = '#7A4E32' if re.search(r'dark[- ]skin|dark complexion|tanned|tan skin|dark-skinned', app, re.I) else \
        '#F4F4F4' if re.search(r'pale|white skin', app, re.I) else '#F2D2B6'
    if race == 'fishman' or race == 'merfolk':
        tone = colour_near(app, 'skin', ['#6A9AD0', '#E07060', '#7AB07A', '#9A8AD0'][s % 4])
        spec['fishman'] = '#3A5A7A'
    if race == 'mink':
        spec['mink'] = colour_near(app, 'fur', ['#E8D8B0', '#8A6A4A', '#F2F0EA', '#E8A040'][s % 4])
    if race == 'longarm' or race == 'longleg':
        spec['sleeve'] = '12'
    spec = {k: v for k, v in spec.items() if v is not None}
    spec.update(hair=hair, eyes=eyes, style=style, skin=tone)
    if re.search(r'glasses|spectacles', app, re.I):
        spec['glasses'] = True
    if re.search(r'sunglasses|shades', app, re.I):
        spec['sunglasses'] = '#2A2A30'
    if re.search(r'beard', app, re.I):
        spec['beard'] = hair
    if re.search(r'mustache|moustache', app, re.I):
        spec['moustache'] = hair
    if re.search(r'\bcrown\b', app, re.I) or (re.search(r'\bking\b|\bqueen\b', aff) and 'former' not in aff):
        spec['crown'] = True
    if re.search(r'horns', app, re.I):
        spec['hat'], spec['hat_color'] = 'horns', '#D8D0B8'
    if re.search(r'long nose', app, re.I):
        spec['long_nose'] = True
    if re.search(r'scar', app, re.I) and s % 2:
        spec['scar_eye'] = True
    if re.search(r'top hat', app, re.I):
        spec['hat'] = 'top_hat'
    return spec


# ------------------------------------------------------------------------------- techniques of styles and own pages
def style_users():
    """fighting style page -> character titles that use it"""
    p, ib, _ = W.pages()
    out = {}
    for t, v in ib.items():
        if v['template'] == 'Fighting Style Box' and '/' not in t:
            out[t] = [u for u in W.links(v['fields'].get('user', '')) if u in ib]
    return out


def own_techniques(title):
    p, _, _ = W.pages()
    pg = p[title]
    texts = [pg['text']] + [v for k, v in pg.get('sub', {}).items() if 'Abilities' in k]
    out = []
    for t in texts:
        body = W.section(t, 'Abilities and Powers') or t
        out += W.techniques(body)
    return out


TRAIT = re.compile(r'^(strength|speed|durability|endurance|agility|intelligence|swordsmanship|marksmanship|haki|devil fruit|physical|'
                   r'armament|observation|supreme king|conqueror|weapons?|equipment|cooking|navigation|medicine|leadership|'
                   r'immense|enhanced|master|expert|skill|voice of all things|six powers|rokushiki)', re.I)


# ------------------------------------------------------------------------------- weapons from Weapon Box pages
def weapon_pages():
    """Weapon Box page -> (owners, type)"""
    p, ib, _ = W.pages()
    out = {}
    for t, v in ib.items():
        if v['template'] == 'Weapon Box' and '/' not in t:
            out[t] = ([u for u in W.links(v['fields'].get('owner', '')) if u in ib], W.field(v['fields'], 'type').lower(),
                      W.field(v['fields'], 'grade'))
    return out


# ------------------------------------------------------------------------------- main build
def build(hand_titles, existing_ids, fruit_by_title, hand_weapon_titles, make_weapon):
    """Characters for every wiki page not in `hand_titles`. `make_weapon(owner_id, owner_name, arch, seed, wiki_title)`
    registers a weapon and returns its id."""
    p, ib, _ = W.pages()
    styles = style_users()
    style_of = {}
    for st, users in styles.items():
        for u in users:
            style_of.setdefault(u, []).append(st)
    wpages = weapon_pages()
    weapons_of = {}
    for wt, (owners, typ, grade) in wpages.items():
        for o in owners:
            weapons_of.setdefault(o, []).append(wt)
    chars = []
    used_ids = set(existing_ids)
    for title in sorted(ib):
        v = ib[title]
        if v['template'] != 'Char Box' or '/' in title or title in hand_titles:
            continue
        if EXCLUDE_CATS & set(v['cats']) or title.startswith(('List of', 'Unnamed')):
            continue
        f = v['fields']
        cats = v['cats']
        text = p[title]['text']
        name = W.strip(f.get('name') or '') or title
        name = re.sub(r'\s*\((?:Non-Canon|Canon|One-Shot)\)', '', name)[:40] or title
        cid = W.slug(re.sub(r'\s*\((?:Non-Canon|Canon)\)', '', title))
        while cid in used_ids:
            cid += '_op'
        used_ids.add(cid)
        s = W.seed(cid)
        app = W.strip(W.section(text, 'Appearance'))[:2500]
        race = race_of(cats)
        female = any('Female Characters' in c for c in cats)
        grade = grade_of(title, f, cats, race)
        faction = faction_of(f, cats)
        intro = W.lead(text, 400)
        desc = (re.split(r'(?<=\.)\s', intro)[0] if intro else name)[:240]
        non_canon = any(c.startswith('Non-Canon') for c in cats)
        abilities, used = [], set()
        forms = []

        def add(aid, nm, beh, st, dmg=None, **extra):
            aid = W.slug(aid)[:40]
            if not aid or aid in used:
                return
            used.add(aid)
            abilities.append(A(aid, nm[:48], beh, st, dmg, **extra))

        # ---------------------------------------------------------------- Devil Fruit
        fruit = None
        for link in W.links(f.get('dfname', '')):
            if link in fruit_by_title:
                fruit = fruit_by_title[link]
                break
        first = name.split(' ')[-1] if name else title
        owners = [title, name, first, name.split(' ')[0]]
        if fruit:
            for a in FR.fruit_abilities(fruit, grade, owners=owners, limit=(2, 2, 2) if grade < 7 else (3, 3, 3)):
                if a['id'] not in used:
                    used.add(a['id'])
                    abilities.append(a)
        # ---------------------------------------------------------------- fighting styles
        for st_page in style_of.get(title, [])[:2]:
            techs = [t for t in W.techniques(p[st_page]['text'], owners) if not t[4]][:4]
            for i, (h, nm, d, lit, game) in enumerate(techs):
                st = 0 if i < 2 else 1
                beh, extra = behaviour(nm, d)
                add(nm, nm if not lit or len(nm) + len(lit) > 40 else f'{nm} ({lit})', beh, st, damage_for(beh, grade, st), **extra)
        # ---------------------------------------------------------------- the character's own techniques
        for i, (h, nm, d, lit, game) in enumerate([t for t in own_techniques(title) if not TRAIT.search(t[1])][:5]):
            st = 0 if i < 2 else (1 if i < 4 else 2)
            beh, extra = behaviour(nm, d, fruit['element'] if fruit else None)
            add(nm, nm, beh, st, damage_for(beh, grade, st), **extra)
        # ---------------------------------------------------------------- Six Powers, Fish-Man Karate
        if any('Six Powers Users' in c for c in cats):
            for aid, nm, beh, st, extra in SIX_POWERS[:4 if grade < 6 else 7]:
                add(aid, nm, beh, min(st, 2), damage_for(beh, grade, st), **extra)
        if race == 'fishman' and not any(st_page == 'Fish-Man Karate' for st_page in style_of.get(title, [])):
            for aid, nm, beh, st, extra in FISHMAN_KARATE:
                add(aid, nm, beh, st, damage_for(beh, grade, st), **extra)
        if race == 'mink':
            add('electro', 'Electro', 'projectile', 0, damage_for('projectile', grade, 0), effects='slowness:3:1')
            if grade >= 5:
                add('sulong', 'Sulong', 'self', 1, None, self_effects='strength:30:2,speed:30:1,resistance:30:0', heal=20)
        if race == 'giant':
            add('giant_stomp', 'Giant Stomp', 'slam', 0, damage_for('slam', grade, 0), radius=6)
        # ---------------------------------------------------------------- weapon
        arch = weapon_arch(cats)
        wid = None
        for wt in weapons_of.get(title, []):
            if wt in hand_weapon_titles:
                wid = hand_weapon_titles[wt]
                break
        if not wid and weapons_of.get(title):
            wt = weapons_of[title][0]
            typ = wpages[wt][1]
            a2 = 'sword' if re.search(r'katana|sword|blade|saber|nodachi|tachi|wakizashi', typ) else \
                'club' if re.search(r'club|kanabo|mace|hammer', typ) else 'spear' if re.search(r'spear|naginata|lance|trident|halberd', typ) else \
                'gun' if re.search(r'gun|pistol|rifle|musket', typ) else arch or 'sword'
            wid = make_weapon(cid, name, a2, s, wt)
            arch = arch or a2
        elif not wid and arch:
            wid = make_weapon(cid, name, arch, s, None)
        if arch:
            for aid, nm, beh, st, extra in ARCHETYPES[ARCH_KIT.get(arch, 'fist')]:
                if len([a for a in abilities if a['stage'] == st]) < 3:
                    add(aid, nm, beh, st, damage_for(beh, grade, st), **extra)
        # ---------------------------------------------------------------- Haki
        kinds = set()
        for c in cats:
            if 'Armament Haki Users' in c:
                kinds.add('armament')
            if 'Observation Haki Users' in c or 'Kenbunshoku' in c:
                kinds.add('observation')
            if 'Supreme King Haki Users' in c:
                kinds.add('king')
        for a in haki(kinds, grade, lambda k: {'armament': 0 if grade >= 7 else 1, 'observation': 1, 'king': 2 if grade < 9 else 1}[k]):
            if a['id'] not in used:
                used.add(a['id'])
                abilities.append(a)
        # ---------------------------------------------------------------- fallback kit
        if not abilities or all(a['stage'] > 0 for a in abilities):
            kit_name = 'animal' if race == 'animal' else ('kick' if s % 3 == 0 else 'fist')
            for aid, nm, beh, st, extra in ARCHETYPES[kit_name][:1 if grade <= 3 else 2]:
                add(aid, nm, beh, st, damage_for(beh, grade, st), **extra)
        # small fry keep only their first stage; the strong get three
        max_stage = 0 if grade <= 3 else (1 if grade <= 5 else 2)
        for a in abilities:
            a['stage'] = min(a['stage'], max_stage)
        abilities = abilities[:12]
        top = max(a['stage'] for a in abilities)
        last = [a for a in abilities if a['stage'] == top and a['behavior'] not in ('blink', 'self', 'infinity', 'codegeass:future_sight')]
        if last and not any(a['ultimate'] for a in abilities):
            last[-1]['ultimate'] = True
        stage_names = list(STAGES.get(race, STAGES['human']))
        if fruit:
            stage_names = list(FR.STAGES[fruit['kind']])
        # ---------------------------------------------------------------- skin
        spec = skin_spec(title, f, cats, race, faction, grade, female, app, s)
        scale = 1.0
        if race == 'giant':
            scale = 3.0 if grade >= 6 else 2.4
        elif race == 'dwarf':
            scale = 0.35
        else:
            h = W.number(re.split(r'<br|;', f.get('height', '') or '')[0])
            if 'cm' in (f.get('height') or '') and h:
                scale = max(0.5, min(3.0, h / 180.0))
                if scale < 1.15 and scale > 0.85:
                    scale = 1.0
            scale = round(scale, 2)
        # ---------------------------------------------------------------- transformations
        if fruit and fruit['kind'].endswith('zoan') and grade >= 4:
            beast = fruit['beast']
            forms.append(F(cid + '_hybrid', f'{name} (Hybrid Point)', 0.6, 'Hybrid Point!',
                           dict(mink=spec.get('hair', '#8A6A4A') if beast not in ('human', 'dragon', 'bird', 'serpent') else None,
                                marks=fruit['colors'][0] if beast in ('dragon', 'serpent') else None, hat='horns' if beast in ('dragon', 'dino') else None),
                           mult=1.4, stage=1, scale=round(max(scale, 1.0) * 1.3, 2)))
            forms.append(F(cid + '_beast', f'{name} ({fruit["english"] or fruit["name"]})', 0.3, 'Full beast form!', {}, mult=1.9, stage=2,
                           rig=(beast, fruit['colors']), boss=grade >= 8))
        elif fruit and any('Awakened' in c for c in cats) and grade >= 6:
            forms.append(F(cid + '_awakened', f'{name} (Awakened)', 0.35, 'Awakening!', dict(marks=fruit['colors'][0], steam=True), mult=1.7, stage=2))
        elif race == 'mink' and grade >= 6:
            forms.append(F(cid + '_sulong', f'{name} (Sulong)', 0.35, 'Sulong!', dict(mink='#F4F4F8', hair='#F4F4F8', eyes='#E02020'), mult=1.7,
                           stage=2, scale=round(scale * 1.4, 2)))
        boss = grade >= 8 and faction == 'hostile'
        spawn = spawn_of(W.field(f, 'affiliation') + ' ' + W.field(f, 'residence') + ' ' + W.field(f, 'origin'), faction, grade) \
            if grade <= 6 and s % 3 == 0 else None
        chars.append(dict(id=cid, name=name, faction=faction, grade=grade, health=40 + grade * 42, attack=round(4 + grade * 1.6, 1), armor=2 + grade,
                          speed=0.3 + (0.04 if race in ('mink', 'fishman') else 0), weapon=wid, skin=spec, abilities=abilities,
                          palette=(fruit['colors'][0] if fruit else spec['hair'], fruit['colors'][1] if fruit else '#F0F0F0'),
                          stages=tuple(stage_names[:top + 1]), title=name, boss=boss, spawn=spawn, desc=desc, forms=forms, held=bool(wid),
                          tags=('onepiece/' + race,) + (('onepiece/non_canon',) if non_canon else ()), slim=female, scale=scale, wiki=title,
                          summons=[], fruit=fruit['id'] if fruit else None, haki=sorted(kinds), affiliation=W.field(f, 'affiliation')))
    return chars


def F(id, name, at, shout, skin=None, scale=None, mult=1.3, stage=None, height=None, boss=None, rig=None):
    """A transformation (a separate entity the character becomes at `at` health). `rig`: (body plan, colours) for a beast form."""
    return dict(id=id, name=name, at=at, shout=shout, skin={k: v for k, v in (skin or {}).items() if v is not None}, scale=scale, mult=mult,
                stage=stage, height=height, boss=boss, rig=rig)
