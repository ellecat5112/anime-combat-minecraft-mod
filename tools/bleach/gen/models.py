"""A tiny modelling kit for hand-built weapon models.

Parts are written in blade space: x across the blade (0 = centre line), y along the weapon
(0 = butt of the pommel, growing toward the tip), z through its thickness (0 = centre).
`Model.export()` turns them into a Minecraft item model: the whole weapon is laid on the usual
-45 degree diagonal, the grip is moved as close to the model centre as the -16..32 limit allows,
and the hand/GUI transforms are solved so the grip sits in the hand and the GUI icon is centred.
"""
import math
import numpy as np

ATLAS = 'bleach:item/zanpakuto/atlas'
DIAG = -45.0


class Model:
    def __init__(self, name, grip=3.0):
        self.name = name
        self.parts = []      # (x0,y0,z0,x1,y1,z1, mat, tilt)
        self.grip = grip     # y of the grip centre (where the hand holds)

    # -- primitives -------------------------------------------------------------------------
    def box(self, x0, y0, z0, x1, y1, z1, mat, tilt=0.0):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        if x1 - x0 < 1e-3 or y1 - y0 < 1e-3 or z1 - z0 < 1e-3:
            return self
        self.parts.append((x0, y0, z0, x1, y1, z1, mat, tilt))
        return self

    def cbox(self, cx, cy, w, h, d, mat, tilt=0.0, cz=0.0):
        """Box centred on (cx, cy, cz) with width w (x), height h (y), depth d (z)."""
        return self.box(cx - w / 2, cy - h / 2, cz - d / 2, cx + w / 2, cy + h / 2, cz + d / 2, mat, tilt)

    # -- katana parts -----------------------------------------------------------------------
    def pommel(self, y, mat='gold', w=1.5, h=0.6):
        self.cbox(0, y + h / 2, w, h, w, mat)
        return y + h

    def tsuka(self, y, length, wrap, w=1.2, ends='gold'):
        self.cbox(0, y + length / 2, w, length, w, wrap)
        # fuchi collar
        self.cbox(0, y + length - 0.25, w + 0.2, 0.5, w + 0.2, ends)
        self.grip = y + length / 2
        return y + length

    def tsuba(self, y, shape='round', mat='gold', size=3.2, t=0.5):
        if shape == 'round':
            self.cbox(0, y + t / 2, size, t, size * 0.8, mat)
            self.cbox(0, y + t / 2, size * 0.75, t, size, mat)
        elif shape == 'square':
            self.cbox(0, y + t / 2, size, t, size, mat)
        elif shape == 'oval':
            self.cbox(0, y + t / 2, size, t, size * 0.65, mat)
            self.cbox(0, y + t / 2, size * 0.8, t, size * 0.8, mat)
        elif shape == 'cross':        # Hyorinmaru's four-pointed star
            self.cbox(0, y + t / 2, size * 1.4, t, 0.9, mat)
            self.cbox(0, y + t / 2, 0.9, t, size * 1.4, mat)
            self.cbox(0, y + t / 2, size * 0.7, t, size * 0.7, mat, tilt=45)
        elif shape == 'manji':        # Tensa Zangetsu's swastika-like guard
            a = size / 2
            self.cbox(0, y + t / 2, size, t, 0.7, mat)
            self.cbox(0, y + t / 2, 0.7, t, size, mat)
            self.box(a - 0.7, y, 0, a, y + t, a, mat)
            self.box(-a, y, -a, -a + 0.7, y + t, 0, mat)
            self.box(0, y, -a, a, y + t, -a + 0.7, mat)
            self.box(-a, y, a - 0.7, 0, y + t, a, mat)
        elif shape == 'flower':
            for i in range(4):
                self.cbox(0, y + t / 2, size, t, size * 0.45, mat, tilt=i * 45 if i % 2 == 0 else 0)
            self.cbox(0, y + t / 2, size * 0.5, t, size, mat)
        elif shape == 'bar':
            self.cbox(0, y + t / 2, size, t, 1.0, mat)
        return y + t

    def habaki(self, y, mat='gold', w=1.1):
        self.cbox(0, y + 0.4, w, 0.8, w * 0.8, mat)
        return y + 0.8

    def blade(self, y, length, width=1.0, thick=0.35, mat='steel', edge='edge', curve=0.06,
              taper=0.55, tip=2.0, segs=6, back_offset=0.0):
        """A katana-style blade: segments that drift backwards (sori) and taper to a point.
        The edge side is +x."""
        seg_len = (length - tip) / segs
        x_off = back_offset
        top = y
        for i in range(segs):
            f = 1 - (1 - taper) * (i / segs)
            w = width * f
            yy = y + i * seg_len
            # spine + edge strip
            self.box(x_off - w / 2, yy, -thick / 2, x_off + w * 0.15, yy + seg_len, thick / 2, mat)
            self.box(x_off + w * 0.15, yy, -thick / 2.6, x_off + w / 2, yy + seg_len, thick / 2.6, edge)
            x_off -= curve * seg_len * (i + 1) / segs
            top = yy + seg_len
        # kissaki: two shrinking steps
        w = width * taper
        self.box(x_off - w / 2, top, -thick / 2, x_off + w / 2, top + tip * 0.55, thick / 2, edge)
        self.box(x_off - w / 2, top + tip * 0.55, -thick / 3, x_off + w * 0.05, top + tip, thick / 3, edge)
        return top + tip

    def straight(self, y, length, width, thick, mat, edge=None, tip=1.5, taper=1.0, steps=4):
        """A straight double-edged / flat blade."""
        body = length - tip
        for i in range(steps):
            f = 1 - (1 - taper) * (i / steps)
            yy = y + body * i / steps
            self.box(-width * f / 2, yy, -thick / 2, width * f / 2, yy + body / steps, thick / 2, mat)
            if edge:
                self.box(width * f / 2, yy, -thick / 3, width * f / 2 + 0.25, yy + body / steps, thick / 3, edge)
                self.box(-width * f / 2 - 0.25, yy, -thick / 3, -width * f / 2, yy + body / steps, thick / 3, edge)
        w = width * taper
        top = y + body
        for k in range(3):
            ww = w * (1 - (k + 1) / 4)
            self.box(-ww / 2, top + tip * k / 3, -thick / 2, ww / 2, top + tip * (k + 1) / 3, thick / 2, edge or mat)
        return y + length

    def katana(self, wrap='wrap_black', guard='round', guard_mat='gold', blade_mat='steel', edge='edge',
               blade_len=17.0, width=1.0, tsuka_len=5.0, pommel='gold', habaki='gold', size=3.0, curve=0.06):
        y = self.pommel(0, pommel)
        y = self.tsuka(y, tsuka_len, wrap, ends=pommel)
        y = self.tsuba(y, guard, guard_mat, size)
        y = self.habaki(y, habaki)
        return self.blade(y, blade_len, width, mat=blade_mat, edge=edge, curve=curve)

    def chain(self, x, y, n, step=1.1, mat='chain', dx=0.0, dy=-1.0):
        """Chain hanging from (x, y): alternating links in two orientations."""
        for i in range(n):
            cx, cy = x + dx * step * i, y + dy * step * i
            if i % 2 == 0:
                self.cbox(cx, cy, 0.7, 1.0, 0.25, mat)
            else:
                self.cbox(cx, cy, 0.25, 1.0, 0.7, mat)
        return x + dx * step * n, y + dy * step * n

    def ribbon(self, x, y, n, mat='cloth_white', dx=0.35, dy=-1.2, w=0.8):
        for i in range(n):
            self.cbox(x + dx * i * (1 + 0.15 * math.sin(i)), y + dy * i, w, abs(dy) + 0.05, 0.15, mat)

    def petals(self, cx, cy, n, spread, mat='petal', seed=1, size=0.5, rise=1.0):
        rnd = np.random.default_rng(seed)
        for i in range(n):
            px = cx + (rnd.random() - 0.5) * spread
            py = cy + rnd.random() * spread * rise
            pz = (rnd.random() - 0.5) * spread * 0.5
            self.cbox(px, py, size, size * 0.7, 0.12, mat if i % 3 else 'petal_dark',
                      tilt=[0, 22.5, 45, 67.5][i % 4], cz=pz)

    # -- export -----------------------------------------------------------------------------
    def _length(self):
        ys = [p[1] for p in self.parts] + [p[4] for p in self.parts]
        return min(ys), max(ys)

    def export(self, atlas_index):
        lo, hi = self._length()
        L = hi - lo
        # put the grip at the model centre if the -16..32 limit allows
        base = 8 - self.grip
        base = min(base, 31.5 - hi)
        base = max(base, -15.5 - lo)
        O = np.array([8.0, 8.0, 8.0])
        elements = []
        corners = []
        for (x0, y0, z0, x1, y1, z1, mat, tilt) in self.parts:
            angle = DIAG + tilt
            w, h, d = x1 - x0, y1 - y0, z1 - z0
            c = np.array([8 + (x0 + x1) / 2, base + (y0 + y1) / 2, 8 + (z0 + z1) / 2])
            # normalise the angle to -45..45 (swap w/h for quarter turns)
            while angle < -45 - 1e-6:
                angle += 90; w, h = h, w
            while angle > 45 + 1e-6:
                angle -= 90; w, h = h, w
            snapped = round(angle / 22.5) * 22.5
            # global placement: rotate the part centre by DIAG about the model centre
            r = math.radians(DIAG)
            cx, cy = c[0] - 8, c[1] - 8
            gx = cx * math.cos(r) - cy * math.sin(r) + 8
            gy = cx * math.sin(r) + cy * math.cos(r) + 8
            gc = np.array([gx, gy, c[2]])
            fr = gc - np.array([w, h, d]) / 2
            to = gc + np.array([w, h, d]) / 2
            cx_, cy_ = atlas_index[mat]

            def uv(a, b):
                su, sv = min(a, 16) / 16, min(b, 16) / 16
                su, sv = max(su, 0.07), max(sv, 0.07)
                return [round(cx_ + 0.03, 4), round(cy_ + 0.03, 4), round(cx_ + 0.03 + su * 0.94, 4), round(cy_ + 0.03 + sv * 0.94, 4)]
            faces = {
                'north': {'uv': uv(w, h), 'texture': '#atlas'},
                'south': {'uv': uv(w, h), 'texture': '#atlas'},
                'east': {'uv': uv(d, h), 'texture': '#atlas'},
                'west': {'uv': uv(d, h), 'texture': '#atlas'},
                'up': {'uv': uv(w, d), 'texture': '#atlas'},
                'down': {'uv': uv(w, d), 'texture': '#atlas'},
            }
            el = {'from': [round(v, 3) for v in fr], 'to': [round(v, 3) for v in to], 'faces': faces}
            if abs(snapped) > 1e-6:
                el['rotation'] = {'angle': snapped, 'axis': 'z', 'origin': [round(v, 3) for v in gc]}
            elements.append(el)
            # corners for display solving (in final rotated space)
            rr = math.radians(snapped)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    px, py = sx * w / 2, sy * h / 2
                    corners.append((gc[0] + px * math.cos(rr) - py * math.sin(rr),
                                    gc[1] + px * math.sin(rr) + py * math.cos(rr)))
        for e in elements:
            for k in ('from', 'to'):
                for v in e[k]:
                    assert -16 <= v <= 32, (self.name, e)
        corners = np.array(corners)
        mn, mx = corners.min(0), corners.max(0)
        extent = max(mx - mn)
        gui_s = round(min(1.15, 17.0 / extent), 3)
        mid = (mn + mx) / 2 - 8
        gui_t = [round(-mid[0] * gui_s, 3), round(-mid[1] * gui_s, 3), 0]
        # grip position in final model space, relative to the centre
        r = math.radians(DIAG)
        gy = base + self.grip - 8
        g = np.array([-gy * math.sin(r), gy * math.cos(r), 0.0])

        def hand(rot, t0, s):
            R = _rot_xyz(*rot)
            t = np.array(t0) - R @ (g * s)
            t = np.clip(t, -80, 80)
            return {'rotation': rot, 'translation': [round(float(v), 3) for v in t], 'scale': [s, s, s]}
        display = {
            'thirdperson_righthand': hand([0, -90, 55], [0, 4.0, 0.5], 0.85),
            'thirdperson_lefthand': hand([0, 90, -55], [0, 4.0, 0.5], 0.85),
            'firstperson_righthand': hand([0, -90, 25], [1.13, 3.2, 1.13], 0.68),
            'firstperson_lefthand': hand([0, 90, -25], [1.13, 3.2, 1.13], 0.68),
            'ground': {'rotation': [0, 0, 0], 'translation': [0, 2, 0], 'scale': [0.5, 0.5, 0.5]},
            'fixed': {'rotation': [0, 180, 0], 'translation': [-gui_t[0], gui_t[1], 0], 'scale': [gui_s] * 3},
            'gui': {'rotation': [0, 0, 0], 'translation': gui_t, 'scale': [gui_s] * 3},
            'head': {'rotation': [0, 0, -45], 'translation': [0, 12, 0], 'scale': [0.8, 0.8, 0.8]},
        }
        return {
            'textures': {'atlas': ATLAS, 'particle': ATLAS},
            'gui_light': 'front',
            'display': display,
            'elements': elements,
        }


def _rot_xyz(x, y, z):
    x, y, z = map(math.radians, (x, y, z))
    Rx = np.array([[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]])
    Ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    Rz = np.array([[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]])
    return Rx @ Ry @ Rz
