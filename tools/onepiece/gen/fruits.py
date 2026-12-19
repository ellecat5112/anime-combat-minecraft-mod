"""Every Devil Fruit on the wiki: its name, class, users, colours and techniques, and a painted icon.

A fruit is an item: eating it grants the fruit's own power (its techniques in three stages:
Fruit > Mastery > Awakening, or for a Zoan: Hybrid Point > Beast Point > Awakening). The class
decides how the fruit looks and fights: Logia techniques lean on their element, Zoan ones on
their beast.
"""
import math
import random
import re

from PIL import Image

import wikitext as W
from powers import A, behaviour, element_of, damage_for

ZOAN_BEASTS = [   # (fruit or model keyword, body plan for the full beast form)
    (r'hito hito|\bhuman\b|nika|daibutsu|buddha|onyudo', 'human'),
    (r'seiryu|azure dragon|dragon', 'dragon'), (r'phoenix|tori tori|bird|falcon|eagle|pteranodon|albatross|owl|condor|crow', 'bird'),
    (r'hebi|snake|anaconda|python|yamata|king cobra', 'serpent'), (r'spinosaurus|brachiosaurus|triceratops|allosaurus|pachy|ryu ryu', 'dino'),
    (r'inu|wolf|dog|kyubi|fox|okuchi|jackal|dachshund', 'hound'), (r'neko|leopard|jaguar|tiger|lion|cat|saber', 'cat'),
    (r'zou|elephant|mammoth|mammal', 'elephant'), (r'\buma\b|horse|pegasus|unicorn|ushi|bison|giraffe|cow|ox', 'horse'),
    (r'mushi|insect|kabutomushi|beetle|hornet|bee|spider|kumo|centipede', 'bug'), (r'mogu|mole|sara sara|axolotl|kame|turtle|rat|squirrel', 'critter'),
]


def beast_of(text):
    t = text.lower()
    for rx, kind in ZOAN_BEASTS:
        if re.search(rx, t):
            return kind
    return 'hound'


def fclass(f):
    t = W.field(f, 'type').lower()
    if 'mythical' in t:
        return 'mythical_zoan'
    if 'ancient' in t:
        return 'ancient_zoan'
    if 'artificial' in t or 'smile' in t:
        return 'artificial_zoan'
    if 'zoan' in t:
        return 'zoan'
    if 'logia' in t:
        return 'logia'
    return 'paramecia'


def hexcol(v, default):
    v = (v or '').strip().lstrip('#')
    if re.fullmatch(r'[0-9a-fA-F]{6}', v):
        return '#' + v.upper()
    named = {'white': '#F4F4F4', 'black': '#141414', 'red': '#C82020', 'blue': '#2A5AC8', 'green': '#2E8A3A', 'purple': '#6A2A8A',
             'orange': '#E87A20', 'yellow': '#E8D040', 'pink': '#F0A0C0', 'skyblue': '#87CEEB', 'gold': '#E8B840'}
    return named.get(v.lower(), default)


def display_name(title):
    t = re.sub(r'\s*\((?:Non-Canon|Canon)\)', '', title)
    return t


# ------------------------------------------------------------------------------- fruit icon
def icon(c1, c2, kind, s):
    """A 16x16 Devil Fruit: a swirl-patterned body in the fruit's colour, a curly stem in its text colour."""
    from skins import H
    a, b = H(c1), H(c2)
    dark = tuple(int(v * 0.55) for v in a[:3]) + (255,)
    light = tuple(min(255, int(v * 1.25 + 30)) for v in a[:3]) + (255,)
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    px = im.load()
    rnd = random.Random(s)
    shape = s % 4
    if kind in ('logia',):
        shape = 0
    for y in range(16):
        for x in range(16):
            if shape == 0:        # round
                inside = (x - 7.5) ** 2 + (y - 9) ** 2 <= 31
            elif shape == 1:      # pear
                inside = (x - 7.5) ** 2 / (1 + (y - 6) * 0.06 if y > 6 else 1) + (y - 9.5) ** 2 * 0.9 <= 30 and y >= 4
            elif shape == 2:      # squat, wider
                inside = (x - 7.5) ** 2 * 0.75 + (y - 10) ** 2 * 1.2 <= 34
            else:                 # tall
                inside = (x - 7.5) ** 2 * 1.3 + (y - 9) ** 2 * 0.7 <= 30 and y >= 3
            if not inside:
                continue
            ang = math.atan2(y - 9, x - 7.5)
            r = math.hypot(x - 7.5, y - 9)
            swirl = math.sin(ang * 3 + r * 1.6 + s) > 0.55
            c = dark if swirl else a
            if x + y < 13 and not swirl and rnd.random() < 0.5:
                c = light
            px[x, y] = c
    for y in range(16):       # outline
        for x in range(16):
            if px[x, y][3] and any(not (0 <= x + dx < 16 and 0 <= y + dy < 16) or px[x + dx, y + dy][3] == 0
                                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                px[x, y] = tuple(int(v * 0.4) for v in px[x, y][:3]) + (255,)
    stem = b
    for (x, y) in ((8, 3), (8, 2), (9, 1), (10, 1), (11, 2), (7, 2)):
        if 0 <= y < 16:
            px[x, y] = stem
    px[6, 3] = (60, 130, 50, 255)
    px[5, 3] = (60, 130, 50, 255)
    return im


# ------------------------------------------------------------------------------- the fruits
def build():
    p, ib, _ = W.pages()
    out = []
    seen = set()
    for title in sorted(ib):
        v = ib[title]
        if v['template'] != 'Devil Fruit Box' or '/' in title:
            continue
        f = v['fields']
        fid = W.slug(display_name(title))
        if fid in seen:
            continue
        seen.add(fid)
        kind = fclass(f)
        name = display_name(title)
        english = re.split(r'[;,(]', W.field(f, 'ename'))[0].strip()
        if english.lower() in ('n/a', 'none', '') or len(english) > 40:
            english = ''
        meaning = W.field(f, 'meaning')
        users = [u for u in W.links(f.get('user', '')) if u in ib and ib[u]['template'] == 'Char Box']
        prev = [u for u in W.links(f.get('previous', '')) if u in ib and ib[u]['template'] == 'Char Box']
        text = p[title]['text']
        techs = W.techniques(text)
        for sub, st in sorted(p[title].get('sub', {}).items()):
            if 'Team' in sub:
                continue
            techs += [t for t in W.techniques(st) if t[1].lower() not in {x[1].lower() for x in techs}]
        c1 = hexcol(f.get('backcolor'), '#7A3A9A')
        c2 = hexcol(f.get('textcolor'), '#F0E0A0')
        out.append(dict(id=fid, title=title, name=name, english=english, kind=kind, meaning=meaning, element=element_of(meaning + ' ' + english),
                        users=users, previous=prev, techniques=techs, colors=(c1, c2), beast=beast_of(title + ' ' + english + ' ' + meaning),
                        non_canon='Non-Canon' in title or any('Non-Canon' in c for c in v['cats']), desc=W.lead(text, 300)))
    return out


STAGES = {'paramecia': ('Fruit', 'Mastery', 'Awakening'), 'logia': ('Fruit', 'Intangibility', 'Awakening'),
          'zoan': ('Hybrid Point', 'Beast Point', 'Awakening'), 'ancient_zoan': ('Hybrid Point', 'Ancient Beast', 'Awakening'),
          'mythical_zoan': ('Hybrid Point', 'Mythical Beast', 'Awakening'), 'artificial_zoan': ('Hybrid Point', 'Beast Point', 'Overload')}
STAGE_RX = [(re.compile(r'awaken|gear 5|gear fifth|ultimate|final|ogi|secret|true|god|king|emperor|sun god|dawn', re.I), 2),
            (re.compile(r'gear|beast|full|transform|point|form|great|giant|huge|mega|giga|kong|dai|ultra|super', re.I), 1)]


def stage_of(head, name, desc):
    for rx, st in STAGE_RX:
        if rx.search(head or '') or rx.search(name):
            return st
    return None


def fruit_abilities(fr, grade=7, owners=None, limit=(3, 3, 3)):
    """Abilities from a fruit's techniques, sorted into stages. With `owners` only that user's techniques."""
    techs = fr['techniques']
    if owners is not None:
        mine = []
        for h, n, d, l, g in techs:
            if re.search(r"'s techniques|'s moves", h, re.I) and not any(o.lower() in h.lower() for o in owners):
                continue
            mine.append((h, n, d, l, g))
        techs = mine
    canon = [t for t in techs if not t[4]] + [t for t in techs if t[4]]
    abl, used, count = [], set(), {0: 0, 1: 0, 2: 0}
    for h, n, d, l, g in canon:
        st = stage_of(h, n, d)
        if st is None:
            st = 0 if count[0] < limit[0] else (1 if count[1] < limit[1] else 2)
        if count[st] >= limit[st]:
            continue
        aid = W.slug(n)[:40]
        if not aid or aid in used:
            continue
        used.add(aid)
        beh, extra = behaviour(n, d, fr['element'])
        if fr['kind'].endswith('zoan') and beh in ('swap', 'field') and not fr['element']:
            beh, extra = 'strike', {}
        name = n if not l or len(n) + len(l) > 40 or l.lower() == n.lower() else f'{n} ({l})'
        abl.append(A(aid, name[:48], beh, st, damage_for(beh, grade, st), **extra))
        count[st] += 1
    # every fruit has something at each stage, even with no named techniques on the wiki
    el = fr['element']
    kind = fr['kind']
    base_name = fr['english'] or fr['name']
    if count[0] == 0:
        if kind.endswith('zoan'):
            abl.append(A('beast_claws', 'Beast Strike', 'strike', 0, damage_for('strike', grade, 0)))
        else:
            beh, extra = behaviour(base_name, fr['meaning'], el)
            abl.append(A('fruit_power', f'{base_name}: Power', beh, 0, damage_for(beh, grade, 0), **extra))
    if count[1] == 0:
        if kind.endswith('zoan'):
            abl.append(A('beast_point', 'Beast Point', 'self', 1, None, self_effects='strength:30:2,resistance:30:1,speed:30:0', heal=20))
        elif kind == 'logia':
            abl.append(A('intangibility', 'Elemental Body', 'infinity', 1, None, duration=120, absorption=30))
        else:
            beh, extra = behaviour(base_name + ' burst', fr['meaning'], el)
            abl.append(A('fruit_burst', f'{base_name}: Burst', beh if beh != 'strike' else 'area_burst', 1,
                         damage_for(beh if beh != 'strike' else 'area_burst', grade, 1), **extra))
    if count[2] == 0:
        if kind.endswith('zoan'):
            abl.append(A('awakened_beast', 'Awakened Beast', 'slam', 2, damage_for('slam', grade, 2, True), ult=True, radius=6))
        else:
            beh, extra = ('domain', {'effects': 'slowness:4:1,weakness:4:1'}) if kind == 'paramecia' else ('eruption', {})
            if el in ('ice', 'snow'):
                extra = {'effects': 'slowness:6:3'}
            abl.append(A('awakening', f'Awakening: {base_name}', beh, 2, damage_for(beh, grade, 2), ult=True, **extra))
    top = max(a['stage'] for a in abl)
    last = [a for a in abl if a['stage'] == top and a['behavior'] not in ('blink', 'self', 'infinity')]
    if last:
        last[-1]['ultimate'] = True
        if last[-1]['damage']:
            last[-1]['damage'] = round(last[-1]['damage'] * 1.4, 1)
    return abl
