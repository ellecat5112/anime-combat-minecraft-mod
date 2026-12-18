"""Hand-modelled Code Geass hand weapons.

Each weapon is drawn with the Bleach modelling kit (x across, y along the weapon from the butt,
z through its thickness). Firearms are modelled barrel-up along y with the grip at the bottom and
use the "gun" effect (right-click fires a hitscan shot). Every weapon has one stage; the
Knightmare-scale weapons live on the frames in frames.py.
"""
from kit import Model


def _pistol(name, body='gun_black', slide='gun_grey', length=7.0, accent=None, suppressor=0.0):
    m = Model(name)
    m.grip = 2.0
    m.box(-0.7, 0, -0.55, 0.7, 4.2, 0.55, body, tilt=-12)              # grip
    m.box(-0.75, 0.2, -0.6, 0.75, 1.0, 0.6, 'leather_black')           # butt plate
    m.box(-0.2, 3.6, -0.3, 1.6, 4.4, 0.3, body)                        # trigger guard
    m.box(-0.9, 3.8, -0.6, 0.9, 3.8 + length, 0.6, slide)              # slide
    m.box(-0.5, 3.8 + length, -0.4, 0.5, 4.6 + length, 0.4, 'steel_dark')   # muzzle
    m.box(-0.95, 3.8 + length * 0.55, -0.65, 0.95, 3.8 + length * 0.75, 0.65, body)
    if accent:
        m.box(-0.95, 4.2, -0.66, 0.95, 4.8, 0.66, accent)
    if suppressor:
        m.box(-0.6, 4.6 + length, -0.6, 0.6, 4.6 + length + suppressor, 0.6, 'gun_black')
    return m


def zero_pistol():
    """Lelouch's handgun as Zero: black with a purple and gold grip."""
    m = _pistol('zero_pistol', body='zero_black', slide='gunmetal', length=6.5, accent='zero_purple')
    m.box(-0.3, 1.4, -0.7, 0.3, 3.0, 0.7, 'royal_gold')
    return m


def officer_pistol():
    """The Britannian officer's sidearm."""
    m = _pistol('officer_pistol', body='gun_black', slide='silver', length=6.0, accent='royal_purple')
    return m


def _rifle(name, body, metal, stock_mat, mag='gun_black', scope=False, bayonet=False):
    m = Model(name)
    m.grip = 6.0
    m.box(-0.8, 0, -0.6, 0.8, 4.5, 0.6, stock_mat)                     # stock
    m.box(-1.0, 4.5, -0.65, 1.0, 13.5, 0.65, body)                     # receiver
    m.box(-0.9, 5.0, -0.5, -0.3, 7.5, 0.5, stock_mat, tilt=10)         # pistol grip
    m.box(0.6, 8.0, -0.5, 2.4, 10.0, 0.5, mag, tilt=-10)               # magazine
    m.box(-0.4, 13.5, -0.4, 0.4, 20.0, 0.4, metal)                     # barrel
    m.box(-0.75, 12.0, -0.6, 0.75, 16.0, 0.6, body)                    # handguard
    m.box(-0.5, 20.0, -0.5, 0.5, 20.8, 0.5, 'steel_dark')              # muzzle brake
    if scope:
        m.box(-1.9, 8.0, -0.45, -1.0, 12.5, 0.45, 'gun_black')
        m.box(-1.95, 12.3, -0.5, -1.0, 12.6, 0.5, 'sensor_blue')
    if bayonet:
        m.straight(20.4, 4.0, 0.7, 0.2, 'steel', 'edge', tip=1.2)
    return m


def britannian_rifle():
    """Standard Britannian Army assault rifle: grey with a purple-black furniture."""
    return _rifle('britannian_rifle', 'gun_grey', 'steel_dark', 'royal_purple', scope=True)


def black_knights_rifle():
    """The Black Knights' rifle, with Kyoto-supplied bayonet."""
    return _rifle('black_knights_rifle', 'zero_black', 'gunmetal', 'wood_dark', bayonet=True)


def kallen_knife():
    """Kallen's switchblade (the knife she nearly used on Lelouch)."""
    m = Model('kallen_knife')
    m.grip = 2.0
    m.box(-0.55, 0, -0.4, 0.55, 4.0, 0.4, 'kmf_trim_red')
    m.box(-0.6, 0, -0.45, 0.6, 0.6, 0.45, 'steel_dark')
    m.box(-0.6, 3.6, -0.45, 0.6, 4.2, 0.45, 'steel_dark')
    m.straight(4.2, 6.0, 0.9, 0.2, 'steel', 'edge', tip=1.6, taper=0.8)
    return m


def rolo_knife():
    """Rolo's assassination knife: plain, black-handled and short."""
    m = Model('rolo_knife')
    m.grip = 2.0
    m.box(-0.55, 0, -0.45, 0.55, 4.0, 0.45, 'leather_black')
    m.box(-1.3, 4.0, -0.5, 1.3, 4.6, 0.5, 'steel_dark')
    m.straight(4.6, 6.5, 1.1, 0.22, 'steel', 'edge', tip=2.0, taper=0.75)
    return m


def combat_knife():
    """A military combat knife (Akito's close-combat knife, the Order's blades)."""
    m = Model('combat_knife')
    m.grip = 2.0
    m.box(-0.6, 0, -0.5, 0.6, 4.2, 0.5, 'rubber')
    for y in (1.0, 2.0, 3.0):
        m.box(-0.65, y, -0.55, 0.65, y + 0.3, 0.55, 'gun_black')
    m.box(-1.4, 4.2, -0.5, 1.4, 4.7, 0.5, 'gunmetal')
    m.box(-0.6, 4.7, -0.18, 0.6, 10.0, 0.18, 'black_steel')
    m.box(0.6, 4.7, -0.12, 0.85, 10.0, 0.12, 'edge')
    m.box(-0.6, 10.0, -0.15, 0.85, 11.0, 0.15, 'edge')
    m.box(-0.2, 11.0, -0.12, 0.85, 11.8, 0.12, 'edge')
    return m


def luciano_knife():
    """Luciano Bradley's long serrated knife."""
    m = Model('luciano_knife')
    m.grip = 2.2
    m.box(-0.6, 0, -0.45, 0.6, 4.6, 0.45, 'wrap_crimson')
    m.box(-1.6, 4.6, -0.5, 1.6, 5.2, 0.5, 'gold_dark')
    m.straight(5.2, 10.0, 1.2, 0.22, 'steel', 'red_edge', tip=2.6, taper=0.6)
    for k in range(5):
        m.box(-0.95, 6.0 + k * 1.4, -0.12, -0.6, 6.6 + k * 1.4, 0.12, 'steel_dark')
    return m


def sayoko_kunai():
    m = Model('sayoko_kunai')
    m.grip = 2.0
    m.box(-0.9, 0, -0.2, 0.9, 1.8, 0.2, 'steel_dark')                  # ring
    m.box(-0.4, 0.4, -0.25, 0.4, 1.4, 0.25, 'void')
    m.box(-0.4, 1.8, -0.4, 0.4, 5.0, 0.4, 'wrap_black')
    m.box(-1.2, 5.0, -0.22, 1.2, 6.2, 0.22, 'steel')
    m.box(-0.9, 6.2, -0.2, 0.9, 8.0, 0.2, 'steel')
    m.box(-0.5, 8.0, -0.15, 0.5, 9.2, 0.15, 'edge')
    m.box(-0.2, 9.2, -0.1, 0.2, 9.8, 0.1, 'edge')
    return m


def tohdoh_katana():
    """Tohdoh's katana: black-wrapped with a square guard."""
    m = Model('tohdoh_katana')
    m.katana(wrap='wrap_black', guard='square', guard_mat='steel_dark', blade_len=17, pommel='steel_dark', habaki='gold', curve=0.05)
    return m


def xingke_jian():
    """Li Xingke's jian: a straight Chinese sword with a gold guard and red tassel."""
    m = Model('xingke_jian')
    y = m.pommel(0, 'gold', 1.4, 0.8)
    m.cbox(0, y + 2.2, 1.0, 4.4, 1.0, 'wrap_blue')
    m.grip = y + 2.2
    y += 4.4
    m.cbox(0, y + 0.4, 3.2, 0.8, 1.3, 'gold')
    m.cbox(0, y + 0.4, 1.4, 1.4, 1.4, 'jade', tilt=45)
    y = m.straight(y + 0.8, 16.0, 1.3, 0.3, 'steel', 'edge', tip=2.0, taper=0.85)
    m.chain(0, 0, 3, mat='tassel_red', dy=-1.0)
    return m


def officer_sabre():
    """A Britannian officer's sabre (Knights of the Round, Guilford)."""
    m = Model('officer_sabre')
    y = m.pommel(0, 'royal_gold', 1.3, 0.8)
    m.cbox(0, y + 2.0, 1.0, 4.0, 1.0, 'royal_purple')
    m.grip = y + 2.0
    # knuckle bow
    m.box(1.0, y, -0.25, 1.5, y + 4.4, 0.25, 'royal_gold')
    y += 4.0
    m.cbox(0.3, y + 0.35, 3.4, 0.7, 1.2, 'royal_gold')
    y = m.blade(y + 0.7, 16.0, 1.1, 0.3, 'silver', 'edge', curve=0.04, taper=0.7, tip=2.2)
    return m


def bismarck_sword():
    """Bismarck's ceremonial longsword, the hand-held twin of the Galahad's Excalibur."""
    m = Model('bismarck_sword')
    y = m.pommel(0, 'royal_gold', 1.7, 1.0)
    m.cbox(0, y + 2.6, 1.1, 5.2, 1.1, 'leather_black')
    m.grip = y + 2.6
    y += 5.2
    m.cbox(0, y + 0.5, 6.0, 1.0, 1.5, 'royal_gold')
    for s in (-1, 1):
        m.cbox(s * 3.2, y + 1.0, 1.0, 1.6, 1.2, 'royal_gold', tilt=-s * 22.5)
    m.cbox(0, y + 0.5, 1.4, 1.4, 1.6, 'ruby', tilt=45)
    y += 1.0
    m.cbox(0, y + 0.6, 2.6, 1.2, 0.7, 'royal_gold')
    y = m.straight(y + 1.2, 20.0, 2.4, 0.45, 'white_steel', 'edge', tip=3.0, taper=0.8)
    m.box(-0.2, y - 18.0, -0.5, 0.2, y - 4.0, 0.5, 'royal_gold')
    return m


def jeremiah_blades():
    """Jeremiah's arm-mounted retractable blades, worn over a mechanical gauntlet."""
    m = Model('jeremiah_blades')
    m.grip = 2.5
    m.box(-1.2, 0, -1.2, 1.2, 6.0, 1.2, 'kmf_silver')                  # gauntlet
    m.box(-1.3, 1.0, -1.3, 1.3, 1.6, 1.3, 'kmf_gold')
    m.box(-1.3, 4.4, -1.3, 1.3, 5.0, 1.3, 'kmf_gold')
    m.box(1.2, 2.0, -0.3, 1.6, 4.0, 0.3, 'sensor_green')
    m.box(-0.25, 5.0, -1.0, 0.25, 15.0, -0.4, 'steel')                 # twin blades
    m.box(-0.25, 5.0, 0.4, 0.25, 15.0, 1.0, 'steel')
    m.box(-0.15, 15.0, -0.9, 0.15, 16.6, -0.5, 'edge')
    m.box(-0.15, 15.0, 0.5, 0.15, 16.6, 0.9, 'edge')
    return m


def mvs_sword():
    """A hand-scale Maser Vibration Sword, its edge glowing red as it hums."""
    m = Model('mvs_sword')
    y = 0.0
    m.box(-0.7, 0, -0.6, 0.7, 4.5, 0.6, 'frame_dark')
    m.grip = 2.2
    m.box(-0.8, 1.0, -0.7, 0.8, 1.4, 0.7, 'kmf_gold')
    m.box(-1.8, 4.5, -0.8, 1.8, 5.6, 0.8, 'kmf_silver')
    m.box(-0.5, 4.8, -0.85, 0.5, 5.3, 0.85, 'sensor_blue')
    y = m.straight(5.6, 15.0, 1.6, 0.35, 'kmf_silver', 'mvs_red', tip=2.4, taper=0.85)
    return m


def tristan_polearm():
    """A Knight of the Round's MVS polearm, modelled on the Tristan's."""
    m = Model('tristan_polearm')
    m.grip = 8.0
    m.box(-0.5, 0, -0.5, 0.5, 20.0, 0.5, 'kmf_silver')
    for y in (4.0, 10.0, 16.0):
        m.box(-0.6, y, -0.6, 0.6, y + 0.6, 0.6, 'kmf_gold')
    m.box(-1.6, 20.0, -0.6, 1.6, 21.2, 0.6, 'kmf_gold')
    m.box(-1.0, 21.2, -0.2, 0.2, 27.0, 0.2, 'kmf_silver')
    m.box(0.2, 21.2, -0.15, 0.7, 27.0, 0.15, 'mvs_red')
    m.box(-1.0, 27.0, -0.15, 0.7, 28.2, 0.15, 'mvs_red')
    m.box(1.0, 19.0, -0.2, 3.0, 21.5, 0.2, 'kmf_silver', tilt=-22.5)   # side hook
    return m


def gefjun_disturber():
    """Rakshata's portable Gefjun Disturber: a pole with a humming violet emitter."""
    m = Model('gefjun_disturber')
    m.grip = 4.0
    m.box(-0.5, 0, -0.5, 0.5, 12.0, 0.5, 'gunmetal')
    m.box(-0.7, 3.0, -0.7, 0.7, 5.0, 0.7, 'rubber')
    m.box(-1.6, 12.0, -1.6, 1.6, 13.0, 1.6, 'frame_dark')
    m.box(-1.2, 13.0, -1.2, 1.2, 15.4, 1.2, 'gefjun')
    m.box(-1.6, 15.4, -1.6, 1.6, 16.2, 1.6, 'frame_dark')
    for s in (-1, 1):
        m.box(s * 1.6 - 0.2, 13.2, -0.2, s * 1.6 + 0.2, 15.2, 0.2, 'kmf_gold')
    return m


def sakuradite_sword():
    """A ceremonial blade with a sakuradite core, gifted by the Kyoto House."""
    m = Model('sakuradite_sword')
    m.katana(wrap='wrap_red', guard='round', guard_mat='gold', blade_mat='steel', edge='edge', blade_len=16, pommel='gold')
    m.box(-0.12, 8.0, -0.24, 0.12, 20.0, 0.24, 'sakuradite')
    return m


# ============================================================================== table
def W(id, name, owner, effect, fn, dmg, spd, reach=0.0, rarity='rare', desc=None):
    return dict(id=id, name=name, owner=owner, effect=effect, fn=fn, damage=dmg, speed=spd, reach=reach, rarity=rarity, desc=desc,
                stages=[dict(id='base', name=name, fn=fn, damage=dmg, speed=spd, reach=reach)])


WEAPONS = [
    W('zero_pistol', "Zero's Handgun", 'lelouch', 'gun', zero_pistol, 5, -1.6, desc='The sidearm Zero carries under his cape.'),
    W('officer_pistol', 'Britannian Officer Pistol', None, 'gun', officer_pistol, 5, -1.6),
    W('britannian_rifle', 'Britannian Assault Rifle', None, 'gun', britannian_rifle, 6, -2.4, 0.5),
    W('black_knights_rifle', 'Black Knights Rifle', None, 'gun', black_knights_rifle, 7, -2.4, 0.5),
    W('kallen_knife', "Kallen's Switchblade", 'kallen', 'simple', kallen_knife, 7, -1.2),
    W('rolo_knife', "Rolo's Knife", 'rolo', 'execute', rolo_knife, 8, -1.2),
    W('combat_knife', 'Combat Knife', 'akito', 'execute', combat_knife, 7, -1.2),
    W('luciano_knife', "Luciano's Knife", 'luciano', 'festering', luciano_knife, 9, -1.6, rarity='epic'),
    W('sayoko_kunai', 'Shinozaki Kunai', 'sayoko', 'chain', sayoko_kunai, 6, -1.0),
    W('tohdoh_katana', "Tohdoh's Katana", 'tohdoh', 'slash', tohdoh_katana, 11, -2.2, 0.5, rarity='epic'),
    W('xingke_jian', "Xingke's Jian", 'xingke', 'slash', xingke_jian, 11, -2.0, 0.5, rarity='epic'),
    W('officer_sabre', 'Knight of the Round Sabre', None, 'simple', officer_sabre, 9, -2.2, 0.5),
    W('bismarck_sword', "Bismarck's Sword", 'bismarck', 'execute', bismarck_sword, 14, -2.6, 1.0, rarity='epic'),
    W('jeremiah_blades', "Jeremiah's Arm Blades", 'jeremiah', 'slash', jeremiah_blades, 12, -1.8, 0.5, rarity='epic'),
    W('mvs_sword', 'Hand MVS', 'suzaku', 'explode', mvs_sword, 12, -2.0, 0.5, rarity='epic',
      desc='A Maser Vibration Sword scaled down from the Lancelot\'s.'),
    W('tristan_polearm', 'MVS Polearm', 'gino', 'cloud', tristan_polearm, 13, -2.8, 2.0, rarity='epic'),
    W('gefjun_disturber', 'Portable Gefjun Disturber', 'rakshata', 'nullify', gefjun_disturber, 6, -2.4, 1.0,
      desc='Its field jams sakuradite and the magic of the other packs alike.'),
    W('sakuradite_sword', 'Sakuradite Blade', None, 'flame', sakuradite_sword, 12, -2.2, 0.5, rarity='epic',
      desc='A Kyoto House ceremonial blade with a sakuradite core.'),
]
