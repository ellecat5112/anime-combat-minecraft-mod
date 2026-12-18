import sys, numpy as np
from PIL import Image
sys.path.insert(0,'.')
from rigs import HOLLOWS
from render import rig_scene, label, sheet, rot_y, rot_x
imgs=[]
for f in HOLLOWS:
    r, meta = f()
    rig, tex = r.export()
    t = np.array(tex).astype(float)
    sc = rig_scene(rig, t)
    im = sc.render(400, view=rot_x(-10) @ rot_y(-35))
    bg = Image.new('RGBA', im.size, (52, 56, 66, 255)); bg.alpha_composite(im)
    imgs.append(label(bg, meta['name'], 16))
sheet(imgs, 5, 400, title='Hollows').save('/tmp/hollows.png')
