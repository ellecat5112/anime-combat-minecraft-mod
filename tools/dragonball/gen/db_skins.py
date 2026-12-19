"""Default 64x64 skins for Dragon Ball characters, painted from a short spec.

Builds on the One Piece painter (tools/onepiece/gen/op_skins.py, itself on the SDS and Bleach painters: face, hair,
casual clothes, robes, suits, kimono...) and adds this pack's outfits: martial arts gi with undershirt, sash and
wristbands (Turtle, Crane, Demon schools), Saiyan battle armour with shoulder plates over a bodysuit, Frieza Race
bodies with their gem plates, Namekian green skin with pink muscle and a cape, Majin pink rubber, Red Ribbon and
Capsule Corp uniforms, Angel robes and the God of Destruction's dress. A `kanji` puts the school's symbol on the chest
and back. Players can still swap any skin in the mod's Skins screen.
"""
import kit  # noqa: F401
from op_skins import paint as op_paint, _skin
from sds_skins import _overlay
from skins import H

GI_SYMBOL = {'turtle': '#1C1C22', 'goku': '#1C1C22', 'crane': '#1C1C22', 'demon': '#1C1C22', 'kaio': '#1C1C22'}


def _symbol(s, part, face, x0, y0, col):
    """A small round school badge with a mark inside."""
    for dy in range(3):
        for dx in range(3):
            s.rect(part, face, x0 + dx, y0 + dy, 1, 1, H('#F4F2EA') if (dx, dy) != (1, 1) else H(col), noise=0)


def paint(spec, seed=1):
    spec = dict(spec)
    outfit = spec.get('outfit', 'casual')
    base = dict(spec)
    if outfit in ('gi', 'armor', 'frieza', 'namek', 'majin', 'uniform', 'angel', 'destroyer', 'android', 'bodysuit', 'kai'):
        base['outfit'] = 'casual'
    img = op_paint(base, seed)
    s = _skin(img, seed)
    sk = H(spec.get('skin', '#F2D2B6'))
    top, bottom = H(spec.get('top', '#F07A1E')), H(spec.get('bottom', spec.get('top', '#F07A1E')))
    under = H(spec.get('under', '#2A4AB0'))
    black, white = H('#1C1C22'), H('#F2F2F4')
    if outfit == 'gi':
        s.fill('body', top)
        s.rect('body', 'front', 2, 0, 4, 3, under)                    # undershirt in the gi's V
        s.rect('body', 'front', 3, 3, 2, 1, under)
        s.fill('body', H(spec.get('sash', spec.get('under', '#2A4AB0'))), rows=(8, 9))
        for p in ('rarm', 'larm'):
            if spec.get('sleeveless', True):
                s.fill(p, sk)
                s.fill(p, under if spec.get('undersleeve') else sk, rows=(0, 4))
            else:
                s.fill(p, top, rows=(0, 5))
            s.fill(p, H(spec.get('wrist', spec.get('under', '#2A4AB0'))), rows=(9, 11))
        for p in ('rleg', 'lleg'):
            s.fill(p, bottom)
            s.fill(p, H(spec.get('boots', '#2A4AB0')), rows=(9, 12))
            s.fill(p, H('#C82020') if spec.get('boot_trim', True) else H(spec.get('boots', '#2A4AB0')), rows=(9, 10))
        if spec.get('kanji'):
            _symbol(s, 'body', 'front', 0, 1, GI_SYMBOL.get(spec['kanji'], '#1C1C22'))
            s.rect('body', 'back', 2, 2, 4, 4, H('#F4F2EA'))
            s.rect('body', 'back', 3, 3, 2, 2, black)
    elif outfit in ('armor', 'bodysuit'):                             # Saiyan / Frieza Force battle armour
        suit = H(spec.get('suit', '#1E2A6A'))
        plate = H(spec.get('plate', '#F0EEE6'))
        pad = H(spec.get('pad', '#C8A040'))
        s.fill('body', suit)
        for p in ('rarm', 'larm'):
            s.fill(p, suit if spec.get('long_sleeves') else sk)
            s.fill(p, suit, rows=(0, 3))
            s.fill(p, white, rows=(9, 12))                             # gloves
        for p in ('rleg', 'lleg'):
            s.fill(p, suit)
            s.fill(p, white, rows=(8, 12))                             # boots
            s.fill(p, pad, rows=(8, 9))
        if outfit == 'armor':
            _overlay(s, 'jacket', plate)
            s.rect('jacket', 'front', 0, 9, 8, 3, pad)                 # belly band
            for p in ('rsleeve', 'lsleeve'):
                s.fill(p, pad, rows=(0, 2))                            # shoulder plates
            if spec.get('scouter'):
                s.rect('hat', 'left', 1, 3, 3, 2, H('#30D050'))
    elif outfit == 'frieza':                                          # Frieza Race natural armour
        body = H(spec.get('body', '#F4F2F4'))
        gem = H(spec.get('gem', '#7A3AAA'))
        s.fill('head', body)
        s.rect('head', 'top', 1, 1, 6, 6, gem)
        s.fill('body', body)
        s.rect('body', 'front', 2, 1, 4, 3, gem)
        s.rect('body', 'back', 2, 1, 4, 3, gem)
        for p in ('rarm', 'larm', 'rleg', 'lleg'):
            s.fill(p, body)
            s.fill(p, gem, rows=(0, 2))
        s.rect('head', 'front', 1, 3, 2, 1, H(spec.get('eyes', '#C82020')))
        s.rect('head', 'front', 5, 3, 2, 1, H(spec.get('eyes', '#C82020')))
        s.rect('head', 'front', 2, 6, 4, 1, H('#5A2A4A'))
    elif outfit == 'namek':
        green, pink = H(spec.get('skin', '#5AAA3A')), H('#E8A0A0')
        s.fill('head', green)
        s.rect('head', 'front', 1, 3, 2, 1, black)
        s.rect('head', 'front', 5, 3, 2, 1, black)
        s.fill('body', H(spec.get('top', '#5A2A8A')))
        s.fill('body', H(spec.get('sash', '#3A9ADA')), rows=(8, 9))
        for p in ('rarm', 'larm'):
            s.fill(p, green)
            s.fill(p, pink, face=('front', 'back'), rows=(2, 8))
            s.fill(p, H('#C82020'), rows=(9, 11))
        for p in ('rleg', 'lleg'):
            s.fill(p, H(spec.get('top', '#5A2A8A')))
            s.fill(p, H('#8A5A2A'), rows=(10, 12))
        if spec.get('cape', True):
            _overlay(s, 'jacket', H('#F4F2EA'))
            s.rect('jacket', 'front', 2, 0, 4, 12, H(spec.get('top', '#5A2A8A')))
    elif outfit == 'majin':
        pink = H(spec.get('skin', '#F0A0C0'))
        s.fill('head', pink)
        s.rect('head', 'front', 1, 3, 2, 1, black)
        s.rect('head', 'front', 5, 3, 2, 1, black)
        s.fill('body', pink if spec.get('bare') else H(spec.get('top', '#5A2A8A')))
        s.fill('body', H('#F4F2EA'), rows=(9, 12))
        s.rect('body', 'front', 3, 9, 2, 2, H('#E8C040'))              # M belt buckle
        for p in ('rarm', 'larm'):
            s.fill(p, pink)
            s.fill(p, H('#F4F2EA'), rows=(8, 12))
        for p in ('rleg', 'lleg'):
            s.fill(p, H(spec.get('bottom', '#F4F2EA')))
            s.fill(p, H('#1C1C22'), rows=(10, 12))
    elif outfit == 'uniform':                                         # Red Ribbon, Capsule Corp, Pride Troopers, Time Patrol
        col = H(spec.get('top', '#C82020'))
        s.fill('body', col)
        for p in ('rarm', 'larm'):
            s.fill(p, col, rows=(0, 9))
        for p in ('rleg', 'lleg'):
            s.fill(p, H(spec.get('bottom', '#3A3A42')))
            s.fill(p, black, rows=(10, 12))
        if spec.get('logo'):
            s.rect('body', 'front', 1, 2, 3, 2, H(spec['logo']))
    elif outfit in ('angel', 'destroyer', 'kai'):
        robe = H(spec.get('top', '#2A2A8A' if outfit == 'angel' else '#1C1C22'))
        trim = H(spec.get('trim', '#E8C040'))
        s.fill('body', robe)
        s.rect('body', 'front', 0, 0, 8, 2, trim)
        s.fill('body', trim, rows=(8, 9))
        for p in ('rarm', 'larm'):
            s.fill(p, sk)
            s.fill(p, robe, rows=(0, 4))
            s.fill(p, trim, rows=(9, 11))
        for p in ('rleg', 'lleg'):
            s.fill(p, H(spec.get('bottom', '#F4F2EA' if outfit == 'destroyer' else '#3A2A6A')))
            s.fill(p, black, rows=(10, 12))
        if outfit == 'angel':
            s.rect('hat', 'front', 0, 0, 8, 1, H('#3A6AC8'))
    elif outfit == 'android':
        s.fill('body', H(spec.get('top', '#2A4AB0')))
        s.rect('body', 'front', 2, 2, 4, 3, H('#C82020'))             # Red Ribbon badge
        s.rect('body', 'front', 3, 3, 2, 1, white)
        for p in ('rarm', 'larm'):
            s.fill(p, H(spec.get('top', '#2A4AB0')), rows=(0, 5))
        for p in ('rleg', 'lleg'):
            s.fill(p, H(spec.get('bottom', '#1E2A5A')))
            s.fill(p, H('#8A5A2A'), rows=(10, 12))
    if spec.get('tail'):
        s.rect('body', 'back', 3, 9, 2, 3, H(spec['tail']))
    if spec.get('halo'):
        s.rect('hat', 'top', 1, 1, 6, 6, H('#F8E880'))
        s.rect('hat', 'top', 2, 2, 4, 4, (0, 0, 0, 0))
    if spec.get('antennae'):
        s.rect('hat', 'front', 2, 0, 1, 1, H(spec.get('skin', '#5AAA3A')))
        s.rect('hat', 'front', 5, 0, 1, 1, H(spec.get('skin', '#5AAA3A')))
    if spec.get('third_eye'):
        s.rect('head', 'front', 3, 1, 2, 1, H(spec['third_eye']))
    if spec.get('aura_tint'):                                        # transformation glow on the skin (gold, red, blue...)
        tint = H(spec['aura_tint'])
        px = s.img.load()
        for y in range(64):
            for x in range(64):
                r, g, b, a = px[x, y]
                if a:
                    px[x, y] = (int(r * 0.8 + tint[0] * 0.2), int(g * 0.8 + tint[1] * 0.2), int(b * 0.8 + tint[2] * 0.2), a)
    return s.img
