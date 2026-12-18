"""Default 64x64 skins for Code Geass characters, painted from a short spec.

Builds on the Bleach skin painter (face, hair, eyes and the casual base) and adds this pack's
outfits: Ashford Academy and Britannian military uniforms (jacket, trim, buttons, epaulettes),
the Black Knights uniform, Zero's costume and mask, pilot suits, Knights of the Round capes,
imperial robes, C.C.'s straitjacket and the Chinese Federation / Japanese gowns. `geass` paints
the red bird sigil into one eye (or both, for a runaway Geass). Players can still replace any
skin with the mod's Skins screen.

Spec keys: outfit, top, bottom, jacket, trim, cape, collar, sleeve, hair, style, eyes, skin,
geass ('left' / 'right' / 'both'), glasses, visor, mask ('zero'), headband, hat, gloves.
"""
import kit  # noqa: F401
from skins import paint as bleach_paint, faces, H, Skin

GEASS = H('#E0102A')


def _ov(s, part, color, face=None, rows=None):
    s.fill(part, color, face=face, rows=rows, noise=0.05)


def _clear(s, part, face, x0, w, y0=0, h=None):
    fx, fy, fw, fh = faces(part)[face]
    for yy in range(y0, fh if h is None else y0 + h):
        for xx in range(x0, x0 + w):
            s.px[fx + xx, fy + yy] = (0, 0, 0, 0)


def _uniform(s, jacket, trim, spec, long_coat=False):
    """A fitted jacket on the overlay layer: collar, trim down the front, cuffs, belt, buttons."""
    _ov(s, 'jacket', jacket)
    s.rect('jacket', 'front', 3, 0, 2, 12 if not spec.get('open') else 12, trim)
    if spec.get('open'):
        _clear(s, 'jacket', 'front', 3, 2, 1)
    s.rect('jacket', 'front', 0, 0, 8, 1, trim)                         # collar line
    s.rect('jacket', 'back', 0, 0, 8, 1, trim)
    for yy in (3, 6, 9):
        s.rect('jacket', 'front', 2, yy, 1, 1, H(spec.get('buttons', '#D8B040')))
    if spec.get('belt', True):
        s.rect('jacket', 'front', 0, 8, 8, 1, H(spec.get('belt_color', '#1A1A1E')) if isinstance(spec.get('belt', True), bool) else H(spec['belt']))
    for p in ('rsleeve', 'lsleeve'):
        _ov(s, p, jacket, rows=(0, 11))
        _ov(s, p, trim, rows=(10, 11))
    if spec.get('epaulettes'):
        e = H(spec['epaulettes'])
        for p in ('rsleeve', 'lsleeve'):
            _ov(s, p, e, face='top')
            _ov(s, p, e, face=['front', 'back', 'left', 'right'], rows=(0, 1))
    if long_coat:
        for p in ('rpants', 'lpants'):
            _ov(s, p, jacket, rows=(0, 7), face=['right', 'left', 'back', 'front'])
            _ov(s, p, trim, rows=(6, 7), face=['right', 'left', 'back', 'front'])
        _clear(s, 'rpants', 'front', 3, 1, 0, 7)
        _clear(s, 'lpants', 'front', 0, 1, 0, 7)


def _cape(s, c, lining=None):
    """A cape: back of the jacket layer plus the backs of the legs, with a lining edge at the sides."""
    _ov(s, 'jacket', c, face=['back', 'top'])
    s.rect('jacket', 'left', 2, 0, 2, 12, c); s.rect('jacket', 'right', 0, 0, 2, 12, c)
    for p in ('rpants', 'lpants'):
        _ov(s, p, c, face='back', rows=(0, 10))
    if lining:
        l = H(lining)
        s.rect('jacket', 'left', 1, 0, 1, 12, l); s.rect('jacket', 'right', 2, 0, 1, 12, l)
    s.rect('jacket', 'front', 0, 0, 1, 2, c); s.rect('jacket', 'front', 7, 0, 1, 2, c)


def paint(spec, seed=1):
    spec = dict(spec)
    outfit = spec.pop('outfit', 'casual')
    top = spec.get('top', '#E8E4D8')
    bottom = spec.get('bottom', '#2A2A34')
    long_sleeve = outfit not in ('casual', 'bare', 'dress_short')
    base = dict(spec, outfit='casual', top=top, bottom=bottom, sleeve=spec.get('sleeve', '12' if long_sleeve else '5'))
    img = bleach_paint(base, seed)
    s = Skin(seed + 7)
    s.img = img
    s.px = img.load()
    jacket = H(spec.get('jacket', '#1C1C22'))
    trim = H(spec.get('trim', '#D8B040'))

    if outfit == 'ashford':           # Ashford Academy: black jacket with gold trim (boys), or a skirt (girls)
        _uniform(s, H(spec.get('jacket', '#1E1E26')), H(spec.get('trim', '#C8A040')), dict(spec, belt=False))
        s.rect('body', 'front', 3, 0, 2, 2, H('#F2F0EA'))
        if spec.get('skirt'):
            for p in ('rpants', 'lpants'):
                _ov(s, p, H(spec.get('skirt_color', '#3A3A54')), rows=(0, 5))
    elif outfit == 'military':        # Britannian army / Black Knights / JLF: fitted uniform, boots
        _uniform(s, jacket, trim, spec, long_coat=spec.get('coat', False))
        for p in ('rpants', 'lpants'):
            _ov(s, p, H(spec.get('boots', '#1A1A1E')), rows=(7, 12))
    elif outfit == 'zero':            # Zero: black suit, purple-lined cape, high collar
        _uniform(s, H('#18161C'), H('#4A2470'), dict(spec, buttons='#D8B040', belt='#4A2470'))
        s.rect('jacket', 'front', 2, 0, 4, 2, H('#E8E4D8'))            # cravat
        _cape(s, H('#18161C'), '#5A2A8A')
        for p in ('rpants', 'lpants'):
            _ov(s, p, H('#18161C'), rows=(0, 12), face=['front', 'right', 'left'])
        for p in ('rsleeve', 'lsleeve'):
            _ov(s, p, H('#18161C'), rows=(10, 12))
    elif outfit == 'pilot':           # a tight plugsuit with coloured panels
        suit, acc = H(spec.get('suit', '#F2F2F4')), H(spec.get('accent', '#2A4AA0'))
        _ov(s, 'jacket', suit)
        s.rect('jacket', 'front', 0, 0, 8, 2, acc); s.rect('jacket', 'front', 3, 2, 2, 7, acc)
        s.rect('jacket', 'back', 2, 0, 4, 6, acc)
        for p in ('rsleeve', 'lsleeve'):
            _ov(s, p, suit, rows=(0, 12)); _ov(s, p, acc, rows=(4, 6))
        for p in ('rpants', 'lpants'):
            _ov(s, p, suit, rows=(0, 12)); _ov(s, p, acc, rows=(9, 12))
    elif outfit == 'round':           # Knight of the Round: white-gold uniform and a coloured cape
        _uniform(s, H(spec.get('jacket', '#E8E4DA')), H(spec.get('trim', '#C8A040')), dict(spec, epaulettes='#C8A040'))
        _cape(s, H(spec.get('cape', '#2A2A6A')), spec.get('lining', '#C8A040'))
        for p in ('rpants', 'lpants'):
            _ov(s, p, H(spec.get('boots', '#2A2620')), rows=(7, 12))
    elif outfit == 'royal':           # the imperial family: long formal coat, sash, cape optional
        _uniform(s, H(spec.get('jacket', '#E8E4DA')), H(spec.get('trim', '#C8A040')), dict(spec, belt=False), long_coat=True)
        if spec.get('sash'):
            for k in range(8):
                s.rect('jacket', 'front', k, k + 1, 1, 2, H(spec['sash']))
        if spec.get('cape'):
            _cape(s, H(spec['cape']), spec.get('lining'))
    elif outfit == 'emperor':         # Charles: white robes with gold, big curled collar, cape
        _uniform(s, H('#F0ECE2'), H('#C8A040'), dict(spec, belt='#C8A040', epaulettes='#C8A040'), long_coat=True)
        _cape(s, H(spec.get('cape', '#4A1A3A')), '#C8A040')
        s.rect('jacket', 'front', 1, 0, 6, 2, H('#F0ECE2'))
    elif outfit == 'straitjacket':    # C.C.: white straitjacket with belts
        w = H('#F2F0EA')
        _ov(s, 'jacket', w)
        for p in ('rsleeve', 'lsleeve'):
            _ov(s, p, w, rows=(0, 12))
        for yy in (2, 6, 9):
            s.rect('jacket', 'front', 0, yy, 8, 1, H('#2A2A30'))
            s.rect('jacket', 'back', 0, yy, 8, 1, H('#2A2A30'))
        for p in ('rpants', 'lpants'):
            _ov(s, p, w, rows=(0, 5))
    elif outfit == 'dress':           # a long dress / gown
        d = H(spec.get('dress', top))
        _ov(s, 'jacket', d)
        for p in ('rpants', 'lpants'):
            _ov(s, p, d, rows=(0, int(spec.get('skirt_len', 10))))
        if spec.get('trim'):
            s.rect('jacket', 'front', 0, 8, 8, 1, trim)
            for p in ('rpants', 'lpants'):
                _ov(s, p, trim, rows=(int(spec.get('skirt_len', 10)) - 1, int(spec.get('skirt_len', 10))))
    elif outfit == 'chinese':         # Chinese Federation: long tunic with mandarin collar
        _uniform(s, jacket, trim, dict(spec, belt=False), long_coat=True)
        s.rect('jacket', 'front', 2, 0, 4, 1, trim)
    elif outfit == 'maid':            # Sayoko: black dress, white apron and headdress
        _ov(s, 'jacket', H('#1E1E26'))
        s.rect('jacket', 'front', 1, 3, 6, 9, H('#F2F0EA'))
        for p in ('rpants', 'lpants'):
            _ov(s, p, H('#1E1E26'), rows=(0, 8))
        for p in ('rsleeve', 'lsleeve'):
            _ov(s, p, H('#1E1E26'), rows=(0, 11))
        s.rect('hat', 'front', 1, 0, 6, 1, H('#F2F0EA'))
    elif outfit == 'lab':             # Lloyd / Cécile / scientists: lab coat
        _uniform(s, H('#F2F2F4'), H('#C8CCD4'), dict(spec, belt=False, buttons='#9A9AA2'), long_coat=True)
        _clear(s, 'jacket', 'front', 3, 2)
    elif outfit == 'suit':            # civilians: suit and tie
        _uniform(s, jacket, jacket, dict(spec, belt=False, buttons='#2A2A2E'))
        s.rect('body', 'front', 3, 0, 2, 7, H(spec.get('tie', '#8A1A2A')))
        _clear(s, 'jacket', 'front', 3, 2, 0, 6)
    elif outfit == 'bare':
        sk = H(spec.get('skin', '#F2D2B6'))
        s.fill('body', sk)
        for p in ('rarm', 'larm'):
            s.fill(p, sk)

    # ---- extras
    if spec.get('cape') and outfit in ('military', 'chinese', 'pilot'):
        _cape(s, H(spec['cape']), spec.get('lining'))
    if spec.get('gloves'):
        g = H(spec['gloves'])
        for p in ('rarm', 'larm'):
            s.fill(p, g, rows=(10, 12))
    if spec.get('visor'):              # a pilot visor / Jeremiah's mask
        s.rect('hat', 'front', 0, 3, 8, 2, H(spec['visor']))
        s.rect('hat', 'left', 0, 3, 3, 2, H(spec['visor'])); s.rect('hat', 'right', 5, 3, 3, 2, H(spec['visor']))
    if spec.get('headband'):           # Kallen's resistance headband
        hb = H(spec['headband'])
        for f in ('front', 'left', 'right', 'back'):
            s.rect('hat', f, 0, 2, 8, 1, hb)
    if spec.get('hat'):
        c = H(spec['hat'])
        s.fill('hat', c, face=['top', 'left', 'right', 'back', 'front'], rows=(0, 2))
    if spec.get('mask') == 'zero':     # Zero's helmet: black with a purple faceplate and a gold trim
        s.fill('hat', H('#18161C'))
        s.rect('hat', 'front', 1, 1, 6, 6, H('#4A2470'))
        s.rect('hat', 'front', 1, 3, 6, 1, H('#C8A040'))
        s.rect('hat', 'front', 3, 1, 2, 2, H('#7A3AB0'))
        s.fill('head', H('#18161C'), face=['top', 'left', 'right', 'back'])
    if spec.get('glasses'):
        s.rect('hat', 'front', 1, 4, 2, 1, H('#C8D8F0')); s.rect('hat', 'front', 5, 4, 2, 1, H('#C8D8F0'))
        s.rect('hat', 'front', 3, 4, 2, 1, H('#1C1C22'))
    g = spec.get('geass')
    if g:                              # the Geass sigil glowing in the eye (left = the character's left: image right)
        for x in ([5] if g == 'left' else [1] if g == 'right' else [1, 5]):
            s.rect('head', 'front', x, 4, 2, 1, GEASS)
            s.rect('head', 'front', x + (1 if x == 1 else 0), 4, 1, 1, H('#FFD0D8'))
    if spec.get('sigil'):              # the Code's sigil on the forehead (C.C., V.V., Charles)
        s.rect('head', 'front', 3, 1, 2, 1, GEASS); s.rect('head', 'front', 2, 2, 4, 1, GEASS); s.rect('head', 'front', 3, 3, 2, 1, GEASS)
    if spec.get('scar'):
        s.rect('head', 'front', 5, 2, 1, 4, H('#B05A50'))
    if spec.get('jeremiah'):           # Jeremiah's orange half-mask over the left eye
        s.rect('hat', 'front', 4, 2, 4, 4, H('#D88A2A')); s.rect('hat', 'left', 0, 2, 3, 4, H('#D88A2A'))
        s.rect('hat', 'front', 5, 4, 2, 1, H('#40E080'))
    if spec.get('braid'):
        hair = H(spec.get('hair', '#1A1A1E'))
        s.rect('jacket', 'back', 3, 0, 2, 12, hair)
    return img
