"""Tiny software renderer for previewing rigs on a mannequin (MC entity conventions)."""
import math, numpy as np
from PIL import Image
from core import ANCHOR_PIVOT, PART, rotmat, face_rects, S

def faces_of(f, s):
    x0, y0, z0 = f; x1, y1, z1 = x0 + s[0], y0 + s[1], z0 + s[2]
    return {
        'north': ((x0, y0, z0), (x1, y0, z0), (x0, y1, z0), (0, 0, -1)),
        'south': ((x1, y0, z1), (x0, y0, z1), (x1, y1, z1), (0, 0, 1)),
        'west': ((x0, y0, z1), (x0, y0, z0), (x0, y1, z1), (-1, 0, 0)),
        'east': ((x1, y0, z0), (x1, y0, z1), (x1, y1, z0), (1, 0, 0)),
        'top': ((x0, y0, z1), (x1, y0, z1), (x0, y0, z0), (0, -1, 0)),
        'bottom': ((x0, y1, z0), (x1, y1, z0), (x0, y1, z1), (0, 1, 0)),
    }

class Scene:
    def __init__(self): self.quads = []  # (tl,tr,bl,normal, tex, rect)
    def add_cube(self, M, t, f, s, tex, rects):
        for name, (a, b, c, n) in faces_of(f, s).items():
            P = lambda p: M @ np.array(p, float) + t
            self.quads.append((P(a), P(b), P(c), M @ np.array(n, float), tex, rects[name]))

def mannequin_tex():
    # flat-coloured box UV helper texture
    img = np.zeros((64, 64, 4)); img[..., :3] = (0.78, 0.66, 0.55); img[..., 3] = 1
    return img

def pose_anchor(a, walk):
    sw = math.radians(28) * walk
    return {'right_arm': (-sw, 0, 0), 'left_arm': (sw, 0, 0), 'right_leg': (sw, 0, 0), 'left_leg': (-sw, 0, 0)}.get(a, (0, 0, 0))

def build(scene, rigs, walk=0.0, mannequin=True):
    anchors = {}
    for a, p in ANCHOR_PIVOT.items():
        r = pose_anchor(a, walk)
        M = rotmat([math.degrees(v) for v in r]); t = np.array(p, float)
        anchors[a] = (M, t)
    if mannequin:
        skin = np.ones((8, 8, 4)); skin[..., :3] = (0.80, 0.68, 0.56)
        for a, (M, t) in anchors.items():
            x, y, z, w, h, d = PART[a]
            col = (0.80, 0.68, 0.56) if a in ('head',) else (0.55, 0.58, 0.62)
            tex = np.ones((4, 4, 4)); tex[..., :3] = col
            rects = {k: (0, 0, 4, 4) for k in ('north', 'south', 'west', 'east', 'top', 'bottom')}
            scene.add_cube(M, t, (x, y, z), (w, h, d), tex, rects)
    for rig, tex in rigs:
        tex = np.asarray(tex).astype(float) / 255.0
        T = rig['texture'][0]
        frames = dict(anchors)
        for b in rig['bones']:
            if 'parent' not in b: continue
            PM, Pt = frames[b['parent']]
            M = PM @ rotmat(b.get('rot')); t = PM @ np.array(b['pivot'], float) + Pt
            frames[b['name']] = (M, t)
            for c in b['cubes']:
                class _C: pass
                cc = _C(); cc.uv = c['uv']; cc.s = c['size']
                scene.add_cube(M, t, c['from'], c['size'], tex, face_rects(cc))

def render(scene, yaw=-30, pitch=12, size=420, scale=11):
    img = np.zeros((size, size, 3)); img[:] = (0.33, 0.37, 0.43)
    zb = np.full((size, size), -1e9)
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    def V(p):  # model (y down, x flipped by MC) -> world -> view
        w = np.array([-p[0], -p[1], p[2]])
        # camera looks at front (model -z): rotate about y
        x = w[0] * cy + w[2] * sy; z = -w[0] * sy + w[2] * cy; y = w[1]
        y2 = y * cp - z * sp; z2 = y * sp + z * cp
        return np.array([size / 2 - x * scale, size * 0.56 - (y2 + 7) * scale, -z2])
    light = np.array([0.4, 0.8, -0.5]); light /= np.linalg.norm(light)
    for a, b, c, n, tex, (rx, ry, rw, rh) in scene.quads:
        if rw <= 0 or rh <= 0: continue
        A, B, Cc = V(a), V(b), V(c)
        nw = np.array([-n[0], -n[1], n[2]])
        # facing test in view space
        e1 = B[:2] - A[:2]; e2 = Cc[:2] - A[:2]
        det = e1[0] * e2[1] - e1[1] * e2[0]
        if abs(det) < 1e-6: continue
        D = B + Cc - A
        xs = [A[0], B[0], Cc[0], D[0]]; ys = [A[1], B[1], Cc[1], D[1]]
        x0, x1 = max(0, int(min(xs))), min(size - 1, int(max(xs)) + 1)
        y0, y1 = max(0, int(min(ys))), min(size - 1, int(max(ys)) + 1)
        if x0 > x1 or y0 > y1: continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        px = X - A[0]; py = Y - A[1]
        s = (px * e2[1] - py * e2[0]) / det; t = (e1[0] * py - e1[1] * px) / det
        m = (s >= 0) & (s < 1) & (t >= 0) & (t < 1)
        if not m.any(): continue
        z = A[2] + s * (B[2] - A[2]) + t * (Cc[2] - A[2])
        u = np.clip((rx + s * rw).astype(int), 0, tex.shape[1] - 1); v = np.clip((ry + t * rh).astype(int), 0, tex.shape[0] - 1)
        col = tex[v, u]
        m &= col[..., 3] > 0.5
        sub = zb[y0:y1 + 1, x0:x1 + 1]
        m &= z > sub
        # MC-like directional shading
        sh = 0.55 + 0.45 * max(0, float(nw @ light)) if True else 1
        sh = {(0, 1, 0): 1.0}.get(tuple(np.round(nw).astype(int)), sh)
        rgb = col[..., :3] * min(1, sh + 0.2)
        img[y0:y1 + 1, x0:x1 + 1][m] = rgb[m]
        sub[m] = z[m]
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
