"""The hand-built core of the DC pack: signature identities.

The DC Database has a page for every version of a character (Kal-El of Prime Earth, New Earth,
Earth-One, Earth-Two, the DCEU, Smallville, the DCAU, Injustice...). Each version is its own
character, built by wikigen.py from its page. An identity here (Superman, Batman, Wonder Woman...)
gives every version that carries the name its costume, its named moves (Heat Vision, the Batarang,
the Lasso of Truth), its weapon and its transformations (Superman's Solar and Blue forms, the Flash
entering the Speed Force, Billy Batson saying SHAZAM, Hal Jordan becoming Parallax), on top of what
its own page lists. `ERA` paints a version in the costume of its continuity.

Abilities are A(id, name, behaviour, stage, None, **params); damage is filled in from the
character's grade. Stage 0 = base, 1 = awakened, 2 = full power.
"""
from powers import A, KRYPTONIAN, AMAZON, MARTIAN, SHAZAM, BAT_GADGETS, TRICK_ARROWS, ATLANTEAN, TAMARANEAN, THANAGARIAN, NEW_GOD, DEMON

SIGS = []


def F(suffix, name, at, shout, skin=None, mult=1.4, stage=1, scale=None, boss=None, rig=None):
    """A transformation; `name` may use {n} for the character's name."""
    return dict(suffix=suffix, name=name, at=at, shout=shout, skin=skin or {}, mult=mult, stage=stage, scale=scale, boss=boss, rig=rig)


def sig(key, alias, grade, costume, palette, stages, abilities, forms=(), weapon=None, real=None, faction=None, tags=(), era=None, desc=None,
        scale=None, race=None, held=True):
    SIGS.append(dict(key=key, alias=alias, real=real, grade=grade, costume=costume, palette=palette, stages=tuple(stages),
                     abilities=list(abilities), forms=list(forms), weapon=weapon, faction=faction, tags=tuple(tags), era=era or {}, desc=desc,
                     scale=scale, race=race, held=held))


RED, BLUE, GOLD, BLACK, WHITE, GREEN, GREY = '#C81A2A', '#2A4AB0', '#E8C030', '#1C1C22', '#F2F2F4', '#2EB84A', '#7A7E86'
JL = ('dc/justice_league',)
BAT = ('dc/bat_family',)
SUP = ('dc/superman_family',)
TT = ('dc/teen_titans',)
ROGUE = ('dc/rogues',)
GOTH = ('dc/gotham_villains',)
LANT = ('dc/lantern_corps',)

# ============================================================================== the Superman family
SUPERMAN_SUIT = dict(outfit='super', suit=BLUE, trunks=RED, belt=GOLD, boots=RED, cape=RED, emblem='S', emblem_color=RED, emblem_bg=GOLD,
                     hair=BLACK, style='short', eyes='#3A6AD0')
sig('superman', r'^superman$|^super-?man\b(?! (?:robot|imposter))', 9, SUPERMAN_SUIT, ('#E03A2A', '#3A7AF0'),
    ('Man of Steel', 'Solar Charged', 'Solar Flare'), KRYPTONIAN + [
        A('heat_vision_sweep', 'Heat Vision Sweep', 'cone', 1, None, range=14, angle=50, fire_seconds=5),
        A('super_breath_hurricane', 'Super-Breath Hurricane', 'vortex', 1, None, radius=7, freeze_seconds=3),
        A('world_punch', 'World-Breaker Punch', 'repulse', 2, None, radius=7, knockback=6, launch=1.2)],
    forms=[F('solar', '{n} (Solar Charged)', 0.45, 'Sun-charged... no holding back.', dict(glow_eyes='#FF4A2A', lightning_aura='#F8E060'),
             mult=1.6, stage=1),
           F('prime', '{n} (Unchained)', 0.2, "I'm done pulling my punches!", dict(glow_eyes='#FF2A1A', cape='#8E0A14', suit='#1C2A6A'),
             mult=2.2, stage=2, boss=True)],
    real=r'kal-?el|clark kent', tags=JL + SUP, race='kryptonian',
    era={'Prime Earth': dict(trunks=None, belt=None, boots=RED, boot_len=8, suit='#1E3A9A', emblem_bg=GOLD),
         'DC Extended Universe': dict(trunks=None, belt=None, suit='#1A2A6A', cape='#8E0A14', boots='#1A2A6A', emblem_bg='#1A2A6A'),
         'Injustice': dict(trunks=None, belt=None, suit=BLACK, cape=BLACK, boots=BLACK, emblem_color=RED, emblem_bg=BLACK, glow_eyes='#FF2A1A'),
         'Kingdom Come': dict(trunks=None, belt=None, emblem='S', emblem_color=BLACK, emblem_bg=RED, hair='#8A8A92'),
         'Earth-Two': dict(hair='#8A8A92'),
         'Smallville': dict(outfit='casual', top=RED, bottom=BLUE, jacket_over=RED, cape=None, emblem=None, trunks=None, belt=None, boots=None),
         'Superman & Lois': dict(trunks=None, belt=None, suit='#1E3A9A'),
         'Superman: Red Son': dict(suit='#5A5A62', trunks=None, belt=None, emblem='star', emblem_color=RED, emblem_bg='#5A5A62',
                                   cape=RED, boots=BLACK)})
sig('superman_blue', r'^superman blue$', 8, dict(outfit='super', suit='#E8F4FF', accent='#2A6AE0', emblem='S', emblem_color='#2A6AE0',
                                                  stripes='#2A6AE0', hair='#2A6AE0', glow_eyes='#9AD8FF'), ('#9AD8FF', '#2A6AE0'),
    ('Energy Being', 'Electric Blue', 'Super-Charged'),
    [A('electric_blast', 'Electric Blast', 'beam', 0, None, range=36, effects='slowness:3:1'),
     A('phase', 'Energy Phasing', 'self', 0, None, self_effects='invisibility:6:0,resistance:6:4'),
     A('electromagnetic_storm', 'Electromagnetic Storm', 'vortex', 1, None, radius=7, effects='slowness:3:2'),
     A('blue_overload', 'Overload', 'area_burst', 2, None, radius=8, explode=3)], tags=SUP)
sig('supergirl', r'^supergirl$|^power girl$', 8, dict(outfit='super', suit=BLUE, trunks=RED, boots=RED, cape=RED, emblem='S', emblem_color=RED,
                                                      emblem_bg=GOLD, hair='#F0D870', style='long', bare_legs=True, boot_len=8),
    ('#E03A2A', '#3A7AF0'), ('Girl of Steel', 'Solar Charged', 'Red Daughter of Krypton'), KRYPTONIAN,
    forms=[F('red_lantern', '{n} (Red Lantern)', 0.3, 'RAGE!', dict(suit=RED, emblem='lantern', emblem_color=BLACK, emblem_bg=RED,
                                                                    lantern_eyes='#E01A1A', ring='#E01A1A'), mult=1.8, stage=2, boss=True)],
    real=r'kara zor-?el|kara danvers|linda danvers', tags=SUP, race='kryptonian',
    era={'Arrowverse': dict(trunks=None, bare_legs=False, suit='#1E3A9A'), 'Prime Earth': dict(trunks=None, suit='#1E3A9A', cape=RED)})
sig('power_girl', r'^power girl$', 8, dict(outfit='super', suit=WHITE, cape=RED, boots=BLUE, gloves=BLUE, emblem='circle', emblem_color=RED,
                                           emblem_bg=WHITE, hair='#F0D870', style='bob', bare_legs=True), ('#E03A2A', '#3A7AF0'),
    ('Kryptonian of Earth-Two', 'Solar Charged', 'Power Unleashed'), KRYPTONIAN, real=r'kara zor-?l|karen starr', tags=SUP, race='kryptonian')
sig('superboy', r'^superboy$', 7, dict(outfit='casual', top=BLACK, bottom='#3A4A6A', emblem='S', emblem_color=RED, emblem_bg=BLACK,
                                       jacket_over='#1C1C22', hair=BLACK), ('#E03A2A', '#3A7AF0'), ('Boy of Steel', 'Tactile Telekinesis', 'Full Kryptonian'),
    KRYPTONIAN[:6] + [A('tactile_telekinesis', 'Tactile Telekinesis', 'repulse', 0, None, radius=5, knockback=3.4),
                      A('tk_field', 'Telekinetic Field', 'infinity', 1, None, duration=120, absorption=24)],
    real=r'kon-?el|conner kent|jon kent|jonathan (samuel )?kent|kal-?el', tags=SUP + TT, race='kryptonian')
sig('superwoman', r'^superwoman$', 8, dict(outfit='super', suit=BLUE, cape=RED, boots=RED, emblem='S', emblem_color=RED, emblem_bg=GOLD,
                                          hair=BLACK, style='long'), ('#E03A2A', '#3A7AF0'), ('Woman of Steel', 'Solar Charged', 'Solar Flare'), KRYPTONIAN,
    tags=SUP, race='kryptonian')
sig('steel', r'^steel$', 7, dict(outfit='armor', suit='#9AA0A8', accent='#2A4AB0', cape=RED, emblem='S', emblem_color=RED, emblem_bg='#9AA0A8',
                                 cowl='helmet', cowl_color='#9AA0A8', lens='#2A6AE0'), ('#C8D0D8', '#E03A2A'), ('Man of Steel', 'Armory', 'Entropy Aegis'),
    [A('hammer_smash', 'Hammer Smash', 'strike', 0, None, knockback=3.0), A('rivet_barrage', 'Rivet Barrage', 'barrage', 0, None, count=8),
     A('armor_flight', 'Armor Flight', 'dash', 0, None, distance=16), A('hammer_quake', 'Hammer Quake', 'slam', 1, None, radius=6),
     A('entropy_aegis', 'Entropy Aegis', 'self', 2, None, self_effects='strength:30:3,resistance:30:2', heal=40)],
    weapon='steels_hammer', real=r'john henry irons|natasha irons', tags=SUP + JL)
sig('bizarro', r'^bizarro', 7, dict(outfit='super', suit='#1E3A5A', trunks=RED, boots=RED, cape=RED, emblem='S', emblem_color=RED,
                                    emblem_bg=GOLD, skin='#D8E4EC', hair=BLACK, cracks='#9AB0C0'), ('#2AE0E0', '#C8C8D8'),
    ('Me Am Bizarro', 'Me Am Strong', 'Bizarro Number One'),
    [A('freeze_vision', 'Freeze Vision', 'beam', 0, None, range=36, freeze_seconds=4), A('flame_breath', 'Flame Breath', 'cone', 0, None, range=9,
                                                                                          fire_seconds=5),
     A('bizarro_punch', 'Bizarro Punch', 'strike', 0, None, knockback=3.0), A('flight_dash', 'Flight', 'dash', 0, None, distance=18),
     A('bizarro_smash', 'Bizarro Smash', 'slam', 1, None, radius=6), A('bizarro_blitz', 'Me Am Hero Blitz', 'barrage', 2, None, count=12)],
    tags=SUP, race='bizarro')
sig('general_zod', r'^general zod$|^zod$', 9, dict(outfit='super', suit=BLACK, accent='#5A5A62', cape=BLACK, emblem='S', emblem_color='#5A5A62',
                                                    hair=BLACK, beard=BLACK, gloves=BLACK, boots=BLACK), ('#FF3A2A', '#2A2A30'),
    ('Phantom Zone Exile', 'Solar Charged', 'Kneel Before Zod'), KRYPTONIAN + [A('kneel', 'Kneel Before Zod', 'slam', 2, None, radius=8)],
    faction='hostile', real=r'dru-?zod', race='kryptonian',
    forms=[F('armor', '{n} (Kryptonian Battle Armor)', 0.35, 'I will find him. I will find Kal-El!', dict(outfit='armor', suit='#2A2A30', accent='#5A5A62'),
             mult=1.7, stage=2, boss=True)])
sig('doomsday', r'^doomsday$', 9, dict(outfit='bare', skin='#8A8E86', bottom='#3A3A40', spikes='#E8E4D8', cracks='#E8E4D8', hair='#E8E4D8',
                                       style='bald', glow_eyes='#E02020'), ('#C8C0A8', '#3A3A40'), ('Unstoppable', 'Adapting', 'Ultimate Doomsday'),
    [A('bone_spike', 'Bone Spike', 'slash', 0, None, range=5), A('doomsday_rampage', 'Rampage', 'dash', 0, None, distance=14, knockback=3),
     A('doomsday_smash', 'Doomsday Smash', 'slam', 0, None, radius=6), A('adapt', 'Reactive Evolution', 'self', 1, None, heal=80,
                                                                         self_effects='resistance:30:2,regeneration:20:2'),
     A('bone_storm', 'Bone Spike Storm', 'barrage', 1, None, count=10), A('death_of_superman', 'Death of Superman', 'repulse', 2, None, radius=8,
                                                                         knockback=6, ult=True)],
    faction='hostile', scale=1.4, race='kryptonian',
    forms=[F('evolved', '{n} (Evolved)', 0.3, 'RAAAAAGH!', dict(spikes='#F4F0E0', glow_eyes='#FF2A1A'), mult=2.2, stage=2, scale=1.8, boss=True)])
sig('brainiac', r'^brainiac', 8, dict(outfit='super', suit='#3A2A6A', accent='#2AE04A', skin='#5AC85A', style='bald', glow_eyes='#E0F0FF',
                                      emblem='circle', emblem_color='#E0F0FF', emblem_bg='#3A2A6A'), ('#2AE04A', '#E0F0FF'),
    ('Collector of Worlds', 'Coluan Supermind', 'Brainiac 13'),
    [A('coluan_blast', 'Coluan Blast', 'beam', 0, None, range=36), A('probe_swarm', 'Probe Swarm', 'summon', 0, None, entity='minecraft:vex', count=3),
     A('techno_takeover', 'Technopathic Override', 'freeze_frame', 0, None, range=18, duration=60),
     A('force_field', 'Force Field', 'infinity', 1, None, duration=140, absorption=30),
     A('bottle_city', 'Bottle a City', 'domain', 2, None, radius=12)], faction='hostile', real=r'vril dox')
sig('lex_luthor', r'^lex luthor$|^luthor$', 6, dict(outfit='suit', suit='#3A2A5A', tie='#2E7A3A', style='bald'), ('#2EE05A', '#6A2A9A'),
    ('Billionaire', 'Warsuit', 'Apex Lex'),
    [A('kryptonite_gun', 'Kryptonite Gun', 'projectile', 0, None, range=34, effects='poison:5:1'),
     A('lexcorp_drones', 'LexCorp Drones', 'summon', 0, None, entity='minecraft:vex', count=2), A('genius', 'Twelfth-Level Intellect', 'mark', 0, None,
                                                                                                  range=40, count=4),
     A('warsuit_blast', 'Warsuit Blast', 'beam', 1, None, range=40), A('warsuit_rockets', 'Warsuit Rockets', 'barrage', 1, None, count=8),
     A('kryptonite_beam', 'Kryptonite Beam', 'beam', 2, None, range=48, effects='poison:8:2,weakness:8:2', ult=True)],
    faction='hostile', real=r'alexander (joseph )?luthor|lex luthor', weapon='kryptonite_spear',
    forms=[F('warsuit', '{n} (Warsuit)', 0.6, 'Now we fight on MY terms, alien!', dict(outfit='armor', suit='#2A7A3A', accent='#5A2A7A', core='#2AE04A',
                                                                                         cowl='helmet', cowl_color='#2A7A3A', lens='#2AE04A'),
             mult=1.8, stage=1, scale=1.3, boss=True)],
    era={'DC Extended Universe': dict(style='short', hair='#C8902A')})
sig('metallo', r'^metallo$', 7, dict(outfit='armor', suit='#9AA0A8', accent='#2AE04A', core='#2AE04A', skin='#C8CCD0'), ('#2AE04A', '#9AA0A8'),
    ('Kryptonite Heart', 'Cyborg', 'Meltdown'),
    [A('kryptonite_heart', 'Kryptonite Heart Beam', 'beam', 0, None, range=34, effects='poison:5:1,weakness:5:1'),
     A('metal_fist', 'Metal Fist', 'strike', 0, None, knockback=2.4), A('absorb_machine', 'Absorb Machinery', 'self', 1, None, heal=40),
     A('radiation_meltdown', 'Kryptonite Meltdown', 'field', 2, None, effects='poison:8:2,weakness:8:2', ult=True)], faction='hostile')
sig('parasite', r'^parasite$', 7, dict(outfit='bare', skin='#8A3AA0', bottom='#6A2A8A', style='bald', glow_eyes='#F0F040'), ('#C060E8', '#4A1A6A'),
    ('Energy Leech', 'Engorged', 'Glutton'),
    [A('drain_touch', 'Draining Touch', 'pull', 0, None, radius=5, lifesteal=0.6), A('stolen_power', 'Stolen Power', 'self', 1, None,
                                                                                    self_effects='strength:20:2,speed:20:1'),
     A('feast', 'Feast', 'pull', 2, None, radius=9, lifesteal=0.8, ult=True)], faction='hostile', scale=1.2)
sig('darkseid', r'^darkseid$|^uxas$', 10, dict(outfit='armor', suit='#3A3A48', accent='#1C1C22', skin='#5A5A5E', cracks='#3A3A42',
                                               glow_eyes='#FF2A1A', style='bald'), ('#FF2A1A', '#3A3A48'),
    ('Lord of Apokolips', 'The Omega Effect', 'Anti-Life Equation'),
    [A('omega_beams', 'Omega Beams', 'beam', 0, None, range=56, pierce=4, width=1.0, fire_seconds=4),
     A('omega_sanction', 'Omega Sanction', 'freeze_frame', 0, None, range=24, duration=80, effects='wither:4:1'),
     A('parademon_horde', 'Parademon Horde', 'summon', 0, None, entity='minecraft:vex', count=4),
     A('god_strength', 'Strength of a God', 'strike', 0, None, knockback=4, chance=0.5, crit=2.4),
     A('boom_tube', 'Boom Tube', 'blink', 1, None, distance=30), A('omega_effect', 'Omega Effect', 'eruption', 1, None, range=40, radius=6,
                                                                    fire_seconds=6),
     A('omega_barrage', 'Omega Beam Barrage', 'barrage', 1, None, count=10, spread=40, range=40),
     A('anti_life', 'Anti-Life Equation', 'domain', 2, None, radius=16, duration=260, effects='weakness:10:3,slowness:10:2', ult=True)],
    faction='hostile', race='new_god', scale=1.4,
    forms=[F('true_form', '{n} (True Form)', 0.25, 'I am... the Anti-Life!', dict(glow_eyes='#FF6A2A', lightning_aura='#FF2A1A',
                                                                                 cracks='#FF4A2A'), mult=2.4, stage=2, scale=2.2, boss=True)])
sig('steppenwolf', r'^steppenwolf$', 8, dict(outfit='armor', suit='#5A6A5A', accent='#2A3A2A', cowl='horns', cowl_color='#C8C8B0', skin='#8A9A8A'),
    ('#7AE07A', '#3A4A3A'), ('Herald of Apokolips', 'Electro-Axe', 'Conqueror'),
    [A('electro_axe', 'Electro-Axe Cleave', 'cone', 0, None, range=6, angle=150, effects='slowness:3:1'),
     A('parademons', 'Call the Parademons', 'summon', 0, None, entity='minecraft:vex', count=3), A('boom_tube', 'Boom Tube', 'blink', 1, None, distance=28),
     A('axe_quake', 'Axe Quake', 'slam', 1, None, radius=7), A('unity', 'The Unity', 'domain', 2, None, radius=14)],
    faction='hostile', weapon='electro_axe', race='new_god', scale=1.4)
sig('orion', r'^orion$', 9, dict(outfit='armor', suit='#2A3A8A', accent=GOLD, cowl='helmet', cowl_color='#2A3A8A', skin='#8A6A5A'), ('#3A8AF0', '#E8C030'),
    ('Dog of War', 'Astro-Harness', 'Son of Darkseid'),
    [A('astro_force', 'Astro-Force Blast', 'beam', 0, None, range=44), A('mother_box_boom_tube', 'Boom Tube', 'blink', 0, None, distance=28),
     A('rage_of_apokolips', 'Rage of Apokolips', 'barrage', 1, None, count=10), A('war_cry', 'Dog of War', 'self', 2, None,
                                                                                   self_effects='strength:30:3,resistance:30:1', heal=40)],
    race='new_god')
sig('mister_miracle', r'^mister miracle$', 7, dict(outfit='super', suit=RED, accent=GREEN, cape=GREEN, gloves=GOLD, boots=GOLD, cowl='full',
                                                  cowl_color=GOLD, emblem='diamond', emblem_color=GOLD, emblem_bg=RED), ('#E8C030', '#2EB84A'),
    ('Escape Artist', 'Mother Box', 'Super Escape'),
    [A('escape', 'Great Escape', 'blink', 0, None, distance=16), A('aero_discs', 'Aero-Discs', 'dash', 0, None, distance=18),
     A('mother_box_blast', 'Mother Box Blast', 'beam', 1, None, range=36), A('multi_cube', 'Multi-Cube Trap', 'freeze_frame', 1, None, range=18,
                                                                              duration=60)],
    real=r'scott free', race='new_god')
sig('big_barda', r'^big barda$', 8, dict(outfit='armor', suit='#3A4A8A', accent=GOLD, cape='#C81A2A', cowl='helmet', cowl_color='#3A4A8A', hair=BLACK,
                                         style='long'), ('#E8C030', '#3A4A8A'), ('Female Fury', 'Mega-Rod', 'Leader of the Furies'),
    [A('mega_rod', 'Mega-Rod Strike', 'strike', 0, None, knockback=3.4), A('mega_rod_blast', 'Mega-Rod Blast', 'beam', 0, None, range=36),
     A('boom_tube', 'Boom Tube', 'blink', 1, None, distance=28), A('fury_charge', 'Fury Charge', 'dash', 1, None, distance=16)],
    weapon='mega_rod', race='new_god')

# ============================================================================== the Bat-family
BATSUIT = dict(outfit='super', suit=GREY, trunks='#2A2A4A', belt=GOLD, buckle=GOLD, gloves='#2A2A4A', boots='#2A2A4A', boot_len=8,
               cape='#2A2A4A', emblem='bat_oval', emblem_color=BLACK, emblem_bg=GOLD, cowl='bat', cowl_color='#2A2A4A', hair=BLACK)
sig('batman', r'^batman$|^the batman$|^bat-?man\b', 7, BATSUIT, ('#E8C030', '#2A2A30'), ('Dark Knight', 'World\'s Greatest Detective', 'Batman Beyond the Limit'),
    BAT_GADGETS + [A('batman_takedown', 'Batman Takedown', 'strike', 0, None, chance=0.5, crit=2.4, knockback=2.0),
                   A('fear_itself', 'I Am Vengeance', 'field', 1, None, effects='weakness:6:1,slowness:4:1,nausea:4:0'),
                   A('glide_kick', 'Cape Glide Kick', 'dash', 1, None, distance=16, knockback=2.4),
                   A('contingency', 'Contingency Plan', 'freeze_frame', 2, None, range=20, duration=80, ult=True)],
    forms=[F('armored', '{n} (Hellbat Armor)', 0.3, 'Time to end this.', dict(outfit='armor', suit='#2A2A30', accent='#8E1A1A', core='#E8C030',
                                                                             cowl='bat', cowl_color='#2A2A30', glow_eyes='#F0F0F0', cape=None),
             mult=1.9, stage=2, scale=1.2, boss=True)],
    real=r'bruce wayne|terry mcginnis|dick grayson|jim gordon|james gordon|jace fox|thomas wayne|jean-?paul valley|duke thomas',
    weapon='batarang', tags=JL + BAT,
    era={'Prime Earth': dict(suit='#3A3A44', trunks=None, belt=GOLD, emblem='bat', emblem_color=BLACK, gloves=BLACK, boots=BLACK, cape=BLACK,
                             cowl_color=BLACK),
         'New Earth': dict(suit=GREY, trunks=None, emblem='bat'),
         'Earth-One': dict(suit=GREY, trunks='#2A3A8A', cape='#2A3A8A', cowl_color='#2A3A8A', gloves='#2A3A8A', boots='#2A3A8A'),
         'DC Extended Universe': dict(outfit='armor', suit='#3A3A40', accent='#1C1C22', trunks=None, emblem='bat', cape=BLACK, cowl_color='#3A3A40'),
         'Arkhamverse': dict(suit='#3A3A44', trunks=None, emblem='bat', cape=BLACK, cowl_color=BLACK),
         'Batman Beyond': dict(suit=BLACK, trunks=None, belt=None, emblem='bat', emblem_color=RED, emblem_bg=None, cape=None, gloves=BLACK,
                               boots=BLACK, cowl='bat', cowl_color=BLACK, lens='#F2F2F4'),
         'DCAU': dict(suit='#5A5E66', trunks=None, belt=GOLD, emblem='bat_oval', cape='#1C1C2A', cowl_color='#1C1C2A'),
         'The Dark Knight Returns': dict(suit='#5A5E66', trunks=None, emblem='bat', cape=BLACK, cowl_color=BLACK, hair='#8A8A92'),
         'Flashpoint Timeline': dict(suit=BLACK, emblem='bat', emblem_color=RED, emblem_bg=None, cape=BLACK, cowl_color=BLACK, trunks=None,
                                     hair='#8A8A92'),
         'Earth-Two': dict(suit=GREY, trunks=BLACK, cape=BLACK, cowl_color=BLACK)})
sig('robin', r'^robin$', 5, dict(outfit='super', suit=RED, trunks=GREEN, gloves=GREEN, boots=GREEN, cape=GOLD, cape_lining=GOLD, belt=GOLD,
                                 emblem='R', emblem_color=BLACK, emblem_bg=GOLD, cowl='domino', cowl_color=BLACK, hair=BLACK, sleeveless=True,
                                 glove_len=9, bare_legs=True),
    ('#E8C030', '#C81A2A'), ('Boy Wonder', 'Partner', 'Leader of the Titans'),
    BAT_GADGETS[:4] + [A('bo_staff', 'Bo Staff Strike', 'strike', 0, None, range=5), A('acrobatic_flip', 'Acrobatic Flip', 'blink', 0, None, distance=12),
                       A('birdarang_storm', 'Birdarang Storm', 'barrage', 1, None, count=8)],
    real=r'dick grayson|jason todd|tim drake|damian wayne|stephanie brown|carrie kelley', weapon='bo_staff', tags=BAT + TT,
    era={'Prime Earth': dict(bare_legs=False, sleeveless=False, trunks=None, legs='#1C1C22', cape=GOLD)})
sig('nightwing', r'^nightwing$', 6, dict(outfit='super', suit=BLACK, stripes='#2A6AE0', emblem='arrow', emblem_color='#2A6AE0', cowl='domino', cowl_color=BLACK,
                                         hair=BLACK, gloves=BLACK, boots=BLACK), ('#2A8AF0', '#1C1C22'), ('Former Robin', 'Protector of Blüdhaven', 'The Wing'),
    [A('escrima_strike', 'Escrima Strike', 'barrage', 0, None, range=5, count=6), A('wing_ding', 'Wing-Ding', 'projectile', 0, None, range=30),
     A('acrobatic_flip', 'Acrobatic Flip', 'blink', 0, None, distance=14), A('electric_escrima', 'Electrified Escrima', 'strike', 1, None,
                                                                             effects='slowness:3:1', knockback=2.2),
     A('grapple_kick', 'Grapple Swing Kick', 'dash', 1, None, distance=16), A('nightwing_finale', 'Flying Grayson Finale', 'slam', 2, None, radius=5)],
    real=r'dick grayson', weapon='escrima_sticks', tags=BAT + TT,
    era={'Prime Earth': dict(stripes='#E02020', emblem_color='#E02020')})
sig('batgirl', r'^batgirl$|^batwoman$', 5, dict(outfit='super', suit='#5A5E66', cape=BLACK, gloves=GOLD, boots=GOLD, belt=GOLD, emblem='bat',
                                                emblem_color=GOLD, cowl='bat', cowl_color=BLACK, hair='#C83A1A', style='long'), ('#E8C030', '#5A5E66'),
    ('Batgirl', 'Oracle\'s Edge', 'Bat of Gotham'), BAT_GADGETS[:5] + [A('acrobatic_flip', 'Acrobatic Flip', 'blink', 0, None, distance=12)],
    real=r'barbara gordon|cassandra cain|stephanie brown|kate kane|ryan wilder|betty kane', weapon='batarang', tags=BAT,
    era={'Prime Earth': dict(suit='#3A2A5A', cape=BLACK)})
sig('red_hood', r'^red hood$', 6, dict(outfit='super', suit='#2A2A30', jacket_over='#3A2A22', emblem='bat', emblem_color=RED, cowl='helmet',
                                       cowl_color='#C81A2A', lens='#F2F2F4'), ('#E02A2A', '#2A2A30'), ('Outlaw', 'All Caste', 'Lazarus Rage'),
    [A('dual_pistols', 'Dual Pistols', 'barrage', 0, None, count=8, spread=18, range=30), A('red_hood_kick', 'Brutal Kick', 'strike', 0, None, knockback=2.4),
     A('grenade', 'Grenade', 'area_burst', 1, None, explode=2), A('all_caste', 'All-Caste Blades', 'slash', 1, None, range=6),
     A('lazarus_rage', 'Lazarus Rage', 'self', 2, None, self_effects='strength:30:3,speed:30:1', heal=30)],
    real=r'jason todd', weapon='red_hood_pistols', tags=BAT)
sig('catwoman', r'^catwoman$', 5, dict(outfit='super', suit=BLACK, gloves=BLACK, boots=BLACK, cowl='full', cowl_color=BLACK, lens='#C8C8D0',
                                       hair=BLACK, style='bob'), ('#C8C8D0', '#1C1C22'), ('Cat Burglar', 'Queen of Gotham', 'Nine Lives'),
    [A('whip_crack', 'Whip Crack', 'pull', 0, None, radius=7), A('claw_swipe', 'Claw Swipe', 'slash', 0, None, range=4),
     A('cat_leap', 'Cat Leap', 'blink', 0, None, distance=14), A('nine_lives', 'Nine Lives', 'self', 1, None, heal=60)],
    real=r'selina kyle', weapon='catwoman_whip', tags=BAT)
sig('huntress', r'^huntress$', 5, dict(outfit='super', suit='#5A2A8A', cape='#5A2A8A', gloves=BLACK, boots=BLACK, emblem='circle', emblem_color=WHITE,
                                       cowl='domino', cowl_color='#5A2A8A', hair=BLACK, style='long'), ('#8A4AC8', '#1C1C22'),
    ('Huntress', 'Birds of Prey', 'Avenger'),
    [A('crossbow_bolt', 'Crossbow Bolt', 'projectile', 0, None, range=36), A('bolt_volley', 'Bolt Volley', 'barrage', 1, None, count=6),
     A('huntress_strike', 'Huntress Strike', 'strike', 0, None, chance=0.4, crit=2.0)], real=r'helena bertinelli|helena wayne', weapon='huntress_crossbow',
    tags=BAT)
sig('alfred', r'^alfred pennyworth$', 3, dict(outfit='suit', suit=BLACK, tie=BLACK, hair='#8A8A92', moustache='#8A8A92'), ('#C8C8D0', '#1C1C22'),
    ('Butler', 'Royal Marine', 'Agent A'), [A('shotgun', 'Shotgun Blast', 'cone', 0, None, range=7), A('first_aid', 'Field Medicine', 'self', 0, None, heal=40)],
    tags=BAT)
sig('commissioner_gordon', r'^commissioner gordon$|^jim gordon$', 3, dict(outfit='suit', suit='#5A4A3A', jacket_over='#8A7A5A', long_coat=True, hair='#C86A2A',
                                                                       moustache='#C86A2A', glasses=True), ('#C8A070', '#3A3A40'),
    ('Detective', 'Commissioner', 'Bat-Signal'), [A('service_pistol', 'Service Pistol', 'projectile', 0, None, range=32),
                                                  A('bat_signal', 'Bat-Signal', 'mark', 0, None, range=48, count=4)], tags=BAT)

# ============================================================================== Gotham's rogues
sig('joker', r'^joker$|^the joker$', 6, dict(outfit='suit', suit='#6A2A8A', tie=GREEN, shirt='#E8A020', clown=True, hair='#3AAA3A', style='short',
                                             jacket_over='#6A2A8A', long_coat=True), ('#3AE03A', '#8A2AB0'),
    ('Clown Prince of Crime', 'One Bad Day', 'Emperor Joker'),
    [A('joker_gas', 'Joker Venom', 'field', 0, None, effects='poison:6:1,nausea:6:0'), A('joy_buzzer', 'Joy Buzzer', 'strike', 0, None,
                                                                                           effects='slowness:3:2'),
     A('bang_gun', 'BANG! Flag Gun', 'projectile', 0, None, range=24), A('acid_flower', 'Acid Flower', 'cone', 0, None, range=5, effects='poison:4:1'),
     A('chattering_teeth', 'Chattering Teeth Bombs', 'barrage', 1, None, count=5, explode=1), A('crowbar', 'Crowbar', 'strike', 1, None, knockback=1.8),
     A('henchmen', 'Henchmen', 'summon', 1, None, entity='minecraft:pillager', count=3),
     A('killing_joke', 'The Killing Joke', 'area_burst', 2, None, radius=8, explode=3, ult=True)],
    forms=[F('emperor', 'Emperor {n}', 0.2, 'HA HA HA HA! The whole universe is the punchline!', dict(outfit='robe', robe='#6A2A8A', cowl='crown',
                                                                                                     cowl_color=GOLD, glow_eyes='#3AE03A'),
             mult=2.4, stage=2, boss=True)],
    faction='hostile', weapon='joker_crowbar', tags=GOTH)
sig('harley_quinn', r'^harley quinn$', 5, dict(outfit='super', suit=RED, legs=BLACK, gloves=BLACK, boots=BLACK, cowl='domino', cowl_color=BLACK,
                                               hair='#F0E8D0', style='ponytail', emblem='diamond', emblem_color=BLACK), ('#E01A2A', '#1C1C22'),
    ('Harlequin', 'Mad Love', 'Queen of Chaos'),
    [A('mallet_smash', 'Mallet Smash', 'strike', 0, None, knockback=3.4), A('bat_swing', 'Batter Up!', 'cone', 0, None, range=5, angle=140, knockback=2.6),
     A('pop_gun', 'Pop Gun', 'projectile', 0, None, range=28), A('cartwheel', 'Cartwheel', 'blink', 0, None, distance=10),
     A('hyena_pals', 'Bud and Lou', 'summon', 1, None, entity='minecraft:wolf', count=2), A('mallet_quake', 'Mallet Quake', 'slam', 2, None, radius=6)],
    faction='hostile', weapon='harley_mallet', real=r'harleen quinzel', tags=GOTH,
    era={'DC Extended Universe': dict(outfit='casual', top=WHITE, bottom='#E8E0F0', jacket_over='#C81A2A', hair='#F0E8D0')})
sig('poison_ivy', r'^poison ivy$', 6, dict(outfit='super', suit='#2E8A3A', skin='#A8D8A0', hair='#C83A1A', style='long', bare_legs=True),
    ('#3AE04A', '#C83A1A'), ('Eco-Terrorist', 'The Green', 'Avatar of the Green'),
    [A('vine_lash', 'Vine Lash', 'pull', 0, None, radius=8, effects='poison:4:0'), A('pheromone_kiss', 'Pheromone Kiss', 'swap', 0, None, range=12,
                                                                                    effects='nausea:6:0,weakness:6:1'),
     A('toxic_spores', 'Toxic Spores', 'field', 0, None, effects='poison:6:1'), A('strangling_vines', 'Strangling Vines', 'construct', 1, None,
                                                                                    shape='pillar', block='minecraft:oak_leaves', freeze_seconds=4),
     A('plant_monster', 'Giant Venus Flytrap', 'summon', 1, None, entity='minecraft:creaking', count=1),
     A('the_green', 'Wrath of the Green', 'domain', 2, None, radius=12, effects='poison:8:2', ult=True)],
    faction='hostile', real=r'pamela isley', tags=GOTH)
sig('mister_freeze', r'^mister freeze$|^mr\. freeze$', 6, dict(outfit='armor', suit='#9AC8E0', accent='#3A6A9A', core='#C8F0FF', cowl='helmet',
                                                                cowl_color='#C8E8F8', lens='#E02020', skin='#D8E8F0', style='bald'), ('#9AE0FF', '#3A6A9A'),
    ('Cryo Criminal', 'Absolute Zero', 'Cold Heart'),
    [A('freeze_ray', 'Freeze Ray', 'beam', 0, None, range=36, freeze_seconds=5), A('ice_grenade', 'Ice Grenade', 'construct', 0, None, shape='spikes',
                                                                                    block='minecraft:packed_ice', freeze_seconds=5),
     A('frozen_fist', 'Frozen Fist', 'strike', 0, None, freeze_seconds=3), A('ice_armor', 'Cryo Armor', 'infinity', 1, None, duration=140, absorption=30),
     A('absolute_zero', 'Absolute Zero', 'domain', 2, None, radius=12, freeze_seconds=8, ult=True)],
    faction='hostile', weapon='freeze_gun', real=r'victor fries', tags=GOTH)
sig('bane', r'^bane$', 7, dict(outfit='bare', skin='#B88A6A', bottom=BLACK, cowl='full', cowl_color=BLACK, lens='#F2F2F4', veins='#2AE04A'),
    ('#2AE04A', '#1C1C22'), ('The Man Who Broke the Bat', 'Venom', 'Venom Overdose'),
    [A('backbreaker', 'Backbreaker', 'slam', 0, None, radius=4), A('bane_punch', 'Venom Punch', 'strike', 0, None, knockback=3.0),
     A('venom_surge', 'Venom Surge', 'self', 1, None, self_effects='strength:30:3,resistance:30:1', heal=30),
     A('bull_charge', 'Bull Charge', 'dash', 1, None, distance=14, knockback=3.4)],
    faction='hostile', tags=GOTH,
    forms=[F('venom', '{n} (Venom Overdose)', 0.4, 'I will break you!', dict(veins='#3AFF3A', skin='#A87A5A'), mult=1.9, stage=1, scale=1.5, boss=True)])
sig('scarecrow', r'^scarecrow$', 4, dict(outfit='robe', robe='#8A6A3A', cowl='hood', cowl_color='#8A6A3A', glow_eyes='#F0C030', stitch=True),
    ('#F0A030', '#5A3A1A'), ('Master of Fear', 'Fear Toxin', 'Nightmare'),
    [A('fear_toxin', 'Fear Toxin', 'field', 0, None, effects='weakness:6:1,slowness:4:1,nausea:6:0,blindness:3:0'),
     A('scythe_slash', 'Scythe Slash', 'slash', 0, None, range=5), A('nightmare', 'Living Nightmare', 'swap', 1, None, range=20,
                                                                    effects='nausea:8:0,blindness:4:0'),
     A('fear_storm', 'Fear Storm', 'domain', 2, None, radius=12, effects='weakness:8:2,nausea:8:0')],
    faction='hostile', real=r'jonathan crane', tags=GOTH, weapon='scarecrow_scythe')
sig('two_face', r'^two-face$', 4, dict(outfit='suit', suit=WHITE, tie=BLACK, shirt=BLACK, hair='#3A2A1A'), ('#C8C8C8', '#1C1C22'),
    ('District Attorney', 'Heads or Tails', 'Harvey'),
    [A('coin_toss', 'Coin Toss', 'mark', 0, None, range=30, effects='unluck:10:2'), A('dual_revolvers', 'Dual Revolvers', 'barrage', 0, None, count=6),
     A('tommy_gun', 'Tommy Gun', 'barrage', 1, None, count=12, spread=30)], faction='hostile', real=r'harvey dent', tags=GOTH)
sig('penguin', r'^penguin$|^the penguin$', 3, dict(outfit='suit', suit=BLACK, tie=BLACK, hair=BLACK, long_nose=True), ('#C8C8D0', '#1C1C22'),
    ('Mob Boss', 'Iceberg Lounge', 'King of Gotham'),
    [A('umbrella_gun', 'Umbrella Gun', 'projectile', 0, None, range=28), A('umbrella_gas', 'Umbrella Gas', 'field', 0, None, effects='poison:4:0'),
     A('penguin_goons', 'Goons', 'summon', 1, None, entity='minecraft:pillager', count=3)], faction='hostile', real=r'oswald cobblepot', tags=GOTH)
sig('riddler', r'^riddler$|^the riddler$', 3, dict(outfit='super', suit=GREEN, emblem='question', emblem_color='#1C1C22', cowl='domino', cowl_color='#6A2A8A',
                                                   hair='#C86A2A'), ('#3AE03A', '#6A2A8A'), ('Puzzler', 'Riddle Me This', 'Enigma'),
    [A('question_cane', 'Question Cane', 'strike', 0, None, effects='slowness:2:1'), A('riddle_trap', 'Riddle Trap', 'freeze_frame', 0, None, range=14),
     A('death_trap', 'Death Trap', 'area_burst', 1, None, explode=2)], faction='hostile', real=r'edward nygma|edward nashton', tags=GOTH)
sig('killer_croc', r'^killer croc$', 6, dict(outfit='bare', skin='#4A7A3A', bottom='#5A4A3A', glow_eyes='#F0E040', cracks='#3A5A2A'), ('#5AE05A', '#3A5A2A'),
    ('Reptilian Brute', 'Sewer King', 'Apex Predator'),
    [A('croc_bite', 'Croc Bite', 'strike', 0, None, lifesteal=0.3), A('tail_sweep', 'Tail Sweep', 'cone', 0, None, angle=200),
     A('death_roll', 'Death Roll', 'vortex', 1, None, radius=4)], faction='hostile', real=r'waylon jones', tags=GOTH, scale=1.4)
sig('ras_al_ghul', r"^ra's al ghul$", 6, dict(outfit='robe', robe='#2E5A3A', hair='#8A8A92', beard='#8A8A92', jacket_over='#2E5A3A', long_coat=True),
    ('#3AE07A', '#E8C030'), ('The Demon\'s Head', 'Lazarus Pit', 'Immortal'),
    [A('demon_blade', 'Demon\'s Blade', 'slash', 0, None), A('league_of_assassins', 'League of Assassins', 'summon', 0, None, entity='minecraft:vindicator',
                                                                                                         count=3),
     A('lazarus_pit', 'Lazarus Pit', 'self', 1, None, heal=100, self_effects='regeneration:20:2')], faction='hostile', weapon='demons_head_sword',
    tags=GOTH)
sig('deathstroke', r'^deathstroke$', 7, dict(outfit='super', suit='#2A2A40', accent='#D86A1A', cowl='full', cowl_color='#D86A1A', lens='#1C1C22',
                                             gloves='#2A2A40', boots='#2A2A40', belt='#5A4A3A', emblem='stripe', emblem_color='#5A4A3A'),
    ('#F08A2A', '#2A2A40'), ('Terminator', 'Enhanced Mercenary', 'The Deadliest'),
    [A('katana_slash', 'Katana Slash', 'slash', 0, None), A('rifle_shot', 'Sniper Shot', 'beam', 0, None, range=56, width=0.5),
     A('combat_reflexes', 'Tactical Precognition', 'codegeass:future_sight', 0, None, duration=240, dodges=3),
     A('blade_flurry', 'Blade Flurry', 'barrage', 1, None, count=8, range=6), A('grenade_volley', 'Grenade Volley', 'barrage', 1, None, count=5, explode=1),
     A('terminator', 'The Terminator', 'dash', 2, None, distance=16, knockback=3, ult=True)],
    faction='hostile', weapon='deathstroke_sword', real=r'slade wilson|rose wilson', tags=TT)

# ============================================================================== Wonder Woman and the Amazons
WW_SUIT = dict(outfit='super', suit=RED, legs=BLUE, belt=GOLD, boots=RED, emblem='W', emblem_color=GOLD, cowl='tiara', cowl_color=GOLD, hair=BLACK,
               style='long', sleeveless=True, gloves='#C8CCD4', glove_len=8, bare_legs=True, eyes='#3A6AD0')
sig('wonder_woman', r'^wonder woman$|^wonder girl$', 9, WW_SUIT, ('#E8C030', '#E01A2A'), ('Princess of Themyscira', 'Champion of the Gods', 'Goddess of Truth'),
    AMAZON + [A('sword_of_athena', 'Sword of Athena', 'slash', 0, None, range=6), A('shield_bash', 'Shield Bash', 'repulse', 0, None, radius=3,
                                                                                    knockback=3),
              A('wonder_flight', 'Flight', 'dash', 0, None, distance=18), A('zeus_lightning', 'Zeus\' Lightning', 'eruption', 2, None, range=32,
                                                                            radius=5, effects='slowness:3:2')],
    forms=[F('goddess', '{n} (Goddess of Truth)', 0.25, 'By the Gods... I will not yield!', dict(outfit='armor', suit=GOLD, accent='#C81A2A',
                                                                                              cowl='wings', cowl_color=GOLD, glow_eyes='#FFF0A0'),
             mult=2.2, stage=2, boss=True)],
    real=r'diana|donna troy|cassie sandsmark|yara flor|hippolyta|nubia|artemis|trinity', weapon='sword_of_athena', tags=JL, race='amazon',
    era={'DC Extended Universe': dict(suit='#8E1A1A', legs='#2A2A5A', belt=GOLD, gloves='#C8A060'),
         'Earth-Two': dict(legs='#2A4AB0', emblem='eagle'), 'Earth-One': dict(emblem='eagle'),
         'Prime Earth': dict(suit='#A01A22', legs='#1E2A6A')})
sig('cheetah', r'^cheetah$', 7, dict(outfit='bare', skin='#E8A040', bottom='#E8A040', hair='#E8A040', cracks='#3A2A1A', glow_eyes='#F0E040'),
    ('#F0B030', '#3A2A1A'), ('Cursed Hunter', 'Urzkartaga\'s Chosen', 'Apex Predator'),
    [A('cheetah_claws', 'Cheetah Claws', 'slash', 0, None, range=4.5), A('pounce', 'Pounce', 'dash', 0, None, distance=16),
     A('frenzy', 'Feral Frenzy', 'barrage', 1, None, count=10, range=6), A('blood_hunt', 'Blood Hunt', 'mark', 1, None, range=40)],
    faction='hostile', real=r'barbara (ann )?minerva|priscilla rich|deborah domaine|sebastian ballesteros', tags=('dc/wonder_villains',))
sig('ares', r'^ares$', 9, dict(outfit='armor', suit='#3A3A40', accent='#8E1A1A', cowl='helmet', cowl_color='#3A3A40', glow_eyes='#FF4A2A'),
    ('#FF4A2A', '#3A3A40'), ('God of War', 'Bloodlust', 'Lord of War'),
    [A('war_axe', 'War Axe', 'cone', 0, None, range=6, angle=150), A('incite_war', 'Incite War', 'field', 1, None, effects='strength:6:1,nausea:6:0'),
     A('war_god', 'Avatar of War', 'self', 2, None, self_effects='strength:30:3,resistance:30:2', heal=40)], faction='hostile', weapon='ares_axe',
    race='olympian', scale=1.5)

# ============================================================================== the Flash family
FLASH_SUIT = dict(outfit='speed', suit='#C81A1A', boots=GOLD, boot_len=9, emblem='lightning', emblem_color=GOLD, emblem_bg=WHITE, cowl='flash',
                  cowl_color='#C81A1A', hair='#E8D27A', belt=GOLD)
sig('flash', r'^(?:the )?flash$|^kid flash$|^impulse$|^jesse quick$', 8, FLASH_SUIT, ('#F8D020', '#E02020'), ('Fastest Man Alive', 'Speed Force', 'Infinite Mass'),
    [A('speed_force_dash', 'Super Speed', 'dash', 0, None, distance=22, knockback=2.0), A('speed_punches', 'Thousand-Punch Rush', 'barrage', 0, None,
                                                                                         count=14, spread=26, range=10),
     A('speed_vortex', 'Speed Force Vortex', 'vortex', 0, None, radius=6), A('lightning_throw', 'Lightning Throw', 'projectile', 1, None, range=36,
                                                                               effects='slowness:3:2'),
     A('phase', 'Vibrational Phasing', 'self', 1, None, self_effects='invisibility:6:0,resistance:6:4'),
     A('time_run', 'Time Run', 'freeze_frame', 1, None, range=18, duration=60, freeze_seconds=4),
     A('infinite_mass_punch', 'Infinite Mass Punch', 'repulse', 2, None, radius=6, knockback=6, ult=True)],
    forms=[F('speed_force', '{n} (Speed Force)', 0.3, 'I am the Speed Force!', dict(lightning_aura='#FFF6A0', glow_eyes='#FFF6A0'), mult=2.0, stage=2,
             boss=True)],
    real=r'barry allen|wally west|jay garrick|bart allen|jesse chambers|avery ho|irey west|jai west|max mercury', tags=JL,
    era={'Earth-Two': dict(outfit='casual', top='#C81A1A', bottom=BLUE, emblem='lightning', emblem_color=GOLD, cowl='wings', cowl_color='#8A8A92'),
         'Arrowverse': dict(suit='#8E1414', emblem_bg='#8E1414'), 'DC Extended Universe': dict(outfit='armor', suit='#8E1414', accent='#5A5A62')})
sig('reverse_flash', r'^reverse-flash$|^professor zoom$|^zoom$|^black flash$|^savitar$|^godspeed$', 8,
    dict(FLASH_SUIT, suit=GOLD, boots='#C81A1A', emblem_color='#C81A1A', emblem_bg=BLACK, cowl_color=GOLD, belt='#C81A1A', glow_eyes='#E02020'),
    ('#E02020', '#F8D020'), ('Negative Speed Force', 'Professor Zoom', 'Reverse-Flash'),
    [A('speed_force_dash', 'Negative Speed Force Dash', 'dash', 0, None, distance=22, knockback=2.2),
     A('vibrating_hand', 'Vibrating Hand', 'strike', 0, None, chance=0.5, crit=2.6, effects='wither:3:1'),
     A('red_lightning', 'Red Lightning', 'projectile', 0, None, range=36, effects='slowness:3:2'),
     A('speed_punches', 'Thousand-Punch Rush', 'barrage', 1, None, count=14), A('time_remnant', 'Time Remnant', 'summon', 1, None, count=1),
     A('negative_vortex', 'Negative Speed Vortex', 'vortex', 2, None, radius=7, ult=True)],
    faction='hostile', real=r'eobard thawne|hunter zolomon|daniel west|august heart', tags=ROGUE)
sig('captain_cold', r'^captain cold$', 5, dict(outfit='casual', top='#9AC8E0', bottom='#3A5A7A', jacket_over='#3A5A7A', cowl='visor', cowl_color='#C8E8F8',
                                               hair='#5A3A22'), ('#9AE0FF', '#3A5A7A'), ('Rogue', 'Leader of the Rogues', 'Cold Vengeance'),
    [A('cold_gun', 'Cold Gun', 'beam', 0, None, range=34, freeze_seconds=4), A('ice_wall', 'Ice Wall', 'construct', 0, None, shape='wall',
                                                                                  block='minecraft:packed_ice'),
     A('absolute_zero_blast', 'Absolute Zero Blast', 'cone', 1, None, range=10, freeze_seconds=6)], faction='hostile', weapon='cold_gun',
    real=r'leonard snart|lisa snart', tags=ROGUE)
sig('heat_wave', r'^heat wave$', 5, dict(outfit='military', suit='#C86A1A', vest='#5A4A3A', cowl='visor', cowl_color='#3A3A40'), ('#FF8A2A', '#5A4A3A'),
    ('Rogue', 'Pyromaniac', 'Inferno'), [A('heat_gun', 'Heat Gun', 'eruption', 0, None, range=24, fire_seconds=6),
                                         A('flame_wall', 'Flame Wall', 'cone', 0, None, range=8, fire_seconds=6),
                                         A('inferno', 'Inferno', 'vortex', 1, None, radius=6, fire_seconds=6)],
    faction='hostile', weapon='heat_gun', real=r'mick rory', tags=ROGUE)
sig('captain_boomerang', r'^captain boomerang$', 4, dict(outfit='casual', top='#2A4A8A', bottom='#2A4A8A', jacket_over='#5A3A22', hair='#E8D27A'),
    ('#E8C030', '#2A4A8A'), ('Rogue', 'Boomerang Arsenal', 'Digger'),
    [A('boomerang', 'Boomerang', 'projectile', 0, None, range=30), A('exploding_boomerang', 'Exploding Boomerang', 'area_burst', 0, None, explode=2),
     A('boomerang_storm', 'Boomerang Storm', 'barrage', 1, None, count=8)], faction='hostile', weapon='boomerang', real=r'george harkness|owen mercer',
    tags=ROGUE)
sig('mirror_master', r'^mirror master$', 4, dict(outfit='super', suit='#3A8AA0', emblem='circle', emblem_color='#C8E8F8', cowl='visor', cowl_color='#C8E8F8'),
    ('#C8F0FF', '#3A8AA0'), ('Rogue', 'Mirror World', 'Master of Mirrors'),
    [A('mirror_jump', 'Mirror Jump', 'blink', 0, None, distance=18), A('mirror_clones', 'Mirror Images', 'swap', 0, None, range=18, effects='blindness:3:0'),
     A('mirror_prison', 'Mirror Prison', 'freeze_frame', 1, None, range=16, duration=60)], faction='hostile', real=r'sam scudder|evan mcculloch',
    tags=ROGUE)
sig('gorilla_grodd', r'^gorilla grodd$|^grodd$', 8, dict(outfit='creature', fur='#5A5048', hair='#5A5048', glow_eyes='#E0F040'), ('#A0FF60', '#5A5048'),
    ('Super-Gorilla', 'Telepathic Tyrant', 'King of Gorilla City'),
    [A('ape_smash', 'Gorilla Smash', 'strike', 0, None, knockback=3.0), A('mind_control', 'Telepathic Domination', 'swap', 0, None, range=20,
                                                                          effects='nausea:6:0,slowness:4:2'),
     A('mind_blast', 'Mind Blast', 'freeze_frame', 1, None, range=16, duration=50), A('gorilla_army', 'Gorilla Army', 'summon', 1, None,
                                                                                      entity='minecraft:ravager', count=1),
     A('psionic_storm', 'Psionic Storm', 'domain', 2, None, radius=12, effects='nausea:8:0,weakness:8:2')],
    faction='hostile', scale=1.4, tags=ROGUE)

# ============================================================================== the Lantern Corps (corps kits come from powers.CORPS)
GL_SUIT = dict(outfit='lantern', suit=GREEN, accent=BLACK, gloves=WHITE, emblem='lantern', emblem_color=WHITE, emblem_bg=BLACK, cowl='domino',
               cowl_color=GREEN, ring='#2EE85A', hair='#5A3A22', lantern_eyes=None)
sig('green_lantern', r'^green lantern$', 8, GL_SUIT, ('#2EE85A', '#1C1C22'), ('Ring Bearer', 'Honor Guard', 'Greatest Green Lantern'), [
    A('green_lantern_oath', "In Brightest Day...", 'self', 1, None, self_effects='strength:20:1,resistance:20:1', heal=30)],
    forms=[F('parallax', 'Parallax ({n})', 0.25, 'In brightest day... in blackest night... I am Parallax!',
             dict(suit='#F8D820', accent='#1C1C22', emblem_color='#F8D820', emblem_bg='#1C1C22', glow_eyes='#F8D820', hair='#E8E4D8',
                  cape='#1C1C22', ring='#F8D820'), mult=2.3, stage=2, boss=True)],
    real=r'hal jordan|kyle rayner|john stewart|guy gardner|jessica cruz|simon baz|alan scott|sojourner mullein|jo mullein|tai pham|keli quintela',
    tags=JL + LANT, era={'Earth-Two': dict(outfit='super', suit=RED, legs=GREEN, cape='#6A2A8A', emblem='lantern', emblem_color=GOLD, cowl='domino')})
sig('sinestro', r'^sinestro$', 8, dict(GL_SUIT, suit='#F8D820', cowl=None, ring='#F8D820', skin='#C84A8A', hair=BLACK, moustache=BLACK, emblem_color='#F8D820'),
    ('#F8D820', '#1C1C22'), ('Fear Bringer', 'Sinestro Corps', 'Parallax Host'), [
        A('fear_construct', 'Fear Construct', 'field', 1, None, effects='weakness:6:1,slowness:4:1,nausea:5:0')],
    faction='hostile', real=r'thaal sinestro', tags=LANT,
    forms=[F('parallax_host', '{n} (Host of Parallax)', 0.25, 'Fear me!', dict(glow_eyes='#F8D820', veins='#F8D820'), mult=2.2, stage=2, boss=True)])
sig('atrocitus', r'^atrocitus$', 8, dict(outfit='bare', skin='#C83A2A', bottom='#5A1A1A', emblem='lantern', emblem_color='#1C1C22', glow_eyes='#FF2A1A',
                                          cracks='#5A0A0A', ring='#E01A1A'), ('#E01A1A', '#5A0A0A'), ('Butcher', 'Red Lantern', 'Rage Incarnate'), [],
    faction='hostile', tags=LANT, scale=1.3)
sig('larfleeze', r'^larfleeze$|^agent orange$', 8, dict(outfit='creature', fur='#E07A2A', hair='#E07A2A', glow_eyes='#FFD090', ring='#F07A10'),
    ('#F07A10', '#5A3A1A'), ('Avarice', 'Orange Lantern', 'Ophidian'), [], faction='hostile', tags=LANT)
sig('saint_walker', r'^saint walker$', 7, dict(outfit='lantern', suit='#2A7AF0', accent='#C8C8D0', skin='#3A8AC8', hair='#E8E4D8', ring='#2A7AF0',
                                               emblem='lantern', emblem_color='#B0D8FF'), ('#2A7AF0', '#B0D8FF'), ('Blue Lantern', 'Hope', 'Saint'), [], tags=LANT)
sig('nekron', r'^nekron$', 10, dict(outfit='robe', robe='#101014', skin='#E8E4D8', cowl='skull', cowl_color='#E8E4D8', glow_eyes='#F2F2F4',
                                    veins='#5A5A6A'), ('#101014', '#7A7A8A'), ('Lord of the Unliving', 'Blackest Night', 'Death Incarnate'),
    [A('scythe_of_death', 'Scythe of Death', 'slash', 0, None, range=7, effects='wither:4:2'),
     A('black_rings', 'Black Rings', 'summon', 0, None, entity='minecraft:zombie', count=5),
     A('blackest_night', 'Blackest Night', 'domain', 2, None, radius=16, effects='wither:6:2,blindness:4:0', ult=True)],
    faction='hostile', race='demon', scale=1.4, weapon='nekron_scythe')
sig('star_sapphire', r'^star sapphire$', 7, dict(outfit='super', suit='#C83AB8', emblem='diamond', emblem_color='#FFB0F0', cowl='tiara',
                                                 cowl_color='#C83AB8', hair='#5A3A22', style='long', bare_legs=True, ring='#C83AB8'),
    ('#C83AB8', '#FFB0F0'), ('Zamaron Chosen', 'Violet Light', 'Queen of Love'), [], real=r'carol ferris', tags=LANT)
sig('mogo', r'^mogo$', 9, dict(outfit='bare', skin='#3A8A3A', bottom='#2A6A2A', emblem='lantern', emblem_color=WHITE), ('#2EE85A', '#1C1C22'),
    ('Living Planet', 'Corps Beacon', 'Mogo Doesn\'t Socialize'), [A('planetary_quake', 'Planetary Quake', 'slam', 1, None, radius=10)], tags=LANT,
    scale=3.0)

# ============================================================================== Aquaman, Martian Manhunter, Cyborg, Shazam, Hawks
sig('aquaman', r'^aquaman$|^aqualad$|^aquagirl$|^aquawoman$', 8, dict(outfit='super', suit='#E8A020', legs=GREEN, gloves=GREEN, glove_len=8, belt=GOLD,
                                                                   buckle=GOLD, emblem='circle', emblem_color=GOLD, emblem_bg='#E8A020',
                                                                   hair='#E8C860'), ('#2AC8C0', '#E8A020'), ('King of the Seven Seas', 'Trident of Neptune', 'Ocean Master'),
    ATLANTEAN + [A('trident_thrust', 'Trident Thrust', 'strike', 0, None, range=6, knockback=2.4),
                 A('telepathic_call', 'Marine Telepathy', 'summon', 0, None, entity='minecraft:dolphin', count=3),
                 A('kraken', 'Summon the Kraken', 'summon', 2, None, entity='minecraft:elder_guardian', count=1, ult=True),
                 A('trident_storm', 'Trident Storm', 'eruption', 2, None, range=30, radius=6, effects='slowness:3:2')],
    forms=[F('king', '{n} (King of Atlantis)', 0.3, 'I am the King of Atlantis!', dict(outfit='armor', suit='#D8A830', accent='#2A8A80', cowl='crown',
                                                                                        cowl_color=GOLD), mult=2.0, stage=2, boss=True)],
    real=r'arthur curry|orin|jackson hyde|kaldur|mera|tula|andy curry|garth', weapon='trident_of_neptune', tags=JL, race='atlantean',
    era={'DC Extended Universe': dict(outfit='armor', suit='#D8A830', accent='#2A6A4A', hair='#3A2A1A', beard='#3A2A1A'),
         'Prime Earth': dict(hair='#E8C860')})
sig('black_manta', r'^black manta$', 7, dict(outfit='super', suit=BLACK, cowl='helmet', cowl_color=BLACK, lens='#E01A1A', belt='#C8C8D0',
                                             emblem='diamond', emblem_color='#C81A2A'), ('#E01A1A', '#1C1C22'), ('Pirate of the Deep', 'Manta Suit', 'Devil of the Deep'),
    [A('optic_beams', 'Optic Beams', 'beam', 0, None, range=36, fire_seconds=3), A('manta_blades', 'Manta Blades', 'slash', 0, None),
     A('harpoon', 'Harpoon', 'pull', 0, None, radius=8), A('manta_barrage', 'Optic Barrage', 'barrage', 1, None, count=8),
     A('deep_strike', 'Strike from the Deep', 'dash', 2, None, distance=18, knockback=3)], faction='hostile', real=r'david hyde', tags=('dc/aquaman_villains',))
sig('ocean_master', r'^ocean master$', 7, dict(outfit='super', suit='#2A8A40', cape='#6A2A8A', cowl='helmet', cowl_color='#2A8A40', lens='#F2F2F4',
                                               emblem='scarab', emblem_color=GOLD), ('#2AC8C0', '#6A2A8A'), ('Exiled Prince', 'Trident of Poseidon', 'Ocean Master'),
    ATLANTEAN + [A('trident_bolt', 'Trident Bolt', 'projectile', 0, None, range=32, effects='slowness:3:1')], faction='hostile', race='atlantean',
    real=r'orm marius|orm curry', weapon='ocean_master_trident')
sig('martian_manhunter', r'^martian manhunter$|^j\'onn j\'onzz$|^miss martian$', 9, dict(outfit='super', suit='#2E8A3A', skin='#3A9A4A', cape='#2A4AB0',
                                                                                    emblem='stripe', emblem_color='#C81A2A', style='bald',
                                                                                    glow_eyes='#E01A1A', boots='#2A4AB0'),
    ('#E01A1A', '#3AE05A'), ('Manhunter from Mars', 'Shapeshifter', 'Last Son of Mars'), MARTIAN + [
        A('martian_strength', 'Martian Strength', 'strike', 0, None, knockback=3.0), A('martian_flight', 'Flight', 'dash', 0, None, distance=18)],
    forms=[F('white', '{n} (White Martian Rage)', 0.3, 'You have awakened the beast...', dict(skin='#E8E4D8', suit='#E8E4D8', glow_eyes='#F0F040',
                                                                                             spikes='#C8C8C0'), mult=2.0, stage=2, scale=1.5, boss=True)],
    real=r"j'onn j'onzz|m'gann m'orzz", tags=JL, race='martian')
sig('cyborg', r'^cyborg$', 7, dict(outfit='armor', suit='#A8AEB6', accent='#3A3E46', core='#E02020', skin='#6A4A3A', glow_eyes='#E02020', style='bald'),
    ('#E02020', '#A8AEB6'), ('Cybernetic Hero', 'Mother Box Fusion', 'Cyborg Superman'),
    [A('sonic_cannon', 'Sonic Cannon', 'beam', 0, None, range=40), A('boom_tube', 'Boom Tube', 'blink', 0, None, distance=28),
     A('techno_hack', 'Technopathy', 'freeze_frame', 0, None, range=18, duration=60), A('missile_barrage', 'Missile Barrage', 'barrage', 1, None,
                                                                                        count=10, explode=1),
     A('cyber_shield', 'Cyber Shield', 'infinity', 1, None, duration=140, absorption=28), A('booyah', 'BOOYAH!', 'area_burst', 2, None, radius=7,
                                                                                            explode=3, ult=True)],
    real=r'victor stone', tags=JL + TT)
sig('shazam', r'^shazam$|^captain marvel$|^mary marvel$|^captain marvel jr\.?$|^lady shazam$', 9,
    dict(outfit='super', suit='#C81A2A', cape=WHITE, cape_lining=GOLD, belt=GOLD, boots=GOLD, gloves=GOLD, emblem='lightning', emblem_color=GOLD,
         hair=BLACK), ('#F8D820', '#E01A2A'), ('Champion of Magic', 'Power of the Gods', 'Champion of Eternity'), SHAZAM,
    real=r'billy batson|mary bromfield|freddy freeman|mary batson|darla dudley|eugene choi|pedro pena', tags=JL, race='human')
sig('black_adam', r'^black adam$', 9, dict(outfit='super', suit=BLACK, cape=BLACK, cape_lining=GOLD, belt=GOLD, boots=GOLD, gloves=GOLD, emblem='lightning',
                                            emblem_color=GOLD, hair=BLACK, skin='#B08060'), ('#F8D820', '#1C1C22'), ('Champion of Kahndaq', 'Power of the Gods', 'Teth-Adam'),
    SHAZAM[:6] + [A('kahndaq_lightning', 'Lightning of Kahndaq', 'eruption', 1, None, range=30, radius=5, effects='slowness:3:2'),
                  A('adam_rage', 'Rage of Teth-Adam', 'slam', 2, None, radius=8, ult=True)],
    faction='hostile', real=r'teth-?adam', tags=('dc/jsa',))
sig('hawkman', r'^hawkman$|^hawkgirl$|^hawkwoman$', 7, dict(outfit='super', suit='#2E7A3A', legs='#2E7A3A', belt=GOLD, boots='#E8C030', cowl='wings',
                                                            cowl_color='#E8A020', wings_back='#8A6A3A', hair='#C86A2A', skin='#C8A070',
                                                            emblem='hawk', emblem_color=GOLD), ('#E8C030', '#2E7A3A'), ('Winged Warrior', 'Nth Metal', 'Reborn Champion'),
    THANAGARIAN + [A('mace_barrage', 'Mace Barrage', 'barrage', 1, None, count=6, range=6), A('reincarnation', 'Eternal Reincarnation', 'self', 2, None,
                                                                                                heal=100, self_effects='regeneration:20:2')],
    real=r'carter hall|katar hol|shiera|kendra saunders|shayera|khufu|chay-ara', weapon='nth_metal_mace', tags=JL + ('dc/jsa',), race='thanagarian')
sig('starfire', r'^starfire$', 8, dict(outfit='super', suit='#7A2AB0', skin='#E8A040', hair='#C83A1A', style='long', glow_eyes='#2AE05A', bare_legs=True,
                                       boots='#7A2AB0', boot_len=5, sleeveless=True), ('#5AF060', '#E8A040'), ('Princess of Tamaran', 'Starbolts', 'X\'Hal\'s Chosen'),
    TAMARANEAN + [A('flight_dash', 'Flight', 'dash', 0, None, distance=18), A('tamaranean_strength', 'Tamaranean Strength', 'strike', 0, None,
                                                                                knockback=2.4)],
    real=r"koriand'r", tags=TT, race='tamaranean')
sig('raven', r'^raven$', 8, dict(outfit='robe', robe='#2A2A6A', cowl='hood', cowl_color='#2A2A6A', skin='#C8C0D8', hair='#5A3A9A', glow_eyes='#F2F2F4'),
    ('#C060FF', '#2A2A6A'), ('Daughter of Trigon', 'Soul-Self', 'Trigon\'s Heir'),
    [A('azarath', 'Azarath Metrion Zinthos!', 'beam', 0, None, range=36), A('soul_self', 'Soul-Self', 'dash', 0, None, distance=18),
     A('dark_shield', 'Dark Shield', 'infinity', 0, None, duration=120, absorption=24), A('soul_snare', 'Soul Snare', 'pull', 1, None, radius=8,
                                                                                         lifesteal=0.4),
     A('empathic_heal', 'Empathic Healing', 'self', 1, None, heal=60), A('dark_raven', 'Dark Raven', 'domain', 2, None, radius=12, ult=True)],
    forms=[F('trigon', '{n} (Daughter of Trigon)', 0.25, 'Sorry... I am the gem.', dict(robe='#8E1A1A', cowl_color='#8E1A1A', glow_eyes='#FF2A1A',
                                                                                         skin='#C83A2A'), mult=2.2, stage=2, boss=True)],
    real=r'rachel roth', tags=TT, race='demon')
sig('beast_boy', r'^beast boy$|^changeling$', 6, dict(outfit='super', suit='#6A2A8A', legs=BLACK, skin='#4AB84A', hair='#3A8A3A', emblem='circle',
                                                     emblem_color=BLACK), ('#5AE05A', '#6A2A8A'), ('Shapeshifter', 'Animal Kingdom', 'The Red'),
    [A('tiger_pounce', 'Tiger Pounce', 'dash', 0, None, distance=14), A('gorilla_smash', 'Gorilla Smash', 'strike', 0, None, knockback=3.0),
     A('pterodactyl_dive', 'Pterodactyl Dive', 'dash', 1, None, distance=18), A('elephant_stomp', 'Elephant Stomp', 'slam', 1, None, radius=6),
     A('t_rex', 'T-Rex Rampage', 'repulse', 2, None, radius=6, knockback=4.5, ult=True)], real=r'garfield logan', tags=TT,
    forms=[F('beast', '{n} (Beast Form)', 0.35, 'GRRRAAAH!', {}, mult=1.8, stage=2, rig=('hound', ('#4AB84A', '#2A6A2A')), boss=True)])
sig('trigon', r'^trigon$', 10, dict(outfit='bare', skin='#C83A2A', bottom=BLACK, cowl='horns', cowl_color='#E8E4D8', glow_eyes='#F0E040', cracks='#5A0A0A'),
    ('#FF2A1A', '#5A0A0A'), ('Demon Lord', 'Conqueror of Worlds', 'Trigon the Terrible'), DEMON + [
        A('trigon_eyes', 'Four Eyes of Trigon', 'beam', 0, None, range=48, fire_seconds=6), A('hell_on_earth', 'Hell on Earth', 'domain', 2, None, radius=16,
                                                                                                 fire_seconds=8, ult=True)],
    faction='hostile', race='demon', scale=2.6)

# ============================================================================== magic
sig('zatanna', r'^zatanna$', 7, dict(outfit='suit', suit=BLACK, tie=BLACK, hair=BLACK, style='long', bare_legs=True, cowl=None, jacket_over='#1C1C22'),
    ('#C060FF', '#1C1C22'), ('Mistress of Magic', 'Backwards Spells', 'Homo Magi'),
    [A('ekovan', 'Ekovan Kcab!', 'repulse', 0, None, radius=5, knockback=3.4), A('tsalb', 'Tsalb!', 'beam', 0, None, range=34),
     A('peels', 'Peels!', 'freeze_frame', 0, None, range=16, duration=60), A('dleihs', 'Dleihs!', 'infinity', 1, None, duration=140, absorption=28),
     A('tropelet', 'Tropelet!', 'blink', 1, None, distance=24), A('tluafed', 'Tluafed Lla!', 'domain', 2, None, radius=12, ult=True)],
    real=r'zatanna zatara', tags=JL + ('dc/magic',), weapon='zatanna_wand')
sig('john_constantine', r'^(?:john )?constantine$|^hellblazer$', 6, dict(outfit='suit', suit='#3A3A40', tie='#8E1A1A', shirt=WHITE, jacket_over='#B8A070',
                                                                         long_coat=True, hair='#E8C860'), ('#F0C030', '#B8A070'),
    ('Hellblazer', 'Occult Detective', 'Master of the Dark Arts'),
    [A('shield_ward', 'Shield Ward', 'infinity', 0, None, duration=120, absorption=20), A('exorcism', 'Exorcism', 'area_burst', 0, None, radius=5),
     A('demon_summon', 'Summon a Demon', 'summon', 1, None, entity='minecraft:blaze', count=2), A('hellfire', 'Hellfire', 'eruption', 1, None, range=24,
                                                                                                fire_seconds=6),
     A('banishment', 'Banishment', 'domain', 2, None, radius=12, ult=True)], real=r'john constantine', tags=('dc/magic',))
sig('doctor_fate', r'^doctor fate$|^dr\. fate$', 9, dict(outfit='super', suit='#2A4AB0', cape=GOLD, gloves=GOLD, boots=GOLD, emblem='circle',
                                                        emblem_color=GOLD, cowl='helmet', cowl_color=GOLD, lens='#1C1C22'), ('#F8D820', '#2A4AB0'),
    ('Lord of Order', 'Helmet of Nabu', 'Agent of Order'),
    [A('ankh_blast', 'Ankh Blast', 'beam', 0, None, range=40), A('ankh_shield', 'Ankh Shield', 'infinity', 0, None, duration=160, absorption=32),
     A('fate_teleport', 'Mystic Teleport', 'blink', 0, None, distance=26), A('spell_of_nabu', 'Spell of Nabu', 'freeze_frame', 1, None, range=18,
                                                                                duration=80),
     A('order_storm', 'Storm of Order', 'vortex', 1, None, radius=7), A('lord_of_order', 'Lord of Order', 'domain', 2, None, radius=14, ult=True)],
    real=r'kent nelson|hector hall|khalid nassour|inza|jared stevens|kent v\. nelson', weapon='helmet_of_fate_staff', tags=('dc/jsa', 'dc/magic'))
sig('spectre', r'^(?:the )?spectre$', 10, dict(outfit='cloak', cloak='#2E7A3A', skin='#F0F0EC', cowl='hood', cowl_color='#2E7A3A', glow_eyes='#F2F2F4',
                                               style='bald'), ('#C8FFD8', '#2E7A3A'), ('Spirit of Vengeance', 'Wrath of God', 'The Spectre'),
    [A('judgement', 'Judgement', 'beam', 0, None, range=48, effects='wither:4:1'), A('vengeance', 'Vengeance', 'freeze_frame', 0, None, range=20, duration=80),
     A('wrath_of_god', 'Wrath of God', 'domain', 2, None, radius=16, effects='wither:6:2', ult=True)],
    real=r'jim corrigan|hal jordan|crispus allen', tags=('dc/magic',), scale=1.4)
sig('swamp_thing', r'^swamp thing$', 9, dict(outfit='creature', fur='#3A6A2E', hair='#3A6A2E', glow_eyes='#F0E040', cracks='#2A4A1A'), ('#5AE05A', '#3A6A2E'),
    ('Avatar of the Green', 'Parliament of Trees', 'God of the Green'),
    [A('root_grasp', 'Root Grasp', 'construct', 0, None, shape='pillar', block='minecraft:oak_log', freeze_seconds=4),
     A('swamp_smash', 'Swamp Smash', 'strike', 0, None, knockback=3.0), A('regrow', 'Regrow', 'self', 0, None, heal=80),
     A('green_travel', 'Travel Through the Green', 'blink', 1, None, distance=30), A('forest_wrath', 'Wrath of the Green', 'domain', 2, None, radius=14,
                                                                                        effects='poison:8:2', ult=True)],
    real=r'alec holland|levi kamei', scale=1.6, tags=('dc/magic',))
sig('etrigan', r'^etrigan$', 8, dict(outfit='bare', skin='#E8C040', bottom='#C81A2A', cowl='horns', cowl_color='#E8C040', glow_eyes='#FF2A1A'),
    ('#FF6A10', '#E8C040'), ('Rhyming Demon', 'Hellfire', 'Demon of Hell'), DEMON + [A('rhyme', 'Change, change, O form of man!', 'self', 0, None,
                                                                                         self_effects='strength:20:2')],
    race='demon', tags=('dc/magic',))

# ============================================================================== Arrow, Canary, Atom, Firestorm and friends
sig('green_arrow', r'^green arrow$|^speedy$|^arsenal$|^red arrow$', 5, dict(outfit='super', suit='#2E6A2E', cowl='hood', cowl_color='#2E6A2E',
                                                                            gloves='#3A2A1A', boots='#3A2A1A', hair='#E8C860', beard='#E8C860',
                                                                            emblem='arrow', emblem_color='#1C1C22'), ('#5AE05A', '#2E6A2E'),
    ('Emerald Archer', 'Trick Arrows', 'Arrow of Justice'), TRICK_ARROWS + [A('archery_mastery', 'Bullseye', 'beam', 2, None, range=60, width=0.5,
                                                                              ult=True)],
    real=r'oliver queen|connor hawke|roy harper|mia dearden|emiko queen', weapon='green_arrow_bow', tags=JL,
    era={'Arrowverse': dict(beard=None, hair='#5A3A22')})
sig('black_canary', r'^black canary$', 6, dict(outfit='super', suit=BLACK, jacket_over='#1C1C22', hair='#F0D870', style='long', boots=BLACK),
    ('#F0F8FF', '#1C1C22'), ('Songbird', 'Canary Cry', 'Sonic Scream'),
    [A('canary_cry', 'Canary Cry', 'cone', 0, None, range=12, angle=60, knockback=3.6), A('canary_kick', 'Martial Arts Kick', 'strike', 0, None,
                                                                                            chance=0.4, crit=2.0),
     A('judo_throw', 'Judo Throw', 'repulse', 0, None, radius=3, knockback=2.4), A('sonic_scream', 'Sonic Scream', 'repulse', 1, None, radius=7,
                                                                                    knockback=4),
     A('hypersonic', 'Hypersonic Cry', 'beam', 2, None, range=40, width=2, ult=True)], real=r'dinah (drake |laurel )?lance|dinah drake|laurel lance|sara lance',
    tags=JL + ('dc/birds_of_prey',))
sig('atom', r'^(?:the )?atom$|^atom smasher$', 6, dict(outfit='super', suit='#2A4AB0', legs='#C81A2A', emblem='atom', emblem_color='#C81A2A',
                                                       cowl='full', cowl_color='#2A4AB0', lens='#F2F2F4'), ('#3A8AF0', '#E01A2A'),
    ('Size Shifter', 'White Dwarf Star', 'Microverse'),
    [A('shrink', 'Shrink', 'self', 0, None, self_effects='invisibility:6:0,speed:6:2'), A('atom_punch', 'Full-Mass Punch', 'strike', 0, None, knockback=3.2),
     A('grow', 'Grow Giant', 'self', 1, None, self_effects='strength:20:2,resistance:20:1'), A('microverse', 'Microverse Leap', 'blink', 1, None,
                                                                                                 distance=22)],
    real=r'ray palmer|ryan choi|al pratt|adam cray|albert rothstein', tags=JL)
sig('firestorm', r'^firestorm$', 8, dict(outfit='super', suit='#C81A2A', legs=GOLD, emblem='flame', emblem_color=GOLD, hair='#F07A10', glow_eyes='#FFE080',
                                         lightning_aura='#F07A10'), ('#FF8A2A', '#F8D820'), ('Nuclear Man', 'Fusion', 'Elemental'),
    [A('nuclear_blast', 'Nuclear Blast', 'eruption', 0, None, range=28, fire_seconds=6), A('transmute', 'Transmutation', 'construct', 0, None,
                                                                                         shape='pillar', block='minecraft:gold_block'),
     A('fusion_flight', 'Flight', 'dash', 0, None, distance=18), A('molecular_burst', 'Molecular Burst', 'area_burst', 1, None, radius=6, explode=2),
     A('nuclear_meltdown', 'Meltdown', 'domain', 2, None, radius=12, fire_seconds=8, ult=True)],
    real=r'ronnie raymond|jason rusch|martin stein|firehawk', tags=JL)
sig('blue_beetle', r'^blue beetle$', 7, dict(outfit='armor', suit='#2A6AE0', accent='#1C1C22', core='#8AD0FF', cowl='helmet', cowl_color='#2A6AE0',
                                             lens='#F2F0B0'), ('#3A8AF0', '#1C1C22'), ('Scarab Host', 'Khaji Da', 'Reach Warrior'),
    [A('scarab_cannon', 'Scarab Cannon', 'beam', 0, None, range=40), A('scarab_blade', 'Scarab Blade', 'slash', 0, None),
     A('scarab_wings', 'Scarab Wings', 'dash', 0, None, distance=18), A('scarab_shield', 'Scarab Shield', 'infinity', 1, None, duration=140, absorption=28),
     A('reach_mode', 'Reach Protocol', 'barrage', 2, None, count=12, ult=True)], real=r'jaime reyes|dan garrett|ted kord', weapon='blue_beetle_scarab')
sig('booster_gold', r'^booster gold$', 6, dict(outfit='super', suit='#2A4AB0', legs=GOLD, emblem='star', emblem_color=GOLD, cowl='visor', cowl_color='#1C1C22',
                                               hair='#F0D870', belt=GOLD), ('#F8D820', '#2A4AB0'), ('Time-Traveling Hero', 'Legion Flight Ring', 'Greatest Hero You\'ve Never Heard Of'),
    [A('power_blast', 'Power Suit Blast', 'beam', 0, None, range=34), A('force_field', 'Force Field', 'infinity', 0, None, duration=120, absorption=20),
     A('skeets_scan', 'Skeets Scan', 'mark', 0, None, range=40), A('time_jump', 'Time Jump', 'blink', 1, None, distance=24)], real=r'michael jon carter')
sig('plastic_man', r'^plastic man$', 7, dict(outfit='super', suit='#C81A2A', belt=GOLD, emblem='stripe', emblem_color=GOLD, glasses=True, hair=BLACK),
    ('#E01A2A', '#F8D820'), ('Stretchable Sleuth', 'Malleable', 'Eel O\'Brian'),
    [A('stretch_punch', 'Stretch Punch', 'strike', 0, None, range=10, knockback=2.4), A('stretch_whip', 'Stretch Whip', 'cone', 0, None, range=10, angle=170),
     A('bounce', 'Rubber Bounce', 'blink', 0, None, distance=14), A('giant_mallet', 'Giant Mallet Form', 'slam', 1, None, radius=6)],
    real=r"patrick 'eel' o'brian|eel o'brian|patrick o'brian", tags=JL)
sig('static', r'^static$', 6, dict(outfit='casual', top='#2A2A40', bottom='#2A2A40', jacket_over='#3A3A9A', emblem='lightning', emblem_color=GOLD,
                                   cowl='domino', cowl_color=WHITE, hair=BLACK, skin='#6A4A3A'), ('#8AE0FF', '#F8D820'), ('Bang Baby', 'Electromagnetic', 'Static Shock'),
    [A('static_shock', 'Static Shock', 'projectile', 0, None, range=30, effects='slowness:3:1'), A('disc_ride', 'Static Disc', 'dash', 0, None, distance=18),
     A('magnetic_pull', 'Magnetic Pull', 'pull', 0, None, radius=8), A('static_storm', 'Electro Storm', 'vortex', 1, None, radius=6),
     A('overload', 'Overload', 'area_burst', 2, None, radius=7, explode=2, ult=True)], real=r'virgil hawkins')
sig('vixen', r'^vixen$', 6, dict(outfit='super', suit='#E8A040', legs=BLACK, emblem='diamond', emblem_color=BLACK, hair=BLACK, skin='#7A4E32', style='long'),
    ('#F0B040', '#1C1C22'), ('Tantu Totem', 'Animal Spirit', 'The Red'),
    [A('lion_strength', 'Lion\'s Strength', 'strike', 0, None, knockback=2.6), A('cheetah_speed', 'Cheetah\'s Speed', 'dash', 0, None, distance=16),
     A('eagle_flight', 'Eagle\'s Flight', 'dash', 1, None, distance=20), A('elephant_might', 'Elephant\'s Might', 'slam', 1, None, radius=6)],
    real=r'mari (jiwe )?mccabe|kuasa', tags=JL)
sig('lobo', r'^lobo$', 9, dict(outfit='casual', top=BLACK, bottom=BLACK, jacket_over='#1C1C22', skin='#D8E0E8', hair=BLACK, style='long', glow_eyes='#E01A1A'),
    ('#E01A1A', '#1C1C22'), ('Main Man', 'Czarnian', 'Last Czarnian'),
    [A('chain_hook', 'Chain Hook', 'pull', 0, None, radius=9), A('lobo_punch', 'Bastich Punch', 'strike', 0, None, knockback=3.4),
     A('regenerate', 'Czarnian Regeneration', 'self', 0, None, heal=80, self_effects='regeneration:12:2'),
     A('blood_clones', 'Blood Clones', 'summon', 1, None, count=3), A('space_hog', 'Spacehog Ram', 'dash', 1, None, distance=20, knockback=3),
     A('frag', 'Feetal\'s Gizz!', 'area_burst', 2, None, radius=8, explode=3, ult=True)], faction='hostile', weapon='lobo_chain_hook', race='czarnian')
sig('mongul', r'^mongul$', 9, dict(outfit='armor', suit='#8A5A2A', accent='#3A2A1A', skin='#E8C040', style='bald', glow_eyes='#E01A1A'),
    ('#F0C030', '#8A5A2A'), ('Warworld Tyrant', 'Black Mercy', 'Lord of Warworld'),
    [A('mongul_smash', 'Mongul Smash', 'strike', 0, None, knockback=4), A('black_mercy', 'Black Mercy', 'freeze_frame', 0, None, range=12, duration=100),
     A('warworld_cannon', 'Warworld Cannon', 'beam', 1, None, range=50), A('gladiator', 'Warworld Gladiators', 'summon', 1, None,
                                                                            entity='minecraft:vindicator', count=3)],
    faction='hostile', scale=1.6)
sig('anti_monitor', r'^anti-monitor$', 10, dict(outfit='armor', suit='#3A2A4A', accent='#1C1C22', skin='#3A3A48', style='bald', glow_eyes='#F0F0FF',
                                                cracks='#8A6AE0'), ('#E8E8FF', '#3A2A4A'), ('Destroyer of Worlds', 'Antimatter', 'Crisis'),
    [A('antimatter_wave', 'Antimatter Wave', 'beam', 0, None, range=56, pierce=4, width=1.4), A('shadow_demons', 'Shadow Demons', 'summon', 0, None,
                                                                                                entity='minecraft:vex', count=5),
     A('crisis', 'Crisis on Infinite Earths', 'domain', 2, None, radius=18, effects='wither:6:2', ult=True)], faction='hostile', scale=2.4)
sig('monitor', r'^(?:the )?monitor$', 9, dict(outfit='robe', robe='#3A5A9A', cowl='hood', cowl_color='#3A5A9A', skin='#E8E8F0', glow_eyes='#F0F0FF'),
    ('#E8E8FF', '#3A5A9A'), ('Watcher of the Multiverse', 'Positive Matter', 'Last Stand'),
    [A('positive_matter', 'Positive Matter Blast', 'beam', 0, None, range=48), A('multiverse_jump', 'Vibrational Jump', 'blink', 0, None, distance=30),
     A('tuning_fork', 'Tuning Fork', 'infinity', 1, None, duration=200, absorption=40)])
sig('amanda_waller', r'^amanda waller$', 2, dict(outfit='suit', suit='#2A2A34', tie='#5A2A2A', hair=BLACK, skin='#5A3A2A'), ('#C8C8D0', '#2A2A34'),
    ('The Wall', 'Task Force X', 'Belle Reve Warden'), [A('task_force_x', 'Task Force X', 'summon', 0, None, entity='minecraft:pillager', count=4),
                                                         A('nanite_bomb', 'Nanite Bomb', 'area_burst', 1, None, explode=2)], faction='hostile',
    tags=('dc/suicide_squad',))
sig('deadshot', r'^deadshot$', 6, dict(outfit='military', suit='#8E1A1A', vest='#3A3A40', cowl='visor', cowl_color='#C8C8D0'), ('#E01A1A', '#3A3A40'),
    ('Never Misses', 'Wrist Guns', 'Deadliest Shot'), [A('wrist_guns', 'Wrist Guns', 'barrage', 0, None, count=8, range=34),
                                                       A('sniper_shot', 'Sniper Shot', 'beam', 0, None, range=64, width=0.4),
                                                       A('ricochet', 'Ricochet Shot', 'projectile', 1, None, range=40, pierce=2)],
    faction='hostile', real=r'floyd lawton', tags=('dc/suicide_squad',))
sig('king_shark', r'^king shark$', 7, dict(outfit='creature', fur='#5A6A8A', hair='#5A6A8A', glow_eyes='#F2F2F4'), ('#5AC8E0', '#5A6A8A'),
    ('Shark God\'s Son', 'Feeding Frenzy', 'Nanaue'), [A('shark_bite', 'Shark Bite', 'strike', 0, None, lifesteal=0.4),
                                                        A('feeding_frenzy', 'Feeding Frenzy', 'barrage', 1, None, count=8, range=5)],
    faction='hostile', scale=1.5, tags=('dc/suicide_squad',))
sig('killer_frost', r'^killer frost$', 6, dict(outfit='super', suit='#C8E8F8', skin='#C8D8E8', hair=WHITE, style='long', glow_eyes='#9AE0FF'),
    ('#9AE0FF', '#E8F4FF'), ('Ice Queen', 'Absolute Cold', 'Frost Heart'), [A('ice_blast', 'Ice Blast', 'beam', 0, None, range=34, freeze_seconds=5),
                                                                             A('heat_drain', 'Heat Drain', 'pull', 0, None, radius=7, lifesteal=0.5),
                                                                             A('blizzard', 'Blizzard', 'vortex', 1, None, radius=7, freeze_seconds=4)],
    faction='hostile', real=r'crystal frost|louise lincoln|caitlin snow')
sig('captain_atom', r'^captain atom$', 9, dict(outfit='super', suit='#C8CCD4', emblem='atom', emblem_color=RED, skin='#C8CCD4', glow_eyes='#F0F0FF',
                                               style='bald'), ('#F0F0FF', '#E01A2A'), ('Quantum Man', 'Quantum Field', 'Monarch'),
    [A('quantum_blast', 'Quantum Blast', 'beam', 0, None, range=44), A('quantum_shield', 'Quantum Shield', 'infinity', 0, None, duration=160,
                                                                         absorption=36),
     A('quantum_jump', 'Quantum Jump', 'blink', 1, None, distance=28), A('nuclear_detonation', 'Nuclear Detonation', 'area_burst', 2, None, radius=10,
                                                                         explode=4, ult=True)], real=r'nathaniel adam')
sig('stargirl', r'^stargirl$|^starman$|^star-spangled kid$', 5, dict(outfit='super', suit='#2A4AB0', legs=RED, emblem='star', emblem_color=WHITE,
                                                                     emblem_bg='#2A4AB0', cowl='domino', cowl_color='#2A4AB0', hair='#F0D870',
                                                                     style='ponytail'), ('#F0F0FF', '#2A4AB0'), ('Star-Spangled Kid', 'Cosmic Staff', 'Stargirl'),
    [A('cosmic_blast', 'Cosmic Staff Blast', 'beam', 0, None, range=36), A('staff_flight', 'Cosmic Flight', 'dash', 0, None, distance=18),
     A('cosmic_shield', 'Cosmic Shield', 'infinity', 1, None, duration=120, absorption=24)],
    real=r'courtney whitmore|sylvester pemberton|jack knight|ted knight|will payton|mikaal tomas', weapon='cosmic_staff', tags=('dc/jsa',))
sig('hourman', r'^hourman$', 6, dict(outfit='super', suit=GOLD, cape=GOLD, legs='#3A3A40', emblem='hourglass', emblem_color='#1C1C22', cowl='full',
                                     cowl_color=GOLD, lens='#F2F2F4'), ('#F8D820', '#3A3A40'), ('Miraclo', 'One Hour', 'Time Android'),
    [A('miraclo', 'Miraclo Surge', 'self', 0, None, self_effects='strength:60:2,speed:60:1,resistance:60:1'),
     A('hour_punch', 'Hour Punch', 'strike', 0, None, knockback=2.8)], real=r'rex tyler|rick tyler', tags=('dc/jsa',))
sig('wildcat', r'^wildcat$', 4, dict(outfit='super', suit=BLACK, cowl='bat', cowl_color=BLACK, lens='#F2F2F4'), ('#C8C8D0', '#1C1C22'),
    ('Boxer', 'Nine Lives', 'Champion'), [A('haymaker', 'Haymaker', 'strike', 0, None, knockback=2.8), A('combo', 'Boxing Combo', 'barrage', 0, None, count=6, range=5)],
    real=r'ted grant|yolanda montez', tags=('dc/jsa',))
sig('jonah_hex', r'^jonah hex$', 4, dict(outfit='military', suit='#5A6A7A', vest='#3A3A40', hair='#8A8A92', scar=True), ('#C8A070', '#5A6A7A'),
    ('Bounty Hunter', 'Quick Draw', 'Legend of the West'), [A('quick_draw', 'Quick Draw', 'projectile', 0, None, range=34),
                                                            A('fan_the_hammer', 'Fan the Hammer', 'barrage', 1, None, count=6)], weapon='colt_revolver')
sig('sgt_rock', r'^sgt\. rock$|^sergeant rock$', 3, dict(outfit='military', suit='#5A6A3A', vest='#3A4A2A', hair='#5A3A22'), ('#C8A070', '#5A6A3A'),
    ('Easy Company', 'Rock of Easy', 'Unkillable'), [A('tommy_gun', 'Tommy Gun', 'barrage', 0, None, count=10, spread=26),
                                                     A('grenade', 'Grenade', 'area_burst', 0, None, explode=2)])
sig('jsa_dr_mid_nite', r'^doctor mid-nite$|^dr\. mid-nite$', 4, dict(outfit='super', suit='#C81A2A', cape='#1C1C22', cowl='full', cowl_color=BLACK,
                                                                      lens='#F2F2F4'), ('#C8C8D0', '#C81A2A'), ('Physician', 'Blackout Bomb', 'Night Vision'),
    [A('blackout_bomb', 'Blackout Bomb', 'field', 0, None, effects='blindness:5:0'), A('heal', 'Field Surgery', 'self', 0, None, heal=50)],
    tags=('dc/jsa',))
sig('red_tornado', r'^red tornado$', 7, dict(outfit='armor', suit='#C81A2A', accent=GOLD, skin='#C8C8D0', cowl='full', cowl_color='#C81A2A', lens=GOLD),
    ('#E01A2A', '#F8D820'), ('Android', 'Wind Lord', 'Elemental of Air'), [A('tornado', 'Tornado', 'vortex', 0, None, radius=6),
                                                                          A('gale', 'Gale Force', 'repulse', 0, None, radius=6, knockback=4),
                                                                          A('cyclone_flight', 'Cyclone Flight', 'dash', 0, None, distance=20)],
    tags=JL)
sig('elongated_man', r'^elongated man$', 5, dict(outfit='super', suit='#6A2A8A', legs=BLACK, cowl='domino', cowl_color=BLACK, hair='#C86A2A'),
    ('#C060FF', '#1C1C22'), ('Stretchable Sleuth', 'Gingold', 'Ralph Dibny'), [A('stretch_punch', 'Stretch Punch', 'strike', 0, None, range=10),
                                                                                A('stretch_whip', 'Stretch Whip', 'cone', 0, None, range=9, angle=160)],
    real=r'ralph dibny', tags=JL)

# races that are not a power on their own page but shape every member: kit, stage names, skin and size
RACES = {
    'kryptonian': dict(kit=KRYPTONIAN, stages=('Yellow Sun', 'Solar Charged', 'Solar Flare'), grade=8, skin={}),
    'daxamite': dict(kit=KRYPTONIAN[:6], stages=('Daxamite', 'Solar Charged', 'Daxam\'s Might'), grade=8, skin={}),
    'bizarro': dict(kit=KRYPTONIAN[:5], stages=('Bizarro', 'Me Am Strong', 'Bizarro Supreme'), grade=7, skin={'skin': '#D8E4EC', 'cracks': '#9AB0C0'}),
    'amazon': dict(kit=AMAZON, stages=('Amazon', 'Champion', 'Goddess'), grade=6, skin={}),
    'martian': dict(kit=MARTIAN, stages=('Green Martian', 'Shapeshifter', 'Last Son of Mars'), grade=8, skin={'skin': '#3A9A4A', 'style': 'bald'}),
    'white_martian': dict(kit=MARTIAN, stages=('White Martian', 'Hunter', 'Burning'), grade=8,
                          skin={'skin': '#E8E4D8', 'style': 'bald', 'spikes': '#C8C8C0'}),
    'atlantean': dict(kit=ATLANTEAN, stages=('Atlantean', 'Warrior of the Deep', 'Royal Blood'), grade=5, skin={}),
    'tamaranean': dict(kit=TAMARANEAN, stages=('Tamaranean', 'Starbolts', 'Solar Nova'), grade=7, skin={'skin': '#E8A040', 'glow_eyes': '#5AF060'}),
    'thanagarian': dict(kit=THANAGARIAN, stages=('Thanagarian', 'Nth Metal', 'Wingmaster'), grade=5, skin={'wings_back': '#8A6A3A'}),
    'new_god': dict(kit=NEW_GOD, stages=('New God', 'Astro-Force', 'Fourth World'), grade=8, skin={}),
    'demon': dict(kit=DEMON, stages=('Demon', 'Hellfire', 'Demon Lord'), grade=7, skin={'cowl': 'horns', 'cowl_color': '#3A1A1A', 'glow_eyes': '#FF2A1A'}),
    'olympian': dict(kit=[A('divine_wrath', 'Divine Wrath', 'eruption', 0, None, range=26, radius=4),
                          A('olympian_might', 'Olympian Might', 'self', 1, None, self_effects='strength:30:2,resistance:30:1', heal=40)],
                     stages=('Olympian', 'Divine', 'God of Olympus'), grade=9, skin={}),
    'czarnian': dict(kit=[A('regenerate', 'Czarnian Regeneration', 'self', 0, None, heal=80, self_effects='regeneration:12:2'),
                          A('blood_clones', 'Blood Clones', 'summon', 1, None, count=3)], stages=('Czarnian', 'Bastich', 'Last Czarnian'), grade=8,
                     skin={'skin': '#D8E0E8'}),
    'coluan': dict(kit=[A('coluan_intellect', 'Twelfth-Level Intellect', 'mark', 0, None, range=40, count=4),
                        A('coluan_blast', 'Coluan Blast', 'beam', 0, None, range=34)], stages=('Coluan', 'Supermind', 'Brainiac'), grade=6,
                   skin={'skin': '#5AC85A'}),
    'gordanian': dict(kit=[A('gordanian_claw', 'Gordanian Claw', 'slash', 0, None)], stages=('Gordanian', 'Slaver', 'Warlord'), grade=4,
                      skin={'skin': '#C8A040'}),
    'durlan': dict(kit=[A('shapeshift', 'Durlan Shapeshift', 'swap', 0, None, range=20, effects='nausea:4:0'),
                        A('durlan_form', 'Monstrous Form', 'self', 1, None, self_effects='strength:20:2')], stages=('Durlan', 'Shapeshifter', 'Mimic'),
                   grade=5, skin={'skin': '#4AB84A'}),
    'gorilla': dict(kit=[A('ape_smash', 'Gorilla Smash', 'strike', 0, None, knockback=3.0)], stages=('Gorilla', 'Telepath', 'Gorilla King'), grade=5,
                    skin={'outfit': 'creature', 'fur': '#5A5048'}),
    'parademon': dict(kit=[A('parademon_blast', 'Parademon Blast', 'projectile', 0, None, range=28), A('swarm', 'Swarm', 'summon', 1, None,
                                                                                                        entity='minecraft:vex', count=2)],
                      stages=('Parademon', 'Shock Trooper', 'Elite'), grade=4, skin={'outfit': 'armor', 'suit': '#4A4A3A', 'glow_eyes': '#F0A030'}),
    'zombie': dict(kit=[A('undead_bite', 'Undead Bite', 'strike', 0, None, lifesteal=0.3)], stages=('Undead', 'Ravenous', 'Horde'), grade=3,
                   skin={'skin': '#8AA080', 'veins': '#3A4A3A'}),
    'vampire': dict(kit=[A('vampire_bite', 'Vampire Bite', 'strike', 0, None, lifesteal=0.6), A('mist_form', 'Mist Form', 'blink', 1, None,
                                                                                                 distance=14)],
                    stages=('Vampire', 'Night Stalker', 'Vampire Lord'), grade=5, skin={'skin': '#E8E4E8', 'glow_eyes': '#E01A1A'}),
    'robot': dict(kit=[A('robot_blast', 'Laser Blast', 'beam', 0, None, range=30)], stages=('Unit', 'Upgraded', 'Prime Unit'), grade=4,
                  skin={'outfit': 'armor', 'suit': '#9AA0A8', 'glow_eyes': '#E02020'}),
    'metahuman': dict(kit=[], stages=('Metahuman', 'Awakened', 'Peak Metahuman'), grade=4, skin={}),
}
RACE_WORDS = [  # (regex over the AlienRace field, the physiology templates and the categories, race key)
    (r'kryptonian', 'kryptonian'), (r'daxamite', 'daxamite'), (r'bizarro', 'bizarro'), (r'amazon', 'amazon'), (r'white martian', 'white_martian'),
    (r'martian', 'martian'), (r'atlantean|atlantis|merfolk|mermaid', 'atlantean'), (r'tamaranean', 'tamaranean'), (r'thanagarian', 'thanagarian'),
    (r'new god|apokoliptian|new genesisian|fourth world', 'new_god'), (r'parademon', 'parademon'), (r'demon|hellspawn|demonic', 'demon'),
    (r'olympian|olympus|\bgods? of olympus|greek god', 'olympian'), (r'czarnian', 'czarnian'), (r'coluan', 'coluan'), (r'gordanian', 'gordanian'),
    (r'durlan', 'durlan'), (r'gorilla', 'gorilla'), (r'zombie|undead|black lantern', 'zombie'), (r'vampire', 'vampire'),
    (r'android|robot|cyborg|synthetic|machine', 'robot'), (r'metahuman', 'metahuman'),
]
