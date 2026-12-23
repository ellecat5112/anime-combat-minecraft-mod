"""Hand-modelled Marvel suits as wearable 3D armour sets.

Built with the shared armour kit in tools/armor3d (core.Piece / C / shell, parts.py helpers), like
tools/onepiece/gen/op_armor.py: layered cubes on the player's head, body, arms and legs (anchor-local,
y down, -z is the front), with swaying capes. content.py emits each piece with core.emit and writes an
empty equipment asset so 26.4 draws only the 3D look.
"""
import os
import sys

import numpy as np

ARMOR3D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'armor3d')
sys.path.append(ARMOR3D)
from core import C, Piece, shell  # noqa: E402
from parts import (FN, arm_pair, leg_pair, torso, sleeve, collar_ring, buttons, belt, boot, trousers, waist,  # noqa: E402,F401
                   skirt_panel, d_hstripe, d_vstripe, d_disc, d_grid, pauldron, lames)

NS = 'marvel'
SETS = []
FRONT = ('north',)


def _rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.0


# ------------------------------------------------------------------ decals (reg is h x w x 3, row 0 at the top)
def d_star(col, cx=0.5, cy=0.4, r=0.32):
    c = _rgb(col)

    def f(reg, face):
        h, w = reg.shape[:2]
        Y, X = np.mgrid[0:h, 0:w] + 0.5
        x, y = (X - cx * w) / (r * w), (Y - cy * h) / (r * w)
        ang = np.arctan2(y, x) + np.pi / 2
        rad = np.hypot(x, y)
        lim = 0.45 + 0.55 * np.abs(np.cos(2.5 * ang)) ** 3
        reg[rad < lim] = c
    return f


def d_spider(col, cx=0.5, cy=0.38, s=1.0):
    c = _rgb(col)

    def f(reg, face):
        h, w = reg.shape[:2]
        Y, X = np.mgrid[0:h, 0:w] + 0.5
        x, y = (X - cx * w) / (w * 0.5 * s), (Y - cy * h) / (h * 0.5 * s)
        body = (x / 0.12) ** 2 + (y / 0.32) ** 2 < 1
        legs = np.zeros_like(body)
        for k in (-0.2, -0.05, 0.08, 0.22):
            legs |= (np.abs(np.abs(x) - (0.15 + 0.5 * np.abs(y - k))) < 0.06) & (np.abs(y - k) < 0.3) & (np.abs(x) < 0.55)
        reg[body | legs] = c
    return f


def d_web(col, step=3):
    c = _rgb(col)

    def f(reg, face):
        h, w = reg.shape[:2]
        Y, X = np.mgrid[0:h, 0:w]
        cx = w / 2.0
        line = ((X - cx).astype(int) % step == 0) | (Y % step == 0)
        reg[line] = reg[line] * 0.3 + c * 0.7
    return f


def d_lenses(col='#F4F4F8', rim='#101014', y=0.45, size=0.22, slant=True):
    c, rc = _rgb(col), _rgb(rim)

    def f(reg, face):
        h, w = reg.shape[:2]
        Y, X = np.mgrid[0:h, 0:w] + 0.5
        for side in (-1, 1):
            x = (X - (0.5 + side * 0.24) * w) / (size * w)
            yy = (Y - y * h) / (size * h * 0.8) + (side * x * 0.5 if slant else 0)
            d = x ** 2 + yy ** 2
            reg[d < 1.6] = rc
            reg[d < 1.0] = c
    return f


def d_slits(col, y=0.45, h_=0.08, gap=0.08):
    c = _rgb(col)

    def f(reg, face):
        hh, w = reg.shape[:2]
        y0 = int(hh * y)
        for x0, x1 in ((0.14, 0.5 - gap), (0.5 + gap, 0.86)):
            reg[y0:max(y0 + 1, int(hh * (y + h_))), int(w * x0):int(w * x1)] = c
    return f


def d_letter(col, kind):
    c = _rgb(col)

    def f(reg, face):
        h, w = reg.shape[:2]
        Y, X = np.mgrid[0:h, 0:w] + 0.5
        x, y = X / w - 0.5, Y / h - 0.45
        if kind == 'x':
            m = (np.abs(np.abs(x) - np.abs(y)) < 0.09) & (np.abs(x) < 0.3) & (np.abs(y) < 0.3)
        elif kind == 'a':
            m = ((np.abs(np.abs(x) - (y + 0.3) * 0.5) < 0.08) & (np.abs(y) < 0.3)) | ((np.abs(y - 0.08) < 0.05) & (np.abs(x) < 0.2))
        elif kind == 'four':
            m = ((np.abs(x + 0.08) < 0.06) & (np.abs(y) < 0.28)) | ((np.abs(x - 0.1) < 0.06) & (np.abs(y) < 0.28)) | \
                ((np.abs(y - 0.05) < 0.05) & (np.abs(x) < 0.2))
            ring = np.abs(np.hypot(x, y) - 0.34) < 0.05
            m = m | ring
        elif kind == 'moon':
            r1, r2 = np.hypot(x, y) < 0.3, np.hypot(x - 0.12, y) < 0.25
            m = r1 & ~r2
        elif kind == 'skull':
            m = (np.hypot(x / 0.28, (y + 0.06) / 0.3) < 1) & ~((np.hypot(np.abs(x) - 0.11, y + 0.04) < 0.08) | ((np.abs(x) < 0.03) & (np.abs(y - 0.12) < 0.05)))
            m |= (np.abs(np.abs(x) - 0.1) < 0.06) & (y > 0.2) & (y < 0.5)
        elif kind == 'dd':              # Daredevil's interlocked DD
            m = np.zeros_like(x, bool)
            for ox in (-0.1, 0.06):
                xx = x - ox
                m |= ((np.abs(xx + 0.08) < 0.04) & (np.abs(y) < 0.22)) | ((np.abs(np.hypot(np.maximum(xx + 0.08, 0) / 0.18, y / 0.22) - 1) < 0.2) & (xx > -0.08))
        elif kind == 'bolt':
            m = (np.abs(x - (-y * 0.6)) < 0.08) & (np.abs(y) < 0.32)
        elif kind == 'claws':
            m = np.zeros_like(x, bool)
            for k in (-0.15, 0, 0.15):
                m |= (np.abs(x - k - y * 0.3) < 0.03) & (np.abs(y) < 0.3)
        else:
            m = np.hypot(x, y) < 0.25
        reg[m] = c
    return f


def d_tri_arc(col='#E8FCFF', rim='#40C8F0'):
    c, rc = _rgb(col), _rgb(rim)

    def f(reg, face):
        h, w = reg.shape[:2]
        Y, X = np.mgrid[0:h, 0:w] + 0.5
        x, y = X / w - 0.5, Y / h - 0.5
        tri = (y > -0.28) & (y < 0.2) & (np.abs(x) < (0.2 - y) * 0.55)
        reg[tri] = rc
        reg[tri & (np.abs(x) < (0.2 - y) * 0.35) & (y > -0.18)] = c
    return f


# ------------------------------------------------------------------ helpers
def new_set(sid, name, bonus, defense, rarity='rare', owner=None):
    s = dict(id=sid, name=name, bonus=bonus, defense=defense, rarity=rarity, pieces={}, owner=owner)
    SETS.append(s)
    return s


def piece(s, pid, slot):
    p = Piece(NS, pid, slot)
    s['pieces'][slot] = p
    return p


def cape(p, col, lining=None, length=19.0, top=-0.4, wide=0.8, amp=0.5, collar=None, mat='fold'):
    p.add('body', [C(-4 - wide + 0.2, top, 2.5, 8 + 2 * wide - 0.4, length - 0.2, 0.2, 'cloth', lining or col),
                   C(-4 - wide, top, 2.7, 8 + 2 * wide, length, 0.6, mat, col)], anim='sway', amp=amp, pivot=(0, top, 2.6))
    if collar:
        p.add('body', [C(-4.8, -3.2, 1.6, 9.6, 3.4, 0.8, 'fold', collar), C(-5.4, -3.0, -1.6, 0.8, 3.2, 3.4, 'fold', collar),
                       C(4.6, -3.0, -1.6, 0.8, 3.2, 3.4, 'fold', collar)])


def full_mask(col, lens='#F4F4F8', rim='#101014', mat='cloth', web=None, extra=None, slant=True, m=0.35):
    dec = [(FRONT, d_lenses(lens, rim, slant=slant))]
    if web:
        dec = [(('north', 'south', 'east', 'west', 'up'), d_web(web))] + dec
    return [shell('head', m, -8, 0, mat, col, decal=dec + (extra or []))]


def suit_top(p, col, emblem=None, sides=None, web=None, arms=None, gloves=None, mat='cloth', m=0.35, belt_col=None, chest=None):
    dec = []
    if web:
        dec.append((('north', 'south', 'east', 'west'), d_web(web)))
    if emblem:
        dec.append((FRONT, emblem))
    cubes = [torso(col, m, mat=mat, decal=dec)]
    if sides:
        cubes += [C(-4 - m - 0.05, 0, -2 - m, 0.3, 12, 4 + 2 * m, mat, sides), C(4 + m - 0.25, 0, -2 - m, 0.3, 12, 4 + 2 * m, mat, sides)]
    if chest:
        cubes += chest
    if belt_col:
        cubes += belt(belt_col, 9.4, 1.4, m + 0.15)
    p.add('body', cubes)
    a = [shell('right_arm', m, -2, 10, mat, arms or col, decal=[(('north', 'south', 'east', 'west'), d_web(web))] if web else [])]
    if gloves:
        a.append(shell('right_arm', m + 0.15, 6.5, 10, mat, gloves))
    arm_pair(p, a)


def suit_legs(p, col, web=None, mat='cloth', m=0.32, trunks=None):
    dec = [(('north', 'south', 'east', 'west'), d_web(web))] if web else []
    p.add('body', waist(trunks or col, m=m + 0.1))
    leg_pair(p, [shell('right_leg', m, -0.2, 11, mat, col, decal=dec)])


def suit_boots(p, col, top=6.0, mat='leather', sole='#101014', web=None, toe=False):
    cubes = boot(col, top, 0.5, sole=sole, toe=toe, mat=mat)
    if web:
        cubes[0].decal = [(('north', 'south', 'east', 'west'), d_web(web))]
    leg_pair(p, cubes)


def armor_helm(col, face, lens='#E8FCFF', mat='metal'):
    return [shell('head', 0.55, -8.2, 0.2, mat, col),
            C(-3.6, -6.4, -4.75, 7.2, 5.8, 0.4, mat, face, decal=[(FRONT, d_slits(lens, 0.28, 0.12, 0.1))])]


def armor_plates(col, trim, mat='metal'):
    return [torso(col, 0.6, mat=mat), C(-4.4, 0.4, -2.9, 8.8, 5.0, 0.6, mat, trim), C(-3.6, 6.0, -2.8, 7.2, 3.4, 0.5, mat, trim)]


# ============================================================================ Spider-Man (classic)
RED, BLUE, WEB = '#C01A22', '#1A3A9A', '#2A0A0E'
s = new_set('spider_suit', 'Spider-Man Suit', [('minecraft:jump_boost', 2), ('minecraft:speed', 1), ('minecraft:night_vision', 0)],
            [2, 5, 4, 2], 'epic', 'spider_man')
suit_top(piece(s, 'spider_man_torso', 'chestplate'), RED, emblem=d_spider('#101014'), sides=BLUE, web=WEB)
p = s['pieces']['chestplate']
p.add('body', [C(-2.0, 3.0, 1.9, 4.0, 5.0, 0.6, 'cloth', RED, decal=[(('south',), d_spider(RED, s=1.2))])])
p = piece(s, 'spider_man_mask', 'helmet')
p.add('head', full_mask(RED, web=WEB))
suit_legs(piece(s, 'spider_man_leggings', 'leggings'), BLUE, trunks=BLUE)
suit_boots(piece(s, 'spider_man_boots', 'boots'), RED, web=WEB, mat='cloth', sole=RED)

# ============================================================================ Symbiote black suit
s = new_set('symbiote_suit', 'Black Symbiote Suit', [('minecraft:strength', 1), ('minecraft:jump_boost', 2), ('minecraft:regeneration', 0)],
            [3, 6, 5, 2], 'epic', 'venom')
BLK = '#0C0C12'
suit_top(piece(s, 'symbiote_torso', 'chestplate'), BLK, emblem=d_spider('#F4F4F8', s=1.6), mat='metal')
p = piece(s, 'symbiote_mask', 'helmet')
p.add('head', full_mask(BLK, lens='#F4F4F8', rim=BLK, mat='metal'))
p.add('body', [C(-4.4, -0.8, 2.4, 1.2, 6.0, 0.6, 'metal', BLK), C(3.2, 1.0, 2.4, 1.2, 5.0, 0.6, 'metal', BLK)], anim='sway', amp=0.6,
      pivot=(0, -0.8, 2.4))      # tendrils on the back
suit_legs(piece(s, 'symbiote_leggings', 'leggings'), BLK, mat='metal')
suit_boots(piece(s, 'symbiote_boots', 'boots'), BLK, mat='metal', sole=BLK)

# ============================================================================ Iron Spider
s = new_set('iron_spider', 'Iron Spider Armour', [('minecraft:jump_boost', 2), ('minecraft:resistance', 1), ('minecraft:speed', 1)],
            [3, 7, 5, 3], 'epic', 'spider_man')
GOLD = '#E0B040'
p = piece(s, 'iron_spider_torso', 'chestplate')
suit_top(p, '#B01820', emblem=d_spider(GOLD, s=1.3), sides='#1A2A70', mat='metal')
for k, (x, y) in enumerate(((-3.6, 1.0), (2.2, 1.0), (-3.8, 4.0), (2.4, 4.0))):   # the four waldoes, folded on the back
    p.add('body', [C(x, y, 2.6, 1.4, 1.0, 1.0, 'gold', GOLD), C(x + (0 if x < 0 else 0.4), y + 1.0, 3.2, 1.0, 5.0, 0.8, 'gold', GOLD)],
          anim='sway', amp=0.25, pivot=(x, y, 2.6))
p = piece(s, 'iron_spider_mask', 'helmet')
p.add('head', full_mask('#B01820', lens='#F4F4F8', rim=GOLD, mat='metal'))
suit_legs(piece(s, 'iron_spider_leggings', 'leggings'), '#1A2A70', mat='metal')
suit_boots(piece(s, 'iron_spider_boots', 'boots'), '#B01820', mat='metal', sole=GOLD)

# ============================================================================ Iron Man Mark III
s = new_set('iron_man_mk3', 'Iron Man Armour (Mark III)', [('minecraft:resistance', 2), ('minecraft:strength', 1), ('minecraft:fire_resistance', 0)],
            [4, 9, 7, 4], 'epic', 'iron_man')
IR, IG, ARC = '#A01818', '#E0B040', '#E8FCFF'
p = piece(s, 'iron_man_helmet', 'helmet')
p.add('head', armor_helm(IR, IG, ARC))
p = piece(s, 'iron_man_chest', 'chestplate')
p.add('body', armor_plates(IR, '#B02020') + [C(-1.2, 2.2, -3.3, 2.4, 2.4, 0.5, 'glow', ARC, decal=[(FRONT, d_disc('#FFFFFF', 0.5, 0.5, 0.7))]),
                                            C(-4.7, 8.8, -2.9, 9.4, 1.4, 5.8, 'metal', IG)])
arm_pair(p, [shell('right_arm', 0.6, -2, 10, 'metal', IR), shell('right_arm', 0.75, 5.5, 8.5, 'metal', IG),
             C(-3.0, -3.2, -2.8, 5.0, 2.6, 5.6, 'metal', IR), C(-1.6, 9.8, -1.6, 1.8, 0.4, 1.8, 'glow', ARC)])
p = piece(s, 'iron_man_legs', 'leggings')
p.add('body', waist(IG, m=0.6))
leg_pair(p, [shell('right_leg', 0.55, -0.2, 11, 'metal', IR), shell('right_leg', 0.7, 3.5, 6.0, 'metal', IG)])
p = piece(s, 'iron_man_boots', 'boots')
leg_pair(p, boot(IR, 7.0, 0.65, sole=IG, toe=False, mat='metal') + [C(-1.2, 12.0, -1.2, 2.4, 0.3, 2.4, 'glow', ARC)])

# ============================================================================ Iron Man Mark 85 (nanotech)
s = new_set('iron_man_mk85', 'Iron Man Armour (Mark 85)', [('minecraft:resistance', 2), ('minecraft:strength', 2), ('minecraft:speed', 1)],
            [5, 10, 8, 5], 'epic', 'iron_man')
NR = '#8A1A20'
p = piece(s, 'mark_85_helmet', 'helmet')
p.add('head', armor_helm(NR, '#D8A838', ARC))
p = piece(s, 'mark_85_chest', 'chestplate')
p.add('body', armor_plates(NR, '#D8A838') + [C(-1.6, 2.0, -3.4, 3.2, 2.6, 0.6, 'glow', ARC, decal=[(FRONT, d_tri_arc())])])
arm_pair(p, [shell('right_arm', 0.6, -2, 10, 'metal', NR), shell('right_arm', 0.72, 6, 9, 'metal', '#D8A838'),
             C(-3.2, -3.2, -2.8, 5.2, 2.4, 5.6, 'metal', '#D8A838')])
p = piece(s, 'mark_85_legs', 'leggings')
p.add('body', waist('#D8A838', m=0.6))
leg_pair(p, [shell('right_leg', 0.55, -0.2, 11, 'metal', NR), shell('right_leg', 0.7, 1, 4.5, 'metal', '#D8A838')])
p = piece(s, 'mark_85_boots', 'boots')
leg_pair(p, boot(NR, 7.0, 0.65, sole='#D8A838', toe=False, mat='metal'))

# ============================================================================ War Machine
s = new_set('war_machine', 'War Machine Armour', [('minecraft:resistance', 3), ('minecraft:strength', 1)], [5, 10, 8, 4], 'epic', 'war_machine')
WM, WD = '#5A5E66', '#2A2C32'
p = piece(s, 'war_machine_helmet', 'helmet')
p.add('head', armor_helm(WM, WD, '#F0F8FF'))
p = piece(s, 'war_machine_chest', 'chestplate')
p.add('body', armor_plates(WM, WD) + [C(-1.2, 2.2, -3.3, 2.4, 2.4, 0.5, 'glow', '#F0F8FF')])
p.add('body', [C(2.6, -4.6, -1.4, 1.6, 1.6, 6.0, 'steel', WD), C(2.4, -5.2, -0.2, 2.0, 2.0, 2.4, 'steel', WM)])   # the shoulder gun
arm_pair(p, [shell('right_arm', 0.65, -2, 10, 'metal', WM), C(-3.2, -3.4, -2.9, 5.4, 2.8, 5.8, 'metal', WD)])
p = piece(s, 'war_machine_legs', 'leggings')
p.add('body', waist(WD, m=0.6))
leg_pair(p, [shell('right_leg', 0.6, -0.2, 11, 'metal', WM)])
p = piece(s, 'war_machine_boots', 'boots')
leg_pair(p, boot(WD, 7.0, 0.7, sole=WD, toe=False, mat='metal'))

# ============================================================================ Captain America (classic)
CB, CR, CW = '#1E3A8A', '#C02028', '#F2F2F4'
s = new_set('captain_america_suit', 'Captain America Uniform', [('minecraft:strength', 1), ('minecraft:resistance', 1), ('minecraft:speed', 0)],
            [3, 7, 5, 3], 'epic', 'captain_america')
p = piece(s, 'captain_america_cowl', 'helmet')
p.add('head', [shell('head', 0.35, -8.2, -2.6, 'cloth', CB, decal=[(FRONT, d_letter(CW, 'a'))]),
               shell('head', 0.35, -2.6, 0, 'cloth', CB, mz=0.35, zoff=0)])
p.add('head', [C(-4.6, -6.2, -1.0, 0.5, 2.0, 2.0, 'cloth', CW, decal=[(('west',), d_hstripe('#C8C8D0', 0.3, 0.7))]),
               C(4.1, -6.2, -1.0, 0.5, 2.0, 2.0, 'cloth', CW)])
p = piece(s, 'captain_america_tunic', 'chestplate')
suit_top(p, CB, emblem=d_star(CW, cy=0.3, r=0.28), belt_col='#5A3A20', gloves=CR,
         chest=[C(-4.4, 5.0, -2.45, 8.8, 4.2, 0.2, 'cloth', CW, decal=[(FRONT, d_vstripe(CR, 0.0, 0.17)), (FRONT, d_vstripe(CR, 0.33, 0.5)),
                                                                          (FRONT, d_vstripe(CR, 0.66, 0.83))])])
p.add('body', [C(-4.6, 2.0, 2.3, 9.2, 0.8, 0.5, 'leather', '#5A3A20')])
p = piece(s, 'captain_america_trousers', 'leggings')
suit_legs(p, CB)
p = piece(s, 'captain_america_boots', 'boots')
suit_boots(p, CR, top=5.0, sole='#5A1010')

# ============================================================================ Captain America (stealth, MCU)
s = new_set('stealth_suit', 'Captain America Stealth Suit', [('minecraft:strength', 1), ('minecraft:speed', 1), ('minecraft:resistance', 0)],
            [3, 7, 5, 3], 'epic', 'captain_america')
SN = '#1C2638'
p = piece(s, 'stealth_suit_helmet', 'helmet')
p.add('head', [shell('head', 0.45, -8.3, -4.2, 'plate', SN), C(-0.4, -8.8, -4.6, 0.8, 3.6, 0.4, 'flat', '#C8CCD4')])
p = piece(s, 'stealth_suit_tunic', 'chestplate')
suit_top(p, SN, emblem=d_star('#C8CCD4', cy=0.32, r=0.22), mat='plate', belt_col='#3A2A1E', gloves='#3A2A1E',
         chest=[C(-4.5, 3.8, -2.55, 9.0, 0.6, 0.3, 'plate', '#C8CCD4')])
p = piece(s, 'stealth_suit_trousers', 'leggings')
suit_legs(p, SN, mat='plate')
p = piece(s, 'stealth_suit_boots', 'boots')
suit_boots(p, '#2A2018', top=6.5)

# ============================================================================ Thor
s = new_set('thor_armor', 'Armour of Thor', [('minecraft:strength', 2), ('minecraft:resistance', 1)], [4, 8, 6, 3], 'epic', 'thor')
TS, TC = '#8A8E98', '#B01A1A'
p = piece(s, 'thor_helmet', 'helmet')
p.add('head', [shell('head', 0.5, -8.3, -5.0, 'metal', TS, my=0.2), C(-4.6, -5.4, -4.7, 9.2, 0.7, 2.0, 'metal', '#C8CCD4'),
               C(-0.6, -9.0, -4.6, 1.2, 1.0, 9.2, 'metal', '#C8CCD4')])                                            # brow and crest
for sx in (-1, 1):  # Thor's winged helm: three swept-back feathers on each side
    x = 4.5 if sx > 0 else -5.5
    p.add('head', [C(x, -7.6, -1.6, 1.0, 1.6, 2.6, 'metal', TS)])
    for k, (h, z) in enumerate(((5.0, -0.6), (4.0, 0.8), (3.0, 2.2))):
        p.add('head', [C(x + sx * 0.3, -7.6 - h, z, 0.8, h, 1.2, 'metal', '#C8CCD4' if k == 0 else TS)],
              pivot=(x + 0.5, -7.6, z + 0.6), rot=[-20 - 12 * k, 0, sx * 12])
p = piece(s, 'thor_cuirass', 'chestplate')
p.add('body', [torso('#2A2A34', 0.5), C(-4.6, 0.6, -2.95, 9.2, 7.0, 0.5, 'metal', TS)] +
      [C(-3.6 + 2.4 * i, 1.4 + 3.0 * j, -3.25, 1.8, 1.8, 0.4, 'metal', '#C8CCD4') for i in range(4) for j in range(2)] +
      belt('#2A2A34', 9.0, 2.0, 0.7))
cape(p, TC, '#8A1010', collar=None, length=21)
arm_pair(p, [shell('right_arm', 0.4, -2, 3.5, 'cloth', '#2A2A34'), shell('right_arm', 0.6, 5.5, 10, 'metal', TS)])
p = piece(s, 'thor_leggings', 'leggings')
suit_legs(p, '#2A2A34')
p = piece(s, 'thor_boots', 'boots')
suit_boots(p, '#2A2A34', top=4.5, sole='#101014', mat='leather')

# ============================================================================ Black Panther
s = new_set('panther_habit', 'Black Panther Habit', [('minecraft:speed', 2), ('minecraft:jump_boost', 1), ('minecraft:night_vision', 0)],
            [4, 8, 6, 3], 'epic', 'black_panther')
PB, PS, PK = '#14141A', '#B8BCC8', '#C8A0FF'
p = piece(s, 'panther_mask', 'helmet')
p.add('head', [shell('head', 0.4, -8.2, 0.2, 'metal', PB, decal=[(FRONT, d_lenses('#E8E8F0', PS, size=0.16))]),
               C(-3.8, -9.0, -1.6, 1.4, 1.4, 1.4, 'metal', PB), C(2.4, -9.0, -1.6, 1.4, 1.4, 1.4, 'metal', PB)])   # ears
p = piece(s, 'panther_habit', 'chestplate')
suit_top(p, PB, mat='metal', chest=[C(-3.8, -0.4, -2.65, 7.6, 1.0, 0.3, 'metal', PS), C(-0.3, 0.6, -2.65, 0.6, 7, 0.3, 'glow', PK),
                                    C(-3.6, 2.2, -2.65, 2.6, 0.4, 0.3, 'metal', PS), C(1.0, 2.2, -2.65, 2.6, 0.4, 0.3, 'metal', PS)])
arm_pair(p, [C(-2.2, 9.6, -1.8, 0.5, 2.0, 0.5, 'metal', PS), C(-1.0, 9.6, -1.8, 0.5, 2.0, 0.5, 'metal', PS)])   # claws
p = piece(s, 'panther_leggings', 'leggings')
suit_legs(p, PB, mat='metal')
p = piece(s, 'panther_boots', 'boots')
suit_boots(p, PB, mat='metal', sole=PS)

# ============================================================================ Wolverine (yellow and blue)
s = new_set('wolverine_suit', 'Wolverine Suit', [('minecraft:regeneration', 1), ('minecraft:strength', 1)], [3, 6, 5, 2], 'epic', 'wolverine')
WY, WB = '#E8C020', '#1A3A9A'
p = piece(s, 'wolverine_cowl', 'helmet')
p.add('head', [shell('head', 0.35, -8.2, -2.4, 'cloth', WB, decal=[(FRONT, d_lenses('#F4F4F8', '#101014', y=0.65, size=0.2))]),
               C(-5.4, -10.6, -2.0, 1.4, 5.0, 1.0, 'cloth', WB), C(4.0, -10.6, -2.0, 1.4, 5.0, 1.0, 'cloth', WB)])   # the fins
p = piece(s, 'wolverine_tunic', 'chestplate')
suit_top(p, WY, sides=WB, arms=WY, gloves=WB, belt_col='#C01A22',
         chest=[C(-4.4, 0, -2.45, 3.0, 8.5, 0.2, 'cloth', WB), C(1.4, 0, -2.45, 3.0, 8.5, 0.2, 'cloth', WB)])
p = piece(s, 'wolverine_trousers', 'leggings')
suit_legs(p, WY, trunks=WB)
p = piece(s, 'wolverine_boots', 'boots')
suit_boots(p, WB, top=5.0)

# ============================================================================ Deadpool
s = new_set('deadpool_suit', 'Deadpool Suit', [('minecraft:regeneration', 2), ('minecraft:speed', 0)], [3, 6, 5, 2], 'epic', 'deadpool')
DR, DK = '#9A1018', '#101014'
p = piece(s, 'deadpool_mask', 'helmet')
p.add('head', full_mask(DR, extra=[(FRONT, d_disc(DK, 0.28, 0.45, 2.2)), (FRONT, d_disc(DK, 0.72, 0.45, 2.2))], rim=DK, lens='#F4F4F8'))
p = piece(s, 'deadpool_suit_top', 'chestplate')
suit_top(p, DR, sides=DK, gloves=DK, belt_col=DK, chest=[C(-1.4, 9.2, -3.3, 2.8, 2.0, 0.4, 'gold', '#C8A030')])
p.add('body', [C(-4.0, -1.0, 2.5, 1.2, 12.0, 1.0, 'leather', DK), C(2.8, -1.0, 2.5, 1.2, 12.0, 1.0, 'leather', DK)] +
      [C(-3.8, -4.0, 2.7, 0.8, 3.4, 0.8, 'steel', '#C8C8D0'), C(3.0, -4.0, 2.7, 0.8, 3.4, 0.8, 'steel', '#C8C8D0')])   # katana sheaths
p = piece(s, 'deadpool_trousers', 'leggings')
suit_legs(p, DR)
p = piece(s, 'deadpool_boots', 'boots')
suit_boots(p, DK, top=5.5)

# ============================================================================ Doctor Strange (Cloak of Levitation)
s = new_set('sorcerer_supreme', "Sorcerer Supreme's Vestments", [('minecraft:slow_falling', 0), ('minecraft:regeneration', 0), ('minecraft:resistance', 1)],
            [2, 6, 5, 2], 'epic', 'doctor_strange')
SB, SC, SY = '#1E2A5A', '#B01A1A', '#E8C040'
p = piece(s, 'eye_of_agamotto', 'helmet')
p.add('body', [C(-1.2, 0.2, -3.1, 2.4, 2.4, 0.6, 'gold', SY), C(-0.6, 0.8, -3.4, 1.2, 1.2, 0.4, 'glow', '#40F070')])
p.add('head', [C(-4.6, -8.2, -0.6, 9.2, 0.6, 4.8, 'fold', '#1C1C22')])          # swept-back hair with grey temples
p = piece(s, 'cloak_of_levitation', 'chestplate')
p.add('body', [torso(SB, 0.45), C(-4.6, 0, -2.9, 2.6, 11, 0.4, 'fold', '#3A2A1E'), C(2.0, 0, -2.9, 2.6, 11, 0.4, 'fold', '#3A2A1E')] +
      belt('#3A2A1E', 6.5, 4.0, 0.7, mat='leather', buckle=SY))
cape(p, SC, '#5A0A10', length=24, wide=1.4, collar=SC, amp=0.7)
arm_pair(p, [sleeve(SB, 0.5, 10), shell('right_arm', 0.6, 6, 10, 'leather', '#3A2A1E')])
p = piece(s, 'sorcerer_trousers', 'leggings')
suit_legs(p, SB)
leg_pair(p, skirt_panel(SB, 0.0, 9.0, m=0.6, t=0.4))
p = piece(s, 'sorcerer_boots', 'boots')
suit_boots(p, '#3A2A1E', top=6.0)

# ============================================================================ Doctor Doom
s = new_set('doom_armor', "Doctor Doom's Armour", [('minecraft:resistance', 2), ('minecraft:strength', 1), ('minecraft:fire_resistance', 0)],
            [5, 9, 7, 4], 'epic', 'doctor_doom')
DS, DG = '#8A8E96', '#2A5A2A'
p = piece(s, 'doom_mask', 'helmet')
p.add('head', [shell('head', 0.35, -6.6, 0.1, 'metal', DS, decal=[(FRONT, d_slits('#101014', 0.3, 0.1, 0.12))]),
               shell('head', 0.65, -8.5, -0.2, 'fold', DG, mz=0.75, zoff=0.6)])     # the hood over the mask
p = piece(s, 'doom_tunic', 'chestplate')
p.add('body', [torso(DS, 0.55, mat='metal'), C(-4.7, 0, -2.85, 9.4, 12.6, 0.6, 'fold', DG)] + belt('#5A3A20', 8.4, 1.4, 0.9, buckle='#E8C040'))
cape(p, DG, '#1E461E', length=22, wide=1.2)
arm_pair(p, [shell('right_arm', 0.6, -2, 10, 'metal', DS), C(-3.4, -3.2, -2.8, 5.6, 2.8, 5.6, 'metal', DS)])
p = piece(s, 'doom_leggings', 'leggings')
suit_legs(p, DS, mat='metal')
leg_pair(p, skirt_panel(DG, 0.0, 7.0, m=0.65, t=0.4, back=False))
p = piece(s, 'doom_boots', 'boots')
suit_boots(p, DS, top=7, mat='metal', sole='#3A3A40')

# ============================================================================ Loki
s = new_set('loki_garb', "Loki's Asgardian Garb", [('minecraft:invisibility', 0), ('minecraft:speed', 1)], [3, 6, 5, 2], 'epic', 'loki')
LG, LD, LGd = '#1E5A2A', '#101418', '#D8A830'
p = piece(s, 'loki_helmet', 'helmet')
p.add('head', [shell('head', 0.45, -8.3, -4.4, 'gold', LGd),
               C(-4.0, -10.0, -4.2, 1.2, 2.0, 1.2, 'gold', LGd), C(-4.6, -13.0, -4.6, 1.2, 3.2, 1.2, 'gold', LGd),     # horns
               C(2.8, -10.0, -4.2, 1.2, 2.0, 1.2, 'gold', LGd), C(3.4, -13.0, -4.6, 1.2, 3.2, 1.2, 'gold', LGd),
               C(-5.2, -15.0, -5.2, 1.2, 2.2, 1.2, 'gold', LGd), C(4.0, -15.0, -5.2, 1.2, 2.2, 1.2, 'gold', LGd)])
p = piece(s, 'loki_coat', 'chestplate')
p.add('body', [torso(LD, 0.5, mat='leather'), C(-4.6, 0, -2.9, 3.4, 12, 0.5, 'fold', LG), C(1.2, 0, -2.9, 3.4, 12, 0.5, 'fold', LG),
               C(-4.7, 0.4, -3.1, 9.4, 1.0, 0.4, 'gold', LGd)])
cape(p, LG, '#0E2E14', length=22)
arm_pair(p, [shell('right_arm', 0.5, -2, 10, 'leather', LD), shell('right_arm', 0.65, 5, 9, 'gold', LGd)])
p = piece(s, 'loki_trousers', 'leggings')
suit_legs(p, LD, mat='leather')
leg_pair(p, skirt_panel(LD, 0.0, 10.0, m=0.6, t=0.4, front=False))
p = piece(s, 'loki_boots', 'boots')
suit_boots(p, LD, top=4.5)

# ============================================================================ Magneto
s = new_set('magneto_armor', "Magneto's Armour", [('minecraft:resistance', 2), ('minecraft:slow_falling', 0)], [4, 7, 6, 3], 'epic', 'magneto')
MR, MP = '#A0101A', '#5A1E6A'
p = piece(s, 'magneto_helmet', 'helmet')
p.add('head', [shell('head', 0.55, -8.5, -4.6, 'metal', MR), C(-4.8, -4.6, -4.8, 1.4, 4.4, 9.6, 'metal', MR),
               C(3.4, -4.6, -4.8, 1.4, 4.4, 9.6, 'metal', MR), C(-1.2, -9.2, -4.4, 2.4, 1.2, 4.6, 'metal', MR)])
p = piece(s, 'magneto_tunic', 'chestplate')
suit_top(p, MR, gloves=MP, mat='plate', chest=[C(-2.2, -0.2, -2.6, 4.4, 4.0, 0.3, 'plate', MP)])
cape(p, MP, '#3A0E44', length=22, wide=1.2)
p = piece(s, 'magneto_leggings', 'leggings')
suit_legs(p, MR, mat='plate')
p = piece(s, 'magneto_boots', 'boots')
suit_boots(p, MP, top=5)

# ============================================================================ Ghost Rider
s = new_set('ghost_rider', "Ghost Rider's Leathers", [('minecraft:fire_resistance', 0), ('minecraft:strength', 1)], [3, 6, 5, 3], 'epic', 'ghost_rider')
GL, GF = '#1E1A18', '#FF7A10'
p = piece(s, 'flaming_skull', 'helmet')
p.add('head', [shell('head', 0.1, -8, 0, 'flat', '#E8E0C8', decal=[(FRONT, d_letter('#101014', 'skull'))])])
p.add('head', [C(-4.2 + 1.4 * i, -11.0 - (i % 3), -3.0 + (i % 2) * 2, 1.4, 3.0 + (i % 3), 1.4, 'glow', GF if i % 2 else '#FFD040') for i in range(6)],
      anim='sway', amp=0.8, pivot=(0, -8, 0))
p = piece(s, 'ghost_rider_jacket', 'chestplate')
p.add('body', [torso(GL, 0.6, mat='leather')] + collar_ring(GL, -2.6, 3.0, m=1.0, t=0.6, mat='leather', open_front=True) +
      [C(-4.8 + 1.2 * i, -1.4, -2.0, 0.6, 1.0, 0.6, 'steel', '#C8C8D0') for i in range(9)])   # shoulder spikes
p.add('body', [C(-5.0, 6.0, -0.6, 0.8, 0.8, 0.8, 'steel', '#8A8E96'), C(-5.2, 6.8, -0.4, 0.4, 5.0, 0.4, 'steel', '#8A8E96')])
arm_pair(p, [shell('right_arm', 0.6, -2, 10, 'leather', GL)])
p = piece(s, 'ghost_rider_trousers', 'leggings')
suit_legs(p, GL, mat='leather')
p = piece(s, 'ghost_rider_boots', 'boots')
suit_boots(p, GL, top=6, sole='#101014')

# ============================================================================ Star-Lord
s = new_set('star_lord', "Star-Lord's Gear", [('minecraft:speed', 1), ('minecraft:slow_falling', 0), ('minecraft:water_breathing', 0)],
            [3, 6, 5, 2], 'epic', 'star_lord')
SL, SR = '#5A1A14', '#3A3A42'
p = piece(s, 'star_lord_mask', 'helmet')
p.add('head', [shell('head', 0.4, -8.2, 0.2, 'metal', SR, decal=[(FRONT, d_lenses('#E83A20', '#101014', y=0.45, size=0.2))]),
               C(-4.8, -6.0, -1.6, 0.8, 3.4, 3.2, 'metal', '#5A5E66'), C(4.0, -6.0, -1.6, 0.8, 3.4, 3.2, 'metal', '#5A5E66')])
p = piece(s, 'star_lord_coat', 'chestplate')
p.add('body', [torso(SL, 0.65, mat='leather'), C(-0.6, 0, -2.95, 1.2, 12, 0.3, 'leather', '#2A0E0A')] +
      collar_ring(SL, -2.4, 2.8, m=1.0, t=0.6, mat='leather', open_front=True))
p.add('body', [C(-5.0, 10.4, -2.8, 10.0, 6.0, 0.6, 'fold', SL), C(-5.0, 10.4, 2.4, 10.0, 6.0, 0.6, 'fold', SL)], anim='sway', amp=0.35,
      pivot=(0, 10.4, 0))
arm_pair(p, [shell('right_arm', 0.6, -2, 10, 'leather', SL)])
p = piece(s, 'star_lord_trousers', 'leggings')
suit_legs(p, '#2A2A30')
leg_pair(piece(s, 'star_lord_rocket_boots', 'boots'), boot('#3A3A42', 6.5, 0.6, sole='#101014', mat='metal') +
         [C(-1.0, 12.0, 0.6, 2.0, 0.4, 1.6, 'glow', '#FFB040')])

# ============================================================================ Daredevil
s = new_set('daredevil', 'Daredevil Suit', [('minecraft:night_vision', 0), ('minecraft:jump_boost', 1), ('minecraft:speed', 1)], [3, 6, 5, 2],
            'epic', 'daredevil')
DDR = '#8A1018'
p = piece(s, 'daredevil_cowl', 'helmet')
p.add('head', [shell('head', 0.35, -8.2, -2.6, 'leather', DDR, decal=[(FRONT, d_lenses('#3A0A0A', '#2A0606', y=0.75, size=0.18))]),
               C(-3.4, -10.0, -2.6, 1.0, 2.0, 1.0, 'leather', DDR), C(2.4, -10.0, -2.6, 1.0, 2.0, 1.0, 'leather', DDR)])   # horns
p = piece(s, 'daredevil_suit', 'chestplate')
suit_top(p, DDR, mat='leather', emblem=d_letter('#4A0408', 'dd'), belt_col='#4A0408')
p = piece(s, 'daredevil_trousers', 'leggings')
suit_legs(p, DDR, mat='leather')
p = piece(s, 'daredevil_boots', 'boots')
suit_boots(p, DDR, top=6.5)

# ============================================================================ Moon Knight
s = new_set('moon_knight', 'Moon Knight Suit', [('minecraft:night_vision', 0), ('minecraft:resistance', 1), ('minecraft:slow_falling', 0)],
            [3, 7, 5, 3], 'epic', 'moon_knight')
MW = '#E8E8EC'
p = piece(s, 'moon_knight_hood', 'helmet')
p.add('head', [shell('head', 0.5, -8.4, 0.2, 'fold', MW, decal=[(FRONT, d_lenses('#F8F8FF', '#2A2A30', size=0.2, slant=False))])])
p = piece(s, 'moon_knight_suit', 'chestplate')
suit_top(p, MW, emblem=d_letter('#C8CCD4', 'moon'), mat='plate', belt_col='#C8CCD4')
cape(p, MW, '#C8C8D0', length=22, wide=1.4, amp=0.7)
p = piece(s, 'moon_knight_trousers', 'leggings')
suit_legs(p, MW, mat='fold')
p = piece(s, 'moon_knight_boots', 'boots')
suit_boots(p, MW, top=6)

# ============================================================================ Captain Marvel
s = new_set('captain_marvel', 'Captain Marvel Suit', [('minecraft:strength', 1), ('minecraft:resistance', 1), ('minecraft:slow_falling', 0)],
            [3, 7, 6, 3], 'epic', 'captain_marvel')
KB, KR, KG = '#1E2A6A', '#B01A22', '#E8C040'
p = piece(s, 'captain_marvel_mohawk', 'helmet')
p.add('head', [C(-0.8, -9.6, -3.6, 1.6, 2.0, 7.6, 'fold', '#E8C870')])
p = piece(s, 'captain_marvel_suit', 'chestplate')
suit_top(p, KB, emblem=d_star(KG, cy=0.32, r=0.24), sides=KR, arms=KR, gloves=KB, belt_col=KG, mat='plate')
p = piece(s, 'captain_marvel_leggings', 'leggings')
suit_legs(p, KB, mat='plate')
p = piece(s, 'captain_marvel_boots', 'boots')
suit_boots(p, KR, top=5, sole=KG)

# ============================================================================ X-Men field uniform
s = new_set('x_men_uniform', 'X-Men Field Uniform', [('minecraft:speed', 1), ('minecraft:resistance', 0)], [2, 6, 5, 2], 'rare', 'cyclops')
XB, XY = '#1A2A70', '#E8C020'
p = piece(s, 'cyclops_visor', 'helmet')
p.add('head', [shell('head', 0.35, -8.2, -2.6, 'cloth', XB), C(-4.5, -5.6, -4.6, 9.0, 1.6, 2.0, 'glow', '#FF2A2A'),
               C(-4.6, -6.0, -4.5, 1.2, 2.4, 6.0, 'metal', XY), C(3.4, -6.0, -4.5, 1.2, 2.4, 6.0, 'metal', XY)])
p = piece(s, 'x_men_suit', 'chestplate')
suit_top(p, XB, emblem=d_letter('#C01A22', 'x'), gloves=XY, belt_col=XY, chest=[C(-4.4, 0, -2.45, 8.8, 1.4, 0.2, 'cloth', XY)])
p = piece(s, 'x_men_trousers', 'leggings')
suit_legs(p, XB)
p = piece(s, 'x_men_boots', 'boots')
suit_boots(p, XY, top=6)

# ============================================================================ Fantastic Four uniform
s = new_set('fantastic_four', 'Fantastic Four Uniform', [('minecraft:resistance', 1), ('minecraft:fire_resistance', 0)], [2, 6, 5, 2], 'rare',
            'mister_fantastic')
FB = '#1E4AA8'
p = piece(s, 'fantastic_four_collar', 'helmet')
p.add('body', collar_ring('#101014', -1.6, 1.8, m=0.8, t=0.5))
p = piece(s, 'fantastic_four_suit', 'chestplate')
suit_top(p, FB, emblem=d_letter('#F4F4F8', 'four'), gloves='#101014', belt_col='#101014')
p = piece(s, 'fantastic_four_trousers', 'leggings')
suit_legs(p, FB)
p = piece(s, 'fantastic_four_boots', 'boots')
suit_boots(p, '#101014', top=6)

# ============================================================================ Black Widow
s = new_set('black_widow', "Black Widow's Suit", [('minecraft:speed', 1), ('minecraft:invisibility', 0)], [2, 6, 5, 2], 'rare', 'black_widow')
BW = '#14141A'
p = piece(s, 'widow_hair', 'helmet')
p.add('head', [shell('head', 0.35, -8.3, -4.6, 'fold', '#B0301A'), C(-4.5, -4.8, 2.6, 9.0, 6.0, 2.0, 'fold', '#B0301A')])
p = piece(s, 'widow_suit', 'chestplate')
suit_top(p, BW, mat='leather', belt_col='#5A5E66', chest=[C(-1.2, 9.2, -3.3, 2.4, 2.4, 0.4, 'glow', '#E01A22', decal=[(FRONT, d_letter('#100000', 'x'))])])
arm_pair(p, [shell('right_arm', 0.7, 7.0, 8.4, 'metal', '#D8C040')])      # the Widow's Bites on the wrists
p = piece(s, 'widow_trousers', 'leggings')
suit_legs(p, BW, mat='leather')
p = piece(s, 'widow_boots', 'boots')
suit_boots(p, BW, top=5)

# ============================================================================ Hawkeye
s = new_set('hawkeye', "Hawkeye's Gear", [('minecraft:speed', 1), ('minecraft:luck', 0)], [2, 6, 5, 2], 'rare', 'hawkeye')
HP, HB = '#4A1E6A', '#1C1C22'
p = piece(s, 'hawkeye_quiver', 'helmet')
p.add('body', [C(1.0, -3.0, 2.4, 2.4, 11.0, 2.4, 'leather', HB)] + [C(1.2 + 0.6 * (i % 3), -5.0 - (i % 2), 2.8 + 0.5 * (i // 3), 0.4, 2.4, 0.4,
                                                                                    'flat', '#E8E8EC' if i % 2 else HP) for i in range(6)])
p = piece(s, 'hawkeye_vest', 'chestplate')
suit_top(p, HB, sides=HP, arms=HP, gloves=HB, mat='leather', belt_col=HP)
p = piece(s, 'hawkeye_trousers', 'leggings')
suit_legs(p, HB, mat='leather')
p = piece(s, 'hawkeye_boots', 'boots')
suit_boots(p, HB, top=5.5)

# ============================================================================ Punisher
s = new_set('punisher', "Punisher's Tactical Vest", [('minecraft:resistance', 1), ('minecraft:strength', 0)], [3, 7, 5, 3], 'rare', 'punisher')
PU = '#1A1A20'
p = piece(s, 'punisher_mask', 'helmet')
p.add('head', [C(-4.5, -3.2, -4.6, 9.0, 3.2, 0.5, 'flat', PU)])
p = piece(s, 'punisher_vest', 'chestplate')
suit_top(p, PU, emblem=d_letter('#F4F4F8', 'skull'), mat='plate', belt_col='#3A3A40',
         chest=[C(-4.0 + 2.2 * i, 7.0, -3.2, 1.8, 2.0, 0.8, 'leather', '#2A2A30') for i in range(4)])
p = piece(s, 'punisher_trousers', 'leggings')
suit_legs(p, '#2A2A30')
p = piece(s, 'punisher_boots', 'boots')
suit_boots(p, '#101014', top=6.5)

# ============================================================================ Thanos
s = new_set('thanos_armor', "Thanos' Armour", [('minecraft:strength', 2), ('minecraft:resistance', 2)], [5, 10, 8, 5], 'epic', 'thanos')
TG, TB = '#D8A830', '#2A3A7A'
p = piece(s, 'thanos_helmet', 'helmet')
p.add('head', [shell('head', 0.55, -8.6, -2.0, 'gold', TG), C(-5.2, -6.0, -1.6, 1.0, 5.0, 3.6, 'gold', TG),
               C(4.2, -6.0, -1.6, 1.0, 5.0, 3.6, 'gold', TG), C(-0.6, -9.6, -4.8, 1.2, 1.6, 6.0, 'gold', TG)])
p = piece(s, 'thanos_cuirass', 'chestplate')
p.add('body', [torso(TB, 0.5), C(-4.8, -0.4, -3.0, 9.6, 6.0, 0.8, 'gold', TG), C(-4.6, 8.2, -2.9, 9.2, 2.6, 5.8, 'gold', TG)])
arm_pair(p, [shell('right_arm', 0.45, -2, 10, 'cloth', TB), C(-3.6, -3.4, -3.0, 6.0, 3.0, 6.0, 'gold', TG), shell('right_arm', 0.7, 5, 10, 'gold', TG)])
p = piece(s, 'thanos_leggings', 'leggings')
suit_legs(p, TB)
p = piece(s, 'thanos_boots', 'boots')
suit_boots(p, TG, top=6, mat='metal', sole='#8A6A20')

# ============================================================================ Venom (full symbiote, big)
s = new_set('venom', 'Venom Symbiote', [('minecraft:strength', 2), ('minecraft:regeneration', 1), ('minecraft:jump_boost', 1)], [3, 8, 6, 3],
            'epic', 'venom')
p = piece(s, 'venom_head', 'helmet')
p.add('head', [shell('head', 0.8, -8.8, 0.8, 'metal', BLK, decal=[(FRONT, d_lenses('#F4F4F8', BLK, y=0.35, size=0.28))]),
               C(-3.6, -2.2, -5.0, 7.2, 1.4, 0.6, 'flat', '#F4F4F8'), C(-3.4, -1.2, -5.0, 6.8, 0.8, 0.6, 'flat', '#8A1018')])   # fangs and tongue
p = piece(s, 'venom_body', 'chestplate')
suit_top(p, BLK, emblem=d_spider('#F4F4F8', s=1.8), mat='metal', m=0.8)
p = piece(s, 'venom_legs', 'leggings')
suit_legs(p, BLK, mat='metal', m=0.6)
p = piece(s, 'venom_feet', 'boots')
suit_boots(p, BLK, mat='metal', sole=BLK)

# ============================================================================ S.H.I.E.L.D. agent
s = new_set('shield_tactical', 'S.H.I.E.L.D. Tactical Gear', [('minecraft:resistance', 0), ('minecraft:speed', 0)], [2, 5, 4, 2], 'uncommon',
            'shield_agent')
SH = '#1A1C22'
p = piece(s, 'shield_earpiece', 'helmet')
p.add('head', [C(-4.6, -4.0, -0.8, 0.5, 1.4, 1.4, 'steel', '#5A5E66')])
p = piece(s, 'shield_tactical_vest', 'chestplate')
suit_top(p, SH, mat='plate', belt_col='#3A3A40', chest=[C(-3.0, 1.0, -2.75, 2.0, 2.0, 0.3, 'flat', '#C8CCD4', decal=[(FRONT, d_disc('#1A1C22', 0.5, 0.5, 0.6))])])
p = piece(s, 'shield_trousers', 'leggings')
suit_legs(p, SH)
p = piece(s, 'shield_boots', 'boots')
suit_boots(p, '#101014', top=6)

# ============================================================================ Hydra
s = new_set('hydra_uniform', 'Hydra Uniform', [('minecraft:strength', 0), ('minecraft:resistance', 0)], [2, 5, 4, 2], 'uncommon', 'hydra_agent')
HG = '#2A3A2A'
p = piece(s, 'hydra_helmet', 'helmet')
p.add('head', [shell('head', 0.5, -8.4, -3.0, 'plate', HG), C(-4.4, -3.2, -4.8, 8.8, 3.0, 0.6, 'plate', '#101014',
                                                                  decal=[(FRONT, d_slits('#C01A1A', 0.1, 0.2, 0.1))])])
p = piece(s, 'hydra_tunic', 'chestplate')
suit_top(p, HG, emblem=d_letter('#9A1010', 'skull'), belt_col='#101014')
p = piece(s, 'hydra_trousers', 'leggings')
suit_legs(p, HG)
p = piece(s, 'hydra_boots', 'boots')
suit_boots(p, '#101014', top=6)
