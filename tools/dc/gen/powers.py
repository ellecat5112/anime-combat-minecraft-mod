"""Turns DC powers into the combat framework's ability behaviours.

The DC Database lists each character's powers as templates: `{{Energy Projection|Heat Vision}}`,
`{{Superhuman Strength}}`, `{{Alien Physiology|Kryptonian}}`. `template_kit` turns a generic power
into one or two named abilities; a named power ("Heat Vision", "Omega Beams", "Canary Cry") gets its
own ability, with the behaviour read from its name, then its description, then its template.
The kits every member of a group shares (the Lantern Corps, the Speed Force, the Bat-family's gadgets,
trick arrows, the Amazons' bracers and lasso, magic) live here too.
"""
import re


def A(id, name, beh, stage, dmg=None, ult=False, res=None, cd=None, **params):
    return dict(id=id, name=name, behavior=beh, stage=stage, damage=dmg, ultimate=ult, resource=res, cooldown=cd, params=params)


NO_DAMAGE = ('self', 'infinity', 'summon', 'codegeass:future_sight', 'blink')


def damage_for(beh, grade, stage, ult=False):
    if beh in NO_DAMAGE:
        return None
    base = 9 + grade * 3.2
    mult = {'beam': 1.25, 'eruption': 1.2, 'area_burst': 1.1, 'barrage': 0.55, 'projectile': 0.9, 'field': 0.35, 'freeze_frame': 0.4,
            'swap': 0.3, 'pull': 0.8, 'vortex': 0.9, 'repulse': 1.0, 'construct': 1.0, 'domain': 0.5, 'mark': 0.2}.get(beh, 1.0)
    return round(base * mult * [1.0, 1.6, 2.4][min(stage, 2)] * (1.5 if ult else 1.0), 1)


# ------------------------------------------------------------------------------- name / description keywords
KEYS = [
    (r'heat vision|eye beam|optic blast|laser vision|omega beam|eye blast|solar flare|martian vision', 'beam', {'fire_seconds': 3}),
    (r'freez(?:e|ing) breath|arctic breath|super[- ]breath|ice breath|cold breath', 'cone', {'freeze_seconds': 4, 'range': 7}),
    (r'x-ray|telescopic|microscopic|vision|sight|sense|detect|track|scan|clairvoyan|precog|foresight|tactical|analy', 'mark', {}),
    (r'heal|cure|restor|regenerat|recover|revive|resurrect|mend', 'self', {'heal': 40}),
    (r'teleport|boom tube|portal|warp|blink|phase shift|dimension|shadow-?walk|jump through', 'blink', {'distance': 16}),
    (r'force field|barrier|shield|bubble|wall|deflect|bracelet|bracer|armou?r|invulnerab|protect|guard|density', 'infinity', {}),
    (r'intangib|phas|ghost|invisib|stealth|cloak', 'self', {'self_effects': 'invisibility:10:0,speed:10:1'}),
    (r'super[- ]?speed|speed force|lightning throw|infinite mass|blitz|vortex|tornado|cyclone|whirlwind|spin', 'vortex', {}),
    (r'barrage|rain|storm of|hail|volley|machine gun|rapid|flurry|thousand|hundred|rush|shower|swarm|multiple', 'barrage', {'count': 8}),
    (r'beam|ray|laser|blast|bolt|starbolt|eldritch|disintegrat|photon|energy projection|cannon', 'beam', {}),
    (r'ice|frost|freez|snow|cold|cryo|glacier', 'construct', {'shape': 'spikes', 'block': 'minecraft:packed_ice', 'freeze_seconds': 5}),
    (r'magma|lava|volcan|erupt', 'eruption', {'fire_seconds': 8}),
    (r'fire|flame|burn|heat|blaze|inferno|pyro|scorch|plasma|nuclear|solar', 'eruption', {'fire_seconds': 5}),
    (r'thunder|lightning|electric|electro|volt|spark|shock|static', 'projectile', {'effects': 'slowness:3:1'}),
    (r'poison|venom|toxin|toxi|acid|gas|pheromone|spore|plague|infect', 'field', {'effects': 'poison:6:1'}),
    (r'plant|vine|chloro|thorn|root|flora|green|swamp', 'construct', {'shape': 'pillar', 'block': 'minecraft:oak_leaves', 'freeze_seconds': 3}),
    (r'fear|terror|scare|nightmare|dread|despair', 'field', {'effects': 'weakness:6:1,slowness:4:1,nausea:5:0'}),
    (r'sonic|sound|scream|cry|shout|howl|thunderclap|clap|vibrat|shockwave', 'cone', {'range': 9, 'angle': 60, 'knockback': 2.6}),
    (r'quake|earthquake|tremor|shatter|seism|shake|geo|earth|rock|stone', 'slam', {}),
    (r'bomb|explo|burst|detonat|impact|grenade|missile|rocket|nova|flare', 'area_burst', {'explode': 2}),
    (r'gravity|black hole|singularity|pull|absorb|drain|devour|suck|steal|magnet|attract|siphon|vampir|leech', 'pull', {'lifesteal': 0.4}),
    (r'summon|army|legion|clone|duplicat|minion|zombie|undead|necro|swarm|construct|bio-fission|split|copy|horde', 'summon',
     {'entity': 'minecraft:zombie', 'count': 2}),
    (r'illusion|hypno|decei|mirror|confus|mimic|imitat|shape-?shift|disguise|memory|dream|hallucinat|possess|mind', 'swap', {'effects': 'nausea:5:0'}),
    (r'bind|trap|cage|net|seal|paraly|immobil|restrain|stop|petrif|sleep|lasso|time|chrono|stasis|freeze time|rope|web|glue|tar', 'freeze_frame', {}),
    (r'weather|storm|rain|wind|aero|hurricane|tempest|typhoon', 'vortex', {}),
    (r'water|hydro|tide|wave|tsunami|ocean|sea', 'field', {'effects': 'slowness:4:1'}),
    (r'dark|shadow|void|abyss|night', 'pull', {'effects': 'blindness:3:0'}),
    (r'arrow|shot|shoot|bullet|projectil|throw|batarang|shuriken|dart|needle|snipe|bow|pellet|gun|pistol|star|disc|boomerang|card', 'projectile', {}),
    (r'stomp|slam|crash|ground|smash down|hammer|stamp|drop|meteor|fall|press|crush|leap', 'slam', {}),
    (r'reality|universe|cosmic|omni|creation|genesis|world|realm|domain|dimension|anti-life|equation', 'domain', {}),
    (r'kick|knee', 'strike', {}),
    (r'punch|fist|strength|strong|strike|blow|smash|jab|uppercut|headbutt|elbow|palm|grip|grab|blow|hit|combat|martial|box|brawl|wrestl', 'strike', {}),
    (r'slash|cut|blade|sword|claw|talon|fang|bite|sever|cleave|scythe|axe|katana|knife|dagger', 'slash', {}),
    (r'transform|enhanc|power|boost|form|mode|amplif|grow|giant|size|rage|berserk|empower|charge|absorption', 'self',
     {'self_effects': 'strength:12:1,resistance:12:1'}),
    (r'fly|flight|soar|wing|hover|levitat|leap|jump|glid', 'dash', {'distance': 14, 'knockback': 1.4}),
]


def behaviour(name, desc='', default=None):
    n = (name or '').lower()
    for rx, beh, extra in KEYS:
        if re.search(rx, n):
            return beh, dict(extra)
    if default:
        return default[0], dict(default[1])
    text = (desc or '')[:260].lower()
    for rx, beh, extra in KEYS:
        if re.search(rx, text):
            return beh, dict(extra)
    return 'strike', {}


# ------------------------------------------------------------------------------- generic power templates
# template -> [(ability id, display name, behaviour, stage, params)]. The first entry is used alone for weak characters.
T = {
    'Superhuman Strength': [('super_punch', 'Super Punch', 'strike', 0, {'range': 4.5, 'knockback': 2.4, 'chance': 0.4, 'crit': 2.0}),
                            ('thunderclap', 'Thunderclap', 'cone', 1, {'range': 10, 'angle': 70, 'knockback': 3.4})],
    'Flight': [('flight_dash', 'Flight', 'dash', 0, {'distance': 16, 'knockback': 1.4})],
    'Superhuman Durability': [('steel_skin', 'Unbreakable', 'infinity', 1, {'duration': 120, 'absorption': 24})],
    'Invulnerability': [('invulnerable', 'Invulnerability', 'infinity', 1, {'duration': 160, 'absorption': 30})],
    'Superhuman Speed': [('super_speed', 'Super Speed', 'dash', 0, {'distance': 18, 'knockback': 1.6}),
                         ('speed_blitz', 'Speed Blitz', 'barrage', 1, {'count': 10, 'spread': 30, 'range': 12})],
    'Speed Force Conduit': [('speed_force_dash', 'Speed Force Dash', 'dash', 0, {'distance': 22, 'knockback': 2.0}),
                            ('speed_force_vortex', 'Speed Force Vortex', 'vortex', 1, {'radius': 6}),
                            ('lightning_throw', 'Lightning Throw', 'projectile', 1, {'range': 34, 'effects': 'slowness:3:2'}),
                            ('infinite_mass_punch', 'Infinite Mass Punch', 'repulse', 2, {'radius': 5, 'knockback': 5})],
    'Superhuman Stamina': [('second_wind', 'Second Wind', 'self', 1, {'heal': 30, 'self_effects': 'regeneration:8:1'})],
    'Superhuman Endurance': [('second_wind', 'Second Wind', 'self', 1, {'heal': 30, 'self_effects': 'regeneration:8:1'})],
    'Superhuman Agility': [('acrobatic_flip', 'Acrobatic Flip', 'blink', 0, {'distance': 10})],
    'Superhuman Reflexes': [('reflex_counter', 'Lightning Reflexes', 'codegeass:future_sight', 1, {'duration': 160, 'dodges': 3})],
    'Energy Projection': [('energy_blast', 'Energy Blast', 'beam', 0, {'range': 34})],
    'Natural energy blasts': [('energy_blast', 'Energy Blast', 'beam', 0, {'range': 34})],
    'Equipment provided energy blasts': [('energy_blast', 'Energy Blast', 'beam', 0, {'range': 34})],
    'Thermal-Blast': [('thermal_blast', 'Thermal Blast', 'beam', 0, {'range': 34, 'fire_seconds': 4})],
    'Thermal Blast': [('thermal_blast', 'Thermal Blast', 'beam', 0, {'range': 34, 'fire_seconds': 4})],
    'Electro-Blast': [('electro_blast', 'Electro-Blast', 'projectile', 0, {'range': 30, 'effects': 'slowness:3:1'})],
    'Eldritch Blast': [('eldritch_blast', 'Eldritch Blast', 'beam', 0, {'range': 32, 'effects': 'wither:3:0'})],
    'Magic': [('eldritch_bolt', 'Eldritch Bolt', 'projectile', 0, {'range': 30}),
              ('mystic_ward', 'Mystic Ward', 'infinity', 1, {'duration': 120, 'absorption': 20}),
              ('arcane_storm', 'Arcane Storm', 'vortex', 2, {'radius': 6})],
    'Sorcery': [('eldritch_bolt', 'Eldritch Bolt', 'projectile', 0, {'range': 30}), ('mystic_ward', 'Mystic Ward', 'infinity', 1, {})],
    'Telepathy': [('mind_blast', 'Mind Blast', 'freeze_frame', 0, {'range': 14, 'duration': 40, 'effects': 'nausea:6:0'})],
    'Mind Control': [('mind_control', 'Mind Control', 'swap', 1, {'range': 20, 'effects': 'nausea:6:0,slowness:4:2'})],
    'Telekinesis': [('telekinetic_throw', 'Telekinetic Throw', 'repulse', 0, {'radius': 4, 'knockback': 3.2, 'launch': 0.8}),
                    ('telekinetic_crush', 'Telekinetic Crush', 'pull', 1, {'radius': 7, 'pull': 1.4})],
    'Psychokinesis': [('telekinetic_throw', 'Telekinetic Throw', 'repulse', 0, {'radius': 4, 'knockback': 3.2})],
    'Teleportation': [('teleport', 'Teleport', 'blink', 0, {'distance': 20})],
    'Dimensional Travel': [('dimensional_rift', 'Dimensional Rift', 'blink', 1, {'distance': 24})],
    'Interstellar Travel': [('warp_flight', 'Interstellar Flight', 'dash', 1, {'distance': 24})],
    'Size Alteration': [('grow_giant', 'Giant Growth', 'self', 1, {'self_effects': 'strength:20:2,resistance:20:1'}),
                        ('giant_stomp', 'Giant Stomp', 'slam', 1, {'radius': 6})],
    'Accelerated Healing': [('healing_factor', 'Healing Factor', 'self', 0, {'heal': 40, 'self_effects': 'regeneration:10:1'})],
    'Regeneration': [('regenerate', 'Regenerate', 'self', 0, {'heal': 60, 'self_effects': 'regeneration:12:2'})],
    'Healing': [('heal', 'Healing Touch', 'self', 0, {'heal': 50})],
    'Immortality': [('undying', 'Undying', 'self', 2, {'heal': 80, 'self_effects': 'regeneration:20:2,resistance:20:1'})],
    'Resurrection': [('return_from_death', 'Return from Death', 'self', 2, {'heal': 100, 'self_effects': 'absorption:30:3'})],
    'Pyrokinesis': [('fire_blast', 'Fire Blast', 'eruption', 0, {'range': 24, 'fire_seconds': 6}),
                    ('firestorm', 'Firestorm', 'vortex', 1, {'radius': 6, 'fire_seconds': 5})],
    'Cryokinesis': [('ice_blast', 'Ice Blast', 'projectile', 0, {'range': 28, 'freeze_seconds': 4}),
                    ('ice_prison', 'Ice Prison', 'construct', 1, {'shape': 'spikes', 'block': 'minecraft:packed_ice', 'freeze_seconds': 6})],
    'Electrokinesis': [('lightning_bolt', 'Lightning Bolt', 'projectile', 0, {'range': 32, 'effects': 'slowness:3:1'}),
                       ('chain_lightning', 'Chain Lightning', 'barrage', 1, {'count': 6, 'effects': 'slowness:3:1'})],
    'Electromagnetism': [('magnetic_pull', 'Magnetic Pull', 'pull', 0, {'radius': 8})],
    'Magnetic Manipulation': [('magnetic_pull', 'Magnetic Pull', 'pull', 0, {'radius': 8})],
    'Hydrokinesis': [('water_jet', 'Water Jet', 'beam', 0, {'range': 26}), ('tidal_wave', 'Tidal Wave', 'cone', 1, {'range': 10, 'angle': 90, 'knockback': 3})],
    'Aerokinesis': [('wind_blast', 'Wind Blast', 'repulse', 0, {'radius': 5, 'knockback': 3.4}), ('cyclone', 'Cyclone', 'vortex', 1, {'radius': 6})],
    'Weather Manipulation': [('call_lightning', 'Call Lightning', 'eruption', 0, {'range': 30, 'radius': 3, 'effects': 'slowness:3:1'}),
                             ('storm', 'Living Storm', 'vortex', 1, {'radius': 7})],
    'Geokinesis': [('earth_spike', 'Earth Spikes', 'construct', 0, {'shape': 'spikes', 'block': 'minecraft:stone'}),
                   ('earthquake', 'Earthquake', 'slam', 1, {'radius': 7})],
    'Chlorokinesis': [('vine_lash', 'Vine Lash', 'pull', 0, {'radius': 7, 'effects': 'poison:4:0'}),
                      ('strangling_vines', 'Strangling Vines', 'construct', 1, {'shape': 'pillar', 'block': 'minecraft:oak_leaves', 'freeze_seconds': 4})],
    'Toxikinesis': [('toxic_cloud', 'Toxic Cloud', 'field', 0, {'effects': 'poison:6:1'})],
    'Gravity Manipulation': [('gravity_well', 'Gravity Well', 'pull', 0, {'radius': 8, 'pull': 1.6}),
                             ('crushing_gravity', 'Crushing Gravity', 'slam', 1, {'radius': 6})],
    'Darkness Manipulation': [('shadow_grasp', 'Shadow Grasp', 'pull', 0, {'radius': 7, 'effects': 'blindness:3:0'})],
    'Photokinesis': [('light_beam', 'Light Beam', 'beam', 0, {'range': 36, 'effects': 'blindness:2:0'})],
    'Sound Manipulation': [('sonic_scream', 'Sonic Scream', 'cone', 0, {'range': 9, 'angle': 60, 'knockback': 2.8})],
    'Radiation Production': [('radiation_burst', 'Radiation Burst', 'field', 0, {'effects': 'wither:4:0,weakness:6:0'})],
    'Disintegration': [('disintegrate', 'Disintegration Ray', 'beam', 1, {'range': 30, 'pierce': 2})],
    'Energy Absorption': [('absorb_energy', 'Absorb Energy', 'pull', 1, {'radius': 6, 'lifesteal': 0.5})],
    'Power Absorption': [('absorb_power', 'Absorb Power', 'pull', 1, {'radius': 6, 'lifesteal': 0.6})],
    'Matter Absorption': [('absorb_matter', 'Absorb Matter', 'self', 1, {'self_effects': 'resistance:20:2', 'absorption': 20})],
    'Energy Construct Creation': [('energy_construct', 'Energy Construct', 'construct', 0, {'shape': 'wall', 'height': 4}),
                                  ('construct_fist', 'Construct Fist', 'repulse', 1, {'radius': 4, 'knockback': 3})],
    'Equipment provided energy construct creation': [('energy_construct', 'Energy Construct', 'construct', 0, {'shape': 'wall', 'height': 4})],
    'Force Field': [('force_field', 'Force Field', 'infinity', 0, {'duration': 120, 'absorption': 20})],
    'Equipment provided force field': [('force_field', 'Force Field', 'infinity', 0, {'duration': 120, 'absorption': 20})],
    'Intangibility': [('phase', 'Intangibility', 'self', 0, {'self_effects': 'invisibility:6:0,resistance:6:4'})],
    'Phasing': [('phase', 'Phasing', 'self', 0, {'self_effects': 'invisibility:6:0,resistance:6:4'})],
    'Density Control': [('density_shift', 'Density Shift', 'infinity', 0, {'duration': 100, 'absorption': 24})],
    'Invisibility': [('vanish', 'Invisibility', 'self', 0, {'self_effects': 'invisibility:15:0,speed:10:0'})],
    'Elasticity': [('stretch_punch', 'Stretch Punch', 'strike', 0, {'range': 9, 'knockback': 1.8}),
                   ('stretch_whip', 'Stretch Whip', 'cone', 1, {'range': 8, 'angle': 150})],
    'Metamorphosis': [('shapeshift', 'Shapeshift', 'swap', 0, {'range': 20, 'effects': 'nausea:4:0'})],
    'Transformation': [('transform', 'Transform', 'self', 1, {'self_effects': 'strength:20:1,resistance:20:1', 'heal': 20})],
    'Animal Mimicry': [('animal_form', 'Animal Form', 'self', 0, {'self_effects': 'speed:15:1,strength:15:1'})],
    'Therianthropy': [('beast_form', 'Beast Form', 'self', 0, {'self_effects': 'speed:15:1,strength:15:1'})],
    'Lycanthropy': [('werewolf_form', 'Werewolf Form', 'self', 0, {'self_effects': 'speed:20:1,strength:20:2', 'heal': 20})],
    'Claws': [('claw_rake', 'Claw Rake', 'slash', 0, {'range': 4.5})],
    'Talons': [('talon_dive', 'Talon Dive', 'dash', 0, {'distance': 12})],
    'Fangs': [('bite', 'Savage Bite', 'strike', 0, {'lifesteal': 0.3})],
    'Wings': [('wing_dive', 'Wing Dive', 'dash', 0, {'distance': 16})],
    'Vampire Powers': [('vampire_bite', 'Vampire Bite', 'strike', 0, {'lifesteal': 0.6}), ('mist_form', 'Mist Form', 'blink', 1, {'distance': 14})],
    'Vampirism': [('vampire_bite', 'Vampire Bite', 'strike', 0, {'lifesteal': 0.6})],
    'Necromancy': [('raise_dead', 'Raise the Dead', 'summon', 1, {'entity': 'minecraft:zombie', 'count': 3})],
    'Summoning': [('summon', 'Summoning', 'summon', 1, {'entity': 'minecraft:vex', 'count': 2})],
    'Bio-Fission': [('split', 'Bio-Fission', 'summon', 1, {'count': 2})],
    'Animal Control': [('call_the_wild', 'Call of the Wild', 'summon', 0, {'entity': 'minecraft:wolf', 'count': 3})],
    'Illusion Casting': [('illusion', 'Illusion', 'swap', 0, {'range': 20, 'effects': 'blindness:4:0,nausea:4:0'})],
    'Hypnosis': [('hypnotize', 'Hypnotize', 'freeze_frame', 0, {'range': 12, 'duration': 60})],
    'Possession': [('possess', 'Possession', 'swap', 1, {'range': 16, 'effects': 'nausea:6:0,weakness:6:1'})],
    'Fear Projection': [('fear_toxin', 'Fear Projection', 'field', 0, {'effects': 'weakness:6:1,slowness:4:1,nausea:5:0'})],
    'Chronokinesis': [('time_stop', 'Time Stop', 'freeze_frame', 1, {'range': 14, 'duration': 60, 'freeze_seconds': 5})],
    'Reality Alteration': [('rewrite_reality', 'Rewrite Reality', 'domain', 2, {'radius': 12})],
    'Omnipotence': [('omnipotence', 'Omnipotence', 'domain', 2, {'radius': 16, 'duration': 240})],
    'Cosmic Awareness': [('cosmic_awareness', 'Cosmic Awareness', 'codegeass:future_sight', 1, {'duration': 300, 'dodges': 4})],
    'Precognition': [('precognition', 'Precognition', 'codegeass:future_sight', 0, {'duration': 240, 'dodges': 3})],
    'Clairvoyance': [('far_sight', 'Clairvoyance', 'mark', 0, {'range': 40, 'count': 3})],
    'Enhanced Senses': [('heightened_senses', 'Heightened Senses', 'mark', 0, {'range': 30})],
    'Enhanced Vision': [('xray_vision', 'Enhanced Vision', 'mark', 0, {'range': 40})],
    'Enhanced Hearing': [('super_hearing', 'Super Hearing', 'mark', 0, {'range': 36})],
    'Echolocation': [('echolocation', 'Echolocation', 'mark', 0, {'range': 30})],
    'Super-Breath': [('super_breath', 'Super-Breath', 'cone', 0, {'range': 9, 'angle': 60, 'knockback': 3.2, 'freeze_seconds': 3})],
    'Super-Leaping': [('super_leap', 'Super Leap', 'slam', 0, {'distance': 14, 'radius': 4})],
    'Molecular Reconstruction': [('transmute', 'Transmute Matter', 'construct', 1, {'shape': 'pillar', 'block': 'minecraft:gold_block'})],
    'Elemental Transmutation': [('transmute', 'Transmute Elements', 'construct', 1, {'shape': 'pillar', 'block': 'minecraft:gold_block'})],
    'Molecular Acceleration': [('molecular_acceleration', 'Molecular Acceleration', 'area_burst', 1, {'explode': 2})],
    'Mechanokinesis': [('technopathy', 'Technopathy', 'freeze_frame', 0, {'range': 16, 'duration': 40})],
    'Cybernetic Enhancement': [('cybernetic_cannon', 'Sonic Cannon', 'beam', 0, {'range': 32})],
    'Android Body': [('android_blast', 'Android Blast', 'beam', 0, {'range': 30})],
    'Robot Body': [('robot_blast', 'Laser Blast', 'beam', 0, {'range': 30})],
    'Infection': [('infect', 'Infection', 'field', 0, {'effects': 'poison:6:1,hunger:6:2'})],
    'Zombie Physiology': [('undead_bite', 'Undead Bite', 'strike', 0, {'lifesteal': 0.3, 'effects': 'hunger:6:2'})],
    'Fatal Touch': [('death_touch', 'Touch of Death', 'strike', 1, {'effects': 'wither:5:2'})],
    'Divine Empowerment': [('divine_wrath', 'Divine Wrath', 'eruption', 1, {'range': 26, 'radius': 4})],
    'Divine Grace': [('divine_grace', 'Divine Grace', 'self', 1, {'heal': 40, 'self_effects': 'resistance:20:1'})],
    'Power Distribution': [('empower_allies', 'Empower', 'field', 1, {'on_self': 1, 'effects': 'strength:10:1'})],
    'Power Replication': [('copy_power', 'Power Mimicry', 'pull', 1, {'radius': 6, 'lifesteal': 0.3})],
    'Energy Negation': [('negate', 'Energy Negation', 'field', 1, {'effects': 'weakness:8:2'})],
    'Thermokinesis': [('heat_wave', 'Heat Wave', 'field', 0, {'effects': 'weakness:4:0', 'fire_seconds': 4})],
    'Ectokinesis': [('ectoplasm', 'Ectoplasmic Burst', 'projectile', 0, {'range': 26, 'effects': 'wither:3:0'})],
    'Astral Projection': [('astral_form', 'Astral Projection', 'blink', 0, {'distance': 18})],
    'Empathy': [('empathic_wave', 'Empathic Wave', 'field', 0, {'effects': 'weakness:5:0'})],
    'Probability Manipulation': [('jinx', 'Hex of Misfortune', 'field', 0, {'effects': 'unluck:10:2,slowness:4:1'})],
    'Prehensile Hair': [('hair_lash', 'Hair Lash', 'pull', 0, {'radius': 6})],
    'Adhesion': [('wall_crawl', 'Wall Crawl', 'blink', 0, {'distance': 10})],
    'Amphibian': [('tidal_surge', 'Tidal Surge', 'dash', 0, {'distance': 14})],
    'Self-Sustenance': [('endure', 'Self-Sustenance', 'self', 1, {'heal': 20, 'self_effects': 'saturation:5:0'})],
    'Bio-Fusion': [('fuse', 'Bio-Fusion', 'self', 1, {'self_effects': 'strength:20:2,resistance:20:1', 'heal': 30})],
    'Omniscience': [('omniscience', 'Omniscience', 'codegeass:future_sight', 2, {'duration': 400, 'dodges': 6})],
    'Omnipresence': [('omnipresence', 'Omnipresence', 'blink', 2, {'distance': 30})],
    'Necrotic Empowerment': [('necrotic_surge', 'Necrotic Surge', 'pull', 1, {'radius': 7, 'lifesteal': 0.5})],
    'Removable Limbs': [('flying_limbs', 'Detached Limbs', 'barrage', 0, {'count': 4})],
    'Crystal Generation': [('crystal_spikes', 'Crystal Spikes', 'construct', 0, {'shape': 'spikes', 'block': 'minecraft:amethyst_block'})],
    'Blood Control': [('blood_bend', 'Blood Control', 'freeze_frame', 1, {'range': 12, 'duration': 50, 'effects': 'wither:3:0'})],
    'Oneiromancy': [('dream_walk', 'Dream Walk', 'freeze_frame', 0, {'range': 14, 'duration': 60, 'effects': 'blindness:4:0'})],
    'Exorcism': [('exorcise', 'Exorcism', 'area_burst', 1, {'radius': 5})],
    'Divination': [('divination', 'Divination', 'codegeass:future_sight', 0, {'duration': 200, 'dodges': 2})],
    'Psychic Link': [('psychic_link', 'Psychic Link', 'mark', 0, {'range': 30})],
    'Chi Manipulation': [('chi_strike', 'Chi Strike', 'strike', 0, {'chance': 0.5, 'crit': 2.2})],
    'Pheromone Control': [('pheromones', 'Pheromones', 'swap', 0, {'range': 14, 'effects': 'weakness:6:1,nausea:4:0'})],
    'Deflection': [('deflect', 'Deflection', 'infinity', 0, {'duration': 80, 'absorption': 16})],
    # skills (Abilities field)
    'Hand-to-Hand Combat (Advanced)': [('combo', 'Combo Rush', 'barrage', 0, {'range': 6, 'count': 5}),
                                       ('takedown', 'Takedown', 'strike', 0, {'chance': 0.4, 'crit': 2.0, 'knockback': 1.6})],
    'Hand-to-Hand Combat (Expert)': [('combo', 'Combo Rush', 'barrage', 0, {'range': 6, 'count': 6}),
                                     ('takedown', 'Takedown', 'strike', 0, {'chance': 0.5, 'crit': 2.2, 'knockback': 1.8})],
    'Hand-to-Hand Combat (Basic)': [('punch', 'Punch', 'strike', 0, {})],
    'Martial Arts': [('martial_combo', 'Martial Arts Combo', 'barrage', 0, {'range': 6, 'count': 6}),
                     ('spinning_kick', 'Spinning Kick', 'cone', 0, {'range': 4.5, 'angle': 180})],
    'Boxing': [('haymaker', 'Haymaker', 'strike', 0, {'knockback': 2.2})],
    'Acrobatics': [('acrobatic_flip', 'Acrobatic Flip', 'blink', 0, {'distance': 10})],
    'Marksmanship': [('marksman_shot', 'Marksman Shot', 'projectile', 0, {'range': 40})],
    'Swordsmanship': [('sword_slash', 'Sword Slash', 'slash', 0, {}), ('flurry', 'Blade Flurry', 'barrage', 1, {'range': 6, 'count': 6})],
    'Weaponry': [('weapon_strike', 'Weapon Strike', 'strike', 0, {})],
    'Stealth': [('vanish', 'Vanish', 'self', 0, {'self_effects': 'invisibility:8:0,speed:8:1'})],
    'Escapology': [('escape', 'Escape Artist', 'blink', 0, {'distance': 12})],
    'Indomitable Will': [('indomitable', 'Indomitable Will', 'self', 1, {'self_effects': 'resistance:20:1,strength:20:0', 'heal': 20})],
    'Tactical Analysis': [('tactical_analysis', 'Tactical Analysis', 'mark', 0, {'range': 30, 'effects': 'glowing:15:0,weakness:8:0'})],
    'Gadgetry': [('gadget', 'Gadget', 'area_burst', 0, {'explode': 1})],
    'Leadership': [('rally', 'Rally', 'field', 1, {'on_self': 1, 'effects': 'strength:10:0,resistance:10:0'})],
    'Intimidation': [('intimidate', 'Intimidate', 'field', 0, {'effects': 'weakness:6:1'})],
    'Thievery': [('pickpocket', 'Sleight of Hand', 'blink', 0, {'distance': 8})],
    'Explosives': [('explosive', 'Explosive Charge', 'area_burst', 0, {'explode': 2})],
    'Chemistry': [('chemical_flask', 'Chemical Flask', 'field', 0, {'effects': 'poison:5:1'})],
    'Pilot': [('strafing_run', 'Strafing Run', 'barrage', 1, {'count': 6})],
    'Archery': [('arrow_shot', 'Arrow Shot', 'projectile', 0, {'range': 36}), ('arrow_rain', 'Arrow Rain', 'barrage', 1, {'count': 8})],
}
SKILL_TEMPLATES = {'Hand-to-Hand Combat (Advanced)', 'Hand-to-Hand Combat (Expert)', 'Hand-to-Hand Combat (Basic)', 'Martial Arts', 'Boxing',
                   'Acrobatics', 'Marksmanship', 'Swordsmanship', 'Weaponry', 'Stealth', 'Escapology', 'Indomitable Will', 'Tactical Analysis',
                   'Gadgetry', 'Leadership', 'Intimidation', 'Thievery', 'Explosives', 'Chemistry', 'Pilot', 'Archery'}
# templates that say nothing about fighting
PASSIVE = {'Unique Physiology', 'Alien Physiology', 'Decelerated Aging', 'Enhanced Intellect', 'Genius Level Intellect', 'Eidetic Memory',
           'Multilingualism', 'Toxic Immunity', 'Energy Resistance', 'Enhanced Sense of Smell', 'Science', 'Computer Operation', 'Charisma',
           'Image', 'Formerly', 'TVE', 'Citation', 'Animal Empathy', 'Discern Motivation', 'Eidetic Kinesthesia', 'Superhuman Digestion',
           'Symbiosis', 'Antipathy', 'Balance Manipulation', 'Mimicry', 'Retrocognition', 'Cheating Death', 'Bizarro Physiology',
           'Kryptonian Physiology', 'Amazonian Physiology', 'Amazonian Physiology/Generic', 'Atlantean Physiology', 'Martian Powers',
           'Martian Physiology', 'Tamaranean Physiology', 'Thanagarian Physiology', 'New God Physiology', 'Demonic Physiology', 'Daemonite Physiology'}


def template_kit(tpl, grade):
    kit = T.get(tpl)
    if kit is None and tpl in T:
        return []
    if kit is None:
        return None
    return kit[:1] if grade <= 3 else kit


# ------------------------------------------------------------------------------- Lantern Corps
# corps -> (regex over affiliation / categories, colour, glow, emotion, ring abilities, form label)
CORPS = {
    'green': (r'green lantern corps|green lantern\b', '#2EE85A', '#C8FFD8', 'Willpower', 'Green Lantern'),
    'yellow': (r'sinestro corps|yellow lantern', '#F8D820', '#FFF6B0', 'Fear', 'Sinestro Corps'),
    'red': (r'red lantern', '#E01A1A', '#FF8A6A', 'Rage', 'Red Lantern'),
    'orange': (r'orange lantern|agent orange|larfleeze', '#F07A10', '#FFD090', 'Avarice', 'Orange Lantern'),
    'blue': (r'blue lantern', '#2A7AF0', '#B0D8FF', 'Hope', 'Blue Lantern'),
    'indigo': (r'indigo tribe|indigo lantern', '#5A2AC8', '#C8B0FF', 'Compassion', 'Indigo Tribe'),
    'violet': (r'star sapphire|violet lantern|zamaron', '#C83AB8', '#FFB0F0', 'Love', 'Star Sapphire'),
    'black': (r'black lantern', '#101014', '#7A7A8A', 'Death', 'Black Lantern'),
    'white': (r'white lantern', '#F4F4FA', '#FFFFFF', 'Life', 'White Lantern'),
    'ultraviolet': (r'ultraviolet lantern', '#8A2AE0', '#E0B0FF', 'The Unknown', 'Ultraviolet Lantern'),
}


def lantern_kit(corps, grade):
    col, glow, emotion, label = CORPS[corps][1:]
    k = [A(f'{corps}_ring_blast', f'{label} Ring Blast', 'beam', 0, damage_for('beam', grade, 0), range=36),
         A(f'{corps}_construct', f'{emotion} Construct', 'construct', 0, damage_for('construct', grade, 0), shape='wall', height=4),
         A(f'{corps}_ring_shield', f'{label} Ring Shield', 'infinity', 0, None, duration=120, absorption=20 + grade * 2),
         A(f'{corps}_ring_flight', 'Ring Flight', 'dash', 0, damage_for('dash', grade, 0), distance=18),
         A(f'{corps}_construct_fist', f'{emotion} Construct: Giant Fist', 'repulse', 1, damage_for('repulse', grade, 1), radius=5, knockback=4),
         A(f'{corps}_construct_barrage', f'{emotion} Construct Barrage', 'barrage', 1, damage_for('barrage', grade, 1), count=10),
         A(f'{corps}_ring_oath', f'{label} Oath: Full Charge', 'self', 2, None, self_effects='strength:30:2,resistance:30:1', heal=40)]
    if corps == 'red':
        k[0] = A('rage_plasma', 'Rage Plasma', 'eruption', 0, damage_for('eruption', grade, 0), range=24, fire_seconds=6)
    if corps == 'black':
        k.append(A('black_lantern_rise', 'Rise!', 'summon', 2, None, entity='minecraft:zombie', count=4))
    if corps == 'violet':
        k.append(A('crystal_prison', 'Star Sapphire Crystal', 'freeze_frame', 1, damage_for('freeze_frame', grade, 1), range=16, duration=60))
    if corps == 'blue':
        k.append(A('hope_heal', 'Ring of Hope', 'self', 1, None, heal=60, self_effects='regeneration:12:2'))
    if corps == 'orange':
        k.append(A('avarice_constructs', 'Orange Constructs', 'summon', 1, None, entity='minecraft:vex', count=3))
    if corps == 'indigo':
        k.append(A('indigo_teleport', 'Indigo Teleport', 'blink', 1, None, distance=28))
    if corps == 'yellow':
        k.append(A('fear_construct', 'Fear Construct', 'field', 1, damage_for('field', grade, 1), effects='weakness:6:1,slowness:4:1,nausea:5:0'))
    k.append(A(f'{corps}_lantern_ultimate', f'{label}: Power of the Central Battery', 'beam', 2, damage_for('beam', grade, 2, True), ult=True,
               range=48, width=2.2))
    return k, (col, glow)


def corps_of(text):
    t = text.lower()
    for k, (rx, *_rest) in CORPS.items():
        if re.search(rx, t):
            return k
    return None


# ------------------------------------------------------------------------------- shared kits
BAT_GADGETS = [A('batarang', 'Batarang', 'projectile', 0, None, range=30),
               A('grapnel_gun', 'Grapnel Gun', 'blink', 0, None, distance=16),
               A('smoke_pellet', 'Smoke Pellet', 'field', 0, None, effects='blindness:4:0,slowness:3:0', radius=4),
               A('explosive_gel', 'Explosive Gel', 'area_burst', 1, None, explode=2),
               A('batarang_volley', 'Batarang Volley', 'barrage', 1, None, count=6, spread=26),
               A('detective_mode', 'Detective Mode', 'mark', 0, None, range=40, count=4, effects='glowing:20:0')]
TRICK_ARROWS = [A('trick_arrow', 'Trick Arrow', 'projectile', 0, None, range=40),
                A('explosive_arrow', 'Explosive Arrow', 'area_burst', 0, None, explode=2),
                A('net_arrow', 'Net Arrow', 'freeze_frame', 1, None, range=24, duration=50),
                A('arrow_storm', 'Arrow Storm', 'barrage', 1, None, count=10, spread=20),
                A('boxing_glove_arrow', 'Boxing Glove Arrow', 'repulse', 0, None, radius=2, knockback=3.4)]
AMAZON = [A('bracelets_of_submission', 'Bracelets of Submission', 'infinity', 0, None, duration=100, absorption=24),
          A('lasso_of_truth', 'Lasso of Truth', 'freeze_frame', 0, None, range=12, duration=50),
          A('amazon_strike', 'Amazon Strike', 'strike', 0, None, knockback=2.2, chance=0.4, crit=2.0),
          A('bracelet_clash', 'Bracelet Clash', 'repulse', 1, None, radius=6, knockback=3.6),
          A('tiara_throw', 'Tiara Throw', 'projectile', 1, None, range=30),
          A('godkiller_strike', 'Godkiller Strike', 'slash', 2, None, range=8, width=2, ult=True)]
MARTIAN = [A('martian_vision', 'Martian Vision', 'beam', 0, None, range=34, fire_seconds=2),
           A('martian_phase', 'Martian Phasing', 'self', 0, None, self_effects='invisibility:6:0,resistance:6:4'),
           A('martian_shapeshift', 'Martian Shapeshift', 'self', 1, None, self_effects='strength:20:2,resistance:20:1'),
           A('martian_telepathy', 'Martian Telepathy', 'freeze_frame', 1, None, range=18, duration=60, effects='nausea:6:0'),
           A('martian_mind_blast', 'Martian Mind Blast', 'field', 2, None, effects='nausea:8:0,weakness:8:2', ult=True)]
KRYPTONIAN = [A('heat_vision', 'Heat Vision', 'beam', 0, None, range=40, fire_seconds=4),
              A('freeze_breath', 'Freeze Breath', 'cone', 0, None, range=9, angle=60, freeze_seconds=4, knockback=2.6),
              A('super_punch', 'Super Punch', 'strike', 0, None, range=4.5, knockback=3.0, chance=0.4, crit=2.0),
              A('flight_dash', 'Flight', 'dash', 0, None, distance=20, knockback=1.8),
              A('xray_vision', 'X-Ray Vision', 'mark', 0, None, range=48, count=4),
              A('thunderclap', 'Thunderclap', 'cone', 1, None, range=10, angle=70, knockback=3.8),
              A('super_speed_barrage', 'Super-Speed Barrage', 'barrage', 1, None, count=12, spread=26, range=12),
              A('solar_flare', 'Solar Flare', 'area_burst', 2, None, radius=9, explode=4, ult=True)]
ATLANTEAN = [A('tidal_surge', 'Tidal Surge', 'dash', 0, None, distance=14),
             A('water_blast', 'Hydro Blast', 'beam', 0, None, range=28),
             A('call_of_the_sea', 'Call of the Sea', 'summon', 1, None, entity='minecraft:dolphin', count=3),
             A('tsunami', 'Tsunami', 'cone', 2, None, range=12, angle=120, knockback=4, ult=True)]
TAMARANEAN = [A('starbolt', 'Starbolt', 'projectile', 0, None, range=34, fire_seconds=3),
              A('starbolt_barrage', 'Starbolt Barrage', 'barrage', 1, None, count=10),
              A('solar_nova', 'Solar Nova', 'area_burst', 2, None, radius=8, explode=3, ult=True)]
THANAGARIAN = [A('wing_dive', 'Wing Dive', 'dash', 0, None, distance=16),
               A('nth_metal_mace', 'Nth Metal Mace', 'strike', 0, None, knockback=2.4, chance=0.4, crit=2.2),
               A('aerial_slam', 'Aerial Slam', 'slam', 1, None, radius=5)]
NEW_GOD = [A('mother_box_boom_tube', 'Boom Tube', 'blink', 0, None, distance=28),
           A('astro_force', 'Astro-Force', 'beam', 1, None, range=40),
           A('new_god_might', 'Might of the New Gods', 'self', 1, None, self_effects='strength:30:2,resistance:30:1', heal=40)]
DEMON = [A('hellfire', 'Hellfire', 'eruption', 0, None, range=24, fire_seconds=8),
         A('demonic_grasp', 'Demonic Grasp', 'pull', 1, None, radius=7, lifesteal=0.4),
         A('summon_hellspawn', 'Summon Hellspawn', 'summon', 2, None, entity='minecraft:blaze', count=3)]
SPEED_FORCE = T['Speed Force Conduit']
SHAZAM = [A('magic_lightning', 'SHAZAM!', 'eruption', 0, None, range=30, radius=3, effects='slowness:3:1'),
          A('wisdom_of_solomon', 'Wisdom of Solomon', 'codegeass:future_sight', 0, None, duration=240, dodges=3),
          A('strength_of_hercules', 'Strength of Hercules', 'strike', 0, None, knockback=3.0, chance=0.5, crit=2.2),
          A('stamina_of_atlas', 'Stamina of Atlas', 'self', 1, None, heal=40, self_effects='resistance:20:2'),
          A('power_of_zeus', 'Power of Zeus', 'beam', 1, None, range=40, effects='slowness:3:1'),
          A('courage_of_achilles', 'Courage of Achilles', 'infinity', 1, None, duration=140, absorption=28),
          A('speed_of_mercury', 'Speed of Mercury', 'dash', 0, None, distance=22),
          A('rock_of_eternity', 'Rock of Eternity', 'domain', 2, None, radius=12, ult=True)]
