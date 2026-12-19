"""Every vessel on the One Piece wiki (its Ship Box pages) as a rideable machine on the vehicle framework.

Ships sail: they float on water, and crawl on land. The famous ones are built by hand from a
galleon kit (hull, decks, masts and sails, figurehead, cabin, paddles, cannons): the Going Merry and
her sheep's head, the Thousand Sunny with her lion and lawn deck, the whale-headed Moby Dick, the
Red Force, the Oro Jackson, Marine warships, Big Mom's Queen Mama Chanter, Kaido's Mammoth, the
yellow Polar Tang submarine. Every other wiki vessel gets the same kit with its own colours and
kind: a galleon, a submarine, a sea train, a Waver, a bike, a balloon or an island ship.
"""
import re

import kit  # noqa: F401
from rigs import Rig
import wikitext as W
from powers import A


# ============================================================================== kit
def hull(r, L, Wd, H, mat, deck='deck', trim=None, bow=0.35, stern_h=4):
    """Hull along z (front = -z), keel at y=24, tapering to a bow. Returns the deck y."""
    top = 24 - H
    n = 6
    for i in range(n):
        z0 = -L / 2 + i * L / n
        t = i / (n - 1)
        w = Wd * (0.55 + 0.45 * min(1.0, t / bow)) if t < bow else Wd
        r.cube('hull', (-w / 2, top, z0), (w, H, L / n + 0.01), mat)
        r.cube('hull', (-w / 2 + 0.6, top - 0.01, z0), (w - 1.2, 0.6, L / n), deck)
        if trim:
            r.cube('hull', (-w / 2 - 0.2, top, z0), (w + 0.4, 0.8, L / n), trim)
    r.cube('hull', (-Wd * 0.25, 24 - 1.2, -L / 2 - 1.2), (Wd * 0.5, 1.4, 1.4), mat)      # keel under the bow
    if stern_h:
        r.cube('hull', (-Wd / 2, top - stern_h, L / 2 - L / 6), (Wd, stern_h, L / 6), mat)  # raised quarterdeck
        r.cube('hull', (-Wd / 2 + 0.6, top - stern_h - 0.01, L / 2 - L / 6), (Wd - 1.2, 0.6, L / 6 - 0.6), deck)
    return top


def mast(r, name, z, h, top_y, sail, n_sails=2, sail_w=12, jolly=True, flag=None, x=0.0):
    r.bone(name, 'hull', (x, top_y, z), anim='sway', amp=0.08)
    r.cube(name, (x - 0.6, top_y - h, z - 0.6), (1.2, h, 1.2), 'mast')
    for k in range(n_sails):
        y = top_y - h + 2 + k * (h - 4) / max(1, n_sails)
        sh = (h - 6) / max(1, n_sails)
        w = sail_w * (0.8 if k == 0 and n_sails > 1 else 1.0)
        r.cube(name, (x - w / 2, y - 0.4, z - 1.2), (w, 0.6, 0.6), 'mast')       # yard
        r.cube(name, (x - w / 2 + 0.3, y, z - 1.0), (w - 0.6, sh, 0.4), sail)
        if jolly and k == n_sails - 1:
            r.cube(name, (x - 1.6, y + sh * 0.3, z - 1.1), (3.2, 2.6, 0.2), 'jolly_roger')
            r.cube(name, (x - 1.0, y + sh * 0.3 + 0.6, z - 1.15), (2.0, 1.2, 0.1), 'hull_white')
    if flag:
        r.cube(name, (x + 0.6, top_y - h, z - 0.2), (3.6, 2.2, 0.2), flag)


def figurehead(r, kind, L, top_y, mat=None):
    """Bow figureheads: sheep (Going Merry), lion (Thousand Sunny), whale (Moby Dick), dragon, skull, swan, shark..."""
    z = -L / 2 - 1.0
    y = top_y - 1
    r.bone('figure', 'hull', (0, y, z), anim='head', amp=0.2)
    if kind == 'sheep':
        r.cube('figure', (-2.4, y - 4.6, z - 4.4), (4.8, 4.4, 4.6), 'sheep_white')
        for s in (-1, 1):
            r.cube('figure', (s * 2.4 - (1.2 if s < 0 else 0), y - 5.2, z - 3.2), (1.2, 2.6, 2.6), 'sheep_white')    # curled horns
            r.cube('figure', (s * 2.4 - (1.0 if s < 0 else 0), y - 3.4, z - 3.2), (1.0, 1.0, 1.6), 'sheep_white')
        r.cube('figure', (-1.4, y - 3.8, z - 4.5), (0.8, 0.8, 0.2), 'hollow_black')
        r.cube('figure', (0.6, y - 3.8, z - 4.5), (0.8, 0.8, 0.2), 'hollow_black')
    elif kind == 'lion':
        r.cube('figure', (-4.4, y - 8.0, z - 3.6), (8.8, 8.8, 3.6), 'lion_mane')            # mane, sun-rays
        for i in range(8):
            r.cube('figure', (-5.4 + (i % 4) * 3.0, y - 9.6 + (i // 4) * 9.6, z - 3.2), (1.6, 1.2, 2.6), 'lion_mane')
        r.cube('figure', (-3.0, y - 6.6, z - 4.6), (6.0, 6.0, 1.4), 'lion_gold')             # face
        r.cube('figure', (-2.0, y - 5.4, z - 4.7), (1.0, 1.0, 0.2), 'hollow_black')
        r.cube('figure', (1.0, y - 5.4, z - 4.7), (1.0, 1.0, 0.2), 'hollow_black')
        r.cube('figure', (-1.6, y - 3.4, z - 4.7), (3.2, 0.6, 0.2), 'hull_red')
    elif kind == 'whale':
        r.cube('figure', (-5.0, y - 3.0, z - 6.0), (10.0, 6.0, 6.6), 'whale_white')
        r.cube('figure', (-4.0, y - 2.0, z - 6.2), (1.2, 1.2, 0.2), 'hollow_black')
        r.cube('figure', (2.8, y - 2.0, z - 6.2), (1.2, 1.2, 0.2), 'hollow_black')
        r.cube('figure', (-3.0, y + 1.0, z - 6.2), (6.0, 0.6, 0.2), 'hollow_black')
    elif kind == 'dragon':
        r.cube('figure', (-2.0, y - 7.0, z - 2.0), (4.0, 7.0, 3.0), mat or 'hull_red')
        r.cube('figure', (-2.2, y - 9.0, z - 6.0), (4.4, 3.0, 6.0), mat or 'hull_red')
        for s in (-1, 1):
            r.cube('figure', (s * 1.4 - 0.4, y - 11.0, z - 2.0), (0.8, 2.4, 0.8), 'bone')
    elif kind == 'skull':
        r.cube('figure', (-2.6, y - 5.0, z - 3.6), (5.2, 5.0, 3.6), 'hull_white')
        r.cube('figure', (-1.6, y - 3.8, z - 3.7), (1.2, 1.4, 0.2), 'hollow_black')
        r.cube('figure', (0.4, y - 3.8, z - 3.7), (1.2, 1.4, 0.2), 'hollow_black')
    elif kind == 'swan':
        r.cube('figure', (-1.0, y - 7.0, z - 2.0), (2.0, 7.0, 2.0), mat or 'hull_white')
        r.cube('figure', (-1.2, y - 8.6, z - 4.6), (2.4, 2.0, 4.0), mat or 'hull_white')
        r.cube('figure', (-0.6, y - 8.0, z - 6.0), (1.2, 0.8, 1.6), 'lion_gold')
    elif kind == 'shark':
        r.cube('figure', (-3.0, y - 3.0, z - 6.0), (6.0, 5.0, 6.2), mat or 'hull_grey')
        r.cube('figure', (-2.6, y + 0.4, z - 6.2), (5.2, 0.8, 0.2), 'teeth')
        r.cube('figure', (-0.6, y - 6.0, z - 2.0), (1.2, 3.2, 3.0), mat or 'hull_grey')
    elif kind == 'flamingo':
        r.cube('figure', (-1.0, y - 7.0, z - 2.0), (2.0, 7.0, 2.0), 'hull_pink')
        r.cube('figure', (-1.2, y - 8.6, z - 4.6), (2.4, 2.0, 4.0), 'hull_pink')
        r.cube('figure', (-0.6, y - 8.0, z - 6.4), (1.2, 1.2, 2.0), 'hull_black')
    elif kind == 'bird':
        r.cube('figure', (-1.4, y - 5.0, z - 3.0), (2.8, 5.0, 3.0), mat or 'hull_white')
        r.cube('figure', (-0.6, y - 4.0, z - 5.0), (1.2, 1.0, 2.0), 'lion_gold')
        for s in (-1, 1):
            r.cube('figure', (s * 1.4 - (4.0 if s < 0 else 0), y - 4.0, z - 2.0), (4.0, 0.6, 2.6), mat or 'hull_white')
    elif kind == 'pig':
        r.cube('figure', (-2.6, y - 4.6, z - 4.6), (5.2, 4.6, 4.6), 'pig_pink')
        r.cube('figure', (-1.2, y - 3.0, z - 5.4), (2.4, 1.6, 0.8), 'pig_dark')
    elif kind == 'snake':
        for i in range(4):
            r.cube('figure', (-1.0, y - 2.0 - i * 2.0, z - 1.0 - i * 1.2), (2.0, 2.4, 2.0), mat or 'hull_pink')
        r.cube('figure', (-1.6, y - 10.4, z - 7.0), (3.2, 2.2, 3.6), mat or 'hull_pink')
    elif kind == 'mama':       # Queen Mama Chanter: Big Mom's face
        r.cube('figure', (-4.0, y - 8.0, z - 3.0), (8.0, 8.0, 3.0), 'skin')
        r.cube('figure', (-4.4, y - 10.6, z - 3.4), (8.8, 3.0, 4.0), 'fur_pink')
        r.cube('figure', (-2.4, y - 5.8, z - 3.1), (1.2, 1.2, 0.2), 'hollow_black')
        r.cube('figure', (1.2, y - 5.8, z - 3.1), (1.2, 1.2, 0.2), 'hollow_black')
        r.cube('figure', (-2.0, y - 2.6, z - 3.1), (4.0, 0.8, 0.2), 'hull_red')


def cabin(r, z, w, h, d, top_y, mat='hull_white', roof='hull_red', door='wood_dark'):
    r.cube('hull', (-w / 2, top_y - h, z), (w, h, d), mat)
    r.cube('hull', (-w / 2 - 0.4, top_y - h - 0.8, z - 0.4), (w + 0.8, 0.8, d + 0.8), roof)
    r.cube('hull', (-0.9, top_y - h * 0.7, z - 0.1), (1.8, h * 0.7, 0.2), door)


def cannons(r, L, Wd, top_y, n=3, y_off=2.5):
    for i in range(n):
        z = -L / 3 + i * (L * 0.6 / max(1, n - 1)) if n > 1 else 0
        for s in (-1, 1):
            r.cube('hull', (s * Wd / 2 - (2.0 if s < 0 else 0), top_y + y_off, z - 0.6), (2.0, 1.2, 1.2), 'cannon')


def paddles(r, L, Wd, top_y, mat='wood_dark'):
    for s in (-1, 1):
        r.bone(f'paddle_{"l" if s > 0 else "r"}', 'hull', (s * (Wd / 2 + 1.2), top_y + 3, L / 4), anim='wheel', amp=1.0)
        r.cube(f'paddle_{"l" if s > 0 else "r"}', (s * (Wd / 2 + 1.2) - 0.6, top_y - 1, L / 4 - 4), (1.2, 8, 8), mat)


# ============================================================================== body plans
def galleon(sp):
    r = Rig(sp['id'])
    L, Wd, H = sp.get('length', 30), sp.get('width', 12), sp.get('height', 7)
    r.bone('hull', None, (0, 24, 0), anim='bob', amp=0.25)
    top = hull(r, L, Wd, H, sp.get('hull', 'hull_oak'), sp.get('deck', 'deck'), sp.get('trim'), stern_h=sp.get('stern', 4))
    masts = sp.get('masts', 2)
    for i in range(masts):
        z = -L / 4 + i * (L / 2.2) / max(1, masts - 1) if masts > 1 else -L / 10
        mast(r, f'mast{i}', z, sp.get('mast_h', 26) - (4 if i == masts - 1 and masts > 2 else 0), top, sp.get('sail', 'sail_white'),
             sp.get('sails', 2), sp.get('sail_w', Wd + 2), jolly=sp.get('jolly', True) and i == 0, flag=sp.get('flag'))
    figurehead(r, sp.get('figure', 'none'), L, top, sp.get('figure_mat'))
    if sp.get('cabin'):
        cabin(r, L / 2 - L / 6 - 4, Wd * 0.6, 4, 4, top - sp.get('stern', 4) * 0, sp.get('cabin_mat', 'hull_white'), sp.get('roof', 'hull_red'))
    if sp.get('cannons', 2):
        cannons(r, L, Wd, top, sp.get('cannons', 2))
    if sp.get('paddles'):
        paddles(r, L, Wd, top)
    if sp.get('lawn'):
        r.cube('hull', (-Wd / 2 + 1.0, top - 0.05, -L / 4), (Wd - 2.0, 0.3, L / 2.4), 'lawn')
    s = sp.get('scale', 2.0)
    return r, dict(width=round(min(Wd / 16 * s * 1.2, 6.0), 2), height=round(min((H + 6) / 16 * s, 6.0), 2), scale=s)


def submarine(sp):
    r = Rig(sp['id'])
    L, Wd = sp.get('length', 34), sp.get('width', 9)
    r.bone('hull', None, (0, 24, 0), anim='bob', amp=0.2)
    m = sp.get('hull', 'tang_yellow')
    r.cube('hull', (-Wd / 2, 24 - Wd, -L / 2 + 3), (Wd, Wd, L - 6), m)
    r.cube('hull', (-Wd / 2 + 1, 24 - Wd + 1, -L / 2), (Wd - 2, Wd - 2, 3), m)
    r.cube('hull', (-Wd / 2 + 1.5, 24 - Wd + 1.5, L / 2 - 3), (Wd - 3, Wd - 3, 3), m)
    r.cube('hull', (-2.5, 24 - Wd - 5, -4), (5, 5, 7), m)                                   # conning tower
    r.cube('hull', (-1.6, 24 - Wd - 4, -4.1), (3.2, 1.6, 0.2), 'ope_blue')
    r.cube('hull', (-0.4, 24 - Wd - 8, -1), (0.8, 3, 0.8), 'iron')                           # periscope
    r.cube('hull', (-Wd / 2 - 0.1, 24 - Wd * 0.6, -4), (0.2, 2.4, 6), sp.get('mark', 'jolly_roger'))
    r.bone('prop', 'hull', (0, 24 - Wd / 2, L / 2), anim='wheel', amp=1.0)
    r.cube('prop', (-3, 24 - Wd / 2 - 0.4, L / 2), (6, 0.8, 0.6), 'iron')
    for s in (-1, 1):
        r.cube('hull', (s * Wd / 2 - (3 if s < 0 else 0), 24 - Wd / 2, L / 2 - 6), (3, 0.6, 4), m)
    sc = sp.get('scale', 2.0)
    return r, dict(width=round(Wd / 16 * sc * 1.2, 2), height=round((Wd + 6) / 16 * sc, 2), scale=sc)


def train(sp):
    r = Rig(sp['id'])
    r.bone('hull', None, (0, 24, 0), anim='bob', amp=0.1)
    m = sp.get('hull', 'hull_grey')
    r.cube('hull', (-4, 12, -14), (8, 10, 22), m)
    r.cube('hull', (-4.6, 22, -14), (9.2, 2, 28), 'iron')
    r.cube('hull', (-4, 14, 8), (8, 8, 6), sp.get('cabin_mat', 'hull_red'))
    r.cube('hull', (-1.5, 5, -10), (3, 7, 3), 'iron')                                        # smokestack
    r.cube('hull', (-3.2, 14, -14.2), (6.4, 6.4, 0.4), sp.get('face', 'hull_yellow'))         # frog / face front
    r.cube('hull', (-2, 15.4, -14.4), (1.2, 1.2, 0.2), 'hollow_black')
    r.cube('hull', (0.8, 15.4, -14.4), (1.2, 1.2, 0.2), 'hollow_black')
    sc = sp.get('scale', 2.0)
    return r, dict(width=round(10 / 16 * sc, 2), height=round(20 / 16 * sc, 2), scale=sc)


def bike(sp):
    r = Rig(sp['id'])
    r.bone('hull', None, (0, 24, 0))
    m = sp.get('hull', 'hull_blue')
    r.cube('hull', (-1.5, 14, -8), (3, 5, 16), m)
    for z in (-7, 7):
        r.bone(f'wheel{z}', 'hull', (0, 20, z), anim='wheel', amp=1.0)
        r.cube(f'wheel{z}', (-1, 16, z - 4), (2, 8, 8), 'hull_black')
    r.cube('hull', (-4, 11, -8), (8, 1, 1), 'iron')                                            # handlebars
    sc = sp.get('scale', 1.0)
    return r, dict(width=round(8 / 16 * sc * 1.4, 2), height=round(14 / 16 * sc, 2), scale=sc)


def waver(sp):
    r = Rig(sp['id'])
    r.bone('hull', None, (0, 24, 0), anim='bob', amp=0.3)
    m = sp.get('hull', 'hull_white')
    r.cube('hull', (-3, 21, -8), (6, 3, 16), m)
    r.cube('hull', (-2, 20, -10), (4, 3, 3), m)
    r.cube('hull', (-1.5, 18, 5), (3, 3, 3), 'brass')                                           # the dial
    sc = sp.get('scale', 1.0)
    return r, dict(width=0.8 * sc, height=0.5 * sc, scale=sc)


def balloon(sp):
    r = Rig(sp['id'])
    r.bone('hull', None, (0, 24, 0), anim='bob', amp=0.4)
    r.cube('hull', (-5, 18, -5), (10, 6, 10), sp.get('hull', 'wood_dark'))
    r.bone('envelope', 'hull', (0, 6, 0), anim='sway', amp=0.1)
    r.cube('envelope', (-8, -10, -8), (16, 16, 16), sp.get('sail', 'sail_red'))
    for x in (-4, 4):
        r.cube('hull', (x - 0.2, 6, -0.2), (0.4, 12, 0.4), 'rope')
    sc = sp.get('scale', 1.6)
    meta = dict(width=round(16 / 16 * sc, 2), height=round(34 / 16 * sc, 2), scale=sc, flying=True)
    return r, meta


def island(sp):
    """Island ships: Thriller Bark, Shiki's floating island, Spa Island, the Fish-Man Karate Dojo..."""
    r = Rig(sp['id'])
    r.bone('hull', None, (0, 24, 0), anim='bob', amp=0.15)
    r.cube('hull', (-14, 16, -14), (28, 8, 28), sp.get('hull', 'earth'))
    r.cube('hull', (-13, 15.6, -13), (26, 0.6, 26), sp.get('deck', 'moss'))
    r.cube('hull', (-6, 2, -2), (12, 14, 10), sp.get('cabin_mat', 'giant_stone'))
    r.cube('hull', (-7, 0, -3), (14, 2, 12), sp.get('roof', 'hull_black'))
    r.cube('hull', (-1, -6, 1), (2, 6, 2), 'mast')
    sc = sp.get('scale', 4.0)
    return r, dict(width=6.0, height=round(min(24 / 16 * sc, 8.0), 2), scale=sc, flying=sp.get('flying', False))


PLANS = {'galleon': galleon, 'submarine': submarine, 'train': train, 'bike': bike, 'waver': waver, 'balloon': balloon, 'island': island}


def build(sp):
    r, meta = PLANS[sp['plan']](sp)
    r.id = sp['id']
    return r, meta


# ============================================================================== weapons
def gun(id, name, beh, dmg, **p):
    return A(id, name, beh, 0, dmg, **p)


CANNON = gun('cannon', 'Cannon Volley', 'barrage', 22, count=4, spread=14, range=40, explode=1.5)
BROADSIDE = gun('broadside', 'Broadside', 'barrage', 30, count=8, spread=40, range=36, explode=2)
RAM = gun('ram', 'Ram', 'dash', 26, distance=12, knockback=2.6)
HORN = gun('fog_horn', 'Fog Horn', 'repulse', 8, radius=8, knockback=2.0)

# ============================================================================== hand-built ships
HAND = {
    'Going Merry': dict(plan='galleon', hull='hull_oak', trim='hull_white', sail='sail_white', figure='sheep', masts=1, sails=2, length=28, width=11,
                        cabin=True, cabin_mat='hull_white', roof='hull_oak', scale=2.0, health=900, speed=0.32,
                        weapons=[CANNON, gun('merry_ram', 'Merry Ram', 'dash', 20, distance=10, knockback=2.2)]),
    'Thousand Sunny': dict(plan='galleon', hull='hull_oak', trim='lion_gold', sail='sail_white', figure='lion', masts=2, sails=1, length=34, width=14,
                           cabin=True, cabin_mat='hull_white', roof='hull_blue', lawn=True, paddles=True, scale=2.6, health=2400, speed=0.36,
                           weapons=[gun('gaon_cannon', 'Gaon Cannon', 'beam', 70, range=50, width=1.6, explode=3),
                                    gun('coup_de_burst', 'Coup de Burst', 'blink', None, distance=30),
                                    gun('cola_cannon', 'Cola Cannon', 'area_burst', 34, radius=4, explode=2), CANNON]),
    'Moby Dick': dict(plan='galleon', hull='whale_white', trim='hull_white', sail='sail_white', figure='whale', masts=3, sails=3, length=48, width=18,
                      cabin=True, roof='hull_red', scale=3.6, health=5000, speed=0.3, cannons=4, weapons=[BROADSIDE, RAM, HORN]),
    'Red Force': dict(plan='galleon', hull='hull_red', trim='lion_gold', sail='sail_white', figure='dragon', figure_mat='hull_red', masts=3, sails=2,
                      length=40, width=15, cabin=True, scale=3.0, health=4200, speed=0.34, weapons=[BROADSIDE, CANNON, RAM]),
    'Oro Jackson': dict(plan='galleon', hull='hull_oak', trim='lion_gold', sail='sail_white', figure='bird', figure_mat='hull_white', masts=3, sails=3,
                        length=44, width=16, cabin=True, scale=3.2, health=4600, speed=0.34, weapons=[BROADSIDE, CANNON, RAM]),
    'Marine Ships': dict(plan='galleon', hull='hull_white', trim='hull_blue', sail='sail_marine', figure='none', masts=3, sails=3, length=40, width=15,
                         jolly=False, flag='sail_marine', cabin=True, roof='hull_blue', scale=3.0, health=3000, speed=0.32, cannons=4,
                         weapons=[BROADSIDE, CANNON, gun('buster_call', 'Buster Call', 'barrage', 40, count=12, spread=60, range=50, explode=3)]),
    'Queen Mama Chanter': dict(plan='galleon', hull='hull_pink', trim='lion_gold', sail='sail_white', figure='mama', masts=2, sails=2, length=40,
                               width=16, cabin=True, cabin_mat='mochi', roof='fur_pink', scale=3.0, health=4000, speed=0.3, weapons=[BROADSIDE, CANNON, HORN]),
    'Mammoth': dict(plan='galleon', hull='hull_dark', trim='bone', sail='sail_purple', figure='dragon', figure_mat='hull_dark', masts=3, sails=2,
                    length=42, width=16, cabin=True, roof='hull_black', scale=3.2, health=4600, speed=0.3, weapons=[BROADSIDE, CANNON, RAM]),
    'Polar Tang': dict(plan='submarine', hull='tang_yellow', length=34, width=9, scale=2.4, health=2200, speed=0.36,
                       weapons=[gun('torpedo', 'Torpedo', 'projectile', 32, range=40, explode=2), RAM]),
    'Saber of Xebec': dict(plan='galleon', hull='hull_black', trim='hull_grey', sail='sail_black', figure='skull', masts=3, sails=2, length=40, width=15,
                           cabin=True, roof='hull_black', scale=3.0, health=3600, speed=0.32, weapons=[BROADSIDE, CANNON]),
    'Perfume Yuda': dict(plan='galleon', hull='hull_pink', trim='lion_gold', sail='sail_purple', figure='snake', masts=2, sails=2, length=36, width=13,
                         cabin=True, scale=2.8, health=2600, speed=0.34, weapons=[CANNON, RAM]),
    'Numancia Flamingo': dict(plan='galleon', hull='hull_pink', trim='hull_white', sail='sail_white', figure='flamingo', masts=3, sails=2, length=38,
                              width=14, cabin=True, scale=2.8, health=2800, speed=0.32, weapons=[CANNON, BROADSIDE]),
    'Shark Superb': dict(plan='submarine', hull='hull_grey', mark='teeth', length=30, width=9, scale=2.2, health=1600, speed=0.36,
                         weapons=[RAM, CANNON]),
    'Shark Submerge III': dict(plan='submarine', hull='hull_blue', length=18, width=8, scale=1.4, health=800, speed=0.38, weapons=[RAM]),
    'Mini Merry II': dict(plan='galleon', hull='hull_oak', sail='sail_white', figure='sheep', masts=1, sails=1, length=14, width=7, height=4,
                          stern=0, cannons=0, scale=1.2, health=300, speed=0.42, weapons=[RAM]),
    'Striker': dict(plan='waver', hull='hull_oak', scale=1.2, health=200, speed=0.5, weapons=[gun('fire_fist', 'Fire Fist Boost', 'blink', None, distance=24)]),
    'Waver': dict(plan='waver', scale=1.0, health=120, speed=0.48, weapons=[gun('dial_jet', 'Jet Dial', 'blink', None, distance=20)]),
    'Thriller Bark': dict(plan='island', hull='hull_dark', deck='moss', cabin_mat='giant_stone', roof='hull_black', scale=5.0, health=9000, speed=0.18,
                          weapons=[HORN, BROADSIDE]),
    'Ark Maxim': dict(plan='galleon', hull='lion_gold', trim='gold', sail='sail_white', figure='none', masts=2, sails=1, length=40, width=14,
                      flight=True, scale=3.0, health=3000, speed=0.32, weapons=[gun('raigo', 'Raigo', 'eruption', 60, radius=6, effects='slowness:3:1'),
                                                                                gun('el_thor', 'El Thor', 'beam', 50, range=50, width=1.4)]),
    'Puffing Tom': dict(plan='train', hull='hull_grey', face='hull_yellow', scale=2.4, health=2000, speed=0.4, weapons=[RAM, HORN]),
    'Rocketman': dict(plan='train', hull='hull_red', face='hull_yellow', scale=2.4, health=1800, speed=0.46, weapons=[RAM, HORN]),
    'Flying Dutchman': dict(plan='galleon', hull='hull_dark', trim='bone', sail='sail_black', figure='skull', masts=3, sails=2, length=40, width=14,
                            scale=3.0, health=3000, speed=0.3, weapons=[BROADSIDE, CANNON]),
    'Baratie': dict(plan='galleon', hull='hull_oak', trim='hull_white', sail='sail_white', figure='shark', figure_mat='hull_oak', masts=1, sails=1,
                    length=44, width=22, height=10, cabin=True, cabin_mat='hull_white', roof='hull_blue', scale=3.4, health=3200, speed=0.2,
                    weapons=[CANNON]),
    'Victoria Punk': dict(plan='galleon', hull='hull_black', trim='hull_red', sail='sail_red', figure='skull', masts=2, sails=2, length=36, width=13,
                          scale=2.8, health=2600, speed=0.34, weapons=[CANNON, BROADSIDE]),
    'Liberal Hind': dict(plan='galleon', hull='hull_grey', trim='hull_black', sail='sail_black', figure='dragon', masts=2, sails=2, length=34, width=13,
                         scale=2.6, health=2200, speed=0.34, weapons=[CANNON, RAM]),
    'Ao Chari': dict(plan='bike', hull='hull_blue', scale=1.2, health=160, speed=0.46, weapons=[gun('ice_road', 'Ice Road', 'construct', 10, shape='spikes',
                                                                                                    block='minecraft:packed_ice', freeze_seconds=3)]),
    'Billower Bike': dict(plan='bike', hull='hull_grey', scale=1.2, health=160, speed=0.46, weapons=[gun('smoke_trail', 'Smoke Trail', 'field', 4,
                                                                                                         effects='blindness:3:0')]),
    'Wind Granma': dict(plan='galleon', hull='hull_dark', trim='hull_white', sail='sail_black', figure='bird', masts=2, sails=2, length=34, width=13,
                        scale=2.6, health=2200, speed=0.36, weapons=[CANNON, gun('gale', 'Gale', 'vortex', 20, radius=5)]),
}
HAND_IDS = {'Going Merry': 'going_merry', 'Thousand Sunny': 'thousand_sunny', 'Marine Ships': 'marine_warship', 'Maxim': 'ark_maxim'}
HAND['Maxim'] = HAND.pop('Ark Maxim')

FAMILY = [   # (wiki affiliation keyword, hull, sail, figure)
    (r'marine|world government|vegapunk', 'hull_white', 'sail_marine', 'none'), (r'big mom', 'hull_pink', 'sail_white', 'snake'),
    (r'beasts', 'hull_dark', 'sail_purple', 'dragon'), (r'blackbeard', 'hull_black', 'sail_black', 'skull'),
    (r'foxy', 'hull_red', 'sail_red', 'bird'), (r'baroque', 'hull_oak', 'sail_white', 'swan'), (r'baratie', 'hull_oak', 'sail_white', 'shark'),
    (r'straw hat', 'hull_oak', 'sail_white', 'sheep'), (r'kuja', 'hull_pink', 'sail_purple', 'snake'), (r'buggy|cross guild', 'hull_red', 'sail_red', 'skull'),
    (r'fish-man|sun pirates|arlong|ryugu', 'hull_blue', 'sail_white', 'shark'), (r'giant', 'hull_dark', 'sail_white', 'dragon'),
]


def ships():
    """Every Ship Box page -> a ship spec (hand-built ones first)."""
    p, ib, _ = W.pages()
    out, used = [], set()
    for title in sorted(ib):
        v = ib[title]
        if v['template'] != 'Ship Box' or '/' in title:
            continue
        f = v['fields']
        aff = W.field(f, 'affiliation')
        sid = HAND_IDS.get(title, W.slug(re.sub(r'\s*\(Ship\)', '', title)))
        if sid in used:
            continue
        used.add(sid)
        s = W.seed(sid)
        if title in HAND:
            sp = dict(HAND[title])
        else:
            t = (title + ' ' + W.lead(p[title]['text'], 300)).lower()
            if re.search(r'submarine|submerge', t):
                sp = dict(plan='submarine', hull=['hull_grey', 'hull_yellow', 'hull_blue', 'hull_red'][s % 4])
            elif re.search(r'sea train|train|ropeway|coaster', t):
                sp = dict(plan='train', hull=['hull_grey', 'hull_red', 'hull_blue'][s % 3])
            elif re.search(r'bike|bicycle|chari|motorcycle|sled|car\b', t):
                sp = dict(plan='bike', hull=['hull_blue', 'hull_red', 'hull_grey'][s % 3])
            elif re.search(r'waver|jet board|board|surf', t):
                sp = dict(plan='waver')
            elif re.search(r'balloon|airship|flying|gondola|bondola', t):
                sp = dict(plan='balloon', sail=['sail_red', 'sail_white', 'sail_purple'][s % 3])
            elif re.search(r'island|dojo|theater|tesoro|castle|spa\b|noah', t):
                sp = dict(plan='island', scale=4.0 if 'noah' not in t else 5.0)
            else:
                hullm, sail, fig = ['hull_oak', 'hull_dark', 'hull_red', 'hull_white', 'hull_black'][s % 5], \
                    ['sail_white', 'sail_black', 'sail_red', 'sail_purple'][(s >> 3) % 4], ['skull', 'none', 'swan', 'dragon', 'pig', 'bird'][(s >> 5) % 6]
                for rx, h_, s_, f_ in FAMILY:
                    if re.search(rx, aff.lower()):
                        hullm, sail, fig = h_, s_, f_
                        break
                size = 0.8 + (s % 5) * 0.12
                sp = dict(plan='galleon', hull=hullm, trim=['lion_gold', 'hull_white', None][s % 3], sail=sail, figure=fig, masts=1 + s % 3,
                          sails=1 + (s >> 2) % 2, length=int(30 * size), width=int(12 * size), cabin=s % 2 == 0, scale=round(2.0 * size + 0.4, 2))
            sp.setdefault('health', {'galleon': 1600, 'submarine': 1400, 'train': 1600, 'bike': 160, 'waver': 120, 'balloon': 400, 'island': 5000}[sp['plan']])
            sp.setdefault('speed', {'galleon': 0.32, 'submarine': 0.34, 'train': 0.4, 'bike': 0.46, 'waver': 0.48, 'balloon': 0.3, 'island': 0.16}[sp['plan']])
            sp.setdefault('weapons', {'galleon': [CANNON, RAM], 'submarine': [gun('torpedo', 'Torpedo', 'projectile', 26, range=36, explode=2), RAM],
                                      'train': [RAM, HORN], 'bike': [RAM], 'waver': [RAM], 'balloon': [CANNON], 'island': [HORN, CANNON]}[sp['plan']])
        sp.update(id=sid, name=re.sub(r'\s*\(Ship\)', '', title), wiki=title, affiliation=aff,
                  kind={'submarine': 'submarine', 'train': 'train', 'bike': 'jeep', 'waver': 'boat', 'balloon': 'blimp'}.get(sp['plan'], 'ship'),
                  flight=sp.get('flight', sp['plan'] == 'balloon'))
        out.append(sp)
    return out


SHIPS = ships()
LINES = [('straw_hat_fleet', 'Straw Hat Pirates: Going Merry > Thousand Sunny', ['Going Merry', 'Thousand Sunny'], 'epic')]
