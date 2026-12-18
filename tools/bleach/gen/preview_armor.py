import sys, numpy as np
from PIL import Image
sys.path.insert(0, '.')
from armor import SETS, piece_rig
from render import rig_scene, label, sheet, rot_y, rot_x
imgs = []
for f in SETS:
    s = f()
    r = piece_rig(s['id'] + '_preview')
    # mannequin
    r.cube('head', (-4, -8, -4), (8, 8, 8), 'hollow_grey'); r.cube('body', (-4, 0, -2), (8, 12, 4), 'hollow_grey')
    r.cube('right_arm', (-8, -2, -2), (4, 12, 4), 'hollow_grey'); r.cube('left_arm', (4, -2, -2), (4, 12, 4), 'hollow_grey')
    r.cube('right_leg', (-3.9, 12, -2), (4, 12, 4), 'hollow_grey'); r.cube('left_leg', (-0.1, 12, -2), (4, 12, 4), 'hollow_grey')
    for p in s['pieces'].values():
        for b, cs in p.cubes.items():
            r.cubes[b].extend(cs)
    rig, tex = r.export(tex_w=256)
    t = np.array(tex).astype(float)
    row = []
    for yaw in (-30, 150):
        im = rig_scene(rig, t).render(360, view=rot_x(-8) @ rot_y(yaw))
        bg = Image.new('RGBA', im.size, (52, 56, 66, 255)); bg.alpha_composite(im); row.append(bg)
    both = Image.new('RGBA', (720, 360)); both.paste(row[0], (0, 0)); both.paste(row[1], (360, 0))
    imgs.append(label(both, s['name'], 16))
sheet(imgs, 3, 720, title='Bleach armour sets (front / back)').save(sys.argv[1] if len(sys.argv) > 1 else '/tmp/armor.png')
