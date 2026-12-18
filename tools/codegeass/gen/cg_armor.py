"""Hand-modelled Code Geass outfits as wearable 3D armour sets.

Built with the shared armour kit in tools/armor3d (core.Piece / C / shell, parts.py helpers):
every piece is layered cubes on the player's head, body, arms and legs (anchor-local, y down,
-z is the front), with animated capes. content.py emits each piece with core.emit and writes an
empty equipment asset so 26.4 draws only the 3D look.
"""
import os
import sys

ARMOR3D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'armor3d')
sys.path.append(ARMOR3D)
from core import C, Piece, shell  # noqa: E402
from parts import (FN, arm_pair, leg_pair, torso, sleeve, collar_ring, buttons, belt, boot, trousers, waist,  # noqa: E402
                   skirt_panel, d_hstripe, d_vstripe, d_disc, d_grid)

NS = 'codegeass'
SETS = []


def new_set(sid, name, bonus, defense, rarity='rare'):
    s = dict(id=sid, name=name, bonus=bonus, defense=defense, rarity=rarity, pieces={})
    SETS.append(s)
    return s


def piece(s, pid, slot):
    p = Piece(NS, pid, slot)
    s['pieces'][slot] = p
    return p


def cape(p, col, lining, length=19.0, top=-0.6, wide=1.4, amp=0.5):
    """A cape hanging from the shoulders: the back panel sways, the lining shows at the sides."""
    p.add('body', [C(-4 - wide + 0.2, top, 2.6, 8 + 2 * wide - 0.4, length - 0.2, 0.2, 'cloth', lining),
                   C(-4 - wide, top, 2.8, 8 + 2 * wide, length, 0.6, 'fold', col)],
          anim='sway', amp=amp, pivot=(0, top, 2.6))
    p.add('body', [C(-4 - wide - 0.4, -1.2, -2.6, 1.4, 2.6, 5.6, 'fold', col), C(4 + wide - 1.0, -1.2, -2.6, 1.4, 2.6, 5.6, 'fold', col)])


def epaulette(col, fringe):
    return [C(-4.0, -2.9, -2.8, 4.8, 1.0, 5.6, 'gold', col)] + [C(-4.1 + i * 1.1, -2.0, -2.8, 0.4, 1.4, 5.6, 'rope', fringe) for i in range(4)]


# ============================================================================ Zero
s = new_set('zero', "Zero's Costume", [('minecraft:speed', 0), ('minecraft:resistance', 0), ('minecraft:night_vision', 0)], [3, 7, 5, 2], 'epic')
BLACK, PURPLE, GOLD = '#18161c', '#4a2470', '#d8b040'
p = piece(s, 'zero_mask', 'helmet')
p.add('head', [shell('head', 0.6, mat='metal', col=BLACK),
               C(-3.6, -8.0, -4.95, 7.2, 6.4, 0.5, 'metal', PURPLE, decal=[(FN, d_hstripe(GOLD, 0.48, 0.56))]),
               C(-0.6, -8.2, -5.15, 1.2, 4.6, 0.4, 'metal', '#7a3ab0'),
               C(-4.7, -6.4, -4.2, 0.6, 4.4, 8.4, 'metal', PURPLE), C(4.1, -6.4, -4.2, 0.6, 4.4, 8.4, 'metal', PURPLE),
               C(-1.0, -10.2, -1.0, 2.0, 1.8, 6.4, 'metal', BLACK),          # crest running front to back
               C(-0.7, -9.6, 4.6, 1.4, 6.0, 1.4, 'metal', BLACK),            # back fin
               C(-4.6, -1.4, -4.6, 9.2, 1.6, 9.2, 'metal', PURPLE)])         # neck ring
p = piece(s, 'zero_cape', 'chestplate')
p.add('body', [torso(BLACK, 0.5), C(-1.6, 0.2, -2.9, 3.2, 3.6, 0.4, 'cloth', '#e8e4d8'),          # cravat
               C(-4.6, 9.0, -2.8, 9.2, 1.4, 5.6, 'leather', PURPLE)] + buttons(GOLD, [-2.6, 2.6], [4.5, 6.5, 8.5], z=-2.8, s=0.6))
p.add('body', collar_ring(BLACK, -3.4, 3.6, m=1.3, t=0.6, open_front=True))
p.add('body', [C(-5.6, -3.6, -3.4, 1.3, 3.6, 6.8, 'cloth', PURPLE), C(4.3, -3.6, -3.4, 1.3, 3.6, 6.8, 'cloth', PURPLE)])
cape(p, BLACK, '#5a2a8a', length=21.0, wide=1.8, amp=0.6)
arm_pair(p, [sleeve(BLACK, 0.5, 10), shell('right_arm', 0.75, 8.6, 10.2, 'cloth', PURPLE), shell('right_arm', 0.6, 9.8, 10.2, 'gold', GOLD)])
p = piece(s, 'zero_trousers', 'leggings')
p.add('body', waist(BLACK))
leg_pair(p, trousers(BLACK, 0.4, 11))
p = piece(s, 'zero_boots', 'boots')
leg_pair(p, boot(BLACK, 6.5, sole='#101014', cuff=PURPLE))

# ============================================================================ Knights of the Round
s = new_set('knight_of_the_round', 'Knight of the Round Uniform', [('minecraft:strength', 0), ('minecraft:resistance', 0), ('minecraft:health_boost', 0)],
            [3, 8, 6, 3], 'epic')
WHITE, NAVY = '#ece8de', '#2a2a6a'
p = piece(s, 'round_circlet', 'helmet')
p.add('head', [shell('head', 0.5, -6.4, -5.4, 'gold', GOLD), C(-1.0, -7.4, -4.9, 2.0, 2.0, 0.6, 'gold', GOLD),
               C(-0.5, -7.0, -5.2, 1.0, 1.0, 0.4, 'glow', '#3a8af0')])
p = piece(s, 'round_coat', 'chestplate')
p.add('body', [torso(WHITE, 0.5), C(-0.4, 0, -2.9, 0.8, 12, 0.4, 'gold', GOLD),
               C(-4.6, 8.6, -2.85, 9.2, 1.2, 5.7, 'leather', '#2a2620', decal=[])] + buttons(GOLD, [-1.4, 1.4], [1.5, 3.5, 5.5, 7.5], z=-2.85, s=0.6))
p.add('body', collar_ring(WHITE, -2.6, 2.6, m=1.0, t=0.6))
p.add('body', [C(-5.0, 9.6, -3.0, 10.0, 6.0, 0.6, 'fold', WHITE), C(-5.0, 9.6, 2.4, 10.0, 7.0, 0.6, 'fold', WHITE)], anim='sway', amp=0.3,
      pivot=(0, 9.6, 0))
cape(p, NAVY, GOLD, length=22.0, wide=1.6, amp=0.55)
arm_pair(p, [sleeve(WHITE, 0.5, 10), shell('right_arm', 0.7, 9.0, 10.2, 'gold', GOLD)] + epaulette(GOLD, GOLD))
p = piece(s, 'round_breeches', 'leggings')
p.add('body', waist(WHITE))
leg_pair(p, trousers(WHITE, 0.4, 11) + [C(-2.5, 0.4, -2.5, 0.5, 9.5, 5.0, 'gold', GOLD)])
p = piece(s, 'round_boots', 'boots')
leg_pair(p, boot('#2a2620', 4.5, sole='#141210', cuff=GOLD))

# ============================================================================ Black Knights
s = new_set('black_knights', 'Black Knights Uniform', [('minecraft:speed', 0), ('minecraft:strength', 0)], [2, 6, 5, 2])
BKC, BKT = '#1e1e26', '#7a6aa8'
p = piece(s, 'black_knights_visor', 'helmet')
p.add('head', [shell('head', 0.55, -8.0, -4.6, 'metal', BKC), C(-4.3, -5.6, -4.9, 8.6, 1.8, 0.5, 'glow', '#8a7ad8'),
               C(-4.7, -7.0, -4.4, 0.6, 3.4, 4.6, 'metal', BKT), C(4.1, -7.0, -4.4, 0.6, 3.4, 4.6, 'metal', BKT)])
p = piece(s, 'black_knights_jacket', 'chestplate')
p.add('body', [torso(BKC, 0.5, decal=[(FN, d_vstripe(BKT, 0.46, 0.54))]),
               C(-4.6, 9.0, -2.8, 9.2, 1.4, 5.6, 'leather', '#101014')] + buttons('#c8c8d0', [-2.4], [2.0, 4.0, 6.0], z=-2.85, s=0.6))
p.add('body', collar_ring(BKC, -2.6, 2.8, m=1.0, t=0.6))
p.add('body', [C(-5.0, 10.0, -3.0, 4.6, 6.0, 0.6, 'fold', BKC), C(0.4, 10.0, -3.0, 4.6, 6.0, 0.6, 'fold', BKC),
               C(-5.0, 10.0, 2.4, 10.0, 6.5, 0.6, 'fold', BKC)], anim='sway', amp=0.3, pivot=(0, 10, 0))
arm_pair(p, [sleeve(BKC, 0.5, 10), shell('right_arm', 0.7, 8.8, 10.0, 'cloth', BKT), C(-3.7, -2.8, -2.7, 5.2, 1.2, 5.4, 'metal', BKT)])
p = piece(s, 'black_knights_trousers', 'leggings')
p.add('body', waist(BKC))
leg_pair(p, trousers(BKC, 0.4, 11))
p = piece(s, 'black_knights_boots', 'boots')
leg_pair(p, boot('#141418', 5.0, sole='#0c0c0e', cuff=BKT))

# ============================================================================ devicer pilot suit (Lancelot)
s = new_set('devicer_suit', 'Devicer Pilot Suit', [('minecraft:speed', 1), ('minecraft:jump_boost', 0)], [2, 5, 4, 2])
SUIT, BLUE = '#f2f2f4', '#2a4aa0'
p = piece(s, 'devicer_helmet', 'helmet')
p.add('head', [shell('head', 0.7, mat='steel', col=SUIT), C(-4.0, -6.4, -5.05, 8.0, 3.2, 0.5, 'glow', '#5ab0f0'),
               C(-4.75, -8.75, -2.0, 0.6, 6.0, 4.0, 'steel', BLUE), C(4.15, -8.75, -2.0, 0.6, 6.0, 4.0, 'steel', BLUE),
               C(-0.6, -9.2, -4.0, 1.2, 1.0, 8.0, 'gold', GOLD)])
p = piece(s, 'devicer_plugsuit', 'chestplate')
p.add('body', [torso(SUIT, 0.4, mat='steel'), C(-4.5, 0, -2.85, 9.0, 3.2, 0.5, 'steel', BLUE), C(-1.0, 3.2, -2.85, 2.0, 6.0, 0.5, 'steel', BLUE),
               C(-0.7, 1.0, -3.1, 1.4, 1.4, 0.4, 'glow', '#3a8af0'), C(-3.0, 0.5, 2.4, 6.0, 5.0, 1.0, 'steel', BLUE)])
arm_pair(p, [sleeve(SUIT, 0.4, 10, mat='steel'), shell('right_arm', 0.6, 3.0, 5.0, 'steel', BLUE), shell('right_arm', 0.6, 8.6, 10.0, 'steel', BLUE)])
p = piece(s, 'devicer_leggings', 'leggings')
p.add('body', waist(SUIT, mat='steel'))
leg_pair(p, trousers(SUIT, 0.35, 11, mat='steel') + [shell('right_leg', 0.55, 4.5, 6.0, 'steel', BLUE)])
p = piece(s, 'devicer_boots', 'boots')
leg_pair(p, boot(BLUE, 7.0, sole='#1a1a22', mat='steel'))

# ============================================================================ Britannian army
s = new_set('britannian_army', 'Britannian Army Gear', [('minecraft:resistance', 0)], [2, 6, 5, 2], 'uncommon')
GREY, PLUM = '#5a5a66', '#3a3048'
p = piece(s, 'britannian_helmet', 'helmet')
p.add('head', [shell('head', 0.8, -8.0, -3.4, 'plate', GREY), C(-4.6, -4.8, -5.1, 9.2, 1.6, 0.6, 'glow', '#c04040'),
               C(-4.8, -3.6, -4.8, 9.6, 1.0, 9.6, 'plate', PLUM)])
p = piece(s, 'britannian_vest', 'chestplate')
p.add('body', [torso('#3a3a44', 0.35), torso(GREY, 0.85, y0=-0.2, y1=9.5, mat='plate', decal=[(FN, d_grid('#4a4a54', 4))]),
               C(-1.6, 1.0, -3.2, 3.2, 2.6, 0.4, 'gold', '#9a9aa2')] + belt('#24242a', 9.2, buckle='#9a9aa2'))
arm_pair(p, [sleeve('#3a3a44', 0.4, 10), C(-3.8, -3.0, -2.9, 5.4, 3.0, 5.8, 'plate', GREY)])
p = piece(s, 'britannian_trousers', 'leggings')
p.add('body', waist('#3a3a44'))
leg_pair(p, trousers('#3a3a44', 0.4, 11) + [C(-2.6, 3.0, -2.7, 5.2, 3.0, 1.0, 'plate', GREY)])
p = piece(s, 'britannian_boots', 'boots')
leg_pair(p, boot('#1e1e22', 6.0, sole='#101012'))

# ============================================================================ the Emperor
s = new_set('emperor', 'Robes of the 98th Emperor', [('minecraft:resistance', 1), ('minecraft:regeneration', 0), ('minecraft:health_boost', 1)],
            [3, 8, 6, 3], 'epic')
ROBE, WINE = '#f0ece2', '#4a1a3a'
p = piece(s, 'emperor_crown', 'helmet')
p.add('head', [shell('head', 0.5, -8.2, -6.6, 'gold', GOLD)] +
      [C(-4.4 + i * 2.2, -10.2, -4.5, 1.0, 2.2, 0.6, 'gold', GOLD) for i in range(5)] +
      [C(-0.6, -9.6, -4.8, 1.2, 1.2, 0.4, 'glow', '#e0102a')])
p = piece(s, 'emperor_robe', 'chestplate')
p.add('body', [torso(ROBE, 0.6), C(-0.5, 0, -3.0, 1.0, 12, 0.4, 'gold', GOLD), C(-4.7, 8.8, -2.9, 9.4, 1.4, 5.8, 'gold', GOLD)])
p.add('body', collar_ring(ROBE, -4.0, 4.4, m=1.6, t=0.9, open_front=True))
p.add('body', [C(-5.0, 10.0, -3.0, 10.0, 10.0, 0.6, 'fold', ROBE), C(-5.0, 10.0, 2.4, 10.0, 10.0, 0.6, 'fold', ROBE)], anim='sway', amp=0.25,
      pivot=(0, 10, 0))
cape(p, WINE, GOLD, length=23.0, wide=2.0, amp=0.5)
arm_pair(p, [sleeve(ROBE, 0.6, 10), shell('right_arm', 0.85, 7.6, 10.2, 'gold', GOLD)] + epaulette(GOLD, GOLD))
p = piece(s, 'emperor_leggings', 'leggings')
p.add('body', waist(ROBE))
leg_pair(p, trousers(ROBE, 0.4, 11))
p = piece(s, 'emperor_boots', 'boots')
leg_pair(p, boot('#2a2620', 5.0, sole='#141210', cuff=GOLD))

# ============================================================================ C.C.
s = new_set('witch', "C.C.'s Straitjacket", [('minecraft:regeneration', 0), ('minecraft:resistance', 0)], [1, 5, 3, 1])
SJ, STRAP = '#f2f0ea', '#2a2a30'
p = piece(s, 'witch_straitjacket', 'chestplate')
p.add('body', [torso(SJ, 0.55)] + [C(-4.7, y, -2.75, 9.4, 0.9, 5.5, 'leather', STRAP) for y in (2.0, 6.0, 9.4)] +
      [C(-0.6, y - 0.2, -3.0, 1.2, 1.3, 0.4, 'metal', '#c8c8d0') for y in (2.0, 6.0, 9.4)])
p.add('body', collar_ring(SJ, -2.2, 2.4, m=0.9, t=0.6))
p.add('body', [C(-4.9, 10.0, -3.0, 9.8, 5.0, 0.6, 'fold', SJ), C(-4.9, 10.0, 2.4, 9.8, 5.0, 0.6, 'fold', SJ)], anim='sway', amp=0.2,
      pivot=(0, 10, 0))
arm_pair(p, [sleeve(SJ, 0.55, 12.4), shell('right_arm', 0.75, 4.0, 5.0, 'leather', STRAP), shell('right_arm', 0.75, 10.4, 11.4, 'leather', STRAP),
             C(-3.6, 12.0, -0.5, 5.2, 4.0, 1.0, 'leather', STRAP)], anim='sway', amp=0.0)
p = piece(s, 'witch_boots', 'boots')
leg_pair(p, boot('#f2f0ea', 7.0, sole='#2a2a30', cuff=STRAP))
