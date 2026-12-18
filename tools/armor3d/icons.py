import json, math, sys, glob, numpy as np
from PIL import Image
def rot(p, rx, ry):
    x, y, z = p; a = math.radians(ry)
    x, z = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
    b = math.radians(rx)
    y, z = y * math.cos(b) - z * math.sin(b), y * math.sin(b) + z * math.cos(b)
    return np.array([x, y, z])
def elrot(p, e):
    r = e.get('rotation')
    if not r: return p
    o = np.array(r['origin']); q = np.array(p) - o; a = math.radians(r['angle'])
    c, s = math.cos(a), math.sin(a)
    if r['axis'] == 'x': q = np.array([q[0], q[1] * c - q[2] * s, q[1] * s + q[2] * c])
    if r['axis'] == 'y': q = np.array([q[0] * c + q[2] * s, q[1], -q[0] * s + q[2] * c])
    if r['axis'] == 'z': q = np.array([q[0] * c - q[1] * s, q[0] * s + q[1] * c, q[2]])
    return q + o
def icon(model, tex, size=160):
    tex = np.asarray(tex).astype(float) / 255; TW = tex.shape[1]; TH = tex.shape[0]
    img = np.zeros((size, size, 4)); zb = np.full((size, size), -1e9)
    g = model['display']['gui']; rx, ry, _ = g['rotation']; sc = g['scale'][0] * size / 16
    for e in model['elements']:
        (x0, y0, z0), (x1, y1, z1) = e['from'], e['to']
        F = {'north': ((x1, y1, z0), (x0, y1, z0), (x1, y0, z0)), 'south': ((x0, y1, z1), (x1, y1, z1), (x0, y0, z1)),
             'east': ((x1, y1, z1), (x1, y1, z0), (x1, y0, z1)), 'west': ((x0, y1, z0), (x0, y1, z1), (x0, y0, z0)),
             'up': ((x0, y1, z0), (x1, y1, z0), (x0, y1, z1)), 'down': ((x0, y0, z1), (x1, y0, z1), (x0, y0, z0))}
        shade = {'north': .8, 'south': .8, 'east': .6, 'west': .6, 'up': 1, 'down': .5}
        for fn, f in e['faces'].items():
            u1, v1, u2, v2 = [t * TW / 16 for t in f['uv']]
            P = [rot(elrot(np.array(c, float), e) - 8, rx, ry) for c in F[fn]]
            S = [np.array([size / 2 + p[0] * sc, size / 2 - p[1] * sc, p[2]]) for p in P]
            A, B, C = S; e1 = B[:2] - A[:2]; e2 = C[:2] - A[:2]
            det = e1[0] * e2[1] - e1[1] * e2[0]
            if abs(det) < 1e-6: continue
            D = B + C - A; xs = [A[0], B[0], C[0], D[0]]; ys = [A[1], B[1], C[1], D[1]]
            X0, X1 = max(0, int(min(xs))), min(size - 1, int(max(xs)) + 1); Y0, Y1 = max(0, int(min(ys))), min(size - 1, int(max(ys)) + 1)
            if X0 > X1 or Y0 > Y1: continue
            X, Y = np.meshgrid(np.arange(X0, X1 + 1) + .5, np.arange(Y0, Y1 + 1) + .5)
            px, py = X - A[0], Y - A[1]
            s = (px * e2[1] - py * e2[0]) / det; t = (e1[0] * py - e1[1] * px) / det
            m = (s >= 0) & (s < 1) & (t >= 0) & (t < 1)
            z = A[2] + s * (B[2] - A[2]) + t * (C[2] - A[2])
            u = np.clip((u1 + s * (u2 - u1)).astype(int), 0, TW - 1); v = np.clip((v1 + t * (v2 - v1)).astype(int), 0, TH - 1)
            col = tex[v, u]; m &= col[..., 3] > .5; sub = zb[Y0:Y1 + 1, X0:X1 + 1]; m &= z > sub
            reg = img[Y0:Y1 + 1, X0:X1 + 1]; reg[m, :3] = col[m, :3] * shade[fn]; reg[m, 3] = 1; sub[m] = z[m]
    return Image.fromarray((img * 255).astype(np.uint8), 'RGBA')
if __name__ == '__main__':
    root = sys.argv[1]; files = sorted(glob.glob(f'{root}/assets/*/models/item/armor/*.json'))
    n = len(files); cols = 12; sheet = Image.new('RGBA', (cols * 150, ((n + cols - 1) // cols) * 150), (139, 139, 139, 255))
    for i, f in enumerate(files):
        m = json.load(open(f)); ns = f.split('/assets/')[1].split('/')[0]; tid = m['textures']['0'].split(':')[1]
        t = Image.open(f'{root}/assets/{ns}/textures/{tid}.png').convert('RGBA')
        im = icon(m, t, 150); sheet.alpha_composite(im, ((i % cols) * 150, (i // cols) * 150))
    sheet.save('/tmp/icons.png'); print(n)
