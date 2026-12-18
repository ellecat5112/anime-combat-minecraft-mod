"""Armor model generator: cubes -> rig JSON + box-UV texture + 3D item icon."""
import json, math, os, zlib
import numpy as np
from PIL import Image

S = 2  # texture pixels per model unit

def r5(v):
    return max(0.5, round(v * 2) / 2)

def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], float) / 255.0

class Cube:
    def __init__(self, x, y, z, w, h, d, mat='cloth', col='#808080', decal=None, icon=True):
        self.f = [x, y, z]; self.s = [r5(w), r5(h), r5(d)]
        self.mat = mat; self.col = hexc(col) if isinstance(col, str) else np.array(col, float)
        self.decal = decal or []  # list of (faces, fn)
        self.icon = icon
        self.uv = None

def C(x, y, z, w, h, d, mat='cloth', col='#808080', **kw):
    return Cube(x, y, z, w, h, d, mat, col, **kw)

ANCHOR_PIVOT = {'head': (0, 0, 0), 'body': (0, 0, 0), 'right_arm': (-5, 2, 0), 'left_arm': (5, 2, 0),
                'right_leg': (-1.9, 12, 0), 'left_leg': (1.9, 12, 0)}
# body part boxes in anchor-local coords (x, y, z, w, h, d)
PART = {'head': (-4, -8, -4, 8, 8, 8), 'body': (-4, 0, -2, 8, 12, 4), 'right_arm': (-3, -2, -2, 4, 12, 4),
        'left_arm': (-1, -2, -2, 4, 12, 4), 'right_leg': (-2, 0, -2, 4, 12, 4), 'left_leg': (-2, 0, -2, 4, 12, 4)}

def shell(part, m, y0=None, y1=None, mat='cloth', col='#808080', my=None, mz=None, zoff=0, **kw):
    """Box around a body part, grown by m (x/z) between part-local heights y0..y1 (absolute local y)."""
    x, y, z, w, h, d = PART[part]
    a = y if y0 is None else y0; b = y + h if y1 is None else y1
    mzz = m if mz is None else mz
    myy = 0 if my is None else my
    return C(x - m, a - myy, z - mzz + zoff, w + 2 * m, (b - a) + 2 * myy, d + 2 * mzz, mat, col, **kw)

class Bone:
    def __init__(self, name, parent, pivot=(0, 0, 0), rot=None, anim=None, amp=None, phase=None):
        self.name, self.parent, self.pivot, self.rot = name, parent, list(pivot), rot
        self.anim, self.amp, self.phase = anim, amp, phase
        self.cubes = []

class Piece:
    def __init__(self, ns, pid, slot):
        self.ns, self.id, self.slot = ns, pid, slot
        self.bones = []; self.n = 0
        self.seed = zlib.crc32(pid.encode())
    def add(self, anchor, cubes, pivot=(0, 0, 0), rot=None, anim=None, amp=None, phase=None, name=None, local=False):
        self.n += 1
        if not local and any(pivot):
            import copy as _c
            moved = []
            for c in cubes:
                d = _c.copy(c); d.f = [c.f[i] - pivot[i] for i in range(3)]; moved.append(d)
            cubes = moved
        b = Bone(name or f'p{self.n}', anchor, pivot, rot, anim, amp, phase)
        b.cubes = list(cubes); self.bones.append(b); return b
    def all_cubes(self):
        return [c for b in self.bones for c in b.cubes]

# ---------------------------------------------------------------- texture

def pack(piece):
    cubes = piece.all_cubes()
    items = []
    for c in cubes:
        w, h, d = c.s
        fw = int(round(2 * (d + w) * S)); fh = int(round((d + h) * S))
        fw += (-fw) % S; fh += (-fh) % S  # keep every cube's UV origin on a whole texel (MC reads uv as ints)
        items.append((fh, fw, c))
    items.sort(key=lambda t: (-t[0], -t[1]))
    for T in (64, 128, 256, 512):
        P = T * S; x = y = 0; row = 0; ok = True; place = []
        for fh, fw, c in items:
            if fw > P: ok = False; break
            if x + fw > P: x = 0; y += row; row = 0
            if y + fh > P: ok = False; break
            place.append((c, x, y)); x += fw; row = max(row, fh)
        if ok:
            for c, px, py in place: c.uv = (px / S, py / S)
            return T
    raise RuntimeError('texture too large for ' + piece.id)

def face_rects(c):
    """Pixel rects for the 6 faces: name -> (x0, y0, w, h)."""
    u, v = c.uv; w, h, d = c.s
    R = lambda a, b, ww, hh: (int(round(a * S)), int(round(b * S)), int(round(ww * S)), int(round(hh * S)))
    return {'top': R(u + d, v, w, d), 'bottom': R(u + d + w, v, w, d), 'west': R(u, v + d, d, h),
            'north': R(u + d, v + d, w, h), 'east': R(u + d + w, v + d, d, h), 'south': R(u + 2 * d + w, v + d, w, h)}

def noise(rng, h, w, amp):
    return 1 + (rng.random((h, w)) - 0.5) * 2 * amp

def paint(img, alpha, c, rng):
    for face, (x0, y0, w, h) in face_rects(c).items():
        if w <= 0 or h <= 0: continue
        reg = np.ones((h, w, 3)) * c.col
        m = c.mat
        yy = np.linspace(0, 1, h)[:, None]; xx = np.linspace(0, 1, w)[None, :]
        k = np.ones((h, w))
        side = face not in ('top', 'bottom')
        if m in ('cloth', 'fold', 'wool'):
            k *= noise(rng, h, w, 0.03 if m != 'wool' else 0.07)
            k *= np.where((np.arange(h)[:, None] + np.arange(w)[None, :]) % 2 == 0, 1.02, 0.98)
            if m == 'fold' and side:
                k *= 1 + 0.07 * np.sin(np.arange(w)[None, :] * 2 * np.pi / 7 + rng.random() * 6)
            if side: k *= 1.04 - 0.1 * yy
        elif m in ('metal', 'steel', 'gold'):
            k *= noise(rng, h, w, 0.025)
            if side:
                k *= 1.18 - 0.38 * yy
                streak = np.abs((xx - yy * 0.5) - 0.35) < 0.06
                k = np.where(streak, k * 1.18, k)
        elif m == 'plate':
            k *= noise(rng, h, w, 0.03)
            if side: k *= 1.1 - 0.25 * yy
        elif m == 'leather':
            k *= noise(rng, h, w, 0.07)
        elif m == 'straw':
            k *= noise(rng, h, w, 0.08)
            k *= np.where(np.arange(h)[:, None] % 3 == 0, 0.82, 1.0) if side else np.where(np.arange(w)[None, :] % 3 == 0, 0.85, 1.0)
        elif m == 'wood':
            k *= noise(rng, h, w, 0.04) * (1 + 0.08 * np.sin(np.arange(h)[:, None] * 1.7 + np.arange(w)[None, :] * 0.15))
        elif m == 'fur':
            k *= noise(rng, h, w, 0.16)
        elif m == 'rope':
            k *= np.where(((np.arange(h)[:, None] + np.arange(w)[None, :]) // 2) % 2 == 0, 1.1, 0.85)
        elif m == 'flat':
            k *= noise(rng, h, w, 0.015)
        elif m == 'glow':
            pass
        if face == 'top': k *= 1.05
        if face == 'bottom': k *= 0.72
        reg = reg * k[:, :, None]
        # edges
        if m not in ('glow',) and min(w, h) >= 3:
            e = 0.78 if m not in ('metal', 'steel', 'gold', 'plate') else 0.6
            reg[-1, :, :] *= e
            reg[:, 0, :] *= 0.9; reg[:, -1, :] *= 0.9
            if m in ('metal', 'steel', 'gold', 'plate') and side:
                reg[0, :, :] = np.minimum(1, reg[0, :, :] * 1.35 + 0.05)
            else:
                reg[0, :, :] *= 0.92
        if m == 'leather' and min(w, h) >= 6 and side:
            st = reg.copy()
            for i in range(1, w - 1, 2):
                st[1, i] = np.minimum(1, reg[1, i] * 1.35)
            reg = st
        for faces, fn in c.decal:
            if face in faces: fn(reg, face)
        img[y0:y0 + h, x0:x0 + w] = np.clip(reg, 0, 1)
        alpha[y0:y0 + h, x0:x0 + w] = 1

def build_texture(piece, T):
    P = T * S
    img = np.zeros((P, P, 3)); alpha = np.zeros((P, P))
    rng = np.random.default_rng(piece.seed)
    for c in piece.all_cubes():
        paint(img, alpha, c, rng)
    rgba = np.dstack([img, alpha])
    return Image.fromarray((rgba * 255).round().astype(np.uint8), 'RGBA')

# ---------------------------------------------------------------- rig + icon

def rig_json(piece, T):
    bones = [{'name': a, 'pivot': list(ANCHOR_PIVOT[a]), 'cubes': []} for a in
             ('head', 'body', 'right_arm', 'left_arm', 'right_leg', 'left_leg')]
    for b in piece.bones:
        o = {'name': b.name, 'parent': b.parent, 'pivot': b.pivot}
        if b.rot: o['rot'] = b.rot
        if b.anim: o['anim'] = b.anim
        if b.amp is not None: o['amp'] = b.amp
        if b.phase is not None: o['phase'] = b.phase
        o['cubes'] = [{'from': [round(v, 3) for v in c.f], 'size': c.s, 'uv': [int(round(c.uv[0])), int(round(c.uv[1]))]} for c in b.cubes]
        bones.append(o)
    return {'texture': [T, T], 'bones': bones}

def rotmat(rot):
    if not rot: return np.eye(3)
    x, y, z = [math.radians(a) for a in rot]
    Rx = np.array([[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]])
    Ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    Rz = np.array([[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]])
    return Rz @ Ry @ Rx

def icon_json(piece, T, tex_id):
    """Item model built from the same cubes (bone rotations only if single-axis 22.5 steps)."""
    els = []
    raw = []
    for b in piece.bones:
        ap = np.array(ANCHOR_PIVOT[b.parent], float)
        if piece.slot in ('leggings', 'boots') and b.parent in ('right_leg', 'left_leg'):
            ap = ap + np.array([-0.6 if b.parent == 'right_leg' else 0.6, 0, 0])
        piv = ap + np.array(b.pivot, float)
        rot = None
        if b.rot:
            nz = [(i, a) for i, a in enumerate(b.rot) if abs(a) > 1e-6]
            if len(nz) == 1 and abs(nz[0][1]) <= 45:
                ang = round(nz[0][1] / 22.5) * 22.5
                if ang: rot = ('xyz'[nz[0][0]], ang)
        for c in b.cubes:
            if not c.icon: continue
            lo = piv + np.array(c.f); hi = lo + np.array(c.s)
            raw.append((c, lo, hi, piv, rot))
    lo_all = np.min([r[1] for r in raw], 0); hi_all = np.max([r[2] for r in raw], 0)
    ext = (hi_all - lo_all).max(); sc = 15.0 / ext
    ctr = (lo_all + hi_all) / 2
    def tr(p):  # model -> item: flip x and y, scale, centre at 8
        q = (np.array(p) - ctr) * sc
        return [8 - q[0], 8 - q[1], 8 + q[2]]
    k = 16.0 / T
    for c, lo, hi, piv, rot in raw:
        a = tr(lo); b2 = tr(hi)
        fr = [min(a[i], b2[i]) for i in range(3)]; to = [max(a[i], b2[i]) for i in range(3)]
        u, v = c.uv; w, h, d = c.s
        U = lambda *vals: [round(x * k, 4) for x in vals]
        faces = {
            'north': {'uv': U(u + d, v + d, u + d + w, v + d + h), 'texture': '#0'},
            'south': {'uv': U(u + 2 * d + w, v + d, u + 2 * d + 2 * w, v + d + h), 'texture': '#0'},
            'east': {'uv': U(u, v + d, u + d, v + d + h), 'texture': '#0'},
            'west': {'uv': U(u + d + w, v + d, u + 2 * d + w, v + d + h), 'texture': '#0'},
            'up': {'uv': U(u + d + w, v + d, u + d, v), 'texture': '#0'},
            'down': {'uv': U(u + d + w, v, u + d + 2 * w, v + d), 'texture': '#0'},
        }
        e = {'from': [round(x, 3) for x in fr], 'to': [round(x, 3) for x in to], 'faces': faces}
        if rot:
            axis, ang = rot
            o = tr(piv)
            # x and y are flipped, so rotations about x and y keep sign only for z... flip sign for x/y axes
            sgn = {'x': -1, 'y': -1, 'z': 1}[axis]
            e['rotation'] = {'origin': [round(x, 3) for x in o], 'axis': axis, 'angle': ang * sgn}
        els.append(e)
    disp = {
        'gui': {'rotation': [20, 200, 0], 'translation': [0, 0, 0], 'scale': [0.68, 0.68, 0.68]},
        'ground': {'rotation': [0, 0, 0], 'translation': [0, 3, 0], 'scale': [0.3, 0.3, 0.3]},
        'fixed': {'rotation': [0, 180, 0], 'translation': [0, 0, 0], 'scale': [0.6, 0.6, 0.6]},
        'head': {'rotation': [0, 180, 0], 'translation': [0, 13, 7], 'scale': [1, 1, 1]},
        'thirdperson_righthand': {'rotation': [75, 225, 0], 'translation': [0, 2.5, 0], 'scale': [0.375, 0.375, 0.375]},
        'thirdperson_lefthand': {'rotation': [75, 225, 0], 'translation': [0, 2.5, 0], 'scale': [0.375, 0.375, 0.375]},
        'firstperson_righthand': {'rotation': [0, 225, 0], 'translation': [0, 0, 0], 'scale': [0.4, 0.4, 0.4]},
        'firstperson_lefthand': {'rotation': [0, 225, 0], 'translation': [0, 0, 0], 'scale': [0.4, 0.4, 0.4]},
    }
    return {'textures': {'0': tex_id, 'particle': tex_id}, 'elements': els, 'display': disp, 'gui_light': 'side'}

def emit(piece, root):
    T = pack(piece)
    img = build_texture(piece, T)
    ns, pid = piece.ns, piece.id
    base = f'{root}/assets/{ns}'
    os.makedirs(f'{base}/looks/rigs/armor', exist_ok=True)
    os.makedirs(f'{base}/textures/look/armor', exist_ok=True)
    os.makedirs(f'{base}/textures/item/armor3d', exist_ok=True)
    os.makedirs(f'{base}/models/item/armor', exist_ok=True)
    os.makedirs(f'{base}/looks/armor', exist_ok=True)
    img.save(f'{base}/textures/look/armor/{pid}_3d.png', optimize=True)
    img.save(f'{base}/textures/item/armor3d/{pid}.png', optimize=True)
    json.dump(rig_json(piece, T), open(f'{base}/looks/rigs/armor/{pid}_3d.json', 'w'), separators=(',', ':'))
    look = {'layers': [{'kind': 'rig', 'rig': f'{ns}:rigs/armor/{pid}_3d',
                        'texture': f'{ns}:textures/look/armor/{pid}_3d.png', 'render': 'cutout'}]}
    json.dump(look, open(f'{base}/looks/armor/{pid}.json', 'w'), indent=2)
    json.dump(icon_json(piece, T, f'{ns}:item/armor3d/{pid}'), open(f'{base}/models/item/armor/{pid}.json', 'w'), separators=(',', ':'))
    return T, img
