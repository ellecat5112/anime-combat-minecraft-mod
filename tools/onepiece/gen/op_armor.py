"""Hand-modelled One Piece outfits as wearable 3D armour sets.

Built with the shared armour kit in tools/armor3d (core.Piece / C / shell, parts.py helpers), the same
way as tools/codegeass/gen/cg_armor.py: layered cubes on the player's head, body, arms and legs
(anchor-local, y down, -z is the front), with swaying coats and capes. content.py emits each piece with
core.emit and writes an empty equipment asset so 26.4 draws only the 3D look.
"""
import os
import sys

ARMOR3D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'armor3d')
sys.path.append(ARMOR3D)
from core import C, Piece, shell  # noqa: E402
from parts import (FN, arm_pair, leg_pair, torso, sleeve, collar_ring, buttons, belt, boot, trousers, waist,  # noqa: E402
                   skirt_panel, d_hstripe, d_vstripe, d_disc, d_grid, pauldron, ninja_sandal)

NS = 'onepiece'
SETS = []


def new_set(sid, name, bonus, defense, rarity='rare'):
    s = dict(id=sid, name=name, bonus=bonus, defense=defense, rarity=rarity, pieces={})
    SETS.append(s)
    return s


def piece(s, pid, slot):
    p = Piece(NS, pid, slot)
    s['pieces'][slot] = p
    return p


def coat(p, col, lining, length=20.0, top=-0.6, wide=1.2, amp=0.45, decal=None):
    """A coat worn over the shoulders like a cape (Marine justice coats, Whitebeard's captain coat)."""
    p.add('body', [C(-4 - wide + 0.2, top, 2.6, 8 + 2 * wide - 0.4, length - 0.2, 0.2, 'cloth', lining),
                   C(-4 - wide, top, 2.8, 8 + 2 * wide, length, 0.6, 'fold', col, decal=decal or [])],
          anim='sway', amp=amp, pivot=(0, top, 2.6))
    p.add('body', [C(-4 - wide - 0.4, -1.2, -2.6, 1.4, 2.6, 5.6, 'fold', col), C(4 + wide - 1.0, -1.2, -2.6, 1.4, 2.6, 5.6, 'fold', col)])
    p.add('body', [C(-4 - wide - 0.3, 1.4, -2.9, 1.0, length - 3, 0.6, 'fold', col), C(4 + wide - 0.7, 1.4, -2.9, 1.0, length - 3, 0.6, 'fold', col)],
          anim='sway', amp=amp * 0.5, pivot=(0, 1.4, -2.6))


def sandal(col='#5a3a22'):
    return [C(-2.6, 11.4, -3.4, 5.2, 0.8, 6.0, 'leather', col), C(-2.5, 10.4, -2.9, 5.0, 1.0, 1.2, 'leather', col),
            C(-0.4, 10.4, -3.1, 0.8, 1.2, 3.0, 'leather', col)]


def straw_hat(band='#c8202c', brim=7.0, top_h=3.2):
    hb = brim
    return [C(-hb, -8.4, -hb, hb * 2, 0.6, hb * 2, 'straw', '#e8c870'),
            C(-4.4, -8.4 - top_h, -4.4, 8.8, top_h, 8.8, 'straw', '#e8c870'),
            C(-4.5, -9.6, -4.5, 9.0, 1.2, 9.0, 'cloth', band)]


# ============================================================================ Straw Hat (Luffy)
s = new_set('straw_hat', "Luffy's Straw Hat Outfit", [('minecraft:speed', 0), ('minecraft:jump_boost', 1), ('minecraft:regeneration', 0)],
            [2, 5, 4, 1], 'epic')
RED, BLUE, SASH = '#c8202c', '#2a5ac8', '#e8c040'
p = piece(s, 'luffy_straw_hat', 'helmet')
p.add('head', straw_hat())
p.add('body', [C(-0.3, -1.0, 2.0, 0.6, 10.0, 0.4, 'rope', '#c8a040')])      # the cord hanging down the back
p = piece(s, 'straw_hat_vest', 'chestplate')
p.add('body', [C(-4.55, 0, -2.55, 3.0, 10.0, 0.5, 'cloth', RED), C(1.55, 0, -2.55, 3.0, 10.0, 0.5, 'cloth', RED),
               C(-4.55, 0, 2.05, 9.1, 10.0, 0.5, 'cloth', RED), C(-4.55, 0, -2.55, 0.5, 10.0, 5.1, 'cloth', RED),
               C(4.05, 0, -2.55, 0.5, 10.0, 5.1, 'cloth', RED)] +
      buttons('#f0f0f0', [-1.9, 1.9], [2.0, 4.5, 7.0], z=-2.7, s=0.6, mat='cloth') +
      [C(-4.6, 9.4, -2.7, 9.2, 1.6, 5.4, 'cloth', SASH)])
p.add('body', [C(2.4, 10.4, -2.8, 1.6, 4.4, 0.5, 'fold', SASH)], anim='sway', amp=0.4, pivot=(2.4, 10.4, -2.8))
arm_pair(p, [shell('right_arm', 0.5, -2.0, 1.2, 'cloth', RED)])
p = piece(s, 'straw_hat_shorts', 'leggings')
p.add('body', waist(BLUE))
leg_pair(p, [shell('right_leg', 0.35, -0.2, 6.6, 'cloth', BLUE), shell('right_leg', 0.5, 6.0, 6.8, 'cloth', '#e8e4d8')])
p = piece(s, 'straw_hat_sandals', 'boots')
leg_pair(p, sandal())

# ============================================================================ Zoro
s = new_set('pirate_hunter', "Zoro's Swordsman Garb", [('minecraft:strength', 1), ('minecraft:resistance', 0)], [2, 6, 5, 2], 'epic')
GREEN, HARA, BLACK = '#2e6a3a', '#3a8a4a', '#1c1c22'
p = piece(s, 'zoro_bandana', 'helmet')
p.add('head', [shell('head', 0.4, -8.4, -4.6, 'cloth', BLACK), C(-1.0, -6.4, 4.2, 2.0, 1.6, 0.8, 'cloth', BLACK)])
p.add('head', [C(-0.8, -6.0, 4.6, 0.7, 4.0, 0.3, 'fold', BLACK), C(0.2, -6.0, 4.6, 0.7, 3.4, 0.3, 'fold', BLACK)], anim='sway', amp=0.5,
      pivot=(0, -6, 4.6))
p.add('head', [C(-4.65, -1.6, -1.0, 0.3, 1.6, 0.3, 'gold', '#e8c040')] +
      [C(-4.65, -1.6 + i * 0.4, -1.0, 0.3, 0.3, 0.3, 'gold', '#e8c040') for i in range(2)])   # the three earrings
p = piece(s, 'zoro_kimono', 'chestplate')
p.add('body', [torso(GREEN, 0.5), C(-0.6, 0, -2.9, 1.2, 6.0, 0.4, 'cloth', '#f2d2b6'), C(-4.6, 8.6, -2.8, 9.2, 2.6, 5.6, 'cloth', HARA)] +
      [C(-4.7, y, -2.85, 9.4, 0.4, 5.7, 'rope', '#c8a040') for y in (9.0, 10.4)])
p.add('body', collar_ring(GREEN, -2.0, 2.0, m=0.9, t=0.6, open_front=True))
p.add('body', [C(-5.4, 8.0, -1.0, 0.8, 0.8, 7.0, 'leather', '#5a3a22')])   # sword sash on the left hip
arm_pair(p, [sleeve(GREEN, 0.6, 6.0), shell('right_arm', 0.3, 6.0, 10.0, 'cloth', BLACK)])
p = piece(s, 'zoro_hakama', 'leggings')
p.add('body', waist(BLACK))
leg_pair(p, trousers(BLACK, 0.45, 11) + skirt_panel(BLACK, 0.0, 10.4, m=0.75, t=0.4))
p = piece(s, 'zoro_boots', 'boots')
leg_pair(p, boot(BLACK, 6.5, sole='#101014'))

# ============================================================================ Sanji
s = new_set('black_leg', "Sanji's Black Suit", [('minecraft:speed', 1), ('minecraft:jump_boost', 0)], [2, 6, 5, 3], 'epic')
SUIT, SHIRT, TIE = '#1c1c22', '#3a6ac8', '#1c1c22'
p = piece(s, 'sanji_cigarette_hair', 'helmet')
p.add('head', [C(-4.6, -8.6, -4.6, 9.2, 2.6, 9.2, 'fold', '#e8d27a'), C(-4.6, -6.0, -4.8, 4.6, 4.0, 0.6, 'fold', '#e8d27a'),
               C(1.6, -2.0, -4.9, 1.6, 0.4, 0.4, 'cloth', '#f0f0f0'), C(3.0, -2.0, -4.9, 0.4, 0.4, 0.4, 'glow', '#ff6a10')])
p = piece(s, 'sanji_suit', 'chestplate')
p.add('body', [torso(SHIRT, 0.4), torso(SUIT, 0.65, y0=0, y1=11.5, decal=[(FN, d_vstripe(SHIRT, 0.36, 0.64))]),
               C(-0.6, 0.2, -2.95, 1.2, 6.0, 0.4, 'cloth', TIE)] + buttons('#c8c8d0', [-1.2], [7.0, 9.0], z=-2.8, s=0.5))
p.add('body', collar_ring(SUIT, -2.0, 2.6, m=1.0, t=0.5, open_front=True))
p.add('body', [C(-5.0, 10.4, 2.4, 10.0, 4.5, 0.6, 'fold', SUIT)], anim='sway', amp=0.3, pivot=(0, 10.4, 2.4))
arm_pair(p, [sleeve(SUIT, 0.5, 10), shell('right_arm', 0.55, 9.2, 10.0, 'cloth', SHIRT)])
p = piece(s, 'sanji_trousers', 'leggings')
p.add('body', waist(SUIT))
leg_pair(p, trousers(SUIT, 0.4, 11))
p = piece(s, 'sanji_shoes', 'boots')
leg_pair(p, boot('#101014', 9.4, sole='#060608', mat='metal'))

# ============================================================================ Marine soldier
s = new_set('marine_uniform', 'Marine Uniform', [('minecraft:resistance', 0), ('minecraft:water_breathing', 0)], [2, 5, 4, 2], 'uncommon')
MW, MB = '#f2f2f0', '#2a4a8a'
p = piece(s, 'marine_cap', 'helmet')
p.add('head', [shell('head', 0.5, -8.4, -6.2, 'cloth', MW), C(-4.5, -6.6, -4.5, 9.0, 0.6, 9.0, 'cloth', MB),
               C(-3.0, -8.2, -4.9, 6.0, 1.4, 0.4, 'flat', MB, decal=[(FN, d_hstripe('#f2f2f0', 0.4, 0.6))]),
               C(-0.8, -8.8, -4.6, 1.6, 0.6, 9.2, 'cloth', MB)])
p.add('head', [C(-2.0, -6.4, 4.6, 1.6, 4.4, 0.3, 'fold', MW), C(0.4, -6.4, 4.6, 1.6, 4.0, 0.3, 'fold', MW)], anim='sway', amp=0.3,
      pivot=(0, -6.4, 4.6))
p = piece(s, 'marine_shirt', 'chestplate')
p.add('body', [torso(MW, 0.5), C(-4.6, 0, -2.8, 9.2, 0.5, 5.6, 'cloth', MB)] + belt('#2a2620', 9.0, buckle='#c8c8d0'))
p.add('body', [C(-4.9, -0.4, 2.0, 9.8, 4.4, 0.6, 'cloth', MB, decal=[(FN, d_hstripe('#f2f2f0', 0.8, 0.88))]),
               C(-1.4, 0.0, -2.9, 2.8, 2.4, 0.4, 'cloth', MB)])
arm_pair(p, [sleeve(MW, 0.5, 4.0), shell('right_arm', 0.6, 3.4, 4.2, 'cloth', MB)])
p = piece(s, 'marine_trousers', 'leggings')
p.add('body', waist(MB))
leg_pair(p, trousers(MB, 0.4, 11))
p = piece(s, 'marine_boots', 'boots')
leg_pair(p, boot('#1e1e22', 7.0, sole='#101012'))

# ============================================================================ Admiral (Justice coat)
s = new_set('admiral', 'Admiral\'s Justice Coat', [('minecraft:resistance', 1), ('minecraft:strength', 1), ('minecraft:health_boost', 1)],
            [3, 8, 6, 3], 'epic')
SUITC, COAT = '#d8c890', '#f4f4f2'
p = piece(s, 'admiral_cap', 'helmet')
p.add('head', [shell('head', 0.5, -8.4, -6.6, 'cloth', COAT), C(-4.6, -7.0, -5.8, 9.2, 0.5, 2.2, 'leather', '#1c1c22'),
               C(-1.2, -8.4, -4.9, 2.4, 1.6, 0.4, 'gold', '#d8b040')])
p = piece(s, 'admiral_coat', 'chestplate')
p.add('body', [torso('#f0eee8', 0.4), torso(SUITC, 0.6, y0=0, y1=11.5, decal=[(FN, d_vstripe('#f0eee8', 0.38, 0.62))]),
               C(-0.5, 0.4, -2.9, 1.0, 5.0, 0.4, 'cloth', '#2a4a8a')])
coat(p, COAT, '#d8d8d4', length=21.0, wide=1.6,
     decal=[(('south',), d_hstripe('#1c1c22', 0.12, 0.2)), (('south',), d_vstripe('#1c1c22', 0.48, 0.52))])
p.add('body', [C(-6.0, -3.0, -3.0, 2.4, 1.0, 6.0, 'gold', '#d8b040'), C(3.6, -3.0, -3.0, 2.4, 1.0, 6.0, 'gold', '#d8b040')])
arm_pair(p, [sleeve(SUITC, 0.5, 10)])
p = piece(s, 'admiral_trousers', 'leggings')
p.add('body', waist(SUITC))
leg_pair(p, trousers(SUITC, 0.4, 11))
p = piece(s, 'admiral_shoes', 'boots')
leg_pair(p, boot('#2a2620', 9.6, sole='#141210'))

# ============================================================================ Whitebeard
s = new_set('whitebeard', "Whitebeard's Captain Coat", [('minecraft:strength', 2), ('minecraft:resistance', 1), ('minecraft:health_boost', 2)],
            [3, 9, 7, 3], 'epic')
p = piece(s, 'whitebeard_bandana', 'helmet')
p.add('head', [shell('head', 0.4, -8.4, -5.2, 'cloth', '#1c1c22'),
               C(-5.2, -4.6, -4.8, 3.0, 0.8, 0.6, 'fold', '#f4f4f2'), C(2.2, -4.6, -4.8, 3.0, 0.8, 0.6, 'fold', '#f4f4f2'),
               C(-5.6, -4.8, -4.0, 0.6, 1.0, 1.0, 'fold', '#f4f4f2'), C(5.0, -4.8, -4.0, 0.6, 1.0, 1.0, 'fold', '#f4f4f2')])
p.add('head', [C(-0.9, -6.0, 4.4, 0.8, 6.0, 0.3, 'fold', '#1c1c22'), C(0.3, -6.0, 4.4, 0.8, 5.0, 0.3, 'fold', '#1c1c22')], anim='sway', amp=0.6,
      pivot=(0, -6, 4.4))
p = piece(s, 'whitebeard_coat', 'chestplate')
p.add('body', [C(-4.6, 9.0, -2.8, 9.2, 2.6, 5.6, 'cloth', '#2a2a6a')] + [C(-4.7, y, -2.85, 9.4, 0.4, 5.7, 'rope', '#8a6a3a') for y in (9.4, 10.8)])
coat(p, '#f4f4f2', '#d8d4cc', length=23.0, wide=2.0, amp=0.55,
     decal=[(('south',), d_disc('#7a1a8a', 0.5, 0.3, 0.16, ring='#1c1c22'))])
p.add('body', collar_ring('#f4f4f2', -3.0, 3.0, m=1.6, t=0.7, open_front=True))
p = piece(s, 'whitebeard_trousers', 'leggings')
p.add('body', waist('#2a2a6a'))
leg_pair(p, trousers('#8a8a96', 0.45, 11))
p = piece(s, 'whitebeard_boots', 'boots')
leg_pair(p, boot('#3a2a1a', 6.0, sole='#141210', cuff='#5a3a22'))

# ============================================================================ Wano samurai
s = new_set('wano_samurai', 'Wano Samurai Armour', [('minecraft:strength', 0), ('minecraft:resistance', 1)], [3, 7, 6, 2], 'epic')
LAC, PL = '#8e1a1a', '#1c1c22'
p = piece(s, 'samurai_kabuto', 'helmet')
p.add('head', [shell('head', 0.7, -8.6, -5.2, 'plate', PL), C(-5.4, -5.4, -1.0, 10.8, 1.0, 6.0, 'plate', PL),
               C(-5.8, -4.6, 0.0, 11.6, 1.0, 5.6, 'plate', LAC), C(-5.8, -3.6, 0.6, 11.6, 1.0, 5.0, 'plate', PL),
               C(-3.4, -11.6, -5.0, 1.0, 3.6, 0.4, 'gold', '#d8b040'), C(2.4, -11.6, -5.0, 1.0, 3.6, 0.4, 'gold', '#d8b040'),
               C(-1.0, -9.0, -5.1, 2.0, 1.4, 0.5, 'gold', '#d8b040')])
p = piece(s, 'samurai_do', 'chestplate')
p.add('body', [torso('#2e2a3a', 0.35), torso(PL, 0.9, y0=0.5, y1=9.0, mat='plate', decal=[(FN, d_grid(LAC, 3))])] + belt(LAC, 9.0, h=1.4))
p.add('body', [C(-5.4, 10.2, -3.4, 10.8, 1.4, 0.8, 'plate', PL), C(-5.4, 11.4, -3.6, 10.8, 1.4, 0.8, 'plate', LAC)], anim='sway', amp=0.2,
      pivot=(0, 10.2, -3.4))
arm_pair(p, [sleeve('#2e2a3a', 0.45, 10)] + pauldron(PL, n=3, lace=None))
p = piece(s, 'samurai_haidate', 'leggings')
p.add('body', waist('#2e2a3a'))
leg_pair(p, trousers('#2e2a3a', 0.5, 11) + skirt_panel(PL, 0.0, 5.0, mat='plate', m=0.9, t=0.5, back=False))
p = piece(s, 'samurai_suneate', 'boots')
leg_pair(p, ninja_sandal('#5a3a22', strap=PL, top=6.0) + [C(-2.7, 5.4, -2.8, 5.4, 4.0, 0.8, 'plate', PL)])

# ============================================================================ Germa raid suit (Stealth Black)
s = new_set('raid_suit', 'Germa Raid Suit', [('minecraft:invisibility', 0), ('minecraft:speed', 1), ('minecraft:jump_boost', 1)],
            [3, 7, 6, 3], 'epic')
RS, RT = '#1c1c22', '#e8c040'
p = piece(s, 'raid_suit_goggles', 'helmet')
p.add('head', [C(-4.6, -6.4, -4.8, 9.2, 1.8, 9.4, 'metal', RS), C(-3.8, -6.2, -5.1, 3.0, 1.4, 0.4, 'glow', '#3a8af0'),
               C(0.8, -6.2, -5.1, 3.0, 1.4, 0.4, 'glow', '#3a8af0')])
p = piece(s, 'raid_suit_body', 'chestplate')
p.add('body', [torso(RS, 0.4, mat='steel'), C(-2.4, 1.0, -2.85, 4.8, 3.6, 0.5, 'gold', RT, decal=[(FN, d_disc('#1c1c22', 0.5, 0.5, 0.25))])])
p.add('body', [C(-5.4, -0.4, 2.4, 10.8, 18.0, 0.5, 'fold', RS)], anim='sway', amp=0.55, pivot=(0, -0.4, 2.4))
arm_pair(p, [sleeve(RS, 0.4, 10, mat='steel'), shell('right_arm', 0.6, 8.0, 10.0, 'steel', RT)])
p = piece(s, 'raid_suit_legs', 'leggings')
p.add('body', waist(RS, mat='steel'))
leg_pair(p, trousers(RS, 0.35, 11, mat='steel'))
p = piece(s, 'raid_suit_boots', 'boots')
leg_pair(p, boot(RS, 6.0, sole='#0a0a0c', mat='steel', cuff=RT))

# ============================================================================ CP0
s = new_set('cp0', 'CP0 Agent Suit', [('minecraft:speed', 1), ('minecraft:strength', 0)], [2, 6, 5, 2], 'epic')
CW = '#f2f2f0'
p = piece(s, 'cp0_mask', 'helmet')
p.add('head', [shell('head', 0.5, -8.4, -6.6, 'cloth', '#1c1c22'), C(-4.8, -6.8, -4.8, 9.6, 0.5, 9.6, 'cloth', '#1c1c22'),
               C(-3.6, -6.0, -4.95, 7.2, 4.0, 0.5, 'flat', CW), C(-2.6, -5.0, -5.15, 1.6, 0.8, 0.3, 'flat', '#1c1c22'),
               C(1.0, -5.0, -5.15, 1.6, 0.8, 0.3, 'flat', '#1c1c22')])
p = piece(s, 'cp0_suit', 'chestplate')
p.add('body', [torso('#1c1c22', 0.4), torso(CW, 0.65, y0=0, y1=11.5, decal=[(FN, d_vstripe('#1c1c22', 0.4, 0.6))]),
               C(-0.5, 0.2, -2.95, 1.0, 5.0, 0.4, 'cloth', '#1c1c22')])
p.add('body', [C(-5.0, 10.4, 2.4, 10.0, 5.0, 0.6, 'fold', CW)], anim='sway', amp=0.3, pivot=(0, 10.4, 2.4))
arm_pair(p, [sleeve(CW, 0.5, 10), shell('right_arm', 0.55, 9.0, 10.2, 'cloth', '#f8f8f8')])
p = piece(s, 'cp0_trousers', 'leggings')
p.add('body', waist(CW))
leg_pair(p, trousers(CW, 0.4, 11))
p = piece(s, 'cp0_shoes', 'boots')
leg_pair(p, boot('#1c1c22', 9.6, sole='#0c0c0e'))

# ============================================================================ Celestial Dragon
s = new_set('celestial_dragon', 'Celestial Dragon Bubble Suit', [('minecraft:water_breathing', 0), ('minecraft:resistance', 0)], [2, 5, 4, 1])
p = piece(s, 'celestial_bubble', 'helmet')
p.add('head', [C(-6.0, -12.0, -6.0, 12.0, 12.0, 12.0, 'glow', '#d8f0ff'), C(-4.6, -1.0, -4.6, 9.2, 1.2, 9.2, 'metal', '#c8c8d0')])
p = piece(s, 'celestial_robe', 'chestplate')
p.add('body', [torso('#f4f4f2', 0.6), C(-0.5, 0, -3.0, 1.0, 12.0, 0.4, 'gold', '#d8b040'),
               C(-2.0, 1.2, -3.0, 4.0, 3.0, 0.4, 'gold', '#d8b040', decal=[(FN, d_disc('#c83a8a', 0.5, 0.5, 0.3))])])
p.add('body', [C(-5.0, 10.0, -3.0, 10.0, 10.0, 0.6, 'fold', '#f4f4f2'), C(-5.0, 10.0, 2.4, 10.0, 10.0, 0.6, 'fold', '#f4f4f2')], anim='sway',
      amp=0.25, pivot=(0, 10, 0))
arm_pair(p, [sleeve('#f4f4f2', 0.6, 10)])
p = piece(s, 'celestial_shoes', 'boots')
leg_pair(p, boot('#f4f4f2', 10.0, sole='#c8c8c0', toe=False))

# ============================================================================ Mihawk
s = new_set('hawk_eyes', "Mihawk's Swordsman Regalia", [('minecraft:strength', 1), ('minecraft:night_vision', 0)], [3, 7, 5, 2], 'epic')
MC, MR = '#1c1c22', '#8e1a1a'
p = piece(s, 'mihawk_hat', 'helmet')
p.add('head', [C(-6.4, -8.6, -6.4, 12.8, 0.6, 12.8, 'cloth', MC), C(-4.4, -12.0, -4.4, 8.8, 3.4, 8.8, 'cloth', MC),
               C(-4.5, -9.4, -4.5, 9.0, 0.8, 9.0, 'cloth', MR)])
p.add('head', [C(4.2, -14.6, -0.6, 0.6, 5.0, 4.0, 'fold', '#f4f4f2'), C(4.4, -16.0, 0.6, 0.4, 2.2, 3.0, 'fold', '#e8e4d8')],
      anim='sway', amp=0.5, pivot=(4.4, -11.4, 1.0))       # the plume
p = piece(s, 'mihawk_coat', 'chestplate')
p.add('body', [torso(MC, 0.45), C(-0.6, 0, -2.9, 1.2, 9.0, 0.4, 'cloth', '#f2d2b6'), C(-3.2, 0, -2.9, 2.0, 0.8, 0.4, 'cloth', '#e8e4d8')])
p.add('body', collar_ring(MC, -3.4, 3.2, m=1.3, t=0.6, open_front=True))
p.add('body', [C(-5.2, 10.2, -3.0, 4.8, 9.0, 0.6, 'fold', MC), C(0.4, 10.2, -3.0, 4.8, 9.0, 0.6, 'fold', MC),
               C(-5.2, 10.2, 2.4, 10.4, 10.0, 0.6, 'fold', MC)], anim='sway', amp=0.35, pivot=(0, 10.2, 0))
p.add('body', [C(-5.0, 2.0, -3.0, 0.6, 8.0, 6.0, 'cloth', '#d8c890')])   # the gold embroidery
arm_pair(p, [sleeve(MC, 0.5, 10), shell('right_arm', 0.8, 8.0, 10.2, 'cloth', MC)])
p = piece(s, 'mihawk_trousers', 'leggings')
p.add('body', waist(MC) + belt('#2a2620', 9.2, buckle='#d8b040'))
leg_pair(p, trousers('#2a2a30', 0.4, 11))
p = piece(s, 'mihawk_boots', 'boots')
leg_pair(p, boot(MC, 4.0, sole='#0c0c0e', cuff=MC, cuff_h=1.6))

# ============================================================================ Law
s = new_set('surgeon_of_death', "Law's Heart Pirates Gear", [('minecraft:speed', 0), ('minecraft:regeneration', 0)], [2, 6, 4, 2], 'epic')
LY = '#f0c830'
p = piece(s, 'law_hat', 'helmet')
p.add('head', [C(-4.8, -11.4, -4.8, 9.6, 3.6, 9.6, 'fur', '#f2f0ea', decal=[(FN, d_hstripe('#5a3a22', 0.1, 0.2))]),
               C(-4.9, -8.4, -4.9, 9.8, 1.0, 9.8, 'fur', '#5a3a22')] +
      [C(-3.6 + i * 2.4, -10.6, -4.95, 1.2, 1.2, 0.3, 'flat', '#5a3a22') for i in range(4)])
p = piece(s, 'law_hoodie', 'chestplate')
p.add('body', [torso(LY, 0.55, decal=[(FN, d_disc('#1c1c22', 0.5, 0.45, 0.22))]), C(-3.6, 9.0, -2.9, 7.2, 3.0, 0.4, 'cloth', LY)])
p.add('body', [C(-4.0, -1.6, 2.0, 8.0, 3.4, 1.4, 'cloth', LY)])
arm_pair(p, [sleeve(LY, 0.55, 10), shell('right_arm', 0.6, 2.0, 2.6, 'cloth', '#1c1c22')])
p = piece(s, 'law_jeans', 'leggings')
p.add('body', waist('#c8b890'))
leg_pair(p, [shell('right_leg', 0.4, -0.2, 11, 'cloth', '#c8b890', decal=[(FN, d_grid('#1c1c22', 5))])])
p = piece(s, 'law_shoes', 'boots')
leg_pair(p, boot('#1c1c22', 9.2, sole='#f0f0f0'))

# ============================================================================ Doflamingo
s = new_set('heavenly_yaksha', "Doflamingo's Feather Coat", [('minecraft:slow_falling', 0), ('minecraft:strength', 1)], [2, 6, 5, 2], 'epic')
PINK = '#e86ab8'
p = piece(s, 'doflamingo_sunglasses', 'helmet')
p.add('head', [C(-4.6, -5.6, -4.9, 9.2, 1.8, 0.4, 'metal', '#c83a3a'), C(-4.6, -5.6, -4.6, 0.3, 0.8, 4.0, 'metal', '#d8b040'),
               C(4.3, -5.6, -4.6, 0.3, 0.8, 4.0, 'metal', '#d8b040')])
p = piece(s, 'doflamingo_coat', 'chestplate')
p.add('body', [torso('#f0f0f0', 0.4, decal=[(FN, d_vstripe('#f2d2b6', 0.35, 0.65))])])
p.add('body', [C(-6.0, -2.4, -3.6, 12.0, 3.4, 7.4, 'fur', PINK)] + [C(-6.2 + i * 1.6, -1.0, -3.8, 1.6, 2.4, 7.8, 'fur', '#f4a0d8') for i in range(8)])
p.add('body', [C(-6.0, 0.0, 2.6, 12.0, 17.0, 1.4, 'fur', PINK), C(-6.4, 0.0, -3.6, 1.6, 15.0, 6.0, 'fur', PINK),
               C(4.8, 0.0, -3.6, 1.6, 15.0, 6.0, 'fur', PINK)], anim='sway', amp=0.45, pivot=(0, 0, 2.6))
arm_pair(p, [sleeve('#f0f0f0', 0.4, 4.0)])
p = piece(s, 'doflamingo_trousers', 'leggings')
p.add('body', waist('#e8a040'))
leg_pair(p, [shell('right_leg', 0.4, -0.2, 11, 'cloth', '#e8a040', decal=[(FN, d_vstripe('#c86a20', 0.6, 0.7))])])
p = piece(s, 'doflamingo_shoes', 'boots')
leg_pair(p, boot('#f0f0f0', 9.6, sole='#c8c8c0'))

# ============================================================================ Revolutionary Army
s = new_set('revolutionary', 'Revolutionary Army Cloak', [('minecraft:speed', 0), ('minecraft:resistance', 0), ('minecraft:night_vision', 0)],
            [2, 6, 5, 2], 'rare')
RC, RG = '#2e4a2e', '#1c1c22'
p = piece(s, 'revolutionary_hood', 'helmet')
p.add('head', [shell('head', 0.8, -8.8, -1.0, 'fold', RC, zoff=0.6), C(-4.9, -8.8, -4.9, 9.8, 0.8, 1.2, 'fold', RC)])
p = piece(s, 'revolutionary_cloak', 'chestplate')
p.add('body', [torso(RG, 0.45), C(-4.6, 8.8, -2.8, 9.2, 1.4, 5.6, 'leather', '#5a3a22')])
coat(p, RC, '#8e1a1a', length=22.0, wide=1.6, amp=0.55)
p.add('body', collar_ring(RC, -3.0, 3.4, m=1.4, t=0.6, open_front=True))
arm_pair(p, [sleeve(RG, 0.5, 10)])
p = piece(s, 'revolutionary_trousers', 'leggings')
p.add('body', waist(RG))
leg_pair(p, trousers(RG, 0.4, 11))
p = piece(s, 'revolutionary_boots', 'boots')
leg_pair(p, boot('#3a2a1a', 5.0, sole='#141210'))

# ============================================================================ Kuja (Boa Hancock)
s = new_set('pirate_empress', "Hancock's Kuja Dress", [('minecraft:regeneration', 0), ('minecraft:speed', 0), ('minecraft:strength', 0)],
            [2, 6, 4, 2], 'epic')
KR, KG = '#c8202c', '#e8c040'
p = piece(s, 'hancock_earrings', 'helmet')
p.add('head', [C(-4.7, -2.0, -0.6, 0.4, 2.6, 1.2, 'gold', KG), C(4.3, -2.0, -0.6, 0.4, 2.6, 1.2, 'gold', KG),
               C(-4.7, 0.4, -0.4, 0.4, 0.8, 0.8, 'gold', KG), C(4.3, 0.4, -0.4, 0.4, 0.8, 0.8, 'gold', KG)])
p = piece(s, 'hancock_dress', 'chestplate')
p.add('body', [torso(KR, 0.5, y0=2.0, decal=[(FN, d_vstripe(KG, 0.47, 0.53))]), C(-4.6, 2.0, -2.8, 9.2, 0.6, 5.6, 'gold', KG)])
p.add('body', [C(-5.6, -0.6, 2.6, 11.2, 20.0, 0.6, 'fold', '#f4f4f2', decal=[(('south',), d_disc('#5a2a7a', 0.5, 0.25, 0.14))])],
      anim='sway', amp=0.5, pivot=(0, -0.6, 2.6))
p = piece(s, 'hancock_skirt', 'leggings')
p.add('body', waist(KR))
leg_pair(p, trousers(KR, 0.4, 11) + skirt_panel(KR, 0.0, 11.0, m=0.8, t=0.4, front=False))
p = piece(s, 'hancock_heels', 'boots')
leg_pair(p, boot(KR, 6.0, sole=KG))
