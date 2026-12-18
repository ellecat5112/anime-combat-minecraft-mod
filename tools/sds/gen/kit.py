"""Shared kit for the Seven Deadly Sins pack.

Reuses the Bleach pack's modelling tools (tools/bleach/gen: models.py, materials.py, rigs.py,
render.py, skins.py) and adds the materials this pack needs. Import this before anything else.
"""
import os
import sys

BLEACH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'bleach', 'gen')
sys.path.append(BLEACH)   # after this folder, so our roster.py / wikigen.py win over the Bleach ones

import models                                   # noqa: E402
import materials as M                           # noqa: E402
from materials import metal, edge, flat, wrap, cloth, gradient, crystal, fire, bone, scales, glow  # noqa: E402,F401

NS = 'sds'
models.ATLAS = f'{NS}:item/weapon/atlas'
Model = models.Model

M.MATERIALS.update({
    # demon / darkness
    'darkness': glow('#5A2A7A', '#0A0410'),
    'hellblaze': fire('#120818', '#6A2AA0'),
    'demon_black': metal('#17121C', 0.25),
    'demon_mark': flat('#140A12', 0.05),
    'demon_red': flat('#8E1A1A', 0.12),
    'demon_gray': flat('#6E6A70', 0.14),
    'demon_green': flat('#4C7A3A', 0.14),
    'demon_blue': flat('#3A5AA0', 0.12),
    'demon_white': flat('#E6E2E4', 0.08),
    'indura_black': scales('#16121A', '#06040A'),
    'chaos': glow('#E8D0FF', '#401A6A'),
    # light / goddess
    'holy_light': glow('#FFFFFF', '#F2D86A'),
    'goddess_white': metal('#F6F4EE', 0.12),
    'feather': cloth('#FAF8F2', '#E6E0D0'),
    'sun': fire('#FF8A10', '#FFF4A0'),
    'sun_core': glow('#FFFFF0', '#FFB020'),
    'ark': glow('#FFFDF0', '#F0C030'),
    # fairy / giant / nature
    'sacred_wood': gradient('#9A7A4A', '#5E4426'),
    'fairy_leaf': flat('#5AB04A', 0.18),
    'fairy_glow': glow('#F0FFE0', '#7ACC5A'),
    'pollen': glow('#FFF6C0', '#E8C840'),
    'giant_stone': flat('#7A6E62', 0.2),
    'earth': flat('#6A4E32', 0.2),
    'gideon_iron': metal('#6C6A72', 0.25),
    'gideon_band': metal('#B88A3A', 0.3),
    'moss': flat('#3E6A2E', 0.2),
    # treasures
    'lostvayne': metal('#D4D8DE', 0.3),
    'lostvayne_edge': edge('#C0C6CE', '#FFFFFF'),
    'rhitta': metal('#B0B4BC', 0.25),
    'rhitta_gold': metal('#E8C040', 0.35),
    'aldan': crystal('#E8A020', '#FFF2B0'),
    'herritt': glow('#F8F0FF', '#C060E8'),
    'courechouse': metal('#8A3A2A', 0.25),
    'chastiefol': gradient('#E8C86A', '#9A7A3A'),
    'excalibur': metal('#E8EEF6', 0.35),
    'excalibur_gold': metal('#F0C848', 0.35),
    # clothes / armour / creatures
    'armor_silver': metal('#C8CDD4', 0.3),
    'armor_steel': metal('#7E848C', 0.25),
    'armor_gold': metal('#D8B040', 0.3),
    'armor_black': metal('#2A2A30', 0.3),
    'armor_red': metal('#8A1A20', 0.3),
    'armor_blue': metal('#2A4A8A', 0.3),
    'armor_white': metal('#EEEEF0', 0.15),
    'cloth_blue': cloth('#2A4A8A'),
    'cloth_green': cloth('#2E6A3A'),
    'cloth_brown': cloth('#6A4A2A'),
    'cloth_orange': cloth('#D2702A'),
    'cloth_yellow': cloth('#E8C040'),
    'cloth_grey': cloth('#7A7A82'),
    'cloth_navy': cloth('#1E2A4A'),
    'cloth_teal': cloth('#2E8A8E'),
    'cloth_cream': cloth('#E8DCC0'),
    'cloth_maroon': cloth('#6A1A2A'),
    'leather_brown': flat('#5A3A20', 0.12),
    'leather_black': flat('#1E1A18', 0.1),
    'pig_pink': flat('#F2B4B4', 0.08),
    'pig_dark': flat('#C88A8A', 0.08),
    'fur_white': flat('#F0EEE8', 0.15),
    'albion_stone': flat('#8A8C7A', 0.18),
    'albion_dark': flat('#3A3C34', 0.15),
    'skin': flat('#F2D2B6', 0.04),
    'snake_purple': scales('#6A3A8A', '#3A1A5A'),
    'dragon_green': scales('#3E7A3A', '#1E4A1E'),
    'rope_gold': cloth('#C8A040'),
    'emerald': crystal('#1E8A4A', '#A0F0C0'),
    'sapphire': crystal('#2A4AC0', '#A0C0FF'),
})
assert len(M.MATERIALS) <= M.GRID * M.GRID, len(M.MATERIALS)
