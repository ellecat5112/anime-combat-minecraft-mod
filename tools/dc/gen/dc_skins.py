"""Default 64x64 skins for DC characters, painted from a short costume spec.

Builds on the Seven Deadly Sins painter (which builds on the Bleach one: face, hair, casual clothes,
robes, cloaks, armour) and adds superhero costumes: a bodysuit with chest emblem, trunks, belt,
gloves and boots, a cape down the back, cowls (the Bat's ears, the Flash's winged cowl), domino
masks, helmets and hoods, Lantern uniforms, alien skin (Martian green, Tamaranean gold) and the
glowing eyes of the powerful. Players can still replace any skin with the mod's Skins screen.

Spec keys: outfit ('super', 'armor', 'suit', 'casual', 'robe', 'military', 'lantern', 'bare', 'dress', 'cloak'...),
suit / accent / trunks / belt / gloves / boots / cape colours, emblem (shape) + emblem_color + emblem_bg,
cowl ('bat', 'flash', 'full', 'domino', 'helmet', 'hood', 'visor', 'tiara', 'crown', 'skull', 'mohawk_helm'),
cowl_color, hair, eyes, skin, glow_eyes, plus the SDS/Bleach face keys (beard, glasses, scar...).
"""
import kit  # noqa: F401
from sds_skins import paint as sds_paint, _overlay, _clear
from skins import Skin, faces, H

SDS_OUTFITS = {'knight', 'vest', 'dress', 'robe', 'cloak', 'bare', 'jacket', 'creature', 'casual'}

# 8x(5..6) emblems painted on the chest front (rows top-down); '#' = emblem colour, 'o' = background
EMBLEMS = {
    'S': ['.oooooo.', 'o######o', 'o#o.....', '.o####o.', '.....o#o', '.o####o.', '..oooo..'],
    'bat': ['........', '#..##..#', '########', '.######.', '..#..#..'],
    'bat_oval': ['.oooooo.', 'o#.##.#o', 'o######o', 'oo####oo', '.o#oo#o.', '..oooo..'],
    'lightning': ['.oooooo.', 'o...##.o', 'o..##..o', 'o.####.o', 'o..##..o', 'o.##...o', '.oooooo.'],
    'lantern': ['.######.', '#o....o#', '#o####o#', '#o....o#', '.######.', '..####..'],
    'W': ['........', '#..##..#', '#..##..#', '.##..##.', '.#....#.'],
    'eagle': ['........', '###..###', '.######.', '...##...', '..#..#..'],
    'star': ['...##...', '...##...', '########', '.######.', '..#..#..', '.#....#.'],
    'circle': ['..####..', '.#oooo#.', '#oooooo#', '#oooooo#', '.#oooo#.', '..####..'],
    'diamond': ['...##...', '..#oo#..', '.#oooo#.', '..#oo#..', '...##...'],
    'arrow': ['......##', '.....###', '....###.', '#.###...', '.##.....'],
    'hourglass': ['.######.', '..####..', '...##...', '..####..', '.######.'],
    'scarab': ['..####..', '.#o##o#.', '########', '.######.', '.#.##.#.'],
    'atom': ['#..##..#', '.#.##.#.', '########', '.#.##.#.', '#..##..#'],
    'hawk': ['#......#', '##.##.##', '.######.', '..####..', '...##...'],
    'skull': ['.######.', '#o##o##.', '########', '.#.##.#.', '..####..'],
    'question': ['..####..', '.#....#.', '.....#..', '....#...', '........', '....#...'],
    'stripe': ['########', '........', '########'],
    'R': ['######..', '#....#..', '######..', '#..#....', '#...#...'],
    'T': ['########', '...##...', '...##...', '...##...'],
    'flame': ['...#....', '..##.#..', '.######.', '.######.', '..####..'],
    'shield': ['########', '#o#o#o##', '#oooooo#', '.#oooo#.', '..####..'],
}


def _skin(img, seed):
    s = Skin(seed + 23)
    s.img = img
    s.px = img.load()
    return s


def emblem(s, shape, col, bg=None, y0=1, part='body'):
    rows = EMBLEMS.get(shape)
    if not rows:
        return
    c, b = H(col), H(bg) if bg else None
    for yy, row in enumerate(rows):
        for xx, ch in enumerate(row):
            if ch == '#':
                s.rect(part, 'front', xx, y0 + yy, 1, 1, c, noise=0.02)
            elif ch == 'o' and b:
                s.rect(part, 'front', xx, y0 + yy, 1, 1, b, noise=0.02)


def cowl(s, kind, col, skin_col, eyes='#F2F2F4'):
    c = H(col)
    white = H(eyes)
    if kind in ('bat', 'full', 'flash', 'helmet', 'mohawk_helm', 'skull'):
        s.fill('head', c, face=['top', 'left', 'right', 'back'])
        s.rect('head', 'front', 0, 0, 8, 5, c)
        if kind in ('bat', 'flash'):            # jaw left bare
            s.rect('head', 'front', 0, 5, 8, 3, H(skin_col))
            s.rect('head', 'front', 0, 5, 1, 3, c)
            s.rect('head', 'front', 7, 5, 1, 3, c)
        else:
            s.rect('head', 'front', 0, 5, 8, 3, c)
        s.rect('head', 'front', 1, 3, 2, 1, white)
        s.rect('head', 'front', 5, 3, 2, 1, white)
        if kind == 'bat':                       # the ears
            s.rect('hat', 'top', 1, 3, 1, 2, c)
            s.rect('hat', 'top', 6, 3, 1, 2, c)
            s.rect('hat', 'front', 1, 0, 1, 2, c)
            s.rect('hat', 'front', 6, 0, 1, 2, c)
        if kind == 'flash':                     # the little lightning wings
            for f in ('right', 'left'):
                s.rect('hat', f, 3, 2, 2, 1, H('#F0C820'))
                s.rect('hat', f, 4, 3, 2, 1, H('#F0C820'))
        if kind == 'mohawk_helm':
            s.rect('hat', 'top', 3, 0, 2, 8, H('#C8C8D0'))
        if kind == 'skull':
            s.rect('head', 'front', 1, 2, 2, 2, H('#101014'))
            s.rect('head', 'front', 5, 2, 2, 2, H('#101014'))
            s.rect('head', 'front', 2, 6, 4, 1, H('#E8E4D8'))
    elif kind == 'domino':
        s.rect('head', 'front', 0, 3, 8, 2, c)
        s.rect('head', 'front', 1, 3, 2, 1, white)
        s.rect('head', 'front', 5, 3, 2, 1, white)
    elif kind == 'visor':
        s.rect('hat', 'front', 0, 3, 8, 2, c)
        s.rect('hat', 'left', 0, 3, 3, 1, c)
        s.rect('hat', 'right', 5, 3, 3, 1, c)
    elif kind == 'hood':
        s.fill('hat', c, face=['top', 'left', 'right', 'back'])
        s.rect('hat', 'front', 0, 0, 8, 2, c)
        s.rect('hat', 'front', 0, 0, 1, 7, c)
        s.rect('hat', 'front', 7, 0, 1, 7, c)
    elif kind == 'tiara':
        s.rect('hat', 'front', 1, 1, 6, 1, c)
        s.rect('hat', 'front', 3, 0, 2, 2, c)
        s.rect('hat', 'front', 3, 0, 2, 1, H('#C81A2A'))
    elif kind == 'crown':
        for xx in range(0, 8, 2):
            s.rect('hat', 'front', xx, 0, 1, 2, c)
        s.rect('hat', 'front', 0, 1, 8, 1, c)
        s.rect('hat', 'left', 0, 1, 8, 1, c)
        s.rect('hat', 'right', 0, 1, 8, 1, c)
    elif kind == 'horns':
        s.rect('hat', 'front', 0, 0, 1, 3, c)
        s.rect('hat', 'front', 7, 0, 1, 3, c)
        s.rect('hat', 'top', 0, 0, 1, 2, c)
        s.rect('hat', 'top', 7, 0, 1, 2, c)
    elif kind == 'wings':                        # Hawkman's helm / Hermes wings
        s.fill('hat', c, face=['top'], rows=(0, 8))
        s.rect('hat', 'front', 0, 0, 8, 3, c)
        for f in ('right', 'left'):
            s.rect('hat', f, 0, 0, 8, 2, c)
            s.rect('hat', f, 4, 2, 4, 1, c)


def paint(spec, seed=1):
    spec = dict(spec)
    outfit = spec.get('outfit', 'super')
    alien = spec.get('skin', '#F2D2B6')
    base = {k: v for k, v in spec.items() if k in ('skin', 'hair', 'eyes', 'style', 'beard', 'glasses', 'scar', 'tattoo', 'moustache',
                                                    'top', 'bottom', 'sleeve', 'dress', 'robe', 'cloak', 'plate', 'trim', 'vest', 'jacket',
                                                    'makeup', 'marks', 'eyepatch')}
    base['outfit'] = outfit if outfit in SDS_OUTFITS else 'casual'
    if outfit not in SDS_OUTFITS:
        base.setdefault('sleeve', '12')
    img = sds_paint(base, seed)
    s = _skin(img, seed)
    black = H('#1C1C22')
    suit = H(spec.get('suit', '#2A4AB0'))
    acc = spec.get('accent', '#C81A2A')

    if outfit in ('super', 'lantern', 'speed'):
        s.fill('body', suit)
        for p in ('rarm', 'larm'):
            s.fill(p, suit)
        for p in ('rleg', 'lleg'):
            s.fill(p, H(spec.get('legs', spec.get('suit', '#2A4AB0'))))
        if outfit == 'lantern':                   # black shoulders and sides, coloured chest and legs
            side = H(spec.get('accent', '#1C1C22'))
            s.fill('body', side, face=['left', 'right'])
            s.rect('body', 'front', 0, 0, 8, 2, side)
            s.rect('body', 'back', 0, 0, 8, 2, side)
            for p in ('rarm', 'larm'):
                s.fill(p, side, rows=(0, 7))
            for p in ('rleg', 'lleg'):
                s.fill(p, side, face=['left', 'right'])
        if outfit == 'speed':                     # lightning down the arms and legs
            for p in ('rarm', 'larm', 'rleg', 'lleg'):
                s.rect(p, 'front', 1, 3, 2, 1, H(spec.get('bolt', '#F0C820')))
                s.rect(p, 'front', 2, 4, 1, 1, H(spec.get('bolt', '#F0C820')))
        if spec.get('trunks'):
            t = H(spec['trunks'])
            for p in ('rleg', 'lleg'):
                s.fill(p, t, rows=(0, 3))
            s.rect('body', 'front', 0, 10, 8, 2, t)
            s.rect('body', 'back', 0, 10, 8, 2, t)
        if spec.get('belt'):
            b = H(spec['belt'])
            for f in ('front', 'back', 'left', 'right'):
                s.rect('body', f, 0, 9, 8, 1, b)
            if spec.get('buckle'):
                s.rect('body', 'front', 3, 9, 2, 1, H(spec['buckle']))
        if spec.get('gloves'):
            g = H(spec['gloves'])
            for p in ('rarm', 'larm'):
                s.fill(p, g, rows=(int(spec.get('glove_len', 8)), 12))
        if spec.get('boots'):
            bt = H(spec['boots'])
            for p in ('rleg', 'lleg'):
                s.fill(p, bt, rows=(int(spec.get('boot_len', 7)), 12))
                s.fill(p, bt, face='bottom')
        if spec.get('sleeveless'):
            for p in ('rarm', 'larm'):
                s.fill(p, H(alien), rows=(0, int(spec.get('glove_len', 8))))
        if spec.get('bare_legs'):
            for p in ('rleg', 'lleg'):
                s.fill(p, H(alien), rows=(3, int(spec.get('boot_len', 7))))
        if spec.get('stripes'):                   # side stripes (Nightwing, Robin, Static)
            st = H(spec['stripes'])
            s.rect('body', 'front', 0, 0, 1, 9, st)
            s.rect('body', 'front', 7, 0, 1, 9, st)
            for p in ('rarm', 'larm'):
                s.rect(p, 'front', 0, 0, 1, 12, st)
    elif outfit == 'armor':                        # powered / plate armour (Steel, Cyborg, Lex's warsuit, Darkseid)
        plate = H(spec.get('suit', '#8A8E96'))
        trim = H(spec.get('accent', '#3A3E46'))
        for p in ('body', 'rarm', 'larm', 'rleg', 'lleg'):
            s.fill(p, plate, noise=0.1)
        _overlay(s, 'jacket', plate)
        s.rect('jacket', 'front', 0, 0, 8, 1, trim)
        s.rect('jacket', 'front', 3, 1, 2, 8, trim)
        s.rect('jacket', 'front', 0, 9, 8, 1, trim)
        for p in ('rsleeve', 'lsleeve'):
            _overlay(s, p, plate, rows=(0, 4))
            s.fill(p, trim, rows=(3, 4))
        for p in ('rpants', 'lpants'):
            _overlay(s, p, plate, rows=(0, 5), face=['front', 'right', 'left'])
        if spec.get('core'):
            s.rect('jacket', 'front', 3, 3, 2, 2, H(spec['core']))
    elif outfit == 'suit':                         # business suit (Lex Luthor, Clark Kent, the Penguin)
        st = H(spec.get('suit', '#2A2A34'))
        s.fill('body', st)
        s.rect('body', 'front', 3, 0, 2, 6, H(spec.get('shirt', '#F2F0EA')))
        s.rect('body', 'front', 3, 1, 2, 5, H(spec.get('tie', acc)))
        s.rect('body', 'front', 3, 0, 2, 1, H(spec.get('shirt', '#F2F0EA')))
        for p in ('rarm', 'larm'):
            s.fill(p, st, rows=(0, 11))
        for p in ('rleg', 'lleg'):
            s.fill(p, st)
            s.fill(p, black, rows=(11, 12))
    elif outfit == 'military':                     # uniforms, tactical gear (Suicide Squad, Checkmate, Kobra)
        st = H(spec.get('suit', '#4A5A3A'))
        s.fill('body', st)
        s.rect('body', 'front', 0, 2, 8, 6, H(spec.get('vest', '#2A2C30')))
        for p in ('rarm', 'larm'):
            s.fill(p, st, rows=(0, 11))
        for p in ('rleg', 'lleg'):
            s.fill(p, st)
            s.fill(p, black, rows=(9, 12))
        s.rect('body', 'front', 0, 9, 8, 1, black)
    elif outfit == 'robe' and spec.get('robe_trim'):
        s.rect('body', 'front', 3, 0, 2, 12, H(spec['robe_trim']))
    elif outfit == 'cloak':
        pass

    if spec.get('emblem'):
        emblem(s, spec['emblem'], spec.get('emblem_color', acc), spec.get('emblem_bg'), y0=int(spec.get('emblem_y', 1)))
    if spec.get('back_emblem'):
        rows = EMBLEMS.get(spec['back_emblem'])
        if rows:
            for yy, row in enumerate(rows):
                for xx, ch in enumerate(row):
                    if ch == '#':
                        s.rect('body', 'back', xx, 2 + yy, 1, 1, H(spec.get('emblem_color', acc)))
    if spec.get('cape'):                          # a cape: painted down the back and over the jacket layer's back
        c = H(spec['cape'])
        s.fill('body', c, face='back')
        s.fill('jacket', c, face='back')
        s.rect('jacket', 'left', 2, 0, 2, 12, c)
        s.rect('jacket', 'right', 0, 0, 2, 12, c)
        s.rect('jacket', 'front', 0, 0, 1, 1, c)
        s.rect('jacket', 'front', 7, 0, 1, 1, c)
        for p in ('rpants', 'lpants'):
            s.fill(p, c, face='back', rows=(0, 8))
        if spec.get('cape_lining'):
            s.rect('jacket', 'left', 1, 0, 1, 12, H(spec['cape_lining']))
            s.rect('jacket', 'right', 2, 0, 1, 12, H(spec['cape_lining']))
    if spec.get('jacket_over'):                   # leather jacket over the suit (Superboy, Red Hood, Constantine's trenchcoat)
        jc = H(spec['jacket_over'])
        _overlay(s, 'jacket', jc)
        _clear(s, 'jacket', 'front', 2, 4)
        for p in ('rsleeve', 'lsleeve'):
            _overlay(s, p, jc, rows=(0, 10))
        if spec.get('long_coat'):
            for p in ('rpants', 'lpants'):
                _overlay(s, p, jc, rows=(0, 8), face=['right', 'left', 'back'])
    if spec.get('cowl'):
        cowl(s, spec['cowl'], spec.get('cowl_color', spec.get('suit', '#2A2A34')), alien,
             eyes=spec.get('lens', '#F2F2F4'))
    if spec.get('glow_eyes'):
        g = H(spec['glow_eyes'])
        s.rect('head', 'front', 1, 4, 2, 1, g)
        s.rect('head', 'front', 5, 4, 2, 1, g)
        s.rect('hat', 'front', 1, 4, 2, 1, g)
        s.rect('hat', 'front', 5, 4, 2, 1, g)
    if spec.get('ring'):                          # a Lantern ring on the right hand
        s.rect('rarm', 'front', 1, 11, 2, 1, H(spec['ring']))
    if spec.get('lantern_eyes'):                  # the corps' glow over the eyes
        s.rect('head', 'front', 1, 3, 6, 2, H(spec['lantern_eyes']))
    if spec.get('veins'):                         # Black Lantern, Venom
        v = H(spec['veins'])
        for p in ('head', 'body', 'rarm', 'larm'):
            s.rect(p, 'front', 1, 5 if p == 'head' else 2, 1, 3, v)
            s.rect(p, 'front', 5, 6 if p == 'head' else 6, 1, 2, v)
    if spec.get('lightning_aura'):                # Speed Force crackle on the overlay layer
        g = H(spec['lightning_aura'])
        for p in ('rsleeve', 'lsleeve', 'rpants', 'lpants'):
            s.rect(p, 'front', 0, 4, 1, 2, g)
            s.rect(p, 'front', 1, 6, 1, 2, g)
            s.rect(p, 'front', 2, 8, 1, 2, g)
    if spec.get('cracks'):                        # Doomsday's bone spurs, Darkseid's stone skin
        c = H(spec['cracks'])
        for p in ('body', 'rarm', 'larm', 'rleg', 'lleg'):
            for k in range(3):
                s.rect(p, 'front', (k * 3 + 1) % 4 if p != 'body' else (k * 3 + 1) % 8, 2 + k * 3, 1, 2, c)
    if spec.get('spikes'):                        # bone spikes on the overlay
        c = H(spec['spikes'])
        for p in ('rsleeve', 'lsleeve'):
            s.rect(p, 'right', 1, 2, 2, 1, c)
            s.rect(p, 'left', 1, 2, 2, 1, c)
        s.rect('jacket', 'back', 1, 2, 1, 1, c)
        s.rect('jacket', 'back', 6, 2, 1, 1, c)
    if spec.get('wings_back'):                    # Hawkman's wings folded down the back
        c = H(spec['wings_back'])
        s.fill('jacket', c, face='back')
        s.rect('jacket', 'left', 2, 0, 2, 10, c)
        s.rect('jacket', 'right', 0, 0, 2, 10, c)
    if spec.get('clown'):                         # the Joker's white face, green hair, red grin
        s.fill('head', H('#F4F4F2'), face='front', rows=(2, 8))
        s.rect('head', 'front', 2, 6, 4, 1, H('#C81A2A'))
        s.rect('head', 'front', 1, 5, 1, 1, H('#C81A2A'))
        s.rect('head', 'front', 6, 5, 1, 1, H('#C81A2A'))
    if spec.get('stitch'):
        s.rect('head', 'front', 4, 0, 1, 8, H('#5A3A2A'))
    return s.img
