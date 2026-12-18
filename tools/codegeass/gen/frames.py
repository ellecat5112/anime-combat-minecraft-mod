"""Hand-modelled Knightmare Frames.

Rigs use vanilla ModelPart semantics: y down, the ground at y = 24, the front of the frame is -z.
A frame is modelled at half size (about 33 units tall) and drawn at scale ~2.2, so a standard
Knightmare stands about 4.5 blocks, like the 4.5 m of the wiki.

`kmf(rid, **spec)` builds any humanoid frame from parts that follow Knightmare design: the
ejection block on the back, chest factspheres, slash harken housings, landspinners on the heels,
the head styles of each nation and maker, shoulder armour, hand weapons and back units (Float
System wings, energy wings, hadron cannons, capes). The FRAMES table in knightmares.py gives
every frame from the wiki its parts and colours.
"""
import math
from kit import mat
from rigs import Rig

GROUND = 24.0


def _m(c, kind='panel'):
    return c if not c.startswith('#') else mat(c, kind)


class Spec(dict):
    def __getattr__(self, k):
        return self.get(k)


DEFAULT = dict(body='#D8D8DC', trim='#3A3C44', accent='#C8A040', frame='#2E3036', eye='sensor_green', head='sutherland', chest='standard',
               build=1.0, shoulders='block', sh_size=1.0, arms='standard', weapon='rifle', weapon2=None, back=(), legs='standard', extra=(),
               crest=None, height=1.0, cockpit=None, spinners=True, harkens=2)


# ============================================================================== parts
def head(r, s, B, T, A, F, E):
    hy = -3.0          # neck
    st = s.head
    r.bone('head', 'torso', (0, hy, -0.4), anim='head', amp=0.6)
    if st == 'glasgow' or st == 'burai':
        r.ccube('head', (0, hy - 2.4, -0.4), (4.4, 4.2, 4.4), B)
        r.ccube('head', (0, hy - 2.6, -2.75), (3.4, 1.0, 0.4), E)
        r.ccube('head', (0, hy - 4.7, -0.4), (2.4, 0.6, 2.4), T)
        if st == 'burai':
            r.ccube('head', (0, hy - 3.6, -2.55), (4.6, 0.7, 0.4), T)
    elif st == 'sutherland':
        r.ccube('head', (0, hy - 2.2, -0.2), (3.2, 4.0, 4.0), B)
        r.ccube('head', (0, hy - 2.4, -2.35), (0.9, 3.0, 0.4), E)            # vertical visor slit
        r.ccube('head', (0, hy - 0.4, -2.5), (2.6, 1.0, 1.4), B)             # chin
        for sx in (-1, 1):
            r.ccube('head', (sx * 1.9, hy - 2.2, -0.2), (0.6, 3.4, 3.2), T)
    elif st == 'gloucester':
        r.ccube('head', (0, hy - 2.3, -0.3), (3.2, 4.2, 3.8), B)
        r.ccube('head', (0, hy - 2.6, -2.3), (2.4, 0.9, 0.4), E)
        r.ccube('head', (0, hy - 0.6, -2.4), (2.0, 1.2, 1.2), T)
        for sx in (-1, 1):                                                  # swept horns
            r.ccube('head', (sx * 1.6, hy - 5.0, 0.6), (0.7, 2.6, 0.9), A)
            r.ccube('head', (sx * 1.9, hy - 6.3, 1.4), (0.6, 1.4, 1.6), A)
    elif st in ('lancelot', 'vincent', 'round'):
        r.ccube('head', (0, hy - 2.1, -0.2), (3.0, 3.6, 3.4), B)
        r.ccube('head', (0, hy - 2.2, -1.95), (2.4, 0.8, 0.3), E)            # visor
        r.ccube('head', (0, hy - 1.0, -2.0), (1.6, 1.4, 0.6), T)             # face plate
        r.ccube('head', (0, hy - 4.1, -1.5), (0.8, 1.0, 1.0), A)            # forehead jewel
        if st == 'lancelot':
            for sx in (-1, 1):                                              # V antennae
                r.ccube('head', (sx * 1.3, hy - 4.6, -1.4), (1.8, 0.5, 0.5), A)
                r.ccube('head', (sx * 2.2, hy - 5.4, -1.4), (0.5, 1.6, 0.5), A)
        elif st == 'vincent':
            r.ccube('head', (0, hy - 5.4, -0.2), (0.6, 2.6, 3.6), A)        # single crest
        else:
            for sx in (-1, 1):
                r.ccube('head', (sx * 1.8, hy - 3.6, 0.2), (0.6, 2.2, 2.4), A)
            r.ccube('head', (0, hy - 4.8, 0.4), (0.8, 1.6, 3.6), A)
    elif st == 'guren':
        r.ccube('head', (0, hy - 2.2, -0.2), (3.0, 3.8, 3.4), B)
        r.ccube('head', (0, hy - 2.2, -1.95), (2.6, 0.8, 0.3), E)
        r.ccube('head', (0, hy - 0.8, -1.9), (1.4, 1.2, 0.5), T)
        r.ccube('head', (0, hy - 4.4, -0.4), (1.2, 0.8, 3.2), A)
        r.bone('braid', 'head', (0, hy - 3.6, 1.6), rot=[-25, 0, 0], anim='sway', amp=0.6)   # the long "hair"
        r.ccube('braid', (0, hy - 1.0, 3.6), (1.0, 1.0, 5.0), F)
        r.ccube('braid', (0, hy + 0.2, 6.8), (1.4, 1.4, 1.8), B)
    elif st == 'gawain':
        r.ccube('head', (0, hy - 2.6, -0.2), (4.4, 4.6, 4.4), B)
        r.ccube('head', (0, hy - 2.8, -2.45), (3.4, 0.9, 0.4), E)
        for k, sx in enumerate((-1.6, 0, 1.6)):                            # crown spikes
            r.ccube('head', (sx, hy - 5.6 - (0.8 if k == 1 else 0), 0.0), (0.7, 2.2 + (0.8 if k == 1 else 0), 0.7), A)
    elif st == 'gekka':
        r.ccube('head', (0, hy - 2.2, -0.2), (3.2, 3.8, 3.6), B)
        r.ccube('head', (0, hy - 2.3, -2.05), (2.6, 0.7, 0.3), E)
        r.ccube('head', (0, hy - 4.2, -1.0), (3.8, 0.6, 2.6), T)            # kabuto brim
        r.ccube('head', (0, hy - 5.6, -1.6), (0.6, 2.4, 0.6), A)            # horn blade
        for sx in (-1, 1):
            r.ccube('head', (sx * 2.1, hy - 1.6, 0.0), (0.6, 2.4, 3.0), T)
    elif st == 'akatsuki':
        r.ccube('head', (0, hy - 2.1, -0.2), (2.8, 3.6, 3.4), B)
        r.ccube('head', (0, hy - 2.2, -1.95), (2.2, 0.7, 0.3), E)
        for sx in (-1, 1):
            r.ccube('head', (sx * 2.0, hy - 3.0, 0.4), (1.2, 0.5, 2.8), A)
    elif st == 'alexander':
        r.ccube('head', (0, hy - 1.8, -0.8), (3.6, 2.6, 4.2), B)
        r.ccube('head', (0, hy - 1.9, -2.95), (3.0, 0.6, 0.3), E)
        for sx in (-1, 1):
            r.ccube('head', (sx * 1.2, hy - 3.4, -1.2), (0.4, 1.6, 0.4), A)
    elif st == 'shinkiro':
        r.ccube('head', (0, hy - 2.4, -0.2), (3.6, 4.2, 3.8), B)
        r.ccube('head', (0, hy - 2.6, -2.15), (2.8, 0.8, 0.3), E)
        for sx in (-1, 1):
            r.ccube('head', (sx * 1.6, hy - 5.4, 0.2), (0.6, 2.6, 0.8), A)
            r.ccube('head', (sx * 2.4, hy - 6.4, 0.2), (1.2, 0.5, 0.6), A)
    elif st == 'none':
        r.ccube('head', (0, hy - 0.8, -1.2), (2.4, 1.6, 2.2), B)
        r.ccube('head', (0, hy - 0.8, -2.35), (1.6, 0.8, 0.3), E)
    else:
        r.ccube('head', (0, hy - 2.2, -0.2), (3.2, 4.0, 3.6), B)
        r.ccube('head', (0, hy - 2.2, -2.05), (2.4, 0.8, 0.3), E)
    if s.crest:
        r.ccube('head', (0, hy - 5.2, 0.0), (0.6, 2.4, 3.0), s.crest)


def torso(r, s, B, T, A, F, E):
    w = 9.0 * s.build
    r.bone('torso', 'hips', (0, 7.5, 0), anim='breathe', amp=0.15)
    # waist (Knightmares have a slim waist joint)
    r.ccube('torso', (0, 6.6, 0), (3.6 * s.build, 2.2, 3.0), F)
    # abdomen and chest
    r.ccube('torso', (0, 4.0, -0.2), (6.0 * s.build, 3.2, 4.4), B)
    r.ccube('torso', (0, 0.2, -0.3), (w, 5.0, 5.6), B)
    r.ccube('torso', (0, -2.6, 0.0), (w * 0.72, 1.4, 4.6), T)             # collar
    if s.chest in ('standard', 'factsphere'):
        for sx in (-1, 1):
            r.ccube('torso', (sx * 1.9, 0.2, -3.25), (2.4, 2.4, 0.6), F)    # factsphere housings
            r.ccube('torso', (sx * 1.9, 0.2, -3.6), (1.4, 1.4, 0.3), 'factsphere')
    elif s.chest == 'core':                                                 # Lancelot / Guren Core Luminous jewel
        r.ccube('torso', (0, 0.4, -3.3), (2.0, 2.0, 0.8), A)
        r.ccube('torso', (0, 0.4, -3.75), (1.2, 1.2, 0.3), s.eye if s.eye != 'sensor_green' else 'sensor_green')
        for sx in (-1, 1):
            r.ccube('torso', (sx * 2.9, -0.6, -3.2), (2.2, 2.6, 0.6), T)
    elif s.chest == 'heavy':
        r.ccube('torso', (0, 0.6, -3.5), (w * 0.8, 3.6, 1.0), T)
        r.ccube('torso', (0, 0.6, -4.05), (1.6, 1.6, 0.3), 'factsphere')
    # slash harken housings (chest sides)
    if s.harkens:
        for sx in (-1, 1):
            r.ccube('torso', (sx * (w / 2 + 0.2), 2.2, -0.4), (1.0, 1.6, 2.2), 'harken')
    # the ejection block on the back
    ck = _m(s.cockpit or s.trim)
    r.ccube('torso', (0, 1.2, 4.2), (5.2, 6.4, 3.6), ck)
    r.ccube('torso', (0, 1.2, 6.05), (3.6, 4.6, 0.3), F)
    r.ccube('torso', (0, -2.4, 4.0), (3.0, 1.0, 2.4), 'vent_dark')
    # skirt plates
    if 'skirt' in s.extra:
        for sx in (-1, 1):
            r.ccube('torso', (sx * 2.6, 9.6, -0.4), (2.6, 3.6, 4.8), T)
        r.ccube('torso', (0, 9.4, -2.7), (3.2, 3.2, 0.6), T)


def shoulders(r, s, side, part, B, T, A, F, E):
    k = s.sh_size
    x = side * (4.5 * s.build + 2.2)
    st = s.shoulders
    if st == 'block':
        r.ccube(part, (x, -1.2, 0), (4.0 * k, 3.4 * k, 4.6 * k), B)
        r.ccube(part, (x + side * 0.4, -2.9 * k, 0), (3.6 * k, 0.6, 4.0 * k), T)
    elif st == 'round':
        r.ccube(part, (x, -1.0, 0), (4.4 * k, 4.0 * k, 4.4 * k), B)
        r.ccube(part, (x, -1.0, 0), (4.8 * k, 1.0, 4.8 * k), T)
    elif st == 'spike':
        r.ccube(part, (x, -1.2, 0), (3.8 * k, 3.4 * k, 4.4 * k), B)
        r.ccube(part, (x + side * 1.2, -3.8 * k, 0), (1.0, 2.6 * k, 1.0), A)
        r.ccube(part, (x + side * 0.2, -3.4 * k, 1.2), (0.8, 2.0 * k, 0.8), A)
    elif st == 'wing':                                                       # Lancelot-style swept plates
        r.ccube(part, (x, -1.2, 0.2), (3.4 * k, 3.0 * k, 4.0 * k), B)
        r.ccube(part, (x + side * 0.8, -3.0 * k, 0.6), (3.0 * k, 0.6, 3.2 * k), A)
        r.ccube(part, (x + side * 1.8, -1.0, 0.4), (0.6, 2.6 * k, 3.6 * k), T)
    elif st == 'heavy':
        r.ccube(part, (x + side * 0.6, -1.4, 0), (5.2 * k, 4.6 * k, 5.6 * k), B)
        r.ccube(part, (x + side * 0.6, -3.9 * k, 0), (4.4 * k, 0.6, 4.8 * k), A)
        r.ccube(part, (x + side * 3.3, -1.4, 0), (0.6, 3.4 * k, 4.6 * k), T)
    elif st == 'samurai':                                                    # Gekka / JLF sode plates
        r.ccube(part, (x, -1.2, 0), (3.4 * k, 3.0 * k, 3.8 * k), B)
        for i in range(3):
            r.ccube(part, (x + side * (1.9 + i * 0.25), 0.6 + i * 1.3, 0), (0.6, 1.4, 4.6 * k), T)


def arm(r, s, side, B, T, A, F, E):
    name = 'arm_l' if side > 0 else 'arm_r'
    x = side * (4.5 * s.build + 2.2)
    r.bone(name, 'torso', (x, -1.0, 0), anim=name, amp=0.55)
    shoulders(r, s, side, name, B, T, A, F, E)
    r.ccube(name, (x, 3.0, 0), (1.8, 4.0, 1.8), F)                         # upper arm (frame)
    r.ccube(name, (x, 2.4, 0), (2.4, 2.0, 2.4), B)
    claw = s.arms == 'claw_r' and side < 0
    if claw:                                                                 # Guren's silver radiant wave arm
        r.ccube(name, (x, 7.4, -0.2), (3.4, 5.4, 3.4), 'kmf_silver')
        r.ccube(name, (x, 10.6, -0.4), (4.0, 2.0, 4.0), 'kmf_silver')
        r.ccube(name, (x, 11.9, -0.4), (2.6, 0.6, 2.6), 'radiant')
        for k, (dx, dz) in enumerate(((-1.4, -1.4), (1.4, -1.4), (-1.4, 1.0), (1.4, 1.0), (0, -1.8))):
            r.ccube(name, (x + dx, 13.4, dz - 0.4), (0.8, 3.0, 0.8), 'kmf_silver')
    else:
        r.ccube(name, (x, 7.0, -0.1), (2.6, 4.8, 2.8), B)                  # forearm
        if s.arms in ('shield', 'claw_r'):
            r.ccube(name, (x + side * 1.5, 7.0, -0.1), (0.5, 3.4, 2.0), 'luminous')   # Blaze Luminous emitter
        if s.arms == 'tonfa':
            r.ccube(name, (x + side * 1.6, 7.6, 0.6), (0.6, 0.6, 5.6), F)
        r.ccube(name, (x, 9.2, -0.1), (2.8, 0.8, 3.0), T)                  # wrist harken ring
        r.ccube(name, (x, 10.6, -0.2), (2.0, 2.0, 2.2), F)                 # hand
    weapon = s.weapon if side < 0 else s.weapon2
    if weapon and not claw:
        hand_weapon(r, name, weapon, x, side, s)


def hand_weapon(r, b, w, x, side, s):
    hy = 11.0
    if w == 'rifle':
        r.ccube(b, (x, hy, -2.2), (1.0, 1.6, 6.0), 'gunmetal')
        r.ccube(b, (x, hy + 1.4, -1.0), (0.8, 1.8, 1.0), 'gunmetal')
        r.ccube(b, (x, hy - 0.4, -4.8), (0.6, 0.6, 1.6), 'frame_dark')
    elif w == 'varis':
        r.ccube(b, (x, hy, -2.4), (1.2, 2.0, 6.6), 'kmf_silver')
        r.ccube(b, (x, hy - 0.2, -5.9), (0.7, 0.7, 1.2), 'kmf_gold')
        r.ccube(b, (x, hy + 0.6, -3.6), (0.4, 0.6, 2.4), 'sensor_green')
    elif w in ('mvs', 'twin_mvs'):
        r.ccube(b, (x, hy, -0.6), (0.8, 0.8, 2.0), 'frame_dark')
        r.ccube(b, (x, hy, -6.0), (0.4, 1.2, 9.0), 'mvs_red')
        r.ccube(b, (x, hy, -6.0), (0.5, 0.5, 9.2), 'mvs_blade')
    elif w == 'katana':
        r.ccube(b, (x, hy, -0.8), (0.7, 0.7, 2.4), 'leather_black')
        r.ccube(b, (x, hy, -2.2), (1.6, 1.6, 0.4), 'kmf_gold')
        r.ccube(b, (x, hy, -7.2), (0.4, 1.0, 9.6), 'mvs_blade')
    elif w == 'lance':
        r.ccube(b, (x, hy, -3.0), (0.8, 0.8, 16.0), 'gunmetal')
        r.ccube(b, (x, hy, -12.0), (1.8, 1.8, 4.0), _m(s.accent))
        r.ccube(b, (x, hy, -2.6), (2.6, 2.6, 1.0), _m(s.accent))
    elif w == 'cannon':
        r.ccube(b, (x, hy - 0.2, -2.4), (1.8, 2.0, 7.0), 'gunmetal')
        r.ccube(b, (x, hy - 0.2, -6.3), (1.2, 1.2, 1.0), 'frame_dark')
    elif w == 'hadron_rifle':
        r.ccube(b, (x, hy, -2.6), (1.4, 1.8, 7.4), _m(s.trim))
        r.ccube(b, (x, hy, -6.6), (1.0, 1.0, 0.6), 'hadron')
    elif w == 'tonfa':
        r.ccube(b, (x, hy, -1.0), (0.8, 0.8, 4.4), 'frame_dark')
    elif w == 'sword':
        r.ccube(b, (x, hy, -1.2), (0.9, 0.9, 2.6), _m(s.accent))
        r.ccube(b, (x, hy, -2.6), (2.4, 1.0, 0.6), _m(s.accent))
        r.ccube(b, (x, hy, -8.6), (0.5, 1.6, 11.6), 'kmf_silver')
    elif w == 'shield':
        r.ccube(b, (x + side * 1.4, hy - 3.6, -0.6), (0.8, 7.0, 4.6), _m(s.body))
        r.ccube(b, (x + side * 1.85, hy - 3.6, -0.6), (0.2, 4.0, 2.0), _m(s.accent))
    elif w == 'claws':
        for dz in (-1.0, 0.0, 1.0):
            r.ccube(b, (x, hy + 1.8, dz - 1.8), (0.4, 0.5, 3.6), 'mvs_blade')
    elif w == 'chain':
        r.ccube(b, (x, hy + 1.6, -0.2), (1.2, 1.2, 1.2), 'harken')


def legs(r, s, B, T, A, F, E):
    heavy = s.legs == 'heavy'
    for side, an in ((1, 'leg_l'), (-1, 'leg_r')):
        n = an
        x = side * 2.4 * max(1.0, s.build * 0.95)
        r.bone(n, 'hips', (x, 10.0, 0), anim=an, amp=0.45)
        r.ccube(n, (x, 12.4, 0), (2.2, 4.0, 2.2), F)                       # thigh frame
        r.ccube(n, (x, 12.0, -0.1), (2.9 if not heavy else 3.6, 3.6, 3.0), B)
        r.ccube(n, (x, 15.2, -1.0), (2.2, 1.6, 1.4), T)                    # knee plate
        r.ccube(n, (x, 18.4, 0.0), (2.6 if not heavy else 3.4, 5.6, 3.0 if not heavy else 3.8), B)   # shin
        r.ccube(n, (x, 17.4, 1.75), (1.6, 2.6, 0.6), 'vent_dark')         # calf vent
        # foot
        r.ccube(n, (x, 22.9, -0.8), (2.8 if not heavy else 3.6, 2.2, 5.0), T)
        r.ccube(n, (x, 23.4, -3.6), (2.2, 1.2, 1.0), B)
        if s.spinners:
            sb = n + '_spinner'
            r.bone(sb, n, (x, 22.6, 2.4), anim='wheel', amp=1.0)
            for sxx in (-1, 1):
                r.ccube(sb, (x + sxx * 1.45, 22.6, 2.4), (0.5, 2.6, 2.6), 'spinner')
            r.ccube(sb, (x, 22.6, 2.4), (2.6, 0.6, 0.6), 'joint')
        if 'spurs' in s.extra:
            r.ccube(n, (x + side * 1.6, 19.0, 0.6), (0.4, 3.0, 0.4), _m(s.accent))


def hips(r, s, B, T, A, F, E):
    r.bone('hips', None, (0, 9.8, 0))
    r.ccube('hips', (0, 9.6, 0), (6.2 * max(1.0, s.build * 0.95), 2.6, 3.6), T)
    r.ccube('hips', (0, 9.0, -1.9), (2.0, 2.4, 0.6), B)                    # crotch plate
    if s.harkens and s.harkens > 2:
        for sx in (-1, 1):
            r.ccube('hips', (sx * 3.4, 9.6, -0.4), (0.8, 1.6, 2.0), 'harken')


def back_units(r, s, B, T, A, F, E):
    for unit in s.back:
        if unit == 'float':                                                # Float System wings
            r.bone('wings', 'torso', (0, -0.6, 6.0))
            r.ccube('wings', (0, -0.6, 6.6), (4.0, 2.4, 1.6), F)
            for side, an in ((1, 'wing_l'), (-1, 'wing_r')):
                n = 'float_' + ('l' if side > 0 else 'r')
                r.bone(n, 'wings', (side * 1.8, -0.8, 6.8), rot=[0, 0, -side * 18], anim=an, amp=0.25)
                r.ccube(n, (side * 6.0, -0.8, 7.0), (8.0, 0.8, 2.4), B)
                r.ccube(n, (side * 6.4, 0.1, 7.0), (7.0, 0.6, 1.4), 'energy_wing')
                r.ccube(n, (side * 9.6, -0.8, 7.4), (1.2, 2.4, 2.8), T)
        elif unit == 'energy_wings':                                       # Albion / SEITEN energy wings
            r.bone('wings', 'torso', (0, -1.0, 6.2))
            r.ccube('wings', (0, -1.0, 6.6), (3.6, 3.0, 1.6), A)
            glowm = s.wingmat or 'energy_wing_green'
            for side, an in ((1, 'wing_l'), (-1, 'wing_r')):
                for k, (ang, ln) in enumerate(((-34, 11), (-12, 12), (12, 10))):
                    n = f'ewing_{"l" if side > 0 else "r"}{k}'
                    r.bone(n, 'wings', (side * 1.6, -1.0 + k * 1.2, 6.8), rot=[0, 0, -side * ang], anim=an, amp=0.3, phase=k * 0.6)
                    r.ccube(n, (side * (1.6 + ln / 2), -1.0 + k * 1.2, 7.0), (ln, 0.9, 0.6), glowm)
                    r.ccube(n, (side * (1.6 + 1.0), -1.0 + k * 1.2, 7.0), (2.0, 1.2, 1.0), B)
        elif unit == 'hadron':                                             # shoulder hadron cannons
            for sx in (-1, 1):
                r.ccube('torso', (sx * 3.2, -4.2, 2.0), (2.0, 2.0, 7.0), _m(s.trim))
                r.ccube('torso', (sx * 3.2, -4.2, -1.7), (1.4, 1.4, 0.4), 'hadron')
        elif unit == 'stark':                                              # Mordred's Stark Hadron backpack cannons
            r.ccube('torso', (0, -1.0, 7.4), (8.0, 6.0, 3.2), B)
            for sx in (-1, 1):
                r.ccube('torso', (sx * 4.6, -5.0, 3.0), (2.6, 2.6, 9.0), _m(s.trim))
                r.ccube('torso', (sx * 4.6, -5.0, -1.6), (1.8, 1.8, 0.4), 'hadron')
        elif unit == 'cape':
            r.bone('cape', 'torso', (0, -2.4, 3.6), rot=[8, 0, 0], anim='sway', amp=0.4)
            r.ccube('cape', (0, 5.0, 6.6), (9.0, 15.0, 0.4), _m(s.capecol or s.accent, 'cloth'))
        elif unit == 'missiles':
            for sx in (-1, 1):
                r.ccube('torso', (sx * 3.4, -3.4, 3.4), (2.6, 2.4, 3.4), _m(s.trim))
                r.ccube('torso', (sx * 3.4, -3.4, 1.6), (2.0, 1.6, 0.3), 'frame_dark')
        elif unit == 'thrusters':
            for sx in (-1, 1):
                r.bone(f'thr{sx}', 'torso', (sx * 2.2, 3.0, 6.6), anim='thrust', amp=1.0)
                r.ccube(f'thr{sx}', (sx * 2.2, 3.6, 6.8), (1.2, 1.2, 1.2), 'thruster')
        elif unit == 'gefjun':
            r.ccube('torso', (0, -3.6, 3.0), (6.0, 1.6, 3.0), 'gefjun')
        elif unit == 'druid':                                              # Shinkiro's chest prism
            r.ccube('torso', (0, 0.2, -3.6), (2.4, 2.4, 0.6), 'gefjun')
        elif unit == 'harken_boost':
            for sx in (-1, 1):
                r.ccube('torso', (sx * 1.6, -2.2, 6.2), (1.0, 1.0, 1.8), 'thruster')


# ============================================================================== frames
def kmf(rid, **kw):
    s = Spec(DEFAULT, **kw)
    B, T, A, F = _m(s.body), _m(s.trim), _m(s.accent, 'metal'), _m(s.frame, 'metal')
    E = s.eye
    r = Rig(rid)
    hips(r, s, B, T, A, F, E)
    torso(r, s, B, T, A, F, E)
    head(r, s, B, T, A, F, E)
    for side in (-1, 1):
        arm(r, s, side, B, T, A, F, E)
    legs(r, s, B, T, A, F, E)
    back_units(r, s, B, T, A, F, E)
    sc = 2.2 * s.height
    return r, dict(width=round(1.0 * sc, 2), height=round(33 / 16 * sc, 2), scale=round(sc, 3), flying='float' in s.back or 'energy_wings' in s.back)


def gunru(rid, body='#5A6A48', trim='#3A4230', **kw):
    """Chinese Federation Gun-Ru: a squat, tank-like frame on a tracked base with a long gun."""
    B, T = _m(body), _m(trim)
    r = Rig(rid)
    r.bone('hips', None, (0, 20, 0))
    r.ccube('hips', (0, 20.5, 0), (9, 3, 10), T)
    for sx in (-1, 1):
        r.bone(f'wheel{sx}', 'hips', (sx * 4.6, 22.0, 0), anim='wheel')
        r.ccube(f'wheel{sx}', (sx * 4.6, 22.0, 0), (1.4, 4.0, 8.0), 'tread')
    r.bone('torso', 'hips', (0, 19, 0), anim='breathe', amp=0.2)
    r.ccube('torso', (0, 16.0, 0), (8, 6, 7), B)
    r.ccube('torso', (0, 12.6, 0.6), (5.0, 1.0, 5.0), T)
    r.ccube('torso', (0, 16.0, 3.8), (4.0, 4.0, 1.0), 'vent_dark')
    r.bone('head', 'torso', (0, 12.2, -0.6), anim='turret', amp=0.8)
    r.ccube('head', (0, 11.0, -0.4), (3.0, 2.2, 3.0), B)
    r.ccube('head', (0, 11.0, -2.0), (2.0, 0.8, 0.3), 'sensor_red')
    for side, an in ((1, 'arm_l'), (-1, 'arm_r')):
        r.bone(an, 'torso', (side * 5.0, 14.4, 0), anim=an, amp=0.3)
        r.ccube(an, (side * 5.0, 16.0, 0), (2.0, 4.0, 2.0), T)
        if side < 0:
            r.ccube(an, (side * 5.0, 17.8, -4.5), (1.4, 1.4, 9.0), 'gunmetal')
        else:
            r.ccube(an, (side * 5.0, 18.2, -1), (2.2, 1.8, 3.0), B)
    return r, dict(width=2.6, height=2.2, scale=1.6, flying=False)


def panzer(rid, body='#6A6E58', trim='#3A3E30', accent='#C0A040', **kw):
    """Europia's Panzer-Hummel: a heavy, four-wheeled frame with twin shoulder cannons."""
    s = Spec(DEFAULT, body=body, trim=trim, accent=accent, head='none', shoulders='heavy', weapon='cannon', weapon2='cannon', build=1.25,
             legs='heavy', back=('missiles',), harkens=0)
    r, meta = kmf(rid, **s)
    return r, dict(meta, height=round(meta['height'] * 0.85, 2))


def kgf(rid, body='#E07020', trim='#4A4A50', accent='#E8C040', eye='sensor_red', spikes=True, **kw):
    """A Knight Giga Fortress (Siegfried): a huge armoured sphere with spikes and flight thrusters."""
    B, T, A = _m(body), _m(trim), _m(accent, 'metal')
    r = Rig(rid)
    r.bone('core', None, (0, 12, 0), anim='hover', amp=1.0)
    r.ccube('core', (0, 12, 0), (14, 12, 14), B)
    r.ccube('core', (0, 12, 0), (16, 8, 10), B)
    r.ccube('core', (0, 12, 0), (10, 15, 10), B)
    r.ccube('core', (0, 11, -7.4), (4, 3, 1), eye)
    r.ccube('core', (0, 16, -7.2), (8, 1.2, 1.2), T)
    if spikes:
        for k in range(8):
            a = k * math.pi / 4
            r.ccube('core', (math.cos(a) * 8.6, 12 + math.sin(a) * 6.5, 0), (2.0, 2.0, 2.0), A)
            r.ccube('core', (math.cos(a) * 10.4, 12 + math.sin(a) * 8.0, 0), (1.0, 1.0, 1.0), A)
    for sx in (-1, 1):
        r.bone(f'thr{sx}', 'core', (sx * 5, 19, 5), anim='thrust')
        r.ccube(f'thr{sx}', (sx * 5, 19.6, 5), (2, 2, 2), 'thruster')
    r.ccube('core', (0, 9, 7.4), (6, 5, 1.2), T)
    return r, dict(width=4.0, height=4.4, scale=1.9, flying=True)


def alexander(rid, body='#4E5A6A', trim='#2A3038', accent='#C0C8D0', eye='sensor_green', **kw):
    """W-0's Alexander: a slim frame with insect-like legs and wrist blades (can run on all fours)."""
    return kmf(rid, body=body, trim=trim, accent=accent, head='alexander', eye=eye, shoulders='round', sh_size=0.8, build=0.85,
               weapon='claws', weapon2='claws', extra=('spurs',), harkens=2, height=0.9, **kw)


def mark_nemo(rid, **kw):
    return kmf(rid, body='#2A2A30', trim='#7A2AA0', accent='#E8C040', head='round', eye='sensor_red', shoulders='wing', back=('energy_wings',),
               wingmat='energy_wing_red', weapon='sword', build=0.85, height=0.85, **kw)


# ---------------------------------------------------------------------------- vehicles
def tank(rid, body='#6A6A58', trim='#3E3E34', gun=8.0, turret=True, **kw):
    B, T = _m(body), _m(trim)
    r = Rig(rid)
    r.bone('hull', None, (0, 19, 0))
    r.ccube('hull', (0, 19.5, 0), (10, 4, 16), B)
    r.ccube('hull', (0, 17.4, -6.8), (9, 1.0, 2.6), T)
    for sx in (-1, 1):
        r.bone(f'track{sx}', 'hull', (sx * 5.6, 22, 0), anim='wheel', amp=0.5)
        r.ccube(f'track{sx}', (sx * 5.6, 22, 0), (2.4, 4, 17), 'tread')
    if turret:
        r.bone('head', 'hull', (0, 16.5, 1), anim='turret', amp=0.8)
        r.ccube('head', (0, 15.6, 1.4), (7, 2.8, 7), B)
        r.ccube('head', (0, 15.6, 1.4 - 3.5 - gun / 2), (1.0, 1.0, gun), 'gunmetal')
        r.ccube('head', (2.0, 13.8, 3.0), (1.4, 1.0, 1.4), T)
    return r, dict(width=2.4, height=1.6, scale=1.5, flying=False)


def jeep(rid, body='#5A6048', trim='#2E3028', **kw):
    B, T = _m(body), _m(trim)
    r = Rig(rid)
    r.bone('hull', None, (0, 20, 0))
    r.ccube('hull', (0, 19.6, 0), (8, 3, 14), B)
    r.ccube('hull', (0, 16.8, 1.6), (7.6, 2.6, 6), T)
    r.ccube('hull', (0, 16.6, -2.0), (7.4, 2.4, 0.4), 'canopy')
    for sx in (-1, 1):
        for sz in (-4.6, 4.6):
            r.bone(f'w{sx}{sz}', 'hull', (sx * 4.2, 22, sz), anim='wheel', amp=1.0)
            r.ccube(f'w{sx}{sz}', (sx * 4.2, 22, sz), (1.4, 4, 4), 'rubber')
    return r, dict(width=1.8, height=1.3, scale=1.0, flying=False)


def vtol(rid, body='#6A6A72', trim='#3A3A44', rotors=2, gunship=False, **kw):
    B, T = _m(body), _m(trim)
    r = Rig(rid)
    r.bone('hull', None, (0, 14, 0), anim='hover', amp=0.6)
    r.ccube('hull', (0, 14, 0), (7, 6, 22), B)
    r.ccube('hull', (0, 12.6, -11.8), (5, 3, 2), 'canopy')
    r.ccube('hull', (0, 11.0, 11.0), (1.2, 5, 4), T)
    for sx in (-1, 1):
        r.ccube('hull', (sx * 7, 13, 0), (8, 1.0, 5), T)
        r.bone(f'rot{sx}', 'hull', (sx * 11.5, 11.0, 0), anim='rotor', amp=1.0)
        r.ccube(f'rot{sx}', (sx * 11.5, 11.0, 0), (12, 0.3, 1.2), 'frame_dark')
        r.ccube(f'rot{sx}', (sx * 11.5, 11.0, 0), (1.2, 0.3, 12), 'frame_dark')
        r.ccube('hull', (sx * 11.5, 12.4, 0), (2.4, 2.4, 4), B)
        if gunship:
            r.ccube('hull', (sx * 4.2, 16.4, -6), (1.4, 1.4, 6), 'gunmetal')
    return r, dict(width=3.0, height=1.8, scale=1.6, flying=True)


def jet(rid, body='#7A7E88', trim='#3A3E48', **kw):
    B, T = _m(body), _m(trim)
    r = Rig(rid)
    r.bone('hull', None, (0, 16, 0))
    r.ccube('hull', (0, 16, 0), (3.6, 3.2, 22), B)
    r.ccube('hull', (0, 14.2, -6), (2.4, 1.4, 5), 'canopy_dark')
    r.ccube('hull', (0, 16.6, 2), (20, 0.6, 7), B)
    r.ccube('hull', (0, 12.0, 9), (0.6, 6, 4), T)
    r.ccube('hull', (0, 16.2, 11.4), (2.6, 2.4, 1), 'thruster')
    return r, dict(width=2.6, height=1.2, scale=1.4, flying=True)


def ship(rid, body='#E8E8EC', trim='#3A3E54', accent='#C8A040', length=60, blades=True, glowmat='energy_wing', **kw):
    """A floating battleship (Avalon, Ikaruga, Logres-class...): long hull, bridge tower, float blades."""
    B, T, A = _m(body), _m(trim), _m(accent, 'metal')
    L = length
    r = Rig(rid)
    r.bone('hull', None, (0, 10, 0), anim='hover', amp=0.4)
    r.ccube('hull', (0, 12, 0), (14, 8, L), B)
    r.ccube('hull', (0, 12, -L / 2 - 4), (9, 6, 8), B)
    r.ccube('hull', (0, 12, -L / 2 - 9), (5, 4, 4), T)
    r.ccube('hull', (0, 6.0, L / 6), (8, 4, L / 3), T)                     # bridge
    r.ccube('hull', (0, 3.4, L / 6 - 2), (5, 2, 6), 'canopy_dark')
    r.ccube('hull', (0, 16.4, 0), (10, 1, L * 0.8), T)
    for sx in (-1, 1):
        r.ccube('hull', (sx * 8.5, 12, -L / 4), (3, 4, L / 3), A)
        r.ccube('hull', (sx * 7.6, 9.0, L / 2 - 4), (3, 3, 4), 'thruster')
        if blades:
            r.bone(f'blade{sx}', 'hull', (sx * 7, 12, 0), rot=[0, 0, -sx * 10], anim='sway', amp=0.15)
            r.ccube(f'blade{sx}', (sx * 17, 12, 4), (20, 1.2, 12), B)
            r.ccube(f'blade{sx}', (sx * 17, 13.0, 4), (18, 0.6, 6), glowmat)
    for k in range(3):
        r.ccube('hull', (0, 7.4, -L / 2 + 6 + k * 7), (2, 1.6, 5), 'gunmetal')
    return r, dict(width=6.0, height=3.4, scale=2.0, flying=True)


def submarine(rid, body='#2A2E38', trim='#14161C', **kw):
    B, T = _m(body), _m(trim)
    r = Rig(rid)
    r.bone('hull', None, (0, 16, 0))
    r.ccube('hull', (0, 16, 0), (9, 8, 40), B)
    r.ccube('hull', (0, 10.6, -4), (4, 4, 8), T)
    r.bone('prop', 'hull', (0, 16, 20.5), anim='spin')
    r.ccube('prop', (0, 16, 20.5), (6, 6, 0.6), 'gunmetal')
    return r, dict(width=3.2, height=2.0, scale=1.5, flying=False)


def boat(rid, body='#D8D8DC', trim='#2A3A5A', **kw):
    B, T = _m(body), _m(trim)
    r = Rig(rid)
    r.bone('hull', None, (0, 20, 0))
    r.ccube('hull', (0, 20.5, 0), (8, 3, 18), B)
    r.ccube('hull', (0, 21.0, -10), (5, 2, 3), B)
    r.ccube('hull', (0, 17.6, 2), (6, 3, 6), T)
    r.ccube('hull', (0, 17.4, -1.2), (5.6, 2.4, 0.4), 'canopy')
    return r, dict(width=2.0, height=1.2, scale=1.2, flying=False)


def truck(rid, body='#5A6048', trim='#2E3028', long=22, **kw):
    B, T = _m(body), _m(trim)
    r = Rig(rid)
    r.bone('hull', None, (0, 19, 0))
    r.ccube('hull', (0, 19, -long / 2 + 3), (8, 6, 6), B)
    r.ccube('hull', (0, 17.6, -long / 2 - 0.1), (7, 2.6, 0.4), 'canopy')
    r.ccube('hull', (0, 18, 3), (8.4, 8, long - 6), T)
    for sx in (-1, 1):
        for sz in (-long / 2 + 3, 0, long / 2 - 3):
            r.bone(f'w{sx}{sz}', 'hull', (sx * 4.2, 22, sz), anim='wheel', amp=1.0)
            r.ccube(f'w{sx}{sz}', (sx * 4.2, 22, sz), (1.4, 4, 4), 'rubber')
    return r, dict(width=2.0, height=2.0, scale=1.4, flying=False)


def g1base(rid, body='#E8E4D8', trim='#6A4A2A', accent='#C8A040', **kw):
    """The G-1 Base: a land battleship with a command bridge and a launch catapult."""
    B, T, A = _m(body), _m(trim), _m(accent, 'metal')
    r = Rig(rid)
    r.bone('hull', None, (0, 16, 0))
    r.ccube('hull', (0, 16, 0), (20, 10, 34), B)
    r.ccube('hull', (0, 9, 6), (12, 4, 14), T)
    r.ccube('hull', (0, 6.4, 2), (8, 2, 4), 'canopy_dark')
    r.ccube('hull', (0, 10.6, -12), (6, 1, 14), A)
    for sx in (-1, 1):
        for sz in (-12, 0, 12):
            r.bone(f'tr{sx}{sz}', 'hull', (sx * 10.6, 21.5, sz), anim='wheel', amp=0.4)
            r.ccube(f'tr{sx}{sz}', (sx * 10.6, 21.5, sz), (2.4, 5, 9), 'tread')
    return r, dict(width=5.0, height=3.0, scale=2.0, flying=False)


def train(rid, body='#4A4E56', trim='#2A2C30', **kw):
    B, T = _m(body), _m(trim)
    r = Rig(rid)
    r.bone('hull', None, (0, 18, 0))
    r.ccube('hull', (0, 17, 0), (9, 9, 34), B)
    r.ccube('hull', (0, 11.6, -6), (6, 2, 10), T)
    r.ccube('hull', (0, 10.0, -12), (1.6, 1.6, 12), 'gunmetal')
    for sx in (-1, 1):
        for sz in (-12, -4, 4, 12):
            r.bone(f'w{sx}{sz}', 'hull', (sx * 4.0, 22.5, sz), anim='wheel', amp=1.0)
            r.ccube(f'w{sx}{sz}', (sx * 4.0, 22.5, sz), (1.0, 3, 3), 'frame_dark')
    return r, dict(width=2.6, height=2.0, scale=1.5, flying=False)


def blimp(rid, body='#D8D4C8', trim='#5A5A62', **kw):
    B, T = _m(body), _m(trim)
    r = Rig(rid)
    r.bone('hull', None, (0, 8, 0), anim='hover', amp=0.5)
    r.ccube('hull', (0, 6, 0), (14, 14, 40), B)
    r.ccube('hull', (0, 15, 2), (5, 3, 10), T)
    r.ccube('hull', (0, 6, 21), (1, 12, 6), T)
    return r, dict(width=4.0, height=3.4, scale=1.8, flying=True)


def rocket(rid, body='#E8E8EC', trim='#C02020', **kw):
    B, T = _m(body), _m(trim)
    r = Rig(rid)
    r.bone('hull', None, (0, 4, 0))
    r.ccube('hull', (0, 4, 0), (5, 40, 5), B)
    r.ccube('hull', (0, -17.5, 0), (3, 3, 3), T)
    for sx in (-1, 1):
        r.ccube('hull', (sx * 3.2, 21, 0), (1.4, 6, 4), T)
    r.bone('thr', 'hull', (0, 24, 0), anim='thrust')
    r.ccube('thr', (0, 24.5, 0), (3, 1.5, 3), 'thruster')
    return r, dict(width=1.6, height=5.2, scale=2.0, flying=True)
