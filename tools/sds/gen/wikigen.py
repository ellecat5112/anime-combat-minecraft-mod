"""Turns the Seven Deadly Sins wiki dump (tools/sds/wiki) into roster entries, weapons and creatures
for every character and creature the hand-built roster does not already cover.

Everything a character gets comes from their page: race, rank and affiliation (outfit, stats,
transformations), the hair and eye colours in the infobox (skin), their equipment (weapon), and
the techniques listed under Abilities on their page and on the pages of their magic and Sacred
Treasure (abilities, sorted into the stage they belong to).
"""
import math
import re

import wikitext as W
from roster import A, F
from weapons import broadsword, pole, flames, orbit, ball, west_hilt, S
from kit import Model
import zanpakuto as Z
from creatures import hound, demon, serpent, giant, flier, critter, horse, pig

EXCLUDE_CATS = {'Crossover Characters'}

# ------------------------------------------------------------------------------- colours
COLOURS = {
    'black': '#1C1C22', 'dark': '#2A2430', 'white': '#F2F2F4', 'silver': '#D8DCE4', 'grey': '#8A8A92', 'gray': '#8A8A92',
    'blond': '#E8D27A', 'blonde': '#E8D27A', 'golden': '#E8C040', 'gold': '#E8C040', 'yellow': '#E8D040', 'amber': '#E8A020',
    'orange': '#F07A1E', 'red': '#C8202C', 'crimson': '#9A1020', 'scarlet': '#D02020', 'pink': '#E890B0', 'magenta': '#C83A8A',
    'purple': '#6A3A9A', 'violet': '#7A4AC8', 'lavender': '#A890D8', 'blue': '#3A6AD0', 'navy': '#1E2A5A', 'cyan': '#3AB8D8',
    'teal': '#2E9AA0', 'turquoise': '#3AC8C0', 'green': '#2E8A4A', 'emerald': '#2E9A4A', 'brown': '#5A3A22', 'chestnut': '#6A3A1A',
    'auburn': '#8A3A1E', 'ginger': '#D06A22', 'tan': '#C8A070', 'hazel': '#8A6A3A', 'aqua': '#3AC8D8', 'maroon': '#6A1A2A',
    'platinum': '#E8E4D8', 'beige': '#D8C8A8', 'olive': '#6A7A3A', 'mint': '#8AE0B0', 'indigo': '#3A2A8A', 'peach': '#F0B890',
}


def colour(text, default):
    t = (text or '').lower()
    for w in re.split(r'[^a-z]+', t):
        if w in COLOURS:
            return COLOURS[w]
    for k, v in COLOURS.items():
        if k in t:
            return v
    return default


# ------------------------------------------------------------------------------- behaviours
KEYS = [
    (r'counter|reflect|vanish', 'repulse', {'knockback': 2.4}),
    (r'heal|restor|regenerat|recover|cure|revers|revival|resurrect', 'self', {'heal': 40}),
    (r'barrier|shield|wall|defen[cs]e|block|protect|guard|cube|armou?r|sanctuary', 'infinity', {}),
    (r'teleport|warp|flash|blink|instant|flight|fly|levitat|speed|haste|godspeed', 'blink', {}),
    (r'ray|beam|laser|lance|light|prominence|spear', 'beam', {}),
    (r'ice|frost|freez|snow|cold|blizzard', 'construct', {'shape': 'spikes', 'block': 'minecraft:packed_ice', 'freeze_seconds': 5}),
    (r'hellblaze|fire|flame|burn|heat|blaze|sun|magma|lava|pyre|inferno', 'eruption', {'fire_seconds': 5}),
    (r'lightning|thunder|electric|spark|volt|raitei|rai', 'projectile', {'effects': 'slowness:3:1'}),
    (r'poison|toxin|venom|acid|rot|decay|miasma|curse', 'field', {'effects': 'poison:6:1'}),
    (r'explo|bomb|blast|burst|detonat|impact', 'area_burst', {'explode': 2}),
    (r'summon|creat\w* (?:a |an )?(?:army|beast|creature|golem)|golem|clone|bunshin|servant|familiar|spirit', 'summon', {'entity': 'minecraft:wolf', 'count': 2}),
    (r'illusion|hypno|decei|mirror|invert|confus|swap|mimic|imitat|jack|nightmare|mirage|memory', 'swap', {'effects': 'nausea:5:0'}),
    (r'gravit|pull|absorb|drain|devour|suck|steal|snatch|hunt', 'pull', {'lifesteal': 0.5}),
    (r'wind|storm|tornado|cyclone|whirl|vortex|tempest|gale|nebula', 'vortex', {}),
    (r'arrow|shot|shoot|bullet|projectil|throw|missile|needle|snipe|bow', 'projectile', {}),
    (r'barrage|rain|multiple|volley|countless|hundred|thousand|rush|flurry|gatling|combo', 'barrage', {'count': 8}),
    (r'bind|seal|trap|paralys|immobil|restrain|stop|time|petrif|stone|sleep', 'freeze_frame', {}),
    (r'punch|fist|kick|strike|blow|smash|knuckle|dekopin', 'strike', {}),
    (r'slam|crash|quake|earth|ground|stomp|shatter|meteor|hammer', 'slam', {}),
    (r'domain|field|area|zone|realm|world|garden', 'field', {}),
    (r'slash|cut|blade|sword|edge|cleave|sever|chigiri|iai', 'slash', {}),
    (r'transform|enhanc|power|boost|form|mode|amplif|full size|grace|awaken', 'self', {'self_effects': 'strength:12:1,resistance:12:1'}),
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


TRAIT = re.compile(r'(enhanced|immense|master|expert|skill|strength|durability|speed|reflexes|intellect|intelligence|'
                   r'combatant|swordsman|swordsmanship|knowledge|sense|senses|longevity|immortality|stamina|agility|'
                   r'^magic$|^darkness$|^ark$|^healing$|^flight$|^levitation$|^transformation$|heart reading|perception|'
                   r'vitality|marksman|tactician|leadership|^god$|power level|telepathy|immunity|resistance|^curses$|^commandment$)', re.I)


def all_techniques(title, f):
    p, _, _ = W.pages()
    text = p[title]['text']
    out = [(h, n, d) for h, n, d in W.techniques(text)]
    first = W.strip(re.sub(r'\s*\(.*', '', title))
    for mg in W.magics(f):
        if mg in p and mg != title:
            out += W.techniques(p[mg]['text'], owner=first)
    for k in ('sacredtreasure', 'equipment'):
        for eq in re.split(r',', W.field(f, k)):
            eq = eq.strip()
            if eq in p and eq != title:
                out += W.techniques(p[eq]['text'])
    seen, res = set(), []
    for h, n, d in out:
        n = re.sub(r'\s*\(.*?\)\s*', ' ', n).strip(' "\'')
        if not n or n.lower() in seen or TRAIT.search(n) or len(n) > 40:
            continue
        seen.add(n.lower())
        res.append((h, n, d))
    return res


STAGE_RX = [(re.compile(r'assault|ultimate|the one|true|full power|final|awaken|mutat|grace|god|chaos|commandment', re.I), 2),
            (re.compile(r'demon form|demon mark|transform|full size|enchant|second|release|mode|form', re.I), 1)]


def stage_of(h, n, d):
    for rx, st in STAGE_RX:
        if rx.search(n) or rx.search(h):
            return st
    return None


# ------------------------------------------------------------------------------- classification
def race_of(title, v):
    f = v['fields']
    r = (W.field(f, 'race') or '').lower()
    cats = ' '.join(v['cats']).lower()
    if 'chaos' in r:
        return 'chaos'
    if 'nightmare' in r:
        return 'nightmare'
    if 'demon' in r or 'gray demon' in r:
        return 'demon'
    if 'goddess' in r or 'celestial' in r or 'nephilim' in r:
        return 'goddess'
    if 'valkyrie' in r:
        return 'goddess'
    if 'fairy' in r and 'giant' in r:
        return 'hybrid'
    if 'fairy' in r:
        return 'fairy'
    if 'giant' in r:
        return 'giant'
    if 'vampire' in r:
        return 'vampire'
    if r.startswith('god'):
        return 'god'
    if 'beast' in r or 'lizard' in r or 'exceed' in r:
        return 'beastman'
    if 'doll' in r:
        return 'doll'
    if 'druid' in r or 'druids' in cats:
        return 'druid'
    if 'spirit' in r:
        return 'spirit'
    if 'human' in r or 'humans' in cats:
        return 'human'
    return None


def grade_of(title, v, race):
    f = v['fields']
    txt = ' '.join(W.field(f, k) for k in ('affiliation', 'occupation', 'rank', 'alias')).lower()
    txt = re.sub(r"[^,]*\(formerly\)|four knights of the apocalypse's", '', txt)
    cats = set(v['cats'])
    if cats & {'Ten Commandments', 'Seven Deadly Sins', 'Four Archangels', 'Seven Catastrophes', 'Four Evils'}:
        return 8
    if re.search(r'supreme deity|demon king|chaos\b|primordial', txt) or title in ('Supreme Deity', 'Chaos'):
        return 10
    if re.search(r'^ten commandments|^seven deadly sins|four archangels|king of chaos|original demon', txt):
        return 8
    if re.search(r'great holy knight|chaos knight|diamond|stigma|king of|queen of|fairy king|giant king|ruler', txt):
        return 7
    if re.search(r'holy knight|pleiades|captain|commander|archangel|sternritter|valkyrie|six knights|weird fangs|dawn roar|catastroph', txt):
        return 5
    if race in ('demon', 'goddess', 'giant', 'god', 'chaos'):
        return 5
    if race in ('fairy', 'vampire', 'druid', 'hybrid', 'nightmare'):
        return 4
    if re.search(r'apprentice|knight|mage|warrior|soldier|guard', txt):
        return 3
    return 2


def faction_of(title, v, race):
    f = v['fields']
    aff = (W.field(f, 'affiliation') + ' ' + W.field(f, 'occupation')).lower()
    cats = ' '.join(v['cats']).lower()
    if re.search(r'ten commandments|demon clan|chaos knight|camelot|vampire|six knights of darkness|nightmare|four evils|catastroph|demon king', aff) and \
            not re.search(r'seven deadly sins|formerly.*demon', aff):
        return 'hostile'
    if 'antagonists' in cats and 'former antagonists' not in cats:
        return 'hostile'
    if race in ('demon', 'vampire', 'nightmare', 'chaos'):
        return 'hostile'
    return 'ally'


# ------------------------------------------------------------------------------- weapons from equipment text
ARCH = [('bow', r'bow|arrow'), ('spear', r'spear|lance|pike|trident|halberd|poleaxe'), ('axe', r'axe'), ('hammer', r'hammer|mace|morning star|club'),
        ('staff', r'staff|wand|rod|cane|orb'), ('whip', r'whip|chain'), ('dagger', r'dagger|knife|shortsword|short sword|rapier|kunai'),
        ('shield', r'shield|gauntlet'), ('katana', r'katana'), ('greatsword', r'greatsword|great sword|large sword|broadsword|longsword|claymore'),
        ('lute', r'lute|harp'), ('hoop', r'hoop|ring|chakram'), ('sword', r'sword|blade|saber|sabre')]
MATS = [('ice', 'ice'), ('fire', 'flame'), ('gold', 'gold'), ('bone', 'bone'), ('black', 'black_steel'), ('dark', 'demon_black'),
        ('light', 'holy_light'), ('poison', 'poison'), ('chaos', 'chaos'), ('crystal', 'ice_deep'), ('wood', 'wood')]


def archetype(text):
    t = text.lower()
    for name, rx in ARCH:
        if re.search(rx, t):
            return name
    return None


def build_weapon(name, arch, s, stage, race):
    """A procedural weapon for a wiki character, with seeded details. Stage 1 adds an aura from the
    wielder's race (darkness for demons, light for goddesses, leaves for fairies, earth for giants)."""
    wraps = ['leather_brown', 'leather_black', 'cloth_red', 'cloth_blue', 'cloth_green', 'cloth_purple', 'wrap_black', 'wrap_red']
    guards = ['armor_steel', 'armor_gold', 'armor_black', 'gold_dark', 'bronze', 'armor_silver']
    blade = {'demon': 'demon_black', 'goddess': 'excalibur', 'chaos': 'chaos'}.get(race, ['steel', 'steel', 'silver', 'steel_dark'][s % 4])
    edge = {'demon': 'black_edge'}.get(race, 'edge')
    wrap, guard = wraps[s % len(wraps)], guards[(s >> 3) % len(guards)]
    m = Model(name)
    if arch in ('sword', 'greatsword', None):
        m = broadsword(name, 14 + (s % 4) + (4 if arch == 'greatsword' else 0), 1.6 + (s % 3) * 0.2 + (0.9 if arch == 'greatsword' else 0),
                       blade, edge, guard=guard, pommel=guard, wrap=wrap, guard_w=3.6 + (s % 3) * 0.6)
    elif arch == 'katana':
        m.katana(wrap='wrap_black', guard='round', guard_mat='iron', blade_len=19, pommel='iron', size=2.6)
    elif arch == 'dagger':
        y = west_hilt(m, 3.4, wrap, 2.6, guard, guard)
        m.straight(y, 9 + s % 3, 1.0, 0.3, blade, edge, tip=1.5, taper=0.8)
    elif arch == 'spear':
        end = pole(m, 18, 'wood_dark' if s % 2 else 'lacquer_black', grip=6)
        m.cbox(0, end + 0.4, 1.8, 0.8, 1.4, guard)
        m.straight(end + 0.8, 6 + s % 3, 1.4, 0.35, blade, edge, tip=2.2, taper=0.8)
    elif arch == 'axe':
        end = pole(m, 15, 'wood_dark', w=1.2, grip=5)
        m.box(0.6, end - 6, -0.3, 4.6, end, 0.3, blade)
        m.box(4.6, end - 7, -0.2, 5.4, end + 1, 0.2, edge)
    elif arch == 'hammer':
        end = pole(m, 15, 'wood_dark', w=1.2, grip=5)
        if s % 2:
            ball(m, 0, end + 1.8, 2.0, 'armor_steel')
            orbit(m, end + 1.8, 2.0, 'armor_silver', n=8, size=0.6)
        else:
            m.cbox(0, end + 1.6, 6, 3.6, 3.6, 'armor_steel')
    elif arch == 'staff':
        end = pole(m, 19, ['wood', 'lacquer_purple', 'lacquer_black'][s % 3], w=0.9, grip=6)
        ball(m, 0, end + 1.6, 1.2, ['sapphire', 'emerald', 'ruby', 'amethyst', 'aldan'][s % 5])
        m.cbox(0, end + 0.2, 1.6, 0.6, 1.6, 'gold')
    elif arch == 'whip':
        y = west_hilt(m, 4, wrap, 2.0, guard, guard)
        for i in range(9):
            m.cbox(0.4 * math.sin(i), y + 0.8 + i * 1.6, 0.6, 1.7, 0.6, 'leather_black' if i % 2 else 'leather_brown')
    elif arch == 'bow':
        Z._bow(m, 7, ['sacred_wood', 'wood_dark', 'gold', 'armor_silver'][s % 4])
    elif arch == 'shield':
        m.grip = 6
        m.cbox(0, 6, 1.4, 4, 1.4, 'leather_brown')
        m.cbox(0, 10, 7, 9, 1.0, guard)
        m.cbox(0, 10, 2.2, 2.2, 1.3, 'gold', tilt=45)
    elif arch == 'lute':
        m.grip = 4
        m.cbox(0, 4, 1.0, 8, 0.8, 'wood_dark')
        m.cbox(0, 12, 5, 6, 2, 'wood')
        m.cbox(0, 12, 1.6, 1.6, 2.1, 'hollow_black')
    elif arch == 'hoop':
        m.grip = 3
        orbit(m, 8, 4.0, ['gold', 'silver', 'bronze'][s % 3], n=14, size=0.7)
    if stage >= 1:
        aura = {'demon': 'darkness', 'goddess': 'holy_light', 'fairy': 'fairy_glow', 'giant': 'giant_stone', 'chaos': 'chaos',
                'vampire': 'blood', 'hybrid': 'fairy_glow'}.get(race, 'reishi_white')
        flames(m, 9, 22, aura, spread=1.6, n=8, size=0.7)
    return m


# ------------------------------------------------------------------------------- base kits
BASE_KITS = {
    'demon': [('Darkness', 'projectile', {}), ('Dark Claws', 'slash', {}), ('Demon Mark', 'self', {'self_effects': 'strength:12:2'})],
    'goddess': [('Ark', 'projectile', {}), ('Healing', 'self', {'heal': 40}), ('Wings of Light', 'blink', {})],
    'fairy': [('Levitation', 'blink', {}), ('Nature Manipulation', 'construct', {'shape': 'pillar', 'block': 'minecraft:oak_leaves'})],
    'giant': [('Creation', 'construct', {'shape': 'spikes', 'block': 'minecraft:stone'}), ('Giant Stomp', 'slam', {})],
    'hybrid': [('Levitation', 'blink', {}), ('Creation', 'construct', {'shape': 'spikes', 'block': 'minecraft:mossy_cobblestone'})],
    'vampire': [('Blood Draining', 'pull', {'lifesteal': 0.8}), ('Bat Swarm', 'barrage', {})],
    'god': [('Divine Power', 'beam', {}), ('Divine Guard', 'infinity', {})],
    'druid': [('Purification', 'area_burst', {}), ('Druid Healing', 'self', {'heal': 30})],
    'chaos': [('Chaos', 'beam', {}), ('Chaos Creation', 'summon', {'entity': 'sds:empties', 'count': 1})],
    'nightmare': [('Nightmare', 'swap', {'effects': 'nausea:5:0'}), ('Nightmare Claws', 'slash', {})],
    'beastman': [('Feral Claws', 'slash', {}), ('Pounce', 'dash', {})],
    'doll': [('Doll Strike', 'strike', {})],
    'spirit': [('Spirit Light', 'projectile', {}), ('Life Spirit', 'self', {'heal': 30})],
    'human': [('Sword Strike', 'slash', {}), ('Holy Knight Charge', 'dash', {})],
}
STAGES = {
    'demon': ('Demon', 'Demon Mark', 'Full Power'), 'goddess': ('Goddess', 'Ark', 'Grace'), 'fairy': ('Fairy', 'Awakening', 'Fairy King\'s Blessing'),
    'giant': ('Giant', 'Creation', 'Full Strength'), 'hybrid': ('Hybrid', 'Awakening', 'Mastery'), 'vampire': ('Vampire', 'Bloodlust', 'True Vampire'),
    'god': ('God', 'Divinity', 'Ragnarok'), 'chaos': ('Chaos Being', 'Chaos', 'Primordial'), 'human': ('Trainee', 'Magic', 'Mastery'),
}


# ------------------------------------------------------------------------------- creatures from the wiki
def creature_rig(cid, title, desc, s):
    d = desc.lower()
    if re.search(r'pig|boar', d):
        return pig(cid, size=1.0 + (s % 3) * 0.3)
    if re.search(r'horse|pony|steed', d):
        return horse(cid, ['fur_white', 'fur_brown', 'fur_black'][s % 3], 'cloth_yellow')
    if re.search(r'dragon|serpent|snake|lizard|reptil|worm|centipede', d):
        return serpent(cid, ['dragon_green', 'demon_red', 'scale_teal', 'snake_purple'][s % 4], 'bone', segs=6, legs=4 if 'legs' in d else 0,
                       wings='wing' if 'wing' in d else None, size=1.4 + (s % 3) * 0.4)
    if re.search(r'bird|wing|fly|griffin|eagle|bat', d):
        return flier(cid, ['fur_white', 'cloth_teal', 'fur_black'][s % 3], 'feather', size=1.2 + (s % 3) * 0.4)
    if re.search(r'dog|wolf|hound|fox|cat|lion|bear|deer|canine|beast|bison', d):
        return hound(cid, ['fur_grey', 'fur_brown', 'fur_black', 'fur_white', 'fur_orange'][s % 5], 'fur_white', size=1.0 + (s % 4) * 0.3)
    if re.search(r'giant|massive|huge|golem|armou?r|colossal', d):
        return giant(cid, ['albion_stone', 'armor_steel', 'giant_stone'][s % 3], 'demon_mark', size=3.0)
    if re.search(r'small|imp|bud|mushroom|tree', d):
        return critter(cid, ['demon_gray', 'moss', 'fur_brown'][s % 3], ['imp', 'tree', 'blob'][s % 3])
    return demon(cid, ['demon_gray', 'demon_red', 'fur_brown', 'demon_green'][s % 4], horn='bone', size=1.4)


# ------------------------------------------------------------------------------- main build
def build(existing_titles, hand_weapons, existing_ids):
    """Returns (characters, weapons, creatures) for every wiki page not in `existing_titles`."""
    p, ib, cats = W.pages()
    chars, weapons, creatures = [], [], []
    by_name = {}
    for wp in hand_weapons:
        by_name[wp['name'].lower()] = wp['id']
        for st in wp['stages']:
            by_name.setdefault(st['name'].lower(), wp['id'])
    used_ids = set(existing_ids)
    for title in sorted(ib):
        v = ib[title]
        if v['template'] not in ('Character', 'Creatures') or title in existing_titles:
            continue
        if EXCLUDE_CATS & set(v['cats']) or title.startswith(('List of', 'Unnamed')):
            continue
        f = v['fields']
        text = p[title]['text']
        cid = W.slug(title)
        if cid in used_ids:
            cid += '_7ds'
        used_ids.add(cid)
        s = W.seed(cid)
        app = W.strip(W.section(text, 'Appearance'))[:2000]
        name = re.sub(r'\s*\(Oneshot\)', ' (One-shot)', title)
        race = race_of(title, v)
        intro = W.strip(re.sub(r'(?s)^.*?\n(?=\'\'\'|[A-Z])', '', text.split('==')[0]))[:400]
        desc = (re.split(r'(?<=\.)\s', intro)[0] if intro else name)[:240]
        # ---------------------------------------------------------------- creatures
        if v['template'] == 'Creatures' or (race is None and not W.field(f, 'gender')):
            r, meta = creature_rig(cid, title, app or intro, s)
            grade = 3 + s % 4
            techs = all_techniques(title, f)
            abl = [dict(id='maul', name='Maul', behavior='strike', stage=0, damage=10 + grade * 3, ultimate=False, resource=None, cooldown=None, params={})]
            for h, n, d in techs[:3]:
                beh, extra = behaviour(n, d)
                abl.append(dict(id=W.slug(n)[:40], name=n, behavior=beh, stage=1, damage=None if beh in ('self', 'infinity', 'summon') else 16 + grade * 5,
                                ultimate=False, resource=None, cooldown=None, params=extra))
            if len(abl) == 1:
                abl.append(dict(id='frenzy', name='Frenzy', behavior='area_burst', stage=1, damage=20 + grade * 5, ultimate=False, resource=None,
                                cooldown=None, params={}))
            abl[-1]['ultimate'] = True
            creatures.append(dict(id=cid, wiki=title, rig=r, meta=meta, name=name, health=60 + grade * 40, attack=5 + grade * 2, armor=2 + grade,
                                  speed=0.3, grade=grade, abilities=abl, palette=('#3A3040', '#E8E4D8'), faction='hostile', boss=grade >= 6,
                                  spawn={'where': ['plains', 'forest', 'dark', 'mountain', 'swamp'][s % 5], 'weight': 2}))
            continue
        race = race or 'human'
        female = W.field(f, 'gender').lower().startswith('f')
        grade = grade_of(title, v, race)
        faction = faction_of(title, v, race)
        techs = all_techniques(title, f)
        stage_names = list(STAGES.get(race, ('Trial', 'Awakening', 'Mastery')))
        # ---------------------------------------------------------------- weapon
        equip = W.field(f, 'sacredtreasure') + ', ' + W.field(f, 'equipment')
        wid = None
        for part in re.split(r',', equip):
            k = part.strip().lower()
            if k in by_name:
                wid = by_name[k]
                break
        arch = archetype(equip) if not wid else None
        if arch:
            wid = cid + '_weapon'
            wname = (re.split(r',', equip.strip(', '))[0].strip() or 'Weapon')
            wname = wname if len(wname) > 3 and not re.match(r'^(sword|lance|axe|bow|staff|dagger|rapier|spear|shield|whip|longsword|broadsword|'
                                                             r'shortsword|katana|greatsword|mace|club|hammer|knife)s?$', wname, re.I) \
                else f"{name.split(' (')[0]}'s {wname.title() if wname else 'Weapon'}"
            wname = wname[:44]
            st = [S('base', wname, (lambda a=arch, n=cid, sd=s, r_=race: build_weapon(n + '_base', a, sd, 0, r_)), round(5 + grade * 0.9, 1),
                    -2.4 if arch not in ('dagger', 'bow') else -1.4, 1.0 if arch in ('spear', 'whip') else 0.0)]
            if grade >= 4 and race in ('demon', 'goddess', 'fairy', 'giant', 'chaos', 'vampire', 'hybrid', 'human'):
                st.append(S('awakened', f'{wname} ({stage_names[1]})', (lambda a=arch, n=cid, sd=s, r_=race: build_weapon(n + '_awakened', a, sd, 1, r_)),
                            round(8 + grade * 1.3, 1), -2.2 if arch not in ('dagger', 'bow') else -1.2, 0.5, 0.5, f'{stage_names[1]}!', 'rare'))
            weapons.append(dict(id=wid, name=wname, owner=cid, effect={'demon': 'festering', 'goddess': 'exorcist', 'chaos': 'nullify'}.get(race, 'simple'),
                                stages=st, label='weapon'))
        # ---------------------------------------------------------------- abilities
        abilities, used = [], set()
        for nm, beh, extra in BASE_KITS.get(race, BASE_KITS['human']):
            aid = W.slug(nm)
            used.add(aid)
            abilities.append(A(aid, nm, beh, 0, None if beh in ('self', 'infinity', 'summon') else round(8 + grade * 2.5, 1), **extra))
        count = {0: 0, 1: 0, 2: 0}
        limit = {0: 2, 1: 3, 2: 3}
        for i, (h, nm, d) in enumerate(techs):
            st = stage_of(h, nm, d)
            if st is None:
                st = 0 if count[0] < limit[0] else (1 if count[1] < limit[1] else 2)
            st = min(st, 2 if grade >= 4 else 1)
            if count[st] >= limit[st]:
                continue
            aid = W.slug(nm)[:40]
            if not aid or aid in used:
                continue
            used.add(aid)
            beh, extra = behaviour(nm, d)
            if beh == 'summon' and grade < 5:
                beh, extra = 'barrage', {}
            base = 10 + grade * 3
            dmg = None if beh in ('self', 'infinity', 'summon') else round(base * [1.0, 1.7, 2.6][st], 1)
            if beh == 'self' and 'heal' not in extra and 'self_effects' not in extra:
                extra['self_effects'] = 'strength:10:1'
            abilities.append(A(aid, nm[:44], beh, st, dmg, **extra))
            count[st] += 1
        for mg in W.magics(f):                       # the character's own magic, named as on the wiki
            aid = W.slug(mg)[:40]
            if not aid or aid in used or TRAIT.search(mg) or re.search(r'unknown|n/a', mg, re.I):
                continue
            used.add(aid)
            beh, extra = behaviour(mg, (p[mg]['text'][:600] if mg in p else ''))
            if beh == 'summon' and grade < 5:
                beh, extra = 'barrage', {}
            st = 1 if grade >= 3 else 0
            dmg = None if beh in ('self', 'infinity', 'summon') else round((10 + grade * 3) * [1.0, 1.7][st], 1)
            if beh == 'self' and 'heal' not in extra and 'self_effects' not in extra:
                extra['self_effects'] = 'strength:10:1'
            abilities.append(A(aid, mg[:44], beh, st, dmg, **extra))
        top = max(a['stage'] for a in abilities)
        if top == 0 and grade >= 3:
            nm = f'{stage_names[1]} Strike'
            abilities.append(A(W.slug(nm), nm, 'slash', 1, round((10 + grade * 3) * 1.8, 1)))
            top = 1
        if wid and wid.endswith('_weapon') and len(weapons[-1]['stages']) > 1 and not any(a['stage'] == 1 for a in abilities):
            abilities.append(A('awakened_strike', f'{stage_names[1]} Strike', 'slash', 1, round((10 + grade * 3) * 1.8, 1)))
        last = [a for a in abilities if a['stage'] == top and a['behavior'] not in ('blink',)]
        if last:
            last[-1]['ultimate'] = True
        # ---------------------------------------------------------------- skin
        hair = colour(W.field(f, 'hair'), ['#1C1C22', '#5A3A22', '#E8D27A', '#8A8A92', '#C8202C'][s % 5])
        eyes = colour(W.field(f, 'eye'), '#3A2A1A')
        style = 'long' if (re.search(r'long[^.]{0,30}hair', app, re.I) or (female and s % 2 == 0)) else \
            'bald' if re.search(r'\bbald\b', app, re.I) else 'spiky' if re.search(r'spik', app, re.I) else \
            'ponytail' if re.search(r'ponytail', app, re.I) else 'bob' if female else ['short', 'bangs', 'spiky'][s % 3]
        tone = '#7A4E32' if re.search(r'dark[- ]skin|dark complexion|tanned|tan skin', app, re.I) else \
            '#F4F4F4' if re.search(r'pale|white skin', app, re.I) else '#F2D2B6'
        aff = (W.field(f, 'affiliation') + W.field(f, 'occupation')).lower()
        dyes = ['#8E1A1A', '#2A4A8A', '#2E6A3A', '#5A3A22', '#3A2A5A', '#1C1C22', '#E8E4D8', '#D2702A']
        col = dyes[s % len(dyes)]
        if 'holy knight' in aff or re.search(r'knight|soldier|guard|warrior', aff):
            spec = dict(outfit='knight', plate=['#B8BEC8', '#D8B040', '#6A6E76', '#2A2A30'][s % 4], cape=col if s % 2 else None)
        elif race == 'demon':
            spec = dict(outfit='robe' if female else 'knight', robe='#1C1C22', trim='#8E1A1A', plate='#2A2A30', demon_mark=grade >= 5)
        elif race in ('goddess', 'god'):
            spec = dict(outfit='robe', robe='#F2F0EA', trim='#E8C040', goddess=race == 'goddess', fairy=race == 'goddess')
        elif race == 'fairy' or race == 'hybrid':
            spec = dict(outfit='dress' if female else 'casual', dress='#5AB04A', top='#5AB04A', bottom='#2E6A3A', fairy=True, sleeve='12')
        elif race == 'vampire':
            spec = dict(outfit='cloak', cloak='#1C1C22', top='#8E1A1A', bottom='#1C1C22')
        elif race in ('druid', 'chaos', 'nightmare'):
            spec = dict(outfit='robe', robe=['#E8E4D8', '#3A2A5A', '#1C1C22'][('druid', 'chaos', 'nightmare').index(race)], trim='#E8C040')
        elif female:
            spec = dict(outfit='dress', dress=col, top=col, bottom=col)
        else:
            spec = dict(outfit='casual', top=col, bottom=['#2A3A5A', '#1C1C22', '#5A3A22'][s % 3], sleeve=str(4 + s % 8))
        spec = {k: v_ for k, v_ in spec.items() if v_ is not None}
        spec.update(hair=hair, eyes=eyes, style=style, skin=tone)
        if re.search(r'glasses|spectacles|monocle', app, re.I):
            spec['glasses'] = True
        if re.search(r'beard', app, re.I):
            spec['beard'] = hair
        if re.search(r'mustache|moustache', app, re.I):
            spec['moustache'] = hair
        if re.search(r'crown', app, re.I) or re.search(r'\bking\b|\bqueen\b', aff) and 'former' not in aff:
            spec['crown'] = True
        scale = 2.6 if race == 'giant' else (0.6 if race == 'fairy' and re.search(r'small|tiny', app, re.I) else 1.0)
        # ---------------------------------------------------------------- transformations from the wiki
        forms = []
        if grade >= 5:
            if race == 'demon' and re.search(r'demon form|demon mark|full size|transform', text, re.I):
                forms.append(F(cid + '_demon_form', f'{name} (Demon Form)', 0.4, 'You will see my true form!',
                               dict(demon_mark=True, demon_eyes=True, marks='#140A12'), mult=1.5, stage=1, scale=1.2 if s % 2 else None))
            elif race == 'goddess' and re.search(r'wings|ark|transform', text, re.I):
                forms.append(F(cid + '_awakened', f'{name} (Wings Unfurled)', 0.4, 'By the grace of the Goddesses!', dict(fairy=True, goddess=True),
                               mult=1.5, stage=1))
            elif race == 'giant':
                forms.append(F(cid + '_full_size', f'{name} (Full Strength)', 0.4, 'Feel the might of the Giants!', dict(marks='#6A4E32'),
                               mult=1.5, stage=1))
            elif race in ('vampire',) or re.search(r'transformation|transforms into', app + text[:3000], re.I) and grade >= 6:
                forms.append(F(cid + '_transformed', f'{name} (Transformed)', 0.4, 'Now, my true power!',
                               dict(demon_eyes=race in ('vampire', 'demon'), marks='#3A2A5A'), mult=1.5, stage=1))
        boss = (grade >= 7 and faction == 'hostile')
        chars.append(dict(id=cid, name=name, faction=faction, grade=grade, health=40 + grade * 42, attack=4 + grade * 1.6, armor=2 + grade,
                          speed=0.32 + (0.04 if race in ('fairy', 'goddess', 'demon') else 0), weapon=wid, skin=spec, abilities=abilities,
                          palette=(hair, {'demon': '#140A12', 'goddess': '#F0C030', 'fairy': '#7ACC5A', 'giant': '#8A6A4A'}.get(race, '#F0F0F0')),
                          stages=tuple(stage_names[:top + 1]), title=name, boss=boss,
                          spawn=dict(where='dark' if faction == 'hostile' else ('forest' if race in ('fairy', 'hybrid') else
                                                                                 'mountain' if race == 'giant' else 'plains'),
                                     weight=1 if grade >= 6 else 2) if grade < 9 else None,
                          desc=desc, forms=forms, held=bool(wid), tags=('sds/' + race,), slim=female, scale=scale, wiki=title, summons=[]))
    return chars, weapons, creatures
