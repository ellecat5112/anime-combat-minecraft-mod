"""Shared kit for the One Piece pack.

Reuses the Bleach pack's modelling tools (tools/bleach/gen: models.py, materials.py, rigs.py, render.py,
skins.py) and the Seven Deadly Sins creature body plans (tools/sds/gen/creatures.py), and adds the
materials this pack needs. Import this before anything else.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BLEACH = os.path.join(HERE, '..', '..', 'bleach', 'gen')
SDS = os.path.join(HERE, '..', '..', 'sds', 'gen')
sys.path.append(BLEACH)   # after this folder, so our own modules win over the Bleach / SDS ones
sys.path.append(SDS)

import models                                   # noqa: E402
import materials as M                           # noqa: E402
from materials import metal, edge, flat, wrap, cloth, gradient, crystal, fire, bone, scales, glow  # noqa: E402,F401

NS = 'onepiece'
models.ATLAS = f'{NS}:item/weapon/atlas'
Model = models.Model

M.MATERIALS.update({
    # --- materials the SDS creature body plans use
    'albion_dark': flat('#3A3C34', 0.15), 'albion_stone': flat('#8A8C7A', 0.18), 'armor_black': metal('#2A2A30', 0.3),
    'armor_steel': metal('#7E848C', 0.25), 'armor_silver': metal('#C8CDD4', 0.3), 'armor_gold': metal('#D8B040', 0.3),
    'chaos': glow('#E8D0FF', '#401A6A'), 'cloth_cream': cloth('#E8DCC0'), 'cloth_green': cloth('#2E6A3A'),
    'cloth_navy': cloth('#1E2A4A'), 'cloth_teal': cloth('#2E8A8E'), 'cloth_yellow': cloth('#E8C040'), 'cloth_blue': cloth('#2A4A8A'),
    'cloth_orange': cloth('#D2702A'), 'cloth_brown': cloth('#6A4A2A'), 'cloth_grey': cloth('#7A7A82'),
    'darkness': glow('#5A2A7A', '#0A0410'), 'demon_black': metal('#17121C', 0.25), 'demon_blue': flat('#3A5AA0', 0.12),
    'demon_gray': flat('#6E6A70', 0.14), 'demon_green': flat('#4C7A3A', 0.14), 'demon_mark': flat('#140A12', 0.05),
    'demon_red': flat('#8E1A1A', 0.12), 'demon_white': flat('#E6E2E4', 0.08), 'dragon_green': scales('#3E7A3A', '#1E4A1E'),
    'earth': flat('#6A4E32', 0.2), 'fairy_glow': glow('#F0FFE0', '#7ACC5A'), 'fairy_leaf': flat('#5AB04A', 0.18),
    'feather': cloth('#FAF8F2', '#E6E0D0'), 'fur_white': flat('#F0EEE8', 0.15), 'giant_stone': flat('#7A6E62', 0.2),
    'hellblaze': fire('#120818', '#6A2AA0'), 'indura_black': scales('#16121A', '#06040A'), 'leather_brown': flat('#5A3A20', 0.12),
    'leather_black': flat('#1E1A18', 0.1), 'moss': flat('#3E6A2E', 0.2), 'pig_dark': flat('#C88A8A', 0.08), 'pig_pink': flat('#F2B4B4', 0.08),
    'sacred_wood': gradient('#9A7A4A', '#5E4426'), 'sapphire': crystal('#2A4AC0', '#A0C0FF'), 'snake_purple': scales('#6A3A8A', '#3A1A5A'),
    'emerald': crystal('#1E8A4A', '#A0F0C0'), 'skin': flat('#F2D2B6', 0.04),
    # --- Haki and Devil Fruit powers
    'haki_black': metal('#141018', 0.45), 'haki_sheen': glow('#3A2A4A', '#08060A'), 'conqueror': glow('#1A0A20', '#C83040'),
    'rubber': flat('#D8A880', 0.06), 'nika_white': glow('#FFFFFF', '#F0F0F0'), 'nika_cloud': cloth('#F8F8FA', '#E8E8EE'),
    'magma': fire('#3A0A04', '#FF6A10'), 'light_gold': glow('#FFFDE0', '#F8D030'), 'smoke': cloth('#D8D8DC', '#B8B8C0'),
    'sand': flat('#D8BE8A', 0.12), 'ope_blue': glow('#D0F0FF', '#4AA8E8'), 'string_pink': cloth('#E86AB8', '#F8A0D8'),
    'lightning_blue': glow('#E8F8FF', '#3A8AF0'), 'quake_white': glow('#FFFFFF', '#C8E0F0'), 'darkness_op': glow('#2A0A3A', '#000000'),
    'phoenix_blue': fire('#1A6AE8', '#F8E060'), 'ice_white': crystal('#BEE6F8', '#FFFFFF'), 'mochi': flat('#F4ECE0', 0.05),
    'poison_purple': glow('#C060E8', '#4A1A6A'), 'soul_flame': fire('#30A0E8', '#E0FAFF'),
    # --- swords and weapons
    'wado_white': cloth('#F4F2EC', '#D8D4CC'), 'kitetsu_red': metal('#7A1A1A', 0.3), 'shusui_black': metal('#1A1A1E', 0.4),
    'enma_purple': glow('#8A4AC8', '#2A0A3A'), 'yoru_black': metal('#101012', 0.35), 'yoru_gold': metal('#E0B840', 0.4),
    'emerald_glow': glow('#C0FFD8', '#1EA060'), 'sea_prism': crystal('#4A6A7A', '#A8C8D0'), 'seastone': flat('#5A6E78', 0.18),
    'clima_blue': metal('#3A7AC8', 0.3), 'kabuto_green': flat('#3A6A2A', 0.14), 'cane_wood': gradient('#7A4A2A', '#4A2A14'),
    'kanabo_iron': metal('#3A3A40', 0.22), 'rope_straw': cloth('#E8C870', '#C8A040'), 'brass': metal('#C89A3A', 0.35),
    'dragon_blue': scales('#3A6AC8', '#1A3A7A'), 'dragon_belly': flat('#E8D8A0', 0.1), 'sea_king_green': scales('#4A8A5A', '#2A5A3A'),
    'sea_king_red': scales('#B04A3A', '#6A2A1A'), 'fur_pink': flat('#F0A0C0', 0.12), 'fur_tan': flat('#C8A070', 0.12),
    # --- ships
    'hull_oak': gradient('#8A5A30', '#5A3A1E'), 'hull_dark': gradient('#4A3020', '#2A1A10'), 'hull_white': flat('#EEEAE0', 0.06),
    'hull_red': flat('#9A2A22', 0.1), 'hull_grey': metal('#7A8088', 0.2), 'hull_yellow': flat('#E8C040', 0.08),
    'hull_black': flat('#24201E', 0.08), 'hull_pink': flat('#E890B0', 0.08), 'hull_blue': flat('#3A5A9A', 0.1),
    'deck': gradient('#C8A070', '#A07A4A'), 'lawn': flat('#5AAA3A', 0.2), 'sail_white': cloth('#F4F2EA', '#E4E0D4'),
    'sail_black': cloth('#24242A', '#34343A'), 'sail_red': cloth('#B02A22', '#C83A30'), 'sail_marine': cloth('#F4F4F2', '#7AA0D8'),
    'sail_purple': cloth('#5A3A8A', '#6A4A9A'), 'jolly_roger': flat('#18181C', 0.04), 'mast': gradient('#6A4A2A', '#4A321C'),
    'rigging': cloth('#B89A6A'), 'cannon': metal('#2A2A30', 0.3), 'lion_gold': flat('#F0B840', 0.1), 'lion_mane': flat('#E87A20', 0.12),
    'sheep_white': flat('#F8F4E8', 0.08), 'whale_white': flat('#F0F0EC', 0.06), 'tang_yellow': metal('#F0C830', 0.25),
})
assert len(M.MATERIALS) <= M.GRID * M.GRID, len(M.MATERIALS)
