"""Every Knightmare Frame and vehicle of the wiki, as rideable mechs.

Each wiki page in the Knightmare Frames / Vehicles categories becomes one frame. Its family
(Lancelot, Guren, Sutherland, Gloucester...) picks the hand-built parts and colours from FAMILY,
the page's variant words (Blue Barons, Glinda, Pluton, Flight-Enabled, Cornelia version...)
recolour or add units, and its infobox gives the rest: generation -> stats, Float System -> flight,
armaments -> weapons (see WEAPON_KEYS), pilots and operators -> who deploys it and which side it is on.

LINES chains frames that one activation key upgrades through (Lancelot -> Air Cavalry -> Conquista
-> Albion); every other frame is a line of its own.
"""
import re
import zlib

import kit  # noqa: F401
import frames as Fr
import wikitext as W


def A(id, name, beh, dmg=None, cd=None, ult=False, **params):
    return dict(id=id, name=name, behavior=beh, damage=dmg, cooldown=cd, ultimate=ult, params=params, resource=None, stage=0)


# keyword in the armaments/equipment text -> weapon. First match wins per weapon id; order = priority.
WEAPON_KEYS = [
    (r'stark hadron', A('stark_hadron', 'Stark Hadron Cannon', 'beam', 80, 300, True, range=56, width=1.8, explode=3, pierce=1)),
    (r'hadron', A('hadron_cannon', 'Hadron Cannon', 'beam', 42, 160, range=44, width=1.2, explode=2, pierce=1)),
    (r'phase transition|diffusion|chaos bomb', A('phase_cannon', 'Structural Phase Transition Cannon', 'barrage', 18, 200, True, count=14, spread=40, range=36, explode=1)),
    (r'radiant wave|radiation wave|halo', A('radiant_wave', 'Radiant Wave Surger', 'strike', 48, 140, range=6, fire_seconds=4, explode=2, knockback=1.6)),
    (r'varis|particle rifle', A('varis', 'VARIS Rifle', 'projectile', 24, 40, range=44, pierce=1, width=0.5, knockback=1.0)),
    (r'energy wing', A('energy_wings', 'Energy Wings', 'barrage', 14, 160, count=12, spread=50, range=30)),
    (r'gefjun', A('gefjun', 'Gefjun Disturber', 'field', 6, 400, radius=7, duration=100, interval=20, effects='slowness:2:3,weakness:2:2')),
    (r'druid|absolute defense', A('absolute_defense', 'Absolute Defense Field', 'infinity', None, 600, duration=120, radius=4, absorption=40)),
    (r'blaze luminous|luminous', A('blaze_luminous', 'Blaze Luminous', 'self', None, 300, absorption=30, self_effects='resistance:6:2')),
    (r'excalibur|great ?sword|zweih', A('excalibur', 'Excalibur Slash', 'slash', 40, 100, range=9, count=1, width=2.4, knockback=2.0)),
    (r'maser vibration sword|\bmvs\b|vibration', A('mvs', 'MVS Slash', 'slash', 22, 50, range=7, count=2, width=1.6, knockback=1.2)),
    (r'spiral|drill', A('drill', 'Drill Strike', 'strike', 30, 80, range=5, knockback=1.4, crit=1.6, chance=0.4)),
    (r'revolving blade|katana|\bsword\b|blade', A('blade', 'Blade Slash', 'slash', 20, 45, range=6.5, count=1, width=1.4, knockback=1.0)),
    (r'lance|polearm|spear|halberd', A('lance', 'Lance Charge', 'dash', 26, 80, distance=12, knockback=2.0)),
    (r'slash harken|harken', A('slash_harken', 'Slash Harken', 'projectile', 12, 30, range=28, pull=1.4, knockback=0.4)),
    (r'missile|rocket', A('missiles', 'Missile Salvo', 'barrage', 12, 120, count=8, spread=28, range=34, explode=1)),
    (r'cannon|artillery|howitzer|railgun', A('cannon', 'Cannon Shot', 'projectile', 30, 90, range=46, explode=2, knockback=1.6)),
    (r'assault rifle|rifle|machine ?gun|gun|vulcan', A('assault_rifle', 'Assault Rifle', 'barrage', 6, 35, count=6, spread=8, range=36)),
    (r'tonfa', A('stun_tonfa', 'Stun Tonfa', 'strike', 16, 40, range=5, effects='slowness:2:2', knockback=0.8)),
    (r'claw|knife|fork', A('claw', 'Claw Strike', 'strike', 18, 40, range=5, knockback=1.0)),
    (r'chaff|smoke', A('chaff', 'Chaff Smoke', 'field', None, 400, radius=6, duration=100, interval=20, effects='blindness:3:0', on_self=0)),
    (r'factsphere', A('factsphere', 'Factsphere Scan', 'mark', None, 200, range=40, duration=300, count=6, spread=50, effects='glowing:15:0')),
]
FALLBACK = [A('slash_harken', 'Slash Harken', 'projectile', 12, 30, range=28, pull=1.4, knockback=0.4),
            A('assault_rifle', 'Assault Rifle', 'barrage', 6, 35, count=6, spread=8, range=36)]


# Signature arsenals of the iconic frames (the wiki's armament lists, shaped into four keys).
W_VARIS = A('varis', 'VARIS Rifle', 'projectile', 26, 40, range=46, pierce=1, width=0.5, knockback=1.0)
W_MVS = A('mvs', 'Twin MVS', 'slash', 24, 45, range=7, count=2, width=1.6, knockback=1.2)
W_HARKEN = A('slash_harken', 'Slash Harken', 'projectile', 12, 30, range=28, pull=1.4, knockback=0.4)
W_BLAZE = A('blaze_luminous', 'Blaze Luminous', 'self', None, 300, absorption=30, self_effects='resistance:6:2')
W_RIFLE = A('assault_rifle', 'Assault Rifle', 'barrage', 6, 35, count=6, spread=8, range=36)
W_TONFA = A('stun_tonfa', 'Stun Tonfa', 'strike', 16, 40, range=5, effects='slowness:2:2', knockback=0.8)
W_FACT = A('factsphere', 'Factsphere Scan', 'mark', None, 200, range=40, duration=300, count=6, spread=50, effects='glowing:15:0')
SIGNATURE = {
    'Lancelot': [W_VARIS, W_MVS, W_HARKEN, W_BLAZE],
    'Lancelot Air Cavalry': [W_VARIS, W_MVS, A('harken_boost', 'Harken Booster', 'projectile', 16, 30, range=34, pull=1.6), W_BLAZE],
    'Lancelot Conquista': [A('varis_hadron', 'VARIS (Hadron Mode)', 'beam', 40, 120, range=48, width=1.2, explode=2, pierce=1), W_MVS,
                           A('harken_boost', 'Harken Booster', 'projectile', 16, 30, range=34, pull=1.6), W_BLAZE],
    'Lancelot Albion': [A('super_varis', 'Super VARIS', 'beam', 60, 140, True, range=56, width=1.6, explode=3, pierce=1), W_MVS,
                        A('energy_wings', 'Energy Wings', 'barrage', 16, 140, count=14, spread=60, range=32),
                        A('albion_rush', 'Albion Rush', 'dash', 36, 80, distance=16, knockback=2.4)],
    'Guren Type-02': [A('radiant_wave', 'Radiant Wave Surger', 'strike', 52, 140, range=6, fire_seconds=4, explode=2, knockback=1.6),
                      A('fork_knife', 'Fork Knife', 'slash', 20, 40, range=6, count=1, width=1.2), W_HARKEN,
                      A('radiant_burst', 'Radiant Wave Burst', 'cone', 34, 160, range=9, angle=70, fire_seconds=3)],
    'Guren Flight-Enabled Version': [A('radiant_wave', 'Radiant Wave Surger', 'strike', 56, 140, range=6, fire_seconds=4, explode=2, knockback=1.6),
                                     A('radiant_beam', 'Extended Radiant Wave', 'beam', 44, 160, range=36, width=1.2, fire_seconds=3, pierce=1),
                                     A('fork_knife', 'Fork Knife', 'slash', 22, 40, range=6, count=1, width=1.2), W_HARKEN],
    'Guren SEITEN Eight Elements': [A('radiant_wave', 'Radiant Wave Surger', 'strike', 62, 140, range=6, fire_seconds=5, explode=2, knockback=1.8),
                                    A('radiant_beam', 'Radiant Wave Gauntlet', 'beam', 52, 160, range=40, width=1.4, fire_seconds=4, pierce=1),
                                    A('energy_wings', 'Energy Wings', 'barrage', 16, 140, count=14, spread=60, range=32),
                                    A('halo', 'Flaming Halo', 'area_burst', 80, 400, True, radius=8, knockback=2, fire_seconds=6)],
    'Burai Zero Custom': [W_RIFLE, W_HARKEN, W_FACT, A('command', 'Zero\'s Command', 'field', None, 400, radius=10, duration=160, interval=40,
                                                          effects='strength:3:1,speed:3:0', on_self=1, on_allies=1)],
    'Gawain': [A('hadron_cannon', 'Twin Hadron Cannons', 'beam', 48, 160, range=46, width=1.4, explode=2, pierce=1),
               A('finger_harkens', 'Finger Slash Harkens', 'barrage', 9, 60, count=10, spread=30, range=26, pull=0.6),
               A('druid', 'Druid System Analysis', 'mark', None, 200, range=48, duration=300, count=8, spread=70, effects='glowing:15:0,slowness:5:0'),
               A('gefjun', 'Gefjun Disturber', 'field', 6, 400, radius=7, duration=100, interval=20, effects='slowness:2:3,weakness:2:2')],
    'Shinkirō': [A('phase_cannon', 'Structural Phase Transition Cannon', 'barrage', 20, 200, True, count=16, spread=50, range=36, explode=1),
                 A('absolute_defense', 'Absolute Defense Field', 'infinity', None, 500, duration=140, radius=4, absorption=50),
                 A('wrist_hadron', 'Wrist Hadron Cannons', 'beam', 40, 120, range=40, width=1.0, pierce=1), W_HARKEN],
    'Gekka (Todoh version)': [A('revolving_blade', 'Revolving Blade', 'slash', 22, 40, range=6.5, count=2, width=1.4),
                              A('hien_souga', 'Hien Souga', 'projectile', 14, 30, range=30, pull=1.6),
                              A('missiles', 'Rocket Launcher', 'barrage', 12, 120, count=6, spread=20, range=30, explode=1),
                              A('chaff', 'Chaff Smoke', 'field', None, 400, radius=6, duration=100, interval=20, effects='blindness:3:0', on_self=0)],
    'Zangetsu': [A('seidoutou', 'Seidoutou', 'slash', 34, 50, range=7.5, count=2, width=1.8, knockback=1.4),
                 A('hien_souga', 'Hien Souga', 'projectile', 18, 30, range=32, pull=1.6),
                 A('mikazuki', 'Mikazuki Strike', 'dash', 40, 90, distance=14, knockback=2.2),
                 A('chaff', 'Chaff Smoke', 'field', None, 400, radius=6, duration=100, interval=20, effects='blindness:3:0', on_self=0)],
    'Sutherland': [W_RIFLE, W_HARKEN, W_TONFA, W_FACT],
    'Siegfried': [A('spiked_harkens', 'Spiked Slash Harkens', 'barrage', 14, 70, count=8, spread=60, range=24, pull=0.8),
                  A('spin_charge', 'Spinning Charge', 'dash', 40, 80, distance=16, knockback=2.6),
                  A('em_shield', 'Electromagnetic Shield', 'infinity', None, 500, duration=120, radius=4, absorption=40),
                  A('missiles', 'Missile Salvo', 'barrage', 12, 120, count=10, spread=30, range=34, explode=1)],
    'Sutherland Sieg': [A('hadron_cannon', 'Hadron Cannons', 'beam', 44, 150, range=44, width=1.2, explode=2, pierce=1),
                        A('spiked_harkens', 'Spiked Slash Harkens', 'barrage', 14, 70, count=8, spread=60, range=24, pull=0.8),
                        A('spin_charge', 'Spinning Charge', 'dash', 42, 80, distance=16, knockback=2.6),
                        A('missiles', 'Missile Salvo', 'barrage', 12, 120, count=10, spread=30, range=34, explode=1)],
    'Tristan': [A('polearm', 'MVS Polearm', 'slash', 28, 45, range=8, count=2, width=1.8),
                A('fortress_dive', 'Fortress Mode Dive', 'dash', 40, 100, distance=18, knockback=2.4),
                A('harken_boost', 'Harken Booster', 'projectile', 18, 30, range=34, pull=1.6),
                A('meteor', 'Meteor Strike', 'eruption', 46, 200, True, range=30, radius=5, launch=1.0)],
    'Mordred': [A('stark_hadron', 'Stark Hadron Cannon', 'beam', 90, 300, True, range=56, width=1.8, explode=3, pierce=1),
                A('blaze_shield', 'Blaze Luminous Shield', 'infinity', None, 500, duration=140, radius=4, absorption=50),
                A('missiles', 'Missile Fortress', 'barrage', 14, 120, count=12, spread=36, range=36, explode=1), W_HARKEN],
    'Galahad': [A('excalibur', 'Excalibur', 'slash', 48, 80, range=10, count=1, width=2.6, knockback=2.2),
                A('excalibur_thrust', 'Excalibur Thrust', 'dash', 46, 100, distance=14, knockback=2.4),
                A('harken_boost', 'Slash Harken', 'projectile', 18, 30, range=34, pull=1.6),
                A('knight_one', 'Knight of One', 'self', None, 600, absorption=40, self_effects='strength:15:2,resistance:15:1')],
    'Percival': [A('drill', 'Shield Drill', 'strike', 36, 70, range=5.5, knockback=1.6, crit=1.6, chance=0.4), W_BLAZE,
                 A('missiles', 'Missile Salvo', 'barrage', 12, 120, count=8, spread=28, range=34, explode=1), W_HARKEN],
    'Vincent': [A('mvs_lance', 'MVS Lance', 'slash', 26, 45, range=7.5, count=2, width=1.6),
                A('needle_blazer', 'Needle Blazer', 'beam', 30, 100, range=34, width=0.6, pierce=1), W_HARKEN, W_BLAZE],
    'Alexander': [A('knives', 'Close Combat Knives', 'slash', 18, 30, range=5.5, count=3, width=1.0),
                  A('insect_mode', 'Insect Mode', 'dash', 22, 60, distance=14, knockback=1.2),
                  A('lance_rifle', 'Assault Lance Rifle', 'barrage', 7, 35, count=6, spread=10, range=34), W_HARKEN],
}

# ------------------------------------------------------------------------------ families
BRIT, BK, JLF, CHN, EU, ZIL, NEO, OTHER = 'britannia', 'black_knights', 'jlf', 'chinese', 'europia', 'zilkhstan', 'neo_britannia', 'other'
FAMILY = [
    # (name regex, builder, spec, faction)
    (r'^Ganymede', 'kmf', dict(body='#B8A878', trim='#5A5040', accent='#C8A040', head='glasgow', build=1.25, legs='heavy', spinners=False,
                                weapon=None, harkens=0, shoulders='round'), OTHER),
    (r'^Glasgow', 'kmf', dict(body='#7E8690', trim='#4A4E56', accent='#B0B4BA', head='glasgow', build=1.15, shoulders='round', weapon='rifle'), BRIT),
    (r'^Burai Zero', 'kmf', dict(body='#2A2234', trim='#4A2A6A', accent='#D8B040', head='burai', build=1.1, shoulders='round', weapon='rifle',
                                 eye='sensor_red'), BK),
    (r'^Burai', 'kmf', dict(body='#4E5A3A', trim='#2A2E26', accent='#8A8A70', head='burai', build=1.1, shoulders='round', weapon='rifle'), BK),
    (r'^Sutherland Sieg', 'kgf', dict(body='#D07A2A', trim='#4A3A5A', accent='#E8C040'), BRIT),
    (r'^Siegfried', 'kgf', dict(body='#D06A1A', trim='#3A3A40', accent='#E8C040'), BRIT),
    (r'^Sutherland', 'kmf', dict(body='#6A4E8A', trim='#3A3048', accent='#9A9AA2', head='sutherland', weapon='rifle', arms='tonfa'), BRIT),
    (r'^Gloucester \(Cornelia', 'kmf', dict(body='#5A2A70', trim='#2E1E3A', accent='#E0B848', head='gloucester', weapon='lance', shoulders='spike',
                                           back=('cape',), capecol='#7A1A2A'), BRIT),
    (r'^Gloucester', 'kmf', dict(body='#4E3A6E', trim='#2E2640', accent='#B0A0C0', head='gloucester', weapon='lance', shoulders='spike'), BRIT),
    (r'^Lancelot Albion', 'kmf', dict(body='#F4F4F6', trim='#2A2E3A', accent='#D8B040', head='lancelot', chest='core', shoulders='wing', arms='shield',
                                      weapon='varis', weapon2='mvs', back=('energy_wings',), wingmat='energy_wing_green', build=0.9), BRIT),
    (r'^Lancelot Conquista', 'kmf', dict(body='#F2F2F4', trim='#2A2E3A', accent='#D8B040', head='lancelot', chest='core', shoulders='wing',
                                         arms='shield', weapon='varis', back=('float',), build=0.92), BRIT),
    (r'^Lancelot Club', 'kmf', dict(body='#3A5AA8', trim='#E8E8F0', accent='#D8B040', head='lancelot', chest='core', shoulders='wing',
                                    arms='shield', weapon='varis', build=0.9), BRIT),
    (r'^Lancelot (siN|Karma|Leo)', 'kmf', dict(body='#24242C', trim='#8A1A2A', accent='#D8B040', head='lancelot', chest='core', shoulders='wing',
                                               arms='shield', weapon='mvs', weapon2='mvs', back=('float',), build=0.9, eye='sensor_red'), BRIT),
    (r'^Lancelot', 'kmf', dict(body='#F2F2F4', trim='#2A2E3A', accent='#D8B040', head='lancelot', chest='core', shoulders='wing', arms='shield',
                               weapon='varis', weapon2='mvs', build=0.9), BRIT),
    (r'^Guren SEITEN', 'kmf', dict(body='#C81E28', trim='#2A2A30', accent='#D8B040', head='guren', chest='core', arms='claw_r', shoulders='round',
                                   weapon2='claws', back=('energy_wings',), wingmat='energy_wing_red', build=0.9), BK),
    (r'^Guren Flight', 'kmf', dict(body='#C81E28', trim='#2A2A30', accent='#D8B040', head='guren', chest='core', arms='claw_r', shoulders='round',
                                   weapon2='claws', back=('float',), build=0.9), BK),
    (r'^(Guren|Byakuen|Gouka|Rekka)', 'kmf', dict(body='#C81E28', trim='#2A2A30', accent='#D8B040', head='guren', chest='core', arms='claw_r',
                                                   shoulders='round', weapon2='claws', build=0.9), BK),
    (r'^Shinkir', 'kmf', dict(body='#1E1C26', trim='#3A2A4A', accent='#D8B040', head='shinkiro', chest='heavy', shoulders='heavy', weapon=None,
                              back=('druid', 'thrusters'), build=1.05, eye='sensor_red'), BK),
    (r'^Gawain', 'kmf', dict(body='#1E1E26', trim='#3A3040', accent='#D8B040', head='gawain', chest='heavy', shoulders='heavy', weapon=None,
                             back=('hadron', 'float', 'gefjun'), build=1.2, height=1.2, eye='sensor_red'), BK),
    (r'^Gekkoei', 'kmf', dict(body='#1A1A24', trim='#3A3A5A', accent='#D8B040', head='shinkiro', chest='core', shoulders='wing', weapon='mvs',
                              back=('float',), build=0.92, eye='sensor_red'), BK),
    (r'^Zangetsu', 'kmf', dict(body='#22222A', trim='#3E3E4A', accent='#D8B040', head='gekka', shoulders='samurai', weapon='katana',
                               back=('float',), extra=('skirt',)), BK),
    (r'^(Gekka|Sougetsu|Kumei|Shingetsu|Meigetsu|Keisetsu|Sekka)', 'kmf', dict(body='#4A4238', trim='#2A2620', accent='#C0A040', head='gekka',
                                                                                 shoulders='samurai', weapon='katana', extra=('skirt',)), BK),
    (r'^Akatsuki Command', 'kmf', dict(body='#3A2E5A', trim='#24203A', accent='#D8B040', head='akatsuki', weapon='rifle', back=('float',)), BK),
    (r'^Akatsuki', 'kmf', dict(body='#4E5664', trim='#2A2E36', accent='#9AA0A8', head='akatsuki', weapon='rifle', back=('float',)), BK),
    (r'^Vincent Ward', 'kmf', dict(body='#4E7A5A', trim='#2A3A30', accent='#A0B0A0', head='sutherland', weapon='rifle', weapon2='mvs',
                                   arms='tonfa', harkens=3), BRIT),
    (r'^Vincent Commander', 'kmf', dict(body='#3A4A6A', trim='#24283A', accent='#D8B040', head='vincent', weapon='lance', back=('float',)), BRIT),
    (r'^Vincent', 'kmf', dict(body='#C8B048', trim='#3A4A3A', accent='#E8E0B0', head='vincent', chest='core', shoulders='wing', weapon='mvs',
                              weapon2='mvs', back=('float',), build=0.92), BRIT),
    (r'^Tristan', 'kmf', dict(body='#B83A6A', trim='#3A2A3A', accent='#E0A040', head='round', shoulders='wing', weapon='lance', weapon2='lance',
                              back=('float', 'harken_boost'), build=0.9, height=1.15), BRIT),
    (r'^Mordred', 'kmf', dict(body='#B01E2A', trim='#2E2A30', accent='#D8B040', head='round', chest='heavy', shoulders='heavy', weapon=None,
                              back=('stark', 'float'), build=1.3, legs='heavy', height=1.15), BRIT),
    (r'^Galahad', 'kmf', dict(body='#E8E4DA', trim='#3A2E2A', accent='#D8B040', head='round', shoulders='spike', sh_size=1.2, weapon='sword',
                              back=('float', 'cape'), capecol='#2A2A6A', build=1.15, height=1.3), BRIT),
    (r'^Percival', 'kmf', dict(body='#2E3A6A', trim='#1E2230', accent='#C0C8D8', head='round', shoulders='spike', weapon='claws', weapon2='shield',
                               back=('float',)), BRIT),
    (r'^(Gareth|Palomides|Lohengrin|Agravain|Medrawd|Aroundight)', 'kmf', dict(body='#5A5A7A', trim='#2A2A3A', accent='#D8B040', head='round',
                                                                               shoulders='spike', weapon='mvs', back=('float',)), BRIT),
    (r'^Alexander', 'alexander', dict(), EU),
    (r'^Panzer', 'panzer', dict(), EU),
    (r'^Gun[- ]Ru|^Gun Du', 'gunru', dict(), CHN),
    (r'^(Shen Hu|Wang Hu)', 'kmf', dict(body='#2A4A7A', trim='#1A2238', accent='#D8B040', head='round', shoulders='spike', weapon='claws',
                                        back=('float',)), CHN),
    (r'^Mark (Nemo|Alice)', 'mark_nemo', dict(), BRIT),
    (r'^Portman', 'kmf', dict(body='#4E6A80', trim='#2A3A48', accent='#C0C8D0', head='none', build=1.25, legs='heavy', spinners=False, weapon='claws',
                              weapon2='claws', shoulders='round'), BRIT),
    (r'^Knightpolice', 'kmf', dict(body='#E8ECF2', trim='#2A4A8A', accent='#E0C040', head='sutherland', weapon='tonfa', eye='sensor_red'), BRIT),
    (r'^Rai', 'tank', dict(body='#4A5040', trim='#2A2E24', gun=20.0), JLF),
    (r'^(Zi-|Vercingetorix|Valpnir|Fleipnir|Pendulum|Moosa|Issus|Gracchus)', 'kmf', dict(body='#3A2A3A', trim='#7A2A3A', accent='#D8B040',
                                                                                        head='alexander', shoulders='spike', weapon='mvs',
                                                                                        back=('float',)), ZIL),
]

VARIANT_COLOURS = [  # (regex on the title, changes)
    (r'Blue Barons', dict(body='#2E4EA0', trim='#1A2448')),
    (r'Glinda', dict(body='#EAA8CC', trim='#F4F0F4', accent='#C8A040')),
    (r'Pluton', dict(body='#24242A', trim='#8A1A20', eye='sensor_red')),
    (r'Orpheus', dict(body='#3A3A42', trim='#C0C0C8')),
    (r'Todoh', dict(body='#2E3440', trim='#1A1E26', accent='#80A0C8')),
    (r'Crow', dict(body='#1A1A1E', trim='#3A3A3E')),
    (r'Ayano', dict(trim='#C03040')),
    (r'Leila', dict(trim='#4A70C0')),
    (r'Ryo', dict(trim='#D0A030')),
    (r'Yukiya', dict(trim='#3AA060')),
    (r'Custom|Commander|Command|Kai', dict(accent='#E0B848')),
    (r'Prototype|Type-01|Trial', dict(body='#B8B8C0')),
    (r'Drone', dict(eye='sensor_red', body='#5A5A66')),
    (r'Flight|Air', dict(back=('float',))),
    (r'Eye', dict(head='round', eye='sensor_yellow')),
]

STAT = {1: (110, 6, 0.24), 2: (130, 7, 0.25), 3: (150, 8, 0.27), 4: (170, 9, 0.28), 5: (200, 10, 0.3), 6: (230, 12, 0.31),
        7: (260, 14, 0.33), 8: (290, 15, 0.35), 9: (320, 17, 0.36)}

# Upgrade chains: one key, the frame grows with its devicer (stage names are the frames themselves).
LINES = [
    ('lancelot', 'Lancelot', ['Lancelot', 'Lancelot Air Cavalry', 'Lancelot Conquista', 'Lancelot Albion'], 'epic'),
    ('guren', 'Guren', ['Guren Type-02', 'Guren Flight-Enabled Version', 'Guren SEITEN Eight Elements'], 'epic'),
    ('gawain', 'Zero\'s Frames', ['Burai Zero Custom', 'Gawain', 'Shinkirō'], 'epic'),
    ('tohdoh', 'Tohdoh\'s Frames', ['Gekka (Todoh version)', 'Zangetsu'], 'epic'),
    ('jeremiah', 'Jeremiah\'s Frames', ['Sutherland', 'Siegfried', 'Sutherland Sieg'], 'epic'),
    ('britannian_army', 'Britannian Army Frames', ['Glasgow', 'Sutherland', 'Gloucester', 'Vincent Ward'], 'rare'),
    ('black_knights', 'Black Knights Frames', ['Burai', 'Burai Kai', 'Akatsuki Mass-Production Model', 'Akatsuki Command Model Zikisan'], 'rare'),
    ('alexander', 'Alexander', ['Alexander', 'Alexander Type-02', 'Alexander Liberte'], 'epic'),
    ('vincent', 'Vincent', ['Vincent'], 'epic'),
]
EXTRA_FRAMES = {  # frames the lines need that have no page of their own
    'Lancelot Air Cavalry': dict(wiki='Lancelot', family='Lancelot Conquista', gen=7.5,
                                 text='Float System, VARIS rifle, Maser Vibration Sword, Slash Harken, Blaze Luminous'),
}
GRUNTS = {'Glasgow': ('plains', 3), 'Sutherland': ('plains', 4), 'Gloucester': ('mountain', 2), 'Vincent Ward': ('badlands', 2),
          'Burai': ('forest', 3), 'Akatsuki Mass-Production Model': ('jungle', 2), 'Gun-Ru': ('badlands', 3), 'Panzer Hummel': ('plains', 2),
          'Portman': ('ocean', 2), 'Knightpolice': ('plains', 1), 'Gekka': ('forest', 1), 'Sutherland Eye': ('plains', 1)}
SKIP = {'Code Geass (Nightmare of Nunnally)', 'Lancelot/Suzaku of the Counterattack', 'Vercingetorix Flight Unit', 'Neo Britannian Imperial Palace',
        'Apollo\'s Chariot Launch Vehicle'}


def gen_of(f, title):
    g = W.field(f, 'kmfgen')
    m = re.search(r'(\d+)', g)
    if m:
        return min(9, max(1, int(m.group(1))))
    if re.search(r'Albion|SEITEN|Shinkir|Zangetsu|Galahad|Mordred|Tristan|Percival|Vincent|Gekkoei|Sieg', title):
        return 8
    return 6


def seed_colour(title):
    h = zlib.crc32(title.encode())
    hues = ['#5A4E8A', '#3A6A8A', '#8A3A3A', '#4A6A3A', '#6A6A72', '#8A6A3A', '#2A2A34', '#3A5A7A', '#7A3A6A', '#C8C8D0']
    return hues[h % len(hues)], hues[(h // 7) % len(hues)]


def faction_of(f, default):
    ops = (W.field(f, 'operators') + ' ' + W.field(f, 'affiliation')).lower()
    if 'black knight' in ops or 'japan liberation' in ops or 'kyoto' in ops or 'united federation' in ops:
        return BK
    if 'chinese' in ops or 'eunuch' in ops:
        return CHN
    if 'europ' in ops or 'wzero' in ops or 'w-0' in ops:
        return EU
    if 'zilkhstan' in ops:
        return ZIL
    if 'neo brit' in ops:
        return NEO
    if 'britann' in ops or 'knights of the round' in ops or 'glinda' in ops:
        return BRIT
    return default


def weapons_from(text, kind='kmf'):
    t = text.lower()
    out, seen = [], set()
    for rx, w in WEAPON_KEYS:
        if re.search(rx, t) and w['id'] not in seen:
            seen.add(w['id'])
            out.append(dict(w))
    for w in FALLBACK:
        if len(out) >= 2:
            break
        if w['id'] not in seen and kind == 'kmf':
            out.append(dict(w))
            seen.add(w['id'])
    if kind != 'kmf' and not out:
        out.append(A('cannon', 'Main Gun', 'projectile', 26, 80, range=44, explode=2, knockback=1.4))
    # keep up to four, preferring the stronger ones but always keeping one quick weapon
    return out[:4]


def slug(t):
    return W.slug(t.replace('ō', 'o'))


VEHICLE_KINDS = [
    (r'Damocles|Battleship|Avalon|Ikaruga|Carrier|Logres|Caerleon|Gallia Grande|Leviathan|Loki|Longdan|Da Longdan|Iceberg|Dreadnought',
     'ship', 8),
    (r'G-1 Base|Land Battleship|Medium Type', 'g1base', 8),
    (r'Submarine', 'submarine', 4),
    (r'Train|Railway|Rail', 'train', 6),
    (r'Blimp|Balloon', 'blimp', 6),
    (r'Rocket Truck', 'truck', 2),
    (r'Rocket', 'rocket', 2),
    (r'VTOL|Gunship', 'vtol', 6),
    (r'Jet|Bomber|Plane|Airliner|Shuttle|Aircraft', 'jet', 2),
    (r'Tank|Self-Propelled|IFV|SAM|Artillery|Flak', 'tank', 2),
    (r'Truck|Trailer|Cart|Carrier|Transport', 'truck', 6),
    (r'Boat|Hydrofoil|Destroyer|Cruiser|Ship|Craft|Patrol|Tanker', 'boat', 4),
    (r'Jeep|Ambulance|APC|Vehicle|Motorhome|Combat', 'jeep', 3),
]


def build(fr):
    fn = getattr(Fr, fr['builder'])
    r, meta = fn(fr['id'], **fr['spec'])
    return r, meta


def collect():
    pages, ib, cats = W.pages()
    out = []
    titles = sorted(t for t, v in ib.items() if v['template'] == 'Mecha' and t not in SKIP)
    titles += list(EXTRA_FRAMES)
    for title in titles:
        extra = EXTRA_FRAMES.get(title)
        f = ib[extra['wiki']]['fields'] if extra else ib[title]['fields']
        fam_title = extra['family'] if extra else title
        builder, spec, faction = 'kmf', None, None
        for rx, b, sp, fac in FAMILY:
            if re.search(rx, fam_title):
                builder, spec, faction = b, dict(sp), fac
                break
        if spec is None:
            b1, b2 = seed_colour(title)
            spec = dict(body=b1, trim='#2A2C34', accent=b2, head=['sutherland', 'round', 'vincent', 'akatsuki', 'gloucester'][zlib.crc32(title.encode()) % 5],
                        weapon='rifle' if zlib.crc32(title.encode()) % 2 else 'mvs')
            faction = OTHER
        for rx, ch in VARIANT_COLOURS:
            if re.search(rx, title) and builder == 'kmf':
                spec.update(ch)
        faction = faction_of(f, faction)
        text = ' '.join(W.field(f, k) for k in ('standardfixedarmaments', 'standardhandheldarmaments', 'optionalhandheldarmaments',
                                                 'standardequipment', 'fixedarmaments'))
        if extra:
            text = extra['text']
        flight = bool(re.search(r'float system|flight|air glide|energy wing', (W.field(f, 'standardequipment') + ' ' + title).lower())) or \
            any(u in spec.get('back', ()) for u in ('float', 'energy_wings')) or builder == 'kgf'
        if flight and builder == 'kmf' and not any(u in spec.get('back', ()) for u in ('float', 'energy_wings')):
            spec['back'] = tuple(spec.get('back', ())) + ('float',)
        g = extra['gen'] if extra else gen_of(f, title)
        hp, arm, spd = STAT[min(9, int(g))]
        ace = bool(re.search(r'Custom|Commander|Command|Lancelot|Guren|Gawain|Shinkir|Round|Galahad|Mordred|Tristan|Percival|Vincent(?! Ward)|Zangetsu',
                             title))
        if ace:
            hp, arm = hp * 1.2, arm + 2
        hm = re.search(r'([\d.]+)\s*m', W.field(f, 'height'))
        if hm and builder == 'kmf':
            spec['height'] = max(0.75, min(1.6, float(hm.group(1)) / 4.5)) * spec.get('height', 1.0) / max(spec.get('height', 1.0), 1.0)
        out.append(dict(id=slug(title), name=title, wiki=extra['wiki'] if extra else title, builder=builder, spec=spec, faction=faction,
                        kind='knightmare' if builder not in ('tank', 'gunru') else ('tank' if builder == 'tank' else 'knightmare'),
                        gen=g, health=round(hp), armor=arm, speed=round(spd, 3), flight=flight, ace=ace,
                        weapons=[dict(w) for w in SIGNATURE[title]] if title in SIGNATURE else weapons_from(text), pilots=W.field(f, 'knownpilots'), passengers=0,
                        grunt=GRUNTS.get(title)))
    for title in sorted(t for t, v in ib.items() if v['template'] == 'Vehicle' and t not in SKIP):
        f = ib[title]['fields']
        kind, pas = 'jeep', 3
        for rx, k, p in VEHICLE_KINDS:
            if re.search(rx, title):
                kind, pas = k, p
                break
        faction = faction_of(f, OTHER)
        colours = {BRIT: ('#D8D8DC', '#4A3A6A'), BK: ('#2A2A34', '#6A2A4A'), CHN: ('#5A6A48', '#C04030'), EU: ('#6A7060', '#3A4A6A'),
                   JLF: ('#4A5040', '#2A2E24'), ZIL: ('#A08A5A', '#4A3A2A'), NEO: ('#E8E8EC', '#7A2A3A'), OTHER: ('#7A7A80', '#3A3A44')}[faction]
        spec = dict(body=colours[0], trim=colours[1])
        if title == 'Avalon':
            spec.update(body='#F0F0F2', trim='#3A3E54', accent='#D8B040', length=70)
        if title == 'Ikaruga':
            spec.update(body='#24222C', trim='#5A2A4A', accent='#D8B040', length=70, glowmat='energy_wing_red')
        if title == 'Damocles':
            spec.update(body='#3A3A44', trim='#7A2A3A', length=80, blades=False)
        if kind == 'vtol' and 'Gunship' in title:
            spec['gunship'] = True
        text = W.field(f, 'armament') + ' ' + W.field(f, 'equipment')
        flying = kind in ('ship', 'vtol', 'jet', 'blimp', 'rocket')
        speed = {'tank': 0.24, 'jeep': 0.4, 'truck': 0.3, 'boat': 0.35, 'submarine': 0.3, 'train': 0.36, 'g1base': 0.2, 'ship': 0.22, 'vtol': 0.28,
                 'jet': 0.3, 'blimp': 0.18, 'rocket': 0.3}[kind]
        fly_speed = {'jet': 1.1, 'vtol': 0.55, 'ship': 0.4, 'blimp': 0.3, 'rocket': 0.9}.get(kind, 0.35)
        hp = {'ship': 900, 'g1base': 700, 'tank': 260, 'submarine': 400, 'train': 450, 'boat': 200}.get(kind, 150)
        out.append(dict(id=slug(title), name=title, wiki=title, builder=kind, spec=spec, faction=faction, kind=kind, gen=0, health=hp,
                        armor=14 if kind in ('tank', 'ship', 'g1base', 'train') else 6, speed=speed, fly_speed=fly_speed, flight=flying,
                        ace=False, weapons=weapons_from(text, kind), pilots='', passengers=pas, grunt=None))
    seen = {}
    for fr in out:
        if fr['id'] in seen:
            fr['id'] = fr['id'] + '_2'
        seen[fr['id']] = fr
    return out


FRAMES = collect()

if __name__ == '__main__':
    import collections
    print(len(FRAMES), collections.Counter(f['builder'] for f in FRAMES))
    print(collections.Counter(f['faction'] for f in FRAMES))
    for f in FRAMES[:400:23]:
        print(f['id'], f['builder'], f['gen'], f['health'], [w['name'] for w in f['weapons']], f['flight'])
