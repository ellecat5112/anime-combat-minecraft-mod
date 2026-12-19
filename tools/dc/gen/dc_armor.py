"""Hand-modelled DC costumes as wearable 3D armour sets.

Built with the shared armour kit in tools/armor3d (core.Piece / C / shell, parts.py helpers), the same way as
tools/onepiece/gen/op_armor.py: layered cubes on the player's head, body, arms and legs (anchor-local, y down,
-z is the front), with swaying capes and wings. content.py emits each piece with core.emit and writes an empty
equipment asset so 26.4 draws only the 3D look.

Emblems (the S-shield, the bat, the lightning bolt, the lantern, the eagle...) are painted as decals that work
in texture space, so they scale with the cube they sit on.
"""
import os
import sys

import numpy as np

ARMOR3D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'armor3d')
sys.path.append(ARMOR3D)
from core import C, Piece, shell  # noqa: E402
from parts import (FN, arm_pair, leg_pair, torso, sleeve, collar_ring, buttons, belt, boot, trousers, waist,  # noqa: E402
                   skirt_panel, d_hstripe, d_vstripe, d_disc, d_grid, pauldron, lames, _rgb)

NS = 'dc'
SETS = []
FRONT = ('north',)
BACK = ('south',)


def new_set(sid, name, bonus, defense, rarity='rare', who=None):
    s = dict(id=sid, name=name, bonus=bonus, defense=defense, rarity=rarity, pieces={}, who=who)
    SETS.append(s)
    return s


def piece(s, pid, slot):
    p = Piece(NS, pid, slot)
    s['pieces'][slot] = p
    return p


# ------------------------------------------------------------------ emblem decals
def d_shape(fn, cx=0.5, cy=0.32, sw=0.6, sh=0.34):
    """Paint fn(a, b) -> colour hex or None over a box (centre cx, cy; size sw, sh) of the face, in 0..1 coords."""
    cache = {}

    def f(reg, face):
        h, w = reg.shape[:2]
        for y in range(h):
            for x in range(w):
                a = ((x + 0.5) / w - cx) / sw + 0.5
                b = ((y + 0.5) / h - cy) / sh + 0.5
                if 0 <= a <= 1 and 0 <= b <= 1:
                    c = fn(a, b)
                    if c:
                        if c not in cache:
                            cache[c] = _rgb(c)
                        reg[y, x] = cache[c]
    return f


def e_shield(rim='#c8202c', fill='#f0c828', s_col=None):
    """Superman's S-shield: a five-sided diamond with the S in it."""
    s_col = s_col or rim

    def fn(a, b):
        half = 0.5 if b < 0.3 else 0.5 * (1 - (b - 0.3) / 0.7)
        d = abs(a - 0.5)
        if d > half:
            return None
        if d > half - 0.12 or b < 0.1:
            return rim
        if (0.22 < b < 0.34 and 0.2 < a < 0.78) or (0.42 < b < 0.54 and 0.3 < a < 0.7) or (0.62 < b < 0.72 and 0.36 < a < 0.62):
            return s_col
        if (0.28 < b < 0.5 and 0.2 < a < 0.34) or (0.48 < b < 0.68 and 0.56 < a < 0.7):
            return s_col
        return fill
    return fn


def e_bat(col='#141418', oval=None):
    def fn(a, b):
        x, y = a - 0.5, b - 0.5
        bat = False
        if abs(x) < 0.07 and -0.2 < y < 0.25:
            bat = True                                            # body
        if abs(x) < 0.12 and -0.28 < y < -0.18 and abs(x) > 0.03:
            bat = True                                            # ears
        if abs(x) < 0.46 and -0.15 + 0.15 * abs(x) < y < 0.12 - 0.25 * abs(x) + 0.08 * np.cos(abs(x) * 28):
            bat = True                                            # scalloped wings
        if bat:
            return col
        if oval and (x / 0.5) ** 2 + (y / 0.36) ** 2 < 1:
            return oval
        return None
    return fn


def e_bolt(col='#f0c828', rim=None):
    def fn(a, b):
        up = b < 0.56 and abs(a - (0.72 - 0.55 * b)) < 0.14
        lo = b > 0.44 and abs(a - (0.7 - 0.55 * (b - 0.44))) < 0.14
        if up or lo:
            return col
        if rim and (b < 0.6 and abs(a - (0.72 - 0.55 * b)) < 0.2 or b > 0.4 and abs(a - (0.7 - 0.55 * (b - 0.44))) < 0.2):
            return rim
        return None
    return fn


def e_flash(col='#f0c828', disc='#f4f4f0', rim='#f0c828'):
    bolt = e_bolt(col)

    def fn(a, b):
        r = np.hypot(a - 0.5, b - 0.5)
        if r > 0.5:
            return None
        if r > 0.42:
            return rim
        return bolt(a, b) or disc
    return fn


def e_lantern(col='#e8ffe8', bg=None):
    def fn(a, b):
        r = np.hypot(a - 0.5, (b - 0.5) * 1.1)
        if abs(r - 0.25) < 0.08 or (abs(a - 0.5) < 0.38 and (0.06 < b < 0.16 or 0.84 < b < 0.94)):
            return col
        return bg if bg and r < 0.5 else None
    return fn


def e_eagle(col='#e8c040'):
    def fn(a, b):
        x = abs(a - 0.5)
        if 0.15 + 0.5 * x < b < 0.45 + 0.35 * x - 0.15 * (x > 0.3):
            return col
        if x < 0.06 and b < 0.25:
            return col
        return None
    return fn


def e_ww(col='#e8c040'):
    """Wonder Woman's double-W."""
    def fn(a, b):
        for off in (0.0, 0.25):
            for xc in (0.18, 0.5, 0.82):
                pass
        x = a
        k = (x * 4) % 1                      # four V strokes
        on = abs(k - b * 0.5) < 0.16 or abs((1 - k) - b * 0.5) < 0.16
        return col if on and b < 0.95 else None
    return fn


def e_x(col):
    def fn(a, b):
        return col if abs(a - b) < 0.12 or abs(a - (1 - b)) < 0.12 else None
    return fn


def e_disc(col, ring=None, inner=None):
    def fn(a, b):
        r = np.hypot(a - 0.5, b - 0.5)
        if r < 0.22 and inner:
            return inner
        if r < 0.38:
            return col
        if ring and r < 0.5:
            return ring
        return None
    return fn


def e_arrow(col):
    def fn(a, b):
        if abs(a - 0.5) < 0.08 and b > 0.3:
            return col
        if b < 0.4 and abs(a - 0.5) < 0.4 * b / 0.4 * 0.9:
            return col
        return None
    return fn


def e_tri(col):
    def fn(a, b):
        return col if abs(a - 0.5) < 0.5 * b else None
    return fn


def emblem(fn, cx=0.5, cy=0.32, sw=0.6, sh=0.34):
    return [(FRONT, d_shape(fn, cx, cy, sw, sh))]


# ------------------------------------------------------------------ shared parts
def cape(p, col, lining=None, length=20.0, wide=1.4, amp=0.55, top=-0.4, decal=None, collar=None, tattered=False):
    lining = lining or col
    p.add('body', [C(-4 - wide + 0.2, top, 2.5, 8 + 2 * wide - 0.4, length - 0.2, 0.2, 'cloth', lining),
                   C(-4 - wide, top, 2.7, 8 + 2 * wide, length, 0.5, 'fold', col, decal=decal or [])] +
          ([C(-4 - wide + 1 + i * 2.2, top + length, 2.7, 1.2, 1.6 + (i % 2) * 1.4, 0.5, 'fold', col) for i in range(int((8 + 2 * wide) / 2.2))]
           if tattered else []),
          anim='sway', amp=amp, pivot=(0, top, 2.6))
    # where it fastens over the shoulders
    p.add('body', [C(-5.0, -0.6, -2.4, 1.6, 1.0, 5.2, 'fold', col), C(3.4, -0.6, -2.4, 1.6, 1.0, 5.2, 'fold', col)])
    if collar:
        p.add('body', collar_ring(collar, -3.2, 3.2, m=1.2, t=0.5, open_front=True))


def cowl(col, ears=2.2, lens='#f4f4f4', mouth=True, mat='leather', horns=None, nose=True):
    """A Batman-style cowl: covers the head down to the nose, white lenses, pointed ears."""
    cs = [C(-4.45, -8.45, -4.45, 8.9, 0.5, 8.9, mat, col),                   # crown
          C(-4.45, -8.45, 3.95, 8.9, 8.5, 0.5, mat, col),                     # back of the head, down the neck
          C(-4.45, -8.45, -4.45, 0.5, 8.5 if not mouth else 5.0, 8.9, mat, col),
          C(3.95, -8.45, -4.45, 0.5, 8.5 if not mouth else 5.0, 8.9, mat, col),
          C(-4.45, -8.45, -4.55, 8.9, 3.6, 0.5, mat, col),                    # brow
          C(-4.45, -4.85, -4.55, 1.2, 1.4, 0.5, mat, col), C(3.25, -4.85, -4.55, 1.2, 1.4, 0.5, mat, col),
          C(-1.0, -4.85, -4.55, 2.0, 1.4, 0.5, mat, col),                     # between the eyes
          C(-3.25, -4.85, -4.6, 2.25, 0.9, 0.4, 'glow', lens), C(1.0, -4.85, -4.6, 2.25, 0.9, 0.4, 'glow', lens)]
    if nose:
        cs += [C(-4.45, -3.45, -4.55, 8.9, 0.9, 0.5, mat, col), C(-0.6, -3.6, -4.9, 1.2, 1.2, 0.4, mat, col)]
    if mouth:
        cs += [C(-4.45, -3.45, -4.45, 0.5, 3.0, 2.0, mat, col), C(3.95, -3.45, -4.45, 0.5, 3.0, 2.0, mat, col)]
    else:
        cs += [C(-4.45, -3.45, -4.55, 8.9, 3.5, 0.5, mat, col)]
    if ears:
        cs += [C(-3.6, -8.45 - ears, -0.8, 1.1, ears, 1.1, mat, col), C(2.5, -8.45 - ears, -0.8, 1.1, ears, 1.1, mat, col),
               C(-3.4, -8.45 - ears - 0.6, -0.6, 0.6, 0.6, 0.6, mat, col), C(2.8, -8.45 - ears - 0.6, -0.6, 0.6, 0.6, 0.6, mat, col)]
    if horns:
        cs += horns
    return cs


def domino(col='#141418', lens='#f4f4f4'):
    return [C(-4.35, -5.2, -4.5, 8.7, 1.6, 0.35, 'leather', col),
            C(-3.1, -4.9, -4.6, 2.1, 0.9, 0.2, 'glow', lens), C(1.0, -4.9, -4.6, 2.1, 0.9, 0.2, 'glow', lens),
            C(-4.4, -5.0, -4.4, 0.3, 1.0, 8.8, 'leather', col), C(4.1, -5.0, -4.4, 0.3, 1.0, 8.8, 'leather', col),
            C(-4.4, -5.0, 4.1, 8.8, 1.0, 0.3, 'leather', col)]


def full_mask(col, lens='#f4f4f4', mat='leather', decal=None):
    return [shell('head', 0.42, -8.42, 0.1, mat, col, decal=decal or []),
            C(-3.2, -4.9, -4.55, 2.2, 0.9, 0.2, 'glow', lens), C(1.0, -4.9, -4.55, 2.2, 0.9, 0.2, 'glow', lens)]


def helmet(col, mat='metal', visor=None, crest=None, open_face=False):
    cs = [C(-4.6, -8.7, -4.6, 9.2, 0.7, 9.2, mat, col), C(-4.6, -8.7, 3.9, 9.2, 8.8, 0.7, mat, col),
          C(-4.6, -8.7, -4.6, 0.7, 8.8, 9.2, mat, col), C(3.9, -8.7, -4.6, 0.7, 8.8, 9.2, mat, col)]
    if open_face:
        cs += [C(-4.6, -8.7, -4.7, 9.2, 2.6, 0.7, mat, col)]
    else:
        cs += [C(-4.6, -8.7, -4.7, 9.2, 3.8, 0.7, mat, col), C(-4.6, -3.7, -4.7, 9.2, 3.8, 0.7, mat, col)]
        cs += [C(-4.6, -4.9, -4.8, 9.2, 1.2, 0.6, 'glow' if visor else mat, visor or col)]
    if crest:
        cs += crest
    return cs


def gloves(col, top=6.0, m=0.5, mat='leather', fins=0, fin_col=None, flare=0.0):
    cs = [shell('right_arm', m, top, 10.2, mat, col)]
    if flare:
        cs.append(shell('right_arm', m + flare, top - 0.2, top + 1.2, mat, col))
    for i in range(fins):
        cs.append(C(-3.9 - m - 0.3, top + 0.6 + i * 1.3, -0.4, 0.7, 1.0, 0.8, mat, fin_col or col))
    return cs


def bodysuit_arms(col, m=0.4, glove=None, glove_top=6.0, fins=0, flare=0.0, extra=None, fin_col=None):
    cs = [sleeve(col, m, 10)]
    if glove:
        cs += gloves(glove, glove_top, m + 0.1, fins=fins, flare=flare, fin_col=fin_col)
    return cs + (extra or [])


def super_legs(p, col, trunks=None, belt_col=None, buckle=None, stripe=None):
    p.add('body', waist(col) + ([shell('body', 0.5, 9.2, 12.3, 'cloth', trunks)] if trunks else []) +
          (belt(belt_col, 9.0, 1.4, 0.62, 'leather', buckle) if belt_col else []))
    leg = [shell('right_leg', 0.35, -0.2, 11, 'cloth', col,
                 decal=[(FN, d_vstripe(stripe, 0.0, 0.15))] if stripe else [])]
    if trunks:
        leg.append(shell('right_leg', 0.48, -0.2, 2.6, 'cloth', trunks))
    leg_pair(p, leg)


def high_boots(col, top=5.0, mat='leather', cuff=None, sole=None, notch=False):
    cs = boot(col, top, 0.6, sole or col, True, mat, cuff)
    if notch:   # Superman's classic V-notch at the top
        cs.append(C(-0.5, top - 0.1, -2.75, 1.0, 1.4, 0.2, 'cloth', '#1c3c9c'))
    return cs


def wings(p, col, tip, span=10.0, feathers=6, amp=0.9, mat='metal', y=1.0, lift=35):
    """A pair of feathered wings on the back (Hawkman, Hawkgirl, Wonder Woman's eagle armour)."""
    for side in (-1, 1):
        cs = []
        for i in range(feathers):
            ln = span * (0.55 + 0.45 * (1 - i / feathers))
            x0 = 0.8 + i * (span / feathers) * 0.9
            cs.append(C(side * x0 - (0.9 if side < 0 else 0), y - 1.0 + i * 0.5, 2.6 + i * 0.12, 1.6, ln, 0.5, mat, col if i < feathers - 2 else tip))
        cs.append(C(side * 0.6 - (span * 0.9 if side < 0 else 0), y - 1.6, 2.6, span * 0.9, 1.4, 0.7, mat, col))
        p.add('body', cs, anim='sway', amp=amp, pivot=(side * 0.6, y, 2.6), phase=0.0 if side < 0 else 1.6, rot=[-12, side * 12, -side * lift])


# ------------------------------------------------------------------ colours
SUP_BLUE, SUP_RED, SUP_GOLD = '#1c4cc0', '#c8202c', '#f0c828'
BAT_GREY, BAT_BLUE, BAT_BLACK, BAT_YEL = '#7e828c', '#24304c', '#18181e', '#f0c828'
WW_RED, WW_BLUE, WW_GOLD, WW_SILVER = '#b81c28', '#1c3aa0', '#e8b830', '#d8dce4'
FL_RED, FL_GOLD = '#c01818', '#f0c020'
GL_GREEN, GL_BLACK, GL_GLOW = '#1c8a3a', '#16181c', '#7dff8a'

# ============================================================================ Superman
s = new_set('man_of_steel', "Superman's Suit (Classic)", [('minecraft:strength', 2), ('minecraft:resistance', 1), ('minecraft:speed', 1)],
            [3, 8, 6, 3], 'epic', 'superman')
p = piece(s, 'superman_curl', 'helmet')
p.add('head', [C(-4.4, -8.6, -4.4, 8.8, 1.0, 8.8, 'cloth', '#161620'), C(-4.4, -8.6, -4.4, 8.8, 2.2, 0.6, 'cloth', '#161620'),
               C(-4.4, -8.6, -4.4, 0.6, 4.0, 8.8, 'cloth', '#161620'), C(3.8, -8.6, -4.4, 0.6, 4.0, 8.8, 'cloth', '#161620'),
               C(-4.4, -8.6, 3.8, 8.8, 6.0, 0.6, 'cloth', '#161620'),
               C(-1.0, -6.4, -4.8, 1.0, 1.8, 0.4, 'cloth', '#161620')])          # the spit curl
p = piece(s, 'superman_suit', 'chestplate')
p.add('body', [torso(SUP_BLUE, 0.4, decal=emblem(e_shield(), sw=0.7, sh=0.42, cy=0.28))])
cape(p, SUP_RED, '#a01820', length=21, decal=[(BACK, d_shape(e_shield('#e8b020', SUP_RED, '#e8b020'), 0.5, 0.25, 0.5, 0.2))])
arm_pair(p, bodysuit_arms(SUP_BLUE))
p = piece(s, 'superman_tights', 'leggings')
super_legs(p, SUP_BLUE, SUP_RED, SUP_GOLD, SUP_GOLD)
p = piece(s, 'superman_boots', 'boots')
leg_pair(p, high_boots(SUP_RED, 5.0, notch=True))

s = new_set('kryptonian_armor', "Superman's Kryptonian Armour (New 52)", [('minecraft:strength', 2), ('minecraft:resistance', 2)],
            [3, 9, 7, 3], 'epic', 'superman')
KB, KR = '#1a3a9a', '#b8182a'
p = piece(s, 'new52_collar', 'helmet')
p.add('head', [C(-4.6, -1.4, -4.6, 9.2, 1.6, 9.2, 'plate', KB)])
p = piece(s, 'new52_armor', 'chestplate')
p.add('body', [torso(KB, 0.5, mat='plate', decal=emblem(e_shield(KR, SUP_GOLD), sw=0.72, sh=0.42, cy=0.28) +
                     [(FN, d_hstripe('#14307e', 0.6, 0.63))]),
               shell('body', 0.65, 8.6, 9.8, 'plate', KR)] + collar_ring(KB, -1.6, 1.8, m=0.9, t=0.6, mat='plate'))
p.add('body', [C(-4.8, 2.0, -2.9, 0.4, 7.0, 0.3, 'plate', '#2c50c8'), C(4.4, 2.0, -2.9, 0.4, 7.0, 0.3, 'plate', '#2c50c8')])
cape(p, KR, '#8a1420', length=22, collar=KB)
arm_pair(p, bodysuit_arms(KB, 0.5, KB, 7.0, flare=0.2) + [C(-3.7, -2.6, -2.7, 4.4, 1.2, 5.4, 'plate', KR)])
p = piece(s, 'new52_greaves', 'leggings')
super_legs(p, KB, None, KR)
leg_pair(p, [C(-2.6, 3.0, -2.7, 5.2, 1.0, 0.4, 'plate', '#2c50c8')])
p = piece(s, 'new52_boots', 'boots')
leg_pair(p, high_boots(KR, 4.6, mat='plate', cuff='#2c50c8'))

s = new_set('black_recovery_suit', "Superman's Black Recovery Suit", [('minecraft:strength', 2), ('minecraft:regeneration', 1), ('minecraft:resistance', 1)],
            [3, 8, 6, 3], 'epic', 'superman')
BK, SV = '#141418', '#c8ccd4'
p = piece(s, 'black_suit_mullet', 'helmet')
p.add('head', [C(-4.4, -8.6, -4.4, 8.8, 1.0, 8.8, 'cloth', '#121216'), C(-4.4, -8.6, 3.8, 8.8, 9.6, 0.7, 'fold', '#121216')])
p = piece(s, 'black_suit', 'chestplate')
p.add('body', [torso(BK, 0.42, decal=emblem(e_shield(SV, BK, SV), sw=0.72, sh=0.42, cy=0.28))])
arm_pair(p, bodysuit_arms(BK, glove=SV, glove_top=8.4))
p = piece(s, 'black_suit_tights', 'leggings')
super_legs(p, BK, None, SV, SV)
p = piece(s, 'black_suit_boots', 'boots')
leg_pair(p, high_boots(BK, 4.0, cuff=SV))

s = new_set('girl_of_steel', "Supergirl's Suit", [('minecraft:strength', 1), ('minecraft:resistance', 1), ('minecraft:speed', 1)],
            [2, 7, 5, 3], 'epic', 'supergirl')
p = piece(s, 'supergirl_headband', 'helmet')
p.add('head', [C(-4.4, -8.6, -4.4, 8.8, 0.8, 8.8, 'cloth', '#f0d060'), C(-4.4, -8.6, 3.8, 8.8, 12.0, 0.7, 'fold', '#f0d060'),
               C(-4.4, -8.6, -4.4, 0.6, 8.0, 8.8, 'cloth', '#f0d060'), C(3.8, -8.6, -4.4, 0.6, 8.0, 8.8, 'cloth', '#f0d060')])
p = piece(s, 'supergirl_top', 'chestplate')
p.add('body', [torso(SUP_BLUE, 0.4, y1=9.0, decal=emblem(e_shield(), sw=0.7, sh=0.48, cy=0.32))])
cape(p, SUP_RED, '#a01820', length=19)
arm_pair(p, bodysuit_arms(SUP_BLUE))
p = piece(s, 'supergirl_skirt', 'leggings')
p.add('body', waist(SUP_RED) + belt(SUP_GOLD, 8.8, 1.0, 0.6))
leg_pair(p, skirt_panel(SUP_RED, -0.2, 4.0, m=0.7, t=0.5))
p = piece(s, 'supergirl_boots', 'boots')
leg_pair(p, high_boots(SUP_RED, 2.0))

# ============================================================================ Batman
s = new_set('dark_knight_classic', "Batman's Suit (Classic Grey and Blue)", [('minecraft:night_vision', 0), ('minecraft:strength', 1), ('minecraft:slow_falling', 0)],
            [3, 7, 6, 3], 'epic', 'batman')
p = piece(s, 'batman_classic_cowl', 'helmet')
p.add('head', cowl(BAT_BLUE, 2.2))
p = piece(s, 'batman_classic_suit', 'chestplate')
p.add('body', [torso(BAT_GREY, 0.42, decal=emblem(e_bat(BAT_BLACK, BAT_YEL), sw=0.82, sh=0.34, cy=0.3))])
cape(p, BAT_BLUE, '#1a2236', length=22, wide=2.0, amp=0.6, tattered=True)
arm_pair(p, bodysuit_arms(BAT_GREY, glove=BAT_BLUE, glove_top=5.4, flare=0.4))
p = piece(s, 'batman_classic_tights', 'leggings')
p.add('body', waist(BAT_GREY) + [shell('body', 0.5, 9.2, 12.3, 'cloth', BAT_BLUE)] + belt(BAT_YEL, 8.8, 1.6, 0.75, 'leather', '#f8e070') +
      [C(-4.6 + i * 1.9, 8.9, -2.95, 1.4, 1.4, 0.5, 'leather', '#d8b028') for i in range(5)])
leg_pair(p, [shell('right_leg', 0.35, -0.2, 11, 'cloth', BAT_GREY), shell('right_leg', 0.48, -0.2, 2.6, 'cloth', BAT_BLUE)])
p = piece(s, 'batman_classic_boots', 'boots')
leg_pair(p, high_boots(BAT_BLUE, 4.6))

s = new_set('dark_knight_armored', "Batman's Armoured Batsuit (Arkham)", [('minecraft:night_vision', 0), ('minecraft:resistance', 1), ('minecraft:strength', 1)],
            [3, 8, 7, 3], 'epic', 'batman')
A1, A2 = '#22242a', '#3a3e46'
p = piece(s, 'batman_arkham_cowl', 'helmet')
p.add('head', cowl(A1, 1.8, mat='plate'))
p = piece(s, 'batman_arkham_suit', 'chestplate')
p.add('body', [torso(A2, 0.5, mat='plate', decal=emblem(e_bat('#0c0c10'), sw=0.95, sh=0.36, cy=0.28)),
               C(-4.6, 4.8, -2.95, 9.2, 4.0, 0.4, 'plate', A1, decal=[(FRONT, d_grid('#18181c', 3))])])
cape(p, A1, '#101014', length=22, wide=2.2, amp=0.6, tattered=True)
arm_pair(p, bodysuit_arms(A2, 0.5, A1, 5.0, fins=3, fin_col='#101014') + [C(-3.8, -2.8, -2.8, 4.8, 1.4, 5.6, 'plate', A1)])
p = piece(s, 'batman_arkham_legs', 'leggings')
p.add('body', waist(A2) + belt('#6a6040', 8.8, 1.6, 0.8, 'leather', '#c8b060') +
      [C(-4.7 + i * 1.9, 8.9, -3.05, 1.4, 1.6, 0.6, 'leather', '#5a5236') for i in range(5)])
leg_pair(p, [shell('right_leg', 0.4, -0.2, 11, 'plate', A2), C(-2.6, 2.0, -2.7, 5.2, 3.0, 0.4, 'plate', A1)])
p = piece(s, 'batman_arkham_boots', 'boots')
leg_pair(p, high_boots(A1, 4.6, mat='plate'))

s = new_set('hellbat', 'The Hellbat Armour', [('minecraft:resistance', 2), ('minecraft:strength', 2), ('minecraft:slow_falling', 0), ('minecraft:night_vision', 0)],
            [4, 10, 8, 4], 'epic', 'batman')
H1, H2, HG = '#141418', '#2a2c34', '#ff8a30'
p = piece(s, 'hellbat_helm', 'helmet')
p.add('head', helmet(H1, 'plate', '#ff9a40') + [C(-4.2, -11.4, -1.0, 1.4, 2.8, 1.6, 'plate', H1), C(2.8, -11.4, -1.0, 1.4, 2.8, 1.6, 'plate', H1)])
p = piece(s, 'hellbat_chest', 'chestplate')
p.add('body', [torso(H2, 0.9, mat='plate', decal=emblem(e_bat('#ff7a20'), sw=0.95, sh=0.34, cy=0.3)),
               C(-2.0, 2.4, -3.3, 4.0, 1.2, 0.4, 'glow', HG)] + lames(-4.9, 7.0, -3.1, 9.8, 3, 1.4, col=H1))
wings(p, H1, '#3a1010', span=9.0, feathers=5, amp=0.4, mat='plate', y=-0.5)
arm_pair(p, [shell('right_arm', 0.8, -2, 10.4, 'plate', H2), C(-4.4, -3.2, -3.2, 5.6, 2.0, 6.4, 'plate', H1)] + gloves(H1, 6.0, 1.0, 'plate', 3))
p = piece(s, 'hellbat_legs', 'leggings')
p.add('body', [shell('body', 0.9, 8.6, 12.4, 'plate', H1)])
leg_pair(p, [shell('right_leg', 0.7, -0.2, 11, 'plate', H2), C(-2.9, 2.0, -3.0, 5.8, 3.6, 0.5, 'plate', H1)])
p = piece(s, 'hellbat_boots', 'boots')
leg_pair(p, high_boots(H1, 5.0, mat='plate', cuff=H2))

s = new_set('batman_beyond', 'Batman Beyond Suit', [('minecraft:speed', 1), ('minecraft:jump_boost', 1), ('minecraft:slow_falling', 0), ('minecraft:invisibility', 0)],
            [3, 7, 6, 3], 'epic', 'terry_mcginnis')
p = piece(s, 'beyond_cowl', 'helmet')
p.add('head', cowl('#101014', 2.0, lens='#ff4040'))
p = piece(s, 'beyond_suit', 'chestplate')
p.add('body', [torso('#101014', 0.42, decal=emblem(e_bat('#d81c1c'), sw=1.0, sh=0.4, cy=0.28))])
arm_pair(p, bodysuit_arms('#101014'))
wings(p, '#18181e', '#d81c1c', span=6.0, feathers=4, amp=0.3, mat='leather', y=4)
p = piece(s, 'beyond_tights', 'leggings')
super_legs(p, '#101014', None, '#18181e')
p = piece(s, 'beyond_boots', 'boots')
leg_pair(p, high_boots('#101014', 7.0))

s = new_set('boy_wonder', "Robin's Uniform", [('minecraft:speed', 1), ('minecraft:jump_boost', 1)], [2, 6, 5, 2], 'rare', 'robin')
p = piece(s, 'robin_mask', 'helmet')
p.add('head', domino())
p = piece(s, 'robin_tunic', 'chestplate')
p.add('body', [torso('#c81c24', 0.45, decal=emblem(e_disc('#f0c828', None, None), 0.3, 0.2, 0.3, 0.2) +
                     [(FRONT, d_shape(lambda a, b: '#141418' if 0.25 < a < 0.75 and 0.15 < b < 0.85 and (a < 0.4 or b < 0.3 or (0.45 < b < 0.55 and a < 0.7) or (a > 0.6 and b < 0.5) or (b > 0.5 and abs(a - (0.4 + (b - 0.5) * 0.8)) < 0.1)) else None,
                                         0.3, 0.2, 0.22, 0.16))])] + belt('#f0c828', 9.0, 1.4, 0.65, 'leather'))
cape(p, '#f0c828', '#141418', length=16, wide=1.2)
arm_pair(p, [sleeve('#2a8a3a', 0.45, 4)] + gloves('#2a8a3a', 7.0, 0.5))
p = piece(s, 'robin_tights', 'leggings')
super_legs(p, '#2a8a3a', '#2a8a3a')
p = piece(s, 'robin_boots', 'boots')
leg_pair(p, high_boots('#141418', 6.0))

s = new_set('nightwing_suit', "Nightwing's Suit", [('minecraft:speed', 1), ('minecraft:jump_boost', 2), ('minecraft:slow_falling', 0)],
            [2, 7, 5, 3], 'epic', 'nightwing')
p = piece(s, 'nightwing_mask', 'helmet')
p.add('head', domino() + [C(-4.4, -8.6, -4.4, 8.8, 1.2, 8.8, 'cloth', '#101014'), C(-4.4, -8.6, 3.8, 8.8, 6.0, 0.6, 'fold', '#101014')])
p = piece(s, 'nightwing_suit', 'chestplate')
p.add('body', [torso('#121216', 0.42, decal=[(FRONT, d_shape(lambda a, b: '#2a7aff' if abs(b - (0.15 + abs(a - 0.5) * -0.3 + 0.15)) < 0.12 else None, 0.5, 0.18, 1.0, 0.4))])])
arm_pair(p, bodysuit_arms('#121216') + [C(-3.6, 0.0, -2.55, 0.5, 9.0, 0.3, 'glow', '#2a7aff')])
p = piece(s, 'nightwing_tights', 'leggings')
super_legs(p, '#121216', None, '#18181c')
p = piece(s, 'nightwing_boots', 'boots')
leg_pair(p, high_boots('#121216', 5.0, cuff='#1a1a20'))

s = new_set('red_hood_gear', "Red Hood's Gear", [('minecraft:resistance', 1), ('minecraft:strength', 1)], [3, 7, 5, 2], 'epic', 'red_hood')
p = piece(s, 'red_hood_helmet', 'helmet')
p.add('head', [shell('head', 0.5, -8.5, 0.2, 'metal', '#b8141c'), C(-3.2, -4.9, -4.65, 2.2, 0.8, 0.2, 'glow', '#f4f4f4'),
               C(1.0, -4.9, -4.65, 2.2, 0.8, 0.2, 'glow', '#f4f4f4')])
p = piece(s, 'red_hood_jacket', 'chestplate')
p.add('body', [torso('#18181c', 0.42, decal=emblem(e_bat('#b8141c'), sw=0.9, sh=0.36, cy=0.28)),
               C(-5.0, -0.4, -2.95, 2.2, 12.6, 6.0, 'leather', '#3a2418'), C(2.8, -0.4, -2.95, 2.2, 12.6, 6.0, 'leather', '#3a2418'),
               C(-5.0, -0.4, 2.4, 10.0, 12.6, 0.6, 'leather', '#3a2418')] + collar_ring('#3a2418', -2.0, 2.4, m=1.0, t=0.6, open_front=True))
p.add('body', [C(-5.0, 12.0, 2.4, 10.0, 6.0, 0.6, 'leather', '#3a2418')], anim='sway', amp=0.3, pivot=(0, 12, 2.4))
arm_pair(p, [sleeve('#3a2418', 0.6, 10, 'leather')] + gloves('#18181c', 8.2, 0.7))
p = piece(s, 'red_hood_cargo', 'leggings')
p.add('body', waist('#2a2a30') + belt('#3a2a1a', 9.0, 1.4, 0.7, 'leather'))
leg_pair(p, trousers('#2a2a30', 0.4, 11) + [C(-3.0, 3.0, -1.4, 0.8, 2.6, 2.8, 'leather', '#3a2a1a')])
p = piece(s, 'red_hood_boots', 'boots')
leg_pair(p, high_boots('#18181c', 6.4, sole='#0c0c0c'))

s = new_set('catsuit', "Catwoman's Catsuit", [('minecraft:speed', 1), ('minecraft:jump_boost', 1), ('minecraft:night_vision', 0)],
            [2, 6, 5, 2], 'rare', 'catwoman')
p = piece(s, 'catwoman_cowl', 'helmet')
p.add('head', cowl('#141418', 1.6, mouth=True, nose=False) + [C(-3.6, -5.4, -5.0, 2.8, 1.6, 0.6, 'glow', '#c83a3a'),
                                                             C(0.8, -5.4, -5.0, 2.8, 1.6, 0.6, 'glow', '#c83a3a')])
p = piece(s, 'catwoman_suit', 'chestplate')
p.add('body', [torso('#141418', 0.38, mat='leather', decal=[(FN, d_vstripe('#2a2a30', 0.48, 0.52))])])
arm_pair(p, bodysuit_arms('#141418', 0.38) + [C(-3.6, 9.8, -2.2, 0.4, 1.2, 0.4, 'steel', '#d0d0d8'), C(-3.6, 9.8, -0.8, 0.4, 1.2, 0.4, 'steel', '#d0d0d8')])
p = piece(s, 'catwoman_tights', 'leggings')
super_legs(p, '#141418', None, '#141418')
p = piece(s, 'catwoman_boots', 'boots')
leg_pair(p, high_boots('#141418', 3.0, sole='#0c0c0c'))

# ============================================================================ Wonder Woman
s = new_set('amazon_princess', "Wonder Woman's Armour", [('minecraft:strength', 2), ('minecraft:resistance', 1), ('minecraft:regeneration', 0)],
            [3, 8, 6, 3], 'epic', 'wonder_woman')
p = piece(s, 'wonder_woman_tiara', 'helmet')
p.add('head', [C(-4.5, -7.4, -4.6, 9.0, 1.0, 0.4, 'gold', WW_GOLD), C(-0.8, -7.9, -4.8, 1.6, 1.6, 0.4, 'gold', WW_GOLD),
               C(-0.4, -7.6, -5.0, 0.8, 0.8, 0.3, 'glow', '#ff3040'),
               C(-4.5, -7.4, -4.6, 0.4, 1.0, 9.0, 'gold', WW_GOLD), C(4.1, -7.4, -4.6, 0.4, 1.0, 9.0, 'gold', WW_GOLD),
               C(-4.4, -8.6, 3.8, 8.8, 13.0, 0.7, 'fold', '#141418')])
p = piece(s, 'wonder_woman_bustier', 'chestplate')
p.add('body', [torso(WW_RED, 0.45, y0=1.5, mat='plate', decal=emblem(e_ww(WW_GOLD), sw=0.9, sh=0.24, cy=0.18)),
               C(-4.6, 9.0, -2.8, 9.2, 1.2, 5.6, 'gold', WW_GOLD)])
p.add('body', [C(2.6, 9.4, -3.0, 1.6, 1.6, 0.6, 'rope', '#f0c040'), C(2.9, 10.6, -3.0, 1.2, 3.0, 0.6, 'rope', '#f0c040')],
      anim='sway', amp=0.2, pivot=(3, 9.4, -3))            # the Lasso of Truth at her hip
arm_pair(p, [shell('right_arm', 0.55, 5.6, 9.6, 'steel', WW_SILVER, decal=[(('west', 'east', 'north', 'south'), d_hstripe('#a8acb8', 0.45, 0.55))])])
p = piece(s, 'wonder_woman_skirt', 'leggings')
p.add('body', [shell('body', 0.5, 9.2, 12.3, 'fold', WW_BLUE, decal=[(FN, d_disc('#f4f4f4', 0.3, 0.5, 1.2)), (FN, d_disc('#f4f4f4', 0.7, 0.5, 1.2))])])
leg_pair(p, skirt_panel(WW_BLUE, -0.2, 3.2, m=0.6, t=0.4, decal=[(FN, d_disc('#f4f4f4', 0.5, 0.5, 1.0))]))
p = piece(s, 'wonder_woman_boots', 'boots')
leg_pair(p, high_boots(WW_RED, 1.0, cuff=WW_SILVER) + [C(-2.7, 1.0, -2.8, 5.4, 0.8, 0.3, 'steel', WW_SILVER)])

s = new_set('golden_eagle', "Wonder Woman's Golden Eagle Armour", [('minecraft:strength', 2), ('minecraft:resistance', 2), ('minecraft:slow_falling', 0)],
            [4, 10, 8, 4], 'epic', 'wonder_woman')
EG, EG2 = '#e8b830', '#b88420'
p = piece(s, 'golden_eagle_helm', 'helmet')
p.add('head', helmet(EG, 'gold', open_face=True, crest=[C(-4.9, -8.8, -1.0, 0.6, 3.0, 5.0, 'gold', EG2), C(4.3, -8.8, -1.0, 0.6, 3.0, 5.0, 'gold', EG2),
                                                         C(-5.6, -10.2, 0.6, 1.2, 2.0, 3.6, 'gold', EG), C(4.4, -10.2, 0.6, 1.2, 2.0, 3.6, 'gold', EG)]))
p = piece(s, 'golden_eagle_cuirass', 'chestplate')
p.add('body', [torso(EG, 0.7, mat='gold', decal=emblem(e_eagle('#f8e090'), sw=1.0, sh=0.4, cy=0.25))] + lames(-4.7, 8.0, -3.0, 9.4, 3, 1.4, col=EG2, mat='gold'))
wings(p, EG, '#f8e090', span=11.0, feathers=7, amp=0.7, mat='gold')
arm_pair(p, pauldron(EG, 3, 'gold') + [shell('right_arm', 0.6, 5.4, 9.8, 'gold', EG)])
p = piece(s, 'golden_eagle_greaves', 'leggings')
p.add('body', [shell('body', 0.6, 9.0, 12.4, 'gold', EG2)])
leg_pair(p, skirt_panel(EG, -0.2, 5.0, mat='gold', m=0.7, t=0.5) + [C(-2.6, 5.2, -2.7, 5.2, 4.0, 0.4, 'gold', EG)])
p = piece(s, 'golden_eagle_sabatons', 'boots')
leg_pair(p, high_boots(EG, 5.0, mat='gold', cuff=EG2))

s = new_set('amazon_battle_armor', 'Amazon Battle Armour (Themyscira)', [('minecraft:strength', 1), ('minecraft:resistance', 1)], [2, 6, 5, 2], 'rare', 'amazon_warrior')
p = piece(s, 'amazon_helm', 'helmet')
p.add('head', helmet('#c8a040', 'gold', open_face=True, crest=[C(-0.6, -11.0, -4.0, 1.2, 2.4, 8.4, 'fur', '#b81c28')]))
p = piece(s, 'amazon_cuirass', 'chestplate')
p.add('body', [torso('#c8a040', 0.6, mat='gold', decal=[(FRONT, d_hstripe('#a8802a', 0.4, 0.45))])] +
      lames(-4.6, 9.0, -3.0, 9.2, 2, 1.6, col='#7a4a2a', mat='leather'))
p.add('body', [C(-4.0, -0.4, 2.6, 8.0, 14.0, 0.5, 'fold', '#b81c28')], anim='sway', amp=0.45, pivot=(0, -0.4, 2.6))
arm_pair(p, pauldron('#c8a040', 2, 'gold') + [shell('right_arm', 0.55, 6.0, 9.6, 'gold', '#c8a040')])
p = piece(s, 'amazon_pteruges', 'leggings')
leg_pair(p, skirt_panel('#7a4a2a', -0.2, 4.6, mat='leather', m=0.6, t=0.4, decal=[(FN, d_vstripe('#5a3418', 0.45, 0.55))]))
p = piece(s, 'amazon_sandals', 'boots')
leg_pair(p, [C(-2.6, 11.4, -3.4, 5.2, 0.8, 6.0, 'leather', '#5a3a22'), shell('right_leg', 0.4, 4.0, 11.4, 'gold', '#c8a040')])

# ============================================================================ The Flash family
for sid, name, who, base, trim, emb, bonus in [
        ('scarlet_speedster', "The Flash's Suit", 'flash', FL_RED, FL_GOLD, e_flash(FL_GOLD, '#f4f4f0', FL_GOLD),
         [('minecraft:speed', 3), ('minecraft:haste', 2), ('minecraft:jump_boost', 1)]),
        ('reverse_flash_suit', "Reverse-Flash's Suit", 'reverse_flash', '#e8c020', '#c01818', e_flash('#c01818', '#141418', '#c01818'),
         [('minecraft:speed', 3), ('minecraft:haste', 2), ('minecraft:strength', 1)]),
        ('kid_flash_suit', "Kid Flash's Suit", 'kid_flash', '#e8c020', '#c01818', e_bolt('#c01818'),
         [('minecraft:speed', 2), ('minecraft:haste', 1)]),
        ('zoom_suit', "Zoom's Suit", 'zoom', '#121216', '#2a4ae8', e_bolt('#2a4ae8'),
         [('minecraft:speed', 3), ('minecraft:strength', 1), ('minecraft:night_vision', 0)])]:
    s = new_set(sid, name, bonus, [2, 7, 6, 3], 'epic', who)
    p = piece(s, sid + '_cowl', 'helmet')
    head = cowl(base, 0, lens='#f8f8f8' if sid != 'zoom_suit' else '#4a6aff', mat='cloth')
    head += [C(-5.0, -6.0, -1.4, 0.6, 1.0, 2.2, 'gold', trim), C(-5.4, -6.6, -0.4, 0.6, 1.0, 1.6, 'gold', trim),     # lightning ear wings
             C(4.4, -6.0, -1.4, 0.6, 1.0, 2.2, 'gold', trim), C(4.8, -6.6, -0.4, 0.6, 1.0, 1.6, 'gold', trim)]
    p.add('head', head)
    p = piece(s, sid + '_suit', 'chestplate')
    p.add('body', [torso(base, 0.4, decal=emblem(emb, sw=0.6, sh=0.4, cy=0.28)), shell('body', 0.55, 8.8, 10.0, 'cloth', trim)] +
          ([C(-3.0, 9.0, -2.95, 6.0, 0.4, 0.3, 'glow', trim)] if sid != 'scarlet_speedster' else []))
    arm_pair(p, bodysuit_arms(base) + [C(-3.5, 7.4, -2.55, 0.4, 0.8, 5.1, 'gold', trim)])
    p = piece(s, sid + '_tights', 'leggings')
    super_legs(p, base)
    leg_pair(p, [C(-2.45, 4.0, -2.45, 0.3, 0.8, 4.9, 'gold', trim)])
    p = piece(s, sid + '_boots', 'boots')
    leg_pair(p, high_boots(trim if sid == 'scarlet_speedster' else base, 6.0, cuff=trim, sole=trim) +
             [C(-2.8, 6.4, -0.8, 0.4, 1.2, 2.0, 'gold', trim)])

# ============================================================================ The Lantern Corps
LANTERNS = [
    ('green', 'Green Lantern Corps Uniform', 'green_lantern', '#1c8a3a', '#16181c', '#7dff8a', [('minecraft:resistance', 1), ('minecraft:slow_falling', 0), ('minecraft:strength', 1)]),
    ('yellow', 'Sinestro Corps Uniform', 'sinestro', '#e8c020', '#16181c', '#fff070', [('minecraft:strength', 2), ('minecraft:slow_falling', 0)]),
    ('red', 'Red Lantern Corps Uniform', 'atrocitus', '#b81018', '#1c0c0c', '#ff3030', [('minecraft:strength', 2), ('minecraft:fire_resistance', 0)]),
    ('orange', 'Orange Lantern Uniform', 'larfleeze', '#e87818', '#1c140c', '#ffa040', [('minecraft:haste', 2), ('minecraft:luck', 1)]),
    ('blue', 'Blue Lantern Corps Uniform', 'saint_walker', '#1c58c8', '#e8ecf4', '#70b8ff', [('minecraft:regeneration', 1), ('minecraft:resistance', 0)]),
    ('indigo', 'Indigo Tribe Robes', 'indigo_1', '#4a2a8a', '#2a1c3a', '#9a70ff', [('minecraft:speed', 1), ('minecraft:regeneration', 0)]),
    ('violet', 'Star Sapphire Uniform', 'star_sapphire', '#a01c8a', '#e8e0f0', '#ff70e0', [('minecraft:regeneration', 1), ('minecraft:slow_falling', 0)]),
    ('black', 'Black Lantern Corps Uniform', 'nekron', '#1a1a20', '#2a2a30', '#d8d8e0', [('minecraft:resistance', 2), ('minecraft:wither', 0)]),
    ('white', 'White Lantern Uniform', 'white_lantern', '#f0f0f4', '#c8ccd8', '#ffffff', [('minecraft:regeneration', 2), ('minecraft:resistance', 1)]),
]
LANTERN_SETS = {}
for corps, name, who, main, dark, glow, bonus in LANTERNS:
    sid = f'{corps}_lantern_uniform'
    LANTERN_SETS[corps] = sid
    s = new_set(sid, name, bonus, [2, 7, 6, 3], 'epic', who)
    p = piece(s, f'{corps}_lantern_mask', 'helmet')
    p.add('head', domino(main if corps not in ('white', 'blue') else dark, '#f8f8f8' if corps != 'black' else '#f0f0f0'))
    p = piece(s, f'{corps}_lantern_suit', 'chestplate')
    body_col = dark if corps not in ('white', 'blue', 'violet') else main
    side_col = main if corps not in ('white', 'blue', 'violet') else dark
    p.add('body', [torso(body_col, 0.42, decal=emblem(e_lantern(glow, '#0c0c10' if corps != 'black' else '#f0f0f0'), sw=0.55, sh=0.36, cy=0.28) +
                         [(FN, d_vstripe(side_col, 0.0, 0.18)), (FN, d_vstripe(side_col, 0.82, 1.0))]),
                   C(-1.0, 2.2, -2.95, 2.0, 1.6, 0.3, 'glow', glow)])
    if corps == 'red':
        p.add('body', [C(-2.4, 0.4, -3.1, 4.8, 3.0, 0.3, 'glow', '#ff2020')])              # the rage-vomit plasma
    arm_pair(p, bodysuit_arms(body_col, glove=side_col, glove_top=6.4) +
             [C(-3.75, 9.0, -1.0, 0.6, 0.8, 1.6, 'glow', glow)])                       # the ring on the right hand
    if corps == 'indigo':
        p.add('body', [C(-5.0, -0.4, 2.5, 10.0, 18.0, 0.5, 'fold', main)], anim='sway', amp=0.5, pivot=(0, -0.4, 2.5))
    p = piece(s, f'{corps}_lantern_tights', 'leggings')
    p.add('body', waist(body_col))
    leg_pair(p, [shell('right_leg', 0.35, -0.2, 11, 'cloth', body_col, decal=[(FN, d_vstripe(side_col, 0.0, 0.22))])])
    p = piece(s, f'{corps}_lantern_boots', 'boots')
    leg_pair(p, high_boots(side_col, 5.0, cuff=body_col))

# ============================================================================ Aquaman
s = new_set('king_of_atlantis', "Aquaman's Scale Armour", [('minecraft:water_breathing', 0), ('minecraft:dolphins_grace', 1), ('minecraft:conduit_power', 0), ('minecraft:strength', 1)],
            [3, 8, 6, 3], 'epic', 'aquaman')
AO, AG, AGD = '#e8821c', '#1c8a3a', '#e8b830'
p = piece(s, 'aquaman_crown', 'helmet')
p.add('head', [C(-4.6, -8.8, -4.6, 9.2, 1.4, 9.2, 'gold', AGD)] + [C(-4.2 + i * 2.0, -10.6 + abs(i - 2) * 0.5, -4.8, 0.8, 2.0, 0.6, 'gold', AGD) for i in range(5)] +
      [C(-4.4, -8.6, 3.8, 8.8, 11.0, 0.7, 'fold', '#e8c050')])
p = piece(s, 'aquaman_scales', 'chestplate')
p.add('body', [torso(AO, 0.45, mat='plate', decal=[(('north', 'south', 'west', 'east'), d_grid('#c86a10', 2))]),
               shell('body', 0.6, 9.0, 10.6, 'gold', AGD)] + [C(-0.9, 9.2, -2.9, 1.8, 1.4, 0.4, 'gold', '#f8d860')])
arm_pair(p, [sleeve(AO, 0.45, 5, 'plate', decal=[(('north', 'south', 'west', 'east'), d_grid('#c86a10', 2))])] + gloves(AG, 6.0, 0.55, fins=3, fin_col=AG))
p = piece(s, 'aquaman_greaves', 'leggings')
super_legs(p, AG)
p = piece(s, 'aquaman_boots', 'boots')
leg_pair(p, high_boots(AG, 6.0, mat='plate'))

s = new_set('atlantean_war_armor', 'Atlantean War Armour', [('minecraft:water_breathing', 0), ('minecraft:dolphins_grace', 0), ('minecraft:resistance', 1)],
            [2, 7, 5, 2], 'rare', 'atlantean_soldier')
AT, AT2 = '#2a8a8a', '#1a5a6a'
p = piece(s, 'atlantean_helm', 'helmet')
p.add('head', helmet(AT, 'metal', '#70e8ff', crest=[C(-0.5, -11.4, -3.6, 1.0, 2.8, 8.0, 'metal', AT2)] +
                     [C(-5.4, -6.0, -1.0, 0.8, 4.0, 3.0, 'metal', AT2), C(4.6, -6.0, -1.0, 0.8, 4.0, 3.0, 'metal', AT2)]))
p = piece(s, 'atlantean_cuirass', 'chestplate')
p.add('body', [torso(AT, 0.6, mat='metal', decal=[(FRONT, d_grid(AT2, 3))])] + lames(-4.6, 8.4, -2.9, 9.2, 2, 1.6, col=AT2, mat='metal'))
arm_pair(p, pauldron(AT, 3, 'metal') + gloves(AT2, 6.0, 0.55, 'metal', 3, AT))
p = piece(s, 'atlantean_greaves', 'leggings')
leg_pair(p, trousers(AT2, 0.4, 11, 'metal') + [C(-2.6, 3.0, -2.7, 5.2, 4.0, 0.4, 'metal', AT)])
p = piece(s, 'atlantean_boots', 'boots')
leg_pair(p, high_boots(AT, 5.0, mat='metal'))

s = new_set('black_manta_armor', "Black Manta's Armour", [('minecraft:water_breathing', 0), ('minecraft:dolphins_grace', 1), ('minecraft:strength', 1), ('minecraft:night_vision', 0)],
            [4, 8, 6, 3], 'epic', 'black_manta')
BM, BMD = '#141418', '#2a2a30'
p = piece(s, 'black_manta_helmet', 'helmet')
p.add('head', [C(-5.6, -10.4, -5.4, 11.2, 11.0, 10.6, 'metal', BM),
               C(-4.6, -7.6, -6.0, 3.6, 3.6, 0.8, 'glow', '#ff2020'), C(1.0, -7.6, -6.0, 3.6, 3.6, 0.8, 'glow', '#ff2020'),
               C(-0.6, -12.6, -2.0, 1.2, 2.4, 6.0, 'metal', BMD), C(-1.5, -2.4, -6.0, 3.0, 2.4, 1.0, 'metal', BMD)])
p = piece(s, 'black_manta_suit', 'chestplate')
p.add('body', [torso(BM, 0.55, mat='leather', decal=[(FRONT, d_hstripe(BMD, 0.3, 0.36))]), C(-3.0, 2.0, 2.6, 6.0, 7.0, 2.2, 'metal', BMD)])
arm_pair(p, bodysuit_arms(BM, 0.5, BMD, 6.0, fins=3, fin_col='#c81c1c'))
p = piece(s, 'black_manta_legs', 'leggings')
super_legs(p, BM, None, BMD, '#c81c1c')
p = piece(s, 'black_manta_flippers', 'boots')
leg_pair(p, high_boots(BM, 5.0) + [C(-2.8, 11.6, -5.8, 5.6, 0.4, 3.0, 'leather', BMD)])

# ============================================================================ Martian Manhunter
s = new_set('manhunter', "Martian Manhunter's Harness", [('minecraft:invisibility', 0), ('minecraft:slow_falling', 0), ('minecraft:strength', 1), ('minecraft:night_vision', 0)],
            [2, 7, 5, 2], 'epic', 'martian_manhunter')
MR, MB = '#c81c24', '#1c3aa0'
p = piece(s, 'manhunter_brow', 'helmet')
p.add('head', [C(-4.5, -6.0, -4.7, 9.0, 1.2, 0.6, 'cloth', '#1a6a2a'), C(-3.4, -4.9, -4.6, 2.4, 0.8, 0.2, 'glow', '#ff3030'),
               C(1.0, -4.9, -4.6, 2.4, 0.8, 0.2, 'glow', '#ff3030')])
p = piece(s, 'manhunter_harness', 'chestplate')
p.add('body', [torso('#2a8a3a', 0.2, decal=emblem(e_x(MR), sw=1.0, sh=0.75, cy=0.38)),
               C(-4.9, -0.8, -2.9, 1.6, 1.6, 1.0, 'gold', '#e8b830'), C(3.3, -0.8, -2.9, 1.6, 1.6, 1.0, 'gold', '#e8b830')] + belt(MR, 9.0, 1.2, 0.5, 'leather'))
cape(p, MB, '#14286e', length=22, wide=1.8, collar=MB)
arm_pair(p, gloves(MR, 8.4, 0.5))
p = piece(s, 'manhunter_trunks', 'leggings')
p.add('body', [shell('body', 0.4, 9.0, 12.3, 'cloth', MB)])
leg_pair(p, [shell('right_leg', 0.4, -0.2, 2.4, 'cloth', MB)])
p = piece(s, 'manhunter_boots', 'boots')
leg_pair(p, high_boots(MB, 6.4))

# ============================================================================ Cyborg
s = new_set('cyborg_body', "Cyborg's Cybernetic Body", [('minecraft:resistance', 2), ('minecraft:strength', 1), ('minecraft:night_vision', 0), ('minecraft:haste', 1)],
            [3, 9, 7, 3], 'epic', 'cyborg')
CS, CD, CR = '#c8ccd4', '#5a5e68', '#ff2020'
p = piece(s, 'cyborg_helmet', 'helmet')
p.add('head', [C(-4.5, -8.5, -4.5, 9.0, 8.6, 9.0, 'steel', CS, decal=[(FN, d_vstripe(CD, 0.0, 0.5))]),
               C(1.0, -5.2, -4.8, 2.4, 1.6, 0.5, 'glow', CR), C(-4.8, -5.6, -1.0, 0.6, 2.4, 2.4, 'steel', CD)])
p = piece(s, 'cyborg_chassis', 'chestplate')
p.add('body', [torso(CS, 0.7, mat='steel', decal=[(FRONT, d_grid(CD, 4))]), C(-1.4, 2.4, -3.0, 2.8, 2.8, 0.4, 'glow', CR),
               C(-4.7, 6.0, -2.95, 9.4, 0.6, 5.9, 'steel', CD)])
arm_pair(p, [shell('right_arm', 0.7, -2.0, 10.2, 'steel', CS, decal=[(FN, d_hstripe(CD, 0.45, 0.5))]),
             C(-4.0, 2.0, -2.0, 0.6, 2.0, 4.0, 'glow', CR), C(-4.2, -3.0, -3.0, 5.4, 1.6, 6.0, 'steel', CD)])
p = piece(s, 'cyborg_legs', 'leggings')
p.add('body', [shell('body', 0.7, 8.6, 12.4, 'steel', CD)])
leg_pair(p, [shell('right_leg', 0.55, -0.2, 11, 'steel', CS, decal=[(FN, d_hstripe(CD, 0.4, 0.45))])])
p = piece(s, 'cyborg_feet', 'boots')
leg_pair(p, high_boots(CD, 6.0, mat='steel', cuff=CS))

# ============================================================================ Hawkman / Hawkgirl
s = new_set('nth_metal_harness', 'Hawkman\'s Nth Metal Harness', [('minecraft:slow_falling', 0), ('minecraft:strength', 2), ('minecraft:jump_boost', 1)],
            [3, 8, 6, 3], 'epic', 'hawkman')
HK, HY, NM = '#d8b828', '#2a8a3a', '#a8acb8'
p = piece(s, 'hawk_helmet', 'helmet')
p.add('head', helmet(HK, 'gold', open_face=True, crest=[C(-1.0, -9.6, -6.4, 2.0, 1.6, 2.0, 'gold', HK), C(-0.6, -8.4, -7.0, 1.2, 1.2, 1.0, 'gold', '#a88820')] +
                     [C(-6.4, -9.0 + i, -1.0 + i, 1.8, 1.0, 3.0, 'gold', HK) for i in range(3)] +
                     [C(4.6, -9.0 + i, -1.0 + i, 1.8, 1.0, 3.0, 'gold', HK) for i in range(3)]))
p = piece(s, 'hawk_harness', 'chestplate')
p.add('body', [torso('#d8a070', 0.15, decal=emblem(e_x('#4a2a1a'), sw=1.0, sh=0.8, cy=0.4)), C(-1.4, 3.0, -2.6, 2.8, 2.8, 0.4, 'gold', HK)] +
      belt(HY, 9.0, 1.4, 0.55, 'leather', HK))
wings(p, NM, '#7a7e88', span=11.0, feathers=7, amp=0.9, mat='metal')
arm_pair(p, gloves(HY, 6.0, 0.5, 'leather'))
p = piece(s, 'hawk_trunks', 'leggings')
p.add('body', [shell('body', 0.4, 9.0, 12.3, 'cloth', HY)])
leg_pair(p, trousers(HY, 0.3, 11))
p = piece(s, 'hawk_boots', 'boots')
leg_pair(p, high_boots(HY, 5.0, cuff=HK))

# ============================================================================ Shazam / Black Adam
for sid, name, who, base, bolt, capec, lining, bonus in [
        ('champion_of_magic', "Shazam's Suit", 'shazam', '#c81c24', '#f0c828', '#f4f4f0', '#e8b830',
         [('minecraft:strength', 2), ('minecraft:speed', 2), ('minecraft:resistance', 1), ('minecraft:luck', 1)]),
        ('black_adam_suit', "Black Adam's Suit", 'black_adam', '#18181c', '#e8b830', '#18181c', '#e8b830',
         [('minecraft:strength', 3), ('minecraft:speed', 1), ('minecraft:resistance', 1)])]:
    s = new_set(sid, name, bonus, [3, 8, 6, 3], 'epic', who)
    p = piece(s, sid + '_hair', 'helmet')
    p.add('head', [C(-4.4, -8.6, -4.4, 8.8, 1.0, 8.8, 'cloth', '#121216'), C(-4.4, -8.6, 3.8, 8.8, 5.0, 0.6, 'cloth', '#121216'),
                   C(-4.4, -8.6, -4.4, 8.8, 1.6, 0.6, 'cloth', '#121216')])
    p = piece(s, sid + '_suit', 'chestplate')
    p.add('body', [torso(base, 0.42, decal=emblem(e_bolt(bolt), sw=0.55, sh=0.6, cy=0.36))] + belt(bolt, 9.0, 1.4, 0.62, 'leather'))
    cape(p, capec, lining, length=15, wide=0.6, decal=[(BACK, d_hstripe(lining, 0.0, 0.06))], collar=bolt)
    arm_pair(p, bodysuit_arms(base) + [shell('right_arm', 0.7, 6.0, 9.4, 'gold', bolt)])
    p = piece(s, sid + '_tights', 'leggings')
    super_legs(p, base)
    p = piece(s, sid + '_boots', 'boots')
    leg_pair(p, high_boots(bolt, 5.6, mat='gold'))

# ============================================================================ Doctor Fate
s = new_set('lord_of_order', "Doctor Fate's Vestments", [('minecraft:slow_falling', 0), ('minecraft:resistance', 1), ('minecraft:regeneration', 1), ('minecraft:luck', 1)],
            [5, 7, 5, 3], 'epic', 'doctor_fate')
FG, FB = '#e8b830', '#1c3aa0'
p = piece(s, 'helmet_of_fate', 'helmet')
p.add('head', [shell('head', 0.7, -8.8, 0.3, 'gold', FG), C(-3.6, -5.4, -5.0, 2.8, 2.6, 0.5, 'gold', '#141418'),
               C(0.8, -5.4, -5.0, 2.8, 2.6, 0.5, 'gold', '#141418'), C(-0.8, -5.4, -5.1, 1.6, 4.8, 0.5, 'gold', '#c89820'),
               C(-3.0, -4.9, -5.2, 1.6, 0.6, 0.2, 'glow', '#fff0a0'), C(1.4, -4.9, -5.2, 1.6, 0.6, 0.2, 'glow', '#fff0a0')])
p = piece(s, 'fate_tunic', 'chestplate')
p.add('body', [torso(FB, 0.4, decal=[(FN, d_vstripe(FG, 0.0, 0.2)), (FN, d_vstripe(FG, 0.8, 1.0))]),
               C(-2.0, 1.2, -3.0, 4.0, 4.0, 0.5, 'gold', FG), C(-1.0, 2.2, -3.2, 2.0, 2.0, 0.3, 'glow', '#80c0ff')] +   # the Amulet of Anubis
      collar_ring(FG, -1.8, 2.2, m=1.4, t=0.6, mat='gold'))
cape(p, FG, '#c89820', length=22, wide=2.2, collar=FG)
arm_pair(p, bodysuit_arms(FB, glove=FG, glove_top=5.0, flare=0.5))
p = piece(s, 'fate_tights', 'leggings')
super_legs(p, FB, FB, FG)
p = piece(s, 'fate_boots', 'boots')
leg_pair(p, high_boots(FG, 5.0, mat='gold'))

# ============================================================================ Green Arrow / Black Canary
s = new_set('emerald_archer', "Green Arrow's Hood", [('minecraft:speed', 1), ('minecraft:luck', 1), ('minecraft:jump_boost', 0)],
            [2, 6, 5, 2], 'rare', 'green_arrow')
GA, GA2 = '#2a6a2a', '#1a4a1a'
p = piece(s, 'green_arrow_hood', 'helmet')
p.add('head', [shell('head', 0.8, -8.8, -1.0, 'fold', GA, zoff=0.6), C(-4.9, -8.8, -4.9, 9.8, 1.4, 1.2, 'fold', GA),
               C(-0.7, -10.6, -0.2, 1.4, 1.8, 3.0, 'fold', GA)] + domino(GA2))
p = piece(s, 'green_arrow_tunic', 'chestplate')
p.add('body', [torso(GA, 0.5, mat='leather', decal=[(FRONT, d_vstripe(GA2, 0.45, 0.55))]),
               C(-4.6, 0.0, 2.6, 2.6, 10.0, 2.4, 'leather', '#5a3a22')] +            # quiver
      [C(-4.4 + i * 0.7, -2.6, 3.0, 0.4, 3.0, 0.4, 'wood', '#2a6a2a') for i in range(3)] + belt('#5a3a22', 9.0, 1.4, 0.65, 'leather'))
arm_pair(p, [sleeve(GA, 0.5, 10, 'leather')] + gloves('#5a3a22', 7.0, 0.65))
p = piece(s, 'green_arrow_trousers', 'leggings')
leg_pair(p, trousers(GA2, 0.4, 11, 'leather'))
p = piece(s, 'green_arrow_boots', 'boots')
leg_pair(p, high_boots('#3a2a1a', 5.0))

s = new_set('canary_cry', "Black Canary's Jacket", [('minecraft:speed', 1), ('minecraft:strength', 1)], [2, 6, 5, 2], 'rare', 'black_canary')
p = piece(s, 'black_canary_wig', 'helmet')
p.add('head', [C(-4.4, -8.6, -4.4, 8.8, 1.0, 8.8, 'cloth', '#f0d060'), C(-4.4, -8.6, 3.8, 8.8, 13.0, 0.7, 'fold', '#f0d060'),
               C(-4.4, -8.6, -4.4, 0.6, 9.0, 8.8, 'cloth', '#f0d060'), C(3.8, -8.6, -4.4, 0.6, 9.0, 8.8, 'cloth', '#f0d060')])
p = piece(s, 'black_canary_jacket', 'chestplate')
p.add('body', [torso('#141418', 0.4, mat='leather', y1=9.0), C(-4.9, -0.4, -2.95, 2.4, 8.0, 5.9, 'leather', '#141418'),
               C(2.5, -0.4, -2.95, 2.4, 8.0, 5.9, 'leather', '#141418')] + collar_ring('#141418', -2.0, 2.4, m=1.0, t=0.5, open_front=True))
arm_pair(p, [sleeve('#141418', 0.55, 10, 'leather')])
p = piece(s, 'black_canary_fishnets', 'leggings')
p.add('body', [shell('body', 0.4, 8.6, 12.3, 'leather', '#141418')])
leg_pair(p, [shell('right_leg', 0.3, -0.2, 11, 'cloth', '#2a2a30', decal=[(FN, d_grid('#18181c', 2))])])
p = piece(s, 'black_canary_boots', 'boots')
leg_pair(p, high_boots('#141418', 3.0))

# ============================================================================ Villains
s = new_set('lex_warsuit', "Lex Luthor's Warsuit", [('minecraft:resistance', 2), ('minecraft:strength', 2), ('minecraft:slow_falling', 0), ('minecraft:night_vision', 0)],
            [4, 10, 8, 4], 'epic', 'lex_luthor')
LG, LP, LGL = '#2a8a3a', '#6a2a8a', '#7dff8a'
p = piece(s, 'warsuit_helmet', 'helmet')
p.add('head', helmet(LG, 'plate', LGL, crest=[C(-5.4, -6.6, -2.4, 0.8, 3.4, 4.8, 'plate', LP), C(4.6, -6.6, -2.4, 0.8, 3.4, 4.8, 'plate', LP)]))
p = piece(s, 'warsuit_chest', 'chestplate')
p.add('body', [torso(LG, 1.1, mat='plate', decal=[(FN, d_vstripe(LP, 0.35, 0.65))]), C(-1.6, 2.0, -3.6, 3.2, 3.2, 0.5, 'glow', LGL),
               C(-5.2, -2.8, -3.2, 10.4, 2.6, 6.4, 'plate', LP)] + lames(-5.1, 8.4, -3.3, 10.2, 3, 1.4, col=LP))
arm_pair(p, [shell('right_arm', 1.0, -2.0, 10.4, 'plate', LG), C(-4.8, -3.6, -3.6, 6.2, 3.0, 7.2, 'plate', LP),
             C(-4.2, 6.0, -3.2, 0.6, 3.0, 6.4, 'glow', LGL)])
p = piece(s, 'warsuit_legs', 'leggings')
p.add('body', [shell('body', 1.0, 8.6, 12.4, 'plate', LP)])
leg_pair(p, [shell('right_leg', 0.9, -0.2, 11, 'plate', LG), C(-3.0, 3.6, -3.1, 6.0, 3.0, 0.5, 'plate', LP)])
p = piece(s, 'warsuit_boots', 'boots')
leg_pair(p, high_boots(LP, 5.0, mat='plate', cuff=LG) + [C(-2.4, 11.4, -2.0, 4.8, 1.0, 4.0, 'glow', LGL)])

s = new_set('terminator_armor', "Deathstroke's Armour", [('minecraft:strength', 2), ('minecraft:speed', 1), ('minecraft:regeneration', 1), ('minecraft:resistance', 1)],
            [3, 8, 6, 3], 'epic', 'deathstroke')
DO, DB, DS = '#e8781c', '#1c2a4a', '#c8ccd4'
p = piece(s, 'deathstroke_mask', 'helmet')
p.add('head', [shell('head', 0.45, -8.45, 0.1, 'plate', DB, decal=[(FRONT, d_vstripe(DO, 0.5, 1.0))]),
               C(-3.2, -4.9, -4.65, 2.2, 0.9, 0.2, 'leather', '#0c0c10'), C(-4.45, -8.45, 3.6, 8.9, 3.0, 0.9, 'cloth', '#f4f4f4')])
p = piece(s, 'deathstroke_armor', 'chestplate')
p.add('body', [torso(DB, 0.6, mat='plate', decal=[(FN, d_vstripe(DO, 0.0, 0.35))]), C(-4.7, 5.0, -2.95, 9.4, 0.6, 5.9, 'plate', DS),
               C(-1.0, -1.0, 2.6, 2.0, 14.0, 1.0, 'steel', DS), C(1.4, -1.6, 2.7, 1.2, 12.0, 0.8, 'steel', '#5a5e68')])  # sword and staff on the back
arm_pair(p, [sleeve(DB, 0.5, 10, 'plate'), C(-3.7, -2.8, -2.8, 4.6, 1.4, 5.6, 'plate', DO)] + gloves(DO, 6.0, 0.6, 'plate'))
p = piece(s, 'deathstroke_legs', 'leggings')
p.add('body', waist(DB) + belt('#2a2a30', 9.0, 1.4, 0.7, 'leather', DS))
leg_pair(p, [shell('right_leg', 0.4, -0.2, 11, 'plate', DB, decal=[(FN, d_vstripe(DO, 0.0, 0.3))])] + [C(-3.0, 1.0, -1.4, 0.8, 3.0, 2.8, 'leather', '#2a2a30')])
p = piece(s, 'deathstroke_boots', 'boots')
leg_pair(p, high_boots(DO, 5.0, mat='plate'))

s = new_set('clown_prince', "The Joker's Suit", [('minecraft:luck', 2), ('minecraft:speed', 1), ('minecraft:resistance', 0)], [2, 6, 5, 2], 'epic', 'joker')
JP, JG, JO = '#6a2a8a', '#2a8a3a', '#e8781c'
p = piece(s, 'joker_hair', 'helmet')
p.add('head', [C(-4.4, -8.8, -4.4, 8.8, 1.4, 8.8, 'cloth', '#2aa84a'), C(-4.4, -8.8, 3.8, 8.8, 6.0, 0.7, 'cloth', '#2aa84a'),
               C(-4.4, -8.8, -4.4, 0.6, 4.0, 8.8, 'cloth', '#2aa84a'), C(3.8, -8.8, -4.4, 0.6, 4.0, 8.8, 'cloth', '#2aa84a'),
               C(-4.6, -9.6, -4.4, 3.6, 1.0, 3.0, 'cloth', '#2aa84a')])
p = piece(s, 'joker_suit', 'chestplate')
p.add('body', [torso(JO, 0.35), C(-2.4, -0.2, -2.6, 4.8, 9.0, 0.4, 'cloth', JG), C(-0.5, 0.0, -2.9, 1.0, 1.2, 0.4, 'cloth', '#141418'),
               C(-5.0, -0.4, -3.0, 2.8, 12.8, 6.0, 'cloth', JP), C(2.2, -0.4, -3.0, 2.8, 12.8, 6.0, 'cloth', JP),
               C(-5.0, -0.4, 2.4, 10.0, 12.8, 0.6, 'cloth', JP), C(-1.0, 0.8, -3.2, 0.8, 0.8, 0.4, 'glow', '#f8f8f8')] +   # the squirting flower
      collar_ring(JP, -1.6, 2.0, m=1.0, t=0.5, open_front=True))
p.add('body', [C(-5.0, 12.0, 2.4, 10.0, 5.0, 0.6, 'cloth', JP)], anim='sway', amp=0.35, pivot=(0, 12, 2.4))
arm_pair(p, [sleeve(JP, 0.6, 10)] + gloves('#f0f0f0', 8.6, 0.65))
p = piece(s, 'joker_trousers', 'leggings')
leg_pair(p, [shell('right_leg', 0.4, -0.2, 11, 'cloth', JP, decal=[(FN, d_vstripe('#4a1a6a', 0.45, 0.55))])])
p = piece(s, 'joker_shoes', 'boots')
leg_pair(p, boot('#141418', 10.0, sole='#0c0c0c', cuff=None) + [C(-2.6, 9.0, -2.7, 5.2, 1.0, 5.4, 'cloth', '#f4f4f4')])

s = new_set('harlequin', "Harley Quinn's Jester Suit", [('minecraft:speed', 1), ('minecraft:jump_boost', 2), ('minecraft:luck', 1)], [2, 6, 5, 2], 'rare', 'harley_quinn')
HR, HB = '#c81c24', '#141418'
p = piece(s, 'harley_jester_hood', 'helmet')
p.add('head', [C(-4.45, -8.45, -4.45, 4.45, 8.5, 8.9, 'cloth', HR), C(0.0, -8.45, -4.45, 4.45, 8.5, 8.9, 'cloth', HB),
               C(-4.45, -8.45, -4.55, 8.9, 2.0, 0.2, 'cloth', HR)])
p.add('head', [C(-7.0, -11.0, -1.0, 3.0, 2.0, 2.0, 'cloth', HR), C(-8.6, -10.0, -1.0, 1.6, 1.6, 1.6, 'cloth', '#f4f4f4')], anim='sway', amp=0.6, pivot=(-4, -8.4, 0))
p.add('head', [C(4.0, -11.0, -1.0, 3.0, 2.0, 2.0, 'cloth', HB), C(7.0, -10.0, -1.0, 1.6, 1.6, 1.6, 'cloth', '#f4f4f4')], anim='sway', amp=0.6, pivot=(4, -8.4, 0), phase=1.4)
p = piece(s, 'harley_suit', 'chestplate')
p.add('body', [C(-4.4, 0, -2.4, 4.4, 12.0, 4.8, 'cloth', HR, decal=[(FRONT, d_disc(HB, 0.5, 0.4, 1.4))]),
               C(0.0, 0, -2.4, 4.4, 12.0, 4.8, 'cloth', HB, decal=[(FRONT, d_disc(HR, 0.5, 0.4, 1.4))])] +
      collar_ring('#f4f4f4', -1.6, 2.0, m=1.4, t=0.6) + belt('#141418', 9.0, 1.2, 0.6))
p.add('right_arm', [sleeve(HB, 0.4, 10)] + gloves('#f4f4f4', 7.0, 0.55, flare=0.3))
p.add('left_arm', [shell('left_arm', 0.4, -2.4, 10, 'cloth', HR), shell('left_arm', 0.55, 7.0, 10.2, 'leather', '#f4f4f4'),
                   shell('left_arm', 0.85, 6.8, 8.2, 'leather', '#f4f4f4')])
p = piece(s, 'harley_tights', 'leggings')
p.add('right_leg', [shell('right_leg', 0.35, -0.2, 11, 'cloth', HR)])
p.add('left_leg', [shell('left_leg', 0.35, -0.2, 11, 'cloth', HB)])
p = piece(s, 'harley_boots', 'boots')
p.add('right_leg', high_boots(HB, 6.0))
p.add('left_leg', [c for c in high_boots(HR, 6.0)])

s = new_set('lord_of_apokolips', "Darkseid's Armour", [('minecraft:strength', 3), ('minecraft:resistance', 2), ('minecraft:fire_resistance', 0)],
            [4, 10, 8, 4], 'epic', 'darkseid')
DK, DB2, DST = '#2a3a6a', '#4a4e5a', '#5a5e68'
p = piece(s, 'darkseid_helm', 'helmet')
p.add('head', [shell('head', 0.5, -8.5, -6.0, 'plate', DK), C(-4.5, -8.5, 3.8, 9.0, 8.6, 0.7, 'plate', DK),
               C(-4.5, -8.5, -4.5, 0.7, 8.6, 9.0, 'plate', DK), C(3.8, -8.5, -4.5, 0.7, 8.6, 9.0, 'plate', DK),
               C(-5.0, -6.6, -4.6, 1.4, 4.0, 4.0, 'plate', DK), C(3.6, -6.6, -4.6, 1.4, 4.0, 4.0, 'plate', DK),
               C(-3.2, -4.9, -4.6, 2.2, 0.8, 0.2, 'glow', '#ff3020'), C(1.0, -4.9, -4.6, 2.2, 0.8, 0.2, 'glow', '#ff3020')])
p = piece(s, 'darkseid_tunic', 'chestplate')
p.add('body', [torso(DK, 0.55, mat='leather', decal=[(FRONT, d_disc('#1a2448', 0.5, 0.5, 3.0))]), C(-4.7, 2.0, -2.95, 9.4, 2.4, 0.4, 'plate', DB2)] +
      belt(DB2, 8.6, 2.0, 0.8, 'plate'))
arm_pair(p, [sleeve('#5a5050', 0.45, 6, 'plate')] + gloves(DK, 4.0, 0.7, 'plate', flare=0.4))
p = piece(s, 'darkseid_skirt', 'leggings')
p.add('body', [shell('body', 0.6, 8.6, 12.4, 'leather', DK)])
leg_pair(p, trousers(DK, 0.5, 11, 'leather') + skirt_panel(DB2, -0.2, 4.0, mat='plate', m=0.7, t=0.4))
p = piece(s, 'darkseid_boots', 'boots')
leg_pair(p, high_boots(DK, 4.0, mat='plate', cuff=DB2))

s = new_set('parademon_armor', 'Parademon Armour', [('minecraft:slow_falling', 0), ('minecraft:strength', 1)], [2, 6, 5, 2], 'rare', 'parademon')
PD, PD2 = '#3a3a2a', '#6a5a3a'
p = piece(s, 'parademon_helm', 'helmet')
p.add('head', helmet(PD, 'plate', '#ff8020', crest=[C(-4.4, -10.6, -2.0, 1.0, 2.2, 1.0, 'plate', PD2), C(3.4, -10.6, -2.0, 1.0, 2.2, 1.0, 'plate', PD2)]))
p = piece(s, 'parademon_carapace', 'chestplate')
p.add('body', [torso(PD, 0.7, mat='plate', decal=[(FRONT, d_grid(PD2, 3))])])
wings(p, '#5a4a3a', '#3a2a1a', span=8.0, feathers=4, amp=1.0, mat='leather', y=0.5)
arm_pair(p, pauldron(PD2, 2, 'plate') + gloves(PD, 6.0, 0.6, 'plate'))
p = piece(s, 'parademon_legs', 'leggings')
leg_pair(p, trousers(PD, 0.5, 11, 'plate'))
p = piece(s, 'parademon_boots', 'boots')
leg_pair(p, high_boots(PD2, 5.0, mat='plate'))

s = new_set('venom_harness', "Bane's Venom Harness", [('minecraft:strength', 3), ('minecraft:resistance', 1), ('minecraft:slowness', 0)], [3, 8, 6, 3], 'epic', 'bane')
p = piece(s, 'bane_mask', 'helmet')
p.add('head', [shell('head', 0.45, -8.45, 0.1, 'leather', '#141418', decal=[(FRONT, d_grid('#2a2a30', 3))]),
               C(-3.2, -4.9, -4.65, 2.2, 0.9, 0.2, 'glow', '#f4f4f4'), C(1.0, -4.9, -4.65, 2.2, 0.9, 0.2, 'glow', '#f4f4f4'),
               C(-1.0, -2.6, -4.9, 2.0, 1.6, 0.6, 'steel', '#8a8e98'),
               C(-4.8, -1.0, 2.4, 1.0, 4.0, 1.0, 'glow', '#7dff3a'), C(3.8, -1.0, 2.4, 1.0, 4.0, 1.0, 'glow', '#7dff3a')])   # Venom tubes
p = piece(s, 'bane_harness', 'chestplate')
p.add('body', [torso('#d8a070', 0.15, decal=emblem(e_x('#141418'), sw=0.9, sh=0.6, cy=0.32)), C(-3.0, 1.0, 2.4, 6.0, 7.0, 2.4, 'steel', '#5a5e68'),
               C(-1.0, 2.0, 4.6, 2.0, 4.0, 0.6, 'glow', '#7dff3a')] + belt('#141418', 9.0, 1.6, 0.6))
arm_pair(p, gloves('#141418', 7.0, 0.65) + [C(-3.9, 3.0, -0.6, 0.6, 3.0, 1.2, 'glow', '#7dff3a')])
p = piece(s, 'bane_trousers', 'leggings')
leg_pair(p, trousers('#2a2a30', 0.45, 11, 'leather'))
p = piece(s, 'bane_boots', 'boots')
leg_pair(p, high_boots('#141418', 5.0))

s = new_set('cryo_suit', "Mister Freeze's Cryo-Suit", [('minecraft:resistance', 2), ('minecraft:fire_resistance', 0), ('minecraft:slowness', 0)],
            [4, 9, 7, 3], 'epic', 'mr_freeze')
FS, FB2, FI = '#c8ccd4', '#3a6a9a', '#a0e8ff'
p = piece(s, 'freeze_dome', 'helmet')
p.add('head', [C(-5.0, -9.2, -5.0, 10.0, 0.6, 10.0, 'glow', FI), C(-5.0, -9.2, -5.0, 0.4, 9.2, 10.0, 'glow', FI),
               C(4.6, -9.2, -5.0, 0.4, 9.2, 10.0, 'glow', FI), C(-5.0, -9.2, -5.0, 10.0, 9.2, 0.4, 'glow', FI),
               C(-5.0, -9.2, 4.6, 10.0, 9.2, 0.4, 'glow', FI),
               C(-3.4, -5.4, -4.6, 2.6, 1.2, 0.3, 'glow', '#ff3030'), C(0.8, -5.4, -4.6, 2.6, 1.2, 0.3, 'glow', '#ff3030'),
               C(-5.4, -0.4, -5.4, 10.8, 1.2, 10.8, 'steel', FS)])
p = piece(s, 'freeze_cryo_suit', 'chestplate')
p.add('body', [torso(FS, 1.0, mat='steel', decal=[(FRONT, d_vstripe(FB2, 0.3, 0.7))]), C(-1.6, 2.0, -3.4, 3.2, 3.2, 0.5, 'glow', FI),
               C(-3.4, 0.0, 3.0, 6.8, 9.0, 2.4, 'steel', FB2), C(-2.4, 1.0, 5.4, 1.6, 7.0, 0.4, 'glow', FI), C(0.8, 1.0, 5.4, 1.6, 7.0, 0.4, 'glow', FI)])
arm_pair(p, [shell('right_arm', 1.0, -2.0, 10.4, 'steel', FS), C(-4.6, -3.2, -3.4, 5.8, 2.4, 6.8, 'steel', FB2)])
p = piece(s, 'freeze_legs', 'leggings')
leg_pair(p, [shell('right_leg', 0.8, -0.2, 11, 'steel', FS, decal=[(FN, d_hstripe(FB2, 0.3, 0.4))])])
p = piece(s, 'freeze_boots', 'boots')
leg_pair(p, high_boots(FB2, 5.0, mat='steel', cuff=FS))

s = new_set('scarecrow_rags', "Scarecrow's Rags", [('minecraft:speed', 1), ('minecraft:night_vision', 0)], [2, 5, 4, 2], 'rare', 'scarecrow')
p = piece(s, 'scarecrow_mask', 'helmet')
p.add('head', [shell('head', 0.45, -8.45, 0.1, 'fold', '#a88a5a', decal=[(FRONT, d_hstripe('#3a2a1a', 0.78, 0.82))]),
               C(-3.2, -5.2, -4.65, 2.2, 1.2, 0.2, 'glow', '#ff8a20'), C(1.0, -5.2, -4.65, 2.2, 1.2, 0.2, 'glow', '#ff8a20'),
               C(-6.4, -9.4, -6.4, 12.8, 0.6, 12.8, 'straw', '#6a5030'), C(-4.0, -12.4, -4.0, 8.0, 3.0, 8.0, 'straw', '#6a5030'),
               C(-4.6, -0.4, -4.6, 9.2, 0.8, 9.2, 'rope', '#a88a40')])
p = piece(s, 'scarecrow_coat', 'chestplate')
p.add('body', [torso('#5a4a3a', 0.5, mat='fold')])
p.add('body', [C(-5.0, 0.0, 2.4, 10.0, 18.0, 0.6, 'fold', '#4a3a2a')], anim='sway', amp=0.6, pivot=(0, 0, 2.4))
arm_pair(p, [sleeve('#5a4a3a', 0.55, 10, 'fold'), C(-3.8, 9.6, -1.6, 0.6, 2.0, 0.6, 'steel', '#a8acb8')])
p = piece(s, 'scarecrow_trousers', 'leggings')
leg_pair(p, trousers('#3a3020', 0.45, 11, 'fold') + [shell('right_leg', 0.6, 9.4, 10.2, 'rope', '#a88a40')])
p = piece(s, 'scarecrow_boots', 'boots')
leg_pair(p, high_boots('#3a2a1a', 7.0))

# ============================================================================ Others
s = new_set('man_of_steel_armor', "Steel's Armour", [('minecraft:resistance', 2), ('minecraft:strength', 2)], [4, 9, 7, 3], 'epic', 'steel')
ST = '#a8acb8'
p = piece(s, 'steel_helmet', 'helmet')
p.add('head', helmet(ST, 'steel', '#a0e0ff'))
p = piece(s, 'steel_armor', 'chestplate')
p.add('body', [torso(ST, 0.8, mat='steel', decal=emblem(e_shield(SUP_RED, ST, SUP_RED), sw=0.75, sh=0.42, cy=0.28))])
cape(p, SUP_RED, '#a01820', length=20, wide=1.8)
arm_pair(p, [shell('right_arm', 0.8, -2.0, 10.4, 'steel', ST), C(-4.4, -3.0, -3.2, 5.6, 2.0, 6.4, 'steel', '#7a7e88')])
p = piece(s, 'steel_legs', 'leggings')
leg_pair(p, [shell('right_leg', 0.7, -0.2, 11, 'steel', ST)])
p = piece(s, 'steel_boots', 'boots')
leg_pair(p, high_boots('#7a7e88', 5.0, mat='steel'))

s = new_set('scarab_armor', "Blue Beetle's Scarab Armour", [('minecraft:slow_falling', 0), ('minecraft:resistance', 1), ('minecraft:strength', 1), ('minecraft:night_vision', 0)],
            [3, 8, 6, 3], 'epic', 'blue_beetle')
BB, BB2, BG = '#1c4cc8', '#141428', '#3ad0ff'
p = piece(s, 'scarab_helm', 'helmet')
p.add('head', [shell('head', 0.5, -8.5, 0.2, 'plate', BB, decal=[(FRONT, d_vstripe(BB2, 0.4, 0.6))]),
               C(-3.6, -5.6, -4.8, 3.0, 2.0, 0.4, 'glow', '#ffd020'), C(0.6, -5.6, -4.8, 3.0, 2.0, 0.4, 'glow', '#ffd020')])
p = piece(s, 'scarab_chest', 'chestplate')
p.add('body', [torso(BB, 0.7, mat='plate', decal=[(FRONT, d_shape(lambda a, b: BB2 if (a - 0.5) ** 2 / 0.25 + (b - 0.5) ** 2 / 0.25 < 1 else None, 0.5, 0.3, 0.5, 0.35))]),
               C(-2.6, -0.4, 2.8, 5.2, 7.0, 1.6, 'plate', BB2, decal=[(BACK, d_vstripe(BG, 0.48, 0.52))])])
wings(p, BB2, BG, span=7.0, feathers=4, amp=0.3, mat='plate', y=0.0)
arm_pair(p, [shell('right_arm', 0.6, -2.0, 10.4, 'plate', BB2), C(-4.0, 1.0, -2.2, 0.8, 6.0, 4.4, 'plate', BB)])
p = piece(s, 'scarab_legs', 'leggings')
leg_pair(p, [shell('right_leg', 0.5, -0.2, 11, 'plate', BB2), C(-2.6, 1.0, -2.6, 5.2, 4.0, 0.5, 'plate', BB)])
p = piece(s, 'scarab_boots', 'boots')
leg_pair(p, high_boots(BB, 5.0, mat='plate'))

s = new_set('hellblazer_coat', "Constantine's Trench Coat", [('minecraft:luck', 1), ('minecraft:fire_resistance', 0), ('minecraft:night_vision', 0)],
            [1, 6, 4, 2], 'rare', 'john_constantine')
p = piece(s, 'constantine_hair', 'helmet')
p.add('head', [C(-4.4, -8.8, -4.4, 8.8, 1.4, 8.8, 'cloth', '#e8c870'), C(-4.4, -8.8, 3.8, 8.8, 4.0, 0.7, 'cloth', '#e8c870')])
p = piece(s, 'constantine_coat', 'chestplate')
p.add('body', [torso('#f4f4f2', 0.35), C(-0.8, 0.0, -2.6, 1.6, 7.0, 0.3, 'cloth', '#a81c24'),
               C(-5.0, -0.4, -3.0, 2.8, 12.8, 6.0, 'fold', '#b89860'), C(2.2, -0.4, -3.0, 2.8, 12.8, 6.0, 'fold', '#b89860'),
               C(-5.0, -0.4, 2.4, 10.0, 12.8, 0.6, 'fold', '#b89860')] + collar_ring('#b89860', -2.0, 2.6, m=1.1, t=0.5, open_front=True) +
      belt('#b89860', 8.6, 1.2, 1.1, 'fold'))
p.add('body', [C(-5.0, 12.0, 2.4, 10.0, 7.0, 0.6, 'fold', '#b89860'), C(-5.0, 12.0, -3.0, 2.8, 7.0, 0.6, 'fold', '#b89860'),
               C(2.2, 12.0, -3.0, 2.8, 7.0, 0.6, 'fold', '#b89860')], anim='sway', amp=0.4, pivot=(0, 12, 0))
arm_pair(p, [sleeve('#b89860', 0.65, 10, 'fold')])
p = piece(s, 'constantine_trousers', 'leggings')
leg_pair(p, trousers('#2a2a30', 0.4, 11))
p = piece(s, 'constantine_shoes', 'boots')
leg_pair(p, boot('#141418', 10.0, sole='#0c0c0c'))

s = new_set('task_force_x', 'Task Force X Gear', [('minecraft:resistance', 1), ('minecraft:strength', 0)], [2, 6, 5, 2], 'rare', 'belle_reve_guard')
TX, TX2 = '#3a3e34', '#22241e'
p = piece(s, 'task_force_helmet', 'helmet')
p.add('head', helmet(TX, 'plate', '#202020', open_face=True))
p = piece(s, 'task_force_vest', 'chestplate')
p.add('body', [torso('#4a4e44', 0.4), shell('body', 0.9, 0.5, 9.4, 'leather', TX)] +
      [C(-4.4 + i * 2.2, 5.0, -3.4, 1.8, 2.4, 0.8, 'leather', TX2) for i in range(4)] + belt(TX2, 9.0, 1.4, 0.8))
arm_pair(p, [sleeve('#4a4e44', 0.5, 6)] + gloves(TX2, 7.0, 0.6))
p = piece(s, 'task_force_trousers', 'leggings')
leg_pair(p, trousers('#4a4e44', 0.45, 11) + [C(-3.0, 3.0, -1.4, 0.8, 2.6, 2.8, 'leather', TX2), C(-2.7, 4.0, -2.8, 5.4, 2.2, 0.6, 'plate', TX)])
p = piece(s, 'task_force_boots', 'boots')
leg_pair(p, high_boots(TX2, 6.0, sole='#101010'))

s = new_set('arkham_inmate_jumpsuit', 'Arkham Inmate Jumpsuit', [('minecraft:speed', 0)], [1, 4, 3, 1], 'uncommon', 'arkham_inmate')
p = piece(s, 'inmate_cap', 'helmet')
p.add('head', [C(-4.4, -8.8, -4.4, 8.8, 1.4, 8.8, 'cloth', '#e8781c'), C(-4.4, -7.6, -6.2, 8.8, 0.4, 2.0, 'cloth', '#e8781c')])
p = piece(s, 'inmate_jumpsuit', 'chestplate')
p.add('body', [torso('#e8781c', 0.42, decal=[(BACK, d_hstripe('#141418', 0.2, 0.3))])])
arm_pair(p, [sleeve('#e8781c', 0.45, 6)])
p = piece(s, 'inmate_trousers', 'leggings')
leg_pair(p, trousers('#e8781c', 0.42, 11))
p = piece(s, 'inmate_shoes', 'boots')
leg_pair(p, boot('#f4f4f4', 10.0, sole='#c8c8c8'))

s = new_set('lexcorp_security', 'LexCorp Security Armour', [('minecraft:resistance', 1)], [2, 6, 5, 2], 'uncommon', 'lexcorp_guard')
p = piece(s, 'lexcorp_helmet', 'helmet')
p.add('head', helmet('#2a2a30', 'plate', '#7dff8a'))
p = piece(s, 'lexcorp_vest', 'chestplate')
p.add('body', [torso('#2a2a30', 0.6, mat='plate', decal=[(FRONT, d_disc('#2a8a3a', 0.5, 0.3, 2.0))])])
arm_pair(p, [sleeve('#3a3a40', 0.5, 10)] + gloves('#141418', 7.0, 0.6))
p = piece(s, 'lexcorp_trousers', 'leggings')
leg_pair(p, trousers('#3a3a40', 0.45, 11))
p = piece(s, 'lexcorp_boots', 'boots')
leg_pair(p, high_boots('#141418', 6.0))


def armor_for(who):
    """Armour sets that belong to a signature key (for drops and catalyst rewards)."""
    return [s['id'] for s in SETS if s.get('who') == who]
