"""Turns One Piece techniques into the combat framework's ability behaviours.

`behaviour(name, desc, element)` maps a technique to a behaviour from its name first, then its wiki
description, then the element of the Devil Fruit it belongs to (a Logia's fire, ice, light...).
Haki, the Six Powers and the fighting arts every fighter of a kind shares live here too.
"""
import re


def A(id, name, beh, stage, dmg=None, ult=False, res=None, cd=None, **params):
    return dict(id=id, name=name, behavior=beh, stage=stage, damage=dmg, ultimate=ult, resource=res, cooldown=cd, params=params)


# ------------------------------------------------------------------------------- name / description keywords
KEYS = [
    (r'\broom\b|shambles|scan|takt|swap|exchange|switch', 'swap', {'others': 1}),
    (r'heal|cure|restor|regenerat|recover|revive|treatment|medicine|rumble ball', 'self', {'heal': 40}),
    (r'^soru|shave|teleport|warp|blink|geppo|moonwalk|sky walk|flash step|kami-e|paper art', 'blink', {}),
    (r'barrier|shield|wall|defen[cs]e|block|protect|guard|tekkai|iron body|armou?r|hardening|coat', 'infinity', {}),
    (r'gatling|barrage|rain|storm of|hail|volley|machine gun|rapid|flurry|thousand|hundred|rush|shower|meteor shower|spray', 'barrage', {'count': 8}),
    (r'tornado|tatsumaki|whirl|cyclone|vortex|tempest|typhoon|hurricane|twister|spin', 'vortex', {}),
    (r'ray|beam|laser|yasakani|light speed|cannon blast|blaster|ama no murakumo|spear of light', 'beam', {}),
    (r'ice|frost|freez|snow|cold|blizzard|glacier|partisan', 'construct', {'shape': 'spikes', 'block': 'minecraft:packed_ice', 'freeze_seconds': 5}),
    (r'magma|lava|volcan|erupt|meigo|dai funka|inugami', 'eruption', {'fire_seconds': 8}),
    (r'fire|flame|burn|heat|blaze|hiken|enjo|hibashira|inferno|scorch|sun|diable|ifrit', 'eruption', {'fire_seconds': 5}),
    (r'thunder|lightning|electric|electro|volt|raigo|kiten|el thor|spark|denki', 'projectile', {'effects': 'slowness:3:1'}),
    (r'poison|venom|toxin|hydra|acid|gas|miasma|chloro', 'field', {'effects': 'poison:6:1'}),
    (r'smoke|sand|desert|dry|sables|withering|mirage', 'field', {'effects': 'weakness:5:1,slowness:4:0'}),
    (r'quake|earthquake|tremor|gura|shatter|seism|shake|kaishin', 'repulse', {'knockback': 3.2}),
    (r'bomb|blast|explo|burst|detonat|impact|kong|bazooka|cannon|grenade|mortar|dynamite', 'area_burst', {'explode': 2}),
    (r'summon|creat\w* (?:a |an )?(?:army|soldier|clone|beast)|clone|soldier|homies|army|zombie|minion|puppet|doll', 'summon',
     {'entity': 'minecraft:zombie', 'count': 2}),
    (r'illusion|hypno|decei|mirror|confus|mimic|imitat|copy|disguise|memory|dream|hallucinat', 'swap', {'effects': 'nausea:5:0'}),
    (r'black hole|darkness|kurouzu|gravit|pull|absorb|drain|devour|suck|steal|magnet|attract|liberation', 'pull', {'lifesteal': 0.4}),
    (r'bind|trap|cage|net|string|thread|seal|paraly|immobil|restrain|stop|stone|petrif|sleep|wax|glue|mochi|chain|rope|tie', 'freeze_frame', {}),
    (r'arrow|shot|shoot|bullet|projectil|throw|missile|needle|snipe|bow|pellet|gun|pistol(?! )|star|kabuto|lead star', 'projectile', {}),
    (r'stomp|slam|crash|ground|earth|smash down|hammer|stamp|drop|meteor|fall|press|crush', 'slam', {}),
    (r'domain|field|area|zone|realm|world|garden|island|sea|tide|wave|tsunami|ocean', 'field', {}),
    (r'kick|shoot|sheet|collier|epaule|selle|mouton|concasse|veau|poitrine|gigot|cuisse|longe|jambe', 'strike', {}),
    (r'pistol|punch|fist|seiken|knuckle|headbutt|elbow|palm|grip|grab|strike|blow|smash|jab|uppercut|whip|muchi|shigan|finger', 'strike', {}),
    (r'shishi|sonson|giri|slash|cut|blade|sword|iai|\bzan\b|kiri|sever|tatsu|onigiri|rankyaku|tempest kick|cleave|scythe|claw', 'slash', {}),
    (r'transform|enhanc|power|boost|form|mode|amplif|awaken|gear|point|grow|giant|full body|sulong|inflate|pump', 'self',
     {'self_effects': 'strength:12:1,resistance:12:1'}),
]
ELEMENT = {   # Devil Fruit meaning -> what its plain techniques do when the name says nothing
    'fire': ('eruption', {'fire_seconds': 5}), 'flame': ('eruption', {'fire_seconds': 5}), 'magma': ('eruption', {'fire_seconds': 8}),
    'ice': ('construct', {'shape': 'spikes', 'block': 'minecraft:packed_ice', 'freeze_seconds': 5}),
    'snow': ('construct', {'shape': 'spikes', 'block': 'minecraft:snow_block', 'freeze_seconds': 4}),
    'light': ('beam', {}), 'lightning': ('projectile', {'effects': 'slowness:3:1'}), 'thunder': ('projectile', {'effects': 'slowness:3:1'}),
    'smoke': ('field', {'effects': 'slowness:4:1'}), 'sand': ('field', {'effects': 'weakness:5:1'}), 'dark': ('pull', {'lifesteal': 0.4}),
    'gas': ('field', {'effects': 'poison:6:1'}), 'poison': ('field', {'effects': 'poison:6:1'}), 'quake': ('repulse', {'knockback': 3.2}),
    'tremor': ('repulse', {'knockback': 3.2}), 'string': ('freeze_frame', {}), 'thread': ('freeze_frame', {}), 'rubber': ('strike', {}),
    'wax': ('construct', {'shape': 'pillar', 'block': 'minecraft:white_concrete'}), 'mochi': ('freeze_frame', {}), 'swamp': ('pull', {}),
    'wood': ('construct', {'shape': 'pillar', 'block': 'minecraft:oak_log'}), 'forest': ('construct', {'shape': 'pillar', 'block': 'minecraft:oak_log'}),
    'rain': ('field', {}), 'gravity': ('pull', {}), 'bomb': ('area_burst', {'explode': 2}), 'explosion': ('area_burst', {'explode': 2}),
    'flower': ('barrage', {}), 'blade': ('slash', {}), 'spike': ('barrage', {}), 'barrier': ('infinity', {}), 'heal': ('self', {'heal': 40}),
    'soul': ('pull', {'lifesteal': 0.4}), 'shadow': ('summon', {'entity': 'minecraft:zombie', 'count': 2}), 'hormone': ('self', {'heal': 30}),
    'clear': ('blink', {}), 'door': ('blink', {}), 'slip': ('infinity', {}), 'paw': ('repulse', {'knockback': 3.0}),
    'magnet': ('pull', {}), 'chain': ('freeze_frame', {}), 'stone': ('slam', {}), 'mirror': ('swap', {}), 'clone': ('swap', {}),
}


def element_of(meaning):
    t = (meaning or '').lower()
    for k in ELEMENT:
        if re.search(r'\b' + k, t):
            return k
    return None


def behaviour(name, desc='', element=None):
    n = name.lower()
    for rx, beh, extra in KEYS:
        if re.search(rx, n):
            return beh, dict(extra)
    if element and element in ELEMENT:
        beh, extra = ELEMENT[element]
        return beh, dict(extra)
    text = (desc or '')[:260].lower()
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
            'swap': 0.3, 'pull': 0.8, 'vortex': 0.9, 'repulse': 1.0, 'construct': 1.0, 'onepiece:conquerors_haki': 0.6}.get(beh, 1.0)
    return round(base * mult * [1.0, 1.6, 2.4][min(stage, 2)] * (1.5 if ult else 1.0), 1)


# ------------------------------------------------------------------------------- Haki
def haki(kinds, grade, stage_of):
    """Abilities for the kinds of Haki a character uses ('armament', 'observation', 'king').
    `stage_of(kind)` says which stage each one belongs to."""
    out = []
    if 'armament' in kinds:
        st = stage_of('armament')
        out.append(A('armament_haki', 'Armament Haki: Hardening', 'self', st, None,
                     self_effects=f'strength:20:{1 if grade < 7 else 2},resistance:20:{0 if grade < 7 else 1}', absorption=6 + grade * 2))
        if grade >= 7:
            out.append(A('ryuo', 'Armament Haki: Emission', 'strike', min(2, st + 1), damage_for('strike', grade, min(2, st + 1)) * 1.2,
                         range=6, knockback=2.4, chance=0.5, crit=2.4))
    if 'observation' in kinds:
        st = stage_of('observation')
        out.append(A('observation_haki', 'Observation Haki', 'codegeass:future_sight', st, None, duration=200 + grade * 20,
                     dodges=2 + grade // 3))
    if 'king' in kinds:
        st = stage_of('king')
        out.append(A('supreme_king_haki', 'Supreme King Haki', 'onepiece:conquerors_haki', st, damage_for('onepiece:conquerors_haki', grade, st),
                     radius=8 + grade, threshold=0.25 + grade * 0.03, stun=60 + grade * 8))
        if grade >= 8:
            out.append(A('king_infusion', 'Supreme King Haki: Infusion', 'slash', 2, damage_for('slash', grade, 2, True), ult=True,
                         range=10, width=2, knockback=2.6))
    return out


# ------------------------------------------------------------------------------- shared fighting arts
SIX_POWERS = [('soru', 'Soru', 'blink', 0, {'distance': 14}), ('tekkai', 'Tekkai', 'infinity', 0, {'duration': 80, 'absorption': 24}),
              ('shigan', 'Shigan', 'strike', 0, {'range': 4.5, 'chance': 0.4, 'crit': 2.2}), ('geppo', 'Geppo', 'blink', 1, {'distance': 10}),
              ('rankyaku', 'Rankyaku', 'projectile', 1, {'range': 26}), ('kami_e', 'Kami-e', 'codegeass:future_sight', 1, {'duration': 160, 'dodges': 3}),
              ('rokuogan', 'Rokuogan', 'repulse', 2, {'radius': 5, 'knockback': 3.5})]
FISHMAN_KARATE = [('uchimizu', 'Uchimizu', 'projectile', 0, {'range': 24}), ('karakusagawara_seiken', 'Karakusagawara Seiken', 'repulse', 1,
                                                                              {'radius': 4, 'knockback': 2.6})]
ARCHETYPES = {
    'sword': [('iai', 'Iai Slash', 'slash', 0, {}), ('flying_slash', 'Flying Slash', 'projectile', 1, {'range': 22})],
    'gun': [('pistol_shot', 'Pistol Shot', 'projectile', 0, {'range': 30}), ('rapid_fire', 'Rapid Fire', 'barrage', 1, {'count': 6})],
    'rifle': [('rifle_shot', 'Rifle Shot', 'projectile', 0, {'range': 40}), ('sniper_shot', 'Sniper Shot', 'beam', 1, {'range': 50, 'width': 0.5})],
    'cannon': [('cannon_blast', 'Cannon Blast', 'area_burst', 0, {'explode': 2}), ('bombardment', 'Bombardment', 'barrage', 1, {'count': 5})],
    'spear': [('thrust', 'Spear Thrust', 'strike', 0, {'range': 5.5}), ('sweep', 'Sweeping Strike', 'cone', 1, {'range': 5})],
    'axe': [('cleave', 'Cleave', 'cone', 0, {'range': 4.5}), ('ground_split', 'Ground Splitter', 'slam', 1, {})],
    'club': [('club_smash', 'Club Smash', 'strike', 0, {'knockback': 1.6}), ('ground_pound', 'Ground Pound', 'slam', 1, {})],
    'whip': [('whip_lash', 'Whip Lash', 'pull', 0, {'radius': 6}), ('whip_storm', 'Whip Storm', 'barrage', 1, {})],
    'staff': [('staff_strike', 'Staff Strike', 'strike', 0, {}), ('spinning_staff', 'Spinning Staff', 'vortex', 1, {'radius': 3})],
    'claw': [('claw_rake', 'Claw Rake', 'slash', 0, {'range': 4}), ('claw_flurry', 'Claw Flurry', 'barrage', 1, {'range': 8})],
    'bow': [('arrow_shot', 'Arrow Shot', 'projectile', 0, {}), ('arrow_rain', 'Arrow Rain', 'barrage', 1, {})],
    'explosive': [('throw_bomb', 'Throw Bomb', 'area_burst', 0, {'explode': 2}), ('carpet_bomb', 'Carpet Bombing', 'barrage', 1, {})],
    'fist': [('punch', 'Punch', 'strike', 0, {}), ('combo', 'Combo Rush', 'barrage', 1, {'range': 6, 'count': 5})],
    'kick': [('kick', 'Kick', 'strike', 0, {}), ('spinning_kick', 'Spinning Kick', 'cone', 1, {'range': 4.5, 'angle': 180})],
    'animal': [('bite', 'Bite', 'strike', 0, {}), ('charge', 'Charge', 'dash', 1, {})],
}
