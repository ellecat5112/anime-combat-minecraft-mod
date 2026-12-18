"""Rig builder for hand-modelled entities (vanilla ModelPart semantics, y down, ground at y=24).

Bones and cubes are written in absolute model coordinates; export() converts them to the
framework's rig format (pivot relative to the parent, cubes relative to their bone) and packs a
box-UV texture painted from the material library.
"""
import math
import random
from PIL import Image
from materials import MATERIALS, CELL


class Rig:
    def __init__(self, rid):
        self.id = rid
        self.bones = []          # dicts
        self.abs = {}            # name -> absolute pivot
        self.cubes = {}          # name -> list of (from_abs, size, mat, inflate, mirror)

    def bone(self, name, parent, pivot, rot=None, anim=None, amp=None, phase=None):
        assert parent is None or parent in self.abs, (name, parent)
        self.abs[name] = tuple(pivot)
        b = {'name': name, 'parent': parent, 'pivot': pivot, 'rot': rot, 'anim': anim, 'amp': amp, 'phase': phase}
        self.bones.append(b)
        self.cubes[name] = []
        return self

    def cube(self, bone, frm, size, mat, inflate=0.0):
        self.cubes[bone].append((tuple(frm), tuple(size), mat, inflate))
        return self

    def ccube(self, bone, center, size, mat, inflate=0.0):
        """Cube by centre."""
        frm = tuple(center[i] - size[i] / 2 for i in range(3))
        return self.cube(bone, frm, size, mat, inflate)

    def sym(self, bone, center, size, mat, inflate=0.0):
        """A cube and its mirror across x=0."""
        self.ccube(bone, center, size, mat, inflate)
        self.ccube(bone, (-center[0], center[1], center[2]), size, mat, inflate)
        return self

    # ------------------------------------------------------------------------------------
    def export(self, tex_w=256):
        # pack every cube's box-UV region (shelf packer)
        regions = []
        for b in self.bones:
            for i, (frm, size, mat, inf) in enumerate(self.cubes[b['name']]):
                w, h, d = (max(1, math.ceil(s)) for s in size)
                regions.append((b['name'], i, 2 * (w + d), d + h, (w, h, d), mat))
        order = sorted(range(len(regions)), key=lambda k: -regions[k][3])
        x = y = shelf = 0
        uv = {}
        for k in order:
            bn, i, rw, rh, dims, mat = regions[k]
            assert rw <= tex_w, (self.id, bn, rw)
            if x + rw > tex_w:
                x, y, shelf = 0, y + shelf, 0
            uv[(bn, i)] = (x, y)
            x += rw
            shelf = max(shelf, rh)
        tex_h = 16
        while tex_h < y + shelf:
            tex_h *= 2
        img = Image.new('RGBA', (tex_w, tex_h), (0, 0, 0, 0))
        tiles = {}
        for k in order:
            bn, i, rw, rh, (w, h, d), mat = regions[k]
            if mat not in tiles:
                t = Image.new('RGBA', (CELL, CELL))
                MATERIALS[mat](t, random.Random(hash(mat) & 0xffff))
                tiles[mat] = t
            u0, v0 = uv[(bn, i)]
            region = Image.new('RGBA', (rw, rh))
            for ty in range(0, rh, CELL):
                for tx in range(0, rw, CELL):
                    region.paste(tiles[mat], (tx, ty))
            # darken the underside, lighten the top a touch
            px = region.load()
            for yy in range(d):
                for xx in range(d, d + w):
                    r, g, b_, a = px[xx, yy]
                    px[xx, yy] = (int(r * 1.08) if r < 236 else r, int(g * 1.08) if g < 236 else g, int(b_ * 1.08) if b_ < 236 else b_, a)
                for xx in range(d + w, d + 2 * w):
                    r, g, b_, a = px[xx, yy]
                    px[xx, yy] = (int(r * 0.7), int(g * 0.7), int(b_ * 0.7), a)
            img.paste(region, (u0, v0))
        bones = []
        for b in self.bones:
            ap = self.abs[b['name']]
            pp = self.abs[b['parent']] if b['parent'] else (0, 0, 0)
            out = {'name': b['name']}
            if b['parent']:
                out['parent'] = b['parent']
            out['pivot'] = [round(ap[i] - pp[i], 3) for i in range(3)]
            if b['rot']:
                out['rot'] = b['rot']
            if b['anim']:
                out['anim'] = b['anim']
            if b['amp'] is not None:
                out['amp'] = b['amp']
            if b['phase'] is not None:
                out['phase'] = b['phase']
            cubes = []
            for i, (frm, size, mat, inf) in enumerate(self.cubes[b['name']]):
                c = {'from': [round(frm[j] - ap[j], 3) for j in range(3)], 'size': [round(s, 3) for s in size],
                     'uv': list(uv[(b['name'], i)])}
                if inf:
                    c['inflate'] = inf
                cubes.append(c)
            out['cubes'] = cubes
            bones.append(out)
        return {'texture': [tex_w, tex_h], 'bones': bones}, img


# ======================================================================================
# Hollows. Front of the model is -z. Ground is y = 24.
# ======================================================================================
def mask_face(r, bone, cx, cy, cz, w, h, d, eye='hollow_black', snout=0, teeth=True, stripe=True, horns=0):
    """A bone-white Hollow mask with eye holes, optional snout, fangs and red markings."""
    r.ccube(bone, (cx, cy, cz), (w, h, d), 'bone')
    r.sym(bone, (cx + w * 0.22, cy - h * 0.12, cz - d / 2 - 0.05), (w * 0.2, h * 0.18, 0.2), eye)
    if stripe:
        r.sym(bone, (cx + w * 0.22, cy + h * 0.12, cz - d / 2 - 0.05), (w * 0.08, h * 0.32, 0.15), 'mask_stripe')
    if snout:
        r.ccube(bone, (cx, cy + h * 0.2, cz - d / 2 - snout / 2), (w * 0.6, h * 0.45, snout), 'bone')
        if teeth:
            for k in range(4):
                r.ccube(bone, (cx - w * 0.22 + k * w * 0.15, cy + h * 0.45, cz - d / 2 - snout + 0.6 + 0.1),
                        (0.6, 1.2, 0.6), 'teeth')
    elif teeth:
        for k in range(5):
            r.ccube(bone, (cx - w * 0.3 + k * w * 0.15, cy + h * 0.38, cz - d / 2 - 0.1), (0.7, 1.3, 0.3), 'teeth')
    for k in range(horns):
        side = 1 if k % 2 == 0 else -1
        r.ccube(bone, (cx + side * w * 0.42, cy - h * 0.55 - k // 2 * 1.5, cz), (1.2, 3.0, 1.2), 'bone_dark')


def hollow_hole(r, bone, cx, cy, cz, size):
    """The hole where a heart should be: a dark ring on the chest."""
    r.ccube(bone, (cx, cy, cz), (size, size, 0.4), 'hollow_black')
    r.ccube(bone, (cx, cy - size / 2, cz), (size + 0.6, 0.5, 0.5), 'bone_dark')
    r.ccube(bone, (cx, cy + size / 2, cz), (size + 0.6, 0.5, 0.5), 'bone_dark')


def crawler():
    r = Rig('crawler_hollow')
    r.bone('hips', None, (0, 15, 0))
    r.ccube('hips', (0, 13.5, 0), (10, 7, 7), 'hollow_black')
    r.ccube('hips', (0, 10, 0), (2, 2, 6), 'bone')                        # dorsal plate
    r.bone('head', 'hips', (0, 13, -4), anim='head')
    mask_face(r, 'head', 0, 12.5, -8.5, 10, 8, 8, eye='eye_yellow', snout=3)
    r.ccube('head', (0, 17.6, -7), (8, 2, 6), 'teeth')                    # lower jaw
    r.sym('head', (4.5, 15, -12), (1, 4, 1), 'claw')                     # mandibles
    prev = 'hips'
    for i in range(5):
        z = 3.5 + i * 6.5
        name = f'seg{i}'
        r.bone(name, prev, (0, 14 + i * 0.2, z), anim='tail', amp=0.35, phase=i * 0.6)
        s = 1 - i * 0.08
        r.ccube(name, (0, 13.6 + i * 0.3, z + 3.2), (9.5 * s, 6.5 * s, 6), 'hollow_black')
        r.ccube(name, (0, 10.6 + i * 0.6, z + 3.2), (2, 1.6, 4.5), 'bone')
        prev = name
    # legs: six pairs, alternate phase
    for i in range(6):
        z = -2 + i * 5.8
        for side, an in ((1, 'leg_l'), (-1, 'leg_r')):
            n = f'leg{i}{"l" if side > 0 else "r"}'
            r.bone(n, 'hips', (side * 4.5, 15, z), rot=[0, 0, -side * 35], anim=an if i % 2 == 0 else ('leg_r' if an == 'leg_l' else 'leg_l'), amp=0.7)
            r.ccube(n, (side * 4.5, 19, z), (1.6, 8, 1.6), 'hollow_grey')
            r.ccube(n, (side * 4.5, 23.2, z), (1.2, 1.6, 1.2), 'claw')
    return r, dict(name='Crawler Hollow', width=1.2, height=1.1, scale=1.0, health=40, attack=6, armor=3, speed=0.32,
                   grade=1, spawn={'where': 'plains', 'weight': 10}, primary='#18161C', secondary='#EEE8D8')


def adjuchas_wolf():
    r = Rig('adjuchas_wolf')
    r.bone('body', None, (0, 9, 0), anim='breathe', amp=0.4)
    r.ccube('body', (0, 9, 0), (10, 9, 22), 'fur_black')
    r.ccube('body', (0, 4.2, -6), (11, 2, 9), 'bone')                    # shoulder plates
    for i in range(5):                                                  # spine spikes
        r.ccube('body', (0, 3.2 - i * 0.2, -4 + i * 4), (1.2, 3 + (i % 2), 1.2), 'bone_dark')
    hollow_hole(r, 'body', 0, 10, -11.2, 3)
    r.bone('head', 'body', (0, 6, -11), anim='head')
    mask_face(r, 'head', 0, 5, -15, 8, 7, 7, eye='eye_red', snout=6)
    r.sym('head', (3.2, 0.6, -14), (1.4, 4, 1.4), 'bone_dark')         # ears / horns
    r.ccube('head', (0, 9.8, -18), (4.5, 1.6, 5), 'teeth')              # lower jaw
    for (x, z, an) in ((3.6, -8, 'leg_l'), (-3.6, -8, 'leg_r'), (3.6, 8, 'leg_r'), (-3.6, 8, 'leg_l')):
        n = f'leg_{"f" if z < 0 else "b"}{"l" if x > 0 else "r"}'
        r.bone(n, 'body', (x, 12, z), anim=an, amp=0.9)
        r.ccube(n, (x, 17, z), (3.2, 10, 3.2), 'fur_black')
        r.ccube(n, (x, 23, z - 0.6), (3.6, 2, 4.4), 'bone')
        r.ccube(n, (x, 23.6, z - 3.0), (3.4, 0.8, 0.8), 'claw')
    r.bone('tail0', 'body', (0, 6, 11), rot=[35, 0, 0], anim='tail', amp=0.6)
    r.ccube('tail0', (0, 6, 14), (3, 3, 6), 'fur_black')
    r.bone('tail1', 'tail0', (0, 6, 17), anim='tail', amp=0.6, phase=0.8)
    r.ccube('tail1', (0, 6, 20), (2.2, 2.2, 6), 'fur_black')
    r.ccube('tail1', (0, 6, 23.5), (1.2, 1.2, 2), 'bone')
    return r, dict(name='Adjuchas Wolf', width=1.0, height=1.5, scale=1.1, health=110, attack=10, armor=6, speed=0.36,
                   grade=3, spawn={'where': 'dark', 'weight': 4}, primary='#1A1A1E', secondary='#EEE8D8')


def fishbone_d():
    r = Rig('fishbone_d')
    r.bone('hips', None, (0, 6, 0))
    r.ccube('hips', (0, 5, 0), (14, 6, 9), 'hollow_grey')
    r.bone('torso', 'hips', (0, 3, 0), rot=[15, 0, 0], anim='breathe', amp=0.5)
    r.ccube('torso', (0, -6, 0), (18, 16, 12), 'hollow_grey')
    r.ccube('torso', (0, -12, -1), (20, 4, 13), 'bone_dark')             # bony shoulders
    hollow_hole(r, 'torso', 0, -4, -6.3, 4)
    r.bone('head', 'torso', (0, -14, -3), anim='head')
    mask_face(r, 'head', 0, -18, -7, 10, 9, 9, eye='eye_yellow', snout=0, horns=0)
    for k in range(4):                                                  # the fish skeleton mask
        r.ccube('head', (0, -19 + k * 2.0, -12.5), (6 - k, 0.7, 2), 'bone')
    r.ccube('head', (0, -18, -13.5), (1, 8, 1), 'bone')
    r.ccube('head', (0, -23.5, -6), (2, 2, 8), 'bone_dark')              # dorsal fin
    for side, an in ((1, 'arm_l'), (-1, 'arm_r')):
        n = 'arm_' + ('l' if side > 0 else 'r')
        r.bone(n, 'torso', (side * 10, -11, 0), anim=an, amp=0.8)
        r.ccube(n, (side * 12, -4, 0), (5, 14, 5), 'hollow_grey')
        r.ccube(n, (side * 12, 6, 0), (6, 8, 6), 'hollow_grey')
        r.ccube(n, (side * 12, 11, -1), (6.5, 3, 7), 'bone')
        for k in range(3):
            r.ccube(n, (side * 12 - 2 + k * 2, 13.5, -3.5), (1, 2.5, 1), 'claw')
    for side, an in ((1, 'leg_l'), (-1, 'leg_r')):
        n = 'leg_' + ('l' if side > 0 else 'r')
        r.bone(n, 'hips', (side * 4, 8, 0), anim=an, amp=0.6)
        r.ccube(n, (side * 4.5, 15.5, 0), (6, 15, 6), 'hollow_grey')
        r.ccube(n, (side * 4.5, 23, -1.5), (6.5, 2, 9), 'bone')
    return r, dict(name='Fishbone D', width=1.4, height=2.9, scale=1.0, health=160, attack=12, armor=6, speed=0.28,
                   grade=3, spawn={'where': 'plains', 'weight': 3}, primary='#4A4650', secondary='#EEE8D8')


def shrieker():
    r = Rig('shrieker')
    r.bone('hips', None, (0, 10, 0))
    r.ccube('hips', (0, 9, 0), (6, 4, 4), 'hollow_flesh')
    r.bone('torso', 'hips', (0, 7, 0), anim='breathe')
    r.ccube('torso', (0, 2, 0), (7, 10, 5), 'hollow_flesh')
    hollow_hole(r, 'torso', 0, 3, -2.7, 2.5)
    r.bone('head', 'torso', (0, -3, 0), anim='head')
    r.ccube('head', (0, -10, 0), (14, 13, 13), 'hollow_flesh')          # bulbous skull
    mask_face(r, 'head', 0, -8, -6.5, 12, 8, 2, eye='eye_yellow', teeth=True)
    for i in range(6):                                                  # leeches dangling from the head
        a = i * math.pi / 3
        n = f'leech{i}'
        r.bone(n, 'head', (5 * math.cos(a), -4, 5 * math.sin(a)), anim='tentacle', amp=0.5, phase=i * 0.9)
        r.ccube(n, (5 * math.cos(a), -1, 5 * math.sin(a)), (1.6, 5, 1.6), 'leech')
    for side, an in ((1, 'arm_l'), (-1, 'arm_r')):
        n = 'arm_' + ('l' if side > 0 else 'r')
        r.bone(n, 'torso', (side * 4.5, -2, 0), anim=an)
        r.ccube(n, (side * 5.2, 6, 0), (2, 16, 2), 'hollow_flesh')
        r.ccube(n, (side * 5.2, 14.5, -0.5), (2.6, 1.4, 3), 'claw')
    for side, an in ((1, 'leg_l'), (-1, 'leg_r')):
        n = 'leg_' + ('l' if side > 0 else 'r')
        r.bone(n, 'hips', (side * 2, 11, 0), anim=an)
        r.ccube(n, (side * 2, 17.5, 0), (2.4, 13, 2.4), 'hollow_flesh')
        r.ccube(n, (side * 2, 23.5, -1), (3, 1, 4), 'bone')
    return r, dict(name='Shrieker', width=0.9, height=2.4, scale=1.0, health=90, attack=8, armor=4, speed=0.3,
                   grade=2, spawn={'where': 'swamp', 'weight': 3}, primary='#5A3A3E', secondary='#6A5A3A')


def grand_fisher():
    r = Rig('grand_fisher')
    r.bone('hips', None, (0, 6, 0))
    r.ccube('hips', (0, 4, 0), (16, 8, 12), 'fur_brown')
    r.bone('torso', 'hips', (0, 1, 0), rot=[25, 0, 0], anim='breathe', amp=0.6)
    r.ccube('torso', (0, -9, 0), (22, 18, 16), 'fur_brown')
    r.ccube('torso', (0, -17, 2), (26, 6, 18), 'fur_grey')              # mane
    hollow_hole(r, 'torso', 0, -6, -8.3, 4)
    r.bone('head', 'torso', (0, -16, -6), anim='head')
    mask_face(r, 'head', 0, -16, -12, 14, 11, 9, eye='eye_yellow', teeth=True)
    r.ccube('head', (0, -10.6, -16.8), (12, 2.4, 1), 'teeth')            # wide grin
    r.bone('lure0', 'head', (0, -22, -10), rot=[-30, 0, 0], anim='tentacle', amp=0.4)
    r.ccube('lure0', (0, -27, -10), (1.4, 10, 1.4), 'fur_grey')
    r.bone('lure1', 'lure0', (0, -32, -10), rot=[60, 0, 0], anim='tentacle', amp=0.5, phase=0.7)
    r.ccube('lure1', (0, -32, -15), (1.2, 1.2, 10), 'fur_grey')
    r.bone('lure_doll', 'lure1', (0, -32, -20), anim='bob')              # the bait: a little human figure
    r.ccube('lure_doll', (0, -28.5, -20), (3, 4, 2), 'cloth_red')
    r.ccube('lure_doll', (0, -32, -20), (2.6, 2.6, 2.6), 'baby_skin')
    r.ccube('lure_doll', (0, -33.6, -20), (2.8, 1, 2.8), 'fur_brown')
    for side, an in ((1, 'arm_l'), (-1, 'arm_r')):
        n = 'arm_' + ('l' if side > 0 else 'r')
        r.bone(n, 'torso', (side * 12, -14, 0), anim=an, amp=0.7)
        r.ccube(n, (side * 14, -3, -1), (7, 22, 7), 'fur_brown')
        r.ccube(n, (side * 14, 10, -2), (8, 6, 9), 'hollow_black')
        for k in range(3):
            r.ccube(n, (side * 14 - 2.5 + k * 2.5, 13.5, -6), (1.4, 3, 1.4), 'claw')
    for side, an in ((1, 'leg_l'), (-1, 'leg_r')):
        n = 'leg_' + ('l' if side > 0 else 'r')
        r.bone(n, 'hips', (side * 5, 8, 0), anim=an, amp=0.5)
        r.ccube(n, (side * 5.5, 15.5, 0), (7, 15, 7), 'fur_brown')
        r.ccube(n, (side * 5.5, 23, -2), (8, 2, 10), 'hollow_black')
    return r, dict(name='Grand Fisher', width=1.8, height=3.4, scale=1.0, health=260, attack=14, armor=8, speed=0.3,
                   grade=4, boss=True, spawn={'where': 'dark', 'weight': 1}, primary='#5A3E2A', secondary='#EEE8D8')


def menos_grande():
    r = Rig('menos_grande')
    r.bone('body', None, (0, 0, 0), anim='sway', amp=0.15)
    # long black cloak tapering up
    for i, (w, y) in enumerate(((20, 18), (19, 10), (18, 2), (17, -6), (16, -14), (15, -22))):
        r.ccube('body', (0, y, 0), (w, 8.2, w * 0.8), 'menos_cloak')
    for i in range(12):                                                  # spiked white collar
        a = i * math.pi / 6
        r.ccube('body', (9 * math.cos(a), -28, 7 * math.sin(a)), (2.4, 5, 2.4), 'bone')
    r.bone('head', 'body', (0, -28, 0), anim='head', amp=0.4)
    r.ccube('head', (0, -36, 0), (14, 16, 12), 'bone')                    # the white mask
    r.sym('head', (3.6, -38, -6.1), (3.2, 2.4, 0.3), 'hollow_black')
    r.ccube('head', (0, -34, -10), (3.2, 3.2, 8), 'bone')                 # the long nose
    r.ccube('head', (0, -34, -14.5), (2.4, 2.4, 2), 'bone_dark')
    r.ccube('head', (0, -30, -6.2), (8, 1.6, 0.4), 'hollow_black')        # mouth slit
    for side, an in ((1, 'arm_l'), (-1, 'arm_r')):
        n = 'arm_' + ('l' if side > 0 else 'r')
        r.bone(n, 'body', (side * 9, -20, -6), anim=an, amp=0.3)
        r.ccube(n, (side * 10, -16, -8), (3, 6, 3), 'bone')               # small white hands
        for k in range(3):
            r.ccube(n, (side * 10 - 1 + k, -12.5, -8.5), (0.8, 2, 0.8), 'claw')
    for side, an in ((1, 'leg_l'), (-1, 'leg_r')):
        n = 'leg_' + ('l' if side > 0 else 'r')
        r.bone(n, 'body', (side * 5, 21, 0), anim=an, amp=0.2)
        r.ccube(n, (side * 5, 23, -3), (5, 2, 8), 'bone')
    return r, dict(name='Menos Grande', width=3.0, height=10.0, scale=2.6, health=500, attack=18, armor=10, speed=0.22,
                   grade=5, boss=True, spawn={'where': 'dark', 'weight': 1}, primary='#141216', secondary='#EEE8D8')


def adjuchas_lizard():
    r = Rig('adjuchas_lizard')
    r.bone('hips', None, (0, 8, 0))
    r.ccube('hips', (0, 7, 0), (10, 7, 8), 'scale_green')
    r.bone('torso', 'hips', (0, 4, 0), rot=[20, 0, 0], anim='breathe')
    r.ccube('torso', (0, -3, 0), (12, 13, 9), 'scale_green')
    r.ccube('torso', (0, -3, -4.7), (8, 9, 0.6), 'bone')                 # belly plate
    hollow_hole(r, 'torso', 0, -4, -5.2, 2.6)
    r.bone('head', 'torso', (0, -9, -2), anim='head')
    mask_face(r, 'head', 0, -12, -5, 8, 7, 8, eye='eye_purple', snout=6, horns=2)
    for side, an in ((1, 'arm_l'), (-1, 'arm_r')):
        n = 'arm_' + ('l' if side > 0 else 'r')
        r.bone(n, 'torso', (side * 6.5, -7, 0), anim=an)
        r.ccube(n, (side * 7.5, -1, -1), (3, 12, 3), 'scale_green')
        r.ccube(n, (side * 7.5, 5.5, -2.5), (3.4, 1, 3.4), 'claw')
    for side, an in ((1, 'leg_l'), (-1, 'leg_r')):
        n = 'leg_' + ('l' if side > 0 else 'r')
        r.bone(n, 'hips', (side * 3.5, 10, 0), anim=an)
        r.ccube(n, (side * 4, 14, 1), (4, 9, 5), 'scale_green')
        r.ccube(n, (side * 4, 20, -0.5), (3, 6, 3), 'scale_green')
        r.ccube(n, (side * 4, 23.3, -2), (4, 1.4, 6), 'claw')
    prev = 'hips'
    for i in range(4):
        n = f'tail{i}'
        r.bone(n, prev, (0, 8 + i * 2, 4 + i * 5), anim='tail', amp=0.5, phase=i * 0.7)
        r.ccube(n, (0, 8 + i * 2.6, 6.5 + i * 5), (5 - i, 4 - i * 0.6, 6), 'scale_green')
        prev = n
    return r, dict(name='Adjuchas Lizard', width=1.0, height=2.3, scale=1.0, health=130, attack=11, armor=7, speed=0.34,
                   grade=3, spawn={'where': 'jungle', 'weight': 3}, primary='#4E8A3A', secondary='#EEE8D8')


def vasto_lorde():
    r = Rig('vasto_lorde')
    r.bone('hips', None, (0, 12, 0))
    r.ccube('hips', (0, 11, 0), (8, 4, 4), 'bone')
    r.bone('torso', 'hips', (0, 9, 0), anim='breathe')
    r.ccube('torso', (0, 3, 0), (8, 12, 4), 'bone')
    r.ccube('torso', (0, -2.5, 0.2), (10, 3, 5), 'fur_black')           # dark fur collar
    hollow_hole(r, 'torso', 0, 2, -2.2, 2.4)
    r.sym('torso', (2, 6, -2.15), (0.6, 5, 0.3), 'mask_stripe')
    r.bone('head', 'torso', (0, -3, 0), anim='head')
    r.ccube('head', (0, -7, 0), (8, 8, 8), 'bone')
    r.sym('head', (1.8, -8, -4.1), (1.6, 1.2, 0.2), 'eye_yellow')
    r.sym('head', (1.8, -5.5, -4.1), (0.6, 3.6, 0.2), 'mask_stripe')
    r.ccube('head', (0, -4, -4.1), (5, 1.2, 0.2), 'teeth')
    r.sym('head', (4.6, -12, -1), (1.6, 6, 1.6), 'bone_dark')            # long horns forward
    r.sym('head', (4.9, -15, -3.5), (1.2, 1.2, 4.0), 'bone_dark')
    r.ccube('head', (0, -6, 4.5), (9, 12, 2), 'fur_orange')               # long mane
    for side, an in ((1, 'arm_l'), (-1, 'arm_r')):
        n = 'arm_' + ('l' if side > 0 else 'r')
        r.bone(n, 'torso', (side * 5, -2, 0), anim=an)
        r.ccube(n, (side * 5.5, 3, 0), (3, 10, 3), 'bone')
        r.ccube(n, (side * 5.5, 10, 0), (3.4, 4, 3.4), 'fur_black')       # black-furred hands
        r.ccube(n, (side * 5.5, 0, 0), (3.8, 1.6, 3.8), 'fur_black')      # wrist cuffs
    for side, an in ((1, 'leg_l'), (-1, 'leg_r')):
        n = 'leg_' + ('l' if side > 0 else 'r')
        r.bone(n, 'hips', (side * 2, 13, 0), anim=an)
        r.ccube(n, (side * 2, 17, 0), (3.6, 8, 3.6), 'bone')
        r.ccube(n, (side * 2, 22.5, 0), (4.2, 3, 4.2), 'fur_black')
    return r, dict(name='Vasto Lorde', width=0.7, height=2.3, scale=1.0, health=380, attack=16, armor=10, speed=0.38,
                   grade=6, boss=True, spawn={'where': 'dark', 'weight': 1}, primary='#EEE8D8', secondary='#E07A22')


def bat_hollow():
    r = Rig('bat_hollow')
    r.bone('body', None, (0, 12, 0), anim='bob', amp=0.6)
    r.ccube('body', (0, 12, 0), (6, 8, 5), 'hollow_black')
    hollow_hole(r, 'body', 0, 12, -2.7, 2)
    r.bone('head', 'body', (0, 7, 0), anim='head')
    mask_face(r, 'head', 0, 5, -0.5, 6, 5, 5, eye='eye_red', teeth=True, stripe=False)
    r.sym('head', (2.2, 1.5, 0), (1.2, 3, 1.2), 'bone')
    for side, an in ((1, 'wing_l'), (-1, 'wing_r')):
        n = 'wing_' + ('l' if side > 0 else 'r')
        r.bone(n, 'body', (side * 3, 10, 0), anim=an, amp=1.0)
        r.ccube(n, (side * 9, 10, 1), (12, 0.4, 8), 'wing')
        r.ccube(n, (side * 9, 9.7, -2.6), (12, 0.8, 0.8), 'bone')
        r.ccube(n, (side * 15.5, 10, 2), (1, 0.6, 6), 'claw')
    r.sym('body', (1.5, 17, 0), (1, 3, 1), 'claw')
    return r, dict(name='Bat Hollow', width=0.8, height=1.0, scale=1.0, health=30, attack=5, armor=2, speed=0.3,
                   grade=1, flying=True, spawn={'where': 'dark', 'weight': 6}, primary='#18161C', secondary='#E01020')


def hollow_grunt():
    r = Rig('hollow')
    r.bone('hips', None, (0, 9, 0))
    r.ccube('hips', (0, 8, 0), (10, 5, 7), 'hollow_black')
    r.bone('torso', 'hips', (0, 6, 0), rot=[10, 0, 0], anim='breathe')
    r.ccube('torso', (0, -2, 0), (13, 14, 9), 'hollow_black')
    hollow_hole(r, 'torso', 0, -1, -4.8, 3)
    r.ccube('torso', (0, -8, 3), (8, 3, 4), 'bone_dark')
    r.bone('head', 'torso', (0, -9, -1), anim='head')
    mask_face(r, 'head', 0, -13, -2, 9, 8, 8, eye='eye_yellow', snout=2, horns=2)
    for side, an in ((1, 'arm_l'), (-1, 'arm_r')):
        n = 'arm_' + ('l' if side > 0 else 'r')
        r.bone(n, 'torso', (side * 7, -7, 0), anim=an, amp=0.8)
        r.ccube(n, (side * 8.5, 1, 0), (4, 16, 4), 'hollow_black')
        r.ccube(n, (side * 8.5, 7, 0), (4.6, 3, 4.6), 'bone')
        for k in range(3):
            r.ccube(n, (side * 8.5 - 1.4 + k * 1.4, 10.5, -1), (0.8, 2.6, 0.8), 'claw')
    for side, an in ((1, 'leg_l'), (-1, 'leg_r')):
        n = 'leg_' + ('l' if side > 0 else 'r')
        r.bone(n, 'hips', (side * 3, 11, 0), anim=an)
        r.ccube(n, (side * 3.2, 16, 0), (4.4, 10, 4.4), 'hollow_black')
        r.ccube(n, (side * 3.2, 22.5, -1), (5, 3, 6), 'bone')
    return r, dict(name='Hollow', width=0.9, height=2.3, scale=1.0, health=60, attack=7, armor=4, speed=0.3,
                   grade=1, spawn={'where': 'plains', 'weight': 12}, primary='#18161C', secondary='#EEE8D8')


HOLLOWS = [hollow_grunt, crawler, adjuchas_wolf, fishbone_d, shrieker, grand_fisher, menos_grande,
           adjuchas_lizard, vasto_lorde, bat_hollow]
