"""Contact sheets of the pack's models.  python3 preview.py frames [ids...] -> /tmp/cg_frames.png"""
import os
import sys
import numpy as np
from PIL import Image
import kit  # noqa: F401
from render import rig_scene, label, sheet, rot_y, rot_x


def rig_image(r, name, size=360, yaw=-35):
    rig, tex = r.export()
    sc = rig_scene(rig, np.array(tex).astype(float))
    im = sc.render(size, view=rot_x(-10) @ rot_y(yaw))
    bg = Image.new('RGBA', im.size, (52, 56, 66, 255))
    bg.alpha_composite(im)
    return label(bg, name, 15)


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'frames'
    pick = set(sys.argv[2:])
    if what == 'frames':
        from knightmares import FRAMES, build
        imgs = []
        for f in FRAMES:
            if pick and f['id'] not in pick:
                continue
            r, meta = build(f)
            imgs.append(rig_image(r, f['name']))
        sheet(imgs, 5, 360, title='Code Geass frames').save('/tmp/cg_frames.png')
        print(len(imgs), '/tmp/cg_frames.png')
    if what == 'weapons':
        from kit import build_atlas
        from render import item_scene
        from weapons import WEAPONS
        idx = build_atlas('/tmp/cg_atlas.png')
        atlas = np.array(Image.open('/tmp/cg_atlas.png').convert('RGBA')).astype(float)
        imgs = []
        for w in WEAPONS:
            if pick and w['id'] not in pick:
                continue
            sc = item_scene(w['fn']().export(idx), {'atlas': atlas})
            im = sc.render(300, view=rot_x(-12) @ rot_y(25))
            bg = Image.new('RGBA', im.size, (40, 42, 52, 255))
            bg.alpha_composite(im)
            imgs.append(label(bg, w['name'], 14))
        sheet(imgs, 6, 300, title='Code Geass weapons').save('/tmp/cg_weapons.png')
        print(len(imgs), '/tmp/cg_weapons.png')
    if what == 'armor':
        import cg_armor
        import core
        import importlib.util
        spec = importlib.util.spec_from_file_location('render3', os.path.join(cg_armor.ARMOR3D, 'render.py'))
        R3 = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(R3)
        import shutil
        out = '/tmp/cg_armor_out'
        shutil.rmtree(out, ignore_errors=True)
        rows = []
        for s in cg_armor.SETS:
            rigs = []
            for slot, p in s['pieces'].items():
                T, img = core.emit(p, out)
                rigs.append((core.rig_json(p, T), img))
            row = []
            for yaw, walk in ((-25, 0), (155, 0), (-60, 0.8)):
                sc = R3.Scene(); R3.build(sc, rigs, walk=walk); row.append(R3.render(sc, yaw=yaw, size=300, scale=7.2))
            rows.append(row)
        sheet_im = Image.new('RGB', (900 * 2, 300 * ((len(rows) + 1) // 2)), (40, 44, 52))
        for i, row in enumerate(rows):
            for j, im in enumerate(row):
                sheet_im.paste(im, ((i % 2) * 900 + j * 300, (i // 2) * 300))
        sheet_im.save('/tmp/cg_armor.png')
        print(len(rows), '/tmp/cg_armor.png')
