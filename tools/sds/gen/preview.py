"""Contact sheets of the generated models (for checking by eye).

    python3 preview.py weapons [ids...]   -> /tmp/sds_weapons.png
"""
import sys
import numpy as np
from PIL import Image
import kit  # noqa: F401
from materials import build_atlas
from render import item_scene, rig_scene, label, sheet, rot_y, rot_x


def weapons(only):
    from weapons import WEAPONS
    idx = build_atlas('/tmp/sds_atlas.png')
    atlas = np.array(Image.open('/tmp/sds_atlas.png').convert('RGBA')).astype(float)
    imgs = []
    for w in WEAPONS:
        if only and w['id'] not in only:
            continue
        for st in w['stages']:
            m = st['fn']().export(idx)
            im = item_scene(m, {'atlas': atlas}).render(300, view=rot_x(-12) @ rot_y(25))
            bg = Image.new('RGBA', im.size, (40, 42, 52, 255)); bg.alpha_composite(im)
            imgs.append(label(bg, st['name'], 13))
    sheet(imgs, 7, 300, title='Seven Deadly Sins weapons: every stage').save('/tmp/sds_weapons.png')
    print(len(imgs))


if __name__ == '__main__':
    if sys.argv[1] == 'weapons':
        weapons(sys.argv[2:])


def creatures(only):
    from creatures import CREATURES
    imgs = []
    for c in CREATURES:
        if only and c['id'] not in only:
            continue
        r, meta = c['build']()
        rig, tex = r.export()
        im = rig_scene(rig, np.array(tex).astype(float)).render(300, view=rot_x(-10) @ rot_y(-35))
        bg = Image.new('RGBA', im.size, (52, 56, 66, 255)); bg.alpha_composite(im)
        imgs.append(label(bg, c['name'], 14))
    sheet(imgs, 8, 300, title='Seven Deadly Sins creatures').save('/tmp/sds_creatures.png')
    print(len(imgs))


if __name__ == '__main__' and sys.argv[1] == 'creatures':
    creatures(sys.argv[2:])


PLAYER = {'texture': [64, 64], 'bones': [
    {'name': 'head', 'pivot': [0, 0, 0], 'cubes': [{'from': [-4, -8, -4], 'size': [8, 8, 8], 'uv': [0, 0]},
                                                    {'from': [-4, -8, -4], 'size': [8, 8, 8], 'uv': [32, 0], 'inflate': 0.5}]},
    {'name': 'body', 'pivot': [0, 0, 0], 'cubes': [{'from': [-4, 0, -2], 'size': [8, 12, 4], 'uv': [16, 16]},
                                                    {'from': [-4, 0, -2], 'size': [8, 12, 4], 'uv': [16, 32], 'inflate': 0.25}]},
    {'name': 'rarm', 'pivot': [-5, 2, 0], 'rot': [0, 0, 8], 'cubes': [{'from': [-3, -2, -2], 'size': [4, 12, 4], 'uv': [40, 16]},
                                                                       {'from': [-3, -2, -2], 'size': [4, 12, 4], 'uv': [40, 32], 'inflate': 0.25}]},
    {'name': 'larm', 'pivot': [5, 2, 0], 'rot': [0, 0, -8], 'cubes': [{'from': [-1, -2, -2], 'size': [4, 12, 4], 'uv': [32, 48]},
                                                                       {'from': [-1, -2, -2], 'size': [4, 12, 4], 'uv': [48, 48], 'inflate': 0.25}]},
    {'name': 'rleg', 'pivot': [-1.9, 12, 0], 'cubes': [{'from': [-2, 0, -2], 'size': [4, 12, 4], 'uv': [0, 16]},
                                                        {'from': [-2, 0, -2], 'size': [4, 12, 4], 'uv': [0, 32], 'inflate': 0.25}]},
    {'name': 'lleg', 'pivot': [1.9, 12, 0], 'cubes': [{'from': [-2, 0, -2], 'size': [4, 12, 4], 'uv': [16, 48]},
                                                       {'from': [-2, 0, -2], 'size': [4, 12, 4], 'uv': [0, 48], 'inflate': 0.25}]},
]}


def characters(only, out='/tmp/sds_chars.png', cols=10, path='/tmp/sds_overlay'):
    import json as _j
    d = _j.load(open(path + '/animecombat/sds.json'))
    imgs = []
    for c in d['characters']:
        if only and not any(c['id'].startswith(o) for o in only):
            continue
        tex = Image.open(f"{path}/assets/sds/textures/entity/{c['id']}.png").convert('RGBA')
        if c['model'] == 'rig':
            rig = _j.load(open(f"{path}/assets/sds/rigs/{c['id']}.json"))
        else:
            rig = PLAYER
        im = rig_scene(rig, np.array(tex).astype(float)).render(220, view=rot_x(-8) @ rot_y(-25))
        bg = Image.new('RGBA', im.size, (52, 56, 66, 255)); bg.alpha_composite(im)
        imgs.append(label(bg, c['name'], 12))
    sheet(imgs, cols, 220, title='Seven Deadly Sins characters').save(out)
    print(len(imgs))


if __name__ == '__main__' and sys.argv[1] == 'characters':
    characters(sys.argv[2:])
