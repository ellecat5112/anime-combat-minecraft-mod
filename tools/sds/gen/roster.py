"""The hand-built core of the Seven Deadly Sins pack: the Sins, the Ten Commandments, the Four
Archangels, the great Holy Knights and the Four Knights of the Apocalypse.

Every character grows through stages (0 = base, 1 = first awakening, 2 = full power). A stage's
abilities unlock with that stage's quest, and the character's weapon evolves when the stage's
first ability unlocks. `forms` are transformations: separate entities the character mob turns into
mid-fight (Meliodas into Demon Mode and then Assault Mode, Escanor into The One), each with its own
skin, size and stats, and each spawnable on its own. Technique names come from the wiki.
"""


def A(id, name, beh, stage, dmg=None, ult=False, res=None, cd=None, **params):
    return dict(id=id, name=name, behavior=beh, stage=stage, damage=dmg, ultimate=ult, resource=res, cooldown=cd, params=params)


def F(id, name, at, shout, skin=None, scale=None, mult=1.3, stage=None, height=None, boss=None):
    """A transformation. `at`: health fraction that triggers it. `skin`: changes to the base skin spec.
    `mult`: health/attack multiplier. `stage`: weapon stage the form starts with."""
    return dict(id=id, name=name, at=at, shout=shout, skin=skin or {}, scale=scale, mult=mult, stage=stage, height=height, boss=boss)


C = []


def ch(id, name, faction, grade, hp, atk, arm, spd, weapon, skin, abilities, palette, stages, title=None, boss=False,
       spawn=None, desc='', forms=(), held=True, tags=(), slim=False, scale=1.0, wiki=None, summons=()):
    C.append(dict(id=id, name=name, faction=faction, grade=grade, health=hp, attack=atk, armor=arm, speed=spd,
                  weapon=weapon, skin=skin, abilities=abilities, palette=palette, stages=tuple(stages), title=title or name,
                  boss=boss, spawn=spawn, desc=desc, forms=list(forms), held=held, tags=tags, slim=slim, scale=scale,
                  wiki=wiki or name, summons=list(summons)))


SIN = 'sds/sin'
CMD = 'sds/commandment'
KNIGHT = 'sds/holy_knight'
GODDESS = 'sds/goddess'

# =================================================================================== Seven Deadly Sins
ch('meliodas', 'Meliodas', 'ally', 9, 420, 16, 12, 0.36, 'lostvayne',
   dict(outfit='vest', top='#F2F0EA', bottom='#1C1C22', vest='#1C1C22', hair='#E8D27A', style='spiky', eyes='#2E9A4A', tie='#2E6A3A'),
   [A('full_counter', 'Full Counter', 'repulse', 0, 22, range=8, radius=3, knockback=2.8),
    A('shiden_issen', 'Shiden Issen', 'slash', 0, 20, range=6, count=2),
    A('counter_vanish', 'Counter Vanish', 'freeze_frame', 0, 8, range=10, duration=40),
    A('jitsuzo_bunshin', 'Lostvayne: Jitsuzo Bunshin', 'summon', 1, None, entity='sds:meliodas_phantom', count=2, duration=300),
    A('hellblaze', 'Hellblaze', 'eruption', 1, 34, range=26, radius=4, fire_seconds=6),
    A('enchantment_hellblaze', 'Enchantment: Hellblaze', 'self', 1, None, self_effects='strength:15:2,fire_resistance:15:0'),
    A('kami_chigiri', 'Kami Chigiri', 'barrage', 2, 18, count=10, spread=30, range=12),
    A('trillion_dark', 'Trillion Dark', 'beam', 2, 70, range=40, width=1.4),
    A('assault_mode', 'Assault Mode', 'self', 2, None, heal=40, absorption=30, self_effects='strength:20:3,speed:20:2,resistance:20:1'),
    A('revenge_counter', 'Revenge Counter', 'repulse', 2, 120, ult=True, range=20, radius=6, knockback=4, launch=1.0)],
   ('#1A1A22', '#6A2AA0'), ('Sin of Wrath', 'Demon Mark', 'Assault Mode'), 'Meliodas, the Dragon\'s Sin of Wrath', tags=(SIN,),
   desc='Captain of the Seven Deadly Sins and eldest son of the Demon King.',
   forms=[F('meliodas_demon', 'Meliodas (Demon Mode)', 0.6, 'You asked for it.', dict(demon_mark=True, demon_eyes=True), stage=1),
          F('meliodas_assault', 'Meliodas (Assault Mode)', 0.3, 'Assault Mode.', dict(demon_mark=True, demon_eyes=True, marks='#140A12', top='#1C1C22'),
            mult=1.7, stage=2, boss=True)])
ch('diane', 'Diane', 'ally', 8, 460, 17, 14, 0.3, 'gideon',
   dict(outfit='dress', dress='#3A7A4A', top='#3A7A4A', bottom='#3A7A4A', hair='#8A4A1E', style='ponytail', eyes='#6A3A1A', skirt='4'),
   [A('sand_whirl', 'Sand Whirl', 'vortex', 0, 14, radius=4),
    A('gideon_smash', 'Gideon Smash', 'strike', 0, 24, range=5, knockback=1.6),
    A('heavy_metal', 'Heavy Metal', 'self', 0, None, self_effects='resistance:12:2,slowness:12:0'),
    A('ground_gladius', 'Ground Gladius', 'construct', 1, 34, shape='spikes', range=20, height=4, block='minecraft:stone'),
    A('double_hammer', 'Double Hammer', 'slam', 1, 38, distance=6, radius=5),
    A('rising_meteor', 'Rising Meteor', 'eruption', 1, 32, range=20, radius=4, launch=1.0),
    A('drole_dance', "Drole's Dance", 'field', 2, 16, radius=7, duration=120, effects='slowness:4:2'),
    A('diamond_tower', 'Diamond Tower', 'infinity', 2, None, duration=160, radius=4, absorption=40),
    A('mother_catastrophe', 'Mother Catastrophe', 'eruption', 2, 110, ult=True, range=30, radius=7, launch=1.2, explode=3)],
   ('#8A6A4A', '#E8C040'), ('Human Size', 'Giant', "Drole's Trial"), "Diane, the Serpent's Sin of Envy", tags=(SIN,), slim=True,
   desc='A giant girl and the Serpent\'s Sin of Envy, who shrinks to human size with Merlin\'s pills.',
   forms=[F('diane_giant', 'Diane (Giant)', 0.65, 'No more holding back!', scale=3.0, height=5.4, stage=1, mult=1.6),
          F('diane_awakened', "Diane (Drole's Trial)", 0.3, 'King Drole, lend me your strength!', dict(style='bob'), scale=3.0, height=5.4,
            stage=2, mult=2.0, boss=True)])
ch('ban', 'Ban', 'ally', 8, 400, 15, 10, 0.36, 'courechouse',
   dict(outfit='jacket', jacket='#8E1A1A', top='#1C1C22', bottom='#1C1C22', hair='#E6E6EA', style='spiky', eyes='#C8202C', sleeve='12'),
   [A('snatch', 'Snatch', 'pull', 0, 14, radius=8, pull=1.4, lifesteal=0.6),
    A('physical_hunt', 'Physical Hunt', 'pull', 0, 20, radius=10, lifesteal=0.8, effects='weakness:8:1'),
    A('undying', 'Undying Regeneration', 'self', 0, None, heal=50, self_effects='regeneration:8:2'),
    A('fox_hunt', 'Fox Hunt', 'barrage', 1, 16, count=8, spread=26, range=20),
    A('hunter_fest', 'Hunter Fest', 'self', 1, None, self_effects='strength:20:2,speed:20:1'),
    A('banishing_kill', 'Banishing Kill', 'dash', 1, 34, distance=12),
    A('crazy_hunt', 'Crazy Hunt', 'cone', 2, 46, range=8, angle=90),
    A('assault_hunt', 'Assault Hunt', 'strike', 2, 60, range=5),
    A('gift', 'Gift', 'self', 2, None, ult=True, heal=200, absorption=60, self_effects='regeneration:20:3,resistance:20:2')],
   ('#C8202C', '#E6E6EA'), ('Bandit', 'Snatch', 'Purgatory'), "Ban, the Fox's Sin of Greed", tags=(SIN,),
   desc='An immortal bandit, the Fox\'s Sin of Greed, who once walked out of Purgatory.',
   forms=[F('ban_purgatory', 'Ban (Purgatory)', 0.35, "I came back from Purgatory. You think you can kill me?", dict(outfit='bare', marks='#5A0A10'),
            stage=2, mult=1.6, boss=True)])
ch('king', 'King', 'ally', 8, 300, 12, 8, 0.36, 'chastiefol',
   dict(outfit='casual', top='#E8C86A', bottom='#2A3A5A', hair='#C86A1E', style='short', eyes='#6A3A1A', sleeve='12'),
   [A('bumblebee', 'Form Three: Bumblebee', 'dash', 0, 18, distance=12),
    A('guardian', 'Form Two: Guardian', 'infinity', 0, None, duration=120, radius=3, absorption=30),
    A('fossilization', 'Form Three: Fossilization', 'freeze_frame', 0, 10, range=16, duration=60, freeze_seconds=4),
    A('sunflower', 'Form Four: Sunflower', 'beam', 1, 44, range=40, width=1.2),
    A('increase', 'Form Five: Increase', 'barrage', 1, 14, count=12, spread=30, range=30),
    A('pollen_garden', 'Form Eight: Pollen Garden', 'field', 1, 10, radius=6, duration=100, effects='poison:4:1', on_self=0),
    A('fall_of_heaven', 'Fall of Heaven', 'eruption', 2, 70, range=34, radius=6),
    A('tyrant_tempest', 'Tyrant Tempest', 'vortex', 2, 50, range=30, radius=6),
    A('disaster', 'Disaster', 'domain', 2, 30, ult=True, radius=12, duration=160, effects='poison:6:2,slowness:6:1')],
   ('#5AB04A', '#E8C86A'), ('Grizzly', 'Disaster', 'Fairy King'), "King, the Grizzly's Sin of Sloth", tags=(SIN,),
   desc='Harlequin, the Fairy King, and the Grizzly\'s Sin of Sloth.',
   forms=[F('king_fairy_king', 'King (Fairy King Harlequin)', 0.35, 'As the Fairy King, I will protect everyone!', dict(fairy=True, top='#F2F0EA'),
            stage=2, mult=1.8, boss=True)])
ch('gowther', 'Gowther', 'ally', 7, 260, 11, 8, 0.34, 'herritt',
   dict(outfit='robe', robe='#3A2A5A', trim='#E8C040', hair='#C060B8', style='bob', eyes='#E8C040', glasses=True),
   [A('nightmare_teller', 'Nightmare Teller', 'swap', 0, 10, range=20, effects='nausea:8:0,blindness:4:0'),
    A('searchlight', 'Searchlight', 'mark', 0, 6, range=30, duration=300),
    A('blackout', 'Blackout', 'freeze_frame', 0, 8, range=16, duration=60),
    A('blackout_arrow', 'Blackout Arrow', 'projectile', 1, 24, range=40, effects='slowness:6:2'),
    A('jack', 'Jack', 'swap', 1, 12, range=20),
    A('gatling_jack', 'Gatling Jack', 'barrage', 1, 12, count=12, spread=30, range=30),
    A('lost_world', 'Lost World', 'field', 2, 14, radius=7, duration=120, effects='nausea:5:0,weakness:5:2'),
    A('kill_switch', 'Kill Switch', 'beam', 2, 80, ult=True, range=40, width=1.0)],
   ('#C060E8', '#F8F0FF'), ('Doll', 'Invasion', 'Awakened'), "Gowther, the Goat's Sin of Lust", tags=(SIN,),
   desc='A doll made by a demon, the Goat\'s Sin of Lust, who can rewrite minds.')
ch('merlin', 'Merlin', 'ally', 9, 300, 12, 8, 0.34, 'aldan',
   dict(outfit='robe', robe='#1C1C22', trim='#E8A020', hair='#1C1C22', style='long', eyes='#E8A020', top='#1C1C22'),
   [A('shunkan_ido', 'Shunkan Ido', 'blink', 0, 0, distance=18),
    A('fire_storm', 'Fire Storm', 'vortex', 0, 20, radius=5, fire_seconds=4),
    A('magic_cancel', 'Magic Cancel', 'freeze_frame', 0, 6, range=14, duration=60),
    A('perfect_cube', 'Perfect Cube', 'infinity', 1, None, duration=160, radius=4, absorption=40),
    A('wave_dragon', 'Wave Dragon', 'beam', 1, 40, range=36, width=1.4),
    A('exterminate_ray', 'Exterminate Ray', 'barrage', 1, 16, count=10, spread=20, range=34),
    A('power_amplify', 'Power Amplify', 'self', 1, None, self_effects='strength:20:2,haste:20:1'),
    A('endless_whirl', 'Endless Whirl', 'vortex', 2, 46, range=30, radius=6),
    A('infinity', 'Infinity', 'self', 2, None, heal=40, absorption=40, self_effects='regeneration:20:2,resistance:20:2'),
    A('chrono_coffin', 'Chrono Coffin', 'freeze_frame', 2, 30, ult=True, range=20, duration=120, freeze_seconds=8)],
   ('#E8A020', '#6A2AA0'), ('Mage', 'Infinity', "Belialuin's Daughter"), "Merlin, the Boar's Sin of Gluttony", tags=(SIN,), slim=True,
   desc='The greatest mage in Britannia, the Boar\'s Sin of Gluttony.')
ch('escanor', 'Escanor', 'ally', 9, 380, 18, 12, 0.32, 'rhitta',
   dict(outfit='vest', top='#F2F0EA', bottom='#5A3A22', vest='#5A3A22', hair='#2A1E14', style='bangs', eyes='#3A2A1A', moustache='#2A1E14'),
   [A('super_slash', 'Super Slash', 'slash', 0, 24, range=8),
    A('pride', 'Who Decided That?', 'self', 0, None, self_effects='strength:12:1,resistance:12:1'),
    A('cruel_sun', 'Cruel Sun', 'projectile', 1, 44, range=34, explode=2.5, fire_seconds=8),
    A('pride_flare', 'Pride Flare', 'area_burst', 1, 50, radius=6, fire_seconds=6),
    A('divine_sword', 'Divine Sword Escanor', 'slash', 1, 60, range=10, width=2),
    A('divine_spear', 'Divine Spear Escanor', 'beam', 2, 80, range=50, width=1.6, fire_seconds=6),
    A('the_one', 'The One', 'self', 2, None, heal=80, absorption=40, self_effects='strength:30:4,resistance:30:2,fire_resistance:30:0'),
    A('crazy_prominence', 'Crazy Prominence', 'barrage', 2, 30, count=10, spread=30, range=30, fire_seconds=6),
    A('final_prominence', 'The One: Ultimate - Final Prominence', 'eruption', 2, 160, ult=True, range=40, radius=8, explode=4, fire_seconds=10)],
   ('#FFB020', '#FFF4A0'), ('Night', 'Sunshine', 'The One'), "Escanor, the Lion's Sin of Pride", tags=(SIN,),
   desc='Weak at night; by noon the strongest man alive. The Lion\'s Sin of Pride.',
   forms=[F('escanor_sunshine', 'Escanor (Sunshine)', 0.65, 'Who decided that?', dict(outfit='bare', skin='#E8B890'), scale=1.25, height=2.3, stage=1, mult=1.6),
          F('escanor_the_one', 'Escanor (The One)', 0.3, 'The One... Escanor.', dict(outfit='bare', skin='#F0C890', marks='#E8A020'), scale=1.35,
            height=2.5, stage=2, mult=2.2, boss=True)])
ch('elizabeth_liones', 'Elizabeth Liones', 'ally', 7, 240, 8, 8, 0.34, None,
   dict(outfit='dress', dress='#F2F0EA', top='#F2F0EA', bottom='#F2F0EA', hair='#E8E8F0', style='long', eyes='#3A6AD0', trim='#E8C040'),
   [A('healing', 'Healing', 'self', 0, None, heal=40, self_effects='regeneration:10:1'),
    A('ark', 'Ark', 'projectile', 0, 18, range=30, effects='glowing:6:0'),
    A('tranquilize', 'Tranquilize', 'freeze_frame', 1, 6, range=14, duration=60),
    A('let_there_be_light', 'Let There Be Light', 'area_burst', 1, 30, radius=7),
    A('perfect_time', 'Perfect Time', 'field', 2, 0, radius=8, duration=120, effects='regeneration:4:2', on_self=1),
    A('time_regression', 'Time Regression Spell', 'self', 2, None, ult=True, heal=200, absorption=40)],
   ('#FFFDF0', '#F0C030'), ('Princess', 'Goddess', 'Supreme Deity\'s Daughter'), 'Elizabeth Liones, the Goddess', held=False, slim=True, tags=(GODDESS,),
   desc='Third princess of Liones and the reincarnation of the goddess Elizabeth.',
   forms=[F('elizabeth_goddess', 'Elizabeth (Awakened Goddess)', 0.4, 'I remember everything now.', dict(goddess=True, fairy=True), mult=1.6)])
ch('hawk', 'Hawk', 'ally', 3, 80, 4, 6, 0.3, None, None,
   [A('rolling_ham_attack', 'Rolling Ham Attack', 'dash', 0, 10, distance=8),
    A('chorizo_strike', 'Chorizo Strike', 'strike', 0, 12, range=3),
    A('super_pork_loin', 'Super Pork-Loin Illusion', 'swap', 1, 4, range=12),
    A('final_pork_stomping', 'Final Pork Stomping', 'slam', 1, 20, distance=6, radius=3),
    A('atomic_chorizo', 'Atomic Chorizo', 'area_burst', 2, 30, ult=True, radius=4)],
   ('#F2B4B4', '#1C1C22'), ('Scrap Disposal', 'Captain', 'Transpork'), 'Hawk, Captain of the Order of Scraps Disposal', held=False)

# =================================================================================== Ten Commandments
ch('zeldris', 'Zeldris', 'hostile', 9, 460, 17, 13, 0.36, 'zeldris_sword',
   dict(outfit='knight', plate='#1C1C22', trim='#8E1A1A', cape='#1C1C22', hair='#1C1C22', style='spiky', eyes='#1C1C22'),
   [A('shiden_issen', 'Shiden Issen', 'slash', 0, 24, range=6, count=2),
    A('hellblaze', 'Hellblaze', 'eruption', 0, 30, range=24, radius=4, fire_seconds=6),
    A('ominous_bind', 'Ominous Bind', 'pull', 1, 24, radius=10, pull=1.8),
    A('ominous_nebula', 'Ominous Nebula', 'vortex', 1, 40, range=30, radius=6, pull=0.8),
    A('god', 'God', 'freeze_frame', 1, 20, range=16, duration=60, freeze_seconds=4),
    A('kuro_mikazuchi', 'Kuro-Mikazuchi', 'beam', 2, 80, range=40, width=1.4),
    A('dies_irae', 'Dies Irae', 'repulse', 2, 110, ult=True, range=20, radius=6, knockback=3.5)],
   ('#1C1C22', '#8E1A1A'), ('Piety', 'Demon Mark', 'Demon King\'s Power'), 'Zeldris of Piety', tags=(CMD,), boss=True,
   spawn=dict(where='dark', weight=1), desc='Youngest son of the Demon King and leader of the Ten Commandments.',
   forms=[F('zeldris_demon', 'Zeldris (Demon King\'s Grace)', 0.35, 'Ominous Nebula.', dict(demon_mark=True, demon_eyes=True, marks='#140A12'),
            stage=1, mult=1.6)])
ch('estarossa', 'Estarossa', 'hostile', 9, 440, 17, 12, 0.36, None,
   dict(outfit='knight', plate='#2A2A30', trim='#6A2AA0', cape='#2A2A30', hair='#E6E6EA', style='bangs', eyes='#1C1C22'),
   [A('full_counter', 'Full Counter', 'repulse', 0, 20, radius=3, knockback=2.4),
    A('darkness', 'Darkness', 'projectile', 0, 22, range=30),
    A('hellblaze', 'Hellblaze', 'eruption', 1, 34, range=24, radius=4, fire_seconds=6),
    A('divine_slash', 'Divine Slash', 'slash', 1, 30, range=8),
    A('love_commandment', 'Commandment of Love', 'field', 1, 4, radius=8, duration=100, effects='weakness:5:3', on_self=0),
    A('greatest_sun', 'Greatest Sun', 'eruption', 2, 90, range=40, radius=7, fire_seconds=8),
    A('helios_fair', 'Helios Fair', 'strike', 2, 110, ult=True, range=5, knockback=3)],
   ('#6A2AA0', '#FFB020'), ('Love', 'Demon Mark', 'Mael'), 'Estarossa of Love', tags=(CMD,), boss=True,
   spawn=dict(where='dark', weight=1), held=False, wiki='Mael',
   desc='Meliodas\' "brother" and Commandment of Love, really the Archangel Mael under a spell.',
   forms=[F('mael', 'Mael (Archangel of Sunshine)', 0.35, 'I remember who I am. I am Mael!', dict(outfit='robe', robe='#F2F0EA', trim='#E8C040',
            hair='#F2F0EA', goddess=True, fairy=True), mult=2.0, boss=True)])
ch('galand', 'Galand', 'hostile', 8, 400, 16, 18, 0.32, 'galand_halberd',
   dict(outfit='knight', plate='#3A2A2A', trim='#8E1A1A', helmet='#3A2A2A', hair='#3A2A2A', style='short', eyes='#E01020'),
   [A('shura_shushushu', 'Shura Shushushu', 'strike', 0, 26, range=5),
    A('furubokko', 'Furubokko', 'slam', 0, 30, distance=6, radius=4),
    A('critical_over', 'Critical Over', 'self', 1, None, self_effects='strength:20:3,resistance:20:2'),
    A('truth_commandment', 'Commandment of Truth', 'mark', 1, 10, range=20, effects='slowness:10:4'),
    A('galand_cleave', 'Halberd Cleave', 'cone', 2, 70, ult=True, range=7, angle=120)],
   ('#8E1A1A', '#3A2A2A'), ('Truth', 'Critical Over'), 'Galand of Truth', tags=(CMD,), boss=True, spawn=dict(where='dark', weight=1),
   desc='The Commandment of Truth: lie in front of him and you turn to stone.')
ch('melascula', 'Melascula', 'hostile', 8, 320, 12, 9, 0.34, None,
   dict(outfit='dress', dress='#2A1A3A', top='#2A1A3A', bottom='#2A1A3A', hair='#6A3A8A', style='long', eyes='#E8C040'),
   [A('deadly_poison', 'Deadly Poison', 'projectile', 0, 18, range=26, effects='poison:8:2'),
    A('shoraikon', 'Shoraikon', 'pull', 0, 16, radius=10, lifesteal=0.6),
    A('hell_gate', 'Hell Gate', 'summon', 1, None, entity='sds:gray_demon', count=2, duration=400),
    A('akujiki_no_reishin', 'Akujiki no Reishin', 'beam', 1, 40, range=30),
    A('antan_no_mayu', 'Antan no Mayu', 'freeze_frame', 2, 24, ult=True, range=20, duration=100, freeze_seconds=6)],
   ('#6A3A8A', '#5A8A10'), ('Faith', 'Snake Form'), 'Melascula of Faith', tags=(CMD,), boss=True, slim=True,
   spawn=dict(where='swamp', weight=1), desc='The Commandment of Faith, a demon serpent who devours souls.',
   forms=[F('melascula_snake', 'Melascula (Snake Form)', 0.4, 'I will swallow your soul whole!', dict(outfit='creature', fur='#6A3A8A'), scale=1.4, mult=1.5)])
ch('grayroad', 'Grayroad', 'hostile', 8, 300, 13, 9, 0.3, None,
   dict(outfit='creature', fur='#6E6A70', hair='#6E6A70', style='bald', eyes='#E01020'),
   [A('curse', 'Curse', 'mark', 0, 10, range=20, effects='wither:8:1'),
    A('shapeshift', 'Shapeshifting', 'swap', 0, 6, range=14),
    A('pacifism', 'Commandment of Pacifism', 'field', 1, 10, radius=8, duration=100, effects='wither:4:2'),
    A('soul_drain', 'Soul Drain', 'pull', 1, 40, ult=True, radius=10, lifesteal=1.0)],
   ('#6E6A70', '#E01020'), ('Pacifism', 'Gray Demon'), 'Grayroad of Pacifism', tags=(CMD,), boss=True, held=False,
   spawn=dict(where='dark', weight=1), desc='The Commandment of Pacifism, a Gray Demon with seven lives.')
ch('fraudrin', 'Fraudrin', 'hostile', 8, 380, 16, 12, 0.3, 'dreyfus_sword',
   dict(outfit='knight', plate='#6A5A3A', trim='#3A2A1A', hair='#5A3A22', style='bangs', eyes='#E01020', beard='#5A3A22'),
   [A('soshin_no_jutsu', 'Soshin no Jutsu', 'swap', 0, 8, range=16),
    A('darkness_fist', 'Darkness Fist', 'strike', 0, 24, range=5),
    A('full_size', 'Full Size', 'self', 1, None, self_effects='strength:20:3,resistance:20:1'),
    A('full_size_crush', 'Full Size Crush', 'slam', 1, 70, ult=True, distance=6, radius=7)],
   ('#5A3A22', '#140A12'), ('Selflessness', 'Full Size'), 'Fraudrin of Selflessness', tags=(CMD,), boss=True,
   spawn=dict(where='plains', weight=1), desc='The Commandment of Selflessness, who hid inside Dreyfus for ten years.',
   forms=[F('fraudrin_full_size', 'Fraudrin (Full Size)', 0.4, 'Full Size!', dict(outfit='creature', fur='#3A2A2A', marks='#140A12'), scale=3.0,
            height=5.4, mult=1.8, boss=True)])
ch('monspeet', 'Monspeet', 'hostile', 8, 320, 13, 9, 0.34, None,
   dict(outfit='vest', top='#E8E4D8', bottom='#1C1C22', vest='#1C1C22', hair='#2A2A34', style='bangs', eyes='#2A2A34', moustache='#2A2A34'),
   [A('trick_star', 'Trick Star', 'swap', 0, 8, range=24),
    A('gokuencho', 'Gokuencho', 'barrage', 0, 18, count=8, spread=24, range=26, fire_seconds=4),
    A('hellblaze', 'Hellblaze', 'eruption', 1, 34, range=24, radius=4, fire_seconds=6),
    A('kaijinryu', 'Kaijinryu', 'beam', 1, 70, ult=True, range=36, width=1.6, fire_seconds=8)],
   ('#E8A020', '#1C1C22'), ('Reticence', 'Demon Mark'), 'Monspeet of Reticence', tags=(CMD,), boss=True, held=False,
   spawn=dict(where='dark', weight=1), desc='The Commandment of Reticence, a gentleman demon of fire.')
ch('derieri', 'Derieri', 'hostile', 8, 340, 17, 10, 0.38, None,
   dict(outfit='casual', top='#1C1C22', bottom='#1C1C22', hair='#E8D27A', style='long', eyes='#3A2A1A', sleeve='2'),
   [A('combo_star', 'Combo Star', 'strike', 0, 18, range=4, chance=0.6, crit=2.2),
    A('combo_rush', 'Combo Rush', 'barrage', 0, 10, count=12, spread=10, range=6),
    A('purity_commandment', 'Commandment of Purity', 'self', 1, None, self_effects='strength:15:2,speed:15:2'),
    A('star_flurry', 'Combo Star: Thousand Blows', 'strike', 1, 90, ult=True, range=5, chance=1.0, crit=2.5)],
   ('#1C1C22', '#E8D27A'), ('Purity', 'Demon Mark'), 'Derieri of Purity', tags=(CMD,), boss=True, held=False, slim=True,
   spawn=dict(where='dark', weight=1), desc='The Commandment of Purity, whose Combo Star punches never stop.')
ch('drole', 'Drole', 'hostile', 8, 520, 18, 16, 0.28, None,
   dict(outfit='creature', fur='#8A6A4A', hair='#1C1C22', style='bald', eyes='#E8C040', marks='#3A2A1A'),
   [A('ground', 'Ground', 'construct', 0, 30, shape='spikes', range=20, height=4, block='minecraft:stone'),
    A('drole_dance', "Drole's Dance", 'field', 0, 16, radius=7, duration=120, effects='slowness:4:2'),
    A('magical_eye', 'Magical Eye', 'mark', 1, 8, range=30, duration=300),
    A('oath_commandment', 'Commandment of Patience', 'infinity', 1, None, duration=160, radius=4, absorption=40),
    A('drole_ground', 'Ground Gladius', 'eruption', 1, 90, ult=True, range=30, radius=8, launch=1.2)],
   ('#8A6A4A', '#E8C040'), ('Patience', 'Giant King'), 'Drole of Patience', tags=(CMD,), boss=True, held=False, scale=3.2,
   spawn=dict(where='mountain', weight=1), desc='The first Giant King, who took a Commandment to save his people.')
ch('gloxinia', 'Gloxinia', 'hostile', 8, 340, 14, 10, 0.36, 'basquias',
   dict(outfit='casual', top='#2E6A3A', bottom='#2E6A3A', hair='#E8D27A', style='bob', eyes='#2E9A4A', fairy=True, sleeve='12'),
   [A('gloxinia_servant', 'Gloxinia Servant', 'summon', 0, None, entity='sds:gloxinia_servant', count=1, duration=400),
    A('basquias_form', 'Basquias: Exterminate Ray', 'beam', 0, 36, range=36),
    A('repose_commandment', 'Commandment of Repose', 'field', 1, 6, radius=8, duration=100, effects='slowness:5:2,weakness:5:1', on_self=0),
    A('jumanju', 'Jumanju', 'summon', 1, None, entity='sds:jumanju', count=1, duration=400),
    A('ko_ju_orudora', 'Ko-ju Orudora', 'eruption', 1, 90, ult=True, range=30, radius=7)],
   ('#5AB04A', '#E8D27A'), ('Repose', 'Fairy King'), 'Gloxinia of Repose', tags=(CMD,), boss=True,
   spawn=dict(where='forest', weight=1), desc='The first Fairy King, who joined the demons after his sister\'s death.')
ch('demon_king', 'Demon King', 'hostile', 10, 1200, 26, 20, 0.36, 'demon_king_sword',
   dict(outfit='robe', robe='#1C1C22', trim='#8E1A1A', hair='#1C1C22', style='long', eyes='#E01020', horns='#3A2A2A', marks='#140A12'),
   [A('tansoku_no_kenjin', 'Tansoku no Kenjin', 'slash', 0, 50, range=10, count=3),
    A('setsuna_no_inja', 'Setsuna no Inja', 'barrage', 0, 30, count=12, spread=30, range=30),
    A('beast_of_darkness', 'Beast of Darkness', 'summon', 1, None, entity='sds:red_demon', count=3, duration=400),
    A('gokumon_tou', 'Gokumon-tou', 'construct', 1, 60, shape='pillar', range=20, height=6, block='minecraft:obsidian'),
    A('the_ruler', 'The Ruler', 'domain', 2, 40, radius=14, duration=200, effects='weakness:10:2,slowness:10:1'),
    A('death_zero', 'Death Zero', 'beam', 2, 220, ult=True, range=60, width=3, explode=4)],
   ('#140A12', '#E01020'), ('Demon King', 'The Ruler', 'Death Zero'), 'The Demon King', tags=(CMD,), boss=True, scale=1.6,
   desc='Ruler of the Demon Realm and father of Meliodas and Zeldris.')
ch('chandler', 'Chandler', 'hostile', 9, 420, 15, 12, 0.34, 'chandler_cane',
   dict(outfit='robe', robe='#1C1C22', trim='#E8C040', hair='#E6E6EA', style='bald', eyes='#1C1C22', beard='#E6E6EA'),
   [A('full_counter', 'Full Counter', 'repulse', 0, 24, radius=3, knockback=2.6),
    A('meteorworks', 'Meteorworks', 'barrage', 0, 18, count=10, spread=26, range=30, fire_seconds=3),
    A('dragon_claw', 'Dragon Claw', 'slash', 1, 40, range=8),
    A('punishment', 'Punishment', 'freeze_frame', 1, 20, range=20, duration=60),
    A('crimson_requiem', 'Crimson Requiem', 'beam', 2, 120, ult=True, range=40, width=2.0, fire_seconds=6)],
   ('#140A12', '#8E1A1A'), ('Pacifist Butler', 'Demon Mark', 'Original Demon'), 'Chandler, Meliodas\' Mentor', boss=True,
   spawn=dict(where='dark', weight=1), desc='Meliodas\' teacher and one half of the Original Demon.',
   forms=[F('chandler_demon', 'Chandler (Demon Form)', 0.4, 'Young Master, watch closely.', dict(demon_mark=True, demon_eyes=True), stage=1, mult=1.6)])
ch('cusack', 'Cusack', 'hostile', 9, 420, 16, 12, 0.36, 'cusack_hilts',
   dict(outfit='robe', robe='#2A2A30', trim='#8E1A1A', hair='#E6E6EA', style='long', eyes='#E01020'),
   [A('resonant', 'Resonant', 'swap', 0, 10, range=20, effects='slowness:6:3'),
    A('twin_blades', 'Twin Blade Dance', 'slash', 0, 30, range=7, count=2),
    A('kuroikazuchi', 'Black Lightning', 'projectile', 1, 40, range=34),
    A('resonant_sleep', 'Resonant: Deep Sleep', 'freeze_frame', 2, 30, ult=True, range=24, duration=120, freeze_seconds=6)],
   ('#140A12', '#E8E8EE'), ('Zeldris\' Mentor', 'Resonant', 'Original Demon'), "Cusack, Zeldris' Mentor", boss=True,
   spawn=dict(where='dark', weight=1), desc='Zeldris\' teacher, a demon vampire and the other half of the Original Demon.')

# =================================================================================== Four Archangels & goddesses
ch('ludociel', 'Ludociel', 'ally', 9, 380, 15, 12, 0.36, 'ark_sword',
   dict(outfit='robe', robe='#F2F0EA', trim='#E8C040', hair='#E8D27A', style='bob', eyes='#3A6AD0', goddess=True, fairy=True),
   [A('ark', 'Ark', 'projectile', 0, 26, range=34),
    A('lightning_spree', 'Lightning Spree', 'dash', 0, 30, distance=16),
    A('flash', 'Flash', 'blink', 1, 20, distance=20),
    A('ruby_shine', 'Ruby Shine', 'barrage', 1, 20, count=8, spread=20, range=30),
    A('gold_shining', 'Gold Shining', 'beam', 2, 60, range=40, width=1.4),
    A('sparking_drive', 'Sparking Drive', 'area_burst', 2, 100, ult=True, radius=8, explode=2)],
   ('#FFFDF0', '#F0C030'), ('Ark', 'Flash', 'Grace'), 'Ludociel, Leader of the Four Archangels', tags=(GODDESS,),
   spawn=dict(where='plains', weight=1), desc='Leader of the Four Archangels, gifted the grace Flash.')
ch('sariel', 'Sariel', 'ally', 8, 320, 14, 10, 0.38, None,
   dict(outfit='robe', robe='#F2F0EA', trim='#5AB04A', hair='#5AB04A', style='short', eyes='#2E8A4A', goddess=True, fairy=True),
   [A('ark', 'Ark', 'projectile', 0, 24, range=34),
    A('tornado', 'Tornado', 'vortex', 1, 40, range=30, radius=6),
    A('tornado_burst', 'Tornado Burst', 'repulse', 2, 80, ult=True, range=24, radius=6, knockback=4, launch=1.4)],
   ('#F0FFE0', '#5AB04A'), ('Ark', 'Tornado', 'Grace'), 'Sariel, Archangel of Tornado', tags=(GODDESS,), held=False,
   spawn=dict(where='mountain', weight=1), desc='Archangel granted the grace Tornado.')
ch('tarmiel', 'Tarmiel', 'ally', 8, 340, 13, 12, 0.32, None,
   dict(outfit='robe', robe='#F2F0EA', trim='#3A6AD0', hair='#3A6AD0', style='long', eyes='#3A6AD0', goddess=True, fairy=True),
   [A('ark', 'Ark', 'projectile', 0, 22, range=34),
    A('ocean', 'Ocean', 'field', 1, 14, radius=7, duration=120, effects='slowness:5:2'),
    A('ocean_wave', 'Ocean Torrent', 'beam', 2, 80, ult=True, range=40, width=2.2)],
   ('#E0F0FF', '#3A6AD0'), ('Ark', 'Ocean', 'Grace'), 'Tarmiel, Archangel of Ocean', tags=(GODDESS,), held=False,
   spawn=dict(where='ocean', weight=1), desc='Archangel granted the grace Ocean.')
ch('nerobasta', 'Nerobasta', 'ally', 7, 260, 11, 8, 0.36, None,
   dict(outfit='robe', robe='#F2F0EA', trim='#C060B8', hair='#C060B8', style='long', eyes='#C060B8', goddess=True, fairy=True),
   [A('ark', 'Ark', 'projectile', 0, 20, range=30),
    A('agitation', 'Agitation', 'mark', 1, 10, range=24, effects='weakness:8:1,slowness:8:1'),
    A('agitation_storm', 'Agitation Storm', 'field', 2, 30, ult=True, radius=8, duration=100, effects='nausea:5:0')],
   ('#FFF0FA', '#C060B8'), ('Ark', 'Agitation'), 'Nerobasta of the Goddess Clan', tags=(GODDESS,), held=False, slim=True,
   spawn=dict(where='plains', weight=1))

# =================================================================================== Holy Knights
def knight(id, name, grade, weapon, skin, abilities, palette, stages, title, desc, faction='ally', forms=(), slim=False, spawn=True):
    ch(id, name, faction, grade, 120 + grade * 34, 6 + grade * 1.3, 6 + grade, 0.34, weapon, dict(dict(outfit='knight'), **skin), abilities,
       palette, stages, title, tags=(KNIGHT,), desc=desc, forms=forms, slim=slim,
       spawn=dict(where='plains', weight=2) if spawn else None)


knight('gilthunder', 'Gilthunder', 7, 'gilthunder_sword', dict(plate='#C8CDD4', cape='#8E1A1A', hair='#C8202C', style='short', eyes='#3A6AD0'),
       [A('raitei_no_tettsui', 'Raitei no Tettsui', 'strike', 0, 22, range=5, effects='slowness:3:1'),
        A('raiju_no_tsuiso', 'Raiju no Tsuiso', 'projectile', 0, 20, range=34),
        A('thunderbolt', 'Thunderbolt', 'beam', 1, 44, range=40, width=1.0),
        A('raitei_no_sabaki', 'Raitei no Sabaki', 'area_burst', 1, 60, ult=True, radius=6)],
       ('#E0F0FF', '#2A5AD8'), ('Holy Knight', 'Thunderbolt'), 'Gilthunder, Holy Knight of Liones',
       'A Holy Knight of Liones whose magic is Thunderbolt.')
knight('howzer', 'Howzer', 6, 'howzer_lance', dict(plate='#B8BEC8', hair='#4A2E1A', style='spiky', eyes='#3A2A1A'),
       [A('quick_wind', 'Quick Wind', 'dash', 0, 18, distance=10),
        A('rising_tornado', 'Rising Tornado', 'vortex', 0, 22, radius=4),
        A('double_tornado', 'Double Tornado', 'vortex', 1, 34, range=26, radius=5),
        A('super_cyclone', 'Super Cyclone', 'repulse', 1, 50, ult=True, range=20, radius=6, knockback=3.5, launch=1.0)],
       ('#E8F6FF', '#8FD0EE'), ('Holy Knight', 'Tempest'), 'Howzer, Holy Knight of Liones', 'A Holy Knight of Liones whose magic is Tempest.')
knight('griamore', 'Griamore', 6, None, dict(plate='#8E959E', hair='#2A1E14', style='short', eyes='#3A2A1A'),
       [A('wall', 'Wall', 'infinity', 0, None, duration=160, radius=3, absorption=40),
        A('wall_crush', 'Wall Crush', 'repulse', 1, 40, ult=True, range=16, radius=4, knockback=3)],
       ('#E8F6FF', '#C8CDD4'), ('Holy Knight', 'Wall'), 'Griamore, Holy Knight of Liones', 'A Holy Knight of Liones whose magic is Wall.')
knight('dreyfus', 'Dreyfus', 8, 'dreyfus_sword', dict(plate='#D8B040', cape='#1C1C22', hair='#5A3A22', style='bangs', eyes='#3A2A1A', beard='#5A3A22'),
       [A('break', 'Break', 'cone', 0, 34, range=7, angle=60),
        A('great_slash', 'Great Slash', 'slash', 0, 30, range=8),
        A('full_size', 'Full Size', 'self', 1, None, self_effects='strength:15:2,resistance:15:1'),
        A('break_ultimate', 'Break: Ultimate', 'beam', 1, 80, ult=True, range=36, width=1.6)],
       ('#E8C040', '#1C1C22'), ('Great Holy Knight', 'Fraudrin\'s Host'), 'Dreyfus, Great Holy Knight of Liones',
       'A Great Holy Knight of Liones, Griamore\'s father, possessed for years by Fraudrin.')
knight('hendrickson', 'Hendrickson', 8, 'hendrickson_sword', dict(plate='#6A6E76', cape='#3A3A44', hair='#E6E6EA', style='long', eyes='#3A2A1A'),
       [A('acid_down', 'Acid Down', 'field', 0, 12, radius=6, duration=80, effects='poison:5:2'),
        A('acid_tower', 'Acid Tower', 'eruption', 0, 30, range=24, radius=4, effects='poison:6:1'),
        A('purge', 'Purge', 'beam', 1, 40, range=36),
        A('dark_snow', 'Dark Snow', 'barrage', 1, 16, count=10, spread=30, range=28),
        A('dead_end', 'Dead End', 'area_burst', 2, 60, radius=7),
        A('dark_nebula', 'Dark Nebula', 'vortex', 2, 90, ult=True, range=30, radius=6)],
       ('#5A8A10', '#140A12'), ('Great Holy Knight', 'Demon Blood', 'Gray Demon'), 'Hendrickson, Great Holy Knight of Liones',
       'A Great Holy Knight of Liones who drank demon blood.', faction='hostile',
       forms=[F('hendrickson_gray', 'Hendrickson (Gray Demon)', 0.35, 'Behold the power of the demon clan!',
                dict(outfit='creature', fur='#6E6A70', demon_eyes=True), scale=1.6, height=2.9, stage=1, mult=1.6, boss=True)])
knight('guila', 'Guila', 6, 'guila_rapier', dict(plate='#C8CDD4', hair='#1C1C22', style='bob', eyes='#3A2A1A'),
       [A('explosion', 'Explosion', 'area_burst', 0, 26, radius=4, explode=1.5),
        A('chain_explosion', 'Chain Explosion', 'barrage', 1, 16, count=8, spread=20, range=24, explode=1),
        A('hellblaze', 'Hellblaze', 'eruption', 1, 40, ult=True, range=24, radius=4, fire_seconds=6)],
       ('#FFB040', '#801808'), ('Holy Knight', 'Explosion'), 'Guila, Holy Knight of Liones', 'A Holy Knight of Liones whose magic is Explosion.',
       slim=True)
knight('jericho', 'Jericho', 5, 'jericho_sword', dict(plate='#B8BEC8', hair='#C8C0B0', style='short', eyes='#3A6AD0'),
       [A('godspeed', 'Godspeed', 'dash', 0, 16, distance=12),
        A('blizzard', 'Blizzard', 'construct', 1, 30, ult=True, shape='spikes', range=16, height=3, block='minecraft:packed_ice', freeze_seconds=5)],
       ('#E0F8FF', '#8FD0EE'), ('Holy Knight', 'Blizzard'), 'Jericho, Holy Knight of Liones', 'A Holy Knight whose magic became Blizzard.', slim=True)
knight('slader', 'Slader', 7, None, dict(plate='#1C1C22', hair='#1C1C22', style='long', eyes='#3A2A1A'),
       [A('overpower', 'Overpower', 'freeze_frame', 0, 10, range=16, duration=60),
        A('dawn_roar_strike', 'Dawn Roar Strike', 'strike', 1, 40, ult=True, range=5)],
       ('#E8C040', '#1C1C22'), ('Dawn Roar', 'Overpower'), 'Slader, Captain of Dawn Roar', 'Leader of the Holy Knight order Dawn Roar.',
       faction='hostile')
knight('zaratras', 'Zaratras', 8, 'holy_knight_sword', dict(plate='#D8B040', cape='#3A6AD0', hair='#1C1C22', style='long', eyes='#3A2A1A'),
       [A('great_thunder', 'Great Thunder', 'beam', 0, 40, range=36),
        A('purge', 'Purge', 'area_burst', 1, 70, ult=True, radius=7)],
       ('#E0F0FF', '#2A5AD8'), ('Great Holy Knight', 'Purge'), 'Zaratras, Former Great Holy Knight', 'Former Great Holy Knight of Liones.')
knight('helbram', 'Helbram', 6, None, dict(plate='#3A6A3A', hair='#C8B07A', style='long', eyes='#2E9A4A', fairy=True),
       [A('link', 'Link', 'swap', 0, 10, range=20),
        A('enchantment_storm', 'Enchantment Storm', 'barrage', 1, 30, ult=True, count=10, spread=26, range=26)],
       ('#5AB04A', '#C8B07A'), ('Fairy', 'Link'), 'Helbram, Fairy of the Forest', 'A fairy who wore a Holy Knight\'s armour for centuries.',
       faction='hostile')
knight('denzel_liones', 'Denzel Liones', 8, 'holy_knight_sword', dict(plate='#C8CDD4', cape='#3A6AD0', hair='#1C1C22', style='short', eyes='#3A2A1A'),
       [A('judgement', 'Judgement', 'mark', 0, 20, range=24, effects='slowness:8:2'),
        A('druid_blades', 'Druid-blessed Blades', 'slash', 1, 60, ult=True, range=8, count=2)],
       ('#F0F8FF', '#2A5AD8'), ('Holy Knight', 'Judgement'), 'Denzel Liones', 'Bartra\'s brother, a Holy Knight and Druid.')

# =================================================================================== Camelot & Four Knights
ch('arthur_pendragon', 'Arthur Pendragon', 'hostile', 9, 420, 15, 12, 0.36, 'excalibur',
   dict(outfit='knight', plate='#D8B040', cape='#3A2A6A', hair='#C86A1E', style='short', eyes='#3A2A6A', crown=True),
   [A('chaos_sword', 'Chaos Slash', 'slash', 0, 26, range=8),
    A('sequence', 'Sequence', 'barrage', 1, 18, count=10, spread=30, range=30),
    A('chaos_create', 'Chaos Creation', 'summon', 1, None, entity='sds:sabunak', count=1, duration=400),
    A('chaos', 'Chaos', 'domain', 2, 30, radius=12, duration=160, effects='weakness:8:2'),
    A('king_of_chaos', 'King of Chaos', 'beam', 2, 140, ult=True, range=50, width=2.4, explode=3)],
   ('#E8D0FF', '#401A6A'), ('King of Camelot', 'Excalibur', 'King of Chaos'), 'Arthur Pendragon, King of Chaos', boss=True,
   desc='The young king of Camelot, who became the vessel of Chaos.',
   forms=[F('arthur_chaos', 'Arthur Pendragon (King of Chaos)', 0.35, 'Chaos is mine to rule.', dict(marks='#401A6A', eyes='#E8D0FF'), stage=2, mult=1.7)])
ch('percival', 'Percival', 'ally', 6, 260, 10, 8, 0.36, 'force_circular',
   dict(outfit='casual', top='#E8E4D8', bottom='#5A3A22', hair='#F2F0EA', style='spiky', eyes='#3A6AD0', sleeve='12'),
   [A('meteor_hand', 'Meteor Hand', 'strike', 0, 18, range=4),
    A('hope', 'Hope', 'self', 0, None, heal=30, self_effects='strength:12:1,regeneration:8:1'),
    A('slash_squall', 'Slash Squall', 'slash', 1, 30, range=8),
    A('magic_golem', 'Magic Golem Creation', 'summon', 1, None, entity='minecraft:iron_golem', count=1, duration=400),
    A('zarura_n_du', "Zarura N'Du", 'beam', 2, 90, ult=True, range=40, width=1.6)],
   ('#FFFDF0', '#F0C030'), ('Boy of the Sky', 'Hope', 'Knight of Death'), 'Percival, Knight of Death',
   desc='One of the Four Knights of the Apocalypse, who carries the power of Hope.')
ch('lancelot', 'Lancelot', 'ally', 9, 380, 16, 11, 0.38, 'shirojika',
   dict(outfit='knight', plate='#2A2A30', cape='#2A4A8A', hair='#E6E6EA', style='bangs', eyes='#C8202C'),
   [A('shining_road', 'Shining Road', 'dash', 0, 30, distance=16),
    A('crushing_barrage', 'Crushing Barrage', 'barrage', 0, 20, count=10, spread=20, range=24),
    A('stomach_ray', 'Stomach Ray', 'beam', 1, 50, range=40),
    A('hazy_moon', 'Hazy Moon', 'swap', 1, 20, range=24),
    A('moon_of_eighteen', 'The Moon of Eighteen', 'slash', 2, 120, ult=True, range=10, count=3)],
   ('#E8E8F8', '#2A4A8A'), ('Fox', 'Hazy Moon', 'Knight of War'), 'Lancelot, Knight of War', tags=(KNIGHT,),
   desc='Son of Ban and Elaine and a Knight of the Apocalypse.')
ch('gawain', 'Gawain', 'ally', 8, 340, 15, 10, 0.36, 'rhitta_sword',
   dict(outfit='dress', dress='#E8C040', top='#E8C040', bottom='#E8C040', hair='#E8D27A', style='long', eyes='#E8A020', crown=True),
   [A('sunshine_burst', 'Sunshine Burst', 'projectile', 0, 30, range=30, fire_seconds=4),
    A('rising_impact', 'Rising Impact', 'eruption', 1, 44, range=24, radius=4, launch=1.0),
    A('passionate_sun', 'Passionate Sun', 'area_burst', 1, 50, radius=6, fire_seconds=6),
    A('tyrant_style', 'Tyrant Style', 'beam', 2, 110, ult=True, range=40, width=2.0, fire_seconds=8)],
   ('#FFB020', '#FFF4A0'), ('Princess', 'Dawn', 'Knight of Famine'), 'Gawain, Knight of Famine', slim=True,
   desc='A Knight of the Apocalypse who carries Escanor\'s power, Dawn.')
ch('tristan_liones', 'Tristan', 'ally', 8, 320, 13, 10, 0.36, 'tristan_sword',
   dict(outfit='knight', plate='#E8E8F0', cape='#2A4A8A', hair='#E8D27A', style='short', eyes='#3A6AD0'),
   [A('full_counter', 'Full Counter', 'repulse', 0, 20, radius=3, knockback=2.4),
    A('ark', 'Ark', 'projectile', 0, 20, range=30),
    A('healing', 'Healing', 'self', 1, None, heal=40),
    A('hellblaze', 'Hellblaze', 'eruption', 1, 36, range=24, radius=4, fire_seconds=6),
    A('nova', 'Nova', 'beam', 2, 100, ult=True, range=40, width=1.8)],
   ('#FFFDF0', '#6A2AA0'), ('Prince', 'Goddess Light', 'Knight of Pestilence'), 'Tristan, Knight of Pestilence',
   desc='Son of Meliodas and Elizabeth, with both demon and goddess blood.',
   forms=[F('tristan_demon', 'Tristan (Demon Mark)', 0.35, "Father, I won't hold back!", dict(demon_mark=True, goddess=True), stage=1, mult=1.6)])

# ---- summons (creatures conjured by abilities above)
SUMMONS = [
    dict(id='meliodas_phantom', name='Lostvayne Phantom', of='meliodas', faction='summon', scale=1.0),
    dict(id='gloxinia_servant', name='Gloxinia Servant', of='gloxinia', faction='summon', scale=1.6),
    dict(id='jumanju', name='Jumanju', of='gloxinia', faction='summon', scale=2.4),
]
