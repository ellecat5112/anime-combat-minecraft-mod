"""Shared kit for the Marvel pack.

Reuses the Bleach modelling tools (tools/bleach/gen: models.py, materials.py, rigs.py, render.py, skins.py),
the Code Geass machine kit (tools/codegeass/gen: kit.py panels, frames.py for Sentinels, Hulkbusters,
Quinjets and Helicarriers), the Seven Deadly Sins creature body plans (tools/sds/gen/creatures.py) and the
One Piece skin painter (tools/onepiece/gen/op_skins.py). Import this before anything else.

Materials used only by rigs (creatures, machines in per-colour panels) are kept out of the 16x16 item atlas.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(HERE, '..', '..')
for d in ('bleach', 'sds', 'codegeass', 'onepiece'):
    p = os.path.join(TOOLS, d, 'gen')
    if p not in sys.path:
        sys.path.append(p)            # after this folder, so our own modules (kit, powers, weapons...) win

_spec = importlib.util.spec_from_file_location('cg_kit', os.path.join(TOOLS, 'codegeass', 'gen', 'kit.py'))
cg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cg)

import models                                   # noqa: E402
import materials as M                           # noqa: E402
from materials import metal, edge, flat, wrap, cloth, gradient, crystal, fire, bone, scales, glow, hexc, shade, mix, CELL  # noqa: E402,F401

NS = 'marvel'
models.ATLAS = f'{NS}:item/weapon/atlas'
Model = models.Model
mat = cg.mat
panel = cg.panel
RIG_ONLY = set(cg._PANELS)

ATLAS_BEFORE = set(M.MATERIALS)
M.MATERIALS.update({
    # --- metals of the Marvel universe
    'vibranium': metal('#6A6E80', 0.35), 'vibranium_purple': glow('#C8A0FF', '#4A2A8A'), 'adamantium': metal('#C8CCD4', 0.45),
    'uru': metal('#7A7E86', 0.28), 'uru_dark': metal('#4A4C54', 0.25), 'asgard_gold': metal('#E8C040', 0.4),
    'cap_red': flat('#C02028', 0.08), 'cap_white': flat('#F2F2F4', 0.06), 'cap_blue': flat('#1E3A8A', 0.08), 'star_white': flat('#FFFFFF', 0.02),
    'shield_silver': metal('#C8CCD4', 0.4), 'iron_red': metal('#A01818', 0.4), 'iron_gold': metal('#E0B040', 0.45),
    'arc_glow': glow('#F0FCFF', '#40C8F0'), 'repulsor': glow('#FFFFFF', '#80E0FF'), 'nanotech': metal('#8A1A20', 0.5),
    'mjolnir_leather': flat('#4A2E1A', 0.12), 'lightning_white': glow('#FFFFFF', '#8AC8FF'), 'bifrost': glow('#FFFFFF', '#E070FF'),
    'storm_axe': metal('#8A8E98', 0.3), 'groot_wood': gradient('#8A6A3A', '#4E3A1E'),
    'cosmic': glow('#E8E0FF', '#5A2AC8'), 'cosmic_dark': glow('#3A1A6A', '#080418'),
    'gem_space': crystal('#2A5AE8', '#A0C8FF'), 'gem_mind': crystal('#E8C020', '#FFF4A0'), 'gem_reality': crystal('#C81A1A', '#FF9090'),
    'gem_power': crystal('#7A2AC8', '#E0A0FF'), 'gem_time': crystal('#20A040', '#A0FFB0'), 'gem_soul': crystal('#E87A10', '#FFD090'),
    'gauntlet_gold': metal('#D8A830', 0.45), 'hellfire': fire('#2A0A00', '#FF7A10'), 'hellfire_chain': metal('#3A3A40', 0.3),
    'symbiote': metal('#0C0C10', 0.5), 'symbiote_white': flat('#F4F4F8', 0.04), 'carnage_red': metal('#A0101A', 0.4),
    'web_grey': cloth('#D8D8E0', '#B8B8C4'), 'spider_red': flat('#C01A22', 0.08), 'spider_blue': flat('#1A3A9A', 0.08),
    'wakanda_black': metal('#14141A', 0.45), 'wakanda_silver': metal('#B8BCC8', 0.4), 'kinetic_purple': glow('#E0C0FF', '#7A3AE0'),
    'phoenix_fire': fire('#E83A10', '#FFD040'), 'chaos_red': glow('#FFC0D0', '#C81A40'), 'mystic_orange': glow('#FFE0A0', '#F08A10'),
    'mystic_green': glow('#D0FFD0', '#20C040'), 'darkhold': flat('#2A1A14', 0.15), 'eldritch': glow('#FFFFFF', '#F0A030'),
    'gamma_green': glow('#D0FFB0', '#3AC020'), 'hulk_green': flat('#4A8A2A', 0.14), 'stark_steel': metal('#9AA0AA', 0.4),
    'shield_black': flat('#1A1C22', 0.1), 'hydra_red': flat('#9A1010', 0.1), 'kree_blue': flat('#2A4AA0', 0.1),
    'skrull_green': flat('#5A8A3A', 0.12), 'doom_green': cloth('#2A5A2A', '#1E461E'), 'doom_steel': metal('#8A8E96', 0.35),
    'ultron_silver': metal('#B8BCC4', 0.5), 'ultron_red': glow('#FF8080', '#C01010'), 'tesseract': crystal('#3A7AF0', '#C8E8FF'),
    'ice_jotun': crystal('#A8D8F0', '#E8F8FF'), 'surfer_chrome': metal('#D8E0E8', 0.6), 'kirby_dots': glow('#FFFFFF', '#40A0FF'),
    'claw_bone': bone('#E8E0C8') if callable(bone) else flat('#E8E0C8', 0.06), 'leather_red': flat('#7A1A1A', 0.12),
    'bow_black': metal('#1E1E24', 0.3), 'bow_purple': metal('#5A2A7A', 0.3), 'arrow_tip': metal('#B8B8C0', 0.4),
    'katana_wrap_black': cloth('#1C1C22', '#2A2A30'), 'pym_red': glow('#FF9090', '#C01020'), 'wasp_yellow': flat('#E8C020', 0.1),
    'rocket_orange': flat('#D06A20', 0.12), 'xmen_yellow': flat('#E8C020', 0.1), 'xmen_blue': flat('#1A2A6A', 0.1),
    'sentinel_purple': mat('#6A2A8A') and metal('#6A2A8A', 0.3), 'sentinel_pink': flat('#C87AA0', 0.1),
    'muramasa': metal('#3A3A44', 0.45), 'energy_red': glow('#FFD0D0', '#E01A1A'), 'energy_blue': glow('#E0F4FF', '#2A8AF0'),
    'energy_gold': glow('#FFF8D0', '#F0C020'), 'energy_purple': glow('#F0D0FF', '#8A2AE0'), 'energy_green': glow('#E0FFE0', '#20D040'),
})
# creature body-plan materials (rigs only): the SDS plans paint with these
M.MATERIALS.update({
    'albion_dark': flat('#3A3C34', 0.15), 'albion_stone': flat('#8A8C7A', 0.18), 'armor_black': metal('#2A2A30', 0.3),
    'armor_steel': metal('#7E848C', 0.25), 'armor_silver': metal('#C8CDD4', 0.3), 'armor_gold': metal('#D8B040', 0.3),
    'demon_black': metal('#17121C', 0.25), 'demon_red': flat('#8E1A1A', 0.12), 'demon_mark': flat('#140A12', 0.05),
    'demon_white': flat('#E6E2E4', 0.08), 'demon_gray': flat('#6E6A70', 0.14), 'demon_blue': flat('#3A5AA0', 0.12),
    'demon_green': flat('#4C7A3A', 0.14), 'dragon_green': scales('#3E7A3A', '#1E4A1E'), 'dragon_belly': flat('#E8D8A0', 0.1),
    'fur_white': flat('#F0EEE8', 0.15), 'giant_stone': flat('#7A6E62', 0.2), 'hellblaze': fire('#120818', '#6A2AA0'),
    'leather_brown': flat('#5A3A20', 0.12), 'leather_black': flat('#1E1A18', 0.1), 'skin': flat('#F2D2B6', 0.04),
    'pig_pink': flat('#F2B4B4', 0.08), 'pig_dark': flat('#C88A8A', 0.08), 'feather': cloth('#FAF8F2', '#E6E0D0'),
    'cloth_cream': cloth('#E8DCC0'), 'cloth_navy': cloth('#1E2A4A'), 'cloth_brown': cloth('#6A4A2A'), 'cloth_grey': cloth('#7A7A82'),
    'chaos': glow('#E8D0FF', '#401A6A'), 'darkness': glow('#5A2A7A', '#0A0410'), 'moss': flat('#3E6A2E', 0.2), 'earth': flat('#6A4E32', 0.2),
})
RIG_ONLY |= {'albion_dark', 'albion_stone', 'demon_black', 'demon_red', 'demon_mark', 'demon_white', 'demon_gray', 'demon_blue', 'demon_green',
             'dragon_green', 'dragon_belly', 'fur_white', 'giant_stone', 'hellblaze', 'pig_pink', 'pig_dark', 'feather', 'cloth_cream',
             'cloth_navy', 'cloth_brown', 'cloth_grey', 'chaos', 'darkness', 'moss', 'earth', 'skin', 'sentinel_pink'}
RIG_ONLY -= ATLAS_BEFORE


def atlas_materials():
    return {k: v for k, v in M.MATERIALS.items() if k not in RIG_ONLY and k not in cg._PANELS}


def build_atlas(path):
    keep = M.MATERIALS
    M.MATERIALS = atlas_materials()
    try:
        assert len(M.MATERIALS) <= M.GRID * M.GRID, len(M.MATERIALS)
        return M.build_atlas(path)
    finally:
        M.MATERIALS = keep


def rig_mat(col, kind='flat'):
    """A material in any colour for rigs (registered on first use, never in the atlas)."""
    key = f'fx_{kind}_{col.lstrip("#").lower()}'
    if key not in M.MATERIALS:
        M.MATERIALS[key] = {'flat': lambda c: flat(c, 0.12), 'scales': lambda c: scales(c, c), 'cloth': lambda c: cloth(c),
                            'metal': lambda c: metal(c, 0.35), 'glow': lambda c: glow('#FFFFFF', c)}[kind](col)
        RIG_ONLY.add(key)
    return key
