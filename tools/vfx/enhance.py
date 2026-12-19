#!/usr/bin/env python3
"""Give every pack's effects the treatment their ability deserves.

Reads each power under src/main/resources/data/<ns>/animecombat/powers/, works out what every VFX file is
used for (a Domain Expansion, a transformation, a beam, a ground slam, a dash, an ultimate...) and adds the
matching set-piece parts from the VFX engine: domes, pillars, beams, vortexes, shockwaves, lightning, impact
frames, speed lines, letterbox bars and camera work.

Added parts carry "flair": true. Each run first strips the previous run's flair parts, so it is safe to run
again after a generator rewrites the pack, and hand-written parts are never touched. A file with
"handcrafted": true is left alone entirely. Domains also get a
"<vfx>_open" file for their one-off opening (the server plays it once when the domain unfolds).

    python3 tools/vfx/enhance.py            # enhance every pack
    python3 tools/vfx/enhance.py bleach sds # only these namespaces
    python3 tools/vfx/enhance.py --check    # exit 1 if anything would change
"""
import glob
import json
import os
import sys
from collections import defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
VFX_DIRS = ['src/client/resources/assets', 'src/main/resources/assets']

PARTICLE_GLOW = {
    'flame': '#FF8A2A', 'small_flame': '#FF9A3A', 'lava': '#FF6A1A', 'soul_fire_flame': '#4FE3FF', 'soul': '#6FD8FF',
    'electric_spark': '#9FE8FF', 'enchant': '#B070FF', 'portal': '#A040FF', 'reverse_portal': '#C060FF',
    'end_rod': '#F4F0FF', 'crit': '#FFF0B0', 'enchanted_hit': '#8FD0FF', 'snowflake': '#CFF4FF',
    'dragon_breath': '#E040FF', 'witch': '#B050D0', 'glow': '#60FFD0', 'sculk_soul': '#30D8E8', 'heart': '#FF4060',
    'totem_of_undying': '#FFE050', 'bubble': '#70C0FF', 'splash': '#60B0FF', 'happy_villager': '#70FF70',
    'cherry_leaves': '#FFB0D0', 'crimson_spore': '#FF4040', 'warped_spore': '#30E0C0', 'sonic_boom': '#40E0FF',
    'damage_indicator': '#FF2030', 'falling_water': '#60B0FF', 'dripping_water': '#60B0FF', 'wax_on': '#FFC040',
}

ULTIMATE_CATEGORIES = {'category/final', 'category/full_power'}


def hex_rgb(h):
    h = h.lstrip('#')
    if len(h) == 8:
        h = h[2:]
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb_hex(c):
    return '#%02X%02X%02X' % tuple(max(0, min(255, int(round(v)))) for v in c)


def lighten(h, t):
    r = hex_rgb(h)
    return rgb_hex(tuple(v + (255 - v) * t for v in r))


def vividness(h):
    r = hex_rgb(h)
    hi, lo = max(r), min(r)
    return hi + (hi - lo) * 0.8


def palette(parts):
    """Main and secondary glow colours for a set of parts: the most vivid colours used, lifted if too dark."""
    seen = []
    for p in parts:
        if p.get('flair'):
            continue
        for key in ('color', 'glow_color', 'core_color', 'secondary_color'):
            v = p.get(key)
            if isinstance(v, str) and v.startswith('#'):
                seen.append(v.upper() if len(v) == 7 else '#' + v[3:].upper())
        for key in ('particle', 'head_particle'):
            v = p.get(key)
            if isinstance(v, str):
                g = PARTICLE_GLOW.get(v.split(':')[-1])
                if g:
                    seen.append(g)
    if not seen:
        return '#C8E8FF', '#FFFFFF'
    ranked = sorted(dict.fromkeys(seen), key=vividness, reverse=True)
    main = ranked[0]
    if max(hex_rgb(main)) < 110:
        main = lighten(main, 0.45)
    second = ranked[1] if len(ranked) > 1 else lighten(main, 0.5)
    if max(hex_rgb(second)) < 90:
        second = lighten(second, 0.5)
    return main, second


def length(p):
    t = p.get('type')
    d = p.get('delay', 0)
    if t == 'projectile':
        return d + p.get('lifetime', 20)
    if t == 'camera':
        return d + max(p.get('shake_ticks', 0), p.get('hitstop', 0))
    if t in ('burst', 'sound', 'screen'):
        return d + 1
    defaults = {'slash': 4, 'ring': 8, 'aura': 20, 'beam': 14, 'lightning': 6, 'dome': 80, 'vortex': 20, 'pillar': 24,
                'shockwave': 12, 'orbit': 40}
    return d + p.get('duration', defaults.get(t, 1))


def total_ticks(parts):
    return max([1] + [length(p) for p in parts])


def flair(p):
    p['flair'] = True
    return p


def camera(shake, ticks, fov=0.1, hitstop=0, radius=16, delay=0):
    c = {'type': 'camera', 'anchor': 'source', 'shake': shake, 'shake_ticks': ticks, 'fov_punch': fov, 'radius': radius}
    if hitstop:
        c['hitstop'] = hitstop
    if delay:
        c['delay'] = delay
    return c


def screen(effect, duration, intensity=1.0, radius=16, color=None, delay=0, anchor='source'):
    s = {'type': 'screen', 'anchor': anchor, 'effect': effect, 'duration': duration, 'intensity': intensity, 'radius': radius}
    if color:
        s['color'] = color
    if delay:
        s['delay'] = delay
    return s


def ultimate_flourish(c, radius=12):
    return [screen('impact', 3, 0.9, radius), screen('flash', 6, 0.5, radius + 8, lighten(c, 0.7)), camera(0.6, 10, 0.12, 2, radius + 8)]


def additions(role, c, c2, info, parts):
    """The parts to add for one role. info carries the ability's params and flags."""
    ult = info.get('ultimate', False)
    radius = float(info.get('radius', 0) or 0)
    if role == 'domain':
        r = max(6.0, min(radius or 12.0, 30.0))
        return [{'type': 'dome', 'anchor': 'origin', 'radius': r, 'duration': 44, 'expand': 1, 'color': c, 'secondary_color': c2,
                 'segments': 24}], 'none'
    if role == 'mode_enter':
        k, n = info.get('stage', 1), max(1, info.get('stages', 1))
        out = [
            {'type': 'pillar', 'anchor': 'source', 'radius': round(0.8 + 0.3 * k, 2), 'height': 10 + 5 * k, 'duration': 18 + 4 * k,
             'color': c, 'core_color': '#FFFFFF'},
            {'type': 'shockwave', 'anchor': 'source', 'radius': 4 + 2 * k, 'duration': 12, 'color': lighten(c, 0.3),
             'debris': 16 * k, 'cracks': 4 + 2 * k},
            screen('flash', 6, 0.35 + 0.15 * k, 20, lighten(c, 0.75)),
            screen('speedlines', 10 + 2 * k, 0.7, 0),
            camera(0.3 + 0.25 * k, 10 + 4 * k, 0.1 + 0.03 * k, 1 if k >= 2 else 0, 24),
        ]
        if k >= 2 or k == n:
            out.insert(0, screen('impact', 3, 0.8 + 0.1 * k, 14))
        if k == n and n >= 2:
            out.append({'type': 'lightning', 'anchor': 'source', 'length': 14, 'branches': 3, 'duration': 6, 'color': lighten(c, 0.4),
                        'from_sky': True})
        return out, 'power_up'
    if role == 'mode_aura':
        k = info.get('stage', 1)
        return [{'type': 'orbit', 'anchor': 'source', 'radius': 1.1 + 0.15 * k, 'count': 2 + k, 'duration': total_ticks(parts),
                 'color': c, 'speed': 1.0 + 0.3 * k, 'height': 1.0}], None
    if role == 'beam':
        rng = float(info.get('range', 16) or 16)
        width = float(info.get('width', 0.8) or 0.8)
        out = [{'type': 'beam', 'anchor': 'source', 'offset': [0, 1.4, 0], 'length': round(min(max(rng, 6.0), 40.0), 1),
                'width': round(min(max(width * 0.45, 0.3), 1.4), 2), 'duration': 14, 'color': c, 'core_color': '#FFFFFF', 'spiral': 1.0},
               screen('speedlines', 8, 0.6, 0)]
        return out + (ultimate_flourish(c) if ult else [camera(0.25, 8, 0.06, 0, 0)]), 'thrust'
    if role == 'vortex':
        r = max(1.5, min(radius or 4.0, 8.0))
        return [{'type': 'vortex', 'anchor': 'origin', 'radius': round(r * 0.6, 2), 'height': round(r * 0.6, 2), 'duration': 12,
                 'color': c, 'arms': 3, 'spin': 1.5, 'inward': True}], 'cast'
    if role in ('area_burst', 'repulse'):
        r = max(3.0, min(radius or 5.0, 16.0))
        out = [{'type': 'shockwave', 'anchor': 'source', 'radius': r, 'duration': 12, 'color': lighten(c, 0.2), 'debris': int(12 + r * 3),
                'cracks': 8}]
        return out + (ultimate_flourish(c, int(r + 6)) if ult else []), 'slam'
    if role == 'slam':
        r = max(3.0, min(radius or 5.0, 16.0))
        out = [{'type': 'shockwave', 'anchor': 'source', 'radius': r, 'duration': 10, 'color': lighten(c, 0.2), 'debris': int(20 + r * 4),
                'cracks': 10}, camera(0.5, 8, 0.08, 1, 12)]
        return out + (ultimate_flourish(c, int(r + 6)) if ult else []), 'slam'
    if role == 'eruption':
        r = max(2.0, min(radius or 3.5, 10.0))
        out = [{'type': 'pillar', 'anchor': 'origin', 'radius': round(r * 0.45, 2), 'height': round(6 + r * 1.5, 1), 'duration': 16,
                'color': c, 'core_color': '#FFFFFF'},
               {'type': 'shockwave', 'anchor': 'origin', 'radius': r, 'duration': 10, 'color': lighten(c, 0.2), 'debris': int(16 + r * 3),
                'cracks': 6}]
        return out + (ultimate_flourish(c, int(r + 8)) if ult else []), 'cast'
    if role in ('dash', 'blink'):
        return [screen('speedlines', 8, 0.7, 0)], None
    if role in ('infinity', 'freeze_frame', 'time_freeze'):
        return [screen('tint', 16, 0.6, 10, c), screen('vignette', 16, 0.6, 10)], None
    if role == 'conquerors_haki':
        return [
            screen('impact', 4, 1.0, 24),
            screen('vignette', 30, 0.9, 32, '#200008'),
            {'type': 'shockwave', 'anchor': 'source', 'radius': 14, 'duration': 16, 'color': '#C01030', 'debris': 40, 'cracks': 12},
            {'type': 'lightning', 'anchor': 'source', 'offset': [0, 1.2, 0], 'length': 10, 'branches': 3, 'duration': 8, 'color': '#FF2040'},
            {'type': 'lightning', 'anchor': 'source', 'offset': [0, 1.2, 0], 'delay': 3, 'length': 12, 'branches': 4, 'duration': 8,
             'color': '#200010'},
            camera(1.0, 20, 0.2, 3, 32),
        ], 'power_up'
    if role in ('geass', 'absolute_obedience', 'memory_rewrite', 'mind_read'):
        return [screen('tint', 10, 0.7, 0, '#FF1030'), screen('vignette', 12, 0.6, 0, '#300008')], None
    if role == 'summon':
        return [{'type': 'pillar', 'anchor': 'source', 'radius': 0.7, 'height': 6, 'duration': 14, 'color': c, 'core_color': '#FFFFFF'},
                {'type': 'shockwave', 'anchor': 'source', 'radius': 3.5, 'duration': 10, 'color': lighten(c, 0.3), 'debris': 12,
                 'cracks': 4}], 'cast'
    if role in ('strike', 'slash', 'barrage', 'cone', 'projectile') and ult:
        return ultimate_flourish(c), None
    return [], None


ROLE_PRIORITY = ['domain', 'mode_enter', 'conquerors_haki', 'beam', 'eruption', 'slam', 'area_burst', 'repulse', 'vortex', 'summon',
                 'infinity', 'freeze_frame', 'time_freeze', 'geass', 'absolute_obedience', 'memory_rewrite', 'mind_read', 'dash',
                 'blink', 'mode_aura', 'strike', 'slash', 'barrage', 'cone', 'projectile']


def collect_roles(namespaces):
    """vfx id -> (role, info) for every ability and mode in the packs."""
    roles = defaultdict(list)
    for f in sorted(glob.glob(os.path.join(ROOT, 'src/main/resources/data/*/animecombat/powers/*.json'))):
        ns = f.split(os.sep)[-4]
        if namespaces and ns not in namespaces:
            continue
        try:
            d = json.load(open(f, encoding='utf-8'))
        except Exception as e:
            print('skip %s: %s' % (f, e), file=sys.stderr)
            continue
        for a in d.get('abilities', []):
            vfx = a.get('vfx')
            if not vfx:
                continue
            behavior = a.get('behavior', '').split(':')[-1]
            tags = set(a.get('tags', []))
            if any(t.startswith('codegeass/geass') for t in tags) and behavior in ('self', 'none', 'command'):
                behavior = 'geass'
            ult = (any(t.startswith('animecombat:ultimate') for t in tags) and a.get('cooldown', 0) >= 200) or bool(tags & ULTIMATE_CATEGORIES)
            info = dict(a.get('params', {}))
            info['ultimate'] = ult
            roles[vfx].append((behavior, info))
        modes = d.get('modes', [])
        for i, m in enumerate(modes):
            if m.get('enter_vfx'):
                roles[m['enter_vfx']].append(('mode_enter', {'stage': i + 1, 'stages': len(modes)}))
            if m.get('aura_vfx'):
                roles[m['aura_vfx']].append(('mode_aura', {'stage': i + 1}))
    return roles


def vfx_file(vid):
    ns, _, path = vid.partition(':')
    for base in VFX_DIRS:
        f = os.path.join(ROOT, base, ns, 'animecombat_vfx', path + '.json')
        if os.path.exists(f):
            return f
    return None


def dump(obj, like):
    if '\n' in like.strip():
        return json.dumps(obj, indent=2, ensure_ascii=False) + ('\n' if like.endswith('\n') else '')
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':') if ', ' not in like else (', ', ': '))


def write_if_changed(f, text, check, changed):
    old = open(f, encoding='utf-8').read() if os.path.exists(f) else None
    if old != text:
        changed.append(f)
        if not check:
            with open(f, 'w', encoding='utf-8') as out:
                out.write(text)


def domain_opening(c, c2, info):
    r = max(6.0, min(float(info.get('radius', 12) or 12), 30.0))
    return {'pose': 'sign', 'parts': [
        {'type': 'sound', 'anchor': 'origin', 'sound': 'minecraft:block.beacon.activate', 'volume': 1.0, 'pitch': 0.5},
        {'type': 'sound', 'anchor': 'origin', 'delay': 14, 'sound': 'minecraft:entity.warden.sonic_boom', 'volume': 0.9, 'pitch': 0.7},
        screen('letterbox', 64, 1.0, r * 2, anchor='origin'),
        screen('vignette', 64, 0.85, r * 2, anchor='origin'),
        screen('tint', 40, 0.4, r * 2, c, 14, 'origin'),
        {'type': 'vortex', 'anchor': 'source', 'offset': [0, 0.2, 0], 'radius': 2.5, 'height': 3.0, 'duration': 14, 'color': c, 'arms': 4,
         'spin': 2.0, 'inward': True},
        {'type': 'dome', 'anchor': 'origin', 'delay': 10, 'radius': r, 'duration': 50, 'expand': 16, 'color': c, 'secondary_color': c2,
         'segments': 28},
        screen('impact', 4, 1.0, r * 1.5, delay=14, anchor='origin'),
        screen('flash', 8, 0.7, r * 2, lighten(c, 0.8), 15, 'origin'),
        {'type': 'shockwave', 'anchor': 'origin', 'delay': 14, 'radius': r, 'duration': 14, 'color': lighten(c, 0.3), 'debris': 60,
         'cracks': 14},
        camera(1.0, 24, 0.22, 3, r * 2, 14),
    ]}


def main(argv):
    check = '--check' in argv
    namespaces = {a for a in argv if not a.startswith('--')}
    roles = collect_roles(namespaces)
    changed, missing, counts = [], 0, defaultdict(int)
    for vid, uses in sorted(roles.items()):
        f = vfx_file(vid)
        if f is None:
            missing += 1
            continue
        text = open(f, encoding='utf-8').read()
        try:
            d = json.loads(text)
        except Exception as e:
            print('skip %s: %s' % (f, e), file=sys.stderr)
            continue
        if d.get('handcrafted'):
            continue
        base = [p for p in d.get('parts', []) if not p.get('flair')]
        if d.get('pose_flair'):
            d.pop('pose', None)
            d.pop('pose_flair', None)
        c, c2 = palette(base)
        # one file can serve several abilities: use the grandest role, the strongest flags
        by_role = defaultdict(dict)
        for behavior, info in uses:
            merged = by_role[behavior]
            for k, v in info.items():
                if k == 'ultimate':
                    merged[k] = merged.get(k, False) or v
                elif k not in merged:
                    merged[k] = v
        role = next((r for r in ROLE_PRIORITY if r in by_role), None)
        extra, pose = additions(role, c, c2, by_role[role], base) if role else ([], None)
        out = dict(d)
        out['parts'] = base + [flair(p) for p in extra]
        if pose and 'pose' not in out:
            out['pose'] = pose
            out['pose_flair'] = True
        counts[role] += 1 if extra else 0
        write_if_changed(f, dump(out, text), check, changed)
        if role == 'domain':
            opening = domain_opening(c, c2, by_role[role])
            of = f[:-5] + '_open.json'
            write_if_changed(of, json.dumps(opening, indent=2) + '\n', check, changed)
    print('enhanced: ' + ', '.join('%s %d' % (k, v) for k, v in sorted(counts.items(), key=lambda kv: -kv[1]) if k and v))
    print('%d files %s, %d referenced effects have no file' % (len(changed), 'would change' if check else 'changed', missing))
    return 1 if check and changed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
