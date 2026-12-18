"""Hand-modelled 3D weapons: item-space cubes (x right, y up, z toward viewer), painted box-UV texture."""
import json, os, math
import numpy as np
from core import C, Piece, pack, build_texture
from parts import d_hstripe, d_vstripe, d_disc, d_lacing, d_grid, FN

WEAPONS = []
def weapon(ns, wid, name, desc):
    p = Piece(ns, wid, 'weapon'); p.wname = name; p.desc = desc; p.cubes = []; WEAPONS.append(p); return p

def add(p, *cubes): p.cubes.extend(cubes)

STEEL = '#c3c9d1'; DARK = '#2a2c33'
# ------------------------------------------------ naruto: mist executioner cleaver (blade with a hole and a half-moon notch)
p = weapon('naruto', 'mist_executioner_cleaver', "Mist Executioner's Cleaver", 'A huge cleaver with a ring hole near the tip. It mends its chips with the blood it spills.')
bx, bw, bz, bd = 5.0, 7.0, 7.6, 0.8
add(p, C(bx, 0, bz, bw, 13.0, bd, 'steel', STEEL),                       # lower blade
       C(bx, 13.0, bz, 1.5, 3.0, bd, 'steel', STEEL), C(bx + 4.0, 13.0, bz, 3.0, 3.0, bd, 'steel', STEEL),   # around the hole
       C(bx, 16.0, bz, bw, 5.0, bd, 'steel', STEEL),
       C(bx + 1.5, 21.0, bz, 4.0, 1.0, bd, 'steel', STEEL),             # notch shoulders
       C(bx - 0.1, 0, bz - 0.15, 0.6, 21.0, bd + 0.3, 'steel', '#8d949e'),  # spine
       C(bx + 1.6, 12.9, bz - 0.1, 2.5, 0.3, bd + 0.2, 'steel', '#6f7680'), C(bx + 1.6, 15.9, bz - 0.1, 2.5, 0.3, bd + 0.2, 'steel', '#6f7680'),
       C(5.5, -1.0, 7.2, 3.0, 1.0, 1.6, 'steel', '#6f7680'),               # collar
       C(6.3, -9.5, 7.3, 1.4, 8.5, 1.4, 'rope', '#3b3f4a'),               # wrapped grip
       C(6.0, -10.3, 7.0, 2.0, 0.8, 2.0, 'steel', '#8d949e'))
# ------------------------------------------------ naruto: three-pronged kunai
p = weapon('naruto', 'chakra_trident_kunai', 'Chakra Trident Kunai', 'A three-pronged kunai with a sealing formula on the grip. Throw it, and you can follow.')
add(p, C(7.2, 3.0, 7.4, 1.6, 9.0, 1.2, 'steel', '#e3c06a'),                # centre prong
       C(7.6, 12.0, 7.6, 0.8, 1.5, 0.8, 'steel', '#e3c06a'),
       C(5.0, 3.0, 7.5, 1.2, 6.0, 1.0, 'steel', '#e3c06a'), C(9.8, 3.0, 7.5, 1.2, 6.0, 1.0, 'steel', '#e3c06a'),
       C(5.3, 9.0, 7.6, 0.6, 1.2, 0.8, 'steel', '#e3c06a'), C(10.1, 9.0, 7.6, 0.6, 1.2, 0.8, 'steel', '#e3c06a'),
       C(5.0, 2.0, 7.4, 6.0, 1.2, 1.2, 'steel', '#b99640'),
       C(7.3, -4.0, 7.3, 1.4, 6.0, 1.4, 'cloth', '#e9e4d2', decal=[(FN + ('west', 'east'), d_hstripe('#2b2b33', 0.3, 0.38)), (FN + ('west', 'east'), d_hstripe('#2b2b33', 0.6, 0.68))]),
       C(6.9, -6.0, 7.5, 0.6, 2.2, 1.0, 'steel', '#b99640'), C(8.5, -6.0, 7.5, 0.6, 2.2, 1.0, 'steel', '#b99640'), C(6.9, -6.6, 7.5, 2.2, 0.6, 1.0, 'steel', '#b99640'))
# ------------------------------------------------ jjk: bound blunt cleaver
p = weapon('jjk', 'bound_blunt_cleaver', 'Bound Blunt Cleaver', 'A blunt, square-ended blade bound in a spotted cloth. It strikes weak points it divides by ratio.')
add(p, C(5.6, 2.0, 7.5, 4.8, 17.0, 1.0, 'steel', '#aab1bb'), C(5.6, 19.0, 7.5, 4.8, 0.6, 1.0, 'steel', '#8d949e'),
       C(5.3, 8.0, 7.1, 5.4, 6.0, 1.8, 'cloth', '#f2efe6', decal=[(FN + ('west', 'east'), d_disc('#1c1c22', x, y, 0.9)) for x, y in ((0.25, 0.2), (0.75, 0.35), (0.4, 0.6), (0.8, 0.85), (0.15, 0.8))]),
       C(5.4, 1.0, 7.3, 5.2, 1.0, 1.4, 'steel', '#5e646e'),
       C(7.2, -6.5, 7.3, 1.6, 7.5, 1.4, 'rope', '#2a2a30'), C(7.0, -7.2, 7.1, 2.0, 0.7, 1.8, 'steel', '#5e646e'))
# ------------------------------------------------ jjk: zenin heirloom katana
p = weapon('jjk', 'zenin_heirloom_katana', 'Zenin Heirloom Katana', 'A clan blade with a gold-ringed guard, handed down to whoever the head deems worthy.')
for i in range(8):  # gently curved blade
    add(p, C(7.4 + i * 0.12, 1.0 + i * 2.4, 7.6, 1.4, 2.6, 0.7, 'steel', '#d3d8de', decal=[(FN, d_vstripe('#f4f6f8', 0.0, 0.35))]))
add(p, C(7.6 + 8 * 0.12, 20.2, 7.65, 0.9, 1.2, 0.6, 'steel', '#d3d8de'),
       C(5.9, 0.2, 6.8, 4.2, 0.6, 2.4, 'gold', '#c9a240'), C(6.3, 0.0, 7.2, 3.4, 1.0, 1.6, 'steel', '#2a2a30'),
       C(7.25, -7.0, 7.35, 1.5, 7.0, 1.3, 'rope', '#3d2a52', decal=[(FN, d_lacing('#e8e2cf', 3))]), C(7.1, -7.6, 7.2, 1.8, 0.6, 1.6, 'gold', '#c9a240'))
# ------------------------------------------------ fma: ishvalan shamshir
p = weapon('fma', 'ishvalan_shamshir', 'Ishvalan Shamshir', 'A sharply curved desert sabre, light in the hand and quick on the draw.')
for i in range(9):
    t = i / 8.0; off = 3.2 * t * t
    add(p, C(7.2 + off, 1.0 + i * 2.1, 7.6, 1.6 - 0.1 * i, 2.4, 0.6, 'steel', '#d7dbe0'))
add(p, C(5.5, 0.0, 7.3, 5.0, 0.8, 1.2, 'gold', '#b88a3a'), C(5.3, 0.4, 7.3, 0.8, 1.4, 1.2, 'gold', '#b88a3a'), C(9.9, -0.6, 7.3, 0.8, 1.4, 1.2, 'gold', '#b88a3a'),
       C(7.2, -6.0, 7.3, 1.6, 6.0, 1.4, 'leather', '#6a3a22'), C(6.9, -7.0, 7.0, 2.2, 1.2, 2.0, 'gold', '#b88a3a'))
# ------------------------------------------------ fma: briggs battle axe
p = weapon('fma', 'briggs_battle_axe', 'Briggs Battle Axe', 'A long mountain-fortress axe, frosted along the edge. Briggs keeps its walls with these.')
add(p, C(7.3, -10.0, 7.3, 1.4, 30.0, 1.4, 'wood', '#5a3c26'),
       C(7.0, -6.0, 7.0, 2.0, 1.0, 2.0, 'steel', '#7b838d'), C(7.0, -10.6, 7.0, 2.0, 0.8, 2.0, 'steel', '#7b838d'),
       C(7.1, 13.0, 7.1, 1.8, 6.0, 1.8, 'steel', '#7b838d'),
       C(8.6, 12.0, 7.5, 2.5, 8.0, 1.0, 'steel', '#aeb5bf'), C(11.1, 10.5, 7.6, 1.8, 11.0, 0.8, 'steel', '#aeb5bf'),
       C(12.9, 9.5, 7.7, 1.2, 13.0, 0.6, 'steel', '#e4eef6'),
       C(4.6, 15.0, 7.6, 2.5, 1.2, 0.8, 'steel', '#aeb5bf'), C(3.2, 15.2, 7.7, 1.5, 0.8, 0.6, 'steel', '#aeb5bf'),
       C(7.5, 19.0, 7.5, 1.0, 3.0, 1.0, 'steel', '#aeb5bf'), C(7.7, 22.0, 7.7, 0.6, 1.2, 0.6, 'steel', '#e4eef6'),
       C(7.25, -4.0, 7.25, 1.5, 4.0, 1.5, 'leather', '#2a2420'))

def weapon_json(p, T, tex):
    lo = np.min([c.f for c in p.cubes], 0); hi = np.max([np.array(c.f) + c.s for c in p.cubes], 0)
    ctr = (lo + hi) / 2; shift = np.array([8 - ctr[0], -4 - lo[1], 8 - ctr[2]])
    if hi[1] + shift[1] > 31.5: shift[1] = 31.5 - hi[1]
    k = 16.0 / T; els = []
    U = lambda *v: [round(x * k, 4) for x in v]
    for c in p.cubes:
        f = np.array(c.f) + shift; t = f + c.s; u, v = c.uv; w, h, d = c.s
        els.append({'from': [round(x, 3) for x in f], 'to': [round(x, 3) for x in t], 'faces': {
            'north': {'uv': U(u + d, v + d, u + d + w, v + d + h), 'texture': '#0'},
            'south': {'uv': U(u + 2 * d + w, v + d, u + 2 * d + 2 * w, v + d + h), 'texture': '#0'},
            'west': {'uv': U(u, v + d, u + d, v + d + h), 'texture': '#0'},
            'east': {'uv': U(u + d + w, v + d, u + 2 * d + w, v + d + h), 'texture': '#0'},
            'up': {'uv': U(u + d, v, u + d + w, v + d), 'texture': '#0'},
            'down': {'uv': U(u + d + w, v, u + d + 2 * w, v + d), 'texture': '#0'}}})
    L = (hi - lo).max(); g = round(min(1.0, 22.0 / L) * 0.85, 3)
    disp = {
        'thirdperson_righthand': {'rotation': [0, -90, 55], 'translation': [0, 4.0, 0.5], 'scale': [0.85, 0.85, 0.85]},
        'thirdperson_lefthand': {'rotation': [0, 90, -55], 'translation': [0, 4.0, 0.5], 'scale': [0.85, 0.85, 0.85]},
        'firstperson_righthand': {'rotation': [0, -90, 25], 'translation': [1.13, 3.2, 1.13], 'scale': [0.68, 0.68, 0.68]},
        'firstperson_lefthand': {'rotation': [0, 90, -25], 'translation': [1.13, 3.2, 1.13], 'scale': [0.68, 0.68, 0.68]},
        'ground': {'rotation': [0, 0, 0], 'translation': [0, 2, 0], 'scale': [0.5, 0.5, 0.5]},
        'fixed': {'rotation': [0, 180, -45], 'translation': [0, 0, 0], 'scale': [g, g, g]},
        'gui': {'rotation': [0, 20, -45], 'translation': [0, 0, 0], 'scale': [g, g, g]}}
    # hand position: existing tool models keep the grip around y = 0..8 in item space; shift so the grip sits there
    return {'textures': {'0': tex, 'particle': tex}, 'gui_light': 'front', 'elements': els, 'display': disp}

def emit_weapon(p, root):
    class _P: pass
    q = _P(); q.all_cubes = lambda: p.cubes; q.id = p.id; q.seed = p.seed
    T = pack(q); img = build_texture(q, T)
    base = f'{root}/assets/{p.ns}'
    for d in ('textures/item/weapon3d', 'models/item/weapon3d', 'items'):
        os.makedirs(f'{base}/{d}', exist_ok=True)
    img.save(f'{base}/textures/item/weapon3d/{p.id}.png', optimize=True)
    json.dump(weapon_json(p, T, f'{p.ns}:item/weapon3d/{p.id}'), open(f'{base}/models/item/weapon3d/{p.id}.json', 'w'), separators=(',', ':'))
    json.dump({'model': {'type': 'minecraft:model', 'model': f'{p.ns}:item/weapon3d/{p.id}'}}, open(f'{base}/items/{p.id}.json', 'w'), indent=2)
