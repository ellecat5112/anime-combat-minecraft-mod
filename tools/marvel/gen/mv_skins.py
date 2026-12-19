"""Default 64x64 skins for Marvel characters, painted from a short costume spec.

Civilian clothes, faces and hair come from the One Piece painter (which builds on the Seven Deadly Sins
and Bleach ones). This adds the superhero kit: full bodysuits in two or three colours with side panels,
gloves, boots, belts and trunks; chest emblems (spider, star, X, arc reactor, 4, A, skull, lightning bolt,
diamond, circle, eye, hammer, claw marks); costume patterns (web lines, star-spangled stripes, armour
seams, tiger stripes, kirby dots, cracked rock); masks and helmets (full masks with white lenses, cowls,
domino masks, faceplates with glowing eye slits, hoods, horned helms, tiaras, winged cowls); capes; and
bodies (green gamma skin, the Thing's orange rock, chrome, flaming skulls, symbiote gloss, blue fur).
Players can still replace any skin with the mod's Skins screen.
"""
import kit  # noqa: F401
from op_skins import paint as op_paint, _skin
from sds_skins import _overlay, _clear
from skins import H, faces


def _near(a, b, tol=60):
    return a[3] > 0 and sum(abs(a[i] - b[i]) for i in range(3)) < tol

HERO = {'suit', 'armor', 'bare'}


def _emblem(s, kind, col, bg=None, face='front'):
    c = H(col)
    R = lambda x, y, w, h, cc=c: s.rect('body', face, x, y, w, h, cc, noise=0.01)  # noqa: E731
    if kind == 'spider':
        R(3, 3, 2, 4); R(1, 2, 2, 1); R(5, 2, 2, 1); R(1, 5, 2, 1); R(5, 5, 2, 1); R(0, 3, 1, 1); R(7, 3, 1, 1); R(0, 6, 1, 2); R(7, 6, 1, 2)
    elif kind == 'big_spider':
        R(3, 1, 2, 9); R(0, 1, 3, 1); R(5, 1, 3, 1); R(0, 4, 3, 1); R(5, 4, 3, 1); R(1, 6, 2, 1); R(5, 6, 2, 1); R(0, 8, 2, 1); R(6, 8, 2, 1)
    elif kind == 'star':
        R(3, 2, 2, 5); R(1, 4, 6, 1); R(2, 5, 4, 1); R(2, 6, 1, 1); R(5, 6, 1, 1)
    elif kind == 'x':
        for i in range(5):
            R(1 + i, 2 + i, 2, 1); R(5 - i, 2 + i, 2, 1)
    elif kind == 'arc':
        R(3, 2, 2, 2, H('#F0FCFF')); R(2, 2, 1, 2, H('#40C8F0')); R(5, 2, 1, 2, H('#40C8F0')); R(3, 1, 2, 1, H('#40C8F0')); R(3, 4, 2, 1, H('#40C8F0'))
    elif kind == 'tri_arc':
        R(3, 1, 2, 1, H('#F0FCFF')); R(2, 2, 4, 1, H('#80E0FF')); R(3, 3, 2, 1, H('#F0FCFF'))
    elif kind == 'four':
        R(2, 1, 4, 1); R(1, 2, 1, 4); R(6, 2, 1, 4); R(2, 6, 4, 1); R(4, 2, 1, 4); R(2, 4, 3, 1)
    elif kind == 'letter_a':
        R(3, 1, 2, 1); R(2, 2, 1, 5); R(5, 2, 1, 5); R(3, 4, 2, 1)
    elif kind == 'skull':
        R(2, 1, 4, 4); R(2, 5, 1, 3); R(3, 6, 1, 3); R(4, 6, 1, 3); R(5, 5, 1, 3)
        R(3, 2, 1, 1, H('#101014')); R(5, 2, 1, 1, H('#101014')) if False else R(4, 2, 1, 1, H('#101014'))
    elif kind == 'bolt':
        R(4, 1, 2, 1); R(3, 2, 2, 1); R(2, 3, 3, 1); R(3, 4, 3, 1); R(4, 5, 2, 1); R(3, 6, 2, 1); R(3, 7, 1, 1)
    elif kind == 'diamond':
        R(3, 1, 2, 1); R(2, 2, 4, 1); R(1, 3, 6, 1); R(2, 4, 4, 1); R(3, 5, 2, 1)
    elif kind == 'circle':
        R(3, 1, 2, 1); R(2, 2, 4, 3); R(3, 5, 2, 1)
    elif kind == 'eye':
        R(1, 3, 6, 2); R(3, 2, 2, 4, H('#101014'))
    elif kind == 'hammer':
        R(2, 2, 4, 2); R(3, 4, 2, 4, H('#5A3A22'))
    elif kind == 'claws':
        for x in (1, 3, 5):
            R(x, 2, 1, 6)
    elif kind == 'starburst':
        R(3, 0, 2, 9); R(0, 4, 8, 2); R(1, 2, 1, 1); R(6, 2, 1, 1); R(1, 7, 1, 1); R(6, 7, 1, 1)
    elif kind == 'stripe':
        R(0, 2, 8, 2)
    elif kind == 'sash':
        for i in range(10):
            R(i * 8 // 10, i, 2, 1)
    elif kind == 'collar':
        R(0, 0, 8, 2)
    elif kind == 'ankh':
        R(3, 1, 2, 2); R(3, 3, 2, 5); R(1, 3, 6, 1)
    elif kind == 'wings':
        R(0, 2, 3, 1); R(5, 2, 3, 1); R(1, 3, 2, 1); R(5, 3, 2, 1); R(3, 2, 2, 3)


def _pattern(s, kind, col):
    c = H(col)
    if kind == 'web':                  # thin web lines over the main colour only (side panels stay clean)
        main = s.px[20, 20]
        for part in ('body', 'rarm', 'larm', 'rleg', 'lleg'):
            for f in ('front', 'back', 'left', 'right'):
                fx, fy, fw, fh = faces(part)[f]
                for yy in range(fh):
                    for xx in range(fw):
                        if (yy % 4 == 1 or xx % 4 == 2) and _near(s.px[fx + xx, fy + yy], main):
                            s.put(fx + xx, fy + yy, c)
    elif kind == 'stripes':            # Captain America: red and white stripes over the stomach
        for yy in (7, 9):
            s.rect('body', 'front', 0, yy, 8, 1, c)
            s.rect('body', 'back', 0, yy, 8, 1, c)
    elif kind == 'panels':             # armour seams
        for part in ('body', 'rarm', 'larm', 'rleg', 'lleg'):
            for f in ('front', 'back', 'left', 'right'):
                s.rect(part, f, 0, 5, 8, 1, c, noise=0.02)
                s.rect(part, f, 0, 10, 8, 1, c, noise=0.02)
    elif kind == 'tiger':
        for part in ('body', 'rarm', 'larm', 'rleg', 'lleg'):
            for f in ('front', 'back', 'left', 'right'):
                for yy in range(1, 12, 3):
                    s.rect(part, f, (yy * 3) % 5, yy, 3, 1, c)
    elif kind == 'rock':               # the Thing: cracked orange rock
        for part in ('head', 'body', 'rarm', 'larm', 'rleg', 'lleg'):
            for f in ('front', 'back', 'left', 'right', 'top'):
                for yy in range(0, 12, 3):
                    for xx in range(0, 8, 3):
                        s.rect(part, f, xx + (yy // 3) % 2, yy, 1, 1, c, noise=0.0)
    elif kind == 'dots':               # Kirby crackle
        for part in ('body', 'rarm', 'larm', 'rleg', 'lleg'):
            for f in ('front', 'back', 'left', 'right'):
                for yy in range(1, 12, 4):
                    s.rect(part, f, (yy * 5) % 7, yy, 1, 1, c, noise=0.0)
    elif kind == 'circuit':            # Vision / Ultron / Ant-Man tech lines
        for part in ('body', 'rarm', 'larm', 'rleg', 'lleg'):
            for f in ('front', 'back'):
                s.rect(part, f, 1, 1, 1, 10, c, noise=0.02)
                s.rect(part, f, 1, 6, 4, 1, c, noise=0.02)


def _mask(s, kind, col, lens='#F4F4F8', outline='#101014', skin='#F2D2B6', web=None):
    c = H(col)
    if kind in ('full', 'helmet', 'symbiote'):
        s.fill('head', c, noise=0.04)
        s.fill('hat', None)
        if kind == 'full' and web:
            fx, fy, fw, fh = faces('head')['front']
            for f in ('front', 'left', 'right', 'back', 'top'):
                fx, fy, fw, fh = faces('head')[f]
                for yy in range(fh):
                    for xx in range(fw):
                        if (yy % 3 == 0 or xx in (1, 6) or xx == 3 and f != 'front'):
                            s.put(fx + xx, fy + yy, H(web))
        if kind == 'full':             # big white lenses outlined in black
            s.rect('head', 'front', 1, 2, 3, 3, H(outline)); s.rect('head', 'front', 4, 2, 3, 3, H(outline))
            s.rect('head', 'front', 1, 3, 2, 2, H(lens)); s.rect('head', 'front', 5, 3, 2, 2, H(lens))
        elif kind == 'symbiote':       # wide jagged white eyes and a fanged maw
            s.rect('head', 'front', 0, 2, 3, 2, H(lens)); s.rect('head', 'front', 5, 2, 3, 2, H(lens))
            s.rect('head', 'front', 1, 4, 2, 1, H(lens)); s.rect('head', 'front', 5, 4, 2, 1, H(lens))
            s.rect('head', 'front', 1, 6, 6, 1, H('#E8E8EC')); s.rect('head', 'front', 2, 7, 4, 1, H('#8A1020'))
        else:                          # faceplate with a glowing eye slit and a mouth grille
            s.rect('head', 'front', 0, 0, 8, 2, H(outline) if False else c)
            s.rect('head', 'front', 1, 3, 2, 1, H(lens)); s.rect('head', 'front', 5, 3, 2, 1, H(lens))
            s.rect('head', 'front', 2, 6, 4, 1, H(outline))
            s.rect('head', 'front', 1, 4, 6, 1, H(outline), noise=0.0) if False else None
    elif kind == 'cowl':               # covers the head down to the nose; mouth and chin show
        s.fill('head', c, face=['top', 'left', 'right', 'back'])
        s.rect('head', 'front', 0, 0, 8, 5, c)
        s.rect('head', 'front', 1, 3, 2, 1, H(lens)); s.rect('head', 'front', 5, 3, 2, 1, H(lens))
        s.fill('hat', None)
    elif kind == 'domino':
        s.rect('head', 'front', 0, 3, 8, 2, c)
        s.rect('head', 'front', 1, 3, 2, 1, H(lens)); s.rect('head', 'front', 5, 3, 2, 1, H(lens))
    elif kind == 'hood':
        s.fill('hat', c, face=['top', 'left', 'right', 'back'])
        s.rect('hat', 'front', 0, 0, 8, 2, c); s.rect('hat', 'front', 0, 0, 1, 8, c); s.rect('hat', 'front', 7, 0, 1, 8, c)
    elif kind == 'visor':
        s.rect('head', 'front', 0, 3, 8, 2, c)
    elif kind == 'skull':              # a flaming skull (Ghost Rider)
        s.fill('head', H('#E8E0C8'))
        s.rect('head', 'front', 1, 2, 2, 2, H('#101014')); s.rect('head', 'front', 5, 2, 2, 2, H('#101014'))
        s.rect('head', 'front', 3, 4, 2, 1, H('#101014')); s.rect('head', 'front', 1, 6, 6, 1, H('#101014'))
        fl = H('#FF8A10')
        s.fill('hat', fl, face=['top', 'left', 'right', 'back'])
        for xx in range(0, 8, 2):
            s.rect('hat', 'front', xx, 0, 1, 2, H('#FFD040'))


def _head_extra(s, kind, col):
    c = H(col)
    if kind == 'wings':                # Captain America's winged cowl, Hermes-style
        for f in ('left', 'right'):
            s.rect('hat', f, 2, 1, 4, 1, c); s.rect('hat', f, 3, 2, 3, 1, c)
        s.rect('head', 'front', 3, 0, 2, 2, H('#F4F4F8'))
    elif kind == 'horns':              # Loki's horned helm
        for f in ('front',):
            s.rect('hat', f, 0, 0, 2, 3, c); s.rect('hat', f, 6, 0, 2, 3, c)
        s.fill('hat', c, face=['top'])
    elif kind == 'ears':               # pointed cowl ears (Black Panther, Wolverine fins)
        for f in ('front', 'left', 'right'):
            s.rect('hat', f, 0, 0, 1, 2, c); s.rect('hat', f, 7, 0, 1, 2, c)
    elif kind == 'fins':               # Wolverine's swept mask fins
        for f in ('left', 'right'):
            s.rect('hat', f, 0, 0, 6, 1, c); s.rect('hat', f, 0, 1, 4, 1, c)
        s.rect('hat', 'front', 0, 0, 2, 2, c); s.rect('hat', 'front', 6, 0, 2, 2, c)
    elif kind == 'tiara':
        s.rect('hat', 'front', 1, 1, 6, 1, c); s.rect('hat', 'front', 3, 0, 2, 1, c)
    elif kind == 'crown':
        for f in ('front', 'left', 'right', 'back'):
            s.rect('hat', f, 0, 1, 8, 1, c)
            for xx in (0, 3, 6):
                s.rect('hat', f, xx, 0, 1, 1, c)
    elif kind == 'antenna':
        s.rect('hat', 'front', 1, 0, 1, 2, c); s.rect('hat', 'front', 6, 0, 1, 2, c)
    elif kind == 'gem':                # the Mind Stone / a jewel on the brow
        s.rect('head', 'front', 3, 1, 2, 1, c)
    elif kind == 'flame_hair':
        for f in ('top', 'left', 'right', 'back', 'front'):
            s.rect('hat', f, 0, 0, 8, 2 if f != 'top' else 8, c)


COSTUME_KEYS = ('suit', 'suit2', 'sides', 'legs', 'lower', 'arms', 'shoulders', 'pattern_color', 'gloves', 'boots', 'trunks', 'belt', 'buckle',
                'chest_plate', 'cape', 'coat', 'mask_color', 'emblem_color', 'extra_color', 'top', 'bottom')


def _shift(hexc, k):
    """Recolours one costume colour for another reality's version: k picks hue turns, a stealth suit or a pale suit."""
    import colorsys
    r, g, b = (int(hexc[i:i + 2], 16) / 255.0 for i in (1, 3, 5))
    h, l, sat = colorsys.rgb_to_hls(r, g, b)
    if k == 1:                       # stealth / "black suit"
        l, sat = l * 0.35, sat * 0.4
    elif k == 2:                     # pale / white-suit variant
        l, sat = 0.55 + l * 0.4, sat * 0.5
    else:                            # hue turns: 3..6 -> 60, 120, 180, 240 degrees
        h = (h + (k - 2) / 6.0) % 1.0
    r, g, b = colorsys.hls_to_rgb(h, max(0, min(1, l)), max(0, min(1, sat)))
    return '#%02X%02X%02X' % (int(r * 255), int(g * 255), int(b * 255))


def paint(spec, seed=1):
    spec = dict(spec)
    k = spec.pop('seed_shift', 0)
    if k:
        for key in COSTUME_KEYS:
            v = spec.get(key)
            if isinstance(v, str) and v.startswith('#') and len(v) == 7:
                spec[key] = _shift(v, k)
    outfit = spec.get('outfit', 'casual')
    if outfit not in HERO:
        img = op_paint(spec, seed)
        s = _skin(img, seed)
    else:
        base = {k: v for k, v in spec.items() if k in ('hair', 'eyes', 'style', 'skin', 'beard', 'moustache', 'glasses', 'sunglasses')}
        base['outfit'] = 'casual'
        img = op_paint(base, seed)
        s = _skin(img, seed)
        suit = H(spec.get('suit', '#C01A22'))
        alt = H(spec.get('suit2', spec.get('suit', '#1A3A9A')))
        if outfit == 'bare':           # bare torso and arms (Hulk, Namor, Thing): only trunks / trousers
            sk = H(spec.get('skin', '#F2D2B6'))
            for p in ('body', 'rarm', 'larm'):
                s.fill(p, sk)
            for p in ('rleg', 'lleg'):
                s.fill(p, H(spec.get('bottom', '#5A2A8A')), rows=(0, 7 if spec.get('shorts') else 12))
                if spec.get('shorts'):
                    s.fill(p, sk, rows=(7, 12))
        else:
            for p in ('body', 'rarm', 'larm', 'rleg', 'lleg'):
                s.fill(p, suit, noise=0.05 if outfit == 'suit' else 0.08)
            sides = spec.get('sides')
            if sides:                  # side panels down the arms, flanks and legs (Spider-Man's blue)
                sc = H(sides)
                for p in ('rarm', 'larm', 'rleg', 'lleg'):
                    s.fill(p, sc, face=['left', 'right', 'back'] if p.endswith('arm') else ['left', 'right'])
                s.fill('body', sc, face=['left', 'right'])
                for f in ('front', 'back'):
                    s.rect('body', f, 0, 6, 1, 6, sc); s.rect('body', f, 7, 6, 1, 6, sc)
            if spec.get('legs'):       # different colour on the legs
                for p in ('rleg', 'lleg'):
                    s.fill(p, H(spec['legs']))
            if spec.get('lower'):      # different colour on the lower torso (Iron Man's gold abs, Cap's stomach)
                s.rect('body', 'front', 0, 6, 8, 6, H(spec['lower']))
                s.rect('body', 'back', 0, 6, 8, 6, H(spec['lower']))
            if spec.get('arms'):
                for p in ('rarm', 'larm'):
                    s.fill(p, H(spec['arms']))
            if spec.get('shoulders'):
                for p in ('rarm', 'larm'):
                    s.fill(p, H(spec['shoulders']), rows=(0, 4))
            if spec.get('pattern'):
                _pattern(s, spec['pattern'], spec.get('pattern_color', '#101014'))
            if spec.get('gloves'):
                for p in ('rarm', 'larm'):
                    s.fill(p, H(spec['gloves']), rows=(8, 12))
            if spec.get('boots'):
                for p in ('rleg', 'lleg'):
                    s.fill(p, H(spec['boots']), rows=(6, 12))
            if spec.get('trunks'):
                for f in ('front', 'back', 'left', 'right'):
                    for p in ('rleg', 'lleg'):
                        s.rect(p, f, 0, 0, 4, 2, H(spec['trunks']))
                s.rect('body', 'front', 0, 10, 8, 2, H(spec['trunks'])); s.rect('body', 'back', 0, 10, 8, 2, H(spec['trunks']))
            if spec.get('belt'):
                for f in ('front', 'back', 'left', 'right'):
                    s.rect('body', f, 0, 9, 8, 1, H(spec['belt']))
                if spec.get('buckle'):
                    s.rect('body', 'front', 3, 9, 2, 1, H(spec['buckle']))
            if spec.get('emblem'):
                _emblem(s, spec['emblem'], spec.get('emblem_color', '#101014'))
            if spec.get('back_emblem'):
                _emblem(s, spec['back_emblem'], spec.get('emblem_color', '#101014'), face='back')
            if spec.get('chest_plate'):    # the armour's reinforced chest
                s.rect('body', 'front', 1, 0, 6, 5, H(spec['chest_plate']))
                if spec.get('emblem') in ('arc', 'tri_arc'):
                    _emblem(s, spec['emblem'], '#40C8F0')
        if spec.get('cape'):
            c = H(spec['cape'])
            _overlay(s, 'jacket', c, face='back')
            s.rect('jacket', 'front', 0, 0, 1, 2, c); s.rect('jacket', 'front', 7, 0, 1, 2, c)
            for p in ('rpants', 'lpants'):
                _overlay(s, p, c, face='back', rows=(0, 6))
        if spec.get('coat'):
            c = H(spec['coat'])
            _overlay(s, 'jacket', c)
            _clear(s, 'jacket', 'front', 2, 4)
            for p in ('rsleeve', 'lsleeve'):
                _overlay(s, p, c, rows=(0, 9))
            for p in ('rpants', 'lpants'):
                _overlay(s, p, c, rows=(0, 7), face=['right', 'left', 'back'])
    # ---- head
    sk = spec.get('skin', '#F2D2B6')
    if spec.get('mask'):
        _mask(s, spec['mask'], spec.get('mask_color', spec.get('suit', '#C01A22')), spec.get('lens', '#F4F4F8'), spec.get('outline', '#101014'), sk,
              spec.get('pattern_color', '#101014') if spec.get('pattern') == 'web' else None)
    if spec.get('head_extra'):
        _head_extra(s, spec['head_extra'], spec.get('extra_color', spec.get('mask_color', '#E8C040')))
    if spec.get('head_extra2'):
        _head_extra(s, spec['head_extra2'], spec.get('extra_color2', '#E8C040'))
    if spec.get('glow_eyes'):
        g = H(spec['glow_eyes'])
        s.rect('head', 'front', 1, 3, 2, 1, g); s.rect('head', 'front', 5, 3, 2, 1, g)
        s.rect('hat', 'front', 1, 3, 2, 1, g); s.rect('hat', 'front', 5, 3, 2, 1, g)
    if spec.get('aura'):               # a glow over the whole body (Phoenix, Captain Marvel's binary form, the Silver Surfer)
        a = H(spec['aura'])
        a = a[:3] + (110,)
        for p in ('jacket', 'rsleeve', 'lsleeve', 'rpants', 'lpants'):
            _overlay(s, p, a, face=['left', 'right'])
    return img
