"""Code Geass landmarks.

References (Code Geass wiki, codegeass.fandom.com):
  Ashford Academy   - large, extravagant Britannian private academy with its
                      own chapel; Lelouch and Nunnally live in the Student
                      Council clubhouse on campus.
  Shinjuku Ghetto   - bombed-out district bordering the Tokyo Settlement,
                      rebuilt only with temporary shacks.
  Viceroy's Palace  - Area 11's Government Bureau at the centre of the Tokyo
                      Settlement, built by Clovis, with rooftop gardens and a
                      throne room like the Emperor's.
  Thought Elevator  - an enormous vertical gateway pouring light, inside the
                      ruins of an unknown civilisation on Kamine Island.
  Geass Order       - the secret order that studies Geass, hidden in a
                      large underground city.
"""
import math

from core import Build
from parts import foundation, line, ring, tree

G = 3
NS = "codegeass"

# Geass sigil: a bird with spread wings
SIGIL = [
    "#.......#",
    "##.....##",
    ".##...##.",
    "..##.##..",
    "...###...",
    "..#####..",
    ".#..#..#.",
    "....#....",
    "...#.#...",
]
GEASS_RED = "minecraft:red_concrete"


def ashford_academy():
    b = Build("ashford_academy")
    W, D = 49, 45
    foundation(b, 0, 0, W - 1, D - 1)
    wall, trim, roof = "minecraft:white_concrete", "minecraft:smooth_quartz", "deepslate_tile"
    c = W // 2
    # front lawn, paths and fountain
    b.fill(c - 2, G - 1, 20, c + 2, G - 1, D - 1, "minecraft:smooth_stone")
    b.fill(4, G - 1, 30, W - 5, G - 1, 32, "minecraft:smooth_stone")
    b.disc(c, 36, G - 1, 3, "minecraft:smooth_quartz")
    b.disc(c, 36, G, 3, "minecraft:quartz_slab[type=bottom]", ring=True)
    b.disc(c, 36, G, 2, "minecraft:water")
    b.set(c, G, 36, "minecraft:quartz_pillar[axis=y]")
    b.set(c, G + 1, 36, "minecraft:water")
    # main school building: three storeys, two wings
    x1, x2, z1, z2 = 5, W - 6, 4, 18
    b.box(x1, G - 1, z1, x2, G + 12, z2, wall, floor="minecraft:oak_planks", ceil="minecraft:smooth_stone")
    for y in (G + 4, G + 8):
        b.fill(x1 + 1, y, z1 + 1, x2 - 1, y, z2 - 1, "minecraft:oak_planks")
        b.walls(x1, y, z1, x2, y, z2, trim)
    for x in range(x1 + 2, x2 - 1, 3):
        for y in (G + 1, G + 5, G + 9):
            b.fill(x, y, z1, x, y + 1, z1, "minecraft:glass_pane")
            b.fill(x, y, z2, x, y + 1, z2, "minecraft:glass_pane")
    b.gable_roof(x1, z1, x2, z2, G + 13, roof, axis="x", gable=wall)
    # clock tower over the entrance
    b.box(c - 3, G - 1, z2 - 3, c + 3, G + 22, z2 + 3, wall, floor="minecraft:oak_planks")
    b.disc(c, z2 + 4, G + 16, 2, "minecraft:white_concrete")
    b.disc(c, z2 + 4, G + 16, 1, "minecraft:light_gray_concrete")
    for y in range(G + 15, G + 18):
        b.set(c, y, z2 + 4, "minecraft:black_concrete")
    b.set(c + 1, G + 16, z2 + 4, "minecraft:black_concrete")
    b.hip_roof(c - 3, z2 - 3, c + 3, z2 + 3, G + 23, roof, overhang=1, flare=False)
    b.set(c, G + 27, z2, "minecraft:lightning_rod[facing=up]")
    b.air(c - 1, G, z2 + 3, c + 1, G + 3, z2 + 3)
    b.air(c - 1, G, z2, c + 1, G + 3, z2)
    for y in range(G, G + 12):
        b.set(c + 2, y, z2 - 2, "minecraft:ladder[facing=west]")
    # classrooms
    for x in range(x1 + 2, x2 - 1, 4):
        if abs(x - c) < 4:
            continue
        for y in (G, G + 5):
            b.set(x, y, z1 + 3, "minecraft:birch_stairs[facing=north]")
            b.set(x, y, z1 + 6, "minecraft:birch_stairs[facing=north]")
    b.chest(x1 + 1, G, z1 + 1, "south", f"{NS}:chests/ashford_academy")
    b.chest(x2 - 1, G + 5, z1 + 1, "south", f"{NS}:chests/ashford_academy")
    for i in range(4):
        b.set(x1 + 2 + i, G + i, z2 - 2, "minecraft:oak_stairs[facing=east]")
        b.air(x1 + 2 + i, G + 4, z2 - 2, x1 + 2 + i, G + 4, z2 - 2)
    # Student Council clubhouse to the west
    hx1, hx2, hz1, hz2 = 3, 15, 24, 34
    b.box(hx1, G - 1, hz1, hx2, G + 7, hz2, "minecraft:white_terracotta", floor="minecraft:dark_oak_planks",
          ceil="minecraft:dark_oak_planks")
    b.fill(hx1 + 1, G + 4, hz1 + 1, hx2 - 1, G + 4, hz2 - 1, "minecraft:dark_oak_planks")
    for x in range(hx1 + 2, hx2 - 1, 3):
        for y in (G + 1, G + 5):
            b.fill(x, y, hz2, x, y + 1, hz2, "minecraft:glass_pane")
    b.gable_roof(hx1, hz1, hx2, hz2, G + 8, "minecraft:dark_oak", axis="x", gable="minecraft:white_terracotta")
    b.air(9, G, hz2, 9, G + 2, hz2)
    b.fill(5, G, 27, 12, G, 27, "minecraft:dark_oak_slab[type=top]")
    b.chest(4, G, 25, "south", f"{NS}:chests/student_council")
    b.set(6, G + 5, 25, "minecraft:purple_bed[facing=north,part=head]")
    b.set(6, G + 5, 26, "minecraft:purple_bed[facing=north,part=foot]")
    b.chest(8, G + 5, 25, "south", f"{NS}:chests/lelouch_room")
    for i in range(4):
        b.set(hx2 - 1, G + i, hz2 - 2 - i, "minecraft:dark_oak_stairs[facing=north]")
        b.air(hx2 - 1, G + 4, hz2 - 2 - i, hx2 - 1, G + 4, hz2 - 2 - i)
    # chapel to the east
    cx1, cx2, cz1, cz2 = 35, 44, 24, 38
    b.box(cx1, G - 1, cz1, cx2, G + 8, cz2, "minecraft:smooth_sandstone", floor="minecraft:polished_andesite")
    b.gable_roof(cx1, cz1, cx2, cz2, G + 9, roof, axis="z", gable="minecraft:smooth_sandstone")
    for z in range(cz1 + 2, cz2 - 1, 3):
        b.fill(cx1, G + 2, z, cx1, G + 6, z, "minecraft:blue_stained_glass_pane")
        b.fill(cx2, G + 2, z, cx2, G + 6, z, "minecraft:red_stained_glass_pane")
    b.box(cx1 + 3, G + 8, cz2 - 3, cx2 - 3, G + 16, cz2, "minecraft:smooth_sandstone")
    b.cone((cx1 + cx2) / 2, cz2 - 1.5, G + 17, 3, 6, "minecraft:deepslate_tiles")
    b.set((cx1 + cx2) // 2, G + 15, cz2 - 1, "minecraft:bell[attachment=ceiling,facing=south]")
    b.air(39, G, cz1, 40, G + 3, cz1)
    for z in range(cz1 + 3, cz2 - 3, 2):
        for x in (cx1 + 2, cx2 - 2):
            b.set(x, G, z, "minecraft:spruce_stairs[facing=north]")
    for (x, z, s) in ((2, 40, 1), (20, 41, 2), (30, 41, 3), (46, 42, 4), (46, 21, 5), (2, 20, 6)):
        tree(b, x, G, z, height=5, seed=s)
    return b


def shinjuku_ghetto():
    b = Build("shinjuku_ghetto")
    W, D = 47, 45
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:gravel", under="minecraft:stone")
    concrete = ["minecraft:light_gray_concrete", "minecraft:gray_concrete", "minecraft:cracked_stone_bricks",
                "minecraft:andesite"]
    # cracked road grid
    b.fill(0, G - 1, 20, W - 1, G - 1, 24, "minecraft:gray_concrete_powder")
    b.fill(21, G - 1, 0, 25, G - 1, D - 1, "minecraft:gray_concrete_powder")
    # ruined high-rises: hollow shells with broken tops
    for i, (x1, z1, w, d, h) in enumerate(((2, 2, 14, 12, 26), (30, 3, 13, 12, 20), (3, 28, 12, 13, 16),
                                           (30, 28, 12, 12, 30))):
        x2, z2 = x1 + w - 1, z1 + d - 1
        mat = concrete[i % 2]
        b.box(x1, G - 1, z1, x2, G + h, z2, mat, floor="minecraft:gray_concrete")
        for y in range(G + 3, G + h, 4):
            b.fill(x1 + 1, y, z1 + 1, x2 - 1, y, z2 - 1, "minecraft:gray_concrete")
            for x in range(x1 + 1, x2, 2):
                b.set(x, y - 2, z1, "minecraft:air")
                b.set(x, y - 2, z2, "minecraft:air")
                b.set(x, y - 1, z1, "minecraft:air")
                b.set(x, y - 1, z2, "minecraft:air")
        # blast damage: bite out a jagged chunk from the top corner
        cx, cz = (x2, z2) if i % 2 == 0 else (x1, z1)
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                dist = math.hypot(x - cx, z - cz)
                cut = G + h - int(max(0, (9 - dist)) * 2.2) - ((x * 7 + z * 3) % 3)
                if cut <= G + h:
                    b.air(x, max(cut, G + 2), z, x, G + h, z)
        b.air((x1 + x2) // 2, G, z2, (x1 + x2) // 2 + 1, G + 2, z2)
    # rubble heaps
    for (x, z, r) in ((19, 12, 3), (27, 18, 2), (18, 30, 3), (26, 38, 2), (12, 22, 2)):
        for dy in range(r):
            b.disc(x, z, G + dy, r - dy, concrete[(x + dy) % 4])
    # makeshift shacks of scrap
    for (x, z) in ((17, 2), (26, 8), (17, 36), (26, 30)):
        b.box(x, G - 1, z, x + 4, G + 3, z + 4, "minecraft:spruce_planks", floor="minecraft:dirt")
        b.fill(x - 1, G + 4, z - 1, x + 5, G + 4, z + 5, "minecraft:iron_trapdoor[facing=north,half=bottom,open=false]")
        b.air(x + 2, G, z + 4, x + 2, G + 1, z + 4)
        b.barrel(x + 1, G, z + 1, f"{NS}:chests/shinjuku_ghetto")
    # wrecked Knightmare (Sutherland) lying in the street
    k = "minecraft:purple_terracotta"
    b.fill(8, G, 22, 13, G + 1, 23, k)                 # torso
    b.fill(14, G, 22, 15, G + 1, 23, "minecraft:gray_terracotta")   # head
    b.set(16, G + 1, 22, "minecraft:red_stained_glass")             # factsphere
    b.fill(3, G, 21, 7, G, 21, k)                       # legs
    b.fill(3, G, 24, 7, G, 24, k)
    b.fill(9, G, 25, 12, G, 25, "minecraft:gray_terracotta")       # arm
    b.fill(10, G, 26, 10, G, 28, "minecraft:iron_block")            # assault rifle
    b.set(11, G + 2, 22, "minecraft:campfire[lit=true,signal_fire=false,facing=north]")
    b.chest(12, G + 2, 23, "north", f"{NS}:chests/knightmare_wreck")
    # Britannian purge squads still sweep the ruins
    b.spawner(23, G, 12, f"{NS}:britannian_soldier", count=2, max_nearby=4)
    b.spawner(23, G, 34, f"{NS}:britannian_soldier", count=2, max_nearby=4)
    return b


def viceroys_palace():
    b = Build("viceroys_palace")
    W, D = 45, 45
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:smooth_stone", under="minecraft:stone")
    c = W // 2
    white, gold, purple = "minecraft:white_concrete", "minecraft:gold_block", "minecraft:purple_concrete"
    # the Settlement plates the palace stands on
    for x in range(0, W, 8):
        b.fill(x, G - 1, 0, x, G - 1, D - 1, "minecraft:light_gray_concrete")
    for z in range(0, D, 8):
        b.fill(0, G - 1, z, W - 1, G - 1, z, "minecraft:light_gray_concrete")
    # podium
    b.fill(6, G - 1, 6, W - 7, G + 5, D - 7, "minecraft:smooth_quartz")
    b.air(7, G, 7, W - 8, G + 4, D - 8)
    for x in range(7, W - 7, 3):
        b.fill(x, G, D - 7, x + 1, G + 3, D - 7, "minecraft:light_blue_stained_glass")
    b.air(c - 2, G, D - 7, c + 2, G + 3, D - 7)
    for i in range(6):
        b.fill(c - 3, G - 1 + i, D - 1 - i, c + 3, G - 1 + i, D - 1 - i, "minecraft:quartz_stairs[facing=south]")
    # rooftop garden
    b.fill(7, G + 6, 7, W - 8, G + 6, D - 8, "minecraft:grass_block")
    for (x, z, s) in ((10, 10, 1), (34, 10, 2), (10, 34, 3), (34, 34, 4)):
        tree(b, x, G + 7, z, log="minecraft:birch_log", leaves="minecraft:birch_leaves", height=4, seed=s)
    for x in range(8, W - 8, 2):
        b.set(x, G + 7, 8, "minecraft:white_tulip")
        b.set(x, G + 7, D - 9, "minecraft:white_tulip")
    # the tower: stepped white blocks with gold trim
    r = 7
    y = G + 6
    for step, h in enumerate((12, 10, 8)):
        rr = r - step * 2
        b.box(c - rr, y, c - rr, c + rr, y + h, c + rr, white, floor="minecraft:polished_diorite")
        b.walls(c - rr, y + h, c - rr, c + rr, y + h, c + rr, gold)
        for x in range(c - rr + 1, c + rr, 2):
            for yy in range(y + 2, y + h - 1, 3):
                b.set(x, yy, c + rr, "minecraft:light_blue_stained_glass_pane")
                b.set(x, yy, c - rr, "minecraft:light_blue_stained_glass_pane")
        for z in range(c - rr + 1, c + rr, 2):
            for yy in range(y + 2, y + h - 1, 3):
                b.set(c + rr, yy, z, "minecraft:light_blue_stained_glass_pane")
                b.set(c - rr, yy, z, "minecraft:light_blue_stained_glass_pane")
        y += h
    b.cone(c, c, y + 1, 2, 6, "minecraft:gold_block")
    b.air(c - 1, G + 7, c + r, c + 1, G + 9, c + r)
    # Britannian banners
    for x in (c - 5, c + 5):
        for yy in (G + 16, G + 10):
            b.set(x, yy, c + r + 1, "minecraft:purple_wall_banner[facing=south]")
    # throne room on the ground floor of the tower
    b.fill(c - 1, G + 6, c - r + 1, c + 1, G + 6, c + r - 1, "minecraft:red_carpet")
    b.fill(c - 2, G + 7, c - r + 1, c + 2, G + 7, c - r + 2, purple)
    b.set(c, G + 8, c - r + 1, "minecraft:quartz_stairs[facing=south]")
    b.fill(c - 1, G + 9, c - r + 1, c + 1, G + 11, c - r + 1, gold)
    b.chest(c - 4, G + 7, c - r + 1, "south", f"{NS}:chests/viceroys_palace")
    b.chest(c + 4, G + 7, c - r + 1, "south", f"{NS}:chests/viceroys_palace")
    # hangar under the podium
    b.chest(8, G, 8, "south", f"{NS}:chests/palace_hangar")
    b.spawner(W - 9, G, 8, f"{NS}:purist_officer", count=1, max_nearby=3)
    for x in range(10, W - 10, 6):
        b.fill(x, G, 12, x + 2, G + 3, 14, "minecraft:purple_terracotta")
        b.set(x + 1, G + 3, 15, "minecraft:red_stained_glass")
    for y in range(G + 6, G + 7):
        b.air(c, y, D - 9, c, y, D - 9)
    for yy in range(G, G + 7):
        b.set(c + 3, yy, D - 9, "minecraft:ladder[facing=north]")
    b.air(c + 3, G + 5, D - 9, c + 3, G + 6, D - 9)
    return b


def thought_elevator():
    b = Build("thought_elevator")
    W, D = 33, 31
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:stone", under="minecraft:stone")
    c = W // 2
    old = ["minecraft:mossy_stone_bricks", "minecraft:cracked_stone_bricks", "minecraft:stone_bricks",
           "minecraft:chiseled_stone_bricks"]
    # the ruin: a cliff-backed courtyard of ancient stone
    b.fill(0, G - 1, 0, W - 1, G + 22, 5, "minecraft:stone")
    for x in range(W):
        top = G + 22 - abs(x - c) // 2 - (x * 5 % 3)
        b.air(x, top, 0, x, G + 24, 5)
    b.fill(2, G - 1, 6, W - 3, G - 1, D - 3, "minecraft:stone_bricks")
    for (x, z) in ((2, 6), (W - 3, 6), (2, D - 3), (W - 3, D - 3)):
        for y in range(G, G + 4 + (x + z) % 5):
            b.set(x, y, z, old[(x + y) % 4])
    for x in range(4, W - 4, 4):
        for z in (10, 18):
            for y in range(G, G + 8 - (x % 3) * 2):
                b.set(x, y, z, "minecraft:polished_andesite" if y % 3 else "minecraft:chiseled_stone_bricks")
    # the gateway: a vast frame cut into the cliff, Geass sigil above it, light streaming out
    b.fill(c - 7, G, 5, c + 7, G + 18, 6, "minecraft:polished_deepslate")
    b.fill(c - 5, G, 5, c + 5, G + 14, 6, "minecraft:white_stained_glass")
    b.fill(c - 5, G, 4, c + 5, G + 14, 4, "minecraft:sea_lantern")
    b.pixels(SIGIL, (c - 4, G + 13, 7), (1, 0, 0), (0, -1, 0), {"#": GEASS_RED})
    for k in range(c - 6, c + 7, 4):
        b.set(k, G + 16, 7, "minecraft:end_rod[facing=south]")
    # stair up to the gate and lines carved in the floor
    for i in range(3):
        b.fill(c - 6, G - 1 + i, 9 - i, c + 6, G - 1 + i, 9 - i, "minecraft:polished_deepslate_stairs[facing=south]")
        b.fill(c - 6, G - 1, 9 - i, c + 6, G - 2 + i, 9 - i, "minecraft:polished_deepslate")
    line(b, c, 10, c, D - 3, G - 1, "minecraft:chiseled_polished_blackstone")
    ring(b, c, 20, G - 1, 5, "minecraft:chiseled_polished_blackstone")
    b.chest(c - 6, G + 2, 7, "south", f"{NS}:chests/thought_elevator")
    for (x, z) in ((c - 3, 20), (c + 3, 20)):
        b.set(x, G, z, "minecraft:soul_lantern[hanging=false]")
    return b


def geass_order():
    b = Build("geass_order")
    UG = 14
    Gs = G + UG
    W, D = 39, 39
    c = W // 2
    b.fill(0, 0, 0, W - 1, Gs - 2, D - 1, "minecraft:sandstone")
    b.fill(0, Gs - 1, 0, W - 1, Gs - 1, D - 1, "minecraft:sand")
    # surface: a small walled shrine hiding the way down
    b.fill(c - 6, Gs - 1, c - 6, c + 6, Gs - 1, c + 6, "minecraft:cut_red_sandstone")
    b.walls(c - 6, Gs, c - 6, c + 6, Gs + 2, c + 6, "minecraft:red_sandstone_wall")
    b.air(c - 1, Gs, c + 6, c + 1, Gs + 2, c + 6)
    b.pixels(SIGIL, (c - 4, Gs - 1, c - 4), (1, 0, 0), (0, 0, 1), {"#": GEASS_RED})
    for (x, z) in ((c - 6, c - 6), (c + 6, c - 6), (c - 6, c + 6), (c + 6, c + 6)):
        b.fill(x, Gs, z, x, Gs + 5, z, "minecraft:chiseled_red_sandstone")
        b.set(x, Gs + 6, z, "minecraft:red_candle[candles=1,lit=false]")
    # shaft with a spiral stair
    b.air(c - 2, G, c - 2, c + 2, Gs - 1, c + 2)
    for y in range(G, Gs):
        a = (y - G) * (math.pi / 2)
        x = c + round(2 * math.cos(a))
        z = c + round(2 * math.sin(a))
        b.set(x, y, z, "minecraft:red_sandstone_slab[type=top]")
    for y in range(G, Gs):
        b.set(c, y, c, "minecraft:red_sandstone")
    # the hidden city: a great hall with arcades, the sigil inlaid in the floor
    b.box(2, G - 1, 2, W - 3, G + 9, D - 3, "minecraft:smooth_sandstone", floor="minecraft:smooth_quartz",
          ceil="minecraft:smooth_sandstone")
    b.air(c - 2, G, c - 2, c + 2, G + 9, c + 2)
    for y in range(G, G + 10):
        b.set(c, y, c, "minecraft:red_sandstone")
    for x in range(5, W - 4, 5):
        for z in (6, D - 7):
            b.fill(x, G, z, x, G + 8, z, "minecraft:quartz_pillar[axis=y]")
    for k in range(3):
        b.pixels([r for r in SIGIL], (6 + k * 10, G - 1, 26), (1, 0, 0), (0, 0, 1), {"#": GEASS_RED})
    # V.V.'s throne and the archives
    b.fill(c - 2, G, 3, c + 2, G, 4, "minecraft:polished_blackstone")
    b.set(c, G + 1, 3, "minecraft:polished_blackstone_stairs[facing=south]")
    b.fill(c - 1, G + 2, 3, c + 1, G + 4, 3, GEASS_RED)
    for z in range(8, D - 8, 3):
        b.fill(3, G, z, 3, G + 2, z + 1, "minecraft:bookshelf")
        b.fill(W - 4, G, z, W - 4, G + 2, z + 1, "minecraft:bookshelf")
    b.chest(c - 4, G, 3, "south", f"{NS}:chests/geass_order")
    b.chest(c + 4, G, 3, "south", f"{NS}:chests/geass_order")
    b.spawner(8, G, c, f"{NS}:geass_order_child", count=2, max_nearby=4)
    b.spawner(W - 9, G, c, f"{NS}:geass_order_child", count=2, max_nearby=4)
    for (x, z) in ((8, 12), (W - 9, 12), (8, D - 12), (W - 9, D - 12)):
        b.set(x, G + 8, z, "minecraft:lantern[hanging=true]")
    return b


STRUCTURES = [
    dict(id="ashford_academy", weight=1, name="Ashford Academy", build=ashford_academy, guardian="mao",
         biomes=["minecraft:plains", "minecraft:sunflower_plains", "minecraft:forest", "minecraft:flower_forest"]),
    dict(id="shinjuku_ghetto", name="Shinjuku Ghetto", build=shinjuku_ghetto,
         spawn_overrides={"monster": [(f"{NS}:britannian_soldier", 8, 1, 3), (f"{NS}:jlf_soldier", 4, 1, 2)]},
         biomes=["minecraft:plains", "minecraft:savanna", "minecraft:sunflower_plains"]),
    dict(id="viceroys_palace", weight=1, name="Viceroy's Palace", build=viceroys_palace, guardian="cornelia",
         biomes=["minecraft:plains", "minecraft:sunflower_plains", "minecraft:savanna"]),
    dict(id="thought_elevator", name="Thought Elevator, Kamine Island", build=thought_elevator, guardian="charles",
         biomes=["minecraft:beach", "minecraft:stony_shore", "minecraft:taiga"]),
    dict(id="geass_order", name="Geass Order", build=geass_order, sink=G + 14, guardian="vv",
         biomes=["minecraft:desert", "minecraft:badlands"]),
]

LOOT = {
    "ashford_academy": [
        ("minecraft:paper", 12, 2, 6), ("minecraft:book", 10, 1, 3), ("minecraft:cake", 3),
        ("minecraft:cookie", 10, 2, 6), ("minecraft:emerald", 6, 1, 3), ("minecraft:experience_bottle", 6, 1, 3),
    ],
    "student_council": [
        (f"{NS}:sakuradite", 4, 1, 2), 
        ("minecraft:cake", 4), ("minecraft:paper", 10, 2, 6), ("minecraft:name_tag", 3),
        ("minecraft:golden_apple", 3), ("minecraft:emerald", 8, 1, 4),
    ],
    "lelouch_room": [
        (f"{NS}:zero_mask", 2), (f"{NS}:zero_cape", 2), (f"{NS}:zero_pistol", 3), 
        ("minecraft:book", 10, 1, 3), ("minecraft:ender_pearl", 6, 1, 2), ("minecraft:diamond", 3, 1, 2),
        ("minecraft:experience_bottle", 8, 1, 4), ("minecraft:bread", 10, 2, 5),
    ],
    "shinjuku_ghetto": [
        (f"{NS}:combat_knife", 4), (f"{NS}:black_knights_rifle", 2), (f"{NS}:energy_filler", 4, 1, 2), 
        ("minecraft:iron_nugget", 12, 3, 9), ("minecraft:bread", 10, 1, 3), ("minecraft:rotten_flesh", 8, 1, 4),
        ("minecraft:copper_ingot", 8, 1, 4), ("minecraft:gunpowder", 6, 1, 3),
    ],
    "knightmare_wreck": [
        (f"{NS}:sakuradite", 10, 1, 4), (f"{NS}:energy_filler", 10, 1, 3), (f"{NS}:britannian_army_key", 2), 
        ("minecraft:iron_ingot", 14, 2, 6), ("minecraft:redstone", 10, 2, 8), ("minecraft:gunpowder", 8, 2, 5),
        ("minecraft:tnt", 3, 1, 2), ("minecraft:diamond", 2, 1, 1),
    ],
    "viceroys_palace": [
        (f"{NS}:officer_pistol", 4), (f"{NS}:officer_sabre", 3), (f"{NS}:britannian_helmet", 3), (f"{NS}:sakuradite", 6, 1, 3), 
        ("minecraft:gold_ingot", 14, 2, 8), ("minecraft:diamond", 6, 1, 3), ("minecraft:emerald", 10, 2, 6),
        ("minecraft:golden_apple", 4), ("minecraft:experience_bottle", 8, 2, 6),
    ],
    "palace_hangar": [
        (f"{NS}:energy_filler", 12, 1, 4), (f"{NS}:sakuradite", 8, 1, 4), (f"{NS}:britannian_rifle", 4), (f"{NS}:britannian_army_key", 3), (f"{NS}:lancelot_key", 1), 
        ("minecraft:iron_ingot", 14, 2, 8), ("minecraft:redstone_block", 6, 1, 2), ("minecraft:gunpowder", 10, 2, 6),
        ("minecraft:firework_rocket", 6, 2, 6),
    ],
    "thought_elevator": [
        (f"{NS}:sakuradite", 8, 2, 5), (f"{NS}:emperor_crown", 1), 
        ("minecraft:ender_pearl", 10, 1, 3), ("minecraft:amethyst_shard", 10, 2, 6), ("minecraft:ender_eye", 4, 1, 2),
        ("minecraft:diamond", 4, 1, 2), ("minecraft:experience_bottle", 10, 2, 6),
    ],
    "geass_order": [
        (f"{NS}:rolo_knife", 3), (f"{NS}:witch_straitjacket", 2), (f"{NS}:gefjun_disturber", 2), 
        ("minecraft:book", 10, 1, 4), ("minecraft:redstone", 10, 2, 8), ("minecraft:ender_eye", 4, 1, 2),
        ("minecraft:totem_of_undying", 1), ("minecraft:diamond", 4, 1, 3), ("minecraft:experience_bottle", 10, 2, 6),
    ],
}
