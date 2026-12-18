import sys, json, numpy as np
from PIL import Image
sys.path.insert(0, '.')
from materials import build_atlas
from zanpakuto import WEAPONS
from render import item_scene, label, sheet, rot_y, rot_x
idx = build_atlas('/tmp/atlas.png')
atlas = np.array(Image.open('/tmp/atlas.png').convert('RGBA')).astype(float)
imgs = []
only = sys.argv[1:] 
for w in WEAPONS:
    if only and w['id'] not in only: continue
    for st in w['stages']:
        m = st['fn']().export(idx)
        sc = item_scene(m, {'atlas': atlas})
        view = rot_x(-12) @ rot_y(25)
        im = sc.render(320, view=view)
        bg = Image.new('RGBA', im.size, (40, 42, 52, 255)); bg.alpha_composite(im)
        imgs.append(label(bg, st['name'], 14))
out = sheet(imgs, 6, 320, title='Bleach weapons: every stage')
out.save('/tmp/weapons.png'); print(len(imgs), out.size)
