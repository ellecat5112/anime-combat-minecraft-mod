"""Every hand-modelled DC weapon, stage by stage, plus a procedural builder for every other weapon of the wiki.

Each weapon is one item that evolves with its wielder. A stage's builder draws its 3D model with the
Bleach modelling kit (x across the blade, y along the weapon from the butt, z through its thickness):
the Batarang, Wonder Woman's Sword of Athena and the Godkiller, Aquaman's Trident of Neptune becoming
the Trident of Poseidon, Hawkman's Nth Metal mace, Green Arrow's bow, Steel's hammer, the Joker's
crowbar, Harley's mallet, Deathstroke's sword, Captain Cold's cold gun, Steppenwolf's electro-axe,
the Mega-Rod, Lobo's chain hook, Nekron's scythe, the Cosmic Staff, Lantern rings and Kryptonite.
"""
import math
from kit import Model


# ============================================================================== building blocks
def west_hilt(m, grip=4.0, wrap='leather_brown', guard_w=4.0, guard='armor_steel', pommel='armor_steel', guard_d=1.3):
    y = m.pommel(0, pommel, 1.5, 0.9)
    m.cbox(0, y + grip / 2, 1.05, grip, 1.05, wrap)
    m.grip = y + grip / 2
    y += grip
    m.cbox(0, y + 0.4, guard_w, 0.8, guard_d, guard)
    return y + 0.8


def pole(m, length, mat='wood_dark', w=1.0, grip=6.0, start=0.0):
    m.grip = grip
    m.cbox(0, start + length / 2, w, length, w, mat)
    return start + length


def ball(m, cx, cy, r, mat, cz=0.0):
    m.cbox(cx, cy, 2 * r, 2 * r * 0.7, 2 * r * 0.7, mat, cz=cz)
    m.cbox(cx, cy, 2 * r * 0.7, 2 * r, 2 * r * 0.7, mat, cz=cz)
    m.cbox(cx, cy, 2 * r * 0.7, 2 * r * 0.7, 2 * r, mat, cz=cz)


def aura(m, y0, y1, mat, spread=1.8, seed=3, n=9, size=0.9):
    for i in range(n):
        t = i / max(1, n - 1)
        yy = y0 + (y1 - y0) * t
        x = spread * math.sin(i * 2.3 + seed) * (1 - 0.4 * t)
        z = 0.7 * math.cos(i * 1.7 + seed)
        m.cbox(x, yy, size * (1 - 0.35 * t), size * 1.6, size * 0.7 * (1 - 0.3 * t), mat, tilt=[0, 22.5, -22.5, 45][i % 4], cz=z)


def bolts(m, y0, y1, mat='speed_force', n=6, seed=1):
    for i in range(n):
        yy = y0 + (y1 - y0) * i / max(1, n - 1)
        m.cbox(1.4 * math.sin(i * 2.1 + seed), yy, 0.35, 1.6, 0.35, mat, tilt=45 if i % 2 else -45)


# ============================================================================== the Bat-family
def batarang(name='batarang', mat='bat_black', edge='bat_grey'):
    """The classic scalloped bat: wings, two ears and three scallops a side."""
    m = Model(name)
    m.grip = 3
    m.cbox(0, 3, 2.0, 3.0, 0.4, mat)
    m.cbox(0, 5.2, 1.0, 1.2, 0.4, mat)
    for s in (-1, 1):
        m.box(s * 0.25, 4.6, -0.2, s * 0.85, 6.0, 0.2, mat)       # ears
        for k in range(3):
            x0 = s * (1.0 + k * 1.6)
            m.box(x0, 2.6 - k * 0.5, -0.18, x0 + s * 1.6, 4.4 - k * 0.2, 0.18, mat)
            m.box(x0 + s * 0.4, 2.2 - k * 0.5, -0.12, x0 + s * 1.2, 2.6 - k * 0.5, 0.12, edge)
        m.box(s * 5.8, 3.2, -0.15, s * 6.6, 4.8, 0.15, edge)
    return m


def batarang_explosive():
    m = batarang('batarang_explosive')
    m.cbox(0, 3, 1.0, 1.0, 0.8, 'cyborg_red')
    return m


def escrima_sticks(name='escrima_sticks', elec=False):
    m = Model(name)
    m.grip = 3
    m.cbox(0, 6, 0.9, 12, 0.9, 'carbon')
    m.cbox(0, 1.2, 1.1, 2.4, 1.1, 'rubber_black')
    m.cbox(0, 11.6, 1.1, 0.8, 1.1, 'lantern_blue' if elec else 'chrome')
    if elec:
        bolts(m, 6, 12, 'lantern_blue', 5)
    return m


def escrima_electric():
    return escrima_sticks('escrima_electric', True)


def bo_staff():
    m = Model('bo_staff')
    pole(m, 22, 'carbon', w=0.8, grip=11)
    for y in (1, 21):
        m.cbox(0, y, 1.0, 1.4, 1.0, 'chrome')
    m.cbox(0, 11, 1.0, 3.0, 1.0, 'cloth_red')
    return m


def red_hood_pistols():
    m = Model('red_hood_pistols')
    m.grip = 2.2
    m.cbox(0, 2.2, 1.3, 4.0, 1.0, 'carbon')
    m.cbox(0.7, 4.6, 2.8, 1.6, 1.1, 'gun_black')
    m.cbox(2.0, 4.9, 0.9, 6.5, 0.9, 'gun_black')
    m.cbox(2.0, 8.4, 1.0, 0.5, 1.0, 'harley_red')
    return m


def catwoman_whip():
    m = Model('catwoman_whip')
    y = west_hilt(m, 3.5, 'leather_black', 1.6, 'chrome', 'chrome')
    for i in range(12):
        m.cbox(0.5 * math.sin(i * 0.7), y + 0.8 + i * 1.4, 0.55 - i * 0.02, 1.5, 0.55 - i * 0.02, 'leather_black')
    return m


def huntress_crossbow():
    m = Model('huntress_crossbow')
    m.grip = 3
    m.cbox(0, 4, 1.2, 8, 1.2, 'carbon')
    m.cbox(0, 8.4, 9.0, 0.8, 0.8, 'lacquer_purple')
    for s in (-1, 1):
        m.box(s * 4.5, 8, -0.3, s * 4.9, 9.2, 0.3, 'chrome')
    m.box(-4.4, 7.2, -0.08, 4.4, 7.4, 0.08, 'rope')
    m.cbox(0, 9.8, 0.3, 4.0, 0.3, 'steel')
    return m


# ============================================================================== Amazons and gods
def sword_of_athena(name='sword_of_athena', glow=False):
    """Diana's leaf-bladed Greek sword with a gold eagle guard."""
    m = Model(name)
    y = west_hilt(m, 4.0, 'leather_brown', 5.0, 'amazon_gold', 'amazon_gold')
    m.cbox(0, y - 0.2, 2.2, 0.6, 1.4, 'amazon_gold')
    m.straight(y, 17, 1.8, 0.35, 'amazon_silver', 'edge', tip=2.4, taper=0.75)
    m.cbox(0, y + 7, 2.2, 3.0, 0.4, 'amazon_silver')
    if glow:
        aura(m, y + 1, y + 16, 'lasso_gold', 1.2, n=8, size=0.7)
    return m


def godkiller():
    m = sword_of_athena('godkiller', True)
    m.cbox(0, 1.8, 1.6, 0.6, 1.6, 'amazon_red')
    return m


def lasso_of_truth():
    """The Lasso of Hestia: a coiled golden rope."""
    m = Model('lasso_of_truth')
    m.grip = 3
    for i in range(16):
        a = i * math.pi / 8
        m.cbox(3.2 * math.cos(a), 6 + 3.2 * math.sin(a), 1.4, 1.4, 1.0, 'lasso_gold', tilt=math.degrees(a))
    m.cbox(0, 2.4, 0.9, 4.0, 0.9, 'lasso_gold')
    return m


def amazon_shield():
    m = Model('amazon_shield')
    m.grip = 6
    m.cbox(0, 6, 10, 10, 0.8, 'amazon_silver')
    m.cbox(0, 6, 8.4, 11.6, 0.8, 'amazon_silver')
    m.cbox(0, 6, 4.0, 4.0, 1.2, 'amazon_gold')
    m.cbox(0, 6, 9.6, 0.8, 1.0, 'amazon_gold')
    return m


def ares_axe():
    m = Model('ares_axe')
    end = pole(m, 20, 'apokolips', w=1.2, grip=7)
    for s in (-1, 1):
        m.box(s * 0.6, end - 7, -0.3, s * 5.6, end - 1, 0.3, 'black_steel')
        m.box(s * 5.6, end - 8, -0.2, s * 6.4, end, 0.2, 'red_edge')
    m.cbox(0, end + 1.2, 1.0, 2.4, 1.0, 'black_steel')
    return m


# ============================================================================== the sea and the sky
def trident_of_neptune(name='trident_of_neptune', head='trident_gold', shaft='trident_gold', glow=None):
    m = Model(name)
    end = pole(m, 20, shaft, w=1.0, grip=7)
    m.cbox(0, end + 0.6, 6.0, 1.2, 1.4, head)
    for x in (-2.6, 0, 2.6):
        h = 6.5 if x == 0 else 5.0
        m.box(x - 0.4, end + 1.2, -0.4, x + 0.4, end + 1.2 + h, 0.4, head)
        m.box(x - 0.8 if x <= 0 else x, end + h - 0.2, -0.3, x + (0.8 if x >= 0 else 0), end + h + 0.4, 0.3, head)
    if glow:
        aura(m, end, end + 8, glow, 2.0, n=7, size=0.7)
    return m


def trident_of_poseidon():
    return trident_of_neptune('trident_of_poseidon', 'trident_steel', 'atlantean_teal', 'lantern_blue')


def ocean_master_trident():
    return trident_of_neptune('ocean_master_trident', 'atlantean_teal', 'apokolips', 'magic_purple')


def nth_metal_mace(name='nth_metal_mace', glow=False):
    m = Model(name)
    end = pole(m, 12, 'leather_brown', w=1.1, grip=4)
    ball(m, 0, end + 2.2, 2.2, 'nth_metal')
    for k in range(6):
        a = k * math.pi / 3
        m.cbox(2.4 * math.cos(a), end + 2.2, 1.2, 3.4, 0.6, 'nth_metal', tilt=math.degrees(a), cz=2.4 * math.sin(a) * 0.4)
    if glow:
        aura(m, end, end + 5, 'nth_glow', 2.4, n=6)
    return m


def nth_metal_mace_glow():
    return nth_metal_mace('nth_metal_mace_charged', True)


def green_arrow_bow(name='green_arrow_bow', mat='arrow_green'):
    m = Model(name)
    m.grip = 9
    m.cbox(0, 9, 0.9, 3.0, 0.9, 'leather_black')
    for i in range(7):
        m.cbox(-0.12 * i * i, 10.8 + i * 1.3, 0.7, 1.4, 0.7, mat)
        m.cbox(-0.12 * i * i, 7.2 - i * 1.3, 0.7, 1.4, 0.7, mat)
    m.box(-5.9, -1.5, -0.05, -5.7, 19.5, 0.05, 'rope')
    return m


def boomerang():
    m = Model('boomerang')
    m.grip = 3
    m.cbox(0, 3, 1.2, 6, 0.4, 'wood')
    m.box(0, 5.5, -0.2, 6, 6.7, 0.2, 'wood')
    m.cbox(0, 6.1, 1.2, 1.2, 0.5, 'harley_red')
    return m


# ============================================================================== Superman's world
def steels_hammer(name='steels_hammer', glow=False):
    m = Model(name)
    end = pole(m, 13, 'cyborg_steel', w=1.1, grip=4)
    m.cbox(0, end + 1.8, 7.0, 3.6, 3.6, 'chrome')
    m.cbox(3.4, end + 1.8, 0.8, 4.0, 4.0, 'cyborg_steel')
    m.cbox(-3.4, end + 1.8, 0.8, 4.0, 4.0, 'cyborg_steel')
    m.cbox(0, end + 1.8, 2.0, 2.0, 3.8, 'amazon_red')
    if glow:
        bolts(m, end, end + 4, 'lantern_blue', 5)
    return m


def kryptonite_spear():
    m = Model('kryptonite_spear')
    end = pole(m, 16, 'gun_black', w=1.0, grip=6)
    m.cbox(0, end + 0.5, 1.6, 1.0, 1.6, 'chrome')
    for k in range(4):
        m.cbox(0, end + 1.6 + k * 1.6, 1.6 - k * 0.35, 1.8, 1.6 - k * 0.35, 'kryptonite', tilt=15 * (k % 2))
    return m


def kryptonite_shard():
    m = Model('kryptonite_shard')
    m.grip = 2
    for i, (x, h) in enumerate(((0, 6), (-1.2, 4), (1.1, 4.6), (0.4, 3))):
        m.cbox(x, 2 + h / 2, 1.2, h, 1.2, 'kryptonite', tilt=(i - 1.5) * 14)
    return m


# ============================================================================== the Rogues and Gotham's villains
def cold_gun(name='cold_gun', mat='ice_blue'):
    m = Model(name)
    m.grip = 2.2
    m.cbox(0, 2.2, 1.4, 4.4, 1.2, 'carbon')
    m.cbox(1.0, 5.0, 3.6, 2.4, 2.4, 'chrome')
    m.cbox(2.2, 9.0, 1.6, 6.0, 1.6, 'chrome')
    for k in range(3):
        m.cbox(2.2, 7.0 + k * 1.8, 2.2, 0.5, 2.2, mat)
    m.cbox(2.2, 12.3, 1.2, 0.6, 1.2, mat)
    return m


def freeze_gun():
    return cold_gun('freeze_gun', 'ice_blue')


def heat_gun():
    m = cold_gun('heat_gun', 'heat_orange')
    m.cbox(-0.6, 6.0, 1.4, 3.0, 1.4, 'brass_dc')
    return m


def joker_crowbar():
    m = Model('joker_crowbar')
    m.grip = 3
    m.cbox(0, 7, 0.8, 14, 0.8, 'iron')
    m.box(-0.4, 13.6, -0.4, 2.4, 14.4, 0.4, 'iron')
    m.box(2.0, 13.0, -0.3, 2.8, 14.4, 0.3, 'iron')
    m.cbox(0, 0.6, 1.0, 1.2, 0.6, 'joker_purple')
    return m


def harley_mallet():
    m = Model('harley_mallet')
    end = pole(m, 14, 'wood', w=1.0, grip=4)
    m.cbox(0, end + 2.2, 8.0, 4.4, 4.4, 'harley_red')
    m.cbox(-2.0, end + 2.2, 4.0, 4.6, 4.6, 'harley_black')
    m.cbox(0, end + 2.2, 0.6, 4.8, 4.8, 'gold')
    return m


def scarecrow_scythe():
    m = Model('scarecrow_scythe')
    end = pole(m, 20, 'wood_dark', grip=7)
    m.blade(end - 2, 11, 2.0, mat='rusted', curve=0.42, taper=0.5)
    m.cbox(0, end - 3, 1.3, 1.0, 1.3, 'rope')
    return m


def deathstroke_sword():
    m = Model('deathstroke_sword')
    y = west_hilt(m, 4.0, 'carbon', 2.6, 'chrome', 'chrome')
    m.straight(y, 18, 1.4, 0.3, 'steel', 'edge', tip=2.6, taper=0.9)
    m.cbox(0, 1.0, 1.4, 1.4, 1.4, 'deathstroke_orange')
    return m


def demons_head_sword():
    m = Model('demons_head_sword')
    y = west_hilt(m, 4.0, 'wrap_green', 4.4, 'gold', 'gold')
    m.blade(y, 17, 1.8, mat='steel', curve=0.2, taper=0.6)
    return m


def colt_revolver():
    m = Model('colt_revolver')
    m.grip = 2
    m.cbox(0, 2, 1.3, 4, 1.0, 'wood_dark')
    m.cbox(0.6, 4.4, 2.6, 1.8, 1.2, 'iron')
    m.cbox(1.4, 4.6, 1.6, 1.6, 1.6, 'iron')
    m.cbox(1.8, 8.0, 0.8, 6.0, 0.8, 'iron')
    return m


# ============================================================================== Fourth World, cosmic and magic
def electro_axe():
    m = Model('electro_axe')
    end = pole(m, 22, 'apokolips', w=1.3, grip=8)
    m.box(0.6, end - 8, -0.35, 6.2, end, 0.35, 'apokolips')
    m.box(6.2, end - 9, -0.25, 7.2, end + 1, 0.25, 'lantern_green')
    bolts(m, end - 8, end, 'lantern_green', 5)
    m.cbox(0, end + 1, 1.2, 2.0, 1.2, 'apokolips')
    return m


def mega_rod():
    m = Model('mega_rod')
    end = pole(m, 18, 'mother_box', w=1.1, grip=7)
    ball(m, 0, end + 1.2, 1.4, 'mother_box_glow')
    m.cbox(0, 1, 1.6, 2, 1.6, 'atlantean_gold')
    return m


def lobo_chain_hook():
    m = Model('lobo_chain_hook')
    m.grip = 2
    m.cbox(0, 2, 1.4, 4, 1.4, 'leather_black')
    m.chain(0, 4.4, 8, mat='chain', dy=1.1)
    m.cbox(0, 14.0, 0.9, 3.0, 0.9, 'chrome')
    m.cbox(1.4, 15.2, 2.8, 0.9, 0.9, 'chrome')
    m.cbox(2.6, 14.0, 0.9, 2.2, 0.9, 'chrome')
    return m


def nekron_scythe():
    m = Model('nekron_scythe')
    end = pole(m, 22, 'bone_dark', grip=8)
    m.blade(end - 3, 14, 2.6, mat='lantern_black', edge='black_edge', curve=0.5, taper=0.45)
    m.cbox(0, end - 4, 2.2, 1.4, 2.2, 'bone')
    return m


def cosmic_staff(name='cosmic_staff', head='cosmic_blue'):
    m = Model(name)
    end = pole(m, 20, 'chrome', w=0.9, grip=8)
    m.cbox(0, end + 0.6, 3.0, 1.2, 1.4, 'gold')
    for s in (-1, 1):
        m.box(s * 1.1, end + 1.2, -0.3, s * 1.6, end + 4.4, 0.3, 'gold')
    ball(m, 0, end + 3.0, 0.9, head)
    return m


def helmet_of_fate_staff():
    """The Staff of Nabu: an ankh-headed gold staff."""
    m = Model('helmet_of_fate_staff')
    end = pole(m, 18, 'amazon_gold', w=0.9, grip=7)
    m.cbox(0, end + 1.6, 1.0, 3.2, 1.0, 'amazon_gold')
    m.cbox(0, end + 2.0, 4.0, 0.9, 1.0, 'amazon_gold')
    for k in range(8):
        a = k * math.pi / 4
        m.cbox(1.4 * math.cos(a), end + 4.6 + 1.6 * math.sin(a), 0.7, 0.7, 0.7, 'amazon_gold')
    ball(m, 0, end + 4.6, 0.6, 'magic_gold')
    return m


def zatanna_wand():
    m = Model('zatanna_wand')
    m.grip = 3
    m.cbox(0, 5, 0.6, 10, 0.6, 'carbon')
    m.cbox(0, 10.2, 0.7, 0.6, 0.7, 'white_steel')
    aura(m, 10, 13, 'magic_purple', 1.0, n=5, size=0.5)
    return m


def blue_beetle_scarab():
    m = Model('blue_beetle_scarab')
    m.grip = 2
    m.cbox(0, 3, 4.0, 5.0, 1.6, 'scarab_blue')
    m.cbox(0, 3, 0.4, 5.2, 1.8, 'scarab_black')
    m.cbox(0, 6.0, 2.4, 1.2, 1.4, 'scarab_black')
    for s in (-1, 1):
        for k in range(3):
            m.cbox(s * 2.4, 1.8 + k * 1.4, 1.4, 0.4, 0.4, 'scarab_black', tilt=s * 20)
    return m


def power_ring(name, glow):
    m = Model(name)
    m.grip = 2
    for k in range(8):
        a = k * math.pi / 4
        m.cbox(1.6 * math.cos(a), 2 + 1.6 * math.sin(a), 0.7, 0.7, 0.9, 'chrome')
    m.cbox(0, 4.0, 1.8, 1.2, 1.4, glow)
    m.cbox(0, 4.0, 0.6, 1.4, 1.6, 'carbon')
    return m


def mother_box():
    m = Model('mother_box_item')
    m.grip = 2
    m.cbox(0, 3, 4.0, 4.0, 4.0, 'mother_box')
    for k in range(3):
        m.cbox(0, 1.8 + k * 1.2, 4.2, 0.3, 4.2, 'mother_box_glow')
    return m


# ============================================================================== procedural weapons
WRAPS = ['wrap_black', 'wrap_red', 'wrap_blue', 'wrap_green', 'wrap_purple', 'wrap_white', 'wrap_brown', 'wrap_teal', 'wrap_grey', 'carbon']
GUARDS = ['gold', 'iron', 'bronze', 'silver', 'gold_dark', 'black_steel', 'chrome', 'nth_metal']
GLOWS = ['lantern_green', 'lantern_yellow', 'lantern_red', 'lantern_blue', 'magic_purple', 'magic_gold', 'kryptonite', 'speed_force',
         'omega_red', 'cosmic_blue']


def build_weapon(name, arch, s):
    """A weapon of a kind, with details seeded per item."""
    wrap, guard = WRAPS[s % len(WRAPS)], GUARDS[(s >> 4) % len(GUARDS)]
    blade = ['steel', 'steel', 'silver', 'steel_dark', 'black_steel', 'chrome'][(s >> 7) % 6]
    glow = GLOWS[(s >> 9) % len(GLOWS)]
    m = Model(name)
    if arch in ('sword', None):
        y = west_hilt(m, 4.0, wrap, 3.4 + (s % 3) * 0.6, guard, guard)
        if s % 3:
            m.straight(y, 15 + s % 6, 1.4, 0.35, blade, 'edge', tip=2.2, taper=0.8)
        else:
            m.blade(y, 15 + s % 5, 1.4, mat=blade, curve=0.10, taper=0.75)
        if s % 5 == 0:
            aura(m, y + 2, y + 14, glow, 1.0, n=6, size=0.6)
    elif arch == 'dagger':
        y = west_hilt(m, 3.0, wrap, 2.4, guard, guard)
        m.straight(y, 7 + s % 3, 1.0, 0.3, blade, 'edge', tip=1.4, taper=0.8)
    elif arch == 'scythe':
        end = pole(m, 20, 'wood_dark', grip=7)
        m.blade(end - 2, 10, 2.0, mat=blade, curve=0.4, taper=0.5)
    elif arch in ('gun', 'laser'):
        m.grip = 2.2
        m.cbox(0, 2.2, 1.3, 4.0, 1.0, 'carbon')
        m.cbox(0.7, 4.6, 2.8, 1.6, 1.1, ['gun_black', 'chrome', 'cyborg_steel'][s % 3])
        m.cbox(2.0, 4.9, 1.0, 5 + s % 4, 1.0, ['gun_black', 'chrome', 'cyborg_steel'][s % 3])
        if arch == 'laser' or s % 3 == 2:
            m.cbox(2.0, 5.4 + s % 4, 1.2, 0.8, 1.2, glow)
    elif arch == 'rifle':
        m.grip = 4
        m.cbox(0, 3, 1.6, 6, 1.2, 'carbon')
        m.cbox(0.3, 7.2 + 7, 1.0, 14 + s % 4, 1.0, 'gun_black')
        m.cbox(0, 9, 1.6, 5, 1.2, 'gun_black')
    elif arch in ('spear', 'trident'):
        end = pole(m, 18, ['wood_dark', 'carbon', 'chrome'][s % 3], grip=6)
        m.cbox(0, end + 0.4, 1.8, 0.8, 1.4, guard)
        m.straight(end + 0.8, 6 + s % 3, 1.4, 0.35, blade, 'edge', tip=2.2, taper=0.8)
    elif arch == 'axe':
        end = pole(m, 15, 'wood_dark', w=1.2, grip=5)
        m.box(0.6, end - 6, -0.3, 4.6, end, 0.3, blade)
        m.box(4.6, end - 7, -0.2, 5.4, end + 1, 0.2, 'edge')
    elif arch in ('club', 'shield'):
        if arch == 'shield':
            m = amazon_shield()
            m.name = name
        else:
            end = pole(m, 13, 'wood_dark', w=1.1, grip=4)
            ball(m, 0, end + 1.8, 2.0, guard)
    elif arch == 'staff':
        end = pole(m, 19, ['wood', 'lacquer_purple', 'carbon', 'gold'][s % 4], w=0.9, grip=6)
        ball(m, 0, end + 1.2, 1.0, glow)
    elif arch == 'whip':
        y = west_hilt(m, 4, wrap, 2.0, guard, guard)
        for i in range(9):
            m.cbox(0.4 * math.sin(i), y + 0.8 + i * 1.6, 0.6, 1.7, 0.6, 'leather_black' if i % 2 else 'leather_brown')
    elif arch == 'claw':
        m.grip = 2
        m.cbox(0, 2, 3.2, 4, 1.6, 'leather_black')
        for i in range(4):
            x = -1.2 + i * 0.8
            m.box(x - 0.18, 4, -0.18, x + 0.18, 11 - abs(i - 1.5) * 0.8, 0.18, blade)
    elif arch == 'bow':
        m = green_arrow_bow(name, ['wood', 'carbon', 'arrow_green', 'lacquer_red'][s % 4])
    elif arch in ('batarang', 'boomerang'):
        m = batarang(name) if arch == 'batarang' else boomerang()
        m.name = name
    elif arch == 'ring':
        m = power_ring(name, glow)
    elif arch == 'relic':
        m.grip = 2
        ball(m, 0, 3, 1.8, glow)
        m.cbox(0, 3, 4.0, 0.6, 0.6, guard)
    return m


# ============================================================================== table
def S(id, name, fn, dmg, spd, reach=0.0, hp=1.0, shout=None, rarity='common'):
    return dict(id=id, name=name, fn=fn, damage=dmg, speed=spd, reach=reach, mob_health=hp, shout=shout, rarity=rarity)


def W(id, name, owner, effect, *stages, wiki=None, label='weapon', desc=None):
    return dict(id=id, name=name, owner=owner, effect=effect, stages=list(stages), label=label, wiki=wiki or name, desc=desc)


WEAPONS = [
    W('batarang', 'Batarang', 'batman', 'gun', S('batarang', 'Batarang', batarang, 6, -1.4, rarity='rare'),
      S('explosive', 'Explosive Batarang', batarang_explosive, 9, -1.4, 0.0, 0.5, 'Time to end this.', 'epic'),
      desc="The Dark Knight's signature throwing weapon. Right-click to throw."),
    W('escrima_sticks', 'Escrima Sticks', 'nightwing', 'simple', S('sticks', 'Escrima Sticks', escrima_sticks, 7, -1.4, rarity='rare'),
      S('electric', 'Electrified Escrima Sticks', escrima_electric, 10, -1.2, 0.0, 0.5, 'Lights out.', 'epic'),
      desc="Nightwing's electrified fighting sticks."),
    W('bo_staff', 'Bo Staff', 'robin', 'cloud', S('staff', 'Collapsible Bo Staff', bo_staff, 7, -2.0, 1.0, rarity='rare')),
    W('red_hood_pistols', "Red Hood's Pistols", 'red_hood', 'gun', S('pistols', "Red Hood's Pistols", red_hood_pistols, 6, -1.6, rarity='rare')),
    W('catwoman_whip', "Catwoman's Whip", 'catwoman', 'chain', S('whip', "Catwoman's Whip", catwoman_whip, 6, -1.8, 2.0, rarity='rare')),
    W('huntress_crossbow', "Huntress' Crossbow", 'huntress', 'gun', S('crossbow', "Huntress' Crossbow", huntress_crossbow, 7, -2.0, rarity='rare')),
    W('sword_of_athena', 'Sword of Athena', 'wonder_woman', 'slash', S('sword', 'Sword of Athena', sword_of_athena, 13, -2.2, rarity='epic'),
      S('godkiller', 'Godkiller', godkiller, 19, -2.0, 0.5, 0.4, 'By the Gods...', 'epic'),
      desc='The blade the gods forged for their champion. In its last form it is the Godkiller, the sword that can slay Ares.'),
    W('lasso_of_truth', 'Lasso of Truth', 'wonder_woman', 'chain', S('lasso', 'Lasso of Truth', lasso_of_truth, 8, -2.0, 3.0, rarity='epic'),
      desc='The Lasso of Hestia. None bound by it can lie.'),
    W('amazon_shield', 'Amazon Shield', None, 'cloud', S('shield', 'Amazon Shield', amazon_shield, 8, -2.6, rarity='rare')),
    W('ares_axe', "Ares' War Axe", 'ares', 'execute', S('axe', "Ares' War Axe", ares_axe, 16, -3.0, 0.5, rarity='epic')),
    W('trident_of_neptune', 'Trident of Neptune', 'aquaman', 'lightning', S('trident', 'Trident of Neptune', trident_of_neptune, 13, -2.4, 1.0,
                                                                         rarity='epic'),
      S('poseidon', 'Trident of Poseidon', trident_of_poseidon, 18, -2.2, 1.0, 0.4, 'I am the King of Atlantis!', 'epic'),
      desc="Atlantis' royal trident. The worthy wield Poseidon's own."),
    W('ocean_master_trident', "Ocean Master's Trident", 'ocean_master', 'lightning', S('trident', "Ocean Master's Trident", ocean_master_trident,
                                                                                    14, -2.4, 1.0, rarity='epic')),
    W('nth_metal_mace', 'Nth Metal Mace', 'hawkman', 'cloud', S('mace', 'Nth Metal Mace', nth_metal_mace, 12, -2.8, rarity='epic'),
      S('charged', 'Nth Metal Mace (Charged)', nth_metal_mace_glow, 17, -2.6, 0.0, 0.45, 'Nth Metal... burn!', 'epic'),
      desc='A Thanagarian mace of Nth Metal: it negates magic and defies gravity.'),
    W('green_arrow_bow', "Green Arrow's Bow", 'green_arrow', 'gun', S('bow', "Green Arrow's Bow", green_arrow_bow, 7, -1.8, rarity='rare')),
    W('boomerang', "Captain Boomerang's Boomerang", 'captain_boomerang', 'gun', S('boomerang', "Captain Boomerang's Boomerang", boomerang, 6, -1.4)),
    W('steels_hammer', "Steel's Hammer", 'steel', 'cloud', S('hammer', "Steel's Hammer", steels_hammer, 14, -2.8, rarity='epic'),
      S('charged', "Steel's Hammer (Charged)", lambda: steels_hammer('steels_hammer_charged', True), 18, -2.6, 0.0, 0.5, 'Hammer time.', 'epic')),
    W('kryptonite_spear', 'Kryptonite Spear', 'lex_luthor', 'festering', S('spear', 'Kryptonite Spear', kryptonite_spear, 12, -2.6, 1.0,
                                                                         rarity='epic'),
      desc="Forged from the only thing that can hurt a Kryptonian. Its wounds sicken the Last Sons of Krypton."),
    W('cold_gun', 'Cold Gun', 'captain_cold', 'freeze', S('gun', 'Cold Gun', cold_gun, 7, -2.0, rarity='rare')),
    W('freeze_gun', 'Freeze Gun', 'mister_freeze', 'freeze', S('gun', 'Freeze Gun', freeze_gun, 8, -2.2, rarity='rare')),
    W('heat_gun', 'Heat Gun', 'heat_wave', 'flame', S('gun', 'Heat Gun', heat_gun, 7, -2.0, rarity='rare')),
    W('joker_crowbar', "The Joker's Crowbar", 'joker', 'festering', S('crowbar', "The Joker's Crowbar", joker_crowbar, 9, -2.2, rarity='rare'),
      desc='A death in the family.'),
    W('harley_mallet', "Harley's Mallet", 'harley_quinn', 'cloud', S('mallet', "Harley's Mallet", harley_mallet, 12, -2.8, rarity='rare')),
    W('scarecrow_scythe', "Scarecrow's Scythe", 'scarecrow', 'festering', S('scythe', "Scarecrow's Scythe", scarecrow_scythe, 10, -2.6, 1.0,
                                                                          rarity='rare')),
    W('deathstroke_sword', "Deathstroke's Sword", 'deathstroke', 'slash', S('sword', "Deathstroke's Sword", deathstroke_sword, 12, -2.0,
                                                                          rarity='epic')),
    W('demons_head_sword', "The Demon's Head Sword", 'ras_al_ghul', 'slash', S('sword', "The Demon's Head Sword", demons_head_sword, 12, -2.2,
                                                                             rarity='epic')),
    W('colt_revolver', "Jonah Hex's Colt", 'jonah_hex', 'gun', S('revolver', "Jonah Hex's Colt", colt_revolver, 7, -1.8, rarity='rare')),
    W('electro_axe', 'Electro-Axe', 'steppenwolf', 'lightning', S('axe', 'Electro-Axe', electro_axe, 16, -3.0, 0.5, rarity='epic')),
    W('mega_rod', 'Mega-Rod', 'big_barda', 'cloud', S('rod', 'Mega-Rod', mega_rod, 13, -2.4, 1.0, rarity='epic')),
    W('lobo_chain_hook', "Lobo's Chain Hook", 'lobo', 'chain', S('hook', "Lobo's Chain Hook", lobo_chain_hook, 11, -2.2, 3.0, rarity='epic')),
    W('nekron_scythe', 'Scythe of Nekron', 'nekron', 'execute', S('scythe', 'Scythe of Nekron', nekron_scythe, 18, -2.8, 1.0, rarity='epic')),
    W('cosmic_staff', 'Cosmic Staff', 'stargirl', 'lightning', S('staff', 'Cosmic Staff', cosmic_staff, 10, -2.2, 1.0, rarity='epic')),
    W('helmet_of_fate_staff', 'Staff of Nabu', 'doctor_fate', 'lightning', S('staff', 'Staff of Nabu', helmet_of_fate_staff, 12, -2.2, 1.0,
                                                                          rarity='epic')),
    W('zatanna_wand', "Zatanna's Wand", 'zatanna', 'lightning', S('wand', "Zatanna's Wand", zatanna_wand, 6, -1.4, rarity='rare')),
    W('blue_beetle_scarab', 'Blue Beetle Scarab', 'blue_beetle', 'gun', S('scarab', 'Khaji Da', blue_beetle_scarab, 8, -2.0, rarity='epic')),
    W('kryptonite_shard', 'Kryptonite', None, 'festering', S('shard', 'Kryptonite', kryptonite_shard, 5, -2.0, rarity='rare'),
      desc='A shard of the dead planet Krypton. Kryptonians near it sicken and weaken.'),
]
BY_WIKI = {w['wiki']: w['id'] for w in WEAPONS}
BY_WIKI.update({'Batarang': 'batarang', 'Lasso of Truth': 'lasso_of_truth', 'Lasso of Hestia': 'lasso_of_truth', 'Trident of Poseidon': 'trident_of_neptune',
                'Trident of Neptune': 'trident_of_neptune', 'Godkiller': 'sword_of_athena', 'Cosmic Staff': 'cosmic_staff', 'Cold Gun': 'cold_gun',
                'Kryptonite': 'kryptonite_shard', 'Mega Rod': 'mega_rod', 'Mega-Rod': 'mega_rod', 'Scarab': 'blue_beetle_scarab'})
