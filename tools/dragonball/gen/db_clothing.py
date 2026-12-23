"""Hand-modelled 3D pieces for the Dragon Ball wiki's clothing pages that have no outfit set in db_gear.build_sets().

Each entry follows the wiki page's description (tools/dragonball/wiki/pages.json): the Scouter sits over the left eye,
Roshi's Turtle Shell is worn on the back on two straps, the Ki-Sealing Handcuffs are big black rings with yellow
sections, the watches are worn on the left wrist, the Four-Star Dragon Ball Hat is Gohan's round cap with the ball on
top, Bulma's Wild Rider Suit has the green harness, the left shoulder pad and the cut-off right trouser leg, and so on.

Coordinates are the tools/armor3d kit's: anchor-local cubes, y down, -z is the front, +x is the wearer's left.
build(title) returns {slot: Piece} or None when the page has no hand model. The first piece keeps the id the page
always had (W.slug(title)), so worn and stored items stay valid; extra pieces of an outfit get their own suffix.
"""
import math

import numpy as np

from core import C, Piece, shell
from parts import (FN, arm_pair, leg_pair, torso, sleeve, collar_ring, belt, boot, trousers, waist, d_hstripe, d_vstripe,
                   d_disc, _rgb, mir)

NS = 'dragonball'
L_FRONT = ('north',)
BACK = ('south',)


# ------------------------------------------------------------------ decals
def d_pinstripes(col, step=3):
    c = _rgb(col)

    def f(reg, face):
        w = reg.shape[1]
        reg[:, 1:w - 1:step] = reg[:, 1:w - 1:step] * 0.4 + c * 0.6
    return f


def d_camo(cols, seed=7, n=14):
    cs = [_rgb(x) for x in cols]

    def f(reg, face):
        h, w = reg.shape[:2]
        rng = np.random.default_rng(seed + h * 31 + w)
        Y, X = np.mgrid[0:h, 0:w] + 0.5
        for i in range(n):
            cx, cy = rng.random() * w, rng.random() * h
            rx, ry = 1.2 + rng.random() * w * 0.22, 1.0 + rng.random() * h * 0.18
            m = ((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2 < 1
            reg[m] = cs[i % len(cs)]
    return f


def d_hexes(line, r=3.2):
    """Turtle shell plates: hexagon outlines."""
    c = _rgb(line)

    def f(reg, face):
        h, w = reg.shape[:2]
        Y, X = np.mgrid[0:h, 0:w] + 0.5
        X = X - w / 2
        Y = Y - h / 2
        # axial hex grid
        q = (X * math.sqrt(3) / 3 - Y / 3) / r
        s = (2 * Y / 3) / r
        cz = -q - s
        rq, rs, rz = np.round(q), np.round(s), np.round(cz)
        dq, ds, dz = np.abs(rq - q), np.abs(rs - s), np.abs(rz - cz)
        fx = np.where((dq > ds) & (dq > dz), -rs - rz, rq)
        fs = np.where((ds > dz) & ~((dq > ds) & (dq > dz)), -fx - rz, rs)
        cxp = r * math.sqrt(3) * (fx + fs / 2)
        cyp = r * 1.5 * fs
        d = np.hypot(X - cxp, Y - cyp)
        reg[d > r * 0.78] = reg[d > r * 0.78] * 0.3 + c * 0.7
    return f


def d_stars(col, n, cx=0.5, cy=0.5):
    """Dragon Ball stars: n small dots."""
    c = _rgb(col)

    def f(reg, face):
        h, w = reg.shape[:2]
        pts = {1: [(0, 0)], 4: [(-0.18, -0.18), (0.18, -0.18), (-0.18, 0.18), (0.18, 0.18)]}[n]
        for dx, dy in pts:
            x, y = int((cx + dx) * w), int((cy + dy) * h)
            reg[max(0, y):y + 1, max(0, x):x + 1] = c
    return f


def d_number(col, digits):
    """Two-digit shirt number on the back, 3x5 pixel font."""
    font = {'0': '111101101101111', '7': '111001010010010', '1': '010110010010111', '6': '111100111101111', '3': '111001111001111'}
    c = _rgb(col)

    def f(reg, face):
        h, w = reg.shape[:2]
        tot = len(digits) * 4 - 1
        x0, y0 = (w - tot) // 2, max(1, h // 5)
        for i, ch in enumerate(digits):
            bits = font[ch]
            for k, b in enumerate(bits):
                if b == '1':
                    y, x = y0 + k // 3, x0 + i * 4 + k % 3
                    if face == 'south':  # the back face is read from behind: mirror it so the number is the right way round
                        x = w - 1 - x
                    if 0 <= y < h and 0 <= x < w:
                        reg[y, x] = c
    return f


def d_letters(col, y=0.4):
    """A short lettering line (patches, logos) as a dotted bar."""
    c = _rgb(col)

    def f(reg, face):
        h, w = reg.shape[:2]
        yy = int(h * y)
        for x in range(1, w - 1):
            if x % 2 == 1:
                reg[yy, x] = c
    return f


# ------------------------------------------------------------------ shared pieces
def wrist_device(p, band, face, glow=None, button=None, both=False, size=1.0):
    """A watch-like device on the left wrist (outer side faces +x)."""
    cs = [shell('right_arm', 0.35, 6.6, 8.2, 'leather', band),
          C(-3.75, 6.2 - 0.2 * size, -1.4 * size, 0.6, 2.4 * size, 2.8 * size, 'metal', face)]
    if glow:
        cs.append(C(-3.95, 6.6, -0.9 * size, 0.25, 1.6 * size, 1.8 * size, 'glow', glow))
    if button:
        cs.append(C(-3.7, 5.7 - 0.2 * size, -0.4, 0.5, 0.6, 0.8, 'plate', button))
    p.add('left_arm', mir(cs))
    if both:
        p.add('right_arm', cs)


def gloves(p, col, top=7.4, m=0.45, mat='leather'):
    arm_pair(p, [shell('right_arm', m, top, 10.15, mat, col)])


# ------------------------------------------------------------------ builders
def scouter(pid):
    p = Piece(NS, pid, 'helmet')
    p.add('head', [C(4.0, -5.6, -1.4, 0.9, 3.6, 2.8, 'plate', '#F2F0E8'),            # ear piece
                   C(4.35, -4.9, -0.8, 0.5, 2.2, 1.6, 'metal', '#B8BCC8'),
                   C(4.1, -6.5, -5.0, 0.7, 0.8, 4.2, 'plate', '#F2F0E8'),            # arm to the eye
                   C(0.6, -7.0, -5.15, 3.9, 0.5, 0.6, 'plate', '#F2F0E8'),           # lens frame
                   C(0.8, -6.6, -5.0, 3.4, 2.6, 0.25, 'glow', '#3CE070'),            # green lens over the left eye
                   C(4.2, -7.6, -0.4, 0.4, 2.2, 0.4, 'metal', '#B8BCC8')])           # antenna
    return {'helmet': p}


def sunglasses(pid):
    p = Piece(NS, pid, 'helmet')
    lens = '#26222E'
    cs = [C(-3.8, -5.6, -4.6, 3.0, 1.8, 0.35, 'glow', lens), C(-4.0, -5.8, -4.55, 3.4, 0.35, 0.4, 'metal', '#141418'),
          C(-4.45, -5.6, -4.5, 0.35, 0.45, 5.4, 'metal', '#141418')]                 # right lens, rim, temple arm
    p.add('head', cs + mir(cs) + [C(-0.8, -5.4, -4.6, 1.6, 0.4, 0.35, 'metal', '#141418')])
    return {'helmet': p}


def four_star_hat(pid):
    p = Piece(NS, pid, 'helmet')
    p.add('head', [C(-4.5, -9.2, -4.5, 9.0, 2.9, 9.0, 'cloth', '#D8482A'),          # round cap
                   C(-4.7, -6.6, -4.7, 9.4, 0.8, 9.4, 'cloth', '#B83420'),          # band
                   C(-3.6, -9.9, -3.6, 7.2, 0.8, 7.2, 'cloth', '#D8482A'),
                   C(-1.5, -12.6, -1.5, 3.0, 2.8, 3.0, 'glow', '#F8A020',
                     decal=[(('north', 'south', 'east', 'west'), d_stars('#D02018', 4))])])  # the Four-Star Ball
    return {'helmet': p}


def sacred_crown(pid):
    p = Piece(NS, pid, 'helmet')
    cs = [C(-4.5, -9.0, -4.5, 9.0, 1.6, 9.0, 'gold', '#E8C040')]
    for x in (-3.6, -1.0, 1.6):
        cs.append(C(x - 0.1, -11.2, -4.6, 1.2, 2.4, 0.6, 'gold', '#F0D060'))
    for z in (-1.0, 2.0):
        cs += [C(-4.6, -10.6, z, 0.6, 1.8, 1.0, 'gold', '#F0D060'), C(4.0, -10.6, z, 0.6, 1.8, 1.0, 'gold', '#F0D060')]
    cs.append(C(-0.7, -8.8, -4.85, 1.4, 1.2, 0.4, 'glow', '#E02040'))
    p.add('head', cs)
    return {'helmet': p}


def brolys_ring(pid):
    """Paragus' control crown: a gold circlet with a green jewel, worn on Broly's brow (Z films)."""
    p = Piece(NS, pid, 'helmet')
    p.add('head', [C(-4.5, -7.6, -4.5, 9.0, 1.3, 9.0, 'gold', '#E8C040'),
                   C(-1.6, -8.6, -4.85, 3.2, 2.4, 0.5, 'gold', '#F0D060'),
                   C(-0.9, -8.1, -5.1, 1.8, 1.5, 0.3, 'glow', '#30D070'),
                   C(-4.75, -8.2, -2.2, 0.4, 2.0, 2.4, 'gold', '#F0D060'), C(4.35, -8.2, -2.2, 0.4, 2.0, 2.4, 'gold', '#F0D060')])
    return {'helmet': p}


def neck_collar(pid, slot, col, light, mat='metal', studs=None):
    p = Piece(NS, pid, slot)
    cs = [C(-3.0, -1.6, -2.7, 6.0, 1.8, 5.4, mat, col), C(-0.8, -1.4, -3.0, 1.6, 1.2, 0.4, 'glow', light)]
    if studs:
        cs += [C(-2.6, -1.2, -2.95, 0.6, 0.8, 0.3, 'metal', studs), C(2.0, -1.2, -2.95, 0.6, 0.8, 0.3, 'metal', studs)]
    p.add('body', cs)
    return p


def turtle_shell(pid):
    p = Piece(NS, pid, 'chestplate')
    shell_col, rim, strap = '#3E8A3A', '#D8C070', '#7A4A24'
    p.add('body', [C(-4.8, -0.2, 2.15, 9.6, 11.2, 1.4, 'plate', rim),                 # rim
                   C(-4.2, 0.4, 3.4, 8.4, 10.0, 1.2, 'plate', shell_col, decal=[(BACK, d_hexes('#24521F', 2.6))]),
                   C(-3.2, 1.4, 4.5, 6.4, 8.0, 0.9, 'plate', shell_col, decal=[(BACK, d_hexes('#24521F', 2.4))]),
                   C(-2.0, 2.8, 5.3, 4.0, 5.2, 0.6, 'plate', '#4A9A44', decal=[(BACK, d_hexes('#24521F', 2.0))])])
    for sx in (-1, 1):  # straps over the shoulders and under the arms
        x = -3.4 if sx < 0 else 2.2
        p.add('body', [C(x, -0.35, -2.45, 1.2, 0.45, 4.7, 'leather', strap), C(x, -0.3, -2.45, 1.2, 6.2, 0.4, 'leather', strap),
                       C(-4.45 if sx < 0 else 4.05, 5.4, -2.45, 0.4, 0.9, 4.7, 'leather', strap)])
    return {'chestplate': p}


def ki_handcuffs(pid):
    p = Piece(NS, pid, 'chestplate')
    arm_pair(p, [shell('right_arm', 1.1, 6.0, 9.2, 'metal', '#1C1C22', decal=[(('north', 'south', 'west', 'east'), d_hstripe('#E8C030', 0.38, 0.62))]),
                 C(-4.3, 6.6, -0.8, 0.4, 2.0, 1.6, 'glow', '#F0D040')])
    return {'chestplate': p}


def watch(pid, band, face, glow, button, both=False, size=1.0):
    p = Piece(NS, pid, 'chestplate')
    wrist_device(p, band, face, glow, button, both, size)
    return {'chestplate': p}


def bunny_costume(pid):
    p = Piece(NS, pid, 'chestplate')
    blk = '#18161C'
    p.add('body', [torso(blk, 0.4, y0=2.6, mat='flat'), shell('body', 0.5, 10.2, 12.4, 'flat', blk),
                   C(-2.2, -0.9, -2.5, 4.4, 1.0, 0.4, 'cloth', '#F4F2EA'),            # white collar
                   C(-1.4, -0.3, -2.8, 2.8, 1.2, 0.5, 'cloth', '#C82030'),            # bow tie
                   C(-1.1, 9.8, 2.2, 2.2, 2.0, 1.6, 'wool', '#F4F2EA')])              # tail
    arm_pair(p, [shell('right_arm', 0.45, 7.4, 9.0, 'cloth', '#F4F2EA'), C(-3.5, 7.2, -0.6, 0.5, 0.6, 1.2, 'gold', '#E8C040')])
    for x in (-2.6, 1.1):
        p.add('head', [C(x, -13.6, -0.8, 1.5, 5.4, 0.8, 'flat', blk), C(x + 0.35, -13.0, -0.95, 0.8, 4.2, 0.2, 'flat', '#E890A8')],
              pivot=(x + 0.75, -8.2, -0.4), rot=[0, 0, -8 if x < 0 else 8])
    p.add('head', [shell('head', 0.25, -8.4, -7.6, 'flat', blk)])
    return {'chestplate': p}


def camo_bikini(pid):
    legs = Piece(NS, pid, 'leggings')
    camo = d_camo(['#5A6A2A', '#3A3A22', '#8A7A4A'])
    legs.add('body', [C(-4.35, 2.2, -2.35, 8.7, 2.6, 4.7, 'cloth', '#7A8A44', decal=[(('north', 'south', 'west', 'east'), camo)]),
                      shell('body', 0.45, 10.0, 12.3, 'cloth', '#3E6A9A')] + belt('#5A4024', 10.0, 0.8, 0.6, 'leather'))
    leg_pair(legs, [shell('right_leg', 0.4, -0.2, 2.6, 'cloth', '#3E6A9A', decal=[(('north',), d_hstripe('#6A8ABA', 0.85, 1.0))])])
    legs.add('right_leg', [C(-2.9, 1.0, -1.4, 0.8, 2.6, 2.8, 'leather', '#4A5A2A'), C(-3.0, 1.6, -0.9, 0.3, 1.4, 1.8, 'leather', '#3A4422')])  # pouch
    legs.add('left_leg', [C(2.1, 0.6, -0.5, 0.6, 5.0, 1.2, 'leather', '#3A2A1E'), C(2.15, -0.4, -0.35, 0.5, 1.2, 0.9, 'metal', '#5A5A60'),
                          shell('right_leg', 0.45, 1.6, 2.2, 'leather', '#3A2A1E')])  # combat knife strapped to the left leg
    arm_pair(legs, [shell('right_arm', 0.42, 7.0, 10.15, 'leather', '#E8C040')])      # yellow gloves
    return {'leggings': legs}


def cosmic_suit(pid):
    """Mecha Frieza: Bio Suit plates rebuilt in metal."""
    p = Piece(NS, pid, 'chestplate')
    st, dk, dome = '#B8BCC8', '#6A6E7A', '#7A3AA8'
    p.add('body', [torso(st, 0.45, mat='metal', decal=[(FN, d_hstripe(dk, 0.48, 0.52)), (FN, d_vstripe(dk, 0.48, 0.52))]),
                   C(-3.2, 0.8, -2.95, 6.4, 4.4, 0.5, 'metal', '#D0D4E0'),
                   C(-1.0, 1.8, -3.35, 2.0, 2.0, 0.5, 'glow', '#B060E0'),
                   C(-4.4, 7.8, -2.5, 8.8, 1.0, 5.0, 'metal', dk)])
    arm_pair(p, [C(-4.0, -2.9, -2.6, 5.0, 3.0, 5.2, 'metal', st), C(-3.4, -3.5, -1.8, 3.6, 0.8, 3.6, 'metal', dome),
                 shell('right_arm', 0.45, 1.0, 10.1, 'metal', st, decal=[(('west', 'north'), d_hstripe(dk, 0.45, 0.5))])])
    p.add('head', [C(-4.4, -8.6, -4.4, 8.8, 2.2, 8.8, 'metal', st), C(-2.2, -9.4, -2.2, 4.4, 1.0, 4.4, 'metal', dome),
                   C(-4.4, -2.0, -4.5, 8.8, 2.2, 1.0, 'metal', st), C(-4.45, -6.4, -1.0, 0.5, 4.6, 5.4, 'metal', st)])
    return {'chestplate': p}


def bio_suit(pid):
    """Frieza's first-form Bio Suit: white plates with purple domes on the shoulders and chest."""
    p = Piece(NS, pid, 'chestplate')
    wh, dome, blk = '#F2F0EA', '#7A2A9A', '#2A2430'
    p.add('body', [torso(wh, 0.45, mat='plate'), C(-1.4, 2.0, -2.9, 2.8, 2.6, 0.5, 'gold', dome),
                   C(-3.6, 0.0, -2.95, 7.2, 1.0, 0.5, 'plate', blk), shell('body', 0.55, 8.6, 12.2, 'plate', blk),
                   C(-0.6, 9.8, 2.2, 1.2, 1.2, 3.2, 'plate', wh)])                     # tail root
    p.add('body', [C(-0.6, 9.8, 5.0, 1.2, 9.0, 1.2, 'plate', wh)], pivot=(0, 10.4, 5.6), anim='sway', amp=0.5)
    arm_pair(p, [C(-4.3, -3.2, -2.7, 5.4, 3.0, 5.4, 'plate', blk), C(-3.8, -4.2, -2.0, 4.4, 1.2, 4.0, 'gold', dome),
                 shell('right_arm', 0.42, 6.0, 10.1, 'plate', wh)])
    return {'chestplate': p}


def control_mechanism(pid):
    return {'chestplate': neck_collar(pid, 'chestplate', '#3A3E48', '#40E070', studs='#8A8E98')}


def magic_collar(pid):
    return {'helmet': neck_collar(pid, 'helmet', '#9AA0B0', '#E03040', mat='metal', studs='#D0D4E0')}


def keikogi(pid):
    p = Piece(NS, pid, 'chestplate')
    wh, blk = '#F4F2EA', '#1C1C22'
    p.add('body', [torso(wh, 0.55, mat='fold'), C(-2.8, -0.2, -2.8, 2.4, 5.6, 0.35, 'fold', '#E4E0D4'),
                   C(0.2, -0.2, -2.85, 2.6, 6.2, 0.4, 'fold', '#E4E0D4')] + belt(blk, 8.4, 1.4, 0.8, 'cloth'))
    p.add('body', [C(-2.8, 9.5, -3.1, 1.0, 3.8, 0.4, 'cloth', blk), C(-1.6, 9.5, -3.1, 1.0, 3.2, 0.4, 'cloth', blk)], anim='sway', amp=0.3,
          pivot=(-2.2, 9.5, -3.1))
    arm_pair(p, [sleeve(wh, 0.6, 5.0, mat='fold')])
    pants = Piece(NS, pid + '_hakama', 'leggings')
    pants.add('body', waist(wh))
    leg_pair(pants, trousers(wh, 0.55, 10.4, mat='fold'))
    return {'chestplate': p, 'leggings': pants}


def ninja_suit(pid):
    p = Piece(NS, pid, 'chestplate')
    pu, wrap = '#4A2A6A', '#2A1E3A'
    p.add('body', [torso(pu, 0.5), C(-2.6, -0.3, -2.75, 5.2, 4.0, 0.3, 'cloth', '#3A2058')] + belt(wrap, 8.2, 1.8, 0.75, 'cloth'))
    p.add('body', [C(1.4, 9.4, -2.9, 1.4, 4.0, 0.4, 'fold', wrap)], anim='sway', amp=0.35, pivot=(1.4, 9.4, -2.9))
    arm_pair(p, [sleeve(pu, 0.5, 6.0), shell('right_arm', 0.6, 5.6, 10.1, 'cloth', wrap, decal=[(('north', 'west', 'south', 'east'), d_hstripe('#1A1226', 0.45, 0.55))])])
    hood = Piece(NS, pid + '_hood', 'helmet')
    hood.add('head', [shell('head', 0.45, -8.4, 0.3, 'cloth', pu, mz=0.45), C(-4.45, -4.2, -4.5, 8.9, 4.4, 0.5, 'cloth', pu)])
    hood.add('head', [C(-0.6, -6.4, 4.2, 1.2, 4.0, 0.4, 'fold', pu)], anim='sway', amp=0.4, pivot=(0, -6.4, 4.3))
    pants = Piece(NS, pid + '_pants', 'leggings')
    pants.add('body', waist(pu))
    leg_pair(pants, trousers(pu, 0.45, 11) + [shell('right_leg', 0.6, 6.0, 9.6, 'cloth', wrap)])
    return {'helmet': hood, 'chestplate': p, 'leggings': pants}


def panties(pid):
    p = Piece(NS, pid, 'leggings')
    p.add('body', [shell('body', 0.4, 10.4, 12.3, 'cloth', '#F4F2F0')])
    leg_pair(p, [shell('right_leg', 0.38, -0.2, 1.6, 'cloth', '#F4F2F0', decal=[(('north', 'south', 'west', 'east'), d_hstripe('#E8A0B0', 0.75, 1.0))])])
    return {'leggings': p}


def pilot_suit(pid):
    """Xenoverse pilot suit, default colours: gold-orange, black, silver accents, brown belt, silver boots."""
    gold, blk, sil = '#E89A2A', '#1E1E24', '#C8CCD4'
    p = Piece(NS, pid, 'chestplate')
    p.add('body', [torso(gold, 0.5), C(-1.8, -0.2, -2.8, 3.6, 7.0, 0.35, 'cloth', blk),
                   C(-4.4, -0.1, -2.5, 8.8, 1.0, 5.0, 'metal', sil)] + collar_ring(blk, -1.4, 1.4, m=0.75, t=0.4) +
          belt('#6A4024', 8.6, 1.4, 0.75, 'leather', buckle=sil))
    arm_pair(p, [sleeve(gold, 0.5, 6.4), C(-3.8, -2.6, -2.5, 3.6, 2.2, 5.0, 'metal', sil),
                 shell('right_arm', 0.55, 6.4, 10.15, 'leather', blk)])
    pants = Piece(NS, pid + '_pants', 'leggings')
    pants.add('body', waist(blk))
    leg_pair(pants, trousers(blk, 0.4, 11) + [C(-2.5, 3.6, -2.5, 5.0, 1.0, 5.0, 'metal', sil)])
    boots = Piece(NS, pid + '_boots', 'boots')
    leg_pair(boots, boot(sil, 7.4, sole='#141418', mat='metal'))
    return {'chestplate': p, 'leggings': pants, 'boots': boots}


def restraint_jacket(pid):
    """Fu's power-sealing straitjacket: white, Fu's mark on the chest, black straps."""
    p = Piece(NS, pid, 'chestplate')
    wh, strap = '#F0EEEA', '#1C1C22'
    p.add('body', [torso(wh, 0.55, mat='fold'), C(-1.6, 1.4, -2.85, 3.2, 3.2, 0.3, 'flat', '#F0EEEA',
                                                    decal=[(L_FRONT, d_disc('#7A2AB0', 0.5, 0.5, 1.6, ring='#2A1A3A'))]),
                   shell('body', 0.75, 5.4, 6.4, 'leather', strap), shell('body', 0.75, 9.0, 10.0, 'leather', strap),
                   C(-0.6, 5.2, -3.05, 1.2, 1.4, 0.4, 'metal', '#B8BCC8'), C(-0.6, 8.8, -3.05, 1.2, 1.4, 0.4, 'metal', '#B8BCC8')])
    arm_pair(p, [sleeve(wh, 0.6, 10.3, mat='fold'), shell('right_arm', 0.8, 3.0, 3.9, 'leather', strap),
                 shell('right_arm', 0.8, 7.4, 8.3, 'leather', strap)])
    return {'chestplate': p}


def wedding_dress(pid):
    """Chi-Chi's heirloom wedding dress: white bodice, puffed sleeves, a long flared skirt and a veil."""
    p = Piece(NS, pid, 'chestplate')
    wh, lace = '#F6F4F0', '#E8E2D8'
    p.add('body', [torso(wh, 0.45, y0=0, y1=9.0, mat='cloth'), C(-3.8, -0.4, -2.5, 7.6, 0.8, 5.0, 'cloth', lace),
                   C(-4.6, 8.2, -2.6, 9.2, 4.8, 5.2, 'fold', wh), C(-5.2, 12.6, -3.2, 10.4, 5.0, 6.4, 'fold', wh),
                   C(-5.8, 17.2, -3.8, 11.6, 6.4, 7.6, 'fold', wh, decal=[(('north', 'south', 'west', 'east'), d_hstripe(lace, 0.85, 1.0))])])
    arm_pair(p, [C(-3.8, -2.6, -2.8, 5.2, 3.6, 5.6, 'fold', wh), shell('right_arm', 0.35, 1.0, 9.6, 'cloth', lace)])
    p.add('head', [shell('head', 0.35, -8.6, -7.4, 'cloth', lace)])
    p.add('head', [C(-4.0, 0, 0, 8.0, 12.0, 0.3, 'fold', '#FAFAF8')], pivot=(0, -7.6, 4.5), anim='sway', amp=0.45)
    return {'chestplate': p}


def wild_rider(pid):
    """Bulma's Wild Rider Suit (manga cover / Romantic Ageru Yo)."""
    p = Piece(NS, pid, 'chestplate')
    tee, harness, pad = '#F4F2EE', '#3E7A3A', '#C83A2A'
    p.add('body', [torso(tee, 0.45), shell('body', 0.75, 5.0, 6.4, 'leather', harness),
                   C(-3.2, -0.35, -2.6, 1.3, 5.6, 0.4, 'leather', harness), C(1.9, -0.35, -2.6, 1.3, 5.6, 0.4, 'leather', harness),
                   C(-3.2, -0.35, 2.2, 1.3, 5.6, 0.4, 'leather', harness), C(1.9, -0.35, 2.2, 1.3, 5.6, 0.4, 'leather', harness),
                   C(-0.7, 5.0, -2.9, 1.4, 1.4, 0.4, 'metal', '#C8CCD4')])
    p.add('left_arm', [C(-1.2, -2.8, -2.7, 4.8, 3.2, 5.4, 'plate', pad, decal=[(('east',), d_letters('#F4F2EE', 0.5))])])  # BULMA pad
    arm_pair(p, [sleeve(tee, 0.45, 1.6), shell('right_arm', 0.6, 3.4, 5.2, 'plate', '#2A2A30'), shell('right_arm', 0.45, 7.6, 10.15, 'leather', '#8A5A2A')])
    p.add('head', [shell('head', 0.4, -7.8, -6.8, 'leather', '#3A2A20'), C(-3.6, -7.0, -4.75, 3.0, 1.8, 0.6, 'glow', '#E0A040'),
                   C(0.6, -7.0, -4.75, 3.0, 1.8, 0.6, 'glow', '#E0A040')])          # goggles on the brow
    pants = Piece(NS, pid + '_pants', 'leggings')
    pants.add('body', waist('#5A6A8A'))
    pants.add('right_leg', [shell('right_leg', 0.4, -0.2, 2.6, 'cloth', '#5A6A8A')])     # right leg cut off
    pants.add('left_leg', [shell('right_leg', 0.4, -0.2, 11.0, 'cloth', '#5A6A8A'), C(2.2, 1.2, -1.4, 0.8, 2.6, 2.8, 'leather', harness)])
    boots = Piece(NS, pid + '_boots', 'boots')
    leg_pair(boots, boot('#E8E4DA', 6.6, sole='#2A2420', cuff='#3A3A40', cuff_h=0.8))
    return {'chestplate': p, 'leggings': pants, 'boots': boots}


def baseball(pid):
    """Team Universe 7's uniform from the Universe 6 vs 7 baseball game: pinstripes, a number on the back, a cap."""
    wh, navy = '#F4F2EE', '#24305A'
    p = Piece(NS, pid, 'chestplate')
    p.add('body', [torso(wh, 0.5, decal=[(('north', 'west', 'east'), d_pinstripes('#8A9AC8')), (BACK, d_number(navy, '07'))]),
                   C(-0.4, -0.2, -2.8, 0.8, 8.6, 0.35, 'cloth', navy)] + collar_ring(navy, -0.9, 0.9, m=0.6, t=0.35) +
          belt(navy, 8.8, 1.2, 0.65, 'leather'))
    arm_pair(p, [sleeve(wh, 0.5, 3.2, decal=[(('west', 'north', 'south'), d_hstripe(navy, 0.82, 1.0))]), shell('right_arm', 0.38, 3.2, 8.0, 'cloth', navy)])
    cap = Piece(NS, pid + '_cap', 'helmet')
    cap.add('head', [shell('head', 0.45, -8.7, -5.8, 'cloth', navy), C(-3.8, -6.2, -7.8, 7.6, 0.5, 3.6, 'cloth', navy),
                     C(-1.2, -8.1, -4.6, 2.4, 1.6, 0.3, 'flat', wh)])
    pants = Piece(NS, pid + '_pants', 'leggings')
    pants.add('body', waist(wh))
    leg_pair(pants, [shell('right_leg', 0.45, -0.2, 8.0, 'cloth', wh, decal=[(('west',), d_vstripe(navy, 0.4, 0.6))]),
                     shell('right_leg', 0.4, 8.0, 11.0, 'cloth', navy)])
    return {'helmet': cap, 'chestplate': p, 'leggings': pants}


HAND = {
    'Scouter': scouter,
    'Sunglasses': sunglasses,
    'Four-Star Dragon Ball Hat': four_star_hat,
    'Sacred Crown': sacred_crown,
    "Broly's Ring": brolys_ring,
    'Broly Control Mechanism': control_mechanism,
    'Magic Collar': magic_collar,
    'Turtle Shell': turtle_shell,
    'Ki-Sealing Handcuff': ki_handcuffs,
    'Great Saiyaman Watch': lambda pid: watch(pid, '#1C1C22', '#C8CCD4', '#E03040', '#F0C030'),
    'Saiyaman X Watch': lambda pid: watch(pid, '#C82030', '#1C1C22', '#40C0F0', '#F4F2EA'),
    'Hero Switch': lambda pid: watch(pid, '#1E2A5A', '#2A2A30', '#40E0F8', '#E8C040', size=1.25),
    'Micro Band': lambda pid: watch(pid, '#3A6AC8', '#F4F2EA', '#2A4AB0', '#D02030'),
    'Bunny Costume': bunny_costume,
    'Camo Bikini': camo_bikini,
    'Cosmic Suit': cosmic_suit,
    'Bio Suit': bio_suit,
    'Gi': keikogi,
    'Ninja Suit': ninja_suit,
    'Panties': panties,
    'Pilot Suit': pilot_suit,
    'Restraint Jacket': restraint_jacket,
    'Wedding Dress': wedding_dress,
    'Wild Rider Suit': wild_rider,
    'Baseball Uniform': baseball,
}


def build(title, pid):
    fn = HAND.get(title)
    return fn(pid) if fn else None
