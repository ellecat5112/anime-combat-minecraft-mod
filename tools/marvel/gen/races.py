"""Marvel races (framework races, picked in the Races tab), origins (items that grant a power: Super-Soldier
Serum, a radioactive spider, gamma, cosmic rays...) and the six Infinity Stones.

A race gives stat modifiers, passive effects, a racial power and transformation lines: ordinary powers whose
`modes` are the forms, climbed one stage at a time with the Transform key (a mutant's X-Gene from manifestation
to Omega Level, an Inhuman's Terrigenesis, an Asgardian's Odinforce, a symbiote host's bond up to the Klyntar
Avatar, a gamma mutate's Hulk forms up to the World Breaker). Each stage unlocks through its own quest, which
only that race can accept.
"""
from powers import A, damage_for as D


def ab(nm, beh, st, grade, ult=False, **p):
    import wikitext as W
    return A(W.slug(nm)[:40], nm, beh, st, D(beh, grade, st, ult), ult, **p)


def M(stat, add=None, mult=None):
    return {'stat': f'animecombat:{stat}', 'add': add} if add is not None else {'stat': f'animecombat:{stat}', 'multiply': mult}


def stage(sid, name, req, scale=1.0, effects=(), mods=(), drain=4, kill=None, colour='#FFFFFF'):
    """A form of a transformation line. `kill`: (entity tag, count, text) for its quest."""
    return dict(id=sid, name=name, req=req, scale=scale, effects=list(effects), mods=list(mods), drain=drain, kill=kill, colour=colour)


RACES = []


def race(rid, name, colour, icon, desc, mods, effects, traits, abilities, lines=(), hidden=False):
    RACES.append(dict(id=rid, name=name, colour=colour, icon=icon, desc=desc, mods=mods, effects=effects, traits=traits, abilities=abilities,
                      lines=list(lines), hidden=hidden))


def line(lid, name, desc, colour, stages):
    return dict(id=lid, name=name, desc=desc, colour=colour, stages=stages)


VILLAINS = ('#marvel:villains', 'villains')
HEROES = ('#marvel:heroes', 'heroes')

race('mutant', 'Mutant (Homo superior)', '#E8C020', 'minecraft:yellow_dye',
     'Born with the X-Gene. Hated and feared by a world they have sworn to protect, every mutant carries a power that wakes in '
     'adolescence and can grow to Omega Level.',
     [M('spirit', 4), M('stamina', 2)], [], ['X-Gene: a mutation of your own, growing through Secondary Mutation to Omega Level.',
                                            'Krakoan resurrection protocols (stronger healing).'],
     [ab('Mutant Power Surge', 'area_burst', 0, 6), ab('X-Gene Instinct', 'codegeass:future_sight', 0, 6, duration=200),
      ab('Krakoan Gate', 'blink', 1, 6, distance=28)],
     [line('x_gene', 'X-Gene', 'Manifested > Secondary Mutation > Omega Level.', '#E8C020', [
         stage('manifested', 'Manifested', 15, effects=['minecraft:speed:0'], mods=[M('spirit', mult=0.1)], kill=(*VILLAINS[:1], 15, 'villains')),
         stage('secondary_mutation', 'Secondary Mutation', 35, 1.1, ['minecraft:strength:0', 'minecraft:speed:0'], [M('spirit', mult=0.25)],
               kill=(VILLAINS[0], 40, 'villains')),
         stage('omega_level', 'Omega Level', 70, 1.2, ['minecraft:strength:1', 'minecraft:resistance:0', 'minecraft:speed:1'],
               [M('spirit', mult=0.5), M('stamina', mult=0.2)], drain=8, kill=(VILLAINS[0], 100, 'villains'))])])
race('inhuman', 'Inhuman', '#3A6AD0', 'minecraft:prismarine_crystals',
     'Descendants of humans the Kree experimented on, their powers unlocked by the Terrigen Mists in the rite of Terrigenesis.',
     [M('spirit', 3), M('hp', 2)], [], ['Terrigenesis: your power waits inside a cocoon of Terrigen.'],
     [ab('Terrigen Cocoon', 'infinity', 0, 6), ab('Inhuman Gift', 'beam', 0, 6), ab('Lockjaw Teleport', 'blink', 1, 6, distance=30)],
     [line('terrigenesis', 'Terrigenesis', 'Cocooned > Emerged > Royal Power.', '#3A6AD0', [
         stage('cocooned', 'Cocooned', 15, effects=['minecraft:resistance:0'], kill=(VILLAINS[0], 15, 'villains')),
         stage('emerged', 'Emerged', 35, 1.1, ['minecraft:strength:0', 'minecraft:jump_boost:0'], [M('spirit', mult=0.25)], kill=(VILLAINS[0], 40, 'villains')),
         stage('royal_power', 'Royal Power', 70, 1.2, ['minecraft:strength:1', 'minecraft:resistance:1'], [M('spirit', mult=0.5)], 8,
               (VILLAINS[0], 100, 'villains'))])])
race('asgardian', 'Asgardian', '#E8C040', 'minecraft:golden_apple',
     'The gods of Asgard: Aesir and Vanir, sustained by the Golden Apples of Idunn, three times as dense and strong as humans.',
     [M('stamina', 5), M('hp', 4)], ['minecraft:strength:0'], ['Dense Asgardian flesh: strength and toughness beyond mortals.',
                                                             'Golden Apples of Idunn: near-immortality.'],
     [ab('Asgardian Might', 'strike', 0, 7, knockback=2.4), ab('Warrior\'s Charge', 'dash', 0, 7), ab('Bifrost', 'blink', 1, 7, distance=40)],
     [line('odinforce', 'Odinforce', 'Warrior of Asgard > God > Odinforce.', '#E8C040', [
         stage('warrior', 'Warrior of Asgard', 15, effects=['minecraft:resistance:0'], kill=(VILLAINS[0], 15, 'villains')),
         stage('godhood', 'God of Asgard', 40, 1.1, ['minecraft:strength:1', 'minecraft:resistance:0'], [M('stamina', mult=0.3)],
               kill=(VILLAINS[0], 50, 'villains')),
         stage('odinforce', 'Odinforce', 75, 1.25, ['minecraft:strength:2', 'minecraft:resistance:1', 'minecraft:regeneration:0'],
               [M('stamina', mult=0.5), M('spirit', mult=0.3)], 10, (VILLAINS[0], 120, 'villains'))])])
race('frost_giant', 'Frost Giant (Jotun)', '#4A7AB0', 'minecraft:blue_ice',
     'The giants of Jotunheim, blue-skinned and red-eyed, whose touch freezes flesh.',
     [M('hp', 6), M('stamina', 3)], ['minecraft:fire_resistance:0'], ['Born of ice: cold cannot hurt you.'],
     [ab('Frost Touch', 'strike', 0, 6, effects='slowness:4:2'), ab('Ice Spear', 'construct', 0, 6, shape='spikes', block='minecraft:packed_ice'),
      ab('Casket of Ancient Winters', 'domain', 1, 6, radius=10)],
     [line('jotun_form', 'Jotun Form', 'Jotun > Frost Titan.', '#4A7AB0', [
         stage('jotun', 'Jotun', 20, 1.4, ['minecraft:strength:0'], kill=(HEROES[0], 20, 'heroes')),
         stage('frost_titan', 'Frost Titan', 55, 2.4, ['minecraft:strength:2', 'minecraft:resistance:1', 'minecraft:slowness:0'],
               [M('hp', mult=0.5)], 9, (HEROES[0], 70, 'heroes'))])])
race('kree', 'Kree', '#2A4AA0', 'minecraft:lapis_lazuli',
     'The militaristic blue-skinned empire of Hala, ruled by the Supreme Intelligence.',
     [M('stamina', 3), M('hp', 2)], [], ['Kree soldier training and Hala\'s technology.'],
     [ab('Kree Blaster', 'projectile', 0, 6), ab('Universal Weapon Strike', 'slam', 1, 6)],
     [line('kree_warrior', 'Kree Warrior', 'Soldier > Accuser > Chosen of the Supreme Intelligence.', '#2A4AA0', [
         stage('soldier', 'Kree Soldier', 15, effects=['minecraft:resistance:0'], kill=(HEROES[0], 15, 'heroes')),
         stage('accuser', 'Accuser', 40, 1.15, ['minecraft:strength:1'], [M('stamina', mult=0.3)], kill=(HEROES[0], 50, 'heroes')),
         stage('chosen', 'Chosen of the Supreme Intelligence', 70, 1.2, ['minecraft:strength:1', 'minecraft:resistance:1', 'minecraft:speed:0'],
               [M('spirit', mult=0.4)], 8, (HEROES[0], 100, 'heroes'))])])
race('kree_hybrid', 'Human-Kree Hybrid', '#E8C020', 'minecraft:glowstone_dust',
     'Human and Kree DNA fused: a photon-powered body that absorbs energy (Captain Marvel).',
     [M('spirit', 4), M('stamina', 3)], [], ['Energy absorption: grow stronger from the blasts that hit you.'],
     [ab('Photon Blast', 'beam', 0, 7), ab('Binary Flight', 'blink', 0, 7, distance=24)],
     [line('binary', 'Binary', 'Ms. Marvel > Captain Marvel > Binary.', '#FFD060', [
         stage('ms_marvel', 'Ms. Marvel', 15, effects=['minecraft:speed:0'], kill=(VILLAINS[0], 15, 'villains')),
         stage('captain_marvel', 'Captain Marvel', 40, 1.0, ['minecraft:strength:1', 'minecraft:speed:1'], [M('spirit', mult=0.3)],
               kill=(VILLAINS[0], 50, 'villains')),
         stage('binary', 'Binary', 75, 1.1, ['minecraft:strength:2', 'minecraft:resistance:1', 'minecraft:speed:1', 'minecraft:glowing:0'],
               [M('spirit', mult=0.6)], 10, (VILLAINS[0], 120, 'villains'))])])
race('skrull', 'Skrull', '#5A8A3A', 'minecraft:slime_ball',
     'Green-skinned shapeshifters of the Skrull Empire, able to take any form.',
     [M('spirit', 3), M('stamina', 2)], [], ['Shapeshifting: take any face.'],
     [ab('Shapeshift', 'swap', 0, 6), ab('Skrull Ambush', 'blink', 0, 6)],
     [line('super_skrull', 'Super-Skrull', 'Infiltrator > Warrior Skrull > Super-Skrull.', '#5A8A3A', [
         stage('infiltrator', 'Infiltrator', 15, effects=['minecraft:invisibility:0'], kill=(HEROES[0], 15, 'heroes')),
         stage('warrior_skrull', 'Warrior Skrull', 35, 1.15, ['minecraft:strength:1'], kill=(HEROES[0], 40, 'heroes')),
         stage('super_skrull', 'Super-Skrull', 70, 1.3, ['minecraft:strength:2', 'minecraft:resistance:1', 'minecraft:fire_resistance:0'],
               [M('stamina', mult=0.4), M('spirit', mult=0.4)], 9, (HEROES[0], 100, 'heroes'))])])
race('symbiote', 'Symbiote Host (Klyntar)', '#101014', 'minecraft:black_dye',
     'Bonded to a Klyntar symbiote: the suit is alive, hungry and stronger with every fight. It hates sound and fire.',
     [M('stamina', 4), M('hp', 3)], ['minecraft:jump_boost:0'], ['A living suit: tendrils, webbing, shapeshifting.',
                                                                 'Weak to sonics and fire.'],
     [ab('Symbiote Tendrils', 'pull', 0, 7, pull=1.6), ab('Symbiote Webbing', 'freeze_frame', 0, 7), ab('Devour', 'strike', 1, 7, lifesteal=0.5)],
     [line('symbiote_bond', 'Symbiote Bond', 'Bonded > Agent of the Klyntar > King in Black.', '#101014', [
         stage('bonded', 'Bonded', 15, 1.15, ['minecraft:strength:0'], kill=(VILLAINS[0], 15, 'villains')),
         stage('agent', 'Agent of the Klyntar', 40, 1.35, ['minecraft:strength:1', 'minecraft:speed:0'], [M('stamina', mult=0.3)],
               kill=(VILLAINS[0], 50, 'villains')),
         stage('king_in_black', 'King in Black', 75, 1.7, ['minecraft:strength:2', 'minecraft:resistance:1', 'minecraft:regeneration:0'],
               [M('stamina', mult=0.5)], 10, (VILLAINS[0], 120, 'villains'))])])
race('gamma_mutate', 'Gamma Mutate', '#4A8A2A', 'minecraft:lime_dye',
     'Gamma radiation rewrote your cells (Hulk, She-Hulk, Abomination). The madder you get, the stronger you get.',
     [M('hp', 6), M('stamina', 4)], [], ['The madder you get, the stronger you get.'],
     [ab('Gamma Smash', 'strike', 0, 7, knockback=2.8), ab('Thunderclap', 'repulse', 0, 7, knockback=3.6), ab('Gamma Leap', 'slam', 1, 7)],
     [line('hulk_out', 'Hulk Out', 'Savage Hulk > Joe Fixit > World Breaker.', '#4A8A2A', [
         stage('savage', 'Savage Hulk', 20, 1.6, ['minecraft:strength:1', 'minecraft:resistance:0'], [M('hp', mult=0.3)], kill=(VILLAINS[0], 20, 'villains')),
         stage('joe_fixit', 'Joe Fixit', 40, 1.5, ['minecraft:strength:1', 'minecraft:resistance:1'], [M('hp', mult=0.4)], kill=(VILLAINS[0], 50, 'villains')),
         stage('world_breaker', 'World Breaker', 75, 2.0, ['minecraft:strength:3', 'minecraft:resistance:2', 'minecraft:jump_boost:2'],
               [M('hp', mult=0.8), M('stamina', mult=0.5)], 12, (VILLAINS[0], 140, 'villains'))])])
race('eternal', 'Eternal', '#E8C040', 'minecraft:gold_ingot',
     'Created by the Celestials a million years ago, the Eternals channel cosmic energy and cannot die for long.',
     [M('spirit', 5), M('hp', 3)], ['minecraft:regeneration:0'], ['Cosmic energy manipulation.', 'The Uni-Mind.'],
     [ab('Cosmic Beam', 'beam', 0, 7), ab('Molecular Rearrangement', 'construct', 1, 7, shape='pillar'), ab('Flight', 'blink', 0, 7)],
     [line('uni_mind', 'Uni-Mind', 'Eternal > Prime Eternal > Uni-Mind.', '#E8C040', [
         stage('awakened_eternal', 'Awakened Eternal', 20, effects=['minecraft:resistance:0'], kill=(VILLAINS[0], 20, 'villains')),
         stage('prime_eternal', 'Prime Eternal', 45, 1.1, ['minecraft:strength:1', 'minecraft:resistance:1'], [M('spirit', mult=0.4)],
               kill=(VILLAINS[0], 60, 'villains')),
         stage('uni_mind', 'Uni-Mind', 80, 1.4, ['minecraft:strength:2', 'minecraft:resistance:2', 'minecraft:glowing:0'], [M('spirit', mult=0.8)],
               12, (VILLAINS[0], 140, 'villains'))])])
race('deviant', 'Deviant', '#8A3A2A', 'minecraft:rotten_flesh',
     'The Celestials\' other experiment: every Deviant is born different, most of them monstrous.',
     [M('hp', 4), M('stamina', 3)], [], ['Unstable genome: no two Deviants alike.'],
     [ab('Deviant Mutation', 'self', 0, 6, self_effects='strength:20:1'), ab('Brute Force', 'strike', 0, 6)],
     [line('deviant_mutation', 'Deviant Mutation', 'Mutated > Warlord.', '#8A3A2A', [
         stage('mutated', 'Mutated', 20, 1.3, ['minecraft:strength:1'], kill=(HEROES[0], 20, 'heroes')),
         stage('deviant_warlord', 'Deviant Warlord', 55, 1.7, ['minecraft:strength:2', 'minecraft:resistance:1'], [M('hp', mult=0.5)], 9,
               (HEROES[0], 70, 'heroes'))])])
race('atlantean', 'Atlantean (Homo mermanus)', '#2E9AA0', 'minecraft:prismarine_shard',
     'The blue-skinned people of Atlantis, at home in the deepest sea.',
     [M('stamina', 3), M('hp', 2)], ['minecraft:water_breathing:0', 'minecraft:dolphins_grace:0'], ['Breathe water, swim like a fish.'],
     [ab('Tidal Surge', 'cone', 0, 6), ab('Trident Thrust', 'strike', 0, 6, range=5.5)],
     [line('imperius_rex', 'Imperius Rex', 'Warrior of Atlantis > Imperius Rex.', '#2E9AA0', [
         stage('atlantean_warrior', 'Warrior of Atlantis', 20, effects=['minecraft:strength:0', 'minecraft:speed:0'], kill=(VILLAINS[0], 20, 'villains')),
         stage('imperius_rex', 'Imperius Rex', 55, 1.2, ['minecraft:strength:2', 'minecraft:resistance:1'], [M('stamina', mult=0.5)], 9,
               (VILLAINS[0], 70, 'villains'))])])
race('vampire', 'Vampire', '#8A1020', 'minecraft:redstone',
     'The undead of Dracula\'s line: strong, fast, ageless, and hungry for blood.',
     [M('stamina', 3), M('hp', 3)], ['minecraft:night_vision:0'], ['Blood thirst: heal by feeding.', 'Sunlight and silver burn.'],
     [ab('Vampire Bite', 'strike', 0, 6, lifesteal=0.6), ab('Mist Form', 'blink', 0, 6), ab('Thrall', 'summon', 1, 6, entity='minecraft:zombie', count=2)],
     [line('vampire_lord', 'Vampire Lord', 'Fledgling > Vampire Lord.', '#8A1020', [
         stage('fledgling', 'Fledgling', 15, effects=['minecraft:speed:0'], kill=(HEROES[0], 15, 'heroes')),
         stage('vampire_lord', 'Vampire Lord', 50, 1.15, ['minecraft:strength:1', 'minecraft:speed:1', 'minecraft:regeneration:0'],
               [M('stamina', mult=0.4)], 8, (HEROES[0], 60, 'heroes'))])])
race('demon', 'Demon', '#C01A22', 'minecraft:blaze_powder',
     'A creature of Mephisto\'s realm, of Limbo or of the Dark Dimension, burning with hellfire.',
     [M('spirit', 4), M('hp', 3)], ['minecraft:fire_resistance:0'], ['Hellfire flows in your veins.'],
     [ab('Hellfire Blast', 'eruption', 0, 7, fire_seconds=6), ab('Soul Drain', 'pull', 1, 7, lifesteal=0.5)],
     [line('demon_lord', 'Demon Lord', 'Imp > Demon Lord.', '#C01A22', [
         stage('imp', 'Imp of Hell', 20, effects=['minecraft:speed:0'], kill=(HEROES[0], 20, 'heroes')),
         stage('demon_lord', 'Demon Lord', 60, 1.8, ['minecraft:strength:2', 'minecraft:resistance:1'], [M('spirit', mult=0.6)], 10,
               (HEROES[0], 80, 'heroes'))])])
race('olympian', 'Olympian', '#E8E0C8', 'minecraft:honeycomb',
     'The gods of Olympus: Zeus, Hercules, Ares, Athena and their kin.',
     [M('stamina', 5), M('hp', 4)], ['minecraft:strength:0'], ['Godly strength and near-immortality.'],
     [ab('Olympian Strength', 'strike', 0, 7, knockback=2.6), ab('Thunderbolt of Zeus', 'projectile', 1, 7)],
     [line('prince_of_power', 'Prince of Power', 'Demigod > God of Olympus.', '#E8E0C8', [
         stage('demigod', 'Demigod', 20, effects=['minecraft:resistance:0'], kill=(VILLAINS[0], 20, 'villains')),
         stage('god_of_olympus', 'God of Olympus', 60, 1.2, ['minecraft:strength:2', 'minecraft:resistance:1'], [M('stamina', mult=0.5)], 9,
               (VILLAINS[0], 80, 'villains'))])])
race('dark_elf', 'Dark Elf of Svartalfheim', '#2A2A30', 'minecraft:ink_sac', 'Malekith\'s people, masters of shadow magic.',
     [M('spirit', 3)], ['minecraft:night_vision:0'], ['Shadow magic.'], [ab('Shadow Bolt', 'projectile', 0, 5), ab('Shadow Step', 'blink', 0, 5)])
race('troll', 'Troll', '#5A6A3A', 'minecraft:moss_block', 'The hulking trolls of Jotunheim.', [M('hp', 6)], ['minecraft:strength:0'],
     ['Thick hide.'], [ab('Troll Smash', 'slam', 0, 5)])
race('synthezoid', 'Synthezoid', '#C01A22', 'minecraft:redstone_lamp', 'An android in a synthetic human body (Vision).',
     [M('spirit', 3), M('hp', 3)], [], ['Density control.'], [ab('Solar Beam', 'beam', 0, 7), ab('Phase', 'blink', 0, 7)], hidden=True)
race('robot', 'Robot', '#8A8E96', 'minecraft:iron_ingot', 'A machine (Sentinels, Ultron, Doombots).', [M('hp', 5)], [], ['Machine body.'],
     [ab('Laser', 'beam', 0, 6)], hidden=True)
race('cosmic_being', 'Cosmic Being', '#7A2AC8', 'minecraft:nether_star', 'An abstract entity of the cosmos.', [M('spirit', 10), M('hp', 10)], [],
     ['Beyond mortal scale.'], [ab('Power Cosmic', 'beam', 0, 10)], hidden=True)

# ======================================================================================== origins (items)
ORIGINS = [  # (item id / power id, name, desc, colour, icon kind, grade, abilities)
    ('super_soldier_serum', 'Super-Soldier Serum', 'Dr. Erskine\'s formula: the peak of human potential.', '#3A6AD0', 'vial', 6,
     [('Peak Human Charge', 'dash', 0), ('Shield Bash', 'strike', 0), ('Super-Soldier Stamina', 'self', 1)]),
    ('radioactive_spider', 'Radioactive Spider', 'One bite and you can stick to walls, sense danger and lift a car.', '#C01A22', 'spider', 6,
     [('Web Shot', 'freeze_frame', 0), ('Web Swing', 'blink', 0), ('Spider-Sense', 'codegeass:future_sight', 0), ('Impact Webbing', 'barrage', 1)]),
    ('gamma', 'Gamma Bomb Core', 'A shard of the gamma bomb that made the Hulk.', '#4A8A2A', 'core', 7,
     [('Gamma Smash', 'strike', 0), ('Thunderclap', 'repulse', 1), ('Gamma Leap', 'slam', 1)]),
    ('cosmic_rays', 'Cosmic Ray Canister', 'Cosmic radiation from the storm that made the Fantastic Four.', '#1A3A9A', 'core', 7,
     [('Stretch Strike', 'strike', 0), ('Force Field', 'infinity', 0), ('Flame On', 'eruption', 1), ('Rock Hide', 'infinity', 1)]),
    ('pym_particles', 'Pym Particles', 'Shrink to the size of an ant or grow to a giant.', '#A01A1A', 'vial', 5,
     [('Shrink', 'blink', 0), ('Giant-Size', 'self', 1), ('Quantum Strike', 'strike', 1)]),
    ('weapon_x', 'Weapon X Adamantium', 'The program that laced Wolverine\'s bones with adamantium.', '#C8CCD4', 'ingot', 6,
     [('Adamantium Claws', 'slash', 0), ('Healing Factor', 'self', 0), ('Berserker Rage', 'barrage', 1)]),
    ('extremis', 'Extremis Injector', 'A virus that rewrites the body to interface with machines.', '#E8C040', 'vial', 6,
     [('Extremis Heat', 'eruption', 0), ('Regenerate', 'self', 1), ('Techno-Link', 'mark', 1)]),
    ('heart_shaped_herb', 'Heart-Shaped Herb', 'Wakanda\'s sacred herb, grown in vibranium-rich soil: the power of the Black Panther.', '#7A3AE0', 'herb', 6,
     [('Panther Pounce', 'dash', 0), ('Panther Senses', 'codegeass:future_sight', 0), ('Kinetic Claws', 'slash', 1)]),
    ('goblin_formula', 'Goblin Formula', 'Oscorp\'s strength enhancer. Side effects: madness.', '#3A8A2A', 'vial', 5,
     [('Pumpkin Bomb', 'area_burst', 0), ('Goblin Strength', 'strike', 0), ('Goblin Gas', 'field', 1)]),
    ('spirit_of_vengeance', 'Hellfire Contract', 'Sign with Mephisto and bond with Zarathos, the Spirit of Vengeance.', '#FF8A10', 'scroll', 8,
     [('Hellfire Chain', 'pull', 0), ('Penance Stare', 'freeze_frame', 1), ('Hellfire Blast', 'eruption', 1)]),
    ('power_cosmic', 'Spark of the Power Cosmic', 'A fragment of Galactus\'s power, as given to his heralds.', '#40A0FF', 'star', 9,
     [('Cosmic Blast', 'beam', 0), ('Cosmic Flight', 'blink', 0), ('Matter Manipulation', 'construct', 1), ('Cosmic Nova', 'eruption', 2)]),
    ('nova_force', 'Nova Centurion Helmet', 'The helmet of the Nova Corps and a share of the Nova Force.', '#E8C020', 'helmet', 7,
     [('Nova Blast', 'beam', 0), ('Nova Flight', 'blink', 0), ('Gravimetric Pulse', 'repulse', 1)]),
    ('mystic_arts', 'Book of the Vishanti', 'The great book of white magic: the Mystic Arts of Kamar-Taj.', '#F08A10', 'book', 8,
     [('Bolts of Balthakk', 'projectile', 0), ('Shield of the Seraphim', 'infinity', 0), ('Sling Ring', 'blink', 0),
      ('Crimson Bands of Cyttorak', 'freeze_frame', 1)]),
    ('crimson_gem', 'Crimson Gem of Cyttorak', 'Whoever holds it becomes the Juggernaut: unstoppable.', '#C01A22', 'gem', 8,
     [('Unstoppable Charge', 'dash', 0), ('Crimson Bands', 'freeze_frame', 1), ('Earthshaker', 'slam', 1)]),
    ('armor', 'Arc Reactor', 'A miniature arc reactor: build your own armour around it.', '#40C8F0', 'core', 6,
     [('Repulsor Blast', 'projectile', 0), ('Boot Jets', 'blink', 0), ('Unibeam', 'beam', 1)]),
    ('symbiote_sample', 'Symbiote Sample', 'A Klyntar symbiote in a sonic-sealed jar. It wants a host.', '#101014', 'vial', 7,
     [('Symbiote Tendrils', 'pull', 0), ('Symbiote Webbing', 'freeze_frame', 0), ('Devour', 'strike', 1)]),
    ('phoenix_force', 'Phoenix Force Ember', 'A spark of the cosmic Phoenix: life and fire incarnate.', '#FF8A10', 'star', 9,
     [('Phoenix Fire', 'eruption', 0), ('Rebirth', 'self', 1), ('Phoenix Raptor', 'beam', 2)]),
    ('nega_bands', 'Nega-Bands', 'Kree bracelets that turn psionic will into photonic energy.', '#E8C020', 'ingot', 7,
     [('Nega-Blast', 'beam', 0), ('Cosmic Awareness', 'codegeass:future_sight', 1)]),
    ('ten_rings', 'The Ten Rings', 'Ancient rings of incredible power.', '#3AB8D8', 'ring', 7,
     [('Ring Whip', 'pull', 0), ('Ring Blast', 'beam', 1), ('Ring Shield', 'infinity', 0)]),
    ('darkhold', 'The Darkhold', 'The Book of Sins, written by Chthon. Dark magic at a price.', '#5A1A1A', 'book', 9,
     [('Dark Hex', 'projectile', 0), ('Dreamwalk', 'blink', 1), ('Chthon\'s Call', 'domain', 2)]),
]
STONES = [  # (id, name, colour, material, abilities)
    ('space_stone', 'Space Stone', '#2A5AE8', 'gem_space', [('Space Warp', 'blink', 0, {'distance': 40}), ('Portal Barrage', 'barrage', 1, {})]),
    ('mind_stone', 'Mind Stone', '#E8C020', 'gem_mind', [('Mind Control', 'swap', 0, {'effects': 'slowness:5:2'}), ('Mind Beam', 'beam', 1, {})]),
    ('reality_stone', 'Reality Stone', '#C81A1A', 'gem_reality', [('Reality Warp', 'swap', 0, {'effects': 'nausea:6:0'}),
                                                                  ('Aether Torrent', 'vortex', 1, {})]),
    ('power_stone', 'Power Stone', '#7A2AC8', 'gem_power', [('Power Blast', 'beam', 0, {'width': 2.0}), ('Power Nova', 'eruption', 1, {'radius': 10})]),
    ('time_stone', 'Time Stone', '#20A040', 'gem_time', [('Time Freeze', 'freeze_frame', 0, {'freeze_seconds': 6}), ('Time Loop', 'self', 1, {'heal': 80})]),
    ('soul_stone', 'Soul Stone', '#E87A10', 'gem_soul', [('Soul Drain', 'pull', 0, {'lifesteal': 0.7}), ('Soul World', 'domain', 1, {'radius': 12})]),
]
GAUNTLET = [('I Am Inevitable', 'marvel:snap', 0, {'radius': 24, 'fraction': 0.5}), ('Six-Stone Blast', 'beam', 0, {'range': 70, 'width': 2.4}),
            ('Infinity Shield', 'infinity', 0, {}), ('Rewrite Reality', 'domain', 0, {'radius': 16})]
