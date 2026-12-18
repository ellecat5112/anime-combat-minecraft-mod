"""New armour sets (batch 2)."""
from core import C, shell
from parts import *
from sets import piece

# ---- Naruto: Mist Swordsman
p = piece('naruto', 'mist_swordsman_wrap', 'helmet')
p.add('head', [shell('head', 0.5, -6.3, -4.5, 'cloth', '#3a4a5a'),
               C(-3.0, -6.8, -4.9, 6.0, 2.6, 0.6, 'steel', '#bfc6cf', decal=[(FN, d_lacing('#555b63', 4))])], rot=[0, 0, 12], pivot=(0, -5.5, 0))
p.add('head', [shell('head', 0.45, -3.6, 0.2, 'cloth', '#e6e1d4', decal=[(FN + ('west', 'east'), d_hstripe('#b9b2a1', 0.3, 0.36)), (FN + ('west', 'east'), d_hstripe('#b9b2a1', 0.66, 0.72))])])
p.add('head', [C(-0.6, -3.2, 4.4, 1.2, 4.5, 0.3, 'cloth', '#e6e1d4'), C(0.5, -3.2, 4.45, 1.0, 3.8, 0.3, 'cloth', '#e6e1d4')], anim='sway', amp=0.4, pivot=(0, -3, 4.5))
STRIPE = [(FN + ('west', 'east'), d_hstripe('#2a2f36', y, y + 0.12)) for y in (0.1, 0.35, 0.6, 0.85)]
p = piece('naruto', 'mist_swordsman_vest', 'chestplate')
p.add('body', [torso('#5b6670', 0.35, mat='wool'), torso('#3a4a5a', 0.8, y0=-0.2, y1=10.5, mat='wool'),
               C(-4.9, 9.6, -2.95, 9.8, 1.3, 5.9, 'leather', '#2b2420'), C(-1.1, 9.4, -3.15, 2.2, 1.7, 0.5, 'steel', '#c9ced6')])
p.add('body', [C(-4.6, -0.6, 2.85, 2.2, 13.0, 0.6, 'leather', '#2b2420')], rot=[0, 0, 35], pivot=(0, 5, 0))
p.add('body', collar_ring('#3a4a5a', -1.6, 1.8, m=1.05, t=0.6, mat='wool', open_front=True))
arm_pair(p, [shell('right_arm', 0.45, 2.0, 10.2, 'cloth', '#d9d4c6', decal=STRIPE),
             shell('right_arm', 0.6, 9.4, 10.3, 'cloth', '#2a2f36'), C(-3.6, -2.7, -2.6, 4.8, 1.6, 5.2, 'wool', '#3a4a5a')])
p = piece('naruto', 'mist_swordsman_trousers', 'leggings')
CAMO = [(FN + ('west', 'east'), d_disc('#4a5a3a', 0.3, 0.3, 2.2)), (FN + ('west', 'east'), d_disc('#3d4a31', 0.7, 0.65, 2.6)), (FN + ('west', 'east'), d_disc('#6e6a50', 0.5, 0.9, 1.8))]
p.add('body', waist('#5d6650'))
leg_pair(p, [C(-2.4, -0.2, -2.4, 4.8, 9.4, 4.8, 'fold', '#5d6650', decal=CAMO),
             shell('right_leg', 0.5, 5.0, 9.6, 'cloth', '#d9d4c6', decal=STRIPE)])
p.add('right_leg', [C(-3.1, 1.0, -1.5, 0.9, 3.0, 3.0, 'leather', '#2b2420'), shell('right_leg', 0.55, 1.4, 2.0, 'leather', '#2b2420')])
p = piece('naruto', 'mist_swordsman_sandals', 'boots')
leg_pair(p, ninja_sandal('#2d3640', '#2d3640') + [shell('right_leg', 0.42, 6.0, 8.6, 'cloth', '#d9d4c6', decal=STRIPE[:2])])

# ---- JJK: Zenin clan
ZK = '#1c1a22'; ZG = '#6b5a3a'
crest = [(('south',), d_disc('#e8e2cf', 0.5, 0.25, 3.4, ring='#9b7f45'))]
p = piece('jjk', 'zenin_clan_haori', 'chestplate')
p.add('body', [torso('#d9d3c3', 0.35), torso(ZK, 0.9, mat='fold', decal=crest)])
p.add('body', [C(-3.0, -0.3, -3.05, 1.3, 9.0, 0.3, 'cloth', '#d9d3c3'), C(1.7, -0.3, -3.05, 1.3, 9.0, 0.3, 'cloth', '#d9d3c3'),
               C(-0.8, 3.6, -3.4, 1.6, 0.5, 0.5, 'rope', '#e8e2cf'), C(-0.4, 3.9, -3.5, 0.8, 1.6, 0.4, 'rope', '#e8e2cf'),
               C(-4.95, 8.2, -3.0, 9.9, 2.4, 6.0, 'cloth', ZG)])
p.add('body', collar_ring('#d9d3c3', -0.9, 1.3, m=0.8, t=0.5, open_front=True))
arm_pair(p, [sleeve(ZK, 0.95, 6.5, mat='fold'), C(-4.1, 2.6, -3.5, 6.2, 8.6, 7.0, 'fold', ZK),
             C(-4.15, 1.0, -1.4, 0.4, 1.8, 1.8, 'flat', '#e8e2cf')])
leg_pair(p, skirt_panel(ZK, -0.4, 5.5, m=0.95, t=0.5))
p = piece('jjk', 'zenin_clan_hakama', 'leggings')
p.add('body', waist('#3b3547') + [C(-4.9, 8.8, -3.0, 9.8, 1.8, 6.0, 'cloth', ZG)])
leg_pair(p, [trousers('#3b3547', 0.55, 11.2, mat='fold')[0], C(-3.0, 3.0, -3.0, 6.0, 8.6, 6.0, 'fold', '#3b3547'),
             C(-0.2, 0.2, -3.05, 0.4, 11.0, 0.3, 'flat', '#2a2533')])
p = piece('jjk', 'zenin_clan_zori', 'boots')
leg_pair(p, [shell('right_leg', 0.38, 8.0, 12, 'cloth', '#f1eee6'), C(-2.6, 11.5, -3.6, 5.2, 0.8, 6.2, 'straw', '#cdb07a'),
             C(-2.65, 12.1, -3.65, 5.3, 0.3, 6.3, 'leather', '#2a2420'),
             C(-0.4, 10.4, -3.1, 0.8, 1.3, 0.7, 'rope', '#7a1f25'), C(-2.5, 10.7, -2.7, 5.0, 0.6, 0.8, 'rope', '#7a1f25')])

# ---- FMA: Ishvalan warrior
SAND = '#c9a77a'; DS = '#8a6a48'; TAT = '#5a2a1a'
p = piece('fma', 'ishvalan_head_wrap', 'helmet')
p.add('head', [shell('head', 0.5, -8.4, -5.4, 'cloth', SAND), C(-3.6, -9.0, -3.6, 7.2, 0.8, 7.2, 'cloth', SAND),
               C(-3.6, -5.4, -4.75, 3.0, 1.4, 0.4, 'glow', '#1b1c22'), C(0.6, -5.4, -4.75, 3.0, 1.4, 0.4, 'glow', '#1b1c22'),
               C(-0.6, -5.0, -4.7, 1.2, 0.4, 0.3, 'steel', '#b5b9bf'),
               shell('head', 0.55, -2.4, 0.2, 'cloth', DS)])
p.add('head', [C(-1.0, -6.0, 4.5, 2.0, 7.5, 0.4, 'cloth', SAND), C(1.0, -6.0, 4.4, 1.4, 6.0, 0.4, 'cloth', SAND)], anim='sway', amp=0.6, pivot=(0, -6, 4.6))
p = piece('fma', 'ishvalan_battle_jacket', 'chestplate')
p.add('body', [torso('#2a2a30', 0.35), C(-4.85, -0.2, -2.85, 3.0, 12.0, 5.7, 'fold', SAND), C(1.85, -0.2, -2.85, 3.0, 12.0, 5.7, 'fold', SAND),
               C(-4.85, -0.2, 1.85, 9.7, 12.0, 1.0, 'fold', SAND)])
p.add('body', [C(-5.0, -0.5, -3.2, 2.6, 13.0, 6.4, 'cloth', '#7a2b22', decal=[(FN, d_lacing('#5a1d17', 2))])], rot=[0, 0, -32], pivot=(0, 5, 0))
p.add('body', belt('#7a2b22', 8.6, 1.8, 0.95) + [C(2.0, 8.0, -3.4, 2.0, 4.0, 0.5, 'cloth', '#7a2b22')])
p.add('right_arm', [shell('right_arm', 0.45, -2.2, 10.0, 'cloth', '#b88865', decal=[(FN + ('west', 'east'), d_spiral(TAT, 0.5, 0.25, 0.4)), (FN + ('west', 'east'), d_hstripe(TAT, 0.55, 0.6)), (FN + ('west', 'east'), d_hstripe(TAT, 0.75, 0.8))]),
                    shell('right_arm', 0.6, 8.4, 10.2, 'leather', '#3a2a1e')])
p.add('left_arm', mir([sleeve(SAND, 0.75, 10.0, mat='fold'), shell('right_arm', 0.85, 8.6, 10.0, 'cloth', DS)]))
leg_pair(p, skirt_panel(SAND, -0.4, 6.5, m=0.9, t=0.5, front=False) + [C(-2.9, -0.4, -3.4, 1.4, 6.0, 0.5, 'fold', SAND)])
p = piece('fma', 'ishvalan_trousers', 'leggings')
p.add('body', waist('#4a3b2c'))
leg_pair(p, [trousers('#4a3b2c', 0.55, 10.4, mat='fold')[0], shell('right_leg', 0.7, 6.4, 10.4, 'fold', '#4a3b2c'),
             shell('right_leg', 0.75, 9.4, 10.2, 'rope', SAND)])
p = piece('fma', 'ishvalan_wrapped_sandals', 'boots')
leg_pair(p, [C(-2.7, 11.4, -3.6, 5.4, 0.8, 6.2, 'leather', '#5a4030'),
             shell('right_leg', 0.45, 7.0, 11.4, 'cloth', SAND, decal=[(FN + ('west', 'east'), d_hstripe('#a08560', y, y + 0.1)) for y in (0.2, 0.45, 0.7)]),
             C(-2.5, 10.6, -3.0, 5.0, 0.8, 1.0, 'leather', '#5a4030')])

NEW_SETS = [
    {'id': 'mist_swordsman', 'ns': 'naruto', 'name': 'Mist Swordsman Gear',
     'bonus': [{'effect': 'minecraft:speed', 'amplifier': 0}, {'effect': 'minecraft:water_breathing', 'amplifier': 0}, {'effect': 'minecraft:strength', 'amplifier': 0}],
     'pieces': [('mist_swordsman_wrap', 'helmet', 'Mist Swordsman Wrap', 'A slanted steel plate on a grey band, with bandages bound over the mouth.'),
                ('mist_swordsman_vest', 'chestplate', 'Mist Swordsman Vest', 'A sleeveless vest, a greatsword strap across the back and striped arm warmers.'),
                ('mist_swordsman_trousers', 'leggings', 'Mist Swordsman Trousers', 'Camouflage trousers with striped warmers and a thigh holster.'),
                ('mist_swordsman_sandals', 'boots', 'Mist Swordsman Sandals', 'Open shinobi sandals over striped shin warmers.')]},
    {'id': 'zenin_clan', 'ns': 'jjk', 'name': 'Zenin Clan Formal Wear',
     'bonus': [{'effect': 'minecraft:strength', 'amplifier': 0}, {'effect': 'minecraft:speed', 'amplifier': 0}, {'effect': 'minecraft:resistance', 'amplifier': 0}],
     'pieces': [('zenin_clan_haori', 'chestplate', 'Zenin Clan Haori', 'A dark haori with the clan crest on the back and wide hanging sleeves.'),
                ('zenin_clan_hakama', 'leggings', 'Zenin Clan Hakama', 'Pleated hakama tied with an ochre obi.'),
                ('zenin_clan_zori', 'boots', 'Zenin Clan Zori', 'Straw zori with red thongs over white tabi.')]},
    {'id': 'ishvalan_warrior', 'ns': 'fma', 'name': 'Ishvalan Warrior Garb',
     'bonus': [{'effect': 'minecraft:fire_resistance', 'amplifier': 0}, {'effect': 'minecraft:strength', 'amplifier': 0}, {'effect': 'minecraft:speed', 'amplifier': 0}],
     'pieces': [('ishvalan_head_wrap', 'helmet', 'Ishvalan Head Wrap', 'A sand-coloured desert wrap with dark round glasses and a trailing tail.'),
                ('ishvalan_battle_jacket', 'chestplate', 'Ishvalan Battle Jacket', 'An open desert coat, a red sash and a bare right arm marked with alchemic tattoos.'),
                ('ishvalan_trousers', 'leggings', 'Ishvalan Trousers', 'Loose trousers bound at the shin.'),
                ('ishvalan_wrapped_sandals', 'boots', 'Ishvalan Wrapped Sandals', 'Leather soles with cloth wraps to the knee.')]},
]
