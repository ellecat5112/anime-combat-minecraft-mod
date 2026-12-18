"""The hand-built core of the Code Geass pack: Lelouch and the Black Knights, the Britannian imperial
family, the Knights of the Round, the Geass Order, the Chinese Federation and wZERO.

Every character grows through stages (0 = base, 1 = awakened, 2 = full power); a stage's abilities
unlock with that stage's quest. Geass users get the pack's own behaviours (codegeass:*, see
GeassExecutors.java). `pilot` names the Knightmare Frame (a wiki title from knightmares.FRAMES) the
character climbs into mid-fight once their health falls to `at`, with a shout; the frame's own
unit fights on and the pilot ejects when it is destroyed. `immortal` gives the Code (revives).
Technique and Geass names come from the wiki.
"""


def A(id, name, beh, stage, dmg=None, ult=False, res=None, cd=None, **params):
    return dict(id=id, name=name, behavior=beh, stage=stage, damage=dmg, ultimate=ult, resource=res, cooldown=cd, params=params)


C = []


def ch(id, name, faction, grade, hp, atk, arm, spd, weapon, skin, abilities, palette, stages, title=None, boss=False, spawn=None,
       desc='', held=True, tags=(), slim=False, scale=1.0, wiki=None, pilot=None, immortal=False):
    C.append(dict(id=id, name=name, faction=faction, grade=grade, health=hp, attack=atk, armor=arm, speed=spd, weapon=weapon, skin=skin,
                  abilities=abilities, palette=palette, stages=tuple(stages), title=title or name, boss=boss, spawn=spawn, desc=desc,
                  held=held, tags=tags, slim=slim, scale=scale, wiki=wiki or name, pilot=pilot, immortal=immortal, forms=[]))


GEASS = 'codegeass/geass'
BK = 'codegeass/black_knights'
BRIT = 'codegeass/britannia'
ROUND = 'codegeass/knight_of_the_round'
ROYAL = 'codegeass/royal'
ORDER = 'codegeass/geass_order'

# common kits
FIST = A('martial_arts', 'Martial Arts', 'strike', 0, 10, range=3.5, knockback=1.0)
SHOT = A('pistol_shot', 'Pistol Shot', 'projectile', 0, 9, range=30)
RIFLE = A('rifle_burst', 'Rifle Burst', 'barrage', 0, 6, count=5, spread=8, range=32)
ROLL = A('evasive_roll', 'Evasive Roll', 'dash', 0, 6, distance=7, knockback=0.6)
COMMAND = A('rally', 'Rally the Troops', 'field', 1, None, radius=10, duration=160, interval=40, effects='strength:3:0,speed:3:0', on_self=1)

# =================================================================================== Lelouch, C.C. and the Black Knights
ch('lelouch', 'Lelouch vi Britannia', 'ally', 9, 160, 7, 6, 0.3, 'zero_pistol',
   dict(outfit='zero', hair='#1A1A24', style='short', eyes='#7A3AB0', geass='left'),
   [A('absolute_obedience', 'Geass: Absolute Obedience', 'codegeass:absolute_obedience', 0, None, range=24, duration=600, order='obey'),
    A('order_die', 'Geass: "Die!"', 'codegeass:absolute_obedience', 0, None, range=24, order='die', cd=600),
    SHOT,
    A('chess_gambit', 'Checkmate Gambit', 'mark', 0, None, range=32, count=4, spread=60, effects='glowing:12:0,weakness:8:1'),
    A('order_stop', 'Geass: "Stop!"', 'codegeass:absolute_obedience', 1, None, range=24, order='stop', duration=200),
    A('order_forget', 'Geass: "Forget!"', 'codegeass:absolute_obedience', 1, None, range=24, order='forget', duration=200),
    A('zero_command', "Zero's Command", 'field', 1, None, radius=12, duration=200, interval=40, effects='strength:3:1,speed:3:0,resistance:3:0',
      on_self=1),
    A('runaway_geass', 'Runaway Geass', 'codegeass:absolute_obedience', 2, None, range=28, order='obey', duration=900, repeat=1, count=6,
      radius=10),
    A('zero_requiem', 'Zero Requiem', 'self', 2, None, ult=True, absorption=40, heal=40,
      self_effects='strength:20:2,resistance:20:2,speed:20:1')],
   ('#4A2470', '#E0102A'), ('Exiled Prince', 'Zero', 'Demon Emperor'), 'Lelouch vi Britannia, the man who became Zero', tags=(GEASS, BK, ROYAL),
   desc='The exiled eleventh prince of Britannia who, with the power of the King, became the masked rebel Zero.', pilot=('Shinkirō', 0.6,
        'Shinkirō, launch! I will crush them myself.'), wiki='Lelouch vi Britannia', boss=True)
ch('cc', 'C.C.', 'ally', 9, 180, 7, 6, 0.3, None,
   dict(outfit='straitjacket', hair='#7ACC6A', style='long', eyes='#E8C040', sigil=True),
   [A('code', 'The Code', 'codegeass:code', 0, None, lives=2, duration=2400, regen=1),
    A('shock_image', 'Shock Image', 'mark', 0, 10, range=16, count=3, spread=40, effects='nausea:6:0,slowness:5:1,blindness:2:0'),
    FIST,
    A('contract', 'Contract of the Geass', 'field', 1, None, radius=8, duration=200, interval=40, effects='strength:4:1,regeneration:4:0',
      on_self=1),
    A('memory_shock', 'Memory Shock', 'codegeass:memory_rewrite', 1, None, radius=9, duration=200),
    A('immortal_body', 'Immortal Body', 'self', 1, None, heal=60, self_effects='regeneration:10:2,resistance:10:1'),
    A('c_world', 'Gate to C\'s World', 'area_burst', 2, 40, ult=True, radius=8, knockback=2.0, effects='blindness:4:0,slowness:6:2')],
   ('#7ACC6A', '#E0102A'), ('Witch', 'Contractor', 'Code Bearer'), 'C.C., the immortal witch', tags=(GEASS,), slim=True, immortal=True,
   desc='An immortal witch who carries a Code and grants the power of the King to those who make a contract with her.',
   pilot=('Lancelot Frontier', 0.5, 'Fine, I\'ll handle this one myself.'), wiki='C.C.')
ch('kallen', 'Kallen Kōzuki', 'ally', 8, 150, 9, 6, 0.33, 'kallen_knife',
   dict(outfit='pilot', suit='#C81E28', accent='#2A2A30', hair='#C8303A', style='short', eyes='#4A70C0', headband='#2A2A30'),
   [FIST, A('switchblade', 'Switchblade Slash', 'slash', 0, 12, range=4, count=2, width=1.0), ROLL,
    A('resistance_ace', 'Ace of the Resistance', 'self', 1, None, self_effects='strength:15:1,speed:15:1'),
    A('radiant_wave_palm', 'Radiant Wave Palm', 'strike', 1, 26, range=4.5, fire_seconds=4, explode=1, knockback=1.6),
    A('guren_charge', 'Guren Charge', 'dash', 2, 30, distance=14, knockback=2.0),
    A('radiant_wave_burst', 'Radiant Wave Burst', 'cone', 2, 60, ult=True, range=9, angle=80, fire_seconds=5, knockback=2.0)],
   ('#C81E28', '#D8B040'), ('Resistance Fighter', 'Zero\'s Guard', 'Black Knights Ace'), 'Kallen Kōzuki, ace of the Black Knights', tags=(BK,),
   slim=True, desc='Half-Britannian, half-Japanese ace pilot of the Black Knights and Zero\'s bodyguard.',
   pilot=('Guren SEITEN Eight Elements', 0.6, 'Guren, let\'s go!'), wiki='Kallen Kōzuki')
ch('ohgi', 'Kaname Ohgi', 'ally', 5, 100, 6, 5, 0.29, 'black_knights_rifle',
   dict(outfit='military', jacket='#1E1E26', trim='#7A6AA8', hair='#2A2230', style='short', eyes='#3A2A1A', headband='#7A6AA8'),
   [RIFLE, ROLL, COMMAND, A('burai_support', 'Burai Squad Support', 'barrage', 1, 6, count=8, spread=20, range=30)],
   ('#1E1E26', '#7A6AA8'), ('Resistance Leader', 'Vice-Commander'), 'Kaname Ohgi, vice-commander of the Black Knights', tags=(BK,),
   desc='Leader of the Shinjuku resistance cell and later vice-commander of the Black Knights.',
   pilot=('Burai', 0.55, 'Everyone, cover me!'), wiki='Kaname Ohgi')
ch('tamaki', 'Shinichirō Tamaki', 'ally', 4, 90, 6, 4, 0.3, 'black_knights_rifle',
   dict(outfit='military', jacket='#1E1E26', trim='#7A6AA8', hair='#8A2A2A', style='spiky', eyes='#3A2A1A'),
   [RIFLE, A('reckless_charge', 'Reckless Charge', 'dash', 0, 12, distance=8, knockback=1.0),
    A('war_cry', 'War Cry', 'self', 1, None, self_effects='strength:12:1')],
   ('#1E1E26', '#8A2A2A'), ('Hothead', 'Black Knight'), 'Shinichirō Tamaki', tags=(BK,), desc='A loud, eager member of Ohgi\'s cell.',
   pilot=('Burai', 0.5, 'Leave it to me, Zero!'), wiki='Shinichirō Tamaki')
ch('tohdoh', 'Kyoshiro Tohdoh', 'ally', 8, 170, 10, 7, 0.32, 'tohdoh_katana',
   dict(outfit='military', jacket='#2E3440', trim='#80A0C8', hair='#3A3A40', style='short', eyes='#2A2A30', boots='#1A1A1E'),
   [A('iai', 'Iai Strike', 'slash', 0, 16, range=5, count=1, width=1.2), A('kendo_thrust', 'Kendo Thrust', 'dash', 0, 14, distance=8),
    A('miracle_of_itsukushima', 'Miracle of Itsukushima', 'construct', 1, 20, shape='spikes', range=20, height=3),
    A('four_holy_swords', 'Four Holy Swords Formation', 'field', 1, None, radius=10, duration=200, interval=40, effects='strength:3:1', on_self=1),
    A('mikazuki', 'Mikazuki', 'slash', 2, 44, ult=True, range=9, count=3, width=2.0, knockback=1.6)],
   ('#2E3440', '#80A0C8'), ('Swordsman', 'Miracle Worker', 'Zangetsu Pilot'), 'Kyoshiro Tohdoh, Tohdoh of Miracles', tags=(BK,),
   desc='The Japanese officer famed for the Miracle of Itsukushima and master of the Four Holy Swords.',
   pilot=('Zangetsu', 0.6, 'Four Holy Swords, with me!'), wiki='Kyoshiro Tohdoh')
ch('chiba', 'Nagisa Chiba', 'ally', 5, 110, 7, 5, 0.31, 'tohdoh_katana',
   dict(outfit='military', jacket='#2E3440', trim='#80A0C8', hair='#2A2A30', style='ponytail', eyes='#2A2A30'),
   [A('iai', 'Iai Strike', 'slash', 0, 13, range=5, count=1, width=1.2), ROLL,
    A('holy_sword', 'Holy Sword Strike', 'dash', 1, 20, distance=10, knockback=1.2)],
   ('#2E3440', '#80A0C8'), ('Holy Sword', 'Black Knight'), 'Nagisa Chiba of the Four Holy Swords', tags=(BK,), slim=True,
   desc='One of the Four Holy Swords and Tohdoh\'s devoted subordinate.', pilot=('Gekka', 0.5, 'For Tohdoh-sama!'), wiki='Nagisa Chiba')
ch('diethard', 'Diethard Ried', 'ally', 3, 70, 4, 3, 0.29, None,
   dict(outfit='suit', jacket='#3A3A44', tie='#7A2A3A', hair='#C8B080', style='long', eyes='#5A7AA0'),
   [A('broadcast', 'Live Broadcast', 'mark', 0, None, range=36, count=6, spread=70, effects='glowing:20:0'),
    A('media_storm', 'Media Storm', 'field', 1, None, radius=10, duration=160, interval=40, effects='weakness:3:0,slowness:3:0')],
   ('#3A3A44', '#C8B080'), ('Journalist', 'Head of Intelligence'), 'Diethard Ried', tags=(BK,), held=False,
   desc='A Britannian journalist who joins the Black Knights to film Zero\'s chaos.', wiki='Diethard Ried')
ch('xingke', 'Li Xingke', 'ally', 8, 180, 10, 7, 0.33, 'xingke_jian',
   dict(outfit='chinese', jacket='#2A3A6A', trim='#D8B040', hair='#2A2A30', style='long', eyes='#2A2A30', braid=True),
   [A('jian_slash', 'Jian Slash', 'slash', 0, 15, range=5, count=2, width=1.2), A('qinggong', 'Qinggong Step', 'dash', 0, 12, distance=10),
    A('spinning_blade', 'Spinning Blade', 'cone', 1, 22, range=5, angle=180),
    A('tianzi_oath', 'Oath to the Tianzi', 'self', 1, None, self_effects='strength:15:1,speed:15:1,resistance:15:0'),
    A('shen_hu_storm', 'Shen Hu Tenso Storm', 'barrage', 2, 16, ult=True, count=12, spread=40, range=28, pull=0.6)],
   ('#2A3A6A', '#D8B040'), ('Swordsman', 'Commander', 'Shen Hu Pilot'), 'Li Xingke, the Tianzi\'s guardian', tags=(BK,),
   desc='A brilliant Chinese Federation officer sworn to protect the Tianzi.', pilot=('Shen Hu', 0.6, 'Shen Hu, sortie!'), wiki='Li Xingke')
ch('sayoko', 'Sayoko Shinozaki', 'ally', 7, 120, 8, 5, 0.36, 'sayoko_kunai',
   dict(outfit='maid', hair='#1A1A22', style='bob', eyes='#2A2A30'),
   [A('kunai_toss', 'Kunai Toss', 'barrage', 0, 6, count=4, spread=14, range=24),
    A('shinozaki_ryu', 'Shinozaki-ryū Ninjutsu', 'blink', 0, None, distance=12),
    A('smoke_bomb', 'Smoke Bomb', 'field', 1, None, radius=6, duration=100, interval=20, effects='blindness:3:0', on_self=0),
    A('shadow_strike', 'Shadow Strike', 'strike', 1, 22, range=4, chance=0.5, crit=2.0),
    A('body_double', 'Body Double', 'summon', 2, None, entity='codegeass:sayoko_double', count=1, duration=300)],
   ('#1E1E26', '#F2F0EA'), ('Maid', 'Kunoichi', '37th Master'), 'Sayoko Shinozaki, ninja maid', tags=(BK,), slim=True,
   desc='Nunnally\'s maid and the 37th successor of the Shinozaki school of ninjutsu.', wiki='Sayoko Shinozaki')
ch('rakshata', 'Rakshata Chawla', 'ally', 4, 80, 4, 3, 0.28, 'gefjun_disturber',
   dict(outfit='lab', hair='#E8D27A', style='long', eyes='#5A3A1A'),
   [A('gefjun_pulse', 'Gefjun Pulse', 'field', 0, 4, radius=6, duration=80, interval=20, effects='slowness:2:2,weakness:2:1'),
    A('radiant_research', 'Radiant Wave Research', 'beam', 1, 18, range=28, width=0.6, fire_seconds=3),
    A('energy_filler', 'Energy Filler Swap', 'self', 1, None, heal=20, self_effects='speed:10:1')],
   ('#E8D27A', '#C81E28'), ('Scientist', 'Chief Engineer'), 'Rakshata Chawla', tags=(BK,), slim=True,
   desc='The Indian scientist behind the Guren and the Gefjun Disturber.', wiki='Rakshata Chawla')
ch('akito', 'Akito Hyuga', 'ally', 8, 160, 10, 6, 0.35, 'combat_knife',
   dict(outfit='pilot', suit='#2E3A4A', accent='#4A70C0', hair='#2A3A6A', style='spiky', eyes='#4A70C0'),
   [A('knife_rush', 'Knife Rush', 'slash', 0, 13, range=4, count=3, width=0.8), ROLL,
    A('berserk_geass', 'Berserk Geass', 'self', 1, None, self_effects='strength:15:2,speed:15:2', heal=10),
    A('insect_strike', 'Insect Mode Strike', 'dash', 1, 24, distance=14, knockback=1.6),
    A('link', 'BRAIN RAID Link', 'field', 2, None, radius=12, duration=240, interval=40, effects='strength:3:1,speed:3:1', on_self=1),
    A('ghost_of_hannibal', 'Ghost of Hannibal', 'barrage', 2, 14, ult=True, count=12, spread=30, range=20)],
   ('#2E3A4A', '#E0102A'), ('wZERO Pilot', 'Linked', 'Ghost of Hannibal'), 'Akito Hyuga, the Ghost of Hannibal', tags=(GEASS,),
   desc='A Japanese pilot of Europia\'s wZERO unit, linked to his comrades by a Geass.', pilot=('Alexander Liberte', 0.6, 'Die, die, die!'),
   wiki='Akito Hyuga')
ch('leila', 'Leila Malcal', 'ally', 6, 110, 6, 5, 0.3, 'officer_pistol',
   dict(outfit='military', jacket='#3A4A6A', trim='#D8B040', hair='#E8D27A', style='long', eyes='#4A8A60'),
   [SHOT, A('tactical_command', 'Tactical Command', 'field', 0, None, radius=12, duration=200, interval=40, effects='strength:3:0,resistance:3:0',
                                 on_self=1),
    A('smilas_strike', 'Coordinated Strike', 'barrage', 1, 8, count=8, spread=20, range=32)],
   ('#3A4A6A', '#D8B040'), ('Commander', 'wZERO Leader'), 'Leila Malcal, commander of wZERO', slim=True,
   desc='The idealistic Europian commander of the W-0 special unit.', pilot=('Alexander', 0.5, 'All units, follow me!'), wiki='Leila Malcal')
ch('nunnally', 'Nunnally vi Britannia', 'ally', 7, 100, 3, 3, 0.2, None,
   dict(outfit='dress', dress='#E8B4C8', trim='#F2F0EA', hair='#C8A070', style='long', eyes='#7A6AB0'),
   [A('gentle_world', 'A Gentle World', 'field', 0, None, radius=8, duration=200, interval=40, effects='regeneration:3:1', on_self=1),
    A('true_sight', 'Sense of Truth', 'mark', 0, None, range=24, count=4, spread=60, effects='glowing:10:0'),
    A('damocles_key', 'Damocles Key', 'beam', 1, 40, range=48, width=1.6, explode=3, pierce=1),
    A('freya', 'F.L.E.I.J.A.', 'area_burst', 2, 120, ult=True, radius=12, knockback=3.0, cd=2400)],
   ('#E8B4C8', '#7A6AB0'), ('Princess', 'Viceroy', 'Damocles Key'), 'Nunnally vi Britannia', tags=(ROYAL,), slim=True, held=False,
   desc='Lelouch\'s gentle younger sister, for whose sake he rebelled.', wiki='Nunnally vi Britannia')
ch('kaguya', 'Kaguya Sumeragi', 'ally', 3, 70, 3, 3, 0.28, None,
   dict(outfit='dress', dress='#C83A5A', trim='#E8C040', hair='#1A1A22', style='long', eyes='#3A2A1A'),
   [A('kyoto_funds', 'Kyoto House Backing', 'self', 0, None, absorption=10, self_effects='resistance:10:0'),
    A('sumeragi_guard', 'Sumeragi Guard', 'summon', 1, None, entity='codegeass:black_knights_soldier', count=2, duration=400)],
   ('#C83A5A', '#E8C040'), ('Heiress', 'Kyoto House'), 'Kaguya Sumeragi', tags=(BK,), slim=True, held=False,
   desc='Head of the Sumeragi house and Zero\'s self-declared wife.', wiki='Kaguya Sumeragi')

# =================================================================================== Ashford Academy
ch('suzaku', 'Suzaku Kururugi', 'ally', 9, 200, 11, 7, 0.37, 'mvs_sword',
   dict(outfit='pilot', suit='#F2F2F4', accent='#2A4AA0', hair='#5A3A20', style='spiky', eyes='#2E8A4A', geass='both'),
   [A('kururugi_kick', 'Spinning Kick', 'strike', 0, 14, range=4, knockback=1.6), A('acrobatics', 'Acrobatics', 'dash', 0, 8, distance=10),
    A('live_on', 'Geass: "Live!"', 'codegeass:future_sight', 1, None, dodges=10, duration=400, strength=2),
    A('mvs_twin', 'Twin MVS', 'slash', 1, 22, range=6, count=2, width=1.4),
    A('knight_of_seven', 'Knight of Seven', 'self', 2, None, self_effects='strength:20:2,speed:20:1,resistance:20:1'),
    A('freya_launch', 'F.L.E.I.J.A. Launch', 'area_burst', 2, 90, ult=True, radius=10, knockback=2.6, cd=2000)],
   ('#F2F2F4', '#D8B040'), ('Honorary Britannian', 'Knight of Seven', 'Knight of Zero'), 'Suzaku Kururugi, the white knight', tags=(ROUND,),
   desc='The son of Japan\'s last prime minister, devicer of the Lancelot, bound by Lelouch\'s command to live.',
   pilot=('Lancelot Albion', 0.6, 'Lancelot, launch!'), wiki='Suzaku Kururugi', boss=True)
ch('milly', 'Milly Ashford', 'ally', 2, 60, 3, 2, 0.3, None,
   dict(outfit='ashford', skirt=True, jacket='#3A3A54', trim='#C8A040', hair='#E8D27A', style='long', eyes='#4A70C0'),
   [A('festival', 'Student Council Festival', 'field', 0, None, radius=8, duration=160, interval=40, effects='speed:3:0,jump_boost:3:0', on_self=1),
    A('cat_hunt', 'Cat Hunt', 'mark', 1, None, range=20, count=3, spread=60, effects='glowing:10:0')],
   ('#3A3A54', '#E8D27A'), ('Student Council President', 'Reporter'), 'Milly Ashford', slim=True, held=False,
   desc='The irrepressible president of the Ashford Academy Student Council.', wiki='Milly Ashford')
ch('shirley', 'Shirley Fenette', 'ally', 2, 60, 3, 2, 0.34, None,
   dict(outfit='ashford', skirt=True, jacket='#3A3A54', trim='#C8A040', hair='#E07A3A', style='long', eyes='#4A8A60'),
   [A('swim_dash', 'Swim Team Sprint', 'dash', 0, 4, distance=10),
    A('heartfelt', 'Heartfelt Wish', 'self', 1, None, heal=20, self_effects='regeneration:6:1')],
   ('#3A3A54', '#E07A3A'), ('Swimmer', 'Student'), 'Shirley Fenette', slim=True, held=False,
   desc='A cheerful member of the swim club and the Student Council.', wiki='Shirley Fenette')
ch('rivalz', 'Rivalz Cardemonde', 'ally', 2, 60, 3, 2, 0.32, None,
   dict(outfit='ashford', jacket='#1E1E26', trim='#C8A040', hair='#3A4A6A', style='spiky', eyes='#3A2A1A'),
   [A('motorbike', 'Sidecar Dash', 'dash', 0, 6, distance=14, knockback=1.0)],
   ('#1E1E26', '#3A4A6A'), ('Student',), 'Rivalz Cardemonde', held=False, desc='Lelouch\'s best friend and gambling chauffeur.',
   wiki='Rivalz Cardemonde')
ch('nina', 'Nina Einstein', 'ally', 3, 60, 3, 2, 0.28, None,
   dict(outfit='ashford', skirt=True, jacket='#3A3A54', trim='#C8A040', hair='#2A4A6A', style='ponytail', eyes='#4A6A9A', glasses=True),
   [A('uranium_research', 'Uranium Research', 'beam', 0, 12, range=20, width=0.4, effects='poison:4:0'),
    A('freya_prototype', 'F.L.E.I.J.A. Prototype', 'area_burst', 1, 60, ult=True, radius=8, knockback=2.0, cd=1600)],
   ('#3A3A54', '#2A4A6A'), ('Student', 'F.L.E.I.J.A. Designer'), 'Nina Einstein', slim=True, held=False,
   desc='A shy genius who designs the F.L.E.I.J.A. warhead.', wiki='Nina Einstein')
ch('rolo', 'Rolo Lamperouge', 'hostile', 8, 140, 9, 5, 0.36, 'rolo_knife',
   dict(outfit='ashford', jacket='#1E1E26', trim='#C8A040', hair='#8A6A4A', style='short', eyes='#7A3AB0', geass='left'),
   [A('assassin_knife', 'Assassin\'s Knife', 'strike', 0, 16, range=4, chance=0.5, crit=2.0),
    A('time_stop', 'Geass: Absolute Stop', 'codegeass:time_freeze', 0, None, radius=12, duration=80, strain=3),
    A('locket', 'Heart Locket', 'self', 1, None, heal=20, self_effects='regeneration:6:1'),
    A('vincent_assault', 'Vincent Assault', 'dash', 1, 22, distance=12, knockback=1.4),
    A('last_stop', 'Last Absolute Stop', 'codegeass:time_freeze', 2, None, ult=True, radius=20, duration=200, strain=8)],
   ('#1E1E26', '#E0102A'), ('Assassin', 'Little Brother', 'Final Stop'), 'Rolo Lamperouge, the false brother', tags=(GEASS, ORDER),
   desc='A Geass Order assassin planted as Lelouch\'s brother, who freezes the time of everyone around him.',
   pilot=('Vincent', 0.55, 'Brother... I will protect you.'), wiki='Rolo Lamperouge', spawn=dict(where='dark', weight=1))

# =================================================================================== the imperial family
ch('charles', 'Charles zi Britannia', 'hostile', 10, 420, 14, 10, 0.27, None,
   dict(outfit='emperor', hair='#E8E4DA', style='long', eyes='#7A6AB0', sigil=True, cape='#4A1A3A'),
   [A('all_hail', 'All Hail Britannia!', 'field', 0, None, radius=14, duration=200, interval=40, effects='strength:3:1,resistance:3:0',
      on_self=1),
    A('memory_rewrite', 'Geass: Memory Rewrite', 'codegeass:memory_rewrite', 0, None, radius=10, duration=300),
    A('imperial_strike', 'Imperial Strike', 'strike', 0, 24, range=4.5, knockback=2.0),
    A('code_charles', 'Stolen Code', 'codegeass:code', 1, None, lives=2, duration=2400, regen=1),
    A('thought_elevator', 'Thought Elevator', 'eruption', 1, 40, range=24, radius=5, launch=1.0),
    A('ragnarok', 'Ragnarök Connection', 'domain', 2, 30, ult=True, radius=12, duration=200, interval=20)],
   ('#F0ECE2', '#4A1A3A'), ('Emperor', 'Code Bearer', 'Ragnarök'), 'Charles zi Britannia, 98th Emperor', tags=(GEASS, ROYAL), boss=True,
   immortal=True, desc='The 98th Emperor of the Holy Britannian Empire, who sought to kill God with the Ragnarök Connection.',
   wiki='Charles zi Britannia', held=False)
ch('schneizel', 'Schneizel el Britannia', 'hostile', 8, 200, 7, 7, 0.29, 'officer_pistol',
   dict(outfit='royal', jacket='#F0ECE2', trim='#7A5AA8', hair='#E8D27A', style='short', eyes='#7A6AB0', cape='#4A2A6A', lining='#C8A040'),
   [SHOT, A('perfect_strategy', 'Perfect Strategy', 'mark', 0, None, range=36, count=6, spread=70, effects='glowing:12:0,weakness:10:1'),
    A('chess_master', 'Chess Master', 'field', 1, None, radius=14, duration=200, interval=40, effects='strength:3:1,speed:3:0', on_self=1),
    A('freya_rain', 'F.L.E.I.J.A. Rain', 'barrage', 2, 30, ult=True, count=6, spread=50, range=44, explode=3, cd=1800)],
   ('#F0ECE2', '#7A5AA8'), ('Second Prince', 'Prime Minister', 'Damocles'), 'Schneizel el Britannia', tags=(ROYAL,), boss=True,
   desc='The Second Prince and Prime Minister of Britannia, Lelouch\'s greatest rival at chess and war.',
   pilot=('Gawain', 0.5, 'A pity. Checkmate, Lelouch.'), wiki='Schneizel el Britannia')
ch('cornelia', 'Cornelia li Britannia', 'hostile', 8, 210, 10, 8, 0.32, 'officer_pistol',
   dict(outfit='royal', jacket='#5A2A70', trim='#E0B848', hair='#7A3A8A', style='long', eyes='#7A3A8A', cape='#2A1A3A', lining='#E0B848'),
   [SHOT, A('lance_charge', 'Lance Charge', 'dash', 0, 18, distance=10, knockback=1.6),
    A('witch_of_britannia', 'Witch of Britannia', 'self', 1, None, self_effects='strength:15:1,resistance:15:1'),
    A('glaston_knights', 'Glaston Knights', 'summon', 1, None, entity='codegeass:gloucester_unit', count=2, duration=400),
    A('royal_guard_assault', 'Royal Guard Assault', 'barrage', 2, 14, ult=True, count=10, spread=30, range=32)],
   ('#5A2A70', '#E0B848'), ('Princess', 'Witch of Britannia', 'Viceroy'), 'Cornelia li Britannia, the Witch of Britannia', tags=(ROYAL,),
   boss=True, slim=True, desc='The Second Princess of Britannia and a fearsome battlefield commander.',
   pilot=('Gloucester (Cornelia Version)', 0.6, 'Guilford, Darlton! With me!'), wiki='Cornelia li Britannia')
ch('euphemia', 'Euphemia li Britannia', 'ally', 3, 80, 3, 3, 0.29, None,
   dict(outfit='dress', dress='#E8A8CC', trim='#F2F0EA', hair='#E8A8C8', style='long', eyes='#7A6AB0'),
   [A('special_zone', 'Special Administrative Zone', 'field', 0, None, radius=10, duration=200, interval=40, effects='regeneration:3:1',
      on_self=1),
    A('knight_bond', 'Knight\'s Bond', 'self', 1, None, absorption=20, self_effects='resistance:10:1')],
   ('#E8A8CC', '#F2F0EA'), ('Princess', 'Sub-Viceroy'), 'Euphemia li Britannia', tags=(ROYAL,), slim=True, held=False,
   desc='The kind-hearted Third Princess who proclaimed the Special Administrative Zone of Japan.', wiki='Euphemia li Britannia')
ch('clovis', 'Clovis la Britannia', 'hostile', 4, 90, 4, 4, 0.28, 'officer_pistol',
   dict(outfit='royal', jacket='#F0ECE2', trim='#C8A040', hair='#E8D27A', style='short', eyes='#4A70C0', cape='#8A1A2A'),
   [SHOT, A('purge_order', 'Purge Order', 'summon', 0, None, entity='codegeass:sutherland_unit', count=1, duration=400),
    A('artist_eye', 'Artist\'s Eye', 'mark', 1, None, range=24, count=3, spread=50, effects='glowing:10:0')],
   ('#F0ECE2', '#8A1A2A'), ('Prince', 'Viceroy of Area 11'), 'Clovis la Britannia', tags=(ROYAL,),
   desc='The Third Prince and first Viceroy of Area 11.', wiki='Clovis la Britannia')
ch('guilford', 'Gilbert G.P. Guilford', 'hostile', 6, 150, 9, 7, 0.3, 'officer_sabre',
   dict(outfit='military', jacket='#4A3A6E', trim='#C8A040', hair='#2A2A30', style='short', eyes='#3A3A40', glasses=True, cape='#2A1A3A'),
   [A('spear_of_cornelia', 'Spear of Cornelia', 'dash', 0, 16, distance=10, knockback=1.4), RIFLE,
    A('loyal_guard', 'Loyal Guard', 'self', 1, None, absorption=20, self_effects='resistance:12:1')],
   ('#4A3A6E', '#C8A040'), ('Knight', 'Spear of Cornelia'), 'Gilbert G.P. Guilford, Cornelia\'s knight', tags=(BRIT,),
   desc='Cornelia\'s devoted personal knight.', pilot=('Gloucester', 0.55, 'For Princess Cornelia!'), wiki='Gilbert G.P. Guilford')
ch('darlton', 'Andreas Darlton', 'hostile', 6, 170, 10, 8, 0.28, 'britannian_rifle',
   dict(outfit='military', jacket='#4A3A6E', trim='#C8A040', hair='#5A4A3A', style='short', eyes='#3A3A40', scar=True),
   [RIFLE, A('veteran_charge', 'Veteran\'s Charge', 'dash', 0, 18, distance=8, knockback=1.6), COMMAND],
   ('#4A3A6E', '#5A4A3A'), ('General', 'Glaston Father'), 'Andreas Darlton', tags=(BRIT,),
   desc='Cornelia\'s scarred veteran general and adoptive father of the Glaston Knights.',
   pilot=('Gloucester', 0.55, 'Glaston Knights, attack!'), wiki='Andreas Darlton')

# =================================================================================== Knights of the Round
ch('bismarck', 'Bismarck Waldstein', 'hostile', 10, 380, 15, 10, 0.32, 'bismarck_sword',
   dict(outfit='round', jacket='#E8E4DA', cape='#2A2A6A', hair='#8A6A3A', style='long', eyes='#3A5A8A', scar=True, geass='left'),
   [A('excalibur_slash', 'Excalibur Slash', 'slash', 0, 24, range=6, count=1, width=2.0, knockback=1.8),
    A('future_sight', 'Geass: The Eye of Prophecy', 'codegeass:future_sight', 0, None, dodges=12, duration=400, strength=1),
    A('knight_of_one', 'Knight of One', 'self', 1, None, self_effects='strength:20:2,resistance:20:1'),
    A('round_command', 'Knights of the Round', 'field', 1, None, radius=12, duration=200, interval=40, effects='strength:3:1', on_self=1),
    A('excalibur_beam', 'Excalibur Flash', 'beam', 2, 70, ult=True, range=40, width=1.6, pierce=1, explode=2)],
   ('#E8E4DA', '#2A2A6A'), ('Knight of One', 'Eye of Prophecy', 'Galahad'), 'Bismarck Waldstein, Knight of One', tags=(ROUND, GEASS),
   boss=True, desc='The Knight of One, strongest of the Knights of the Round, whose sealed left eye sees the future.',
   pilot=('Galahad', 0.65, 'I have seen this future already.'), wiki='Bismarck Waldstein')
ch('gino', 'Gino Weinberg', 'hostile', 8, 220, 11, 8, 0.35, 'tristan_polearm',
   dict(outfit='round', jacket='#E8E4DA', cape='#B83A6A', hair='#E8D27A', style='spiky', eyes='#4A70C0'),
   [A('polearm_sweep', 'Polearm Sweep', 'cone', 0, 16, range=6, angle=120),
    A('knight_of_three', 'Knight of Three', 'self', 1, None, self_effects='strength:15:1,speed:15:2'),
    A('fortress_dive', 'Fortress Dive', 'dash', 1, 26, distance=16, knockback=2.2),
    A('meteor_dive', 'Meteor Dive', 'eruption', 2, 50, ult=True, range=30, radius=5, launch=1.0)],
   ('#E8E4DA', '#B83A6A'), ('Knight of Three', 'Tristan Pilot', 'Air Ace'), 'Gino Weinberg, Knight of Three', tags=(ROUND,), boss=True,
   desc='The cheerful Knight of Three, ace of the transforming Tristan.', pilot=('Tristan', 0.6, 'Tristan, let\'s fly!'),
   wiki='Gino Weinberg')
ch('anya', 'Anya Alstreim', 'hostile', 8, 210, 10, 9, 0.3, None,
   dict(outfit='round', jacket='#E8A8CC', cape='#C83A5A', hair='#E8A8C8', style='ponytail', eyes='#C83A5A'),
   [A('blog', 'Record', 'mark', 0, None, range=30, count=4, spread=60, effects='glowing:12:0'),
    A('mordred_shield', 'Blaze Luminous Shield', 'infinity', 1, None, duration=140, radius=4, absorption=30),
    A('stark_hadron', 'Stark Hadron Cannon', 'beam', 2, 80, ult=True, range=52, width=1.8, explode=3, pierce=1)],
   ('#E8A8CC', '#B01E2A'), ('Knight of Six', 'Mordred Pilot', 'Marianne\'s Vessel'), 'Anya Alstreim, Knight of Six', tags=(ROUND,),
   boss=True, slim=True, held=False, desc='The expressionless Knight of Six, pilot of the fortress-like Mordred.',
   pilot=('Mordred', 0.65, 'Target... found.'), wiki='Anya Alstreim')
ch('luciano', 'Luciano Bradley', 'hostile', 8, 230, 12, 8, 0.34, 'luciano_knife',
   dict(outfit='round', jacket='#3A3A44', cape='#5A2A3A', hair='#C8A070', style='spiky', eyes='#8A2A3A'),
   [A('vampire_knife', 'Vampire\'s Knife', 'slash', 0, 16, range=5, count=3, width=0.8, lifesteal=0.4),
    A('bloodlust', 'Bloodlust', 'self', 1, None, self_effects='strength:15:2,speed:15:1'),
    A('percival_drill', 'Percival Drill', 'strike', 1, 30, range=5, knockback=1.6, crit=1.6, chance=0.4),
    A('vampire_of_britannia', 'Vampire of Britannia', 'pull', 2, 40, ult=True, radius=10, pull=1.4, lifesteal=0.8)],
   ('#3A3A44', '#8A2A3A'), ('Knight of Ten', 'Vampire of Britannia'), 'Luciano Bradley, Knight of Ten', tags=(ROUND,), boss=True,
   desc='The sadistic Knight of Ten, the Vampire of Britannia.', pilot=('Percival', 0.6, 'I\'ll take your life, Kallen!'),
   wiki='Luciano Bradley')
ch('monica', 'Monica Krushevsky', 'hostile', 7, 190, 10, 8, 0.32, 'officer_sabre',
   dict(outfit='round', jacket='#E8E4DA', cape='#3A7A4A', hair='#E8D27A', style='long', eyes='#4A8A60'),
   [A('round_sabre', 'Round Sabre', 'slash', 0, 16, range=5, count=2, width=1.2),
    A('knight_of_twelve', 'Knight of Twelve', 'self', 1, None, self_effects='strength:12:1,resistance:12:1'),
    A('flower_fall', 'Florence Barrage', 'barrage', 2, 14, ult=True, count=10, spread=30, range=30)],
   ('#E8E4DA', '#3A7A4A'), ('Knight of Twelve', 'Florence Pilot'), 'Monica Krushevsky, Knight of Twelve', tags=(ROUND,), slim=True,
   desc='The Knight of Twelve.', wiki='Monica Krushevsky')
ch('dorothea', 'Dorothea Ernst', 'hostile', 7, 200, 11, 8, 0.32, 'officer_sabre',
   dict(outfit='round', jacket='#E8E4DA', cape='#4A3A2A', hair='#2A2A30', style='short', eyes='#3A2A1A', skin='#B8865A'),
   [A('palomides_lance', 'Palomides Lance', 'dash', 0, 18, distance=10, knockback=1.6),
    A('knight_of_four', 'Knight of Four', 'self', 1, None, self_effects='strength:12:1,resistance:12:1'),
    A('round_strike', 'Round Strike', 'strike', 2, 40, ult=True, range=5, knockback=2.4)],
   ('#E8E4DA', '#4A3A2A'), ('Knight of Four', 'Palomides Pilot'), 'Dorothea Ernst, Knight of Four', tags=(ROUND,), slim=True,
   desc='The Knight of Four.', wiki='Dorothea Ernst')
ch('nonette', 'Nonette Enneagram', 'hostile', 7, 200, 11, 8, 0.33, 'officer_sabre',
   dict(outfit='round', jacket='#E8E4DA', cape='#2A6A8A', hair='#C8A040', style='bob', eyes='#4A70C0'),
   [A('round_sabre', 'Round Sabre', 'slash', 0, 16, range=5, count=2, width=1.2),
    A('knight_of_nine', 'Knight of Nine', 'self', 1, None, self_effects='strength:12:1,speed:12:1'),
    A('wave_cannon', 'Wave Cannon', 'beam', 2, 50, ult=True, range=40, width=1.2, pierce=1)],
   ('#E8E4DA', '#2A6A8A'), ('Knight of Nine', 'Lord of the Seas'), 'Nonette Enneagram, Knight of Nine', tags=(ROUND,), slim=True,
   desc='The Knight of Nine and Cornelia\'s old mentor.', wiki='Nonette Enneagram')
ch('jeremiah', 'Jeremiah Gottwald', 'hostile', 8, 260, 12, 9, 0.33, 'jeremiah_blades',
   dict(outfit='military', jacket='#3A4A6E', trim='#D8B040', hair='#3A8A8A', style='short', eyes='#D88A2A', jeremiah=True, cape='#2A2A4A'),
   [A('arm_blades', 'Arm Blades', 'slash', 0, 18, range=5, count=2, width=1.4),
    A('orange', 'Operation Orange', 'self', 0, None, self_effects='strength:10:1'),
    A('geass_canceller', 'Geass Canceller', 'codegeass:geass_canceller', 1, None, radius=12),
    A('cyborg_body', 'Cyborg Body', 'self', 1, None, absorption=30, self_effects='resistance:15:1'),
    A('loyalty', 'Loyalty, Your Majesty!', 'dash', 2, 46, ult=True, distance=16, knockback=2.6)],
   ('#D88A2A', '#3A8A8A'), ('Margrave', 'Cyborg', 'Loyal Knight'), 'Jeremiah Gottwald, the Orange', tags=(BRIT,), boss=True,
   desc='A disgraced Purist margrave rebuilt as a cyborg with a Geass Canceller in his left eye, fiercely loyal to the vi Britannia line.',
   pilot=('Siegfried', 0.6, 'Zeroooo! I will have my revenge!'), wiki='Jeremiah Gottwald')
ch('villetta', 'Villetta Nu', 'hostile', 5, 120, 7, 5, 0.32, 'officer_pistol',
   dict(outfit='military', jacket='#3A4A6E', trim='#D8B040', hair='#C8D0D8', style='short', eyes='#C89A3A', skin='#A8784A'),
   [SHOT, ROLL, A('purist_assault', 'Purist Assault', 'barrage', 1, 6, count=6, spread=12, range=30)],
   ('#3A4A6E', '#C8D0D8'), ('Purist', 'Baroness'), 'Villetta Nu', tags=(BRIT,), slim=True,
   desc='A Purist Faction pilot who rose to baroness.', pilot=('Sutherland', 0.55, 'I\'ll find out who Zero really is!'), wiki='Villetta Nu')
ch('kewell', 'Kewell Soresi', 'hostile', 4, 100, 7, 5, 0.31, 'britannian_rifle',
   dict(outfit='military', jacket='#3A4A6E', trim='#D8B040', hair='#3A8AC8', style='short', eyes='#3A3A40'),
   [RIFLE, ROLL],
   ('#3A4A6E', '#3A8AC8'), ('Purist', 'Pilot'), 'Kewell Soresi', tags=(BRIT,), desc='A Purist officer loyal to Jeremiah.',
   pilot=('Sutherland', 0.5, 'Purists, attack!'), wiki='Kewell Soresi')
ch('lloyd', 'Lloyd Asplund', 'ally', 3, 70, 3, 3, 0.28, None,
   dict(outfit='lab', hair='#B8C0D8', style='short', eyes='#4A70C0', glasses=True),
   [A('special_dispatch', 'Special Dispatch', 'summon', 0, None, entity='codegeass:sutherland_ally', count=1, duration=300),
    A('float_unit', 'Float Unit Test', 'self', 1, None, self_effects='slow_falling:15:0,jump_boost:15:2')],
   ('#F2F2F4', '#B8C0D8'), ('Earl of Pudding', 'Engineer'), 'Lloyd Asplund', held=False,
   desc='The eccentric earl who built the Lancelot.', wiki='Lloyd Asplund')
ch('cecile', 'Cécile Croomy', 'ally', 3, 70, 4, 3, 0.29, None,
   dict(outfit='military', jacket='#3A4A6E', trim='#D8B040', hair='#3A4A7A', style='long', eyes='#3A3A40'),
   [A('blueberry_rice_ball', 'Blueberry Rice Ball', 'self', 0, None, heal=20, self_effects='nausea:4:0,regeneration:6:1'),
    A('support_lancelot', 'Lancelot Support', 'field', 1, None, radius=8, duration=160, interval=40, effects='resistance:3:0', on_self=1)],
   ('#3A4A6E', '#3A4A7A'), ('Engineer', 'Pilot'), 'Cécile Croomy', slim=True, held=False,
   desc='Lloyd\'s assistant and the Lancelot team\'s co-engineer.', wiki='Cécile Croomy')

# =================================================================================== the Geass Order
ch('vv', 'V.V.', 'hostile', 9, 220, 8, 7, 0.28, None,
   dict(outfit='royal', jacket='#F2F0EA', trim='#C8A040', hair='#E8D27A', style='long', eyes='#7A6AB0', sigil=True),
   [A('code_vv', 'The Code', 'codegeass:code', 0, None, lives=3, duration=2400, regen=1),
    A('order_children', 'Children of the Order', 'summon', 0, None, entity='codegeass:geass_order_child', count=2, duration=400),
    A('siegfried_spin', 'Siegfried Spin', 'dash', 1, 30, distance=14, knockback=2.2),
    A('thought_elevator_vv', 'Thought Elevator', 'eruption', 2, 50, ult=True, range=26, radius=5, launch=1.2)],
   ('#F2F0EA', '#E0102A'), ('Order Head', 'Code Bearer', 'Immortal'), 'V.V., head of the Geass Order', tags=(GEASS, ORDER), boss=True,
   immortal=True, slim=True, held=False, desc='Charles\'s twin brother, an immortal child who leads the Geass Order.',
   pilot=('Siegfried', 0.6, 'You will not get in our way.'), wiki='V.V.')
ch('mao', 'Mao', 'hostile', 6, 120, 6, 4, 0.31, 'officer_pistol',
   dict(outfit='suit', jacket='#F2F2F4', tie='#3A3A40', hair='#E8E4DA', style='short', eyes='#E0102A', visor='#1A1A22', geass='both'),
   [A('mind_read', 'Geass: Mind Reading', 'codegeass:mind_read', 0, None, radius=18, duration=300),
    SHOT,
    A('cc_obsession', 'C.C.! C.C.! C.C.!', 'field', 1, 4, radius=8, duration=120, interval=20, effects='nausea:3:0,weakness:3:0'),
    A('runaway_minds', 'Runaway Geass', 'codegeass:mind_read', 2, None, ult=True, radius=30, duration=600)],
   ('#F2F2F4', '#E0102A'), ('Mind Reader', 'Runaway Geass'), 'Mao, the mind reader', tags=(GEASS, ORDER), boss=True,
   desc='A former contractor of C.C. whose Geass reads every mind within 500 metres and can no longer be switched off.', wiki='Mao')
ch('geass_order_child', 'Geass Order Child', 'hostile', 2, 40, 4, 2, 0.32, 'combat_knife',
   dict(outfit='royal', jacket='#2A2A30', trim='#E0102A', hair='#E8E4DA', style='short', eyes='#E0102A', geass='left'),
   [A('order_strike', 'Order Strike', 'strike', 0, 8, range=3.5),
    A('borrowed_geass', 'Borrowed Geass', 'codegeass:time_freeze', 1, None, radius=6, duration=30, strain=2)],
   ('#2A2A30', '#E0102A'), ('Test Subject', 'Geass Bearer'), 'Geass Order Child', tags=(GEASS, ORDER), spawn=dict(where='dark', weight=2),
   desc='One of the children the Geass Order trains and experiments on.')

# =================================================================================== troops (spawning enemies and allies)
ch('britannian_soldier', 'Britannian Soldier', 'hostile', 2, 40, 5, 4, 0.3, 'britannian_rifle',
   dict(outfit='military', jacket='#4A4A5A', trim='#9A9AA2', hair='#5A4A3A', style='short', eyes='#3A3A40', visor='#2A2A34'),
   [RIFLE, A('grenade', 'Grenade', 'projectile', 0, 10, range=18, explode=1)],
   ('#4A4A5A', '#9A9AA2'), ('Infantry', 'Veteran'), 'Britannian Soldier', tags=(BRIT,), spawn=dict(where='plains', weight=4, min=2, max=3),
   desc='A rank-and-file soldier of the Britannian Army.', pilot=('Sutherland', 0.4, None))
ch('purist_officer', 'Purist Officer', 'hostile', 3, 60, 6, 5, 0.3, 'officer_pistol',
   dict(outfit='military', jacket='#3A4A6E', trim='#D8B040', hair='#8A6A3A', style='short', eyes='#3A3A40'),
   [SHOT, ROLL, COMMAND], ('#3A4A6E', '#D8B040'), ('Officer', 'Purist'), 'Purist Officer', tags=(BRIT,),
   spawn=dict(where='mountain', weight=2), desc='An officer of the Purist Faction.', pilot=('Gloucester', 0.4, None))
ch('black_knights_soldier', 'Black Knights Soldier', 'ally', 2, 40, 5, 4, 0.3, 'black_knights_rifle',
   dict(outfit='military', jacket='#1E1E26', trim='#7A6AA8', hair='#2A2230', style='short', eyes='#3A2A1A', visor='#5A4A7A'),
   [RIFLE, ROLL], ('#1E1E26', '#7A6AA8'), ('Recruit', 'Veteran'), 'Black Knights Soldier', tags=(BK,),
   desc='A soldier of the Order of the Black Knights.', pilot=('Burai', 0.4, None))
ch('jlf_soldier', 'JLF Soldier', 'hostile', 2, 40, 5, 4, 0.3, 'black_knights_rifle',
   dict(outfit='military', jacket='#4A5040', trim='#2A2E24', hair='#1A1A1E', style='short', eyes='#2A2A30'),
   [RIFLE, A('banzai', 'Banzai Charge', 'dash', 0, 10, distance=8)], ('#4A5040', '#2A2E24'), ('Partisan', 'Veteran'),
   'Japan Liberation Front Soldier', spawn=dict(where='forest', weight=3, min=1, max=3),
   desc='A partisan of the Japan Liberation Front.', pilot=('Burai', 0.4, None))
ch('chinese_soldier', 'Chinese Federation Soldier', 'hostile', 2, 40, 5, 4, 0.3, 'britannian_rifle',
   dict(outfit='chinese', jacket='#5A6A48', trim='#C04030', hair='#1A1A1E', style='short', eyes='#2A2A30'),
   [RIFLE, A('spear_thrust', 'Spear Thrust', 'dash', 0, 10, distance=6)], ('#5A6A48', '#C04030'), ('Infantry', 'Guard'),
   'Chinese Federation Soldier', spawn=dict(where='badlands', weight=3, min=1, max=3),
   desc='A soldier of the Chinese Federation.', pilot=('Gun-Ru', 0.4, None))
ch('sayoko_double', 'Sayoko (Body Double)', 'summon', 3, 40, 6, 3, 0.36, 'sayoko_kunai',
   dict(outfit='maid', hair='#1A1A22', style='bob', eyes='#2A2A30'),
   [A('kunai_toss', 'Kunai Toss', 'barrage', 0, 5, count=3, spread=14, range=20)], ('#1E1E26', '#F2F0EA'), ('Double',), 'Sayoko\'s double',
   slim=True)
