"""Contact sheets of the generated DC models (for checking by eye).

    python3 preview.py skins <overlay_dir> [ids...]   -> /tmp/dc_skins.png   (painted skins on a player model)
    python3 preview.py weapons [ids...]               -> /tmp/dc_weapons.png
    python3 preview.py armor <overlay_dir> [set ids]  -> /tmp/dc_armor.png    (3D suits on a player model)
"""
import json
import os
import sys

import numpy as np
from PIL import Image

import kit  # noqa: F401
from materials import build_atlas
from render import item_scene, rig_scene, label, sheet, rot_y, rot_x

# the vanilla player model as a rig (pivots and boxes as in PlayerModel; second layer inflated)
PLAYER = {'texture': [64, 64], 'bones': [
    {'name': 'head', 'pivot': [0, 0, 0], 'cubes': [{'from': [-4, -8, -4], 'size': [8, 8, 8], 'uv': [0, 0]},
                                                   {'from': [-4, -8, -4], 'size': [8, 8, 8], 'uv': [32, 0], 'inflate': 0.5}]},
    {'name': 'body', 'pivot': [0, 0, 0], 'cubes': [{'from': [-4, 0, -2], 'size': [8, 12, 4], 'uv': [16, 16]},
                                                   {'from': [-4, 0, -2], 'size': [8, 12, 4], 'uv': [16, 32], 'inflate': 0.25}]},
    {'name': 'right_arm', 'pivot': [-5, 2, 0], 'rot': [-10, 0, 6], 'cubes': [{'from': [-3, -2, -2], 'size': [4, 12, 4], 'uv': [40, 16]},
                                                                              {'from': [-3, -2, -2], 'size': [4, 12, 4], 'uv': [40, 32], 'inflate': 0.25}]},
    {'name': 'left_arm', 'pivot': [5, 2, 0], 'rot': [10, 0, -6], 'cubes': [{'from': [-1, -2, -2], 'size': [4, 12, 4], 'uv': [32, 48]},
                                                                            {'from': [-1, -2, -2], 'size': [4, 12, 4], 'uv': [48, 48], 'inflate': 0.25}]},
    {'name': 'right_leg', 'pivot': [-1.9, 12, 0], 'rot': [8, 0, 0], 'cubes': [{'from': [-2, 0, -2], 'size': [4, 12, 4], 'uv': [0, 16]},
                                                                               {'from': [-2, 0, -2], 'size': [4, 12, 4], 'uv': [0, 32], 'inflate': 0.25}]},
    {'name': 'left_leg', 'pivot': [1.9, 12, 0], 'rot': [-8, 0, 0], 'cubes': [{'from': [-2, 0, -2], 'size': [4, 12, 4], 'uv': [16, 48]},
                                                                              {'from': [-2, 0, -2], 'size': [4, 12, 4], 'uv': [0, 48], 'inflate': 0.25}]},
]}


def render_skin(img, size=220, yaw=-28, back=False):
    tex = np.array(img.convert('RGBA')).astype(float)
    im = rig_scene(PLAYER, tex).render(size, view=rot_x(-8) @ rot_y(yaw + (180 if back else 0)), margin=0.06)
    bg = Image.new('RGBA', im.size, (40, 42, 52, 255))
    bg.alpha_composite(im)
    return bg


def skins(args):
    out = args[0]
    only = args[1:]
    d = os.path.join(out, 'assets/dc/textures/entity')
    files = sorted(f for f in os.listdir(d) if f.endswith('.png'))
    if only:
        files = [f for f in files if f[:-4] in only or any(f.startswith(o) for o in only)]
    imgs = []
    for f in files[:64]:
        img = Image.open(os.path.join(d, f))
        if img.size != (64, 64):
            continue
        imgs.append(label(render_skin(img), f[:-4][:26], 11))
        imgs.append(label(render_skin(img, back=True), 'back', 11))
    sheet(imgs, 8, 220, title='DC skins').save('/tmp/dc_skins.png')
    print(len(imgs) // 2)


def weapons(only):
    from weapons import WEAPONS
    idx = build_atlas('/tmp/dc_atlas.png')
    atlas = np.array(Image.open('/tmp/dc_atlas.png').convert('RGBA')).astype(float)
    imgs = []
    for w in WEAPONS:
        if only and w['id'] not in only:
            continue
        for st in w['stages']:
            m = st['fn']().export(idx)
            im = item_scene(m, {'atlas': atlas}).render(260, view=rot_x(-12) @ rot_y(25))
            bg = Image.new('RGBA', im.size, (40, 42, 52, 255))
            bg.alpha_composite(im)
            imgs.append(label(bg, st['name'][:28], 13))
    sheet(imgs, 8, 260, title='DC weapons: every stage').save('/tmp/dc_weapons.png')
    print(len(imgs))


def armor(args):
    """Each set's four pieces merged onto a plain player."""
    out = args[0]
    only = args[1:]
    sets = json.load(open(os.path.join(out, 'animecombat/dc_armor_sets.json')))['sets']
    base = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    from dc_skins import paint
    base = paint(dict(outfit='casual', top='#D8D8D8', bottom='#5A5A5A', hair='#3A2A1A'), 3)
    imgs = []
    for s in sets:
        if only and s['id'] not in only:
            continue
        rig = {'texture': None, 'bones': [dict(b) for b in PLAYER['bones']]}
        scenes = []
        for p in s['pieces']:
            r = json.load(open(os.path.join(out, f'assets/dc/looks/rigs/armor/{p["id"]}_3d.json')))
            t = Image.open(os.path.join(out, f'assets/dc/textures/look/armor/{p["id"]}_3d.png'))
            scenes.append((r, t))
        tex = np.array(base).astype(float)
        sc = rig_scene(PLAYER, tex)
        for r, t in scenes:
            r2 = dict(r)
            bones = []
            for b in r['bones']:
                b2 = dict(b)
                par = next((x for x in PLAYER['bones'] if x['name'] == b.get('parent')), None)
                if par and not b2.get('parent_done'):
                    b2['rot'] = list(np.array(b2.get('rot', [0, 0, 0])) + np.array(par.get('rot', [0, 0, 0])))
                bones.append(b2)
            r2['bones'] = bones
            try:
                sub = rig_scene(r2, np.array(t.convert('RGBA')).astype(float))
                sc.quads += sub.quads
            except Exception as e:      # noqa: BLE001
                print('skip', p['id'], e)
        for back in (False, True):
            im = sc.render(240, view=rot_x(-8) @ rot_y(-28 + (180 if back else 0)), margin=0.06)
            bg = Image.new('RGBA', im.size, (40, 42, 52, 255))
            bg.alpha_composite(im)
            imgs.append(label(bg, s['id'][:26] if not back else 'back', 11))
    sheet(imgs, 8, 240, title='DC 3D suits').save('/tmp/dc_armor.png')
    print(len(imgs) // 2)


if __name__ == '__main__':
    {'skins': skins, 'weapons': weapons, 'armor': armor}[sys.argv[1]](sys.argv[2:])
