"""Default 64x64 skins for Bleach characters, painted from a short outfit/hair spec.
Players can replace any of them with the mod's drag-and-drop Skins screen."""
import random
from PIL import Image

# (x, y, w, h, d) for box-UV parts of the 64x64 player skin, base and overlay layers
PARTS = {
    'head': (0, 0, 8, 8, 8), 'hat': (32, 0, 8, 8, 8),
    'body': (16, 16, 8, 12, 4), 'jacket': (16, 32, 8, 12, 4),
    'rarm': (40, 16, 4, 12, 4), 'rsleeve': (40, 32, 4, 12, 4),
    'larm': (32, 48, 4, 12, 4), 'lsleeve': (48, 48, 4, 12, 4),
    'rleg': (0, 16, 4, 12, 4), 'rpants': (0, 32, 4, 12, 4),
    'lleg': (16, 48, 4, 12, 4), 'lpants': (0, 48, 4, 12, 4),
}


def H(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def faces(part):
    x, y, w, h, d = PARTS[part]
    return {
        'top': (x + d, y, w, d), 'bottom': (x + d + w, y, w, d),
        'right': (x, y + d, d, h), 'front': (x + d, y + d, w, h),
        'left': (x + d + w, y + d, d, h), 'back': (x + 2 * d + w, y + d, w, h),
    }


class Skin:
    def __init__(self, seed):
        self.img = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
        self.px = self.img.load()
        self.rnd = random.Random(seed)

    def fill(self, part, color, face=None, rows=None, noise=0.06):
        for f, (x, y, w, h) in faces(part).items():
            if face and f not in (face if isinstance(face, (list, tuple)) else [face]):
                continue
            for yy in range(h):
                if rows and not (rows[0] <= yy < rows[1]):
                    continue
                for xx in range(w):
                    self.put(x + xx, y + yy, color, noise)

    def put(self, x, y, color, noise=0.0):
        if color is None:
            self.px[x, y] = (0, 0, 0, 0); return
        f = 1 + (self.rnd.random() - 0.5) * noise
        self.px[x, y] = tuple(max(0, min(255, int(c * f))) for c in color[:3]) + (color[3],)

    def rect(self, part, face, x0, y0, w, h, color, noise=0.04):
        fx, fy, fw, fh = faces(part)[face]
        for yy in range(y0, y0 + h):
            for xx in range(x0, x0 + w):
                if 0 <= xx < fw and 0 <= yy < fh:
                    self.put(fx + xx, fy + yy, color, noise)


def paint(spec, seed=1):
    s = Skin(seed)
    skin = H(spec.get('skin', '#F2D2B6'))
    hair = H(spec.get('hair', '#1A1A1E'))
    eyes = H(spec.get('eyes', '#3A2A1A'))
    outfit = spec.get('outfit', 'shinigami')
    black, white = H('#1C1C22'), H('#F2F0EA')
    # ---- base body
    s.fill('head', skin)
    for p in ('rarm', 'larm'):
        s.fill(p, skin)
    s.fill('body', skin)
    s.fill('rleg', skin); s.fill('lleg', skin)
    # ---- outfit
    top = H(spec.get('top', '#1C1C22'))
    bottom = H(spec.get('bottom', '#1C1C22'))
    if outfit in ('shinigami', 'captain', 'lieutenant'):
        s.fill('body', top)
        s.rect('body', 'front', 2, 0, 4, 3, white)          # white undershirt V
        s.rect('body', 'front', 3, 3, 2, 1, white)
        s.rect('body', 'front', 0, 7, 8, 1, H(spec.get('sash', '#E8E4D8')))  # obi
        for p in ('rarm', 'larm'):
            s.fill(p, top, rows=(0, 10))
        for p in ('rleg', 'lleg'):
            s.fill(p, bottom)
            s.fill(p, white, rows=(10, 12))                   # tabi
            s.fill(p, H('#C8B07A'), face='bottom')            # waraji
    elif outfit == 'arrancar':
        s.fill('body', white)
        s.rect('body', 'front', 3, 0, 2, 6, skin if spec.get('open') else white)
        s.rect('body', 'front', 0, 7, 8, 2, black)            # black sash
        s.rect('body', 'front', 0, 0, 8, 1, black)
        for p in ('rarm', 'larm'):
            s.fill(p, white, rows=(0, 10))
            s.fill(p, black, rows=(9, 10))
        for p in ('rleg', 'lleg'):
            s.fill(p, white)
            s.fill(p, black, rows=(10, 12))
    elif outfit == 'quincy':
        s.fill('body', white)
        s.rect('body', 'front', 3, 2, 2, 7, H('#3A6AD0'))
        s.rect('body', 'front', 1, 4, 6, 2, H('#3A6AD0'))
        for p in ('rarm', 'larm'):
            s.fill(p, white, rows=(0, 11))
        for p in ('rleg', 'lleg'):
            s.fill(p, white); s.fill(p, H('#2A2A34'), rows=(10, 12))
    elif outfit == 'student':
        s.fill('body', H(spec.get('top', '#8E8C98')))
        s.rect('body', 'front', 3, 0, 2, 2, white)
        s.rect('body', 'front', 3, 2, 2, 6, H('#C8202C') if spec.get('tie') else white)
        for p in ('rarm', 'larm'):
            s.fill(p, H(spec.get('top', '#8E8C98')), rows=(0, 9))
        for p in ('rleg', 'lleg'):
            s.fill(p, bottom); s.fill(p, H('#3A2418'), rows=(11, 12))
    elif outfit == 'casual':
        s.fill('body', top)
        for p in ('rarm', 'larm'):
            s.fill(p, top, rows=(0, int(spec.get('sleeve', 5))))
        for p in ('rleg', 'lleg'):
            s.fill(p, bottom); s.fill(p, black, rows=(11, 12))
    elif outfit == 'stealth':                                   # Onmitsukido
        s.fill('body', H('#1C1C22'))
        s.rect('body', 'front', 0, 0, 8, 4, skin)
        s.rect('body', 'back', 0, 0, 8, 4, skin)
        for p in ('rarm', 'larm'):
            s.fill(p, H('#1C1C22'), rows=(4, 12))
        for p in ('rleg', 'lleg'):
            s.fill(p, H('#1C1C22'))
    # captain's haori: white overlay on body and arms, open at the front
    if outfit == 'captain':
        haori = H(spec.get('haori', '#F4F4F0'))
        s.fill('jacket', haori)
        s.rect('jacket', 'front', 2, 0, 4, 12, None)
        s.rect('jacket', 'front', 2, 0, 4, 12, None)
        for f in ('front',):
            fx, fy, fw, fh = faces('jacket')[f]
            for yy in range(fh):
                for xx in range(2, 6):
                    s.px[fx + xx, fy + yy] = (0, 0, 0, 0)
        for p in ('rsleeve', 'lsleeve'):
            s.fill(p, haori, rows=(0, 9))
        for p in ('rpants', 'lpants'):
            s.fill(p, haori, rows=(0, 6), face=['right', 'left', 'back', 'front'])
        if spec.get('division'):
            s.rect('jacket', 'back', 2, 2, 4, 5, black)
            s.rect('jacket', 'back', 3, 3, 2, 3, haori)
    if outfit == 'lieutenant':
        s.rect('larm', 'right', 0, 2, 4, 2, white)
        s.rect('larm', 'front', 0, 2, 4, 2, white)
        s.rect('larm', 'left', 0, 2, 4, 2, white)
        s.rect('larm', 'back', 0, 2, 4, 2, white)
    if spec.get('scarf'):
        c = H(spec['scarf'])
        s.rect('body', 'front', 0, 0, 8, 2, c)
        s.rect('body', 'back', 0, 0, 8, 2, c)
        s.rect('jacket', 'front', 0, 0, 2, 2, c); s.rect('jacket', 'front', 6, 0, 2, 2, c)
    if spec.get('coat'):                                       # Urahara's green coat
        c = H(spec['coat'])
        s.fill('jacket', c)
        fx, fy, fw, fh = faces('jacket')['front']
        for yy in range(fh):
            for xx in range(2, 6):
                s.px[fx + xx, fy + yy] = (0, 0, 0, 0)
        for p in ('rsleeve', 'lsleeve'):
            s.fill(p, c, rows=(0, 10))
        for p in ('rpants', 'lpants'):
            s.fill(p, c, rows=(0, 8), face=['right', 'left', 'back'])
        for xx in (0, 7):
            s.rect('jacket', 'front', xx, 0, 1, 12, H('#F2F0EA'))
    # ---- face
    if spec.get('fur'):
        s.fill('head', H(spec['fur']))
        s.fill('rarm', H(spec['fur']), rows=(10, 12)); s.fill('larm', H(spec['fur']), rows=(10, 12))
    s.rect('head', 'front', 1, 4, 2, 1, H('#FFFFFF'))
    s.rect('head', 'front', 5, 4, 2, 1, H('#FFFFFF'))
    s.rect('head', 'front', 2, 4, 1, 1, eyes)
    s.rect('head', 'front', 5, 4, 1, 1, eyes)
    s.rect('head', 'front', 3, 6, 2, 1, H('#A86A5A') if not spec.get('fur') else black)
    if spec.get('wolf'):
        s.rect('head', 'front', 2, 5, 4, 3, H('#C89A6A'))
        s.rect('head', 'front', 3, 5, 2, 1, black)
    # ---- hair
    style = spec.get('style', 'short')
    if style != 'bald':
        s.fill('head', hair, face='top')
        s.fill('head', hair, face=['right', 'left', 'back'], rows=(0, 3 if style in ('short', 'spiky') else 8))
        s.rect('head', 'front', 0, 0, 8, 2 if style != 'bangs' else 3, hair)
        if style in ('long', 'bob', 'hime', 'spiky_long'):
            s.fill('head', hair, face=['right', 'left', 'back'])
            s.rect('head', 'front', 0, 2, 1, 6, hair); s.rect('head', 'front', 7, 2, 1, 6, hair)
        if style in ('long', 'spiky_long'):
            s.rect('body', 'back', 0, 0, 8, 7, hair)
            s.rect('jacket', 'back', 0, 0, 8, 6, hair)
        if style in ('spiky', 'spiky_long', 'bells'):
            s.fill('hat', hair, face='top')
            for f in ('right', 'left', 'back'):
                fx, fy, fw, fh = faces('hat')[f]
                for xx in range(fw):
                    for yy in range(0, 2 + (xx * 7 + 3) % 3):
                        s.put(fx + xx, fy + yy, hair)
            fx, fy, fw, fh = faces('hat')['front']
            for xx in range(fw):
                for yy in range(0, 1 + (xx % 2)):
                    s.put(fx + xx, fy + yy, hair)
        if style == 'ponytail':
            s.rect('hat', 'back', 3, 2, 2, 6, hair)
        if style == 'bells':
            for xx in range(0, 8, 2):
                s.rect('hat', 'top', xx, xx % 4, 1, 1, H('#E8C830'))
    if spec.get('kenseikan'):
        s.rect('hat', 'left', 2, 1, 4, 1, white); s.rect('hat', 'right', 2, 1, 4, 1, white)
        s.rect('hat', 'front', 0, 1, 1, 1, white); s.rect('hat', 'front', 7, 1, 1, 1, white)
    if spec.get('eyepatch'):
        s.rect('head', 'front', 4, 3, 3, 3, black)
        s.rect('head', 'front', 0, 3, 8, 1, black)
    if spec.get('glasses'):
        s.rect('hat', 'front', 1, 4, 2, 1, H('#C8D8F0')); s.rect('hat', 'front', 5, 4, 2, 1, H('#C8D8F0'))
        s.rect('hat', 'front', 3, 4, 2, 1, black)
    if spec.get('mask'):
        m = spec['mask']; bone = H('#EEE8D8')
        if m == 'jaw':                                          # Grimmjow
            s.rect('hat', 'right', 3, 5, 4, 3, bone); s.rect('hat', 'front', 5, 5, 3, 3, bone)
            s.rect('hat', 'front', 5, 7, 3, 1, H('#F8F8F8'))
            s.rect('head', 'front', 5, 3, 3, 1, H('#2EA8A8'))
        elif m == 'helmet':                                     # Ulquiorra
            s.rect('hat', 'left', 1, 0, 6, 3, bone); s.rect('hat', 'top', 0, 0, 3, 8, bone)
            s.rect('head', 'front', 2, 5, 1, 3, H('#2E9A6A')); s.rect('head', 'front', 5, 5, 1, 3, H('#2E9A6A'))
        elif m == 'lower':                                      # Harribel
            s.rect('hat', 'front', 0, 5, 8, 3, bone); s.rect('hat', 'right', 4, 5, 4, 3, bone); s.rect('hat', 'left', 0, 5, 4, 3, bone)
        elif m == 'crown':                                      # Baraggan
            for xx in range(0, 8, 2):
                s.rect('hat', 'front', xx, 0, 1, 2, H('#E8C830'))
            s.rect('hat', 'front', 0, 1, 8, 1, H('#E8C830'))
        elif m == 'teeth':                                      # Nnoitra (eyepatch handled) / Yammy
            s.rect('hat', 'front', 1, 6, 6, 1, bone)
        elif m == 'glasses_frag':                               # Szayelaporro
            s.rect('hat', 'front', 1, 4, 6, 1, bone)
        elif m == 'horn':                                       # Hollow Ichigo / Vizard
            s.rect('hat', 'front', 0, 1, 8, 6, bone)
            s.rect('hat', 'front', 1, 4, 2, 1, black); s.rect('hat', 'front', 5, 4, 2, 1, black)
            s.rect('hat', 'front', 1, 1, 1, 6, H('#B01828')); s.rect('hat', 'front', 6, 1, 1, 6, H('#B01828'))
        elif m == 'helmet_full':                                # Komamura's helmet / Aaroniero
            s.fill('hat', H(spec.get('mask_color', '#3A3A44')))
            fx, fy, fw, fh = faces('hat')['front']
            for yy in range(3, 6):
                for xx in range(1, 7):
                    s.px[fx + xx, fy + yy] = (0, 0, 0, 0)
    if spec.get('paint'):                                       # Mayuri
        s.fill('head', H('#F2F2F4'), face='front', rows=(0, 8))
        s.rect('head', 'front', 0, 0, 8, 4, black)
        s.rect('head', 'front', 2, 4, 1, 1, H('#E8C030')); s.rect('head', 'front', 5, 4, 1, 1, H('#E8C030'))
        s.rect('head', 'front', 2, 6, 4, 1, H('#E8C030'))
        s.fill('hat', H('#3A3A9A'), face=['top', 'left', 'right'], rows=(0, 3))
    if spec.get('beard'):
        b = H(spec['beard'])
        s.rect('head', 'front', 1, 5, 6, 3, b)
        s.rect('body', 'front', 2, 0, 4, 6, b)
        s.rect('jacket', 'front', 2, 0, 4, 8, b)
    if spec.get('tattoo'):
        s.rect('head', 'front', 0, 2, 8, 1, black)
    if spec.get('hat'):                                         # Urahara's striped bucket hat
        c = H(spec['hat'])
        s.fill('hat', c, face=['top', 'left', 'right', 'back', 'front'], rows=(0, 3))
        s.fill('hat', H('#F2F0EA'), face=['left', 'right', 'back', 'front'], rows=(2, 3))
    if spec.get('crown_bells'):
        pass
    return s.img
