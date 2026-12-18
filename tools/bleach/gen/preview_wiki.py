import sys, json, numpy as np, random
from PIL import Image
sys.path.insert(0,'.')
from render import item_scene, rig_scene, label, sheet, rot_y, rot_x
O='/tmp/bleach_overlay/assets/bleach'
atlas=np.array(Image.open(O+'/textures/item/zanpakuto/atlas.png').convert('RGBA')).astype(float)
import glob,os
models=sorted(glob.glob(O+'/models/item/zanpakuto/*.json'))
pick=random.Random(int(sys.argv[1]) if len(sys.argv)>1 else 1).sample(models,24)
imgs=[]
for f in pick:
    m=json.load(open(f)); im=item_scene(m,{'atlas':atlas}).render(256,view=rot_x(-12)@rot_y(25))
    bg=Image.new('RGBA',im.size,(40,42,52,255)); bg.alpha_composite(im); imgs.append(label(bg,os.path.basename(f)[:-5][:30],11))
sheet(imgs,8,256).save('/tmp/wiki_weapons.png')
rigs=sorted(glob.glob(O+'/rigs/*.json'))[:]
imgs=[]
for f in rigs:
    rid=os.path.basename(f)[:-5]; rig=json.load(open(f)); tex=np.array(Image.open(f'{O}/textures/entity/{rid}.png').convert('RGBA')).astype(float)
    im=rig_scene(rig,tex).render(220,view=rot_x(-10)@rot_y(-35)); bg=Image.new('RGBA',im.size,(52,56,66,255)); bg.alpha_composite(im); imgs.append(label(bg,rid[:24],11))
sheet(imgs,9,220).save('/tmp/wiki_hollows.png')
