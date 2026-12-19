"""Shared kit for the DC pack.

Reuses the Bleach pack's modelling tools (tools/bleach/gen: models.py, materials.py, rigs.py, render.py,
skins.py) and the Seven Deadly Sins skin helpers and creature body plans (tools/sds/gen), and adds the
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

NS = 'dc'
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
    # --- DC: metals, alien alloys and power glows
    'bat_black': metal('#1A1A20', 0.35), 'bat_grey': metal('#5A5E66', 0.3), 'bat_yellow': metal('#E8C030', 0.35),
    'kevlar': flat('#2A2C30', 0.1), 'nth_metal': metal('#8A8A70', 0.4), 'nth_glow': glow('#F0F0C0', '#8A8A50'),
    'amazon_gold': metal('#E0B030', 0.45), 'amazon_silver': metal('#D8DCE4', 0.45), 'amazon_red': metal('#B01820', 0.3),
    'lasso_gold': glow('#FFF0A0', '#E8B020'), 'atlantean_gold': metal('#D8A830', 0.4), 'atlantean_teal': metal('#2A8A80', 0.3),
    'kryptonite': crystal('#2AE04A', '#C8FFC8'), 'red_kryptonite': crystal('#E02A2A', '#FFC0C0'), 'gold_kryptonite': crystal('#E8C020', '#FFF0B0'),
    'blue_kryptonite': crystal('#2A8AE0', '#C0E0FF'), 'black_kryptonite': crystal('#141418', '#5A5A6A'),
    'lantern_green': glow('#C8FFD8', '#1EC84A'), 'lantern_yellow': glow('#FFF6B0', '#E8C010'), 'lantern_red': glow('#FF8A6A', '#C01010'),
    'lantern_orange': glow('#FFD090', '#E06A10'), 'lantern_blue': glow('#B0D8FF', '#1A6AE0'), 'lantern_indigo': glow('#C8B0FF', '#4A1AB0'),
    'lantern_violet': glow('#FFB0F0', '#B02AA0'), 'lantern_black': glow('#7A7A8A', '#0A0A0E'), 'lantern_white': glow('#FFFFFF', '#E8E8F0'),
    'speed_force': glow('#FFF6C0', '#F0B010'), 'speed_red': glow('#FFC0A0', '#D01818'), 'speed_blue': glow('#C0E8FF', '#2A8AE0'),
    'magic_gold': glow('#FFF0B0', '#D8A020'), 'magic_purple': glow('#E8C0FF', '#7A2AC8'), 'chaos_order': glow('#FFF8E0', '#C89A30'),
    'apokolips': metal('#3A3A42', 0.25), 'apokolips_fire': fire('#3A0A04', '#FF6A10'), 'omega_red': glow('#FFB0A0', '#E01010'),
    'mother_box': metal('#9AA0A8', 0.35), 'mother_box_glow': glow('#C8F0FF', '#2A9AE0'), 'cosmic_blue': glow('#D0E8FF', '#3A5AE0'),
    'cyborg_steel': metal('#A8AEB6', 0.4), 'cyborg_red': glow('#FFB0B0', '#E02020'), 'luthor_green': metal('#2A7A3A', 0.35),
    'luthor_purple': metal('#5A2A7A', 0.35), 'deathstroke_orange': metal('#D86A1A', 0.3), 'gotham_steel': metal('#4A4E56', 0.3),
    'joker_purple': flat('#6A2A8A', 0.08), 'joker_green': flat('#3AAA3A', 0.08), 'harley_red': flat('#C81A2A', 0.06),
    'harley_black': flat('#1A1A1E', 0.06), 'ice_blue': crystal('#9AD8F0', '#FFFFFF'), 'heat_orange': glow('#FFE0A0', '#F06010'),
    'trident_gold': metal('#E8C040', 0.5), 'trident_steel': metal('#C8D0D8', 0.45), 'mace_bronze': metal('#A0783A', 0.4),
    'scarab_blue': crystal('#2A6AE0', '#90D0FF'), 'scarab_black': metal('#18181E', 0.4), 'arrow_green': flat('#2E7A2E', 0.08),
    'carbon': flat('#18181C', 0.05), 'chrome': metal('#E8ECF0', 0.55), 'brass_dc': metal('#C89A3A', 0.35), 'rubber_black': flat('#121214', 0.04),
    'glass_blue': crystal('#6AB8E8', '#E0F4FF'), 'hull_white_dc': flat('#EEEAE0', 0.06), 'hull_black_dc': flat('#18181C', 0.06),
    'jet_glass': crystal('#C8E8F8', '#FFFFFF'), 'engine_glow': glow('#C8E8FF', '#3A8AF0'), 'tyre': flat('#141414', 0.08),
})
assert len(M.MATERIALS) <= M.GRID * M.GRID, len(M.MATERIALS)
