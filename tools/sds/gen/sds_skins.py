"""Default 64x64 skins for Seven Deadly Sins characters, painted from a short spec.

Builds on the Bleach skin painter (face, hair and the casual outfit) and adds this pack's outfits:
knight armour, Meliodas' vest, dresses, robes and cloaks, plus marks for transformations (the demon
mark on the forehead, all-black demon eyes, Escanor's moustache, goddess tattoos). Players can still
replace any skin with the mod's Skins screen.
"""
import kit  # noqa: F401
from skins import paint as bleach_paint, faces, H


def _overlay(s, part, color, face=None, rows=None):
    s.fill(part, color, face=face, rows=rows, noise=0.05)


def _clear(s, part, face, x0, w):
    fx, fy, fw, fh = faces(part)[face]
    for yy in range(fh):
        for xx in range(x0, x0 + w):
            s.px[fx + xx, fy + yy] = (0, 0, 0, 0)


def paint(spec, seed=1):
    spec = dict(spec)
    outfit = spec.pop('outfit', 'casual')
    top = spec.get('top', '#E8E4D8')
    bottom = spec.get('bottom', '#2A2A34')
    base = dict(spec, outfit='casual', top=top, bottom=bottom, sleeve=spec.get('sleeve', '12' if outfit in ('knight', 'robe', 'vest') else '5'))
    img = bleach_paint(base, seed)

    from skins import Skin
    s = Skin(seed + 7)
    s.img = img
    s.px = img.load()

    if outfit == 'knight':         # plate armour: body, arms, legs; trim, belt and pauldrons
        plate, trim = H(spec.get('plate', '#B8BEC8')), H(spec.get('trim', '#6A6E76'))
        _overlay(s, 'jacket', plate)
        s.rect('jacket', 'front', 0, 0, 8, 1, trim); s.rect('jacket', 'front', 3, 1, 2, 9, trim)
        s.rect('jacket', 'front', 0, 9, 8, 1, H('#4A3424'))
        s.rect('jacket', 'back', 0, 9, 8, 1, H('#4A3424'))
        for p in ('rsleeve', 'lsleeve'):
            _overlay(s, p, plate, rows=(0, 4)); _overlay(s, p, trim, rows=(10, 12))
        for p in ('rpants', 'lpants'):
            _overlay(s, p, plate, rows=(0, 7)); _overlay(s, p, trim, rows=(8, 12))
        if spec.get('cape'):
            c = H(spec['cape'])
            _overlay(s, 'jacket', c, face='back')
            s.rect('jacket', 'front', 0, 0, 1, 3, c); s.rect('jacket', 'front', 7, 0, 1, 3, c)
    elif outfit == 'vest':         # shirt with a dark vest over it
        v = H(spec.get('vest', '#1C1C22'))
        _overlay(s, 'jacket', v, face=['back', 'left', 'right', 'top', 'bottom'])
        s.rect('jacket', 'front', 0, 0, 3, 12, v); s.rect('jacket', 'front', 5, 0, 3, 12, v)
        if spec.get('tie'):
            s.rect('body', 'front', 3, 1, 2, 5, H(spec['tie']))
    elif outfit == 'dress':        # one-piece dress with a skirt over the thighs
        d = H(spec.get('dress', top))
        _overlay(s, 'jacket', d)
        for p in ('rpants', 'lpants'):
            _overlay(s, p, d, rows=(0, int(spec.get('skirt', 7))))
        if spec.get('trim'):
            s.rect('jacket', 'front', 0, 7, 8, 1, H(spec['trim']))
    elif outfit == 'robe':         # long robe with a contrasting trim
        r, t = H(spec.get('robe', top)), H(spec.get('trim', '#E8C040'))
        _overlay(s, 'jacket', r)
        s.rect('jacket', 'front', 3, 0, 2, 12, t)
        for p in ('rsleeve', 'lsleeve'):
            _overlay(s, p, r, rows=(0, 11)); _overlay(s, p, t, rows=(10, 11))
        for p in ('rpants', 'lpants'):
            _overlay(s, p, r, rows=(0, 11))
    elif outfit == 'cloak':        # a cloak over the shoulders and back
        c = H(spec.get('cloak', '#3A2A1A'))
        _overlay(s, 'jacket', c, face=['back', 'left', 'right', 'top'])
        s.rect('jacket', 'front', 0, 0, 2, 12, c); s.rect('jacket', 'front', 6, 0, 2, 12, c)
        for p in ('rsleeve', 'lsleeve'):
            _overlay(s, p, c, rows=(0, 5))
    elif outfit == 'bare':         # shirtless
        sk = H(spec.get('skin', '#F2D2B6'))
        s.fill('body', sk)
        for p in ('rarm', 'larm'):
            s.fill(p, sk)
    elif outfit == 'jacket':       # an open jacket over a shirt
        j = H(spec.get('jacket', '#8E1A1A'))
        _overlay(s, 'jacket', j)
        _clear(s, 'jacket', 'front', 3, 2)
        for p in ('rsleeve', 'lsleeve'):
            _overlay(s, p, j, rows=(0, 11))
    elif outfit == 'creature':     # fur / scales all over
        f = H(spec.get('fur', '#8A6A4A'))
        for p in ('body', 'rarm', 'larm', 'rleg', 'lleg'):
            s.fill(p, f)

    # ---- marks
    if spec.get('demon_mark'):     # the demon mark: a dark swirl over the right brow
        m = H('#140A12')
        s.rect('head', 'front', 1, 1, 3, 1, m); s.rect('head', 'front', 2, 2, 2, 1, m); s.rect('head', 'front', 3, 3, 1, 1, m)
    if spec.get('demon_eyes'):     # eyes turned wholly black
        s.rect('head', 'front', 1, 4, 2, 1, H('#0A0A0E')); s.rect('head', 'front', 5, 4, 2, 1, H('#0A0A0E'))
    if spec.get('marks'):          # full-body demon markings
        m = H(spec['marks'])
        for p, f in (('body', 'front'), ('rarm', 'front'), ('larm', 'front'), ('rleg', 'front'), ('lleg', 'front')):
            for k in range(0, 12, 3):
                s.rect(p, f, k % 4, k, 2, 1, m)
    if spec.get('moustache'):
        s.rect('head', 'front', 1, 6, 6, 1, H(spec['moustache'])); s.rect('head', 'front', 3, 5, 2, 1, H(spec['moustache']))
    if spec.get('goddess'):        # the goddess sigil on the right eye
        s.rect('head', 'front', 5, 3, 2, 1, H('#F0C030')); s.rect('head', 'front', 5, 5, 2, 1, H('#F0C030'))
    if spec.get('fairy'):          # fairy wings painted onto the back of the jacket layer
        w = H('#CFF5E8')
        s.rect('jacket', 'back', 0, 1, 3, 6, w); s.rect('jacket', 'back', 5, 1, 3, 6, w)
    if spec.get('horns'):
        h = H(spec['horns'])
        s.rect('hat', 'front', 0, 0, 1, 2, h); s.rect('hat', 'front', 7, 0, 1, 2, h)
        s.rect('hat', 'top', 0, 2, 1, 2, h); s.rect('hat', 'top', 7, 2, 1, 2, h)
    if spec.get('crown'):
        c = H('#E8C040')
        for xx in range(0, 8, 2):
            s.rect('hat', 'front', xx, 0, 1, 2, c)
        s.rect('hat', 'front', 0, 1, 8, 1, c)
        s.rect('hat', 'left', 0, 1, 8, 1, c); s.rect('hat', 'right', 0, 1, 8, 1, c); s.rect('hat', 'back', 0, 1, 8, 1, c)
    if spec.get('helmet'):
        hm = H(spec['helmet'])
        s.fill('hat', hm, face=['top', 'left', 'right', 'back'])
        s.rect('hat', 'front', 0, 0, 8, 3, hm); s.rect('hat', 'front', 0, 5, 8, 3, hm)
        s.rect('hat', 'front', 3, 3, 2, 2, hm)
    return img
