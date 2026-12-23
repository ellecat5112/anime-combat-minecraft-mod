"""Dragon Ball weapons, outfits, items and vehicles.

Weapons: every weapon page of the wiki (Objects that are Weapons, Swords or Guns). The famous ones are modelled by
hand with the Bleach modelling kit (x across, y along the weapon from the butt, z through it): the Power Pole, the
Z Sword, Future Trunks' Brave Sword, Tapion's sword, Yajirobe's katana, Whis' Angel Attendant's Staff, Korin's staff,
the Ox-King's axe, Shula's sword, the Bansho Fan, Sealas' staff, the Demon Fork and Scythe, the Love and Madness Wands,
the Laser Sword and Frieza's rocket launcher. The rest are built from their kind (sword, gun, staff, launcher...).

Outfits: 3D armour sets in the tools/armor3d kit (anchor-local cubes, y down, -z front): Goku's Turtle School gi, the
Whis Symbol gi, Saiyan battle armour with its Scouter, Frieza Force armour, Piccolo's weighted turban and cape,
Gohan's Great Saiyaman suit, Android 17's ranger outfit, Pride Trooper and Time Patroller uniforms, Beerus' Destroyer
garb, Whis' Angel robe, the Crane School uniform, Mr. Satan's champion outfit, Potara earrings and the Time Ring. The
other clothing pages are hand-modelled in db_clothing.py (Scouter, Turtle Shell, Wild Rider Suit...); a page added to
the wiki later gets a single generic piece from clothing_piece() until it has a model there.

Vehicles: every spaceship and vehicle page as a rideable machine (Saiyan attack balls, Capsule Corp ships, Frieza's
saucers, Flying Nimbus, cars, planes, bikes, subs).
"""
import math
import re

import kit  # noqa: F401
from kit import Model, NS
from core import C, Piece, shell
from parts import FN, arm_pair, leg_pair, torso, sleeve, collar_ring, belt, boot, trousers, waist, skirt_panel, d_hstripe, d_disc, d_vstripe
from rigs import Rig
import weapons as OPW
import wikitext as W


# ============================================================================== hand weapons
def power_pole():
    m = Model('power_pole')
    m.grip = 9
    m.cbox(0, 9, 0.9, 18, 0.9, 'power_pole')
    for y in (0.6, 17.4):
        m.cbox(0, y, 1.2, 1.2, 1.2, 'gold')
    return m


def z_sword():
    m = Model('z_sword')
    y = OPW.west_hilt(m, 5.0, 'wrap_red', 5.0, 'gold', 'gold', 1.6)
    m.box(-1.8, y, -0.35, 1.8, y + 22, 0.35, 'z_sword')
    m.box(-1.8, y + 22, -0.3, 1.8, y + 23.5, 0.3, 'edge')
    m.cbox(0, y + 1.2, 1.4, 1.4, 0.8, 'dragon_ball')
    return m


def brave_sword():
    m = Model('brave_sword')
    y = OPW.west_hilt(m, 4.0, 'wrap_brown', 2.6, 'armor_steel', 'armor_steel', 1.2)
    m.straight(y, 16, 1.3, 0.35, 'brave_sword', 'edge', tip=2.0, taper=0.9)
    return m


def tapion_sword():
    m = Model('tapion_sword')
    y = OPW.west_hilt(m, 4.0, 'wrap_purple', 3.6, 'gold', 'gold', 1.0)
    m.straight(y, 17, 1.2, 0.3, 'steel', 'edge', tip=2.4, taper=0.85)
    return m


def yajirobe_katana():
    return OPW.katana('yajirobe_katana', 'wrap_black', 'square', 'steel_dark', size=2.6)


def angel_staff():
    m = Model('angel_staff')
    end = OPW.pole(m, 20, 'gold_dark', w=0.8, grip=7)
    OPW.ball(m, 0, end + 1.6, 1.4, 'angel_staff')
    for i in range(8):
        a = i * math.pi / 4
        m.cbox(2.6 * math.cos(a), end + 1.6 + 2.6 * math.sin(a), 0.6, 0.6, 0.6, 'ki_white')
    return m


def korin_staff():
    m = Model('korin_staff')
    end = OPW.pole(m, 17, 'wood', w=0.8, grip=6)
    m.cbox(0, end + 0.8, 1.4, 1.6, 1.4, 'wood_dark')
    return m


def ox_king_axe():
    m = Model('ox_king_axe')
    end = OPW.pole(m, 18, 'wood_dark', w=1.3, grip=6)
    m.box(0.6, end - 8, -0.4, 6.0, end, 0.4, 'steel')
    m.box(6.0, end - 9, -0.3, 7.0, end + 1, 0.3, 'edge')
    m.box(-4.0, end - 6, -0.4, -0.6, end - 2, 0.4, 'steel')
    return m


def demon_fork():
    m = Model('demon_fork')
    end = OPW.pole(m, 18, 'demon_black', w=0.9, grip=6)
    m.cbox(0, end + 0.4, 4.2, 0.8, 0.8, 'demon_red')
    for x in (-1.8, 0, 1.8):
        m.straight(end + 0.8, 4 + (1 if x == 0 else 0), 0.6, 0.4, 'demon_red', None, tip=1.2)
        m.box(x - 0.3, end + 0.8, -0.2, x + 0.3, end + 4.5, 0.2, 'demon_red')
    return m


def demon_scythe():
    m = Model('demon_scythe')
    end = OPW.pole(m, 20, 'demon_black', grip=7)
    m.blade(end - 2, 11, 2.2, mat='demon_red', curve=0.4, taper=0.5)
    return m


def wand(name, mat, head):
    m = Model(name)
    end = OPW.pole(m, 10, mat, w=0.6, grip=4)
    OPW.ball(m, 0, end + 1.0, 1.0, head)
    return m


def laser_sword():
    m = Model('laser_sword')
    m.grip = 2.5
    m.cbox(0, 2.5, 1.2, 5, 1.2, 'android_steel')
    m.cbox(0, 5.4, 2.0, 0.8, 1.4, 'android_steel')
    m.cbox(0, 13, 0.8, 14, 0.5, 'ki_blue')
    return m


def ray_gun(name='ray_gun'):
    m = Model(name)
    m.grip = 2
    m.cbox(0, 2, 1.2, 4, 1.4, 'capsule_white')
    m.box(-0.6, 3.5, -0.7, 0.6, 9.5, 0.7, 'capsule_white')
    m.cbox(0, 9.8, 1.6, 0.6, 1.6, 'ki_red')
    return m


def rocket_launcher(name='rocket_launcher'):
    m = OPW.bazooka(name)
    return m


def fan(name='bansho_fan'):
    m = Model(name)
    m.grip = 2
    m.cbox(0, 3, 0.8, 6, 0.8, 'wood_dark')
    for i in range(7):
        m.cbox(-4.5 + i * 1.5, 11 + abs(i - 3) * -0.6, 1.4, 8, 0.3, 'cloth_white' if i % 2 else 'cloth_red', tilt=(i - 3) * 8)
    return m


HAND_WEAPONS = {'Power Pole': (power_pole, 'staff', 8, -2.4, 3.0, 'chain'), 'Z Sword': (z_sword, 'sword', 14, -3.2, 0.5, 'simple'),
                "Future Trunks' Sword": (brave_sword, 'sword', 11, -2.4, 0.3, 'slash'), 'Brave Sword': (brave_sword, 'sword', 11, -2.4, 0.3, 'slash'),
                "Yajirobe's Katana": (yajirobe_katana, 'sword', 9, -2.2, 0.3, 'simple'),
                "Angel Attendant's Staff": (angel_staff, 'staff', 12, -2.0, 1.0, 'cloud'), "Korin's staff": (korin_staff, 'staff', 7, -2.2, 1.0, 'cloud'),
                "The Ox-King's Axe": (ox_king_axe, 'axe', 13, -3.2, 0.6, 'explode'), 'Demon Fork': (demon_fork, 'spear', 10, -2.6, 1.0, 'flame'),
                'Demon Scythe': (demon_scythe, 'sword', 11, -2.8, 1.0, 'execute'), 'Love Wand': (lambda: wand('love_wand', 'majin_pink', 'ki_pink'), 'staff', 6, -2.0, 0.0, 'freeze'),
                'Madness Wand': (lambda: wand('madness_wand', 'demon_black', 'ki_purple'), 'staff', 7, -2.0, 0.0, 'festering'),
                'Laser Sword': (laser_sword, 'sword', 10, -2.0, 0.5, 'flame'), 'Ray Gun': (ray_gun, 'gun', 6, -2.4, 0.0, 'gun'),
                "Frieza's Rocket Launcher": (lambda: rocket_launcher('friezas_rocket_launcher'), 'cannon', 9, -3.2, 0.0, 'explode'),
                'Rocket Launcher': (rocket_launcher, 'cannon', 9, -3.2, 0.0, 'explode'), 'Bansho Fan': (fan, 'staff', 6, -2.0, 0.0, 'cloud'),
                "Sealas' Staff": (lambda: wand('sealas_staff', 'gold', 'ki_purple'), 'staff', 8, -2.2, 0.5, 'lightning'),
                "Tao's Sword": (lambda: OPW.katana('taos_sword', 'wrap_red', 'round', 'gold', size=2.6), 'sword', 9, -2.2, 0.3, 'simple'),
                "Shula's Sword": (lambda: OPW.katana('shulas_sword', 'wrap_purple', 'cross', 'black_steel', blade='black_steel', size=2.8), 'sword', 11, -2.4, 0.4, 'festering')}
EXTRA_HAND = [('tapion_sword', "Tapion's Sword", tapion_sword, 'sword', 11, -2.4, 0.3, 'slash', 'Tapion')]


def weapon_arch(title):
    t = title.lower()
    for rx, a in ((r'sword|blade|katana|cutter|edge|knife|switchblade|sasanishiki', 'sword'), (r'scythe', 'scythe'),
                  (r'axe', 'axe'), (r'lance|spear|fork|trident', 'spear'), (r'hammer|club', 'club'), (r'staff|cane|wand|rod', 'staff'),
                  (r'whip', 'whip'), (r'launcher|cannon|bazooka', 'cannon'), (r'gun|rifle|pistol|ray|blaster', 'gun'),
                  (r'bomb|grenade|acid|gas|mist|gourd|tag|remote|device|drone', 'explosive'), (r'fan', 'staff')):
        if re.search(rx, t):
            return a
    return 'sword'


ARCH_STATS = {'sword': (8, -2.4, 0.0, 'simple'), 'scythe': (10, -2.8, 1.0, 'execute'), 'axe': (10, -3.0, 0.0, 'simple'), 'spear': (8, -2.8, 1.0, 'simple'),
              'club': (10, -3.2, 0.0, 'cloud'), 'staff': (7, -2.4, 0.5, 'simple'), 'whip': (6, -2.2, 1.5, 'chain'), 'cannon': (9, -3.2, 0.0, 'explode'),
              'gun': (5, -2.6, 0.0, 'gun'), 'explosive': (7, -2.8, 0.0, 'explode'), 'dagger': (6, -1.8, 0.0, 'simple')}


# ============================================================================== armour sets
SETS = []


def new_set(sid, name, bonus, defense, rarity='rare', wiki=None):
    s = dict(id=sid, name=name, bonus=bonus, defense=defense, rarity=rarity, pieces={}, wiki=wiki)
    SETS.append(s)
    return s


def piece(s, pid, slot):
    p = Piece(NS, pid, slot)
    s['pieces'][slot] = p
    return p


def gi_set(sid, name, top, under, wrist, boots, kanji, bonus, wiki, belt_col=None, sleeves=False, mark='#1C1C22'):
    s = new_set(sid, name, bonus, [2, 6, 5, 2], 'epic', wiki)
    p = piece(s, f'{sid}_wristbands', 'helmet') if False else None
    p = piece(s, f'{sid}_top', 'chestplate')
    dec = [(('north',), d_disc('#F4F2EA', 0.72, 0.28, 1.6, ring=mark))] if kanji else []
    p.add('body', [torso(top, 0.5, decal=dec), C(-1.6, -0.1, -2.75, 3.2, 3.4, 0.3, 'cloth', under),
                   torso(top, 0.62, y0=0, y1=1.0)] + belt(belt_col or under, 8.6, 1.6, 0.7, 'cloth'))
    p.add('body', [C(1.6, 9.6, -2.9, 1.2, 3.6, 0.4, 'fold', belt_col or under)], anim='sway', amp=0.3, pivot=(1.6, 9.6, -2.9))
    if kanji:
        p.add('body', [C(-2.2, 1.4, 2.5, 4.4, 4.4, 0.3, 'flat', '#F4F2EA', decal=[(('south',), d_disc(mark, 0.5, 0.5, 2.6))])])
    arm_pair(p, ([sleeve(top, 0.5, 4.0)] if sleeves else [sleeve(under, 0.45, 2.0)]) + [shell('right_arm', 0.5, 7.4, 9.6, 'cloth', wrist)])
    p = piece(s, f'{sid}_pants', 'leggings')
    p.add('body', waist(top))
    leg_pair(p, trousers(top, 0.5, 10.0) + [shell('right_leg', 0.55, 6.5, 9.0, 'fold', top)])
    p = piece(s, f'{sid}_boots', 'boots')
    leg_pair(p, boot(boots, 8.6, sole='#2A2420', cuff='#C82020', cuff_h=0.8))
    return s


def build_sets():
    SETS.clear()
    gi_set('turtle_school_gi', "Goku's Turtle School Gi", '#F07A1E', '#2A4AB0', '#2A4AB0', '#2A4AB0', True,
           [('minecraft:strength', 1), ('minecraft:speed', 0), ('minecraft:jump_boost', 0)], 'Turtle School Uniform')
    gi_set('whis_symbol_gi', 'Whis Symbol Gi', '#F07A1E', '#2A4AB0', '#2A4AB0', '#2A4AB0', True,
           [('minecraft:strength', 1), ('minecraft:speed', 1), ('minecraft:resistance', 0)], 'Whis Symbol Gi', mark='#3A6AC8')
    gi_set('crane_school_uniform', 'Crane School Uniform', '#2E8A4A', '#E8E4D8', '#E8E4D8', '#1C1C22', True,
           [('minecraft:strength', 0), ('minecraft:speed', 1)], 'Crane School Uniform', sleeves=True)
    gi_set('demon_clothes', "Piccolo's Demon Clothes", '#5A2A8A', '#3A9ADA', '#C82020', '#8A5A2A', False,
           [('minecraft:regeneration', 0), ('minecraft:resistance', 0)], 'Demon Clothes')
    gi_set('buu_gi', 'Buu-gi', '#2A4AB0', '#E8C040', '#2A4AB0', '#1C1C22', False, [('minecraft:strength', 0), ('minecraft:jump_boost', 1)], 'Buu-gi')
    # ---- Saiyan battle armour + Scouter
    for sid, name, suit, plate, pad, bonus, wiki in (
            ('saiyan_battle_armor', 'Saiyan Battle Armor', '#1E2A6A', '#F0EEE6', '#C8A040',
             [('minecraft:resistance', 1), ('minecraft:strength', 0)], 'Battle Armor'),
            ('frieza_force_armor', 'Frieza Force Battle Armor', '#1C1C22', '#E8E4D8', '#5A3A22', [('minecraft:resistance', 0), ('minecraft:speed', 0)], None),
            ('royal_saiyan_armor', "Vegeta's Royal Armor", '#1E2A8A', '#F4F2EA', '#E8C040', [('minecraft:resistance', 1), ('minecraft:strength', 1)], None)):
        s = new_set(sid, name, bonus, [3, 8, 6, 3], 'epic', wiki)
        p = piece(s, f'{sid}_scouter', 'helmet')
        p.add('head', [C(-4.6, -5.2, -1.0, 0.6, 3.0, 2.4, 'metal', '#C8C8D0'), C(-4.8, -6.0, -4.9, 0.6, 0.6, 4.6, 'metal', '#C8C8D0'),
                       C(-4.4, -6.2, -5.0, 2.6, 2.0, 0.3, 'glow', '#30D050' if sid != 'royal_saiyan_armor' else '#E03030')])
        p = piece(s, f'{sid}_chestplate', 'chestplate')
        p.add('body', [torso(suit, 0.3), torso(plate, 0.75, y0=0, y1=8.4, mat='plate'), shell('body', 0.85, 8.2, 9.6, 'plate', pad),
                       C(-3.0, 1.0, -2.95, 6.0, 4.0, 0.3, 'plate', plate)])
        arm_pair(p, [sleeve(suit, 0.3, 3.0), C(-4.6, -2.9, -3.0, 5.4, 1.4, 6.0, 'plate', pad), C(-4.8, -1.6, -2.8, 1.2, 3.4, 5.6, 'plate', pad),
                     shell('right_arm', 0.5, 6.4, 10.0, 'cloth', '#F4F2EA')])
        if sid == 'royal_saiyan_armor':
            p.add('body', [C(-4.8, -0.5, 2.6, 9.6, 18.0, 0.5, 'fold', '#C82020')], anim='sway', amp=0.4, pivot=(0, -0.5, 2.6))
        p = piece(s, f'{sid}_leggings', 'leggings')
        p.add('body', waist(suit))
        leg_pair(p, trousers(suit, 0.35, 11) + [C(-2.6, -0.3, -2.9, 5.2, 4.0, 0.6, 'plate', plate)] if sid == 'frieza_force_armor' else trousers(suit, 0.35, 11))
        p = piece(s, f'{sid}_boots', 'boots')
        leg_pair(p, boot('#F4F2EA', 7.0, sole='#C8A040', mat='plate', cuff=pad, cuff_h=0.8))
    # ---- Piccolo's weighted turban and cape
    s = new_set('weighted_clothing', "Piccolo's Weighted Turban and Cape", [('minecraft:resistance', 1), ('minecraft:slowness', 0), ('minecraft:strength', 1)],
                [3, 7, 5, 2], 'epic', 'Weighted Clothing')
    p = piece(s, 'piccolo_turban', 'helmet')
    p.add('head', [shell('head', 0.6, -8.8, -5.0, 'fold', '#F4F2EA'), C(-1.0, -9.4, -5.0, 2.0, 2.0, 0.6, 'plate', '#5A2A8A')])
    p = piece(s, 'piccolo_cape', 'chestplate')
    p.add('body', [C(-5.6, -0.8, 2.6, 11.2, 22.0, 0.6, 'fold', '#F4F2EA')], anim='sway', amp=0.45, pivot=(0, -0.8, 2.6))
    p.add('body', [C(-6.2, -2.6, -3.0, 3.2, 2.6, 6.2, 'plate', '#F4F2EA'), C(3.0, -2.6, -3.0, 3.2, 2.6, 6.2, 'plate', '#F4F2EA'),
                   torso('#5A2A8A', 0.45)] + belt('#3A9ADA', 8.6, 1.6, 0.6, 'cloth'))
    arm_pair(p, [shell('right_arm', 0.5, 6.0, 9.6, 'cloth', '#C82020')])
    # ---- Great Saiyaman
    s = new_set('great_saiyaman_suit', 'Great Saiyaman Suit', [('minecraft:speed', 1), ('minecraft:jump_boost', 1)], [2, 6, 5, 2], 'rare', 'Great Saiyaman Suit')
    p = piece(s, 'great_saiyaman_helmet', 'helmet')
    p.add('head', [shell('head', 0.5, -8.8, -0.2, 'cloth', '#F07A1E'), C(-4.6, -5.6, -4.9, 9.2, 1.8, 0.4, 'glow', '#1C1C22')])
    p.add('head', [C(-4.0, -6.0, 4.4, 8.0, 8.0, 0.4, 'fold', '#F4F2EA')], anim='sway', amp=0.5, pivot=(0, -6, 4.4))
    p = piece(s, 'great_saiyaman_suit_top', 'chestplate')
    p.add('body', [torso('#2E6A3A', 0.5), C(-5.0, -0.6, 2.6, 10.0, 18.0, 0.5, 'fold', '#C82020')] + belt('#E8C040', 8.6, 1.4, 0.7, 'cloth'))
    arm_pair(p, [sleeve('#2E6A3A', 0.5, 9.0), shell('right_arm', 0.55, 8.4, 10.2, 'cloth', '#F4F2EA')])
    p = piece(s, 'great_saiyaman_pants', 'leggings')
    p.add('body', waist('#2E6A3A'))
    leg_pair(p, trousers('#2E6A3A', 0.45, 11))
    p = piece(s, 'great_saiyaman_boots', 'boots')
    leg_pair(p, boot('#F4F2EA', 8.0, sole='#2A2420'))
    # ---- uniforms
    for sid, name, top, bottom, trim, bonus, wiki in (
            ('pride_trooper_uniform', 'Pride Trooper Uniform', '#C82020', '#1C1C22', '#F4F2EA', [('minecraft:resistance', 1), ('minecraft:strength', 0)],
             'Pride Trooper Uniform'),
            ('time_patroller_suit', 'Time Patroller Suit', '#2A4AB0', '#1C1C22', '#E8C040', [('minecraft:speed', 1), ('minecraft:resistance', 0)],
             'Time Patroller Suit'),
            ('ranger_outfit', "Android 17's Ranger Outfit", '#3A5A3A', '#5A4A2A', '#F07A1E', [('minecraft:speed', 0), ('minecraft:regeneration', 0)], "17's Scarf"),
            ('capsule_corp_jacket', 'Capsule Corp Jacket', '#2A4AB0', '#1C1C22', '#F4F2EA', [('minecraft:haste', 1)], None)):
        s = new_set(sid, name, bonus, [2, 6, 5, 2], 'rare', wiki)
        p = piece(s, f'{sid}_top', 'chestplate')
        p.add('body', [torso(top, 0.5, decal=[(FN, d_vstripe(trim, 0.45, 0.55))]), shell('body', 0.6, 0, 1.2, 'cloth', trim)] +
              collar_ring(top, -1.6, 1.8, m=0.8, t=0.5))
        if sid == 'ranger_outfit':
            p.add('body', [C(-2.4, -1.0, -3.2, 4.8, 2.0, 1.2, 'cloth', trim)])
            p.add('body', [C(1.2, 0.6, -3.3, 1.6, 6.0, 0.4, 'fold', trim)], anim='sway', amp=0.4, pivot=(1.2, 0.6, -3.3))
        arm_pair(p, [sleeve(top, 0.5, 9.6), shell('right_arm', 0.55, 9.0, 10.2, 'cloth', trim)])
        p = piece(s, f'{sid}_pants', 'leggings')
        p.add('body', waist(bottom))
        leg_pair(p, trousers(bottom, 0.4, 11))
        p = piece(s, f'{sid}_boots', 'boots')
        leg_pair(p, boot(bottom, 8.0, sole='#101014'))
    # ---- divine robes
    for sid, name, robe, trim, skirt, bonus, wiki in (
            ('angel_robe', 'Angel Robe', '#2A2A8A', '#E8C040', '#1C1C22', [('minecraft:speed', 2), ('minecraft:slow_falling', 0), ('minecraft:resistance', 1)], None),
            ('destroyer_garb', "God of Destruction's Garb", '#1C1C22', '#E8C040', '#F4F2EA', [('minecraft:strength', 2), ('minecraft:resistance', 1)], None),
            ('supreme_kai_robe', 'Supreme Kai Robe', '#2A4AB0', '#E8C040', '#F4F2EA', [('minecraft:regeneration', 1), ('minecraft:slow_falling', 0)], None)):
        s = new_set(sid, name, bonus, [3, 8, 6, 3], 'epic', wiki)
        p = piece(s, f'{sid}_collar', 'helmet')
        if sid == 'angel_robe':
            p.add('head', [C(-3.0, -12.0, -3.0, 6.0, 0.6, 6.0, 'glow', '#F8E880')], anim='bob', amp=0.3)
            p.add('body', [C(-5.0, -1.2, -3.2, 10.0, 1.4, 6.4, 'plate', '#3A6AC8')])
        elif sid == 'destroyer_garb':
            p.add('head', [C(-3.2, -9.6, -3.0, 6.4, 1.4, 6.0, 'gold', '#E8C040'), C(-4.6, -3.4, -0.6, 0.4, 2.0, 0.6, 'gold', '#E8C040'),
                           C(4.2, -3.4, -0.6, 0.4, 2.0, 0.6, 'gold', '#E8C040')])
        else:
            for sx in (-1, 1):
                p.add('head', [C(sx * 4.3 - 0.4, -3.4, -0.6, 0.8, 0.8, 0.8, 'gold', '#F0C840'), C(sx * 4.3 - 0.5, -2.6, -0.7, 1.0, 1.4, 1.0, 'glow', '#30C060')])
        p = piece(s, f'{sid}_top', 'chestplate')
        p.add('body', [torso(robe, 0.5), shell('body', 0.65, 0, 1.6, 'gold', trim)] + belt(trim, 8.4, 1.6, 0.7, 'gold'))
        arm_pair(p, [sleeve(robe, 0.5, 3.0), shell('right_arm', 0.55, 7.0, 9.6, 'gold', trim)])
        p = piece(s, f'{sid}_skirt', 'leggings')
        p.add('body', waist(skirt))
        leg_pair(p, trousers(skirt, 0.6, 11) + skirt_panel(skirt, 0.0, 9.0, m=0.75, t=0.4))
        p = piece(s, f'{sid}_shoes', 'boots')
        leg_pair(p, boot('#1C1C22' if sid != 'angel_robe' else '#2A2A8A', 9.6, sole='#101014'))
    # ---- Mr. Satan
    s = new_set('champion_outfit', "Mr. Satan's Champion Outfit", [('minecraft:luck', 2), ('minecraft:resistance', 0)], [2, 5, 4, 2], 'rare', 'Champion Belt')
    p = piece(s, 'champion_cape', 'chestplate')
    p.add('body', [C(-5.0, -0.6, 2.6, 10.0, 18.0, 0.5, 'fold', '#F4F2EA'), torso('#F4F2EA', 0.45)] + belt('#E8C040', 8.0, 2.4, 0.8, 'gold',
                                                                                                     buckle='#F0D860'))
    arm_pair(p, [sleeve('#F4F2EA', 0.45, 3.0)])
    p = piece(s, 'champion_pants', 'leggings')
    p.add('body', waist('#F4F2EA'))
    leg_pair(p, trousers('#F4F2EA', 0.45, 11))
    # ---- single pieces
    s = new_set('potara', 'Potara Earrings', [('minecraft:strength', 1), ('minecraft:resistance', 1)], [2, 0, 0, 0], 'epic', 'Potara')
    p = piece(s, 'potara_earrings', 'helmet')
    for sx in (-1, 1):
        p.add('head', [C(sx * 4.3 - 0.4, -3.4, -0.6, 0.8, 0.8, 0.8, 'gold', '#F0C840'), C(sx * 4.3 - 0.5, -2.6, -0.7, 1.0, 1.4, 1.0, 'glow', '#30C060')])
    s = new_set('time_ring', 'Time Ring', [('minecraft:speed', 1), ('minecraft:haste', 1)], [1, 0, 0, 0], 'epic', 'Time Ring')
    p = piece(s, 'time_ring', 'helmet')
    for i in range(10):
        a = i * math.pi / 5
        p.add('head', [C(3.4 * math.cos(a) - 0.4, -11.0, 3.4 * math.sin(a) - 0.4, 0.8, 0.6, 0.8, 'glow', '#40E0F8')], anim='bob', amp=0.2)
    return SETS


SLOT_KEYS = [(r'hat|helmet|crown|sunglasses|scouter|collar|halo|mask', 'helmet'), (r'belt|pants|panties|bikini', 'leggings'),
             (r'boot|shoe', 'boots'), (r'.', 'chestplate')]


def clothing_piece(title, s):
    """A clothing page with no hand set: one piece, shaped by its slot."""
    pid = W.slug(title)[:40]
    slot = next(sl for rx, sl in SLOT_KEYS if re.search(rx, title.lower()))
    cols = ['#F07A1E', '#2A4AB0', '#5A2A8A', '#C82020', '#2E6A3A', '#1C1C22', '#E8E4D8', '#E8C040']
    c1, c2 = cols[s % len(cols)], cols[(s >> 4) % len(cols)]
    p = Piece(NS, pid, slot)
    if slot == 'helmet':
        if 'sunglasses' in title.lower():
            p.add('head', [C(-4.4, -5.2, -4.7, 8.8, 1.6, 0.4, 'glow', '#1C1C22')])
        elif 'collar' in title.lower() or 'halo' in title.lower():
            p.add('head', [shell('head', 0.4, -0.8, 0.2, 'metal', c1)])
        else:
            p.add('head', [shell('head', 0.5, -8.8, -5.6, 'cloth', c1), C(-4.6, -6.0, -6.4, 9.2, 0.5, 2.0, 'cloth', c2)])
    elif slot == 'leggings':
        p.add('body', waist(c1) + belt(c2, 9.0, 1.6, 0.7, 'leather', buckle='#E8C040'))
        leg_pair(p, trousers(c1, 0.4, 6.0))
    elif slot == 'boots':
        leg_pair(p, boot(c1, 8.0))
    else:
        p.add('body', [torso(c1, 0.5, decal=[(FN, d_hstripe(c2, 0.75, 0.85))])])
        arm_pair(p, [sleeve(c1, 0.5, 6.0)])
    return pid, slot, p


# ============================================================================== vehicles
def vehicle(vid, title, s):
    """A rideable rig for a spaceship or vehicle page: (rig, meta, kind, flying)."""
    t = title.lower()
    r = Rig(vid)
    hull = ['capsule_white', 'armor_silver', 'frieza_white', 'android_steel', 'red_ribbon'][s % 5]
    if re.search(r'attack ball|space pod|pod\b|spaceship|ship|cruiser|mothership|starship|headquarters|fortress|base', t):
        if re.search(r'attack ball|pod', t) or "bardock" in t or "nameless" in t:
            r.bone('hull', None, (0, 24, 0), anim='bob', amp=0.15)
            r.ccube('hull', (0, 13, 0), (14, 14, 14), 'saiyan_armor')
            r.ccube('hull', (0, 13, 0), (16, 10, 10), 'saiyan_armor')
            r.ccube('hull', (0, 13, 0), (10, 16, 10), 'saiyan_armor')
            r.ccube('hull', (0, 12, -7.2), (8, 6, 1), 'scouter_red')
            sc = 1.0
        elif 'frieza' in t or 'cooler' in t or 'cold' in t or 'chilled' in t:
            r.bone('hull', None, (0, 24, 0), anim='bob', amp=0.1)
            r.ccube('hull', (0, 16, 0), (32, 6, 32), 'frieza_white')
            r.ccube('hull', (0, 11, 0), (22, 6, 22), 'frieza_white')
            for i in range(8):
                a = i * math.pi / 4
                r.ccube('hull', (14 * math.cos(a), 17, 14 * math.sin(a)), (3, 2, 3), 'ki_red')
            r.ccube('hull', (0, 21, 0), (8, 4, 8), 'frieza_purple')
            sc = 2.2
        elif 'capsule' in t or 'goichi' in t or 'jaco' in t:
            r.bone('hull', None, (0, 24, 0), anim='bob', amp=0.1)
            r.ccube('hull', (0, 10, 0), (20, 16, 20), 'capsule_white')
            r.ccube('hull', (0, 10, 0), (24, 10, 24), 'capsule_white')
            r.ccube('hull', (0, 10, -10.5), (10, 4, 1), 'scouter_glass')
            for x, z in ((-8, -8), (8, -8), (-8, 8), (8, 8)):
                r.ccube('hull', (x, 20, z), (2, 8, 2), 'android_steel')
            r.ccube('hull', (0, 6, 12.2), (8, 6, 0.5), 'capsule_corp')
            sc = 1.6
        else:
            r.bone('hull', None, (0, 24, 0), anim='bob', amp=0.1)
            r.ccube('hull', (0, 14, 0), (14, 10, 30), hull)
            r.ccube('hull', (0, 10, -4), (10, 6, 12), 'scouter_glass')
            for sx in (-1, 1):
                r.ccube('hull', (sx * 12, 15, 4), (12, 2, 12), hull)
            sc = 1.8
        return r, dict(width=round(min(30 * sc / 16, 6.0), 2), height=round(min(20 * sc / 16, 6.0), 2), scale=sc), 'spaceship', True
    if 'nimbus' in t:
        r.bone('hull', None, (0, 24, 0), anim='bob', amp=0.3)
        mat = 'ki_black' if 'dark' in t else 'ki_gold'
        for x, z, w in ((0, 0, 12), (-5, 3, 8), (5, -3, 8), (0, 6, 7)):
            r.ccube('hull', (x, 20, z), (w, 5, w), mat)
        return r, dict(width=1.2, height=0.6, scale=1.0), 'cloud', True
    if re.search(r'plane|jet|copter|wing|disc|carpet|squirrel|pillar|mouse|bulma|seed|cube', t):
        r.bone('hull', None, (0, 24, 0), anim='bob', amp=0.2)
        r.ccube('hull', (0, 16, 0), (8, 8, 22), hull)
        r.ccube('hull', (0, 16, 2), (30, 1.5, 8), hull)
        r.ccube('hull', (0, 13, -6), (6, 4, 7), 'scouter_glass')
        r.ccube('hull', (0, 11, 10), (1.5, 8, 4), hull)
        return r, dict(width=1.9, height=1.0, scale=1.0), 'plane', True
    if re.search(r'submarine|boat', t):
        r.bone('hull', None, (0, 24, 0), anim='bob', amp=0.2)
        r.ccube('hull', (0, 18, 0), (10, 8, 26), hull)
        r.ccube('hull', (0, 12, -2), (5, 5, 8), hull)
        return r, dict(width=1.7, height=1.2, scale=1.0), 'boat', False
    if re.search(r'bike|motorcycle', t):
        r.bone('hull', None, (0, 24, 0))
        r.ccube('hull', (0, 17, 0), (3, 5, 16), hull)
        for z in (-7, 7):
            r.ccube('hull', (0, 20, z), (2, 8, 8), 'leather_black')
        return r, dict(width=0.8, height=0.9, scale=1.0), 'bike', False
    r.bone('hull', None, (0, 24, 0))
    r.ccube('hull', (0, 17, 0), (14, 6, 24), hull)
    r.ccube('hull', (0, 11, 2), (12, 6, 12), 'scouter_glass')
    for x, z in ((-7, -8), (7, -8), (-7, 8), (7, 8)):
        r.ccube('hull', (x, 21, z), (2, 6, 6), 'leather_black')
    return r, dict(width=1.6, height=1.3, scale=1.0), 'car', bool(re.search(r'hover|flying|fly', t))
