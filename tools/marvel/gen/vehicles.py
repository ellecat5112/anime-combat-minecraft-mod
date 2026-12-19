"""Marvel vehicles and battle suits as rideable mechs (read by MechContent).

Walkers (Hulkbuster, Iron Monger, Sentinels, the Destroyer, Ultron Prime) reuse the Code Geass frame
builder (frames.kmf) with Marvel parts and colours; craft (Quinjet, Helicarrier, Blackbird, Milano,
Fantasticar, Royal Talon Fighter, Sanctuary II...) are modelled here with the same rig kit. Rigs use
vanilla ModelPart semantics: y down, the ground at y = 24, the front is -z.
"""
import importlib.util
import os

import kit
from kit import mat
from rigs import Rig
from powers import A

_spec = importlib.util.spec_from_file_location('cg_frames', os.path.join(kit.TOOLS, 'codegeass', 'gen', 'frames.py'))
FR = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(FR)


def _m(c, kind='panel'):
    return c if not c.startswith('#') else mat(c, kind)


def gun(id, name, beh, dmg, **p):
    return A(id, name, beh, 0, dmg, **p)


REPULSOR = gun('repulsor_blast', 'Repulsor Blast', 'beam', 22, range=36, width=1.0)
UNIBEAM = gun('unibeam', 'Unibeam', 'beam', 40, range=48, width=1.8, pierce=3)
MISSILES = gun('micro_missiles', 'Micro-Missiles', 'barrage', 26, count=8, spread=30, range=36, explode=1.5)
SMASH = gun('hulkbuster_smash', 'Hulkbuster Smash', 'slam', 34, distance=6, radius=5)
EYE_BEAM = gun('eye_beam', 'Eye Beams', 'beam', 30, range=40, width=1.2)
CANNONS = gun('cannons', 'Cannon Battery', 'barrage', 28, count=6, spread=16, range=48, explode=2)
LASERS = gun('blasters', 'Blasters', 'barrage', 18, count=4, spread=8, range=40)
BOMB = gun('payload', 'Payload Drop', 'eruption', 36, range=30, radius=6, launch=0.6)
RAM = gun('ram', 'Ram', 'dash', 24, distance=14, knockback=2.4)
SONIC = gun('sonic_cannon', 'Sonic Cannon', 'repulse', 12, radius=8, knockback=3)
HELLFIRE = gun('hellfire_trail', 'Hellfire Trail', 'field', 8, radius=3, duration=60, effects='wither:40:0')
PUMPKIN = gun('pumpkin_bombs', 'Pumpkin Bombs', 'barrage', 20, count=3, spread=20, range=24, explode=2)
COSMIC = gun('cosmic_wave', 'Power Cosmic Wave', 'beam', 30, range=50, width=1.4)
ANNIHILATE = gun('obliterate', 'Obliterate', 'area_burst', 50, radius=8, knockback=2)
FLAME = gun('destroyer_flame', 'Disintegration Ray', 'beam', 44, range=40, width=1.6, pierce=2)


def V(id, name, wiki, kind, builder, health, speed, weapons, flight=False, passengers=1, rarity='rare', owner=None, desc='', **spec):
    return dict(id=id, name=name, wiki=wiki, kind=kind, builder=builder, health=health, speed=speed, weapons=weapons, flight=flight,
                passengers=passengers, rarity=rarity, owner=owner, desc=desc, spec=spec)


# ============================================================================== craft builders
def quinjet(rid, body='#3A3E48', trim='#1A1C22', accent='#C8CCD4', **kw):
    B, T, Ac = _m(body), _m(trim), _m(accent, 'metal')
    r = Rig(rid)
    r.bone('hull', None, (0, 15, 0), anim='hover', amp=0.3)
    r.ccube('hull', (0, 15, 0), (6, 4, 24), B)
    r.ccube('hull', (0, 15.4, -13.5), (4, 3, 4), B)
    r.ccube('hull', (0, 13.0, -11), (4.4, 1.6, 6), 'canopy_dark')
    for sx in (-1, 1):
        r.ccube('hull', (sx * 9, 16.4, 4), (14, 0.8, 9), B)                 # swept wings
        r.ccube('hull', (sx * 15.6, 16.4, 7), (2, 0.8, 4), Ac)
        r.ccube('hull', (sx * 3.2, 11.0, 10), (0.8, 6, 5), T)               # twin tail fins, canted
        r.ccube('hull', (sx * 4.0, 15.6, 12.6), (2.6, 2.6, 1.2), 'thruster')
        r.bone(f'vtol{sx}', 'hull', (sx * 8, 17, 2), anim='rotor', amp=0.4)
        r.ccube(f'vtol{sx}', (sx * 8, 17.6, 2), (3, 0.4, 3), 'thruster')
    r.ccube('hull', (0, 13.0, 4), (5, 0.6, 12), Ac)
    return r, dict(width=3.4, height=1.6, scale=1.5, flying=True)


def helicarrier(rid, body='#5A5E66', trim='#2A2C32', **kw):
    B, T = _m(body), _m(trim)
    r = Rig(rid)
    r.bone('hull', None, (0, 12, 0), anim='hover', amp=0.25)
    r.ccube('hull', (0, 14, 0), (18, 6, 70), B)
    r.ccube('hull', (0, 10.6, 0), (22, 0.8, 74), 'deck_dark' if 'deck_dark' in kit.M.MATERIALS else T)   # flight deck
    r.ccube('hull', (7, 5.0, 6), (5, 10, 12), T)                                   # island / bridge
    r.ccube('hull', (7, 1.2, 6), (4, 2, 9), 'canopy_dark')
    for k in range(9):
        r.ccube('hull', (-4 + (k % 3) * 2.6, 10.0, -30 + k * 6.8), (1.2, 0.2, 3), 'lamp_white' if 'lamp_white' in kit.M.MATERIALS else 'canopy')
    for sx in (-1, 1):
        for sz in (-22, 22):                                                       # the four lift rotors
            r.ccube('hull', (sx * 15, 14, sz), (8, 4, 12), B)
            r.bone(f'rotor{sx}{sz}', 'hull', (sx * 18, 17.5, sz), anim='rotor', amp=1.0)
            r.ccube(f'rotor{sx}{sz}', (sx * 18, 17.5, sz), (14, 0.4, 2), T)
            r.ccube(f'rotor{sx}{sz}', (sx * 18, 17.5, sz), (2, 0.4, 14), T)
            r.ccube('hull', (sx * 18, 18.2, sz), (15, 0.8, 15), 'frame_dark')
    return r, dict(width=8.0, height=3.6, scale=2.4, flying=True)


def blackbird(rid, body='#14161C', trim='#2A2C34', accent='#E8C020', **kw):
    B, T, Ac = _m(body), _m(trim), _m(accent, 'metal')
    r = Rig(rid)
    r.bone('hull', None, (0, 16, 0))
    r.ccube('hull', (0, 16, -2), (3.6, 2.8, 30), B)
    r.ccube('hull', (0, 14.6, -12), (2.2, 1.2, 5), 'canopy_dark')
    for sx in (-1, 1):
        r.ccube('hull', (sx * 6, 16.6, 6), (10, 0.8, 14), B)
        r.ccube('hull', (sx * 4.2, 16.2, 2), (2.6, 2.6, 16), T)                 # engine nacelles
        r.ccube('hull', (sx * 4.2, 16.2, 10.4), (2.2, 2.2, 0.8), 'thruster')
        r.ccube('hull', (sx * 4.2, 12.6, 9), (0.6, 4, 3), B)
    r.ccube('hull', (0, 15.2, 1), (1.4, 0.2, 1.4), Ac)
    return r, dict(width=3.0, height=1.2, scale=1.5, flying=True)


def starfighter(rid, body='#D87A20', trim='#2A4A8A', accent='#C8CCD4', wings=2, **kw):
    """The Milano, the Benatar, Ravager M-ships, Nova Corps starblasters, Kree and Skrull fighters."""
    B, T, Ac = _m(body), _m(trim), _m(accent, 'metal')
    r = Rig(rid)
    r.bone('hull', None, (0, 15, 0), anim='hover', amp=0.35)
    r.ccube('hull', (0, 15, 0), (6, 4.6, 18), B)
    r.ccube('hull', (0, 13.4, -9.6), (4.4, 2.4, 3), 'canopy_dark')
    r.ccube('hull', (0, 17.6, 0), (5, 1.2, 14), T)
    for sx in (-1, 1):
        for k in range(wings):
            r.ccube('hull', (sx * (6 + k * 2), 15.0 + k * 2.4 - 1.2, 3 + k), (6, 0.8, 7 - k), B if k == 0 else T)
        r.ccube('hull', (sx * 3.6, 15, 9.4), (2.2, 2.6, 1.2), 'thruster')
        r.ccube('hull', (sx * 8.4, 15.4, 0), (1.2, 1.2, 6), Ac)
    return r, dict(width=3.0, height=1.6, scale=1.4, flying=True)


def fantasticar(rid, body='#1E4AA8', trim='#F4F4F8', **kw):
    B, T = _m(body), _m(trim)
    r = Rig(rid)
    r.bone('hull', None, (0, 16, 0), anim='hover', amp=0.5)
    for k, x in enumerate((-6, 0, 6)):                                          # the three detachable pods
        r.ccube('hull', (x, 16, 0), (4.2, 2.4, 9 if k != 1 else 12), B)
        r.ccube('hull', (x, 14.2, -1), (3.4, 1.4, 4), 'canopy')
        r.ccube('hull', (x, 17.6, 4), (2.4, 1.6, 2), 'thruster')
    r.ccube('hull', (0, 15.2, -5.6), (14, 0.6, 1.6), T)
    r.ccube('hull', (0, 15.8, -6.8), (2, 1.4, 1.2), T, inflate=0.1)
    return r, dict(width=3.0, height=1.2, scale=1.4, flying=True)


def glider(rid, body='#2E6A2A', trim='#5A2A7A', **kw):
    B, T = _m(body), _m(trim)
    r = Rig(rid)
    r.bone('hull', None, (0, 20, 0), anim='hover', amp=0.6)
    r.ccube('hull', (0, 21, 0), (3, 1.2, 6), B)
    for sx in (-1, 1):
        r.ccube('hull', (sx * 4.4, 21.2, 0.8), (6, 0.6, 3.6), B)
        r.ccube('hull', (sx * 7.6, 20.8, 1.8), (1.4, 1.6, 2), T)
    r.ccube('hull', (0, 20.2, -3.6), (2, 1.2, 1.4), 'sensor_red' if 'sensor_red' in kit.M.MATERIALS else T)
    r.ccube('hull', (0, 21.4, 3.4), (2.4, 1.6, 1.0), 'thruster')
    return r, dict(width=1.6, height=0.5, scale=1.0, flying=True)


def surfboard(rid, body='#D8E0E8', **kw):
    B = _m(body, 'metal')
    r = Rig(rid)
    r.bone('hull', None, (0, 21, 0), anim='hover', amp=0.7)
    r.ccube('hull', (0, 21.6, 0), (4.4, 0.6, 14), B)
    r.ccube('hull', (0, 21.6, -7.6), (3.0, 0.6, 1.4), B)
    r.ccube('hull', (0, 21.6, 7.6), (3.0, 0.6, 1.4), B)
    r.ccube('hull', (0, 22.2, 0), (3.6, 0.2, 12), 'cosmic' if 'cosmic' in kit.M.MATERIALS else B)
    return r, dict(width=1.2, height=0.4, scale=1.0, flying=True)


def hell_cycle(rid, body='#1E1A18', trim='#8A8E96', **kw):
    B, T = _m(body), _m(trim, 'metal')
    r = Rig(rid)
    r.bone('hull', None, (0, 18, 0))
    r.ccube('hull', (0, 18, 0), (2.4, 3, 12), B)
    r.ccube('hull', (0, 15.8, -5.4), (3.2, 1, 1.2), T)                         # handlebars
    r.ccube('hull', (0, 17, 3), (2.2, 1.4, 4), B)
    for k, z in enumerate((-6.2, 6.0)):
        r.bone(f'wheel{k}', 'hull', (0, 20.6, z), anim='wheel', amp=1.0)
        r.ccube(f'wheel{k}', (0, 20.6, z), (1.2, 6.4, 6.4), 'hellfire')
        r.ccube(f'wheel{k}', (0, 20.6, z), (1.4, 3.4, 3.4), T)
    r.bone('flames', 'hull', (0, 16, 6), anim='flicker', amp=1.0)
    r.ccube('flames', (0, 15.4, 7.4), (2.4, 3, 3), 'hellfire')
    return r, dict(width=1.0, height=1.2, scale=1.0, flying=False)


def chariot(rid, body='#5A5E54', trim='#2A2C28', **kw):
    """Chitauri chariot: a hover-sled with a gunner's rail."""
    B, T = _m(body), _m(trim)
    r = Rig(rid)
    r.bone('hull', None, (0, 19, 0), anim='hover', amp=0.6)
    r.ccube('hull', (0, 20, 0), (5, 1.6, 9), B)
    r.ccube('hull', (0, 17.6, -3.6), (5, 3.4, 0.8), T)
    r.ccube('hull', (0, 21.2, 4.6), (3, 1.4, 1.2), 'thruster')
    for sx in (-1, 1):
        r.ccube('hull', (sx * 3.2, 20.4, -1), (1.2, 1.0, 10), T)
    return r, dict(width=1.8, height=0.9, scale=1.2, flying=True)


def capital(rid, body='#3A2A1E', trim='#1A1210', accent='#C8A040', length=70, **kw):
    """Sanctuary II, the Dark Aster, Kree and Skrull warships: a hull, a bridge and a forest of guns."""
    B, T, Ac = _m(body), _m(trim), _m(accent, 'metal')
    L = length
    r = Rig(rid)
    r.bone('hull', None, (0, 10, 0), anim='hover', amp=0.3)
    r.ccube('hull', (0, 12, 0), (16, 10, L), B)
    r.ccube('hull', (0, 12, -L / 2 - 5), (10, 6, 10), T)
    r.ccube('hull', (0, 4, L / 5), (10, 6, L / 4), T)
    r.ccube('hull', (0, 2, L / 5 - L / 8 - 0.5), (6, 2, 1), 'canopy_dark')
    for sx in (-1, 1):
        r.ccube('hull', (sx * 14, 12, L / 6), (12, 2, L / 2), B)
        r.ccube('hull', (sx * 9, 12, L / 2 + 0.6), (4, 4, 1.2), 'thruster')
        for k in range(4):
            r.ccube('hull', (sx * 8.4, 8, -L / 2 + 8 + k * 10), (1.6, 1.6, 6), Ac)
    return r, dict(width=8.0, height=4.0, scale=2.2, flying=True)


def walker(rid, **kw):
    return FR.kmf(rid, **kw)


BUILDERS = dict(quinjet=quinjet, helicarrier=helicarrier, blackbird=blackbird, starfighter=starfighter, fantasticar=fantasticar,
                glider=glider, surfboard=surfboard, hell_cycle=hell_cycle, chariot=chariot, capital=capital, walker=walker,
                jeep=FR.jeep, vtol=FR.vtol, submarine=FR.submarine)


def build(v):
    return BUILDERS[v['builder']](v['id'], **v['spec'])


# ============================================================================== the garage
VEHICLES = [
    # --- battle suits (walkers)
    V('hulkbuster', 'Hulkbuster (Mark XLIV)', 'Hulkbuster Armor', 'walker', 'walker', 900, 0.32, [SMASH, REPULSOR, UNIBEAM, MISSILES],
      rarity='epic', owner='iron_man', desc="Veronica's answer to the Hulk: Stark's heaviest armour.",
      body='#A01818', trim='#E0B040', accent='#E0B040', frame='#3A3A40', eye='sensor_blue', head='sutherland', build=1.4, shoulders='block',
      sh_size=1.6, arms='heavy', weapon=None, height=1.05),
    V('igor_hulkbuster', 'Hulkbuster (Mark XLVIII)', 'Hulkbuster Armor', 'walker', 'walker', 1100, 0.32, [SMASH, REPULSOR, UNIBEAM, MISSILES],
      rarity='epic', owner='iron_man', body='#8A1A20', trim='#D8A838', accent='#D8A838', frame='#2A2A30', eye='sensor_blue', build=1.5,
      sh_size=1.7, arms='heavy', weapon=None, height=1.1),
    V('iron_monger', 'Iron Monger', 'Iron Monger Armor', 'walker', 'walker', 800, 0.3, [SMASH, MISSILES, REPULSOR], rarity='epic',
      owner='obadiah_stane', body='#6A6E76', trim='#3A3C44', accent='#9AA0AA', frame='#2A2C30', eye='sensor_blue', build=1.5, sh_size=1.5,
      arms='heavy', weapon='gatling', height=1.0),
    V('sentinel', 'Sentinel (Mark I)', 'Sentinels', 'walker', 'walker', 1400, 0.28, [EYE_BEAM, SMASH, MISSILES], rarity='epic',
      body='#7A3A8A', trim='#C87AB0', accent='#E8C040', frame='#3A1E44', eye='sensor_red', head='sutherland', build=1.3, sh_size=1.4,
      height=1.7, weapon=None, spinners=False, harkens=0),
    V('nimrod', 'Nimrod', 'Nimrod', 'walker', 'walker', 1600, 0.34, [EYE_BEAM, UNIBEAM, ANNIHILATE], rarity='epic',
      body='#C8C8D0', trim='#C01A22', accent='#E8C040', frame='#2A2C30', eye='sensor_red', build=1.2, height=1.4, weapon=None, back=('float',)),
    V('the_destroyer', 'The Destroyer', 'Destroyer Armor', 'walker', 'walker', 1500, 0.3, [FLAME, SMASH, ANNIHILATE], rarity='epic', owner='odin',
      body='#8A8E98', trim='#4A4C54', accent='#C8CCD4', frame='#3A3C44', eye='sensor_orange' if 'sensor_orange' in kit.M.MATERIALS else 'sensor_red',
      head='sutherland', build=1.2, height=1.3, weapon=None, spinners=False, harkens=0),
    V('ultron_prime', 'Ultron Prime', 'Ultron', 'walker', 'walker', 1200, 0.34, [EYE_BEAM, REPULSOR, ANNIHILATE], rarity='epic', owner='ultron',
      body='#B8BCC4', trim='#6A6E76', accent='#C01010', frame='#3A3C44', eye='sensor_red', build=1.2, height=1.4, weapon=None, back=('float',)),
    V('mandroid', 'Mandroid Armour', 'Mandroid', 'walker', 'walker', 500, 0.3, [REPULSOR, MISSILES], rarity='rare', owner='shield_agent',
      body='#2A3A5A', trim='#C8CCD4', accent='#E8C040', frame='#1A1C22', eye='sensor_blue', build=1.1, height=0.9, weapon='rifle'),
    # --- aircraft and starships
    V('quinjet', 'Quinjet', 'Quinjet', 'jet', 'quinjet', 600, 0.6, [LASERS, MISSILES], flight=True, passengers=6, rarity='epic',
      owner='captain_america', desc="The Avengers' VTOL jet."),
    V('helicarrier', 'S.H.I.E.L.D. Helicarrier', 'Helicarrier', 'blimp', 'helicarrier', 3000, 0.3, [CANNONS, MISSILES, BOMB], flight=True,
      passengers=8, rarity='epic', owner='nick_fury', desc="S.H.I.E.L.D.'s flying aircraft carrier, held aloft by four lift rotors."),
    V('x_jet', 'X-Jet (Blackbird)', 'Blackbird', 'jet', 'blackbird', 600, 0.7, [LASERS, SONIC], flight=True, passengers=6, rarity='epic',
      owner='cyclops', desc="The X-Men's supersonic jet, kept under the basketball court at the Xavier Institute."),
    V('milano', 'The Milano', 'Milano', 'jet', 'starfighter', 650, 0.6, [LASERS, MISSILES], flight=True, passengers=5, rarity='epic',
      owner='star_lord', body='#D87A20', trim='#2A4A8A', accent='#C8CCD4'),
    V('benatar', 'The Benatar', 'Benatar', 'jet', 'starfighter', 800, 0.62, [LASERS, CANNONS], flight=True, passengers=6, rarity='epic',
      owner='star_lord', body='#E8E8EC', trim='#C86A20', accent='#2A4A8A', wings=1),
    V('ravager_m_ship', 'Ravager M-Ship', 'M-Ship', 'jet', 'starfighter', 500, 0.62, [LASERS], flight=True, passengers=2, rarity='rare',
      owner='yondu', body='#8A3A1A', trim='#3A3A40', accent='#C8A040'),
    V('nova_starblaster', 'Nova Corps Starblaster', 'Starblaster', 'jet', 'starfighter', 420, 0.65, [LASERS], flight=True, passengers=1,
      rarity='rare', body='#E8C040', trim='#2A3A8A', accent='#C8CCD4', wings=1),
    V('royal_talon_fighter', 'Royal Talon Fighter', 'Royal Talon Fighter', 'jet', 'starfighter', 700, 0.66, [LASERS, SONIC], flight=True,
      passengers=4, rarity='epic', owner='black_panther', body='#14141A', trim='#5A3A8A', accent='#B8BCC8', wings=1),
    V('fantasticar', 'Fantasticar', 'Fantasticar', 'vtol', 'fantasticar', 500, 0.55, [LASERS], flight=True, passengers=4, rarity='epic',
      owner='mister_fantastic'),
    V('goblin_glider', 'Goblin Glider', 'Goblin Glider', 'jet', 'glider', 260, 0.7, [PUMPKIN, LASERS], flight=True, rarity='epic',
      owner='green_goblin', desc="The Green Goblin's bat-winged glider."),
    V('silver_surfer_board', "Silver Surfer's Board", 'Silver Surfer Board', 'jet', 'surfboard', 400, 0.85, [COSMIC], flight=True, rarity='epic',
      owner='silver_surfer', desc='Shaped of the Power Cosmic, faster than light.'),
    V('hell_cycle', 'Hell Cycle', 'Hell Cycle', 'jeep', 'hell_cycle', 350, 0.62, [HELLFIRE, RAM], rarity='epic', owner='ghost_rider',
      desc="Ghost Rider's motorcycle, wheels of hellfire."),
    V('spider_mobile', 'Spider-Mobile', 'Spider-Mobile', 'jeep', 'jeep', 300, 0.5, [RAM], rarity='rare', owner='spider_man',
      body='#C01A22', trim='#1A3A9A'),
    V('chitauri_chariot', 'Chitauri Chariot', 'Chitauri Chariot', 'jet', 'chariot', 260, 0.6, [LASERS], flight=True, passengers=2, rarity='rare'),
    V('sanctuary_ii', 'Sanctuary II', 'Sanctuary II', 'blimp', 'capital', 3600, 0.26, [CANNONS, BOMB, ANNIHILATE], flight=True, passengers=8,
      rarity='epic', owner='thanos', body='#5A4A3A', trim='#2A2018', accent='#C8A040', length=80),
    V('dark_aster', 'Dark Aster', 'Dark Aster', 'blimp', 'capital', 3000, 0.26, [CANNONS, BOMB], flight=True, passengers=8, rarity='epic',
      owner='ronan', body='#1A1A20', trim='#3A3A44', accent='#6A2A8A', length=70),
    V('kree_warship', 'Kree Warship', 'Kree Warship', 'blimp', 'capital', 2600, 0.28, [CANNONS, LASERS], flight=True, passengers=8, rarity='rare',
      body='#2A4AA0', trim='#1A2A5A', accent='#E8C040', length=60),
    V('skrull_warship', 'Skrull Warship', 'Skrull Warship', 'blimp', 'capital', 2600, 0.28, [CANNONS, LASERS], flight=True, passengers=8,
      rarity='rare', body='#3A6A2A', trim='#2A3A1E', accent='#7A2A8A', length=60),
    V('wakandan_submarine', 'Talokan Raider', 'Talokan', 'submarine', 'submarine', 700, 0.4, [SONIC, RAM], passengers=4, rarity='rare',
      owner='namor', body='#2A5A6A', trim='#14262E'),
]
