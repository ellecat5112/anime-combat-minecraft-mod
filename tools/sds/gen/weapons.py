"""Every hand-modelled Seven Deadly Sins weapon, stage by stage.

Each weapon is one item that evolves. `stages` run from its first form to its last. A stage's
builder draws its 3D model with the Bleach modelling kit (x across the blade, y along the weapon
from the butt, z through its thickness). Sacred Treasures get three stages that follow their
wielder's transformations: Lostvayne goes from the broken Dragon Handle to the Sacred Treasure to
Assault Mode, Rhitta from night to noon to The One, and so on.
"""
import math
from kit import Model
import zanpakuto as Z


# ============================================================================== building blocks
def west_hilt(m, grip=4.0, wrap='leather_brown', guard_w=4.0, guard='armor_steel', pommel='armor_steel', guard_d=1.3):
    """Pommel, wrapped grip and a straight crossguard. Returns the y where the blade starts."""
    y = m.pommel(0, pommel, 1.5, 0.9)
    m.cbox(0, y + grip / 2, 1.05, grip, 1.05, wrap)
    m.grip = y + grip / 2
    y += grip
    m.cbox(0, y + 0.4, guard_w, 0.8, guard_d, guard)
    return y + 0.8


def broadsword(name, blade_len=16, width=2.0, mat='steel', edge='edge', **hilt):
    m = Model(name)
    y = west_hilt(m, **hilt)
    m.cbox(0, y + 0.5, width * 0.6, 1.0, 0.6, hilt.get('guard', 'armor_steel'))       # ricasso
    y = m.straight(y + 1.0, blade_len, width, 0.4, mat, edge, tip=2.2, taper=0.8)
    m.box(-0.18, y - blade_len + 1.5, -0.22, 0.18, y - 3.5, 0.22, 'steel_dark')       # fuller
    return m


def pole(m, length, mat='wood_dark', w=1.0, grip=6.0, start=0.0):
    m.grip = grip
    m.cbox(0, start + length / 2, w, length, w, mat)
    return start + length


def flames(m, y0, y1, mat='hellblaze', spread=1.8, seed=3, n=9, size=0.9):
    """Licks of flame (or dark mist) climbing a blade."""
    for i in range(n):
        t = i / max(1, n - 1)
        yy = y0 + (y1 - y0) * t
        x = spread * math.sin(i * 2.3 + seed) * (1 - 0.4 * t)
        z = 0.7 * math.cos(i * 1.7 + seed)
        m.cbox(x, yy, size * (1 - 0.35 * t), size * 1.6, size * 0.7 * (1 - 0.3 * t), mat, tilt=[0, 22.5, -22.5, 45][i % 4], cz=z)


def orbit(m, cy, r, mat, n=10, cx=0.0, size=0.7):
    for i in range(n):
        a = i * 2 * math.pi / n
        m.cbox(cx + r * math.cos(a), cy + r * math.sin(a), size * 1.6, size, size * 0.6, mat, tilt=(i % 4) * 22.5)


def rays(m, cx, cy, r, mat, n=8, length=2.4, w=0.5):
    for i in range(n):
        a = i * 2 * math.pi / n
        m.cbox(cx + (r + length / 2) * math.cos(a), cy + (r + length / 2) * math.sin(a), w, length, w, mat,
               tilt=math.degrees(a) - 90)


def ball(m, cx, cy, r, mat, cz=0.0):
    """A chunky sphere: three crossed boxes."""
    m.cbox(cx, cy, 2 * r, 2 * r * 0.7, 2 * r * 0.7, mat, cz=cz)
    m.cbox(cx, cy, 2 * r * 0.7, 2 * r, 2 * r * 0.7, mat, cz=cz)
    m.cbox(cx, cy, 2 * r * 0.7, 2 * r * 0.7, 2 * r, mat, cz=cz)


# ============================================================================== Lostvayne (Meliodas)
def dragon_handle():
    """The broken sword Meliodas fought with for ten years: a dragon-headed guard and a stump of blade."""
    m = Model('dragon_handle')
    y = m.pommel(0, 'armor_steel', 1.4, 0.8)
    m.cbox(0, y + 2.0, 1.0, 4.0, 1.0, 'leather_black')
    m.grip = y + 2.0
    y += 4.0
    # dragon head guard: a snout reaching forward over the blade, horns sweeping back
    m.cbox(0, y + 0.6, 3.4, 1.2, 1.5, 'armor_steel')
    m.cbox(1.6, y + 1.5, 1.6, 1.0, 1.2, 'armor_steel', tilt=22.5)          # snout
    m.cbox(2.3, y + 2.1, 0.9, 0.6, 0.9, 'armor_steel')
    m.cbox(-1.9, y - 0.2, 0.6, 2.0, 0.6, 'armor_steel', tilt=-22.5)        # horn
    m.cbox(1.4, y + 1.2, 0.3, 0.3, 1.25, 'emerald')                       # eye
    y += 1.2
    # broken blade: a short stump that ends in a jagged break
    m.box(-0.9, y, -0.22, 0.9, y + 3.2, 0.22, 'steel')
    m.box(-0.9, y + 3.2, -0.2, 0.1, y + 4.0, 0.2, 'steel')
    m.box(0.1, y + 3.2, -0.2, 0.9, y + 3.6, 0.2, 'chipped')
    m.box(-0.9, y + 4.0, -0.18, -0.4, y + 4.5, 0.18, 'chipped')
    return m


def lostvayne_base(m, blade_mat='lostvayne', edge_mat='lostvayne_edge'):
    y = m.pommel(0, 'gold_dark', 1.3, 0.9)
    m.cbox(0, y + 2.2, 1.0, 4.4, 1.0, 'wrap_red')
    m.grip = y + 2.2
    y += 4.4
    # ornate hilt: a ring guard with dragon wings
    m.cbox(0, y + 0.45, 4.6, 0.9, 1.2, 'gold_dark')
    for s in (-1, 1):
        m.cbox(s * 2.6, y + 1.0, 1.2, 1.6, 0.9, 'gold_dark', tilt=-s * 22.5)
        m.cbox(s * 3.2, y + 1.9, 0.6, 1.2, 0.6, 'gold_dark', tilt=-s * 45)
    m.cbox(0, y + 0.45, 1.1, 1.1, 1.35, 'emerald', tilt=45)
    y += 0.9
    # short, broad blade, widening a touch before a sharp angled point
    for i, w in enumerate((1.9, 2.0, 2.1, 2.1, 2.0)):
        m.box(-w / 2, y + i * 2.0, -0.25, w / 2 - 0.35, y + (i + 1) * 2.0, 0.25, blade_mat)
        m.box(w / 2 - 0.35, y + i * 2.0, -0.18, w / 2, y + (i + 1) * 2.0, 0.18, edge_mat)
        m.box(-w / 2 - 0.25, y + i * 2.0, -0.16, -w / 2, y + (i + 1) * 2.0, 0.16, edge_mat)
    y += 10
    m.box(-1.0, y, -0.22, 0.9, y + 1.0, 0.22, edge_mat)
    m.box(-0.7, y + 1.0, -0.2, 0.5, y + 2.0, 0.2, edge_mat)
    m.box(-0.35, y + 2.0, -0.16, 0.15, y + 2.8, 0.16, edge_mat)
    m.box(-0.12, y - 9.6, -0.27, 0.12, y - 0.5, 0.27, 'steel_dark')          # fuller
    return m, y + 2.8


def lostvayne():
    m = Model('lostvayne')
    lostvayne_base(m)
    return m


def lostvayne_assault():
    """Assault Mode: the blade blackened by darkness, wreathed in Hellblaze."""
    m = Model('lostvayne_assault')
    _, top = lostvayne_base(m, 'demon_black', 'black_edge')
    flames(m, 7, top + 1, 'hellblaze', spread=1.6, n=10)
    flames(m, 9, top - 1, 'darkness', spread=2.2, seed=7, n=6, size=0.7)
    m.cbox(0, 1.5, 0.4, 0.4, 1.3, 'demon_mark')
    return m


# ============================================================================== Gideon (Diane)
def gideon_build(name, head_mat='gideon_iron', band='gideon_band', extra=0):
    m = Model(name)
    end = pole(m, 22, 'wood_dark', w=1.3, grip=5)
    for yy in (2.0, 9.0, 16.0):
        m.cbox(0, yy, 1.6, 0.6, 1.6, band)
    m.cbox(0, 0.3, 1.8, 0.6, 1.8, band)
    # war hammer head: a big drum lying across the haft
    hx, hy = 0, end + 2.2
    m.cbox(hx, hy, 10, 5.6, 5.6, head_mat)
    m.cbox(hx, hy, 8.6, 6.2, 4.6, head_mat)
    for s in (-1, 1):
        m.cbox(hx + s * 4.6, hy, 1.0, 6.4, 6.4, band)
        m.cbox(hx + s * 5.4, hy, 0.6, 4.6, 4.6, head_mat)
    m.cbox(hx, hy, 2.0, 6.0, 6.0, band)
    if extra >= 1:   # Heavy Metal: the head hardened to gleaming metal, spikes on the faces
        for s in (-1, 1):
            m.cbox(hx + s * 6.3, hy, 1.4, 2.2, 2.2, 'armor_silver')
            m.cbox(hx + s * 7.2, hy, 0.8, 1.2, 1.2, 'armor_silver')
        for k in range(3):
            m.cbox(hx - 2.6 + k * 2.6, hy + 3.4, 1.0, 1.2, 1.0, 'armor_silver')
    if extra >= 2:   # Drole's trial: earth grafted onto the hammer, glowing runes
        for k, (dx, dy) in enumerate(((-3, 4.2), (3.2, 4.0), (-4.2, -3.6), (3.6, -3.8), (0, 4.8))):
            m.cbox(hx + dx, hy + dy, 2.2, 1.6, 2.4, 'giant_stone', tilt=(k % 3) * 22.5)
        for dx in (-2.6, 0, 2.6):
            m.cbox(hx + dx, hy, 0.6, 3.2, 6.25, 'fairy_glow')
        m.cbox(0, end - 1, 2.2, 1.2, 2.2, 'earth')
    return m


def gideon():
    return gideon_build('gideon')


def gideon_heavy_metal():
    return gideon_build('gideon_heavy_metal', 'armor_steel', 'gold', 1)


def gideon_drole():
    return gideon_build('gideon_drole', 'gideon_iron', 'gold', 2)


# ============================================================================== Courechouse (Ban)
def courechouse_build(name, sections, mat='courechouse', aura=None):
    """A sectioned staff whose segments are joined by chain links."""
    m = Model(name)
    m.grip = 3.0
    y = 0.0
    for i in range(sections):
        m.cbox(0, y + 3.0, 1.0, 6.0, 1.0, mat)
        m.cbox(0, y + 0.3, 1.25, 0.6, 1.25, 'gold_dark')
        m.cbox(0, y + 5.7, 1.25, 0.6, 1.25, 'gold_dark')
        y += 6.0
        if i < sections - 1:
            m.cbox(0.15, y + 0.4, 0.5, 0.8, 0.25, 'chain')
            m.cbox(0.15, y + 1.0, 0.25, 0.8, 0.5, 'chain')
            y += 1.4
    m.cbox(0, y + 0.4, 1.4, 0.8, 1.4, 'gold')
    if aura:
        flames(m, 4, y, aura, spread=1.4, n=8, size=0.7)
    return m


def courechouse_three():
    return courechouse_build('courechouse_three', 3, 'wood_dark')


def courechouse():
    return courechouse_build('courechouse', 4)


def courechouse_purgatory():
    m = courechouse_build('courechouse_purgatory', 4, 'blood', aura='demon_red')
    for k in range(4):
        m.cbox(1.2, 4 + k * 7.4, 0.6, 1.4, 0.3, 'bone', tilt=-22.5)
    return m


# ============================================================================== Chastiefol (King)
def chastiefol_pillow():
    """Chastiefol's resting form, a plush pillow with the Grizzly emblem."""
    m = Model('chastiefol_pillow')
    m.grip = 2.0
    m.cbox(0, 2.0, 1.0, 3.6, 1.0, 'chastiefol')                     # the hand-hold
    m.cbox(0, 9.0, 8.6, 10.4, 4.2, 'cloth_green')
    m.cbox(0, 9.0, 9.4, 9.6, 3.4, 'cloth_green')
    m.cbox(0, 9.0, 7.8, 11.2, 3.6, 'cloth_green')
    for (dx, dy) in ((-4.4, 4.0), (4.4, 4.0), (-4.4, 14.0), (4.4, 14.0)):  # corner tassels
        m.cbox(dx, dy, 1.2, 1.2, 1.2, 'rope_gold')
    m.cbox(0, 9.0, 3.4, 3.4, 4.4, 'chastiefol')                     # grizzly crest
    m.cbox(-1.2, 10.8, 1.0, 1.0, 4.5, 'chastiefol')
    m.cbox(1.2, 10.8, 1.0, 1.0, 4.5, 'chastiefol')
    return m


def chastiefol_spear():
    """First form, Spirit Spear Chastiefol: a long leaf-bladed spear of Sacred Tree wood."""
    m = Model('chastiefol_spear')
    end = pole(m, 20, 'sacred_wood', w=1.0, grip=6)
    m.cbox(0, 0.4, 1.4, 0.8, 1.4, 'chastiefol')
    m.cbox(0, end + 0.4, 2.2, 0.8, 1.5, 'chastiefol')
    m.cbox(0, end + 1.2, 1.4, 0.8, 1.2, 'chastiefol')
    # leaf blade: widens then narrows to a long point
    y = end + 1.6
    for i, w in enumerate((1.4, 2.4, 3.0, 2.8, 2.2, 1.4, 0.7)):
        m.cbox(0, y + i * 1.2 + 0.6, w, 1.2, 0.4, 'chastiefol' if i % 3 else 'fairy_leaf')
    m.box(-0.1, y, -0.25, 0.1, y + 8.0, 0.25, 'sacred_wood')
    return m


def chastiefol_true():
    """The awakened Fairy King's Chastiefol: a great spear crowned with leaves and pollen light."""
    m = chastiefol_spear()
    m.name = 'chastiefol_true'
    y = 23.0
    for s in (-1, 1):
        for k in range(3):
            m.cbox(s * (2.2 + k * 0.9), y - 1.6 + k * 1.4, 2.2, 0.8, 0.3, 'fairy_leaf', tilt=-s * (45 - k * 22.5))
    orbit(m, 26.5, 3.2, 'pollen', n=8, size=0.6)
    for k in range(5):
        m.cbox(0.9 * math.sin(k * 1.3), 4 + k * 3.4, 0.5, 0.5, 1.3, 'fairy_glow', cz=0.0)
    return m


# ============================================================================== Herritt (Gowther)
def herritt():
    m = Model('herritt')
    Z._bow(m, 7, 'herritt')
    m.cbox(0, 8, 1.6, 1.6, 1.1, 'amethyst', tilt=45)
    return m


def herritt_nightmare():
    """Herritt at full draw: twin bows of light, arrows of pink light nocked."""
    m = Model('herritt_nightmare')
    Z._bow(m, 9, 'herritt', wings=2)
    m.cbox(0, 8, 2.0, 2.0, 1.1, 'amethyst', tilt=45)
    for k in (-1, 1):
        m.cbox(1.4, 8 + k * 1.2, 6.0, 0.3, 0.3, 'herritt')
        m.cbox(4.6, 8 + k * 1.2, 0.8, 0.8, 0.3, 'herritt', tilt=45)
    return m


# ============================================================================== Aldan (Merlin)
def merlin_staff(name, orb=None, rings=0):
    m = Model(name)
    end = pole(m, 20, 'lacquer_purple', w=0.9, grip=6)
    m.cbox(0, 0.4, 1.3, 0.8, 1.3, 'gold')
    for yy in (7.0, 14.0):
        m.cbox(0, yy, 1.2, 0.5, 1.2, 'gold')
    # a crescent head that cradles the orb
    for k in range(5):
        a = math.radians(200 + k * 35)
        m.cbox(2.4 * math.cos(a), end + 2.6 + 2.4 * math.sin(a), 1.2, 0.8, 0.8, 'gold', tilt=math.degrees(a) + 90)
    m.cbox(0, end + 0.3, 1.4, 0.8, 1.4, 'gold')
    if orb:
        ball(m, 0, end + 3.0, 1.6, orb)
    for r in range(rings):
        orbit(m, end + 3.0, 3.6 + r * 1.4, 'chaos' if r else 'aldan', n=12, size=0.45)
    return m


def merlin_staff_plain():
    return merlin_staff('merlin_staff', 'amethyst')


def aldan():
    return merlin_staff('aldan', 'aldan')


def aldan_infinity():
    return merlin_staff('aldan_infinity', 'sun_core', rings=2)


# ============================================================================== Rhitta (Escanor)
def rhitta_build(name, mat='rhitta', trim='gold_dark', sun=0):
    m = Model(name)
    end = pole(m, 21, 'leather_brown' if not sun else 'rhitta_gold', w=1.2, grip=5)
    for yy in (1.0, 8.0, 15.0):
        m.cbox(0, yy, 1.5, 0.5, 1.5, trim)
    # crescent axe blade on +x, a spike on the back, a point on top
    hy = end - 3
    m.box(0.6, hy - 2, -0.35, 3.5, hy + 4, 0.35, mat)
    m.box(3.5, hy - 3.2, -0.3, 5.6, hy + 5.2, 0.3, mat)
    m.box(5.6, hy - 4.0, -0.2, 6.4, hy + 6.0, 0.2, 'edge')
    m.cbox(5.3, hy - 3.8, 1.2, 1.2, 0.5, mat, tilt=45)
    m.cbox(5.3, hy + 5.8, 1.2, 1.2, 0.5, mat, tilt=45)
    m.box(-3.0, hy, -0.3, -0.6, hy + 1.6, 0.3, mat)                     # back spike
    m.cbox(-3.4, hy + 0.8, 1.2, 1.2, 0.5, mat, tilt=45)
    m.straight(end, 3.6, 1.2, 0.5, mat, 'edge', tip=1.6)
    m.cbox(2.2, hy + 1, 2.2, 2.2, 0.8, trim, tilt=45)                   # sun emblem
    m.cbox(2.2, hy + 1, 1.2, 1.2, 0.9, 'sun' if sun else 'rhitta_gold', tilt=45)
    if sun >= 2:     # The One: Cruel Sun burning above the blade
        ball(m, 1.5, end + 6.5, 2.4, 'sun_core')
        rays(m, 1.5, end + 6.5, 2.6, 'sun', n=8, length=1.8)
    if sun >= 1:
        flames(m, hy - 4, hy + 6, 'sun', spread=0.8, n=6, size=0.6)
    return m


def rhitta_night():
    return rhitta_build('rhitta_night', 'steel_dark', 'bronze')


def rhitta():
    return rhitta_build('rhitta', 'rhitta', 'gold', 1)


def rhitta_the_one():
    return rhitta_build('rhitta_the_one', 'rhitta_gold', 'gold', 2)


# ============================================================================== Excalibur (Arthur)
def arthur_sword():
    return broadsword('arthur_sword', 14, 1.8, guard='armor_steel', wrap='leather_brown')


def excalibur():
    m = broadsword('excalibur', 17, 2.0, 'excalibur', 'edge', guard='excalibur_gold', pommel='excalibur_gold',
                   wrap='cloth_blue', guard_w=5.0)
    m.cbox(0, 6.2, 1.0, 1.0, 1.5, 'sapphire', tilt=45)
    for s in (-1, 1):
        m.cbox(s * 2.8, 5.4, 0.8, 1.4, 1.0, 'excalibur_gold', tilt=s * 22.5)
    return m


def excalibur_chaos():
    m = excalibur()
    m.name = 'excalibur_chaos'
    flames(m, 9, 26, 'chaos', spread=1.8, n=10, size=0.8)
    orbit(m, 6.2, 3.0, 'chaos', n=8, size=0.5)
    return m


# ============================================================================== Basquias (Gloxinia)
def basquias():
    m = chastiefol_spear()
    m.name = 'basquias'
    m.parts = [p[:6] + ({'chastiefol': 'moss', 'sacred_wood': 'wood_dark', 'fairy_leaf': 'dragon_green'}.get(p[6], p[6]), p[7])
               for p in m.parts]
    return m


def basquias_dark():
    """Basquias in Gloxinia's Commandment days, steeped in darkness."""
    m = basquias()
    m.name = 'basquias_dark'
    flames(m, 18, 30, 'darkness', spread=1.6, n=7, size=0.7)
    for s in (-1, 1):
        m.cbox(s * 2.6, 22, 3.2, 0.5, 0.25, 'demon_black', tilt=-s * 30)
    return m


# ============================================================================== demons
def galand_halberd(name='galand_halberd', big=0):
    m = Model(name)
    end = pole(m, 20 + big * 2, 'armor_black', w=1.2, grip=6)
    m.cbox(0, 0.4, 1.6, 0.8, 1.6, 'demon_red')
    hy = end - 2.5
    m.box(0.6, hy - 2.5, -0.35, 4.6 + big, hy + 3.5, 0.35, 'demon_black')
    m.box(4.6 + big, hy - 3.5, -0.25, 5.6 + big, hy + 4.5, 0.25, 'red_edge')
    m.box(-2.6, hy, -0.3, -0.6, hy + 1.2, 0.3, 'demon_black')
    m.straight(end, 6 + big, 1.4, 0.5, 'demon_black', 'red_edge', tip=2.2)
    if big:
        flames(m, hy - 3, hy + 5, 'demon_red', spread=1.0, n=6, size=0.7)
        m.cbox(2.2, hy + 0.5, 1.4, 1.4, 0.8, 'eye_red', tilt=45)
    return m


def galand_critical():
    return galand_halberd('galand_critical', 1)


def zeldris_sword():
    m = broadsword('zeldris_sword', 16, 1.7, 'demon_black', 'black_edge', guard='demon_black', pommel='demon_red',
                   wrap='leather_black', guard_w=4.4)
    for s in (-1, 1):
        m.cbox(s * 2.6, 5.6, 0.7, 1.6, 0.9, 'demon_black', tilt=-s * 30)
    return m


def zeldris_sword_god():
    """Zeldris with the Demon King's grace: Ominous Nebula swirling about the blade."""
    m = zeldris_sword()
    m.name = 'zeldris_sword_god'
    flames(m, 8, 24, 'darkness', spread=2.0, n=10, size=0.8)
    orbit(m, 15, 3.4, 'hellblaze', n=8, size=0.5)
    return m


def demon_king_sword():
    m = broadsword('demon_king_sword', 20, 3.0, 'demon_black', 'red_edge', guard='demon_black', pommel='demon_red',
                   wrap='leather_black', guard_w=6.0, grip=5.0)
    m.cbox(0, 7.0, 2.0, 2.0, 1.6, 'eye_red', tilt=45)
    flames(m, 10, 28, 'hellblaze', spread=2.2, n=10, size=0.9)
    return m


def chandler_cane():
    m = Model('chandler_cane')
    m.grip = 15
    m.cbox(0, 9, 0.9, 18, 0.9, 'lacquer_black')
    m.cbox(0, 0.4, 1.1, 0.8, 1.1, 'gold')
    m.cbox(0, 18.5, 1.3, 1.0, 1.3, 'gold')
    m.cbox(1.2, 19.4, 3.2, 1.0, 1.0, 'gold')
    m.cbox(2.7, 18.6, 1.0, 1.8, 1.0, 'gold')
    return m


def chandler_cane_drawn():
    """The cane drawn: a thin sword-cane blade."""
    m = Model('chandler_cane_drawn')
    m.cbox(0, 0.4, 1.1, 0.8, 1.1, 'gold')
    m.cbox(0, 2.6, 0.9, 4.4, 0.9, 'lacquer_black')
    m.grip = 2.6
    m.cbox(0, 5.0, 1.3, 0.5, 1.3, 'gold')
    m.straight(5.2, 18, 0.8, 0.25, 'steel', 'edge', tip=1.6)
    flames(m, 8, 22, 'hellblaze', spread=0.8, n=6, size=0.5)
    return m


def cusack_hilts(name='cusack_hilts', blades=0):
    m = Model(name)
    m.grip = 3.0
    m.cbox(0, 3.0, 1.0, 5.0, 1.0, 'lacquer_black')
    m.cbox(0, 0.3, 1.2, 0.6, 1.2, 'gold_dark')
    m.cbox(0, 5.7, 2.6, 0.6, 1.4, 'gold_dark')
    if blades:   # Resonant: blades of dark magic grow from the hilts
        m.straight(6.0, 16, 1.0, 0.3, 'darkness', 'void', tip=2.0)
    return m


def cusack_blades():
    return cusack_hilts('cusack_blades', 1)


def melagaland_halberd():
    m = galand_halberd('melagaland_halberd', 1)
    m.parts = [p[:6] + ({'demon_black': 'chaos', 'red_edge': 'edge', 'demon_red': 'snake_purple', 'eye_red': 'eye_purple'}.get(p[6], p[6]), p[7])
               for p in m.parts]
    return m


# ============================================================================== goddesses & the chaos knights
def liz_sword():
    return broadsword('liz_sword', 11, 1.5, guard='armor_silver', wrap='cloth_red', guard_w=3.4)


def light_sword(name, length=17, mat='holy_light'):
    m = Model(name)
    m.grip = 3.0
    m.cbox(0, 3.0, 1.0, 5.0, 1.0, 'goddess_white')
    m.cbox(0, 0.3, 1.4, 0.6, 1.4, 'gold')
    m.cbox(0, 5.7, 4.6, 0.7, 1.0, 'gold')
    for s in (-1, 1):
        m.cbox(s * 2.8, 6.2, 1.6, 0.6, 0.3, 'feather', tilt=s * 30)
    m.straight(6.1, length, 1.6, 0.3, mat, 'ark', tip=2.0, taper=0.8)
    return m


def chaos_staff(name='chaos_staff', glow_=False):
    m = Model(name)
    end = pole(m, 20, 'lacquer_black', w=0.9, grip=6)
    m.cbox(0, 0.4, 1.2, 0.8, 1.2, 'chaos')
    for k in range(4):
        a = k * math.pi / 2
        m.cbox(1.6 * math.cos(a), end + 1.6, 0.6, 3.2, 0.6, 'gold_dark', tilt=22.5 * (1 if k % 2 else -1), cz=1.6 * math.sin(a))
    ball(m, 0, end + 2.0, 1.1, 'chaos')
    if glow_:
        orbit(m, end + 2.0, 2.8, 'chaos', n=10, size=0.45)
    return m


def chaos_staff_awakened():
    return chaos_staff('chaos_staff_awakened', True)


# ============================================================================== Holy Knights
def gilthunder_sword():
    return broadsword('gilthunder_sword', 17, 1.8, guard='armor_silver', pommel='armor_silver', wrap='cloth_red', guard_w=4.6)


def gilthunder_thunder():
    m = gilthunder_sword()
    m.name = 'gilthunder_thunder'
    for k in range(7):        # forked lightning crawling up the blade
        m.cbox(1.4 * (-1) ** k, 9 + k * 2.4, 0.4, 2.6, 0.4, 'reishi_blue', tilt=(-1) ** k * 30)
    m.cbox(0, 6.4, 1.0, 1.0, 1.0, 'reishi_blue', tilt=45)
    return m


def howzer_lance():
    m = Model('howzer_lance')
    m.grip = 4.0
    m.cbox(0, 4.0, 1.0, 6.0, 1.0, 'leather_brown')
    m.cbox(0, 0.5, 1.4, 1.0, 1.4, 'armor_steel')
    # a cone-shaped jousting lance with a round vamplate guard
    m.cbox(0, 7.4, 4.4, 0.8, 4.4, 'armor_steel')
    m.cbox(0, 7.4, 3.4, 0.9, 3.4, 'armor_silver')
    for i in range(7):
        w = 2.6 - i * 0.34
        m.cbox(0, 8.8 + i * 2.2, w, 2.2, w, 'armor_silver' if i % 2 else 'armor_steel')
    return m


def howzer_tempest():
    m = howzer_lance()
    m.name = 'howzer_tempest'
    for i in range(9):        # spiralling wind
        a = i * 0.9
        m.cbox(2.6 * math.cos(a), 9 + i * 1.6, 1.4, 0.5, 0.3, 'reishi_white', tilt=(i % 4) * 22.5, cz=2.0 * math.sin(a))
    return m


def dreyfus_sword():
    return broadsword('dreyfus_sword', 19, 2.4, guard='armor_gold', pommel='armor_gold', wrap='leather_black', guard_w=5.2, grip=5.0)


def dreyfus_fraudrin():
    m = dreyfus_sword()
    m.name = 'dreyfus_fraudrin'
    m.parts = [p[:6] + ({'steel': 'demon_black', 'edge': 'red_edge'}.get(p[6], p[6]), p[7]) for p in m.parts]
    flames(m, 9, 27, 'darkness', spread=1.8, n=8, size=0.8)
    return m


def hendrickson_sword():
    return broadsword('hendrickson_sword', 12, 1.5, guard='armor_steel', wrap='leather_black', guard_w=3.4)


def hendrickson_acid():
    m = hendrickson_sword()
    m.name = 'hendrickson_acid'
    for k in range(6):
        m.cbox(0.9 * math.sin(k * 2), 9 + k * 2.2, 0.8, 1.2, 0.8, 'poison', tilt=22.5 * k)
    return m


def guila_rapier():
    m = Model('guila_rapier')
    y = m.pommel(0, 'armor_silver', 1.2, 0.8)
    m.cbox(0, y + 2.0, 0.9, 4.0, 0.9, 'leather_black')
    m.grip = y + 2.0
    y += 4.0
    for k in range(5):           # a swept cup-hilt
        a = math.radians(-60 + k * 30)
        m.cbox(1.6 * math.cos(a), y + 0.6 + 1.6 * math.sin(a) * 0.5, 0.4, 1.4, 0.4, 'armor_silver', tilt=math.degrees(a))
    m.cbox(0, y + 0.3, 3.6, 0.6, 1.2, 'armor_silver')
    m.straight(y + 0.6, 18, 0.6, 0.25, 'steel', None, tip=1.6)
    return m


def guila_explosion():
    m = guila_rapier()
    m.name = 'guila_explosion'
    for k in range(5):
        ball(m, 0, 9 + k * 3.6, 0.6, 'ember')
    return m


def jericho_sword():
    return broadsword('jericho_sword', 14, 1.4, guard='armor_steel', wrap='cloth_navy', guard_w=3.8)


def jericho_blizzard():
    m = jericho_sword()
    m.name = 'jericho_blizzard'
    for k in range(6):
        m.cbox(1.2 * (-1) ** k, 9 + k * 2.6, 1.0, 1.8, 0.6, 'ice', tilt=45)
    return m


def ruin_staff():
    m = Model('ruin_staff')
    end = pole(m, 18, 'wood', w=0.9, grip=6)
    orbit(m, end + 3.2, 3.0, 'gold', n=12, size=0.55)
    m.cbox(0, end + 3.2, 1.4, 1.8, 1.4, 'gold')          # the bell
    m.cbox(0, end + 2.0, 1.8, 0.6, 1.8, 'gold')
    return m


def golgius_blades():
    m = Model('golgius_blades')
    m.grip = 3.0
    m.cbox(0, 3.0, 1.0, 5.0, 1.0, 'leather_black')
    for k in range(6):            # crescent blade
        a = math.radians(-70 + k * 28)
        m.cbox(4.0 * math.cos(a) - 2.0, 10 + 4.0 * math.sin(a), 1.6, 0.8, 0.3, 'steel' if k not in (0, 5) else 'edge',
               tilt=math.degrees(a) + 90)
    m.cbox(0, 6.2, 1.6, 1.4, 1.0, 'armor_steel')
    return m


def simon_katana():
    m = Model('simon_katana')
    m.katana(wrap='wrap_black', guard='round', guard_mat='iron', blade_len=22, tsuka_len=6, pommel='iron', size=2.6, curve=0.04)
    return m


def hugo_axe():
    m = Model('hugo_axe')
    end = pole(m, 10, 'leather_black', w=1.1, grip=4)
    orbit(m, end + 3.4, 3.4, 'steel', n=14, size=0.8)
    for i in range(14):
        a = i * 2 * math.pi / 14
        m.cbox(4.4 * math.cos(a), end + 3.4 + 4.4 * math.sin(a), 0.6, 0.6, 0.2, 'edge', tilt=45)
    ball(m, 0, end + 3.4, 1.0, 'armor_steel')
    return m


def isolde_morning_star():
    m = Model('isolde_morning_star')
    end = pole(m, 9, 'cloth_pink', w=1.0, grip=4)
    ball(m, 0, end + 2.0, 1.8, 'armor_silver')
    rays(m, 0, end + 2.0, 1.6, 'armor_silver', n=8, length=1.4, w=0.5)
    return m


# ============================================================================== Four Knights of the Apocalypse
def percival_sword():
    m = Model('percival_sword')
    m.grip = 2.5
    m.cbox(0, 2.5, 0.9, 4.0, 0.9, 'leather_brown')
    m.cbox(0, 4.8, 3.0, 0.6, 1.0, 'wood')
    m.straight(5.1, 9, 1.3, 0.3, 'steel', 'edge', tip=1.6)
    return m


def force_circular():
    """Percival's Force Circular: a hilt that grows a ring-shaped blade of Hope."""
    m = Model('force_circular')
    m.grip = 3.0
    m.cbox(0, 3.0, 1.0, 5.0, 1.0, 'leather_brown')
    m.cbox(0, 5.8, 2.6, 0.6, 1.2, 'gold')
    for i in range(16):
        a = i * 2 * math.pi / 16
        m.cbox(5.0 * math.cos(a), 12 + 5.0 * math.sin(a), 2.2, 1.0, 0.35, 'holy_light' if i % 2 else 'ark', tilt=math.degrees(a) + 90)
    m.cbox(0, 7.4, 0.6, 2.6, 0.4, 'ark')
    return m


def force_circular_hope():
    m = force_circular()
    m.name = 'force_circular_hope'
    orbit(m, 12, 7.0, 'sun_core', n=12, size=0.6)
    ball(m, 0, 12, 1.4, 'holy_light')
    return m


def shirojika():
    m = Model('shirojika')
    m.katana(wrap='wrap_white', guard='oval', guard_mat='silver', blade_len=19, pommel='silver', size=2.6, blade_mat='white_steel', curve=0.03)
    return m


def shirojika_hazy_moon():
    m = shirojika()
    m.name = 'shirojika_hazy_moon'
    for s in (-1, 1):           # Lancelot's fairy wings of light around the blade
        m.cbox(s * 2.6, 16, 3.0, 6.0, 0.2, 'fairy_glow', tilt=-s * 22.5)
    flames(m, 10, 26, 'reishi_white', spread=1.4, n=8, size=0.6)
    return m


def rhitta_sword():
    """Gawain's Sacred Sword Rhitta: a broad golden blade with a sun guard."""
    m = broadsword('rhitta_sword', 17, 2.2, 'rhitta_gold', 'edge', guard='gold', pommel='gold', wrap='cloth_red', guard_w=4.4)
    m.cbox(0, 6.0, 2.4, 2.4, 1.2, 'sun', tilt=45)
    return m


def rhitta_sword_dawn():
    m = rhitta_sword()
    m.name = 'rhitta_sword_dawn'
    flames(m, 9, 26, 'sun', spread=1.6, n=10, size=0.8)
    ball(m, 0, 28.5, 1.2, 'sun_core')
    return m


def tristan_sword():
    return broadsword('tristan_sword', 14, 1.6, guard='armor_gold', pommel='armor_gold', wrap='cloth_blue', guard_w=4.0)


def tristan_sword_awakened():
    """Tristan's sword lit by both his goddess light and his demon darkness."""
    m = tristan_sword()
    m.name = 'tristan_sword_awakened'
    flames(m, 9, 16, 'holy_light', spread=1.2, n=5, size=0.7)
    flames(m, 16, 23, 'darkness', spread=1.2, n=5, size=0.7, seed=5)
    for s in (-1, 1):
        m.cbox(s * 3.0, 6.0, 2.4, 0.5, 0.2, 'feather', tilt=s * 22.5)
    return m


def guard_oldman():
    """Donny's shield-gauntlet."""
    m = Model('guard_oldman')
    m.grip = 4
    m.cbox(0, 4, 2.2, 6, 2.2, 'leather_brown')
    m.cbox(0, 9, 6.4, 8.0, 1.0, 'armor_steel')
    m.cbox(0, 9, 5.0, 9.0, 1.1, 'armor_steel')
    m.cbox(0, 9, 2.0, 2.0, 1.4, 'gold', tilt=45)
    return m


def spirit_spear(name, head='fairy_leaf', shaft='sacred_wood', glow_='fairy_glow', true=False):
    m = Model(name)
    end = pole(m, 18, shaft, w=0.9, grip=6)
    m.cbox(0, end + 0.4, 2.0, 0.8, 1.2, 'gold')
    m.straight(end + 0.8, 7, 1.8, 0.35, head, glow_, tip=2.4, taper=0.85)
    if true:
        orbit(m, end + 4, 3.0, glow_, n=8, size=0.5)
    return m


def magliastira():
    return spirit_spear('magliastira', 'sapphire', 'wood_dark', 'reishi_blue')


def darrenheart():
    return spirit_spear('darrenheart', 'petal_dark', 'sacred_wood', 'sakura_glow')


def spirit_spear_pendant():
    """Nasiens' pendant that unfolds into a spirit spear dripping with venom."""
    return spirit_spear('spirit_spear_pendant', 'poison', 'moss', 'poison', true=True)


def spirit_spear_necklace():
    return spirit_spear('spirit_spear_necklace', 'emerald', 'sacred_wood', 'fairy_glow', true=True)


def mirage_stinger():
    """Anne's rapier."""
    m = guila_rapier()
    m.name = 'mirage_stinger'
    m.parts = [p[:6] + ({'armor_silver': 'gold', 'leather_black': 'cloth_red'}.get(p[6], p[6]), p[7]) for p in m.parts]
    return m


def soul_free():
    m = broadsword('soul_free', 15, 1.4, 'amethyst', 'herritt', guard='gold_dark', wrap='lacquer_purple', guard_w=3.6)
    return m


def gram():
    m = broadsword('gram', 18, 2.0, 'steel', 'edge', guard='gold', pommel='gold', wrap='cloth_blue', guard_w=5.0)
    m.cbox(0, 6.2, 1.2, 1.2, 1.4, 'ruby', tilt=45)
    return m


def brunhild_spear():
    m = Model('brunhild_spear')
    end = pole(m, 19, 'armor_white', w=0.9, grip=6)
    m.cbox(0, end + 0.4, 2.6, 0.8, 1.2, 'gold')
    for s in (-1, 1):
        m.cbox(s * 1.8, end + 1.4, 1.8, 0.5, 0.2, 'feather', tilt=-s * 30)
    m.straight(end + 0.8, 7, 1.4, 0.3, 'silver', 'edge', tip=2.4)
    return m


def carnwennan():
    m = Model('carnwennan')
    y = west_hilt(m, 3.4, 'cloth_black', 3.0, 'gold_dark', 'gold_dark')
    m.straight(y, 8, 1.4, 0.3, 'black_steel', 'black_edge', tip=1.6, taper=0.8)
    return m


def winged_sword():
    m = broadsword('winged_sword', 15, 1.8, 'silver', 'edge', guard='gold', wrap='cloth_white', guard_w=3.0)
    for s in (-1, 1):
        for k in range(3):
            m.cbox(s * (2.4 + k * 0.9), 5.2 + k * 0.8, 1.6, 0.5, 0.25, 'feather', tilt=-s * (22.5 + k * 11))
    return m


def staff_four_elements():
    m = Model('staff_four_elements')
    end = pole(m, 19, 'wood', w=0.9, grip=6)
    for k, mat in enumerate(('flame', 'ice', 'fairy_leaf', 'earth')):
        a = k * math.pi / 2
        ball(m, 1.6 * math.cos(a), end + 1.8 + 1.6 * math.sin(a), 0.7, mat)
    m.cbox(0, end + 0.3, 1.4, 0.6, 1.4, 'gold')
    return m


def heat_fork():
    m = Model('heat_fork')
    end = pole(m, 18, 'iron', w=0.8, grip=6)
    m.cbox(0, end + 0.4, 3.6, 0.8, 0.8, 'iron')
    for dx in (-1.4, 0, 1.4):
        m.straight(end + 0.8, 5 if dx else 6, 0.5, 0.3, 'ember', 'flame', tip=1.2)
    return m


def sennett_dagger():
    m = Model('sennett_dagger')
    y = west_hilt(m, 3.0, 'leather_brown', 2.4, 'bronze', 'bronze')
    m.straight(y, 7, 1.0, 0.3, 'steel', 'edge', tip=1.4, taper=0.8)
    return m


def ouroboros():
    """Percival's grandfather's gift: a ring pendant of a serpent eating its tail."""
    m = Model('ouroboros')
    m.grip = 3
    m.cbox(0, 3, 0.4, 6, 0.4, 'rope')
    for i in range(14):
        a = i * 2 * math.pi / 14
        m.cbox(3.0 * math.cos(a), 10 + 3.0 * math.sin(a), 1.4, 0.9, 0.8, 'gold' if i else 'ruby', tilt=math.degrees(a) + 90)
    return m


def incantation_orb():
    m = Model('incantation_orb')
    m.grip = 2.0
    m.cbox(0, 2.0, 1.0, 3.6, 1.0, 'gold_dark')
    ball(m, 0, 6.0, 2.2, 'sapphire')
    return m


def sequence():
    """Arthur's chaos crown-orbs (Sequence), held as a focus."""
    m = Model('sequence')
    m.grip = 2.0
    m.cbox(0, 2.0, 1.0, 3.6, 1.0, 'gold')
    for k in range(5):
        ball(m, 2.2 * math.cos(k * 1.26), 7 + 2.2 * math.sin(k * 1.26), 0.7, 'chaos')
    return m


def fairy_bow():
    m = Model('fairy_bow')
    Z._bow(m, 7, 'sacred_wood')
    m.cbox(0, 8, 1.4, 1.4, 1.1, 'fairy_glow', tilt=45)
    return m


def broadsword_plain():
    return broadsword('holy_knight_sword', 15, 1.8, guard='armor_steel', wrap='leather_brown')


def broadsword_dark():
    m = broadsword('holy_knight_sword_dark', 15, 1.8, 'demon_black', 'black_edge', guard='armor_black', wrap='leather_black')
    flames(m, 9, 22, 'darkness', spread=1.4, n=7, size=0.7)
    return m


def satellite_cannon():
    m = Model('satellite_cannon')
    m.grip = 3
    m.cbox(0, 3, 1.2, 5, 1.2, 'gun_black')
    m.cbox(1.6, 7.5, 3.2, 8.0, 3.2, 'armor_steel')
    m.cbox(1.6, 12.0, 2.4, 1.5, 2.4, 'reishi_blue')
    return m


# ============================================================================== table
def S(id, name, fn, dmg, spd, reach=0.0, hp=1.0, shout=None, rarity='common'):
    return dict(id=id, name=name, fn=fn, damage=dmg, speed=spd, reach=reach, mob_health=hp, shout=shout, rarity=rarity)


def W(id, name, owner, effect, *stages, label='weapon'):
    return dict(id=id, name=name, owner=owner, effect=effect, stages=list(stages), label=label)


WEAPONS = [
    W('lostvayne', 'Lostvayne', 'meliodas', 'slash',
      S('dragon_handle', 'Dragon Handle', dragon_handle, 7, -2.0),
      S('lostvayne', 'Lostvayne (Sacred Treasure)', lostvayne, 11, -1.6, 0.3, 0.7, 'Lostvayne! Pilot Phantoms!', 'rare'),
      S('assault', 'Lostvayne (Assault Mode)', lostvayne_assault, 17, -1.4, 0.5, 0.35, "I'll show you true despair.", 'epic'),
      label='sacred_treasure'),
    W('gideon', 'Gideon', 'diane', 'cloud',
      S('gideon', 'War Hammer Gideon', gideon, 12, -3.2, 1.0),
      S('heavy_metal', 'Gideon (Heavy Metal)', gideon_heavy_metal, 16, -3.2, 1.0, 0.7, 'Heavy Metal!', 'rare'),
      S('drole', "Gideon (Drole's Trial)", gideon_drole, 21, -3.0, 1.5, 0.35, 'Ground Gladius!', 'epic'),
      label='sacred_treasure'),
    W('courechouse', 'Courechouse', 'ban', 'chain',
      S('three', 'Three-Section Staff', courechouse_three, 7, -2.2, 1.5),
      S('courechouse', 'Courechouse (Sacred Treasure)', courechouse, 10, -2.0, 2.5, 0.7, 'Fox Hunt!', 'rare'),
      S('purgatory', 'Courechouse (Purgatory)', courechouse_purgatory, 15, -1.8, 3.0, 0.35, 'Snatch... everything!', 'epic'),
      label='sacred_treasure'),
    W('chastiefol', 'Chastiefol', 'king', 'slash',
      S('pillow', 'Chastiefol (Guardian Pillow)', chastiefol_pillow, 5, -2.0),
      S('spear', 'Spirit Spear Chastiefol', chastiefol_spear, 11, -2.6, 2.0, 0.7, 'Chastiefol, first form: Spirit Spear!', 'rare'),
      S('true', 'Chastiefol (True Spirit Spear)', chastiefol_true, 17, -2.4, 3.0, 0.35, 'Fairy King\'s Forest, answer me!', 'epic'),
      label='sacred_treasure'),
    W('herritt', 'Herritt', 'gowther', 'chain',
      S('herritt', 'Twin Bow Herritt', herritt, 7, -1.2),
      S('nightmare', 'Herritt (Nightmare Teller)', herritt_nightmare, 12, -1.0, 0.5, 0.5, 'Nightmare Teller.', 'epic'),
      label='sacred_treasure'),
    W('aldan', 'Aldan', 'merlin', 'lightning',
      S('staff', "Merlin's Staff", merlin_staff_plain, 6, -2.0),
      S('aldan', 'Morning Star Aldan', aldan, 10, -2.0, 0.5, 0.7, 'Aldan, fly.', 'rare'),
      S('infinity', 'Aldan (Infinity)', aldan_infinity, 15, -1.8, 1.0, 0.35, 'Infinity. My spells never end.', 'epic'),
      label='sacred_treasure'),
    W('rhitta', 'Rhitta', 'escanor', 'flame',
      S('night', 'Divine Axe Rhitta (Night)', rhitta_night, 8, -3.2, 0.5),
      S('rhitta', 'Divine Axe Rhitta (Sunshine)', rhitta, 15, -3.0, 1.0, 0.7, 'Who decided that?', 'rare'),
      S('the_one', 'Divine Axe Rhitta (The One)', rhitta_the_one, 22, -2.8, 1.0, 0.35, 'The One... Escanor!', 'epic'),
      label='sacred_treasure'),
    W('excalibur', 'Excalibur', 'arthur_pendragon', 'nullify',
      S('knight', "Arthur's Sword", arthur_sword, 7, -2.4),
      S('excalibur', 'Holy Sword Excalibur', excalibur, 13, -2.2, 0.5, 0.7, 'Excalibur, lend me your strength!', 'rare'),
      S('chaos', 'Excalibur (King of Chaos)', excalibur_chaos, 19, -2.0, 1.0, 0.35, 'Chaos, obey your king.', 'epic')),
    W('basquias', 'Basquias', 'gloxinia', 'festering',
      S('basquias', 'Spirit Spear Basquias', basquias, 13, -2.4, 2.0),
      S('dark', 'Basquias (Commandment of Repose)', basquias_dark, 18, -2.2, 2.5, 0.5, 'Basquias, fourth form: Exterminate Ray!', 'epic')),
    W('galand_halberd', 'Critical Over Halberd', 'galand', 'execute',
      S('halberd', "Galand's Halberd", galand_halberd, 14, -3.0, 1.0),
      S('critical', 'Halberd (Critical Over)', galand_critical, 20, -2.8, 1.5, 0.5, 'Critical Over!', 'epic')),
    W('zeldris_sword', "Zeldris' Sword", 'zeldris', 'execute',
      S('sword', "Zeldris' Sword", zeldris_sword, 13, -2.2),
      S('god', "Zeldris' Sword (God)", zeldris_sword_god, 19, -2.0, 1.0, 0.45, 'Ominous Nebula.', 'epic')),
    W('demon_king_sword', "Demon King's Broadsword", 'demon_king', 'execute',
      S('sword', "Demon King's Broadsword", demon_king_sword, 24, -2.8, 1.5, rarity='epic')),
    W('chandler_cane', 'Sword Cane', 'chandler', 'nullify',
      S('cane', "Chandler's Cane", chandler_cane, 8, -2.0),
      S('drawn', 'Sword Cane (Drawn)', chandler_cane_drawn, 16, -1.6, 1.0, 0.5, 'Young Master, I shall end this.', 'epic')),
    W('cusack_hilts', 'Dual Sword Hilts', 'cusack', 'slash',
      S('hilts', 'Dual Sword Hilts', cusack_hilts, 8, -1.6),
      S('blades', 'Dual Sword Hilts (Resonant)', cusack_blades, 16, -1.6, 0.5, 0.5, 'Resonant.', 'epic')),
    W('melagaland_halberd', 'Chaos Halberd', 'melagaland', 'festering',
      S('halberd', 'Chaos Halberd', melagaland_halberd, 18, -2.8, 1.5, rarity='epic')),
    W('liz_sword', "Liz's Sword", 'liz', 'simple', S('sword', "Liz's Sword", liz_sword, 7, -2.0)),
    W('ark_sword', 'Ark Blade', 'ludociel', 'exorcist',
      S('blade', 'Blade of Light', lambda: light_sword('ark_blade'), 12, -2.0),
      S('flash', 'Blade of Light (Flash)', lambda: light_sword('ark_blade_flash', 20, 'sun_core'), 17, -1.8, 1.0, 0.5, 'Flash!', 'epic')),
    W('chaos_staff', 'Chaos Staff', None, 'nullify',
      S('staff', 'Chaos Staff', chaos_staff, 8, -2.2),
      S('awakened', 'Chaos Staff (Awakened)', chaos_staff_awakened, 13, -2.0, 0.5, 0.5, 'Chaos, answer!', 'rare')),
    W('gilthunder_sword', "Gilthunder's Sword", 'gilthunder', 'lightning',
      S('sword', "Gilthunder's Sword", gilthunder_sword, 9, -2.4),
      S('thunderbolt', "Gilthunder's Sword (Thunderbolt)", gilthunder_thunder, 13, -2.2, 0.5, 0.6, 'Thunderbolt!', 'rare')),
    W('howzer_lance', "Howzer's Lance", 'howzer', 'cloud',
      S('lance', "Howzer's Lance", howzer_lance, 9, -2.8, 1.5),
      S('tempest', "Howzer's Lance (Tempest)", howzer_tempest, 13, -2.6, 2.0, 0.6, 'Tempest!', 'rare')),
    W('dreyfus_sword', "Dreyfus' Sword", 'dreyfus', 'execute',
      S('sword', "Dreyfus' Sword", dreyfus_sword, 11, -2.8),
      S('fraudrin', "Dreyfus' Sword (Fraudrin)", dreyfus_fraudrin, 16, -2.6, 0.5, 0.5, 'Full Size!', 'epic')),
    W('hendrickson_sword', "Hendrickson's Sword", 'hendrickson', 'festering',
      S('sword', "Hendrickson's Sword", hendrickson_sword, 8, -2.0),
      S('acid', "Hendrickson's Sword (Acid)", hendrickson_acid, 12, -2.0, 0.5, 0.6, 'Acid Down!', 'rare')),
    W('guila_rapier', "Guila's Rapier", 'guila', 'explode',
      S('rapier', "Guila's Rapier", guila_rapier, 8, -1.6, 0.5),
      S('explosion', "Guila's Rapier (Explosion)", guila_explosion, 12, -1.6, 0.5, 0.6, 'Explosion!', 'rare')),
    W('jericho_sword', "Jericho's Sword", 'jericho', 'freeze',
      S('sword', "Jericho's Sword", jericho_sword, 8, -2.2),
      S('blizzard', "Jericho's Sword (Blizzard)", jericho_blizzard, 12, -2.0, 0.5, 0.6, 'Blizzard!', 'rare')),
    W('ruin_staff', "Ruin's Bell Staff", 'ruin', 'nullify', S('staff', 'Circular Bell Staff', ruin_staff, 8, -2.4, 0.5)),
    W('golgius_blades', 'Crescent Blades', 'golgius', 'execute', S('blades', 'Crescent-Shaped Blades', golgius_blades, 10, -2.0)),
    W('simon_katana', "Simon's Long Katana", 'simon', 'slash', S('katana', 'Long Katana', simon_katana, 11, -2.2, 1.0)),
    W('hugo_axe', 'Circle-Saw Axe', 'hugo', 'execute', S('axe', 'Twin Circle-Saw Axe', hugo_axe, 11, -2.6)),
    W('isolde_morning_star', "Isolde's Morning Star", 'isolde', 'cloud', S('morning_star', 'Morning Star', isolde_morning_star, 9, -2.6)),
    W('force_circular', 'Force Circular', 'percival', 'exorcist',
      S('sword', "Percival's Sword", percival_sword, 6, -2.0),
      S('circular', 'Force Circular', force_circular, 11, -2.0, 0.5, 0.7, 'Force Circular!', 'rare'),
      S('hope', 'Force Circular (Hope)', force_circular_hope, 16, -1.8, 1.0, 0.35, 'This is my Hope!', 'epic')),
    W('shirojika', 'Shirojika', 'lancelot', 'slash',
      S('shirojika', 'Shirojika', shirojika, 12, -2.0),
      S('hazy_moon', 'Shirojika (Hazy Moon)', shirojika_hazy_moon, 17, -1.8, 1.0, 0.5, 'Hazy Moon.', 'epic')),
    W('rhitta_sword', 'Sacred Sword Rhitta', 'gawain', 'flame',
      S('sword', 'Sacred Sword Rhitta', rhitta_sword, 12, -2.2),
      S('dawn', 'Sacred Sword Rhitta (Dawn)', rhitta_sword_dawn, 18, -2.0, 1.0, 0.5, 'Behold the dawn!', 'epic')),
    W('tristan_sword', "Tristan's Sword", 'tristan_liones', 'exorcist',
      S('sword', "Tristan's Sword", tristan_sword, 9, -2.2),
      S('awakened', "Tristan's Sword (Light and Dark)", tristan_sword_awakened, 15, -2.0, 0.5, 0.5, 'Light and darkness, as one!', 'epic')),
    W('guard_oldman', 'Guard Oldman', 'donny', 'cloud', S('guard', 'Guard Oldman', guard_oldman, 6, -2.4)),
    W('magliastira', 'Magliastira', 'sixtus', 'freeze', S('spear', 'Spirit Spear Magliastira', magliastira, 12, -2.4, 2.0, rarity='rare')),
    W('darrenheart', 'Darrenheart', 'dahlia', 'festering', S('spear', 'Spirit Spear Darrenheart', darrenheart, 12, -2.4, 2.0, rarity='rare')),
    W('spirit_spear_pendant', 'Spirit Spear Pendant', 'nasiens', 'festering',
      S('pendant', 'Spirit Spear Pendant', spirit_spear_pendant, 10, -2.2, 1.5, rarity='rare')),
    W('spirit_spear_necklace', 'Spirit Spear Necklace', 'kardeiz', 'slash',
      S('necklace', 'Spirit Spear Necklace', spirit_spear_necklace, 12, -2.2, 1.5, rarity='rare')),
    W('mirage_stinger', 'Mirage Stinger', 'anghalhad', 'execute', S('rapier', 'Mirage Stinger', mirage_stinger, 9, -1.4, 0.5)),
    W('soul_free', 'Soul Free', 'gareth', 'nullify', S('sword', 'Soul Free', soul_free, 10, -2.0, rarity='rare')),
    W('gram', 'Legendary Sword Gram', 'sigurd', 'slash', S('sword', 'Legendary Sword Gram', gram, 14, -2.2, 0.5, rarity='epic')),
    W('brunhild_spear', "Brunhild's Spear", 'brunhild', 'exorcist', S('spear', 'Valkyrie Spear', brunhild_spear, 11, -2.4, 2.0, rarity='rare')),
    W('carnwennan', 'Carnwennan', None, 'execute', S('dagger', 'Carnwennan', carnwennan, 8, -1.2, rarity='rare')),
    W('winged_sword', 'Winged Sword', None, 'slash', S('sword', 'Winged Sword', winged_sword, 10, -2.0, rarity='rare')),
    W('staff_four_elements', 'Staff of the Four Elements', 'burgie', 'lightning',
      S('staff', 'Staff of the Four Elements', staff_four_elements, 8, -2.2, 0.5, rarity='rare')),
    W('heat_fork', 'Heat Fork', None, 'flame', S('fork', 'Heat Fork', heat_fork, 9, -2.6, 1.5)),
    W('sennett_dagger', "Sennett's Dagger", 'sennett', 'execute', S('dagger', "Sennett's Dagger", sennett_dagger, 6, -1.2)),
    W('ouroboros', 'Ouroboros', None, 'exorcist', S('pendant', 'Ouroboros', ouroboros, 4, -1.0, rarity='rare')),
    W('incantation_orb', 'Incantation Orb', 'fiddich', 'lightning', S('orb', 'Incantation Orb', incantation_orb, 5, -1.6)),
    W('sequence', 'Sequence', None, 'nullify', S('orbs', 'Sequence', sequence, 6, -1.6, rarity='epic')),
    W('fairy_bow', 'Fairy Bow', None, 'chain', S('bow', 'Fairy Bow', fairy_bow, 8, -1.2, rarity='rare')),
    W('holy_knight_sword', 'Holy Knight Sword', None, 'simple',
      S('sword', 'Holy Knight Sword', broadsword_plain, 8, -2.4),
      S('dark', 'Holy Knight Sword (Demon Blood)', broadsword_dark, 12, -2.2, 0.5, 0.5, 'The demon blood... burns!', 'rare')),
    W('satellite_cannon', 'Satellite Cannon', 'shin', 'explode', S('cannon', 'Satellite Cannon', satellite_cannon, 7, -2.0)),
]
