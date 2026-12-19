"""Turns the Marvel Database dump (tools/marvel/wiki) into roster entries for every character the hand-built
roster does not already cover: every reality (Earth-616, the MCU's Earth-199999, the Ultimate Earth-1610,
the animated series, the games, the alternate futures and What Ifs) and every version of a character.

Everything a character gets comes from their page: their powers and abilities (the bolded entries of the
Powers and Abilities fields become abilities, mapped by powers.behaviour), their Power Grid and ability
categories (grade and stats), race and origin (mutant, Inhuman, Asgardian, Kree, Skrull, symbiote host,
gamma mutate, cosmic ray mutate...), alignment and occupations (side), equipment categories (armour, guns,
swords, bows, claws, magic), hair, eyes and skin colour (skin), and their reality (name suffix, so the MCU
Iron Man and the Ultimate Iron Man stand beside the Earth-616 one).

A character who shares an alias with a hand-built hero wears that hero's costume (roster.LOOK_BY_ALIAS);
everyone else gets a costume painted from their categories.

Wave 1 ships the most prominent characters (ranked by how much the wiki says about their powers and how
many categories they carry) up to LIMIT; every variant of a hand-built hero is always included.
"""
import os
import re

import wikitext as W
from powers import A, behaviour, damage_for, kit_abilities, PASSIVE

LIMIT = int(os.environ.get('MARVEL_WIKI_LIMIT', '4000'))
VARIANT_LIMIT = int(os.environ.get('MARVEL_VARIANT_LIMIT', '3000'))

SKIP_CATS = {'Unseen Characters', 'Mentioned Only', 'Character Stubs'}

COLOURS = {
    'black': '#1C1C22', 'white': '#F2F2F4', 'silver': '#D8DCE4', 'grey': '#8A8A92', 'gray': '#8A8A92', 'blond': '#E8D27A',
    'blonde': '#E8D27A', 'strawberry blond': '#E8A86A', 'golden': '#E8C040', 'gold': '#E8C040', 'yellow': '#E8D040', 'orange': '#F07A1E',
    'red': '#C8202C', 'auburn': '#8A3A1E', 'pink': '#E890B0', 'magenta': '#C83A8A', 'purple': '#6A3A9A', 'violet': '#7A4AC8',
    'blue': '#3A6AD0', 'cyan': '#3AB8D8', 'teal': '#2E9AA0', 'green': '#2E8A4A', 'brown': '#5A3A22', 'hazel': '#8A6A3A',
}
SKIN = [('Green Skin', '#4A8A3A'), ('Blue Skin', '#3A5AB0'), ('Red Skin', '#B02A2A'), ('Orange Skin', '#D8702A'), ('Grey Skin', '#8A8E96'),
        ('Purple Skin', '#7A4A9A'), ('White Skin', '#E8E8EC'), ('Yellow Skin', '#D8C040'), ('Pink Skin', '#E8A0B8'), ('Black Skin', '#2A2A30'),
        ('Gold Skin', '#D8A830'), ('Silver Skin', '#C8CCD4'), ('Brown Skin', '#7A4E32')]

RACES = [  # (category substring, race id)
    ('Mutants (Homo superior)', 'mutant'), ('Inhumans', 'inhuman'), ('Asgardians', 'asgardian'), ('Frost Giants', 'frost_giant'),
    ('Kree', 'kree'), ('Skrulls', 'skrull'), ('Symbiotes', 'symbiote'), ('Hosts of Venom Symbiote', 'symbiote'), ('Eternals', 'eternal'),
    ('Deviants', 'deviant'), ('Atlanteans', 'atlantean'), ('Homo mermanus', 'atlantean'), ('Vampires', 'vampire'), ('Demons', 'demon'),
    ('Robots', 'robot'), ('Synthezoids', 'synthezoid'), ('Cyborgs', 'cyborg'), ('Shi\'ar', 'shiar'), ('Brood', 'brood'), ('Chitauri', 'chitauri'),
    ('Celestials', 'cosmic_being'), ('Cosmic Beings', 'cosmic_being'), ('Olympians', 'olympian'), ('Dark Elves', 'dark_elf'),
    ('Light Elves', 'light_elf'), ('Trolls', 'troll'), ('Dwarves', 'dwarf'), ('Kymellians', 'kymellian'), ('Zombies', 'zombie'),
    ('Werewolves', 'werewolf'), ('Dragons', 'dragon'), ('Angels', 'angel'), ('Deities', 'deity'), ('Mutates', 'mutate'),
]
ORIGIN_CATS = [('Gamma Ray Exposure', 'gamma'), ('Cosmic Ray Exposure', 'cosmic_rays'), ('Terrigenesis', 'terrigen'), ('Super-Soldier', 'super_soldier_serum'),
               ('Magic-Based Mutates', 'mystic_arts'), ('Genetically Engineered', 'genetic_engineering'), ('Radiation Exposure', 'radiation')]

ABILITY_CATS = [  # category -> (power name, behaviour, stage, params)
    ('Flight', ('Flight', 'blink', 0, {'distance': 20})), ('Telepathy', ('Telepathic Assault', 'swap', 0, {'effects': 'nausea:5:0'})),
    ('Telekinesis', ('Telekinetic Grip', 'pull', 0, {'pull': 1.6})), ('Energy Projection', ('Energy Blast', 'beam', 0, {})),
    ('Teleportation', ('Teleport', 'blink', 0, {'distance': 20})), ('Regeneration', ('Regeneration', 'self', 1, {'heal': 50})),
    ('Shapeshifting', ('Shapeshift', 'swap', 0, {})), ('Force Field', ('Force Field', 'infinity', 0, {})),
    ('Fire Generation', ('Fire Blast', 'eruption', 0, {'fire_seconds': 5})), ('Wallcrawling', ('Wall-Crawl Leap', 'blink', 0, {'distance': 14})),
    ('Energy Manipulation', ('Energy Surge', 'area_burst', 1, {})), ('Superhuman Strength', ('Super-Strong Blow', 'strike', 0, {'knockback': 2.2})),
    ('Superhuman Speed', ('Super Speed', 'dash', 0, {'distance': 18})), ('Claws', ('Claw Slash', 'slash', 0, {})),
    ('Ice Generation', ('Ice Blast', 'construct', 0, {'shape': 'spikes', 'block': 'minecraft:packed_ice'})),
    ('Electrokinesis', ('Lightning Bolt', 'projectile', 0, {'effects': 'slowness:3:1'})), ('Size Manipulation', ('Grow', 'self', 1, {})),
    ('Invisibility', ('Vanish', 'field', 0, {'effects': 'blindness:4:0', 'on_self': 0})), ('Magnetism', ('Magnetic Pull', 'pull', 0, {})),
    ('Sonic Scream', ('Sonic Scream', 'repulse', 0, {})), ('Weather Control', ('Storm Call', 'vortex', 1, {})),
    ('Precognition', ('Precognition', 'codegeass:future_sight', 1, {})), ('Absorption', ('Absorb', 'pull', 1, {'lifesteal': 0.5})),
    ('Phasing', ('Phase', 'blink', 0, {})), ('Elasticity', ('Stretch Strike', 'strike', 0, {'range': 8})),
    ('Duplication', ('Duplicates', 'summon', 1, {'entity': 'minecraft:zombie', 'count': 2})), ('Healing', ('Heal', 'self', 1, {'heal': 50})),
]
KIT_CATS = [('Armor Users', 'armor'), ('Magicians', 'sorcerer'), ('Martial Arts', 'martial'), ('Shooting', 'gunner'), ('Fencing', 'blade'),
            ('Archery', 'archer'), ('Weapons Expert', 'blade'), ('Robots', 'robot'), ('Vampires', 'vampire'), ('Demons', 'demon'),
            ('Hosts of Venom Symbiote', 'symbiote'), ('Gamma Ray Exposure', 'gamma'), ('Cosmic Beings', 'cosmic'), ('Wallcrawling', 'spider')]

HOSTILE_CATS = {'Criminals', 'Terrorists', 'Crimelords', 'Conquerors', 'Assassins', 'Mobsters', 'Thieves', 'Cannibals', 'Murderers',
                'Serial Killers', 'Nazis', 'Mercenaries', 'Demons', 'Hydra (Earth-616)/Members', 'Villains'}
ALLY_CATS = {'Adventurers', 'Vigilantes', 'Police Officers', 'Heroes', 'Teachers', 'Doctors', 'Students', 'Reporters'}

POWER_GRID = {'Strength': 1.0, 'Speed': 0.6, 'Durability': 0.9, 'Energy Projection': 1.0, 'Fighting Skills': 0.5, 'Intelligence': 0.2}
GRID_LEVEL = [(r'^None|^Normal|^Weak|^Below', 0), (r'^Learned|^Some Training|^Peak Human|^Athlete|^Enhanced|^Experienced', 1),
              (r'^Superhuman \(800|^Superhuman$|^Superhuman.*Speed|^Regenerative|^Single Type|^Master|^Gifted|^Speed of Sound', 2),
              (r'^Superhuman \(25|^Superhuman \(75|^Multiple Types|^Bulletproof|^Mach|^Genius', 3),
              (r'^Superhuman \(100|^Incalculable|^Virtually Unlimited|^Virtually Indestructible|^Warp|^Omniscient|^Every Type', 4)]


def grid(cats):
    out = {}
    for c in cats:
        if c.startswith('Power Grid/'):
            parts = c.split('/')
            if len(parts) >= 3 and parts[1] in POWER_GRID:
                lvl = next((v for rx, v in GRID_LEVEL if re.search(rx, parts[2])), 1)
                out[parts[1]] = max(out.get(parts[1], 0), lvl)
    return out


def realities():
    """Earth-XXXX -> a short name for the reality (from its Reality page)."""
    ib = W.infobox()
    out = {'Earth-616': None, 'Earth-199999': 'MCU', 'Earth-1610': 'Ultimate', 'Earth-12041': 'Ultimate Spider-Man (TV)',
           'Earth-8096': 'Wolverine and the X-Men (TV)', 'Earth-92131': 'X-Men: The Animated Series', 'Earth-10005': 'X-Men Films',
           'Earth-TRN734': 'Marvel Rivals', 'Earth-1048': "Marvel's Spider-Man (PS4)", 'Earth-8311': 'Larval Earth', 'Earth-2149': 'Marvel Zombies',
           'Earth-295': 'Age of Apocalypse', 'Earth-928': '2099', 'Earth-65': 'Spider-Gwen', 'Earth-TRN688': 'Avengers (2020 game)',
           'Earth-96283': 'Raimi Films', 'Earth-120703': 'Amazing Spider-Man Films', 'Earth-12131': 'Marvel Avengers Alliance',
           'Earth-7484': 'Marvel Future Fight', 'Earth-TRN258': 'Contest of Champions', 'Earth-20051': 'Marvel Adventures',
           'Earth-9047': 'Marvel Super Hero Squad', 'Earth-534834': 'Avengers: Earth\'s Mightiest Heroes (TV)', 'Earth-14042': 'Avengers Assemble (TV)',
           'Earth-17628': 'Avengers Assemble (TV)', 'Earth-135263': 'Lego Marvel', 'Earth-TRN012': 'Marvel Heroes', 'Earth-30847': 'Marvel vs. Capcom',
           'Earth-15513': 'Battleworld', 'Earth-58163': 'House of M', 'Earth-807128': 'Old Man Logan', 'Earth-13122': 'Lego Marvel Super Heroes',
           'Earth-91126': 'Venom Films', 'Earth-688': 'Spider-Verse (films)', 'Earth-TRN461': 'Marvel Ultimate Alliance 3'}
    for t, v in ib.items():
        if v['t'] == 'Reality' and t.startswith('Earth-') and t not in out:
            nm = W.strip(v['f'].get('name', '') or v['f'].get('title', ''))
            if nm and len(nm) < 40 and nm != t:
                out[t] = nm
    return out


def reality_of(title, f, cats):
    m = re.search(r'\((Earth-[\w.]+)\)\s*$', title)
    if m:
        return m.group(1)
    for c in cats:
        if c.endswith('/Characters') and c.startswith('Earth-'):
            return c.split('/')[0]
    u = W.strip(f.get('universe', '') or f.get('reality', ''))
    return u.split(';')[0].strip() or None


def powers_of(raw):
    """[(name, description)] for the bolded entries of a Powers / Abilities field."""
    out, seen = [], set()
    for m in re.finditer(r"'''\s*((?:\{\{[^{}]*\}\}|[^'\n])+?)\s*:?\s*'''\s*:?\s*([^\n]*)", raw or ''):
        name = W.strip(m.group(1)).rstrip(':').strip(" '\"")
        if not name or len(name) < 3 or len(name) > 44 or name.lower() in seen:
            continue
        if re.search(r'formerly|^note|^trivia|^former|^current|^see |^as |^\d', name, re.I):
            continue
        seen.add(name.lower())
        out.append((name, W.strip(m.group(2))[:240]))
    return out


def colour_of(v, default):
    t = W.strip(v or '').lower()
    for k in sorted(COLOURS, key=len, reverse=True):
        if k in t:
            return COLOURS[k]
    return default


OUTFIT_DYES = ['#C01A22', '#1A3A9A', '#2E8A3A', '#E8C020', '#5A2A8A', '#1A1A20', '#E8E8EC', '#E87A10', '#3AB8D8', '#8A1A1A', '#2A2A30',
               '#C83A8A', '#3A6A2A', '#7A7E86']
EMBLEMS = ['star', 'x', 'bolt', 'diamond', 'circle', 'eye', 'letter_a', 'starburst', 'skull', 'claws', 'spider', 'stripe', 'sash', 'wings', 'ankh']


def skin_spec(title, f, cats, race, s, powered, female):
    c = set(cats)
    hair = colour_of(f.get('hair'), None) or next((COLOURS.get(x.split(' Hair')[0].lower()) for x in cats if x.endswith(' Hair') and
                                                   COLOURS.get(x.split(' Hair')[0].lower())), ['#1C1C22', '#5A3A22', '#E8D27A', '#8A8A92'][s % 4])
    eyes = colour_of(f.get('eyes'), '#3A2A1A')
    tone = next((col for cat, col in SKIN if cat in c), None) or colour_of(f.get('skin'), None) or \
        ['#F2D2B6', '#E8C0A0', '#C89070', '#8A5A3A', '#5A3A22'][(s >> 3) % 5]
    style = 'bald' if ('No Hair' in c or 'Bald' in c) else ('long' if female and s % 3 else ['short', 'spiky', 'bangs', 'bob', 'ponytail'][s % 5])
    col, col2 = OUTFIT_DYES[s % len(OUTFIT_DYES)], OUTFIT_DYES[(s >> 4) % len(OUTFIT_DYES)]
    if col2 == col:
        col2 = OUTFIT_DYES[(s + 3) % len(OUTFIT_DYES)]
    occ = (W.strip(f.get('occupation', '')) + ' ' + ' '.join(cats)).lower()
    if race in ('robot', 'synthezoid') or 'Armor Users' in c:
        spec = dict(outfit='armor', suit=col, lower=col2, chest_plate=col2, mask='helmet', mask_color=col, lens=['#F0FCFF', '#FF3030', '#E8C020'][s % 3],
                    outline='#2A2A30', pattern='panels', pattern_color='#2A2A30', emblem=['arc', 'circle', 'diamond'][s % 3], emblem_color=col2)
    elif powered and ('Secret Identity Characters' in c or 'Adventurers' in c or 'Vigilantes' in c or s % 3 == 0):
        spec = dict(outfit='suit', suit=col, sides=col2 if s % 2 else None, emblem=EMBLEMS[(s >> 2) % len(EMBLEMS)],
                    emblem_color=col2 if s % 2 == 0 else '#F4F4F8', mask=['full', 'cowl', 'domino', None, None][(s >> 5) % 5], mask_color=col,
                    gloves=col2 if s % 4 else None, boots=col2 if s % 4 else None, belt=['#E8C020', '#1A1A20', None][(s >> 6) % 3],
                    cape=col2 if (s >> 7) % 5 == 0 else None, legs=col2 if (s >> 8) % 6 == 0 else None)
    elif 'Monarchs' in c or 'Deities' in c:
        spec = dict(outfit='armor', suit=col, chest_plate='#D8A830', cape=col2, head_extra='crown', extra_color='#E8C040')
    elif 'Magicians' in c:
        spec = dict(outfit='robe', top=col, bottom=col2, cape=col2)
    elif re.search(r'military|soldier|army|marine|navy|air force', occ):
        spec = dict(outfit='uniform', coat=['#3A4A2A', '#2A3A5A', '#4A4A3A'][s % 3], top='#4A5A3A', bottom='#3A4A2A', trim='#E8C040')
    elif re.search(r'scientist|doctor|physician|chemist|engineer|researcher', occ):
        spec = dict(outfit='coat', coat='#F2F2F4', top=col, bottom='#2A2A34')
    elif re.search(r'businessm|businessw|lawyer|politician|agent|spy|crimelord|mobster|executive|ceo', occ):
        spec = dict(outfit='suit', suit=['#1C1C22', '#2A2A34', '#3A3A44', '#F2F2F4'][s % 4], tie=col)
    elif re.search(r'police|officer|detective', occ):
        spec = dict(outfit='uniform', coat='#1A2A5A', top='#1A2A5A', bottom='#1A2A5A', trim='#E8C040')
    elif powered:
        spec = dict(outfit='suit', suit=col, sides=col2, emblem=EMBLEMS[(s >> 2) % len(EMBLEMS)], emblem_color=col2)
    elif female:
        spec = dict(outfit=['dress', 'casual', 'casual'][s % 3], dress=col, top=col, bottom=col2)
    else:
        spec = dict(outfit='casual', top=col, bottom=['#2A3A5A', '#1C1C22', '#5A3A22', '#8A6A3A'][s % 4], sleeve=str(3 + s % 8))
    spec = {k: v for k, v in spec.items() if v is not None}
    spec.update(hair=hair, eyes=eyes, style=style, skin=tone)
    if 'Fangs' in c and s % 2:
        spec['makeup'] = '#F4F4F8'
    if 'Horns' in c:
        spec['head_extra'] = 'horns'
        spec['extra_color'] = '#3A2A1E'
    if 'Pointed Ears' in c and not spec.get('head_extra'):
        spec['head_extra'] = 'ears'
        spec['extra_color'] = tone
    if 'No Visible Irises or Pupils' in c or 'White Eyeballs' in c:
        spec['glow_eyes'] = '#F4F4F8'
    elif 'Red Eyeballs' in c or 'Red Eyes' in c and powered:
        spec['glow_eyes'] = '#E02020'
    elif 'Yellow Eyeballs' in c:
        spec['glow_eyes'] = '#E8C020'
    if 'Rock' in ' '.join(cats) and 'Rocky' in occ:
        spec['pattern'] = 'rock'
    return spec


def faction_of(f, cats):
    al = W.strip(f.get('alignment', '')).lower()
    if al.startswith('bad') or al.startswith('evil'):
        return 'hostile'
    if al.startswith('good'):
        return 'ally'
    c = set(cats)
    if c & HOSTILE_CATS:
        return 'hostile'
    return 'ally'


def grade_of(cats, n_powers, race):
    g = grid(cats)
    score = sum(POWER_GRID[k] * v for k, v in g.items())
    c = set(cats)
    grade = 2 + round(score * 0.85)
    if not g:
        grade = 2 + min(4, n_powers // 2) + (1 if 'Superhuman Strength' in c else 0)
    if 'Cosmic Beings' in c or 'Deities' in c:
        grade = max(grade, 8)
    if 'Omnipotence' in c or 'Reality Warping' in c:
        grade = max(grade, 9)
    if race in ('asgardian', 'eternal', 'olympian'):
        grade = max(grade, 5)
    return max(2, min(10, grade))


def prominence(t, v):
    f = v['f']
    score = len(v['c']) * 3 + len(f.get('powers', '')) / 40 + len(f.get('abilities', '')) / 80
    if t.endswith('(Earth-616)'):
        score *= 1.4
    elif t.endswith('(Earth-199999)'):
        score *= 1.35
    return score


def build(hand_titles, existing_ids, owner_by_base, hand, limit=LIMIT, vlimit=VARIANT_LIMIT):
    """Returns (characters, variants). A variant is another reality's version of a hand-built character (same real name):
    it shares that character's power and look, recoloured for its reality. Everyone else with powers gets their own kit."""
    ib = W.infobox()
    reals = realities()
    cands, vcands = [], []
    for t, v in ib.items():
        if v['t'] != 'Character' or t in hand_titles or '/' in t:
            continue
        cats = v['c']
        if SKIP_CATS & set(cats):
            continue
        f = v['f']
        alias = W.strip(f.get('currentalias', '')).split(';')[0].split(',')[0].strip()
        name = W.strip(f.get('name', '')) or re.sub(r'\s*\(.*\)$', '', t)
        owner = owner_by_base.get(re.sub(r'\s*\(.*\)$', '', t).lower())
        if owner:
            vcands.append((t, v, alias, name, owner))
            continue
        powered = bool(f.get('powers')) or any(cat in set(cats) for cat, _ in ABILITY_CATS) or any(cat in set(cats) for cat, _ in KIT_CATS)
        if powered:
            cands.append((t, v, alias, name, None))
    vcands.sort(key=lambda c: -prominence(c[0], c[1]))
    chosen = sorted(cands, key=lambda c: -prominence(c[0], c[1]))[:limit]
    variants, used = [], set(existing_ids)
    for t, v, alias, name, owner in vcands[:vlimit]:
        f, cats = v['f'], v['c']
        real = reality_of(t, f, cats)
        rname = reals.get(real) or real or 'Earth-616'
        shown = re.sub(r'\s*\(.*?\)', '', alias if alias and len(alias) < 34 else hand[owner]['name']).strip()[:34] or hand[owner]['name']
        cid = W.slug(t)[:52]
        while cid in used or not cid:
            cid = (cid or 'marvel_variant') + '_mv'
        used.add(cid)
        spec = dict(hand[owner]['skin'])
        al = W.strip(f.get('alignment', '')).lower()
        faction = 'hostile' if al.startswith(('bad', 'evil')) else ('ally' if al.startswith('good') else hand[owner]['faction'])
        if real not in (None, 'Earth-616', 'Earth-199999'):
            spec['seed_shift'] = W.seed(cid) % 7
        variants.append(dict(id=cid, name=f'{shown} ({rname})'[:56], owner=owner, faction=faction, skin=spec, wiki=t,
                             reality=real, slim='Female Characters' in cats))
    chars = []
    for t, v, alias, name, hero_look in chosen:
        f, cats = v['f'], v['c']
        c = set(cats)
        real = reality_of(t, f, cats)
        rname = reals.get(real, real) if real else None
        shown = alias if alias and len(alias) < 34 else name
        shown = re.sub(r'\s*\(.*?\)', '', shown).strip()[:34] or name[:34]
        display = shown + (f' ({rname})' if rname else '') if not (alias and name and alias != name and real == 'Earth-616') else shown
        if alias and name and alias.lower() != name.lower() and len(display) < 30:
            display = f'{display}' if real == 'Earth-616' else display
        cid = W.slug(re.sub(r'\s*\((Earth-616)\)$', '', t))[:52]
        while cid in used or not cid:
            cid = (cid or 'marvel_character') + '_mv'
        used.add(cid)
        s = W.seed(cid)
        race = next((r for cat, r in RACES if any(cat in x for x in cats)), 'human')
        origin = next((o for cat, o in ORIGIN_CATS if cat in c), None)
        female = 'Female Characters' in c
        plist = [p for p in powers_of(f.get('powers', '')) if not PASSIVE.search(p[0])]
        alist = [p for p in powers_of(f.get('abilities', '')) if not PASSIVE.search(p[0])]
        grade = grade_of(cats, len(plist), race)
        faction = faction_of(f, cats)
        abilities, seen = [], set()

        def add(nm, beh, st, extra, ult=False):
            aid = W.slug(nm)[:40]
            if not aid or aid in seen or len(abilities) >= 12:
                return
            seen.add(aid)
            abilities.append(A(aid, nm[:44], beh, st, damage_for(beh, grade, st, ult), ult, **extra))

        for i, (nm, d) in enumerate(plist[:8]):
            beh, extra = behaviour(nm, d)
            add(nm, beh, 0 if i < 3 else (1 if i < 6 else 2), extra)
        for i, (nm, d) in enumerate(alist[:3]):
            beh, extra = behaviour(nm, d)
            add(nm, beh, 0 if i < 2 else 1, extra)
        for cat, (nm, beh, st, extra) in ABILITY_CATS:
            if cat in c and len(abilities) < 8:
                add(nm, beh, st, dict(extra))
        for cat, kit in KIT_CATS:
            if cat in c and len(abilities) < 8:
                for a in kit_abilities(kit, grade):
                    if a['id'] not in seen and len(abilities) < 10:
                        seen.add(a['id'])
                        abilities.append(a)
                break
        if not abilities or all(a['stage'] > 0 for a in abilities):
            for a in kit_abilities('brute' if grade >= 5 else 'martial', grade, 1):
                if a['id'] not in seen:
                    seen.add(a['id'])
                    abilities.append(a)
        max_stage = 0 if grade <= 3 else (1 if grade <= 5 else 2)
        for a in abilities:
            a['stage'] = min(a['stage'], max_stage)
            if a['damage'] is not None:
                a['damage'] = damage_for(a['behavior'], grade, a['stage'])
        top = max(a['stage'] for a in abilities)
        last = [a for a in abilities if a['stage'] == top and a['damage']]
        if last:
            last[-1]['ultimate'] = True
            last[-1]['damage'] = round(last[-1]['damage'] * 1.5, 1)
        if hero_look:
            spec = dict(hero_look)
            if real not in (None, 'Earth-616', 'Earth-199999'):    # other realities wear the costume in their own shade
                spec['seed_shift'] = s % 7
        else:
            spec = skin_spec(t, f, cats, race, s, True, female)
        h = W.number(re.split(r'<br|;|\(', f.get('height', '') or '')[0])
        scale = 1.0
        hm = re.search(r"(\d+)'\s*(\d+)?", W.strip(f.get('height', '')))
        if hm:
            feet = int(hm.group(1)) + int(hm.group(2) or 0) / 12.0
            scale = max(0.4, min(4.0, feet / 6.0))
            if 0.85 < scale < 1.15:
                scale = 1.0
        elif 'Giant Monsters' in c:
            scale = 3.0
        del h
        desc_src = W.strip(f.get('powers', '') or f.get('overview', ''))
        desc = (re.split(r'(?<=\.)\s', desc_src)[0] if desc_src else display)[:220]
        stage_names = {'mutant': ('Latent', 'Manifested', 'Omega Level'), 'inhuman': ('Terrigenesis', 'Inhuman', 'Royal Power'),
                       'asgardian': ('Warrior', 'Einherjar', 'God'), 'symbiote': ('Bonded', 'Symbiote', 'Klyntar Avatar'),
                       'robot': ('Prototype', 'Upgrade', 'Final Protocol'), 'kree': ('Soldier', 'Accuser', 'Supremor\'s Chosen')}.get(
            race, ('Rookie', 'Veteran', 'Legend'))
        boss = grade >= 8 and faction == 'hostile'
        spawn = dict(where='plains' if faction == 'ally' else ['plains', 'dark', 'mountain', 'badlands'][s % 4], weight=1) \
            if grade <= 6 and s % 4 == 0 else None
        team = W.strip(f.get('affiliation', '')).split(',')[0][:60]
        tags = ('marvel/' + race,) + (('marvel/' + origin,) if origin else ()) + (('marvel/variant',) if hero_look else ())
        chars.append(dict(id=cid, name=display[:48], faction=faction, grade=grade, health=40 + grade * 42, attack=round(4 + grade * 1.6, 1),
                          armor=2 + grade, speed=0.3 + (0.06 if 'Superhuman Speed' in c else 0), weapon=None, skin=spec, abilities=abilities,
                          palette=(spec.get('suit') or spec.get('top') or spec.get('hair') or spec.get('skin') or '#5A3A20', spec.get('suit2') or spec.get('sides') or '#F0F0F0'),
                          stages=tuple(stage_names[:top + 1]), title=display, boss=boss, spawn=spawn, desc=desc, forms=[], held=False,
                          tags=tags, slim=female, scale=round(scale, 2), wiki=t, summons=[], race=race, origin=origin, reality=real,
                          affiliation=team, kits=[k for cat, k in KIT_CATS if cat in c]))
    return chars, variants
