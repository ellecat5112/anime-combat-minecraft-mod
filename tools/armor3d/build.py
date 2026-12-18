import sys, json, shutil, os, numpy as np
from PIL import Image
sys.path.insert(0, '/tmp/gen')
import core, sets, render
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/out'
shutil.rmtree(OUT, ignore_errors=True)
data = {}
for p in sets.PIECES:
    T, img = core.emit(p, OUT)
    data[p.id] = (core.rig_json(p, T), img, p)
# previews by set (all 4 pieces worn together)
import json as J
arm = J.load(open('/tmp/z/j/animecombat/armor.json'))
tiles = []
for s in arm['sets']:
    rigs = [(data[x['id']][0], data[x['id']][1]) for x in s['pieces']]
    row = []
    for yaw, walk in ((-25, 0), (155, 0), (-60, 0.8)):
        sc = render.Scene(); render.build(sc, rigs, walk=walk); row.append(render.render(sc, yaw=yaw, size=300, scale=7.2))
    tiles.append((s['id'], row))
W = 900; H = 300
sheet = Image.new('RGB', (W * 2, H * ((len(tiles) + 1) // 2)), (40, 44, 52))
for i, (sid, row) in enumerate(tiles):
    for j, im in enumerate(row): sheet.paste(im, ((i % 2) * W + j * 300, (i // 2) * H))
sheet.save('/tmp/preview_sets.png')
print('ok')
