"""Every race of the Dragon Ball wiki as a playable race, and every transformation as a race transformation line.

A race (framework content type `race`, see docs/RACES.md) has stat bonuses, passive effects, traits and the
transformation lines it may enter. A line is a power whose mode stages are the forms, each unlocked by its own
quest (Saiyan: Super Saiyan > Second Grade > Third Grade > Full Power > Super Saiyan 2 > Super Saiyan 3).

The major races and the iconic lines are written by hand below. Every other race page (Race Infobox2) becomes a
race from its wiki lead, and every other transformation page becomes a line of its own, given to the races of the
characters that use it (from the page's categories and its `user` field).
"""
import re

import wikitext as W


def S(name, tier, look=None, wiki=None, scale=1.0, effects=(), shout=None):
    """One form. `tier` 1..16 sets its stat boost, cost and drain; `look` names a look preset in looks.py."""
    return dict(name=name, tier=tier, look=look, wiki=wiki or name, scale=scale, effects=list(effects), shout=shout)


def L(id, name, races, stages, wiki=None, desc=None, color='#F8D030'):
    return dict(id=id, name=name, races=list(races), stages=stages, wiki=wiki, desc=desc, color=color)


SAIYANS = ('saiyan', 'half_saiyan')
# ================================================================================================ hand lines
LINES = [
    L('super_saiyan', 'Super Saiyan', SAIYANS + ('super_saiyan_god_race',), [
        S('Super Saiyan', 3, 'ssj', shout='Haaaaaaah!'),
        S('Super Saiyan Second Grade', 4, 'ssj_g2', wiki='Super Saiyan Second Grade'),
        S('Super Saiyan Third Grade', 5, 'ssj_g3', wiki='Super Saiyan Third Grade', effects=['minecraft:slowness:0']),
        S('Super Saiyan Full Power', 5, 'ssj_fp', wiki='Super Saiyan Full Power'),
        S('Super Saiyan 2', 6, 'ssj2'),
        S('Super Saiyan 3', 7, 'ssj3')], wiki='Super Saiyan', color='#F8D030'),
    L('super_saiyan_god', 'Super Saiyan God', SAIYANS + ('super_saiyan_god_race',), [
        S('Super Saiyan God', 8, 'ssg'),
        S('Super Saiyan God Super Saiyan (Blue)', 9, 'ssb', wiki='Super Saiyan Blue'),
        S('Super Saiyan Blue Kaio-ken', 10, 'ssb_kk', wiki='Super Saiyan Blue Kaio-ken'),
        S('Perfected Super Saiyan Blue', 11, 'ssb', wiki='Perfected Super Saiyan Blue'),
        S('Super Saiyan Blue Evolved', 12, 'ssbe', wiki='Super Saiyan God SS Evolved')], wiki='Super Saiyan God', color='#E83040'),
    L('ultra_instinct', 'Ultra Instinct', SAIYANS + ('angel', 'beerus_race', 'earthling', 'super_saiyan_god_race'), [
        S('Ultra Instinct -Sign-', 11, 'ui_sign', wiki='Ultra Instinct Sign', effects=['minecraft:speed:1']),
        S('Perfected Ultra Instinct', 13, 'ui', wiki='Perfected Ultra Instinct', effects=['minecraft:speed:2']),
        S('True Ultra Instinct', 14, 'tui', wiki='True Ultra Instinct', effects=['minecraft:speed:2'])], wiki='Ultra Instinct Sign',
      color='#C8D0F8'),
    L('ultra_ego', 'Ultra Ego', ('saiyan', 'beerus_race'), [
        S('Ultra Ego', 13, 'ego', effects=['minecraft:strength:1'])], wiki='Ultra Ego', color='#8A3AC8'),
    L('super_saiyan_4', 'Super Saiyan 4', ('saiyan', 'half_saiyan'), [
        S('Super Saiyan 4', 10, 'ssj4'),
        S('Super Full Power Saiyan 4', 12, 'ssj4', wiki='Super Full Power Saiyan 4'),
        S('Super Full Power Saiyan 4 Limit Breaker', 14, 'ssj4_lb', wiki='Super Full Power Saiyan 4 Limit Breaker')], wiki='Super Saiyan 4',
      color='#C82A2A'),
    L('great_ape', 'Great Ape', ('saiyan', 'half_saiyan', 'tuffle'), [
        S('Great Ape', 5, 'great_ape', scale=4.0, effects=['minecraft:strength:2', 'minecraft:slowness:0']),
        S('Golden Great Ape', 9, 'golden_ape', wiki='Golden Great Ape', scale=4.5, effects=['minecraft:strength:3', 'minecraft:slowness:0'])],
      wiki='Great Ape', color='#8A4A1E'),
    L('legendary_super_saiyan', 'Legendary Super Saiyan', ('saiyan',), [
        S('Wrathful', 5, 'wrathful', wiki='Wrathful'),
        S('Super Saiyan C-type', 6, 'lssj_c', wiki='Super Saiyan C-type'),
        S('Legendary Super Saiyan', 9, 'lssj', wiki='Legendary Super Saiyan', scale=1.3),
        S('Legendary Super Saiyan 2', 10, 'lssj', wiki='Legendary Super Saiyan 2', scale=1.35),
        S('Legendary Super Saiyan 3', 11, 'lssj3', wiki='Legendary Super Saiyan 3', scale=1.4),
        S('True Legendary Super Saiyan', 12, 'lssj', wiki='True Legendary Super Saiyan', scale=1.4),
        S('God Broly', 13, 'lssj', wiki='God Broly', scale=1.45)], wiki='Legendary Super Saiyan', color='#60F060'),
    L('super_saiyan_rose', 'Super Saiyan Rosé', ('saiyan', 'shinjin'), [
        S('Super Saiyan Rosé', 9, 'rose', wiki='Super Saiyan Rosé'),
        S('Super Saiyan Rosé 2', 10, 'rose', wiki='Super Saiyan Rosé 2'),
        S('Super Saiyan Rosé 3', 11, 'rose3', wiki='Super Saiyan Rosé 3'),
        S('Super Saiyan Rosé Full Power', 12, 'rose3', wiki='Super Saiyan Rosé Full Power')], wiki='Super Saiyan Rosé', color='#F070B0'),
    L('saiyan_rage', 'Saiyan Rage', SAIYANS, [
        S('Pseudo Super Saiyan', 2, 'pseudo', wiki='Pseudo Super Saiyan'),
        S('Super Saiyan (Berserk)', 4, 'ssj_berserk', wiki='Super Saiyan (Berserk)'),
        S('Super Saiyan 2 (Enraged)', 7, 'ssj2', wiki='Super Saiyan 2 (Enraged)'),
        S('Super Saiyan Rage', 10, 'rage', wiki='Super Saiyan Rage')], wiki='Super Saiyan Rage', color='#F0F060'),
    L('evil_saiyan', 'Evil Saiyan', ('saiyan',), [
        S('Evil Aura', 4, 'evil', wiki='Evil Aura'),
        S('Evil Saiyan', 7, 'evil_ssj', wiki='Evil Saiyan'),
        S('Super Saiyan 3 Full Power', 10, 'ssj3_evil', wiki='Super Saiyan 3 Full Power')], wiki='Evil Saiyan', color='#3A1A4A'),
    L('beyond_god', 'Saiyan beyond God', SAIYANS, [
        S('Saiyan beyond God', 9, 'beyond_god', wiki='Saiyan beyond God'),
        S('Spirit Bomb Super Saiyan', 10, 'ssj_spirit', wiki='Spirit Bomb Super Saiyan'),
        S('Super Saiyan God Super Saiyan (Universe Tree Power)', 12, 'ssb', wiki='Super Saiyan God Super Saiyan (Universe Tree Power)')],
      wiki='Saiyan beyond God', color='#F8F8F8'),
    L('kaioken', 'Kaio-ken', SAIYANS + ('earthling', 'namekian'), [
        S('Kaio-ken', 3, 'kaioken'), S('Kaio-ken x10', 5, 'kaioken'), S('Kaio-ken x20', 6, 'kaioken'),
        S('Super Kaio-ken', 8, 'kaioken', wiki='Super Kaio-ken')], wiki='Kaio-ken', color='#E82020'),
    L('potential_unleashed', 'Potential Unleashed', ('half_saiyan', 'earthling', 'namekian', 'saiyan', 'majin_buu'), [
        S('Unlock Potential', 4, 'unlocked', wiki='Unlock Potential'),
        S('Ultimate (Potential Unleashed)', 9, 'ultimate', wiki='Ultimate'),
        S('Beast', 13, 'beast', wiki='Beast', effects=['minecraft:strength:1'])], wiki='Ultimate', color='#F0F0FF'),
    L('max_power', 'Max Power', ('earthling',), [
        S('Max Power', 3, 'max_power', wiki='Max Power', scale=1.25),
        S('Selflessness State', 6, 'unlocked', wiki='Selflessness State'),
        S('Power Pole Pro', 7, 'unlocked', wiki='Power Pole Pro')], wiki='Max Power', color='#F0E8C0'),
    L('namekian_giant', 'Giant Form', ('namekian', 'demon', 'serpent_race'), [
        S('Giant Form', 4, 'namek_giant', wiki='Giant Form', scale=3.0, effects=['minecraft:strength:1']),
        S('Great Namekian', 7, 'namek_giant', wiki='Great Namekian', scale=4.0, effects=['minecraft:strength:2']),
        S('Super Giant-Form', 10, 'namek_giant', wiki='Super Giant-Form', scale=5.0, effects=['minecraft:strength:3'])], wiki='Great Namekian',
      color='#5AAA3A'),
    L('super_namekian', 'Super Namekian', ('namekian',), [
        S('Red-eyed Namekian form', 5, 'namek_red', wiki='Red-eyed Namekian form'),
        S('Super Namekian', 7, 'namek_super', wiki='Super Namekian'),
        S('Orange Piccolo', 11, 'orange_piccolo', wiki='Orange Piccolo'),
        S('Orange Piccolo (Giant Form)', 12, 'orange_piccolo', wiki='Orange Piccolo', scale=4.0, effects=['minecraft:strength:2'])],
      wiki='Super Namekian', color='#F08A20'),
    L('frieza_forms', 'Frieza Race Transformations', ('frieza_clan',), [
        S('Second Form', 3, 'frieza_2', wiki='Transforming Ability', scale=1.4),
        S('Third Form', 4, 'frieza_3', wiki='Transforming Ability', scale=1.3),
        S('Final Form', 6, 'frieza_final', wiki='Transforming Ability', scale=0.95),
        S('100% Full Power', 8, 'frieza_full', wiki='100% Full Power', scale=1.1),
        S('Golden Frieza', 10, 'golden_frieza', wiki='Golden Frieza'),
        S('True Golden Frieza', 12, 'golden_frieza', wiki='True Golden Frieza'),
        S('Black Frieza', 14, 'black_frieza', wiki='Black Frieza')], wiki='Transforming Ability', color='#B070E0'),
    L('cooler_forms', 'Fifth Form', ('frieza_clan',), [
        S('Fourth Transformation', 7, 'cooler_5', wiki='Fourth Transformation', scale=1.15),
        S('Golden Cooler', 11, 'golden_frieza', wiki='Golden Cooler'),
        S('Fury Golden Frieza', 12, 'golden_frieza', wiki='Fury Golden Frieza')], wiki='Fourth Transformation', color='#9A40C0'),
    L('bio_android', 'Perfect Form', ('bio_android', 'android'), [
        S('Imperfect Form', 3, 'cell_1', wiki='Form Change'),
        S('Semi-Perfect Form', 5, 'cell_2', wiki='Form Change', scale=1.15),
        S('Perfect Form', 8, 'cell_3', wiki='Form Change', scale=1.1),
        S('Super Perfect Form', 10, 'cell_4', wiki='Form Change', scale=1.1),
        S('Cell Max', 12, 'cell_max', wiki='Cell Max', scale=6.0, effects=['minecraft:strength:3', 'minecraft:slowness:1'])], wiki='Form Change',
      color='#60C060'),
    L('android_upgrades', 'Android Upgrades', ('android', 'machine_mutant'), [
        S('Energy Absorption', 3, 'android', wiki='Energy Absorption'),
        S('Super Android', 7, 'super_android', wiki='Super Android 13'),
        S('Metal Super Saiyan', 9, 'metal_ssj', wiki='Metal Super Saiyan'),
        S('Super 17', 11, 'super_17', wiki='Super 17')], wiki='Android', color='#A0A8B8'),
    L('majin_forms', 'Majin Forms', ('majin_buu',), [
        S('Fat Buu', 4, 'buu_fat', wiki='Majin Buu', scale=1.4),
        S('Evil Buu', 6, 'buu_evil', wiki='Evil Buu'),
        S('Super Buu', 8, 'buu_super', wiki='Super Buu'),
        S('Super Buu (Gohan Absorbed)', 10, 'buu_super', wiki='Super Buu'),
        S('Kid Buu (Pure Majin)', 12, 'buu_kid', wiki='Pure Majin', scale=0.8)], wiki='Majin (Buu\'s subspecies)', color='#F0A0C0'),
    L('demon_realm_majin', "Majin's Awakening", ('majin_demon_realm', 'majin'), [
        S("Majin's Awakening", 6, 'buu_evil', wiki="Majin's Awakening"),
        S('Pure Majin', 10, 'buu_kid', wiki='Pure Majin')], wiki="Majin's Awakening", color='#E070A0'),
    L('dark_magic', 'Dark Magic', ('demon', 'demon_supreme_kai', 'king_of_the_demon_realm', 'majin'), [
        S('Dark Magic', 5, 'dark_magic', wiki='Dark Magic'),
        S('Demonic Will', 7, 'dark_magic', wiki='Demonic Will'),
        S('Dark Towa', 9, 'dark_magic', wiki='Dark Towa'),
        S('Demon God', 11, 'demon_god', wiki='Demon God'),
        S('Demon God (True Form)', 13, 'demon_god', wiki='Demon God (True Form)', scale=1.5)], wiki='Demon God', color='#6A1A8A'),
    L('glind_third_eye', 'Third Eye', ('glind', 'demon'), [
        S('Third Eye Enhance', 9, 'third_eye', wiki='Third Eye Enhance'),
        S('Super Giant-Form', 11, 'third_eye', wiki='Super Giant-Form', scale=4.0, effects=['minecraft:strength:2'])], wiki='Third Eye Enhance',
      color='#C03060'),
    L('tuffle_forms', 'Tuffleization', ('tuffle', 'machine_mutant'), [
        S('Tuffleization', 5, 'tuffle', wiki='Tuffleization'),
        S('Strongest Form 1', 8, 'baby', wiki='Strongest Form 1'),
        S('Strongest Form 2', 10, 'baby', wiki='Strongest Form 2'),
        S('Golden Great Ape (Baby)', 12, 'golden_ape', wiki='Golden Great Ape', scale=4.5, effects=['minecraft:strength:3'])],
      wiki='Tuffleization', color='#C8D0D8'),
    L('shadow_dragon', 'Shadow Dragon', ('eternal_dragon', 'dragon'), [
        S('Shadow Dragon', 7, 'shadow_dragon', wiki='Super Shadow Dragon'),
        S('Super Shadow Dragon', 12, 'shadow_dragon', wiki='Super Shadow Dragon', scale=1.4)], wiki='Super Shadow Dragon', color='#3A3A4A'),
    L('destroyer', 'Destroyer Form', ('beerus_race', 'angel'), [
        S('Aura of a God', 9, 'god_aura', wiki='Aura of a God'),
        S('Fury', 11, 'god_aura', wiki='Fury (transformation)'),
        S('Destroyer Form', 13, 'destroyer', wiki='Destroyer Form')], wiki='Destroyer Form', color='#A040E0'),
    L('pride_trooper', 'Full Power', ('jiren_race',), [
        S('Pure Progress', 9, 'jiren', wiki='Pure Progress'),
        S('Full Power', 11, 'jiren', wiki='Full Power'),
        S('Super Full Power', 13, 'jiren', wiki='Super Full Power')], wiki='Full Power', color='#E03030'),
    L('hera_clan', 'Full Power (Hera Clan)', ('hera_clan',), [
        S('Full Power (Hera Clan)', 8, 'hera', wiki='Full Power (Hera Clan)', scale=1.2)], wiki='Full Power (Hera Clan)', color='#30B0A0'),
    L('heeter', 'Wish Power', ('heeter', 'cerealian'), [
        S('Awakened Form', 10, 'gas', wiki='Awakened Form', scale=1.3),
        S('Inner Nature Unleashed', 12, 'gas', wiki='Inner Nature Unleashed', scale=1.6)], wiki='Awakened Form', color='#40E0A0'),
    L('time_breaker', 'Time Breaker Powers', ('demon', 'saiyan', 'frieza_clan', 'android', 'bio_android', 'earthling'), [
        S('Villainous Mode', 4, 'villain', wiki='Villainous Mode'),
        S('Supervillain', 7, 'villain', wiki='Supervillain'),
        S('Ultra Supervillain', 10, 'villain', wiki='Ultra Supervillain'),
        S('Xeno-Evolution', 12, 'villain', wiki='Xeno-Evolution')], wiki='Supervillain', color='#C02040'),
    L('fusion', 'Fusion', ('saiyan', 'half_saiyan', 'earthling', 'namekian', 'shinjin', 'majin_buu', 'frieza_clan', 'android', 'angel', 'cerealian'), [
        S('Fusion Dance', 8, 'fusion', wiki='Fusion Dance'),
        S('Potara Fusion', 10, 'fusion', wiki='Potara'),
        S('EX-Fusion', 11, 'fusion', wiki='EX-Fusion'),
        S('Ultra Fusion', 13, 'fusion', wiki='Ultra Fusion')], wiki='Fusion', color='#F0D040'),
    L('divine', 'Divine Ki', ('shinjin', 'glind', 'angel', 'deity'), [
        S('Aura of a God', 6, 'god_aura', wiki='Aura of a God'),
        S('Drawing out Dormant Power', 8, 'unlocked', wiki='Drawing out Dormant Power'),
        S('Time Power Unleashed', 11, 'god_aura', wiki='Time Power Unleashed')], wiki='Aura of a God', color='#F0F0D0'),
    L('serpent_giant', 'Giant Form (Serpent Demon Clan)', ('serpent_race', 'makyan'), [
        S('Giant Form (Serpent Demon Clan)', 6, 'namek_giant', wiki='Giant Form (Serpent Demon Clan)', scale=3.0)],
      wiki='Giant Form (Serpent Demon Clan)', color='#A06AC0'),
]
USED_WIKI = {s['wiki'] for l in LINES for s in l['stages']} | {l['wiki'] for l in LINES}
# pages in the Transformations category that are objects, people or team attacks rather than forms
NOT_A_FORM = {'Angel', 'Candy', 'Egg', 'Ghost Warrior', 'Jiang Shi', 'Kibito Kai', 'Meta-Cooler Core', 'Ultra Fusion', 'Whip',
              'Full-Nelson Body Change', 'Paralysis Body Change', 'Sword of Hope', 'Sword of Hope from Across Time', 'Barrier of Light',
              'Transformation', 'Magic Touch', 'Transfiguration Beam', 'Body Change', 'Mask', 'Fusion', 'Great Saiyaman Suit',
              'Saiyaman X Suit', 'Unforgivable!', 'Planet Merge'}

# ================================================================================================ races
# Hand-tuned major races: (id, wiki page or None, name, colour, modifiers, effects, traits, racial abilities)
#   modifiers: {stat: add}; racial abilities: technique names handed to the race's power
MAJOR = [
    ('saiyan', 'Saiyan', 'Saiyan', '#E8C040', {'stamina': 6, 'hp': 4, 'spirit': 2}, ['minecraft:strength:0'],
     ['Zenkai: every brush with death makes a Saiyan stronger.', 'Born warriors: hits land harder.',
      'A tail lets them turn into a Great Ape under the full moon.'], ['Zenkai Boost', 'Galick Gun', 'Saiyan Power']),
    ('half_saiyan', None, 'Half-Saiyan', '#F0A040', {'stamina': 4, 'spirit': 5, 'hp': 2}, [],
     ['Hybrid Saiyans (Gohan, Goten, Trunks, Pan) hide enormous latent power.', 'Super Saiyan comes easily to them.',
      'Their potential can be unleashed by an Elder Kai.'], ['Masenko', 'Burning Attack', 'Hidden Potential']),
    ('earthling', 'Earthling', 'Earthling', '#5A8AE8', {'stamina': 3, 'spirit': 3, 'defense': 2}, [],
     ['Adaptable: the martial arts schools of Earth take them further than their bodies should go.',
      'Masters of ki control: Kaio-ken and the Unlock Potential suit them.'], ['Kamehameha', 'Destructo Disc', 'Solar Flare']),
    ('namekian', 'Namekian', 'Namekian', '#5AAA3A', {'spirit': 5, 'hp': 3}, ['minecraft:regeneration:0'],
     ['Regenerate lost limbs.', 'Can grow to giant size.', 'Some are Dragon Clan healers, others the Warrior Clan.'],
     ['Special Beam Cannon', 'Regeneration', 'Healing']),
    ('frieza_clan', 'Frieza Clan', 'Frieza Race', '#B070E0', {'spirit': 6, 'defense': 3}, [],
     ['Survive the vacuum of space.', 'Seal their power in weaker forms and shed them one by one.', 'Born with frightening ki.'],
     ['Death Beam', 'Death Ball', 'Supernova']),
    ('android', 'Android', 'Android', '#A0A8B8', {'stamina': 8, 'defense': 3}, ['minecraft:saturation:0'],
     ['Infinite energy: stamina never truly runs dry.', 'No ki to sense.', 'Some absorb energy instead.'],
     ['Infinity Bullet', 'Barrier', 'Energy Absorption']),
    ('bio_android', 'Bio-Android', 'Bio-Android', '#60C060', {'hp': 4, 'spirit': 4, 'stamina': 2}, ['minecraft:regeneration:0'],
     ["Built from the cells of the greatest fighters: every race's techniques at once.", 'Regenerate from a single cell.',
      'Absorb others to reach the Perfect Form.'], ['Kamehameha', 'Special Beam Cannon', 'Absorption']),
    ('majin_buu', "Majin (Buu's subspecies)", 'Majin', '#F0A0C0', {'hp': 6, 'spirit': 3}, ['minecraft:regeneration:1'],
     ['Rubbery bodies that regenerate from almost anything.', 'Absorb fighters to take their power.', 'Turn foes into candy.'],
     ['Transfiguration Beam', 'Vanishing Ball', 'Absorption']),
    ('majin_demon_realm', 'Majin (Demon Realm Race)', 'Majin (Demon Realm)', '#E070A0', {'hp': 4, 'spirit': 4}, [],
     ['Demons of the Demon Realm, like Majin Duu and Majin Kuu (Daima).'], ['Majin Beam', 'Body Manipulation']),
    ('demon', 'Demon', 'Demon', '#8A1A2A', {'spirit': 6, 'stamina': 2}, ['minecraft:fire_resistance:0'],
     ['Dark magic of the Demon Realm.', 'Feed on evil and despair.', 'At home in fire.'], ['Dark Magic', 'Demon Flash', 'Evil Impulse']),
    ('glind', 'Glind', 'Glind', '#C8A0F0', {'spirit': 7}, [],
     ['The Core People of the Second Demon World (Daima): the true race of the Kais.', 'A third eye can awaken.'],
     ['Magic', 'Third Eye']),
    ('shinjin', None, 'Shinjin (Kai)', '#F0C8E8', {'spirit': 8}, ['minecraft:slow_falling:0'],
     ['The Kais and Supreme Kais who watch over the universe.', 'Teleportation, healing and divine magic.'],
     ['Kai Kai', 'Instant Transmission', 'Healing']),
    ('angel', 'Angel', 'Angel', '#C8D0F8', {'spirit': 10, 'stamina': 6, 'defense': 4}, ['minecraft:speed:0'],
     ['Attendants and teachers of the Gods of Destruction.', 'Ultra Instinct is their natural state.', 'Can rewind time.'],
     ['Temporal Do-Over', 'Ultra Instinct', 'Angelic Staff']),
    ('beerus_race', "Beerus' race", 'God of Destruction', '#A040E0', {'spirit': 9, 'stamina': 4, 'hp': 2}, [],
     ['The feline race of Beerus and Champa.', 'Hakai: erase anything.'], ['Hakai', 'Sphere of Destruction', 'God of Destruction\'s Wrath']),
    ('tuffle', 'Tuffle', 'Tuffle', '#C8D0D8', {'spirit': 5, 'defense': 2}, [],
     ['The genius race of Planet Plant, wiped out by the Saiyans.', 'Baby can possess and Tuffleize other bodies.'],
     ['Revenge Death Ball', 'Possession', 'Tuffleization']),
    ('machine_mutant', 'Machine Mutant', 'Machine Mutant', '#8A9098', {'defense': 5, 'stamina': 4}, [],
     ['Machines built by the Tuffles, led by Dr. Myuu (GT).'], ['Machine Gun Blast', 'Self-Repair']),
    ('eternal_dragon', 'Eternal Dragon', 'Eternal Dragon', '#30A050', {'spirit': 10, 'hp': 4}, ['minecraft:slow_falling:0'],
     ['Wish-granting dragons. Overused Dragon Balls breed Shadow Dragons.'], ['Dragon Thunder', 'Negative Karma Ball', 'Wish']),
    ('cerealian', 'Cerealian', 'Cerealian', '#3AC8C0', {'spirit': 4, 'stamina': 3}, ['minecraft:night_vision:0'],
     ["Granolah's people: a right eye that sees a target from afar.", 'Sniper: ranged attacks land true.'], ['Sniper Shot', 'Energy Bullet']),
    ('heeter', None, 'Heeter', '#D07030', {'stamina': 5, 'hp': 3}, [],
     ['The crime family of Elec, Gas, Oil and Macki (Granolah arc).'], ['Bullet Ball', 'Dark Fist']),
    ('hera_clan', 'Hera Clan', 'Hera Clan', '#30B0A0', {'stamina': 5, 'hp': 4}, [],
     ['Bojack and the Galaxy Soldiers, sealed away by the Kais.'], ['Galactic Buster', 'Grand Smasher']),
    ('jiren_race', "Jiren's race", "Jiren's Race", '#B0B8C0', {'hp': 6, 'defense': 5, 'stamina': 2}, [],
     ['The grey-skinned race of Universe 11: the Pride Troopers\' mightiest.'], ['Power Impact', 'Infinity Rush']),
    ('yardrat', 'Yardrat', 'Yardrat', '#E8A0B0', {'spirit': 4}, ['minecraft:speed:0'], ['Masters of Instant Transmission.'],
     ['Instant Transmission', 'Spirit Control']),
    ('super_saiyan_god_race', 'Super Saiyan God (race)', 'Super Saiyan God', '#E83040', {'spirit': 6, 'stamina': 6, 'hp': 3}, [],
     ['Righteous Saiyans of legend who share their power to make a god.'], ['God Kamehameha', 'Galick Gun']),
]
# extra wiki race pages folded into a major race
ALIAS = {'Arcosian': 'frieza_clan', 'Frieza Soldier race': None, 'Majin': 'majin_buu', 'Super Saiyan God (race)': 'super_saiyan_god_race',
         'Bio-Warrior': 'bio_android'}
DEITY_LIKE = re.compile(r'deit|god|kai\b|angel', re.I)


def wiki_race_id(title):
    if title in ALIAS and ALIAS[title]:
        return ALIAS[title]
    for rid, wt, *_ in MAJOR:
        if wt == title:
            return rid
    return W.slug(re.sub(r"'s race$|' race$", ' race', title))


def race_of_character(raw_field, cats):
    """The race id of a character from its infobox race field (first linked race wins; Saiyan + Earthling is Half-Saiyan)."""
    links = [x for x in W.links(raw_field) if not x.startswith(('File:',))]
    txt = W.strip(raw_field).lower()
    if 'Saiyan' in links and 'Earthling' in links or 'half-saiyan' in txt or 'hybrid' in txt and 'saiyan' in txt:
        return 'half_saiyan'
    if 'Shinjin' in links or 'Supreme Kai' in links or 'Kai' in links or re.search(r'\bshinjin\b|supreme kai', txt):
        return 'shinjin'
    for l in links:
        if l in ('Race', 'Universe 7', 'Universe 6', 'Mutant', 'Human-type Earthling', 'Animal-type Earthling', 'Monster-type Earthling'):
            if l.endswith('Earthling'):
                return 'earthling'
            continue
        if l in RACE_PAGES or l in ALIAS:
            return wiki_race_id(l)
    c = set(cats)
    for cat, rid in (('Saiyans', 'saiyan'), ('Nameks', 'namekian'), ("Frieza's race", 'frieza_clan'), ('Androids', 'android'),
                     ('Majin', 'majin_buu'), ('Demons', 'demon'), ('Angels', 'angel'), ('Earthlings', 'earthling'), ('Machine Mutants', 'machine_mutant'),
                     ('Tuffles', 'tuffle'), ('Dragons', 'eternal_dragon'), ('Shinjin', 'shinjin')):
        if cat in c:
            return rid
    return None


RACE_PAGES = set()


def build():
    """-> (races, lines). Races: list of dicts; lines: list of dicts (hand + one per other wiki transformation)."""
    p, ib, _ = W.pages()
    RACE_PAGES.update(t for t, v in ib.items() if v['template'] == 'Race Infobox2')
    races = {}
    for rid, wt, name, col, mods, effects, traits, abilities in MAJOR:
        desc = W.lead(p[wt]['text'], 600) if wt and wt in p else ' '.join(traits)
        races[rid] = dict(id=rid, name=name, wiki=wt, color=col, modifiers=mods, effects=effects, traits=traits, abilities=abilities,
                          desc=_sentences(desc, 2), major=True, lines=[])
    for t in sorted(RACE_PAGES):
        rid = wiki_race_id(t)
        if rid is None or rid in races:
            continue
        lead = W.lead(p[t]['text'], 600)
        f = ib[t]['fields']
        home = W.field(f, 'homeworld')
        mods, effects, traits = _auto_stats(t, lead, ib[t]['cats'])
        if home:
            traits = [f'Homeworld: {home[:60]}.'] + traits
        races[rid] = dict(id=rid, name=re.sub(r'\s*\((?:race|species)\)$', '', t), wiki=t, color='#%06X' % (W.seed(t) & 0xA0A0A0 | 0x404040),
                          modifiers=mods, effects=effects, traits=traits, abilities=[], desc=_sentences(lead, 2), major=False, lines=[])
    for extra in ('deity', 'serpent_race', 'makyan', 'dragon', 'king_of_the_demon_realm', 'demon_supreme_kai', 'majin'):
        if extra not in races:
            races[extra] = dict(id=extra, name=extra.replace('_', ' ').title(), wiki=None, color='#808080', modifiers={'spirit': 3}, effects=[],
                                traits=[], abilities=[], desc='', major=False, lines=[], hidden=True)
    lines = [dict(l) for l in LINES]
    # ---- every other transformation page becomes a line of its own
    for t, v in sorted(ib.items()):
        if v['template'] != 'Infobox Technique' or t in USED_WIKI or t in NOT_A_FORM:
            continue
        if 'Transformations' not in v['cats'] and not re.search(r'\[\[Transformation', v['fields'].get('class', '')):
            continue
        rs = set()
        for cat, rid in (('Saiyans', 'saiyan'), ('Nameks', 'namekian'), ("Frieza's race", 'frieza_clan'), ('Androids', 'android'),
                         ('Majin', 'majin_buu'), ('Demons', 'demon'), ('Earthlings', 'earthling'), ('Machine Mutants', 'machine_mutant'),
                         ('Tuffles', 'tuffle'), ('Dragons', 'eternal_dragon'), ('Shinjin', 'shinjin'), ('Serpents', 'serpent_race'),
                         ('Deities', 'shinjin'), ('Bio Warriors', 'bio_android')):
            if cat in v['cats']:
                rs.add(rid)
        for u in W.users(v['fields'].get('user', ''))[:12]:
            if u in RACE_PAGES:
                rs.add(wiki_race_id(u))
            elif u in ib and ib[u]['template'] == 'Character Infobox':
                r = race_of_character(ib[u]['fields'].get('race', ''), ib[u]['cats'])
                if r:
                    rs.add(r)
        rs.discard(None)
        if not rs:
            rs = {'earthling'}
        name = re.sub(r'\s*\((?:transformation)\)$', '', t)
        tier = 6 + (W.seed(t) % 5)
        lines.append(L(W.slug(t), name, sorted(rs), [S(name, tier, _auto_look(t, v), wiki=t)], wiki=t))
    for l in lines:
        l['races'] = [r for r in l['races'] if r in races]
        for r in l['races']:
            races[r]['lines'].append(l['id'])
    return list(races.values()), lines


def _sentences(text, n):
    parts = re.split(r'(?<=[.!?])\s+', text or '')
    return ' '.join(parts[:n])[:400]


def _auto_stats(title, lead, cats):
    t = (title + ' ' + lead).lower()
    mods, effects, traits = {}, [], []
    if re.search(r'god|deit|angel|kai\b|divine', t):
        mods['spirit'] = 6
        traits.append('Divine ki.')
    if re.search(r'demon|devil|ghost|vampire|zombie|skeleton|jiang shi|ogre', t):
        mods['spirit'] = mods.get('spirit', 0) + 4
        effects.append('minecraft:night_vision:0')
        traits.append('A creature of the dark.')
    if re.search(r'giant|large|huge|monster|beast|dinosaur|kraken|minotaur', t):
        mods['hp'] = mods.get('hp', 0) + 5
        traits.append('Big and tough.')
    if re.search(r'machine|robot|android|metal|cyborg', t):
        mods['defense'] = mods.get('defense', 0) + 4
        traits.append('An artificial body.')
    if re.search(r'fish|eel|aquatic|water|sea|ocean', t):
        effects.append('minecraft:water_breathing:0')
        traits.append('Breathes underwater.')
    if re.search(r'bird|wing|fly|fairy|sprite|pterodactyl', t):
        effects.append('minecraft:slow_falling:0')
        traits.append('Light as a feather.')
    if re.search(r'fast|speed|swift|light speed', t):
        effects.append('minecraft:speed:0')
    if re.search(r'warrior|fighter|soldier|mercenar|strong', t):
        mods['stamina'] = mods.get('stamina', 0) + 4
    if not mods:
        k = W.seed(title) % 4
        mods = [{'stamina': 3, 'hp': 2}, {'spirit': 3, 'stamina': 2}, {'hp': 3, 'defense': 2}, {'spirit': 2, 'defense': 3}][k]
    return mods, effects, traits


def _auto_look(title, v):
    t = title.lower()
    if 'saiyan' in t:
        return 'ssj'
    if 'golden' in t:
        return 'golden_frieza'
    if 'giant' in t or 'gigant' in t:
        return 'namek_giant'
    if re.search(r'dark|evil|demon|villain', t):
        return 'evil'
    if re.search(r'god|divine|ultra', t):
        return 'god_aura'
    return 'power_up'
