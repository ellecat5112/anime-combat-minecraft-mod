"""Shared kit for the Code Geass pack.

Reuses the Bleach pack's modelling tools (tools/bleach/gen: models.py, materials.py, rigs.py,
render.py, skins.py) and adds the materials this pack needs: Knightmare armour panels, factspheres,
Blaze Luminous, radiant wave, hadron and float-wing glows. Import this before anything else.
"""
import os
import random
import sys

BLEACH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'bleach', 'gen')
sys.path.append(BLEACH)   # after this folder, so our modules win over the Bleach ones

import models                                   # noqa: E402
import materials as M                           # noqa: E402
from materials import metal, edge, flat, wrap, cloth, gradient, crystal, fire, glow, hexc, shade, mix, CELL  # noqa: E402,F401

NS = 'codegeass'
models.ATLAS = f'{NS}:item/weapon/atlas'
Model = models.Model


def panel(base, seam=0.62, sheen=0.16):
    """Knightmare armour: a lightly shaded plate with a dark seam along two edges of each 16px cell,
    so big faces read as bolted panels."""
    def paint(img, rnd):
        b = hexc(base)
        for y in range(CELL):
            for x in range(CELL):
                f = 1.0 + sheen * (1 - abs(x - 6) / 8.0) * 0.6 - 0.08 * (y / CELL) + (rnd.random() - 0.5) * 0.035
                if x == 0 or y == 0:
                    f *= seam
                elif x == 1 or y == 1:
                    f *= 1.12
                img.putpixel((x, y), shade(b, f) + (255,))
    return paint


def vent(base):
    def paint(img, rnd):
        b = hexc(base)
        for y in range(CELL):
            for x in range(CELL):
                f = 0.55 if y % 3 == 0 else 1.0 + (rnd.random() - 0.5) * 0.05
                img.putpixel((x, y), shade(b, f) + (255,))
    return paint


def tread(base):
    def paint(img, rnd):
        b = hexc(base)
        for y in range(CELL):
            for x in range(CELL):
                f = 0.5 if (x + y) % 4 == 0 else 1.0 + (rnd.random() - 0.5) * 0.08
                img.putpixel((x, y), shade(b, f) + (255,))
    return paint


def canopy(base):
    def paint(img, rnd):
        b = hexc(base)
        for y in range(CELL):
            for x in range(CELL):
                f = 1.35 if (x - y) % 11 in (0, 1) else 0.9 + (rnd.random() - 0.5) * 0.04
                img.putpixel((x, y), shade(b, f) + (255,))
    return paint


M.MATERIALS.update({
    # glows
    'factsphere': glow('#E8FFE8', '#1AB84A'),
    'sensor_green': glow('#DFFFE0', '#30E070'),
    'sensor_red': glow('#FFE0E0', '#E01830'),
    'sensor_blue': glow('#E0F4FF', '#2A8AF0'),
    'sensor_yellow': glow('#FFFBD8', '#F0B020'),
    'luminous': glow('#E8FFF0', '#20D890'),
    'luminous_blue': glow('#E8F8FF', '#30A0FF'),
    'radiant': glow('#FFF0E0', '#FF3A1A'),
    'hadron': glow('#FFE8F0', '#E0106A'),
    'hadron_yellow': glow('#FFFDE0', '#F0C000'),
    'energy_wing': glow('#F4FFFF', '#40C8FF'),
    'energy_wing_green': glow('#F0FFF0', '#30E060'),
    'energy_wing_red': glow('#FFF0F0', '#FF3050'),
    'gefjun': glow('#F8E8FF', '#B040FF'),
    'thruster': fire('#FF8A10', '#FFF4C0'),
    'geass': glow('#FFD0D8', '#E0102A'),
    # mechanical
    'joint': metal('#3A3C42', 0.2),
    'frame_dark': metal('#24262C', 0.18),
    'gunmetal': metal('#4A4E56', 0.25),
    'spinner': tread('#2A2A2E'),
    'tread': tread('#3A3A30'),
    'vent_dark': vent('#2E3036'),
    'canopy': canopy('#5AA0C8'),
    'canopy_dark': canopy('#2A4A60'),
    'rubber': flat('#1E1E22', 0.08),
    'mvs_blade': edge('#C8CCD4', '#FF6070'),
    'mvs_red': glow('#FFE0E0', '#D01020'),
    'harken': metal('#9EA4AC', 0.3),
    'kmf_gold': metal('#D8B040', 0.3),
    'kmf_silver': metal('#C8CED6', 0.3),
    'kmf_trim_red': panel('#B01820'),
    # clothes, skin, props
    'skin': flat('#F2D2B6', 0.04),
    'cloth_black2': cloth('#1E1E26'),
    'cloth_navy': cloth('#1E2A4A'),
    'cloth_grey': cloth('#6A6A72'),
    'cloth_green': cloth('#2E5A3A'),
    'cloth_gold': cloth('#C8A040'),
    'pizza': gradient('#F2C14E', '#C0502A'),
    'cheese_yellow': flat('#F4D040', 0.06),
    'leather_black': flat('#1E1A18', 0.1),
    'leather_brown': flat('#5A3A20', 0.12),
    'gun_grey': metal('#5A5E66', 0.25),
    'royal_purple': metal('#5A2A7A', 0.25),
    'royal_gold': metal('#E8C048', 0.35),
    'zero_black': metal('#18161C', 0.3),
    'zero_purple': metal('#4A2470', 0.3),
    'sakuradite': crystal('#E04A8A', '#FFC8E0'),
    'ice': crystal('#A8D8F0', '#F0FAFF'),
})

_PANELS = {}


def mat(hexcol, kind='panel'):
    """A material for any colour: 'panel' (armour), 'metal', 'flat' or 'cloth'. Registered on demand."""
    h = hexcol.upper().lstrip('#')
    name = f'{kind}_{h}'
    if name not in M.MATERIALS:
        M.MATERIALS[name] = {'panel': panel, 'metal': metal, 'flat': flat, 'cloth': cloth}[kind]('#' + h)
        _PANELS[name] = True
    return name


def atlas_materials():
    """Materials for the item-model atlas (the generated per-colour panels are left out: rigs only)."""
    return {k: v for k, v in M.MATERIALS.items() if k not in _PANELS}


def build_atlas(path):
    keep = M.MATERIALS
    M.MATERIALS = atlas_materials()
    try:
        return M.build_atlas(path)
    finally:
        M.MATERIALS = keep


def rnd(seed):
    return random.Random(seed)
