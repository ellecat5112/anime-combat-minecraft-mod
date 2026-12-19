"""Every character of the Dragon Ball wiki (Character Infobox pages, real people left out) as a roster entry: every
continuity (Dragon Ball, Z, GT, Super, Daima, Heroes, the films, the games, Xeno and Future versions, fusions,
Dr. Slump guests, Dragonball Evolution) and every variant of a character, each its own page and entity.

Each character gets: its race (from the infobox), side, grade (from what it is: deity, angel, Saiyan of Super...),
outfit and colours (from its race, allegiance and appearance), the techniques that list it as a user (signature moves
first), the transformations it uses as forms it turns into mid-fight, a weapon if it fights with one, and its
continuity tags.
"""
import re

import wikitext as W
import races as R
import techniques as T
import looks as LK
from powers import A

COLOURS = {
    'black': '#1C1C22', 'dark': '#2A2430', 'white': '#F2F2F4', 'silver': '#D8DCE4', 'grey': '#8A8A92', 'gray': '#8A8A92',
    'blond': '#E8D27A', 'blonde': '#E8D27A', 'golden': '#E8C040', 'gold': '#E8C040', 'yellow': '#E8D040', 'orange': '#F07A1E',
    'red': '#C8202C', 'crimson': '#9A1020', 'pink': '#E890B0', 'magenta': '#C83A8A', 'purple': '#6A3A9A', 'violet': '#7A4AC8',
    'lavender': '#A890D8', 'blue': '#3A6AD0', 'navy': '#1E2A5A', 'cyan': '#3AB8D8', 'teal': '#2E9AA0', 'turquoise': '#3AC8C0',
    'green': '#2E8A4A', 'brown': '#5A3A22', 'auburn': '#8A3A1E', 'ginger': '#D06A22', 'tan': '#C8A070', 'aqua': '#3AC8D8',
    'maroon': '#6A1A2A', 'beige': '#D8C8A8', 'olive': '#6A7A3A', 'indigo': '#3A2A8A',
}


def colour_near(text, word, default):
    for m in re.finditer(r'((?:[a-z-]+\s+){1,4})' + word, (text or '').lower()):
        for w in reversed(re.split(r'[^a-z]+', m.group(1))):
            if w in COLOURS:
                return COLOURS[w]
    return default


# hand grades for the strongest (the rest come from what the wiki says they are)
GRADE = {'Zeno': 10, 'Future Zeno': 10, 'Grand Minister': 10, 'Whis': 10, 'Vados': 10, 'Beerus': 10, 'Champa': 9, 'Goku': 10, 'Vegeta': 10,
         'Jiren': 10, 'Broly': 10, 'Gogeta': 10, 'Vegito': 10, 'Gohan': 9, 'Frieza': 10, 'Zamasu': 9, 'Fused Zamasu': 10, 'Goku Black': 9,
         'Hit': 9, 'Top': 9, 'Moro': 10, 'Granolah': 9, 'Gas': 9, 'Kefla': 9, 'Cell': 9, 'Cell Max': 10, 'Majin Buu': 9, 'Super Buu': 9,
         'Kid Buu': 9, 'Gotenks': 8, 'Piccolo': 9, 'Future Trunks': 8, 'Belmod': 10, 'Hearts': 9, 'Fu': 9, 'Hirudegarn': 9, 'Janemba': 9,
         'Omega Shenron': 10, 'Syn Shenron': 10, 'Baby': 9, 'Super 17': 9, 'Android 17': 8, 'Android 18': 8, 'Krillin': 7, 'Tien Shinhan': 7,
         'Yamcha': 6, 'Master Roshi': 7, 'Bardock': 8, 'Raditz': 6, 'Nappa': 6, 'Cooler': 9, 'King Cold': 8, 'Dabura': 8, 'Babidi': 6,
         'Turles': 7, 'Lord Slug': 7, 'Bojack': 8, 'Gomah': 9, 'Glorio': 8, 'Neva': 8, 'Android 21': 9, 'Cumber': 10, 'Towa': 8, 'Mira': 9,
         'Demigra': 10, 'Mechikabura': 10, 'Shenron': 8, 'Porunga': 8, 'Super Shenron': 10, 'Toppo': 9, 'Dyspo': 8, 'Caulifla': 8, 'Kale': 8,
         'Cabba': 7, 'Goten': 7, 'Trunks': 7, 'Pan': 7, 'Uub': 8, 'Majuub': 8, 'Ginyu': 6, 'Zarbon': 6, 'Dodoria': 5, 'Android 16': 7,
         'Android 19': 6, 'Dr. Gero': 6, 'Android 13': 7, 'Tapion': 7, 'Hatchiyack': 7, 'Garlic Jr.': 7, 'Arale Norimaki': 9}
# signature moves, listed first whatever the wiki order says
SIGNATURE = {
    'Goku': ['Kamehameha', 'Spirit Bomb', 'Instant Transmission', 'Dragon Fist', 'Super Kamehameha', '10x Kamehameha'],
    'Vegeta': ['Galick Gun', 'Final Flash', 'Big Bang Attack', 'Final Explosion'], 'Gohan': ['Masenko', 'Kamehameha', 'Father-Son Kamehameha'],
    'Piccolo': ['Special Beam Cannon', 'Masenko', 'Hellzone Grenade', 'Light Grenade'], 'Krillin': ['Destructo Disc', 'Solar Flare', 'Kamehameha'],
    'Frieza': ['Death Beam', 'Death Ball', 'Supernova', 'Nova Strike'], 'Cell': ['Kamehameha', 'Special Beam Cannon', 'Solar Kamehameha'],
    'Tien Shinhan': ['Tri-Beam', 'Solar Flare', 'Multi-Form'], 'Yamcha': ['Wolf Fang Fist', 'Spirit Ball'], 'Trunks': ['Burning Attack', 'Buster Cannon'],
    'Future Trunks': ['Burning Attack', 'Shining Sword Attack', 'Heat Dome Attack'], 'Beerus': ['Hakai', 'Sphere of Destruction'],
    'Broly': ['Eraser Cannon', 'Gigantic Meteor', 'Omega Blaster'], 'Majin Buu': ['Vanishing Beam', 'Transfiguration Beam'],
    'Kid Buu': ['Vanishing Ball', 'Planet Burst'], 'Jiren': ['Power Impact', 'Infinity Rush'], 'Hit': ['Time-Skip'], 'Master Roshi': ['Kamehameha', 'Evil Containment Wave'],
    'Android 17': ['Barrier', 'Power Blitz'], 'Android 18': ['Destructo Disc', 'Infinity Bullet'], 'Gotenks': ['Super Ghost Kamikaze Attack', 'Galactic Donut'],
    'Goten': ['Kamehameha'], 'Raditz': ['Double Sunday', 'Saturday Crush'], 'Nappa': ['Break Cannon', 'Bomber DX'], 'Bardock': ['Riot Javelin', 'Final Spirit Cannon'],
}

ALLY_CATS = {'Z Fighters', 'Z Fighters Support', 'Time Patrol', 'Superheroes', 'Pride Troopers', 'Galactic Patrol', 'Former Villains', 'Guardians'}
HOSTILE_CATS = {'Villains', 'Time Breakers', 'Tyrants', 'Galactic Frieza Army', "Frieza's soldiers", 'Red Ribbon Army', 'Bandits/Criminals',
                'Assassins', 'Pilaf Gang', 'Machine Mutants', 'Gangsters', 'Ginyu Force', "Cooler's Armored Squadron", "Lord Slug's henchmen",
                'Heeter Force', 'Mute villains'}
CONTINUITY = [('DB Characters', 'dragon_ball'), ('DBZ Characters', 'dragon_ball_z'), ('DBGT Characters', 'dragon_ball_gt'),
              ('DBS Characters', 'dragon_ball_super'), ('DBD Characters', 'dragon_ball_daima'), ('DBH Characters', 'dragon_ball_heroes'),
              ('Film Characters', 'films'), ('Video Game only Characters', 'video_games'), ('Dr. Slump characters', 'dr_slump'),
              ('Dragonball: Evolution', 'dragonball_evolution'), ('Future Characters', 'future_timeline'), ('Filler characters', 'anime_filler'),
              ('JGP Characters', 'jaco'), ('Nekomajin Characters', 'neko_majin'), ('SG Characters', 'side_stories'), ('Fusion', 'fusions')]

STAGES = {'saiyan': ('Low-Class Warrior', 'Elite Warrior', 'Legendary Warrior'), 'half_saiyan': ('Hidden Power', 'Awakened', 'Ultimate'),
          'earthling': ('Martial Artist', 'Z Fighter', 'Master'), 'namekian': ('Warrior Clan', 'Fused', 'Super Namekian'),
          'frieza_clan': ('Restrained', 'Unsealed', 'Full Power'), 'android': ('Prototype', 'Upgraded', 'Perfected'),
          'bio_android': ('Larva', 'Imperfect', 'Perfect'), 'majin_buu': ('Majin', 'Evil', 'Pure'), 'demon': ('Demon', 'Dark Warrior', 'Demon King'),
          'shinjin': ('Kai', 'Supreme Kai', 'Elder'), 'angel': ('Attendant', 'Angel', 'Grand'), 'beerus_race': ('Candidate', 'Destroyer', 'Hakai')}
DEFAULT_STAGES = ('Fighter', 'Veteran', 'Master')
WEAPON_CATS = [('Swordsmen', 'sword'), ('Gun Users', 'gun')]


def grade_of(title, cats, race, ntech):
    if title in GRADE:
        return GRADE[title]
    c = set(cats)
    g = 2
    if 'Martial Artists' in c or 'Tournament fighters' in c:
        g = 3
    if 'Characters who can fly' in c:
        g = max(g, 4)
    g = max(g, min(7, 2 + ntech // 6))
    if race in ('saiyan', 'half_saiyan', 'frieza_clan', 'bio_android', 'majin_buu', 'android'):
        g = max(g, 5)
    if 'DBS Characters' in c and 'Tournament fighters' in c:
        g = max(g, 6)
    if 'Deities' in c:
        g = max(g, 6)
    if 'Angels' in c or race == 'angel':
        g = 10
    if race == 'beerus_race':
        g = max(g, 9)
    if 'Dragons' in c or race == 'eternal_dragon':
        g = max(g, 7)
    if 'Time Breakers' in c or 'Tyrants' in c:
        g = max(g, 6)
    if 'Animals' in c and race not in ('saiyan',):
        g = min(g, 3)
    if "Frieza's soldiers" in c and 'Ginyu Force' not in c:
        g = min(g, 4)
    return max(1, min(10, g))


def faction_of(cats):
    c = set(cats)
    if 'Villains' in c and 'Z Fighters' not in c:
        return 'hostile'
    if c & ALLY_CATS:
        return 'ally'
    if c & HOSTILE_CATS:
        return 'hostile'
    return 'ally'


def skin_spec(title, f, cats, race, faction, grade, female, app, s):
    hair = colour_near(app, 'hair', ['#1C1C22', '#1C1C22', '#5A3A22', '#E8D27A', '#8A8A92'][s % 5])
    eyes = colour_near(app, 'eyes', '#1C1C22')
    c = set(cats)
    alleg = (W.field(f, 'allegiance') + ' ' + W.field(f, 'occupation')).lower()
    dyes = ['#F07A1E', '#2A4AB0', '#5A2A8A', '#C8202C', '#2E6A3A', '#1C1C22', '#E8E4D8', '#3AB8D8']
    col, col2 = dyes[s % len(dyes)], dyes[(s >> 4) % len(dyes)]
    tone = '#7A4E32' if re.search(r'dark[- ]skin|dark complexion|tanned', app, re.I) else '#F2D2B6'
    spec = dict(outfit='casual', top=col, bottom=col2)
    if race == 'namekian':
        spec = dict(outfit='namek', top=['#5A2A8A', '#2A4AB0', '#E8E4D8'][s % 3], skin='#5AAA3A', antennae=True)
    elif race == 'frieza_clan':
        spec = dict(outfit='frieza', body=['#F4F2F4', '#E8E0F0', '#D8D0E8'][s % 3], gem=['#7A3AAA', '#2A4AB0', '#C83A8A'][s % 3], tail='#F4F2F4')
    elif race == 'majin_buu' or race == 'majin':
        spec = dict(outfit='majin', skin=['#F0A0C0', '#E890B0', '#B8B0C0'][s % 3], top='#5A2A8A', bare=bool(s % 2))
    elif race == 'bio_android':
        spec = dict(outfit='frieza', body='#5AAA3A', gem='#1C1C22', eyes='#C83A8A')
    elif race in ('android', 'machine_mutant'):
        spec = dict(outfit='android' if 'Red Ribbon' in alleg or 'red ribbon' in alleg else 'uniform', top=col, bottom='#1E2A5A',
                    logo='#C82020' if 'red ribbon' in alleg else None)
    elif race == 'angel':
        spec = dict(outfit='angel', skin=['#8AA8E8', '#A890D8', '#80C8C8'][s % 3], halo=True)
    elif race == 'beerus_race':
        spec = dict(outfit='destroyer', skin=['#7A6AA0', '#A890D8', '#C8A0F0'][s % 3])
    elif race == 'shinjin' or 'Deities' in c:
        spec = dict(outfit='kai', top=['#2A4AB0', '#5A2A8A', '#C8202C', '#2E6A3A'][s % 4], skin=['#E8A0C8', '#A8D8A0', '#F2D2B6', '#A0B8E8'][s % 4])
    elif race == 'demon' or race == 'majin_demon_realm':
        spec = dict(outfit='uniform', top='#3A1A2A', bottom='#1C1C22', skin=['#8A5AA0', '#C8A0F0', '#5A8AD0', '#F2D2B6'][s % 4])
    elif "Frieza's soldiers" in c or 'Galactic Frieza Army' in c or 'Ginyu Force' in c or (race == 'saiyan' and s % 3 != 0):
        spec = dict(outfit='armor', suit=['#1E2A6A', '#1C1C22', '#3A2A5A'][s % 3], plate=['#F0EEE6', '#E8E4D8'][s % 2], pad=['#C8A040', '#5A3A22'][s % 2],
                    scouter=s % 2 == 0)
    elif 'Red Ribbon Army' in c:
        spec = dict(outfit='uniform', top='#C8C0A0' if s % 2 else '#3A4A2A', bottom='#3A4A2A', logo='#C82020')
    elif 'Pride Troopers' in c:
        spec = dict(outfit='uniform', top='#C82020', bottom='#1C1C22', logo='#F8F8F8')
    elif 'Time Patrol' in c:
        spec = dict(outfit='uniform', top='#2A4AB0', bottom='#1C1C22', logo='#E8C040')
    elif 'Capsule Corporation workers' in c:
        spec = dict(outfit='uniform', top='#F2F2F4', bottom='#2A4AB0', logo='#2A6AD0')
    elif 'Martial Artists' in c or 'Z Fighters' in c or 'Tournament fighters' in c:
        spec = dict(outfit='gi', top=['#F07A1E', '#2A4AB0', '#5A2A8A', '#F2F2F4', '#2E6A3A'][s % 5], under=['#2A4AB0', '#1C1C22', '#F07A1E'][s % 3],
                    kanji='turtle' if s % 2 else None)
    elif female:
        spec = dict(outfit=['dress', 'casual', 'dress'][s % 3], dress=col, top=col, bottom=col2)
    spec = {k: v for k, v in spec.items() if v is not None}
    spec.setdefault('skin', tone)
    style = 'spiky' if race in ('saiyan', 'half_saiyan') or re.search(r'spik', app, re.I) else \
        'bald' if re.search(r'\bbald\b', app, re.I) or race in ('namekian', 'frieza_clan', 'majin_buu', 'bio_android', 'shinjin') and 'hair' not in app.lower() else \
        'long' if re.search(r'long[^.]{0,30}hair', app, re.I) or (female and s % 2 == 0) else 'ponytail' if 'ponytail' in app.lower() else \
        'bob' if female else ['short', 'bangs', 'spiky'][s % 3]
    spec.update(hair=hair, eyes=eyes, style=style)
    if race == 'saiyan' and s % 2 == 0:
        spec['tail'] = '#5A3A22'
    if re.search(r'sunglasses|shades', app, re.I):
        spec['sunglasses'] = '#2A2A30'
    elif re.search(r'glasses', app, re.I):
        spec['glasses'] = True
    if re.search(r'beard', app, re.I):
        spec['beard'] = hair if hair != '#1C1C22' else '#E8E4D8'
    if re.search(r'mustache|moustache', app, re.I):
        spec['moustache'] = hair
    if re.search(r'third eye', app, re.I) or title.startswith('Tien'):
        spec['third_eye'] = '#1C1C22'
    if re.search(r'scouter', app, re.I) and spec.get('outfit') == 'armor':
        spec['scouter'] = True
    return spec


def build(lines, existing_ids, make_weapon):
    """-> (characters, form index). `lines`: the transformation lines from races.build()."""
    p, ib, _ = W.pages()
    users = T.users_of()
    forms_of = T.transformations_of()
    stage_of = {}       # transformation wiki page -> (line, stage index, stage)
    for l in lines:
        for i, st in enumerate(l['stages']):
            stage_of.setdefault(st['wiki'], (l, i, st))
            stage_of.setdefault(st['name'], (l, i, st))
    chars, used_ids = [], set(existing_ids)
    for title in sorted(ib):
        v = ib[title]
        if v['template'] != 'Character Infobox' or 'Real people' in v['cats'] or title.startswith(('List of', 'Unnamed')):
            continue
        f, cats = v['fields'], v['cats']
        text = p[title]['text']
        name = re.sub(r'\s*\((?:character|Dragon Ball[^)]*|DB[^)]*)\)$', '', title)[:40]
        cid = W.slug(title)[:48] or 'character'
        while cid in used_ids:
            cid += '_db'
        used_ids.add(cid)
        s = W.seed(cid)
        race = R.race_of_character(f.get('race', ''), cats) or 'earthling'
        female = (W.field(f, 'gender').lower().startswith('female')) or 'Females' in cats
        techs = users.get(title, [])
        sig = [t for t in SIGNATURE.get(title, []) if t in ib and T.kind(t) == 'technique']
        techs = sig + [t for t in techs if t not in sig]
        grade = grade_of(title, cats, race, len(techs))
        faction = faction_of(cats)
        app = W.strip(W.section(text, 'Appearance') or '')[:2500]
        intro = W.lead(text, 400)
        desc = (re.split(r'(?<=\.)\s', intro)[0] if intro else name)[:240]
        # ---- abilities: up to 14 techniques over three stages
        max_stage = 0 if grade <= 3 else (1 if grade <= 5 else 2)
        cap = {0: 4, 1: 8, 2: 14}[max_stage]
        abilities, seen = [], set()
        for i, t in enumerate(techs[:cap]):
            st = min(max_stage, 0 if i < 4 else (1 if i < 9 else 2))
            a = T.ability(t, grade, st)
            if a['id'] in seen:
                continue
            seen.add(a['id'])
            abilities.append(a)
        if not abilities:
            abilities.append(A('ki_blast', 'Ki Blast', 'projectile', 0, T.damage_for('projectile', grade, 0), range=28))
            abilities.append(A('rush', 'Rush Attack', 'strike', 0, T.damage_for('strike', grade, 0)))
        top = max(a['stage'] for a in abilities)
        last = [a for a in abilities if a['stage'] == top and a['behavior'] not in ('blink', 'self', 'infinity')]
        if last and not any(a['ultimate'] for a in abilities):
            last[-1]['ultimate'] = True
        # ---- weapon
        wid = None
        for cat, arch in WEAPON_CATS:
            if cat in cats:
                wid = make_weapon(cid, name, arch, s, None)
                break
        # ---- skin, forms
        spec = skin_spec(title, f, cats, race, faction, grade, female, app, s)
        h = W.number(re.split(r'<br|;', f.get('height', '') or '')[0])
        scale = 1.0
        if 'cm' in (f.get('height') or '') and h:
            scale = max(0.4, min(4.0, h / 180.0))
            if 0.85 < scale < 1.15:
                scale = 1.0
        if race == 'eternal_dragon' or 'Dragons' in cats:
            scale = max(scale, 2.5)
        scale = round(scale, 2)
        forms, fseen = [], set()
        for t in forms_of.get(title, []):
            hit = stage_of.get(t)
            if not hit or (hit[0]['id'], hit[1]) in fseen:
                continue
            fseen.add((hit[0]['id'], hit[1]))
            forms.append(hit)
        forms.sort(key=lambda x: x[2]['tier'])
        if len(forms) > 12:            # keep the whole range: evenly spread, always the strongest
            forms = [forms[round(k * (len(forms) - 1) / 11)] for k in range(12)]
        form_list = []
        n = len(forms)
        for k, (l, i, st) in enumerate(forms):
            fid = f'{cid}_{W.slug(st["name"])}'[:60]
            form_list.append(dict(id=fid, name=f'{name} ({st["name"]})', at=round(0.85 - 0.75 * (k + 1) / (n + 1), 2),
                                  shout=st.get('shout') or f'{st["name"]}!', skin=LK.mob_skin(spec, st['look']),
                                  scale=round(scale * st['scale'], 2) if st['scale'] != 1.0 else None,
                                  mult=round(1.2 + 0.12 * st['tier'], 2), stage=min(2, max_stage), boss=None, line=l['id'], tier=st['tier']))
        tags = [f'dragonball/race/{race}'] + [f'dragonball/continuity/{t}' for c_, t in CONTINUITY if c_ in cats]
        boss = grade >= 8 and faction == 'hostile'
        spawn = None
        if grade <= 5 and s % 3 == 0:
            spawn = dict(where=['plains', 'forest', 'mountain', 'badlands'][s % 4], weight=1 if grade >= 4 else 2)
        pal = abilities[0].get('palette') or (LK.get('power_up')['aura'])
        chars.append(dict(id=cid, name=name, faction=faction, grade=grade, health=40 + grade * 46, attack=round(4 + grade * 1.8, 1),
                          armor=2 + grade, speed=0.3 + (0.03 if 'Characters who can fly' in cats else 0), weapon=wid, skin=spec,
                          abilities=abilities, palette=pal, stages=tuple(STAGES.get(race, DEFAULT_STAGES)[:top + 1]), title=name,
                          boss=boss, spawn=spawn, desc=desc, forms=form_list, held=bool(wid), tags=tags, slim=female, scale=scale,
                          wiki=title, race=race, cats=cats))
    return chars
