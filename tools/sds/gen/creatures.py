"""Hand-modelled Seven Deadly Sins creatures and demons as entity rigs.

Rigs use vanilla ModelPart semantics: y down, ground at y = 24, the front of the model is -z.
A handful of body plans (pig, hound, horse, demon, serpent/dragon, giant, flier, small critter)
are built from parameters, and every creature from the wiki gets one of them with its own colours,
horns, heads, arms, wings and size, following its wiki description.
"""
import math
import kit  # noqa: F401
from rigs import Rig


# =========================================================================== shared parts
def eyes(r, bone, cx, cy, cz, gap, mat='eye_yellow', size=0.9):
    for s in (-1, 1):
        r.ccube(bone, (cx + s * gap, cy, cz), (size, size, 0.4), mat)


def horns(r, bone, cx, cy, cz, spread, mat, n=1, length=3.0, up=True):
    for s in (-1, 1):
        for k in range(n):
            r.ccube(bone, (cx + s * (spread + k * 0.8), cy - (length / 2 + k * length * 0.8 if up else 0), cz),
                    (0.9, length if up else 0.9, 0.9 if up else length), mat)


def legs4(r, body, x, y, front_z, back_z, length, w, mat, foot='claw'):
    for (lx, lz, an) in ((x, front_z, 'leg_l'), (-x, front_z, 'leg_r'), (x, back_z, 'leg_r'), (-x, back_z, 'leg_l')):
        n = f'leg_{"f" if lz < 0 else "b"}{"l" if lx > 0 else "r"}'
        r.bone(n, body, (lx, y, lz), anim=an, amp=0.9)
        r.ccube(n, (lx, y + length / 2, lz), (w, length, w), mat)
        r.ccube(n, (lx, 24 - 0.6, lz - 0.4), (w + 0.4, 1.2, w + 0.8), foot)


# =========================================================================== body plans
def pig(rid, skin='pig_pink', dark='pig_dark', size=1.0, hat=False, tusks=False, fur=None):
    r = Rig(rid)
    r.bone('body', None, (0, 15, 0), anim='breathe', amp=0.3)
    r.ccube('body', (0, 15, 0), (10, 9, 14), skin)
    if fur:
        r.ccube('body', (0, 11, 1), (10.4, 1.6, 12), fur)
    r.bone('head', 'body', (0, 13, -7), anim='head')
    r.ccube('head', (0, 13, -10), (8, 7, 6), skin)
    r.ccube('head', (0, 14.5, -13.6), (4, 3, 1.4), dark)                # snout
    r.ccube('head', (-0.8, 14.5, -14.35), (0.6, 0.8, 0.2), 'hollow_black')
    r.ccube('head', (0.8, 14.5, -14.35), (0.6, 0.8, 0.2), 'hollow_black')
    eyes(r, 'head', 0, 11.6, -13.1, 2.2, 'hollow_black', 0.8)
    for s in (-1, 1):                                                  # M-shaped ears
        r.ccube('head', (s * 3.2, 9.2, -9), (2.4, 2.2, 0.6), dark)
    if tusks:
        for s in (-1, 1):
            r.ccube('head', (s * 2.2, 16.0, -13.6), (0.6, 2.0, 0.6), 'bone')
    if hat:                                                            # Hawk Mama wears the Boar Hat tavern
        r.ccube('body', (0, 8.0, 0), (9, 3, 11), 'wood')
        r.ccube('body', (0, 5.6, 0), (10, 1.6, 12), 'cloth_red')
        r.ccube('body', (0, 4.4, 0), (8, 1.0, 10), 'wood_dark')
    legs4(r, 'body', 3.2, 19, -4.5, 4.5, 5, 2.8, skin, dark)
    r.bone('tail', 'body', (0, 13, 7), rot=[30, 0, 0], anim='tail', amp=0.5)
    r.ccube('tail', (0, 13, 8.2), (1, 1, 2.4), dark)
    return r, dict(width=0.9 * size, height=1.0 * size, scale=size)


def hound(rid, fur='fur_grey', belly='fur_white', heads=1, size=1.0, mane=None, fangs=False, vines=False, horns_=None, antlers=None):
    r = Rig(rid)
    r.bone('body', None, (0, 12, 0), anim='breathe', amp=0.4)
    r.ccube('body', (0, 11, 0), (8, 8, 18), fur)
    r.ccube('body', (0, 14.6, 0), (7, 1.2, 16), belly)
    if mane:
        r.ccube('body', (0, 10.5, -6), (9.6, 9.6, 6), mane)
    if vines:
        for k in range(5):
            r.ccube('body', (2.6 * (-1) ** k, 7, -6 + k * 3), (1, 1, 3), 'moss')
    for h in range(heads):
        hx = (h - (heads - 1) / 2) * 5.0
        hn = 'head' if h == 0 else f'head{h}'
        r.bone(hn, 'body', (hx, 9, -9), anim='head')
        r.ccube(hn, (hx, 9, -12), (6, 6, 6), fur)
        r.ccube(hn, (hx, 10.6, -16), (3.4, 3, 3.4), fur)
        r.ccube(hn, (hx, 12.4, -16), (3.0, 0.8, 3.0), 'hollow_black')
        eyes(r, hn, hx, 8.4, -15.1, 1.6, 'eye_yellow', 0.8)
        for s in (-1, 1):
            r.ccube(hn, (hx + s * 2.0, 5.4, -11), (1.4, 2.4, 1.2), fur)
        if fangs:
            for s in (-1, 1):
                r.ccube(hn, (hx + s * 1.0, 13.6, -16.8), (0.5, 2.6, 0.5), 'bone')
        if horns_:
            horns(r, hn, hx, 6, -11, 2.0, horns_, length=4.0)
        if antlers:
            for s in (-1, 1):
                r.ccube(hn, (hx + s * 2.2, 3.0, -11), (0.6, 5.0, 0.6), antlers)
                r.ccube(hn, (hx + s * 3.4, 2.0, -11), (2.4, 0.6, 0.6), antlers)
                r.ccube(hn, (hx + s * 2.6, 0.8, -11), (0.6, 2.4, 0.6), antlers)
    legs4(r, 'body', 2.8, 15, -6.5, 6.5, 9, 2.4, fur)
    r.bone('tail', 'body', (0, 8, 9), rot=[50, 0, 0], anim='tail', amp=0.7)
    r.ccube('tail', (0, 8, 13), (1.8, 1.8, 8), fur)
    return r, dict(width=1.0 * size, height=1.4 * size, scale=size)


def horse(rid, coat='fur_white', mane='cloth_yellow', legs=4, wings=False, size=1.0):
    r = Rig(rid)
    r.bone('body', None, (0, 10, 0), anim='breathe', amp=0.3)
    r.ccube('body', (0, 9, 0), (8, 8, 18), coat)
    r.bone('neck', 'body', (0, 7, -8), rot=[-30, 0, 0], anim='head')
    r.ccube('neck', (0, 2, -10), (4, 10, 4), coat)
    r.ccube('neck', (0, 0.5, -8.6), (1.4, 12, 2), mane)
    r.ccube('neck', (0, -3.4, -13), (3.6, 3.6, 7), coat)
    eyes(r, 'neck', 0, -4.2, -12, 1.9, 'eye_red' if legs > 4 else 'sapphire', 0.7)
    zs = [-7.0, 7.0] if legs == 4 else [-7.5, -2.5, 2.5, 7.5]
    for k, z in enumerate(zs):
        for s in (-1, 1):
            n = f'leg{k}{"l" if s > 0 else "r"}'
            r.bone(n, 'body', (s * 2.6, 13, z), anim='leg_l' if (k + (s > 0)) % 2 else 'leg_r', amp=0.9)
            r.ccube(n, (s * 2.6, 18.5, z), (2.2, 11, 2.2), coat)
            r.ccube(n, (s * 2.6, 23.4, z), (2.6, 1.2, 2.6), 'hollow_black')
    r.bone('tail', 'body', (0, 6, 9), rot=[40, 0, 0], anim='tail', amp=0.5)
    r.ccube('tail', (0, 9, 11), (1.8, 8, 1.8), mane)
    if wings:
        for s, an in ((1, 'wing_l'), (-1, 'wing_r')):
            n = 'wing_' + ('l' if s > 0 else 'r')
            r.bone(n, 'body', (s * 4, 5, -3), anim=an, amp=0.8)
            r.ccube(n, (s * 11, 5, -1), (14, 0.6, 8), 'feather')
    return r, dict(width=1.3 * size, height=1.6 * size, scale=size)


def demon(rid, skin, arms=2, horn=None, wings=None, fat=False, face=None, size=1.0, ears=False, beak=False, skirt=None, mark='demon_mark',
          eye='eye_yellow'):
    """A bipedal demon. `fat`: Red Demon belly. `arms`: 2, 4 or 6. `face`: a mat for a clown/mask face."""
    r = Rig(rid)
    r.bone('hips', None, (0, 12, 0))
    r.ccube('hips', (0, 11, 0), (9, 4, 6), skirt or skin)
    r.bone('torso', 'hips', (0, 9, 0), anim='breathe')
    if fat:
        r.ccube('torso', (0, 3, -0.5), (14, 12, 10), skin)
        r.ccube('torso', (0, 5, -5.6), (10, 8, 1), 'demon_white' if mark == 'demon_mark' else mark)
    else:
        r.ccube('torso', (0, 2.5, 0), (10, 13, 6), skin)
        r.ccube('torso', (0, 0, -3.1), (6, 2, 0.3), mark)
    r.bone('head', 'torso', (0, -4, -0.5), anim='head')
    r.ccube('head', (0, -8, -0.5), (8, 8, 8), face or skin)
    eyes(r, 'head', 0, -8.5, -4.6, 1.8, eye, 1.2)
    r.ccube('head', (0, -5.4, -4.6), (4, 1.0, 0.3), 'teeth')
    if beak:
        r.ccube('head', (0, -7, -6.4), (2.4, 2.0, 4), 'gold_dark')
        r.ccube('head', (0, -12.6, -0.5), (1.2, 2.4, 6), 'demon_red')       # coxcomb
    if horn:
        horns(r, 'head', 0, -12, -0.5, 3.0, horn, length=3.6)
    if ears:
        for s in (-1, 1):
            r.ccube('head', (s * 2.4, -15, 0), (1.4, 6, 1.0), skin)
    k = arms // 2
    for i in range(k):
        for s, an in ((1, 'arm_l'), (-1, 'arm_r')):
            n = f'arm{i}{"l" if s > 0 else "r"}'
            r.bone(n, 'torso', (s * (6 + (2 if fat else 0)), -2 + i * 4, 0), anim=an, amp=0.8, phase=i * 0.7)
            r.ccube(n, (s * (7.6 + (2 if fat else 0)), 4 + i * 4, 0), (3.4, 13 - i * 2, 3.4), skin)
            for f in range(3):
                r.ccube(n, (s * (7.6 + (2 if fat else 0)) - 1.1 + f * 1.1, 11 + i * 2, -1.2), (0.6, 2.2, 0.6), 'claw')
    for s, an in ((1, 'leg_l'), (-1, 'leg_r')):
        n = 'leg_' + ('l' if s > 0 else 'r')
        r.bone(n, 'hips', (s * 2.6, 13, 0), anim=an)
        r.ccube(n, (s * 2.6, 18.5, 0), (3.6, 11, 3.6), skin)
        r.ccube(n, (s * 2.6, 23.4, -1), (4, 1.2, 5.6), 'claw')
    if wings:
        for s, an in ((1, 'wing_l'), (-1, 'wing_r')):
            n = 'wing_' + ('l' if s > 0 else 'r')
            r.bone(n, 'torso', (s * 3, -3, 3), anim=an, amp=0.7)
            r.ccube(n, (s * 9, -3, 4), (12, 8, 0.5), wings)
    meta = dict(width=0.9 * size, height=2.0 * size, scale=size)
    if fat:
        meta['width'] = 1.3 * size
    return r, meta


def serpent(rid, skin, belly=None, segs=7, arms=0, wings=None, head_horns=None, eye='eye_red', stinger=False, legs=0, size=1.0,
            heads=1, round_body=False):
    """Snake, dragon, centipede and chimera bodies."""
    r = Rig(rid)
    if round_body:                       # round dragons (Fierce / Clay Dragons)
        r.bone('body', None, (0, 15, 0), anim='breathe', amp=0.5)
        r.ccube('body', (0, 15, 0), (12, 12, 12), skin)
        r.ccube('body', (0, 17, -6.2), (8, 6, 0.6), belly or skin)
        eyes(r, 'body', 0, 12, -6.2, 2.6, eye, 1.4)
        r.ccube('body', (0, 16.4, -6.4), (5, 1.0, 0.4), 'teeth')
        if head_horns:
            horns(r, 'body', 0, 9, 0, 3.4, head_horns, length=3)
        for s, an in ((1, 'leg_l'), (-1, 'leg_r')):
            n = 'leg_' + ('l' if s > 0 else 'r')
            r.bone(n, 'body', (s * 3.6, 20, 0), anim=an)
            r.ccube(n, (s * 3.6, 22.5, -0.5), (3, 3, 4), skin)
        if wings:
            for s, an in ((1, 'wing_l'), (-1, 'wing_r')):
                n = 'wing_' + ('l' if s > 0 else 'r')
                r.bone(n, 'body', (s * 5, 11, 2), anim=an, amp=0.8)
                r.ccube(n, (s * 10, 11, 2), (10, 0.6, 6), wings)
        return r, dict(width=0.9 * size, height=1.0 * size, scale=size)
    base_y = 17 if not legs else 13
    for h in range(heads):
        hx = (h - (heads - 1) / 2) * 5.2
        hn = 'head' if h == 0 else f'head{h}'
        r.bone(hn, None, (hx, base_y - 2, -10), anim='head')
        r.ccube(hn, (hx, base_y - 3, -14), (6, 5.4, 8), skin)
        r.ccube(hn, (hx, base_y - 0.6, -15), (5.4, 1.6, 7), belly or skin)
        r.ccube(hn, (hx, base_y + 0.4, -17.6), (4, 0.8, 0.6), 'teeth')
        eyes(r, hn, hx, base_y - 4.4, -18.1, 1.8, eye, 0.9)
        if head_horns:
            for s in (-1, 1):
                r.ccube(hn, (hx + s * 2.0, base_y - 7.0, -11), (0.9, 0.9, 5), head_horns)
    prev = None
    for i in range(segs):
        n = f'seg{i}'
        w = 7.4 - i * (4.6 / segs)
        r.bone(n, prev, (0, base_y, -8 + i * 5.6), anim='tail', amp=0.45, phase=i * 0.6)
        r.ccube(n, (0, base_y + 0.4, -5.2 + i * 5.6), (w, w, 5.8), skin)
        if belly:
            r.ccube(n, (0, base_y + w / 2 + 0.2, -5.2 + i * 5.6), (w * 0.8, 0.4, 5.6), belly)
        prev = n
        if i < arms // 2:                         # pairs of arms on the front segments (Ochre / Green Demons)
            for s, an in ((1, 'arm_l'), (-1, 'arm_r')):
                an_ = f'{n}_{an}'
                r.bone(an_, n, (s * w / 2, base_y, -5.2 + i * 5.6), rot=[0, 0, -s * 30], anim=an, amp=0.6)
                r.ccube(an_, (s * (w / 2 + 3), base_y + 1, -5.2 + i * 5.6), (6, 1.6, 1.6), skin)
                r.ccube(an_, (s * (w / 2 + 6.3), base_y + 1, -5.6 + i * 5.6), (1.2, 1.2, 2), 'claw')
    if stinger:
        r.ccube(prev, (0, base_y - 2, -2.4 + segs * 5.6), (1.2, 4, 1.2), 'claw')
    if legs:
        for i in range(legs // 2):
            seg = f'seg{min(segs - 1, 1 + i * 2)}'
            z = -5.2 + min(segs - 1, 1 + i * 2) * 5.6
            for s, an in ((1, 'leg_l'), (-1, 'leg_r')):
                n = f'leg{i}{"l" if s > 0 else "r"}'
                r.bone(n, seg, (s * 3.2, base_y + 3, z), anim=an if i % 2 == 0 else ('leg_r' if an == 'leg_l' else 'leg_l'), amp=0.8)
                r.ccube(n, (s * 3.2, base_y + 3 + (24 - base_y - 3) / 2, z), (2.4, 24 - base_y - 3, 2.4), skin)
    if wings:
        for s, an in ((1, 'wing_l'), (-1, 'wing_r')):
            n = 'wing_' + ('l' if s > 0 else 'r')
            r.bone(n, 'seg1', (s * 3, base_y - 3, 0), anim=an, amp=0.9)
            r.ccube(n, (s * 12, base_y - 3, 1), (18, 0.6, 10), wings)
            r.ccube(n, (s * 12, base_y - 3.4, -3.6), (18, 1.0, 1.0), 'bone_dark')
    meta = dict(width=1.4 * size, height=1.4 * size, scale=size)
    if wings:
        meta['flying'] = True
    return r, meta


def giant(rid, skin, marks='demon_mark', head='box', size=3.0, armor=None, eye='eye_red', arms=2, bandages=False):
    """Albion, Goliath, Empties, Trolls, Indura: towering bipeds."""
    r = Rig(rid)
    r.bone('hips', None, (0, 10, 0))
    r.ccube('hips', (0, 9.5, 0), (10, 4, 7), armor or skin)
    r.bone('torso', 'hips', (0, 8, 0), anim='breathe')
    r.ccube('torso', (0, 1.5, 0), (13, 13, 8), armor or skin)
    for k in range(3):
        r.ccube('torso', (-3 + k * 3, -1 + k * 2.5, -4.1), (1.4, 4, 0.3), marks)
    r.bone('head', 'torso', (0, -5, 0), anim='head')
    if head == 'box':
        r.ccube('head', (0, -9, -0.5), (7, 8, 7), skin)
    elif head == 'horn':
        r.ccube('head', (0, -9, -0.5), (7, 8, 7), skin)
        r.ccube('head', (0, -15, -1), (2, 5, 2), skin)
    elif head == 'snout':
        r.ccube('head', (0, -9, -0.5), (7, 7, 7), skin)
        r.ccube('head', (0, -8, -6), (5, 4, 5), skin)
    eyes(r, 'head', 0, -10, -4.1, 1.8, eye, 1.0)
    if bandages:
        for k in range(4):
            r.ccube('torso', (0, -3 + k * 3, 0), (13.4, 0.8, 8.4), 'cloth_cream')
    for i in range(arms // 2):
        for s, an in ((1, 'arm_l'), (-1, 'arm_r')):
            n = f'arm{i}{"l" if s > 0 else "r"}'
            r.bone(n, 'torso', (s * 8, -3 + i * 4, 0), anim=an, amp=0.6, phase=i * 0.8)
            r.ccube(n, (s * 9.5, 5 + i * 3, 0), (4.4, 16 - i * 3, 4.4), skin)
            r.ccube(n, (s * 9.5, 13.5 + i * 2, 0), (5, 3, 5), armor or skin)
    for s, an in ((1, 'leg_l'), (-1, 'leg_r')):
        n = 'leg_' + ('l' if s > 0 else 'r')
        r.bone(n, 'hips', (s * 3, 11, 0), anim=an)
        r.ccube(n, (s * 3, 17.5, 0), (5, 13, 5), skin)
        r.ccube(n, (s * 3, 23.3, -1), (5.6, 1.4, 7), armor or skin)
    return r, dict(width=1.2 * size / 2, height=2.4 * size / 1.0 * 0.9, scale=size)


def flier(rid, body, wing, span=14, head='bird', size=1.0, tail=None, eye='eye_yellow', beak='gold_dark', manta=False):
    r = Rig(rid)
    r.bone('body', None, (0, 12, 0), anim='bob', amp=0.6)
    if manta:
        r.ccube('body', (0, 12, 0), (10, 3, 12), body)
    else:
        r.ccube('body', (0, 12, 0), (6, 7, 9), body)
    r.bone('head', 'body', (0, 9, -4.5), anim='head')
    if manta:
        eyes(r, 'head', 0, 11, -6.2, 2.6, eye, 1.0)
        for s in (-1, 1):
            r.ccube('head', (s * 2.6, 11.6, -7.6), (1.2, 1.2, 3), body)
    else:
        r.ccube('head', (0, 7, -6.5), (5, 5, 5), body)
        r.ccube('head', (0, 7.8, -9.8), (2, 1.6, 2.6), beak)
        eyes(r, 'head', 0, 6.4, -9.05, 1.6, eye, 0.8)
    for s, an in ((1, 'wing_l'), (-1, 'wing_r')):
        n = 'wing_' + ('l' if s > 0 else 'r')
        r.bone(n, 'body', (s * 3, 10, 0), anim=an, amp=1.0)
        r.ccube(n, (s * (3 + span / 2), 10.5, 0.5), (span, 0.6, 9 if not manta else 12), wing)
    if tail:
        r.bone('tail', 'body', (0, 12, 4.5), rot=[20, 0, 0], anim='tail', amp=0.5)
        r.ccube('tail', (0, 12, 8.5), (3, 1, 8), tail)
    if not manta:
        for s in (-1, 1):
            r.ccube('body', (s * 1.6, 17, 0.5), (0.8, 3, 0.8), 'claw')
    return r, dict(width=0.9 * size, height=0.9 * size, scale=size, flying=True)


def critter(rid, skin, kind='blob', size=1.0, eye='hollow_black', top=None):
    """Small things: Earth Crawlers, Hide-and-Seeks, Chicken-Matango, Screamers, Trackens, rabbits."""
    r = Rig(rid)
    r.bone('body', None, (0, 19, 0), anim='breathe', amp=0.6)
    if kind == 'mushroom':
        r.ccube('body', (0, 20, 0), (5, 8, 5), 'paper')
        r.ccube('body', (0, 14.5, 0), (11, 4, 11), skin)
        eyes(r, 'body', 0, 19, -2.6, 1.2, 'hollow_black', 1.0)
    elif kind == 'rabbit':
        r.ccube('body', (0, 20, 1), (5, 5, 8), skin)
        r.bone('head', 'body', (0, 17, -3), anim='head')
        r.ccube('head', (0, 17, -4.5), (4, 4, 4), skin)
        for s in (-1, 1):
            r.ccube('head', (s * 1.0, 12.5, -4), (1, 5, 1), skin)
        eyes(r, 'head', 0, 16.6, -6.6, 1.2, 'eye_red', 0.6)
        for s in (-1, 1):
            r.ccube('body', (s * 1.8, 23.2, 2.5), (1.4, 1.6, 4), 'claw')
    elif kind == 'tree':
        r.ccube('body', (0, 18, 0), (6, 12, 6), skin)
        for s in (-1, 1):
            r.ccube('body', (s * 4, 13, 0), (4, 1.2, 1.2), skin)
            r.ccube('body', (s * 5.6, 11.4, 0), (1.2, 3, 1.2), top or 'moss')
        eyes(r, 'body', 0, 15, -3.1, 1.4, 'eye_yellow', 0.8)
        r.ccube('body', (0, 10.6, 0), (5, 3, 5), top or 'moss')
    elif kind == 'imp':
        r.ccube('body', (0, 19, 0), (6, 8, 5), skin)
        r.bone('head', 'body', (0, 15, 0), anim='head')
        r.ccube('head', (0, 12, 0), (7, 6, 6), skin)
        r.ccube('head', (0, 12.5, -3.6), (2, 3, 2), skin)
        eyes(r, 'head', 0, 11, -3.1, 2.8, 'eye_yellow', 1.0)
        r.ccube('head', (0, 14.2, -3.1), (4, 0.8, 0.3), 'teeth')
    else:   # blob / fish / bud
        r.ccube('body', (0, 19.5, 0), (8, 9, 9), skin)
        eyes(r, 'body', 0, 17.5, -4.6, 2.2, eye, 1.2)
        r.ccube('body', (0, 21.4, -4.6), (5, 1, 0.4), 'teeth')
        if top:
            r.ccube('body', (0, 13.6, 0), (6, 3, 1), top)
    return r, dict(width=0.6 * size, height=0.7 * size, scale=size)


def squid(rid, skin='fur_white', size=3.0):
    r = Rig(rid)
    r.bone('body', None, (0, 8, 0), anim='bob', amp=0.5)
    r.ccube('body', (0, 4, 0), (8, 14, 8), skin)
    eyes(r, 'body', 0, 9, -4.1, 2.6, 'hollow_black', 1.4)
    for i in range(8):
        a = i * math.pi / 4
        n = f'tent{i}'
        r.bone(n, 'body', (3 * math.cos(a), 11, 3 * math.sin(a)), anim='tail', amp=0.7, phase=i * 0.5)
        r.ccube(n, (3 * math.cos(a), 17.5, 3 * math.sin(a)), (1.6, 13, 1.6), skin)
    return r, dict(width=1.2 * size / 2, height=1.6 * size / 2, scale=size / 2)


def plant_golem(rid, giant_=False):
    """Gloxinia Servant / Jumanju: wooden golems of the Fairy King's Forest."""
    r, meta = giant(rid, 'sacred_wood', 'fairy_leaf', head='box', size=1.6 if not giant_ else 3.0, eye='fairy_glow')
    for k in range(5):
        r.ccube('torso', (-4 + k * 2, -6, 0), (1.4, 2.4, 1.4), 'fairy_leaf')
    if giant_:
        for i in range(4):
            n = f'tentacle{i}'
            r.bone(n, 'torso', (-6 + i * 4, -4, 3), rot=[-30, 0, 0], anim='tail', amp=0.8, phase=i * 0.7)
            r.ccube(n, (-6 + i * 4, -12, 6), (1.8, 16, 1.8), 'moss')
    return r, meta


# =========================================================================== the creatures
# (id, wiki title, builder, (min stats: health, attack, armor, speed), grade, spawn, faction, abilities, palette)
def A(id, name, beh, dmg=None, ult=False, **params):
    return dict(id=id, name=name, behavior=beh, stage=1 if ult else 0, damage=dmg, ultimate=ult, resource=None, cooldown=None, params=params)


BITE = A('bite', 'Bite', 'strike', 12)
CLAW = A('claw', 'Claw Rend', 'slash', 14)
POUNCE = A('pounce', 'Pounce', 'dash', 12)
DARK = A('darkness', 'Darkness', 'projectile', 16)
HELL = A('hellblaze', 'Hellblaze', 'eruption', 30, True, fire_seconds=5)
SLAM = A('slam', 'Ground Slam', 'slam', 24, True)
BREATH = A('breath', 'Dragon Breath', 'beam', 40, True, fire_seconds=5)
STING = A('sting', 'Venom Sting', 'strike', 12, effects='poison:5:1')
HOWL = A('howl', 'Howl', 'area_burst', 10, True, effects='weakness:5:1')


def CR(id, wiki, build, hp, atk, arm, spd, grade, spawn, abilities, palette, faction='hostile', boss=False, name=None, ally=False, summon=False):
    return dict(id=id, wiki=wiki, build=build, health=hp, attack=atk, armor=arm, speed=spd, grade=grade, spawn=spawn,
                abilities=abilities, palette=palette, faction='summon' if summon else ('ally' if ally else faction), boss=boss, name=name or wiki)


def SP(where, w=3, mn=1, mx=1):
    return dict(where=where, weight=w, min=mn, max=mx)


CREATURES = [
    # ---- pigs and pets
    CR('hawk', 'Hawk', lambda: pig('hawk'), 80, 4, 6, 0.3, 3, None, [], ('#F2B4B4', '#1C1C22'), ally=True),
    CR('hawk_mama', 'Hawk Mama', lambda: pig('hawk_mama', size=6.0, hat=True), 900, 12, 16, 0.25, 7, None,
       [A('stomp', 'Mama Stomp', 'slam', 40), A('burrow', 'Burrow', 'blink', 0, distance=20),
        A('mama_charge', 'Mama Charge', 'dash', 60, True, distance=16)], ('#F2B4B4', '#2E6A3A'), ally=True),
    CR('wild', 'Wild', lambda: pig('wild', 'fur_brown', 'leather_brown', size=2.0, tusks=True, fur='fur_brown'), 200, 9, 8, 0.32, 4,
       SP('forest', 1), [A('tusk_charge', 'Tusk Charge', 'dash', 20), A('wild_rush', 'Wild Rush', 'slam', 30, True)], ('#5A3E2A', '#E8E4D8'), ally=True),
    CR('oslo', 'Oslo', lambda: hound('oslo', 'demon_green', 'fur_white', size=1.3, fangs=True), 160, 8, 6, 0.36, 4, None,
       [BITE, A('shadow_warp', 'Shadow Warp', 'blink', 0, distance=24), A('giant_form', 'Giant Form', 'self', None, True, self_effects='strength:20:2')],
       ('#4C7A3A', '#F0EEE8'), ally=True),
    CR('black_hound', 'Black Hounds', lambda: hound('black_hound', 'demon_green', 'fur_white', fangs=True), 60, 6, 3, 0.38, 3, SP('dark', 4, 2, 3),
       [BITE, POUNCE, A('shadow_warp', 'Shadow Warp', 'blink', 0, True, distance=16)], ('#4C7A3A', '#F0EEE8'), name='Black Hound'),
    CR('escanor_horse', 'Escanor (Horse)', lambda: horse('escanor_horse', 'fur_white', 'cloth_yellow'), 60, 4, 4, 0.34, 2, None,
       [A('kick', 'Hind Kick', 'strike', 8)], ('#F0EEE8', '#E8C040'), ally=True, name='Escanor the Horse'),
    CR('estarossa_dog', 'Estarossa (Dog)', lambda: hound('estarossa_dog', 'fur_white', 'fur_white', size=0.6), 30, 2, 2, 0.36, 1, None,
       [BITE], ('#F0EEE8', '#5A3E2A'), ally=True, name='Estarossa the Dog'),
    CR('sylvan', 'Sylvan', lambda: horse('sylvan', 'fur_white', 'cloth_yellow', wings=True), 90, 5, 4, 0.38, 3, None,
       [A('pegasus_dive', 'Pegasus Dive', 'dash', 14, True)], ('#F0EEE8', '#E8C040'), ally=True),
    CR('sleipnir', 'Sleipnir', lambda: horse('sleipnir', 'ice_deep', 'cloth_purple', legs=8, size=1.4), 260, 10, 8, 0.42, 6, None,
       [A('gallop', 'Eight-Legged Gallop', 'dash', 30), A('trample', 'Trample', 'slam', 40, True)], ('#8FD0EE', '#6A3A9A')),
    CR('wandle', 'Wandle', lambda: flier('wandle', 'cloth_red', 'cloth_green', span=8, size=0.6, tail='cloth_white', beak='gold'), 20, 1, 1, 0.3, 1, None,
       [A('peck', 'Peck', 'strike', 3)], ('#B42430', '#2E6A3A'), ally=True),
    CR('dubs_bird', "Dubs' Bird", lambda: flier('dubs_bird', 'cloth_teal', 'cloth_teal', span=16, size=2.0, tail='cloth_teal', beak='gold'), 120, 6, 4, 0.4, 3,
       None, [A('dive', 'Dive', 'dash', 14), A('gust', 'Wing Gust', 'repulse', 14, True)], ('#2E8A8E', '#E8C040'), ally=True, name="Dubs' Bird"),
    CR('cath', 'Cath', lambda: critter('cath', 'fur_white', 'blob', 1.0, 'hollow_black', 'demon_red'), 300, 12, 8, 0.36, 7, None,
       [A('devour', 'Devour', 'pull', 30, lifesteal=1.0), A('chaos_bite', 'Chaos Bite', 'beam', 70, True)], ('#F0EEE8', '#C02030'), boss=True),
    CR('cernunnos', 'Cernunnos', lambda: hound('cernunnos', 'fur_white', 'fur_white', size=2.2, antlers='bone'), 500, 14, 10, 0.34, 7, None,
       [BITE, A('purgatory_howl', 'Purgatory Howl', 'area_burst', 40, effects='weakness:6:2'), A('horn_of_cernunnos', 'Horn of Cernunnos', 'beam', 80, True)],
       ('#F0EEE8', '#3A2A1A'), boss=True),
    # ---- demons of the Demon Clan
    CR('red_demon', 'Red Demons', lambda: demon('red_demon', 'demon_red', horn='bone', fat=True, face='demon_white', size=2.2), 220, 12, 10, 0.26, 5,
       SP('nether', 3, 1, 2), [CLAW, DARK, A('belly_crush', 'Belly Crush', 'slam', 40, True)], ('#8E1A1A', '#E6E2E4'), name='Red Demon'),
    CR('gray_demon', 'Gray Demons', lambda: demon('gray_demon', 'demon_gray', wings='wing', size=2.4, horn='bone_dark'), 320, 14, 12, 0.3, 6,
       SP('dark', 1), [CLAW, A('kill_light', 'Dark Ray', 'beam', 40), A('gray_curse', 'Soul Grip', 'pull', 50, True, lifesteal=0.6)],
       ('#6E6A70', '#140A12'), name='Gray Demon'),
    CR('copper_demon', 'Copper Demons', lambda: demon('copper_demon', 'bronze', horn='amethyst', size=1.8), 180, 10, 10, 0.3, 4, SP('badlands', 2),
       [CLAW, DARK, SLAM], ('#A86A32', '#6A3A9A'), name='Copper Demon'),
    CR('silver_demon', 'Silver Demons', lambda: demon('silver_demon', 'silver', face='silver', eye='eye_red', size=1.6), 220, 12, 14, 0.34, 5,
       SP('dark', 1), [CLAW, A('iron_body', 'Iron Body', 'self', None, self_effects='resistance:10:2'), HELL], ('#DDE3EA', '#E01020'), name='Silver Demon'),
    CR('white_demon', 'White Demons', lambda: demon('white_demon', 'demon_white', eye='eye_red', size=0.9), 60, 5, 3, 0.36, 2, SP('plains', 2, 1, 3),
       [CLAW, DARK], ('#E6E2E4', '#E01020'), name='White Demon'),
    CR('crimson_demon', 'Crimson Demon', lambda: demon('crimson_demon', 'blood', arms=4, ears=True, size=1.8), 240, 12, 10, 0.32, 5, SP('nether', 2),
       [CLAW, A('four_arm_flurry', 'Four-Arm Flurry', 'barrage', 14, count=8, spread=20, range=8), HELL], ('#8E0A14', '#140A12')),
    CR('goat_demon', 'Goat Demons', lambda: demon('goat_demon', 'fur_brown', horn='bone_dark', size=1.4), 120, 8, 6, 0.32, 3, SP('mountain', 3, 1, 2),
       [CLAW, A('horn_charge', 'Horn Charge', 'dash', 16), DARK], ('#5A3E2A', '#BFB49A'), name='Goat Demon'),
    CR('orange_demon', 'Orange Demons', lambda: demon('orange_demon', 'fur_orange', fat=True, ears=True, size=2.6), 300, 12, 12, 0.24, 5, SP('jungle', 2),
       [A('bear_hug', 'Crushing Hug', 'strike', 30), SLAM], ('#E07A22', '#1C1C22'), name='Orange Demon'),
    CR('blue_demon', 'Blue Demons', lambda: demon('blue_demon', 'demon_blue', wings='demon_blue', beak=True, size=2.2), 220, 11, 8, 0.34, 5,
       SP('mountain', 2), [CLAW, A('wing_gust', 'Wing Gust', 'repulse', 20), A('dive_bomb', 'Dive Bomb', 'dash', 40, True)], ('#3A5AA0', '#E8C040'),
       name='Blue Demon'),
    CR('green_demon', 'Green Demons', lambda: serpent('green_demon', 'demon_green', 'fur_white', segs=6, arms=4, eye='eye_yellow', legs=6, size=1.6),
       220, 11, 9, 0.3, 5, SP('swamp', 2), [CLAW, STING, A('acid_spit', 'Acid Spit', 'projectile', 24, True, effects='poison:5:1')],
       ('#4C7A3A', '#E8D040'), name='Green Demon'),
    CR('ochre_demon', 'Ochre Demons', lambda: serpent('ochre_demon', 'gold_dark', 'bone', segs=7, arms=6, eye='eye_red', stinger=True, size=1.8),
       260, 12, 10, 0.3, 5, SP('badlands', 2), [CLAW, STING, A('six_arm_rend', 'Six-Arm Rend', 'barrage', 14, True, count=10, spread=30, range=8)],
       ('#A87A1C', '#C02030'), name='Ochre Demon'),
    CR('indura', 'Indura', lambda: giant('indura', 'indura_black', 'demon_red', head='horn', size=4.0, arms=4), 1200, 22, 18, 0.3, 9, None,
       [A('indura_ray', 'Annihilation Ray', 'beam', 90), A('indura_crush', 'Crush', 'slam', 70), HELL,
        A('indura_rampage', 'Rampage', 'area_burst', 140, True, radius=10, explode=4)], ('#140A12', '#E01020'), boss=True),
    CR('chimera_indura', 'Chimera Indura', lambda: serpent('chimera_indura', 'indura_black', 'demon_red', segs=6, heads=5, legs=10,
                                                           head_horns='bone_dark', size=4.0), 1400, 22, 18, 0.28, 9, None,
       [A('five_heads', 'Five-Headed Bite', 'barrage', 40, count=5, spread=30, range=12), BREATH,
        A('chimera_rampage', 'Rampage', 'area_burst', 150, True, radius=10, explode=4)], ('#140A12', '#E01020'), boss=True),
    CR('testament_beast', 'Testament Beast', lambda: giant('testament_beast', 'demon_black', 'demon_red', head='horn', size=5.0), 1600, 24, 20, 0.26, 9,
       None, [A('testament_crush', 'Testament Crush', 'slam', 80), HELL, A('testament_ray', 'Testament Ray', 'beam', 160, True, width=3)],
       ('#17121C', '#8E1A1A'), boss=True),
    # ---- golems, giants and Chaos creatures
    CR('albion', 'Albion', lambda: giant('albion', 'albion_stone', 'demon_mark', head='box', size=5.0, armor='albion_dark'), 900, 20, 20, 0.22, 8,
       SP('mountain', 1), [A('albion_beam', 'Albion Beam', 'beam', 80, range=50, width=1.6), A('albion_stomp', 'Stomp', 'slam', 60),
                           A('albion_volley', 'Annihilation Volley', 'barrage', 40, True, count=8, spread=30, range=40)], ('#8A8C7A', '#E01020'), boss=True),
    CR('goliath', 'Goliath', lambda: giant('goliath', 'armor_steel', 'armor_black', head='box', size=5.5, armor='armor_black', eye='eye_red'),
       1000, 22, 24, 0.22, 8, None, [A('goliath_smash', 'Goliath Smash', 'slam', 70), A('goliath_charge', 'Charge', 'dash', 60, True)],
       ('#7E848C', '#2A2A30'), boss=True),
    CR('empties', 'Empties', lambda: giant('empties', 'chaos', 'void', head='box', size=2.2, armor='armor_black', eye='eye_purple'), 260, 12, 14, 0.3, 5,
       SP('dark', 2), [CLAW, A('empty_slash', 'Void Slash', 'slash', 30, True)], ('#401A6A', '#2A2A30'), name='Empty'),
    CR('troll', 'Trolls', lambda: giant('troll', 'moss', 'earth', head='snout', size=2.4), 300, 12, 10, 0.26, 5, SP('forest', 2),
       [A('club', 'Club Smash', 'strike', 26), SLAM], ('#3E6A2E', '#6A4E32'), name='Troll'),
    CR('dead_men', 'Dead Men', lambda: giant('dead_men', 'demon_green', 'cloth_cream', head='box', size=1.0, bandages=True, eye='eye_yellow'), 70, 6, 4, 0.26,
       2, SP('dark', 4, 2, 4), [CLAW, A('grasp', 'Grasp', 'pull', 10, True)], ('#4C7A3A', '#E8DCC0'), name='Dead Man'),
    CR('anaon', 'Anaon', lambda: giant('anaon', 'bone', 'cloth_cream', head='box', size=1.0, bandages=True, eye='eye_purple'), 90, 7, 4, 0.3, 3,
       SP('dark', 3, 1, 3), [CLAW, A('soul_wail', 'Soul Wail', 'area_burst', 18, True, effects='weakness:5:1')], ('#EEE8D8', '#9A30E0')),
    CR('gloxinia_servant', 'Gloxinia Servant', lambda: plant_golem('gloxinia_servant'), 180, 10, 10, 0.3, 5, None,
       [A('vine_lash', 'Vine Lash', 'slash', 20), A('root_bind', 'Root Bind', 'freeze_frame', 10, True)], ('#5AB04A', '#9A7A4A'), summon=True),
    CR('jumanju', 'Jumanju', lambda: plant_golem('jumanju', True), 400, 14, 12, 0.24, 6, None,
       [A('tentacle_sweep', 'Tentacle Sweep', 'cone', 34, angle=140), A('cursed_vines', 'Cursed Vines', 'field', 14, True, effects='poison:5:1')],
       ('#3E6A2E', '#9A7A4A'), summon=True),
    # ---- dragons, serpents and chimeras
    CR('ancient_dragon', 'Ancient Dragons', lambda: serpent('ancient_dragon', 'dragon_green', 'bone', segs=7, wings='wing', legs=4, head_horns='bone_dark',
                                                            size=3.0), 700, 18, 14, 0.3, 8, SP('mountain', 1), [BITE, BREATH,
       A('tail_crush', 'Tail Crush', 'cone', 50, angle=160)], ('#3E7A3A', '#FF4A10'), boss=True, name='Ancient Dragon'),
    CR('tyrant_dragon', 'Tyrant Dragon', lambda: serpent('tyrant_dragon', 'demon_red', 'bone', segs=7, wings='wing', legs=4, head_horns='bone', size=2.6),
       600, 17, 14, 0.32, 8, SP('nether', 1), [BITE, BREATH, A('tyrant_roar', 'Tyrant Roar', 'area_burst', 30, effects='weakness:6:2')],
       ('#8E1A1A', '#FFD040'), boss=True),
    CR('nidhoggr', 'Nidhoggr', lambda: serpent('nidhoggr', 'demon_black', 'demon_red', segs=9, head_horns='bone', eye='eye_red', size=3.4), 900, 20, 16, 0.3,
       9, None, [BITE, A('third_eye', 'Third Eye Ray', 'beam', 90), A('world_root', 'World Root Coil', 'pull', 120, True, radius=12)],
       ('#17121C', '#E01020'), boss=True),
    CR('gerulla', 'Gerulla', lambda: serpent('gerulla', 'fur_brown', 'fur_white', segs=6, wings='wing', legs=4, head_horns='bone_dark', size=3.0),
       800, 19, 16, 0.3, 8, None, [BITE, BREATH, A('shoulder_maw', 'Shoulder Maw', 'pull', 60, True, lifesteal=0.6)], ('#5A3E2A', '#F0EEE8'), boss=True),
    CR('salvahn', 'Salvahn', lambda: serpent('salvahn', 'scale_teal', 'bone', segs=6, wings='wing', legs=2, stinger=True, size=2.0), 400, 15, 10, 0.34, 7,
       None, [BITE, A('spike_tail', 'Spiked Tail', 'cone', 40), BREATH], ('#3E9AA0', '#E8E4D8'), boss=True),
    CR('arakdo', 'Arakdo', lambda: serpent('arakdo', 'fur_orange', 'snake_purple', segs=7, legs=4, size=1.8), 260, 12, 8, 0.32, 5, SP('jungle', 2),
       [BITE, A('coil', 'Coil', 'pull', 24, True)], ('#E07A22', '#6A3A8A')),
    CR('chimera', 'Chimera', lambda: serpent('chimera', 'scale_green', 'bone', segs=5, wings='wing', legs=4, size=1.6), 220, 11, 8, 0.34, 5,
       SP('swamp', 2), [BITE, A('hammer_head', 'Hammerhead Ram', 'dash', 26, True)], ('#4E8A3A', '#E8E4D8')),
    CR('aggressive_chimera', 'Aggressive Chimeras', lambda: hound('aggressive_chimera', 'fur_brown', 'fur_grey', heads=3, size=1.6, fangs=True),
       240, 12, 8, 0.36, 5, SP('dark', 2), [BITE, A('triple_bite', 'Triple Bite', 'barrage', 14, count=3, spread=20, range=6), HOWL],
       ('#5A3E2A', '#E01020'), name='Aggressive Chimera'),
    CR('fierce_dragon', 'Fierce Dragons', lambda: serpent('fierce_dragon', 'fur_orange', 'fur_white', round_body=True, eye='eye_yellow', wings='fur_orange'),
       50, 5, 3, 0.32, 2, SP('badlands', 4, 1, 3), [BITE, A('flame_puff', 'Flame Puff', 'projectile', 10, True, fire_seconds=3)], ('#E07A22', '#FFD040'),
       name='Fierce Dragon'),
    CR('clay_dragon', 'Clay Dragons', lambda: serpent('clay_dragon', 'earth', 'giant_stone', round_body=True, eye='eye_yellow', head_horns='bone_dark',
                                                      size=1.4), 90, 7, 8, 0.26, 3, SP('mountain', 3, 1, 2), [BITE, SLAM], ('#6A4E32', '#7A6E62'),
       name='Clay Dragon'),
    CR('moss_dragon', 'Moss Dragons', lambda: serpent('moss_dragon', 'moss', 'fairy_leaf', segs=6, legs=4, size=1.4), 140, 8, 8, 0.3, 4, SP('forest', 2),
       [BITE, A('spore_breath', 'Spore Breath', 'cone', 18, True, effects='poison:4:1')], ('#3E6A2E', '#5AB04A'), name='Moss Dragon'),
    CR('behemoth', 'Behemoth', lambda: hound('behemoth', 'giant_stone', 'earth', size=4.0, horns_='bone'), 1100, 22, 20, 0.24, 9, None,
       [A('horn_gore', 'Horn Gore', 'dash', 70), A('mountain_quake', 'Mountain Quake', 'slam', 90), BREATH], ('#7A6E62', '#E8E4D8'), boss=True),
    # ---- hounds of Purgatory and the wild
    CR('bellmoth', 'Bellmoth', lambda: hound('bellmoth', 'moss', 'fur_grey', size=1.8, vines=True, fangs=True), 300, 13, 8, 0.38, 6, SP('forest', 1),
       [BITE, POUNCE, A('fire_maw', 'Fire Maw', 'beam', 40, True, fire_seconds=5)], ('#3E6A2E', '#FFD040')),
    CR('hati', 'Hati', lambda: hound('hati', 'fur_black', 'fur_black', size=1.8, fangs=True), 320, 13, 8, 0.4, 6, SP('dark', 1),
       [BITE, POUNCE, A('night_howl', 'Night Howl', 'area_burst', 40, True, effects='blindness:4:0')], ('#1A1A1E', '#E8B000')),
    CR('skoll', 'Skoll', lambda: hound('skoll', 'fur_white', 'fur_white', size=1.8, fangs=True), 320, 13, 8, 0.4, 6, SP('plains', 1),
       [BITE, POUNCE, A('day_howl', 'Day Howl', 'area_burst', 40, True, fire_seconds=4)], ('#F0EEE8', '#E8B000')),
    CR('sword_wolf', 'Sword Wolves', lambda: hound('sword_wolf', 'fur_orange', 'fur_white', size=1.3, fangs=True), 110, 8, 5, 0.4, 3, SP('forest', 3, 2, 3),
       [BITE, POUNCE, HOWL], ('#E07A22', '#F0EEE8'), name='Sword Wolf'),
    CR('dusk_bison', 'Dusk Bisons', lambda: hound('dusk_bison', 'fur_brown', 'fur_brown', size=2.0, horns_='bone', mane='fur_black'), 200, 10, 10, 0.3, 4,
       SP('plains', 3, 1, 3), [A('stampede', 'Stampede', 'dash', 24), A('horn_toss', 'Horn Toss', 'repulse', 20, True)], ('#5A3E2A', '#E8E4D8'),
       name='Dusk Bison'),
    CR('eikthyrnir', 'Eikthyrnir', lambda: hound('eikthyrnir', 'demon_green', 'fur_white', size=2.0, antlers='sapphire'), 300, 11, 8, 0.36, 6, None,
       [A('antler_charge', 'Antler Charge', 'dash', 30), A('frost_bloom', 'Frost Bloom', 'construct', 40, True, shape='spikes', block='minecraft:packed_ice')],
       ('#4C7A3A', '#2A4AC0')),
    CR('cliff_howler', 'Cliff Howlers', lambda: hound('cliff_howler', 'fur_brown', 'fur_white', size=1.6, mane='fur_white'), 180, 10, 6, 0.38, 4,
       SP('mountain', 2), [BITE, CLAW, A('cliff_dive', 'Cliff Dive', 'dash', 24, True)], ('#5A3E2A', '#F0EEE8'), name='Cliff Howler'),
    CR('mutilator_rabbit', 'Mutilator Rabbits', lambda: critter('mutilator_rabbit', 'fur_white', 'rabbit', 1.0), 30, 5, 1, 0.4, 2, SP('plains', 5, 1, 3),
       [A('mutilate', 'Mutilating Kick', 'strike', 10)], ('#F0EEE8', '#4A80C8'), name='Mutilator Rabbit'),
    # ---- fliers and sea
    CR('hraesvelgr', 'Hraesvelgr', lambda: flier('hraesvelgr', 'fur_white', 'feather', span=22, size=2.6, tail='feather'), 500, 15, 10, 0.42, 7, None,
       [A('gale', 'Gale', 'repulse', 40), A('dive', 'Dive', 'dash', 50), A('corpse_wind', 'Corpse-Swallower Wind', 'vortex', 90, True)],
       ('#F0EEE8', '#2E6A3A'), boss=True),
    CR('sky_manta', 'Sky Manta', lambda: flier('sky_manta', 'cloth_navy', 'cloth_navy', span=12, size=2.2, manta=True, eye='eye_yellow'), 160, 8, 6, 0.36, 4,
       SP('ocean', 2), [A('glide', 'Glide Ram', 'dash', 18), A('sky_ray', 'Sky Ray', 'beam', 26, True)], ('#1E2A4A', '#E8B000')),
    CR('kraken', 'Kraken', lambda: squid('kraken', 'fur_white', 6.0), 800, 18, 12, 0.2, 8, SP('ocean', 1),
       [A('tentacle_grab', 'Tentacle Grab', 'pull', 40), A('ink', 'Ink Cloud', 'field', 10, effects='blindness:4:0'),
        A('maelstrom', 'Maelstrom', 'vortex', 90, True)], ('#F0EEE8', '#1C1C22'), boss=True),
    # ---- small things
    CR('earth_crawler', 'Earth Crawlers', lambda: critter('earth_crawler', 'earth', 'blob'), 40, 5, 3, 0.3, 2, SP('badlands', 5, 2, 4),
       [BITE, A('burrow', 'Burrow', 'blink', 0, distance=10)], ('#6A4E32', '#F8F4E8'), name='Earth Crawler'),
    CR('hide_and_seek', 'Hide-and-Seek', lambda: critter('hide_and_seek', 'demon_gray', 'imp'), 40, 4, 2, 0.36, 2, SP('dark', 4, 2, 4),
       [CLAW, A('vanish', 'Vanish', 'blink', 0, distance=12)], ('#6E6A70', '#E8B000')),
    CR('chicken_matango', 'Chicken-Matango', lambda: critter('chicken_matango', 'demon_red', 'mushroom', 1.6), 60, 4, 3, 0.24, 2, SP('forest', 4, 1, 3),
       [A('spores', 'Spores', 'area_burst', 8, effects='nausea:4:0')], ('#8E1A1A', '#F2EAD2')),
    CR('screamer', 'Screamers', lambda: critter('screamer', 'snake_purple', 'blob', 0.8, 'hollow_black', 'fairy_leaf'), 30, 3, 1, 0.24, 1,
       SP('forest', 5, 1, 3), [A('scream', 'Scream', 'area_burst', 6, effects='nausea:5:0')], ('#6A3A8A', '#5AB04A'), name='Screamer'),
    CR('tracken', 'Trackens', lambda: critter('tracken', 'wood_dark', 'tree', 1.6), 70, 6, 6, 0.24, 2, SP('forest', 4, 1, 3),
       [A('vine_whip', 'Vine Whip', 'slash', 10)], ('#4A2E1A', '#3E6A2E'), name='Tracken'),
    CR('sabunak', 'Sabunak', lambda: demon('sabunak', 'chaos', wings='void', horn='bone_dark', size=1.6, eye='eye_purple'), 300, 14, 10, 0.34, 7, None,
       [A('nightmare_creation', 'Nightmare Creation', 'summon', None, entity='sds:hide_and_seek', count=3, duration=300),
        A('beast_creation', 'Beast Creation', 'summon', None, entity='sds:sword_wolf', count=2, duration=300), DARK,
        A('nightmare_ray', 'Nightmare Ray', 'beam', 60, True)], ('#401A6A', '#E8D0FF'), boss=True),
]
