"""Default 64x64 skins for One Piece characters, painted from a short spec.

Builds on the Seven Deadly Sins painter (which builds on the Bleach one: face, hair, casual clothes,
dresses, robes, cloaks, jackets) and adds this pack's looks: the Marine uniform and the Justice coat,
suits, Wano kimono, pirate captain's coats, Luffy's open vest, Fish-Man and Mink bodies, and hats
(the straw hat, Marine caps, bandanas, tricorns, top hats). Players can still replace any skin with
the mod's Skins screen.
"""
import kit  # noqa: F401
from sds_skins import paint as sds_paint, _overlay, _clear
from skins import Skin, faces, H

SDS_OUTFITS = {'knight', 'vest', 'dress', 'robe', 'cloak', 'bare', 'jacket', 'creature', 'casual'}


def _skin(img, seed):
    s = Skin(seed + 11)
    s.img = img
    s.px = img.load()
    return s


def paint(spec, seed=1):
    spec = dict(spec)
    outfit = spec.get('outfit', 'casual')
    base = {k: v for k, v in spec.items() if not (isinstance(v, str) and k != 'outfit' and k not in ('style', 'sleeve') and not v.startswith('#')
                                                    and k in ('hat', 'beard', 'makeup', 'marks', 'mink', 'fishman'))}
    base.pop('hat', None)
    if outfit not in SDS_OUTFITS:
        base['outfit'] = 'casual'
        base.setdefault('sleeve', '12' if outfit in ('marine', 'suit', 'kimono', 'coat', 'marine_coat', 'uniform') else '5')
    img = sds_paint(base, seed)
    s = _skin(img, seed)
    white, black = H('#F2F0EA'), H('#1C1C22')
    top, bottom = H(spec.get('top', '#E8E4D8')), H(spec.get('bottom', '#2A2A34'))
    sk = H(spec.get('skin', '#F2D2B6'))

    if outfit == 'marine':             # white uniform, blue neckerchief, navy trousers
        s.fill('body', white)
        s.rect('body', 'front', 2, 0, 4, 3, H('#2A5AC8'))
        s.rect('body', 'front', 3, 3, 2, 1, H('#2A5AC8'))
        for p in ('rarm', 'larm'):
            s.fill(p, white, rows=(0, 9))
        for p in ('rleg', 'lleg'):
            s.fill(p, H(spec.get('bottom', '#E8E8EC')))
            s.fill(p, black, rows=(11, 12))
        spec.setdefault('hat', 'marine_cap')
    elif outfit == 'marine_coat':      # the Justice coat over a suit or shirt
        under = H(spec.get('suit', '#2A3A6A'))
        s.fill('body', under)
        s.rect('body', 'front', 3, 0, 2, 5, H(spec.get('shirt', '#F2F0EA')))
        for p in ('rarm', 'larm'):
            s.fill(p, under, rows=(0, 11))
        for p in ('rleg', 'lleg'):
            s.fill(p, under)
            s.fill(p, black, rows=(11, 12))
        coat = H(spec.get('coat', '#F4F4F0'))
        _overlay(s, 'jacket', coat)
        _clear(s, 'jacket', 'front', 2, 4)
        s.rect('jacket', 'back', 1, 3, 6, 3, H('#3A4AA0'))          # 正義 (Justice) on the back
        s.rect('jacket', 'back', 2, 4, 4, 1, coat)
        for p in ('rsleeve', 'lsleeve'):
            _overlay(s, p, coat, rows=(0, 4))
        for p in ('rpants', 'lpants'):
            _overlay(s, p, coat, rows=(0, 7), face=['right', 'left', 'back'])
    elif outfit == 'suit':             # suit and tie (CP agents, Sanji, Baroque Works)
        st = H(spec.get('suit', '#1C1C22'))
        s.fill('body', st)
        s.rect('body', 'front', 3, 0, 2, 6, H(spec.get('shirt', '#F2F0EA')))
        s.rect('body', 'front', 3, 1, 2, 5, H(spec.get('tie', '#1C1C22')))
        s.rect('body', 'front', 3, 0, 2, 1, H(spec.get('shirt', '#F2F0EA')))
        for p in ('rarm', 'larm'):
            s.fill(p, st, rows=(0, 11))
        for p in ('rleg', 'lleg'):
            s.fill(p, st)
            s.fill(p, black, rows=(11, 12))
    elif outfit == 'kimono':           # Wano kimono with an obi, sandals
        k = H(spec.get('kimono', '#3A4A8A'))
        s.fill('body', k)
        s.rect('body', 'front', 2, 0, 4, 2, sk)
        s.rect('body', 'front', 3, 2, 2, 1, sk)
        s.rect('body', 'front', 0, 7, 8, 2, H(spec.get('obi', '#C8A040')))
        s.rect('body', 'back', 0, 7, 8, 2, H(spec.get('obi', '#C8A040')))
        for p in ('rarm', 'larm'):
            s.fill(p, k, rows=(0, 11))
        for p in ('rleg', 'lleg'):
            s.fill(p, H(spec.get('hakama', spec.get('kimono', '#3A4A8A'))))
            s.fill(p, H('#E8E4D8'), rows=(11, 12))
        _overlay(s, 'jacket', k, face=['left', 'right', 'back'])
        if spec.get('pattern'):
            pc = H(spec['pattern'])
            for yy in range(1, 11, 3):
                s.rect('body', 'front', (yy * 3) % 6, yy, 2, 1, pc)
                s.rect('body', 'back', (yy * 5) % 6, yy, 2, 1, pc)
    elif outfit in ('coat', 'uniform'):  # captain's coat over the shoulders (or worn), shirt and sash
        s.fill('body', top)
        s.rect('body', 'front', 0, 8, 8, 1, H(spec.get('sash', '#C8A040')))
        for p in ('rleg', 'lleg'):
            s.fill(p, bottom)
            s.fill(p, black, rows=(10, 12))
        coat = H(spec.get('coat', '#8E1A1A'))
        _overlay(s, 'jacket', coat)
        _clear(s, 'jacket', 'front', 2, 4)
        if outfit == 'uniform':
            for p in ('rarm', 'larm'):
                s.fill(p, coat, rows=(0, 11))
        else:
            for p in ('rsleeve', 'lsleeve'):
                _overlay(s, p, coat, rows=(0, 3))
        for p in ('rpants', 'lpants'):
            _overlay(s, p, coat, rows=(0, 6), face=['right', 'left', 'back'])
        if spec.get('trim'):
            s.rect('jacket', 'front', 1, 0, 1, 12, H(spec['trim']))
            s.rect('jacket', 'front', 6, 0, 1, 12, H(spec['trim']))
    elif outfit == 'open_vest':        # Luffy: open red vest, blue shorts, sandals
        v = H(spec.get('vest', '#C8202C'))
        s.fill('body', sk)
        s.fill('body', v, face=['back', 'left', 'right'])
        s.rect('body', 'front', 0, 0, 3, 9, v)
        s.rect('body', 'front', 5, 0, 3, 9, v)
        s.rect('body', 'front', 0, 9, 8, 1, H(spec.get('sash', '#E8C040')))
        if spec.get('scar'):
            s.rect('body', 'front', 3, 2, 2, 1, H('#A85040'))
            s.rect('body', 'front', 2, 3, 1, 1, H('#A85040'))
            s.rect('body', 'front', 5, 3, 1, 1, H('#A85040'))
        for p in ('rarm', 'larm'):
            s.fill(p, sk)
            s.fill(p, v, rows=(0, 1))
        for p in ('rleg', 'lleg'):
            s.fill(p, sk)
            s.fill(p, H(spec.get('bottom', '#2A5AC8')), rows=(0, 6))
            s.fill(p, H(spec.get('bottom', '#2A5AC8')), rows=(5, 6), noise=0.2)
            s.fill(p, H('#C8A070'), rows=(11, 12))
    elif outfit == 'shirtless':
        s.fill('body', sk)
        for p in ('rarm', 'larm'):
            s.fill(p, sk)
        if spec.get('sash'):
            s.rect('body', 'front', 0, 8, 8, 2, H(spec['sash']))
            s.rect('body', 'back', 0, 8, 8, 2, H(spec['sash']))
        for p in ('rleg', 'lleg'):
            s.fill(p, bottom)
            s.fill(p, black, rows=(11, 12))
    elif outfit == 'swim':             # bikini top and trousers / skirt
        s.fill('body', sk)
        s.rect('body', 'front', 0, 2, 8, 2, top)
        s.rect('body', 'back', 0, 2, 8, 1, top)
        for p in ('rarm', 'larm'):
            s.fill(p, sk)
        for p in ('rleg', 'lleg'):
            s.fill(p, bottom)
            s.fill(p, H('#8A5A30'), rows=(11, 12))
    elif outfit == 'germa':            # raid suit: bodysuit with the number on the chest, cape
        c = H(spec.get('raid', '#C82020'))
        for p in ('body', 'rarm', 'larm', 'rleg', 'lleg'):
            s.fill(p, c)
        s.rect('body', 'front', 2, 2, 4, 3, black)
        s.rect('body', 'front', 3, 3, 2, 1, H('#F2F0EA'))
        _overlay(s, 'jacket', black, face=['back'])
    elif outfit == 'celestial':        # World Noble: white jumpsuit and bubble
        for p in ('body', 'rarm', 'larm', 'rleg', 'lleg'):
            s.fill(p, H('#F4F4F2'))
        s.rect('body', 'front', 3, 0, 2, 3, H('#E8C040'))
        spec.setdefault('bubble', True)

    # ---- bodies
    if spec.get('fishman'):            # gills on the neck, tinted skin
        g = H(spec['fishman'])
        for f in ('right', 'left'):
            s.rect('head', f, 1, 5, 3, 1, g)
            s.rect('head', f, 2, 6, 3, 1, g)
    if spec.get('mink'):               # fur head and hands, a snout
        fur = H(spec['mink'])
        s.fill('head', fur, face=['right', 'left', 'back', 'top'])
        s.rect('head', 'front', 0, 0, 8, 3, fur)
        s.rect('head', 'front', 0, 6, 8, 2, fur)
        s.rect('head', 'front', 3, 5, 2, 1, black)
        s.fill('hat', fur, face='top')
        for f in ('front',):
            s.rect('hat', f, 0, 0, 2, 2, fur)
            s.rect('hat', f, 6, 0, 2, 2, fur)
        for p in ('rarm', 'larm'):
            s.fill(p, fur, rows=(10, 12))
    if spec.get('long_nose'):
        s.rect('head', 'front', 3, 4, 2, 2, H(spec.get('skin', '#F2D2B6')))
        s.rect('hat', 'front', 3, 5, 2, 1, H(spec.get('skin', '#F2D2B6')))
    if spec.get('scar_eye'):
        s.rect('head', 'front', 5, 2, 1, 4, H('#8A3A2A'))
    if spec.get('stitches'):
        s.rect('head', 'front', 1, 3, 6, 1, H('#2A1A1A'))
    if spec.get('glasses'):
        s.rect('head', 'front', 1, 4, 6, 1, black)
    if spec.get('sunglasses'):
        s.rect('head', 'front', 1, 3, 6, 2, H(spec['sunglasses']))
    if spec.get('beard'):
        s.rect('head', 'front', 1, 6, 6, 2, H(spec['beard']))
    if spec.get('makeup'):
        s.rect('head', 'front', 3, 6, 2, 1, H(spec['makeup']))
    if spec.get('nika'):               # Gear 5: everything white, hair like clouds, eyes red-ringed
        nw = H('#FFFFFF')
        for p in ('rarm', 'larm', 'body'):
            s.fill(p, nw, face=['left', 'right'], noise=0.02)
        s.fill('hat', nw, face=['top', 'left', 'right', 'back'], noise=0.03)
        s.rect('head', 'front', 2, 4, 1, 1, H('#E02020'))
        s.rect('head', 'front', 5, 4, 1, 1, H('#E02020'))
    if spec.get('haki_arms'):          # Armament Haki: blackened arms (Gear 4, Ryuo)
        hk = H('#141018')
        for p in ('rarm', 'larm'):
            s.fill(p, hk, noise=0.1)
        for p in ('rsleeve', 'lsleeve'):
            _overlay(s, p, hk, rows=(6, 12))
    if spec.get('steam'):
        st = H('#F0D8D8')
        s.rect('hat', 'top', 0, 0, 8, 8, st)
        for f in ('left', 'right', 'back'):
            s.rect('hat', f, 0, 0, 8, 2, st)

    # ---- hats
    hat = spec.get('hat')
    if hat == 'straw':                 # the straw hat: brim and a red band
        straw, band = H('#E8C870'), H('#C02020')
        s.fill('hat', straw, face=['top'])
        for f in ('front', 'left', 'right', 'back'):
            s.rect('hat', f, 0, 0, 8, 2, straw)
            s.rect('hat', f, 0, 2, 8, 1, band)
    elif hat == 'marine_cap':
        cap = H('#F4F4F2')
        s.fill('hat', cap, face=['top'])
        for f in ('left', 'right', 'back'):
            s.rect('hat', f, 0, 0, 8, 3, cap)
            s.rect('hat', 'back', 0, 3, 8, 2, cap)
        s.rect('hat', 'front', 0, 0, 8, 2, cap)
        s.rect('hat', 'front', 2, 1, 4, 1, H('#2A5AC8'))
    elif hat in ('bandana', 'headband'):
        b = H(spec.get('hat_color', '#2A2A30'))
        s.fill('hat', b, face=['top'] if hat == 'bandana' else [])
        for f in ('front', 'left', 'right', 'back'):
            s.rect('hat', f, 0, 0 if hat == 'bandana' else 1, 8, 3 if hat == 'bandana' else 1, b)
    elif hat in ('tricorn', 'captain'):
        b = H(spec.get('hat_color', '#1C1C22'))
        s.fill('hat', b, face=['top'])
        for f in ('front', 'left', 'right', 'back'):
            s.rect('hat', f, 0, 0, 8, 2, b)
        if spec.get('hat_trim'):
            s.rect('hat', 'front', 0, 1, 8, 1, H(spec['hat_trim']))
        if hat == 'tricorn':
            s.rect('hat', 'front', 3, 0, 2, 1, white)
    elif hat == 'top_hat':
        b = H(spec.get('hat_color', '#1C1C22'))
        s.fill('hat', b, face=['top', 'left', 'right', 'back'])
        s.rect('hat', 'front', 0, 0, 8, 3, b)
    elif hat == 'cap':
        b = H(spec.get('hat_color', '#2A4A8A'))
        s.fill('hat', b, face=['top'])
        for f in ('front', 'left', 'right', 'back'):
            s.rect('hat', f, 0, 0, 8, 2, b)
    elif hat == 'fur_hat':             # Law / Chopper style
        b = H(spec.get('hat_color', '#F2F0EA'))
        s.fill('hat', b, face=['top'])
        for f in ('front', 'left', 'right', 'back'):
            s.rect('hat', f, 0, 0, 8, 3, b)
        if spec.get('hat_spots'):
            for xx in (1, 4, 6):
                s.rect('hat', 'front', xx, 0, 1, 2, H(spec['hat_spots']))
    elif hat == 'horns':               # oni horns (Kaido, Yamato)
        h = H(spec.get('hat_color', '#D8D0B8'))
        for f in ('front', 'left', 'right'):
            s.rect('hat', f, 0, 0, 1, 2, h)
            s.rect('hat', f, 7, 0, 1, 2, h)
        s.rect('hat', 'top', 0, 1, 2, 2, h)
        s.rect('hat', 'top', 6, 1, 2, 2, h)
    if spec.get('bubble'):
        bub = (200, 230, 255, 90)
        for f in ('front', 'left', 'right', 'back', 'top'):
            fx, fy, fw, fh = faces('hat')[f]
            for yy in range(fh):
                for xx in range(fw):
                    if s.px[fx + xx, fy + yy][3] == 0:
                        s.px[fx + xx, fy + yy] = bub
    return img
