"""Software preview renderer for item models and entity rigs (numpy z-buffer, textured quads)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def rot_x(a):
    a = math.radians(a); c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def rot_y(a):
    a = math.radians(a); c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rot_z(a):
    a = math.radians(a); c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


class Scene:
    def __init__(self):
        self.quads = []  # (4x3 world pts, 4x2 tex px coords, texture array)

    def add(self, pts, uvs, tex):
        self.quads.append((np.asarray(pts, float), np.asarray(uvs, float), tex))

    def render(self, size=512, view=None, bg=(0, 0, 0, 0), margin=0.08, light=(0.4, 0.8, 0.6)):
        if view is None:
            view = np.eye(3)
        allp = np.concatenate([q[0] for q in self.quads]) @ view.T
        mn, mx = allp.min(0), allp.max(0)
        span = max(mx[0] - mn[0], mx[1] - mn[1]) * (1 + 2 * margin)
        scale = size / span
        cx, cy = (mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2
        img = np.zeros((size, size, 4), float)
        img[:] = bg
        zbuf = np.full((size, size), -1e9)
        L = np.array(light, float); L /= np.linalg.norm(L)
        for pts, uvs, tex in self.quads:
            p = pts @ view.T
            n = np.cross(p[1] - p[0], p[2] - p[0])
            nn = np.linalg.norm(n)
            if nn < 1e-9:
                continue
            n /= nn
            sx = (p[:, 0] - cx) * scale + size / 2
            sy = size / 2 - (p[:, 1] - cy) * scale
            sz = p[:, 2]
            bright = 0.55 + 0.45 * abs(float(n @ L))
            for tri in ((0, 1, 2), (0, 2, 3)):
                self._tri(img, zbuf, sx[list(tri)], sy[list(tri)], sz[list(tri)], uvs[list(tri)], tex, bright)
        out = np.clip(img, 0, 255).astype(np.uint8)
        return Image.fromarray(out, 'RGBA')

    @staticmethod
    def _tri(img, zbuf, xs, ys, zs, uv, tex, bright):
        H, W = zbuf.shape
        x0, x1 = int(max(0, math.floor(xs.min()))), int(min(W - 1, math.ceil(xs.max())))
        y0, y1 = int(max(0, math.floor(ys.min()))), int(min(H - 1, math.ceil(ys.max())))
        if x1 < x0 or y1 < y0:
            return
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        d = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
        if abs(d) < 1e-9:
            return
        a = ((ys[1] - ys[2]) * (X - xs[2]) + (xs[2] - xs[1]) * (Y - ys[2])) / d
        b = ((ys[2] - ys[0]) * (X - xs[2]) + (xs[0] - xs[2]) * (Y - ys[2])) / d
        c = 1 - a - b
        m = (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6)
        if not m.any():
            return
        z = a * zs[0] + b * zs[1] + c * zs[2]
        u = a * uv[0, 0] + b * uv[1, 0] + c * uv[2, 0]
        v = a * uv[0, 1] + b * uv[1, 1] + c * uv[2, 1]
        th, tw = tex.shape[:2]
        ui = np.clip(np.floor(u).astype(int), 0, tw - 1)
        vi = np.clip(np.floor(v).astype(int), 0, th - 1)
        col = tex[vi, ui]
        m &= col[..., 3] > 10
        sub = zbuf[y0:y1 + 1, x0:x1 + 1]
        m &= z > sub
        if not m.any():
            return
        sub[m] = z[m]
        region = img[y0:y1 + 1, x0:x1 + 1]
        rgb = col[..., :3] * bright
        region[m, :3] = rgb[m]
        region[m, 3] = 255


# ---------------------------------------------------------------------------- item models
FACE_CORNERS = {
    # corner order: (u0,v0) (u1,v0) (u1,v1) (u0,v1) mapped to 3D corners of the face
    'north': lambda f, t: [(t[0], t[1], f[2]), (f[0], t[1], f[2]), (f[0], f[1], f[2]), (t[0], f[1], f[2])],
    'south': lambda f, t: [(f[0], t[1], t[2]), (t[0], t[1], t[2]), (t[0], f[1], t[2]), (f[0], f[1], t[2])],
    'east': lambda f, t: [(t[0], t[1], t[2]), (t[0], t[1], f[2]), (t[0], f[1], f[2]), (t[0], f[1], t[2])],
    'west': lambda f, t: [(f[0], t[1], f[2]), (f[0], t[1], t[2]), (f[0], f[1], t[2]), (f[0], f[1], f[2])],
    'up': lambda f, t: [(f[0], t[1], f[2]), (t[0], t[1], f[2]), (t[0], t[1], t[2]), (f[0], t[1], t[2])],
    'down': lambda f, t: [(f[0], f[1], t[2]), (t[0], f[1], t[2]), (t[0], f[1], f[2]), (f[0], f[1], f[2])],
}


def item_scene(model, textures):
    """textures: dict '#name' or 'name' -> numpy RGBA array."""
    sc = Scene()
    for el in model['elements']:
        f, t = el['from'], el['to']
        R = np.eye(3); o = np.zeros(3)
        if 'rotation' in el:
            r = el['rotation']; o = np.array(r['origin'], float)
            R = {'x': rot_x, 'y': rot_y, 'z': rot_z}[r['axis']](r['angle'])
        for face, spec in el['faces'].items():
            pts = np.array(FACE_CORNERS[face](f, t), float)
            pts = (pts - o) @ R.T + o
            tex = textures[spec['texture'].lstrip('#')]
            th, tw = tex.shape[:2]
            u0, v0, u1, v1 = spec['uv']
            k = tw / 16.0
            uvs = [(u0 * k, v0 * k), (u1 * k, v0 * k), (u1 * k, v1 * k), (u0 * k, v1 * k)]
            sc.add(pts, uvs, tex)
    return sc


# ---------------------------------------------------------------------------- rigs
def _box_faces(x, y, z, w, h, d, u, v, mirror=False):
    """Vanilla box UV layout. Returns list of (corners in model space, uv px)."""
    x1, y1, z1 = x + w, y + h, z + d
    # vanilla: model y points down. Corners as (x,y,z).
    faces = []
    # uv rects
    rect = {
        'down': (u + d, v, u + d + w, v + d),
        'up': (u + d + w, v, u + d + w + w, v + d),
        'west': (u, v + d, u + d, v + d + h),
        'north': (u + d, v + d, u + d + w, v + d + h),
        'east': (u + d + w, v + d, u + d + w + d, v + d + h),
        'south': (u + d + w + d, v + d, u + d + w + d + w, v + d + h),
    }
    # corners ordered to match (u0,v0)(u1,v0)(u1,v1)(u0,v1) - approximate vanilla orientation
    quads = {
        'north': [(x1, y, z), (x, y, z), (x, y1, z), (x1, y1, z)],
        'south': [(x, y, z1), (x1, y, z1), (x1, y1, z1), (x, y1, z1)],
        'west': [(x, y, z), (x, y, z1), (x, y1, z1), (x, y1, z)],
        'east': [(x1, y, z1), (x1, y, z), (x1, y1, z), (x1, y1, z1)],
        'up': [(x, y, z1), (x1, y, z1), (x1, y, z), (x, y, z)],
        'down': [(x, y1, z), (x1, y1, z), (x1, y1, z1), (x, y1, z1)],
    }
    for k in quads:
        u0, v0, u1, v1 = rect[k]
        if mirror:
            u0, u1 = u1, u0
        faces.append((quads[k], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]))
    return faces


def rig_scene(rig, tex, pose=None):
    """rig: dict with bones (vanilla semantics: pivot relative to parent, cubes relative to pivot,
    y down, rotation ZYX in degrees)."""
    pose = pose or {}
    sc = Scene()
    world = {}
    for b in rig['bones']:
        rot = np.array(b.get('rot', [0, 0, 0]), float) + np.array(pose.get(b['name'], [0, 0, 0]), float)
        R_local = rot_z(rot[2]) @ rot_y(rot[1]) @ rot_x(rot[0])
        piv = np.array(b['pivot'], float)
        if b.get('parent'):
            PR, PT = world[b['parent']]
            R = PR @ R_local
            T = PT + PR @ piv
        else:
            R, T = R_local, piv
        world[b['name']] = (R, T)
        for c in b.get('cubes', []):
            fx, fy, fz = c['from']; w, h, d = c['size']; inf = c.get('inflate', 0)
            u, v = c['uv']
            for pts, uvs in _box_faces(fx - inf, fy - inf, fz - inf, w + 2 * inf, h + 2 * inf, d + 2 * inf, u, v, c.get('mirror', False)):
                p = np.array(pts) @ R.T + T
                # convert vanilla (y down) to y up for viewing, flip z so the face looks at us
                p = p * np.array([1, -1, -1])
                sc.add(p, [(uu * 1.0, vv * 1.0) for uu, vv in _scale_uv(uvs, rig, tex)], tex)
    return sc


def _scale_uv(uvs, rig, tex):
    tw, th = rig['texture']
    sx, sy = tex.shape[1] / tw, tex.shape[0] / th
    return [(u * sx, v * sy) for u, v in uvs]


def label(img, text, size=18):
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', size)
    except OSError:
        font = ImageFont.load_default()
    d.text((8, img.height - size - 8), text, fill=(240, 240, 240, 255), font=font, stroke_width=2, stroke_fill=(0, 0, 0, 255))
    return img


def sheet(images, cols, cell, bg=(34, 36, 44, 255), title=None):
    rows = (len(images) + cols - 1) // cols
    top = 44 if title else 0
    out = Image.new('RGBA', (cols * cell, rows * cell + top), bg)
    for i, im in enumerate(images):
        im = im.resize((cell, cell), Image.LANCZOS) if im.size != (cell, cell) else im
        out.alpha_composite(im, ((i % cols) * cell, (i // cols) * cell + top))
    if title:
        label_img = ImageDraw.Draw(out)
        try:
            font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
        except OSError:
            font = ImageFont.load_default()
        label_img.text((12, 8), title, fill=(255, 255, 255, 255), font=font)
    return out
