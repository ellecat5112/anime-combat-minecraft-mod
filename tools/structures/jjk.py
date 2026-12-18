"""Jujutsu Kaisen landmarks.

References (Jujutsu Kaisen wiki, jujutsu-kaisen.fandom.com):
  Tokyo Jujutsu High (Tokyo Metropolitan Curse Technical College) - a broad
      campus of traditional Japanese buildings posing as a Buddhist temple,
      hidden in the mountains among trees, with statues, shrines and torii.
  Malevolent Shrine - Sukuna's domain: a distorted Buddhist shrine on a base
      of bovine skulls, hip-and-gable roof with horns and hanging skulls, four
      entrances shaped like fanged mouths, gnarled stumps at each corner,
      standing in a pool of blood.
  Shibuya Station - the station complex at the heart of the Shibuya
      Incident, sealed under a veil and overrun with transfigured humans.
"""
import math

from core import Build
from parts import foundation, stone_lantern, torii, tree

G = 3
NS = "jjk"


def temple_hall(b, x1, z1, x2, z2, y, floors=1, h=5, plaster="minecraft:white_terracotta",
                post="minecraft:dark_oak_log[axis=y]", roof="deepslate_tile", door_side="south"):
    """Raised Japanese hall: stone base, posts and plaster, tiled hip roof."""
    b.fill(x1 - 1, y - 1, z1 - 1, x2 + 1, y, z2 + 1, "minecraft:stone_bricks")
    y0 = y + 1
    top = y0 + h * floors
    b.box(x1, y0 - 1, z1, x2, top, z2, plaster, floor="minecraft:dark_oak_planks",
          ceil="minecraft:dark_oak_planks")
    for x in range(x1, x2 + 1, 3):
        b.fill(x, y0, z1, x, top - 1, z1, post)
        b.fill(x, y0, z2, x, top - 1, z2, post)
    for z in range(z1, z2 + 1, 3):
        b.fill(x1, y0, z, x1, top - 1, z, post)
        b.fill(x2, y0, z, x2, top - 1, z, post)
    b.corners(x1, y0, z1, x2, top - 1, z2, post)
    for f in range(floors):
        fy = y0 + f * h
        if f < floors - 1:   # floor of the storey above
            b.fill(x1 + 1, fy + h - 1, z1 + 1, x2 - 1, fy + h - 1, z2 - 1, "minecraft:dark_oak_planks")
        # windows: shoji screens between posts
        for x in range(x1 + 1, x2, 3):
            for z in (z1, z2):
                b.fill(x, fy + 1, z, x + 1, fy + 2, z, "minecraft:white_stained_glass_pane")
        for z in range(z1 + 1, z2, 3):
            for x in (x1, x2):
                b.fill(x, fy + 1, z, x, fy + 2, z + 1, "minecraft:white_stained_glass_pane")
        # upper floors get a balcony roof skirt
        if f < floors - 1:
            for x in range(x1 - 1, x2 + 2):
                b.set(x, fy + h, z1 - 1, f"minecraft:{roof}_stairs[facing=south]")
                b.set(x, fy + h, z2 + 1, f"minecraft:{roof}_stairs[facing=north]")
            for z in range(z1 - 1, z2 + 2):
                b.set(x1 - 1, fy + h, z, f"minecraft:{roof}_stairs[facing=east]")
                b.set(x2 + 1, fy + h, z, f"minecraft:{roof}_stairs[facing=west]")
    cx = (x1 + x2) // 2
    cz = (z1 + z2) // 2
    if door_side == "south":
        b.air(cx - 1, y0, z2, cx + 1, y0 + 2, z2)
        b.fill(cx - 2, y - 1, z2 + 2, cx + 2, y - 1, z2 + 2, "minecraft:stone_brick_stairs[facing=north]")
        b.fill(cx - 2, y, z2 + 2, cx + 2, y, z2 + 2, "minecraft:air")
    b.hip_roof(x1, z1, x2, z2, top, roof, overhang=2)
    return y0, top


def pagoda(b, cx, cz, y, tiers=5, r=3):
    b.fill(cx - r - 1, y - 1, cz - r - 1, cx + r + 1, y - 1, cz + r + 1, "minecraft:stone_bricks")
    yy = y
    for t in range(tiers):
        rr = max(1, r - t // 2)
        b.box(cx - rr, yy, cz - rr, cx + rr, yy + 3, cz + rr, "minecraft:red_terracotta",
              floor="minecraft:dark_oak_planks", ceil="minecraft:dark_oak_planks")
        b.corners(cx - rr, yy, cz - rr, cx + rr, yy + 3, cz + rr, "minecraft:dark_oak_log[axis=y]")
        b.set(cx, yy + 1, cz + rr, "minecraft:white_stained_glass_pane")
        b.set(cx, yy + 1, cz - rr, "minecraft:white_stained_glass_pane")
        o = rr + 2
        for x in range(cx - o, cx + o + 1):
            b.set(x, yy + 4, cz - o, "minecraft:deepslate_tile_stairs[facing=south]")
            b.set(x, yy + 4, cz + o, "minecraft:deepslate_tile_stairs[facing=north]")
        for z in range(cz - o, cz + o + 1):
            b.set(cx - o, yy + 4, z, "minecraft:deepslate_tile_stairs[facing=east]")
            b.set(cx + o, yy + 4, z, "minecraft:deepslate_tile_stairs[facing=west]")
        b.fill(cx - o + 1, yy + 4, cz - o + 1, cx + o - 1, yy + 4, cz + o - 1, "minecraft:deepslate_tiles")
        for (x, z) in ((cx - o, cz - o), (cx + o, cz - o), (cx - o, cz + o), (cx + o, cz + o)):
            b.set(x, yy + 5, z, "minecraft:deepslate_tile_slab[type=bottom]")
        yy += 5
    for k in range(4):   # sorin spire
        b.set(cx, yy + k, cz, "minecraft:lightning_rod[facing=up]" if k == 3 else "minecraft:gold_block"
              if k == 0 else "minecraft:iron_chain[axis=y]")
    return yy


def cherry(b, x, y, z, seed):
    tree(b, x, y, z, log="minecraft:cherry_log", leaves="minecraft:cherry_leaves", height=5, radius=3, seed=seed)


def jujutsu_high():
    b = Build("jujutsu_high")
    W, D = 47, 47
    foundation(b, 0, 0, W - 1, D - 1)
    c = W // 2
    # approach: torii, lanterns, gravel path
    b.fill(c - 2, G - 1, 20, c + 2, G - 1, D - 1, "minecraft:gravel")
    b.fill(c - 1, G - 1, 20, c + 1, G - 1, D - 1, "minecraft:stone_bricks")
    torii(b, c, G, D - 4, width=7, height=7, axis="x")
    torii(b, c, G, 32, width=7, height=6, axis="x")
    for z in range(24, D - 2, 5):
        stone_lantern(b, c - 4, G, z)
        stone_lantern(b, c + 4, G, z)
    # main hall (honden), two storeys
    y0, top = temple_hall(b, c - 9, 4, c + 9, 15, G + 1, floors=2, h=5)
    b.chest(c - 6, y0, 6, "south", f"{NS}:chests/jujutsu_high")
    b.chest(c + 6, y0, 6, "south", f"{NS}:chests/jujutsu_high")
    b.fill(c - 2, y0, 5, c + 2, y0, 5, "minecraft:dark_oak_planks")
    b.set(c, y0 + 1, 5, "minecraft:bell[attachment=floor,facing=south]")
    b.fill(c - 8, y0, 14, c + 8, y0, 14, "minecraft:air")
    for x in range(c - 7, c + 8, 2):
        b.set(x, y0 + 4, 10, "minecraft:lantern[hanging=true]")
    # internal stairs to the second floor
    for i in range(5):
        b.set(c + 8 - i, y0 + i, 13, "minecraft:dark_oak_stairs[facing=west]")
        b.air(c + 8 - i, y0 + 4, 13, c + 8 - i, y0 + 4, 13)
    b.chest(c, y0 + 5, 6, "south", f"{NS}:chests/jujutsu_high_vault")
    # dormitory to the west
    temple_hall(b, 3, 24, 13, 34, G, floors=2, h=4, roof="dark_oak", plaster="minecraft:stripped_birch_wood[axis=y]",
                post="minecraft:spruce_log[axis=y]")
    b.chest(5, G + 1, 26, "east", f"{NS}:chests/jujutsu_high_dorm")
    for x in (5, 8, 11):
        b.set(x, G + 1, 32, "minecraft:red_bed[facing=north,part=foot]")
        b.set(x, G + 1, 31, "minecraft:red_bed[facing=south,part=head]")
    # five-storey pagoda to the east
    pagoda(b, 38, 30, G, tiers=5, r=3)
    # shrine with fox statues and a training ground
    b.fill(33, G - 1, 39, 43, G - 1, 44, "minecraft:coarse_dirt")
    for x in (34, 42):
        b.set(x, G, 41, "minecraft:target")
        b.set(x, G + 1, 41, "minecraft:hay_block")
    for (x, z, s) in ((c - 9, 22, 1), (c + 9, 22, 2), (6, 41, 3), (16, 42, 4), (42, 8, 5), (3, 8, 6), (40, 18, 7)):
        cherry(b, x, G, z, s)
    return b


def malevolent_shrine():
    b = Build("malevolent_shrine")
    W = 33
    c = W // 2
    foundation(b, 0, 0, W - 1, W - 1, top="minecraft:netherrack", under="minecraft:dirt")
    # pool of blood: red floor beneath a sheet of water, crimson shore
    b.disc(c, c, G - 1, 16, "minecraft:crimson_nylium")
    for y in (G - 2,):
        b.disc(c, c, y, 14, "minecraft:red_concrete")
    b.disc(c, c, G - 1, 14, "minecraft:water")
    for (x, z) in ((5, 9), (25, 6), (8, 26), (27, 24), (16, 3)):
        b.set(x, G - 2, z, "minecraft:redstone_block")
    # base of skulls and bone
    b.disc(c, c, G - 1, 7, "minecraft:bone_block[axis=y]")
    b.disc(c, c, G, 7, "minecraft:bone_block[axis=y]")
    b.disc(c, c, G + 1, 6, "minecraft:bone_block[axis=y]")
    for a in range(0, 360, 24):
        t = math.radians(a)
        b.set(round(c + 7 * math.cos(t)), G + 1, round(c + 7 * math.sin(t)),
              f"minecraft:skeleton_skull[rotation={(a // 22) % 16}]")
    # shrine body
    y0 = G + 2
    x1, x2 = c - 4, c + 4
    b.box(x1, y0 - 1, x1, x2, y0 + 6, x2, "minecraft:blackstone", floor="minecraft:polished_blackstone",
          ceil="minecraft:polished_blackstone")
    b.corners(x1, y0, x1, x2, y0 + 5, x2, "minecraft:stripped_mangrove_log[axis=y]")
    for x in (x1 + 2, x2 - 2):
        b.fill(x, y0, x1, x, y0 + 5, x1, "minecraft:mangrove_log[axis=y]")
        b.fill(x, y0, x2, x, y0 + 5, x2, "minecraft:mangrove_log[axis=y]")
        b.fill(x1, y0, x, x1, y0 + 5, x, "minecraft:mangrove_log[axis=y]")
        b.fill(x2, y0, x, x2, y0 + 5, x, "minecraft:mangrove_log[axis=y]")
    # four entrances shaped like fanged mouths
    for side in ("n", "s", "e", "w"):
        for i in (-1, 0, 1):
            for dy in range(0, 4):
                pos = {"n": (c + i, x1), "s": (c + i, x2), "w": (x1, c + i), "e": (x2, c + i)}[side]
                b.set(pos[0], y0 + dy, pos[1], "minecraft:air")
            top = {"n": (c + i, x1), "s": (c + i, x2), "w": (x1, c + i), "e": (x2, c + i)}[side]
            b.set(top[0], y0 + 4, top[1], "minecraft:bone_block[axis=y]")   # upper teeth
        for i in (-2, 2):
            pos = {"n": (c + i, x1), "s": (c + i, x2), "w": (x1, c + i), "e": (x2, c + i)}[side]
            b.fill(pos[0], y0, pos[1], pos[0], y0 + 4, pos[1], "minecraft:red_nether_bricks")   # lips
        out = {"n": (c, x1 - 1), "s": (c, x2 + 1), "w": (x1 - 1, c), "e": (x2 + 1, c)}[side]
        b.set(out[0], y0 - 1, out[1], "minecraft:red_wool")   # tongue
        for i in (-1, 1):
            p = {"n": (c + i, x1 - 1), "s": (c + i, x2 + 1), "w": (x1 - 1, c + i), "e": (x2 + 1, c + i)}[side]
            b.set(p[0], y0 - 1, p[1], "minecraft:pointed_dripstone[vertical_direction=up,thickness=tip]")
    # interior: the finger offering
    b.set(c, y0, c, "minecraft:polished_blackstone_brick_wall")
    b.chest(c, y0 + 1, c, "south", f"{NS}:chests/malevolent_shrine")
    b.set(c - 2, y0, c - 2, "minecraft:soul_lantern[hanging=false]")
    b.set(c + 2, y0, c + 2, "minecraft:soul_lantern[hanging=false]")
    b.spawner(c + 2, y0, c - 2, "jjk:transfigured_human", count=2, max_nearby=4)
    b.spawner(c - 2, y0, c + 2, "jjk:grade3_doll", count=1, max_nearby=3)
    # hip-and-gable roof, horns, hanging skulls
    ry = y0 + 7
    b.hip_roof(x1, x1, x2, x2, ry, "polished_blackstone_brick", overhang=2)
    for (x, z) in ((x1 - 2, x1 - 2), (x2 + 2, x1 - 2), (x1 - 2, x2 + 2), (x2 + 2, x2 + 2)):
        b.set(x, ry - 1, z, "minecraft:iron_chain[axis=y]")
        b.set(x, ry - 2, z, "minecraft:skeleton_skull[rotation=0]")
    peak = ry + 6
    b.fill(c, peak - 1, c, c, peak, c, "minecraft:bone_block[axis=y]")
    b.set(c, peak + 1, c, "minecraft:skeleton_skull[rotation=8]")
    for sx in (-1, 1):   # two great horns curving up and out
        pts = [(1, 0), (2, 1), (3, 2), (3, 3), (4, 4), (4, 5), (3, 6)]
        for (dx, dy) in pts:
            b.set(c + sx * dx, peak + dy - 1, c, "minecraft:bone_block[axis=y]")
    # gnarled stumps at the corners
    for (x, z) in ((3, 3), (W - 4, 3), (3, W - 4), (W - 4, W - 4)):
        for y in range(G - 1, G + 5):
            b.set(x, y, z, "minecraft:mangrove_log[axis=y]")
        for (dx, dy, dz) in ((1, 4, 0), (2, 5, 0), (-1, 3, 1), (-1, 5, -1), (0, 6, 1), (1, 2, 1), (-1, 0, 0),
                             (1, 0, -1), (0, 0, 1)):
            b.set(x + dx, G - 1 + dy, z + dz, "minecraft:mangrove_roots[waterlogged=false]" if dy == 0
                  else "minecraft:mangrove_log[axis=y]")
    return b


def shibuya_station():
    b = Build("shibuya_station")
    UG = 9            # depth of the platform level
    Gs = G + UG       # ground level in this template
    W, D = 35, 31
    # solid earth for the whole underground part, then cut the concourse into it
    b.fill(0, 0, 0, W - 1, Gs - 2, D - 1, "minecraft:stone")
    b.fill(0, Gs - 1, 0, W - 1, Gs - 1, D - 1, "minecraft:grass_block")
    # plaza
    b.fill(2, Gs - 1, 18, W - 3, Gs - 1, D - 1, "minecraft:polished_andesite")
    b.fill(2, Gs - 1, 18, W - 3, Gs - 1, 18, "minecraft:smooth_stone")
    # Hachiko statue
    hx, hz = 8, 25
    b.fill(hx - 1, Gs, hz - 1, hx + 1, Gs, hz + 1, "minecraft:polished_deepslate")
    for (dx, dy, dz) in ((0, 1, 0), (0, 1, 1), (0, 2, 1), (0, 3, 1), (0, 2, -1), (0, 1, -1),
                         (0, 4, 1), (0, 3, 2)):
        b.set(hx + dx, Gs + dy, hz + dz, "minecraft:oxidized_copper")
    b.set(hx, Gs + 2, hz, "minecraft:oxidized_copper")
    # station building
    x1, x2, z1, z2 = 4, 30, 3, 16
    b.box(x1, Gs - 1, z1, x2, Gs + 10, z2, "minecraft:light_gray_concrete", floor="minecraft:smooth_stone",
          ceil="minecraft:smooth_stone")
    for x in range(x1 + 1, x2):
        for y in range(Gs + 1, Gs + 9):
            if (x - x1) % 4 != 0:
                b.set(x, y, z2, "minecraft:light_blue_stained_glass_pane" if (x * 3 + y) % 7 else "minecraft:air")
    b.fill(x1, Gs + 5, z1 + 1, x2, Gs + 5, z2 - 1, "minecraft:smooth_stone_slab[type=top]")
    b.air(x1 + 1, Gs + 5, z1 + 5, x2 - 1, Gs + 5, z2 - 1)
    # SHIBUYA sign band
    b.fill(x1, Gs + 10, z2 + 1, x2, Gs + 11, z2 + 1, "minecraft:black_concrete")
    letters = {
        "S": ["###", "#..", "###", "..#", "###"], "H": ["#.#", "#.#", "###", "#.#", "#.#"],
        "I": ["###", ".#.", ".#.", ".#.", "###"], "B": ["##.", "#.#", "##.", "#.#", "##."],
        "U": ["#.#", "#.#", "#.#", "#.#", "###"], "Y": ["#.#", "#.#", ".#.", ".#.", ".#."],
        "A": [".#.", "#.#", "###", "#.#", "#.#"],
    }
    x = x1 + 2
    for ch in "SHIBUYA":
        b.pixels(letters[ch], (x, Gs + 15, z2 + 1), (1, 0, 0), (0, -1, 0), {"#": "minecraft:sea_lantern",
                                                                         ".": "minecraft:black_concrete"})
        x += 4
    b.fill(x1, Gs + 11, z2 + 1, x - 1, Gs + 15, z2 + 1, "minecraft:black_concrete", only_empty=True)
    # entrance
    b.air(15, Gs, z2, 19, Gs + 3, z2)
    # stairs down to the platform
    for i in range(UG + 1):
        b.fill(15, Gs - 1 - i, 12 - i, 19, Gs - 1 - i, 12 - i, "minecraft:stone_stairs[facing=south]")
        b.air(15, Gs - i, 12 - i, 19, Gs + 3 - i, 12 - i)
    # platform hall
    py = G - 1
    b.box(1, py - 1, 1, W - 2, py + 6, 10, "minecraft:polished_andesite", floor="minecraft:smooth_stone",
          ceil="minecraft:smooth_stone")
    b.air(15, py, 1, 19, py + 5, 4)
    b.fill(2, py - 1, 2, W - 3, py - 1, 4, "minecraft:gravel")
    for x in range(2, W - 2):
        b.set(x, py, 3, "minecraft:rail[shape=east_west]")
    b.fill(2, py, 5, W - 3, py, 5, "minecraft:yellow_concrete")
    for x in range(4, W - 3, 6):
        b.fill(x, py, 7, x, py + 5, 7, "minecraft:stone_bricks")
        b.set(x, py + 4, 8, "minecraft:lantern[hanging=true]")
    for (x, z) in ((3, 8), (12, 9), (25, 8), (31, 9), (20, 6)):
        b.set(x, py + 5, z, "minecraft:cobweb")
    b.spawner(8, py, 9, "jjk:transfigured_human", count=3, max_nearby=6)
    b.spawner(27, py, 9, "jjk:grade3_hallway", count=1, max_nearby=3)
    b.chest(2, py, 9, "east", f"{NS}:chests/shibuya_station")
    b.chest(W - 3, py, 9, "west", f"{NS}:chests/shibuya_station")
    # side windows and rooftop plant
    for z in range(z1 + 2, z2 - 1, 3):
        for x in (x1, x2):
            b.fill(x, Gs + 2, z, x, Gs + 8, z, "minecraft:gray_stained_glass_pane")
    for (x, z) in ((8, 6), (12, 6), (24, 7)):
        b.fill(x, Gs + 11, z, x + 1, Gs + 12, z + 1, "minecraft:iron_block")
    b.fill(26, Gs + 11, 10, 28, Gs + 11, 12, "minecraft:light_gray_concrete")
    return b, Gs


def shibuya_build():
    b, _ = shibuya_station()
    return b


STRUCTURES = [
    dict(id="jujutsu_high", name="Tokyo Jujutsu High", build=jujutsu_high,
         biomes=["minecraft:forest", "minecraft:birch_forest", "minecraft:taiga"]),
    dict(id="malevolent_shrine", name="Malevolent Shrine", build=malevolent_shrine,
         biomes=["minecraft:swamp", "minecraft:mangrove_swamp", "minecraft:badlands",
                 "minecraft:dark_forest"],
         guardian="ryomen_sukuna"),
    dict(id="shibuya_station", name="Shibuya Station", build=shibuya_build, sink=G + 9,
         biomes=["minecraft:plains", "minecraft:sunflower_plains", "minecraft:savanna",
                 "minecraft:forest"],
         spawn_overrides={"monster": [("jjk:transfigured_human", 6, 1, 3), ("jjk:grade4_mouth", 4, 1, 2)]}),
]

LOOT = {
    "jujutsu_high": [
        ("minecraft:paper", 10, 2, 6), ("minecraft:book", 8, 1, 3), ("jjk:jujutsu_high_jacket", 3),
        ("jjk:jujutsu_high_trousers", 3), ("jjk:jujutsu_high_sneakers", 3), ("minecraft:iron_sword", 5),
        ("minecraft:experience_bottle", 8, 1, 4), ("minecraft:golden_apple", 3), ("minecraft:emerald", 6, 1, 4),
    ],
    "jujutsu_high_vault": [
        ("jjk:playful_cloud", 2), ("jjk:split_soul_katana", 2), ("jjk:dragon_bone", 2), ("jjk:black_rope", 2),
        ("jjk:prison_realm", 1), ("jjk:sukuna_finger_1", 1), ("minecraft:diamond", 6, 1, 3),
        ("minecraft:experience_bottle", 10, 3, 8),
    ],
    "jujutsu_high_dorm": [
        ("minecraft:bread", 10, 2, 5), ("minecraft:cookie", 10, 3, 8), ("minecraft:paper", 6, 1, 4),
        ("jjk:white_uniform_jacket", 2), ("jjk:white_uniform_trousers", 2), ("minecraft:emerald", 4, 1, 3),
    ],
    "malevolent_shrine": [
        ("jjk:sukuna_finger_2", 2), ("jjk:sukuna_finger_7", 2), ("jjk:sukuna_finger_13", 1),
        ("jjk:festering_life_sword", 2), ("jjk:heian_king_kimono", 2), ("minecraft:bone", 15, 2, 8),
        ("minecraft:rotten_flesh", 12, 2, 6), ("minecraft:diamond", 4, 1, 2), ("minecraft:netherite_scrap", 2),
    ],
    "shibuya_station": [
        ("minecraft:rotten_flesh", 12, 1, 5), ("minecraft:paper", 8, 1, 3), ("minecraft:iron_ingot", 8, 1, 4),
        ("jjk:slaughter_demon", 2), ("jjk:hiten", 2), ("jjk:curse_monk_kasaya", 2), ("jjk:sukuna_finger_4", 1),
        ("minecraft:experience_bottle", 6, 1, 4), ("minecraft:golden_apple", 2),
    ],
}
