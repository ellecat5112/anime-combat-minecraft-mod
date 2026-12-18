"""Fullmetal Alchemist landmarks.

The FMA wiki host is not reachable from the build environment, so these
follow the series itself:
  Rockbell Automail - Pinako and Winry's house and workshop in rural Resembool.
  Lior, Church of Leto - the desert town's church with its great statue of
      the sun god Leto, where Father Cornello used a fake stone.
  Central Command  - Amestris' military headquarters in Central City, where
      King Bradley (Wrath) presides.
  Fort Briggs      - the Northern Wall: a fortress built across a snowy
      mountain pass on the Drachma border.
  Ruins of Xerxes  - the desert ruins of the kingdom Father turned into a
      Philosopher's Stone, with a transmutation circle at its heart.
"""
import math

from core import Build
from parts import GLYPHS, foundation, line, ring, transmutation_circle, tree

G = 3
NS = "fma"


def rockbell_automail():
    b = Build("rockbell_automail")
    W, D = 27, 25
    foundation(b, 0, 0, W - 1, D - 1)
    x1, x2, z1, z2 = 5, 19, 4, 14
    b.box(x1, G - 1, z1, x2, G + 8, z2, "minecraft:birch_planks", floor="minecraft:spruce_planks",
          ceil="minecraft:spruce_planks")
    b.corners(x1, G, z1, x2, G + 8, z2, "minecraft:stripped_spruce_log[axis=y]")
    b.fill(x1 + 1, G + 4, z1 + 1, x2 - 1, G + 4, z2 - 1, "minecraft:spruce_planks")
    b.fill(x1, G + 4, z1, x2, G + 4, z1, "minecraft:stripped_spruce_log[axis=x]")
    b.fill(x1, G + 4, z2, x2, G + 4, z2, "minecraft:stripped_spruce_log[axis=x]")
    for y in (G + 1, G + 6):
        for x in range(x1 + 2, x2 - 1, 3):
            b.fill(x, y, z1, x, y + 1, z1, "minecraft:glass_pane")
            b.fill(x, y, z2, x, y + 1, z2, "minecraft:glass_pane")
        for z in (z1 + 3, z2 - 3):
            b.fill(x1, y, z, x1, y + 1, z, "minecraft:glass_pane")
            b.fill(x2, y, z, x2, y + 1, z, "minecraft:glass_pane")
    b.gable_roof(x1, z1, x2, z2, G + 9, "minecraft:brick", axis="x", gable="minecraft:birch_planks")
    b.fill(x2 - 3, G + 9, z1 + 2, x2 - 3, G + 13, z1 + 2, "minecraft:bricks")   # chimney
    # front door and porch
    b.air(11, G, z2, 12, G + 2, z2)
    b.fill(x1, G - 1, z2 + 1, x2, G - 1, z2 + 3, "minecraft:spruce_planks")
    for x in range(x1, x2 + 1):
        if x not in (11, 12):
            b.set(x, G, z2 + 3, "minecraft:spruce_fence")
    for x in (x1, x2, 10, 13):
        b.fill(x, G, z2 + 3, x, G + 3, z2 + 3, "minecraft:spruce_fence")
    b.fill(x1, G + 4, z2 + 1, x2, G + 4, z2 + 3, "minecraft:brick_slab[type=bottom]")
    # sign board over the porch
    b.fill(9, G + 5, z2 + 3, 14, G + 6, z2 + 3, "minecraft:dark_oak_planks")
    b.fill(10, G + 5, z2 + 4, 13, G + 6, z2 + 4, "minecraft:dark_oak_wall_sign[facing=south]")
    # workshop on the ground floor
    b.set(x1 + 1, G, z1 + 1, "minecraft:anvil[facing=east]")
    b.set(x1 + 2, G, z1 + 1, "minecraft:smithing_table")
    b.set(x1 + 3, G, z1 + 1, "minecraft:grindstone[face=floor,facing=south]")
    b.set(x1 + 4, G, z1 + 1, "minecraft:blast_furnace[facing=south,lit=false]")
    b.fill(x1 + 1, G + 2, z1 + 1, x1 + 6, G + 2, z1 + 1, "minecraft:iron_bars")
    b.chest(x1 + 6, G, z1 + 1, "south", f"{NS}:chests/rockbell_automail")
    b.set(x1 + 7, G, z1 + 1, "minecraft:crafting_table")
    b.set(x2 - 1, G, z1 + 1, "minecraft:stonecutter[facing=south]")
    # stairs to the bedrooms
    for i in range(4):
        b.set(x2 - 1, G + i, z2 - 2 - i, "minecraft:spruce_stairs[facing=north]")
        b.air(x2 - 1, G + 4, z2 - 2 - i, x2 - 1, G + 4, z2 - 2 - i)
    b.set(x1 + 2, G + 5, z1 + 2, "minecraft:yellow_bed[facing=north,part=head]")
    b.set(x1 + 2, G + 5, z1 + 3, "minecraft:yellow_bed[facing=north,part=foot]")
    b.chest(x1 + 4, G + 5, z1 + 1, "south", f"{NS}:chests/rockbell_home")
    # Den's dog house and a laundry line
    b.box(21, G - 1, 18, 24, G + 2, 21, "minecraft:spruce_planks")
    b.air(22, G, 18, 22, G, 18)
    b.gable_roof(21, 18, 24, 21, G + 3, "minecraft:spruce", axis="z", overhang=0)
    b.fill(1, G, 18, 1, G + 3, 18, "minecraft:oak_fence")
    b.fill(1, G, 23, 1, G + 3, 23, "minecraft:oak_fence")
    b.fill(1, G + 3, 19, 1, G + 3, 22, "minecraft:white_wool")
    for (x, z, s) in ((1, 2, 1), (23, 3, 2), (24, 12, 3)):
        tree(b, x, G, z, height=5, seed=s)
    return b


def lior_church():
    b = Build("lior_church")
    W, D = 37, 41
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:sand", under="minecraft:sandstone")
    c = W // 2
    # plaza and fountain
    b.fill(4, G - 1, 26, W - 5, G - 1, D - 2, "minecraft:smooth_sandstone")
    b.disc(c, 33, G - 1, 4, "minecraft:cut_sandstone")
    b.disc(c, 33, G, 4, "minecraft:sandstone_wall", ring=True)
    b.disc(c, 33, G, 3, "minecraft:water")
    b.fill(c, G, 33, c, G + 2, 33, "minecraft:chiseled_sandstone")
    b.set(c, G + 3, 33, "minecraft:water")
    # nave
    x1, x2, z1, z2 = c - 8, c + 8, 3, 24
    b.box(x1, G - 1, z1, x2, G + 12, z2, "minecraft:cut_sandstone", floor="minecraft:smooth_sandstone",
          ceil="minecraft:smooth_sandstone")
    for z in range(z1 + 2, z2 - 1, 4):
        for x in (x1, x2):
            b.fill(x, G + 4, z, x, G + 9, z, "minecraft:orange_stained_glass_pane")
        for x in (x1 + 3, x2 - 3):
            b.fill(x, G, z, x, G + 11, z, "minecraft:sandstone_wall")
    b.gable_roof(x1, z1, x2, z2, G + 13, "minecraft:smooth_sandstone", axis="z", gable="minecraft:cut_sandstone")
    b.fill(c - 1, G - 1, z1 + 1, c + 1, G - 1, z2 - 1, "minecraft:red_terracotta")
    for z in range(12, z2 - 2, 3):
        for x in range(x1 + 2, c - 1):
            b.set(x, G, z, "minecraft:spruce_stairs[facing=south]")
        for x in range(c + 2, x2 - 1):
            b.set(x, G, z, "minecraft:spruce_stairs[facing=south]")
    # the statue of Leto at the far end, holding the sun
    sx, sz = c, z1 + 3
    gold, bronze = "minecraft:gold_block", "minecraft:raw_gold_block"
    b.fill(sx - 2, G, sz - 1, sx + 2, G + 1, sz + 1, "minecraft:chiseled_sandstone")
    b.fill(sx - 1, G + 2, sz, sx + 1, G + 6, sz, bronze)              # robe
    b.fill(sx - 2, G + 4, sz, sx + 2, G + 6, sz, bronze)
    b.fill(sx - 3, G + 6, sz, sx - 3, G + 9, sz, bronze)               # raised arms
    b.fill(sx + 3, G + 6, sz, sx + 3, G + 9, sz, bronze)
    b.fill(sx - 1, G + 7, sz, sx + 1, G + 8, sz, gold)                  # head
    b.pixels(GLYPHS["sun"], (sx - 4, G + 18, sz), (1, 0, 0), (0, -1, 0), {"#": gold})
    b.set(sx - 2, G, sz + 3, "minecraft:candle[candles=4,lit=false]")
    b.set(sx + 2, G, sz + 3, "minecraft:candle[candles=4,lit=false]")
    b.chest(sx + 3, G, sz + 1, "south", f"{NS}:chests/lior_church")
    # front door, sun on the facade, bell tower
    b.air(c - 1, G, z2, c + 1, G + 4, z2)
    b.pixels(GLYPHS["sun"], (c - 4, G + 14, z2 + 1), (1, 0, 0), (0, -1, 0), {"#": gold})
    tx1, tz1 = x2 + 1, z2 - 6
    b.box(tx1, G - 1, tz1, tx1 + 5, G + 22, tz1 + 5, "minecraft:cut_sandstone", floor="minecraft:smooth_sandstone")
    for y in range(G + 17, G + 20):
        for (x, z) in ((tx1, tz1 + 2), (tx1, tz1 + 3), (tx1 + 5, tz1 + 2), (tx1 + 5, tz1 + 3),
                       (tx1 + 2, tz1), (tx1 + 3, tz1), (tx1 + 2, tz1 + 5), (tx1 + 3, tz1 + 5)):
            b.set(x, y, z, "minecraft:air")
    b.set(tx1 + 2, G + 20, tz1 + 2, "minecraft:bell[attachment=ceiling,facing=north]")
    b.dome(tx1 + 2.5, tz1 + 2.5, G + 22, 3, "minecraft:gold_block", inside=None, ry=3)
    b.air(tx1, G, tz1 + 3, tx1, G + 2, tz1 + 3)
    for y in range(G, G + 20):
        b.set(tx1 + 4, y, tz1 + 4, "minecraft:ladder[facing=north]")
    for (x, z) in ((5, 28), (W - 6, 28), (5, D - 3), (W - 6, D - 3)):
        tree(b, x, G, z, log="minecraft:jungle_log", leaves="minecraft:jungle_leaves", height=6, radius=2, seed=x + z)
    return b


def central_command():
    b = Build("central_command")
    W, D = 49, 35
    foundation(b, 0, 0, W - 1, D - 1)
    b.fill(2, G - 1, 24, W - 3, G - 1, D - 1, "minecraft:polished_andesite")
    wall = "minecraft:stone_bricks"
    trim = "minecraft:polished_diorite"
    x1, x2, z1, z2 = 3, W - 4, 3, 20
    H = 15
    b.box(x1, G - 1, z1, x2, G + H, z2, wall, floor="minecraft:polished_andesite", ceil="minecraft:smooth_stone")
    for y in (G + 4, G + 9):
        b.fill(x1 + 1, y, z1 + 1, x2 - 1, y, z2 - 1, "minecraft:spruce_planks")
        b.walls(x1, y, z1, x2, y, z2, trim)
    b.walls(x1, G + H - 1, z1, x2, G + H - 1, z2, trim)
    # rows of tall windows
    for x in range(x1 + 2, x2 - 1, 3):
        for base in (G + 1, G + 6, G + 11):
            b.fill(x, base, z1, x, base + 2, z1, "minecraft:glass_pane")
            b.fill(x, base, z2, x, base + 2, z2, "minecraft:glass_pane")
    for z in range(z1 + 3, z2 - 1, 3):
        for base in (G + 1, G + 6, G + 11):
            b.fill(x1, base, z, x1, base + 2, z, "minecraft:glass_pane")
            b.fill(x2, base, z, x2, base + 2, z, "minecraft:glass_pane")
    # central block with portico and clock tower
    c = W // 2
    b.fill(c - 6, G - 1, z2 + 1, c + 6, G - 1, z2 + 4, "minecraft:polished_andesite")
    b.fill(c - 6, G - 1, z2 + 5, c + 6, G - 1, z2 + 5, "minecraft:stone_brick_stairs[facing=south]")
    for x in range(c - 6, c + 7, 3):
        b.fill(x, G, z2 + 4, x, G + 9, z2 + 4, "minecraft:quartz_pillar[axis=y]")
    b.fill(c - 7, G + 10, z2 + 1, c + 7, G + 10, z2 + 5, "minecraft:smooth_stone")
    b.gable_roof(c - 7, z2 + 1, c + 7, z2 + 5, G + 11, "minecraft:stone_brick", axis="x", overhang=0,
                 gable="minecraft:stone_bricks")
    b.air(c - 1, G, z2, c + 1, G + 3, z2)
    tower = (c - 4, z1 + 4, c + 4, z1 + 12)
    b.box(tower[0], G + H, tower[1], tower[2], G + H + 9, tower[3], wall)
    b.fill(c - 1, G + H + 5, tower[3], c + 1, G + H + 7, tower[3], "minecraft:quartz_block")
    b.set(c, G + H + 6, tower[3], "minecraft:black_concrete")
    b.hip_roof(tower[0], tower[1], tower[2], tower[3], G + H + 10, "stone_brick", overhang=0, flare=False)
    b.fill(c, G + H + 15, (tower[1] + tower[3]) // 2, c, G + H + 19, (tower[1] + tower[3]) // 2,
           "minecraft:iron_bars")
    b.set(c, G + H + 18, (tower[1] + tower[3]) // 2 + 1, "minecraft:blue_wall_banner[facing=south]")
    # flat roof with parapet and corner flags
    b.walls(x1, G + H + 1, z1, x2, G + H + 1, z2, "minecraft:stone_brick_wall")
    for (x, z) in ((x1 + 2, z2), (x2 - 2, z2), (c - 8, z2), (c + 8, z2)):
        for y in (G + 12, G + 7):
            b.set(x, y, z + 1, "minecraft:blue_wall_banner[facing=south]")
    # interior: grand hall and the Fuhrer's office
    b.fill(c - 1, G - 1, z1 + 1, c + 1, G - 1, z2 - 1, "minecraft:red_terracotta")
    for i in range(5):
        for x in (c - 3, c + 3):
            b.set(x, G + i, z1 + 8 - i, "minecraft:stone_brick_stairs[facing=north]")
            b.air(x, G + 4, z1 + 8 - i, x, G + 4, z1 + 8 - i)
    b.set(c, G + 10, z1 + 2, "minecraft:dark_oak_stairs[facing=south]")
    b.fill(c - 2, G + 10, z1 + 4, c + 2, G + 10, z1 + 4, "minecraft:dark_oak_slab[type=top]")
    b.chest(c + 3, G + 10, z1 + 1, "south", f"{NS}:chests/central_command_office")
    b.fill(c - 4, G + 10, z1 + 6, c + 4, G + 10, z1 + 9, "minecraft:blue_carpet")
    for x in (x1 + 2, x2 - 2):
        b.chest(x, G, z1 + 1, "south", f"{NS}:chests/central_command")
        b.fill(x - 1, G, z2 - 1, x + 1, G + 2, z2 - 1, "minecraft:bookshelf")
    for x in range(x1 + 4, x2 - 3, 6):
        for y in (G + 3, G + 8, G + 13):
            b.set(x, y, (z1 + z2) // 2, "minecraft:lantern[hanging=true]")
    return b


def fort_briggs():
    b = Build("fort_briggs")
    W, D = 49, 28
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:snow_block")
    wall = "minecraft:stone_bricks"
    dark = "minecraft:deepslate_bricks"
    z1, z2 = 6, 16
    H = 24
    # the great wall
    for x in range(0, W):
        for z in range(z1, z2 + 1):
            for y in range(G - 1, G + H):
                b.set(x, y, z, dark if y < G + 4 or (x * 7 + y * 13 + z * 3) % 23 == 0 else wall)
    # rooms inside the wall
    for (y, h) in ((G, 4), (G + 6, 4), (G + 12, 4)):
        b.air(3, y, z1 + 2, W - 4, y + h - 1, z2 - 2)
        b.fill(3, y - 1, z1 + 2, W - 4, y - 1, z2 - 2, "minecraft:spruce_planks")
    # arrow slits and windows on the north (Drachma) face and lights on the south
    for x in range(4, W - 4, 4):
        for y in (G + 1, G + 7, G + 13):
            b.fill(x, y, z1, x, y + 1, z1, "minecraft:iron_bars")
            b.fill(x, y, z1 + 1, x, y + 1, z1 + 1, "minecraft:air")
    # gate tunnel
    c = W // 2
    b.air(c - 2, G, z1, c + 2, G + 4, z2)
    b.fill(c - 2, G + 4, z1, c + 2, G + 4, z1, "minecraft:iron_bars")
    b.fill(c - 3, G - 1, z1 - 4, c + 3, G - 1, z2 + 6, "minecraft:gravel")
    # towers at both ends
    for tx in (0, W - 9):
        b.box(tx, G - 1, z1 - 3, tx + 8, G + H + 8, z2 + 3, wall, floor="minecraft:spruce_planks")
        for y in range(G + 4, G + H + 6, 5):
            b.fill(tx + 1, y, z1 - 2, tx + 7, y, z2 + 2, "minecraft:spruce_planks")
            b.fill(tx + 4, y, z1 - 3, tx + 4, y + 1, z1 - 3, "minecraft:iron_bars")
        for y in range(G, G + H + 8):
            b.set(tx + 7, y, z2 + 2, "minecraft:ladder[facing=north]")
            if y > G and (y - G - 4) % 5 == 0:
                b.set(tx + 7, y, z2 + 2, "minecraft:ladder[facing=north]")
        for x in range(tx, tx + 9, 2):
            b.set(x, G + H + 9, z1 - 3, wall)
            b.set(x, G + H + 9, z2 + 3, wall)
        for z in range(z1 - 3, z2 + 4, 2):
            b.set(tx, G + H + 9, z, wall)
            b.set(tx + 8, G + H + 9, z, wall)
        b.fill(tx + 1, G + H + 8, z1 - 2, tx + 7, G + H + 8, z2 + 2, "minecraft:snow_block")
    # battlements, cannons and snow on the wall top
    for x in range(9, W - 9):
        b.set(x, G + H, z1, wall if x % 2 else "minecraft:air")
        b.set(x, G + H, z2, wall if x % 2 else "minecraft:air")
        for z in range(z1 + 1, z2):
            b.set(x, G + H, z, "minecraft:snow[layers=2]")
    for x in range(12, W - 12, 6):
        b.set(x, G + H, z1 + 1, "minecraft:dispenser[facing=north,triggered=false]")
        b.set(x, G + H, z1 + 2, "minecraft:blackstone")
        b.set(x, G + H + 1, z1 + 2, "minecraft:polished_blackstone_slab[type=bottom]")
    # armoury and barracks
    b.chest(5, G, z1 + 3, "south", f"{NS}:chests/fort_briggs_armory")
    b.chest(W - 6, G, z1 + 3, "south", f"{NS}:chests/fort_briggs_armory")
    b.chest(c + 5, G + 6, z1 + 3, "south", f"{NS}:chests/fort_briggs")
    for x in range(6, W - 6, 4):
        b.set(x, G + 12, z2 - 3, "minecraft:blue_bed[facing=north,part=foot]")
        b.set(x, G + 12, z2 - 4, "minecraft:blue_bed[facing=north,part=head]")
    for x in range(4, W - 4, 6):
        for y in (G + 3, G + 9, G + 15):
            b.set(x, y, (z1 + z2) // 2, "minecraft:lantern[hanging=true]")
    # stairs between floors inside the wall
    for k, y in enumerate((G, G + 6)):
        x0 = 6 + k * 20
        for i in range(6):
            b.set(x0 + i, y + i, z2 - 3, "minecraft:stone_brick_stairs[facing=east]")
            b.air(x0 + i, y + i + 1, z2 - 3, x0 + i, y + i + 3, z2 - 3)
    # snowy ground and spruce trees on the south side
    for (x, z, s) in ((4, 23, 1), (14, 25, 2), (36, 24, 3), (45, 22, 4)):
        tree(b, x, G, z, log="minecraft:spruce_log", leaves="minecraft:spruce_leaves", height=6, radius=2, seed=s)
    return b


def xerxes_ruins():
    b = Build("xerxes_ruins")
    W = 43
    c = W // 2
    foundation(b, 0, 0, W - 1, W - 1, top="minecraft:sand", under="minecraft:sandstone")
    b.disc(c, c, G - 1, 18, "minecraft:smooth_sandstone")
    # the great transmutation circle
    transmutation_circle(b, c, c, G - 1, 14, "minecraft:red_terracotta", inner="minecraft:red_sandstone")
    b.fill(c - 1, G - 1, c - 1, c + 1, G - 1, c + 1, "minecraft:redstone_block")
    b.set(c, G, c, "minecraft:chiseled_red_sandstone")
    b.chest(c, G + 1, c, "south", f"{NS}:chests/xerxes_ruins")
    # broken colonnade around the circle
    for k in range(16):
        t = 2 * math.pi * k / 16
        x = round(c + 17 * math.cos(t))
        z = round(c + 17 * math.sin(t))
        h = [9, 3, 7, 1, 8, 5, 2, 9, 4, 6, 1, 8, 3, 7, 2, 5][k]
        for y in range(G, G + h):
            b.set(x, y, z, "minecraft:cut_sandstone" if y < G + h - 1 else "minecraft:chiseled_sandstone")
        if h > 6 and k % 2 == 0:
            b.set(x, G + h, z, "minecraft:smooth_sandstone_slab[type=bottom]")
        if h < 4:   # fallen drum lying beside it
            dx, dz = round(math.cos(t + 1.2) * 2), round(math.sin(t + 1.2) * 2)
            b.fill(x + dx, G, z + dz, x + dx * 2, G, z + dz * 2, "minecraft:cut_sandstone")
    # the mural wall with the Flamel-like serpent and a gate arch
    b.fill(c - 9, G - 1, 1, c + 9, G + 10, 2, "minecraft:sandstone")
    for x in range(c - 9, c + 10):
        top = G + 10 - abs((x * 7) % 5 - 2) - (3 if x > c + 4 else 0)
        b.air(x, top, 1, x, G + 12, 2)
    b.pixels(GLYPHS["flamel"], (c - 4, G + 8, 3), (1, 0, 0), (0, -1, 0), {"#": "minecraft:red_terracotta"})
    b.air(c - 1, G, 1, c + 1, G + 2, 2)
    # collapsed buildings
    for (x1, z1, x2, z2, h) in ((2, 30, 9, 38, 5), (33, 31, 40, 40, 4), (33, 4, 40, 11, 6)):
        b.walls(x1, G, z1, x2, G + h, z2, "minecraft:sandstone")
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                cut = G + h - ((x * 5 + z * 3) % (h + 1))
                b.air(x, max(cut, G + 1), z, x, G + h, z)
        b.air(x1 + 2, G, z2, x1 + 3, G + 2, z2)
        b.fill(x1 + 1, G, z1 + 1, x2 - 1, G, z1 + 2, "minecraft:sand")
    # drifts of sand
    for (x, z, r) in ((8, 14, 3), (30, 34, 4), (14, 36, 2), (36, 18, 3)):
        b.disc(x, z, G, r, "minecraft:sand")
    return b


STRUCTURES = [
    dict(id="rockbell_automail", weight=3, name="Rockbell Automail", build=rockbell_automail,
         biomes=["minecraft:plains", "minecraft:sunflower_plains", "minecraft:flower_forest"]),
    dict(id="lior_church", name="Church of Leto, Lior", build=lior_church,
         biomes=["minecraft:desert"]),
    dict(id="central_command", name="Central Command", build=central_command,
         biomes=["minecraft:plains", "minecraft:sunflower_plains", "minecraft:savanna"], guardian="wrath"),
    dict(id="fort_briggs", name="Fort Briggs", build=fort_briggs,
         biomes=["minecraft:snowy_plains", "minecraft:snowy_taiga", "minecraft:ice_spikes"]),
    dict(id="xerxes_ruins", name="Ruins of Xerxes", build=xerxes_ruins,
         biomes=["minecraft:desert", "minecraft:badlands"], guardian="father"),
]

LOOT = {
    "rockbell_automail": [
        ("minecraft:iron_ingot", 15, 2, 6), ("minecraft:iron_nugget", 12, 4, 12), ("minecraft:copper_ingot", 10, 2, 6),
        ("fma:automail_arm", 4), ("fma:automail_legs", 3), ("fma:automail_feet", 3), ("fma:automail_arm_blade", 2),
        ("fma:rush_valley_automail_arm", 1), ("minecraft:redstone", 8, 2, 6),
    ],
    "rockbell_home": [
        ("minecraft:pumpkin_pie", 12, 1, 3), ("minecraft:bread", 12, 1, 4),
        ("minecraft:milk_bucket", 4), ("minecraft:emerald", 6, 1, 3), ("fma:automail_spade_arm", 2),
    ],
    "lior_church": [
        ("minecraft:gold_ingot", 12, 2, 6), ("minecraft:candle", 10, 1, 4), ("fma:red_stone", 4, 1, 2),
        ("fma:sun_disc_of_leto", 2), ("fma:tenet_of_faith", 2), ("minecraft:emerald", 8, 1, 4),
        ("minecraft:golden_apple", 2),
    ],
    "central_command": [
        ("minecraft:paper", 12, 2, 6), ("minecraft:iron_ingot", 10, 2, 5), ("fma:state_military_jacket", 3),
        ("fma:state_military_trousers", 3), ("fma:state_military_cap", 3), ("fma:state_military_boots", 3),
        ("fma:ignition_gloves", 1), ("minecraft:experience_bottle", 6, 1, 4),
    ],
    "central_command_office": [
        ("fma:fuhrer_sabre", 3), ("fma:philosophers_stone", 1), ("fma:red_stone", 4, 1, 3),
        ("minecraft:diamond", 6, 1, 3), ("minecraft:gold_ingot", 10, 2, 6), ("minecraft:experience_bottle", 8, 2, 6),
    ],
    "fort_briggs_armory": [
        ("minecraft:iron_ingot", 12, 2, 6), ("minecraft:arrow", 10, 4, 16), ("minecraft:crossbow", 4),
        ("fma:briggs_automail_arm", 2), ("fma:briggs_automail_legs", 2), ("fma:briggs_automail_feet", 2),
        ("fma:northern_wall_greatcoat", 2), ("fma:northern_wall_cap", 3), ("minecraft:tnt", 3, 1, 3),
    ],
    "fort_briggs": [
        ("minecraft:cooked_beef", 12, 2, 6), ("minecraft:bread", 10, 2, 6), ("fma:northern_wall_trousers", 3),
        ("fma:northern_wall_boots", 3), ("fma:armstrong_gauntlets", 1), ("minecraft:emerald", 6, 1, 3),
    ],
    "xerxes_ruins": [
        ("fma:red_stone", 8, 1, 3), ("fma:philosophers_stone", 2), ("fma:gate_shard", 3), ("fma:truths_grin", 1),
        ("minecraft:gold_ingot", 10, 2, 6), ("minecraft:diamond", 4, 1, 3), ("minecraft:experience_bottle", 8, 2, 6),
    ],
}
