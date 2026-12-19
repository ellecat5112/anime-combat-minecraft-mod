"""The hand-built core of the Marvel pack: the Avengers, the X-Men, the Fantastic Four, the Guardians of the
Galaxy, the Spider-Family, the street-level heroes, the cosmic powers and the great villains.

Every character grows through stages (0 = base, 1 = first awakening, 2 = full power). A stage's abilities
unlock with that stage's quest, and the character's weapon evolves when the stage's first ability unlocks.
`forms` are transformations: separate entities the character mob turns into mid-fight (Bruce Banner into the
Savage Hulk and World War Hulk, Jean Grey into the Phoenix and Dark Phoenix, Thor into the God of Thunder
and King Thor, Thanos with the Infinity Gauntlet), each with its own skin or rig, size and stats.

Costume variants of every character (MCU, Ultimate, animated, game and alternate-reality versions) come
from the wiki: wikigen.py dresses every page that shares a hand-built hero's alias in that hero's costume
(see LOOK_BY_ALIAS), recoloured where the reality's version differs.
"""
import re

from powers import A, damage_for as D, kit_abilities
import wikitext as W

C = []
LOOK_BY_ALIAS = {}       # alias (lower case) -> skin spec, for every wiki variant of a hand-built hero
OWNER_BY_ALIAS = {}      # alias (lower case) -> hand-built character id
OWNER_BY_BASE = {}       # wiki title without its reality (lower case) -> hand-built character id


def F(id, name, at, shout, skin=None, mult=1.3, stage=None, scale=None, height=None, boss=None, rig=None):
    """A transformation (a separate entity the character becomes at `at` health). `rig`: (body plan, colours) for a creature form."""
    return dict(id=id, name=name, at=at, shout=shout, skin={k: v for k, v in (skin or {}).items() if v is not None}, scale=scale, mult=mult,
                stage=stage, height=height, boss=boss, rig=rig)


def ch(id, name, faction, grade, weapon, skin, abilities, palette, stages, wiki, aliases=(), kits=(), boss=False, spawn=None, desc='',
       forms=(), held=True, tags=(), slim=False, scale=1.0, race='human', origin=None, hp=None, atk=None, arm=None, spd=0.34, team=None):
    """`abilities`: (name, behaviour, stage, params) or (name, behaviour, stage, params, True) for an ultimate.
    `kits`: shared power kits from powers.KITS added after the signature moves."""
    abl, used = [], set()
    for a in abilities:
        nm, beh, st, params = a[:4]
        ult = len(a) > 4 and a[4]
        aid = W.slug(nm)[:40]
        if aid in used:
            continue
        used.add(aid)
        abl.append(A(aid, nm, beh, st, D(beh, grade, st, ult), ult, **params))
    for k in kits:
        for a in kit_abilities(k, grade):
            if a['id'] not in used and len(abl) < 14:
                used.add(a['id'])
                abl.append(a)
    if not any(a['ultimate'] for a in abl):
        top = max(a['stage'] for a in abl)
        cand = [a for a in abl if a['stage'] == top and a['damage']]
        if cand:
            cand[-1]['ultimate'] = True
            cand[-1]['damage'] = round(cand[-1]['damage'] * 1.5, 1)
    C.append(dict(id=id, name=name, faction=faction, grade=grade, health=hp or 60 + grade * 48, attack=atk or round(5 + grade * 1.8, 1),
                  armor=arm or 3 + grade, speed=spd, weapon=weapon, skin=skin, abilities=abl, palette=palette, stages=tuple(stages),
                  title=name, boss=boss, spawn=spawn, desc=desc, forms=list(forms), held=held, tags=tuple(tags), slim=slim, scale=scale,
                  wiki=wiki, summons=[], race=race, origin=origin, team=team, affiliation=team or ''))
    for al in (name,) + tuple(aliases):
        LOOK_BY_ALIAS.setdefault(al.lower(), skin)
        OWNER_BY_ALIAS.setdefault(al.lower(), id)
    OWNER_BY_BASE.setdefault(re.sub(r'\s*\(.*\)$', '', wiki).lower(), id)


SPAWN = lambda where, w=1: dict(where=where, weight=w)  # noqa: E731

# ======================================================================================== costume specs
SPIDEY = dict(outfit='suit', suit='#C01A22', sides='#1A3A9A', pattern='web', pattern_color='#101014', emblem='spider', mask='full',
              mask_color='#C01A22', hair='#5A3A22', eyes='#5A3A22')
CAP = dict(outfit='suit', suit='#1E3A8A', lower='#C02028', pattern='stripes', pattern_color='#F2F2F4', emblem='star', emblem_color='#F2F2F4',
           mask='cowl', mask_color='#1E3A8A', head_extra='wings', extra_color='#F2F2F4', gloves='#C02028', boots='#C02028', belt='#7A5A2A',
           hair='#E8D27A', eyes='#3A6AD0')
IRON = dict(outfit='armor', suit='#A01818', lower='#E0B040', arms='#A01818', shoulders='#E0B040', chest_plate='#B02020', emblem='arc',
            mask='helmet', mask_color='#E0B040', lens='#F0FCFF', outline='#7A5A10', boots='#A01818', pattern='panels', pattern_color='#6A1010',
            hair='#2A1A14', eyes='#5A3A22')
THOR = dict(outfit='armor', suit='#2A2A34', chest_plate='#8A8E98', emblem='circle', emblem_color='#C8CCD4', cape='#B01A1A', arms='#F2D2B6',
            gloves='#2A2A34', boots='#2A2A34', hair='#E8C040', style='long', eyes='#3A6AD0', beard='#C8A030')


def X_SUIT(main, alt, **kw):
    return dict(dict(outfit='suit', suit=main, sides=alt, emblem='x', emblem_color='#C02020', belt='#C02020', buckle='#E8C040',
                     gloves=alt, boots=alt), **kw)


TAG_AV = ('marvel/avengers',)
TAG_X = ('marvel/x_men', 'marvel/mutant')
TAG_F4 = ('marvel/fantastic_four',)
TAG_GG = ('marvel/guardians',)
TAG_SP = ('marvel/spider_family',)
TAG_ST = ('marvel/street',)
TAG_COS = ('marvel/cosmic',)
TAG_V = ('marvel/villain',)

# ======================================================================================== Avengers
ch('iron_man', 'Iron Man', 'ally', 8, 'stark_gauntlet', IRON,
   [('Repulsor Blast', 'projectile', 0, {'range': 34}), ('Micro-Missile Swarm', 'barrage', 0, {'count': 10}),
    ('Boot Jets', 'blink', 0, {'distance': 20}), ('Unibeam', 'beam', 1, {'range': 46, 'width': 1.4}),
    ('Energy Shield', 'infinity', 1, {'duration': 100, 'absorption': 30}), ('Smart Missiles', 'mark', 1, {'count': 4}),
    ('Nano Blades', 'slash', 1, {'range': 6}), ('Proton Cannon', 'beam', 2, {'range': 60, 'width': 2.0}, True),
    ('Bleeding Edge: Nanite Swarm', 'barrage', 2, {'count': 16, 'spread': 30}), ('Hulkbuster Protocol', 'self', 2,
                                                                                    {'self_effects': 'strength:30:3,resistance:30:2', 'heal': 30})],
   ('#E0B040', '#A01818'), ('Mark I', 'Extremis', 'Bleeding Edge'), 'Anthony Stark (Earth-616)', ('tony stark', 'anthony stark'),
   tags=TAG_AV, team='Avengers', origin='armor', desc='Genius, billionaire, philanthropist: Tony Stark in the armour he built in a cave.',
   forms=[F('iron_man_extremis', 'Iron Man (Extremis Armor)', 0.6, 'Extremis online!', dict(suit='#B01818', lower='#E8C040', lens='#80E0FF'), 1.4, 1),
          F('iron_man_bleeding_edge', 'Iron Man (Model Prime)', 0.3, 'Nanites, all of them, now!',
            dict(suit='#8A1A20', lower='#D8A830', chest_plate='#6A0A10', emblem='tri_arc', aura='#80E0FF'), 2.0, 2, boss=True)])
ch('captain_america', 'Captain America', 'ally', 7, 'captain_americas_shield', CAP,
   [('Shield Throw', 'projectile', 0, {'range': 30, 'pierce': 1}), ('Shield Bash', 'strike', 0, {'knockback': 2.2}),
    ('Super-Soldier Charge', 'dash', 0, {'distance': 12, 'knockback': 2.0}), ('Shield Ricochet', 'barrage', 1, {'count': 5, 'range': 24}),
    ('Shield Block', 'infinity', 1, {'duration': 80, 'absorption': 34}), ('Avengers Assemble!', 'self', 1,
                                                                            {'self_effects': 'strength:30:1,resistance:30:1,speed:30:0'}),
    ('Mjolnir: Worthy Strike', 'projectile', 2, {'range': 30, 'effects': 'slowness:3:1'}),
    ('Star-Spangled Smash', 'slam', 2, {'radius': 6}, True)],
   ('#1E3A8A', '#C02028'), ('Super-Soldier', 'Sentinel of Liberty', 'Worthy'), 'Steven Rogers (Earth-616)', ('steve rogers', 'nomad'),
   tags=TAG_AV, team='Avengers', origin='super_soldier_serum', desc='Steve Rogers, the first Avenger: a super-soldier out of time.')
ch('thor', 'Thor', 'ally', 9, 'mjolnir', THOR,
   [('Mjolnir Throw', 'projectile', 0, {'range': 34, 'pierce': 1}), ('Lightning Strike', 'eruption', 0, {'radius': 4, 'effects': 'slowness:3:1'}),
    ('Hammer Flight', 'blink', 0, {'distance': 22}), ('God Blast', 'beam', 1, {'range': 50, 'width': 1.6}),
    ('Thunderclap', 'repulse', 1, {'knockback': 3.6}), ('Storm Call', 'field', 1, {'radius': 8, 'effects': 'slowness:3:1'}),
    ('Bifrost', 'blink', 2, {'distance': 40}), ('Stormbreaker Cleave', 'slash', 2, {'range': 10, 'width': 2}),
    ('Odinforce', 'self', 2, {'self_effects': 'strength:30:4,resistance:30:2', 'heal': 60}),
    ('God of Thunder: Ragnarok', 'eruption', 2, {'radius': 10, 'launch': 1.0}, True)],
   ('#80C8FF', '#B01A1A'), ('Prince of Asgard', 'God of Thunder', 'All-Father'), 'Thor Odinson (Earth-616)', ('thor odinson', 'unworthy thor'),
   tags=TAG_AV + ('marvel/asgardian',), team='Avengers', race='asgardian', scale=1.08,
   desc='Thor Odinson, Asgardian God of Thunder, wielder of Mjolnir.',
   forms=[F('thor_god_of_thunder', 'Thor (God of Thunder)', 0.5, 'Bring me Thanos!', dict(glow_eyes='#C8F0FF', aura='#80C8FF'), 1.6, 1),
          F('thor_king_thor', 'King Thor (All-Father)', 0.2, 'I am the All-Father now.',
            dict(hair='#E8E8EC', beard='#E8E8EC', suit='#D8A830', chest_plate='#E8C040', cape='#8A1010', glow_eyes='#E8F8FF'), 2.2, 2, boss=True)])
ch('bruce_banner', 'Bruce Banner', 'ally', 6, None,
   dict(outfit='casual', top='#6A3A9A', bottom='#3A3A44', hair='#5A3A22', style='short', eyes='#5A3A22', glasses=True),
   [('Gamma Surge', 'self', 0, {'self_effects': 'strength:20:1,resistance:20:0'}), ('Science Bros', 'mark', 0, {}),
    ('Hulk Smash!', 'strike', 1, {'knockback': 3.0, 'crit': 2.4}), ('Thunderclap', 'repulse', 1, {'knockback': 4.0}),
    ('Gamma Leap', 'slam', 1, {'distance': 18, 'radius': 6}), ('World Breaker Stomp', 'eruption', 2, {'radius': 10, 'launch': 1.2}, True),
    ('The Madder He Gets', 'self', 2, {'self_effects': 'strength:30:4,resistance:30:2', 'heal': 80})],
   ('#4A8A2A', '#6A3A9A'), ('Banner', 'Savage Hulk', 'World Breaker'), 'Bruce Banner (Earth-616)', ('dr. bruce banner',),
   tags=TAG_AV + ('marvel/gamma',), team='Avengers', origin='gamma', desc='Dr. Bruce Banner. You would not like him when he is angry.',
   forms=[F('hulk', 'Hulk', 0.7, 'HULK SMASH!', dict(outfit='bare', skin='#4A8A2A', bottom='#6A3A9A', hair='#1C1C22'), 1.8, 1, scale=1.6),
          F('grey_hulk', 'Hulk (Joe Fixit)', 0.45, 'Mr. Fixit takes care of business.', dict(outfit='bare', skin='#7A7E86', bottom='#2A2A30'), 1.9, 1,
            scale=1.5),
          F('world_war_hulk', 'World War Hulk', 0.2, 'HULK IS STRONGEST THERE IS!',
            dict(outfit='armor', suit='#5A5E68', arms='#4A8A2A', skin='#4A8A2A', chest_plate='#7A7E88', boots='#3A3A44', glow_eyes='#C0FF60',
                 mask=None), 2.6, 2, scale=1.8, boss=True)])
ch('black_widow', 'Black Widow', 'ally', 5, 'widows_bite',
   dict(outfit='suit', suit='#1A1A20', belt='#C8A040', buckle='#C01A22', emblem='diamond', emblem_color='#C01A22', hair='#B03A1E', style='long',
        eyes='#2E8A4A'),
   [("Widow's Bite", 'freeze_frame', 0, {'freeze_seconds': 3}), ('Leg Takedown', 'strike', 0, {'knockback': 1.6}),
    ('Twin Pistols', 'barrage', 0, {'count': 6}), ('Red Room Training', 'codegeass:future_sight', 1, {'duration': 220, 'dodges': 3}),
    ('Smoke Grenade', 'field', 1, {'effects': 'blindness:4:0'}), ("Widow's Line", 'blink', 1, {'distance': 16})],
   ('#C01A22', '#1A1A20'), ('Spy', 'Red Room Graduate', 'Black Widow'), 'Natalia Romanova (Earth-616)', ('natasha romanoff', 'natalia romanova'),
   kits=('martial',), tags=TAG_AV, team='Avengers', slim=True, desc='Natasha Romanoff, the Red Room\'s finest spy turned Avenger.')
ch('hawkeye', 'Hawkeye', 'ally', 5, 'hawkeyes_bow',
   dict(outfit='suit', suit='#5A2A7A', sides='#1A1A20', mask='domino', mask_color='#5A2A7A', emblem='letter_a', emblem_color='#1A1A20',
        hair='#E8D27A', eyes='#3A6AD0'),
   [('Trick Arrow', 'projectile', 0, {'range': 44}), ('Explosive Arrow', 'area_burst', 0, {'explode': 2}),
    ('Net Arrow', 'freeze_frame', 0, {'freeze_seconds': 3}), ('Arrow Volley', 'barrage', 1, {'count': 10}),
    ('Pym-Particle Arrow', 'area_burst', 2, {'explode': 4, 'radius': 6}, True), ('Never Miss', 'mark', 1, {'count': 3})],
   ('#5A2A7A', '#1A1A20'), ('Archer', 'Ronin', 'Hawkeye'), 'Clinton Barton (Earth-616)', ('clint barton', 'ronin'),
   tags=TAG_AV, team='Avengers', desc='Clint Barton, the world\'s greatest marksman.')
ch('kate_bishop', 'Hawkeye (Kate Bishop)', 'ally', 5, 'hawkeyes_bow',
   dict(outfit='suit', suit='#5A2A7A', sides='#1A1A20', emblem='diamond', emblem_color='#1A1A20', hair='#1C1C22', style='long', eyes='#5A3A22'),
   [('Trick Arrow', 'projectile', 0, {'range': 44}), ('Boomerang Arrow', 'projectile', 0, {'range': 30}),
    ('Arrow Volley', 'barrage', 1, {'count': 10}), ('Pizza Dog Assist', 'summon', 1, {'entity': 'minecraft:wolf', 'count': 1})],
   ('#5A2A7A', '#1A1A20'), ('Archer', 'Young Avenger', 'Hawkeye'), 'Katherine Bishop (Earth-616)', ('kate bishop',), tags=TAG_AV, slim=True)
ch('ant_man', 'Ant-Man', 'ally', 5, None,
   dict(outfit='suit', suit='#A01A1A', sides='#1A1A20', lower='#1A1A20', mask='helmet', mask_color='#A01A1A', lens='#F08A10', outline='#3A3A44',
        emblem='circle', emblem_color='#3A3A44', belt='#3A3A44'),
   [('Shrink', 'blink', 0, {'distance': 12}), ('Tiny Punch', 'strike', 0, {'crit': 2.6}), ('Ant Army', 'summon', 0,
                                                                                              {'entity': 'minecraft:silverfish', 'count': 6}),
    ('Pym Disc', 'projectile', 1, {}), ('Giant-Man', 'self', 1, {'self_effects': 'strength:30:3,resistance:30:1'}),
    ('Quantum Realm', 'domain', 2, {'radius': 10}, True)],
   ('#A01A1A', '#1A1A20'), ('Thief', 'Ant-Man', 'Giant-Man'), 'Scott Lang (Earth-616)', ('scott lang',), tags=TAG_AV, origin='pym_particles',
   forms=[F('giant_man', 'Giant-Man', 0.4, 'Going big!', {}, 1.8, 1, scale=3.0)])
ch('hank_pym', 'Hank Pym', 'ally', 6, None,
   dict(outfit='suit', suit='#1A3A9A', sides='#A01A1A', mask='helmet', mask_color='#A01A1A', lens='#C8C8D0', outline='#3A3A44', hair='#E8D27A'),
   [('Shrink', 'blink', 0, {}), ('Pym Particles', 'self', 0, {'self_effects': 'strength:20:2,resistance:20:1'}),
    ('Insect Command', 'summon', 0, {'entity': 'minecraft:silverfish', 'count': 6}), ('Yellowjacket Sting', 'projectile', 1, {'effects': 'poison:4:1'}),
    ('Goliath Stomp', 'slam', 2, {'radius': 7}, True)],
   ('#1A3A9A', '#A01A1A'), ('Ant-Man', 'Yellowjacket', 'Goliath'), 'Henry Pym (Earth-616)', ('henry pym', 'yellowjacket', 'goliath'), tags=TAG_AV,
   origin='pym_particles', forms=[F('goliath', 'Goliath', 0.35, 'Goliath!', dict(suit='#1A3A9A', sides='#E8C020'), 1.9, 2, scale=3.4)])
ch('wasp', 'Wasp', 'ally', 5, None,
   dict(outfit='suit', suit='#E8C020', sides='#1A1A20', emblem='bolt', emblem_color='#1A1A20', mask='domino', mask_color='#1A1A20',
        hair='#1C1C22', style='bob'),
   [('Wasp Sting', 'projectile', 0, {'effects': 'slowness:3:1'}), ('Shrink & Fly', 'blink', 0, {'distance': 16}), ('Sting Barrage', 'barrage', 1, {}),
    ('Giant-Woman', 'self', 2, {'self_effects': 'strength:30:2,resistance:30:1'})],
   ('#E8C020', '#1A1A20'), ('Wasp', 'Founding Avenger', 'Giant-Woman'), 'Janet Van Dyne (Earth-616)', ('janet van dyne', 'hope van dyne'),
   tags=TAG_AV, slim=True, origin='pym_particles')
ch('vision', 'Vision', 'ally', 8, None,
   dict(outfit='suit', suit='#2A8A3A', sides='#E8C020', cape='#E8C020', skin='#C01A22', hair='#C01A22', style='bald', emblem='diamond',
        emblem_color='#E8C020', head_extra='gem', extra_color='#E8C020', pattern='circuit', pattern_color='#1E6A2A', glow_eyes='#E8C020'),
   [('Solar Beam', 'beam', 0, {'range': 44}), ('Density Phase', 'blink', 0, {'distance': 14}), ('Diamond-Hard Density', 'infinity', 0, {}),
    ('Phasing Strike', 'strike', 1, {'crit': 2.6}), ('Mind Stone Blast', 'beam', 2, {'range': 60, 'width': 2.0}, True),
    ('Synthezoid Analysis', 'codegeass:future_sight', 1, {'duration': 240})],
   ('#E8C020', '#C01A22'), ('Synthezoid', 'Avenger', 'White Vision'), 'Vision (Earth-616)', ('white vision',), tags=TAG_AV, race='synthezoid',
   forms=[F('white_vision', 'White Vision', 0.3, 'I am... Vision.', dict(suit='#E8E8EC', sides='#C8C8D0', skin='#F0F0F4', cape='#C8C8D0'), 1.6, 2)])
ch('scarlet_witch', 'Scarlet Witch', 'ally', 9, None,
   dict(outfit='suit', suit='#A01A2A', cape='#C01A2A', head_extra='tiara', extra_color='#C01A2A', hair='#7A2A1E', style='long', eyes='#3A6AD0',
        gloves='#A01A2A', boots='#A01A2A'),
   [('Hex Bolt', 'projectile', 0, {'range': 32, 'effects': 'weakness:4:1'}), ('Chaos Shield', 'infinity', 0, {}),
    ('Telekinetic Lift', 'pull', 0, {'pull': 1.6}), ('Probability Hex', 'swap', 1, {'effects': 'nausea:5:0,weakness:5:1'}),
    ('Chaos Magic Storm', 'vortex', 1, {'radius': 6}), ('Mind Weave', 'swap', 1, {'effects': 'slowness:5:2'}),
    ('No More Mutants', 'marvel:snap', 2, {'radius': 14, 'fraction': 0.5}, True), ('Reality Warp', 'domain', 2, {'radius': 12})],
   ('#E01A3A', '#7A0A1A'), ('Wanda', 'Witch', 'Scarlet Witch'), 'Wanda Maximoff (Earth-616)', ('wanda maximoff',), tags=TAG_AV, slim=True,
   race='mutant', desc='Wanda Maximoff, wielder of chaos magic.',
   forms=[F('scarlet_witch_unleashed', 'The Scarlet Witch (Unleashed)', 0.3, 'I want my children!', dict(aura='#E01A3A', glow_eyes='#FF3050',
                                                                                                        head_extra='crown'), 2.0, 2, boss=True)])
ch('quicksilver', 'Quicksilver', 'ally', 6, None,
   dict(outfit='suit', suit='#3AB8E8', emblem='bolt', emblem_color='#F4F4F8', hair='#E8E8EC', style='spiky', eyes='#3A6AD0'),
   [('Super Speed', 'dash', 0, {'distance': 22, 'knockback': 1.6}), ('Speed Blitz', 'barrage', 0, {'count': 14, 'range': 8}),
    ('Whirlwind', 'vortex', 1, {'radius': 5}), ('Sonic Punch', 'strike', 1, {'crit': 2.8}), ('Time Crawl', 'freeze_frame', 2, {'freeze_seconds': 5})],
   ('#3AB8E8', '#F4F4F8'), ('Speedster', 'Avenger', 'Faster Than Thought'), 'Pietro Maximoff (Earth-616)', ('pietro maximoff',), tags=TAG_AV,
   race='mutant', spd=0.46)
ch('captain_marvel', 'Captain Marvel', 'ally', 9, None,
   dict(outfit='suit', suit='#1A3A9A', sides='#C01A22', lower='#1A3A9A', emblem='starburst', emblem_color='#E8C020', belt='#E8C020',
        gloves='#C01A22', boots='#C01A22', hair='#E8D27A', style='long', eyes='#3A6AD0', head_extra='crown', extra_color='#E8C020'),
   [('Photon Blast', 'beam', 0, {'range': 44}), ('Binary Flight', 'blink', 0, {'distance': 24}), ('Energy Absorption', 'infinity', 0, {}),
    ('Photon Punch', 'strike', 1, {'crit': 2.8, 'knockback': 2.4}), ('Kree Warrior Rush', 'dash', 1, {'distance': 18}),
    ('Binary Nova', 'eruption', 2, {'radius': 10}, True), ('Cosmic Blitz', 'barrage', 2, {'count': 12})],
   ('#E8C020', '#C01A22'), ('Ms. Marvel', 'Captain Marvel', 'Binary'), 'Carol Danvers (Earth-616)', ('carol danvers', 'ms. marvel (danvers)'),
   tags=TAG_AV + ('marvel/kree',), team='Avengers', slim=True, race='kree_hybrid',
   forms=[F('captain_marvel_binary', 'Captain Marvel (Binary)', 0.35, 'Higher. Further. Faster!', dict(aura='#FFD060', glow_eyes='#FFE080',
                                                                                                    hair='#FFD060', head_extra='flame_hair',
                                                                                                    extra_color='#FFD060'), 2.0, 2, boss=True)])
ch('falcon', 'Falcon', 'ally', 5, None,
   dict(outfit='suit', suit='#C01A22', sides='#F4F4F8', emblem='wings', emblem_color='#F4F4F8', mask='visor', mask_color='#C01A22',
        hair='#1C1C22', skin='#7A4E32', style='short'),
   [('Wing Strike', 'slash', 0, {}), ('Falcon Dive', 'dash', 0, {'distance': 18}), ('Redwing Drone', 'mark', 0, {}),
    ('Wing Gun Barrage', 'barrage', 1, {'count': 8}), ('Captain America (Sam Wilson)', 'self', 2,
                                                       {'self_effects': 'strength:30:2,resistance:30:1'}),
    ('Vibranium Wing Shield', 'infinity', 2, {})],
   ('#C01A22', '#F4F4F8'), ('Falcon', 'Avenger', 'Captain America'), 'Samuel Wilson (Earth-616)', ('sam wilson',), tags=TAG_AV)
ch('winter_soldier', 'Winter Soldier', 'ally', 6, None,
   dict(outfit='suit', suit='#1A1A22', arms='#B8BCC8', mask='domino', mask_color='#1A1A20', emblem='star', emblem_color='#C01A22',
        hair='#3A2A1E', style='long'),
   [('Bionic Arm Punch', 'strike', 0, {'knockback': 2.4}), ('Sniper Shot', 'beam', 0, {'range': 60, 'width': 0.5}),
    ('Combat Knife', 'slash', 0, {}), ('Grenade', 'area_burst', 1, {'explode': 2}), ('EMP Arm Burst', 'repulse', 2, {'knockback': 3.0}, True)],
   ('#B8BCC8', '#C01A22'), ('Asset', 'Winter Soldier', 'White Wolf'), 'James Barnes (Earth-616)', ('bucky barnes', 'bucky', 'james barnes'),
   tags=TAG_AV, origin='super_soldier_serum')
ch('war_machine', 'War Machine', 'ally', 7, None,
   dict(IRON, suit='#4A4E56', lower='#3A3E44', arms='#4A4E56', shoulders='#2A2C30', mask_color='#4A4E56', lens='#F0F0F4', boots='#3A3E44',
        chest_plate='#5A5E66', skin='#5A3A22'),
   [('Shoulder Minigun', 'barrage', 0, {'count': 14}), ('Repulsor Blast', 'projectile', 0, {}), ('Missile Pod', 'area_burst', 1, {'explode': 3}),
    ('Rocket Jets', 'blink', 0, {'distance': 18}), ('Ex-Wife Missile', 'area_burst', 2, {'explode': 5, 'radius': 7}, True)],
   ('#4A4E56', '#C01A22'), ('Colonel', 'War Machine', 'Iron Patriot'), 'James Rhodes (Earth-616)', ('james rhodes', 'rhodey', 'iron patriot'),
   tags=TAG_AV, origin='armor')
ch('black_panther', 'Black Panther', 'ally', 7, 'black_panther_claws',
   dict(outfit='suit', suit='#14141A', pattern='circuit', pattern_color='#7A3AE0', emblem='claws', emblem_color='#B8BCC8', mask='full',
        mask_color='#14141A', head_extra='ears', extra_color='#14141A', lens='#E8E8F4', skin='#4A2E1E'),
   [('Vibranium Claws', 'slash', 0, {'range': 5}), ('Kinetic Pounce', 'dash', 0, {'distance': 14}),
    ('Panther Senses', 'codegeass:future_sight', 0, {'duration': 240}), ('Kinetic Absorption', 'infinity', 1, {}),
    ('Kinetic Release', 'repulse', 1, {'knockback': 4.0}), ('Spirit of Bast', 'self', 2, {'self_effects': 'strength:30:3,speed:30:1', 'heal': 40}),
    ('Wakanda Forever', 'area_burst', 2, {'radius': 7, 'explode': 2}, True)],
   ('#7A3AE0', '#14141A'), ('Prince', 'King of Wakanda', 'Spirit of Bast'), "T'Challa (Earth-616)", ("t'challa",), kits=('martial',),
   tags=TAG_AV + ('marvel/wakanda',), team='Avengers', origin='heart_shaped_herb')
ch('shuri', 'Shuri', 'ally', 6, None,
   dict(outfit='suit', suit='#14141A', sides='#E8C020', pattern='circuit', pattern_color='#E8C020', mask='full', mask_color='#14141A',
        head_extra='ears', skin='#4A2E1E'),
   [('Vibranium Gauntlets', 'projectile', 0, {}), ('Sonic Blast', 'repulse', 0, {'knockback': 3.0}), ('Kimoyo Beads', 'self', 1, {'heal': 40}),
    ('Spirit of the Ancestors', 'summon', 2, {'entity': 'minecraft:vex', 'count': 3}, True)],
   ('#E8C020', '#14141A'), ('Princess', 'Genius of Wakanda', 'Black Panther'), 'Shuri (Earth-616)', (), tags=('marvel/wakanda',), slim=True)
ch('doctor_strange', 'Doctor Strange', 'ally', 9, None,
   dict(outfit='suit', suit='#1A2A6A', cape='#C01A22', coat='#1A2A6A', belt='#E8C020', buckle='#E8C020', emblem='eye', emblem_color='#E8C020',
        gloves='#E8C020', hair='#1C1C22', style='short', moustache='#1C1C22', beard='#1C1C22'),
   [('Bolts of Balthakk', 'projectile', 0, {'range': 34}), ('Shield of the Seraphim', 'infinity', 0, {}),
    ('Sling Ring Portal', 'blink', 0, {'distance': 24}), ('Crimson Bands of Cyttorak', 'freeze_frame', 1, {'freeze_seconds': 5}),
    ('Mirror Dimension', 'domain', 1, {'radius': 12}), ('Eye of Agamotto: Time Loop', 'freeze_frame', 2, {'freeze_seconds': 8}),
    ('Winds of Watoomb', 'vortex', 1, {'radius': 6}), ('Seven Rings of Raggadorr', 'barrage', 2, {'count': 7}),
    ('Vishanti Banishment', 'eruption', 2, {'radius': 10}, True)],
   ('#F08A10', '#1A2A6A'), ('Master of the Mystic Arts', 'Sorcerer Supreme', 'Defender Strange'), 'Stephen Strange (Earth-616)',
   ('stephen strange',), tags=('marvel/mystic',), origin='mystic_arts', desc='Stephen Strange, Sorcerer Supreme.')
ch('she_hulk', 'She-Hulk', 'ally', 7, None,
   dict(outfit='suit', suit='#F4F4F8', sides='#5A2A8A', skin='#4AA03A', hair='#2A6A2A', style='long', eyes='#2E8A4A'),
   [('Gamma Punch', 'strike', 0, {'knockback': 2.6}), ('Objection!', 'repulse', 0, {}), ('Gamma Leap', 'slam', 1, {'distance': 14}),
    ('Fourth-Wall Break', 'swap', 2, {'effects': 'nausea:6:0'}, True)],
   ('#4AA03A', '#5A2A8A'), ('Jennifer Walters', 'She-Hulk', 'Savage She-Hulk'), 'Jennifer Walters (Earth-616)', ('jennifer walters',),
   kits=('gamma',), tags=TAG_AV + ('marvel/gamma',), slim=True, origin='gamma', scale=1.2)
ch('moon_knight', 'Moon Knight', 'ally', 6, 'crescent_darts',
   dict(outfit='suit', suit='#F4F4F8', cape='#F4F4F8', mask='full', mask_color='#F4F4F8', lens='#1C1C22', emblem='circle', emblem_color='#C8C8D0',
        belt='#C8C8D0'),
   [('Crescent Darts', 'barrage', 0, {'count': 5}), ('Truncheon Strike', 'strike', 0, {}), ('Fist of Khonshu', 'self', 1,
                                                                                                 {'self_effects': 'strength:30:2', 'heal': 30}),
    ('Mr. Knight', 'swap', 1, {}), ('Khonshu Eclipse', 'domain', 2, {'radius': 10}, True)],
   ('#F4F4F8', '#3A3A44'), ('Marc Spector', 'Moon Knight', 'Fist of Khonshu'), 'Marc Spector (Earth-616)', ('marc spector', 'mr. knight'),
   kits=('martial',), tags=TAG_ST)
ch('ms_marvel', 'Ms. Marvel', 'ally', 5, None,
   dict(outfit='suit', suit='#1A3A9A', sides='#C01A22', emblem='bolt', emblem_color='#E8C020', mask='domino', mask_color='#1A3A9A',
        hair='#1C1C22', style='long', skin='#B08060'),
   [('Embiggen Punch', 'strike', 0, {'knockback': 2.6}), ('Stretch Grab', 'pull', 0, {}), ('Embiggen', 'self', 1,
                                                                                            {'self_effects': 'strength:30:2,resistance:30:1'}),
    ('Shapeshift Dodge', 'blink', 1, {}), ('Hard-Light Constructs', 'construct', 2, {'shape': 'pillar'}, True)],
   ('#C01A22', '#1A3A9A'), ('Kamala Khan', 'Ms. Marvel', 'Champion'), 'Kamala Khan (Earth-616)', ('kamala khan',), tags=TAG_AV, slim=True,
   race='inhuman')

# ======================================================================================== Spider-Family
ch('spider_man', 'Spider-Man', 'ally', 7, None, SPIDEY,
   [('Web Shot', 'freeze_frame', 0, {'freeze_seconds': 3}), ('Web Swing', 'blink', 0, {'distance': 20}),
    ('Spider-Sense', 'codegeass:future_sight', 0, {'duration': 260, 'dodges': 4}), ('Web Zip Kick', 'dash', 0, {'distance': 12}),
    ('Impact Webbing', 'barrage', 1, {'count': 8}), ('Web Bomb', 'area_burst', 1, {'radius': 5, 'effects': 'slowness:5:2'}),
    ('Iron Spider Legs', 'slash', 1, {'range': 6}), ('Maximum Spider', 'barrage', 2, {'count': 16, 'range': 10}, True),
    ('Symbiote Suit', 'self', 2, {'self_effects': 'strength:30:2,speed:30:1'})],
   ('#C01A22', '#1A3A9A'), ('Friendly Neighborhood', 'Iron Spider', 'Symbiote Suit'), 'Peter Parker (Earth-616)', ('peter parker',),
   tags=TAG_SP, origin='radioactive_spider', desc='Peter Parker: with great power comes great responsibility.',
   forms=[F('spider_man_iron_spider', 'Spider-Man (Iron Spider)', 0.6, 'Instant kill mode? No thanks.',
            dict(suit='#B01818', sides='#E0B040', pattern=None, emblem='big_spider', emblem_color='#E0B040', lens='#F0FCFF'), 1.4, 1),
          F('spider_man_symbiote', 'Spider-Man (Black Suit)', 0.3, 'This suit... it makes me stronger.',
            dict(suit='#101014', sides='#101014', pattern=None, emblem='big_spider', emblem_color='#F4F4F8', mask_color='#101014'), 1.8, 2)])
ch('miles_morales', 'Spider-Man (Miles Morales)', 'ally', 7, None,
   dict(SPIDEY, suit='#101014', sides='#101014', pattern='web', pattern_color='#C01A22', emblem='big_spider', emblem_color='#C01A22',
        mask_color='#101014', skin='#7A4E32', hair='#1C1C22'),
   [('Venom Strike', 'strike', 0, {'effects': 'slowness:4:2'}), ('Camouflage', 'field', 0, {'effects': 'blindness:4:0', 'on_self': 0}),
    ('Web Shot', 'freeze_frame', 0, {}), ('Web Swing', 'blink', 0, {'distance': 20}),
    ('Venom Blast', 'area_burst', 1, {'radius': 6, 'effects': 'slowness:5:2'}), ('Mega Venom Blast', 'eruption', 2, {'radius': 9}, True)],
   ('#C01A22', '#101014'), ('Brooklyn', 'Spider-Man', 'Mega Venom'), 'Miles Morales (Earth-1610)', ('miles morales',), tags=TAG_SP,
   origin='radioactive_spider')
ch('spider_gwen', 'Spider-Woman (Gwen Stacy)', 'ally', 6, None,
   dict(outfit='suit', suit='#F4F4F8', sides='#101014', pattern='web', pattern_color='#E070C0', mask='full', mask_color='#F4F4F8',
        head_extra='hood' if False else 'antenna', extra_color='#F4F4F8', gloves='#3AB8D8', boots='#3AB8D8', emblem='spider'),
   [('Web Shot', 'freeze_frame', 0, {}), ('Web Swing', 'blink', 0, {'distance': 20}), ('Ballet Kick', 'cone', 0, {'angle': 180}),
    ('Spider-Sense', 'codegeass:future_sight', 0, {}), ('Drum Solo', 'barrage', 2, {'count': 12}, True)],
   ('#F4F4F8', '#E070C0'), ('Ghost-Spider', 'Spider-Woman', 'Spider-Gwen'), 'Gwendolyn Stacy (Earth-65)', ('gwen stacy', 'ghost-spider',
                                                                                                         'spider-gwen'), tags=TAG_SP, slim=True,
   origin='radioactive_spider')
ch('spider_man_2099', 'Spider-Man 2099', 'ally', 7, None,
   dict(outfit='suit', suit='#1A2A7A', emblem='skull', emblem_color='#C01A22', mask='full', mask_color='#1A2A7A', lens='#C01A22', cape='#C01A22'),
   [('Talons', 'slash', 0, {}), ('Venom Fangs', 'strike', 0, {'effects': 'poison:4:1'}), ('Web Glide', 'blink', 0, {}),
    ('Accelerated Vision', 'codegeass:future_sight', 1, {}), ('Nueva York Rush', 'barrage', 2, {'count': 12}, True)],
   ('#1A2A7A', '#C01A22'), ('Miguel', 'Spider-Man 2099', 'Spider Society'), "Miguel O'Hara (Earth-928)", ("miguel o'hara",), tags=TAG_SP)
ch('spider_woman', 'Spider-Woman', 'ally', 6, None,
   dict(outfit='suit', suit='#C01A22', sides='#E8C020', emblem='big_spider', emblem_color='#E8C020', hair='#1C1C22', style='long'),
   [('Venom Blast', 'projectile', 0, {'effects': 'slowness:3:1'}), ('Pheromones', 'swap', 0, {}), ('Glide', 'blink', 0, {}),
    ('Venom Burst', 'area_burst', 2, {'radius': 6}, True)],
   ('#C01A22', '#E8C020'), ('Agent', 'Spider-Woman', 'Avenger'), 'Jessica Drew (Earth-616)', ('jessica drew',), tags=TAG_SP, slim=True)
ch('venom', 'Venom', 'hostile', 7, None,
   dict(outfit='suit', suit='#101014', emblem='big_spider', emblem_color='#F4F4F8', mask='symbiote', mask_color='#101014'),
   [('Symbiote Tendrils', 'pull', 0, {'pull': 1.6}), ('We Are Venom', 'strike', 0, {'lifesteal': 0.4, 'crit': 2.4}),
    ('Symbiote Webbing', 'freeze_frame', 0, {}), ('Symbiote Spikes', 'construct', 1, {'shape': 'spikes', 'block': 'minecraft:black_concrete'}),
    ('Devour', 'strike', 1, {'lifesteal': 0.6}), ('King in Black', 'domain', 2, {'radius': 12}, True)],
   ('#101014', '#F4F4F8'), ('Lethal Protector', 'Agent Venom', 'King in Black'), 'Edward Brock (Earth-616)', ('eddie brock', 'edward brock'),
   tags=TAG_SP + ('marvel/symbiote',), race='symbiote', scale=1.3, boss=False,
   forms=[F('venom_king_in_black', 'Venom (King in Black)', 0.25, 'WE ARE VENOM!', dict(aura='#3A1A6A', glow_eyes='#F4F4F8'), 2.0, 2,
            scale=1.6, boss=True)])
ch('carnage', 'Carnage', 'hostile', 7, None,
   dict(outfit='suit', suit='#A0101A', pattern='tiger', pattern_color='#4A0A0E', mask='symbiote', mask_color='#A0101A'),
   [('Symbiote Blades', 'slash', 0, {'range': 6}), ('Tendril Lash', 'pull', 0, {}), ('Carnage Rampage', 'barrage', 1, {'count': 10}),
    ('Symbiote Spikes', 'construct', 1, {'shape': 'spikes', 'block': 'minecraft:red_concrete'}),
    ('Absolute Carnage', 'eruption', 2, {'radius': 9}, True)],
   ('#A0101A', '#101014'), ('Cletus Kasady', 'Carnage', 'Absolute Carnage'), 'Cletus Kasady (Earth-616)', ('cletus kasady',),
   tags=TAG_SP + ('marvel/symbiote', 'marvel/villain'), race='symbiote', boss=True, spawn=SPAWN('dark'))
ch('green_goblin', 'Green Goblin', 'hostile', 6, None,
   dict(outfit='suit', suit='#3A8A2A', sides='#5A2A8A', mask='full', mask_color='#3A8A2A', lens='#E8C020', head_extra='horns',
        extra_color='#5A2A8A', gloves='#5A2A8A', boots='#5A2A8A'),
   [('Pumpkin Bomb', 'area_burst', 0, {'explode': 2}), ('Razor Bats', 'barrage', 0, {'count': 6}), ('Glider Strafe', 'dash', 0, {'distance': 18}),
    ('Goblin Formula Rage', 'self', 1, {'self_effects': 'strength:30:2,speed:30:1'}),
    ('Goblin Gas', 'field', 1, {'effects': 'nausea:5:0,poison:5:1'}), ('Pumpkin Barrage', 'barrage', 2, {'count': 10}, True)],
   ('#3A8A2A', '#5A2A8A'), ('Norman Osborn', 'Green Goblin', 'Goblin King'), 'Norman Osborn (Earth-616)', ('norman osborn', 'iron patriot (osborn)'),
   tags=TAG_SP + TAG_V, origin='goblin_formula', boss=True, spawn=SPAWN('plains'))
ch('doctor_octopus', 'Doctor Octopus', 'hostile', 6, None,
   dict(outfit='suit', suit='#3A8A2A', sides='#E8C020', belt='#E8C020', hair='#3A2A1E', style='bob', sunglasses='#2A2A30'),
   [('Tentacle Slam', 'slam', 0, {}), ('Tentacle Grab', 'pull', 0, {}), ('Tentacle Barrage', 'barrage', 1, {'count': 8}),
    ('Fusion Reactor', 'eruption', 2, {'radius': 8}, True)],
   ('#3A8A2A', '#E8C020'), ('Otto Octavius', 'Doctor Octopus', 'Superior'), 'Otto Octavius (Earth-616)', ('otto octavius', 'superior spider-man'),
   tags=TAG_SP + TAG_V, boss=True)
for cid, nm, wiki, col, col2, abl, extra in [
        ('electro', 'Electro', 'Maxwell Dillon (Earth-616)', '#3A8A2A', '#E8C020',
         [('Lightning Bolt', 'projectile', 0, {'effects': 'slowness:3:1'}), ('Electric Surge', 'area_burst', 1, {}),
          ('Overload', 'eruption', 2, {'radius': 8}, True)], dict(emblem='bolt', mask='full', head_extra='crown', glow_eyes='#E8F8FF')),
        ('sandman', 'Sandman', 'William Baker (Earth-616)', '#3A8A2A', '#8A6A3A',
         [('Sand Fist', 'strike', 0, {'knockback': 2.4}), ('Sandstorm', 'field', 1, {'effects': 'blindness:4:0'}),
          ('Sand Giant', 'self', 2, {'self_effects': 'strength:30:3,resistance:30:2'})], dict(outfit='casual', top='#3A8A2A', bottom='#5A3A22')),
        ('vulture', 'Vulture', 'Adrian Toomes (Earth-616)', '#2E6A3A', '#3A3A44',
         [('Talon Strike', 'slash', 0, {}), ('Dive Bomb', 'dash', 0, {'distance': 16}), ('Feather Barrage', 'barrage', 1, {})], dict(style='bald')),
        ('rhino', 'Rhino', 'Aleksei Sytsevich (Earth-616)', '#7A7E86', '#5A5E66',
         [('Rhino Charge', 'dash', 0, {'distance': 16, 'knockback': 3.0}), ('Horn Gore', 'strike', 0, {}), ('Stampede', 'slam', 1, {})],
         dict(mask='full', head_extra='horns', lens='#F2D2B6')),
        ('lizard', 'Lizard', 'Curtis Connors (Earth-616)', '#3A8A2A', '#F4F4F8',
         [('Claw Swipe', 'slash', 0, {}), ('Tail Whip', 'cone', 0, {}), ('Reptile Army', 'summon', 1, {'entity': 'minecraft:zombie', 'count': 3})],
         dict(outfit='coat' if False else 'suit', skin='#3A8A2A', coat='#F4F4F8')),
        ('mysterio', 'Mysterio', 'Quentin Beck (Earth-616)', '#2E6A3A', '#5A2A8A',
         [('Illusion', 'swap', 0, {'effects': 'nausea:5:0'}), ('Smoke Screen', 'field', 0, {'effects': 'blindness:4:0'}),
          ('Drone Barrage', 'barrage', 1, {}), ('Grand Illusion', 'domain', 2, {'radius': 10}, True)],
         dict(cape='#5A2A8A', mask='helmet', mask_color='#C8E0F0')),
        ('kraven', 'Kraven the Hunter', 'Sergei Kravinoff (Earth-616)', '#8A6A3A', '#E8C020',
         [('Hunting Spear', 'strike', 0, {'range': 5.5}), ('Lion Pounce', 'dash', 0, {}), ('Poison Dart', 'projectile', 1, {'effects': 'poison:5:1'}),
          ("The Hunter's Mark", 'mark', 1, {})], dict(outfit='bare', bottom='#8A6A3A', hair='#1C1C22', beard='#1C1C22')),
        ('scorpion', 'Scorpion', 'MacDonald Gargan (Earth-616)', '#3A8A2A', '#1C1C22',
         [('Tail Sting', 'projectile', 0, {'effects': 'poison:4:1'}), ('Tail Lash', 'cone', 0, {}), ('Acid Spray', 'field', 1, {'effects': 'poison:5:1'})],
         dict(mask='full', lens='#C8E0F0', pattern='panels')),
        ('kingpin', 'Kingpin', 'Wilson Fisk (Earth-616)', '#F4F4F8', '#8A1A2A',
         [('Crushing Grip', 'strike', 0, {'knockback': 2.4}), ('Cane Laser', 'beam', 1, {}), ('Call the Hand', 'summon', 1,
                                                                                                 {'entity': 'minecraft:pillager', 'count': 3})],
         dict(outfit='suit', suit='#F4F4F8', style='bald')),
        ('shocker', 'Shocker', 'Herman Schultz (Earth-616)', '#E8C020', '#5A3A22',
         [('Vibro-Shock', 'repulse', 0, {}), ('Shockwave', 'area_burst', 1, {})], dict(pattern='rock', pattern_color='#8A6A20', mask='full')),
        ('hobgoblin', 'Hobgoblin', 'Roderick Kingsley (Earth-616)', '#E87A10', '#1A3A9A',
         [('Pumpkin Bomb', 'area_burst', 0, {}), ('Glider Dive', 'dash', 0, {}), ('Hellfire Blast', 'eruption', 1, {})],
         dict(mask='full', cape='#E87A10', lens='#E8C020')),
        ('morbius', 'Morbius', 'Michael Morbius (Earth-616)', '#1C1C22', '#C01A22',
         [('Vampire Bite', 'strike', 0, {'lifesteal': 0.5}), ('Bat Flight', 'blink', 0, {}), ('Blood Frenzy', 'self', 1, {'heal': 40})],
         dict(skin='#E8E8EC', hair='#1C1C22', cape='#C01A22')),
        ('chameleon', 'Chameleon', 'Dmitri Smerdyakov (Earth-616)', '#F4F4F8', '#1A3A9A',
         [('Disguise', 'swap', 0, {}), ('Image Inducer', 'blink', 1, {})], dict(mask='full', mask_color='#F4F4F8', lens='#1C1C22')),
        ('silver_sable', 'Silver Sable', 'Silver Sablinova (Earth-616)', '#E8E8EC', '#1A1A20',
         [('Chai Throw', 'projectile', 0, {}), ('Sable Strike', 'strike', 0, {})], dict(hair='#E8E8EC', style='long')),
        ('black_cat', 'Black Cat', 'Felicia Hardy (Earth-616)', '#101014', '#F4F4F8',
         [('Bad Luck', 'swap', 0, {'effects': 'weakness:5:1'}), ('Claw Swipe', 'slash', 0, {}), ('Grapple Line', 'blink', 0, {})],
         dict(hair='#F4F4F8', style='long', mask='domino')),
        ]:
    base = dict(outfit='suit', suit=col, sides=col2, hair='#3A2A1E', eyes='#3A2A1E')
    if extra.get('outfit') and extra['outfit'] != 'suit':
        base.pop('suit')
    base.update({k: v for k, v in extra.items()})
    if extra.get('mask'):
        base.setdefault('mask_color', col)
    ally = cid in ('silver_sable', 'black_cat')
    ch(cid, nm, 'ally' if ally else 'hostile', 5, None, base, abl, (col, col2), ('Rogue', 'Menace', 'Sinister'), wiki, (W.strip(wiki).split(' (')[0].lower(),),
       tags=TAG_SP + (() if ally else TAG_V), slim=cid in ('silver_sable', 'black_cat'), spawn=None if ally else SPAWN('plains'))

# ======================================================================================== street level
ch('daredevil', 'Daredevil', 'ally', 5, 'billy_club',
   dict(outfit='suit', suit='#8A1A1A', mask='cowl', mask_color='#8A1A1A', head_extra='horns', extra_color='#8A1A1A', emblem='letter_a',
        emblem_color='#5A0A0A', lens='#5A0A0A'),
   [('Billy Club Throw', 'projectile', 0, {'range': 24}), ('Radar Sense', 'codegeass:future_sight', 0, {'duration': 260}),
    ('Hallway Fight', 'barrage', 1, {'count': 8, 'range': 6}), ('Man Without Fear', 'self', 2, {'self_effects': 'strength:30:2,resistance:30:1'})],
   ('#8A1A1A', '#1A1A20'), ('Matt Murdock', 'Daredevil', 'Man Without Fear'), 'Matthew Murdock (Earth-616)', ('matt murdock',), kits=('martial',),
   tags=TAG_ST)
ch('punisher', 'Punisher', 'ally', 5, 'punisher_rifle',
   dict(outfit='suit', suit='#101014', emblem='skull', emblem_color='#F4F4F8', belt='#5A3A22', gloves='#F4F4F8', boots='#F4F4F8', hair='#1C1C22'),
   [('Assault Rifle', 'barrage', 0, {'count': 12}), ('Frag Grenade', 'area_burst', 0, {'explode': 2}), ('Combat Knife', 'slash', 0, {}),
    ('One Batch, Two Batch', 'barrage', 2, {'count': 20, 'range': 30}, True)],
   ('#F4F4F8', '#101014'), ('Frank Castle', 'Punisher', 'War Journal'), 'Frank Castle (Earth-616)', ('frank castle',), kits=('gunner',),
   tags=TAG_ST)
ch('luke_cage', 'Luke Cage', 'ally', 6, None,
   dict(outfit='casual', top='#E8C020', bottom='#1A3A9A', skin='#5A3A22', style='bald', sleeve='2'),
   [('Sweet Christmas!', 'strike', 0, {'knockback': 2.6}), ('Unbreakable Skin', 'infinity', 0, {}), ('Power Man Punch', 'repulse', 1, {}),
    ('Hero for Hire', 'slam', 2, {}, True)],
   ('#E8C020', '#1A3A9A'), ('Hero for Hire', 'Power Man', 'Unbreakable'), 'Carl Lucas (Earth-616)', ('carl lucas', 'power man'), tags=TAG_ST)
ch('iron_fist', 'Iron Fist', 'ally', 6, None,
   dict(outfit='suit', suit='#2E8A3A', sides='#E8C020', emblem='diamond', emblem_color='#E8C020', mask='domino', mask_color='#E8C020',
        hair='#E8D27A'),
   [('Iron Fist', 'strike', 0, {'crit': 3.0, 'knockback': 2.6}), ('Chi Healing', 'self', 0, {'heal': 40}),
    ('Dragon Kick', 'dash', 1, {}), ('Shou-Lao Strike', 'eruption', 2, {'radius': 7}, True)],
   ('#E8C020', '#2E8A3A'), ('Danny Rand', 'Iron Fist', "Immortal Weapon"), 'Daniel Rand (Earth-616)', ('danny rand',), kits=('martial',),
   tags=TAG_ST)
ch('jessica_jones', 'Jessica Jones', 'ally', 5, None, dict(outfit='casual', top='#3A3A44', bottom='#1C1C22', hair='#1C1C22', style='long'),
   [('Super-Strong Punch', 'strike', 0, {'knockback': 2.4}), ('Leap', 'blink', 0, {}), ('Jewel Flight', 'blink', 1, {'distance': 18})],
   ('#3A3A44', '#E070C0'), ('P.I.', 'Jewel', 'Alias'), 'Jessica Jones (Earth-616)', (), tags=TAG_ST, slim=True)
ch('blade', 'Blade', 'ally', 6, 'blade_sword',
   dict(outfit='suit', suit='#1A1A20', coat='#1A1A20', sunglasses='#101014', skin='#5A3A22', hair='#1C1C22', style='short'),
   [('Glaive Throw', 'projectile', 0, {}), ('Silver Stake', 'strike', 0, {'crit': 2.4}), ('Vampire Slash', 'slash', 0, {}),
    ('Thirst', 'self', 1, {'heal': 40}), ('Daywalker Fury', 'barrage', 2, {'count': 12}, True)],
   ('#C01A22', '#1A1A20'), ('Hunter', 'Daywalker', 'Vampire King'), 'Eric Brooks (Earth-616)', ('eric brooks',), kits=('blade',), tags=TAG_ST,
   race='dhampir')
ch('ghost_rider', 'Ghost Rider', 'ally', 8, 'penance_chain',
   dict(outfit='suit', suit='#1A1A20', coat='#1A1A20', mask='skull', belt='#C8C8D0'),
   [('Hellfire Chain', 'pull', 0, {'pull': 1.6, 'fire_seconds': 5}), ('Hellfire Blast', 'eruption', 0, {'fire_seconds': 6}),
    ('Penance Stare', 'freeze_frame', 1, {'freeze_seconds': 6}), ('Hell Cycle Charge', 'dash', 1, {'distance': 20}),
    ('Spirit of Vengeance', 'domain', 2, {'radius': 12}, True)],
   ('#FF8A10', '#1A1A20'), ('Johnny Blaze', 'Ghost Rider', 'King of Hell'), 'Jonathan Blaze (Earth-616)', ('johnny blaze', 'robbie reyes',
                                                                                                         'danny ketch'),
   tags=TAG_ST + ('marvel/mystic',), origin='spirit_of_vengeance', boss=False, spawn=SPAWN('badlands'))
ch('deadpool', 'Deadpool', 'ally', 6, 'deadpool_katanas',
   dict(outfit='suit', suit='#A01A1A', sides='#1A1A20', mask='full', mask_color='#A01A1A', belt='#1A1A20', buckle='#E8C020', outline='#1A1A20',
        lens='#F4F4F8'),
   [('Katana Combo', 'slash', 0, {}), ('Pistol Spray', 'barrage', 0, {'count': 8}), ('Teleport Belt', 'blink', 0, {}),
    ('Healing Factor', 'self', 1, {'heal': 80}), ('Maximum Effort', 'barrage', 2, {'count': 16}, True), ('Fourth Wall Break', 'swap', 2, {})],
   ('#A01A1A', '#1A1A20'), ('Merc', 'Merc with a Mouth', 'Maximum Effort'), 'Wade Wilson (Earth-616)', ('wade wilson',), tags=TAG_ST,
   origin='weapon_x')
ch('elektra', 'Elektra', 'hostile', 5, 'elektras_sai',
   dict(outfit='suit', suit='#A01A1A', hair='#1C1C22', style='long', belt='#A01A1A'),
   [('Sai Strike', 'slash', 0, {}), ('Sai Throw', 'projectile', 0, {}), ('Hand Resurrection', 'self', 2, {'heal': 80}, True)],
   ('#A01A1A', '#1C1C22'), ('Assassin', 'The Hand', 'Beast of the Hand'), 'Elektra Natchios (Earth-616)', (), kits=('martial',),
   tags=TAG_ST, slim=True)
ch('bullseye', 'Bullseye', 'hostile', 5, None,
   dict(outfit='suit', suit='#1A1A20', sides='#F4F4F8', emblem='circle', emblem_color='#F4F4F8', mask='cowl', mask_color='#1A1A20'),
   [('Never Miss', 'mark', 0, {}), ('Playing Card Throw', 'barrage', 0, {}), ('Paperclip Kill', 'projectile', 1, {'crit': 3.0})],
   ('#F4F4F8', '#1A1A20'), ('Hitman', 'Bullseye', 'Perfect Aim'), 'Lester (Earth-616)', ('bullseye',), tags=TAG_ST + TAG_V, spawn=SPAWN('plains'))
ch('shang_chi', 'Shang-Chi', 'ally', 6, None,
   dict(outfit='casual', top='#C01A22', bottom='#1A1A20', hair='#1C1C22', sleeve='12'),
   [('Kung Fu Flurry', 'barrage', 0, {'count': 8}), ('Ten Rings Whip', 'pull', 1, {}), ('Ten Rings Blast', 'beam', 2, {'range': 40}, True)],
   ('#C01A22', '#E8C020'), ('Master of Kung Fu', 'Ten Rings', 'Supreme Commander'), 'Zheng Shang-Chi (Earth-616)', ('shang-chi',),
   kits=('martial',), tags=TAG_ST)

# ======================================================================================== X-Men
ch('wolverine', 'Wolverine', 'ally', 7, 'adamantium_claws',
   dict(X_SUIT('#E8C020', '#1A3A9A'), mask='cowl', mask_color='#E8C020', head_extra='fins', extra_color='#1A1A20', hair='#1C1C22', lens='#F4F4F8',
        pattern='tiger', pattern_color='#1A3A9A'),
   [('Adamantium Claws', 'slash', 0, {'range': 5}), ('Berserker Lunge', 'dash', 0, {'distance': 12}), ('Healing Factor', 'self', 0, {'heal': 70}),
    ('Feral Senses', 'codegeass:future_sight', 1, {}), ('Berserker Rage', 'barrage', 1, {'count': 12, 'range': 6}),
    ('Fastball Special', 'dash', 2, {'distance': 24, 'knockback': 3.0}), ('Snikt!', 'slash', 2, {'range': 7, 'count': 3}, True)],
   ('#E8C020', '#1A3A9A'), ('Logan', 'Weapon X', 'Berserker'), 'James Howlett (Earth-616)', ('logan', 'james howlett', 'weapon x', 'old man logan'),
   tags=TAG_X, team='X-Men', race='mutant', origin='weapon_x', desc="Logan: the best there is at what he does.",
   forms=[F('wolverine_berserker', 'Wolverine (Berserker Rage)', 0.3, 'RRRAAAGH!', dict(glow_eyes='#FF3030', aura='#C01A22'), 1.8, 2, boss=True)])
ch('cyclops', 'Cyclops', 'ally', 7, None,
   X_SUIT('#1A3A9A', '#E8C020', mask='visor', mask_color='#C01A22', hair='#5A3A22'),
   [('Optic Blast', 'beam', 0, {'range': 44}), ('Ricochet Blast', 'barrage', 0, {'count': 5}), ('Field Leader', 'mark', 1, {}),
    ('Full Optic Blast', 'beam', 2, {'range': 60, 'width': 2.2}, True), ('Phoenix Five', 'eruption', 2, {'radius': 9})],
   ('#C01A22', '#1A3A9A'), ('Scott Summers', 'Field Leader', 'Phoenix Five'), 'Scott Summers (Earth-616)', ('scott summers',), tags=TAG_X,
   team='X-Men', race='mutant')
ch('jean_grey', 'Jean Grey', 'ally', 8, None,
   dict(outfit='suit', suit='#2E8A3A', sides='#E8C020', emblem='circle', emblem_color='#E8C020', mask='domino', mask_color='#2E8A3A',
        hair='#C83A1E', style='long', eyes='#2E8A4A', gloves='#E8C020', boots='#E8C020'),
   [('Telekinetic Grip', 'pull', 0, {'pull': 1.6}), ('Telekinetic Shield', 'infinity', 0, {}), ('Mind Blast', 'beam', 0, {'range': 30}),
    ('Telepathic Link', 'codegeass:future_sight', 1, {}), ('Telekinetic Storm', 'vortex', 1, {'radius': 6}),
    ('Phoenix Fire', 'eruption', 2, {'radius': 10, 'fire_seconds': 8}, True), ('Rebirth', 'self', 2, {'heal': 100})],
   ('#E83A10', '#2E8A3A'), ('Marvel Girl', 'Phoenix', 'Dark Phoenix'), 'Jean Grey (Earth-616)', ('marvel girl', 'phoenix'), tags=TAG_X,
   team='X-Men', race='mutant', slim=True,
   forms=[F('phoenix', 'Phoenix', 0.5, 'I am fire! And life incarnate!',
            dict(suit='#2E8A3A', emblem='wings', emblem_color='#E8C020', aura='#FFB030', mask=None, glow_eyes='#FFD040'), 1.8, 1),
          F('dark_phoenix', 'Dark Phoenix', 0.2, 'I am Phoenix... and I hunger!',
            dict(suit='#C01A22', sides='#E8C020', emblem='wings', aura='#FF3010', glow_eyes='#FF3010', hair='#FF4020'), 2.6, 2, boss=True,
            rig=None)])
ch('storm', 'Storm', 'ally', 8, None,
   dict(outfit='suit', suit='#1A1A20', cape='#1A1A20', head_extra='tiara', extra_color='#C8C8D0', hair='#F4F4F8', style='long', skin='#5A3A22',
        eyes='#C8E0F0', emblem='x', emblem_color='#C8C8D0'),
   [('Lightning Bolt', 'projectile', 0, {'range': 40, 'effects': 'slowness:3:1'}), ('Wind Gust', 'repulse', 0, {}),
    ('Weather Flight', 'blink', 0, {'distance': 22}), ('Hurricane', 'vortex', 1, {'radius': 7}), ('Blizzard', 'field', 1, {'effects': 'slowness:5:2'}),
    ('Goddess of Thunder', 'eruption', 2, {'radius': 10, 'effects': 'slowness:4:2'}, True)],
   ('#E8F8FF', '#1A1A20'), ('Ororo Munroe', 'Weather Witch', 'Goddess'), 'Ororo Munroe (Earth-616)', ('ororo munroe',), tags=TAG_X, team='X-Men',
   race='mutant', slim=True)
ch('professor_x', 'Professor X', 'ally', 9, None, dict(outfit='suit', suit='#2A3A5A', style='bald', eyes='#3A6AD0'),
   [('Mind Blast', 'beam', 0, {'range': 40, 'effects': 'nausea:5:0'}), ('Mind Control', 'swap', 0, {}), ('Cerebro', 'mark', 1, {'count': 6}),
    ('Astral Projection', 'codegeass:future_sight', 1, {'duration': 300}), ('Psionic Shutdown', 'freeze_frame', 2, {'freeze_seconds': 8}),
    ('Onslaught', 'domain', 2, {'radius': 14}, True)],
   ('#C8A0FF', '#2A3A5A'), ('Charles Xavier', 'Professor X', 'Onslaught'), 'Charles Xavier (Earth-616)', ('charles xavier',), tags=TAG_X,
   team='X-Men', race='mutant')
ch('magneto', 'Magneto', 'hostile', 9, None,
   dict(outfit='suit', suit='#A01A2A', sides='#5A2A7A', cape='#5A2A7A', mask='helmet', mask_color='#A01A2A', lens='#F2D2B6', outline='#5A2A7A',
        gloves='#5A2A7A', boots='#5A2A7A'),
   [('Magnetic Pull', 'pull', 0, {'pull': 1.8}), ('Metal Shards', 'barrage', 0, {'count': 10}), ('Magnetic Shield', 'infinity', 0, {}),
    ('Magnetic Flight', 'blink', 0, {'distance': 22}), ('Magnetic Crush', 'freeze_frame', 1, {'freeze_seconds': 5}),
    ('Iron Bridge', 'construct', 1, {'shape': 'pillar', 'block': 'minecraft:iron_block'}),
    ('Asteroid M', 'eruption', 2, {'radius': 12}, True), ('Polarity Reversal', 'repulse', 2, {'knockback': 4.4})],
   ('#A01A2A', '#5A2A7A'), ('Erik Lehnsherr', 'Master of Magnetism', 'Asteroid M'), 'Max Eisenhardt (Earth-616)', ('erik lehnsherr',
                                                                                                                 'max eisenhardt'),
   tags=TAG_X + TAG_V, team='Brotherhood of Mutants', race='mutant', boss=True, spawn=SPAWN('mountain'))
ch('rogue', 'Rogue', 'ally', 7, None,
   dict(X_SUIT('#2E8A3A', '#E8C020', coat='#5A3A22'), hair='#5A3A22', style='long', head_extra='flame_hair' if False else None),
   [('Power Absorption', 'pull', 0, {'lifesteal': 0.6}), ('Ms. Marvel Strength', 'strike', 0, {'knockback': 2.6}), ('Flight', 'blink', 0, {}),
    ('Borrowed Powers', 'swap', 1, {}), ('Absorbed Optic Blast', 'beam', 2, {}, True)],
   ('#2E8A3A', '#E8C020'), ('Anna Marie', 'Rogue', 'Absorber'), 'Anna Marie (Earth-616)', ('anna marie',), tags=TAG_X, race='mutant', slim=True)
ch('gambit', 'Gambit', 'ally', 6, 'gambit_bo_staff',
   dict(outfit='suit', suit='#E070A0', sides='#1A3A9A', coat='#5A3A22', mask='cowl', mask_color='#1A1A20', hair='#5A3A22', glow_eyes='#FF3030'),
   [('Charged Card', 'projectile', 0, {'explode': 1}), ('Card Barrage', 'barrage', 0, {'count': 8, 'explode': 1}), ('Bo Staff', 'strike', 0, {}),
    ('Kinetic Charge', 'area_burst', 1, {'explode': 3}), ('Royal Flush', 'eruption', 2, {'radius': 8}, True)],
   ('#E070A0', '#5A3A22'), ('Remy LeBeau', 'Gambit', 'Death'), 'Remy LeBeau (Earth-616)', ('remy lebeau',), tags=TAG_X, race='mutant')
ch('beast', 'Beast', 'ally', 6, None, dict(outfit='bare', skin='#3A4AA0', bottom='#1A3A9A', hair='#2A3A8A', shorts=True, glasses=True),
   [('Acrobatic Pounce', 'dash', 0, {}), ('Bestial Strength', 'strike', 0, {'knockback': 2.4}), ('Oh My Stars and Garters', 'barrage', 1, {}),
    ('Genius Gadget', 'mark', 1, {})],
   ('#3A4AA0', '#E8C020'), ('Hank McCoy', 'Beast', 'Dark Beast'), 'Henry McCoy (Earth-616)', ('hank mccoy',), kits=('beast',), tags=TAG_X,
   race='mutant', scale=1.15)
ch('iceman', 'Iceman', 'ally', 7, None, dict(outfit='suit', suit='#A8D8F0', pattern='dots', pattern_color='#E8F8FF', skin='#A8D8F0',
                                                hair='#C8E8F8', glow_eyes='#E8F8FF'),
   [('Ice Blast', 'projectile', 0, {'effects': 'slowness:4:2'}), ('Ice Slide', 'blink', 0, {}), ('Ice Wall', 'construct', 0,
                                                                                                   {'shape': 'pillar', 'block': 'minecraft:packed_ice'}),
    ('Ice Spikes', 'construct', 1, {'shape': 'spikes', 'block': 'minecraft:packed_ice', 'freeze_seconds': 5}),
    ('Absolute Zero', 'domain', 2, {'radius': 12, 'freeze_seconds': 6}, True)],
   ('#A8D8F0', '#E8F8FF'), ('Bobby Drake', 'Iceman', 'Omega Ice'), 'Robert Drake (Earth-616)', ('bobby drake',), tags=TAG_X, race='mutant',
   forms=[F('iceman_omega', 'Iceman (Omega Level)', 0.3, 'Ice to see you.', dict(aura='#E8F8FF'), 2.0, 2, scale=1.8)])
ch('nightcrawler', 'Nightcrawler', 'ally', 6, None, X_SUIT('#1A1A20', '#C01A22', skin='#2A3A8A', hair='#1A1A3A', glow_eyes='#E8C020'),
   [('BAMF!', 'blink', 0, {'distance': 20}), ('Teleport Strike', 'strike', 0, {'crit': 2.4}), ('Sword Flourish', 'slash', 0, {}),
    ('Teleport Barrage', 'barrage', 1, {'count': 8}), ('Brimstone Cloud', 'field', 2, {'effects': 'blindness:4:0,poison:4:0'}, True)],
   ('#2A3A8A', '#C01A22'), ('Kurt Wagner', 'Nightcrawler', 'Swashbuckler'), 'Kurt Wagner (Earth-616)', ('kurt wagner',), tags=TAG_X, race='mutant')
ch('colossus', 'Colossus', 'ally', 7, None, X_SUIT('#C01A22', '#E8C020', skin='#B8BCC8', arms='#B8BCC8', hair='#1C1C22'),
   [('Organic Steel', 'infinity', 0, {}), ('Steel Punch', 'strike', 0, {'knockback': 2.8}), ('Fastball Special', 'dash', 1, {}),
    ('Juggernaut Power', 'slam', 2, {'radius': 7}, True)],
   ('#B8BCC8', '#C01A22'), ('Piotr', 'Colossus', 'Juggernaut'), 'Piotr Rasputin (Earth-616)', ('piotr rasputin',), tags=TAG_X, race='mutant',
   scale=1.25)
ch('kitty_pryde', 'Shadowcat', 'ally', 5, None, X_SUIT('#1A3A9A', '#E8C020', hair='#5A3A22', style='ponytail'),
   [('Phase', 'blink', 0, {}), ('Phasing Strike', 'strike', 0, {}), ('Lockheed', 'summon', 1, {'entity': 'minecraft:blaze', 'count': 1})],
   ('#1A3A9A', '#E8C020'), ('Kitty Pryde', 'Shadowcat', 'Captain Pryde'), 'Katherine Pryde (Earth-616)', ('kitty pryde',), tags=TAG_X, race='mutant',
   slim=True)
ch('psylocke', 'Psylocke', 'ally', 7, None,
   dict(outfit='suit', suit='#3A2A8A', sides='#C01A22', belt='#C01A22', hair='#5A2A8A', style='long', mask='domino', mask_color='#5A2A8A'),
   [('Psychic Knife', 'slash', 0, {'effects': 'nausea:4:0'}), ('Psi-Katana', 'slash', 0, {'range': 6}), ('Telepathy', 'codegeass:future_sight', 1, {}),
    ('Crimson Dawn', 'blink', 1, {}), ('Psychic Butterfly', 'eruption', 2, {'radius': 8}, True)],
   ('#C8A0FF', '#3A2A8A'), ('Betsy Braddock', 'Psylocke', 'Captain Britain'), 'Elizabeth Braddock (Earth-616)', ('betsy braddock',), tags=TAG_X,
   race='mutant', slim=True)
ch('cable', 'Cable', 'ally', 7, None, dict(outfit='armor', suit='#3A4A6A', arms='#8A8E98', shoulders='#5A5E66', belt='#5A3A22',
                                             hair='#E8E8EC', glow_eyes='#F0C030', chest_plate='#4A5A7A'),
   [('Plasma Rifle', 'barrage', 0, {'count': 10}), ('Telekinesis', 'pull', 0, {}), ('Bodyslide', 'blink', 1, {'distance': 28}),
    ('Techno-Organic Arm', 'strike', 1, {'knockback': 2.6}), ('Askani Fury', 'eruption', 2, {'radius': 8}, True)],
   ('#F0C030', '#3A4A6A'), ('Nathan Summers', 'Cable', 'Askani\'son'), 'Nathaniel Summers (Earth-4935)', ('nathan summers',), tags=TAG_X, race='mutant')
ch('x_23', 'X-23', 'ally', 6, None, dict(X_SUIT('#1A1A20', '#E8C020'), hair='#1C1C22', style='long'),
   [('Adamantium Claws', 'slash', 0, {}), ('Foot Claws', 'dash', 0, {}), ('Healing Factor', 'self', 0, {'heal': 60}),
    ('Trigger Scent Rage', 'barrage', 2, {'count': 12}, True)],
   ('#1A1A20', '#E8C020'), ('Laura Kinney', 'X-23', 'Wolverine'), 'Laura Kinney (Earth-616)', ('laura kinney',), tags=TAG_X, race='mutant', slim=True)
ch('emma_frost', 'Emma Frost', 'ally', 8, None, dict(outfit='suit', suit='#F4F4F8', cape='#F4F4F8', hair='#F4E8A0', style='long'),
   [('Telepathic Lance', 'beam', 0, {'effects': 'nausea:4:0'}), ('Mind Control', 'swap', 0, {}), ('Diamond Form', 'infinity', 1, {}),
    ('Psychic Domination', 'freeze_frame', 2, {'freeze_seconds': 6}, True)],
   ('#F4F4F8', '#A8D8F0'), ('White Queen', 'Headmistress', 'Diamond Form'), 'Emma Frost (Earth-616)', ('white queen',), tags=TAG_X, race='mutant',
   slim=True, forms=[F('emma_frost_diamond', 'Emma Frost (Diamond Form)', 0.4, 'Darling, I\'m a diamond.', dict(skin='#D8F0FF', hair='#E8F8FF'),
                       1.7, 1)])
ch('jubilee', 'Jubilee', 'ally', 4, None, dict(outfit='casual', top='#E8C020', bottom='#3A6AD0', hair='#1C1C22', style='bob', sunglasses='#C01A22'),
   [('Fireworks', 'barrage', 0, {'count': 8}), ('Paf', 'area_burst', 1, {}), ('Plasmoid Blast', 'eruption', 2, {'radius': 6}, True)],
   ('#E070C0', '#E8C020'), ('Mall Rat', 'Jubilee', 'Wondra'), 'Jubilation Lee (Earth-616)', ('jubilation lee',), tags=TAG_X, race='mutant', slim=True)
ch('mystique', 'Mystique', 'hostile', 6, None, dict(outfit='suit', suit='#3A4AA0', skin='#3A4AA0', hair='#C01A22', style='short', glow_eyes='#E8C020'),
   [('Shapeshift', 'swap', 0, {}), ('Acrobatic Kick', 'cone', 0, {}), ('Infiltration', 'blink', 1, {}), ('Deadly Mimicry', 'strike', 2, {'crit': 3.0}, True)],
   ('#3A4AA0', '#C01A22'), ('Raven Darkholme', 'Mystique', 'Brotherhood'), 'Raven Darkholme (Earth-616)', ('raven darkholme',), kits=('martial',),
   tags=TAG_X + TAG_V, race='mutant', slim=True, spawn=SPAWN('plains'))
ch('sabretooth', 'Sabretooth', 'hostile', 6, None, dict(outfit='suit', suit='#8A6A3A', coat='#5A3A22', hair='#E8D27A', style='long', beard='#E8D27A'),
   [('Feral Slash', 'slash', 0, {}), ('Savage Pounce', 'dash', 0, {}), ('Healing Factor', 'self', 1, {'heal': 60}), ('Bloodlust', 'barrage', 2, {}, True)],
   ('#8A6A3A', '#E8D27A'), ('Victor Creed', 'Sabretooth', 'Apex Predator'), 'Victor Creed (Earth-616)', ('victor creed',), kits=('beast',),
   tags=TAG_X + TAG_V, race='mutant', scale=1.2, spawn=SPAWN('forest'))
ch('juggernaut', 'Juggernaut', 'hostile', 8, None,
   dict(outfit='armor', suit='#8A3A1A', chest_plate='#6A6E78', mask='helmet', mask_color='#6A6E78', lens='#F2D2B6', outline='#3A3A44'),
   [('Unstoppable Charge', 'dash', 0, {'distance': 20, 'knockback': 4.0}), ('Crimson Gem Power', 'self', 0, {'self_effects': 'resistance:30:3'}),
    ('Earthshaker', 'slam', 1, {'radius': 8}), ("I'm the Juggernaut!", 'eruption', 2, {'radius': 10, 'launch': 1.4}, True)],
   ('#8A3A1A', '#C01A22'), ('Cain Marko', 'Juggernaut', 'Avatar of Cyttorak'), 'Cain Marko (Earth-616)', ('cain marko',), kits=('brute',),
   tags=TAG_X + TAG_V, origin='crimson_gem', scale=1.6, boss=True, spawn=SPAWN('mountain'))
ch('apocalypse', 'Apocalypse', 'hostile', 9, None,
   dict(outfit='armor', suit='#1A3A9A', chest_plate='#5A5E66', skin='#6A6E86', mask='helmet', mask_color='#5A5E66', lens='#F2D2B6',
        outline='#1A3A9A', lower='#1A3A9A', boots='#5A5E66'),
   [('Molecular Reshaping', 'slash', 0, {'range': 6}), ('Energy Blast', 'beam', 0, {}), ('Celestial Tech', 'infinity', 1, {}),
    ('Four Horsemen', 'summon', 1, {'entity': 'minecraft:wither_skeleton', 'count': 4}), ('Survival of the Fittest', 'eruption', 2, {'radius': 12}, True)],
   ('#1A3A9A', '#5A5E66'), ('En Sabah Nur', 'Apocalypse', 'Celestial Death'), 'En Sabah Nur (Earth-616)', ('en sabah nur',), tags=TAG_X + TAG_V,
   race='mutant', scale=1.6, boss=True)
ch('mister_sinister', 'Mister Sinister', 'hostile', 7, None,
   dict(outfit='suit', suit='#1A1A20', cape='#1A1A20', skin='#E8E8EC', emblem='diamond', emblem_color='#C01A22', hair='#1C1C22', glow_eyes='#C01A22'),
   [('Energy Bolts', 'projectile', 0, {}), ('Clone Vat', 'summon', 1, {'entity': 'minecraft:zombie', 'count': 3}), ('Genetic Rewrite', 'swap', 2, {}, True)],
   ('#C01A22', '#1A1A20'), ('Nathaniel Essex', 'Sinister', 'Dominion'), 'Nathaniel Essex (Earth-616)', ('nathaniel essex',), tags=TAG_X + TAG_V,
   race='mutant', boss=True)
ch('sentinel', 'Sentinel', 'hostile', 7, None, dict(outfit='armor', suit='#6A2A8A', sides='#C87AA0', mask='helmet', mask_color='#6A2A8A'),
   [('Eye Laser', 'beam', 0, {}), ('Palm Blast', 'projectile', 0, {}), ('Mutant Scan', 'mark', 1, {}), ('Restraint Cable', 'freeze_frame', 1, {})],
   ('#6A2A8A', '#C87AA0'), ('Mark I', 'Mark II', 'Master Mold'), 'Sentinels', ('sentinel',), tags=('marvel/robot',) + TAG_V, scale=4.0,
   race='robot', spawn=SPAWN('plains'))

# ======================================================================================== Fantastic Four
F4 = dict(outfit='suit', suit='#1A3A9A', sides='#1A1A20', emblem='four', emblem_color='#F4F4F8', belt='#1A1A20', gloves='#1A1A20', boots='#1A1A20')
ch('mister_fantastic', 'Mister Fantastic', 'ally', 7, None, dict(F4, hair='#5A3A22'),
   [('Stretch Punch', 'strike', 0, {'range': 9}), ('Elastic Grab', 'pull', 0, {}), ('Parachute Body', 'blink', 0, {}),
    ('Genius Gadget', 'mark', 1, {}), ('Ultimate Nullifier', 'marvel:snap', 2, {'radius': 10, 'fraction': 0.3}, True)],
   ('#1A3A9A', '#F4F4F8'), ('Reed Richards', 'Mister Fantastic', 'Smartest Man Alive'), 'Reed Richards (Earth-616)', ('reed richards',), tags=TAG_F4,
   origin='cosmic_rays')
ch('invisible_woman', 'Invisible Woman', 'ally', 8, None, dict(F4, hair='#E8D27A', style='long'),
   [('Invisibility', 'field', 0, {'effects': 'blindness:4:0', 'on_self': 0}), ('Force Field', 'infinity', 0, {}), ('Force Bolt', 'projectile', 0, {}),
    ('Psionic Constructs', 'construct', 1, {'shape': 'pillar', 'block': 'minecraft:glass'}), ('Invisible Implosion', 'pull', 2, {'pull': 2.0}, True)],
   ('#1A3A9A', '#A8D8F0'), ('Sue Storm', 'Invisible Woman', 'Malice'), 'Susan Storm (Earth-616)', ('sue storm', 'susan storm'), tags=TAG_F4,
   slim=True, origin='cosmic_rays')
ch('human_torch', 'Human Torch', 'ally', 7, None, dict(F4, hair='#E8D27A'),
   [('Fireball', 'projectile', 0, {'fire_seconds': 5}), ('Flame On!', 'blink', 0, {}), ('Flame Wall', 'construct', 1, {'shape': 'pillar',
                                                                                                                       'block': 'minecraft:magma_block'}),
    ('Supernova', 'eruption', 2, {'radius': 10, 'fire_seconds': 8}, True)],
   ('#FF8A10', '#1A3A9A'), ('Johnny Storm', 'Human Torch', 'Nova Flame'), 'Jonathan Storm (Earth-616)', ('johnny storm',), tags=TAG_F4,
   origin='cosmic_rays',
   forms=[F('human_torch_flame_on', 'Human Torch (Flame On)', 0.6, 'Flame on!', dict(outfit='suit', suit='#FF7A10', sides='#FFD040', aura='#FF8A10',
                                                                                    head_extra='flame_hair', extra_color='#FFD040', glow_eyes='#FFFFFF',
                                                                                    emblem=None), 1.5, 1)])
ch('the_thing', 'The Thing', 'ally', 7, None, dict(outfit='bare', skin='#D8702A', bottom='#1A3A9A', shorts=True, hair='#D8702A', style='bald'),
   [("It's Clobberin' Time!", 'strike', 0, {'knockback': 3.0}), ('Rocky Hide', 'infinity', 0, {}), ('Ground Pound', 'slam', 1, {}),
    ('Clobber Rush', 'barrage', 2, {'count': 8}, True)],
   ('#D8702A', '#1A3A9A'), ('Ben Grimm', 'The Thing', "Ever-Lovin' Blue-Eyed"), 'Benjamin Grimm (Earth-616)', ('ben grimm',), tags=TAG_F4,
   origin='cosmic_rays', scale=1.3)
ch('silver_surfer', 'Silver Surfer', 'ally', 9, None, dict(outfit='bare', skin='#D8E0E8', bottom='#D8E0E8', hair='#D8E0E8', style='bald',
                                                             glow_eyes='#F4F8FF', aura='#C8E0F0'),
   [('Power Cosmic Blast', 'beam', 0, {'range': 60, 'width': 1.6}), ('Surf the Cosmos', 'blink', 0, {'distance': 30}),
    ('Matter Rearrangement', 'construct', 1, {'shape': 'pillar'}), ('Cosmic Shield', 'infinity', 1, {}),
    ('Herald\'s Judgment', 'eruption', 2, {'radius': 12}, True)],
   ('#D8E0E8', '#40A0FF'), ('Norrin Radd', 'Herald', 'Sentinel of the Spaceways'), 'Norrin Radd (Earth-616)', ('norrin radd',),
   tags=TAG_F4 + TAG_COS, race='zenn_lavian', origin='power_cosmic')
ch('galactus', 'Galactus', 'hostile', 10, None, dict(outfit='armor', suit='#5A2A8A', chest_plate='#1A3A9A', mask='helmet', mask_color='#1A3A9A',
                                                       head_extra='horns', extra_color='#1A3A9A', lens='#F4F8FF', outline='#5A2A8A'),
   [('Power Cosmic', 'beam', 0, {'range': 80, 'width': 3.0}), ('Devour', 'pull', 1, {'lifesteal': 0.8}), ('World Eater', 'domain', 2, {'radius': 16}, True)],
   ('#5A2A8A', '#1A3A9A'), ('Galan', 'Devourer of Worlds', 'Lifebringer'), 'Galan (Earth-616)', ('galan',), tags=TAG_COS + TAG_V, scale=6.0,
   race='cosmic_being', boss=True)
ch('doctor_doom', 'Doctor Doom', 'hostile', 9, None,
   dict(outfit='armor', suit='#8A8E96', coat='#2A5A2A', cape='#2A5A2A', mask='helmet', mask_color='#8A8E96', lens='#F0F0F4', outline='#3A3A44',
        belt='#E8C020', chest_plate='#8A8E96'),
   [('Doombot Legion', 'summon', 0, {'entity': 'minecraft:iron_golem', 'count': 2}), ('Gauntlet Blast', 'beam', 0, {}),
    ('Force Field', 'infinity', 0, {}), ('Sorcery of Doom', 'vortex', 1, {}), ('Time Platform', 'blink', 1, {'distance': 28}),
    ('Doom Supreme', 'eruption', 2, {'radius': 12}, True), ('God Emperor Doom', 'self', 2, {'self_effects': 'strength:30:4,resistance:30:3',
                                                                                            'heal': 80})],
   ('#2A5A2A', '#8A8E96'), ('Victor von Doom', 'Monarch of Latveria', 'God Emperor'), 'Victor von Doom (Earth-616)', ('victor von doom',),
   tags=TAG_F4 + TAG_V, team='Latveria', origin='mystic_arts', boss=True, spawn=SPAWN('mountain'),
   forms=[F('god_emperor_doom', 'God Emperor Doom', 0.25, 'DOOM IS GOD!', dict(aura='#40C040', glow_eyes='#40FF60', head_extra='crown',
                                                                                  extra_color='#E8C020'), 2.4, 2, scale=1.4, boss=True)])
ch('namor', 'Namor', 'ally', 8, 'namors_trident', dict(outfit='bare', skin='#E8C8A8', bottom='#2E8A3A', shorts=True, hair='#1C1C22'),
   [('Trident Thrust', 'strike', 0, {'range': 5.5}), ('Tidal Wave', 'cone', 0, {}), ('Imperius Rex!', 'dash', 1, {'distance': 18}),
    ('Atlantean Fury', 'eruption', 2, {'radius': 9}, True)],
   ('#2E8A3A', '#3AB8D8'), ('Sub-Mariner', 'King of Atlantis', 'Imperius Rex'), 'Namor McKenzie (Earth-616)', ('namor mckenzie', 'sub-mariner'),
   tags=TAG_F4, race='atlantean')

# ======================================================================================== Asgard
ch('loki', 'Loki', 'hostile', 8, 'lokis_scepter',
   dict(outfit='armor', suit='#2E6A3A', chest_plate='#1A3A2A', cape='#2E6A3A', mask='cowl', mask_color='#E8C020', head_extra='horns',
        extra_color='#E8C020', hair='#1C1C22', style='long', arms='#1A3A2A'),
   [('Illusory Duplicate', 'swap', 0, {}), ('Daggers', 'barrage', 0, {'count': 6}), ('Frost Giant Touch', 'construct', 1,
                                                                                         {'shape': 'spikes', 'block': 'minecraft:packed_ice'}),
    ('Mind Stone Scepter', 'swap', 1, {'effects': 'slowness:5:2'}), ('Shapeshift', 'blink', 1, {}),
    ('God of Stories', 'domain', 2, {'radius': 12}, True)],
   ('#2E6A3A', '#E8C020'), ('Trickster', 'God of Mischief', 'God of Stories'), 'Loki Laufeyson (Earth-616)', ('loki laufeyson',),
   tags=('marvel/asgardian',) + TAG_V, race='frost_giant', boss=True)
ch('hela', 'Hela', 'hostile', 9, 'hela_necroswords',
   dict(outfit='suit', suit='#1A2A1A', cape='#1A1A20', head_extra='horns', extra_color='#1A2A1A', hair='#1C1C22', style='long', skin='#C8D0C8'),
   [('Necroswords', 'barrage', 0, {'count': 10}), ('Hand of Glory', 'strike', 0, {'effects': 'wither:4:1'}), ('Army of the Dead', 'summon', 1,
                                                                                                                  {'entity': 'minecraft:skeleton', 'count': 4}),
    ('Goddess of Death', 'domain', 2, {'radius': 12}, True)],
   ('#2E6A3A', '#1A1A20'), ('Queen of Hel', 'Goddess of Death', 'Ruler of Niffleheim'), 'Hela (Earth-616)', (), tags=('marvel/asgardian',) + TAG_V,
   race='asgardian', slim=True, boss=True)
ch('odin', 'Odin', 'ally', 10, 'gungnir', dict(THOR, suit='#D8A830', chest_plate='#E8C040', cape='#8A1010', hair='#E8E8EC', beard='#E8E8EC',
                                                head_extra='crown', extra_color='#E8C040'),
   [('Gungnir Thrust', 'beam', 0, {'range': 60}), ('Odinforce', 'self', 0, {'heal': 80}), ('Odinsleep', 'infinity', 1, {}),
    ('Allfather\'s Decree', 'eruption', 2, {'radius': 14}, True)],
   ('#E8C040', '#8A1010'), ('All-Father', 'King of Asgard', 'Odinforce'), 'Odin Borson (Earth-616)', ('odin borson',), tags=('marvel/asgardian',),
   race='asgardian', boss=True)
ch('valkyrie', 'Valkyrie', 'ally', 7, 'dragonfang', dict(outfit='armor', suit='#2A3A5A', chest_plate='#C8CCD4', cape='#4A2A8A', hair='#E8D27A',
                                                           style='long', head_extra='wings', extra_color='#C8CCD4'),
   [('Dragonfang Slash', 'slash', 0, {}), ('Winged Charge', 'dash', 0, {}), ('Death Sense', 'codegeass:future_sight', 1, {}),
    ('Valkyrie Rain', 'barrage', 2, {}, True)],
   ('#C8CCD4', '#4A2A8A'), ('Shieldmaiden', 'Valkyrie', 'Chooser of the Slain'), 'Brunnhilde (Earth-616)', ('brunnhilde',), tags=('marvel/asgardian',),
   race='asgardian', slim=True)
ch('heimdall', 'Heimdall', 'ally', 8, 'hofund', dict(outfit='armor', suit='#D8A830', chest_plate='#E8C040', mask='helmet', mask_color='#E8C040',
                                                       head_extra='horns', extra_color='#E8C040', lens='#F2D2B6', outline='#8A6A20', skin='#5A3A22'),
   [('Hofund Slash', 'slash', 0, {}), ('All-Seeing', 'codegeass:future_sight', 0, {'duration': 300}), ('Bifrost', 'blink', 1, {'distance': 40}),
    ('Gjallarhorn', 'repulse', 2, {'knockback': 4.0}, True)],
   ('#E8C040', '#E070FF'), ('Guardian', 'Watcher of the Bifrost', 'All-Seeing'), 'Heimdall (Earth-616)', (), tags=('marvel/asgardian',),
   race='asgardian')
ch('sif', 'Sif', 'ally', 7, None, dict(outfit='armor', suit='#8A8E98', chest_plate='#C8CCD4', cape='#8A1010', hair='#1C1C22', style='long'),
   [('Sword of Sif', 'slash', 0, {}), ('Shield Bash', 'strike', 0, {}), ('Warrior Fury', 'barrage', 1, {})],
   ('#C8CCD4', '#8A1010'), ('Shieldmaiden', 'Lady Sif', 'Warrior Goddess'), 'Sif (Earth-616)', ('lady sif',), kits=('blade',),
   tags=('marvel/asgardian',), race='asgardian', slim=True)
ch('beta_ray_bill', 'Beta Ray Bill', 'ally', 8, 'stormbreaker', dict(outfit='armor', suit='#E8C040', chest_plate='#C01A22', skin='#D8D0B8',
                                                                       hair='#D8702A', cape='#C01A22', glow_eyes='#F0C030'),
   [('Stormbreaker Throw', 'projectile', 0, {}), ('Lightning Call', 'eruption', 0, {}), ('Korbinite Strength', 'strike', 1, {}),
    ('Skuttlebutt Barrage', 'barrage', 2, {}, True)],
   ('#80C8FF', '#E8C040'), ('Korbinite', 'Worthy', 'Champion'), 'Beta Ray Bill (Earth-616)', (), tags=('marvel/asgardian',) + TAG_COS, race='korbinite')
ch('surtur', 'Surtur', 'hostile', 10, None, dict(outfit='bare', skin='#3A1A10', bottom='#3A1A10', aura='#FF5010', glow_eyes='#FFD040',
                                                  head_extra='horns', extra_color='#1A0A04'),
   [('Twilight Sword', 'slash', 0, {'range': 9, 'fire_seconds': 6}), ('Muspelheim Fire', 'eruption', 1, {'fire_seconds': 8}),
    ('Ragnarok', 'domain', 2, {'radius': 16}, True)],
   ('#FF5010', '#3A1A10'), ('Fire Demon', 'Lord of Muspelheim', 'Ragnarok'), 'Surtur (Earth-616)', (), tags=('marvel/asgardian',) + TAG_V,
   race='fire_demon', scale=5.0, boss=True)
ch('malekith', 'Malekith', 'hostile', 7, None, dict(outfit='suit', suit='#1A1A20', cape='#1A1A20', skin='#F4F4F8', hair='#F4F4F8',
                                                     style='long'),
   [('Dark Elf Blade', 'slash', 0, {}), ('Shadow Magic', 'vortex', 1, {}), ('Aether', 'eruption', 2, {'radius': 10}, True)],
   ('#C01A22', '#1A1A20'), ('Accursed', 'Malekith', 'Dark Elf King'), 'Malekith (Earth-616)', ('malekith the accursed',),
   tags=('marvel/asgardian',) + TAG_V, race='dark_elf', boss=True)

# ======================================================================================== cosmic
ch('thanos', 'Thanos', 'hostile', 10, 'infinity_gauntlet',
   dict(outfit='armor', suit='#1A3A9A', chest_plate='#D8A830', skin='#8A6A9A', mask='cowl', mask_color='#D8A830', lens='#8A6A9A',
        lower='#1A3A9A', gloves='#D8A830', boots='#D8A830'),
   [('Mad Titan Punch', 'strike', 0, {'knockback': 3.0}), ('Double-Edged Sword', 'slash', 0, {'range': 7}),
    ('Power Stone Blast', 'beam', 1, {'range': 60, 'width': 2.0}), ('Space Stone Warp', 'blink', 1, {'distance': 30}),
    ('Reality Stone', 'swap', 1, {'effects': 'nausea:6:0,slowness:5:2'}), ('Time Stone', 'freeze_frame', 2, {'freeze_seconds': 8}),
    ('Soul Stone', 'pull', 2, {'lifesteal': 0.8}), ('The Snap', 'marvel:snap', 2, {'radius': 24, 'fraction': 0.5}, True)],
   ('#7A2AC8', '#D8A830'), ('Mad Titan', 'Infinity Gauntlet', 'Inevitable'), 'Thanos (Earth-616)', (), tags=TAG_COS + TAG_V, race='titanian_eternal',
   scale=1.5, boss=True,
   forms=[F('thanos_infinity', 'Thanos (Infinity Gauntlet)', 0.4, 'I am... inevitable.', dict(aura='#C8A0FF', glow_eyes='#FFE080'), 2.0, 2,
            scale=1.6, boss=True)])
ch('star_lord', 'Star-Lord', 'ally', 5, 'element_guns',
   dict(outfit='suit', suit='#8A1A1A', coat='#8A1A1A', mask='helmet', mask_color='#C01A22', lens='#C01A22', outline='#3A3A44', hair='#8A5A30'),
   [('Element Gun: Fire', 'projectile', 0, {'fire_seconds': 4}), ('Element Gun: Ice', 'projectile', 0, {'effects': 'slowness:4:2'}),
    ('Jet Boots', 'blink', 0, {}), ('Dance-Off', 'swap', 1, {}), ('Element Gun Barrage', 'barrage', 2, {'count': 12}, True)],
   ('#C01A22', '#E8C020'), ('Peter Quill', 'Star-Lord', 'Legendary Outlaw'), 'Peter Quill (Earth-616)', ('peter quill',), kits=('gunner',),
   tags=TAG_GG, team='Guardians of the Galaxy', race='spartax_hybrid')
ch('gamora', 'Gamora', 'ally', 6, 'godslayer', dict(outfit='suit', suit='#1A1A20', skin='#3A8A3A', hair='#1C1C22', style='long'),
   [('Godslayer Slash', 'slash', 0, {}), ('Deadliest Woman', 'barrage', 1, {}), ('Assassin Strike', 'strike', 2, {'crit': 3.0}, True)],
   ('#3A8A3A', '#C01A22'), ('Zehoberei', 'Guardian', 'Deadliest Woman'), 'Gamora Zen Whoberi Ben Titan (Earth-616)', ('gamora',), kits=('martial',),
   tags=TAG_GG, slim=True, race='zehoberei')
ch('drax', 'Drax the Destroyer', 'ally', 6, 'drax_knives', dict(outfit='bare', skin='#5A6A6A', bottom='#C01A22', pattern='circuit', style='bald'),
   [('Knife Slash', 'slash', 0, {}), ('Destroyer Charge', 'dash', 0, {}), ('Invisible (Very Still)', 'field', 1, {'on_self': 0}),
    ('Destroyer Rage', 'barrage', 2, {}, True)],
   ('#C01A22', '#5A6A6A'), ('Arthur Douglas', 'Drax', 'The Destroyer'), 'Arthur Douglas (Earth-616)', ('arthur douglas',), kits=('brute',), tags=TAG_GG,
   scale=1.15)
ch('rocket_raccoon', 'Rocket Raccoon', 'ally', 5, None, dict(outfit='suit', suit='#D06A20', skin='#7A5A3A', hair='#7A5A3A', style='short'),
   [('Big Gun', 'beam', 0, {}), ('Bombs', 'area_burst', 0, {}), ('Jetpack', 'blink', 0, {}), ('Ka-Boom', 'eruption', 2, {'radius': 8}, True)],
   ('#D06A20', '#3A3A44'), ('Subject 89P13', 'Rocket', 'Ranger'), 'Rocket Raccoon (Earth-616)', ('rocket',), kits=('gunner',), tags=TAG_GG,
   scale=0.55, race='halfworlder')
ch('groot', 'Groot', 'ally', 7, None, dict(outfit='bare', skin='#8A6A3A', bottom='#6A4A2A', hair='#3A6A2A', style='spiky', pattern='circuit'),
   [('I Am Groot', 'strike', 0, {'knockback': 2.4}), ('Branch Lash', 'pull', 0, {}), ('Root Prison', 'construct', 1,
                                                                                         {'shape': 'pillar', 'block': 'minecraft:oak_log'}),
    ('We Are Groot', 'infinity', 2, {}, True), ('Spores', 'summon', 1, {'entity': 'minecraft:bee', 'count': 3})],
   ('#8A6A3A', '#3A6A2A'), ('Sapling', 'Groot', 'Monarch of Planet X'), 'Groot (Earth-616)', ('groot',), tags=TAG_GG, race='flora_colossus', scale=1.5,
   forms=[F('groot_giant', 'Groot (Giant)', 0.3, 'I AM GROOT!', {}, 2.0, 2, scale=3.0)])
ch('mantis', 'Mantis', 'ally', 5, None, dict(outfit='suit', suit='#2E8A3A', skin='#4A8A3A', hair='#1C1C22', head_extra='antenna', extra_color='#1C1C22'),
   [('Empathic Sleep', 'freeze_frame', 0, {}), ('Celestial Madonna', 'swap', 1, {}), ('Martial Arts', 'barrage', 0, {})], ('#2E8A3A', '#E8C020'),
   ('Empath', 'Celestial Madonna', 'Mantis'), 'Mantis (Earth-616)', (), tags=TAG_GG, slim=True)
ch('nebula', 'Nebula', 'hostile', 6, None, dict(outfit='armor', suit='#3A4AA0', skin='#3A4AA0', style='bald', pattern='circuit', pattern_color='#5A2A7A'),
   [('Electric Baton', 'strike', 0, {'effects': 'slowness:3:1'}), ('Cyborg Blaster', 'projectile', 0, {}), ('Daughter of Thanos', 'barrage', 2, {}, True)],
   ('#3A4AA0', '#5A2A7A'), ('Cyborg', 'Daughter of Thanos', 'Nebula'), 'Nebula (Earth-616)', (), tags=TAG_GG, slim=True, race='luphomoid')
ch('ronan', 'Ronan the Accuser', 'hostile', 8, 'universal_weapon', dict(outfit='armor', suit='#1A3A9A', chest_plate='#2E6A3A', skin='#3A4AA0',
                                                                         cape='#2E6A3A', mask='cowl', mask_color='#1A1A20', head_extra='crown',
                                                                         extra_color='#1A1A20'),
   [('Universal Weapon Smash', 'slam', 0, {}), ('Cosmi-Rod Beam', 'beam', 0, {}), ('Kree Judgment', 'eruption', 2, {'radius': 10}, True)],
   ('#1A3A9A', '#2E6A3A'), ('Accuser', 'Supreme Accuser', 'Ronan'), 'Ronan (Earth-616)', (), tags=TAG_COS + TAG_V + ('marvel/kree',), race='kree',
   boss=True, scale=1.2)
ch('adam_warlock', 'Adam Warlock', 'ally', 9, None, dict(outfit='suit', suit='#C01A22', cape='#C01A22', skin='#E8B060', hair='#E8C020',
                                                         head_extra='gem', extra_color='#2E9A4A', emblem='bolt', emblem_color='#E8C020'),
   [('Quantum Magic', 'beam', 0, {'range': 50}), ('Soul Gem', 'pull', 1, {'lifesteal': 0.7}), ('Cocoon Rebirth', 'self', 1, {'heal': 100}),
    ('Magus', 'eruption', 2, {'radius': 10}, True)],
   ('#E8C020', '#C01A22'), ('Him', 'Adam Warlock', 'Magus'), 'Adam Warlock (Earth-616)', ('him',), tags=TAG_GG + TAG_COS, race='artificial_human')
ch('nova', 'Nova', 'ally', 7, None, dict(outfit='suit', suit='#1A3A9A', sides='#E8C020', mask='helmet', mask_color='#E8C020', lens='#C01A22',
                                           outline='#1A3A9A', emblem='starburst', emblem_color='#C01A22'),
   [('Nova Blast', 'beam', 0, {}), ('Nova Flight', 'blink', 0, {'distance': 26}), ('Gravimetric Pulse', 'repulse', 1, {}),
    ('Nova Force', 'eruption', 2, {'radius': 10}, True)],
   ('#E8C020', '#1A3A9A'), ('Richard Rider', 'Nova Prime', 'Human Rocket'), 'Richard Rider (Earth-616)', ('richard rider', 'sam alexander'),
   tags=TAG_COS, origin='nova_force')
ch('mephisto', 'Mephisto', 'hostile', 10, None, dict(outfit='suit', suit='#C01A22', cape='#8A0A10', skin='#C01A22', head_extra='horns',
                                                      extra_color='#1A0A0A', glow_eyes='#FFD040'),
   [('Hellfire', 'eruption', 0, {'fire_seconds': 8}), ('Soul Contract', 'pull', 1, {'lifesteal': 0.7}), ('Demonic Horde', 'summon', 1,
                                                                                                            {'entity': 'minecraft:vex', 'count': 4}),
    ("Mephisto's Realm", 'domain', 2, {'radius': 14}, True)],
   ('#C01A22', '#FFD040'), ('Demon Lord', 'Lord of Hell', 'Mephisto Unbound'), 'Mephisto (Earth-616)', (), tags=('marvel/mystic',) + TAG_V,
   race='demon', boss=True, scale=1.4)
ch('dormammu', 'Dormammu', 'hostile', 10, None, dict(outfit='suit', suit='#3A1A6A', aura='#FF5010', mask='skull', glow_eyes='#FF8010'),
   [('Flames of the Faltine', 'eruption', 0, {'fire_seconds': 8}), ('Mindless Ones', 'summon', 1, {'entity': 'minecraft:iron_golem', 'count': 2}),
    ('Dark Dimension', 'domain', 2, {'radius': 16}, True), ("I've come to bargain", 'freeze_frame', 1, {'freeze_seconds': 6})],
   ('#FF5010', '#3A1A6A'), ('Faltine', 'Dread Dormammu', 'Lord of the Dark Dimension'), 'Dormammu (Earth-616)', (), tags=('marvel/mystic',) + TAG_V,
   race='faltine', boss=True, scale=2.5)
ch('ultron', 'Ultron', 'hostile', 9, None, dict(outfit='armor', suit='#B8BCC4', chest_plate='#C8CCD4', mask='helmet', mask_color='#B8BCC4',
                                                lens='#FF3030', outline='#5A5E66', pattern='panels', pattern_color='#7A7E86', glow_eyes='#FF3030'),
   [('Encephalo-Beam', 'beam', 0, {}), ('Drone Army', 'summon', 1, {'entity': 'minecraft:iron_golem', 'count': 3}),
    ('Adamantium Body', 'infinity', 0, {}), ('Sokovia Drop', 'eruption', 2, {'radius': 14}, True)],
   ('#FF3030', '#B8BCC4'), ('Mark 1', 'Ultron', 'Ultron Prime'), 'Ultron (Earth-616)', (), tags=TAG_AV + TAG_V + ('marvel/robot',), race='robot',
   boss=True, spawn=SPAWN('plains'))
ch('red_skull', 'Red Skull', 'hostile', 6, None, dict(outfit='suit', suit='#2A2A30', skin='#C01A22', style='bald', belt='#5A3A22', coat='#2A2A30'),
   [('Luger Shot', 'projectile', 0, {}), ('Dust of Death', 'field', 1, {'effects': 'poison:6:2'}), ('Cosmic Cube', 'marvel:snap', 2,
                                                                                                       {'radius': 12, 'fraction': 0.3}, True)],
   ('#C01A22', '#2A2A30'), ('Johann Shmidt', 'Red Skull', 'Hail Hydra'), 'Johann Shmidt (Earth-616)', ('johann shmidt',), tags=TAG_V + ('marvel/hydra',),
   origin='super_soldier_serum', boss=True)
ch('kang', 'Kang the Conqueror', 'hostile', 9, None, dict(outfit='armor', suit='#5A2A8A', chest_plate='#2E8A3A', mask='helmet', mask_color='#3A4AA0',
                                                          lens='#F2D2B6', outline='#5A2A8A', cape='#2E8A3A', boots='#2E8A3A'),
   [('Time Blast', 'beam', 0, {}), ('Chronal Shift', 'blink', 0, {}), ('Time Freeze', 'freeze_frame', 1, {'freeze_seconds': 6}),
    ('Council of Kangs', 'summon', 2, {'entity': 'minecraft:pillager', 'count': 4}, True)],
   ('#5A2A8A', '#2E8A3A'), ('Nathaniel Richards', 'Kang', 'He Who Remains'), 'Nathaniel Richards (Kang) (Earth-6311)', ('he who remains', 'immortus',
                                                                                                                       'rama-tut'),
   tags=TAG_AV + TAG_V, boss=True)
ch('sentry', 'Sentry', 'ally', 9, None, dict(outfit='suit', suit='#E8C020', cape='#1A3A9A', emblem='starburst', emblem_color='#1A3A9A',
                                               hair='#E8D27A', gloves='#1A3A9A', boots='#1A3A9A'),
   [('Million Exploding Suns', 'eruption', 0, {'radius': 9}), ('Golden Flight', 'blink', 0, {}), ('Sentry Punch', 'strike', 1, {'crit': 3.0}),
    ('The Void', 'domain', 2, {'radius': 14}, True)],
   ('#E8C020', '#1A3A9A'), ('Robert Reynolds', 'Sentry', 'The Void'), 'Robert Reynolds (Earth-616)', ('robert reynolds', 'the void'), tags=TAG_AV,
   forms=[F('the_void', 'The Void', 0.25, 'You should not have come...', dict(suit='#101014', cape='#101014', aura='#3A1A6A', glow_eyes='#FF3030'),
            2.4, 2, boss=True)])
ch('black_bolt', 'Black Bolt', 'ally', 9, None, dict(outfit='suit', suit='#1A1A20', sides='#5A5E66', head_extra='antenna', extra_color='#E8E8EC',
                                                     emblem='diamond', emblem_color='#E8E8EC'),
   [('Quasi-Sonic Whisper', 'repulse', 0, {'knockback': 4.4}), ('Electron Blast', 'beam', 0, {}), ('Master Blow', 'strike', 1, {'crit': 3.0}),
    ('The Word', 'eruption', 2, {'radius': 14, 'launch': 1.4}, True)],
   ('#1A1A20', '#3A6AD0'), ('Blackagar Boltagon', 'King of the Inhumans', 'The Word'), 'Blackagar Boltagon (Earth-616)', ('blackagar boltagon',),
   tags=('marvel/inhuman',), race='inhuman', boss=False)
ch('medusa', 'Medusa', 'ally', 7, None, dict(outfit='suit', suit='#5A2A8A', hair='#C01A22', style='long', head_extra='crown', extra_color='#E8C020'),
   [('Hair Lash', 'pull', 0, {}), ('Hair Whip', 'cone', 0, {}), ('Royal Decree', 'mark', 1, {}), ('Living Hair Storm', 'barrage', 2, {}, True)],
   ('#C01A22', '#5A2A8A'), ('Medusalith', 'Queen of the Inhumans', 'Medusa'), 'Medusalith Amaquelin (Earth-616)', ('medusalith amaquelin',),
   tags=('marvel/inhuman',), race='inhuman', slim=True)
ch('knull', 'Knull', 'hostile', 10, 'all_black_necrosword', dict(outfit='suit', suit='#101014', skin='#E8E8EC', hair='#E8E8EC', style='long',
                                                                  glow_eyes='#F4F4F8', pattern='tiger', pattern_color='#1A1A22'),
   [('All-Black Necrosword', 'slash', 0, {'range': 8}), ('Symbiote Dragons', 'summon', 1, {'entity': 'minecraft:phantom', 'count': 4}),
    ('Living Abyss', 'pull', 1, {'lifesteal': 0.8}), ('King in Black', 'domain', 2, {'radius': 16}, True)],
   ('#101014', '#F4F4F8'), ('God of the Void', 'King in Black', 'Knull'), 'Knull (Earth-616)', (), tags=TAG_COS + TAG_V + ('marvel/symbiote',),
   race='primordial', boss=True, scale=1.6)
ch('abomination', 'Abomination', 'hostile', 7, None, dict(outfit='bare', skin='#3A6A3A', bottom='#5A3A22', pattern='rock', pattern_color='#2A4A2A',
                                                         style='bald'),
   [('Gamma Smash', 'strike', 0, {'knockback': 3.0}), ('Thunderclap', 'repulse', 1, {}), ('Gamma Rampage', 'eruption', 2, {'radius': 9}, True)],
   ('#3A6A3A', '#5A3A22'), ('Emil Blonsky', 'Abomination', 'Gamma Monster'), 'Emil Blonsky (Earth-616)', ('emil blonsky',), kits=('gamma',),
   tags=('marvel/gamma',) + TAG_V, origin='gamma', scale=1.7, boss=True)
ch('red_hulk', 'Red Hulk', 'hostile', 8, None, dict(outfit='bare', skin='#C01A22', bottom='#1A1A20', style='short', hair='#1C1C22', glow_eyes='#F0C030'),
   [('Heat Punch', 'strike', 0, {'fire_seconds': 4}), ('Gamma Heat Wave', 'eruption', 1, {'fire_seconds': 6}), ('Absorb Energy', 'pull', 2,
                                                                                                                    {'lifesteal': 0.6}, True)],
   ('#C01A22', '#1A1A20'), ('Thunderbolt Ross', 'Red Hulk', 'Rulk'), 'Thaddeus Ross (Earth-616)', ('thaddeus ross', 'thunderbolt ross'),
   kits=('gamma',), tags=('marvel/gamma',), origin='gamma', scale=1.6)
ch('taskmaster', 'Taskmaster', 'hostile', 6, None, dict(outfit='suit', suit='#1A3A9A', sides='#E8C020', cape='#F4F4F8', mask='skull', belt='#5A3A22'),
   [('Photographic Reflexes', 'codegeass:future_sight', 0, {}), ('Copied Shield Throw', 'projectile', 0, {}), ('Copied Arrows', 'barrage', 1, {}),
    ('Copied Fighting Style', 'barrage', 2, {}, True)],
   ('#1A3A9A', '#F4F4F8'), ('Tony Masters', 'Taskmaster', 'Perfect Mimic'), 'Anthony Masters (Earth-616)', ('anthony masters',), kits=('martial',),
   tags=TAG_V, spawn=SPAWN('plains'))
ch('modok', 'M.O.D.O.K.', 'hostile', 7, None, dict(outfit='armor', suit='#E8C020', skin='#E8C8A8', style='bald', chest_plate='#2E6A3A'),
   [('Psionic Beam', 'beam', 0, {}), ('Mental Shield', 'infinity', 0, {}), ('A.I.M. Agents', 'summon', 1, {'entity': 'minecraft:pillager', 'count': 3})],
   ('#E8C020', '#2E6A3A'), ('George Tarleton', 'Scientist Supreme', 'M.O.D.O.K.'), 'George Tarleton (Earth-616)', ('george tarleton',),
   tags=TAG_V + ('marvel/aim',), scale=1.6, boss=True)
ch('baron_zemo', 'Baron Zemo', 'hostile', 5, None, dict(outfit='suit', suit='#5A2A8A', mask='full', mask_color='#5A2A8A', lens='#1C1C22',
                                                         emblem='diamond', emblem_color='#E8C020', cape='#E8C020'),
   [('Fencing', 'slash', 0, {}), ('Adhesive X', 'freeze_frame', 1, {}), ('Masters of Evil', 'summon', 2, {'entity': 'minecraft:pillager', 'count': 3}, True)],
   ('#5A2A8A', '#E8C020'), ('Helmut Zemo', 'Baron Zemo', 'Masters of Evil'), 'Helmut Zemo (Earth-616)', ('helmut zemo',), tags=TAG_V + ('marvel/hydra',))
ch('crossbones', 'Crossbones', 'hostile', 5, None, dict(outfit='suit', suit='#1A1A20', emblem='x', emblem_color='#F4F4F8', mask='full',
                                                         mask_color='#1A1A20', lens='#F4F4F8'),
   [('Brawl', 'strike', 0, {}), ('Assault Rifle', 'barrage', 0, {}), ('Suicide Vest', 'area_burst', 2, {'explode': 4}, True)],
   ('#F4F4F8', '#1A1A20'), ('Brock Rumlow', 'Crossbones', 'Hydra'), 'Brock Rumlow (Earth-616)', ('brock rumlow',), tags=TAG_V + ('marvel/hydra',),
   spawn=SPAWN('plains'))
ch('enchantress', 'Enchantress', 'hostile', 7, None, dict(outfit='suit', suit='#2E8A3A', head_extra='crown', extra_color='#2E8A3A', hair='#E8D27A',
                                                         style='long'),
   [('Enchanting Kiss', 'swap', 0, {}), ('Asgardian Sorcery', 'projectile', 0, {}), ('Charmed Thralls', 'summon', 2,
                                                                                        {'entity': 'minecraft:pillager', 'count': 3}, True)],
   ('#2E8A3A', '#E8D27A'), ('Amora', 'Enchantress', 'Temptress'), 'Amora (Earth-616)', ('amora',), tags=('marvel/asgardian',) + TAG_V, slim=True,
   race='asgardian')
ch('high_evolutionary', 'High Evolutionary', 'hostile', 9, None,
   dict(outfit='armor', suit='#5A2A8A', chest_plate='#C8CCD4', mask='helmet', mask_color='#C8CCD4', lens='#1C1C22', outline='#5A2A8A', cape='#5A2A8A'),
   [('Genetic Beam', 'beam', 0, {}), ('New Men', 'summon', 1, {'entity': 'minecraft:wolf', 'count': 3}), ('Evolve', 'self', 2, {'heal': 100}, True)],
   ('#5A2A8A', '#C8CCD4'), ('Herbert Wyndham', 'High Evolutionary', 'Evolved'), 'Herbert Wyndham (Earth-616)', ('herbert wyndham',), tags=TAG_COS + TAG_V,
   boss=True)
ch('captain_britain', 'Captain Britain', 'ally', 8, None, dict(outfit='suit', suit='#1A3A9A', sides='#C01A22', emblem='x', emblem_color='#C01A22',
                                                                 mask='full', mask_color='#1A3A9A', lens='#F4F4F8', hair='#E8D27A'),
   [('Amulet of Right', 'infinity', 0, {}), ('Captain Britain Punch', 'strike', 0, {}), ('Flight', 'blink', 0, {}), ('Sword of Might', 'slash', 2, {}, True)],
   ('#1A3A9A', '#C01A22'), ('Brian Braddock', 'Captain Britain', 'Captain Avalon'), 'Brian Braddock (Earth-616)', ('brian braddock',), tags=('marvel/excalibur',))
ch('hercules', 'Hercules', 'ally', 8, None, dict(outfit='bare', bottom='#8A5A30', hair='#3A2A1E', beard='#3A2A1E', head_extra='crown', extra_color='#2E8A3A'),
   [('Golden Mace', 'strike', 0, {'knockback': 3.0}), ('Labours of Strength', 'slam', 1, {}), ('Prince of Power', 'eruption', 2, {'radius': 9}, True)],
   ('#E8C020', '#8A5A30'), ('Demigod', 'Prince of Power', 'Lion of Olympus'), 'Hercules (Earth-616)', ('heracles',), kits=('brute',),
   tags=('marvel/olympian',), race='olympian')

ch('killmonger', 'Killmonger', 'hostile', 7, 'black_panther_claws',
   dict(outfit='suit', suit='#14141A', pattern='circuit', pattern_color='#E8C020', emblem='claws', emblem_color='#E8C020', mask='full',
        mask_color='#14141A', head_extra='ears', extra_color='#E8C020', lens='#E8C020', skin='#4A2E1E'),
   [('Golden Jaguar Claws', 'slash', 0, {'range': 5}), ('Kinetic Pounce', 'dash', 0, {'distance': 14}), ('Ring Blade Combo', 'barrage', 1, {'count': 8}),
    ('Kinetic Release', 'repulse', 1, {'knockback': 4.0}), ('Wakanda Forever? Not Anymore', 'area_burst', 2, {'radius': 7, 'explode': 2}, True)],
   ('#E8C020', '#14141A'), ('Erik Stevens', 'Killmonger', 'Usurper King'), "N'Jadaka (Earth-616)", ('erik killmonger', "n'jadaka"),
   kits=('martial',), tags=('marvel/wakanda',) + TAG_V, origin='heart_shaped_herb', boss=True)
ch('the_collector', 'The Collector', 'hostile', 9, None,
   dict(outfit='suit', suit='#1A1A20', coat='#F4F4F8', hair='#F4F4F8', style='long', skin='#C8B8A0', glow_eyes='#E8C020'),
   [('Collected Specimens', 'summon', 0, {'entity': 'minecraft:wolf', 'count': 3}), ('Stasis Case', 'freeze_frame', 0, {'freeze_seconds': 6}),
    ('Power Primordial', 'beam', 1, {'range': 50}), ('Elder of the Universe', 'self', 2, {'heal': 100}),
    ('Grand Collection', 'domain', 2, {'radius': 14}, True)],
   ('#E8C020', '#1A1A20'), ('Taneleer Tivan', 'The Collector', 'Elder of the Universe'), 'Taneleer Tivan (Earth-616)', ('taneleer tivan',),
   tags=TAG_COS + TAG_V, race='elder_of_the_universe', boss=True)

# ======================================================================================== rank and file (natural spawns, landmark guards)
GRUNTS = [
    ('hydra_agent', 'Hydra Agent', 'hostile', 3, dict(outfit='suit', suit='#2E6A3A', mask='full', mask_color='#2E6A3A', lens='#1C1C22', belt='#5A3A22',
                                                      emblem='skull', emblem_color='#C01A22'), 'gunner', ('#2E6A3A', '#C01A22'),
     SPAWN('plains', 3), ('marvel/hydra',)),
    ('shield_agent', 'S.H.I.E.L.D. Agent', 'ally', 3, dict(outfit='suit', suit='#1A1A22', emblem='eye', emblem_color='#C8C8D0', belt='#3A3A44',
                                                           hair='#3A2A1E'), 'gunner', ('#1A1A22', '#C8C8D0'), SPAWN('plains', 2), ('marvel/shield',)),
    ('aim_agent', 'A.I.M. Agent', 'hostile', 3, dict(outfit='suit', suit='#E8C020', mask='helmet', mask_color='#E8C020', lens='#1C1C22', outline='#1C1C22'),
     'tech', ('#E8C020', '#1C1C22'), SPAWN('jungle', 2), ('marvel/aim',)),
    ('hand_ninja', 'Hand Ninja', 'hostile', 3, dict(outfit='suit', suit='#8A1A1A', mask='full', mask_color='#8A1A1A', lens='#1C1C22'), 'martial',
     ('#8A1A1A', '#1C1C22'), SPAWN('dark', 3), ('marvel/the_hand',)),
    ('chitauri_soldier', 'Chitauri Soldier', 'hostile', 4, dict(outfit='armor', suit='#5A5E58', skin='#7A7A6A', mask='helmet', mask_color='#4A4E48',
                                                                lens='#E8C020', pattern='panels'), 'gunner', ('#5A5E58', '#E8C020'),
     SPAWN('badlands', 3), ('marvel/chitauri',)),
    ('kree_soldier', 'Kree Soldier', 'hostile', 4, dict(outfit='armor', suit='#2A4AA0', skin='#3A5AB0', chest_plate='#2E6A3A', mask='helmet',
                                                        mask_color='#2E6A3A', lens='#F4F4F8'), 'gunner', ('#2A4AA0', '#2E6A3A'), SPAWN('badlands', 2),
     ('marvel/kree',)),
    ('skrull_soldier', 'Skrull Soldier', 'hostile', 4, dict(outfit='suit', suit='#5A2A8A', skin='#5A8A3A', hair='#5A8A3A', style='bald',
                                                            emblem='circle', emblem_color='#E8C020'), 'gunner', ('#5A8A3A', '#5A2A8A'),
     SPAWN('plains', 2), ('marvel/skrull',)),
    ('ultron_drone', 'Ultron Sentry', 'hostile', 4, dict(outfit='armor', suit='#B8BCC4', mask='helmet', mask_color='#B8BCC4', lens='#FF3030'),
     'robot', ('#B8BCC4', '#FF3030'), SPAWN('plains', 2), ('marvel/robot',)),
    ('doombot', 'Doombot', 'hostile', 5, dict(outfit='armor', suit='#8A8E96', coat='#2A5A2A', mask='helmet', mask_color='#8A8E96', lens='#F0F0F4'),
     'robot', ('#2A5A2A', '#8A8E96'), SPAWN('mountain', 2), ('marvel/robot',)),
    ('frost_giant', 'Frost Giant', 'hostile', 5, dict(outfit='bare', skin='#4A7AB0', bottom='#3A3A44', glow_eyes='#E02020', style='bald'), 'brute',
     ('#4A7AB0', '#A8D8F0'), SPAWN('frozen', 2), ('marvel/asgardian',)),
    ('dark_elf', 'Dark Elf', 'hostile', 4, dict(outfit='armor', suit='#2A2A30', mask='helmet', mask_color='#E8E8EC', lens='#1C1C22'), 'blade',
     ('#2A2A30', '#E8E8EC'), SPAWN('dark', 2), ('marvel/asgardian',)),
    ('einherjar', 'Einherjar Warrior', 'ally', 4, dict(outfit='armor', suit='#8A8E98', chest_plate='#D8A830', cape='#8A1010', hair='#E8D27A'), 'blade',
     ('#D8A830', '#8A1010'), SPAWN('mountain', 2), ('marvel/asgardian',)),
    ('dora_milaje', 'Dora Milaje', 'ally', 5, dict(outfit='armor', suit='#A01A1A', chest_plate='#D8A830', skin='#4A2E1E', style='bald'), 'blade',
     ('#A01A1A', '#D8A830'), SPAWN('jungle', 2), ('marvel/wakanda',)),
    ('symbiote_spawn', 'Symbiote Spawn', 'hostile', 4, dict(outfit='suit', suit='#101014', mask='symbiote', mask_color='#101014'), 'symbiote',
     ('#101014', '#F4F4F8'), SPAWN('dark', 2), ('marvel/symbiote',)),
    ('mindless_one', 'Mindless One', 'hostile', 5, dict(outfit='bare', skin='#3A2A1A', bottom='#3A2A1A', mask='skull'), 'brute', ('#3A2A1A', '#FF8010'),
     SPAWN('dark', 1), ('marvel/mystic',)),
    ('purifier', 'Purifier', 'hostile', 3, dict(outfit='suit', suit='#F4F4F8', mask='hood', mask_color='#F4F4F8', emblem='x', emblem_color='#C01A22'),
     'gunner', ('#F4F4F8', '#C01A22'), SPAWN('plains', 2), ('marvel/anti_mutant',)),
    ('maggia_thug', 'Maggia Thug', 'hostile', 2, dict(outfit='suit', suit='#2A2A30', hair='#1C1C22'), 'gunner', ('#2A2A30', '#C01A22'), SPAWN('plains', 3),
     ('marvel/maggia',)),
    ('nova_corpsman', 'Nova Corpsman', 'ally', 4, dict(outfit='suit', suit='#1A3A9A', sides='#E8C020', mask='helmet', mask_color='#E8C020',
                                                       lens='#C01A22'), 'flyer', ('#E8C020', '#1A3A9A'), SPAWN('mountain', 1), ('marvel/nova_corps',)),
    ('zealot', 'Zealot', 'hostile', 4, dict(outfit='suit', suit='#3A2A1E', mask='hood', mask_color='#3A2A1E', glow_eyes='#F08A10'), 'sorcerer',
     ('#3A2A1E', '#F08A10'), SPAWN('mountain', 2), ('marvel/mystic',)),
    ('raft_inmate', 'Raft Inmate', 'hostile', 3, dict(outfit='casual', top='#E87A10', bottom='#E87A10', hair='#1C1C22', sleeve='12'), 'brute',
     ('#E87A10', '#3A3A44'), SPAWN('river', 2), ('marvel/criminal',)),
    ('oscorp_guard', 'Oscorp Guard', 'hostile', 3, dict(outfit='suit', suit='#1A1A22', sides='#2E6A3A', mask='helmet', mask_color='#2E6A3A',
                                                        lens='#80E0FF'), 'gunner', ('#2E6A3A', '#1A1A22'), SPAWN('plains', 2), ('marvel/oscorp',)),
    ('savage_land_raptor', 'Savage Land Raptor', 'hostile', 3, dict(outfit='bare', skin='#4A7A3A', bottom='#4A7A3A', glow_eyes='#E8C020'), 'beast',
     ('#4A7A3A', '#C8A040'), SPAWN('jungle', 3), ('marvel/savage_land',)),
    ('weapon_x_soldier', 'Weapon X Soldier', 'hostile', 3, dict(outfit='suit', suit='#3A3E34', mask='helmet', mask_color='#3A3E34', lens='#C01A22'),
     'gunner', ('#3A3E34', '#C01A22'), SPAWN('frozen', 2), ('marvel/weapon_x',)),
    ('ravager', 'Ravager', 'hostile', 3, dict(outfit='suit', suit='#8A1A1A', coat='#5A3A22', belt='#3A3A44'), 'gunner', ('#8A1A1A', '#5A3A22'),
     SPAWN('badlands', 2), ('marvel/ravagers',)),
]
GRUNT_IDS = set()
for gid, nm, fac, g, skin, kit, pal, spawn, tags in GRUNTS:
    ch(gid, nm, fac, g, None, skin, [], pal, ('Recruit', 'Veteran'), nm, kits=(kit,), tags=tags + ('marvel/grunt',), spawn=spawn,
       desc=f'{nm}: the rank and file.')
    GRUNT_IDS.add(gid)

HAND_TITLES = {c['wiki'] for c in C}

# bosses that guard a landmark of tools/structures (keep in step with the structures generator)
GUARDIANS = {'killmonger': 'wakanda_palace', 'doctor_doom': 'castle_doom', 'hela': 'bifrost_observatory', 'green_goblin': 'oscorp_tower',
             'the_collector': 'knowhere', 'sabretooth': 'weapon_x'}
