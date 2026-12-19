"""Every hand-modelled Marvel weapon, stage by stage, plus a procedural builder for every other weapon page of
the Marvel Database.

Each weapon is one item that evolves as its wielder grows. Builders draw the 3D model with the Bleach modelling
kit (x across, y along the weapon from the butt, z through its thickness). Mjolnir crackles with lightning once
Thor becomes the God of Thunder; Stormbreaker carries a sliver of Groot in its handle; Captain America's shield
goes from the triangular WWII shield to the round vibranium disc; the Infinity Gauntlet fills stone by stone.
"""
import math
from kit import Model


# ============================================================================== building blocks
def handle(m, length, mat='mjolnir_leather', w=1.2, cap='uru', loop=True):
    m.grip = length * 0.4
    m.cbox(0, length / 2, w, length, w, mat)
    for k in range(1, int(length // 1.6)):
        m.cbox(0, k * 1.6, w + 0.12, 0.3, w + 0.12, 'leather_black')
    m.cbox(0, 0.4, w + 0.4, 0.8, w + 0.4, cap)
    if loop:
        m.cbox(0, -1.2, 0.4, 2.4, 1.4, 'mjolnir_leather')
    return length


def bolts(m, y0, y1, mat='lightning_white', n=7, seed=1, spread=3.4):
    for i in range(n):
        yy = y0 + (y1 - y0) * i / max(1, n - 1)
        m.cbox(spread * math.sin(i * 2.1 + seed), yy, 0.35, 2.2, 0.35, mat, tilt=45 if i % 2 else -45, cz=0.9 * math.cos(i * 1.3 + seed))


def aura(m, y0, y1, mat, spread=1.8, seed=3, n=9, size=0.9):
    for i in range(n):
        t = i / max(1, n - 1)
        yy = y0 + (y1 - y0) * t
        m.cbox(spread * math.sin(i * 2.3 + seed) * (1 - 0.4 * t), yy, size * (1 - 0.35 * t), size * 1.6, size * 0.7, mat,
               tilt=[0, 22.5, -22.5, 45][i % 4], cz=0.7 * math.cos(i * 1.7 + seed))


def disc(m, cx, cy, r, mat, d=0.6, cz=0.0, steps=7):
    """A round disc in the x-y plane (built from stacked boxes)."""
    for k in range(-steps, steps + 1):
        yy = r * k / steps
        half = math.sqrt(max(0.0, r * r - yy * yy))
        if half > 0.05:
            m.cbox(cx, cy + yy, half * 2, r / steps * 2 + 0.02, d, mat, cz=cz)


# ============================================================================== Asgard
def mjolnir(name='mjolnir', storm=False):
    """Mjolnir: an oblong uru head with chiselled faces and a leather-wrapped handle ending in a wrist loop."""
    m = Model(name)
    y = handle(m, 9.0)
    m.cbox(0, y + 2.6, 8.0, 5.0, 5.0, 'uru')
    m.cbox(0, y + 2.6, 8.4, 4.2, 4.2, 'uru_dark')
    for sx in (-1, 1):
        m.cbox(sx * 4.1, y + 2.6, 0.4, 4.4, 4.4, 'uru')
        m.cbox(sx * 4.3, y + 2.6, 0.2, 2.0, 2.0, 'uru_dark')            # the Celtic knot panel
    m.cbox(0, y + 0.3, 2.0, 0.6, 2.0, 'uru')
    if storm:
        bolts(m, y - 3, y + 6, n=9, spread=5.0)
        aura(m, y, y + 5, 'lightning_white', spread=3.6, n=6, size=0.5)
    return m


def mjolnir_storm():
    return mjolnir('mjolnir_god_of_thunder', True)


def stormbreaker(name='stormbreaker', storm=False):
    """Stormbreaker: a Groot-wood haft, an uru axe blade on one side and a hammer head on the other, Bifrost-glow edge."""
    m = Model(name)
    m.grip = 6
    m.cbox(0, 9, 1.2, 18, 1.2, 'groot_wood')
    for k in range(4):
        m.cbox(0.3 * (k % 2 * 2 - 1), 2 + k * 4.2, 0.5, 2.0, 1.3, 'groot_wood', tilt=20)
    m.cbox(0, 16.5, 4.0, 3.0, 3.2, 'uru')                                # hammer head
    m.cbox(-3.4, 16.5, 3.0, 2.6, 2.8, 'uru_dark')
    for k in range(5):                                                   # the axe blade, widening out
        m.cbox(3.0 + k * 0.9, 16.5, 1.0, 3.2 + k * 1.4, 0.6, 'storm_axe')
    m.cbox(7.4, 16.5, 0.4, 9.6, 0.7, 'bifrost' if storm else 'edge')
    if storm:
        bolts(m, 10, 22, n=8, spread=5.0)
    return m


def stormbreaker_storm():
    return stormbreaker('stormbreaker_bifrost', True)


def jarnbjorn():
    m = Model('jarnbjorn')
    m.grip = 5
    m.cbox(0, 8, 1.1, 16, 1.1, 'leather_brown')
    for k in range(4):
        m.cbox(2.6 + k * 0.8, 14.5, 0.9, 3.8 + k * 1.2, 0.5, 'uru')
    m.cbox(6.0, 14.5, 0.3, 8.4, 0.6, 'edge')
    m.cbox(-1.8, 14.5, 2.4, 1.4, 0.9, 'uru_dark')
    return m


def gungnir(name='gungnir', glow=False):
    """Odin's spear: a long gold shaft, an ornate leaf blade and a ring of runes."""
    m = Model(name)
    m.grip = 10
    m.cbox(0, 13, 1.0, 26, 1.0, 'asgard_gold')
    for y in (4, 12, 20):
        m.cbox(0, y, 1.5, 0.6, 1.5, 'uru_dark')
    m.cbox(0, 26.6, 3.2, 1.2, 1.6, 'asgard_gold')
    for sx in (-1, 1):
        m.cbox(sx * 1.8, 27.6, 1.0, 2.0, 0.6, 'asgard_gold', tilt=sx * 30)
    top = m.straight(27.4, 8, 2.6, 0.5, 'shield_silver', 'edge', tip=3.0, taper=0.6)
    if glow:
        aura(m, 26, top, 'energy_gold', spread=1.6, n=7, size=0.6)
    return m


def gungnir_odinforce():
    return gungnir('gungnir_odinforce', True)


def hofund():
    """Heimdall's greatsword: a long blade with a gold cross-guard and a key-shaped pommel."""
    m = Model('hofund')
    y = m.pommel(0, 'asgard_gold', 2.0, 1.2)
    m.cbox(0, y + 2.5, 1.1, 5.0, 1.1, 'leather_black')
    m.grip = y + 2.5
    y += 5.0
    m.cbox(0, y + 0.6, 8.0, 1.2, 1.4, 'asgard_gold')
    for sx in (-1, 1):
        m.cbox(sx * 4.2, y + 1.4, 1.0, 2.0, 1.0, 'asgard_gold', tilt=sx * 25)
    m.straight(y + 1.2, 22, 2.2, 0.5, 'shield_silver', 'edge', tip=2.4)
    return m


def dragonfang():
    m = Model('dragonfang')
    y = m.pommel(0, 'shield_silver', 1.4, 0.8)
    m.cbox(0, y + 2.0, 1.0, 4.0, 1.0, 'leather_brown')
    m.grip = y + 2.0
    y += 4.0
    m.cbox(0, y + 0.4, 5.2, 0.8, 1.2, 'shield_silver')
    m.blade(y + 0.8, 17, 1.4, mat='ice_jotun', curve=0.05)
    return m


def hela_necroswords():
    """Hela's conjured blades: black-green swords that crack with death-magic."""
    m = Model('hela_necroswords')
    y = m.pommel(0, 'symbiote', 1.2, 0.7)
    m.cbox(0, y + 2.0, 0.9, 4.0, 0.9, 'symbiote')
    m.grip = y + 2.0
    y += 4.0
    m.cbox(0, y + 0.4, 4.0, 0.8, 1.0, 'doom_green')
    m.straight(y + 0.8, 16, 1.8, 0.4, 'symbiote', 'mystic_green', tip=3.0, taper=0.6)
    aura(m, y + 2, y + 16, 'mystic_green', spread=1.2, n=6, size=0.5)
    return m


# ============================================================================== Avengers
def captain_americas_shield(name='captain_americas_shield', wwii=False):
    """Cap's shield: concentric red and white rings, a blue centre and a white star; or the WWII heater shield."""
    m = Model(name)
    m.grip = 9
    if wwii:
        for k in range(8):
            w = 14 - k * 1.5
            m.cbox(0, 13 - k * 1.3, w, 1.4, 0.8, 'cap_red' if k % 2 else 'cap_white')
        m.cbox(0, 15.5, 14, 3.6, 0.85, 'cap_blue')
        m.cbox(0, 15.5, 1.4, 1.4, 0.95, 'star_white', tilt=45)
        return m
    disc(m, 0, 9, 9.0, 'cap_red', 0.6)
    disc(m, 0, 9, 7.2, 'cap_white', 0.7)
    disc(m, 0, 9, 5.4, 'cap_red', 0.8)
    disc(m, 0, 9, 3.6, 'cap_blue', 0.9)
    m.cbox(0, 9.4, 1.0, 3.6, 1.0, 'star_white')                         # the star
    m.cbox(0, 9.2, 3.6, 1.0, 1.0, 'star_white')
    m.cbox(-0.8, 8.0, 1.0, 1.6, 1.0, 'star_white', tilt=30)
    m.cbox(0.8, 8.0, 1.0, 1.6, 1.0, 'star_white', tilt=-30)
    m.cbox(0, 9, 1.2, 6, 1.4, 'leather_brown', cz=0.9)                   # the arm straps behind
    return m


def wwii_shield():
    return captain_americas_shield('captain_americas_shield_wwii', True)


def stark_gauntlet(name='stark_gauntlet', mark='classic'):
    """An Iron Man gauntlet: red and gold plates, a glowing repulsor in the palm."""
    m = Model(name)
    red, gold = ('nanotech', 'iron_gold') if mark == 'nano' else ('iron_red', 'iron_gold')
    m.grip = 3
    m.cbox(0, 3, 3.4, 6, 3.4, red)
    m.cbox(0, 6.6, 3.8, 1.2, 3.8, gold)
    m.cbox(0, 9, 3.6, 3.6, 2.6, red)
    for k in range(4):
        m.cbox(-1.35 + k * 0.9, 12.2, 0.8, 3.0, 0.9, gold if k % 2 else red)
    m.cbox(2.1, 10.4, 0.9, 2.6, 0.9, red, tilt=-30)
    m.cbox(0, 9, 1.4, 1.4, 0.3, 'repulsor', cz=-1.4)
    if mark == 'nano':
        aura(m, 4, 13, 'arc_glow', spread=2.4, n=6, size=0.4)
    return m


def stark_gauntlet_nano():
    return stark_gauntlet('stark_gauntlet_nano', 'nano')


def hawkeyes_bow(name='hawkeyes_bow', trick=False):
    m = Model(name)
    m.grip = 12
    for k in range(13):
        t = (k - 6) / 6.0
        m.cbox(1.6 * t * t * 2.0, 12 + t * 11, 0.9, 2.0, 0.9, 'bow_purple' if abs(k - 6) > 1 else 'bow_black', tilt=-t * 30)
    m.cbox(4.2, 12, 0.15, 22, 0.15, 'web_grey')
    if trick:
        m.cbox(1.0, 12, 0.3, 0.3, 14, 'arrow_tip', cz=-3)
        m.cbox(1.0, 12, 1.0, 1.0, 1.0, 'energy_purple', cz=-10)
    return m


def hawkeyes_bow_trick():
    return hawkeyes_bow('hawkeyes_bow_trick', True)


def widows_bite():
    m = Model('widows_bite')
    m.grip = 4
    m.cbox(0, 4, 1.0, 8, 1.0, 'bow_black')
    m.cbox(0, 9, 1.4, 2, 1.4, 'arc_glow')
    for k in range(4):
        m.cbox(0, 0.5 + k * 2, 1.2, 0.3, 1.2, 'cap_red')
    bolts(m, 9, 12, mat='energy_blue', n=3, spread=1.0)
    return m


def black_panther_claws(name='black_panther_claws', charged=False):
    """Vibranium claw gauntlet: black weave, silver claws, purple kinetic glow when charged."""
    m = Model(name)
    m.grip = 3
    m.cbox(0, 3, 3.2, 6, 3.2, 'wakanda_black')
    m.cbox(0, 7, 3.4, 2, 2.6, 'wakanda_black')
    for k in range(3):
        m.cbox(-1.1 + k * 1.1, 10.5, 0.4, 5, 0.5, 'wakanda_silver', tilt=-8 + k * 8)
    if charged:
        aura(m, 1, 12, 'kinetic_purple', spread=2.2, n=8, size=0.6)
    return m


def black_panther_claws_kinetic():
    return black_panther_claws('black_panther_claws_kinetic', True)


def adamantium_claws():
    m = Model('adamantium_claws')
    m.grip = 3
    m.cbox(0, 3, 3.0, 6, 3.0, 'leather_black')
    m.cbox(0, 6.6, 3.4, 1.4, 2.8, 'xmen_yellow')
    for k in range(3):
        m.straight(7.2, 10, 0.5, 0.3, 'adamantium', 'edge', tip=1.0, taper=0.8)
        m.box(-1.25 + k * 1.1, 7.2, -0.15, -0.85 + k * 1.1, 17.0, 0.15, 'adamantium')
    return m


def deadpool_katanas():
    m = Model('deadpool_katanas')
    top = m.katana(wrap='katana_wrap_black', guard='round', guard_mat='black_steel', blade_mat='steel', edge='edge', blade_len=18, size=2.8)
    m.top = top
    return m


def penance_chain(name='penance_chain', fire=True):
    """Ghost Rider's chain, wreathed in hellfire."""
    m = Model(name)
    m.grip = 2
    m.cbox(0, 2, 1.4, 4, 1.4, 'leather_black')
    m.chain(0, 4.6, 14, step=1.2, mat='hellfire_chain', dx=0.25, dy=1.2)
    if fire:
        aura(m, 4, 21, 'hellfire', spread=2.2, n=10, size=0.9)
    return m


def billy_club():
    m = Model('billy_club')
    m.grip = 4
    m.cbox(0, 6, 1.1, 12, 1.1, 'leather_red')
    m.cbox(0, 6, 1.3, 0.5, 1.3, 'bow_black')
    m.cbox(0, 0.3, 1.3, 0.6, 1.3, 'bow_black')
    return m


def punisher_rifle():
    m = Model('punisher_rifle')
    m.grip = 5
    m.cbox(0, 3, 1.4, 6, 2.2, 'bow_black')
    m.cbox(0, 9, 1.8, 6, 2.6, 'bow_black')
    m.cbox(0, 16, 0.8, 8, 0.8, 'stark_steel')
    m.cbox(0, 9, 1.0, 3, 1.0, 'stark_steel', cz=-2.0)
    m.cbox(0, 10, 1.6, 1.6, 1.6, 'symbiote_white', cz=1.6)            # the skull decal
    return m


def blade_sword():
    m = Model('blade_sword')
    y = m.pommel(0, 'stark_steel', 1.3, 0.8)
    m.cbox(0, y + 2.4, 1.0, 4.8, 1.0, 'leather_black')
    m.grip = y + 2.4
    y += 4.8
    m.cbox(0, y + 0.4, 3.0, 0.8, 1.6, 'stark_steel')
    m.straight(y + 0.8, 18, 1.6, 0.4, 'muramasa', 'edge', tip=2.4, taper=0.9)
    return m


def elektras_sai():
    m = Model('elektras_sai')
    m.grip = 2
    m.cbox(0, 2, 0.9, 4, 0.9, 'leather_red')
    m.cbox(0, 4.4, 4.4, 0.6, 0.8, 'stark_steel')
    for sx in (-1, 1):
        m.cbox(sx * 2.0, 5.6, 0.5, 2.4, 0.6, 'stark_steel')
    m.straight(4.7, 10, 0.8, 0.6, 'stark_steel', 'edge', tip=1.2, taper=0.9)
    return m


def crescent_darts():
    m = Model('crescent_darts')
    m.grip = 2
    for k in range(7):
        a = (k - 3) * 0.35
        m.cbox(math.sin(a) * 4, 4 + math.cos(a) * 4, 1.0, 1.0, 0.4, 'cap_white', tilt=a * 57)
    return m


def gambit_bo_staff():
    m = Model('gambit_bo_staff')
    m.grip = 9
    m.cbox(0, 10, 0.9, 20, 0.9, 'stark_steel')
    for y in (1, 19):
        m.cbox(0, y, 1.2, 1.4, 1.2, 'energy_purple')
    m.cbox(1.6, 14, 1.8, 2.6, 0.2, 'cap_white', cz=-1.0)               # a charged card
    m.cbox(1.6, 14, 2.2, 3.0, 0.1, 'energy_red', cz=-1.1)
    return m


# ============================================================================== cosmic and villains
def infinity_gauntlet(name='infinity_gauntlet', stones=6):
    """The Infinity Gauntlet: gold plates, one stone per knuckle and the Soul Stone in the back of the hand."""
    m = Model(name)
    m.grip = 3
    m.cbox(0, 3, 3.6, 6, 3.6, 'gauntlet_gold')
    m.cbox(0, 6.4, 4.0, 1.0, 4.0, 'gauntlet_gold')
    m.cbox(0, 9.2, 4.0, 4.4, 3.0, 'gauntlet_gold')
    gems = ['gem_space', 'gem_reality', 'gem_power', 'gem_mind', 'gem_time', 'gem_soul']
    for k in range(4):
        m.cbox(-1.5 + k, 13.2, 0.85, 3.6, 1.0, 'gauntlet_gold')
        if k < stones:
            m.cbox(-1.5 + k, 12.0, 0.6, 0.6, 0.4, gems[k], cz=-0.7)
    m.cbox(2.4, 10.8, 1.0, 3.0, 1.0, 'gauntlet_gold', tilt=-35)
    if stones > 4:
        m.cbox(2.4, 10.0, 0.6, 0.6, 0.4, gems[4], cz=-0.7)
    if stones > 5:
        m.cbox(0, 9.2, 1.6, 1.6, 0.5, gems[5], cz=-1.5)
        aura(m, 2, 15, 'cosmic', spread=3.0, n=8, size=0.6)
    return m


def infinity_gauntlet_empty():
    return infinity_gauntlet('infinity_gauntlet_empty', 0)


def lokis_scepter():
    m = Model('lokis_scepter')
    m.grip = 6
    m.cbox(0, 8, 0.9, 16, 0.9, 'asgard_gold')
    m.cbox(0, 16.4, 2.0, 1.0, 1.2, 'asgard_gold')
    for sx in (-1, 1):
        m.cbox(sx * 1.6, 18.6, 0.8, 4.2, 0.8, 'asgard_gold', tilt=sx * 18)
    m.cbox(0, 18.0, 1.6, 1.6, 1.6, 'tesseract', tilt=45)
    m.straight(17.0, 5, 1.0, 0.4, 'shield_silver', 'edge', tip=2.0)
    return m


def all_black_necrosword():
    m = Model('all_black_necrosword')
    y = m.pommel(0, 'symbiote', 1.4, 1.0)
    m.cbox(0, y + 2.5, 1.2, 5, 1.2, 'symbiote')
    m.grip = y + 2.5
    y += 5
    for sx in (-1, 1):
        m.cbox(sx * 2.0, y + 0.8, 3.2, 1.0, 1.2, 'symbiote', tilt=sx * 30)
    top = m.straight(y + 1.0, 22, 2.6, 0.5, 'symbiote', 'symbiote_white', tip=4.0, taper=0.5)
    for k in range(6):
        m.cbox((1 if k % 2 else -1) * 1.6, y + 4 + k * 3, 1.2, 0.6, 0.5, 'symbiote', tilt=(1 if k % 2 else -1) * 40)
    aura(m, y + 2, top, 'cosmic_dark', spread=2.0, n=7, size=0.6)
    return m


def element_guns():
    m = Model('element_guns')
    m.grip = 3
    m.cbox(0, 3, 1.4, 6, 2.0, 'bow_black', tilt=12)
    m.cbox(0, 8, 2.0, 5, 2.4, 'stark_steel')
    m.cbox(0, 12, 1.0, 4, 1.0, 'stark_steel')
    for k, mat in enumerate(('energy_red', 'energy_blue', 'energy_green')):
        m.cbox(0, 7 + k * 1.4, 2.2, 0.5, 2.6, mat)
    return m


def godslayer():
    m = Model('godslayer')
    y = m.pommel(0, 'stark_steel', 1.2, 0.7)
    m.cbox(0, y + 2, 1.0, 4, 1.0, 'leather_black')
    m.grip = y + 2
    y += 4
    m.cbox(0, y + 0.4, 3.0, 0.8, 1.2, 'stark_steel')
    m.blade(y + 0.8, 17, 1.4, mat='steel', curve=0.12)
    return m


def drax_knives():
    m = Model('drax_knives')
    m.grip = 2
    m.cbox(0, 2, 1.0, 4, 1.0, 'leather_brown')
    m.cbox(0, 4.3, 2.6, 0.6, 1.0, 'stark_steel')
    m.blade(4.6, 9, 1.6, mat='steel', curve=0.18)
    return m


def universal_weapon():
    m = Model('universal_weapon')
    m.grip = 9
    m.cbox(0, 11, 1.2, 22, 1.2, 'uru_dark')
    m.cbox(0, 24, 6.0, 3.6, 3.6, 'kree_blue')
    m.cbox(0, 24, 6.4, 1.6, 3.8, 'stark_steel')
    m.cbox(3.4, 24, 1.0, 1.0, 1.0, 'energy_blue')
    return m


def namors_trident():
    m = Model('namors_trident')
    m.grip = 10
    m.cbox(0, 12, 1.0, 24, 1.0, 'asgard_gold')
    m.cbox(0, 24.4, 6.0, 0.8, 1.0, 'asgard_gold')
    for sx in (-2.6, 0, 2.6):
        m.straight(24.6, 6 if sx else 8, 1.0, 0.4, 'asgard_gold', 'edge', tip=1.6)
        m.box(sx - 0.4, 24.6, -0.2, sx + 0.4, 30 + (2 if not sx else 0), 0.2, 'asgard_gold')
    return m


def kravens_spear():
    m = Model('kravens_spear')
    m.grip = 9
    m.cbox(0, 11, 0.9, 22, 0.9, 'groot_wood')
    m.cbox(0, 22, 1.4, 1.0, 1.4, 'leather_brown')
    m.straight(22.4, 6, 1.6, 0.4, 'stark_steel', 'edge', tip=2.2)
    return m


# ============================================================================== procedural builder
def build_weapon(name, arch, s):
    m = Model(name)
    blade = ['steel', 'stark_steel', 'adamantium', 'uru', 'vibranium'][(s >> 3) % 5]
    grip = ['leather_black', 'leather_brown', 'leather_red', 'katana_wrap_black'][s % 4]
    if arch in ('sword', None):
        y = m.pommel(0, 'stark_steel', 1.3, 0.8)
        m.cbox(0, y + 2.2, 1.0, 4.4, 1.0, grip)
        m.grip = y + 2.2
        y += 4.4
        m.cbox(0, y + 0.4, 3.4 + (s % 3), 0.8, 1.2, 'stark_steel')
        m.straight(y + 0.8, 15 + s % 6, 1.6, 0.4, blade, 'edge', tip=2.0)
    elif arch == 'axe':
        m.grip = 5
        m.cbox(0, 8, 1.1, 16, 1.1, grip)
        for k in range(4):
            m.cbox(2.4 + k * 0.8, 14.5, 0.9, 3.6 + k * 1.2, 0.5, blade)
    elif arch == 'hammer':
        y = handle(m, 8 + s % 3, grip, cap=blade, loop=False)
        m.cbox(0, y + 2, 6, 4, 4, blade)
    elif arch == 'spear':
        m.grip = 9
        m.cbox(0, 11, 0.9, 22, 0.9, grip)
        m.straight(22, 6, 1.6, 0.4, blade, 'edge', tip=2.2)
    elif arch == 'staff':
        m.grip = 9
        m.cbox(0, 11, 1.0, 22, 1.0, 'groot_wood' if s % 2 else 'stark_steel')
        m.cbox(0, 22.6, 2.2, 2.2, 2.2, ['energy_blue', 'energy_purple', 'energy_gold', 'mystic_orange'][s % 4], tilt=45)
    elif arch == 'gun':
        m.grip = 3
        m.cbox(0, 3, 1.4, 6, 2.0, 'bow_black', tilt=12)
        m.cbox(0, 8, 1.8, 6, 2.4, 'stark_steel')
        m.cbox(0, 12.5, 0.8, 3 + s % 4, 0.8, 'stark_steel')
    elif arch == 'bow':
        m.grip = 12
        for k in range(13):
            t = (k - 6) / 6.0
            m.cbox(3.2 * t * t, 12 + t * 11, 0.9, 2.0, 0.9, 'bow_black', tilt=-t * 30)
    elif arch == 'shield':
        m.grip = 9
        disc(m, 0, 9, 8, blade, 0.8)
        disc(m, 0, 9, 3, ['cap_red', 'kree_blue', 'asgard_gold'][s % 3], 1.0)
    elif arch == 'whip':
        m.grip = 2
        m.cbox(0, 2, 1.2, 4, 1.2, grip)
        m.chain(0, 4.4, 12, step=1.2, mat='hellfire_chain', dx=0.3, dy=1.2)
    elif arch == 'claws':
        return black_panther_claws(name)
    else:  # gauntlet / device
        m.grip = 3
        m.cbox(0, 3, 3.2, 6, 3.2, blade)
        m.cbox(0, 9, 3.4, 4, 2.6, blade)
        m.cbox(0, 9, 1.2, 1.2, 0.3, 'energy_blue', cz=-1.4)
    return m


def S(id, name, fn, dmg, spd, reach=0.0, hp=1.0, shout=None, rarity='common'):
    return dict(id=id, name=name, fn=fn, damage=dmg, speed=spd, reach=reach, mob_health=hp, shout=shout, rarity=rarity)


def W(id, name, owner, effect, *stages, wiki=None, label='weapon', desc=None):
    return dict(id=id, name=name, owner=owner, effect=effect, stages=list(stages), label=label, wiki=wiki or name, desc=desc)


WEAPONS = [
    W('mjolnir', 'Mjolnir', 'thor', 'lightning', S('hammer', 'Mjolnir', mjolnir, 14, -2.8, rarity='epic'),
      S('god_of_thunder', 'Mjolnir (God of Thunder)', mjolnir_storm, 19, -2.6, 0.5, 0.5, 'Whosoever holds this hammer, if they be worthy...', 'epic'),
      desc='Forged from uru in the heart of a dying star. Whosoever holds this hammer, if they be worthy, shall possess the power of Thor.'),
    W('stormbreaker', 'Stormbreaker', 'beta_ray_bill', 'lightning', S('axe', 'Stormbreaker', stormbreaker, 16, -3.0, rarity='epic'),
      S('bifrost', 'Stormbreaker (Bifrost)', stormbreaker_storm, 21, -2.8, 0.5, 0.4, 'Bring me Thanos!', 'epic'),
      desc='Forged in Nidavellir with a handle of Groot: an axe that can summon the Bifrost.'),
    W('jarnbjorn', 'Jarnbjorn', None, 'slash', S('axe', 'Jarnbjorn', jarnbjorn, 15, -3.0, rarity='epic'), desc="Thor's first weapon, an uru axe."),
    W('gungnir', 'Gungnir', 'odin', 'lightning', S('spear', 'Gungnir', gungnir, 16, -2.8, 1.5, rarity='epic'),
      S('odinforce', 'Gungnir (Odinforce)', gungnir_odinforce, 22, -2.6, 1.5, 0.4, 'I am Odin! All-Father!', 'epic'), desc="Odin's spear, which never misses."),
    W('hofund', 'Hofund', 'heimdall', 'slash', S('sword', 'Hofund', hofund, 14, -2.6, 0.5, rarity='epic'), desc="Heimdall's sword, the key to the Bifrost."),
    W('dragonfang', 'Dragonfang', 'valkyrie', 'freeze', S('sword', 'Dragonfang', dragonfang, 13, -2.4, rarity='epic'), desc='A sword carved from the fang of an ice dragon.'),
    W('hela_necroswords', 'Necroswords of Hela', 'hela', 'festering', S('sword', 'Necroswords of Hela', hela_necroswords, 14, -2.2, rarity='epic')),
    W('captain_americas_shield', "Captain America's Shield", 'captain_america', 'gun',
      S('wwii', "Captain America's Shield (WWII)", wwii_shield, 9, -2.4, rarity='rare'),
      S('vibranium', "Captain America's Shield", captain_americas_shield, 13, -2.2, 0, 0.5, 'Avengers... assemble.', 'epic'),
      desc='A disc of proto-adamantium and vibranium. Right-click: throw it.'),
    W('stark_gauntlet', 'Iron Man Gauntlet', 'iron_man', 'gun', S('classic', 'Iron Man Gauntlet', stark_gauntlet, 10, -2.0, rarity='rare'),
      S('nano', 'Bleeding Edge Gauntlet', stark_gauntlet_nano, 15, -1.8, 0, 0.4, 'Nanotech. Pretty cool, huh?', 'epic'),
      desc='Right-click: repulsor blast.'),
    W('hawkeyes_bow', "Hawkeye's Bow", 'hawkeye', 'gun', S('bow', "Hawkeye's Bow", hawkeyes_bow, 7, -2.4, rarity='rare'),
      S('trick', "Hawkeye's Bow (Trick Arrows)", hawkeyes_bow_trick, 11, -2.2, 0, 0.5, 'I never miss.', 'epic')),
    W('widows_bite', "Widow's Bite", 'black_widow', 'lightning', S('batons', "Widow's Bite", widows_bite, 9, -1.8, rarity='rare')),
    W('black_panther_claws', 'Vibranium Claws', 'black_panther', 'slash', S('claws', 'Vibranium Claws', black_panther_claws, 11, -1.6, rarity='rare'),
      S('kinetic', 'Vibranium Claws (Kinetic Charge)', black_panther_claws_kinetic, 16, -1.6, 0, 0.4, 'Wakanda forever!', 'epic')),
    W('adamantium_claws', 'Adamantium Claws', 'wolverine', 'execute', S('claws', 'Adamantium Claws', adamantium_claws, 13, -1.6, rarity='epic'),
      desc='Snikt. Unbreakable adamantium bonded to the bone.'),
    W('deadpool_katanas', "Deadpool's Katanas", 'deadpool', 'slash', S('katana', "Deadpool's Katanas", deadpool_katanas, 11, -2.0, rarity='rare')),
    W('penance_chain', 'Hellfire Chain', 'ghost_rider', 'chain', S('chain', 'Hellfire Chain', penance_chain, 12, -2.4, 3.0, rarity='epic'),
      desc='Right-click: lash out and drag a sinner in.'),
    W('billy_club', 'Billy Club', 'daredevil', 'chain', S('club', 'Billy Club', billy_club, 8, -2.0, 1.0, rarity='rare')),
    W('punisher_rifle', "Punisher's Assault Rifle", 'punisher', 'gun', S('rifle', "Punisher's Assault Rifle", punisher_rifle, 8, -2.6, rarity='rare')),
    W('blade_sword', "Blade's Sword", 'blade', 'execute', S('sword', "Blade's Sword", blade_sword, 12, -2.2, rarity='rare')),
    W('elektras_sai', "Elektra's Sai", 'elektra', 'slash', S('sai', "Elektra's Sai", elektras_sai, 9, -1.6, rarity='rare')),
    W('crescent_darts', 'Crescent Darts', 'moon_knight', 'gun', S('darts', 'Crescent Darts', crescent_darts, 7, -1.6, rarity='rare')),
    W('gambit_bo_staff', "Gambit's Bo Staff", 'gambit', 'explode', S('staff', "Gambit's Bo Staff", gambit_bo_staff, 9, -2.2, 1.0, rarity='rare')),
    W('infinity_gauntlet', 'Infinity Gauntlet', 'thanos', 'explode', S('empty', 'Infinity Gauntlet (Empty)', infinity_gauntlet_empty, 12, -2.4, rarity='epic'),
      S('complete', 'Infinity Gauntlet', infinity_gauntlet, 24, -2.2, 0, 0.4, 'I am... inevitable.', 'epic'),
      desc='Forged in Nidavellir to hold the six Infinity Stones.'),
    W('lokis_scepter', "Loki's Scepter", 'loki', 'lightning', S('scepter', "Loki's Scepter", lokis_scepter, 12, -2.4, 1.0, rarity='epic'),
      desc='The Chitauri sceptre, with the Mind Stone at its heart.'),
    W('all_black_necrosword', 'All-Black the Necrosword', 'knull', 'festering', S('sword', 'All-Black the Necrosword', all_black_necrosword, 20, -2.4, 0.5,
                                                                                    rarity='epic'), desc='The first symbiote, forged by Knull to kill a Celestial.'),
    W('element_guns', 'Element Guns', 'star_lord', 'gun', S('guns', 'Element Guns', element_guns, 8, -2.0, rarity='rare')),
    W('godslayer', 'Godslayer', 'gamora', 'execute', S('sword', 'Godslayer', godslayer, 13, -2.0, rarity='epic'), desc='A blade that can kill gods.'),
    W('drax_knives', "Drax's Knives", 'drax', 'slash', S('knives', "Drax's Knives", drax_knives, 9, -1.6, rarity='rare')),
    W('universal_weapon', 'Universal Weapon', 'ronan', 'explode', S('hammer', 'Universal Weapon', universal_weapon, 16, -3.0, 1.0, rarity='epic'),
      desc='The Kree Cosmi-Rod: a hammer that can level a city.'),
    W('namors_trident', "Namor's Trident", 'namor', 'freeze', S('trident', "Namor's Trident", namors_trident, 13, -2.6, 1.5, rarity='epic')),
    W('kravens_spear', "Kraven's Spear", 'kraven', 'simple', S('spear', "Kraven's Spear", kravens_spear, 11, -2.6, 1.5, rarity='rare')),
]
BY_WIKI = {w['wiki']: w['id'] for w in WEAPONS}
BY_WIKI.update({'Mjolnir': 'mjolnir', 'Stormbreaker': 'stormbreaker', 'Jarnbjorn': 'jarnbjorn', 'Gungnir': 'gungnir', 'Hofund': 'hofund',
                "Captain America's Shield": 'captain_americas_shield', 'Infinity Gauntlet': 'infinity_gauntlet', 'Godslayer': 'godslayer',
                'All-Black the Necrosword': 'all_black_necrosword', 'Universal Weapon': 'universal_weapon', 'Dragonfang': 'dragonfang'})
