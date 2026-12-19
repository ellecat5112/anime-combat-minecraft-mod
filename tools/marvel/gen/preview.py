"""Contact sheets of the generated models (for checking by eye).

    python3 preview.py skins [ids...]     -> /tmp/mv_skins.png   (hand-built roster and forms on a player model)
    python3 preview.py weapons [ids...]   -> /tmp/mv_weapons.png
    python3 preview.py rigs [ids...]      -> /tmp/mv_rigs.png    (vehicles, mechs and creature forms)
"""
import sys
import numpy as np
from PIL import Image
import kit  # noqa: F401
from render import item_scene, rig_scene, label, sheet, rot_y, rot_x

# the player model (vanilla UVs), base layer + overlay layer
PLAYER = {'texture': [64, 64], 'bones': [
    {'name': 'body', 'pivot': [0, 0, 0], 'cubes': [{'from': [-4, 0, -2], 'size': [8, 12, 4], 'uv': [16, 16]},
                                                   {'from': [-4, 0, -2], 'size': [8, 12, 4], 'uv': [16, 32], 'inflate': 0.25}]},
    {'name': 'head', 'pivot': [0, 0, 0], 'cubes': [{'from': [-4, -8, -4], 'size': [8, 8, 8], 'uv': [0, 0]},
                                                   {'from': [-4, -8, -4], 'size': [8, 8, 8], 'uv': [32, 0], 'inflate': 0.5}]},
    {'name': 'rarm', 'pivot': [-5, 2, 0], 'cubes': [{'from': [-3, -2, -2], 'size': [4, 12, 4], 'uv': [40, 16]},
                                                    {'from': [-3, -2, -2], 'size': [4, 12, 4], 'uv': [40, 32], 'inflate': 0.25}]},
    {'name': 'larm', 'pivot': [5, 2, 0], 'cubes': [{'from': [-1, -2, -2], 'size': [4, 12, 4], 'uv': [32, 48]},
                                                   {'from': [-1, -2, -2], 'size': [4, 12, 4], 'uv': [48, 48], 'inflate': 0.25}]},
    {'name': 'rleg', 'pivot': [-1.9, 12, 0], 'cubes': [{'from': [-2, 0, -2], 'size': [4, 12, 4], 'uv': [0, 16]},
                                                       {'from': [-2, 0, -2], 'size': [4, 12, 4], 'uv': [0, 32], 'inflate': 0.25}]},
    {'name': 'lleg', 'pivot': [1.9, 12, 0], 'cubes': [{'from': [-2, 0, -2], 'size': [4, 12, 4], 'uv': [16, 48]},
                                                      {'from': [-2, 0, -2], 'size': [4, 12, 4], 'uv': [0, 48], 'inflate': 0.25}]}]}


def skin_card(img, name, size=220):
    tex = np.array(img.convert('RGBA')).astype(float)
    out = Image.new('RGBA', (size * 2, size), (40, 42, 52, 255))
    for k, yaw in enumerate((-30, 150)):
        im = rig_scene(PLAYER, tex).render(size, view=rot_x(-8) @ rot_y(yaw), margin=0.06)
        out.alpha_composite(im, (k * size, 0))
    return label(out, name, 13)


def all_skins(only):
    """Skins as installed by build.sh (entity textures), with their names from the pack json."""
    import json, os, random
    res = os.path.join(kit.TOOLS, '..', 'src', 'main', 'resources')
    chars = json.load(open(os.path.join(res, 'animecombat', 'marvel.json')))['characters']
    if not only:
        rnd = random.Random(7)
        chars = chars[:12] + rnd.sample(chars[12:], 24)
    else:
        chars = [c for c in chars if c['id'] in only]
    for c in chars:
        yield c['id'], c['name'], Image.open(os.path.join(res, 'assets', 'marvel', 'textures', 'entity', c['id'] + '.png'))


def skins(only):
    imgs = [skin_card(im, n) for cid, n, im in all_skins(only)]
    sheet(imgs, 4, 440, title='Marvel skins').save('/tmp/mv_skins.png')
    print(len(imgs))


def weapons(only):
    from weapons import WEAPONS
    idx = kit.build_atlas('/tmp/mv_atlas.png')
    atlas = np.array(Image.open('/tmp/mv_atlas.png').convert('RGBA')).astype(float)
    imgs = []
    for w in WEAPONS:
        if only and w['id'] not in only:
            continue
        for st in w['stages']:
            m = st['fn']().export(idx)
            im = item_scene(m, {'atlas': atlas}).render(260, view=rot_x(-12) @ rot_y(25))
            bg = Image.new('RGBA', im.size, (40, 42, 52, 255)); bg.alpha_composite(im)
            imgs.append(label(bg, st['name'], 13))
    sheet(imgs, 8, 260, title='Marvel weapons: every stage').save('/tmp/mv_weapons.png')
    print(len(imgs))


def rigs(only):
    import vehicles
    import creatures_mv
    imgs = []
    items = [(v['id'], (lambda v=v: vehicles.build(v))) for v in vehicles.VEHICLES] + \
            [(k, (lambda k=k: creatures_mv.build(k + '_preview', k))) for k in creatures_mv.PLANS]
    for rid, fn in items:
        if only and rid not in only:
            continue
        r, meta = fn()
        data, tex = r.export()
        im = rig_scene(data, np.array(tex).astype(float)).render(260, view=rot_x(-15) @ rot_y(-35))
        bg = Image.new('RGBA', im.size, (40, 42, 52, 255)); bg.alpha_composite(im)
        imgs.append(label(bg, rid, 13))
    sheet(imgs, 6, 260, title='Marvel rigs').save('/tmp/mv_rigs.png')
    print(len(imgs))


if __name__ == '__main__':
    {'skins': skins, 'weapons': weapons, 'rigs': rigs}[sys.argv[1]](sys.argv[2:])
