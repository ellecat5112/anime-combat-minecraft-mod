"""Hand-modelled Bleach outfits as wearable 3D armour sets.

Every piece is a rig of cubes attached to the player's head, body, arms and legs (vanilla
humanoid pivots, y down). Cubes are written in absolute player-model coordinates.
"""
import math
from rigs import Rig

PARTS = {'head': (0, 0, 0), 'body': (0, 0, 0), 'right_arm': (-5, 2, 0), 'left_arm': (5, 2, 0),
         'right_leg': (-1.9, 12, 0), 'left_leg': (1.9, 12, 0)}


def piece_rig(pid):
    r = Rig(pid)
    for name, pv in PARTS.items():
        r.bone(name, None, pv)
    return r


# ---- body-part shells ---------------------------------------------------------------------
def head_band(r, y, h, mat, out=0.35):
    r.cube('head', (-4 - out, y, -4 - out), (8 + 2 * out, h, 8 + 2 * out), mat)


def torso(r, mat, out=0.4, y0=0, y1=12):
    r.cube('body', (-4 - out, y0 - out, -2 - out), (8 + 2 * out, y1 - y0 + out, 4 + 2 * out), mat)


def sleeve(r, side, mat, out=0.45, y0=-2, y1=8, flare=0.0):
    part = 'right_arm' if side < 0 else 'left_arm'
    x0 = -8 if side < 0 else 4
    r.cube(part, (x0 - out, y0 - out, -2 - out), (4 + 2 * out, y1 - y0 + out, 4 + 2 * out), mat)
    if flare:
        r.cube(part, (x0 - out - flare, y1 - 1, -2 - out - flare), (4 + 2 * (out + flare), 3.5, 4 + 2 * (out + flare)), mat)


def leg(r, side, mat, out=0.4, y0=12, y1=24, flare=0.0):
    part = 'right_leg' if side < 0 else 'left_leg'
    x0 = -3.9 if side < 0 else -0.1
    r.cube(part, (x0 - out - flare / 2, y0, -2 - out - flare / 2), (4 + 2 * out + flare, y1 - y0, 4 + 2 * out + flare), mat)


def foot(r, side, mat, sole=None, out=0.45, h=3.0):
    part = 'right_leg' if side < 0 else 'left_leg'
    x0 = -3.9 if side < 0 else -0.1
    r.cube(part, (x0 - out, 24 - h, -2 - out), (4 + 2 * out, h, 4 + 2 * out), mat)
    if sole:
        r.cube(part, (x0 - out - 0.1, 23.6, -2 - out - 0.6), (4 + 2 * out + 0.2, 0.6, 4 + 2 * out + 0.9), sole)


# ---- the sets ---------------------------------------------------------------------------
def shihakusho():
    pcs = {}
    r = piece_rig('shihakusho_hachimaki')
    head_band(r, -5.6, 1.3, 'cloth_white')
    r.cube('head', (-1.2, -5.8, 4.3), (2.4, 1.8, 0.8), 'cloth_white')            # knot
    r.cube('head', (-1.0, -4.4, 4.6), (0.8, 3.6, 0.3), 'cloth_white')            # tails
    r.cube('head', (0.3, -4.6, 4.6), (0.8, 3.0, 0.3), 'cloth_white')
    pcs['helmet'] = r
    r = piece_rig('shihakusho_kosode')
    torso(r, 'cloth_black')
    r.cube('body', (-2.6, -0.5, -2.75), (1.4, 5.0, 0.4), 'cloth_white')         # white under-kimono V
    r.cube('body', (1.2, -0.5, -2.75), (1.4, 5.0, 0.4), 'cloth_white')
    r.cube('body', (-1.2, 4.0, -2.75), (2.4, 1.0, 0.4), 'cloth_white')
    r.cube('body', (-4.6, 8.4, -2.6), (9.2, 1.8, 5.2), 'cloth_white')            # obi sash
    for s in (-1, 1):
        sleeve(r, s, 'cloth_black', y1=7, flare=0.9)
    pcs['chestplate'] = r
    r = piece_rig('shihakusho_hakama')
    r.cube('body', (-4.5, 9.5, -2.5), (9, 3.0, 5), 'cloth_black')
    for s in (-1, 1):
        leg(r, s, 'cloth_black', y1=21.5, flare=1.6)
    pcs['leggings'] = r
    r = piece_rig('shihakusho_waraji')
    for s in (-1, 1):
        foot(r, s, 'cloth_white', 'rope', h=2.6)
        part = 'right_leg' if s < 0 else 'left_leg'
        r.cube(part, (-1.9 * -s - 0.3 if s < 0 else 1.6, 23.0, -2.8), (0.6, 0.6, 2), 'rope')   # thong strap
    pcs['boots'] = r
    return dict(id='shihakusho', name='Shihakusho (Soul Reaper Uniform)', bonus=[('minecraft:speed', 0), ('minecraft:jump_boost', 0)],
                rarity='uncommon', defense=[2, 5, 4, 2], pieces=pcs)


def captain():
    pcs = {}
    r = piece_rig('captain_haori')
    torso(r, 'cloth_black', out=0.3)
    # haori: white over-coat, open at the front, its tail falling to the knees
    r.cube('body', (-4.8, -0.8, 2.0), (9.6, 19.5, 0.8), 'cloth_white')         # back panel
    r.cube('body', (-4.8, -0.8, -2.8), (3.0, 12.6, 4.8), 'cloth_white')        # right front + side
    r.cube('body', (1.8, -0.8, -2.8), (3.0, 12.6, 4.8), 'cloth_white')
    r.cube('body', (-4.9, 11.8, -2.9), (3.2, 6.8, 0.6), 'cloth_white')         # front skirts
    r.cube('body', (1.7, 11.8, -2.9), (3.2, 6.8, 0.6), 'cloth_white')
    r.cube('body', (-4.9, 17.6, -2.95), (9.8, 0.9, 5.7), 'lacquer_black')      # dark hem diamonds
    r.cube('body', (-1.6, 2.0, 2.75), (3.2, 4.0, 0.2), 'lacquer_black')        # division number
    r.cube('body', (-0.9, 2.6, 2.8), (1.8, 2.8, 0.2), 'cloth_white')
    for s in (-1, 1):
        sleeve(r, s, 'cloth_white', out=0.7, y1=5, flare=0.6)
    pcs['chestplate'] = r
    r = piece_rig('captain_hakama')
    r.cube('body', (-4.5, 9.5, -2.5), (9, 3.0, 5), 'cloth_black')
    for s in (-1, 1):
        leg(r, s, 'cloth_black', y1=21.5, flare=1.8)
    pcs['leggings'] = r
    r = piece_rig('captain_tabi')
    for s in (-1, 1):
        foot(r, s, 'cloth_white', 'wood', h=3.2)
    pcs['boots'] = r
    return dict(id='captain_haori', name="Captain's Haori", bonus=[('minecraft:strength', 0), ('minecraft:resistance', 0), ('minecraft:health_boost', 0)],
                rarity='epic', defense=[3, 8, 6, 3], pieces=pcs)


def kuchiki():
    pcs = {}
    r = piece_rig('kenseikan')
    for y in (-7.6, -6.4, -5.2):                                                # white hair-pieces
        r.cube('head', (-4.6, y, -1.2), (1.0, 0.7, 3.4), 'cloth_white')
        r.cube('head', (3.6, y, -1.2), (1.0, 0.7, 3.4), 'cloth_white')
    r.cube('head', (-4.5, -7.9, -0.6), (9, 0.4, 0.4), 'cloth_white')
    pcs['helmet'] = r
    r = piece_rig('ginpaku_kazaharu')
    r.cube('body', (-4.8, -1.2, -2.9), (9.6, 2.4, 5.8), 'tassel_white')         # silk wrapped around the neck
    r.cube('body', (-4.4, 1.2, 2.4), (8.8, 14, 0.5), 'cloth_white')            # long trailing scarf
    r.cube('body', (-3.6, 1.0, -2.95), (2.4, 9.0, 0.4), 'cloth_white')
    torso(r, 'cloth_black', out=0.3)
    for s in (-1, 1):
        sleeve(r, s, 'cloth_white', out=0.6, y1=5)
    pcs['chestplate'] = r
    return dict(id='kuchiki_noble', name='Kuchiki Clan Heirlooms', bonus=[('minecraft:speed', 1), ('minecraft:strength', 0)],
                rarity='epic', defense=[3, 7, 0, 0], pieces=pcs)


def tensa():
    pcs = {}
    r = piece_rig('ichigo_hollow_mask')
    r.cube('head', (-4.4, -8.2, -4.6), (8.8, 8.4, 1.0), 'bone')                # face plate
    r.cube('head', (-3.2, -5.4, -4.75), (2.0, 1.0, 0.3), 'hollow_black')       # eye slits
    r.cube('head', (1.2, -5.4, -4.75), (2.0, 1.0, 0.3), 'hollow_black')
    r.cube('head', (-2.6, -8.0, -4.8), (0.8, 7.0, 0.3), 'mask_stripe')         # red streaks
    r.cube('head', (1.8, -8.0, -4.8), (0.8, 7.0, 0.3), 'mask_stripe')
    for k in range(5):
        r.cube('head', (-2.4 + k * 1.0, -1.4, -4.8), (0.5, 1.2, 0.3), 'teeth')
    r.cube('head', (-4.4, -8.2, -4.2), (8.8, 1.0, 8.6), 'bone')
    pcs['helmet'] = r
    r = piece_rig('tensa_coat')
    torso(r, 'cloth_black', out=0.35)
    r.cube('body', (-1.4, -0.4, -2.75), (2.8, 6.0, 0.3), 'cloth_red')          # red inner lining
    r.cube('body', (-4.6, 0.2, 2.1), (9.2, 22.0, 0.6), 'cloth_black')         # long coat tail to the ankles
    for k in range(5):                                                         # tattered hem
        r.cube('body', (-4.6 + k * 1.9, 21.6, 2.0), (1.6, 1.6 + (k % 2) * 1.4, 0.6), 'cloth_black')
    r.cube('body', (-4.6, 0.2, 2.65), (9.2, 22.0, 0.2), 'cloth_red')
    r.cube('body', (-4.6, 8.6, -2.6), (9.2, 1.0, 5.2), 'lacquer_black')
    for s in (-1, 1):
        sleeve(r, s, 'cloth_black', out=0.45, y1=9)
        part = 'right_arm' if s < 0 else 'left_arm'
        r.cube(part, ((-8 if s < 0 else 4) - 0.6, 6.8, -2.6), (5.2, 1.0, 5.2), 'cloth_red')
    pcs['chestplate'] = r
    r = piece_rig('tensa_trousers')
    for s in (-1, 1):
        leg(r, s, 'cloth_black', out=0.35, y1=22)
    pcs['leggings'] = r
    r = piece_rig('tensa_boots')
    for s in (-1, 1):
        foot(r, s, 'lacquer_black', 'iron', h=3.4)
    pcs['boots'] = r
    return dict(id='tensa_zangetsu', name='Tensa Zangetsu Bankai Coat', bonus=[('minecraft:speed', 2), ('minecraft:strength', 1)],
                rarity='epic', defense=[3, 8, 6, 3], pieces=pcs)


def arrancar():
    pcs = {}
    r = piece_rig('arrancar_mask_fragment')
    r.cube('head', (-4.7, -2.6, -4.6), (4.2, 2.8, 5.0), 'bone')               # jaw fragment on the right cheek
    for k in range(4):
        r.cube('head', (-4.4 + k * 1.0, -0.2, -4.8), (0.5, 1.2, 0.4), 'teeth')
    pcs['helmet'] = r
    r = piece_rig('arrancar_jacket')
    torso(r, 'cloth_white', out=0.35)
    r.cube('body', (-4.7, -2.4, -2.7), (9.4, 2.6, 5.4), 'cloth_white')        # high collar
    r.cube('body', (-1.0, 0.0, -2.8), (2.0, 7.0, 0.2), 'hollow_black')        # open front shadow
    r.cube('body', (-4.6, 8.4, -2.6), (9.2, 1.6, 5.2), 'lacquer_black')       # black sash
    for s in (-1, 1):
        sleeve(r, s, 'cloth_white', out=0.4, y1=9)
        part = 'right_arm' if s < 0 else 'left_arm'
        r.cube(part, ((-8 if s < 0 else 4) - 0.5, 7.8, -2.5), (5.0, 1.2, 5.0), 'lacquer_black')
    pcs['chestplate'] = r
    r = piece_rig('arrancar_hakama')
    for s in (-1, 1):
        leg(r, s, 'cloth_white', y1=21.5, flare=1.4)
    pcs['leggings'] = r
    r = piece_rig('arrancar_sandals')
    for s in (-1, 1):
        foot(r, s, 'lacquer_black', 'lacquer_black', h=2.6)
    pcs['boots'] = r
    return dict(id='arrancar_uniform', name='Arrancar Uniform', bonus=[('minecraft:strength', 0), ('minecraft:night_vision', 0)],
                rarity='rare', defense=[2, 6, 5, 2], pieces=pcs)


def sternritter():
    pcs = {}
    r = piece_rig('sternritter_cap')
    r.cube('head', (-4.5, -9.2, -4.5), (9, 2.4, 9), 'cloth_white')            # peaked cap
    r.cube('head', (-4.6, -7.2, -4.6), (9.2, 0.8, 9.2), 'lacquer_black')
    r.cube('head', (-4.0, -7.0, -6.6), (8, 0.5, 2.4), 'lacquer_black')        # visor
    r.cube('head', (-0.8, -8.8, -4.75), (1.6, 1.6, 0.3), 'quincy_blue')       # Wandenreich star
    pcs['helmet'] = r
    r = piece_rig('sternritter_mantle')
    torso(r, 'cloth_white', out=0.35)
    r.cube('body', (-4.8, -1.4, -2.9), (9.6, 2.0, 5.8), 'cloth_white')        # folded hood
    r.cube('body', (-5.4, -0.4, 2.2), (10.8, 21.0, 0.6), 'cloth_white')       # cape to the ankles
    r.cube('body', (-1.2, 2.0, -2.75), (2.4, 2.4, 0.3), 'quincy_blue')        # emblem
    r.cube('body', (-4.6, 9.0, -2.6), (9.2, 1.0, 5.2), 'lacquer_black')
    for s in (-1, 1):
        sleeve(r, s, 'cloth_white', out=0.4, y1=9)
    pcs['chestplate'] = r
    r = piece_rig('sternritter_trousers')
    for s in (-1, 1):
        leg(r, s, 'cloth_white', out=0.35, y1=21)
    pcs['leggings'] = r
    r = piece_rig('sternritter_boots')
    for s in (-1, 1):
        foot(r, s, 'cloth_white', 'lacquer_black', h=4.2)
    pcs['boots'] = r
    return dict(id='sternritter', name='Sternritter Uniform', bonus=[('minecraft:resistance', 0), ('minecraft:speed', 0), ('minecraft:health_boost', 0)],
                rarity='epic', defense=[3, 8, 6, 3], pieces=pcs)


def quincy():
    pcs = {}
    r = piece_rig('quincy_spectacles')
    r.cube('head', (-3.4, -5.0, -4.5), (2.6, 1.6, 0.3), 'quincy_silver')
    r.cube('head', (0.8, -5.0, -4.5), (2.6, 1.6, 0.3), 'quincy_silver')
    r.cube('head', (-3.0, -4.8, -4.6), (1.8, 1.2, 0.2), 'ice')
    r.cube('head', (1.2, -4.8, -4.6), (1.8, 1.2, 0.2), 'ice')
    r.cube('head', (-0.8, -4.6, -4.5), (1.6, 0.4, 0.3), 'quincy_silver')
    r.cube('head', (-4.4, -4.6, -4.4), (0.4, 0.4, 5), 'quincy_silver')
    r.cube('head', (4.0, -4.6, -4.4), (0.4, 0.4, 5), 'quincy_silver')
    pcs['helmet'] = r
    r = piece_rig('quincy_cape')
    torso(r, 'cloth_white', out=0.35)
    r.cube('body', (-0.6, 1.4, -2.75), (1.2, 7.0, 0.3), 'quincy_blue')         # blue Quincy cross
    r.cube('body', (-2.6, 3.4, -2.75), (5.2, 1.2, 0.3), 'quincy_blue')
    r.cube('body', (-5.0, -0.6, 2.1), (10, 15.0, 0.6), 'cloth_white')         # short cape
    r.cube('body', (-5.0, 14.2, 2.1), (10, 0.6, 0.65), 'quincy_blue')
    for s in (-1, 1):
        sleeve(r, s, 'cloth_white', out=0.4, y1=10)
    pcs['chestplate'] = r
    r = piece_rig('quincy_trousers')
    for s in (-1, 1):
        leg(r, s, 'cloth_white', out=0.35, y1=21)
    pcs['leggings'] = r
    r = piece_rig('quincy_shoes')
    for s in (-1, 1):
        foot(r, s, 'cloth_white', 'quincy_blue', h=2.8)
    pcs['boots'] = r
    return dict(id='quincy_cloak', name='Quincy Uniform', bonus=[('minecraft:speed', 0), ('minecraft:jump_boost', 1)],
                rarity='rare', defense=[2, 6, 5, 2], pieces=pcs)


def onmitsukido():
    pcs = {}
    r = piece_rig('onmitsukido_hood')
    r.cube('head', (-4.5, -8.5, -4.5), (9, 4.0, 9), 'cloth_black')            # hood over the hair
    r.cube('head', (-4.5, -3.8, -4.5), (9, 4.3, 9), 'cloth_black')            # mask over the mouth
    r.cube('head', (-4.6, -4.6, 1.0), (9.2, 0.8, 3.6), 'cloth_black')
    pcs['helmet'] = r
    r = piece_rig('onmitsukido_uniform')
    r.cube('body', (-4.4, 3.0, -2.4), (8.8, 9.0, 4.8), 'cloth_black')         # backless, sleeveless top
    r.cube('body', (-4.6, 8.6, -2.6), (9.2, 1.4, 5.2), 'cloth_red')           # sash
    r.cube('body', (2.0, 9.8, -2.7), (1.0, 4.0, 0.3), 'cloth_red')            # sash tail
    for s in (-1, 1):
        part = 'right_arm' if s < 0 else 'left_arm'
        r.cube(part, ((-8 if s < 0 else 4) - 0.4, 3.6, -2.4), (4.8, 6.0, 4.8), 'cloth_black')  # arm wraps
    pcs['chestplate'] = r
    r = piece_rig('onmitsukido_leggings')
    for s in (-1, 1):
        leg(r, s, 'cloth_black', out=0.3, y1=22)
    pcs['leggings'] = r
    r = piece_rig('onmitsukido_tabi')
    for s in (-1, 1):
        foot(r, s, 'cloth_black', 'lacquer_black', h=2.4)
    pcs['boots'] = r
    return dict(id='onmitsukido', name='Onmitsukido Stealth Force', bonus=[('minecraft:speed', 1), ('minecraft:invisibility', 0)],
                rarity='rare', defense=[2, 5, 4, 2], pieces=pcs)


def urahara():
    pcs = {}
    r = piece_rig('urahara_hat')
    r.cube('head', (-4.6, -10.2, -4.6), (9.2, 3.0, 9.2), 'green_steel')       # bucket hat
    r.cube('head', (-6.0, -7.4, -6.0), (12, 0.7, 12), 'green_steel')          # wide brim
    for k in range(4):
        r.cube('head', (-4.7, -9.8 + k * 0.7, -4.7), (9.4, 0.3, 9.4), 'cloth_white')   # white stripes
    pcs['helmet'] = r
    r = piece_rig('urahara_coat')
    torso(r, 'lacquer_green', out=0.3)
    r.cube('body', (-4.8, -0.6, 2.0), (9.6, 19.0, 0.7), 'lacquer_black')      # dark haori back
    r.cube('body', (-4.8, -0.6, -2.8), (2.6, 12.6, 4.8), 'lacquer_black')
    r.cube('body', (2.2, -0.6, -2.8), (2.6, 12.6, 4.8), 'lacquer_black')
    for k in range(5):                                                         # white diamond hem
        r.cube('body', (-4.6 + k * 1.9, 17.0, 2.65), (1.2, 1.2, 0.2), 'cloth_white')
    for s in (-1, 1):
        sleeve(r, s, 'lacquer_black', out=0.6, y1=8, flare=0.5)
    pcs['chestplate'] = r
    r = piece_rig('urahara_pants')
    for s in (-1, 1):
        leg(r, s, 'lacquer_green', out=0.35, y1=22)
    pcs['leggings'] = r
    r = piece_rig('urahara_geta')
    for s in (-1, 1):
        part = 'right_leg' if s < 0 else 'left_leg'
        x0 = -3.9 if s < 0 else -0.1
        r.cube(part, (x0 - 0.3, 23.2, -2.8), (4.6, 0.8, 5.6), 'wood')         # wooden clog
        r.cube(part, (x0 + 0.2, 24.0, -2.2), (3.6, 1.2, 0.8), 'wood_dark')    # teeth
        r.cube(part, (x0 + 0.2, 24.0, 1.0), (3.6, 1.2, 0.8), 'wood_dark')
        r.cube(part, (x0 + 1.6, 22.2, -2.6), (0.8, 1.0, 1.8), 'cloth_red')
    pcs['boots'] = r
    return dict(id='urahara_shop', name="Urahara Shop Keeper's Garb", bonus=[('minecraft:luck', 1), ('minecraft:speed', 0)],
                rarity='rare', defense=[2, 6, 5, 2], pieces=pcs)


def zaraki():
    pcs = {}
    r = piece_rig('zaraki_bells')
    r.cube('head', (-4.4, -8.8, -4.4), (8.8, 2.2, 8.8), 'hollow_black')
    for k in range(11):                                                        # spikes, each tipped with a bell
        a = k * 2 * math.pi / 11
        x, z = 3.6 * math.cos(a), 3.6 * math.sin(a)
        r.cube('head', (x - 0.4, -11.2, z - 0.4), (0.8, 2.6, 0.8), 'hollow_black')
        r.cube('head', (x - 0.45, -12.0, z - 0.45), (0.9, 0.9, 0.9), 'gold')
    r.cube('head', (0.4, -5.6, -4.5), (3.0, 2.6, 0.4), 'lacquer_black')       # eyepatch
    r.cube('head', (-4.5, -5.2, -4.45), (9, 0.5, 9), 'lacquer_black')
    pcs['helmet'] = r
    r = piece_rig('zaraki_haori')
    torso(r, 'cloth_black', out=0.3)
    r.cube('body', (-4.8, -0.8, 2.0), (9.6, 18.0, 0.8), 'cloth_white')        # sleeveless, tattered haori
    r.cube('body', (-4.8, -0.8, -2.8), (2.8, 12.0, 4.8), 'cloth_white')
    r.cube('body', (2.0, -0.8, -2.8), (2.8, 12.0, 4.8), 'cloth_white')
    for k in range(6):
        r.cube('body', (-4.8 + k * 1.6, 17.2, 2.0), (1.2, 1.0 + (k % 3) * 1.2, 0.8), 'cloth_white')
    for k in range(3):                                                         # cuts in the cloth
        r.cube('body', (-3.6 + k * 2.6, 6 + k * 3, 2.75), (1.4, 0.4, 0.2), 'blood')
    pcs['chestplate'] = r
    r = piece_rig('zaraki_hakama')
    for s in (-1, 1):
        leg(r, s, 'cloth_black', y1=21.5, flare=1.6)
    pcs['leggings'] = r
    return dict(id='zaraki_kenpachi', name="Kenpachi's Battle Dress", bonus=[('minecraft:strength', 2), ('minecraft:haste', 0)],
                rarity='epic', defense=[3, 7, 6, 0], pieces=pcs)


def vasto():
    pcs = {}
    r = piece_rig('vasto_lorde_mask')
    r.cube('head', (-4.5, -8.4, -4.5), (9, 8.6, 9), 'bone')
    r.cube('head', (-3.0, -5.4, -4.65), (1.8, 1.4, 0.3), 'eye_yellow')
    r.cube('head', (1.2, -5.4, -4.65), (1.8, 1.4, 0.3), 'eye_yellow')
    r.cube('head', (-2.4, -4.2, -4.7), (0.6, 4.0, 0.3), 'mask_stripe')
    r.cube('head', (1.8, -4.2, -4.7), (0.6, 4.0, 0.3), 'mask_stripe')
    for s in (-1, 1):                                                          # forward-sweeping horns
        r.cube('head', (s * 4.6 - 0.8, -11.6, -1.6), (1.6, 4.0, 1.6), 'bone_dark')
        r.cube('head', (s * 4.6 - 0.6, -12.6, -5.6), (1.2, 1.2, 4.6), 'bone_dark')
    r.cube('head', (-4.6, -7.6, 4.4), (9.2, 18.0, 1.4), 'fur_orange')        # long mane
    pcs['helmet'] = r
    r = piece_rig('vasto_lorde_carapace')
    torso(r, 'bone', out=0.4)
    r.cube('body', (-1.5, 3.0, -2.75), (3.0, 3.0, 0.4), 'hollow_black')       # Hollow hole
    r.cube('body', (-4.9, -1.6, -2.9), (9.8, 2.2, 5.8), 'fur_black')          # fur collar
    for s in (-1, 1):
        sleeve(r, s, 'bone', out=0.4, y1=10)
        part = 'right_arm' if s < 0 else 'left_arm'
        r.cube(part, ((-8 if s < 0 else 4) - 0.7, 6.0, -2.7), (5.4, 4.6, 5.4), 'fur_black')
    pcs['chestplate'] = r
    r = piece_rig('vasto_lorde_legs')
    for s in (-1, 1):
        leg(r, s, 'bone', out=0.4, y1=20)
    pcs['leggings'] = r
    r = piece_rig('vasto_lorde_claws')
    for s in (-1, 1):
        foot(r, s, 'fur_black', None, h=4.0)
        part = 'right_leg' if s < 0 else 'left_leg'
        x0 = -3.9 if s < 0 else -0.1
        for k in range(3):
            r.cube(part, (x0 + 0.3 + k * 1.3, 23.2, -3.4), (0.7, 0.8, 1.4), 'claw')
    pcs['boots'] = r
    return dict(id='vasto_lorde_form', name='Vasto Lorde Form', bonus=[('minecraft:strength', 2), ('minecraft:speed', 2), ('minecraft:regeneration', 0)],
                rarity='epic', defense=[4, 9, 7, 4], pieces=pcs)


def visored():
    pcs = {}
    r = piece_rig('visored_mask')
    r.cube('head', (-4.4, -8.0, -4.7), (8.8, 8.2, 0.9), 'bone')
    r.cube('head', (-3.4, -5.6, -4.85), (2.2, 1.2, 0.3), 'hollow_black')
    r.cube('head', (1.2, -5.6, -4.85), (2.2, 1.2, 0.3), 'hollow_black')
    r.cube('head', (-3.8, -1.6, -4.85), (7.6, 0.8, 0.3), 'teeth')
    r.cube('head', (-0.4, -8.0, -4.85), (0.8, 5.0, 0.3), 'mask_stripe')
    pcs['helmet'] = r
    return dict(id='visored', name='Visored Hollow Mask', bonus=[('minecraft:strength', 1)], rarity='rare', defense=[3, 0, 0, 0], pieces=pcs)


SETS = [shihakusho, captain, kuchiki, tensa, arrancar, sternritter, quincy, onmitsukido, urahara, zaraki, vasto, visored]


# ---- signature masks: every Visored's Hollow mask and every Espada's mask remnant ----------
FRONT = -4.7   # z of a mask face plate in front of the head


def _eyes(r, y, mat='hollow_black', w=2.0, h=1.2, gap=1.2):
    r.cube('head', (-gap - w, y, FRONT - 0.15), (w, h, 0.3), mat)
    r.cube('head', (gap, y, FRONT - 0.15), (w, h, 0.3), mat)


def _plate(r, y0=-8.0, h=8.2, w=8.8, mat='bone'):
    r.cube('head', (-w / 2, y0, FRONT), (w, h, 0.9), mat)


def _mask_set(sid, name, build, bonus, rarity='rare', defense=(3, 0, 0, 0)):
    def make():
        r = piece_rig(sid)
        build(r)
        return dict(id=sid, name=name, bonus=bonus, rarity=rarity, defense=list(defense), pieces={'helmet': r})
    make.__name__ = sid
    return make


def _shinji(r):      # pharaoh-like mask, long hollow face with a wide toothed grin
    _plate(r, -8.6, 9.6); _eyes(r, -5.4, w=2.2, h=1.6)
    for k in range(7):
        r.cube('head', (-3.6 + k * 1.05, -1.0, FRONT - 0.15), (0.6, 1.2, 0.3), 'teeth')
    r.cube('head', (-4.6, -8.6, FRONT + 0.6), (0.8, 6, 4.5), 'bone'); r.cube('head', (3.8, -8.6, FRONT + 0.6), (0.8, 6, 4.5), 'bone')


def _hiyori(r):      # samurai-helmet style mask with a horn in the centre
    _plate(r, -8.2, 6.8); _eyes(r, -5.2, 'hollow_black', 2.2, 1.0)
    r.cube('head', (-0.5, -11.5, FRONT + 0.2), (1.0, 3.6, 1.0), 'bone')
    r.cube('head', (-4.8, -8.6, -4.8), (9.6, 1.0, 9.6), 'bone')
    r.cube('head', (-0.3, -8.2, FRONT - 0.2), (0.6, 6.6, 0.3), 'cloth_red')


def _love(r):        # oni-like mask with two curved horns
    _plate(r); _eyes(r, -5.6, 'eye_yellow', 2.0, 1.2)
    for s in (-1, 1):
        r.cube('head', (s * 3.2 - 0.6, -10.0, FRONT + 0.4), (1.2, 2.4, 1.2), 'bone')
        r.cube('head', (s * 3.9 - 0.5, -11.6, FRONT + 0.6), (1.0, 1.8, 1.0), 'bone')
    r.cube('head', (-3.6, -1.6, FRONT - 0.15), (7.2, 0.9, 0.3), 'teeth')


def _rose(r):        # knight-helm mask with a raised crest
    _plate(r); r.cube('head', (-3.6, -5.6, FRONT - 0.15), (7.2, 0.8, 0.3), 'hollow_black')
    r.cube('head', (-0.5, -10.2, -3.5), (1.0, 2.4, 7.0), 'bone')
    for k in range(4):
        r.cube('head', (-3 + k * 2, -2.6, FRONT - 0.15), (0.4, 2.2, 0.3), 'hollow_black')


def _kensei(r):      # jaw-heavy mask with vertical stripes, like a hockey mask
    _plate(r); _eyes(r, -5.4, 'hollow_black', 1.8, 1.4)
    for x in (-3.2, -1.9, 1.5, 2.8):
        r.cube('head', (x, -3.2, FRONT - 0.15), (0.4, 2.4, 0.3), 'hollow_black')


def _mashiro(r):     # insect / bug mask with big round eyes and antennae
    _plate(r); _eyes(r, -5.8, 'hollow_green', 2.8, 2.4, 0.6)
    for s in (-1, 1):
        r.cube('head', (s * 1.5 - 0.3, -11.0, FRONT + 0.4), (0.6, 3.0, 0.6), 'bone')
    r.cube('head', (-1.0, -2.6, FRONT - 0.15), (2.0, 1.2, 0.3), 'hollow_black')


def _lisa(r):        # goggled mask with a single horn and a long nose ridge
    _plate(r); r.cube('head', (-4.0, -6.2, FRONT - 0.3), (8.0, 2.0, 0.5), 'hollow_black')
    r.cube('head', (-0.4, -10.6, FRONT + 0.3), (0.8, 2.8, 0.8), 'bone')
    r.cube('head', (-0.5, -4.2, FRONT - 0.6), (1.0, 2.6, 0.6), 'bone')


def _hachigen(r):    # rounded, protective dome mask with a stripe band
    _plate(r, -8.4, 8.6, 9.2); _eyes(r, -5.4, 'hollow_black', 1.6, 1.0, 1.4)
    r.cube('head', (-4.7, -4.0, FRONT - 0.15), (9.4, 0.8, 0.3), 'mask_stripe')
    r.cube('head', (-4.8, -8.8, -4.8), (9.6, 1.0, 9.6), 'bone')


def _ichigo_visored(r):
    _plate(r); _eyes(r, -5.4, 'hollow_black', 2.2, 1.4)
    for x in (-3.0, 2.2):
        r.cube('head', (x, -8.0, FRONT - 0.15), (0.8, 7.2, 0.3), 'mask_stripe')
    r.cube('head', (-3.6, -1.4, FRONT - 0.15), (7.2, 0.9, 0.3), 'teeth')


VISORED_MASKS = [
    _mask_set('shinji_hirako_mask', "Shinji Hirako's Hollow Mask", _shinji, [('minecraft:strength', 1)]),
    _mask_set('hiyori_sarugaki_mask', "Hiyori Sarugaki's Hollow Mask", _hiyori, [('minecraft:speed', 1)]),
    _mask_set('love_aikawa_mask', "Love Aikawa's Hollow Mask", _love, [('minecraft:strength', 1)]),
    _mask_set('rojuro_otoribashi_mask', "Rōjūrō Ōtoribashi's Hollow Mask", _rose, [('minecraft:night_vision', 0)]),
    _mask_set('kensei_muguruma_mask', "Kensei Muguruma's Hollow Mask", _kensei, [('minecraft:strength', 1)]),
    _mask_set('mashiro_kuna_mask', "Mashiro Kuna's Hollow Mask", _mashiro, [('minecraft:jump_boost', 1)]),
    _mask_set('lisa_yadomaru_mask', "Lisa Yadōmaru's Hollow Mask", _lisa, [('minecraft:speed', 1)]),
    _mask_set('hachigen_ushoda_mask', "Hachigen Ushōda's Hollow Mask", _hachigen, [('minecraft:resistance', 1)]),
    _mask_set('ichigo_visored_mask', "Ichigo's Visored Mask", _ichigo_visored, [('minecraft:strength', 1), ('minecraft:speed', 0)], 'epic'),
]


# Espada mask remnants: what is left of each Espada's Hollow mask after becoming an Arrancar.
def _starrk(r):      # broken lower jaw at the throat
    r.cube('head', (-3.6, -1.2, FRONT + 0.4), (7.2, 1.8, 2.2), 'bone')
    for k in range(5):
        r.cube('head', (-3.0 + k * 1.4, -1.6, FRONT + 0.3), (0.5, 0.6, 0.4), 'teeth')


def _barragan(r):    # bone crown
    r.cube('head', (-4.6, -9.4, -4.6), (9.2, 1.6, 9.2), 'bone')
    for x in (-4.0, -1.8, 0.6, 2.8):
        r.cube('head', (x, -11.0, -4.7), (1.2, 1.8, 0.6), 'bone')


def _harribel(r):    # lower-face jaw guard with shark teeth
    r.cube('head', (-4.6, -4.0, FRONT), (9.2, 4.4, 0.9), 'bone')
    r.cube('head', (-4.6, -0.6, -4.6), (9.2, 1.6, 6.0), 'bone')
    for k in range(6):
        r.cube('head', (-3.6 + k * 1.3, -4.4, FRONT - 0.15), (0.6, 1.2, 0.3), 'teeth')


def _ulquiorra(r):   # broken half helmet on the left of the head with one horn; green tear lines under both eyes
    r.cube('head', (-0.4, -9.0, -4.7), (5.1, 1.8, 9.4), 'bone')                 # left half of the helmet only
    r.cube('head', (-1.6, -8.8, -4.6), (1.4, 1.0, 5.0), 'bone')                 # broken edge stepping over the crown
    r.cube('head', (4.1, -8.8, -4.6), (0.7, 4.0, 7.0), 'bone')                  # down over the left temple
    r.cube('head', (-0.2, -7.4, -4.8), (4.6, 1.0, 0.4), 'bone')                 # brow rim
    r.cube('head', (2.4, -11.2, -2.2), (1.4, 2.4, 1.4), 'bone'); r.cube('head', (2.7, -12.8, -1.6), (0.9, 1.8, 0.9), 'bone')
    r.cube('head', (2.9, -13.8, -0.9), (0.6, 1.0, 0.6), 'bone')                 # horn curving back
    r.cube('head', (-2.9, -4.6, -4.25), (0.5, 4.2, 0.3), 'jade'); r.cube('head', (2.4, -4.6, -4.25), (0.5, 4.2, 0.3), 'jade')


def _nnoitra(r):     # eyepatch over the left eye (his Hollow hole) and a bone ridge with teeth across the forehead
    r.cube('head', (1.2, -6.2, FRONT), (3.4, 2.6, 0.7), 'cloth_black')
    r.cube('head', (-4.6, -6.0, -4.5), (5.8, 0.5, 0.3), 'cloth_black')         # strap across the brow
    r.cube('head', (4.3, -6.0, -4.5), (0.4, 0.5, 8.9), 'cloth_black'); r.cube('head', (-4.7, -6.0, -4.5), (0.4, 0.5, 8.9), 'cloth_black')
    r.cube('head', (-4.6, -6.0, 4.3), (9.2, 0.5, 0.4), 'cloth_black')
    r.cube('head', (-4.6, -8.8, -4.6), (9.2, 1.4, 9.2), 'bone')
    for k in range(6):
        r.cube('head', (-3.8 + k * 1.4, -7.6, FRONT - 0.15), (0.5, 0.8, 0.3), 'teeth')


def _grimmjow(r):    # right-side jaw fragment along the cheek
    r.cube('head', (-4.8, -3.6, FRONT), (4.6, 3.8, 0.9), 'bone')
    r.cube('head', (-4.8, -3.6, -4.4), (0.8, 3.8, 5.0), 'bone')
    for k in range(3):
        r.cube('head', (-4.4 + k * 1.4, -0.4, FRONT - 0.15), (0.6, 0.9, 0.3), 'teeth')
    r.cube('head', (-2.4, -6.2, FRONT - 0.1), (1.6, 0.4, 0.2), 'fur_blue')


def _zommari(r):     # helmet-like crown with spiked ridges
    r.cube('head', (-4.6, -9.0, -4.6), (9.2, 2.2, 9.2), 'bone')
    for z in (-3.6, -1.2, 1.2, 3.6):
        r.cube('head', (-0.4, -10.4, z - 0.4), (0.8, 1.6, 0.8), 'bone')


def _szayel(r):      # mask fragment shaped like glasses
    r.cube('head', (-4.0, -5.8, FRONT - 0.1), (3.2, 2.0, 0.3), 'bone'); r.cube('head', (0.8, -5.8, FRONT - 0.1), (3.2, 2.0, 0.3), 'bone')
    r.cube('head', (-3.4, -5.3, FRONT - 0.25), (2.0, 1.0, 0.3), 'ice'); r.cube('head', (1.4, -5.3, FRONT - 0.25), (2.0, 1.0, 0.3), 'ice')
    r.cube('head', (-0.8, -5.4, FRONT - 0.1), (1.6, 0.5, 0.3), 'bone')


def _aaroniero(r):   # glass capsule head with two floating skull faces
    r.cube('head', (-4.6, -8.6, -4.6), (9.2, 8.8, 9.2), 'ice')
    r.cube('head', (-3.4, -7.2, FRONT + 0.6), (2.8, 3.0, 2.0), 'bone'); r.cube('head', (0.6, -4.4, FRONT + 0.6), (2.8, 3.0, 2.0), 'bone')


def _yammy(r):       # small jaw fragment on the chin
    r.cube('head', (-2.4, -1.4, FRONT), (4.8, 1.6, 2.0), 'bone')
    r.cube('head', (-2.0, -1.8, FRONT - 0.1), (0.6, 0.6, 0.3), 'teeth'); r.cube('head', (1.4, -1.8, FRONT - 0.1), (0.6, 0.6, 0.3), 'teeth')


def _nelliel(r):     # ram's-skull mask on top of the head with curling horns
    r.cube('head', (-4.0, -10.0, -4.4), (8.0, 2.4, 6.0), 'bone')
    for s in (-1, 1):
        r.cube('head', (s * 4.4 - 0.7, -9.6, -3.0), (1.4, 1.4, 3.0), 'bone')
        r.cube('head', (s * 5.2 - 0.6, -8.4, -1.2), (1.2, 2.2, 1.2), 'bone')
    r.cube('head', (-0.4, -8.0, FRONT - 0.1), (0.8, 3.0, 0.3), 'skull_red')


def _luppi(r):       # mask fragment across the left cheek
    r.cube('head', (1.6, -4.4, FRONT), (3.0, 3.4, 0.8), 'bone')
    r.cube('head', (2.2, -3.2, FRONT - 0.1), (1.8, 0.4, 0.3), 'mask_stripe')


ESPADA_MASKS = [
    _mask_set('starrk_mask_remnant', "Coyote Starrk's Mask Remnant", _starrk, [('minecraft:speed', 1)], 'epic'),
    _mask_set('barragan_crown', "Baraggan Louisenbairn's Bone Crown", _barragan, [('minecraft:resistance', 1)], 'epic'),
    _mask_set('harribel_jaw_guard', "Tier Harribel's Jaw Guard", _harribel, [('minecraft:water_breathing', 0), ('minecraft:strength', 0)], 'epic'),
    _mask_set('ulquiorra_helmet', "Ulquiorra Cifer's Horned Helmet", _ulquiorra, [('minecraft:night_vision', 0), ('minecraft:strength', 1)], 'epic'),
    _mask_set('nnoitra_eyepatch', "Nnoitra Gilga's Eyepatch and Crest", _nnoitra, [('minecraft:resistance', 1)], 'epic'),
    _mask_set('grimmjow_jaw', "Grimmjow Jaegerjaquez's Jaw Fragment", _grimmjow, [('minecraft:speed', 1), ('minecraft:strength', 0)], 'epic'),
    _mask_set('zommari_crest', "Zommari Rureaux's Crest", _zommari, [('minecraft:slow_falling', 0)]),
    _mask_set('szayelaporro_glasses', "Szayelaporro Granz's Mask Glasses", _szayel, [('minecraft:night_vision', 0)]),
    _mask_set('aaroniero_capsule', "Aaroniero Arruruerie's Glass Capsule", _aaroniero, [('minecraft:water_breathing', 0)]),
    _mask_set('yammy_jaw', "Yammy Llargo's Jaw Fragment", _yammy, [('minecraft:strength', 1)]),
    _mask_set('nelliel_skull', "Nelliel Tu Odelschwanck's Ram Skull", _nelliel, [('minecraft:regeneration', 0), ('minecraft:speed', 0)], 'epic'),
    _mask_set('luppi_fragment', "Luppi Antenor's Mask Fragment", _luppi, [('minecraft:speed', 0)]),
]

SETS = SETS + VISORED_MASKS + ESPADA_MASKS
