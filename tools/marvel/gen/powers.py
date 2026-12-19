"""Turns Marvel powers into the combat framework's ability behaviours.

The Marvel Database lists a character's powers as bolded bullets ("Superhuman Strength", "Optic
Blasts", "Telekinesis", "Healing Factor"...), often wrapped in {{Power|...}}. `behaviour(name, desc)`
maps a power to a behaviour from its name first, then its description. Power families every
character of a kind shares (super-soldiers, speedsters, telepaths, sorcerers, armour users,
symbiotes, gamma mutates, cosmic beings) live here too.
"""
import re


def A(id, name, beh, stage, dmg=None, ult=False, res=None, cd=None, **params):
    return dict(id=id, name=name, behavior=beh, stage=stage, damage=dmg, ultimate=ult, resource=res, cooldown=cd, params=params)


# passive traits that are not abilities on their own (they become stats instead)
PASSIVE = re.compile(r'^(superhuman |enhanced |peak human |)(stamina|durability|longevity|agility|reflexes|endurance|senses?|vision|hearing|'
                     r'intelligence|intellect|genius|immortality|physiology|metabolism|lifespan|leaping|equilibrium|condition|accuracy|'
                     r'multilingual|languages|longevity)\b|^(super-genius|gifted|expert|master|skilled|indomitable|leadership|'
                     r'pilot|scientist|engineer|investigat|journalis|photograph|business|wealth|multilingual|tactician|strategist|'
                     r'detective|acting|disguise|escape artist|computer|hacker|inventor|lawyer|physician|surgeon|chemist|teacher)', re.I)

KEYS = [   # (regex over the power's name, behaviour, extra params)
    (r'snap|reality warp|reality manipulation|omnipoten|nigh-omnipoten|cosmic restructur', 'marvel:snap', {}),
    (r'teleport|bamf|portal|dimensional travel|space warp|boom tube|blink|phas(e|ing)|intangib', 'blink', {'distance': 16}),
    (r'super ?speed|superhuman speed|speedster|accelerat|run|dash|charge|tackle|rush', 'dash', {'distance': 14, 'knockback': 1.6}),
    (r'flight|levitat|fly|glid|soar|winged', 'blink', {'distance': 18}),
    (r'heal|regenerat|recover|restor|resurrect|revive|self-repair|cellular', 'self', {'heal': 50}),
    (r'invulnerab|force field|forcefield|shield|barrier|armou?r|bulletproof|absorb|deflect|organic steel|diamond form|ice form', 'infinity', {}),
    (r'optic blast|eye beam|laser|ray|beam|blast|cosmic energy|energy project|photon|nega-?band|repulsor|unibeam|disintegrat|solar|plasma',
     'beam', {}),
    (r'web|net|bind|ensnar|entangl|restrain|paralys|paralyz|petrif|stasis|freeze time|time stop|chrono|hold', 'freeze_frame', {}),
    (r'ice|cold|cryo|frost|freez|snow|blizzard|glacia', 'construct', {'shape': 'spikes', 'block': 'minecraft:packed_ice', 'freeze_seconds': 5}),
    (r'pyro|fire|flame|heat|burn|inferno|hellfire|nova|sun|magma|lava|thermal|combust', 'eruption', {'fire_seconds': 5}),
    (r'electr|lightning|thunder|storm|weather|wind|tornado|hurricane|atmospher', 'projectile', {'effects': 'slowness:3:1'}),
    (r'telekine|psychokine|magnet|gravit|graviton|pull|attract|levitate objects', 'pull', {'pull': 1.4}),
    (r'telepath|mind control|psion|psychic|mental|empath|hypno|illusion|persuasi|possess|mind', 'swap', {'effects': 'nausea:5:0,slowness:3:1'}),
    (r'shape ?shift|morph|mimic|duplicat|clon|copy|power absorption|power mimic|rogue|skrull|metamorph', 'swap', {'others': 1}),
    (r'size|giant|grow|shrink|pym|density', 'self', {'self_effects': 'strength:20:2,resistance:20:1'}),
    (r'summon|conjur|animat|army|swarm|necroman|raise|horde|minion|symbiote spawn|insect|bug|rat|dog|wolf|bird|animal control', 'summon',
     {'entity': 'minecraft:zombie', 'count': 3}),
    (r'drain|life force|absorb life|vampir|soul|leech|siphon', 'pull', {'lifesteal': 0.5}),
    (r'sonic|sound|scream|siren|vibrat|quake|seismic|earthquake|shockwave|thunderclap|concuss', 'repulse', {'knockback': 3.2}),
    (r'explo|detonat|bomb|kinetic|charge objects|implode|nuclear|radiation|gamma|missile', 'area_burst', {'explode': 2}),
    (r'claw|blade|bone|sword|slash|cut|razor|talon|katana', 'slash', {}),
    (r'portal|dimension|domain|realm|pocket|mirror dimension|dark dimension|limbo', 'domain', {}),
    (r'sorcer|magic|mystic|spell|hex|chaos|eldritch|darkforce|dark ?force|occult|witch|ritual', 'vortex', {}),
    (r'tendril|tentacle|stretch|elastic|whip|grapple|chain|lasso', 'pull', {'pull': 1.2}),
    (r'smash|slam|stomp|thunder ?clap|ground|leap|jump', 'slam', {}),
    (r'stealth|invisib|camoufl|shadow|darkness|cloak', 'field', {'effects': 'blindness:4:0', 'on_self': 0}),
    (r'poison|toxin|venom|acid|gas|disease|plague|bio', 'field', {'effects': 'poison:6:1'}),
    (r'precog|danger sense|spider-sense|future|clairvoy|cosmic awareness|tactile', 'codegeass:future_sight', {}),
    (r'strength|punch|fist|strike|martial|combat|fight|brawl|kick|boxing', 'strike', {}),
    (r'arrow|archery|bow|marksman|shoot|gun|throw|projectile|shuriken|dart|sling', 'projectile', {}),
    (r'transform|form|mode|rage|berserk|power boost|enhancement|empower|overdrive|hulk out', 'self',
     {'self_effects': 'strength:15:1,resistance:15:1,speed:15:0'}),
]


def behaviour(name, desc=''):
    n = name.lower()
    for rx, beh, extra in KEYS:
        if re.search(rx, n):
            return beh, dict(extra)
    text = (desc or '')[:200].lower()
    for rx, beh, extra in KEYS:
        if re.search(rx, text):
            return beh, dict(extra)
    return 'strike', {}


NO_DAMAGE = ('self', 'infinity', 'summon', 'codegeass:future_sight', 'blink')


def damage_for(beh, grade, stage, ult=False):
    if beh in NO_DAMAGE:
        return None
    base = 9 + grade * 3.2
    mult = {'beam': 1.25, 'eruption': 1.2, 'area_burst': 1.1, 'barrage': 0.55, 'projectile': 0.9, 'field': 0.35, 'freeze_frame': 0.4,
            'swap': 0.3, 'pull': 0.8, 'vortex': 0.9, 'repulse': 1.0, 'construct': 1.0, 'domain': 0.5, 'marvel:snap': 0.9}.get(beh, 1.0)
    return round(base * mult * [1.0, 1.6, 2.4][min(stage, 2)] * (1.5 if ult else 1.0), 1)


# ------------------------------------------------------------------------------- shared kits
# (id, name, behaviour, stage, extra) - one entry per ability a kind of hero shares
KITS = {
    'armor': [('repulsor_blast', 'Repulsor Blast', 'projectile', 0, {'range': 32}), ('micro_missiles', 'Micro-Missile Swarm', 'barrage', 0, {'count': 8}),
              ('armor_flight', 'Boot Jets', 'blink', 0, {'distance': 18}), ('unibeam', 'Unibeam', 'beam', 1, {'range': 44, 'width': 1.2}),
              ('energy_shield', 'Energy Shield', 'infinity', 1, {'duration': 100, 'absorption': 24})],
    'soldier': [('shield_bash', 'Shield Bash', 'strike', 0, {'knockback': 2.0}), ('combat_roll', 'Combat Roll', 'dash', 0, {'distance': 9}),
                ('tactical_strike', 'Tactical Strike', 'cone', 1, {'range': 5, 'angle': 100})],
    'speedster': [('super_speed', 'Super Speed', 'dash', 0, {'distance': 20, 'knockback': 1.4}),
                  ('thousand_punches', 'Thousand-Punch Blur', 'barrage', 1, {'count': 12, 'range': 8}),
                  ('speed_vortex', 'Speed Vortex', 'vortex', 1, {'radius': 5})],
    'telepath': [('mind_blast', 'Psionic Blast', 'beam', 0, {'range': 30, 'effects': 'nausea:4:0'}),
                 ('mind_control', 'Mind Control', 'swap', 0, {'effects': 'slowness:5:2,nausea:5:0'}),
                 ('astral_projection', 'Astral Projection', 'codegeass:future_sight', 1, {'duration': 240, 'dodges': 3}),
                 ('psychic_storm', 'Psychic Storm', 'area_burst', 1, {'radius': 7, 'effects': 'nausea:6:0,weakness:6:1'})],
    'telekinetic': [('telekinetic_grip', 'Telekinetic Grip', 'pull', 0, {'pull': 1.6}),
                    ('telekinetic_throw', 'Telekinetic Hurl', 'repulse', 0, {'knockback': 3.4, 'launch': 1.0}),
                    ('telekinetic_shield', 'Telekinetic Shield', 'infinity', 1, {'duration': 100, 'absorption': 22})],
    'sorcerer': [('mystic_bolts', 'Mystic Bolts', 'barrage', 0, {'count': 6}), ('eldritch_shield', 'Shield of the Seraphim', 'infinity', 0, {}),
                 ('sling_ring', 'Sling Ring Portal', 'blink', 0, {'distance': 20}),
                 ('crimson_bands', 'Crimson Bands of Cyttorak', 'freeze_frame', 1, {'freeze_seconds': 5}),
                 ('mirror_dimension', 'Mirror Dimension', 'domain', 2, {'radius': 12})],
    'gamma': [('gamma_smash', 'Gamma Smash', 'strike', 0, {'knockback': 2.6, 'crit': 2.4}), ('thunderclap', 'Thunderclap', 'repulse', 0, {'knockback': 3.6}),
              ('gamma_leap', 'Gamma Leap', 'slam', 1, {'distance': 16, 'radius': 6}),
              ('worldbreaker', 'Worldbreaker Stomp', 'eruption', 2, {'radius': 9, 'launch': 1.0})],
    'symbiote': [('tendril_lash', 'Symbiote Tendrils', 'pull', 0, {'pull': 1.4}), ('web_symbiote', 'Symbiote Webbing', 'freeze_frame', 0, {}),
                 ('symbiote_maw', 'Devour', 'strike', 1, {'lifesteal': 0.4, 'crit': 2.0}),
                 ('symbiote_spikes', 'Symbiote Spikes', 'construct', 1, {'shape': 'spikes', 'block': 'minecraft:black_concrete'})],
    'spider': [('web_shot', 'Web Shot', 'freeze_frame', 0, {'freeze_seconds': 3}), ('web_swing', 'Web Swing', 'blink', 0, {'distance': 18}),
               ('spider_sense', 'Spider-Sense', 'codegeass:future_sight', 0, {'duration': 240, 'dodges': 3}),
               ('web_barrage', 'Impact Webbing', 'barrage', 1, {'count': 8}), ('spider_strike', 'Spider-Strength Haymaker', 'strike', 0, {'knockback': 2.0})],
    'archer': [('trick_arrow', 'Trick Arrow', 'projectile', 0, {'range': 40}), ('explosive_arrow', 'Explosive Arrow', 'area_burst', 0, {'explode': 2}),
               ('arrow_volley', 'Arrow Volley', 'barrage', 1, {'count': 8})],
    'gunner': [('pistol_shot', 'Pistol Shot', 'projectile', 0, {'range': 30}), ('rapid_fire', 'Rapid Fire', 'barrage', 1, {'count': 8}),
               ('grenade', 'Grenade', 'area_burst', 0, {'explode': 2})],
    'martial': [('martial_combo', 'Martial Arts Combo', 'barrage', 0, {'count': 5, 'range': 6}), ('flying_kick', 'Flying Kick', 'dash', 0, {'distance': 9}),
                ('pressure_point', 'Pressure Point Strike', 'strike', 1, {'effects': 'slowness:4:2'})],
    'blade': [('blade_slash', 'Blade Slash', 'slash', 0, {}), ('blade_flurry', 'Blade Flurry', 'barrage', 1, {'count': 6, 'range': 6})],
    'cosmic': [('cosmic_blast', 'Power Cosmic Blast', 'beam', 0, {'range': 50, 'width': 1.4}), ('cosmic_flight', 'Cosmic Flight', 'blink', 0, {'distance': 24}),
               ('cosmic_shield', 'Cosmic Barrier', 'infinity', 1, {}), ('matter_rearrange', 'Matter Manipulation', 'construct', 1, {'shape': 'pillar'}),
               ('cosmic_nova', 'Cosmic Nova', 'eruption', 2, {'radius': 10})],
    'brute': [('haymaker', 'Haymaker', 'strike', 0, {'knockback': 2.2}), ('ground_pound', 'Ground Pound', 'slam', 1, {})],
    'flyer': [('dive_bomb', 'Dive Bomb', 'dash', 0, {'distance': 16}), ('aerial_strike', 'Aerial Strike', 'strike', 0, {})],
    'beast': [('bite', 'Bite', 'strike', 0, {}), ('pounce', 'Pounce', 'dash', 0, {}), ('rend', 'Rend', 'slash', 1, {})],
    'robot': [('laser', 'Laser', 'beam', 0, {'range': 36}), ('rocket_punch', 'Rocket Punch', 'projectile', 0, {}),
              ('self_destruct', 'Self-Destruct Protocol', 'area_burst', 1, {'explode': 3, 'radius': 6})],
    'tech': [('gadget_bolt', 'Gadget Bolt', 'projectile', 0, {}), ('stun_gadget', 'Stun Gadget', 'freeze_frame', 0, {}),
             ('drone_strike', 'Drone Strike', 'barrage', 1, {'count': 6})],
    'vampire': [('vampire_bite', 'Vampire Bite', 'strike', 0, {'lifesteal': 0.5}), ('mist_form', 'Mist Form', 'blink', 0, {}),
                ('thrall', 'Thrall', 'summon', 1, {'entity': 'minecraft:zombie', 'count': 2})],
    'demon': [('hellfire_blast', 'Hellfire Blast', 'eruption', 0, {'fire_seconds': 6}), ('soul_drain', 'Soul Drain', 'pull', 1, {'lifesteal': 0.5}),
              ('hellgate', 'Hellgate', 'domain', 2, {'radius': 12})],
}


def kit_abilities(kit, grade, max_stage=2, prefix=''):
    out = []
    for aid, nm, beh, st, extra in KITS[kit]:
        st = min(st, max_stage)
        out.append(A(prefix + aid, nm, beh, st, damage_for(beh, grade, st), **extra))
    return out
