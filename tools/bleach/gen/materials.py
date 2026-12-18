"""Material atlas for Bleach item models.

One 256x256 texture, a 16x16 grid of 16px material cells. Each model face samples a part of its
material's cell, scaled so one model unit is one texel (clamped to the cell).
"""
import random
from PIL import Image

CELL = 16
GRID = 16


def hexc(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def shade(c, f):
    return tuple(max(0, min(255, int(round(v * f)))) for v in c)


def _noise(img, base, amt, rnd):
    for y in range(CELL):
        for x in range(CELL):
            f = 1 + (rnd.random() - 0.5) * amt
            img.putpixel((x, y), shade(base, f) + (255,))


def metal(base, sheen=0.25):
    def paint(img, rnd):
        b = hexc(base)
        for y in range(CELL):
            for x in range(CELL):
                # vertical sheen band + fine grain
                t = abs(x - 5) / 10.0
                f = 1.0 + sheen * (1 - min(1, t * 1.6)) - 0.12 * (y / CELL) + (rnd.random() - 0.5) * 0.06
                img.putpixel((x, y), shade(b, f) + (255,))
    return paint


def edge(base, hamon):
    def paint(img, rnd):
        b, h = hexc(base), hexc(hamon)
        for y in range(CELL):
            wave = 9 + int(2 * __import__('math').sin(y * 0.9))
            for x in range(CELL):
                c = h if x >= wave else b
                f = 1.0 + (rnd.random() - 0.5) * 0.05
                img.putpixel((x, y), shade(c, f) + (255,))
    return paint


def flat(base, amt=0.08):
    def paint(img, rnd):
        _noise(img, hexc(base), amt, rnd)
    return paint


def wrap(base, under='#E8E4D8'):
    """Tsuka-ito: diamond wrap over a pale same (ray skin) underlay."""
    def paint(img, rnd):
        b, u = hexc(base), hexc(under)
        for y in range(CELL):
            for x in range(CELL):
                dx = (x + y) % 8
                dy = (x - y) % 8
                diamond = (abs(dx - 4) + abs(dy - 4)) < 2
                c = u if diamond else b
                if not diamond and ((x + y) % 8 in (0, 7) or (x - y) % 8 in (0, 7)):
                    c = shade(b, 0.7)
                img.putpixel((x, y), shade(c, 1 + (rnd.random() - 0.5) * 0.06) + (255,))
    return paint


def cloth(base, stripe=None):
    def paint(img, rnd):
        b = hexc(base)
        for y in range(CELL):
            for x in range(CELL):
                f = 1 + 0.08 * ((x + 2 * y) % 5 == 0) - 0.06 * (y % 4 == 0) + (rnd.random() - 0.5) * 0.05
                c = b
                if stripe and y % 8 in (3, 4):
                    c = hexc(stripe)
                img.putpixel((x, y), shade(c, f) + (255,))
    return paint


def gradient(a, b):
    def paint(img, rnd):
        ca, cb = hexc(a), hexc(b)
        for y in range(CELL):
            for x in range(CELL):
                c = mix(ca, cb, y / (CELL - 1))
                img.putpixel((x, y), shade(c, 1 + (rnd.random() - 0.5) * 0.08) + (255,))
    return paint


def crystal(base, light):
    def paint(img, rnd):
        b, l = hexc(base), hexc(light)
        for y in range(CELL):
            for x in range(CELL):
                facet = ((x * 3 + y * 5) % 11) / 10.0
                c = mix(b, l, facet * 0.7)
                img.putpixel((x, y), shade(c, 1 + (rnd.random() - 0.5) * 0.05) + (255,))
    return paint


def fire(a, b):
    def paint(img, rnd):
        ca, cb = hexc(a), hexc(b)
        for y in range(CELL):
            for x in range(CELL):
                t = min(1, max(0, (y / CELL) + (rnd.random() - 0.5) * 0.5))
                img.putpixel((x, y), mix(cb, ca, t) + (255,))
    return paint


def bone(base):
    def paint(img, rnd):
        b = hexc(base)
        for y in range(CELL):
            for x in range(CELL):
                f = 1 - 0.1 * ((y * 7 + x * 3) % 13 == 0) - 0.05 * ((x * 5 + y) % 9 == 0) + (rnd.random() - 0.5) * 0.05
                img.putpixel((x, y), shade(b, f) + (255,))
    return paint


def scales(base, dark):
    def paint(img, rnd):
        b, d = hexc(base), hexc(dark)
        for y in range(CELL):
            for x in range(CELL):
                sx = (x + (4 if (y // 4) % 2 else 0)) % 8
                c = d if (y % 4 == 3 or sx in (0,)) else b
                img.putpixel((x, y), shade(c, 1 + (rnd.random() - 0.5) * 0.06) + (255,))
    return paint


def glow(core, rim):
    def paint(img, rnd):
        c, r = hexc(core), hexc(rim)
        for y in range(CELL):
            for x in range(CELL):
                d = min(x, CELL - 1 - x, y, CELL - 1 - y) / 7.5
                img.putpixel((x, y), mix(r, c, min(1, d * 1.6)) + (255,))
    return paint


MATERIALS = {
    # blades
    'steel': metal('#C9CED6'),
    'steel_dark': metal('#8E959E', 0.2),
    'edge': edge('#B8BEC8', '#F4F6FA'),
    'black_steel': metal('#26262C', 0.35),
    'black_edge': edge('#26262C', '#E8E8EE'),
    'red_edge': edge('#1E1E22', '#D82030'),
    'white_steel': metal('#F2F2F4', 0.08),
    'pale_blade': metal('#E6ECF4', 0.1),
    'rusted': metal('#8A7766', 0.15),
    'chipped': edge('#7C8088', '#AEB2BA'),
    'gold': metal('#E3B341', 0.3),
    'gold_dark': metal('#A87A1C', 0.25),
    'bronze': metal('#A86A32', 0.25),
    'silver': metal('#DDE3EA', 0.3),
    'teal_steel': metal('#7FB7C0', 0.25),
    'green_steel': metal('#2C6B4A', 0.3),
    'blue_steel': metal('#3E5FA8', 0.3),
    'purple_steel': metal('#5B3F8A', 0.3),
    'pink_steel': metal('#E8A0C0', 0.25),
    'red_steel': metal('#9C1A22', 0.3),
    'ash_blade': metal('#3A3634', 0.1),
    # wraps
    'wrap_white': wrap('#F2F0EA', '#B8B2A6'),
    'wrap_black': wrap('#1C1C20'),
    'wrap_red': wrap('#A31E2A'),
    'wrap_blue': wrap('#2A4C9C'),
    'wrap_teal': wrap('#2E8A8E'),
    'wrap_purple': wrap('#5A2E84'),
    'wrap_green': wrap('#2E6A3A'),
    'wrap_brown': wrap('#5C3A22'),
    'wrap_grey': wrap('#6C6C74'),
    'wrap_orange': wrap('#D2702A'),
    'wrap_pink': wrap('#D27AA2'),
    'wrap_yellow': wrap('#D8B830'),
    'wrap_lavender': wrap('#9A88C8'),
    'wrap_crimson': wrap('#6E0E18'),
    # cloth, lacquer, misc
    'cloth_white': cloth('#F0EEE8'),
    'cloth_black': cloth('#1E1E22'),
    'cloth_red': cloth('#B42430'),
    'cloth_pink': cloth('#F2B8CC'),
    'cloth_purple': cloth('#6A3A9A'),
    'tassel_red': cloth('#C8202C', '#F0C040'),
    'tassel_white': cloth('#F4F4F4', '#C8C8D0'),
    'lacquer_black': flat('#16161A', 0.05),
    'lacquer_red': flat('#8E1420', 0.06),
    'lacquer_purple': flat('#3E1E5C', 0.06),
    'lacquer_green': flat('#1E4A30', 0.06),
    'wood': gradient('#8A5A34', '#5E3A1E'),
    'wood_dark': gradient('#4A2E1A', '#2A180C'),
    'rope': cloth('#C8B07A'),
    'paper': flat('#F2EAD2', 0.05),
    'talisman': cloth('#F2EAD2', '#B42430'),
    # elements
    'ice': crystal('#8FD0EE', '#F0FCFF'),
    'ice_deep': crystal('#4E9CCC', '#BDEBFF'),
    'flame': fire('#FF4A10', '#FFD040'),
    'flame_core': fire('#FFD040', '#FFFFFF'),
    'char': gradient('#3A2E28', '#120E0C'),
    'ember': glow('#FFB040', '#801808'),
    'petal': flat('#F6B8D0', 0.15),
    'petal_dark': flat('#D8789E', 0.12),
    'sakura_glow': glow('#FFF0F6', '#F09CC0'),
    'ash': flat('#8C8A88', 0.25),
    'reishi_blue': glow('#E8F6FF', '#4AA8FF'),
    'reishi_white': glow('#FFFFFF', '#C8E4FF'),
    'getsuga': glow('#F0E8FF', '#3C1C6A'),
    'getsuga_red': glow('#FF8A8A', '#5A0A10'),
    'cero_green': glow('#E8FFE8', '#30C060'),
    'cero_red': glow('#FFE0E0', '#D01020'),
    'cero_blue': glow('#E0F0FF', '#2A5AD8'),
    'spirit_yellow': glow('#FFFBE0', '#E8B820'),
    'poison': glow('#E0FF90', '#5A8A10'),
    'void': glow('#3A1A5A', '#08040E'),
    'blood': flat('#8E0A14', 0.1),
    # bone & hollow
    'bone': bone('#EEE8D8'),
    'bone_dark': bone('#BFB49A'),
    'hollow_black': flat('#18161C', 0.08),
    'skull_red': flat('#C02030', 0.1),
    'scale_green': scales('#4E8A3A', '#2C5A22'),
    'scale_purple': scales('#6A4A9A', '#3A2860'),
    'scale_teal': scales('#3E9AA0', '#1E5A60'),
    'fur_blue': flat('#4A80C8', 0.15),
    'claw': gradient('#F4F0E8', '#8E8878'),
    'baby_skin': flat('#E8C8A8', 0.06),
    'halo': glow('#FFF8C0', '#E8B820'),
    'jade': crystal('#3E9A6A', '#A8F0C8'),
    'amethyst': crystal('#6A3A9A', '#D8B8FF'),
    'ruby': crystal('#A0101C', '#FF8A90'),
    'hogyoku': glow('#F0E0FF', '#7A3AC8'),
    'leather': flat('#4A3424', 0.1),
    'iron': metal('#5C6068', 0.15),
    'chain': metal('#9AA0A8', 0.35),
    'quincy_blue': glow('#F4FAFF', '#5AA0F0'),
    'quincy_silver': metal('#D8E4F0', 0.35),
    'gun_black': metal('#2A2C30', 0.2),
    'shark': metal('#C8C4B8', 0.2),
    'hollow_grey': flat('#4A4650', 0.1),
    'hollow_flesh': flat('#5A3A3E', 0.1),
    'hollow_green': flat('#2E4A30', 0.12),
    'menos_cloak': cloth('#141216'),
    'fur_black': flat('#1A1A1E', 0.2),
    'fur_orange': flat('#E07A22', 0.18),
    'fur_grey': flat('#7A7880', 0.2),
    'fur_brown': flat('#5A3E2A', 0.2),
    'eye_yellow': glow('#FFF8A0', '#E8B000'),
    'eye_red': glow('#FFB0B0', '#E01020'),
    'eye_purple': glow('#F0D0FF', '#9A30E0'),
    'teeth': bone('#F8F4E8'),
    'mask_stripe': flat('#B01828', 0.05),
    'wing': flat('#2A2230', 0.12),
    'leech': flat('#6A5A3A', 0.15),
}


def build_atlas(path):
    img = Image.new('RGBA', (CELL * GRID, CELL * GRID), (0, 0, 0, 0))
    index = {}
    for i, (name, paint) in enumerate(MATERIALS.items()):
        cx, cy = i % GRID, i // GRID
        cell = Image.new('RGBA', (CELL, CELL))
        paint(cell, random.Random(i * 7919 + 13))
        img.paste(cell, (cx * CELL, cy * CELL))
        index[name] = (cx, cy)
    assert len(index) <= GRID * GRID
    img.save(path)
    return index
