"""Every technique page of the Dragon Ball wiki (Infobox Technique) sorted into what it becomes in the pack.

    kind(title)      -> 'technique' | 'transformation' | 'weapon' | 'clothing' | 'vehicle' | 'food' | 'ball' | 'object'
    ability(title)   -> the ability a technique becomes (behaviour from its wiki class, then its name, then its text)
    users_of()       -> character title -> technique titles they use (from each technique's `user` field)

Ki waves become beams, Energy Spheres projectiles, Continuous Energy Bullets barrages, Rush Attacks strikes and
dashes, Energy Blades and Discs slashes, Explosive Waves and Kiai area bursts and repulses, Restraining
techniques freezes, Barriers shields, Movement techniques blinks, Power Ups self buffs, Magic marks, vortexes
and swaps. The colours of the wiki's `color` field paint each ability's VFX.
"""
import re

import wikitext as W
from powers import A

OBJECT_CATS = [('Spaceships', 'vehicle'), ('Vehicles', 'vehicle'), ('Swords', 'weapon'), ('Guns', 'weapon'), ('Weapons', 'weapon'),
               ('Clothing', 'clothing'), ('Foods', 'food'), ('Balls', 'ball'), ('Robots', 'object'), ('Books', 'object'), ('Objects', 'object')]
OBJECT_CLASS = {'Sword': 'weapon', 'Gun': 'weapon', 'Rocket Launcher': 'weapon', 'Food': 'food', 'Capsule': 'object', 'Robot': 'object',
                'Weighted Clothing': 'clothing', 'Dragon Ball (object)': 'ball', 'Egg': 'object', 'Candy': 'food'}


def kind(title):
    _, ib, _ = W.pages()
    v = ib[title]
    cats = set(v['cats'])
    classes = set(W.links(v['fields'].get('class', '')))
    if 'Transformations' in cats or 'Transformation' in classes or 'Fusion' in classes:
        return 'transformation'
    if 'Objects' in cats or 'Vehicles' in cats or 'Spaceships' in cats or 'Clothing' in cats or 'Foods' in cats or 'Balls' in cats:
        for cat, k in OBJECT_CATS:
            if cat in cats:
                return k
    for cl, k in OBJECT_CLASS.items():
        if cl in classes and 'Techniques' not in cats:
            return k
    return 'technique'


# class -> (behaviour, params)
CLASS_BEH = [
    ('Power of Destruction', 'strike', {'range': 5, 'chance': 0.6, 'crit': 2.6, 'effects': 'wither:4:1'}),
    ('Energy of Destruction', 'area_burst', {'radius': 6, 'effects': 'wither:4:1'}),
    ('Self Destruction', 'area_burst', {'radius': 9, 'explode': 3, 'knockback': 2.0}),
    ('Exploding Wave', 'area_burst', {'radius': 7, 'knockback': 1.6}),
    ('Explosive Wave', 'repulse', {'radius': 6, 'knockback': 3.2, 'launch': 0.7}),
    ('Kiai', 'repulse', {'radius': 5, 'knockback': 3.0}),
    ('Restraining Techniques', 'freeze_frame', {'freeze_seconds': 4}),
    ('Sealing Spell', 'freeze_frame', {'freeze_seconds': 6}),
    ('Energy Shield', 'infinity', {'duration': 100, 'absorption': 24}),
    ('Defensive Techniques', 'infinity', {'duration': 80, 'absorption': 16}),
    ('Movement Techniques', 'blink', {'distance': 18}),
    ('Portal Opening', 'blink', {'distance': 30}),
    ('Telekinesis', 'pull', {'radius': 10, 'pull': 1.4}),
    ('Energy Absorption', 'pull', {'radius': 7, 'lifesteal': 0.6}),
    ('Possession', 'swap', {'others': 1, 'effects': 'nausea:6:0'}),
    ('Illusion', 'swap', {'effects': 'blindness:3:0'}),
    ('Cloning', 'summon', {'entity': 'minecraft:zombie', 'count': 2}),
    ('Healing', 'self', {'heal': 60}),
    ('Power Up', 'self', {'self_effects': 'strength:15:1,speed:15:0', 'heal': 10}),
    ('Supportive Techniques', 'self', {'self_effects': 'regeneration:8:1,resistance:12:0', 'heal': 20}),
    ('Magic', 'mark', {'effects': 'slowness:6:1,glowing:10:0'}),
    ('Alteration-type ki manipulation technique', 'construct', {'shape': 'pillar', 'block': 'minecraft:glowstone'}),
    ('Combined Energy Wave', 'beam', {'range': 50, 'width': 1.6, 'pierce': 1}),
    ('Mouth Energy Wave', 'beam', {'range': 36, 'width': 1.0}),
    ('Eye Laser', 'beam', {'range': 30, 'width': 0.4}),
    ('Finger Beam', 'beam', {'range': 40, 'width': 0.35, 'pierce': 1}),
    ('Energy Beam', 'beam', {'range': 40, 'width': 0.8}),
    ('Energy Wave', 'beam', {'range': 42, 'width': 1.1, 'pierce': 1}),
    ('Energy Disc', 'slash', {'range': 14, 'width': 1.4, 'percent': 0.15}),
    ('Ki Slash', 'slash', {'range': 10, 'width': 2}),
    ('Energy Blade', 'slash', {'range': 6}),
    ('Sword Blast', 'slash', {'range': 12, 'width': 2}),
    ('Continuous Energy Bullet', 'barrage', {'count': 10, 'spread': 20}),
    ('Energy Sphere', 'projectile', {'range': 32, 'explode': 2}),
    ('Ki Blast', 'projectile', {'range': 30}),
    ('Ray Gun', 'projectile', {'range': 34}),
    ('Energy Punch', 'strike', {'range': 5, 'knockback': 2.2}),
    ('Flying Kick', 'dash', {'distance': 12}),
    ('Rush Attack', 'strike', {'range': 4.5, 'chance': 0.35, 'crit': 2.0}),
    ('Taunt', 'mark', {'effects': 'glowing:10:0'}),
    ('Fighting Pose', 'self', {'self_effects': 'strength:10:0,resistance:10:0'}),
    ('Poison', 'field', {'effects': 'poison:6:1'}),
]

# name / text keywords, tried after the class
KEYS = [
    (r'instant transmission|kai kai|teleport|after ?image|zanzoken|wild sense|warp', 'blink', {'distance': 30}),
    (r'solar flare|taiyoken|flash(?! fist)|blind', 'repulse', {'radius': 7, 'knockback': 0.4, 'effects': 'blindness:4:0'}),
    (r'spirit bomb|genki dama|supernova|death ball|planet|sun\b|universe|big bang', 'eruption', {'range': 36, 'radius': 7, 'explode': 3}),
    (r'kamehameha|galick|final flash|masenko|special beam cannon|makankosappo|death beam|eraser cannon|burning attack', 'beam',
     {'range': 44, 'width': 1.2, 'pierce': 1}),
    (r'dragon fist|wolf fang|meteor smash|rush\b', 'strike', {'range': 5, 'chance': 0.5, 'crit': 2.4, 'knockback': 2.4}),
    (r'kamehameha|gun\b|flash\b|cannon|wave|buster|blaster|beam|ray|laser|breaker|gallic|galick|masenko|makankosappo', 'beam',
     {'range': 42, 'width': 1.1, 'pierce': 1}),
    (r'barrage|rush|machine gun|storm|rain|volley|thousand|hundred|shower|hail|bullets?|meteor', 'barrage', {'count': 10}),
    (r'disc|kienzan|slicer|cutter|blade|sword|slash|saw', 'slash', {'range': 12, 'width': 1.4}),
    (r'barrier|shield|guard|wall|defen[cs]e|reflect', 'infinity', {'duration': 100, 'absorption': 20}),
    (r'heal|regenerat|recover|senzu|restor|cure', 'self', {'heal': 60}),
    (r'transform|power ?up|charge|kaio-?ken|unlock|boost|awaken|release|max', 'self', {'self_effects': 'strength:15:1,speed:15:0'}),
    (r'bind|trap|seal|freeze|paraly|binding|stop|chain|rope|wrap|petrif|candy', 'freeze_frame', {'freeze_seconds': 4}),
    (r'absorb|drain|steal|devour|suck|eat', 'pull', {'radius': 7, 'lifesteal': 0.6}),
    (r'explo|burst|bomb|blast|nova|eruption|grenade|detonat', 'area_burst', {'radius': 6, 'explode': 2}),
    (r'tornado|whirl|spin|vortex|cyclone|hurricane|twister', 'vortex', {'radius': 5}),
    (r'clone|split|multi-form|tri-form|summon|army|saibaman|minion', 'summon', {'entity': 'minecraft:zombie', 'count': 2}),
    (r'sphere|ball|orb|shot|bullet|blast', 'projectile', {'range': 32}),
    (r'stomp|slam|smash|crush|drop|hammer|quake|ground', 'slam', {'radius': 5}),
    (r'kick|punch|fist|elbow|knee|headbutt|strike|uppercut|combo|chop|tackle|grab|throw', 'strike', {}),
    (r'dash|charge|rocket|tackle|ram', 'dash', {'distance': 12}),
]


def palette(raw):
    """The first two colours of a technique's wiki `color` field."""
    cols = re.findall(r'\{\{\s*colou?r\|#?([0-9A-Fa-f]{6})', raw or '')
    if not cols:
        return None
    c1 = '#' + cols[0].upper()
    c2 = '#' + (cols[1].upper() if len(cols) > 1 else 'FFFFFF')
    return c1, c2


def behaviour(title):
    _, ib, _ = W.pages()
    v = ib[title]
    classes = W.links(v['fields'].get('class', ''))
    n = title.lower()
    # a few names always win (the class field lists every variant)
    for rx, beh, extra in KEYS[:5]:
        if re.search(rx, n):
            return beh, dict(extra)
    for cl, beh, extra in CLASS_BEH:
        if cl in classes:
            return beh, dict(extra)
    for rx, beh, extra in KEYS:
        if re.search(rx, n):
            return beh, dict(extra)
    cats = ' '.join(v['cats']).lower()
    if 'energy waves' in cats:
        return 'beam', {'range': 40, 'width': 1.0, 'pierce': 1}
    if 'energy sphere' in cats:
        return 'projectile', {'range': 32, 'explode': 2}
    if 'barrage' in cats:
        return 'barrage', {'count': 10}
    if 'blade' in cats:
        return 'slash', {'range': 8}
    if 'explosive' in cats:
        return 'area_burst', {'radius': 6}
    if 'restraining' in cats:
        return 'freeze_frame', {}
    if 'defensive' in cats:
        return 'infinity', {}
    if 'supportive' in cats:
        return 'self', {'self_effects': 'regeneration:8:1', 'heal': 20}
    if 'magic' in cats:
        return 'mark', {'effects': 'slowness:6:1'}
    if 'psychic' in cats:
        return 'pull', {'radius': 9}
    if 'eye' in cats:
        return 'beam', {'range': 30, 'width': 0.4}
    if 'mouth' in cats:
        return 'beam', {'range': 34, 'width': 1.0}
    if 'kiai' in cats:
        return 'repulse', {'radius': 5, 'knockback': 3.0}
    return 'strike', {}


ULT = re.compile(r'spirit bomb|final|super|ultimate|big bang|kamehameha x10|10x|instant kill|full power|planet|universe|god|hakai|'
                 r'max|gigantic|omega|supernova|death ball|destruction|sphere of destruction|dragon fist|explosion', re.I)


def damage_for(beh, grade, stage, ult=False):
    if beh in ('self', 'infinity', 'summon', 'blink', 'codegeass:future_sight'):
        return None
    base = 10 + grade * 3.4
    mult = {'beam': 1.35, 'eruption': 1.5, 'area_burst': 1.15, 'barrage': 0.55, 'projectile': 0.95, 'field': 0.35, 'freeze_frame': 0.4,
            'swap': 0.3, 'pull': 0.8, 'vortex': 0.9, 'repulse': 0.9, 'construct': 1.0, 'mark': 0.4, 'slash': 1.05}.get(beh, 1.0)
    return round(base * mult * [1.0, 1.6, 2.4][min(stage, 2)] * (1.5 if ult else 1.0), 1)


def ability(title, grade, stage):
    """A technique page as an ability dict (see powers.A) for a user of `grade` at `stage`."""
    _, ib, _ = W.pages()
    v = ib[title]
    beh, extra = behaviour(title)
    ult = bool(ULT.search(title)) and beh not in ('self', 'infinity', 'blink')
    name = W.strip(v['fields'].get('name') or '') or title
    name = re.sub(r'\s*\((?:technique|attack|move)\)$', '', name)[:48] or title[:48]
    a = A(W.slug(title)[:40], name, beh, stage, damage_for(beh, grade, stage, ult), ult=ult, **extra)
    a['palette'] = palette(v['fields'].get('color', ''))
    a['wiki'] = title
    return a


def users_of():
    """character title -> technique titles in wiki order (a technique's inventor first)."""
    p, ib, _ = W.pages()
    out = {}
    for t, v in sorted(ib.items()):
        if v['template'] != 'Infobox Technique' or kind(t) != 'technique':
            continue
        inv = set(W.users(v['fields'].get('inventor', '')))
        fame = len(p[t]['text']) if t in p else 0
        game = 'Video game techniques' in v['cats']
        us = W.users(v['fields'].get('user', ''), cited=True)
        for k, (u, ref) in enumerate(us):
            # signature moves first: the inventor's own, then the most written-about, video game extras last;
            # generic moves everyone uses (Finger Beam, Ki Sense...) sink
            score = (5 if u in inv else 0) + (0 if game else 2) + min(2.5, fame / 6000.0) - min(1.5, k * 0.05) - min(3.0, len(us) / 12.0) - (1.5 if ref else 0)
            out.setdefault(u, []).append((-score, t))
    return {u: [t for _, t in sorted(ts)] for u, ts in out.items()}


def transformations_of():
    """character title -> transformation page titles they use."""
    _, ib, _ = W.pages()
    out = {}
    for t, v in sorted(ib.items()):
        if v['template'] != 'Infobox Technique' or kind(t) != 'transformation':
            continue
        for u in W.users(v['fields'].get('user', '')):
            out.setdefault(u, []).append(t)
    return out


def all_of(k):
    _, ib, _ = W.pages()
    return [t for t, v in sorted(ib.items()) if v['template'] == 'Infobox Technique' and kind(t) == k]
