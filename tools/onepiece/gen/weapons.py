"""Every hand-modelled One Piece weapon, stage by stage, plus a procedural builder for the rest.

Each weapon is one item that evolves. A stage's builder draws its 3D model with the Bleach modelling
kit (x across the blade, y along the weapon from the butt, z through its thickness). Famous blades
follow their wielder: Enma floods with the King of Hell's Haki, Yoru and Gryphon turn black with
Armament Haki, the Clima-Tact grows from a bo staff to the Sorcery and Perfect Clima-Tact, and
Usopp's Kabuto becomes the Kuro Kabuto.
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
    """Wisps of Haki (or flame) climbing a blade."""
    for i in range(n):
        t = i / max(1, n - 1)
        yy = y0 + (y1 - y0) * t
        x = spread * math.sin(i * 2.3 + seed) * (1 - 0.4 * t)
        z = 0.7 * math.cos(i * 1.7 + seed)
        m.cbox(x, yy, size * (1 - 0.35 * t), size * 1.6, size * 0.7 * (1 - 0.3 * t), mat, tilt=[0, 22.5, -22.5, 45][i % 4], cz=z)


def bolts(m, y0, y1, mat='lightning_blue', n=6, seed=1):
    for i in range(n):
        yy = y0 + (y1 - y0) * i / max(1, n - 1)
        m.cbox(1.4 * math.sin(i * 2.1 + seed), yy, 0.35, 1.6, 0.35, mat, tilt=45 if i % 2 else -45)


def katana(name, wrap, guard='round', guard_mat='gold', blade='steel', edge='edge', blade_len=18, size=3.0, pommel='gold', curve=0.06, width=1.0):
    m = Model(name)
    top = m.katana(wrap=wrap, guard=guard, guard_mat=guard_mat, blade_mat=blade, edge=edge, blade_len=blade_len, pommel=pommel, size=size,
                   curve=curve, width=width)
    m.top = top
    return m


# ============================================================================== Zoro's blades
def wado_ichimonji():
    """Kuina's white-hilted katana: white wrap over black, round gold-brass guard."""
    return katana('wado_ichimonji', 'wado_white', 'round', 'brass', size=2.8)


def sandai_kitetsu():
    """The cursed Kitetsu: a crimson hilt wrapped in a diamond pattern, a square-cornered guard, a hamon like waves."""
    m = katana('sandai_kitetsu', 'wrap_crimson', 'square', 'gold_dark', blade='steel', edge='red_edge', size=2.7)
    return m


def yubashiri():
    return katana('yubashiri', 'wrap_lavender', 'flower', 'silver', size=2.6, curve=0.05)


def shusui():
    """Ryuma's black blade: a black blade with a red-wrapped hilt and a cross-shaped guard."""
    return katana('shusui', 'wrap_red', 'cross', 'black_steel', blade='shusui_black', edge='black_edge', blade_len=19, size=2.9)


def enma(name='enma', aura_on=False):
    """Oden's sword: purple wrap, gold four-lobed guard; it draws its wielder's Haki out."""
    m = katana(name, 'wrap_purple', 'flower', 'gold', blade='steel', edge='edge', blade_len=19, size=3.0)
    if aura_on:
        aura(m, 9, m.top + 1, 'enma_purple', spread=1.4, n=10, size=0.8)
        aura(m, 11, m.top - 1, 'haki_black', spread=2.0, seed=7, n=6, size=0.6)
    return m


def enma_king_of_hell():
    return enma('enma_king_of_hell', True)


def ame_no_habakiri():
    return katana('ame_no_habakiri', 'wrap_teal', 'round', 'gold', blade='steel', edge='edge', blade_len=18, size=2.8)


def shodai_kitetsu():
    return katana('shodai_kitetsu', 'wrap_black', 'square', 'gold', edge='red_edge', blade_len=19, size=3.0)


def nidai_kitetsu():
    return katana('nidai_kitetsu', 'wrap_brown', 'square', 'bronze', edge='red_edge', blade_len=18, size=2.8)


def shigure():
    return katana('shigure', 'wrap_blue', 'round', 'silver', size=2.6)


# ============================================================================== swords of the strongest
def yoru(name='yoru', haki=False):
    """Mihawk's Black Blade: a huge cross-shaped sword, gold-trimmed guard with green jewels."""
    m = Model(name)
    y = m.pommel(0, 'yoru_gold', 1.8, 1.0)
    m.cbox(0, y + 3.0, 1.2, 6.0, 1.2, 'wrap_black')
    m.grip = y + 3.0
    y += 6.0
    m.cbox(0, y + 0.6, 9.0, 1.2, 1.4, 'yoru_black')                       # cross guard
    for s in (-1, 1):
        m.cbox(s * 4.8, y + 0.6, 1.2, 2.4, 1.6, 'yoru_gold')
        m.cbox(s * 4.8, y + 0.6, 0.6, 0.6, 1.8, 'emerald')
    m.cbox(0, y + 1.6, 2.4, 2.0, 1.4, 'yoru_gold')
    m.cbox(0, y + 1.6, 0.9, 0.9, 1.6, 'emerald', tilt=45)
    y += 2.6
    top = m.straight(y, 22, 2.4, 0.5, 'yoru_black', 'black_edge', tip=3.0, taper=0.9)
    m.box(-0.2, y + 1, -0.3, 0.2, top - 4, 0.3, 'yoru_gold')
    if haki:
        aura(m, y + 2, top, 'haki_sheen', spread=2.2, n=8, size=0.8)
    return m


def yoru_haki():
    return yoru('yoru_haki', True)


def gryphon(name='gryphon', haki=False):
    """Shanks' saber: a curved cutlass with a gold knuckle-bow guard."""
    m = Model(name)
    y = m.pommel(0, 'gold', 1.3, 0.8)
    m.cbox(0, y + 2.2, 1.0, 4.4, 1.0, 'leather_black')
    m.grip = y + 2.2
    m.box(1.1, y, -0.3, 1.6, y + 4.6, 0.3, 'gold')                          # knuckle bow
    m.box(0.2, y - 0.2, -0.3, 1.6, y + 0.3, 0.3, 'gold')
    y += 4.4
    m.cbox(0.2, y + 0.4, 3.6, 0.8, 1.6, 'gold')
    top = m.blade(y + 0.8, 17, 1.4, mat='black_steel' if haki else 'steel', edge='black_edge' if haki else 'edge', curve=0.14, taper=0.75)
    if haki:
        aura(m, y + 3, top, 'conqueror', spread=1.8, n=8, size=0.7)
    return m


def gryphon_haki():
    return gryphon('gryphon_haki', True)


def kikoku(name='kikoku', haki=False):
    """Law's nodachi: a very long katana, white hilt with black diamonds, cross-shaped guard; its sheath's crosses on the collar."""
    m = katana(name, 'wrap_white', 'cross', 'iron', blade='steel', edge='edge', blade_len=25, size=3.2, pommel='iron', curve=0.04)
    m.cbox(0, 1.6, 1.4, 0.4, 1.4, 'tassel_red')
    if haki:
        aura(m, 10, m.top, 'ope_blue', spread=1.4, n=9, size=0.7)
    return m


def kikoku_room():
    return kikoku('kikoku_room', True)


def ace_saber():
    m = Model('ace')
    y = west_hilt(m, 4.0, 'leather_black', 3.0, 'gold', 'gold')
    top = m.blade(y, 18, 1.5, mat='steel', curve=0.12, taper=0.8)
    m.box(1.2, 1.2, -0.3, 1.7, y, 0.3, 'gold')
    return m


def durandal():
    m = Model('durandal')
    y = west_hilt(m, 4.0, 'wrap_blue', 4.6, 'gold', 'gold')
    m.cbox(0, y - 0.4, 1.4, 1.4, 1.5, 'sapphire', tilt=45)
    m.straight(y, 18, 1.2, 0.35, 'silver', 'edge', tip=2.0, taper=0.7)
    return m


def soul_solid():
    """Brook's cane sword: a slim shikomizue with a skull-white cane hilt."""
    m = Model('soul_solid')
    y = m.pommel(0, 'gold', 1.1, 0.6)
    m.cbox(0, y + 2.6, 0.9, 5.2, 0.9, 'cane_wood')
    m.grip = y + 2.6
    m.cbox(0, y + 5.4, 1.1, 0.4, 1.1, 'gold')
    m.straight(y + 5.6, 19, 0.7, 0.25, 'silver', 'edge', tip=1.6, taper=0.8)
    return m


def soul_solid_soul():
    m = soul_solid()
    m.name = 'soul_solid_soul'
    aura(m, 8, 24, 'soul_flame', spread=1.2, n=9, size=0.7)
    return m


def shikomizue():
    """Fujitora's cane: a purple-wrapped shikomizue."""
    m = Model('shikomizue')
    y = m.pommel(0, 'gold', 1.1, 0.6)
    m.cbox(0, y + 3, 1.0, 6, 1.0, 'lacquer_purple')
    m.grip = y + 3
    m.straight(y + 6, 17, 0.8, 0.28, 'steel', 'edge', tip=1.6, taper=0.85)
    return m


def ama_no_murakumo():
    """Kizaru's sword of light."""
    m = Model('ama_no_murakumo')
    m.grip = 3
    m.cbox(0, 3, 1.2, 6, 1.2, 'light_gold')
    m.cbox(0, 6.4, 3.4, 0.8, 1.2, 'light_gold')
    m.straight(7, 20, 1.4, 0.4, 'light_gold', 'nika_white', tip=2.4, taper=0.6)
    return m


def kogatana():
    """Mihawk's tiny cross-shaped knife, worn on his necklace."""
    m = Model('kogatana')
    y = m.pommel(0, 'yoru_gold', 1.0, 0.6)
    m.cbox(0, y + 1.6, 0.8, 3.2, 0.8, 'wrap_black')
    m.grip = y + 1.6
    y += 3.2
    m.cbox(0, y + 0.4, 4.0, 0.8, 1.0, 'yoru_black')
    m.straight(y + 0.8, 7, 1.0, 0.3, 'yoru_black', 'black_edge', tip=1.4, taper=0.9)
    return m


def vista_sword():
    m = Model('vista_sword')
    y = west_hilt(m, 3.6, 'wrap_red', 4.0, 'gold', 'gold')
    m.straight(y, 17, 1.0, 0.3, 'silver', 'edge', tip=1.6, taper=0.8)
    m.cbox(0, y - 1.2, 2.0, 1.4, 0.6, 'wrap_pink', tilt=45)            # a rose on the hilt
    return m


def kiribachi():
    """Arlong's saw-sword: a broad blade with a row of shark teeth on its edge."""
    m = Model('kiribachi')
    y = west_hilt(m, 4.0, 'leather_brown', 3.0, 'iron', 'iron')
    m.box(-1.6, y, -0.35, 1.0, y + 20, 0.35, 'steel')
    for i in range(10):
        m.cbox(1.4, y + 1 + i * 2, 1.0, 1.2, 0.3, 'teeth', tilt=45)
    m.box(-1.6, y + 20, -0.3, 0.4, y + 21.5, 0.3, 'steel')
    return m


def napoleon(name='napoleon', fire=False):
    """Big Mom's homie sword: a broad cutlass topped with a bicorne hat and a face on the guard."""
    m = Model(name)
    y = west_hilt(m, 5.0, 'leather_black', 5.4, 'gold', 'gold', guard_d=2.0)
    m.cbox(0, y + 1.0, 3.6, 2.0, 1.8, 'cloth_black')                          # bicorne
    m.cbox(0, y + 1.6, 5.2, 0.8, 1.4, 'cloth_black')
    m.cbox(0, y + 1.6, 1.2, 0.6, 1.6, 'gold')
    top = m.blade(y + 2.2, 20, 2.6, mat='steel', curve=0.08, taper=0.7)
    for s in (-1, 1):
        m.cbox(s * 0.6, y + 4, 0.5, 0.5, 0.6, 'eye_yellow')
    if fire:
        aura(m, y + 3, top, 'flame', spread=2.2, n=10, size=0.9)
    return m


def napoleon_flame():
    return napoleon('napoleon_flame', True)


def murakumogiri(name='murakumogiri', quake=False):
    """Whitebeard's bisento: a long pole with a broad curved blade."""
    m = Model(name)
    end = pole(m, 24, 'lacquer_black', w=1.2, grip=7)
    m.cbox(0, 0.4, 1.6, 0.8, 1.6, 'gold')
    m.cbox(0, end + 0.4, 2.0, 0.8, 1.8, 'gold')
    m.blade(end + 0.8, 11, 2.6, thick=0.45, mat='steel', curve=0.18, taper=0.6, tip=2.4)
    m.box(-1.5, end + 0.4, -0.25, 0.4, end + 2.6, 0.25, 'steel')               # back hook
    if quake:
        for i in range(6):
            m.cbox(0, end + 2 + i * 2, 5 + i * 0.4, 0.3, 5 + i * 0.4, 'quake_white', tilt=i * 15)
    return m


def murakumogiri_quake():
    return murakumogiri('murakumogiri_quake', True)


def hassaikai(name='hassaikai', haki=False):
    """Kaido's kanabo: a long iron club studded with spikes."""
    m = Model(name)
    m.grip = 4
    m.cbox(0, 4, 1.4, 8, 1.4, 'wrap_black')
    m.cbox(0, 0.4, 2.0, 0.8, 2.0, 'gold')
    m.cbox(0, 8.4, 2.2, 0.8, 2.2, 'gold')
    m.cbox(0, 17, 3.4, 16, 3.4, 'haki_black' if haki else 'kanabo_iron')
    m.cbox(0, 25.4, 2.6, 0.8, 2.6, 'haki_black' if haki else 'kanabo_iron')
    for i in range(6):
        for k in range(4):
            a = k * math.pi / 2 + i * 0.4
            m.cbox(1.9 * math.cos(a), 10.5 + i * 2.5, 0.8, 0.8, 0.8, 'gold' if not haki else 'conqueror', cz=1.9 * math.sin(a))
    if haki:
        bolts(m, 10, 26, 'conqueror', n=8)
    return m


def hassaikai_haki():
    return hassaikai('hassaikai_haki', True)


def kanabo_yamato():
    m = hassaikai('takeri')
    return m


def jitte():
    """Smoker's huge Seastone-tipped jitte."""
    m = Model('jitte')
    m.grip = 3
    m.cbox(0, 3, 1.2, 6, 1.2, 'leather_black')
    m.cbox(0, 6.4, 2.4, 0.8, 1.4, 'iron')
    m.box(1.0, 6.8, -0.3, 1.6, 10.8, 0.3, 'iron')                              # hook
    m.box(0.6, 10.2, -0.3, 1.6, 10.8, 0.3, 'iron')
    m.cbox(0, 15, 1.4, 16, 1.4, 'seastone')
    m.cbox(0, 23.6, 1.8, 1.2, 1.8, 'sea_prism')
    return m


def mogura():
    """Katakuri's trident, made of his own mochi: a heavy three-pronged spear."""
    m = Model('mogura')
    end = pole(m, 18, 'mochi', w=1.5, grip=6)
    m.cbox(0, end + 0.6, 6.4, 1.2, 1.6, 'mochi')
    for x in (-2.6, 0, 2.6):
        m.box(x - 0.55, end + 1.2, -0.5, x + 0.55, end + 7.0 + (1.6 if x == 0 else 0), 0.5, 'mochi')
        m.cbox(x, end + 7.4 + (1.6 if x == 0 else 0), 0.6, 0.8, 0.6, 'mochi', tilt=45)
    return m


def nonosama_bo():
    """Enel's golden staff."""
    m = Model('nonosama_bo')
    end = pole(m, 20, 'gold', w=0.9, grip=6)
    ball(m, 0, end + 1.0, 1.0, 'gold')
    m.cbox(0, end + 1.0, 3.2, 0.5, 0.5, 'gold')
    bolts(m, 4, end, 'lightning_blue', n=5)
    return m


def clima_tact():
    """Nami's first Clima-Tact: three blue rods joined end to end."""
    m = Model('clima_tact')
    pole(m, 18, 'clima_blue', w=0.9, grip=9)
    for yy in (6, 12):
        m.cbox(0, yy, 1.2, 0.6, 1.2, 'silver')
    for yy in (0.3, 17.7):
        m.cbox(0, yy, 1.4, 0.6, 1.4, 'clima_blue')
    return m


def sorcery_clima_tact():
    m = Model('sorcery_clima_tact')
    pole(m, 20, 'clima_blue', w=0.9, grip=9)
    for yy in (5, 10, 15):
        m.cbox(0, yy, 1.3, 0.7, 1.3, 'gold')
    ball(m, 0, 21.2, 1.1, 'sapphire')
    m.cbox(0, 21.2, 3.0, 0.4, 0.4, 'gold')
    return m


def perfect_clima_tact():
    """The Perfect Clima-Tact, with Zeus, the thundercloud, riding on its tip."""
    m = sorcery_clima_tact()
    m.name = 'perfect_clima_tact'
    for i, (x, y) in enumerate(((0, 24.5), (-1.8, 24), (1.8, 24.2), (-0.9, 25.6), (1.0, 25.5))):
        m.cbox(x, y, 2.6, 2.0, 2.2, 'nika_cloud')
    for s in (-1, 1):
        m.cbox(s * 0.8, 24.6, 0.5, 0.6, 2.3, 'hollow_black')
    bolts(m, 18, 23, 'lightning_blue', n=4)
    return m


def kabuto():
    """Usopp's Kabuto: a long slingshot staff with a beetle-horn fork."""
    m = Model('kabuto')
    pole(m, 14, 'kabuto_green', w=0.9, grip=5)
    m.cbox(0, 14.4, 4.4, 0.8, 1.0, 'kabuto_green')
    for s in (-1, 1):
        m.box(s * 2.2 - 0.4, 14.4, -0.4, s * 2.2 + 0.4, 19.4, 0.4, 'kabuto_green')
    m.box(-2.0, 18.4, -0.1, 2.0, 18.7, 0.1, 'rope')
    m.cbox(0, 3, 1.4, 1.6, 1.4, 'gold')
    return m


def kuro_kabuto():
    """The Kuro Kabuto: a black slingshot with a horn-shaped fork and a Pop Green pouch."""
    m = Model('kuro_kabuto')
    pole(m, 15, 'hull_black', w=1.0, grip=5)
    m.cbox(0, 15.4, 5.0, 0.8, 1.0, 'hull_black')
    for s in (-1, 1):
        m.box(s * 2.5 - 0.45, 15.4, -0.45, s * 2.5 + 0.45, 21.0, 0.45, 'hull_black')
        m.cbox(s * 2.9, 20.6, 0.6, 1.6, 0.6, 'gold', tilt=-s * 30)
    m.box(-2.2, 19.8, -0.1, 2.2, 20.1, 0.1, 'rope')
    m.cbox(0, 3, 1.6, 1.8, 1.6, 'gold')
    m.cbox(0, 9, 1.4, 1.4, 1.4, 'moss')
    return m


def neko_no_te():
    """Captain Kuro's cat claws: a glove with five long katana blades."""
    m = Model('neko_no_te')
    m.grip = 2
    m.cbox(0, 2, 3.2, 4, 1.6, 'leather_black')
    for i in range(5):
        x = -1.6 + i * 0.8
        m.box(x - 0.18, 4, -0.18, x + 0.18, 15 - abs(i - 2) * 0.8, 0.18, 'steel')
    return m


def golden_hook():
    """Crocodile's golden hook, worn over his missing left hand."""
    m = Model('golden_hook')
    m.grip = 2.5
    m.cbox(0, 2.5, 2.4, 5, 2.4, 'leather_black')
    m.cbox(0, 5.4, 2.6, 0.8, 2.6, 'gold')
    m.cbox(0, 8.4, 0.9, 5.2, 0.9, 'gold')
    m.cbox(1.2, 11.2, 2.6, 0.9, 0.9, 'gold')
    m.cbox(2.4, 10.2, 0.9, 2.2, 0.9, 'gold')
    m.cbox(2.0, 9.0, 0.6, 0.6, 0.7, 'poison_purple')
    return m


def buggy_knives():
    m = Model('buggy_knives')
    y = west_hilt(m, 3.0, 'leather_brown', 2.4, 'iron', 'iron')
    m.straight(y, 8, 1.0, 0.3, 'steel', 'edge', tip=1.4, taper=0.8)
    m.cbox(0, 1.0, 1.4, 1.4, 1.4, 'cloth_red')
    return m


def daisenso():
    """Don Krieg's giant war spear that opens into a net-launcher."""
    m = Model('daisenso')
    end = pole(m, 22, 'armor_steel', w=1.6, grip=7)
    m.cbox(0, end - 1.2, 3.0, 2.4, 3.0, 'gold')
    m.straight(end, 7, 2.6, 0.6, 'steel', 'edge', tip=3.0, taper=0.7)
    return m


def trident(name, shaft='wood_dark', head='steel'):
    m = Model(name)
    end = pole(m, 18, shaft, w=1.0, grip=6)
    m.cbox(0, end + 0.5, 5.0, 1.0, 1.2, head)
    for x in (-2.0, 0, 2.0):
        m.box(x - 0.35, end + 1.0, -0.35, x + 0.35, end + 5.0 + (1 if x == 0 else 0), 0.35, head)
    return m


def rumble_ball():
    """Chopper's Rumble Ball: a small yellow pill with an R."""
    m = Model('rumble_ball')
    m.grip = 2
    ball(m, 0, 2.0, 1.2, 'hull_yellow')
    m.cbox(0, 2.0, 0.6, 1.4, 2.5, 'hull_red')
    return m


def straw_hat_item():
    m = Model('straw_hat')
    m.grip = 1
    m.cbox(0, 1.0, 10, 0.6, 10, 'rope_straw')
    m.cbox(0, 2.6, 5.6, 2.8, 5.6, 'rope_straw')
    m.cbox(0, 1.6, 5.8, 0.9, 5.8, 'cloth_red')
    return m


def seastone_cuffs():
    m = Model('seastone_cuffs')
    m.grip = 3
    for x in (-1.8, 1.8):
        m.cbox(x, 3, 2.4, 2.4, 2.4, 'seastone')
        m.cbox(x, 3, 1.2, 1.2, 2.6, 'hollow_black')
    m.chain(0, 4.2, 3, mat='chain', dx=0.0, dy=0.9)
    return m


def flintlock(name='flintlock', barrel=8, wood='wood_dark', metal='iron'):
    m = Model(name)
    m.grip = 2.0
    m.cbox(0, 2.0, 1.4, 4.0, 1.2, wood)
    m.cbox(0.6, 4.6, 2.4, 1.6, 1.2, metal)
    m.cbox(1.8, 4.8 + barrel / 2, 1.0, barrel, 1.0, metal)
    m.cbox(1.8, 4.8 + barrel, 1.2, 0.4, 1.2, 'gold')
    return m


def musket(name='musket', barrel=16):
    m = Model(name)
    m.grip = 4
    m.cbox(0, 3, 1.6, 6, 1.2, 'wood_dark')
    m.cbox(0, 6.4, 1.2, 1.6, 1.2, 'iron')
    m.cbox(0.3, 7.2 + barrel / 2, 0.9, barrel, 0.9, 'gun_black')
    m.cbox(0, 9, 1.4, 5, 1.0, 'wood')
    return m


def bazooka(name='bazooka'):
    m = Model(name)
    m.grip = 5
    m.cbox(0, 5, 1.2, 4, 1.2, 'wood_dark')
    m.cbox(1.2, 11, 3.2, 18, 3.2, 'armor_steel')
    m.cbox(1.2, 20.4, 3.8, 1.2, 3.8, 'iron')
    return m


# ============================================================================== procedural weapons
WRAPS = ['wrap_black', 'wrap_red', 'wrap_blue', 'wrap_green', 'wrap_purple', 'wrap_white', 'wrap_brown', 'wrap_teal', 'wrap_orange',
         'wrap_grey', 'wrap_crimson', 'wrap_yellow', 'wrap_pink']
GUARDS = ['gold', 'iron', 'bronze', 'silver', 'gold_dark', 'black_steel']
SHAPES = ['round', 'square', 'oval', 'flower', 'bar', 'cross']


def build_weapon(name, arch, s):
    """A procedural weapon of a kind, with details seeded per owner."""
    wrap, guard = WRAPS[s % len(WRAPS)], GUARDS[(s >> 4) % len(GUARDS)]
    blade = ['steel', 'steel', 'silver', 'steel_dark', 'black_steel'][(s >> 7) % 5]
    m = Model(name)
    if arch in ('sword', None):
        if s % 3:
            m = katana(name, wrap, SHAPES[(s >> 3) % len(SHAPES)], guard, blade=blade, blade_len=15 + s % 6, size=2.4 + (s % 4) * 0.2)
        else:
            y = west_hilt(m, 4.0, wrap, 3.4 + (s % 3) * 0.5, guard, guard)
            m.blade(y, 15 + s % 5, 1.4, mat=blade, curve=0.10, taper=0.75)
    elif arch == 'dagger':
        y = west_hilt(m, 3.0, wrap, 2.4, guard, guard)
        m.straight(y, 7 + s % 3, 1.0, 0.3, blade, 'edge', tip=1.4, taper=0.8)
    elif arch == 'scythe':
        end = pole(m, 20, 'wood_dark', grip=7)
        m.blade(end - 2, 10, 2.0, mat=blade, curve=0.4, taper=0.5)
    elif arch in ('gun', 'dial', 'laser', 'shuriken'):
        m = flintlock(name, 6 + s % 5, ['wood_dark', 'wood', 'lacquer_black'][s % 3], ['iron', 'brass', 'gun_black'][(s >> 2) % 3])
    elif arch in ('rifle',):
        m = musket(name, 14 + s % 5)
    elif arch == 'slingshot':
        pole(m, 12, 'wood', w=0.9, grip=5)
        for sx in (-1, 1):
            m.box(sx * 1.8 - 0.35, 12, -0.35, sx * 1.8 + 0.35, 16, 0.35, 'wood')
        m.cbox(0, 12.2, 4.2, 0.7, 0.8, 'wood')
        m.box(-1.6, 15.4, -0.1, 1.6, 15.7, 0.1, 'rope')
    elif arch in ('cannon', 'flamethrower'):
        m = bazooka(name)
    elif arch in ('trident',):
        m = trident(name, ['wood_dark', 'lacquer_red', 'iron'][s % 3], blade)
    elif arch in ('spear', 'halberd'):
        end = pole(m, 18, ['wood_dark', 'lacquer_black', 'lacquer_red'][s % 3], grip=6)
        m.cbox(0, end + 0.4, 1.8, 0.8, 1.4, guard)
        m.straight(end + 0.8, 6 + s % 3, 1.4, 0.35, blade, 'edge', tip=2.2, taper=0.8)
        if arch == 'halberd':
            m.box(0.6, end - 1, -0.3, 4.2, end + 3, 0.3, blade)
    elif arch == 'axe':
        end = pole(m, 15, 'wood_dark', w=1.2, grip=5)
        m.box(0.6, end - 6, -0.3, 4.6, end, 0.3, blade)
        m.box(4.6, end - 7, -0.2, 5.4, end + 1, 0.2, 'edge')
    elif arch in ('club', 'flail', 'shield'):
        if s % 2:
            m.grip = 4
            m.cbox(0, 4, 1.3, 8, 1.3, wrap)
            m.cbox(0, 15, 3.0, 14, 3.0, ['kanabo_iron', 'wood_dark', 'iron'][s % 3])
            for i in range(5):
                m.cbox(1.7 * (-1) ** i, 10 + i * 2.5, 0.7, 0.7, 0.7, 'gold')
        else:
            end = pole(m, 15, 'wood_dark', w=1.2, grip=5)
            ball(m, 0, end + 1.8, 2.0, 'armor_steel')
    elif arch == 'staff':
        end = pole(m, 19, ['wood', 'lacquer_purple', 'lacquer_black', 'gold'][s % 4], w=0.9, grip=6)
        ball(m, 0, end + 1.2, 1.0, ['sapphire', 'emerald', 'ruby', 'amethyst'][s % 4])
    elif arch == 'whip':
        y = west_hilt(m, 4, wrap, 2.0, guard, guard)
        for i in range(9):
            m.cbox(0.4 * math.sin(i), y + 0.8 + i * 1.6, 0.6, 1.7, 0.6, 'leather_black' if i % 2 else 'leather_brown')
    elif arch == 'claw':
        m = neko_no_te()
        m.name = name
    elif arch == 'knuckle':
        m.grip = 2
        m.cbox(0, 2, 3.0, 3.4, 1.6, guard)
        for i in range(4):
            m.cbox(-1.2 + i * 0.8, 4.0, 0.7, 0.7, 1.8, blade)
    elif arch == 'bow':
        m.grip = 7
        m.cbox(0, 7, 0.8, 2.4, 0.8, 'leather_brown')
        for i in range(6):
            m.cbox(-0.15 * i * i, 8.5 + i * 1.3, 0.7, 1.4, 0.7, 'wood')
            m.cbox(-0.15 * i * i, 5.5 - i * 1.3, 0.7, 1.4, 0.7, 'wood')
        m.box(-4.0, -1.0, -0.05, -3.8, 15.0, 0.05, 'rope')
    elif arch in ('explosive', 'flask'):
        m.grip = 2
        ball(m, 0, 3.0, 2.0, 'cannon' if arch == 'explosive' else 'poison')
        m.cbox(0, 5.6, 0.6, 1.6, 0.6, 'rope')
    return m


# ============================================================================== table
def S(id, name, fn, dmg, spd, reach=0.0, hp=1.0, shout=None, rarity='common'):
    return dict(id=id, name=name, fn=fn, damage=dmg, speed=spd, reach=reach, mob_health=hp, shout=shout, rarity=rarity)


def W(id, name, owner, effect, *stages, wiki=None, label='weapon', desc=None):
    return dict(id=id, name=name, owner=owner, effect=effect, stages=list(stages), label=label, wiki=wiki or name, desc=desc)


WEAPONS = [
    W('wado_ichimonji', 'Wado Ichimonji', 'roronoa_zoro', 'slash', S('katana', 'Wado Ichimonji', wado_ichimonji, 11, -2.2, rarity='rare'),
      desc="Kuina's white katana, one of the 21 Great Grade blades. Zoro carries her dream with it."),
    W('sandai_kitetsu', 'Sandai Kitetsu', 'roronoa_zoro', 'festering', S('katana', 'Sandai Kitetsu', sandai_kitetsu, 10, -2.2, rarity='rare'),
      desc='A cursed blade of the Kitetsu line. It thirsts for blood.'),
    W('yubashiri', 'Yubashiri', None, 'simple', S('katana', 'Yubashiri', yubashiri, 9, -2.0)),
    W('shusui', 'Shusui', 'roronoa_zoro', 'slash', S('katana', 'Shusui', shusui, 13, -2.2, rarity='epic'),
      desc="Ryuma's black blade, one of the 21 Great Grade blades, returned to Wano."),
    W('enma', 'Enma', 'roronoa_zoro', 'execute', S('katana', 'Enma', enma, 14, -2.2, rarity='epic'),
      S('king_of_hell', 'Enma (King of Hell)', enma_king_of_hell, 19, -2.0, 0.5, 0.4, 'King of Hell... Three Sword Style!', 'epic'),
      desc="Oden's sword, the blade that wounded Kaido. It draws out its wielder's Haki."),
    W('ame_no_habakiri', 'Ame no Habakiri', 'kouzuki_oden', 'slash', S('katana', 'Ame no Habakiri', ame_no_habakiri, 14, -2.2, rarity='epic')),
    W('shodai_kitetsu', 'Shodai Kitetsu', None, 'festering', S('katana', 'Shodai Kitetsu', shodai_kitetsu, 14, -2.2, rarity='epic')),
    W('nidai_kitetsu', 'Nidai Kitetsu', None, 'festering', S('katana', 'Nidai Kitetsu', nidai_kitetsu, 12, -2.2, rarity='rare')),
    W('shigure', 'Shigure', 'tashigi', 'simple', S('katana', 'Shigure', shigure, 9, -2.0, rarity='rare')),
    W('yoru', 'Yoru', 'dracule_mihawk', 'slash', S('black_blade', 'Yoru', yoru, 17, -2.6, 1.0, rarity='epic'),
      S('haki', 'Yoru (Armament Haki)', yoru_haki, 21, -2.4, 1.0, 0.45, 'Nothing is stronger than my blade.', 'epic'),
      desc="Mihawk's Black Blade, one of the 12 Supreme Grade blades: the world's strongest sword."),
    W('gryphon', 'Gryphon', 'shanks', 'slash', S('saber', 'Gryphon', gryphon, 15, -2.0, rarity='epic'),
      S('haki', 'Gryphon (Divine Departure)', gryphon_haki, 20, -1.8, 0.5, 0.4, 'Divine Departure.', 'epic')),
    W('kikoku', 'Kikoku', 'trafalgar_law', 'slash', S('nodachi', 'Kikoku', kikoku, 13, -2.4, 1.0, rarity='rare'),
      S('room', 'Kikoku (ROOM)', kikoku_room, 17, -2.2, 1.0, 0.5, 'ROOM. Shambles.', 'epic')),
    W('ace', 'Ace', 'gol_d_roger', 'slash', S('saber', 'Ace', ace_saber, 16, -2.0, rarity='epic'), desc="Gol D. Roger's sword."),
    W('durandal', 'Durandal', 'cavendish', 'simple', S('saber', 'Durandal', durandal, 11, -1.8, rarity='rare')),
    W('soul_solid', 'Soul Solid', 'brook', 'freeze', S('cane', 'Soul Solid', soul_solid, 9, -1.6, rarity='rare'),
      S('soul', 'Soul Solid (Soul King)', soul_solid_soul, 13, -1.4, 0.5, 0.45, 'Yohohoho! Chills of the underworld!', 'epic')),
    W('shikomizue', "Fujitora's Shikomizue", 'issho', 'cloud', S('cane', "Fujitora's Shikomizue", shikomizue, 14, -2.0, rarity='epic')),
    W('ama_no_murakumo', 'Ama no Murakumo', 'borsalino', 'slash', S('light_sword', 'Ama no Murakumo', ama_no_murakumo, 15, -1.8, rarity='epic')),
    W('kogatana', 'Kogatana', 'dracule_mihawk', 'execute', S('knife', 'Kogatana', kogatana, 7, -1.2, rarity='rare')),
    W('vista_sword', "Vista's Sword", 'vista', 'slash', S('sword', "Vista's Sword", vista_sword, 12, -2.0, rarity='rare')),
    W('kiribachi', 'Kiribachi', 'arlong', 'festering', S('saw', 'Kiribachi', kiribachi, 12, -2.8, 0.5, rarity='rare')),
    W('napoleon', 'Napoleon', 'charlotte_linlin', 'cloud', S('homie', 'Napoleon', napoleon, 16, -2.6, 1.0, rarity='epic'),
      S('flame', 'Napoleon (Prometheus)', napoleon_flame, 21, -2.4, 1.0, 0.5, 'Mama mama mama!', 'epic')),
    W('murakumogiri', 'Murakumogiri', 'edward_newgate', 'cloud', S('bisento', 'Murakumogiri', murakumogiri, 17, -2.8, 2.0, rarity='epic'),
      S('quake', 'Murakumogiri (Quake)', murakumogiri_quake, 23, -2.6, 2.0, 0.45, "I'm Whitebeard!", 'epic')),
    W('hassaikai', 'Hassaikai', 'kaido', 'cloud', S('kanabo', 'Hassaikai', hassaikai, 18, -3.0, 1.0, rarity='epic'),
      S('haki', 'Hassaikai (Thunder Bagua)', hassaikai_haki, 24, -2.8, 1.0, 0.45, 'Thunder Bagua!', 'epic')),
    W('takeri', "Yamato's Kanabo", 'yamato', 'cloud', S('kanabo', "Yamato's Kanabo", kanabo_yamato, 15, -2.8, 1.0, rarity='epic')),
    W('jitte', "Smoker's Jitte", 'smoker', 'nullify', S('jitte', "Smoker's Jitte", jitte, 11, -2.4, 0.5, rarity='rare'),
      desc='Tipped with Seastone: it drains a Devil Fruit user it touches.'),
    W('mogura', 'Mogura', 'charlotte_katakuri', 'chain', S('trident', 'Mogura', mogura, 15, -2.6, 1.5, rarity='epic')),
    W('nonosama_bo', 'Nonosama Bo', 'enel', 'lightning', S('staff', 'Nonosama Bo', nonosama_bo, 11, -2.2, 1.0, rarity='rare')),
    W('clima_tact', 'Clima-Tact', 'nami', 'lightning', S('clima_tact', 'Clima-Tact', clima_tact, 6, -2.0, 0.5),
      S('sorcery', 'Sorcery Clima-Tact', sorcery_clima_tact, 9, -1.8, 0.5, 0.65, 'Thunderbolt Tempo!', 'rare'),
      S('perfect', 'Perfect Clima-Tact (Zeus)', perfect_clima_tact, 14, -1.6, 0.5, 0.35, 'Zeus Breeze Tempo!', 'epic')),
    W('kabuto', 'Kabuto', 'usopp', 'gun', S('kabuto', 'Kabuto', kabuto, 6, -2.0),
      S('kuro_kabuto', 'Kuro Kabuto', kuro_kabuto, 10, -1.8, 0.0, 0.5, 'Hissatsu: Midori Boshi!', 'rare')),
    W('neko_no_te', 'Neko no Te', 'kuro', 'festering', S('claws', 'Neko no Te', neko_no_te, 9, -1.4, rarity='rare')),
    W('golden_hook', 'Golden Hook', 'crocodile', 'festering', S('hook', 'Golden Hook', golden_hook, 10, -1.8, rarity='rare'),
      desc='Hides a venomous hook beneath the gold.'),
    W('buggy_knives', "Buggy's Knives", 'buggy', 'execute', S('knife', "Buggy's Knives", buggy_knives, 6, -1.2)),
    W('daisenso', 'Daisenso', 'don_krieg', 'explode', S('spear', 'Daisenso', daisenso, 12, -2.8, 1.5, rarity='rare')),
    W('hody_trident', "Hody's Trident", 'hody_jones', 'simple', S('trident', "Hody's Trident", lambda: trident('hody_trident', 'iron'), 10, -2.6, 1.5)),
    W('rumble_ball', 'Rumble Ball', 'tony_tony_chopper', 'cloud', S('pill', 'Rumble Ball', rumble_ball, 4, -1.0),
      desc='A drug that bends a Zoan\'s wavelength: seven points of transformation for three minutes.'),
    W('straw_hat', 'Straw Hat', 'monkey_d_luffy', 'cloud', S('hat', 'Straw Hat', straw_hat_item, 4, -1.0, rarity='epic'),
      desc="Roger's hat, passed to Shanks and then to Luffy. A promise to meet again as a great pirate."),
    W('seastone_cuffs', 'Seastone Handcuffs', None, 'nullify', S('cuffs', 'Seastone Handcuffs', seastone_cuffs, 5, -2.0, rarity='rare'),
      desc='Made of Seastone: they rob any Devil Fruit user of their strength.'),
    W('flintlock', 'Flintlock Pistol', None, 'gun', S('pistol', 'Flintlock Pistol', flintlock, 5, -1.6), desc='The pirate\'s sidearm.'),
    W('marine_rifle', 'Marine Rifle', None, 'gun', S('rifle', 'Marine Rifle', lambda: musket('marine_rifle'), 6, -2.2),
      desc='Standard Marine issue.'),
    W('marine_saber', 'Marine Saber', None, 'simple', S('saber', 'Marine Saber', lambda: build_weapon('marine_saber', 'sword', 3), 7, -2.2)),
    W('pirate_cutlass', 'Pirate Cutlass', None, 'simple', S('cutlass', 'Pirate Cutlass', lambda: build_weapon('pirate_cutlass', 'sword', 6), 7, -2.2)),
]

# wiki Weapon Box titles -> hand weapon ids, so wiki owners pick up the hand model
BY_WIKI = {w['wiki']: w['id'] for w in WEAPONS}
BY_WIKI.update({'Sandai Kitetsu': 'sandai_kitetsu', 'Shusui': 'shusui', 'Kitetsu': 'sandai_kitetsu', 'Yoru': 'yoru', 'Kikoku': 'kikoku',
                'Gryphon': 'gryphon', 'Soul Solid': 'soul_solid', 'Clima-Tact': 'clima_tact', 'Kabuto': 'kabuto', 'Kuro Kabuto': 'kabuto',
                'Ame no Habakiri': 'ame_no_habakiri', 'Enma': 'enma', 'Hassaikai': 'hassaikai', 'Murakumogiri': 'murakumogiri',
                'Kiribachi': 'kiribachi', 'Durandal': 'durandal', 'Napoleon': 'napoleon', 'Shigure': 'shigure', 'Ace': 'ace',
                'Wado Ichimonji': 'wado_ichimonji', 'Yubashiri': 'yubashiri', 'Shodai Kitetsu': 'shodai_kitetsu', 'Nidai Kitetsu': 'nidai_kitetsu'})
