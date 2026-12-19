"""Shared kit for the Dragon Ball pack.

Reuses the Bleach pack's modelling tools (tools/bleach/gen: models.py, materials.py, rigs.py, render.py, skins.py),
the Seven Deadly Sins creature body plans (tools/sds/gen) and the One Piece skin painter and procedural weapon
builder (tools/onepiece/gen), and adds the materials this pack needs. Import this before anything else.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
for sub in ('onepiece/gen', 'bleach/gen', 'sds/gen', 'armor3d'):
    p = os.path.join(ROOT, sub)
    if p not in sys.path:
        sys.path.append(p)    # after this folder, so our own modules win (the One Piece modules import this kit as `kit`)

import models                                   # noqa: E402
import materials as M                           # noqa: E402
from materials import metal, edge, flat, wrap, cloth, gradient, crystal, fire, bone, scales, glow  # noqa: E402,F401

NS = 'dragonball'
models.ATLAS = f'{NS}:item/weapon/atlas'
Model = models.Model

M.MATERIALS.update({
    # --- what the One Piece weapon builder, skins and SDS creature plans expect
    'armor_black': metal('#2A2A30', 0.3), 'armor_steel': metal('#7E848C', 0.25), 'armor_silver': metal('#C8CDD4', 0.3),
    'armor_gold': metal('#D8B040', 0.3), 'leather_brown': flat('#5A3A20', 0.12), 'leather_black': flat('#1E1A18', 0.1),
    'kanabo_iron': metal('#3A3A40', 0.22), 'cannon': metal('#2A2A30', 0.3), 'brass': metal('#C89A3A', 0.35),
    'sapphire': crystal('#2A4AC0', '#A0C0FF'), 'emerald': crystal('#1E8A4A', '#A0F0C0'), 'skin': flat('#F2D2B6', 0.04),
    'demon_black': metal('#17121C', 0.25), 'demon_red': flat('#8E1A1A', 0.12), 'demon_white': flat('#E6E2E4', 0.08),
    'demon_mark': flat('#140A12', 0.05), 'demon_gray': flat('#6E6A70', 0.14), 'dragon_belly': flat('#E8D8A0', 0.1),
    'cloth_cream': cloth('#E8DCC0'), 'cloth_navy': cloth('#1E2A4A'), 'cloth_blue': cloth('#2A4A8A'), 'cloth_orange': cloth('#D2702A'),
    'cloth_yellow': cloth('#E8C040'), 'cloth_green': cloth('#2E6A3A'), 'cloth_brown': cloth('#6A4A2A'), 'cloth_grey': cloth('#7A7A82'),
    'fur_white': flat('#F0EEE8', 0.15), 'feather': cloth('#FAF8F2', '#E6E0D0'), 'earth': flat('#6A4E32', 0.2),
    # --- Dragon Ball
    'ki_gold': glow('#FFF8C0', '#F8C830'), 'ki_blue': glow('#E0F8FF', '#30A8F8'), 'ki_red': glow('#FFE0D0', '#E83020'),
    'ki_white': glow('#FFFFFF', '#C8D8F8'), 'ki_purple': glow('#F0D0FF', '#9A30E0'), 'ki_pink': glow('#FFE0F0', '#F050A0'),
    'ki_green': glow('#E0FFE0', '#30D060'), 'ki_black': glow('#5A2A6A', '#0A0410'), 'ki_silver': glow('#FFFFFF', '#B8C0D8'),
    'dragon_ball': crystal('#F89820', '#FFE080'), 'star_red': flat('#D82020', 0.05), 'black_star': crystal('#3A2A2A', '#8A7A7A'),
    'super_ball': crystal('#F8E8A0', '#FFFFF0'), 'senzu': flat('#5AAA3A', 0.15), 'power_pole': metal('#C82A1E', 0.3),
    'capsule_white': metal('#F2F2F4', 0.2), 'capsule_corp': flat('#2A6AD0', 0.08), 'scouter_glass': crystal('#30D050', '#C0FFC0'),
    'scouter_red': crystal('#E03030', '#FFC0C0'), 'saiyan_armor': metal('#F0EEE6', 0.22), 'saiyan_pad': metal('#C8A040', 0.25),
    'saiyan_suit': cloth('#1E2A6A', '#2A3A8A'), 'gi_orange': cloth('#F07A1E', '#E06A10'), 'gi_blue': cloth('#2A4AB0', '#1E3A90'),
    'gi_purple': cloth('#5A2A8A', '#4A1A7A'), 'namek_green': flat('#5AAA3A', 0.1), 'namek_pink': flat('#E8A0A0', 0.08),
    'frieza_white': flat('#F4F2F4', 0.05), 'frieza_purple': crystal('#7A3AAA', '#C890F0'), 'majin_pink': flat('#F0A0C0', 0.06),
    'android_steel': metal('#8A9098', 0.3), 'red_ribbon': flat('#C82020', 0.05), 'angel_staff': crystal('#E8F0FF', '#8AA8FF'),
    'z_sword': metal('#D8DCE4', 0.4), 'brave_sword': metal('#B8C0CC', 0.35), 'potara_gold': metal('#F0C840', 0.45),
    'potara_green': crystal('#30C060', '#A0FFC0'), 'time_ring': crystal('#40E0F8', '#E0FFFF'), 'ape_fur': flat('#6A3A1E', 0.18),
})
assert len(M.MATERIALS) <= M.GRID * M.GRID, len(M.MATERIALS)
