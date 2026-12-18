"""Every Bleach weapon, hand-modelled stage by stage.

Each weapon is one item that evolves. `stages` run from the sealed form to the last release.
A stage's builder draws its 3D model with the kit in models.py.
"""
import math
from models import Model


# ============================================================================== helpers
def sealed_katana(name, wrap, guard='round', guard_mat='gold', blade_len=17, pommel='gold', size=3.0, **kw):
    m = Model(name)
    m.katana(wrap=wrap, guard=guard, guard_mat=guard_mat, blade_len=blade_len, pommel=pommel, size=size, **kw)
    return m


def wakizashi(name, wrap, guard='round', guard_mat='gold', pommel='gold'):
    m = Model(name)
    m.katana(wrap=wrap, guard=guard, guard_mat=guard_mat, blade_len=11, tsuka_len=4, pommel=pommel, size=2.6)
    return m


# ============================================================================== Zangetsu
def zangetsu_sealed():
    return sealed_katana('zangetsu_sealed', 'wrap_black', 'square', 'iron', pommel='iron', blade_len=17)


def zangetsu_shikai():
    """Giant cleaver: no guard, no tsuba, white cloth-wrapped tang, trailing cloth."""
    m = Model('zangetsu_shikai')
    m.cbox(0, 0.5, 1.0, 1.0, 1.0, 'iron')                     # bare tang end
    m.cbox(0, 3.6, 1.2, 5.4, 1.2, 'cloth_white')               # cloth-wrapped tang
    m.grip = 3.6
    for i in range(4):                                         # wrap bands
        m.cbox(0, 1.6 + i * 1.3, 1.35, 0.3, 1.35, 'wrap_white')
    m.ribbon(0.3, 0.8, 7, 'cloth_white', dx=0.45, dy=-1.1, w=0.7)   # trailing cloth
    y = 6.3
    m.cbox(0, y + 0.3, 1.3, 0.6, 0.9, 'iron')                  # small collar
    y += 0.6
    # cleaver body: wide flat blade, straight spine (-x), edge on +x, chamfered tip
    L, W = 20.0, 4.6
    m.box(-1.6, y, -0.3, W - 1.6 - 0.8, y + L, 0.3, 'black_steel')
    m.box(W - 1.6 - 0.8, y, -0.2, W - 1.6, y + L - 2.0, 0.2, 'edge')
    # tip: angled cut from spine down to edge
    m.box(-1.6, y + L, -0.3, 1.0, y + L + 1.4, 0.3, 'black_steel')
    m.box(-1.6, y + L + 1.4, -0.3, -0.2, y + L + 2.4, 0.3, 'black_steel')
    m.cbox(1.9, y + L - 0.6, 1.6, 2.6, 0.4, 'edge', tilt=45)
    # blood groove
    m.box(-1.2, y + 1, -0.32, -0.8, y + L - 1.5, 0.32, 'steel_dark')
    return m


def zangetsu_bankai():
    """Tensa Zangetsu: slim black daito, manji guard, red-black edge, chain from the pommel."""
    m = Model('zangetsu_bankai')
    y = m.pommel(0, 'black_steel', 1.0, 0.5)
    m.chain(0, 0.0, 5, mat='chain', dx=0.15, dy=-1.0)
    y = m.tsuka(y, 5.0, 'wrap_black', w=1.0, ends='black_steel')
    y = m.tsuba(y, 'manji', 'gold_dark', size=3.0)
    y = m.habaki(y, 'black_steel', 0.9)
    m.blade(y, 19.5, width=1.1, thick=0.3, mat='black_steel', edge='red_edge', curve=0.02)
    return m


def zangetsu_white_bankai():
    """Shirosaki's inverted Tensa Zangetsu."""
    m = Model('white_tensa')
    y = m.pommel(0, 'white_steel', 1.0, 0.5)
    m.chain(0, 0.0, 5, mat='silver', dx=0.15, dy=-1.0)
    y = m.tsuka(y, 5.0, 'wrap_white', w=1.0, ends='white_steel')
    y = m.tsuba(y, 'manji', 'silver', size=3.0)
    y = m.habaki(y, 'white_steel', 0.9)
    m.blade(y, 19.5, width=1.1, thick=0.3, mat='white_steel', edge='black_edge', curve=0.02)
    return m


def hollow_cleaver():
    m = zangetsu_shikai()
    m.name = 'white_zangetsu'
    m.parts = [(p[0], p[1], p[2], p[3], p[4], p[5],
                {'black_steel': 'white_steel', 'edge': 'black_edge', 'cloth_white': 'cloth_black',
                 'wrap_white': 'wrap_black', 'steel_dark': 'steel'}.get(p[6], p[6]), p[7]) for p in m.parts]
    return m


# ============================================================================== Sode no Shirayuki
def shirayuki_sealed():
    return sealed_katana('shirayuki_sealed', 'wrap_lavender', 'oval', 'silver', pommel='silver')


def shirayuki_shikai():
    m = Model('shirayuki_shikai')
    y = m.pommel(0, 'white_steel', 1.2, 0.5)
    m.ribbon(0, 0.2, 10, 'cloth_white', dx=0.5, dy=-1.15, w=0.6)     # the long white ribbon
    y = m.tsuka(y, 5.0, 'wrap_white', ends='white_steel')
    # ring tsuba (hollow circle)
    for i in range(8):
        a = i * math.pi / 4
        m.cbox(1.4 * math.cos(a), y + 0.25, 0.9, 0.5, 0.9, 'white_steel', cz=1.4 * math.sin(a))
    y += 0.5
    m.blade(y, 18, width=1.0, mat='white_steel', edge='pale_blade', curve=0.02)
    return m


def shirayuki_bankai():
    """Hakka no Togame: an ice-armoured blade with frost crystals."""
    m = shirayuki_shikai()
    m.name = 'shirayuki_bankai'
    for i in range(7):
        yy = 9 + i * 2.4
        s = 1.6 - i * 0.12
        m.cbox(0.2, yy, s, s * 1.2, s * 0.8, 'ice', tilt=45)
        m.cbox(-0.7, yy + 1.1, s * 0.6, s * 1.5, s * 0.5, 'ice_deep', tilt=22.5)
        m.cbox(1.1, yy + 0.6, s * 0.6, s * 1.3, s * 0.5, 'ice_deep', tilt=67.5)
    m.cbox(0, 6.6, 3.4, 1.2, 3.4, 'ice', tilt=45)
    return m


# ============================================================================== Zabimaru
def zabimaru_sealed():
    return sealed_katana('zabimaru_sealed', 'wrap_red', 'square', 'iron', pommel='iron', size=2.6)


def zabimaru_shikai():
    """Segmented serrated blade: six sections, each with a forward prong."""
    m = Model('zabimaru_shikai')
    y = m.pommel(0, 'iron')
    y = m.tsuka(y, 5, 'wrap_red', ends='iron')
    y = m.tsuba(y, 'square', 'iron', 2.4)
    for i in range(6):
        w = 1.7 - i * 0.12
        m.box(-w / 2, y, -0.3, w / 2, y + 2.4, 0.3, 'steel')
        m.box(w / 2 - 0.1, y + 1.2, -0.2, w / 2 + 0.9, y + 2.5, 0.2, 'edge', tilt=-22.5)  # prong
        m.box(-w / 2 - 0.1, y + 0.3, -0.2, -w / 2 + 0.2, y + 2.1, 0.2, 'steel_dark')
        y += 2.6
        m.cbox(0, y - 0.1, 0.5, 0.4, 0.5, 'chain')
    m.box(-0.6, y, -0.25, 0.6, y + 1.6, 0.25, 'edge')
    m.box(-0.3, y + 1.6, -0.2, 0.3, y + 2.4, 0.2, 'edge')
    return m


def zabimaru_bankai():
    """Hihio Zabimaru: a giant baboon-snake skeleton whip with a skull head and red mane."""
    m = Model('zabimaru_bankai')
    y = m.pommel(0, 'bone_dark', 1.6, 0.8)
    y = m.tsuka(y, 4.5, 'bone_dark', w=1.4, ends='bone')
    m.cbox(0, y + 0.6, 3.2, 1.2, 2.6, 'bone')                    # wrist guard
    m.ribbon(-1.6, y + 0.6, 4, 'tassel_red', dx=-0.3, dy=-1.0, w=0.7)
    y += 1.2
    for i in range(7):
        s = 2.2 - i * 0.12
        m.cbox(0, y + 1.0, s, 2.0, s, 'bone')                    # vertebra
        m.cbox(s / 2 + 0.4, y + 1.3, 1.0, 0.6, 0.6, 'bone_dark', tilt=-22.5)  # rib spikes
        m.cbox(-s / 2 - 0.4, y + 1.3, 1.0, 0.6, 0.6, 'bone_dark', tilt=22.5)
        m.cbox(0, y + 2.1, 0.7, 0.3, 0.7, 'cloth_red')
        y += 2.3
    # skull
    m.cbox(0, y + 1.6, 3.0, 3.2, 3.0, 'bone')
    m.cbox(0, y + 3.6, 1.6, 1.0, 2.2, 'bone')                    # snout
    m.cbox(0.8, y + 2.2, 0.6, 0.6, 3.1, 'hollow_black')          # eye sockets
    m.cbox(-0.8, y + 2.2, 0.6, 0.6, 3.1, 'hollow_black')
    m.cbox(0, y + 0.2, 3.6, 1.0, 1.0, 'cloth_red', cz=-1.5)      # red mane
    m.cbox(1.8, y + 1.2, 0.8, 2.6, 0.8, 'cloth_red', cz=-1.2)
    m.cbox(-1.8, y + 1.2, 0.8, 2.6, 0.8, 'cloth_red', cz=-1.2)
    return m


# ============================================================================== Senbonzakura
def senbonzakura_sealed():
    return sealed_katana('senbonzakura_sealed', 'wrap_lavender', 'square', 'gold', size=3.0)


def senbonzakura_shikai():
    """The blade scatters into a thousand pink petals; only a shard of steel remains."""
    m = Model('senbonzakura_shikai')
    y = m.pommel(0, 'gold')
    y = m.tsuka(y, 5, 'wrap_lavender')
    y = m.tsuba(y, 'square', 'gold', 3.0)
    y = m.habaki(y, 'gold')
    m.blade(y, 5, width=1.0, mat='steel', edge='edge', curve=0, tip=0.8, segs=2, taper=0.9)
    m.petals(0, y + 4, 70, 5.5, seed=7, size=0.6, rise=3.2)
    return m


def senbonzakura_bankai():
    """Senbonzakura Kageyoshi, Senkei: the white blade Shukei: Hakuteiken with wings of light."""
    m = Model('senbonzakura_bankai')
    y = m.pommel(0, 'gold')
    y = m.tsuka(y, 5, 'wrap_white', ends='gold')
    y = m.tsuba(y, 'square', 'gold', 3.0)
    m.straight(y, 18, 1.4, 0.3, 'sakura_glow', 'reishi_white', tip=2.5, taper=0.7)
    for i in range(5):
        yy = y + 2 + i * 1.5
        m.cbox(1.6 + i * 0.7, yy, 3.0 - i * 0.4, 0.4, 0.2, 'reishi_white', tilt=45)
        m.cbox(-1.6 - i * 0.7, yy, 3.0 - i * 0.4, 0.4, 0.2, 'reishi_white', tilt=-45 + 90)
    m.petals(0, y + 6, 40, 8.0, seed=11, size=0.5, rise=1.8)
    return m


# ============================================================================== Hyorinmaru
def hyorinmaru_sealed():
    return sealed_katana('hyorinmaru_sealed', 'wrap_teal', 'cross', 'gold', blade_len=19, size=2.6)


def hyorinmaru_shikai():
    m = sealed_katana('hyorinmaru_shikai', 'wrap_teal', 'cross', 'gold', blade_len=19, size=2.6,
                      blade_mat='teal_steel', edge='pale_blade')
    x, yb = m.chain(0, 0.0, 7, mat='chain', dx=0.25, dy=-1.05)
    # crescent blade at the chain's end
    for i in range(5):
        a = math.radians(-60 + i * 30)
        m.cbox(x + 1.6 * math.cos(a), yb - 0.4 + 1.6 * math.sin(a), 1.0, 0.45, 0.25, 'pale_blade', tilt=-i * 22.5)
    # coiling ice dragon wisps
    for i in range(6):
        yy = 9 + i * 2.6
        m.cbox(1.2 * math.cos(i * 1.3), yy, 0.9, 1.4, 0.9, 'ice', tilt=45, cz=1.2 * math.sin(i * 1.3))
    return m


def hyorinmaru_bankai():
    """Daiguren Hyorinmaru: an ice-clad blade, frozen dragon head at the guard, ice petals."""
    m = hyorinmaru_shikai()
    m.name = 'hyorinmaru_bankai'
    m.cbox(0, 7.4, 3.6, 2.2, 2.8, 'ice_deep')                   # dragon head at the guard
    m.cbox(1.6, 8.6, 0.6, 2.2, 0.6, 'ice', tilt=-22.5)          # horns
    m.cbox(-1.6, 8.6, 0.6, 2.2, 0.6, 'ice', tilt=22.5)
    for i in range(8):
        yy = 9 + i * 2.1
        m.cbox(0.9, yy, 1.4, 1.8, 0.5, 'ice', tilt=-22.5)
        m.cbox(-0.9, yy + 0.8, 1.2, 1.6, 0.5, 'ice_deep', tilt=22.5)
    for i in range(4):                                          # flower petals (the timer)
        m.cbox(0, 3.0 - i * 0.2, 1.0, 0.25, 1.0, 'ice', tilt=i * 22.5, cz=-1.4)
    return m


# ============================================================================== Nozarashi
def nozarashi_sealed():
    m = Model('nozarashi_sealed')
    y = m.pommel(0, 'iron')
    y = m.tsuka(y, 5.5, 'wrap_grey', ends='iron')
    y = m.tsuba(y, 'square', 'iron', 2.8)
    y = m.habaki(y, 'iron')
    top = m.blade(y, 19, width=1.2, mat='chipped', edge='chipped', curve=0.03)
    for i in range(6):   # notches: dark chips along the edge
        m.cbox(0.62, y + 2 + i * 2.7, 0.3, 0.6, 0.38, 'steel_dark')
    return m


def nozarashi_shikai():
    """Drink, Nozarashi: a huge broad cleaver-axe on a long haft."""
    m = Model('nozarashi_shikai')
    y = m.pommel(0, 'iron', 1.5, 0.6)
    y = m.tsuka(y, 9, 'wrap_grey', w=1.3, ends='iron')
    m.cbox(0, y + 0.4, 2.0, 0.8, 1.6, 'iron')
    y += 0.8
    m.box(-0.6, y, -0.35, 0.6, y + 8, 0.35, 'steel_dark')        # spine bar
    m.box(0.6, y + 1, -0.3, 6.0, y + 9, 0.3, 'steel')            # huge axe face
    m.box(6.0, y + 0.5, -0.2, 6.8, y + 9.6, 0.2, 'edge')
    m.box(-0.6, y + 8, -0.35, 4.5, y + 10, 0.35, 'steel')
    m.cbox(3.0, y + 5, 1.6, 1.6, 0.7, 'hollow_black')            # punched hole
    return m


def nozarashi_bankai():
    """Kenpachi's Bankai: the axe glows blood-red with his reiatsu."""
    m = nozarashi_shikai()
    m.name = 'nozarashi_bankai'
    m.parts = [(p[0], p[1], p[2], p[3], p[4], p[5],
                {'steel': 'red_steel', 'edge': 'cero_red', 'steel_dark': 'black_steel', 'wrap_grey': 'wrap_crimson'}.get(p[6], p[6]), p[7])
               for p in m.parts]
    for i in range(6):
        m.cbox(3 + (i % 3), 18 + i * 1.6, 0.8, 1.6, 0.5, 'getsuga_red', tilt=22.5 * (i % 3))
    return m


# ============================================================================== Ryujin Jakka
def ryujin_sealed():
    """Sealed inside a gnarled wooden walking cane."""
    m = Model('ryujin_sealed')
    m.cbox(0, 1.0, 1.3, 2.0, 1.3, 'wood_dark')
    m.cbox(0, 9, 1.1, 14, 1.1, 'wood')
    m.cbox(0, 16.4, 1.25, 0.8, 1.25, 'wood_dark')
    m.cbox(0, 21, 1.0, 8.4, 1.0, 'wood')
    for i in range(4):
        m.cbox(0, 4 + i * 5, 1.25, 0.3, 1.25, 'wood_dark')
    m.grip = 4
    return m


def ryujin_shikai():
    m = sealed_katana('ryujin_shikai', 'wrap_brown', 'round', 'bronze', blade_len=18, pommel='bronze')
    for i in range(14):
        yy = 7 + i * 1.4
        s = 1.6 + 0.6 * math.sin(i * 1.7)
        m.cbox(0.4 * math.sin(i * 2.1), yy, s, 1.4, s * 0.7, 'flame' if i % 3 else 'flame_core', tilt=(i % 4) * 22.5)
    m.cbox(0, 27.2, 1.0, 2.0, 0.6, 'flame', tilt=45)
    return m


def ryujin_bankai():
    """Zanka no Tachi: a small charred blade, all its heat drawn inward."""
    m = Model('ryujin_bankai')
    y = m.pommel(0, 'char')
    y = m.tsuka(y, 4.5, 'wrap_black', ends='char')
    y = m.tsuba(y, 'round', 'char', 2.4)
    top = m.blade(y, 13, width=0.9, mat='char', edge='ash_blade', curve=0.04)
    for i in range(5):
        m.cbox(0.5, y + 2 + i * 2.2, 0.25, 0.25, 0.4, 'ember')
    return m


# ============================================================================== Suzumebachi
def suzumebachi_sealed():
    return wakizashi('suzumebachi_sealed', 'wrap_yellow', 'round', 'gold')


def suzumebachi_shikai():
    """A gold-and-black stinger worn over the middle finger, with a chain to the wrist."""
    m = Model('suzumebachi_shikai', grip=2)
    m.cbox(0, 1.5, 2.2, 3.0, 1.6, 'cloth_black')                # wrist band
    m.chain(0.8, 3.0, 3, mat='gold', dx=0.0, dy=1.0)
    m.cbox(0, 6.0, 1.4, 2.0, 1.4, 'gold')                       # finger sheath
    m.cbox(0, 7.6, 1.2, 1.2, 1.2, 'cloth_black')
    for i in range(4):
        w = 1.0 - i * 0.22
        m.cbox(0, 8.8 + i * 1.3, w, 1.3, w, 'gold' if i % 2 == 0 else 'black_steel')
    m.cbox(0, 14, 0.25, 1.2, 0.25, 'gold')
    m.cbox(1.2, 6.2, 1.4, 0.8, 0.3, 'gold', tilt=-22.5)          # wings of the hornet
    m.cbox(-1.2, 6.2, 1.4, 0.8, 0.3, 'gold', tilt=22.5)
    return m


def suzumebachi_bankai():
    """Jakuho Raikoben: a massive gold missile launcher strapped along the arm."""
    m = Model('suzumebachi_bankai', grip=4)
    m.cbox(0, 3.5, 3.4, 7, 3.4, 'gold')                         # arm housing
    m.cbox(0, 3.5, 3.6, 0.6, 3.6, 'black_steel')
    m.cbox(0, 6.5, 3.6, 0.6, 3.6, 'black_steel')
    m.cbox(0, 16, 4.4, 14, 4.4, 'gold')                         # launcher body
    for i in range(4):
        m.cbox(0, 10 + i * 3.4, 4.6, 0.6, 4.6, 'black_steel')
    m.cbox(0, 23.6, 3.4, 1.4, 3.4, 'gold_dark')
    m.cbox(0, 25.4, 2.2, 2.4, 2.2, 'gold')                      # warhead nose
    m.cbox(0, 27.0, 1.0, 1.0, 1.0, 'black_steel')
    m.cbox(2.8, 18, 1.4, 8, 0.4, 'gold', tilt=0)                # fins
    m.cbox(-2.8, 18, 1.4, 8, 0.4, 'gold', tilt=0)
    return m


# ============================================================================== Shinso
def shinso_sealed():
    return wakizashi('shinso_sealed', 'wrap_lavender', 'oval', 'silver', pommel='silver')


def shinso_shikai():
    m = Model('shinso_shikai')
    y = m.pommel(0, 'silver')
    y = m.tsuka(y, 4, 'wrap_lavender', ends='silver')
    y = m.tsuba(y, 'oval', 'silver', 2.6)
    m.straight(y, 24, 0.8, 0.25, 'silver', 'edge', tip=1.6, taper=0.7)
    return m


def shinso_bankai():
    """Kamishini no Yari: the blade stretched to the horizon, its tip a speck of light."""
    m = Model('shinso_bankai')
    y = m.pommel(0, 'silver')
    y = m.tsuka(y, 4, 'wrap_lavender', ends='silver')
    y = m.tsuba(y, 'oval', 'silver', 2.6)
    m.straight(y, 30, 0.55, 0.2, 'silver', 'reishi_white', tip=2.0, taper=0.6)
    for i in range(6):
        m.cbox(0, y + 4 + i * 4.4, 1.0, 0.2, 0.2, 'reishi_white')
    return m


# ============================================================================== Kyoka Suigetsu
def kyoka_sealed():
    return sealed_katana('kyoka_sealed', 'wrap_green', 'oval', 'gold', blade_len=18)


def kyoka_shikai():
    """Complete Hypnosis: the true blade plus drifting, half-real reflections of it."""
    m = sealed_katana('kyoka_shikai', 'wrap_green', 'oval', 'gold', blade_len=18)
    for k, dx in enumerate((-2.2, 2.2)):
        for i in range(6):
            m.cbox(dx * (1 + 0.1 * i), 8 + i * 2.8, 0.9, 2.4, 0.15, 'reishi_white' if (i + k) % 2 else 'pale_blade',
                   cz=1.4 * (1 if k else -1))
    m.cbox(0, 25.6, 2.2, 0.5, 2.2, 'jade', tilt=45)
    return m


def kyoka_bankai():
    """Fused with the Hogyoku: a chrysalis-white blade sprouting from a purple orb."""
    m = Model('kyoka_hogyoku')
    y = m.pommel(0, 'white_steel', 1.4, 0.6)
    y = m.tsuka(y, 5, 'wrap_white', ends='white_steel')
    m.cbox(0, y + 1.2, 2.6, 2.4, 2.6, 'hogyoku', tilt=45)
    m.cbox(0, y + 1.2, 3.2, 0.6, 3.2, 'white_steel')
    y += 2.4
    m.straight(y, 18, 1.6, 0.4, 'white_steel', 'reishi_white', tip=3, taper=0.5)
    for i in range(4):
        m.cbox(1.8, y + 3 + i * 3.6, 2.2, 0.6, 0.4, 'white_steel', tilt=-22.5)
        m.cbox(-1.8, y + 4 + i * 3.6, 2.2, 0.6, 0.4, 'white_steel', tilt=22.5)
    return m


# ============================================================================== Minazuki
def minazuki_sealed():
    return sealed_katana('minazuki_sealed', 'wrap_teal', 'flower', 'silver', pommel='silver')


def minazuki_shikai():
    m = sealed_katana('minazuki_shikai', 'wrap_teal', 'flower', 'silver', pommel='silver', blade_mat='teal_steel')
    # manta silhouette spread around the upper blade
    m.cbox(0, 17, 9, 3.0, 0.4, 'scale_teal', cz=-0.6)
    m.cbox(0, 19.5, 5.5, 2.0, 0.4, 'scale_teal', cz=-0.6)
    m.cbox(4.5, 15.2, 2.0, 1.2, 0.4, 'scale_teal', tilt=22.5, cz=-0.6)
    m.cbox(-4.5, 15.2, 2.0, 1.2, 0.4, 'scale_teal', tilt=-22.5, cz=-0.6)
    m.cbox(0, 11, 0.4, 6, 0.4, 'scale_teal', cz=-0.6)            # tail
    return m


def minazuki_bankai():
    """Minazuki's Bankai: the blade weeps blood that eats away everything it touches."""
    m = Model('minazuki_bankai')
    y = m.pommel(0, 'red_steel')
    y = m.tsuka(y, 5, 'wrap_crimson', ends='red_steel')
    y = m.tsuba(y, 'flower', 'red_steel', 3.0)
    m.blade(y, 18, width=1.2, mat='red_steel', edge='red_edge', curve=0.04)
    for i in range(8):
        m.cbox(0.7 if i % 2 else -0.5, y + 3 + i * 2, 0.35, 1.2 + (i % 3) * 0.5, 0.4, 'blood')
    return m


# ============================================================================== Tenken
def tenken_sealed():
    m = sealed_katana('tenken_sealed', 'wrap_brown', 'round', 'bronze', blade_len=20, pommel='bronze', size=3.4)
    m.ribbon(0, 0, 4, 'tassel_red', dx=0.2, dy=-1.0, w=0.7)
    return m


def tenken_shikai():
    """A spectral armoured gauntlet that mirrors every swing."""
    m = tenken_sealed()
    m.name = 'tenken_shikai'
    m.cbox(-3.6, 17, 3.4, 5.0, 3.0, 'iron')                      # ghostly gauntlet
    m.cbox(-3.6, 20.2, 3.0, 1.4, 2.6, 'steel_dark')
    for i in range(4):
        m.cbox(-4.8 + i * 0.8, 21.6, 0.6, 1.6, 0.8, 'iron')
    m.cbox(-3.6, 13.4, 2.2, 2.2, 2.2, 'bronze')
    return m


def tenken_bankai():
    """Kokujo Tengen Myo'o: the giant armoured warrior's colossal sword."""
    m = Model('tenken_bankai')
    y = m.pommel(0, 'bronze', 2.0, 0.8)
    y = m.tsuka(y, 6, 'wrap_brown', w=1.6, ends='bronze')
    m.cbox(0, y + 0.5, 6.0, 1.0, 2.0, 'bronze')
    m.cbox(2.6, y + 1.4, 1.2, 1.4, 1.6, 'bronze', tilt=22.5)
    m.cbox(-2.6, y + 1.4, 1.2, 1.4, 1.6, 'bronze', tilt=-22.5)
    y += 1.0
    m.straight(y, 22, 4.2, 0.7, 'steel_dark', 'edge', tip=3.0, taper=0.85, steps=5)
    m.box(-0.4, y, -0.38, 0.4, y + 18, 0.38, 'iron')
    m.ribbon(0, 0, 5, 'tassel_red', dx=0.3, dy=-1.0, w=1.0)
    return m


# ============================================================================== Katen Kyokotsu
def katen_sealed():
    """Daisho pair: a katana and a wakizashi held together."""
    m = Model('katen_sealed')
    m.katana(wrap='wrap_pink', guard='square', guard_mat='gold', blade_len=17)
    k = Model('w')
    k.katana(wrap='wrap_pink', guard='square', guard_mat='gold', blade_len=11, tsuka_len=4, size=2.4)
    for p in k.parts:
        m.parts.append((p[0] + 2.4, p[1] + 1, p[2] + 1.2, p[3] + 2.4, p[4] + 1, p[5] + 1.2, p[6], p[7]))
    return m


def _dao(m, dx, dz, dark=False):
    steel, edge = ('black_steel', 'black_edge') if dark else ('steel', 'edge')
    m.box(dx - 0.6, 0, dz - 0.6, dx + 0.6, 4.5, dz + 0.6, 'wrap_pink')
    m.box(dx - 1.6, 4.5, dz - 0.4, dx + 1.6, 5.1, dz + 0.4, 'gold')
    m.cbox(dx, 5.1 + 0.4, 1.4, 0.8, 0.8, 'gold')
    for i in range(6):                     # broad curved blade, widening near the tip
        w = 1.4 + i * 0.25
        x = dx + 0.25 * i * i * 0.08
        m.box(x - w / 2, 5.9 + i * 2.3, dz - 0.25, x + w / 2, 5.9 + (i + 1) * 2.3, dz + 0.25, steel)
        m.box(x + w / 2, 5.9 + i * 2.3, dz - 0.15, x + w / 2 + 0.35, 5.9 + (i + 1) * 2.3, dz + 0.15, edge)
    m.cbox(dx + 0.9, 20.5, 2.6, 1.6, 0.5, edge, tilt=-45)
    for i in range(3):                     # rings on the spine
        m.cbox(dx - 1.3, 8 + i * 3, 0.6, 0.6, 0.6, 'gold')


def katen_shikai():
    m = Model('katen_shikai', grip=2.2)
    _dao(m, -1.6, -0.7)
    _dao(m, 1.6, 0.7)
    return m


def katen_bankai():
    """Karamatsu Shinju: the blades darken, wrapped in sorrowful shadow."""
    m = Model('katen_bankai', grip=2.2)
    _dao(m, -1.6, -0.7, dark=True)
    _dao(m, 1.6, 0.7, dark=True)
    for i in range(10):
        m.cbox(2.6 * math.sin(i), 6 + i * 1.6, 1.4, 1.0, 0.8, 'void', tilt=(i % 4) * 22.5, cz=1.6 * math.cos(i))
    return m


# ============================================================================== Sogyo no Kotowari
def sogyo_sealed():
    return sealed_katana('sogyo_sealed', 'wrap_white', 'square', 'silver', pommel='silver')


def sogyo_shikai():
    """Twin jitte-like blades joined by a rope hung with five talismans."""
    m = Model('sogyo_shikai', grip=2.5)
    for dx in (-2.0, 2.0):
        m.box(dx - 0.55, 0, -0.55, dx + 0.55, 4.5, 0.55, 'wrap_white')
        m.box(dx - 1.2, 4.5, -0.35, dx + 1.2, 5.0, 0.35, 'silver')
        m.straight(5.0, 14, 0.9, 0.25, 'steel', 'edge', tip=1.2) if False else None
        m.box(dx - 0.45, 5.0, -0.12, dx + 0.45, 19, 0.12, 'steel')
        m.box(dx + 0.45, 5.0, -0.08, dx + 0.7, 18.5, 0.08, 'edge')
        m.box(dx + 0.4, 9.0, -0.12, dx + 1.6, 9.6, 0.12, 'steel')      # jitte hook
        m.box(dx + 1.2, 9.0, -0.12, dx + 1.6, 11.6, 0.12, 'steel')
        m.box(dx - 0.45, 19, -0.1, dx + 0.15, 20.2, 0.1, 'edge')
    for i in range(9):                                                 # rope between pommels
        m.cbox(-2 + i * 0.5, -0.4 - 0.8 * math.sin(i / 8 * math.pi), 0.6, 0.3, 0.3, 'rope')
    for i in range(5):
        m.cbox(-1.6 + i * 0.8, -1.6 - 0.6 * math.sin((i + 1) / 6 * math.pi), 0.6, 1.4, 0.1, 'talisman')
    return m


# ============================================================================== Ashisogi Jizo
def ashisogi_sealed():
    m = sealed_katana('ashisogi_sealed', 'wrap_purple', 'square', 'gold', pommel='gold')
    # Mayuri's odd tsuba: four tiny lobes
    for dx, dz in ((1.6, 0), (-1.6, 0), (0, 1.6), (0, -1.6)):
        m.cbox(dx, 5.85, 0.8, 0.5, 0.8, 'gold', cz=dz)
    return m


def ashisogi_shikai():
    """A wavy golden trident with a baby's face at the base of its prongs."""
    m = Model('ashisogi_shikai')
    y = m.pommel(0, 'gold')
    y = m.tsuka(y, 6, 'wrap_purple', ends='gold')
    m.cbox(0, y + 1.4, 2.6, 2.8, 2.4, 'baby_skin')                  # baby head
    m.cbox(0.6, y + 1.8, 0.4, 0.4, 2.5, 'lacquer_black')            # eyes
    m.cbox(-0.6, y + 1.8, 0.4, 0.4, 2.5, 'lacquer_black')
    m.cbox(0, y + 3.0, 2.8, 0.6, 2.6, 'lacquer_purple')             # bonnet
    y += 2.8
    for dx, tilt in ((-1.8, 22.5), (0, 0), (1.8, -22.5)):
        for i in range(5):
            m.cbox(dx * (1 + i * 0.12) + 0.35 * math.sin(i * 1.8), y + 1 + i * 2.1, 0.6, 2.2, 0.4, 'gold')
        m.cbox(dx * 1.6, y + 11.6, 0.4, 1.4, 0.3, 'edge')
    return m


def ashisogi_bankai():
    """Konjiki Ashisogi Jizo: the giant golden caterpillar-baby with its halo."""
    m = ashisogi_shikai()
    m.name = 'ashisogi_bankai'
    m.cbox(0, 9.2, 4.2, 4.0, 3.6, 'baby_skin')
    m.cbox(1.0, 9.8, 0.6, 0.6, 3.7, 'lacquer_black')
    m.cbox(-1.0, 9.8, 0.6, 0.6, 3.7, 'lacquer_black')
    for i in range(8):                                               # halo ring
        a = i * math.pi / 4
        m.cbox(2.6 * math.cos(a), 13.8 + 1.0 * math.sin(a), 1.2, 0.4, 0.4, 'halo', tilt=(i % 4) * 22.5, cz=-1)
    for i in range(5):                                               # golden caterpillar segments
        m.cbox(0, 17 + i * 1.8, 3.0 - i * 0.4, 1.6, 3.0 - i * 0.4, 'gold')
        m.cbox(1.8 - i * 0.2, 17 + i * 1.8, 0.8, 0.4, 0.4, 'poison')
        m.cbox(-1.8 + i * 0.2, 17 + i * 1.8, 0.8, 0.4, 0.4, 'poison')
    return m


# ============================================================================== Suzumushi
def suzumushi_sealed():
    return sealed_katana('suzumushi_sealed', 'wrap_orange', 'round', 'gold', pommel='gold')


def suzumushi_shikai():
    m = sealed_katana('suzumushi_shikai', 'wrap_orange', 'round', 'gold', pommel='gold')
    for i in range(8):                                               # the ring in the pommel
        a = i * math.pi / 4
        m.cbox(1.4 * math.cos(a), -1.4 + 1.4 * math.sin(a), 0.6, 0.6, 0.6, 'gold', tilt=(i % 4) * 22.5)
    return m


def suzumushi_bankai():
    """Suzumushi Tsuishiki: Enma Korogi. A ring of black dome-rings rises from the blade."""
    m = suzumushi_shikai()
    m.name = 'suzumushi_bankai'
    for k in range(10):
        a = k * math.pi / 5
        m.cbox(1.6 * math.cos(a), 24 + 1.6 * math.sin(a), 0.8, 0.8, 0.8, 'void', tilt=(k % 4) * 22.5)
    m.cbox(0, 24, 1.6, 1.6, 0.4, 'void')
    return m


# ============================================================================== Hozukimaru
def hozukimaru_sealed():
    return sealed_katana('hozukimaru_sealed', 'wrap_red', 'round', 'iron', pommel='iron')


def hozukimaru_shikai():
    """Three-section staff-spear with a red tassel."""
    m = Model('hozukimaru_shikai', grip=8)
    m.cbox(0, 4, 1.1, 8, 1.1, 'wood')
    m.cbox(0, 8.3, 0.7, 0.6, 0.7, 'chain')
    m.cbox(0, 13, 1.1, 8.6, 1.1, 'wood')
    m.cbox(0, 17.6, 0.7, 0.6, 0.7, 'chain')
    m.cbox(0, 20.5, 1.1, 5, 1.1, 'wood')
    m.cbox(0, 23.4, 1.5, 0.8, 1.5, 'iron')
    m.ribbon(0.6, 23.6, 4, 'tassel_red', dx=0.35, dy=-1.0, w=0.9)
    m.straight(23.8, 6, 1.2, 0.3, 'steel', 'edge', tip=1.8, taper=0.9)
    return m


def hozukimaru_bankai():
    """Ryumon Hozukimaru: three colossal blades, a dragon crest on the axe."""
    m = Model('hozukimaru_bankai', grip=4)
    m.cbox(0, 4, 1.4, 8, 1.4, 'wood')
    m.cbox(0, 9, 1.0, 2, 1.0, 'chain')
    m.cbox(0, 10.8, 2.2, 1.6, 1.6, 'iron')
    # crescent axe head
    for i in range(6):
        a = math.radians(-75 + i * 30)
        m.cbox(2.6 + 2.8 * math.cos(a), 15 + 2.8 * math.sin(a) * 1.2, 1.8, 1.4, 0.5, 'steel', tilt=-(i * 22.5) % 90)
    m.box(0.5, 12, -0.4, 3.0, 18, 0.4, 'steel_dark')
    m.cbox(2.0, 15, 1.8, 1.8, 0.6, 'lacquer_red')                   # dragon crest
    m.cbox(0, 21, 1.4, 10, 1.4, 'wood')
    m.cbox(0, 26.5, 2.4, 1.0, 2.4, 'iron')
    m.straight(27, 4.5, 1.6, 0.4, 'steel', 'edge', tip=1.6)
    m.ribbon(-0.8, 26.5, 4, 'tassel_red', dx=-0.35, dy=-1.0, w=1.0)
    return m


# ============================================================================== Ruri'iro Kujaku
def kujaku_sealed():
    return sealed_katana('kujaku_sealed', 'wrap_purple', 'flower', 'gold', pommel='gold')


def kujaku_shikai():
    """Fuji Kujaku: four curved sickle blades fanned from the hilt."""
    m = Model('kujaku_shikai')
    y = m.pommel(0, 'gold')
    y = m.tsuka(y, 5, 'wrap_purple')
    y = m.tsuba(y, 'flower', 'gold', 3.0)
    m.box(-0.4, y, -0.15, 0.4, y + 16, 0.15, 'steel')
    for i, side in enumerate((1, -1, 1, -1)):
        yy = y + 3 + i * 3.4
        for k in range(4):
            m.cbox(side * (0.6 + k * 0.7), yy + k * 0.6 - (k * k) * 0.1, 0.9, 0.35, 0.2, 'edge', tilt=-22.5 * side * (k // 2 + 1))
    return m


def kujaku_true():
    """Ruri'iro Kujaku: peacock-blue vines with feather eyes."""
    m = kujaku_shikai()
    m.name = 'kujaku_true'
    for i in range(10):
        a = i * 0.7
        m.cbox(2.4 * math.cos(a), 9 + i * 1.6, 0.6, 1.8, 0.6, 'scale_teal', tilt=(i % 4) * 22.5, cz=2.4 * math.sin(a))
        if i % 2 == 0:
            m.cbox(3.0 * math.cos(a), 10 + i * 1.6, 1.0, 1.0, 0.3, 'amethyst', cz=3.0 * math.sin(a))
    return m


# ============================================================================== Haineko
def haineko_sealed():
    return sealed_katana('haineko_sealed', 'wrap_pink', 'round', 'gold', pommel='gold')


def haineko_shikai():
    """Growl, Haineko: the blade turns to a cloud of cutting ash."""
    m = Model('haineko_shikai')
    y = m.pommel(0, 'gold')
    y = m.tsuka(y, 5, 'wrap_pink')
    y = m.tsuba(y, 'round', 'gold', 3.0)
    y = m.habaki(y)
    m.cbox(0, y + 0.6, 0.8, 1.2, 0.3, 'steel')
    m.petals(0, y + 2, 90, 6.0, mat='ash', seed=3, size=0.55, rise=3.0)
    return m


# ============================================================================== Tobiume
def tobiume_sealed():
    return sealed_katana('tobiume_sealed', 'wrap_red', 'flower', 'gold', pommel='gold')


def tobiume_shikai():
    """Snap, Tobiume: a straight blade sprouting seven plum-branch prongs."""
    m = Model('tobiume_shikai')
    y = m.pommel(0, 'gold')
    y = m.tsuka(y, 5, 'wrap_red')
    y = m.tsuba(y, 'flower', 'gold', 3.0)
    m.straight(y, 17, 0.9, 0.25, 'steel', 'edge', tip=1.2)
    for i in range(7):
        side = 1 if i % 2 else -1
        m.cbox(side * 0.9, y + 2 + i * 2.1, 1.2, 0.35, 0.25, 'steel', tilt=-22.5 * side)
        m.cbox(side * 1.5, y + 2.6 + i * 2.1, 0.45, 0.45, 0.3, 'flame_core')
    return m


# ============================================================================== Wabisuke
def wabisuke_sealed():
    return sealed_katana('wabisuke_sealed', 'wrap_grey', 'square', 'iron', pommel='iron')


def wabisuke_shikai():
    """Raise your head, Wabisuke: the blade bent into a square hook."""
    m = Model('wabisuke_shikai')
    y = m.pommel(0, 'iron')
    y = m.tsuka(y, 5, 'wrap_grey', ends='iron')
    y = m.tsuba(y, 'square', 'iron', 2.8)
    m.box(-0.5, y, -0.2, 0.5, y + 13, 0.2, 'steel')               # straight shaft (spine)
    m.box(0.5, y + 1, -0.12, 0.8, y + 12, 0.12, 'edge')
    m.box(-4.0, y + 12, -0.2, 0.5, y + 13.2, 0.2, 'steel')        # right-angle bend
    m.box(-4.0, y + 8, -0.2, -2.8, y + 12, 0.2, 'steel')          # hooked end
    m.box(-4.2, y + 7.4, -0.12, -2.8, y + 8, 0.12, 'edge')
    return m


# ============================================================================== Kazeshini
def kazeshini_sealed():
    return sealed_katana('kazeshini_sealed', 'wrap_black', 'square', 'iron', pommel='iron')


def _kama(m, cx, cy, flip=1):
    m.cbox(cx, cy, 0.8, 3.2, 0.8, 'wrap_black')
    for k in range(4):                                             # two blades per sickle
        m.cbox(cx + flip * (0.7 + k * 0.7), cy + 1.6 + k * 0.5 - k * k * 0.12, 0.9, 0.4, 0.25, 'black_edge', tilt=-22.5 * flip * (k // 2 + 1))
        m.cbox(cx - flip * (0.7 + k * 0.7), cy - 1.6 - k * 0.5 + k * k * 0.12, 0.9, 0.4, 0.25, 'black_edge', tilt=-22.5 * flip * (k // 2 + 1))


def kazeshini_shikai():
    """Reap, Kazeshini: two double-bladed sickles joined by a long chain."""
    m = Model('kazeshini_shikai', grip=4)
    _kama(m, 0, 4)
    m.chain(0, 6, 10, dx=0.05, dy=1.0)
    _kama(m, 0.5, 19, flip=-1)
    return m


def kazeshini_bankai():
    """Kazeshini's Bankai: a giant spinning kama-wheel bound by chains."""
    m = kazeshini_shikai()
    m.name = 'kazeshini_bankai'
    for i in range(8):
        a = i * math.pi / 4
        m.cbox(3.2 * math.cos(a) + 0.5, 23 + 3.2 * math.sin(a), 1.6, 0.6, 0.3, 'black_edge', tilt=(i % 4) * 22.5 + 45)
    m.cbox(0.5, 23, 1.6, 1.6, 0.8, 'iron')
    return m


# ============================================================================== Sakanade
def sakanade_sealed():
    return sealed_katana('sakanade_sealed', 'wrap_yellow', 'round', 'gold', pommel='gold')


def sakanade_shikai():
    """Collapse, Sakanade: a large ring hilt with five holes that spin out a sweet scent."""
    m = Model('sakanade_shikai', grip=5)
    for i in range(12):
        a = i * math.pi / 6
        m.cbox(2.4 * math.cos(a), 2.6 + 2.4 * math.sin(a), 1.4, 0.6, 0.5, 'gold', tilt=(90 - i * 30) % 90)
    for i in range(5):
        a = i * 2 * math.pi / 5
        m.cbox(1.3 * math.cos(a), 2.6 + 1.3 * math.sin(a), 0.4, 0.4, 0.6, 'lacquer_black')
    m.cbox(0, 5.2, 1.2, 2.0, 1.2, 'wrap_yellow')
    m.straight(6.2, 17, 1.0, 0.25, 'steel', 'edge', tip=1.6)
    return m


# ============================================================================== Benihime
def benihime_sealed():
    """Hidden inside Urahara's cane."""
    m = Model('benihime_sealed', grip=4)
    m.cbox(0, 1.0, 1.1, 2.0, 1.1, 'wood_dark')
    m.cbox(0, 6, 1.0, 8, 1.0, 'wood')
    m.cbox(0, 10.2, 1.15, 0.4, 1.15, 'gold')
    m.cbox(0, 18, 0.95, 15, 0.95, 'wood')
    m.cbox(0, 25.8, 1.0, 0.8, 1.0, 'wood_dark')
    return m


def benihime_shikai():
    """Awaken, Benihime: a straight blade, its tsuba a tasselled crimson curl."""
    m = Model('benihime_shikai')
    y = m.pommel(0, 'gold')
    m.ribbon(0, 0, 4, 'tassel_red', dx=0.25, dy=-1.0, w=0.6)
    y = m.tsuka(y, 5, 'wrap_crimson')
    m.cbox(1.1, y + 0.4, 1.2, 0.8, 1.0, 'gold')                    # curled guard
    m.cbox(1.9, y + 1.0, 0.6, 1.4, 0.8, 'gold', tilt=-22.5)
    m.cbox(-0.9, y + 0.4, 0.8, 0.8, 0.8, 'gold')
    y += 0.8
    m.straight(y, 18, 1.1, 0.28, 'steel', 'edge', tip=2.0, taper=0.8)
    m.cbox(0.6, y + 17.5, 0.6, 0.8, 0.3, 'edge', tilt=-45)
    return m


def benihime_bankai():
    """Kannonbiraki Benihime Aratame: the crimson-veiled giantess who stitches and remakes."""
    m = benihime_shikai()
    m.name = 'benihime_bankai'
    m.cbox(-3.2, 21, 3.8, 5.0, 3.0, 'cloth_red')                    # veiled head
    m.cbox(-3.2, 24.0, 4.4, 1.2, 3.6, 'gold')                       # crown
    for i in range(4):
        m.cbox(-4.6 + i * 0.9, 25.2, 0.4, 1.2, 0.4, 'gold')
    m.cbox(-3.2, 19.2, 2.6, 2.4, 2.6, 'baby_skin')                  # face
    m.cbox(-3.2, 15.4, 1.0, 5.0, 0.4, 'cloth_white')                # stitching thread
    return m


# ============================================================================== Quincy
def quincy_cross():
    """Kojaku: the five-pointed Quincy cross pendant, bow unformed."""
    m = Model('quincy_cross', grip=8)
    m.cbox(0, 8, 0.9, 7, 0.4, 'quincy_silver')
    m.cbox(0, 9.6, 7, 0.9, 0.4, 'quincy_silver')
    m.cbox(0, 8.6, 3.4, 3.4, 0.4, 'quincy_silver', tilt=45)
    m.cbox(0, 8.6, 1.6, 1.6, 0.5, 'quincy_blue', tilt=45)
    m.chain(0, 11.6, 5, mat='silver', dy=1.0)
    return m


def _bow(m, size, mat='quincy_blue', wings=0):
    m.grip = 8
    m.cbox(0, 8, 1.0, 2.2, 1.0, 'quincy_silver')
    for i in range(7):                                             # the arc of the bow
        t = (i - 3) / 3.0
        y = 8 + t * size
        x = -abs(t) ** 1.6 * size * 0.35 - 0.2
        m.cbox(x, y, 0.7, size / 3 + 0.3, 0.5, mat, tilt=22.5 * (1 if t > 0 else -1) if abs(t) > 0.5 else 0)
    m.box(1.6, 8 - size, -0.05, 1.7, 8 + size, 0.05, 'reishi_white')  # string
    m.cbox(0.6, 8, 2.4, 0.3, 0.3, 'reishi_white')                     # arrow nock
    for k in range(wings):
        m.cbox(-1.2 - k * 0.8, 8 + size * 0.7 + k * 0.6, 2.4, 0.5, 0.2, mat, tilt=-22.5)
        m.cbox(-1.2 - k * 0.8, 8 - size * 0.7 - k * 0.6, 2.4, 0.5, 0.2, mat, tilt=22.5)


def ginrei_kojaku():
    m = Model('ginrei_kojaku')
    _bow(m, 7)
    return m


def letzt_stil():
    m = Model('letzt_stil')
    _bow(m, 10, 'reishi_blue', wings=3)
    m.cbox(0, 8, 2.2, 2.2, 0.4, 'quincy_blue', tilt=45)
    return m


def yhwach_sealed():
    m = Model('yhwach_sealed')
    y = m.pommel(0, 'gold_dark', 1.6, 0.7)
    y = m.tsuka(y, 5.5, 'wrap_black', ends='gold_dark')
    y = m.tsuba(y, 'bar', 'gold_dark', 5.0, t=0.8)
    m.straight(y, 19, 1.8, 0.35, 'steel_dark', 'edge', tip=2.2, taper=0.85)
    return m


def yhwach_auswahlen():
    """The Almighty: a broadsword of pure reishi with a five-point cross guard."""
    m = Model('yhwach_almighty')
    y = m.pommel(0, 'quincy_silver', 1.6, 0.7)
    y = m.tsuka(y, 5.5, 'wrap_black', ends='quincy_silver')
    m.cbox(0, y + 0.5, 6.0, 1.0, 1.0, 'quincy_silver')
    m.cbox(0, y + 1.0, 2.6, 2.6, 0.6, 'quincy_blue', tilt=45)
    y += 1.0
    m.straight(y, 22, 2.4, 0.4, 'reishi_blue', 'reishi_white', tip=3.0, taper=0.7, steps=5)
    for i in range(3):
        m.cbox(0, y + 5 + i * 5, 0.8, 0.8, 0.5, 'void', tilt=45)          # the eyes of the Almighty
    return m


# ============================================================================== Arrancar
def arrancar_katana(name, wrap, guard_mat='silver', guard='oval', blade_len=17, **kw):
    return sealed_katana(name, wrap, guard, guard_mat, blade_len=blade_len, pommel=guard_mat, **kw)


def pantera_res():
    """Grind, Pantera: blue panther claws over the gauntlet."""
    m = Model('pantera', grip=3)
    m.cbox(0, 3, 3.0, 6, 2.4, 'fur_blue')
    m.cbox(0, 6.4, 3.2, 1.0, 2.6, 'bone')
    for i, dx in enumerate((-1.2, -0.4, 0.4, 1.2)):
        for k in range(4):
            m.cbox(dx + k * 0.15, 8 + k * 1.6, 0.5 - k * 0.07, 1.8, 0.5 - k * 0.07, 'claw', tilt=-22.5 if k > 1 else 0)
    m.cbox(1.8, 5, 0.6, 3.0, 0.6, 'bone', tilt=-22.5)                # elbow spike
    return m


def murcielago_res():
    """Lanza del Relampago: a spear of green lightning."""
    m = Model('murcielago', grip=6)
    m.straight(0, 20, 0.8, 0.8, 'cero_green', None, tip=1, steps=2)
    m.cbox(0, 21, 2.6, 2.6, 0.6, 'cero_green', tilt=45)
    m.cbox(0, 23.6, 1.4, 3.0, 0.6, 'cero_green', tilt=45)
    m.cbox(0, 25.8, 0.7, 2.0, 0.5, 'reishi_white', tilt=45)
    for i in range(5):
        m.cbox(0.6 * (1 if i % 2 else -1), 3 + i * 3.4, 0.9, 1.6, 0.3, 'reishi_white', tilt=22.5 * (1 if i % 2 else -1))
    return m


def murcielago_segunda():
    """Segunda Etapa: the lance blackens and bat wings sprout from its head."""
    m = murcielago_res()
    m.name = 'murcielago_segunda'
    m.parts = [(p[0], p[1], p[2], p[3], p[4], p[5], {'cero_green': 'void'}.get(p[6], p[6]), p[7]) for p in m.parts]
    for side in (1, -1):
        for k in range(4):
            m.cbox(side * (1.6 + k * 1.2), 20 - k * 0.6, 1.4, 3.6 - k * 0.6, 0.2, 'hollow_black', tilt=0)
            m.cbox(side * (1.6 + k * 1.2), 18.4 - k * 0.6, 0.3, 0.6, 0.25, 'cero_green')
    return m


def santa_teresa_sealed():
    """Nnoitra's sealed Zanpakuto: a giant double-crescent axe on a chain-wrapped staff."""
    m = Model('santa_teresa', grip=6)
    m.cbox(0, 9, 1.0, 18, 1.0, 'iron')
    m.chain(0.7, 2, 8, mat='chain', dx=0, dy=1.3)
    for side in (1, -1):
        for i in range(7):
            a = math.radians(-90 + i * 30)
            m.cbox(side * (1.0 + 2.6 * math.cos(a)), 21 + 3.4 * math.sin(a), 1.4, 1.4, 0.4, 'steel_dark',
                   tilt=((-i * 22.5 * side) % 90))
        m.cbox(side * 3.4, 21, 0.5, 6.0, 0.3, 'edge')
    m.cbox(0, 21, 1.8, 1.8, 1.0, 'iron')
    return m


def santa_teresa_res():
    """Pray, Santa Teresa: four great scythes for six arms."""
    m = Model('santa_teresa_res', grip=5)
    m.cbox(0, 9, 1.0, 18, 1.0, 'iron')
    for k, (dx, h) in enumerate(((0, 18), (0.6, 14), (-0.6, 11), (0.3, 8))):
        for i in range(5):
            m.cbox(dx + 0.8 + i * 1.0, h + 1 - i * i * 0.16, 1.3, 0.5, 0.3, 'steel_dark' if i < 4 else 'edge', tilt=-(i // 2) * 22.5)
    m.cbox(0, 18.6, 1.6, 1.2, 1.6, 'bone')
    return m


def los_lobos_res():
    """Kick About, Los Lobos: twin wolf-head pistols of cero."""
    m = Model('los_lobos', grip=3)
    for dz in (-1.0, 1.0):
        m.cbox(0, 3, 1.2, 5, 1.0, 'gun_black', cz=dz)                 # grip
        m.cbox(2.4, 6.0, 6.0, 1.6, 1.0, 'gun_black', cz=dz)           # barrel body
        m.cbox(5.8, 6.3, 1.2, 0.8, 0.8, 'cero_blue', cz=dz)           # muzzle glow
        m.cbox(0.8, 7.0, 1.2, 0.6, 0.8, 'fur_blue', cz=dz)            # wolf fur trim
    return m


def arrogante_sealed():
    m = Model('arrogante', grip=4)
    m.cbox(0, 8, 1.2, 16, 1.2, 'wood_dark')
    m.cbox(0, 16.4, 1.6, 0.8, 1.6, 'gold')
    m.box(0.6, 13, -0.3, 5.6, 20, 0.3, 'steel')
    m.box(5.6, 12.4, -0.2, 6.4, 20.6, 0.2, 'edge')
    m.box(-2.6, 15, -0.3, -0.6, 18, 0.3, 'steel_dark')
    m.cbox(0, 20.5, 0.8, 1.2, 0.8, 'gold')
    return m


def arrogante_res():
    """Rot, Arrogante: Gran Caida, a skeletal axe dripping Respira."""
    m = Model('gran_caida', grip=4)
    m.cbox(0, 8, 1.3, 16, 1.3, 'bone_dark')
    for i in range(5):
        m.cbox(0, 2 + i * 3, 1.6, 0.6, 1.6, 'bone')
    m.box(0.6, 12, -0.3, 6.0, 21, 0.3, 'bone')
    m.cbox(3.2, 16.5, 2.4, 3.0, 0.7, 'void')                           # hollow eye in the head
    m.box(6.0, 11.4, -0.2, 6.8, 21.6, 0.2, 'claw')
    for i in range(4):
        m.cbox(2 + i * 1.2, 11, 0.5, 1.2 + i * 0.3, 0.4, 'poison')
    return m


def tiburon_sealed():
    """Harribel's sealed blade: broad and hollow down its centre."""
    m = Model('tiburon_sealed')
    y = m.pommel(0, 'gold')
    y = m.tsuka(y, 5, 'wrap_yellow')
    y = m.tsuba(y, 'bar', 'gold', 2.6)
    m.box(-1.6, y, -0.25, -0.6, y + 15, 0.25, 'shark')
    m.box(0.6, y, -0.25, 1.6, y + 15, 0.25, 'shark')
    m.box(-1.6, y + 15, -0.25, 1.6, y + 16.5, 0.25, 'shark')
    m.box(-1.0, y + 16.5, -0.2, 1.0, y + 17.6, 0.2, 'edge')
    return m


def tiburon_res():
    """Destroy, Tiburon: a giant shark-tooth broadsword."""
    m = Model('tiburon_res', grip=3)
    m.cbox(0, 3, 1.2, 5, 1.2, 'wrap_yellow')
    m.cbox(0, 6, 3.4, 1.0, 1.4, 'bone')
    for i in range(6):
        w = 3.6 - i * 0.5
        m.box(-w / 2, 6.5 + i * 3, -0.35, w / 2, 9.5 + i * 3, 0.35, 'shark')
        m.cbox(w / 2 + 0.3, 8 + i * 3, 0.5, 1.6, 0.3, 'claw', tilt=-22.5)
        m.cbox(-w / 2 - 0.3, 8 + i * 3, 0.5, 1.6, 0.3, 'claw', tilt=22.5)
    m.box(-0.4, 6.5, -0.4, 0.4, 22, 0.4, 'hollow_black')
    return m


def fornicaras_res():
    """Sip, Fornicaras: a pink-fleshed blade crowned with wing-tendrils."""
    m = arrancar_katana('fornicaras', 'wrap_pink', 'silver', blade_mat='pink_steel', edge='edge')
    for i in range(8):
        a = i * math.pi / 4
        m.cbox(2.6 * math.cos(a), 22 + 2.2 * math.sin(a), 0.6, 2.4, 0.3, 'pink_steel', tilt=(i % 4) * 22.5)
    m.cbox(0, 22, 1.4, 1.4, 1.4, 'amethyst', tilt=45)
    return m


def brujeria_res():
    """Sing, Brujeria: a pumpkin-dark blade covered in staring eyes."""
    m = arrancar_katana('brujeria', 'wrap_orange', 'gold', blade_mat='black_steel', edge='black_edge')
    for i in range(7):
        m.cbox(0, 8 + i * 2.3, 1.0, 0.6, 0.5, 'spirit_yellow')
        m.cbox(0, 8 + i * 2.3, 0.4, 0.4, 0.55, 'lacquer_black')
    return m


def glotoneria_res():
    """Devour, Glotoneria: a tentacled maw of countless absorbed Hollows."""
    m = Model('glotoneria', grip=3)
    m.cbox(0, 3, 1.6, 6, 1.6, 'scale_purple')
    for i in range(6):
        a = i * math.pi / 3
        for k in range(5):
            m.cbox((0.8 + k * 0.6) * math.cos(a), 6 + k * 2.2, 0.8, 2.4, 0.8, 'scale_purple', cz=(0.8 + k * 0.6) * math.sin(a))
    m.cbox(0, 17, 3.0, 2.0, 3.0, 'hollow_black')
    m.cbox(0, 17, 1.6, 0.8, 3.2, 'skull_red')
    return m


def ira_res():
    """Enrage, Ira: Yammy's giant bone-plated fist."""
    m = Model('ira', grip=3)
    m.cbox(0, 3, 2.6, 6, 2.6, 'baby_skin')
    m.cbox(0, 10, 6.0, 7, 5.0, 'baby_skin')
    for i in range(4):
        m.cbox(-2.2 + i * 1.5, 14, 1.3, 1.6, 4.6, 'bone')
    m.cbox(3.4, 9, 1.2, 4.0, 3.0, 'baby_skin')
    m.cbox(0, 8, 6.4, 1.2, 5.4, 'bone')
    return m


def numeros_sword():
    return arrancar_katana('numeros_blade', 'wrap_grey', 'iron', guard='square')


def asauchi():
    return sealed_katana('asauchi', 'wrap_black', 'round', 'iron', pommel='iron', blade_len=16)


def asauchi_shikai():
    """A rank-and-file Shikai: the blade broadens and grows a hooked back-spike."""
    m = sealed_katana('asauchi_shikai', 'wrap_black', 'round', 'iron', pommel='iron', blade_len=17, width=1.4)
    m.cbox(-0.9, 18, 1.4, 0.5, 0.3, 'steel', tilt=22.5)
    m.cbox(-0.9, 13, 1.2, 0.5, 0.3, 'steel', tilt=22.5)
    return m


# ============================================================================== table
# stage: (id, display suffix, builder, damage, speed, reach, mob_health, shout)
def S(id, name, fn, dmg, spd, reach=0.0, hp=1.0, shout=None, rarity='common'):
    return dict(id=id, name=name, fn=fn, damage=dmg, speed=spd, reach=reach, mob_health=hp, shout=shout, rarity=rarity)


WEAPONS = [
    dict(id='zangetsu', name='Zangetsu', owner='ichigo_kurosaki', effect='slash', stages=[
        S('sealed', 'Zangetsu (Sealed)', zangetsu_sealed, 7, -2.4),
        S('shikai', 'Zangetsu (Shikai)', zangetsu_shikai, 11, -2.9, 0.75, 0.7, 'Slay, Zangetsu! Getsuga Tensho!', 'rare'),
        S('bankai', 'Tensa Zangetsu (Bankai)', zangetsu_bankai, 13, -1.6, 0.5, 0.35, 'Ban... kai! Tensa Zangetsu!', 'epic')]),
    dict(id='white_zangetsu', name="Hollow Zangetsu", owner='hollow_ichigo', effect='slash', stages=[
        S('shikai', 'White Zangetsu', hollow_cleaver, 11, -2.8, 0.75, 1.0, None, 'rare'),
        S('bankai', 'White Tensa Zangetsu (Bankai)', zangetsu_white_bankai, 14, -1.6, 0.5, 0.45, 'Bankai! Hah, King, watch this!', 'epic')]),
    dict(id='sode_no_shirayuki', name='Sode no Shirayuki', owner='rukia_kuchiki', effect='freeze', stages=[
        S('sealed', 'Sode no Shirayuki (Sealed)', shirayuki_sealed, 6, -2.4),
        S('shikai', 'Sode no Shirayuki (Shikai)', shirayuki_shikai, 9, -2.2, 0.25, 0.7, 'Dance, Sode no Shirayuki!', 'rare'),
        S('bankai', 'Hakka no Togame (Bankai)', shirayuki_bankai, 12, -2.2, 0.5, 0.35, 'Bankai. Hakka no Togame.', 'epic')]),
    dict(id='zabimaru', name='Zabimaru', owner='renji_abarai', effect='chain', stages=[
        S('sealed', 'Zabimaru (Sealed)', zabimaru_sealed, 7, -2.4),
        S('shikai', 'Zabimaru (Shikai)', zabimaru_shikai, 9, -2.7, 2.5, 0.7, 'Roar, Zabimaru!', 'rare'),
        S('bankai', 'Soo Zabimaru (Bankai)', zabimaru_bankai, 13, -3.0, 3.5, 0.35, 'Bankai! Soo Zabimaru!', 'epic')]),
    dict(id='senbonzakura', name='Senbonzakura', owner='byakuya_kuchiki', effect='slash', stages=[
        S('sealed', 'Senbonzakura (Sealed)', senbonzakura_sealed, 7, -2.4),
        S('shikai', 'Senbonzakura (Shikai)', senbonzakura_shikai, 9, -2.0, 3.0, 0.7, 'Scatter, Senbonzakura.', 'rare'),
        S('bankai', 'Senbonzakura Kageyoshi (Bankai)', senbonzakura_bankai, 13, -1.8, 3.0, 0.35, 'Bankai. Senbonzakura Kageyoshi.', 'epic')]),
    dict(id='hyorinmaru', name='Hyorinmaru', owner='toshiro_hitsugaya', effect='freeze', stages=[
        S('sealed', 'Hyorinmaru (Sealed)', hyorinmaru_sealed, 7, -2.4),
        S('shikai', 'Hyorinmaru (Shikai)', hyorinmaru_shikai, 9, -2.4, 2.0, 0.7, 'Reign over the frosted heavens, Hyorinmaru!', 'rare'),
        S('bankai', 'Daiguren Hyorinmaru (Bankai)', hyorinmaru_bankai, 13, -2.2, 2.0, 0.35, 'Bankai! Daiguren Hyorinmaru!', 'epic')]),
    dict(id='nozarashi', name='Nozarashi', owner='kenpachi_zaraki', effect='execute', stages=[
        S('sealed', 'Nozarashi (Sealed)', nozarashi_sealed, 9, -2.6),
        S('shikai', 'Nozarashi (Shikai)', nozarashi_shikai, 15, -3.1, 1.0, 0.6, 'Drink, Nozarashi!', 'rare'),
        S('bankai', "Kenpachi's Bankai", nozarashi_bankai, 19, -3.0, 1.0, 0.3, 'BANKAI!!', 'epic')]),
    dict(id='ryujin_jakka', name='Ryujin Jakka', owner='genryusai_yamamoto', effect='flame', stages=[
        S('sealed', 'Ryujin Jakka (Sealed)', ryujin_sealed, 8, -2.6),
        S('shikai', 'Ryujin Jakka (Shikai)', ryujin_shikai, 13, -2.4, 0.5, 0.7, 'All things in creation, turn to ash. Ryujin Jakka!', 'rare'),
        S('bankai', 'Zanka no Tachi (Bankai)', ryujin_bankai, 20, -2.0, 0.0, 0.35, 'Bankai. Zanka no Tachi.', 'epic')]),
    dict(id='suzumebachi', name='Suzumebachi', owner='soi_fon', effect='execute', stages=[
        S('sealed', 'Suzumebachi (Sealed)', suzumebachi_sealed, 5, -1.8),
        S('shikai', 'Suzumebachi (Shikai)', suzumebachi_shikai, 7, -0.8, -0.5, 0.7, 'Sting all enemies to death, Suzumebachi!', 'rare'),
        S('bankai', 'Jakuho Raikoben (Bankai)', suzumebachi_bankai, 12, -3.4, 0.0, 0.35, 'Bankai. Jakuho Raikoben.', 'epic')]),
    dict(id='shinso', name='Shinso', owner='gin_ichimaru', effect='simple', stages=[
        S('sealed', 'Shinso (Sealed)', shinso_sealed, 6, -2.0),
        S('shikai', 'Shinso (Shikai)', shinso_shikai, 8, -2.4, 4.0, 0.7, 'Shoot to kill, Shinso.', 'rare'),
        S('bankai', 'Kamishini no Yari (Bankai)', shinso_bankai, 12, -2.6, 6.0, 0.35, 'Bankai. Kamishini no Yari.', 'epic')]),
    dict(id='kyoka_suigetsu', name='Kyoka Suigetsu', owner='sosuke_aizen', effect='nullify', stages=[
        S('sealed', 'Kyoka Suigetsu (Sealed)', kyoka_sealed, 8, -2.4),
        S('shikai', 'Kyoka Suigetsu (Shikai)', kyoka_shikai, 11, -2.2, 0.5, 0.7, 'Shatter, Kyoka Suigetsu.', 'rare'),
        S('hogyoku', 'Kyoka Suigetsu (Hogyoku Fusion)', kyoka_bankai, 16, -2.0, 1.0, 0.35, 'The Hogyoku answers my will.', 'epic')]),
    dict(id='minazuki', name='Minazuki', owner='retsu_unohana', effect='festering', stages=[
        S('sealed', 'Minazuki (Sealed)', minazuki_sealed, 7, -2.4),
        S('shikai', 'Minazuki (Shikai)', minazuki_shikai, 8, -2.4, 0.5, 0.7, 'Minazuki.', 'rare'),
        S('bankai', 'Minazuki (Bankai)', minazuki_bankai, 15, -2.2, 0.5, 0.35, 'Bankai. Minazuki.', 'epic')]),
    dict(id='tenken', name='Tenken', owner='sajin_komamura', effect='cloud', stages=[
        S('sealed', 'Tenken (Sealed)', tenken_sealed, 9, -2.8),
        S('shikai', 'Tenken (Shikai)', tenken_shikai, 12, -3.0, 2.0, 0.7, 'Roar, Tenken!', 'rare'),
        S('bankai', "Kokujo Tengen Myo'o (Bankai)", tenken_bankai, 17, -3.3, 3.0, 0.35, "Bankai! Kokujo Tengen Myo'o!", 'epic')]),
    dict(id='katen_kyokotsu', name='Katen Kyokotsu', owner='shunsui_kyoraku', effect='simple', stages=[
        S('sealed', 'Katen Kyokotsu (Sealed)', katen_sealed, 8, -2.2),
        S('shikai', 'Katen Kyokotsu (Shikai)', katen_shikai, 11, -2.0, 0.5, 0.7, 'When the flower winds are violent, when the flower gods roar... Katen Kyokotsu.', 'rare'),
        S('bankai', 'Katen Kyokotsu: Karamatsu Shinju (Bankai)', katen_bankai, 15, -2.0, 0.5, 0.35, 'Bankai. Katen Kyokotsu: Karamatsu Shinju.', 'epic')]),
    dict(id='sogyo_no_kotowari', name='Sogyo no Kotowari', owner='jushiro_ukitake', effect='lightning', stages=[
        S('sealed', 'Sogyo no Kotowari (Sealed)', sogyo_sealed, 7, -2.4),
        S('shikai', 'Sogyo no Kotowari (Shikai)', sogyo_shikai, 10, -2.0, 0.5, 0.6, 'All waves, rise now and become my shield. Sogyo no Kotowari!', 'rare')]),
    dict(id='ashisogi_jizo', name='Ashisogi Jizo', owner='mayuri_kurotsuchi', effect='festering', stages=[
        S('sealed', 'Ashisogi Jizo (Sealed)', ashisogi_sealed, 6, -2.4),
        S('shikai', 'Ashisogi Jizo (Shikai)', ashisogi_shikai, 9, -2.6, 1.0, 0.7, 'Rip, Ashisogi Jizo.', 'rare'),
        S('bankai', 'Konjiki Ashisogi Jizo (Bankai)', ashisogi_bankai, 13, -2.8, 1.5, 0.35, 'Bankai. Konjiki Ashisogi Jizo.', 'epic')]),
    dict(id='suzumushi', name='Suzumushi', owner='kaname_tosen', effect='nullify', stages=[
        S('sealed', 'Suzumushi (Sealed)', suzumushi_sealed, 7, -2.4),
        S('shikai', 'Suzumushi (Shikai)', suzumushi_shikai, 9, -2.2, 0.5, 0.7, 'Cry, Suzumushi.', 'rare'),
        S('bankai', 'Suzumushi Tsuishiki: Enma Korogi (Bankai)', suzumushi_bankai, 13, -2.2, 0.5, 0.35, 'Bankai. Suzumushi Tsuishiki: Enma Korogi.', 'epic')]),
    dict(id='hozukimaru', name='Hozukimaru', owner='ikkaku_madarame', effect='simple', stages=[
        S('sealed', 'Hozukimaru (Sealed)', hozukimaru_sealed, 7, -2.4),
        S('shikai', 'Hozukimaru (Shikai)', hozukimaru_shikai, 10, -2.6, 2.0, 0.7, 'Extend, Hozukimaru!', 'rare'),
        S('bankai', 'Ryumon Hozukimaru (Bankai)', hozukimaru_bankai, 15, -3.1, 2.0, 0.35, 'Bankai! Ryumon Hozukimaru!', 'epic')]),
    dict(id='ruriiro_kujaku', name="Ruri'iro Kujaku", owner='yumichika_ayasegawa', effect='festering', stages=[
        S('sealed', "Fuji Kujaku (Sealed)", kujaku_sealed, 6, -2.2),
        S('shikai', 'Fuji Kujaku (Shikai)', kujaku_shikai, 8, -2.2, 0.5, 0.7, 'Bloom, Fuji Kujaku.', 'rare'),
        S('true', "Ruri'iro Kujaku (True Shikai)", kujaku_true, 11, -2.2, 1.5, 0.35, "Bloom, Ruri'iro Kujaku.", 'epic')]),
    dict(id='haineko', name='Haineko', owner='rangiku_matsumoto', effect='slash', stages=[
        S('sealed', 'Haineko (Sealed)', haineko_sealed, 6, -2.2),
        S('shikai', 'Haineko (Shikai)', haineko_shikai, 9, -2.0, 2.5, 0.6, 'Growl, Haineko.', 'rare')]),
    dict(id='tobiume', name='Tobiume', owner='momo_hinamori', effect='explode', stages=[
        S('sealed', 'Tobiume (Sealed)', tobiume_sealed, 6, -2.2),
        S('shikai', 'Tobiume (Shikai)', tobiume_shikai, 8, -2.2, 0.5, 0.6, 'Snap, Tobiume!', 'rare')]),
    dict(id='wabisuke', name='Wabisuke', owner='izuru_kira', effect='execute', stages=[
        S('sealed', 'Wabisuke (Sealed)', wabisuke_sealed, 6, -2.2),
        S('shikai', 'Wabisuke (Shikai)', wabisuke_shikai, 8, -2.2, 0.5, 0.6, 'Raise your head, Wabisuke.', 'rare')]),
    dict(id='kazeshini', name='Kazeshini', owner='shuhei_hisagi', effect='chain', stages=[
        S('sealed', 'Kazeshini (Sealed)', kazeshini_sealed, 7, -2.4),
        S('shikai', 'Kazeshini (Shikai)', kazeshini_shikai, 9, -2.2, 2.5, 0.7, 'Reap, Kazeshini.', 'rare'),
        S('bankai', 'Fushi (Bankai)', kazeshini_bankai, 13, -2.6, 3.0, 0.35, 'Bankai. Fushi.', 'epic')]),
    dict(id='sakanade', name='Sakanade', owner='shinji_hirako', effect='nullify', stages=[
        S('sealed', 'Sakanade (Sealed)', sakanade_sealed, 7, -2.4),
        S('shikai', 'Sakanade (Shikai)', sakanade_shikai, 10, -2.2, 0.5, 0.6, 'Collapse, Sakanade.', 'rare')]),
    dict(id='benihime', name='Benihime', owner='kisuke_urahara', effect='spark', stages=[
        S('sealed', 'Benihime (Sealed Cane)', benihime_sealed, 6, -2.2),
        S('shikai', 'Benihime (Shikai)', benihime_shikai, 10, -2.0, 0.5, 0.7, 'Awaken, Benihime.', 'rare'),
        S('bankai', 'Kannonbiraki Benihime Aratame (Bankai)', benihime_bankai, 14, -2.0, 0.5, 0.35, 'Bankai. Kannonbiraki Benihime Aratame.', 'epic')]),
    dict(id='kojaku', name='Kojaku', owner='uryu_ishida', effect='exorcist', stages=[
        S('sealed', 'Quincy Cross', quincy_cross, 4, -1.0),
        S('ginrei', 'Ginrei Kojaku', ginrei_kojaku, 7, -1.0, 0.0, 0.7, 'Ginrei Kojaku.', 'rare'),
        S('letzt', 'Letzt Stil', letzt_stil, 11, -0.8, 0.0, 0.35, 'Letzt Stil!', 'epic')]),
    dict(id='almighty_blade', name='Sword of the Almighty', owner='yhwach', effect='nullify', stages=[
        S('sealed', 'Sword of the Almighty', yhwach_sealed, 10, -2.4),
        S('almighty', 'The Almighty', yhwach_auswahlen, 18, -2.0, 1.5, 0.5, 'I see it. The Almighty.', 'epic')]),
    dict(id='pantera', name='Pantera', owner='grimmjow_jaegerjaquez', effect='slash', stages=[
        S('sealed', 'Pantera (Sealed)', lambda: arrancar_katana('pantera_sealed', 'wrap_teal'), 8, -2.2),
        S('resurreccion', 'Pantera (Resurreccion)', pantera_res, 12, -0.8, -0.5, 0.5, 'Grind, Pantera!', 'epic')]),
    dict(id='murcielago', name='Murcielago', owner='ulquiorra_cifer', effect='lightning', stages=[
        S('sealed', 'Murcielago (Sealed)', lambda: arrancar_katana('murcielago_sealed', 'wrap_green'), 8, -2.2),
        S('resurreccion', 'Lanza del Relampago (Resurreccion)', murcielago_res, 12, -2.4, 1.5, 0.6, 'Enclose, Murcielago.', 'rare'),
        S('segunda', 'Murcielago (Segunda Etapa)', murcielago_segunda, 16, -2.2, 2.0, 0.3, 'Resurreccion: Segunda Etapa.', 'epic')]),
    dict(id='santa_teresa', name='Santa Teresa', owner='nnoitra_gilga', effect='execute', stages=[
        S('sealed', 'Santa Teresa (Sealed)', santa_teresa_sealed, 11, -3.0, 1.5),
        S('resurreccion', 'Santa Teresa (Resurreccion)', santa_teresa_res, 15, -2.8, 2.0, 0.5, 'Pray, Santa Teresa.', 'epic')]),
    dict(id='los_lobos', name='Los Lobos', owner='coyote_starrk', effect='explode', stages=[
        S('sealed', 'Los Lobos (Sealed)', lambda: arrancar_katana('los_lobos_sealed', 'wrap_grey'), 8, -2.2),
        S('resurreccion', 'Los Lobos (Resurreccion)', los_lobos_res, 12, -1.0, 0.0, 0.5, 'Kick about, Los Lobos.', 'epic')]),
    dict(id='arrogante', name='Arrogante', owner='baraggan_louisenbairn', effect='festering', stages=[
        S('sealed', 'Arrogante (Sealed)', arrogante_sealed, 11, -3.0, 1.0),
        S('resurreccion', 'Gran Caida (Resurreccion)', arrogante_res, 15, -3.0, 1.0, 0.5, 'Rot, Arrogante.', 'epic')]),
    dict(id='tiburon', name='Tiburon', owner='tier_harribel', effect='slash', stages=[
        S('sealed', 'Tiburon (Sealed)', tiburon_sealed, 9, -2.4),
        S('resurreccion', 'Tiburon (Resurreccion)', tiburon_res, 13, -2.6, 1.0, 0.5, 'Destroy, Tiburon.', 'epic')]),
    dict(id='fornicaras', name='Fornicaras', owner='szayelaporro_granz', effect='festering', stages=[
        S('sealed', 'Fornicaras (Sealed)', lambda: arrancar_katana('fornicaras_sealed', 'wrap_pink'), 7, -2.2),
        S('resurreccion', 'Fornicaras (Resurreccion)', fornicaras_res, 10, -2.0, 0.5, 0.5, 'Sip, Fornicaras.', 'epic')]),
    dict(id='brujeria', name='Brujeria', owner='zommari_rureaux', effect='nullify', stages=[
        S('sealed', 'Brujeria (Sealed)', lambda: arrancar_katana('brujeria_sealed', 'wrap_orange', 'gold'), 7, -2.2),
        S('resurreccion', 'Brujeria (Resurreccion)', brujeria_res, 10, -2.2, 0.5, 0.5, 'Sing, Brujeria.', 'epic')]),
    dict(id='glotoneria', name='Glotoneria', owner='aaroniero_arruruerie', effect='festering', stages=[
        S('sealed', 'Glotoneria (Sealed)', lambda: arrancar_katana('glotoneria_sealed', 'wrap_purple'), 7, -2.2),
        S('resurreccion', 'Glotoneria (Resurreccion)', glotoneria_res, 11, -2.6, 1.0, 0.5, 'Devour, Glotoneria.', 'epic')]),
    dict(id='ira', name='Ira', owner='yammy_llargo', effect='cloud', stages=[
        S('sealed', 'Ira (Sealed)', lambda: arrancar_katana('ira_sealed', 'wrap_brown', 'iron', guard='square', blade_len=18), 10, -2.8),
        S('resurreccion', 'Ira (Resurreccion)', ira_res, 17, -3.2, 1.0, 0.5, 'Enrage, Ira!', 'epic')]),
    dict(id='asauchi', name='Asauchi', owner=None, effect='simple', stages=[
        S('sealed', 'Asauchi', asauchi, 6, -2.4),
        S('shikai', 'Asauchi (Shikai)', asauchi_shikai, 8, -2.4, 0.5, 0.5, 'Awaken!', 'uncommon')]),
    dict(id='numeros_blade', name='Numeros Blade', owner=None, effect='simple', stages=[
        S('sealed', 'Numeros Blade', numeros_sword, 7, -2.4)]),
]
