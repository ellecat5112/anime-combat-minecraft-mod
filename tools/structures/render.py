"""Isometric preview renderer for structure builds.

Colours come from the average colour of each block's texture in the
Minecraft client jar (pass the extracted assets/minecraft/textures/block
folder with --textures). Without textures every block is drawn grey.
"""
import os

from PIL import Image, ImageDraw

from core import parse_state

SKIP = {"air", "light", "structure_void", "cave_air", "void_air"}
SUFFIXES = ["_stairs", "_slab", "_wall", "_fence_gate", "_fence", "_pressure_plate", "_button",
            "_wall_hanging_sign", "_hanging_sign", "_wall_sign", "_sign", "_trapdoor", "_door",
            "_pane", "_carpet"]
ALIASES = {
    "stone_brick": "stone_bricks", "mud_brick": "mud_bricks", "brick": "bricks",
    "nether_brick": "nether_bricks", "red_nether_brick": "red_nether_bricks",
    "deepslate_tile": "deepslate_tiles", "deepslate_brick": "deepslate_bricks",
    "polished_blackstone_brick": "polished_blackstone_bricks", "quartz": "quartz_block",
    "end_stone_brick": "end_stone_bricks", "tuff_brick": "tuff_bricks",
    "smooth_quartz": "quartz_block", "smooth_sandstone": "sandstone", "smooth_red_sandstone": "red_sandstone",
    "smooth_stone": "smooth_stone", "petrified_oak": "oak_planks", "water": "water_still",
    "lava": "lava_still", "snow": "snow", "iron_bars": "iron_bars", "chest": "oak_planks",
    "spawner": "spawner", "water_cauldron": "cauldron", "lantern": "lantern", "bell": "gold_block",
    "skeleton_skull": "bone_block", "skeleton_wall_skull": "bone_block", "wither_skeleton_skull": "coal_block",
    "player_head": "bone_block",
}
_cache = {}


def _avg(path):
    im = Image.open(path).convert("RGBA")
    im = im.crop((0, 0, im.width, min(im.height, im.width)))
    px = [p for p in im.getdata() if p[3] > 40]
    if not px:
        return None
    n = len(px)
    return tuple(sum(p[i] for p in px) // n for i in range(3))


def colours(name, tex):
    if name in _cache:
        return _cache[name]
    base = name.split(":")[-1]
    for suf in SUFFIXES:
        if base.endswith(suf) and base not in ("bricks",):
            base = base[: -len(suf)]
            break
    base = ALIASES.get(base, base)
    top = side = None
    if tex:
        def find(cands):
            for c in cands:
                p = os.path.join(tex, c + ".png")
                if os.path.exists(p):
                    col = _avg(p)
                    if col:
                        return col
            return None
        woods = ("oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove", "cherry", "pale_oak",
                 "bamboo", "crimson", "warped")
        extra = [base + "_planks"] if base in woods else []
        top = find([base + "_top", base + "_block_top", base] + extra + [base + "s", base + "_block", base + "_side",
                    base + "_front", base.replace("_wall", ""), base.replace("wall_", "")])
        side = find([base + "_side", base] + extra + [base + "s", base + "_block", base + "_front", base + "_top",
                     base.replace("wall_", "")]) or top
    tint = None
    if base in ("water_still", "water"):
        tint = (63, 118, 228)
    elif base in ("grass_block",):
        tint = (124, 189, 107)
    elif base.endswith("_leaves") and base not in ("cherry_leaves", "pale_oak_leaves", "azalea_leaves",
                                                     "flowering_azalea_leaves"):
        tint = (89, 174, 48) if base != "spruce_leaves" else (97, 153, 97)
    if tint and top:
        top = tuple(int(a * b / 255) for a, b in zip(top, tint))
        if base.endswith("_leaves"):
            side = top
    top = top or (150, 150, 150)
    side = side or top
    _cache[name] = (top, side)
    return top, side


def _shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def front(build, path, tex=None, scale=8):
    """Orthographic elevation from the south (+z), nearer blocks brighter."""
    w, h, d = build.size()
    near = {}
    for (x, y, z), st in build.blocks.items():
        name, _ = parse_state(st)
        if name.split(":")[-1] in SKIP:
            continue
        if (x, y) not in near or z > near[(x, y)][0]:
            near[(x, y)] = (z, name)
    img = Image.new("RGB", (w * scale, h * scale), (24, 26, 32))
    dr = ImageDraw.Draw(img)
    for (x, y), (z, name) in near.items():
        _, side = colours(name, tex)
        f = 0.45 + 0.55 * (z / max(1, d - 1)) ** 2
        X, Y = x * scale, (h - 1 - y) * scale
        dr.rectangle([X, Y, X + scale - 1, Y + scale - 1], fill=_shade(side, f))
    img.save(path)


def render(build, path, tex=None, scale=6, views=("se", "nw")):
    pts = {}
    for p, s in build.blocks.items():
        name, _ = parse_state(s)
        if name.split(":")[-1] in SKIP:
            continue
        pts[p] = name
    if not pts:
        return
    w, h, d = build.size()
    images = []
    for view in views:
        def tr(x, y, z):
            if view == "se":
                return x, y, z
            return w - 1 - x, y, d - 1 - z
        tp = {tr(*p): n for p, n in pts.items()}
        cw = (w + d) * scale * 2 + 40
        ch = (w + d) * scale + h * scale * 2 + 40
        img = Image.new("RGB", (cw, ch), (24, 26, 32))
        dr = ImageDraw.Draw(img)
        ox, oy = d * scale * 2 + 20, h * scale * 2 + 20

        def scr(x, y, z):
            return ox + (x - z) * scale * 2, oy + (x + z) * scale - y * scale * 2

        order = sorted(tp, key=lambda p: (p[0] + p[2], p[1], p[0]))
        for (x, y, z) in order:
            if (x + 1, y, z) in tp and (x, y + 1, z) in tp and (x, y, z + 1) in tp:
                continue
            top, side = colours(tp[(x, y, z)], tex)
            a = scr(x, y + 1, z)
            b = scr(x + 1, y + 1, z)
            c = scr(x + 1, y + 1, z + 1)
            e = scr(x, y + 1, z + 1)
            f = scr(x + 1, y, z + 1)
            g = scr(x, y, z + 1)
            bb = scr(x + 1, y, z)
            dr.polygon([a, b, c, e], fill=top)
            dr.polygon([e, c, f, g], fill=_shade(side, 0.78))
            dr.polygon([b, c, f, bb], fill=_shade(side, 0.6))
        images.append(img)
    W = sum(i.width for i in images)
    H = max(i.height for i in images)
    out = Image.new("RGB", (W, H), (24, 26, 32))
    x = 0
    for i in images:
        out.paste(i, (x, H - i.height))
        x += i.width
    out.save(path)
