"""Contact sheets of the generated models (for checking by eye).

    python3 preview.py weapons [ids...]    -> /tmp/op_weapons.png
    python3 preview.py rigs [ids...]       -> /tmp/op_rigs.png   (beast forms and ships)
    python3 preview.py skins [ids...]      -> /tmp/op_skins.png
"""
import sys
import numpy as np
from PIL import Image
import kit  # noqa: F401
from materials import build_atlas
from render import item_scene, rig_scene, label, sheet, rot_y, rot_x


def weapons(only):
    from weapons import WEAPONS
    idx = build_atlas('/tmp/op_atlas.png')
    atlas = np.array(Image.open('/tmp/op_atlas.png').convert('RGBA')).astype(float)
    imgs = []
    for w in WEAPONS:
        if only and w['id'] not in only:
            continue
        for st in w['stages']:
            m = st['fn']().export(idx)
            im = item_scene(m, {'atlas': atlas}).render(260, view=rot_x(-12) @ rot_y(25))
            bg = Image.new('RGBA', im.size, (40, 42, 52, 255)); bg.alpha_composite(im)
            imgs.append(label(bg, st['name'], 13))
    sheet(imgs, 8, 260, title='One Piece weapons: every stage').save('/tmp/op_weapons.png')
    print(len(imgs))


def rigs(only):
    import beasts
    import ships
    imgs = []
    items = [(k, (lambda k=k: beasts.build(k + '_preview', k, ('#8A4A2A', '#F0D080')))) for k in beasts.PLANS] + \
            [(s['id'], (lambda s=s: ships.build(s))) for s in ships.SHIPS]
    for rid, fn in items:
        if only and rid not in only:
            continue
        r, meta = fn()
        data, tex = r.export()
        im = rig_scene(data, np.array(tex).astype(float)).render(260, view=rot_x(-15) @ rot_y(-35))
        bg = Image.new('RGBA', im.size, (40, 42, 52, 255)); bg.alpha_composite(im)
        imgs.append(label(bg, rid, 13))
    sheet(imgs, 6, 260, title='One Piece rigs').save('/tmp/op_rigs.png')
    print(len(imgs))


if __name__ == '__main__':
    {'weapons': weapons, 'rigs': rigs}[sys.argv[1]](sys.argv[2:])
