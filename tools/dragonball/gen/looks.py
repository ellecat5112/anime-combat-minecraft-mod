"""How every Dragon Ball transformation looks: on players (cosmetic look layers over their own skin), on mobs (their
form's painted skin) and in its VFX (a looping aura and an entry burst).

A look preset names the hair (colour and style: Super Saiyan spikes, Second Grade bulk, Super Saiyan 2 lightning,
Super Saiyan 3's mane down the back, Super Saiyan 4's wild black hair with red fur, Super Saiyan God's slim red hair,
Blue, Rose, Ultra Instinct's silver, Ultra Ego's purple, the Legendary Super Saiyan's green-gold), the eyes, a body
recolour (Golden Frieza, Great Ape fur, Majin pink, Perfect Cell's green and black, Black Frieza), head pieces
(Great Ape muzzle and ears, Cell's crest, Frieza's horns, Buu's antenna, a third eye), and the aura (flame,
calm divine flame, silver wisps, dark smoke, crackling lightning).

    emit(key, w, img)   -> writes the look (rig + textures) under assets/dragonball/looks/mode, returns its path
    aura_vfx(key, ...)  -> looping aura effect;  enter_vfx(key, ...) -> transformation burst
    mob_skin(spec, key) -> a character's skin spec in this form
"""
import math
import random

import numpy as np
from PIL import Image

import kit  # noqa: F401
from kit import NS
import core as A3
from core import C, Piece


def P(hair=None, style=None, eyes=None, aura=('#F8E060', '#FFFFFF'), kind='flame', body=None, fur=None, extras=(), sparks=False,
      tint=None, brows=None):
    return dict(hair=hair, style=style, eyes=eyes, aura=aura, kind=kind, body=body, fur=fur, extras=tuple(extras), sparks=sparks,
                tint=tint, brows=brows)


GOLD, GOLD2 = '#F8D838', '#FFF4B0'
LOOKS = {
    # ------------------------------------------------------------------ Super Saiyan
    'ssj': P(GOLD, 'ssj', '#2EC8B8', (GOLD, GOLD2)),
    'ssj_g2': P(GOLD, 'ssj_bulk', '#2EC8B8', (GOLD, GOLD2), tint='#F8D838'),
    'ssj_g3': P(GOLD, 'ssj_bulk', '#2EC8B8', (GOLD, '#FFFFFF'), fur='#F2D2B6', tint='#F8D838'),
    'ssj_fp': P('#F0D040', 'ssj', '#2EC8B8', ('#F0D040', '#FFFFFF'), kind='calm'),
    'ssj2': P(GOLD, 'ssj2', '#2EC8B8', (GOLD, '#FFFFFF'), sparks=True),
    'ssj3': P(GOLD, 'ssj3', '#2EC8B8', (GOLD, '#FFFFFF'), sparks=True, brows='none'),
    'ssj_berserk': P('#F8C820', 'ssj', '#FFFFFF', ('#F8C820', '#FFFFFF'), sparks=True),
    'ssj_spirit': P('#F8E8A0', 'ssj', '#2EC8B8', ('#A0D8FF', '#FFFFFF'), kind='calm'),
    'pseudo': P('#E8E0D8', 'ssj', '#2A2A30', ('#F8E8C0', '#FFFFFF')),
    'ssg': P('#E83040', 'ssg', '#E83040', ('#F86030', '#F8C040'), kind='divine'),
    'ssb': P('#30B8F8', 'ssj', '#30B8F8', ('#30B8F8', '#C0F0FF'), kind='divine'),
    'ssb_kk': P('#30B8F8', 'ssj', '#30B8F8', ('#E82020', '#30B8F8'), kind='flame', tint='#E82020'),
    'ssbe': P('#1848C8', 'ssj2', '#1848C8', ('#1848C8', '#8AB0FF'), kind='divine', sparks=True),
    'ui_sign': P(None, None, '#B8C0D8', ('#C8D0F8', '#FFFFFF'), kind='ui'),
    'ui': P('#D8DCE8', 'ssg', '#C8CCD8', ('#E0E4F8', '#FFFFFF'), kind='ui'),
    'tui': P('#C8CCD8', 'ssj', '#C8CCD8', ('#E0E4F8', '#30B8F8'), kind='ui'),
    'ego': P('#7A3AC8', 'ssj', '#E040A0', ('#7A3AC8', '#E040A0'), kind='dark'),
    'ssj4': P('#1C1C22', 'ssj4', '#E8C040', ('#E83030', '#F8C040'), fur='#C82A2A', extras=('red_eyeline',)),
    'ssj4_lb': P('#D8DCE8', 'ssj4', '#E8C040', ('#E83030', '#FFFFFF'), fur='#E83A3A', extras=('red_eyeline',), sparks=True),
    'great_ape': P(None, None, '#E83030', ('#E89030', '#F8D040'), body='#6A3A1E', extras=('ape_head',)),
    'golden_ape': P(None, None, '#E83030', (GOLD, '#FFFFFF'), body='#E8B830', extras=('ape_head',)),
    'wrathful': P('#1C1C22', 'lssj', '#F8F8F8', ('#40E060', '#E8F8E0'), fur='#F2D2B6', extras=('white_eyes',)),
    'lssj_c': P('#E8D040', 'lssj', '#F8F8F8', ('#E8D040', '#60F080')),
    'lssj': P('#A8E040', 'lssj', '#F8F8F8', ('#40E060', '#C8FF80'), sparks=True, extras=('white_eyes',)),
    'lssj3': P('#A8E040', 'ssj3', '#F8F8F8', ('#40E060', '#C8FF80'), sparks=True, extras=('white_eyes',)),
    'rose': P('#F070B0', 'ssj', '#A0A8B8', ('#E040A0', '#F8B0D8'), kind='divine'),
    'rose3': P('#F070B0', 'ssj3', '#A0A8B8', ('#E040A0', '#F8B0D8'), kind='divine', sparks=True),
    'rage': P(GOLD, 'ssj2', '#2EC8B8', ('#F8D838', '#E83030'), sparks=True),
    'evil': P(None, None, '#E83030', ('#5A1A6A', '#E83030'), kind='dark', extras=('majin_m',)),
    'evil_ssj': P(GOLD, 'ssj2', '#2EC8B8', ('#F8D838', '#5A1A6A'), sparks=True, extras=('majin_m',)),
    'ssj3_evil': P(GOLD, 'ssj3', '#E83030', ('#5A1A6A', '#F8D838'), sparks=True, extras=('majin_m',)),
    'beyond_god': P('#E8E0F8', 'ssj', '#A050E0', ('#C080F8', '#FFFFFF'), kind='divine'),
    'ultimate': P(None, None, '#1C1C22', ('#F8F8F8', '#C8D0F8'), kind='calm'),
    'beast': P('#F0F0F8', 'beast', '#E83A8A', ('#C850E8', '#F8F8F8'), kind='divine', sparks=True),
    'unlocked': P(None, None, None, ('#F8F8F8', '#A0C8F8'), kind='calm'),
    'max_power': P(None, None, None, ('#F8C040', '#FFFFFF'), body=None, tint='#F0D8B0'),
    'kaioken': P(None, None, '#E82020', ('#E82020', '#F8A0A0'), tint='#E82020'),
    'god_aura': P(None, None, None, ('#F8F0C0', '#FFFFFF'), kind='divine'),
    'power_up': P(None, None, None, ('#F8F8F8', '#C8E0F8')),
    'villain': P(None, None, '#E83030', ('#5A1A6A', '#E83030'), kind='dark', extras=('majin_m',)),
    'fusion': P(None, None, None, ('#F8E060', '#F8F8F8'), extras=('potara',)),
    # ------------------------------------------------------------------ Namekian
    'namek_giant': P(None, None, None, ('#60D060', '#F8F8F8')),
    'namek_red': P(None, None, '#E83030', ('#E83030', '#60D060')),
    'namek_super': P(None, None, None, ('#60D060', '#FFFFFF'), kind='calm', sparks=True),
    'orange_piccolo': P(None, None, '#E83030', ('#F08020', '#F8D060'), body='#F08A2A', extras=('antennae',)),
    # ------------------------------------------------------------------ Frieza Race
    'frieza_2': P(None, None, '#E83030', ('#B070E0', '#F8F0F8'), body='#F4F2F4', extras=('horns_big',)),
    'frieza_3': P(None, None, '#E83030', ('#B070E0', '#F8F0F8'), body='#F4F2F4', extras=('long_head',)),
    'frieza_final': P(None, None, '#E83030', ('#B070E0', '#F8F0F8'), body='#F4F2F4', extras=('frieza_dome',)),
    'frieza_full': P(None, None, '#E83030', ('#E040A0', '#F8F0F8'), body='#F4F2F4', extras=('frieza_dome',), tint='#F0C8D8'),
    'golden_frieza': P(None, None, '#E83030', (GOLD, '#FFFFFF'), body='#E8B830', extras=('frieza_dome',), kind='divine'),
    'black_frieza': P(None, None, '#E83030', ('#1C1C22', '#9A40E0'), body='#1C1C22', extras=('frieza_dome',), kind='dark', sparks=True),
    'cooler_5': P(None, None, '#E83030', ('#7A3AAA', '#F8F0F8'), body='#E8E8F0', extras=('cooler_mask',)),
    # ------------------------------------------------------------------ Cell, androids
    'cell_1': P(None, None, '#E83030', ('#60D060', '#F8F8F8'), body='#5AAA3A', extras=('cell_crest',)),
    'cell_2': P(None, None, '#E83030', ('#60D060', '#F8F8F8'), body='#5AAA3A', extras=('cell_crest',)),
    'cell_3': P(None, None, '#E83A8A', (GOLD, '#FFFFFF'), body='#5AAA3A', extras=('cell_crest', 'cell_wings')),
    'cell_4': P(None, None, '#E83A8A', (GOLD, '#30B8F8'), body='#5AAA3A', extras=('cell_crest', 'cell_wings'), sparks=True),
    'cell_max': P(None, None, '#F8F8F8', ('#E83030', '#F8F8F8'), body='#5AAA3A', extras=('cell_crest', 'cell_wings'), kind='dark'),
    'android': P(None, None, '#30B8F8', ('#30B8F8', '#F8F8F8'), kind='calm'),
    'super_android': P(None, None, '#E83030', ('#E83030', '#F8F8F8'), body='#B8C0D0'),
    'metal_ssj': P(GOLD, 'ssj', '#E83030', (GOLD, '#B8C0D0'), body='#8A9098'),
    'super_17': P(None, None, '#30B8F8', ('#30B8F8', '#1C1C22'), sparks=True),
    # ------------------------------------------------------------------ Majin, demons
    'buu_fat': P(None, None, None, ('#F0A0C0', '#F8F8F8'), body='#F0A0C0', extras=('buu_antenna',)),
    'buu_evil': P(None, None, '#E83030', ('#B8B0C0', '#F8F8F8'), body='#B8B0C0', extras=('buu_antenna',), kind='dark'),
    'buu_super': P(None, None, '#E83030', ('#F0A0C0', '#5A1A6A'), body='#F0A0C0', extras=('buu_antenna',), kind='dark'),
    'buu_kid': P(None, None, '#1C1C22', ('#F0A0C0', '#F8F8F8'), body='#F0A0C0', extras=('buu_antenna',), sparks=True),
    'dark_magic': P(None, None, '#E83030', ('#3A0A4A', '#C830C8'), kind='dark', extras=('horns',)),
    'demon_god': P(None, None, '#E83030', ('#1C0A20', '#E83030'), kind='dark', extras=('horns', 'third_eye'), sparks=True),
    'third_eye': P(None, None, None, ('#C8A0F0', '#F8F8F8'), kind='divine', extras=('third_eye',)),
    'shadow_dragon': P(None, None, '#E83030', ('#1C1C22', '#7A3AAA'), kind='dark', extras=('horns',)),
    'baby': P('#E8E8F0', 'ssj', '#E83030', ('#B8C0D0', '#E83030'), extras=('baby_visor',)),
    'tuffle': P(None, None, '#E83030', ('#B8C0D0', '#E83030'), kind='dark'),
    'destroyer': P(None, None, None, ('#9A40E0', '#F8F8F8'), kind='divine', extras=('halo',)),
    'jiren': P(None, None, '#E83030', ('#E83030', '#F8C040'), kind='flame'),
    'hera': P(None, None, None, ('#30B0A0', '#F8F8F8'), body='#30B0A0'),
    'gas': P(None, None, '#E8C040', ('#3A8A3A', '#F8F8F8'), body='#5A9A5A', sparks=True),
}
ALIASES = {}


def get(key):
    return LOOKS.get(key) or LOOKS['power_up']


# ============================================================================== hair and head pieces (3D rigs)
def spike(p, x, z, h, w, col, lean=10.0, anchor_y=-8.0, mat='flat', twist=0.0, rot=None):
    """A tapering spike of hair rooted on the head at (x, anchor_y, z), leaning outward."""
    if rot is None:
        rx = -lean * (z / 4.0) - (6 if z > 0 else 0)
        rz = lean * (x / 4.0)
        rot = [rx, twist, rz]
    cubes = [C(x - w / 2, anchor_y - h * 0.55, z - w / 2, w, h * 0.55 + 1.0, w, mat, col),
             C(x - w * 0.32, anchor_y - h * 0.85, z - w * 0.32, w * 0.64, h * 0.32, w * 0.64, mat, col),
             C(x - w * 0.15, anchor_y - h, z - w * 0.15, max(0.5, w * 0.3), h * 0.18, max(0.5, w * 0.3), mat, col)]
    p.add('head', cubes, pivot=(x, anchor_y, z), rot=rot)


def hair_piece(pid, style, col):
    p = Piece(NS, pid, 'helmet')
    rnd = random.Random(pid)
    cap = [C(-4.4, -8.8, -4.4, 8.8, 2.2, 8.8, 'flat', col), C(-4.5, -7.2, -1.0, 9.0, 4.2, 5.5, 'flat', col)]
    if style in ('ssj', 'ssj_bulk', 'ssj2', 'beast', 'ssg', 'lssj'):
        p.add('head', cap)
        n = {'ssj': 9, 'ssj_bulk': 11, 'ssj2': 11, 'beast': 13, 'ssg': 7, 'lssj': 10}[style]
        h0 = {'ssj': 6.5, 'ssj_bulk': 7.5, 'ssj2': 7.0, 'beast': 11.0, 'ssg': 4.0, 'lssj': 7.5}[style]
        w0 = {'ssg': 1.6, 'lssj': 2.4}.get(style, 2.2)
        for i in range(n):
            a = 2 * math.pi * i / n + rnd.random() * 0.3
            r = 2.6 + rnd.random() * 0.8
            x, z = r * math.sin(a), r * math.cos(a) + 0.6
            spike(p, round(x, 2), round(z, 2), h0 * (0.8 + rnd.random() * 0.4), w0, col, lean=18 if style != 'ssg' else 10)
        spike(p, 0.0, 0.5, h0 * 1.15, w0 * 1.1, col, lean=4)
        # bangs: one (Super Saiyan 2) or a few spikes down the forehead
        bangs = [(-1.2, 3.2)] if style == 'ssj2' else ([(-2.2, 2.6), (0.4, 3.0), (2.4, 2.4)] if style != 'ssg' else [(-1.6, 2.0), (1.2, 2.0)])
        for bx, bh in bangs:
            p.add('head', [C(bx - 0.6, -8.4, -4.9, 1.2, bh, 0.6, 'flat', col), C(bx - 0.3, -8.4 + bh, -4.9, 0.6, 1.0, 0.6, 'flat', col)],
                  pivot=(bx, -8.4, -4.9), rot=[8, 0, rnd.choice([-12, 12])])
        # sides
        for sx in (-1, 1):
            p.add('head', [C(sx * 4.3 - 0.4, -7.8, -3.0, 0.8, 3.6, 6.0, 'flat', col)])
            spike(p, sx * 4.4, -1.6, 3.4, 1.6, col, rot=[0, 0, sx * 70])
    elif style == 'ssj3':
        p.add('head', cap)
        for i in range(7):
            a = 2 * math.pi * i / 7
            spike(p, round(2.8 * math.sin(a), 2), round(2.8 * math.cos(a) + 0.6, 2), 5.0, 2.2, col, lean=16)
        # the mane down the back, swaying as one
        p.add('head', [C(-4.6, -8.4, 3.2, 9.2, 10.0, 2.4, 'flat', col), C(-4.0, 1.6, 3.4, 8.0, 7.0, 2.0, 'flat', col),
                       C(-3.0, 8.6, 3.6, 6.0, 6.0, 1.6, 'flat', col), C(-1.6, 14.6, 3.8, 3.2, 4.0, 1.2, 'flat', col)],
              pivot=(0, -6, 3.2), rot=[-12, 0, 0], anim='sway', amp=0.15)
        for sx in (-1, 1):
            p.add('head', [C(sx * 4.4 - 0.5, -7.8, -2.0, 1.0, 8.0, 5.0, 'flat', col)])
        p.add('head', [C(-0.7, -8.4, -4.9, 1.4, 4.0, 0.6, 'flat', col)])
    elif style == 'ssj4':
        p.add('head', cap + [C(-4.6, -8.0, 2.4, 9.2, 9.0, 2.6, 'flat', col), C(-3.6, 1.0, 3.0, 7.2, 5.0, 1.8, 'flat', col)])
        for i in range(9):
            a = 2 * math.pi * i / 9 + rnd.random() * 0.4
            spike(p, round(2.8 * math.sin(a), 2), round(2.8 * math.cos(a) + 0.5, 2), 4.5 + rnd.random() * 2, 2.0, col, lean=24)
        for bx in (-2.6, -0.6, 1.4, 3.0):
            p.add('head', [C(bx - 0.6, -8.4, -4.9, 1.2, 3.4, 0.6, 'flat', col)], pivot=(bx, -8.4, -4.9), rot=[4, 0, rnd.choice([-18, 18])])
    return p


def head_extras(p, extras, body, eyes):
    bc = body or '#F4F2F4'
    if 'ape_head' in extras:                     # muzzle and round ears for the Great Ape
        p.add('head', [C(-3.0, -3.6, -6.2, 6.0, 3.6, 2.4, 'fur', '#C8A080'), C(-2.2, -0.4, -5.8, 4.4, 1.0, 1.6, 'fur', '#C8A080')])
        for sx in (-1, 1):
            p.add('head', [C(sx * 4.6 - 1.0, -7.0, -0.6, 2.0, 2.4, 1.2, 'fur', bc)])
        p.add('head', [C(-4.6, -9.0, -4.6, 9.2, 2.0, 9.2, 'fur', bc)])
    if 'cell_crest' in extras:
        p.add('head', [C(-0.8, -13.0, -1.0, 1.6, 5.0, 3.6, 'plate', '#1C1C22'), C(-4.6, -11.4, -0.4, 1.4, 4.0, 2.6, 'plate', '#1C1C22'),
                       C(3.2, -11.4, -0.4, 1.4, 4.0, 2.6, 'plate', '#1C1C22')])
    if 'cell_wings' in extras:
        p.add('body', [C(-4.6, -0.5, 2.0, 9.2, 10.0, 0.8, 'plate', '#1C1C22'), C(-5.2, 0.2, 2.2, 1.4, 11.0, 0.8, 'plate', '#E8E0D0'),
                       C(3.8, 0.2, 2.2, 1.4, 11.0, 0.8, 'plate', '#E8E0D0')])
    if 'horns_big' in extras:
        for sx in (-1, 1):
            p.add('head', [C(sx * 4.4 - 0.8, -7.0, -0.8, 1.6, 1.6, 1.6, 'plate', '#E8E0D0'), C(sx * 4.8 - 0.6, -10.0, -0.6, 1.2, 3.2, 1.2, 'plate', '#E8E0D0')],
                  pivot=(sx * 4.4, -7.0, 0), rot=[0, 0, sx * 28])
    if 'horns' in extras:
        for sx in (-1, 1):
            p.add('head', [C(sx * 2.6 - 0.5, -10.4, -2.6, 1.0, 2.8, 1.0, 'plate', '#2A1A20')], pivot=(sx * 2.6, -8, -2.0), rot=[10, 0, sx * 16])
    if 'long_head' in extras:
        p.add('head', [C(-3.0, -10.6, -1.0, 6.0, 3.0, 9.0, 'plate', bc), C(-2.2, -11.6, 6.0, 4.4, 2.4, 4.0, 'plate', bc)])
    if 'frieza_dome' in extras:
        p.add('head', [C(-3.4, -9.4, -3.0, 6.8, 1.6, 6.0, 'gold' if bc == '#E8B830' else 'plate', '#7A3AAA' if bc != '#E8B830' else '#F0D860')])
    if 'cooler_mask' in extras:
        p.add('head', [C(-4.4, -3.4, -4.6, 8.8, 3.6, 0.6, 'plate', '#7A3AAA'), C(-4.2, -10.0, -1.0, 8.4, 2.2, 5.0, 'plate', bc)])
    if 'buu_antenna' in extras:
        p.add('head', [C(-0.9, -12.0, -0.9, 1.8, 4.0, 1.8, 'flat', bc), C(-0.6, -14.6, 0.2, 1.2, 3.0, 1.2, 'flat', bc)],
              pivot=(0, -8, 0), rot=[-25, 0, 0], anim='sway', amp=0.3)
    if 'antennae' in extras:
        for sx in (-1, 1):
            p.add('head', [C(sx * 1.6 - 0.4, -11.0, -3.0, 0.8, 3.2, 0.8, 'flat', bc)], pivot=(sx * 1.6, -8, -3.0), rot=[14, 0, sx * 12])
    if 'third_eye' in extras:
        p.add('head', [C(-0.8, -7.0, -4.3, 1.6, 1.4, 0.4, 'glow', '#E83030')])
    if 'halo' in extras:
        p.add('head', [C(-3.0, -12.0, -3.0, 6.0, 0.6, 0.8, 'glow', '#F8E880'), C(-3.0, -12.0, 2.2, 6.0, 0.6, 0.8, 'glow', '#F8E880'),
                       C(-3.0, -12.0, -3.0, 0.8, 0.6, 6.0, 'glow', '#F8E880'), C(2.2, -12.0, -3.0, 0.8, 0.6, 6.0, 'glow', '#F8E880')],
              anim='bob', amp=0.3)
    if 'potara' in extras:
        for sx in (-1, 1):
            p.add('head', [C(sx * 4.3 - 0.4, -3.4, -0.6, 0.8, 0.8, 0.8, 'gold', '#F0C840'), C(sx * 4.3 - 0.5, -2.6, -0.7, 1.0, 1.4, 1.0, 'glow', '#30C060')])
    if 'baby_visor' in extras:
        p.add('head', [C(-4.4, -5.6, -4.6, 8.8, 1.4, 0.4, 'glow', '#E83030')])


# ============================================================================== skin overlays (64x64 player skin UV)
FACES = {   # part -> (u, v, w, h, d) in the 64x64 player skin, base layer
    'head': (0, 0, 8, 8, 8), 'body': (16, 16, 8, 12, 4), 'rarm': (40, 16, 4, 12, 4), 'larm': (32, 48, 4, 12, 4),
    'rleg': (0, 16, 4, 12, 4), 'lleg': (16, 48, 4, 12, 4)}


def _box(px, u, v, w, h, d, fn):
    rects = [(u + d, v, w, d), (u + d + w, v, w, d), (u, v + d, d, h), (u + d, v + d, w, h), (u + d + w, v + d, d, h), (u + 2 * d + w, v + d, w, h)]
    for k, (x0, y0, ww, hh) in enumerate(rects):
        for y in range(y0, y0 + hh):
            for x in range(x0, x0 + ww):
                c = fn(k, x - x0, y - y0, ww, hh)
                if c:
                    px[x, y] = c


def _rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def skin_overlay(look, slim=False):
    """Body recolour, fur and eyes on the base skin layer (render cutout, a hair above the skin)."""
    im = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    px = im.load()
    rnd = random.Random(str(look))
    body, fur = look['body'], look['fur']
    if body:
        b = _rgb(body)

        def paint_body(k, x, y, w, h):
            n = 1 + (rnd.random() - 0.5) * 0.08
            return tuple(max(0, min(255, int(c * n))) for c in b) + (255,)
        for part, (u, v, w, h, d) in FACES.items():
            if part == 'head':
                continue
            _box(px, u, v, (3 if slim and 'arm' in part else w), h, d, paint_body)
        # head: all faces but leave the eyes and mouth of the front free
        u, v, w, h, d = FACES['head']

        def head(k, x, y, w_, h_):
            if k == 3 and 2 <= y <= 6 and 1 <= x <= 6:
                return None
            return paint_body(k, x, y, w_, h_)
        _box(px, u, v, w, h, d, head)
        if look['extras'] and 'cell_crest' in look['extras']:      # Perfect Cell's spots
            for _ in range(70):
                x, y = rnd.randrange(16, 64), rnd.randrange(16, 64)
                if px[x, y][3]:
                    px[x, y] = (20, 20, 24, 255)
    if fur:                                                   # Super Saiyan 4 / Third Grade bulk: fur over torso and arms
        f = _rgb(fur)

        def furf(k, x, y, w, h):
            if k == 3 and fur != '#F2D2B6' and 3 <= x <= w - 4 and y < 6:
                return None                                     # SSJ4: bare chest
            n = 1 + (rnd.random() - 0.5) * 0.25
            return tuple(max(0, min(255, int(c * n))) for c in f) + (255,)
        for part in ('body', 'rarm', 'larm'):
            u, v, w, h, d = FACES[part]
            _box(px, u, v, (3 if slim and 'arm' in part else w), h, d, furf)
    eyes = look['eyes']
    if eyes:
        e = _rgb(eyes) + (255,)
        w_ = (248, 248, 248, 255)
        u, v, w, h, d = FACES['head']
        fx, fy = u + d, v + d
        for ex in (1, 5):
            px[fx + ex, fy + 4] = w_
            px[fx + ex + 1, fy + 4] = e if 'white_eyes' not in look['extras'] else w_
        if look['brows'] == 'none':
            for x in range(8):
                px[fx + x, fy + 3] = (0, 0, 0, 0)
        if 'red_eyeline' in look['extras']:
            for ex in (1, 5):
                px[fx + ex, fy + 3] = (200, 40, 40, 255)
                px[fx + ex + 1, fy + 3] = (200, 40, 40, 255)
        if 'majin_m' in look['extras']:
            for x, y in ((3, 1), (4, 1), (3, 2), (4, 2)):
                px[fx + x, fy + y] = (40, 20, 30, 255)
    return im


def aura_overlay(look, size=128):
    """A glowing shell around the body (inflated, emissive, pulsing): upward flame tongues in the aura colour."""
    c1, c2 = _rgb(look['aura'][0]), _rgb(look['aura'][1])
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    px = im.load()
    s = size // 64
    rnd = random.Random(look['aura'][0] + look['kind'])
    calm = look['kind'] in ('calm', 'divine', 'ui')
    for part, (u, v, w, h, d) in FACES.items():
        def fn(k, x, y, ww, hh):
            if k in (0, 1):
                return None
            t = y / max(1, hh - 1)
            flame = 0.5 + 0.5 * math.sin(x * 1.7 + rnd.random() * 0.6 + y * 0.35)
            a = (0.15 + 0.55 * t) * (0.55 + 0.45 * flame)
            if calm:
                a *= 0.6
            if look['kind'] == 'dark':
                a *= 0.9
            if rnd.random() < 0.25:
                return None
            mix = min(1.0, t * 1.2)
            col = tuple(int(c1[i] * mix + c2[i] * (1 - mix)) for i in range(3))
            return col + (int(255 * min(1.0, a)),)
        for yy in range(s):
            for xx in range(s):
                pass
        # paint at 1x then scale up: simpler, done below
        _box(px, u * s, v * s, w * s, h * s, d * s, fn)
    return im


# ============================================================================== emit a look
def emit(key, line_id, stage_no, w, img):
    """Writes the look for `line_id` stage `stage_no` (1-based) and returns the look path (for looks/index.json)."""
    look = get(key)
    base = f'mode/{line_id}_{stage_no}'
    layers = []
    if look['body'] or look['fur'] or look['eyes']:
        img(f'assets/{NS}/textures/look/{base}_skin.png', skin_overlay(look))
        img(f'assets/{NS}/textures/look/{base}_skin_slim.png', skin_overlay(look, slim=True))
        layers.append({'kind': 'skin', 'texture': f'{NS}:textures/look/{base}_skin.png', 'slim_texture': f'{NS}:textures/look/{base}_skin_slim.png',
                       'inflate': 0.01, 'render': 'cutout'})
    if look['tint']:
        layers.append({'kind': 'skin', 'texture': f'{NS}:textures/look/tint_white.png', 'inflate': 0.02, 'render': 'translucent',
                       'color': '#55' + look['tint'].lstrip('#')})
    p = hair_piece(f'{line_id}_{stage_no}', look['style'], look['hair']) if look['hair'] and look['style'] else Piece(NS, f'{line_id}_{stage_no}', 'helmet')
    head_extras(p, look['extras'], look['body'], look['eyes'])
    if p.bones:
        T = A3.pack(p)
        tex = A3.build_texture(p, T)
        img(f'assets/{NS}/textures/look/{base}_rig.png', tex)
        w(f'assets/{NS}/looks/rigs/{base}.json', A3.rig_json(p, T))
        layers.append({'kind': 'rig', 'rig': f'{NS}:rigs/{base}', 'texture': f'{NS}:textures/look/{base}_rig.png',
                       'render': 'glow' if look['hair'] and look['style'] and look['kind'] != 'dark' else 'cutout'})
        if look['hair'] and look['style']:
            # hair glows on top of a solid base so it reads in daylight too
            layers.insert(len(layers) - 1, {'kind': 'rig', 'rig': f'{NS}:rigs/{base}', 'texture': f'{NS}:textures/look/{base}_rig.png',
                                            'render': 'cutout'})
    img(f'assets/{NS}/textures/look/{base}_aura.png', aura_overlay(look))
    layers.append({'kind': 'skin', 'texture': f'{NS}:textures/look/{base}_aura.png', 'inflate': 0.55 if look['kind'] != 'ui' else 0.35,
                   'render': 'emissive', 'pulse': 0.35 if look['kind'] in ('flame', 'dark') else 0.2})
    w(f'assets/{NS}/looks/{base}.json', {'layers': layers})
    return base


def tint_texture():
    return Image.new('RGBA', (64, 64), (255, 255, 255, 255))


# ============================================================================== VFX
def aura_vfx(key, scale=1.0):
    look = get(key)
    c1, c2 = look['aura']
    kind = look['kind']
    h = round(2.4 * scale, 2)
    parts = [{'type': 'aura', 'anchor': 'source', 'radius': round(0.9 * scale, 2), 'height': h, 'duration': 20,
              'particle': 'minecraft:end_rod' if kind != 'dark' else 'minecraft:smoke', 'density': 10 if kind == 'flame' else 6,
              'follow': True, 'color': c1}]
    if kind in ('flame', 'dark'):
        parts.append({'type': 'aura', 'anchor': 'source', 'radius': round(0.6 * scale, 2), 'height': round(h * 0.8, 2), 'duration': 20,
                      'particle': 'minecraft:end_rod', 'density': 5, 'follow': True, 'color': c2})
    if kind in ('divine', 'ui', 'calm'):
        parts.append({'type': 'orbit', 'anchor': 'source', 'radius': round(1.1 * scale, 2), 'count': 3 if kind != 'ui' else 5, 'duration': 20,
                      'speed': 0.25, 'height': round(1.2 * scale, 2), 'color': c2})
    if look['sparks']:
        parts.append({'type': 'lightning', 'anchor': 'source', 'offset': [0, round(1.0 * scale, 2), 0], 'length': round(2.2 * scale, 1),
                      'branches': 2, 'jitter': 0.6, 'duration': 4, 'delay': 6, 'color': '#C8E8FF' if c1 != '#30B8F8' else '#FFFFFF'})
    parts.append({'type': 'ring', 'anchor': 'source', 'offset': [0, 0.05, 0], 'start_radius': round(0.6 * scale, 2),
                  'end_radius': round(1.6 * scale, 2), 'duration': 20, 'segments': 28, 'color': c1})
    if kind == 'flame':
        parts.append({'type': 'sound', 'anchor': 'source', 'sound': 'minecraft:block.fire.ambient', 'volume': 0.35, 'pitch': 0.6})
    return {'loop': True, 'parts': parts}


def enter_vfx(key, tier, scale=1.0):
    look = get(key)
    c1, c2 = look['aura']
    k = min(1.0, tier / 14.0)
    parts = [
        {'type': 'sound', 'anchor': 'source', 'sound': 'minecraft:entity.warden.sonic_boom' if tier >= 8 else 'minecraft:block.beacon.activate',
         'volume': 1.0, 'pitch': 0.7, 'pitch_variance': 0.05},
        {'type': 'sound', 'anchor': 'source', 'delay': 4, 'sound': 'minecraft:entity.lightning_bolt.thunder', 'volume': 0.6 + 0.4 * k, 'pitch': 1.2},
        {'type': 'pillar', 'anchor': 'source', 'radius': round((0.8 + 1.2 * k) * scale, 2), 'height': round((8 + 22 * k) * scale, 1),
         'duration': 22, 'color': c1, 'core_color': c2},
        {'type': 'shockwave', 'anchor': 'source', 'radius': round((4 + 10 * k) * scale, 1), 'duration': 14, 'color': c2,
         'debris': int(10 + 40 * k), 'cracks': int(4 + 10 * k)},
        {'type': 'burst', 'anchor': 'source', 'offset': [0, 1, 0], 'particle': 'minecraft:end_rod', 'count': int(30 + 60 * k), 'spread': 1.2,
         'speed': 0.5, 'color': c1},
        {'type': 'screen', 'anchor': 'source', 'effect': 'flash', 'duration': 6, 'intensity': round(0.3 + 0.5 * k, 2), 'radius': 24},
        {'type': 'camera', 'anchor': 'source', 'shake': round(0.4 + 0.8 * k, 2), 'shake_ticks': 12, 'fov_punch': 0.08, 'radius': 28,
         'hitstop': 2}]
    if look['sparks'] or tier >= 6:
        for i in range(2 + int(3 * k)):
            parts.append({'type': 'lightning', 'anchor': 'source', 'delay': 2 * i, 'offset': [0, 1.2, 0], 'length': round(6 + 8 * k, 1),
                          'branches': 3, 'duration': 6, 'color': '#C8E8FF'})
    if look['kind'] == 'divine':
        parts.append({'type': 'ring', 'anchor': 'source', 'offset': [0, 0.2, 0], 'start_radius': 1, 'end_radius': round(8 + 10 * k, 1),
                      'duration': 18, 'segments': 56, 'color': c2})
    return {'pose': 'power_up', 'parts': parts}


# ============================================================================== mob forms
def mob_skin(spec, key):
    """A character's skin spec in a form: hair colour, eye colour, body colour, aura tint."""
    look = get(key)
    out = dict(spec)
    if look['hair']:
        out['hair'] = look['hair']
        out['style'] = 'long' if look['style'] == 'ssj3' else 'spiky'
    if look['eyes']:
        out['eyes'] = look['eyes']
    if look['body']:
        out['skin'] = look['body']
        if out.get('outfit') == 'frieza':
            out['body'] = look['body']
    if look['fur']:
        out['tail'] = look['fur']
    if 'halo' in look['extras']:
        out['halo'] = True
    if 'third_eye' in look['extras']:
        out['third_eye'] = '#E83030'
    out['aura_tint'] = look['tint'] or look['aura'][0]
    return out
