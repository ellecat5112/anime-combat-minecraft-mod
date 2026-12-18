"""Reusable armour parts. All coords are anchor-local (MC model space: y down, -z is front)."""
import copy, math
import numpy as np
from core import C, Cube, shell, PART

def mir(cubes):
    out = []
    for c in cubes:
        d = copy.copy(c); d.f = [-(c.f[0] + c.s[0]), c.f[1], c.f[2]]; d.decal = c.decal; out.append(d)
    return out

def arm_pair(p, cubes_right, **kw):
    p.add('right_arm', cubes_right, **kw); p.add('left_arm', mir(cubes_right), **kw)

def leg_pair(p, cubes_right, **kw):
    p.add('right_leg', cubes_right, **kw); p.add('left_leg', mir(cubes_right), **kw)

# ------------------------------------------------------------ decals
def _rgb(h):
    h = h.lstrip('#'); return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)]) / 255.0

def d_hstripe(col, y0, y1):
    c = _rgb(col)
    def f(reg, face):
        h = reg.shape[0]; reg[int(h * y0):max(int(h * y0) + 1, int(h * y1))] = c
    return f

def d_vstripe(col, x0, x1):
    c = _rgb(col)
    def f(reg, face):
        w = reg.shape[1]; reg[:, int(w * x0):max(int(w * x0) + 1, int(w * x1))] = c
    return f

def d_lacing(col, n=3):
    c = _rgb(col)
    def f(reg, face):
        h, w = reg.shape[:2]
        for i in range(n):
            x = int((i + 0.5) * w / n)
            reg[1:h - 1, x:x + 1] = reg[1:h - 1, x:x + 1] * 0.35 + c * 0.65
    return f

def d_disc(col, cx, cy, r, ring=None):
    c = _rgb(col); rc = _rgb(ring) if ring else None
    def f(reg, face):
        h, w = reg.shape[:2]
        Y, X = np.mgrid[0:h, 0:w]
        dd = np.hypot(X + 0.5 - cx * w, Y + 0.5 - cy * h)
        if rc is not None: reg[dd < r + 1.2] = rc
        reg[dd < r] = c
    return f

def d_cloud(cx, cy, sc):
    red = _rgb('#c0202c'); wht = _rgb('#f2f2f2')
    def f(reg, face):
        h, w = reg.shape[:2]
        Y, X = np.mgrid[0:h, 0:w] + 0.5
        bx, by = cx * w, cy * h
        blobs = [(-1.3, 0.25, 1.0), (0, -0.25, 1.25), (1.3, 0.2, 0.95)]
        inside = np.zeros((h, w), bool); outer = np.zeros((h, w), bool)
        for ox, oy, rr in blobs:
            d = np.hypot(X - (bx + ox * sc), Y - (by + oy * sc))
            inside |= d < rr * sc; outer |= d < rr * sc + 1.1
        flat = Y > by + 0.75 * sc
        inside &= ~flat; outer &= ~(Y > by + 0.75 * sc + 1.1)
        reg[outer] = wht; reg[inside] = red
    return f

def d_spiral(col, cx=0.5, cy=0.5, r=0.4):
    c = _rgb(col)
    def f(reg, face):
        h, w = reg.shape[:2]
        Y, X = np.mgrid[0:h, 0:w] + 0.5
        R = r * min(h, w)
        d = np.hypot(X - cx * w, Y - cy * h); a = np.arctan2(Y - cy * h, X - cx * w)
        spiral = np.abs(((d / R) * 2.2 - (a + np.pi) / (2 * np.pi)) % 1 - 0.5) < 0.17
        reg[(d < R) & spiral] = c
    return f

def d_leaf(col):
    """Engraved leaf-swirl emblem for forehead plates."""
    c = _rgb(col)
    def f(reg, face):
        h, w = reg.shape[:2]
        Y, X = np.mgrid[0:h, 0:w] + 0.5
        cx, cy = w * 0.5, h * 0.55; R = min(h * 0.38, w * 0.2)
        d = np.hypot(X - cx, Y - cy); a = np.arctan2(Y - cy, X - cx)
        ring = (np.abs(d - R) < 0.8) & ~((a > -1.9) & (a < -1.1))
        sp = (np.abs(d - R * 0.45) < 0.7) & (a > -0.5)
        tip = (np.abs(X - cx - R * 0.25) < 0.8) & (Y < cy - R * 0.6) & (Y > cy - R * 1.6)
        reg[ring | sp] = c; reg[tip & (X > cx - R)] = c
        reg[(np.abs(X - cx) < 0.7) & (np.abs(Y - cy) < R * 0.5)] = c
    return f

def d_eyes(col='#151515', mark='#c0202c', y=0.42):
    c = _rgb(col); m = _rgb(mark)
    def f(reg, face):
        h, w = reg.shape[:2]
        ey = int(h * y)
        for ex in (0.28, 0.72):
            x = int(w * ex); reg[ey:ey + 2, x - 2:x + 2] = c
            reg[ey - 3:ey - 2, x - 2:x + 2] = m
        for ex in (0.18, 0.82):  # cheek marks
            x = int(w * ex); reg[int(h * 0.62):int(h * 0.78), x:x + 1] = m
        reg[int(h * 0.8), int(w * 0.45):int(w * 0.55) + 1] = m
    return f

def d_grille(col='#101014'):
    c = _rgb(col)
    def f(reg, face):
        h, w = reg.shape[:2]
        for yy in (0.38, 0.46):
            reg[int(h * yy), int(w * 0.18):int(w * 0.82)] = c
        for i in range(5):
            x = int(w * (0.3 + 0.1 * i)); reg[int(h * 0.58):int(h * 0.8), x] = c
    return f

def d_flamel(col='#16161a'):
    c = _rgb(col)
    def f(reg, face):
        h, w = reg.shape[:2]; cx = w // 2
        reg[int(h * .12):int(h * .78), cx - 1:cx + 1] = c          # staff
        reg[int(h * .25):int(h * .25) + 2, int(w * .3):int(w * .7)] = c   # crossbar
        Y, X = np.mgrid[0:h, 0:w] + 0.5
        crown = (Y > h * .08) & (Y < h * .16) & (np.abs(X - cx) < w * .12)
        snake = np.abs(np.sin((Y / h) * 14) * w * .1 - (X - cx)) < 0.9
        reg[crown] = c; reg[snake & (Y > h * .3) & (Y < h * .72)] = c
        for sx in (-1, 1):
            wing = (np.abs((X - cx) * sx - (h * .25 - Y + h * .12) * 1.2) < 1.0) & (Y < h * .3) & (Y > h * .14)
            reg[wing] = c
    return f

def d_flames(col='#c62b25'):
    c = _rgb(col)
    def f(reg, face):
        h, w = reg.shape[:2]
        Y, X = np.mgrid[0:h, 0:w] + 0.5
        tri = (h - Y) < (h * 0.42) * (1 - np.abs(((X / 5.0) % 1) - 0.5) * 2)
        reg[tri] = c
    return f

def d_grid(col, step=4):
    c = _rgb(col)
    def f(reg, face):
        h, w = reg.shape[:2]
        reg[::step, :] = reg[::step, :] * 0.4 + c * 0.6
        reg[:, ::step] = reg[:, ::step] * 0.4 + c * 0.6
    return f

def d_kanji_fire(col='#c0202c'):
    c = _rgb(col)
    def f(reg, face):
        h, w = reg.shape[:2]; cx = w // 2
        reg[int(h * .15):int(h * .85), cx - 1:cx + 1] = c
        for sx in (-1, 1):
            for i in range(int(h * .35)):
                x = cx + sx * (2 + i // 2); y = int(h * .5) + i
                if 0 <= x < w and y < h: reg[y, x] = c
            x = cx + sx * int(w * .28); reg[int(h * .3):int(h * .45), x:x + 1] = c
    return f

FN = ('north', 'south')

# ------------------------------------------------------------ building blocks
def torso(col, m=0.55, mat='cloth', y0=0, y1=12, **kw):
    return shell('body', m, y0, y1, mat, col, **kw)

def sleeve(col, m=0.55, y1=10, mat='cloth', y0=-2, my=0.4, **kw):
    """Right-arm sleeve (mirror for left)."""
    c = shell('right_arm', m, y0, y1, mat, col, **kw)
    c.f[1] -= my; c.s[1] += my
    return c

def collar_ring(col, y0=-2.5, h=3, m=0.9, t=0.8, mat='cloth', open_front=False, z_front=None):
    x, z, w, d = -4 - m, -2 - m, 8 + 2 * m, 4 + 2 * m
    cs = [C(x, y0, z + d - t, w, h, t, mat, col),   # back
          C(x, y0, z, t, h, d, mat, col), C(x + w - t, y0, z, t, h, d, mat, col)]
    if not open_front: cs.append(C(x, y0, z, w, h, t, mat, col))
    else:
        cs += [C(x, y0, z, 2.6, h, t, mat, col), C(x + w - 2.6, y0, z, 2.6, h, t, mat, col)]
    return cs

def buttons(col, xs, ys, z=-2.9, s=0.7, mat='gold'):
    return [C(x - s / 2, y, z - s / 2, s, s, s, mat, col) for x in xs for y in ys]

def belt(col, y=9, h=1.6, m=0.75, mat='leather', buckle=None):
    cs = [shell('body', m, y, y + h, mat, col)]
    if buckle: cs.append(C(-1.2, y - 0.3, -2 - m - 0.4, 2.4, h + 0.6, 0.5, 'gold', buckle))
    return cs

def lames(x, y, z, w, n, step, h=None, d=0.8, grow=0.15, col='#a02020', mat='plate', front=True, decal=None):
    """Stack of overlapping plates hanging down, each slightly larger/forward."""
    h = h or step + 0.6; cs = []
    for i in range(n):
        g = grow * i
        zz = z - g if front else z
        cs.append(C(x - g, y + i * step, zz, w + 2 * g, h, d, mat, col, decal=decal or []))
    return cs

def pauldron(col, n=4, mat='plate', w=5.6, top=-2.9, step=1.5, depth=5.8, out=-4.3, lace=None):
    """Right shoulder guard: a cap plus hanging lames on the outer side."""
    cs = [C(out, top, -depth / 2, w, 1.2, depth, mat, col)]
    for i in range(n):
        g = 0.25 * i
        cs.append(C(out - g, top + 0.9 + i * step, -depth / 2 - g * 0.5, 1.0, step + 0.6, depth + g,
                    mat, col, decal=[(('west', 'east'), lace)] if lace else []))
    return cs

def skirt_panel(col, y0, length, mat='fold', m=0.65, t=0.6, side=True, back=True, front=True, decal=None, ext=0.0):
    """Coat/robe skirt for the right leg (mirror for left). Hangs from hip (leg-local y0)."""
    x0 = -2 - m - ext; w = 4 + 2 * m + ext
    cs = []
    dec = decal or []
    if front: cs.append(C(x0, y0, -2 - m - t, w, length, t, mat, col, decal=dec))
    if back: cs.append(C(x0, y0, 2 + m, w, length, t, mat, col, decal=dec))
    if side: cs.append(C(x0 - t, y0, -2 - m - t, t, length, 4 + 2 * m + 2 * t, mat, col, decal=dec))
    return cs

def trousers(col, m=0.32, y1=11, mat='cloth', waist=True, y0=-0.2):
    cs = [shell('right_leg', m, y0, y1, mat, col)]
    return cs

def waist(col, m=0.42, y0=9, y1=12.2, mat='cloth'):
    return [shell('body', m, y0, y1, mat, col)]

def boot(col, top=7, m=0.6, sole='#2a2420', toe=True, mat='leather', cuff=None, cuff_h=1.0):
    cs = [shell('right_leg', m, top, 12, mat, col),
          C(-2 - m - 0.1, 11.4, -2 - m - (1.0 if toe else 0.1), 4 + 2 * m + 0.2, 0.8, 4 + 2 * m + (1.1 if toe else 0.2), 'leather', sole)]
    if toe: cs.append(C(-2 - m, 9.6, -2 - m - 0.9, 4 + 2 * m, 1.9, 1.0, mat, col))
    if cuff: cs.append(shell('right_leg', m + 0.3, top - 0.2, top - 0.2 + cuff_h, mat, cuff))
    return cs

def ninja_sandal(col, strap='#20232c', skin_wrap=None, top=8.5):
    cs = [C(-2.6, 11.4, -3.4, 5.2, 0.8, 6.0, 'leather', col),          # sole
          C(-2.45, 9.4, 0.3, 4.9, 2.1, 2.4, 'leather', strap),          # heel cup
          C(-2.45, top, -2.45, 4.9, 9.5 - top + 0.2, 4.9, 'cloth', strap),  # ankle cover
          C(-2.5, 10.6, -2.9, 5.0, 0.9, 1.3, 'leather', strap)]          # toe strap
    if skin_wrap: cs.append(shell('right_leg', 0.4, top - 2.5, top, 'cloth', skin_wrap))
    return cs
