from core import C, Piece, shell
from parts import *

PIECES = []
def piece(ns, pid, slot):
    p = Piece(ns, pid, slot); PIECES.append(p); return p

# =============================================================== NARUTO
def samurai_war(prefix, ns, red, dark, cord, under, trim, vertical=False):
    # ---- helmet: headband guard with forehead plate and side guards
    p = piece(ns, prefix + '_guard', 'helmet')
    p.add('head', [shell('head', 0.6, -6.6, -4.6, 'cloth', under),
                   C(-3.4, -7.0, -4.95, 6.8, 2.8, 0.6, 'steel', '#b9bfc8', decal=[(FN, d_leaf('#5d636c'))]),
                   C(-4.9, -6.9, -4.8, 0.7, 2.6, 2.4, 'steel', '#9aa0a8'), C(4.2, -6.9, -4.8, 0.7, 2.6, 2.4, 'steel', '#9aa0a8'),
                   C(-1.0, -5.6, 4.5, 2.0, 1.6, 0.8, 'cloth', under)])
    p.add('head', [C(-1.2 + dx, -5.4, 4.9, 1.0, 4.5, 0.25, 'cloth', under) for dx in (-0.6, 0.8)], anim='sway', amp=0.4, pivot=(0, -5.4, 5))
    for sx in (-1, 1):  # cheek / neck guard plates hanging beside the face
        x = -5.4 if sx < 0 else 4.4
        p.add('head', [C(x, -4.6 + i * 1.4, -3.5 + i * 0.1, 1.0, 1.9, 7.2, 'plate', red, decal=[(('west', 'east'), d_lacing(cord, 4))]) for i in range(3)])
    # ---- cuirass
    p = piece(ns, prefix + '_cuirass', 'chestplate')
    p.add('body', [torso(under, 0.4)])
    if vertical:
        for i in range(5):
            x = -4.9 + i * 1.96
            p.add('body', [C(x, 0.2, -3.25 - (0.25 if i in (1, 3) else 0), 2.1, 8.6, 0.8, 'plate', red, decal=[(FN, d_hstripe(cord, 0.48, 0.52))])])
        p.add('body', [C(-4.9, 0.2, 2.45, 9.8, 8.6, 0.8, 'plate', red, decal=[(FN, d_lacing(cord, 5))])])
    else:
        p.add('body', lames(-4.8, 0.0, -3.2, 9.6, 5, 1.75, d=0.8, grow=0.12, col=red, decal=[(FN, d_lacing(cord, 6))]))
        p.add('body', lames(-4.8, 0.0, 2.4, 9.6, 5, 1.75, d=0.8, grow=0.0, col=red, front=False, decal=[(FN, d_lacing(cord, 6))]))
    p.add('body', [C(-5.0, 0, -2.6, 0.8, 9, 5.2, 'plate', red), C(4.2, 0, -2.6, 0.8, 9, 5.2, 'plate', red),
                   C(-4.95, 8.6, -3.05, 9.9, 1.4, 6.1, 'rope', cord)])
    p.add('body', collar_ring(red, -1.8, 2.2, m=1.0, t=0.7, mat='plate'))
    p.add('body', [C(-2.2, 0.6, -3.95, 4.4, 1.6, 0.5, 'gold', trim)])
    arm_pair(p, [sleeve(under, 0.35, 10),
                 shell('right_arm', 0.7, 5.5, 10.2, 'plate', red, decal=[(FN + ('west', 'east'), d_hstripe(cord, 0.45, 0.55))]),
                 shell('right_arm', 0.85, 9.6, 10.5, 'rope', cord)] + pauldron(red, 4, lace=d_lacing(cord, 4), depth=6.0))
    # ---- tassets
    p = piece(ns, prefix + '_tassets', 'leggings')
    p.add('body', waist(under) + [C(-4.9, 9.4, -3.0, 9.8, 1.2, 6.0, 'rope', cord)])
    rows = []
    for r in range(3):
        y = -0.6 + r * 1.9; g = r * 0.12
        rows += [C(-2.9 - g, y, -3.3 - g, 5.0 + g, 2.4, 0.7, 'plate', red, decal=[(FN, d_lacing(cord, 3))]),
                 C(-3.3 - g, y, -3.0, 0.7, 2.4, 6.0 + g, 'plate', red, decal=[(('west', 'east'), d_lacing(cord, 3))]),
                 C(-2.9 - g, y, 2.6 + g, 5.0 + g, 2.4, 0.7, 'plate', red)]
    leg_pair(p, [trousers(under, 0.35, 10.0)[0]] + rows)
    # ---- greaves
    p = piece(ns, prefix + '_greaves', 'boots')
    splints = [C(-2.7 + i * 1.8, 4.4, -2.9 - (0.2 if i == 1 else 0), 1.8, 5.6, 0.7, 'plate', red,
                 decal=[(FN, d_hstripe(cord, 0.3, 0.36)), (FN, d_hstripe(cord, 0.7, 0.76))]) for i in range(3)]
    leg_pair(p, [shell('right_leg', 0.45, 4.2, 12, 'cloth', under), C(-2.1, 3.3, -3.1, 4.2, 1.8, 1.0, 'plate', red),
                 C(-2.8, 11.4, -3.6, 5.6, 0.8, 6.2, 'wood', '#5a3a22'), C(-2.6, 10.5, -3.1, 5.2, 1.0, 1.1, 'leather', dark),
                 shell('right_leg', 0.6, 9.6, 10.3, 'rope', cord)] + splints)

samurai_war('uchiha_war', 'naruto', '#a51f29', '#2a1215', '#3b1418', '#1b1c25', '#c9a23a')
samurai_war('senju_tide', 'naruto', '#2f5fae', '#14213b', '#e6e3d8', '#1d2230', '#d9d4c3', vertical=True)

# ---- Leaf jonin
NAVY = '#27304a'; VEST = '#5b7148'
p = piece('naruto', 'leaf_forehead_protector', 'helmet')
p.add('head', [shell('head', 0.55, -6.4, -4.4, 'cloth', '#1f2740'),
               C(-3.5, -6.9, -4.9, 7.0, 2.9, 0.6, 'steel', '#c3c8cf', decal=[(FN, d_leaf('#4f555d'))])]
       + [C(x, y, -5.05, 0.5, 0.5, 0.3, 'steel', '#e8ecf0') for x in (-3.1, 2.6) for y in (-6.6, -4.6)])
p.add('head', [C(-0.9, -5.9, 4.5, 1.8, 1.4, 0.8, 'cloth', '#1f2740')])
p.add('head', [C(-1.3, -5.0, 4.9, 1.0, 5.0, 0.25, 'cloth', '#1f2740'), C(0.4, -5.0, 4.95, 1.0, 4.4, 0.25, 'cloth', '#1f2740')],
      anim='sway', amp=0.5, pivot=(0, -5, 5))

p = piece('naruto', 'leaf_flak_jacket', 'chestplate')
p.add('body', [torso(NAVY, 0.35), torso(VEST, 0.85, y0=-0.2, y1=11, mat='wool')])
p.add('body', collar_ring(VEST, -2.2, 2.6, m=1.25, t=0.9, mat='wool', open_front=True))
pouch = lambda x, y: [C(x, y, -3.85, 2.6, 2.4, 1.0, 'wool', '#647c50'), C(x - 0.1, y - 0.2, -4.0, 2.8, 0.9, 1.2, 'wool', '#4f633f')]
p.add('body', pouch(-4.0, 2.6) + pouch(-4.0, 5.4) + pouch(1.4, 2.6) + pouch(1.4, 5.4))
p.add('body', [C(-0.3, -0.2, -3.2, 0.6, 11.2, 0.4, 'flat', '#3c4a30'), C(-4.95, 10.0, -3.0, 9.9, 1.2, 6.0, 'wool', '#4f633f')])
arm_pair(p, [sleeve(NAVY, 0.35, 10.3), C(-3.6, -2.9, -2.9, 5.2, 2.2, 5.8, 'wool', VEST),
             C(-3.75, -1.2, -1.3, 0.4, 2.6, 2.6, 'flat', '#c22a2a', decal=[(('west', 'east'), d_spiral('#7e1515'))]),
             shell('right_arm', 0.6, 8.6, 9.6, 'cloth', '#1f2740')])

p = piece('naruto', 'leaf_trousers', 'leggings')
p.add('body', waist(NAVY))
leg_pair(p, [trousers(NAVY, 0.33, 10)[0], shell('right_leg', 0.5, 6.4, 9.4, 'cloth', '#e8e4da', decal=[(FN + ('west', 'east'), d_hstripe('#b8b2a4', 0.5, 0.56))])])
p.add('right_leg', [C(-2.9, 1.2, -2.6, 0.9, 3.4, 5.2, 'leather', '#2c3550'), C(-3.2, 1.6, -1.4, 0.6, 2.2, 2.8, 'leather', '#384467'),
                    shell('right_leg', 0.55, 1.4, 2.2, 'leather', '#2c3550'), shell('right_leg', 0.55, 3.6, 4.4, 'leather', '#2c3550')])

p = piece('naruto', 'leaf_sandals', 'boots')
leg_pair(p, ninja_sandal('#2a3350', '#2a3350', skin_wrap='#e8e4da'))

# ---- ANBU
p = piece('naruto', 'anbu_mask', 'helmet')
p.add('head', [C(-4.3, -7.9, -4.85, 8.6, 7.6, 0.8, 'flat', '#efeeea', decal=[(FN, d_eyes())]),
               C(-2.0, -4.6, -5.6, 4.0, 2.4, 0.9, 'flat', '#efeeea'),
               C(-4.4, -9.0, -4.4, 2.2, 1.6, 0.8, 'flat', '#efeeea'), C(2.2, -9.0, -4.4, 2.2, 1.6, 0.8, 'flat', '#efeeea'),
               C(-3.9, -10.0, -4.4, 1.2, 1.2, 0.7, 'flat', '#c0202c'), C(2.7, -10.0, -4.4, 1.2, 1.2, 0.7, 'flat', '#c0202c'),
               shell('head', 0.45, -6.0, -5.0, 'cloth', '#222227'),
               shell('head', 0.6, -8.5, -0.2, 'cloth', '#2a2a31', mz=0.6, zoff=0.0)])
p.bones[-1].cubes[-1].f[2] = -3.0; p.bones[-1].cubes[-1].s[2] = 7.6
p = piece('naruto', 'anbu_vest', 'chestplate')
p.add('body', [torso('#1a1a1f', 0.35), torso('#c7c9cf', 0.8, y0=-0.2, y1=8.5, mat='plate'),
               C(-4.85, 2.6, -3.0, 9.7, 0.5, 6.0, 'flat', '#9a9ca3'), C(-4.85, 5.4, -3.0, 9.7, 0.5, 6.0, 'flat', '#9a9ca3'),
               C(-4.9, 8.4, -2.9, 9.8, 1.4, 5.8, 'leather', '#2b2b30')])
p.add('body', [C(-0.6, -5.5, 2.9, 1.2, 15.0, 1.0, 'wood', '#2b2b30'), C(-0.8, -8.5, 2.95, 1.6, 3.0, 0.9, 'rope', '#3a3d6a'),
               C(-1.6, -5.6, 2.8, 3.2, 0.6, 1.2, 'gold', '#b39b5a')], rot=[0, 0, 30], pivot=(0, 4, 0))
arm_pair(p, [sleeve('#1a1a1f', 0.33, 10), shell('right_arm', 0.75, 5.0, 9.8, 'plate', '#c7c9cf'),
             shell('right_arm', 0.85, 5.4, 6.0, 'leather', '#2b2b30'), shell('right_arm', 0.85, 8.6, 9.2, 'leather', '#2b2b30'),
             C(-3.8, -2.6, -2.7, 4.4, 2.2, 5.4, 'plate', '#c7c9cf'),
             C(-3.95, -1.3, -1.0, 0.3, 1.6, 2.0, 'flat', '#b52626', decal=[(('west', 'east'), d_spiral('#6e1010'))])])
p = piece('naruto', 'anbu_trousers', 'leggings')
p.add('body', waist('#1a1a1f'))
leg_pair(p, [trousers('#1a1a1f', 0.33, 10.5)[0]])
p.add('right_leg', [C(-2.95, 1.0, -2.6, 0.9, 3.2, 5.2, 'leather', '#2b2b30'), shell('right_leg', 0.55, 1.2, 2.0, 'leather', '#2b2b30'),
                    shell('right_leg', 0.55, 3.4, 4.2, 'leather', '#2b2b30')])
p = piece('naruto', 'anbu_sandals', 'boots')
leg_pair(p, ninja_sandal('#1d1d22', '#1d1d22') + [C(-2.2, 4.4, -2.95, 4.4, 4.6, 0.7, 'plate', '#c7c9cf'),
                                                 shell('right_leg', 0.5, 4.8, 5.4, 'leather', '#2b2b30'), shell('right_leg', 0.5, 7.6, 8.2, 'leather', '#2b2b30')])

# ---- Crimson cloud cloak
BLK = '#17171d'
p = piece('naruto', 'dawn_straw_hat', 'helmet')
tiers = [(13.0, 1.0, -7.4), (10.0, 1.2, -8.4), (7.4, 1.3, -9.6), (4.8, 1.3, -10.9), (2.4, 1.2, -12.1), (1.0, 0.8, -12.9)]
p.add('head', [C(-w / 2, y, -w / 2, w, h, w, 'straw', '#c8a45c') for w, h, y in tiers] +
      [C(-5.4, -7.8, -5.4, 10.8, 0.5, 10.8, 'rope', '#e6e0cf')])
# hanging paper streamers on the rim
str_c = []
for i in range(6):
    t = -6.0 + i * 2.3
    if abs(t + 0.35) > 2.5:
        str_c.append(C(t, -6.8, -6.4, 0.7, 4.0 + (i % 2) * 1.2, 0.2, 'flat', '#f1efe8'))
    str_c.append(C(t, -6.8, 6.2, 0.7, 5.0 + (i % 2) * 1.2, 0.2, 'flat', '#f1efe8'))
for i in range(5):
    t = -5.0 + i * 2.4
    str_c += [C(-6.4, -6.8, t, 0.2, 4.6 + (i % 2), 0.7, 'flat', '#f1efe8'), C(6.2, -6.8, t, 0.2, 4.6 + (i % 2), 0.7, 'flat', '#f1efe8')]
p.add('head', str_c, anim='sway', amp=0.15, pivot=(0, -6.4, 0))
p.add('head', [C(-6.3, -5.0, -0.5, 0.4, 0.4, 0.4, 'gold', '#b99644'), C(5.9, -5.0, -0.5, 0.4, 0.4, 0.4, 'gold', '#b99644')])

p = piece('naruto', 'dawn_cloak', 'chestplate')
cl = [(FN, d_cloud(0.5, 0.42, 3.6))]
p.add('body', [torso(BLK, 0.85, mat='fold', decal=cl)])
p.add('body', collar_ring(BLK, -3.6, 4.0, m=1.35, t=0.8, mat='fold', open_front=False)
      + [C(-3.0, -3.65, -3.4, 6.0, 0.4, 0.5, 'flat', '#b0222c')])
p.add('body', [C(-5.3, -3.4, -3.3, 10.6, 0.5, 6.6, 'flat', '#b0222c', icon=False)])
for i in range(3):
    p.add('body', [C(-0.35, 2.0 + i * 3.2, -3.2, 0.7, 0.7, 0.4, 'gold', '#d8d8d8')])
arm_pair(p, [sleeve(BLK, 0.95, 9.6, mat='fold', decal=[(('west',), d_cloud(0.5, 0.35, 2.6))]),
             shell('right_arm', 1.25, 8.6, 9.9, 'fold', BLK)])
leg_pair(p, skirt_panel(BLK, -0.4, 10.4, m=0.9, t=0.6, decal=[(('north', 'west'), d_cloud(0.5, 0.5, 2.6))])
         + [C(-2.9, 9.7, -3.55, 5.8, 0.4, 7.1, 'flat', '#b0222c', icon=False)])
p = piece('naruto', 'dawn_trousers', 'leggings')
p.add('body', waist('#202436'))
leg_pair(p, [trousers('#202436', 0.33, 9.6)[0], shell('right_leg', 0.48, 6.0, 9.4, 'cloth', '#e6e2d8', decal=[(FN + ('west', 'east'), d_hstripe('#b7b1a3', 0.33, 0.38)), (FN + ('west', 'east'), d_hstripe('#b7b1a3', 0.66, 0.71))])])
p = piece('naruto', 'dawn_sandals', 'boots')
leg_pair(p, ninja_sandal('#3b3446', '#3b3446'))

# ---- Land of Iron samurai
STEEL = '#8c929c'; LACE = '#2b2f3b'; GOLD = '#c8a240'
p = piece('naruto', 'iron_samurai_kabuto', 'helmet')
p.add('head', [shell('head', 0.8, -8.0, -4.6, 'steel', STEEL), C(-3.9, -10.0, -3.9, 7.8, 1.3, 7.8, 'steel', STEEL),
               C(-2.8, -10.8, -2.8, 5.6, 1.0, 5.6, 'steel', STEEL), C(-0.6, -11.3, -0.6, 1.2, 0.7, 1.2, 'gold', GOLD),
               C(-5.0, -5.0, -5.2, 10.0, 0.8, 1.4, 'steel', '#6c727c')])
p.add('head', [C(-0.5, -8.8, -5.3, 1.0, 1.8, 0.6, 'gold', GOLD)])
p.add('head', [C(-0.4, -14.0, -5.4, 0.8, 6.0, 0.5, 'gold', GOLD)], rot=[0, 0, 35], pivot=(0, -8.0, -5.2))
p.add('head', [C(-0.4, -14.0, -5.4, 0.8, 6.0, 0.5, 'gold', GOLD)], rot=[0, 0, -35], pivot=(0, -8.0, -5.2))
for i in range(4):  # flaring neck guard (shikoro)
    g = 0.6 * i
    p.add('head', [C(-5.2 - g, -4.8 + i * 1.3, -3.2, 10.4 + 2 * g, 1.6, 0.7 + 0, 'plate', STEEL),
                   C(-5.2 - g, -4.8 + i * 1.3, 4.6 + g * 0.6, 10.4 + 2 * g, 1.6, 0.7, 'plate', STEEL, decal=[(FN, d_lacing(LACE, 6))]),
                   C(-5.2 - g, -4.8 + i * 1.3, -3.2, 0.7, 1.6, 7.8 + g * 0.6, 'plate', STEEL, decal=[(('west', 'east'), d_lacing(LACE, 5))]),
                   C(4.5 + g, -4.8 + i * 1.3, -3.2, 0.7, 1.6, 7.8 + g * 0.6, 'plate', STEEL, decal=[(('west', 'east'), d_lacing(LACE, 5))])])
p.add('head', [C(-6.0, -6.4, -5.0, 1.0, 2.6, 2.6, 'plate', STEEL), C(5.0, -6.4, -5.0, 1.0, 2.6, 2.6, 'plate', STEEL)])

p = piece('naruto', 'iron_samurai_do', 'chestplate')
p.add('body', [torso('#2a2d36', 0.4)])
p.add('body', lames(-4.9, 0.0, -3.3, 9.8, 5, 1.8, d=0.9, grow=0.1, col=STEEL, decal=[(FN, d_lacing(LACE, 7))]))
p.add('body', lames(-4.9, 0.0, 2.4, 9.8, 5, 1.8, d=0.9, grow=0.0, col=STEEL, front=False, decal=[(FN, d_lacing(LACE, 7))]))
p.add('body', [C(-5.1, 0, -2.6, 0.9, 9.4, 5.2, 'plate', STEEL), C(4.2, 0, -2.6, 0.9, 9.4, 5.2, 'plate', STEEL),
               C(-5.0, 8.9, -3.1, 10.0, 1.3, 6.2, 'rope', '#4a4f8a')])
sode = [C(-4.6 - 0.15 * i, -2.0 + i * 1.7, -3.2, 0.9, 2.3, 6.4, 'plate', STEEL, decal=[(('west', 'east'), d_lacing(LACE, 5))]) for i in range(5)]
arm_pair(p, [sleeve('#2a2d36', 0.35, 10), shell('right_arm', 0.65, 5.2, 10.0, 'steel', '#7d838d'),
             C(-3.8, -2.9, -2.6, 4.6, 1.2, 5.2, 'plate', STEEL)] + sode)
p = piece('naruto', 'iron_samurai_haidate', 'leggings')
p.add('body', waist('#2a2d36') + [C(-4.9, 9.3, -3.0, 9.8, 1.4, 6.0, 'rope', '#4a4f8a')])
leg_pair(p, [trousers('#2a2d36', 0.35, 10)[0]]
         + [C(-2.9 - 0.1 * r, 0.2 + r * 1.9, -3.3 - 0.1 * r, 5.2, 2.3, 0.7, 'plate', STEEL, decal=[(FN, d_grid('#3a3f49', 3))]) for r in range(3)]
         + [C(-3.4, 0.2 + r * 1.9, -3.0, 0.7, 2.3, 6.0, 'plate', STEEL) for r in range(3)])
p = piece('naruto', 'iron_samurai_suneate', 'boots')
leg_pair(p, [shell('right_leg', 0.4, 5.0, 12, 'cloth', '#e8e5dc'),
             C(-2.8, 11.4, -3.6, 5.6, 0.8, 6.2, 'straw', '#b99a5c'), C(-2.5, 10.4, -2.9, 5.0, 0.8, 1.0, 'rope', '#b99a5c')]
         + [C(-2.7 + i * 1.8, 4.6, -3.0 - (0.2 if i == 1 else 0), 1.8, 5.4, 0.7, 'steel', STEEL, decal=[(FN, d_hstripe(LACE, 0.5, 0.56))]) for i in range(3)]
         + [C(-1.8, 3.6, -3.3, 3.6, 1.6, 1.0, 'steel', STEEL), shell('right_leg', 0.62, 9.4, 10.0, 'rope', LACE)])

# ---- Village leader
WHITE = '#eceae3'
p = piece('naruto', 'village_head_hat', 'helmet')
tiers = [(14.0, 0.9, -7.6), (11.0, 1.1, -8.6), (8.2, 1.2, -9.7), (5.6, 1.3, -10.9), (3.2, 1.2, -12.1)]
p.add('head', [C(-w / 2, y, -w / 2, w, h, w, 'cloth', WHITE) for w, h, y in tiers]
      + [C(-1.0, -13.1, -1.0, 2.0, 1.0, 2.0, 'cloth', '#c0272d'), C(-7.0, -7.6, -7.0, 14.0, 0.4, 14.0, 'flat', '#c0272d', icon=False)])
p.add('head', [C(-2.2, -11.0, -5.7, 4.4, 3.4, 0.4, 'flat', '#f6f4ef', decal=[(('north',), d_kanji_fire())])], rot=[-35, 0, 0], pivot=(0, -9, -4))
p.add('head', [C(-5.3, -7.2, 4.2, 10.6, 8.5, 0.4, 'cloth', WHITE), C(-5.4, -7.2, -3.0, 0.4, 7.0, 7.4, 'cloth', WHITE),
               C(5.0, -7.2, -3.0, 0.4, 7.0, 7.4, 'cloth', WHITE)], anim='sway', amp=0.2, pivot=(0, -7, 0))
p = piece('naruto', 'village_head_robe', 'chestplate')
p.add('body', [torso('#252b40', 0.35), torso(WHITE, 0.9, mat='fold', decal=[(('south',), d_kanji_fire())])])
p.add('body', [C(-3.3, -0.4, -3.15, 2.0, 9.5, 0.4, 'cloth', '#d8d4ca'), C(1.3, -0.4, -3.15, 2.0, 9.5, 0.4, 'cloth', '#d8d4ca'),
               C(-4.95, 8.6, -3.05, 9.9, 1.2, 6.1, 'cloth', '#cfcac0')])
arm_pair(p, [sleeve(WHITE, 1.0, 9.8, mat='fold'), shell('right_arm', 1.1, 8.6, 10.0, 'fold', WHITE, decal=[(FN + ('west', 'east'), d_flames())])])
leg_pair(p, skirt_panel(WHITE, -0.2, 9.6, m=0.95, decal=[(('north', 'south', 'west'), d_flames())]))
p = piece('naruto', 'village_head_trousers', 'leggings')
p.add('body', waist('#252b40'))
leg_pair(p, [trousers('#252b40', 0.33, 9.6)[0], shell('right_leg', 0.48, 6.0, 9.4, 'cloth', '#e6e2d8')])
p = piece('naruto', 'village_head_sandals', 'boots')
leg_pair(p, ninja_sandal('#2e3550', '#2e3550'))

# =============================================================== JJK
JJK = '#1b2133'
p = piece('jjk', 'jujutsu_high_jacket', 'chestplate')
p.add('body', [torso(JJK, 0.7, mat='fold'), C(-0.25, -0.2, -2.75, 0.5, 12.0, 0.3, 'flat', '#12161f')])
p.add('body', collar_ring(JJK, -2.6, 2.9, m=1.05, t=0.7))
p.add('body', [C(-0.55, -1.8, -3.25, 1.1, 1.1, 0.6, 'gold', '#d2ae4a', decal=[(FN, d_spiral('#7b5d18'))])] + buttons('#d2ae4a', [-0.9], [1.4, 3.6, 5.8, 8.0], z=-2.85, s=0.8))
p.add('body', [C(-4.75, 9.4, -2.75, 9.5, 0.3, 5.5, 'flat', '#12161f')])
arm_pair(p, [sleeve(JJK, 0.7, 10, mat='fold'), shell('right_arm', 0.82, 8.6, 9.8, 'cloth', '#151a28')])
leg_pair(p, [C(-2.75, -0.5, -2.85, 5.5, 2.0, 0.5, 'fold', JJK), C(-2.75, -0.5, 2.35, 5.5, 2.0, 0.5, 'fold', JJK),
             C(-2.85, -0.5, -2.85, 0.5, 2.0, 5.7, 'fold', JJK)])
p = piece('jjk', 'jujutsu_high_trousers', 'leggings')
p.add('body', waist(JJK) + [C(-4.6, 9.2, -2.75, 9.2, 0.9, 5.5, 'leather', '#0f1118'), C(-0.8, 9.0, -2.95, 1.6, 1.3, 0.4, 'steel', '#aeb3bc')])
leg_pair(p, [trousers(JJK, 0.4, 10.6, mat='fold')[0], shell('right_leg', 0.48, 8.6, 10.6, 'fold', JJK)])
p = piece('jjk', 'jujutsu_high_sneakers', 'boots')
leg_pair(p, [shell('right_leg', 0.55, 8.8, 12, 'cloth', '#c62a32'), C(-2.75, 11.2, -3.8, 5.5, 1.0, 6.3, 'flat', '#f0f0f0'),
             C(-2.55, 9.8, -3.7, 5.1, 1.5, 1.2, 'cloth', '#c62a32'), C(-2.6, 10.2, -3.8, 5.2, 0.4, 0.2, 'flat', '#f0f0f0'),
             C(-1.4, 8.8, -2.75, 2.8, 2.4, 0.3, 'flat', '#f0f0f0', decal=[(FN, d_hstripe('#c62a32', 0.3, 0.4)), (FN, d_hstripe('#c62a32', 0.65, 0.75))]),
             C(-2.65, 8.4, 1.6, 5.3, 1.2, 1.1, 'cloth', '#f0f0f0')])

# ---- Strongest's outfit
p = piece('jjk', 'blindfold_teacher_blindfold', 'helmet')
p.add('head', [shell('head', 0.5, -5.9, -3.8, 'cloth', '#101014'), C(-1.2, -6.4, 4.3, 2.4, 2.6, 1.2, 'cloth', '#101014')])
p.add('head', [C(-1.0, -4.0, 4.9, 0.9, 4.0, 0.3, 'cloth', '#101014'), C(0.2, -4.0, 4.95, 0.9, 3.4, 0.3, 'cloth', '#101014')], anim='sway', amp=0.5, pivot=(0, -4, 5))
HAIR = '#f2f3f7'
p.add('head', [shell('head', 0.35, -8.6, -5.9, 'fur', HAIR)])
spikes = []
import random
rnd = random.Random(7)
for i, (x, z) in enumerate([(-3, -3), (0, -3.5), (3, -3), (-3.5, 0), (3.5, 0), (-2, 2.5), (2, 2.5), (0, 0), (-1.5, -1.2), (1.5, 1.2)]):
    h = 3.0 + rnd.random() * 1.5
    b = p.add('head', [C(-1.1, -h, -1.1, 2.2, h, 2.2, 'fur', HAIR), C(-0.6, -h - 1.2, -0.6, 1.2, 1.4, 1.2, 'fur', HAIR)],
              pivot=(x, -8.4, z), rot=[(-z) * 9, 0, x * 9], local=True)
p = piece('jjk', 'blindfold_teacher_coat', 'chestplate')
p.add('body', [torso('#14151c', 0.7, mat='fold'), C(-0.25, -2.6, -2.75, 0.5, 14.0, 0.3, 'steel', '#8a8e98')])
p.add('body', collar_ring('#14151c', -4.0, 4.4, m=1.1, t=0.8))
arm_pair(p, [sleeve('#14151c', 0.7, 10.2, mat='fold'), shell('right_arm', 0.82, 9.0, 10.2, 'cloth', '#0d0e13')])
leg_pair(p, [C(-2.75, -0.5, -2.85, 5.5, 2.5, 0.5, 'fold', '#14151c'), C(-2.75, -0.5, 2.35, 5.5, 2.5, 0.5, 'fold', '#14151c'),
             C(-2.85, -0.5, -2.85, 0.5, 2.5, 5.7, 'fold', '#14151c')])
p = piece('jjk', 'blindfold_teacher_trousers', 'leggings')
p.add('body', waist('#14151c') + [C(-4.6, 9.2, -2.75, 9.2, 0.9, 5.5, 'leather', '#08090c')])
leg_pair(p, [trousers('#14151c', 0.4, 10.8, mat='fold')[0]])
p = piece('jjk', 'blindfold_teacher_shoes', 'boots')
leg_pair(p, boot('#121318', top=9.2, m=0.55, sole='#050507') + [C(-2.4, 9.2, -2.65, 4.8, 0.4, 0.4, 'gold', '#555963')])

# ---- White uniform
p = piece('jjk', 'white_uniform_jacket', 'chestplate')
p.add('body', [torso('#ecedf1', 0.75, mat='fold'), C(-0.3, -0.2, -2.8, 0.6, 12.2, 0.3, 'flat', '#c9cbd3')])
p.add('body', collar_ring('#ecedf1', -3.0, 3.3, m=1.1, t=0.8) + buttons('#2b2f3a', [-1.0], [1.2, 3.4, 5.6, 7.8], z=-2.9, s=0.8, mat='flat'))
arm_pair(p, [sleeve('#ecedf1', 0.8, 9.6, mat='fold'), shell('right_arm', 1.05, 8.2, 10.0, 'fold', '#ecedf1')])
leg_pair(p, skirt_panel('#ecedf1', -0.5, 3.0, m=0.8, t=0.5))
p = piece('jjk', 'white_uniform_trousers', 'leggings')
p.add('body', waist('#1f2843'))
leg_pair(p, [trousers('#1f2843', 0.45, 10.4, mat='fold')[0], shell('right_leg', 0.6, 7.6, 10.4, 'fold', '#1f2843')])
p = piece('jjk', 'white_uniform_shoes', 'boots')
leg_pair(p, boot('#5a3b26', top=9.4, m=0.55, sole='#2b1d13'))

# ---- Curse-taming monk
p = piece('jjk', 'curse_monk_kasaya', 'chestplate')
OCH = '#b8862f'
p.add('body', [torso('#16161c', 0.5, mat='fold')])
p.add('body', [C(-5.2, -0.4, -3.4, 10.4, 7.0, 0.6, 'cloth', OCH, decal=[(FN, d_grid('#946a22', 6))]),
               C(-5.2, -0.4, 2.8, 10.4, 7.0, 0.6, 'cloth', OCH, decal=[(FN, d_grid('#946a22', 6))])], rot=[0, 0, -28], pivot=(0, 4, 0))
p.add('body', [C(-5.1, 7.4, -3.2, 10.2, 2.6, 6.4, 'cloth', OCH, decal=[(FN, d_grid('#946a22', 6))]),
               C(1.8, -2.2, -3.6, 2.2, 2.2, 0.8, 'gold', '#d9c27a')])
p.add('body', collar_ring('#e8e4d8', -1.0, 1.6, m=0.75, t=0.5, open_front=True))
arm_pair(p, [sleeve('#16161c', 0.9, 9.2, mat='fold'), C(-4.4, 2.0, -3.4, 1.6, 8.4, 6.8, 'fold', '#16161c')])
p.add('left_arm', [C(-0.9, -3.0, -3.1, 5.2, 4.6, 6.2, 'cloth', OCH, decal=[(FN + ('west', 'east'), d_grid('#946a22', 6))])])
p.add('body', [C(-2.4, 9.8, -3.6, 4.8, 0.8, 0.6, 'flat', '#d9c27a', icon=False)])
for i in range(9):  # prayer beads
    p.add('body', [C(-2.6 + i * 0.6, 1.0 + abs(i - 4) * -0.9 + 3.6, -3.4, 0.6, 0.6, 0.6, 'wood', '#5a2c19')])
p = piece('jjk', 'curse_monk_hakama', 'leggings')
p.add('body', waist('#16161c') + [C(-4.9, 9.0, -3.0, 9.8, 1.6, 6.0, 'cloth', '#3e2f22')])
leg_pair(p, [trousers('#1f1f27', 0.55, 10.6, mat='fold')[0], C(-2.9, 4.0, -2.9, 5.8, 6.6, 5.8, 'fold', '#1f1f27')])
p = piece('jjk', 'curse_monk_sandals', 'boots')
leg_pair(p, [shell('right_leg', 0.38, 8.0, 12, 'cloth', '#efece4'), C(-2.6, 11.5, -3.5, 5.2, 0.7, 6.0, 'straw', '#c9ad74'),
             C(-0.4, 10.4, -3.0, 0.8, 1.2, 0.6, 'rope', '#3c2a1c'), C(-2.5, 10.7, -2.6, 5.0, 0.6, 0.8, 'rope', '#3c2a1c')])

# ---- King of curses
KIM = '#f1eee6'
p = piece('jjk', 'heian_king_kimono', 'chestplate')
p.add('body', [torso(KIM, 0.7, mat='fold'), C(-4.9, 7.4, -3.0, 9.8, 2.8, 6.0, 'cloth', '#16161b'),
               C(-1.2, 7.0, -3.4, 2.4, 3.4, 0.6, 'cloth', '#16161b')])
p.add('body', [C(-3.2, -0.3, -2.95, 1.2, 7.6, 0.3, 'cloth', '#d9d4c7')], rot=[0, 0, -20], pivot=(-1, 0, 0))
p.add('body', [C(2.0, -0.3, -2.95, 1.2, 7.6, 0.3, 'cloth', '#d9d4c7')], rot=[0, 0, 20], pivot=(1, 0, 0))
p.add('body', collar_ring('#d9d4c7', -0.9, 1.4, m=0.8, t=0.5, open_front=True))
arm_pair(p, [sleeve(KIM, 0.85, 7.0, mat='fold'), C(-4.0, 3.0, -3.4, 6.0, 8.4, 6.8, 'fold', KIM),
             C(-4.05, 10.8, -3.45, 6.1, 0.6, 6.9, 'flat', '#16161b')])
p = piece('jjk', 'heian_king_hakama', 'leggings')
p.add('body', waist('#d9d6ce'))
leg_pair(p, [trousers('#d9d6ce', 0.6, 11.0, mat='fold')[0], C(-3.0, 3.0, -3.0, 6.0, 8.4, 6.0, 'fold', '#d9d6ce'),
             C(-3.05, 2.0, -3.05, 6.1, 0.6, 6.1, 'cloth', '#16161b')])
p = piece('jjk', 'heian_king_geta', 'boots')
leg_pair(p, [shell('right_leg', 0.38, 8.4, 12.0, 'cloth', '#f3f1ec'), C(-2.6, 11.6, -3.4, 5.2, 0.8, 6.2, 'wood', '#7a5532'),
             C(-2.4, 12.4, -2.8, 4.8, 1.2, 0.8, 'wood', '#6a4529'), C(-2.4, 12.4, 1.2, 4.8, 1.2, 0.8, 'wood', '#6a4529'),
             C(-0.4, 10.4, -3.1, 0.8, 1.3, 0.7, 'rope', '#16161b'), C(-2.5, 10.7, -2.7, 5.0, 0.6, 0.8, 'rope', '#16161b')])

# =============================================================== FMA
ST = '#a7aeb8'; ST2 = '#7e8691'
p = piece('fma', 'hollow_armor_helm', 'helmet')
p.add('head', [shell('head', 1.1, -8.0, 0.4, 'steel', ST, decal=[(('north',), d_grille())]),
               C(-4.2, -10.2, -4.2, 8.4, 1.2, 8.4, 'steel', ST), C(-1.2, -9.5, -5.6, 2.4, 6.5, 1.0, 'steel', ST2),
               C(-5.6, -6.2, -5.2, 11.2, 0.8, 10.4, 'steel', ST2)])
p.add('head', [C(-0.8, -15.0, -2.6, 1.6, 6.0, 1.6, 'steel', ST), C(-0.5, -16.4, -2.3, 1.0, 1.6, 1.0, 'steel', ST)], rot=[-22.5, 0, 0], pivot=(0, -10, 0))
p.add('head', [C(-0.9, -10.4, 3.4, 1.8, 9.0, 1.4, 'fur', '#efede3'), C(-1.4, -10.9, 3.0, 2.8, 1.4, 2.0, 'steel', ST2)], anim='sway', amp=0.4, pivot=(0, -10, 4))
p = piece('fma', 'hollow_armor_cuirass', 'chestplate')
p.add('body', [torso(ST, 1.2, mat='steel', y1=11), C(-4.5, 0.6, -4.0, 9.0, 6.0, 0.8, 'steel', ST),
               C(-5.3, 9.6, -3.4, 10.6, 1.8, 6.8, 'steel', ST2), C(-1.0, 10.0, -3.8, 2.0, 1.2, 0.5, 'steel', '#d0d5dc')])
p.add('body', collar_ring(ST2, -2.4, 2.6, m=1.6, t=0.9, mat='steel'))
p.add('body', [C(-4.6, 11.0, -3.7, 9.2, 0.4, 7.4, 'leather', '#7d5a39', icon=False)])
arm_pair(p, [sleeve(ST2, 0.8, 10.6, mat='steel'), shell('right_arm', 1.1, 5.0, 10.4, 'steel', ST),
             C(-5.6, -4.2, -4.2, 6.6, 4.2, 8.4, 'steel', ST), C(-5.8, -1.0, -4.4, 3.0, 2.6, 8.8, 'steel', ST2),
             C(-4.3, -6.4, -0.8, 1.6, 2.4, 1.6, 'steel', '#d0d5dc'), C(-4.0, -7.6, -0.5, 1.0, 1.4, 1.0, 'steel', '#d0d5dc'),
             shell('right_arm', 1.25, 2.4, 3.2, 'steel', ST2)])
p = piece('fma', 'hollow_armor_cuisses', 'leggings')
p.add('body', [shell('body', 1.1, 9.0, 12.4, 'steel', ST2)])
p.add('body', [C(-2.4, 11.5, -3.6, 4.8, 7.5, 0.4, 'cloth', '#8a6a44'), C(-2.4, 11.5, 3.2, 4.8, 7.0, 0.4, 'cloth', '#8a6a44')], anim='sway', amp=0.4, pivot=(0, 12, 0))
leg_pair(p, [shell('right_leg', 0.9, -0.2, 6.4, 'steel', ST), shell('right_leg', 0.7, 6.0, 10.5, 'steel', ST2),
             C(-1.9, 5.2, -3.6, 3.8, 2.8, 1.2, 'steel', ST), C(-0.6, 5.8, -4.6, 1.2, 1.2, 1.2, 'steel', '#d0d5dc')])
p = piece('fma', 'hollow_armor_sabatons', 'boots')
leg_pair(p, [shell('right_leg', 1.0, 8.0, 12.0, 'steel', ST), C(-3.1, 11.3, -4.6, 6.2, 1.0, 7.6, 'steel', ST2),
             C(-2.8, 9.2, -4.4, 5.6, 2.3, 1.6, 'steel', ST), C(-3.2, 7.6, -3.2, 6.4, 1.0, 6.4, 'steel', ST2)])

MIL = '#2b3c74'; MILD = '#1f2c57'
p = piece('fma', 'state_military_cap', 'helmet')
p.add('head', [shell('head', 0.55, -8.3, -5.4, 'cloth', MIL), C(-5.0, -9.6, -5.2, 10.0, 1.6, 10.0, 'cloth', MIL),
               shell('head', 0.65, -6.4, -5.3, 'leather', '#111216'), C(-3.8, -5.4, -6.9, 7.6, 0.5, 2.6, 'leather', '#0d0e11'),
               C(-0.8, -7.8, -5.45, 1.6, 1.6, 0.4, 'gold', '#d4b24a'), C(-3.2, -6.0, -4.9, 6.4, 0.4, 0.3, 'gold', '#d4b24a')])
p = piece('fma', 'state_military_jacket', 'chestplate')
p.add('body', [torso(MIL, 0.7, mat='fold'), C(-0.2, -0.2, -2.8, 0.4, 12.0, 0.3, 'flat', MILD)]
      + buttons('#d4b24a', [-1.0], [1.0, 3.2, 5.4], z=-2.85, s=0.8) + belt('#16171b', 8.0, 1.5, 0.85, buckle='#d4b24a'))
p.add('body', collar_ring(MIL, -1.8, 2.2, m=0.95, t=0.7) + [C(-3.6, 1.4, -2.95, 2.4, 1.6, 0.3, 'cloth', MILD), C(1.2, 1.4, -2.95, 2.4, 1.6, 0.3, 'cloth', MILD)])
arm_pair(p, [sleeve(MIL, 0.7, 10, mat='fold'), C(-3.9, -2.9, -2.0, 4.6, 0.6, 4.0, 'cloth', MIL),
             C(-3.95, -2.95, -0.4, 4.6, 0.7, 0.8, 'gold', '#d4b24a'), shell('right_arm', 0.82, 8.8, 9.8, 'cloth', MILD)])
leg_pair(p, skirt_panel(MIL, -0.5, 3.2, m=0.8, t=0.5))
p = piece('fma', 'state_military_trousers', 'leggings')
p.add('body', waist(MIL))
leg_pair(p, [trousers(MIL, 0.4, 9, mat='fold')[0], C(-2.45, 0.0, -2.45, 0.3, 8.5, 4.9, 'flat', MILD)])
p = piece('fma', 'state_military_boots', 'boots')
leg_pair(p, boot('#121316', top=3.8, m=0.6, sole='#060608') + [shell('right_leg', 0.75, 3.6, 4.6, 'leather', '#1d1e23')])

RED = '#a8232a'
p = piece('fma', 'fullmetal_coat', 'chestplate')
p.add('body', [torso('#16161a', 0.45), C(-4.95, -0.2, -2.95, 2.6, 12.2, 5.9, 'fold', RED), C(2.35, -0.2, -2.95, 2.6, 12.2, 5.9, 'fold', RED),
               C(-4.95, -0.2, 1.95, 9.9, 12.2, 1.0, 'fold', RED, decal=[(('south',), d_flamel())])])
p.add('body', [C(-4.4, -2.2, 2.2, 8.8, 3.0, 2.6, 'fold', RED), C(-3.6, -1.4, 4.6, 7.2, 1.6, 0.5, 'fold', '#8a1b21')])
p.add('body', [C(-3.0, -0.6, -3.15, 2.0, 0.8, 0.4, 'fold', RED), C(1.0, -0.6, -3.15, 2.0, 0.8, 0.4, 'fold', RED)])
arm_pair(p, [sleeve(RED, 0.8, 8.6, mat='fold'), shell('right_arm', 0.95, 7.6, 8.8, 'fold', '#8a1b21'),
             shell('right_arm', 0.5, 8.6, 10.4, 'cloth', '#f4f4f2')])
leg_pair(p, skirt_panel(RED, -0.3, 8.4, m=0.9, t=0.5, front=False) + [C(-2.9, -0.3, -3.4, 1.6, 8.4, 0.5, 'fold', RED)])
p = piece('fma', 'fullmetal_trousers', 'leggings')
p.add('body', waist('#141418') + [C(-4.6, 9.0, -2.8, 9.2, 1.0, 5.6, 'leather', '#2c2c33'), C(-0.8, 8.9, -3.0, 1.6, 1.2, 0.4, 'steel', '#c0c4cb')])
leg_pair(p, [trousers('#141418', 0.36, 10.4, mat='leather')[0]])
p = piece('fma', 'fullmetal_boots', 'boots')
leg_pair(p, boot('#1b1714', top=6.6, m=0.62, sole='#3a1f15', cuff='#a8232a', cuff_h=0.8) + [C(-2.7, 11.4, -3.3, 5.4, 1.2, 6.4, 'leather', '#3a1f15')])

NW = '#1e2c4a'; FUR = '#efeae0'
p = piece('fma', 'northern_wall_cap', 'helmet')
p.add('head', [shell('head', 0.6, -8.4, -4.0, 'fur', FUR), C(-4.9, -9.2, -4.9, 9.8, 1.2, 9.8, 'fur', FUR),
               C(-1.0, -7.6, -5.0, 2.0, 2.0, 0.4, 'gold', '#d6b54e'), C(-5.0, -4.6, -3.5, 1.1, 4.0, 7.0, 'fur', FUR),
               C(3.9, -4.6, -3.5, 1.1, 4.0, 7.0, 'fur', FUR), C(-4.9, -4.4, 3.9, 9.8, 2.6, 1.1, 'fur', FUR)])
p = piece('fma', 'northern_wall_greatcoat', 'chestplate')
p.add('body', [torso(NW, 0.85, mat='fold'), C(-0.2, -0.2, -2.95, 0.4, 12.2, 0.3, 'flat', '#16213a')]
      + buttons('#d6b54e', [-2.2, 2.2], [1.4, 3.8, 6.2], z=-3.0, s=0.8) + belt('#2a1d14', 8.2, 1.4, 1.0, buckle='#d6b54e'))
p.add('body', [C(-5.4, -2.6, -3.4, 10.8, 3.2, 6.8, 'fur', FUR)])
arm_pair(p, [sleeve(NW, 0.85, 9.0, mat='fold'), shell('right_arm', 1.15, 8.0, 10.0, 'fur', FUR), C(-4.0, -2.8, -2.6, 4.8, 0.8, 5.2, 'fold', NW)])
leg_pair(p, skirt_panel(NW, -0.5, 10.0, m=1.0, t=0.6) + [C(-3.2, 9.1, -3.65, 6.4, 1.1, 7.3, 'fur', FUR)])
p = piece('fma', 'northern_wall_trousers', 'leggings')
p.add('body', waist(NW))
leg_pair(p, [trousers(NW, 0.4, 9.5, mat='fold')[0]])
p = piece('fma', 'northern_wall_boots', 'boots')
leg_pair(p, boot('#2b2018', top=4.6, m=0.62, sole='#120d0a', cuff=FUR, cuff_h=1.4))

WS = '#f0efeb'
p = piece('fma', 'crimson_alchemist_hat', 'helmet')
p.add('head', [shell('head', 0.55, -10.2, -6.6, 'cloth', WS), C(-4.6, -6.8, -4.6, 9.2, 1.0, 9.2, 'cloth', '#121216'),
               C(-7.0, -6.0, -7.0, 14.0, 0.5, 14.0, 'cloth', WS), C(-3.2, -10.5, -3.6, 6.4, 0.5, 7.2, 'cloth', '#dedcd5')])
p = piece('fma', 'crimson_alchemist_jacket', 'chestplate')
p.add('body', [torso('#8b1d22', 0.35), C(-4.85, -0.2, -2.85, 3.2, 12.2, 5.7, 'fold', WS), C(1.65, -0.2, -2.85, 3.2, 12.2, 5.7, 'fold', WS),
               C(-4.85, -0.2, 1.85, 9.7, 12.2, 1.0, 'fold', WS), C(-0.6, 0.2, -2.6, 1.2, 6.0, 0.3, 'flat', '#141418')])
p.add('body', [C(-2.2, -0.3, -3.05, 1.4, 6.5, 0.35, 'cloth', '#dedcd5')], rot=[0, 0, -12], pivot=(-1, 0, 0))
p.add('body', [C(0.8, -0.3, -3.05, 1.4, 6.5, 0.35, 'cloth', '#dedcd5')], rot=[0, 0, 12], pivot=(1, 0, 0))
p.add('body', [C(-3.6, 2.0, -3.1, 1.4, 0.6, 0.3, 'flat', '#c0272d')])
arm_pair(p, [sleeve(WS, 0.65, 9.8, mat='fold'), shell('right_arm', 0.78, 9.0, 9.8, 'cloth', '#dedcd5')])
leg_pair(p, skirt_panel(WS, -0.5, 5.0, m=0.75, t=0.5, front=False) + [C(-2.8, -0.5, -3.3, 1.5, 4.2, 0.5, 'fold', WS)])
p = piece('fma', 'crimson_alchemist_trousers', 'leggings')
p.add('body', waist(WS) + [C(-4.5, 9.1, -2.6, 9.0, 0.8, 5.2, 'leather', '#141418')])
leg_pair(p, [trousers(WS, 0.38, 10.6, mat='fold')[0]])
p = piece('fma', 'crimson_alchemist_shoes', 'boots')
leg_pair(p, boot('#121216', top=9.6, m=0.55, sole='#050507') + [shell('right_leg', 0.62, 8.4, 10.4, 'cloth', WS)])
