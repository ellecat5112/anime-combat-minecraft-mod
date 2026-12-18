"""Hand-modelled Seven Deadly Sins outfits as wearable 3D armour sets.

Every piece is a rig of cubes on the player's head, body, arms and legs (vanilla humanoid pivots,
y down), written in absolute player-model coordinates, using the Bleach pack's armour helpers.
"""
import kit  # noqa: F401
import importlib.util
import os

_spec = importlib.util.spec_from_file_location('bleach_armor', os.path.join(kit.BLEACH, 'armor.py'))
_ba = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_ba)
piece_rig, head_band, torso, sleeve, leg, foot = _ba.piece_rig, _ba.head_band, _ba.torso, _ba.sleeve, _ba.leg, _ba.foot


def _wings(r, mat='feather', big=1.0):
    """Wings on the back of a chest piece (goddess / fairy)."""
    for s in (-1, 1):
        for k in range(3):
            r.cube('body', (s * (1.0 + k * 1.8) - (2.4 if s < 0 else 0), -1.0 + k * 1.4, 2.4 + k * 0.4), (2.4 * big, (9 - k * 2) * big, 0.5), mat)


# ---------------------------------------------------------------------------------- sets
def holy_knight():
    pcs = {}
    r = piece_rig('holy_knight_helm')
    head_band(r, -8.6, 8.8, 'armor_silver', out=0.5)
    r.cube('head', (-4.6, -5.4, -4.75), (9.2, 0.8, 0.3), 'hollow_black')           # visor slit
    r.cube('head', (-0.5, -11.4, -3.0), (1.0, 3.0, 7.0), 'cloth_red')               # plume
    pcs['helmet'] = r
    r = piece_rig('holy_knight_cuirass')
    torso(r, 'armor_silver', out=0.5)
    r.cube('body', (-1.4, 1.0, -2.8), (2.8, 3.0, 0.3), 'armor_gold')                # Liones crest
    r.cube('body', (-4.7, 9.0, -2.7), (9.4, 1.2, 5.4), 'leather_brown')            # belt
    r.cube('body', (-5.0, 10.0, 2.4), (10, 10, 0.5), 'cloth_blue')                 # tabard tail
    for s in (-1, 1):
        sleeve(r, s, 'armor_silver', out=0.5, y1=4)
        part = 'right_arm' if s < 0 else 'left_arm'
        r.cube(part, ((-8 if s < 0 else 4) - 1.0, -2.8, -3.0), (6.0, 2.4, 6.0), 'armor_steel')   # pauldrons
    pcs['chestplate'] = r
    r = piece_rig('holy_knight_greaves')
    for s in (-1, 1):
        leg(r, s, 'armor_steel', out=0.45, y1=22)
        part = 'right_leg' if s < 0 else 'left_leg'
        r.cube(part, ((-3.9 if s < 0 else -0.1) - 0.6, 16.5, -2.7), (5.2, 2.0, 0.4), 'armor_silver')   # knee plate
    pcs['leggings'] = r
    r = piece_rig('holy_knight_sabatons')
    for s in (-1, 1):
        foot(r, s, 'armor_silver', 'armor_steel', h=3.4)
    pcs['boots'] = r
    return dict(id='holy_knight', name='Holy Knight Armour of Liones', bonus=[('minecraft:resistance', 0), ('minecraft:strength', 0)],
                rarity='rare', defense=[3, 7, 5, 2], pieces=pcs)


def deadly_sin():
    """Meliodas' outfit: white shirt, black vest with the Dragon emblem, trousers and boots."""
    pcs = {}
    r = piece_rig('sin_vest')
    torso(r, 'cloth_white', out=0.3)
    r.cube('body', (-4.6, -0.6, -2.7), (3.0, 12.4, 5.4), 'cloth_black')
    r.cube('body', (1.6, -0.6, -2.7), (3.0, 12.4, 5.4), 'cloth_black')
    r.cube('body', (-4.6, -0.6, 2.2), (9.2, 12.4, 0.5), 'cloth_black')
    r.cube('body', (-0.6, 0.2, -2.85), (1.2, 4.6, 0.3), 'cloth_green')             # tie
    r.cube('body', (-4.2, 1.6, 2.6), (2.6, 2.6, 0.3), 'demon_red')                 # sin emblem on the back
    for s in (-1, 1):
        sleeve(r, s, 'cloth_white', out=0.35, y1=9)
    pcs['chestplate'] = r
    r = piece_rig('sin_trousers')
    for s in (-1, 1):
        leg(r, s, 'cloth_black', out=0.35, y1=21)
    pcs['leggings'] = r
    r = piece_rig('sin_boots')
    for s in (-1, 1):
        foot(r, s, 'leather_brown', 'leather_black', h=4.0)
    pcs['boots'] = r
    return dict(id='deadly_sin', name="Captain's Outfit (Seven Deadly Sins)", bonus=[('minecraft:speed', 0), ('minecraft:strength', 0)],
                rarity='rare', defense=[0, 6, 5, 2], pieces=pcs)


def commandment():
    pcs = {}
    r = piece_rig('commandment_helm')
    head_band(r, -8.6, 8.8, 'demon_black', out=0.5)
    r.cube('head', (-4.6, -5.4, -4.75), (9.2, 1.0, 0.3), 'eye_red')
    for s in (-1, 1):
        r.cube('head', (s * 4.2 - 0.6, -12.0, -1.0), (1.2, 4.0, 1.2), 'bone_dark')
        r.cube('head', (s * 5.0 - 0.6, -13.6, -1.0), (1.2, 2.0, 1.2), 'bone_dark')
    pcs['helmet'] = r
    r = piece_rig('commandment_plate')
    torso(r, 'demon_black', out=0.5)
    r.cube('body', (-2.0, 1.0, -2.8), (4.0, 4.0, 0.3), 'demon_red')               # commandment sigil
    r.cube('body', (-5.4, -1.0, 2.3), (10.8, 20, 0.5), 'cloth_black')             # long cape
    for s in (-1, 1):
        sleeve(r, s, 'demon_black', out=0.5, y1=8)
        part = 'right_arm' if s < 0 else 'left_arm'
        r.cube(part, ((-8 if s < 0 else 4) - 1.2, -3.2, -3.2), (6.4, 3.0, 6.4), 'demon_black')
        r.cube(part, ((-8 if s < 0 else 4) + 1.4, -5.4, -0.4), (0.8, 2.4, 0.8), 'bone_dark')
    pcs['chestplate'] = r
    r = piece_rig('commandment_greaves')
    for s in (-1, 1):
        leg(r, s, 'demon_black', out=0.45, y1=22)
    pcs['leggings'] = r
    r = piece_rig('commandment_boots')
    for s in (-1, 1):
        foot(r, s, 'demon_black', 'demon_red', h=3.6)
    pcs['boots'] = r
    return dict(id='ten_commandments', name='Armour of the Ten Commandments', bonus=[('minecraft:strength', 1), ('minecraft:night_vision', 0),
                                                                                    ('minecraft:fire_resistance', 0)],
                rarity='epic', defense=[3, 8, 6, 3], pieces=pcs)


def archangel():
    pcs = {}
    r = piece_rig('archangel_halo')
    r.cube('head', (-3.6, -11.6, -3.6), (7.2, 0.6, 7.2), 'ark')
    pcs['helmet'] = r
    r = piece_rig('archangel_robe')
    torso(r, 'cloth_white', out=0.35)
    r.cube('body', (-4.8, -1.0, -2.9), (9.6, 2.0, 5.8), 'armor_gold')                # collar
    r.cube('body', (-0.5, 1.0, -2.8), (1.0, 11.0, 0.3), 'armor_gold')
    _wings(r, 'feather', 1.0)
    for s in (-1, 1):
        sleeve(r, s, 'cloth_white', out=0.5, y1=9, flare=0.6)
    pcs['chestplate'] = r
    r = piece_rig('archangel_skirt')
    for s in (-1, 1):
        leg(r, s, 'cloth_white', out=0.4, y1=22, flare=1.4)
    pcs['leggings'] = r
    r = piece_rig('archangel_sandals')
    for s in (-1, 1):
        foot(r, s, 'armor_gold', 'armor_gold', h=1.6)
    pcs['boots'] = r
    return dict(id='archangel', name='Raiment of the Four Archangels', bonus=[('minecraft:slow_falling', 0), ('minecraft:regeneration', 0),
                                                                             ('minecraft:speed', 0)],
                rarity='epic', defense=[2, 7, 5, 2], pieces=pcs)


def fairy_king():
    pcs = {}
    r = piece_rig('fairy_king_crown')
    for k in range(5):
        r.cube('head', (-4.2 + k * 2.0, -10.0, -4.4), (0.6, 1.6, 0.6), 'fairy_leaf')
    head_band(r, -8.8, 0.8, 'fairy_leaf', out=0.4)
    pcs['helmet'] = r
    r = piece_rig('fairy_king_hoodie')
    torso(r, 'cloth_yellow', out=0.4)
    r.cube('body', (-4.4, -2.2, 2.2), (8.8, 3.0, 1.6), 'cloth_yellow')               # hood
    _wings(r, 'fairy_glow', 0.9)
    for s in (-1, 1):
        sleeve(r, s, 'cloth_yellow', out=0.45, y1=9)
    pcs['chestplate'] = r
    r = piece_rig('fairy_king_trousers')
    for s in (-1, 1):
        leg(r, s, 'cloth_navy', out=0.35, y1=21)
    pcs['leggings'] = r
    r = piece_rig('fairy_king_shoes')
    for s in (-1, 1):
        foot(r, s, 'leather_brown', 'leather_black', h=2.4)
    pcs['boots'] = r
    return dict(id='fairy_king', name="Fairy King's Garb", bonus=[('minecraft:slow_falling', 0), ('minecraft:regeneration', 0)],
                rarity='epic', defense=[2, 6, 4, 2], pieces=pcs)


def giant_clan():
    pcs = {}
    r = piece_rig('giant_hairband')
    head_band(r, -6.6, 1.4, 'gideon_band', out=0.4)
    pcs['helmet'] = r
    r = piece_rig('giant_leotard')
    torso(r, 'cloth_green', out=0.4)
    r.cube('body', (-4.8, 8.8, -2.8), (9.6, 1.4, 5.6), 'gideon_band')
    for s in (-1, 1):
        part = 'right_arm' if s < 0 else 'left_arm'
        r.cube(part, ((-8 if s < 0 else 4) - 0.6, 6.0, -2.6), (5.2, 3.0, 5.2), 'gideon_band')   # bracers
    pcs['chestplate'] = r
    r = piece_rig('giant_boots')
    for s in (-1, 1):
        foot(r, s, 'leather_brown', 'giant_stone', h=6.0)
    pcs['boots'] = r
    return dict(id='giant_clan', name='Giant Clan Warrior Gear', bonus=[('minecraft:strength', 1), ('minecraft:health_boost', 1)],
                rarity='rare', defense=[2, 6, 0, 3], pieces=pcs)


def pride():
    """Escanor's cape and gentleman's attire."""
    pcs = {}
    r = piece_rig('pride_cape')
    torso(r, 'cloth_white', out=0.35)
    r.cube('body', (-5.6, -1.6, 2.2), (11.2, 22, 0.6), 'cloth_red')
    r.cube('body', (-5.8, -2.4, -3.0), (11.6, 2.4, 6.0), 'rhitta_gold')                # gold collar clasp
    for s in (-1, 1):
        sleeve(r, s, 'cloth_white', out=0.4, y1=9)
    pcs['chestplate'] = r
    r = piece_rig('pride_trousers')
    for s in (-1, 1):
        leg(r, s, 'cloth_brown', out=0.35, y1=21)
    pcs['leggings'] = r
    r = piece_rig('pride_boots')
    for s in (-1, 1):
        foot(r, s, 'leather_black', 'leather_black', h=4.2)
    pcs['boots'] = r
    return dict(id='lion_pride', name="Lion's Pride Cape", bonus=[('minecraft:strength', 1), ('minecraft:fire_resistance', 0)],
                rarity='epic', defense=[0, 7, 5, 2], pieces=pcs)


def greed():
    """Ban's red leather jacket."""
    pcs = {}
    r = piece_rig('greed_jacket')
    torso(r, 'leather_black', out=0.3)
    r.cube('body', (-4.8, -0.6, -2.8), (3.4, 13, 5.6), 'demon_red')
    r.cube('body', (1.4, -0.6, -2.8), (3.4, 13, 5.6), 'demon_red')
    r.cube('body', (-4.8, -0.6, 2.2), (9.6, 13, 0.6), 'demon_red')
    r.cube('body', (-4.9, -2.2, -2.9), (9.8, 1.8, 5.8), 'demon_red')
    for s in (-1, 1):
        sleeve(r, s, 'demon_red', out=0.45, y1=9)
    pcs['chestplate'] = r
    r = piece_rig('greed_trousers')
    for s in (-1, 1):
        leg(r, s, 'leather_black', out=0.35, y1=21)
    pcs['leggings'] = r
    r = piece_rig('greed_boots')
    for s in (-1, 1):
        foot(r, s, 'leather_black', 'armor_steel', h=4.4)
    pcs['boots'] = r
    return dict(id='fox_greed', name="Fox's Greed Jacket", bonus=[('minecraft:regeneration', 0), ('minecraft:speed', 0)],
                rarity='rare', defense=[0, 6, 5, 2], pieces=pcs)


def merlin_robe():
    pcs = {}
    r = piece_rig('gluttony_circlet')
    head_band(r, -6.2, 0.8, 'aldan', out=0.4)
    r.cube('head', (-0.7, -7.2, -4.8), (1.4, 1.4, 0.4), 'aldan')
    pcs['helmet'] = r
    r = piece_rig('gluttony_robe')
    torso(r, 'cloth_black', out=0.35)
    r.cube('body', (-4.8, -3.0, -1.0), (9.6, 3.0, 4.0), 'cloth_purple')               # high collar
    r.cube('body', (-5.4, -1.0, 2.2), (10.8, 20, 0.5), 'cloth_purple')                 # cloak
    for s in (-1, 1):
        sleeve(r, s, 'cloth_black', out=0.45, y1=10, flare=0.7)
    pcs['chestplate'] = r
    r = piece_rig('gluttony_stockings')
    for s in (-1, 1):
        leg(r, s, 'cloth_black', out=0.3, y1=21)
    pcs['leggings'] = r
    r = piece_rig('gluttony_heels')
    for s in (-1, 1):
        foot(r, s, 'cloth_black', 'aldan', h=3.0)
    pcs['boots'] = r
    return dict(id='boar_gluttony', name="Boar's Gluttony Robe", bonus=[('minecraft:haste', 1), ('minecraft:night_vision', 0)],
                rarity='epic', defense=[2, 6, 5, 2], pieces=pcs)


def chaos_knight():
    pcs = {}
    r = piece_rig('chaos_knight_helm')
    head_band(r, -8.6, 8.8, 'armor_black', out=0.5)
    r.cube('head', (-4.6, -5.6, -4.75), (9.2, 1.0, 0.3), 'chaos')
    r.cube('head', (-0.6, -12.6, -2.0), (1.2, 4.0, 4.0), 'chaos')
    pcs['helmet'] = r
    r = piece_rig('chaos_knight_plate')
    torso(r, 'armor_black', out=0.5)
    r.cube('body', (-1.6, 1.0, -2.8), (3.2, 3.2, 0.3), 'chaos')
    r.cube('body', (-5.4, -1.0, 2.3), (10.8, 18, 0.5), 'cloth_purple')
    for s in (-1, 1):
        sleeve(r, s, 'armor_black', out=0.5, y1=8)
    pcs['chestplate'] = r
    r = piece_rig('chaos_knight_greaves')
    for s in (-1, 1):
        leg(r, s, 'armor_black', out=0.45, y1=22)
    pcs['leggings'] = r
    r = piece_rig('chaos_knight_boots')
    for s in (-1, 1):
        foot(r, s, 'armor_black', 'chaos', h=3.6)
    pcs['boots'] = r
    return dict(id='chaos_knight', name='Chaos Knight Armour of Camelot', bonus=[('minecraft:strength', 0), ('minecraft:resistance', 0),
                                                                                 ('minecraft:jump_boost', 0)],
                rarity='epic', defense=[3, 8, 6, 3], pieces=pcs)


def pleiades():
    pcs = {}
    r = piece_rig('pleiades_mask')
    r.cube('head', (-4.5, -8.4, -4.8), (9, 8.6, 0.6), 'armor_blue')
    r.cube('head', (-3.0, -5.4, -4.9), (2.0, 0.8, 0.3), 'hollow_black')
    r.cube('head', (1.0, -5.4, -4.9), (2.0, 0.8, 0.3), 'hollow_black')
    pcs['helmet'] = r
    r = piece_rig('pleiades_coat')
    torso(r, 'cloth_navy', out=0.4)
    r.cube('body', (-5.0, 9.0, -2.8), (10, 9, 5.6), 'cloth_navy')
    r.cube('body', (-4.7, 8.6, -2.9), (9.4, 1.0, 5.8), 'armor_silver')
    for s in (-1, 1):
        sleeve(r, s, 'cloth_navy', out=0.45, y1=9)
    pcs['chestplate'] = r
    r = piece_rig('pleiades_trousers')
    for s in (-1, 1):
        leg(r, s, 'cloth_navy', out=0.35, y1=21)
    pcs['leggings'] = r
    r = piece_rig('pleiades_boots')
    for s in (-1, 1):
        foot(r, s, 'armor_silver', 'armor_steel', h=4.0)
    pcs['boots'] = r
    return dict(id='pleiades', name='Pleiades of the Azure Sky Uniform', bonus=[('minecraft:speed', 1), ('minecraft:invisibility', 0)],
                rarity='rare', defense=[2, 6, 5, 2], pieces=pcs)


def vampire():
    pcs = {}
    r = piece_rig('vampire_collar')
    r.cube('head', (-4.8, -1.2, -1.0), (9.6, 3.0, 5.4), 'cloth_maroon')
    pcs['helmet'] = r
    r = piece_rig('vampire_cloak')
    torso(r, 'cloth_black', out=0.35)
    r.cube('body', (-5.8, -1.4, -1.0), (11.6, 22, 3.8), 'cloth_black')
    r.cube('body', (-5.9, -1.4, 2.7), (11.8, 22, 0.3), 'cloth_maroon')
    for s in (-1, 1):
        sleeve(r, s, 'cloth_black', out=0.45, y1=9)
    pcs['chestplate'] = r
    r = piece_rig('vampire_boots')
    for s in (-1, 1):
        foot(r, s, 'leather_black', 'blood', h=4.2)
    pcs['boots'] = r
    return dict(id='vampire_of_edinburgh', name='Vampire of Edinburgh Cloak', bonus=[('minecraft:night_vision', 0), ('minecraft:speed', 1)],
                rarity='rare', defense=[2, 6, 0, 2], pieces=pcs)


def druid():
    pcs = {}
    r = piece_rig('druid_hood')
    r.cube('head', (-4.6, -8.8, -4.0), (9.2, 9.0, 8.8), 'cloth_cream')
    r.cube('head', (-4.6, -8.8, -4.8), (9.2, 3.0, 0.8), 'cloth_cream')
    pcs['helmet'] = r
    r = piece_rig('druid_robe')
    torso(r, 'cloth_cream', out=0.4)
    r.cube('body', (-5.0, 9.0, -2.8), (10, 12, 5.6), 'cloth_cream')
    r.cube('body', (-0.6, 0.0, -2.9), (1.2, 21, 0.3), 'rope_gold')
    for s in (-1, 1):
        sleeve(r, s, 'cloth_cream', out=0.5, y1=10, flare=0.8)
    pcs['chestplate'] = r
    r = piece_rig('druid_sandals')
    for s in (-1, 1):
        foot(r, s, 'rope', 'wood', h=1.4)
    pcs['boots'] = r
    return dict(id='druid', name='Druid Robes of Istar', bonus=[('minecraft:regeneration', 0), ('minecraft:luck', 0)],
                rarity='rare', defense=[2, 6, 0, 1], pieces=pcs)


def liones_royal():
    pcs = {}
    r = piece_rig('liones_crown')
    for k in range(5):
        r.cube('head', (-4.2 + k * 2.0, -10.4, -4.4), (0.8, 2.0, 0.8), 'armor_gold')
    head_band(r, -8.8, 1.0, 'armor_gold', out=0.5)
    r.cube('head', (-0.7, -9.6, -4.9), (1.4, 1.4, 0.4), 'ruby')
    pcs['helmet'] = r
    r = piece_rig('liones_regalia')
    torso(r, 'cloth_blue', out=0.4)
    r.cube('body', (-5.6, -1.6, 2.2), (11.2, 22, 0.6), 'cloth_red')
    r.cube('body', (-5.8, -2.0, -3.0), (11.6, 1.8, 6.0), 'fur_white')
    r.cube('body', (-1.4, 1.0, -2.8), (2.8, 3.0, 0.3), 'armor_gold')
    for s in (-1, 1):
        sleeve(r, s, 'cloth_blue', out=0.45, y1=9)
    pcs['chestplate'] = r
    r = piece_rig('liones_hose')
    for s in (-1, 1):
        leg(r, s, 'cloth_white', out=0.35, y1=21)
    pcs['leggings'] = r
    r = piece_rig('liones_shoes')
    for s in (-1, 1):
        foot(r, s, 'leather_brown', 'armor_gold', h=2.6)
    pcs['boots'] = r
    return dict(id='liones_royal', name='Royal Regalia of Liones', bonus=[('minecraft:health_boost', 1), ('minecraft:hero_of_the_village', 0)],
                rarity='epic', defense=[2, 6, 5, 2], pieces=pcs)


def demon_mark():
    """A wearable Demon Mark and Assault Mode markings (cosmetic, for players who walk the demon path)."""
    pcs = {}
    r = piece_rig('demon_mark')
    r.cube('head', (-3.6, -7.8, -4.55), (3.2, 0.6, 0.2), 'demon_mark')
    r.cube('head', (-2.4, -7.2, -4.55), (2.0, 0.6, 0.2), 'demon_mark')
    r.cube('head', (-1.6, -6.6, -4.55), (1.0, 0.8, 0.2), 'demon_mark')
    pcs['helmet'] = r
    r = piece_rig('assault_markings')
    for k in range(4):
        r.cube('body', (-3.6 + k * 1.8, 1.0 + k * 2.2, -2.25), (1.2, 3.0, 0.2), 'demon_mark')
    for s in (-1, 1):
        part = 'right_arm' if s < 0 else 'left_arm'
        for k in range(3):
            r.cube(part, ((-8 if s < 0 else 4) + 1.0, 1.0 + k * 3.0, -2.25), (2.0, 1.0, 0.2), 'demon_mark')
    pcs['chestplate'] = r
    return dict(id='demon_mark', name='Demon Mark', bonus=[('minecraft:strength', 1), ('minecraft:speed', 0)],
                rarity='epic', defense=[1, 3, 0, 0], pieces=pcs)


SETS = [holy_knight, deadly_sin, commandment, archangel, fairy_king, giant_clan, pride, greed, merlin_robe, chaos_knight, pleiades,
        vampire, druid, liones_royal, demon_mark]
