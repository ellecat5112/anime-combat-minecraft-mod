"""Naruto landmarks.

References (Naruto wiki, naruto.fandom.com):
  Hokage Residence  - round building near the Academy, the kanji for fire
                      painted on the roof, full of forbidden scrolls.
  Hokage Rock       - mountain over Konoha with every Hokage's face carved in it.
  Valley of the End - waterfall between the statues of Madara (west) and
                      Hashirama, carved out by their battle.
  Ramen Ichiraku    - small, unassuming ramen stand run by Teuchi.
  Forty-Fourth Training Ground (Forest of Death) - fenced forest with a
                      tower at its exact centre, full of giant creatures.
"""
import math

from core import Build
from parts import GLYPHS, foundation, humanoid_statue, stone_lantern, tree

G = 3  # first block above the foundation
NS = "naruto"


def hokage_residence():
    b = Build("hokage_residence")
    W = 35
    foundation(b, 0, 0, W - 1, W - 1, top="minecraft:grass_block")
    # stone plaza and path
    b.disc(17, 17, G - 1, 15, "minecraft:stone_bricks")
    b.fill(15, G - 1, 17, 19, G - 1, W - 1, "minecraft:polished_andesite")
    for x in (13, 21):
        for z in (27, 32):
            stone_lantern(b, x, G, z)
    cx = cz = 17
    R = 11
    floors = [G, G + 5, G + 10]
    top = G + 15
    b.cylinder(cx, cz, G, top - 1, R, "minecraft:red_terracotta")
    # white bands and windows
    for y in (G + 4, G + 9, G + 14):
        b.disc(cx, cz, y, R, "minecraft:white_terracotta", ring=True)
    for a in range(0, 360, 20):
        t = math.radians(a)
        x = round(cx + R * math.cos(t))
        z = round(cz + R * math.sin(t))
        for y in (G + 2, G + 7, G + 12):
            b.set(x, y, z, "minecraft:light_gray_stained_glass_pane")
            b.set(x, y - 1, z, "minecraft:light_gray_stained_glass_pane")
    for f in floors:
        b.disc(cx, cz, f - 1, R - 1, "minecraft:spruce_planks")
    # roof: shallow red cap with the fire kanji, plus a parapet
    b.disc(cx, cz, top, R + 1, "minecraft:red_concrete")
    b.disc(cx, cz, top + 1, R + 1, "minecraft:red_terracotta", ring=True)
    b.disc(cx, cz, top + 1, 6, "minecraft:white_concrete")
    b.pixels(GLYPHS["fire"], (cx - 4, top + 1, cz - 4), (1, 0, 0), (0, 0, 1),
             {"#": "minecraft:red_concrete"})
    # fire kanji on the front facade as well
    b.pixels(GLYPHS["fire"], (cx - 4, top - 2, cz + R + 1), (1, 0, 0), (0, -1, 0),
             {"#": "minecraft:red_concrete", ".": "minecraft:white_concrete"})
    # entrance
    b.air(cx - 1, G, cz + R - 1, cx + 1, G + 3, cz + R + 1)
    b.set(cx - 2, G + 4, cz + R + 1, "minecraft:spruce_stairs[facing=north,half=top]")
    b.set(cx + 2, G + 4, cz + R + 1, "minecraft:spruce_stairs[facing=north,half=top]")
    b.fill(cx - 1, G + 4, cz + R + 1, cx + 1, G + 4, cz + R + 1, "minecraft:spruce_slab[type=top]")
    b.set(cx - 2, G + 2, cz + R + 1, "minecraft:lantern[hanging=false]")
    b.set(cx + 2, G + 2, cz + R + 1, "minecraft:lantern[hanging=false]")
    # ladder shaft by the north wall
    for f in floors[1:]:
        b.air(cx, f - 1, cz - R + 2, cx, f - 1, cz - R + 2)
    for y in range(G, top):
        b.set(cx, y, cz - R + 2, "minecraft:ladder[facing=south]")
    b.set(cx, top, cz - R + 2, "minecraft:spruce_trapdoor[facing=south,half=bottom,open=false]")
    # interiors: archive of forbidden scrolls on the ground floor
    for a in range(0, 360, 12):
        t = math.radians(a)
        x = round(cx + (R - 1) * math.cos(t))
        z = round(cz + (R - 1) * math.sin(t))
        if z > cz + R - 4 and abs(x - cx) <= 2:
            continue
        if abs(x - cx) <= 1 and z < cz - R + 4:
            continue
        b.fill(x, G, z, x, G + 2, z, "minecraft:bookshelf")
    b.chest(cx - 3, G, cz - 3, "south", f"{NS}:chests/hokage_residence_scrolls")
    b.chest(cx + 3, G, cz - 3, "south", f"{NS}:chests/hokage_residence_scrolls")
    b.fill(cx - 1, G, cz - 1, cx + 1, G, cz + 1, "minecraft:red_carpet")
    # second floor: meeting room
    f = floors[1]
    b.fill(cx - 4, f, cz - 1, cx + 4, f, cz + 1, "minecraft:dark_oak_planks")
    for x in range(cx - 4, cx + 5, 2):
        b.set(x, f, cz - 2, "minecraft:spruce_stairs[facing=south]")
        b.set(x, f, cz + 2, "minecraft:spruce_stairs[facing=north]")
    b.set(cx, f + 1, cz, "minecraft:lantern[hanging=false]")
    # top floor: the Hokage's office
    f = floors[2]
    b.fill(cx - 2, f, cz - 4, cx + 2, f, cz - 4, "minecraft:dark_oak_planks")
    b.set(cx, f, cz - 6, "minecraft:spruce_stairs[facing=south]")
    b.chest(cx + 2, f + 1, cz - 4, "south", f"{NS}:chests/hokage_office")
    b.set(cx - 2, f + 1, cz - 4, "minecraft:lectern[facing=south]")
    b.set(cx - 1, f + 1, cz - 4, "minecraft:candle[candles=3,lit=false]")
    b.fill(cx - 3, f, cz - 1, cx + 3, f, cz + 3, "minecraft:green_carpet")
    for y in (G + 3, G + 8, G + 13):
        b.set(cx, y, cz, "minecraft:lantern[hanging=true]")
        b.set(cx, y + 1, cz, "minecraft:iron_chain[axis=y]")
    return b


FACES = [
    # 1st Hokage: long hair parted in the middle, falling past the chin
    ["..hhhhh..", ".hhhhhhh.", "hhhhshhhh", "hhssssshh", "hhbbsbbhh", "hhseseshh", "hhssnsshh",
     "hhssssshh", "hhsmmmshh", "hh.sss.hh", "hh..s..hh", "hh.....hh", "h.......h"],
    # 2nd Hokage: short spiky hair and forehead protector
    [".h.h.h.h.", "hhhhhhhhh", "hhhhhhhhh", "hppppppph", ".sbbsbbs.", ".sesssse.", ".sssnsss.",
     ".sssssss.", "..smmms..", "..sssss..", "...sss...", ".........", "........."],
    # 3rd Hokage: short hair and a goatee
    [".........", "..hhhhh..", ".hhhhhhh.", ".hsssssh.", ".sbbsbbs.", ".sesssse.", ".sssnsss.",
     ".sssssss.", "..smmms..", "..sgggs..", "...ggg...", "....g....", "........."],
    # 4th Hokage: spiky hair with long bangs framing the face
    ["h.h.h.h.h", "hhhhhhhhh", "hhhhhhhhh", "hhshhhshh", "hhbbsbbhh", "hhseseshh", "h.ssnss.h",
     "h.sssss.h", "h.smmms.h", "..sssss..", "...sss...", ".........", "........."],
    # 5th Hokage: parted bangs, diamond seal, long hair
    ["..hhhhh..", ".hhhhhhh.", "hhhsdshhh", "hhssssshh", "hhbbsbbhh", "hhseseshh", "hhssnsshh",
     "h.sssss.h", "h.smmms.h", "h..sss..h", "hh..s..hh", "hh.....hh", "hh.....hh"],
]


def hokage_rock():
    b = Build("hokage_rock")
    W, D = 52, 24
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:grass_block")
    front = 14
    # the mountain: rock mass with a rolling crest, sloping back
    for x in range(W):
        crest = G + 24 + round(3 * math.sin(x / 4.5) + 2 * math.sin(x / 2.1))
        if x < 3 or x > W - 4:
            crest -= 8
        for z in range(0, front + 1):
            h = crest - max(0, (front - z) // 3 - 2)
            for y in range(G, h + 1):
                b.set(x, y, z, "minecraft:tuff" if (x * 7 + y * 3 + z) % 9 == 0 else "minecraft:stone")
            b.set(x, h + 1, z, "minecraft:grass_block")
            if (x * 13 + z * 7) % 11 == 0 and z < front - 2:
                tree(b, x, h + 2, z, height=4, radius=2, seed=x * 31 + z)
    # faces
    pal = {"h": "minecraft:andesite", "s": "minecraft:smooth_stone", "e": "minecraft:deepslate",
           "m": "minecraft:cobbled_deepslate", "p": "minecraft:polished_andesite", "b": "minecraft:stone",
           "g": "minecraft:andesite", "n": "minecraft:smooth_stone", "d": "minecraft:polished_diorite"}
    depth = {"h": 3, "s": 2, "e": 1, "m": 1, "p": 3, "b": 3, "g": 3, "n": 3, "d": 2}
    top_y = G + 21
    for i, rows in enumerate(FACES):
        x0 = 2 + i * 10
        for r, line in enumerate(rows):
            for c, ch in enumerate(line):
                if ch in pal:
                    for k in range(depth[ch]):
                        b.set(x0 + c, top_y - r, front + k, pal[ch])
    # ground in front: stone viewing terrace with stairs
    b.fill(0, G - 1, front + 1, W - 1, G - 1, D - 1, "minecraft:grass_block")
    b.fill(4, G - 1, front + 3, W - 5, G - 1, front + 5, "minecraft:stone_bricks")
    for x in range(6, W - 6, 8):
        stone_lantern(b, x, G, front + 6)
    return b


def valley_of_the_end():
    b = Build("valley_of_the_end")
    W, D = 45, 42
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:grass_block")
    ch1, ch2 = 16, 28   # river channel (x)
    cliff = G + 9
    # cliffs on both banks
    for x in list(range(0, ch1)) + list(range(ch2 + 1, W)):
        dist = ch1 - x if x < ch1 else x - ch2
        h = cliff - (0 if dist > 2 else 0) + round(math.sin(x * 0.7) * 1.2)
        for z in range(0, D):
            hh = h - max(0, (z - 34)) if z > 34 else h
            for y in range(G - 1, hh + 1):
                b.set(x, y, z, "minecraft:stone")
            b.set(x, hh + 1, z, "minecraft:grass_block")
    # waterfall wall to the north
    top = G + 15
    for x in range(ch1, ch2 + 1):
        for z in range(0, 6):
            for y in range(G - 1, top + 1):
                b.set(x, y, z, "minecraft:stone")
    for x in range(0, W):
        for z in range(0, 6):
            if x < ch1 or x > ch2:
                for y in range(cliff + 1, top + 1):
                    b.set(x, y, z, "minecraft:stone")
                b.set(x, top + 1, z, "minecraft:grass_block")
    # pool at the top and the falling curtain
    b.fill(ch1 + 2, top, 0, ch2 - 2, top, 4, "minecraft:water")
    b.fill(ch1 + 2, G, 6, ch2 - 2, top, 6, "minecraft:water")
    # river: bed at y=0, water up to ground level, dam at the far end
    b.fill(ch1, 0, 6, ch2, 0, D - 1, "minecraft:gravel")
    b.fill(ch1, 1, 6, ch2, G - 1, D - 2, "minecraft:water")
    b.fill(ch1, 1, D - 1, ch2, G - 1, D - 1, "minecraft:stone")
    b.air(ch1, G, 7, ch2, top, D - 1)
    # rocks in the river
    for (x, z) in ((ch1 + 3, 15), (ch2 - 2, 22), (ch1 + 6, 30)):
        b.fill(x, G - 2, z, x + 1, G, z + 1, "minecraft:mossy_cobblestone")
    # statues face each other across the river
    humanoid_statue(b, 7, cliff + 1, 20, 24, facing="east", stone="minecraft:stone",
                    dark="minecraft:deepslate", hair="minecraft:cobbled_deepslate",
                    robe="minecraft:andesite")           # Madara: long spiky hair
    for dy in range(10, 26):
        for dz in range(-4, 5):
            for x in (3, 4):
                if dy < 24 or abs(dz) < 3:
                    b.set(x, cliff + 1 + dy, 20 + dz, "minecraft:cobbled_deepslate")
    humanoid_statue(b, W - 8, cliff + 1, 20, 24, facing="west", stone="minecraft:stone",
                    dark="minecraft:deepslate", hair="minecraft:andesite",
                    robe="minecraft:andesite")           # Hashirama
    return b


def ichiraku_ramen():
    b = Build("ichiraku_ramen")
    W, D = 13, 12
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:dirt_path")
    x1, x2, z1, z2 = 2, 10, 1, 7
    b.fill(x1, G - 1, z1, x2, G - 1, z2, "minecraft:spruce_planks")
    b.box(x1, G - 1, z1, x2, G + 4, z2, "minecraft:spruce_planks", floor="minecraft:spruce_planks",
          ceil="minecraft:spruce_planks")
    b.corners(x1, G, z1, x2, G + 4, z2, "minecraft:stripped_spruce_log[axis=y]")
    # open front with the counter
    b.air(x1 + 1, G, z2, x2 - 1, G + 3, z2)
    b.fill(x1 + 1, G, z2 - 1, x2 - 1, G, z2 - 1, "minecraft:spruce_planks")
    b.fill(x1 + 1, G + 1, z2 - 1, x2 - 1, G + 1, z2 - 1, "minecraft:spruce_slab[type=bottom]")
    # stools outside
    for x in range(x1 + 1, x2, 2):
        b.set(x, G, z2 + 2, "minecraft:spruce_fence")
        b.set(x, G + 1, z2 + 2, "minecraft:red_carpet")
    # noren curtains over the counter
    for x in range(x1 + 1, x2):
        b.set(x, G + 3, z2 + 1, "minecraft:white_wall_banner[facing=south]")
    b.fill(x1, G + 4, z2 + 1, x2, G + 4, z2 + 1, "minecraft:spruce_slab[type=top]")
    # kitchen
    b.set(x1 + 1, G, z1 + 1, "minecraft:smoker[facing=south,lit=true]")
    b.set(x1 + 2, G, z1 + 1, "minecraft:water_cauldron[level=3]")
    b.set(x1 + 3, G, z1 + 1, "minecraft:campfire[lit=true,signal_fire=false,facing=south]")
    b.set(x1 + 3, G + 1, z1 + 1, "minecraft:water_cauldron[level=3]")
    b.barrel(x2 - 1, G, z1 + 1, f"{NS}:chests/ichiraku_ramen")
    b.chest(x2 - 2, G, z1 + 1, "south", f"{NS}:chests/ichiraku_ramen")
    b.set(x2 - 3, G, z1 + 1, "minecraft:crafting_table")
    b.set(x1 + 1, G + 3, z1 + 3, "minecraft:lantern[hanging=true]")
    b.set(x2 - 1, G + 3, z1 + 3, "minecraft:lantern[hanging=true]")
    # red lanterns at the front corners and the gable roof
    b.set(x1, G + 3, z2 + 1, "minecraft:lantern[hanging=true]")
    b.set(x2, G + 3, z2 + 1, "minecraft:lantern[hanging=true]")
    b.gable_roof(x1, z1, x2, z2 + 1, G + 5, "minecraft:spruce", axis="x", overhang=1,
                 gable="minecraft:spruce_planks")
    return b


def forest_of_death_tower():
    b = Build("forest_of_death_tower")
    W = 47
    c = 23
    foundation(b, 0, 0, W - 1, W - 1, top="minecraft:podzol")
    b.disc(c, c, G - 1, 22, "minecraft:moss_block")
    # metal fence ring with a gate to the south
    for a in range(0, 1440):
        t = math.radians(a / 4)
        x = round(c + 22 * math.cos(t))
        z = round(c + 22 * math.sin(t))
        if z > c + 19 and abs(x - c) <= 2:
            continue
        for y in range(G, G + 3):
            b.set(x, y, z, "minecraft:iron_bars")
    for k in range(0, 44):
        t = 2 * math.pi * k / 44
        x = round(c + 22 * math.cos(t))
        z = round(c + 22 * math.sin(t))
        if z > c + 19 and abs(x - c) <= 3:
            continue
        b.fill(x, G, z, x, G + 3, z, "minecraft:polished_deepslate_wall")
    b.fill(c - 3, G, c + 22, c - 3, G + 5, c + 22, "minecraft:polished_deepslate")
    b.fill(c + 3, G, c + 22, c + 3, G + 5, c + 22, "minecraft:polished_deepslate")
    b.fill(c - 3, G + 5, c + 22, c + 3, G + 5, c + 22, "minecraft:polished_deepslate_slab[type=bottom]")
    # giant trees
    for i, (x, z) in enumerate(((8, 10), (36, 9), (6, 33), (38, 34), (14, 40), (33, 40), (23, 5))):
        for dx in (0, 1):
            for dz in (0, 1):
                for y in range(G, G + 16):
                    b.set(x + dx, y, z + dz, "minecraft:dark_oak_log[axis=y]")
        for dy in range(-3, 3):
            r = 5 - abs(dy + 1)
            for ddx in range(-r, r + 2):
                for ddz in range(-r, r + 2):
                    if ddx * ddx + ddz * ddz <= r * r + 2 and b.get(x + ddx, G + 16 + dy, z + ddz) is None:
                        if 0 <= x + ddx < W and 0 <= z + ddz < W:
                            b.set(x + ddx, G + 16 + dy, z + ddz, "minecraft:dark_oak_leaves[persistent=true]")
    # the tower: octagonal drum with a domed top
    R = 8
    H = 20
    b.cylinder(c, c, G, G + H, R, "minecraft:smooth_sandstone")
    b.disc(c, c, G - 1, R, "minecraft:polished_andesite")
    for y in (G + 6, G + 13):
        b.disc(c, c, y, R - 1, "minecraft:oak_planks")
        b.disc(c, c, y, R, "minecraft:cut_sandstone", ring=True)
    for a in range(0, 360, 30):
        t = math.radians(a)
        x = round(c + R * math.cos(t))
        z = round(c + R * math.sin(t))
        for y in (G + 9, G + 10, G + 16, G + 17):
            b.set(x, y, z, "minecraft:glass_pane")
    b.dome(c, c, G + H, R, "minecraft:terracotta", inside="minecraft:air", ry=6)
    # entrance
    b.air(c - 1, G, c + R - 1, c + 1, G + 3, c + R)
    # main hall: the giant hands making the ram seal, scroll inscription
    hand = "minecraft:smooth_stone"
    for y in range(G, G + 6):
        b.fill(c - 2, y, c - R + 2, c - 1, y, c - R + 3, hand)
        b.fill(c + 1, y, c - R + 2, c + 2, y, c - R + 3, hand)
    b.fill(c - 2, G + 6, c - R + 2, c + 2, G + 6, c - R + 3, hand)
    b.fill(c - 1, G + 7, c - R + 3, c + 1, G + 8, c - R + 3, hand)
    b.set(c - 3, G, c - R + 3, "minecraft:chiseled_stone_bricks")
    b.chest(c - 4, G, c - R + 4, "south", f"{NS}:chests/forest_of_death_tower")
    b.chest(c + 4, G, c - R + 4, "south", f"{NS}:chests/forest_of_death_tower")
    for y in range(G, G + 14):
        b.set(c + R - 2, y, c, "minecraft:ladder[facing=west]")
    b.air(c + R - 2, G + 6, c, c + R - 2, G + 6, c)
    b.air(c + R - 2, G + 13, c, c + R - 2, G + 13, c)
    b.chest(c, G + 14, c, "south", f"{NS}:chests/forest_of_death_tower")
    for y in (G + 4, G + 11, G + 18):
        b.set(c, y, c, "minecraft:lantern[hanging=true]")
    return b


STRUCTURES = [
    dict(id="hokage_residence", name="Hokage Residence", build=hokage_residence,
         biomes=["minecraft:plains", "minecraft:sunflower_plains", "minecraft:forest",
                 "minecraft:flower_forest"], size_hint="35x35"),
    dict(id="hokage_rock", weight=1, name="Hokage Rock", build=hokage_rock,
         biomes=["minecraft:forest", "minecraft:birch_forest", "minecraft:plains"]),
    dict(id="valley_of_the_end", weight=1, name="Valley of the End", build=valley_of_the_end,
         biomes=["minecraft:forest", "minecraft:taiga", "minecraft:plains"]),
    dict(id="ichiraku_ramen", weight=3, name="Ramen Ichiraku", build=ichiraku_ramen,
         biomes=["minecraft:plains", "minecraft:sunflower_plains", "minecraft:forest",
                 "minecraft:birch_forest"]),
    dict(id="forest_of_death_tower", name="Forest of Death Tower", build=forest_of_death_tower,
         biomes=["minecraft:dark_forest", "minecraft:jungle", "minecraft:sparse_jungle",
                 "minecraft:old_growth_birch_forest"],
         spawn_overrides={"monster": [("minecraft:spider", 4, 1, 3), ("minecraft:cave_spider", 2, 1, 2)]}),
]

LOOT = {
    "hokage_residence_scrolls": [
        ("minecraft:paper", 20, 2, 6), ("minecraft:book", 12, 1, 3), ("minecraft:writable_book", 4),
        ("naruto:chakra_pill", 10, 1, 3), ("naruto:blood_increasing_pill", 6, 1, 2),
        ("naruto:chakra_kunai", 5), ("minecraft:experience_bottle", 6, 1, 4), ("minecraft:emerald", 6, 1, 4),
    ],
    "hokage_office": [
        ("minecraft:paper", 10, 3, 8), ("naruto:chakra_pill", 10, 2, 4), ("naruto:chakra_blade", 3),
        ("naruto:daggers_of_the_flying_thunder_god", 2), ("minecraft:diamond", 4, 1, 3),
        ("minecraft:golden_apple", 4), ("minecraft:experience_bottle", 8, 2, 6),
    ],
    "ichiraku_ramen": [
        ("minecraft:mushroom_stew", 15, 1, 3), ("minecraft:bowl", 10, 2, 6), ("minecraft:cooked_porkchop", 10, 2, 5),
        ("minecraft:egg", 8, 2, 6), ("minecraft:wheat", 10, 3, 8), ("minecraft:kelp", 6, 2, 6),
        ("naruto:chakra_pill", 4, 1, 2),
    ],
    "forest_of_death_tower": [
        ("minecraft:paper", 10, 1, 3), ("naruto:chakra_pill", 10, 1, 3), ("naruto:chakra_kunai", 6),
        ("naruto:blood_increasing_pill", 6, 1, 2), ("minecraft:string", 10, 3, 9), ("minecraft:spider_eye", 8, 1, 4),
        ("minecraft:iron_ingot", 8, 2, 5), ("minecraft:experience_bottle", 6, 1, 4), ("minecraft:diamond", 2, 1, 2),
    ],
}
