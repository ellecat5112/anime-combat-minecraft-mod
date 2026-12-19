"""One Piece landmarks.

References (One Piece wiki, onepiece.fandom.com):
  Thousand Sunny      - Franky's brig of Adam Wood: a lawn on deck with a swing,
                        an observation tower crow's nest, a lion figurehead with
                        a sun-like mane (Gaon Cannon in its mouth), seven cannons
                        a side and the Coup de Burst astern.
  Baratie             - oval, round-bottomed sea restaurant with a fish figurehead,
                        cannons along the sides, restaurant, kitchen and crew decks.
  Marineford          - crescent island of brick and steel with cannons on the
                        edges; the Marine Headquarters is a tall Japanese-style
                        palace with a small building and flag on each corner.
  Arlong Park         - fish-man fortress on the coast, modelled on Sabaody Park,
                        an outer pool open to the sea behind steel gates, an east
                        gate, a weapon room and Nami's map room upstairs.
  Alubarna Palace     - royal palace of Arabasta on a plateau by an oasis: domes,
                        towers, long flights of stairs and a rooftop garden.
  Tower of Justice    - Enies Lobby's courthouse and CP9 tower, an island where
                        night never falls, reached across a bridge.
  Shandora            - ancient city of gold on Upper Yard, the Golden Bell and
                        the Great Belfry raised by the Giant Jack beanstalk.
  Onigashima          - Kaido's skull-shaped island fortress, reached through the
                        front gate from the sea.
"""
import math

from core import Build
from parts import foundation, humanoid_statue, ring, tree

G = 3
NS = "onepiece"   # the One Piece pack's namespace

# Straw Hat Jolly Roger, drawn on the sails
JOLLY = [
    "...yyyyy...",
    "..yyyyyyy..",
    ".rrrrrrrrr.",
    "..#######..",
    "..#.###.#..",
    "..#######..",
    "...#####...",
    "#..#.#.#..#",
    ".##.....##.",
    "...##.##...",
    ".##.....##.",
    "#.........#",
]
# Marine gull emblem
GULL = [
    "..#####..",
    ".#.....#.",
    "#..#.#..#",
    "#.#####.#",
    "#..###..#",
    ".#.....#.",
    "..#####..",
]
OCEAN = ["minecraft:ocean", "minecraft:deep_ocean", "minecraft:lukewarm_ocean", "minecraft:deep_lukewarm_ocean",
         "minecraft:warm_ocean"]


def hull(b, L, beam, depth, x0, z0, wood, rim, bow_taper=0.45, stern_taper=0.15, keel=None):
    """A round-bottomed hull along +x. Returns the half-width at deck for each x."""
    cz = z0 + beam / 2.0 - 0.5
    widths = {}
    for i in range(L):
        t = i / (L - 1)
        if t > 1 - bow_taper:
            f = math.cos((t - (1 - bow_taper)) / bow_taper * math.pi / 2)
        elif t < stern_taper:
            f = 0.75 + 0.25 * math.sin(t / stern_taper * math.pi / 2)
        else:
            f = 1.0
        hw = max(0.6, beam / 2.0 * f)
        widths[x0 + i] = hw
        for y in range(depth + 1):
            k = y / depth
            w = hw * math.sqrt(max(0.0, 1 - (1 - k) ** 2 * 0.85))
            for z in range(int(cz - w - 1), int(cz + w + 2)):
                d = abs(z - cz)
                if d <= w + 0.2:
                    outer = d > w - 1.0 or y == 0
                    b.set(x0 + i, y, z, (rim if y == depth else wood) if outer else "minecraft:air")
        b.set(x0 + i, 0, int(round(cz)), keel or wood)
    return cz, widths


def deck(b, x0, x1, y, cz, widths, s):
    for x in range(x0, x1 + 1):
        w = widths.get(x, 0) - 1
        for z in range(int(cz - w), int(cz + w) + 1):
            b.set(x, y, z, s)


def mast(b, x, cz, y0, h, sail_w, sail_h, sail="minecraft:white_wool", art=None):
    cz = int(round(cz))
    b.fill(x, y0, cz, x, y0 + h, cz, "minecraft:stripped_spruce_log[axis=y]")
    top = y0 + h - 2
    b.fill(x, top, cz - sail_w // 2 - 1, x, top, cz + sail_w // 2 + 1, "minecraft:spruce_fence")
    b.fill(x + 1, top - sail_h, cz - sail_w // 2, x + 1, top - 1, cz + sail_w // 2, sail)
    if art:
        rows = art
        b.pixels(rows, (x + 2, top - 1 - (sail_h - len(rows)) // 2, cz - len(rows[0]) // 2), (0, 0, 1), (0, -1, 0),
                 {"#": "minecraft:black_wool", "y": "minecraft:yellow_wool", "r": "minecraft:red_wool"})


def cannons(b, xs, y, cz, widths):
    for x in xs:
        w = int(widths[x])
        for z, f in ((int(cz - w) - 0, "north"), (int(cz + w) + 0, "south")):
            b.set(x, y, z, "minecraft:dispenser[facing=%s,triggered=false]" % f)


# ---------------------------------------------------------------- ships
def thousand_sunny():
    b = Build("thousand_sunny")
    L, beam, depth = 44, 15, 7
    cz, wd = hull(b, L, beam, depth, 2, 0, "minecraft:stripped_spruce_wood[axis=x]", "minecraft:white_concrete",
                  keel="minecraft:dark_oak_planks")
    x0, x1 = 2, L + 1
    # gunwale stripe and cannon ports
    deck(b, x0 + 1, x1 - 2, depth - 3, cz, wd, "minecraft:spruce_planks")       # lower deck
    deck(b, x0 + 1, x1 - 2, depth, cz, wd, "minecraft:moss_block")              # the lawn
    deck(b, x0 + 1, x0 + 9, depth, cz, wd, "minecraft:spruce_planks")           # aft deck
    cannons(b, range(x0 + 10, x0 + 31, 3), depth - 2, cz, wd)
    # rails
    for x, w in wd.items():
        for z in (int(cz - w + 0.8), int(cz + w - 0.8)):
            if x0 + 2 < x < x1 - 3:
                b.set(x, depth + 1, z, "minecraft:spruce_fence")
    c = int(round(cz))
    # stern cabin (galley, Franky's workshop) with the helm on top
    b.box(x0 + 1, depth, c - 5, x0 + 9, depth + 5, c + 5, "minecraft:orange_terracotta",
          floor="minecraft:spruce_planks", ceil="minecraft:spruce_planks")
    for z in range(c - 3, c + 4, 2):
        b.set(x0 + 9, depth + 3, z, "minecraft:glass_pane")
    b.air(x0 + 9, depth + 1, c, x0 + 9, depth + 2, c)
    b.set(x0 + 4, depth + 6, c, "minecraft:dark_oak_fence")
    b.set(x0 + 4, depth + 7, c, "minecraft:oak_trapdoor[facing=east,half=bottom,open=true]")
    b.set(x0 + 1, depth - 2, c, "minecraft:dispenser[facing=west,triggered=false]")   # Coup de Burst
    b.chest(x0 + 2, depth + 1, c - 4, "south", f"{NS}:chests/sunny_galley")
    b.chest(x0 + 2, depth - 2, c + 3, "north", f"{NS}:chests/sunny_hold")
    # swing and slide on the lawn
    b.fill(x0 + 20, depth + 1, c - 4, x0 + 20, depth + 4, c - 4, "minecraft:spruce_fence")
    b.fill(x0 + 20, depth + 1, c - 2, x0 + 20, depth + 4, c - 2, "minecraft:spruce_fence")
    b.fill(x0 + 20, depth + 5, c - 4, x0 + 20, depth + 5, c - 2, "minecraft:spruce_planks")
    b.set(x0 + 20, depth + 2, c - 3, "minecraft:spruce_trapdoor[facing=north,half=top,open=false]")
    b.fill(x0 + 13, depth + 1, c + 3, x0 + 16, depth + 1, c + 3, "minecraft:smooth_quartz_stairs[facing=west]")
    # main mast and observation tower crow's nest
    mast(b, x0 + 24, cz, depth + 1, 24, 11, 9, art=JOLLY)
    b.cylinder(x0 + 24, c, depth + 25, depth + 27, 3, "minecraft:orange_terracotta")
    b.disc(x0 + 24, c, depth + 25, 2, "minecraft:spruce_planks")
    for k in range(4):
        a = k * math.pi / 2
        b.set(x0 + 24 + round(3 * math.cos(a)), depth + 26, c + round(3 * math.sin(a)), "minecraft:glass")
    b.disc(x0 + 24, c, depth + 28, 3, "minecraft:spruce_slab[type=bottom]")
    b.set(x0 + 24, depth + 29, c, "minecraft:spruce_fence")
    b.set(x0 + 24, depth + 30, c, "minecraft:black_wool")
    mast(b, x0 + 33, cz, depth + 1, 16, 7, 6)
    # bow and lion figurehead: sun-like mane, Gaon Cannon in the mouth
    bx = x1 + 2
    b.fill(x1 - 1, depth - 2, c, bx, depth + 1, c, "minecraft:stripped_spruce_wood[axis=x]")
    for dy in range(-5, 6):
        for dz in range(-5, 6):
            d = math.hypot(dy, dz)
            if d <= 5.4:
                y, z = depth + 4 + dy, c + dz
                if d > 3.4:
                    ang = math.atan2(dy, dz)
                    petal = math.cos(ang * 8) > -0.2
                    if petal:
                        b.set(bx, y, z, "minecraft:orange_concrete" if d > 4.4 else "minecraft:yellow_concrete")
                else:
                    b.set(bx + 1, y, z, "minecraft:yellow_concrete")
                    if d <= 3.4:
                        b.set(bx, y, z, "minecraft:yellow_concrete")
    b.set(bx + 2, depth + 5, c - 1, "minecraft:black_concrete")
    b.set(bx + 2, depth + 5, c + 1, "minecraft:black_concrete")
    b.set(bx + 2, depth + 4, c, "minecraft:orange_concrete")
    b.set(bx + 2, depth + 2, c, "minecraft:dispenser[facing=east,triggered=false]")
    b.fill(bx + 2, depth + 3, c - 1, bx + 2, depth + 3, c + 1, "minecraft:white_concrete")
    return b


def baratie():
    b = Build("baratie")
    L, beam, depth = 40, 21, 6
    cz, wd = hull(b, L, beam, depth, 4, 0, "minecraft:light_blue_terracotta", "minecraft:white_concrete",
                  bow_taper=0.3, stern_taper=0.3)
    x0, x1 = 4, L + 3
    c = int(round(cz))
    deck(b, x0 + 1, x1 - 1, depth, cz, wd, "minecraft:birch_planks")
    deck(b, x0 + 1, x1 - 1, 2, cz, wd, "minecraft:spruce_planks")     # storeroom
    cannons(b, range(x0 + 8, x1 - 6, 4), depth - 2, cz, wd)
    # the restaurant: an oval two-storey hall, kitchen above, crew deck on top
    rx, rz = (x0 + x1) // 2, c
    b.cylinder(rx, rz, depth, depth + 5, 9, "minecraft:white_terracotta", inside="minecraft:air")
    b.disc(rx, rz, depth, 8, "minecraft:birch_planks")
    for k in range(16):
        a = k * math.pi / 8
        b.set(rx + round(9 * math.cos(a)), depth + 3, rz + round(9 * math.sin(a)), "minecraft:light_blue_stained_glass")
        b.set(rx + round(9 * math.cos(a)), depth + 2, rz + round(9 * math.sin(a)), "minecraft:light_blue_stained_glass")
    b.air(rx + 9, depth + 1, rz - 1, rx + 9, depth + 2, rz + 1)
    for (dx, dz) in ((-4, -3), (-4, 3), (0, -4), (0, 4), (4, -3), (4, 3)):
        b.set(rx + dx, depth + 1, rz + dz, "minecraft:oak_fence")
        b.set(rx + dx, depth + 2, rz + dz, "minecraft:white_carpet")
        b.set(rx + dx + 1, depth + 1, rz + dz, "minecraft:spruce_stairs[facing=west]")
    b.disc(rx, rz, depth + 6, 9, "minecraft:blue_terracotta")
    b.cylinder(rx, rz, depth + 6, depth + 10, 7, "minecraft:white_terracotta", inside="minecraft:air")
    b.disc(rx, rz, depth + 6, 6, "minecraft:spruce_planks")
    for (dx, dz) in ((-3, -3), (-1, -3), (1, -3), (3, -3)):
        b.set(rx + dx, depth + 7, rz + dz, "minecraft:smoker[facing=south,lit=true]")
        b.set(rx + dx, depth + 7, rz + dz + 1, "minecraft:air")
    b.set(rx + 3, depth + 7, rz + 3, "minecraft:crafting_table")
    b.set(rx - 3, depth + 7, rz + 3, "minecraft:cauldron")
    b.chest(rx, depth + 7, rz + 5, "north", f"{NS}:chests/baratie_kitchen")
    b.chest(rx - 5, 3, rz, "east", f"{NS}:chests/baratie_storeroom")
    b.disc(rx, rz, depth + 11, 7, "minecraft:blue_terracotta")
    b.box(rx - 3, depth + 11, rz - 3, rx + 3, depth + 14, rz + 3, "minecraft:white_terracotta",
          floor="minecraft:spruce_planks", ceil="minecraft:blue_terracotta")
    b.air(rx + 3, depth + 12, rz, rx + 3, depth + 13, rz)
    for y in range(depth + 1, depth + 11):
        b.set(rx - 8, y, rz, "minecraft:ladder[facing=east]")
        b.set(rx - 9, y, rz, "minecraft:white_terracotta")
    b.air(rx - 8, depth + 6, rz, rx - 8, depth + 6, rz)
    b.air(rx - 6, depth + 11, rz, rx - 6, depth + 11, rz)
    for y in range(depth + 6, depth + 12):
        b.set(rx - 6, y, rz, "minecraft:ladder[facing=east]")
    b.set(rx - 7, depth + 11, rz, "minecraft:blue_terracotta")
    # masts, flag and the fish figurehead
    mast(b, rx - 11, cz, depth + 1, 15, 7, 5)
    mast(b, rx + 11, cz, depth + 1, 12, 5, 4)
    fx = x1 + 1
    for dy in range(-3, 4):
        for dz in range(-3, 4):
            if dy * dy + dz * dz * 1.3 <= 11:
                for dx in range(0, 5 - abs(dy) // 2):
                    b.set(fx + dx, depth + dy, c + dz, "minecraft:light_blue_concrete")
    b.set(fx + 3, depth + 1, c - 2, "minecraft:black_concrete")
    b.set(fx + 3, depth + 1, c + 2, "minecraft:black_concrete")
    b.fill(fx + 4, depth - 1, c - 1, fx + 4, depth - 1, c + 1, "minecraft:red_concrete")
    for dz in (-3, 3):
        b.set(fx - 1, depth + 3, c + dz, "minecraft:cyan_concrete")
    return b


# ---------------------------------------------------------------- land
def marineford():
    b = Build("marineford")
    W, D = 51, 51
    c = W // 2
    stone = "minecraft:stone_bricks"
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:polished_andesite", under="minecraft:stone")
    # the crescent of brick and steel ringing the plaza, cannons on its edge
    for x in range(W):
        for z in range(D):
            d = math.hypot(x - c, z - (D - 1))
            if 30 <= d <= 34 or (x in (0, W - 1) or z == 0):
                b.fill(x, G - 1, z, x, G + 2, z, stone if (x + z) % 5 else "minecraft:iron_block")
    for k in range(9):
        a = math.pi + (k + 0.5) * math.pi / 9
        x, z = c + round(34 * math.cos(a)), (D - 1) + round(34 * math.sin(a))
        if 0 <= x < W and 0 <= z < D:
            b.set(x, G + 3, z, "minecraft:dispenser[facing=north,triggered=false]")
    # Oris Plaza and the execution platform
    b.fill(c - 3, G - 1, 18, c + 3, G + 2, 22, stone)
    b.fill(c - 3, G + 3, 18, c + 3, G + 3, 22, "minecraft:polished_andesite")
    for dx in (-2, 2):
        b.fill(c + dx, G + 4, 20, c + dx, G + 8, 20, "minecraft:iron_bars")
    b.fill(c - 2, G + 9, 20, c + 2, G + 9, 20, "minecraft:stone_brick_slab[type=bottom]")
    # Marine Headquarters: tiered Japanese palace with the gull on the front
    hx1, hx2, hz1, hz2 = c - 13, c + 13, 26, 44
    tiers = [(0, 8), (3, 7), (6, 7), (9, 6)]
    y = G - 1
    for inset, h in tiers:
        x1, x2, z1, z2 = hx1 + inset, hx2 - inset, hz1 + inset, hz2 - inset
        b.box(x1, y, z1, x2, y + h, z2, "minecraft:white_concrete", floor=stone, ceil=stone)
        for x in range(x1 + 2, x2 - 1, 3):
            b.fill(x, y + 2, z1, x, y + h - 2, z1, "minecraft:light_blue_stained_glass")
        b.hip_roof(x1, z1, x2, z2, y + h, "deepslate_tile", overhang=2)
        y += h + 1
    b.fill(c - 1, y - 1, (hz1 + hz2) // 2, c + 1, y + 2, (hz1 + hz2) // 2, "minecraft:white_concrete")
    b.pixels(GULL, (c - 4, G + 7, hz1 - 1), (1, 0, 0), (0, -1, 0), {"#": "minecraft:blue_concrete"})
    b.air(c - 1, G, hz1, c + 1, G + 2, hz1)
    b.chest(hx1 + 2, G, hz1 + 2, "south", f"{NS}:chests/marine_hq")
    b.chest(hx2 - 2, G, hz1 + 2, "south", f"{NS}:chests/marine_hq")
    # a small building and flag on each corner
    for (x, z) in ((3, 26), (W - 4, 26), (3, D - 4), (W - 4, D - 4)):
        b.box(x - 2, G - 1, z - 2, x + 2, G + 3, z + 2, "minecraft:white_concrete", floor=stone, ceil=stone)
        b.hip_roof(x - 2, z - 2, x + 2, z + 2, G + 4, "deepslate_tile", overhang=1)
        b.fill(x, G + 6, z, x, G + 12, z, "minecraft:iron_bars")
        b.fill(x + 1, G + 10, z, x + 3, G + 12, z, "minecraft:white_wool")
        b.set(x + 2, G + 11, z, "minecraft:blue_wool")
    b.spawner(c - 8, G, 12, f"{NS}:marine_soldier", count=2, max_nearby=4)
    b.spawner(c + 8, G, 12, f"{NS}:marine_soldier", count=2, max_nearby=4)
    return b


def arlong_park():
    b = Build("arlong_park")
    W, D = 45, 45
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:smooth_stone", under="minecraft:stone")
    wall = "minecraft:light_gray_concrete"
    b.walls(0, G - 1, 0, W - 1, G + 6, D - 1, wall)
    for x in range(0, W, 2):
        b.set(x, G + 7, 0, "minecraft:stone_brick_wall")
        b.set(x, G + 7, D - 1, "minecraft:stone_brick_wall")
    # the East Gate and the steel sea gates to the outer pool
    b.air(c - 2, G, D - 1, c + 2, G + 4, D - 1)
    b.fill(c - 3, G + 5, D - 1, c + 3, G + 7, D - 1, "minecraft:cyan_concrete")
    b.fill(1, G - 1, 1, W - 2, G - 1, 14, "minecraft:water")
    b.fill(1, G - 2, 1, W - 2, G - 2, 14, "minecraft:water")
    b.fill(c - 4, G, 0, c + 4, G + 5, 0, "minecraft:iron_bars")
    b.fill(c - 4, G - 1, 0, c + 4, G - 2, 0, "minecraft:water")
    # main building, after Sabaody Park: a round tower of stacked drums
    tx, tz = c, 26
    b.cylinder(tx, tz, G - 1, G + 7, 9, "minecraft:white_concrete")
    b.disc(tx, tz, G - 1, 8, "minecraft:smooth_quartz")
    b.disc(tx, tz, G + 8, 10, "minecraft:cyan_terracotta")
    b.cylinder(tx, tz, G + 9, G + 15, 7, "minecraft:white_concrete")
    b.disc(tx, tz, G + 9, 6, "minecraft:spruce_planks")
    b.disc(tx, tz, G + 16, 8, "minecraft:cyan_terracotta")
    b.cylinder(tx, tz, G + 17, G + 22, 5, "minecraft:white_concrete")
    b.disc(tx, tz, G + 17, 4, "minecraft:spruce_planks")
    b.cone(tx, tz, G + 23, 6, 6, "minecraft:cyan_terracotta")
    for y0, r in ((G + 3, 9), (G + 12, 7), (G + 19, 5)):
        for k in range(12):
            a = k * math.pi / 6
            b.set(tx + round(r * math.cos(a)), y0, tz + round(r * math.sin(a)), "minecraft:light_blue_stained_glass")
    b.air(tx - 1, G, tz + 9, tx + 1, G + 2, tz + 9)
    for i, y in enumerate(range(G, G + 22)):
        a = i * math.pi / 4
        b.set(tx + round(2 * math.cos(a)), y, tz + round(2 * math.sin(a)), "minecraft:smooth_quartz_slab[type=top]")
    for y in range(G, G + 22):
        b.set(tx, y, tz, "minecraft:smooth_quartz")
    b.air(tx - 2, G + 8, tz - 2, tx + 2, G + 9, tz + 2)
    b.air(tx - 2, G + 16, tz - 2, tx + 2, G + 17, tz + 2)
    b.set(tx, G + 8, tz, "minecraft:smooth_quartz")
    b.set(tx, G + 16, tz, "minecraft:smooth_quartz")
    # shark fin on the roof and the Arlong Pirates' flag
    b.fill(tx, G + 29, tz - 2, tx, G + 33, tz + 1, "minecraft:cyan_concrete")
    b.fill(tx, G + 34, tz - 1, tx, G + 35, tz, "minecraft:cyan_concrete")
    # the weapon room and Nami's map room
    b.chest(tx - 6, G, tz, "east", f"{NS}:chests/arlong_weapons")
    b.chest(tx + 3, G + 18, tz, "west", f"{NS}:chests/nami_map_room")
    b.set(tx - 3, G + 18, tz + 2, "minecraft:cartography_table")
    b.set(tx - 3, G + 18, tz - 2, "minecraft:lectern[facing=east,has_book=false]")
    b.spawner(8, G, 30, f"{NS}:fishman_pirate", count=2, max_nearby=4)
    b.spawner(W - 9, G, 30, f"{NS}:fishman_pirate", count=2, max_nearby=4)
    return b


def alubarna_palace():
    b = Build("alubarna_palace")
    W, D = 49, 49
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:sandstone", under="minecraft:sandstone")
    sand, cut, smooth = "minecraft:sandstone", "minecraft:cut_sandstone", "minecraft:smooth_sandstone"
    # plateau with the long south stair
    P = 6
    b.fill(4, G - 1, 4, W - 5, G + P - 1, D - 5, sand)
    for i in range(P):
        z = D - 5 - i
        b.fill(c - 3, G - 1, z, c + 3, G - 1 + i, z, sand)
        b.fill(c - 3, G + i, z, c + 3, G + i, z, "minecraft:sandstone_stairs[facing=north]")
        b.air(c - 3, G + i + 1, z, c + 3, G + P + 1, z)
    Y = G + P
    b.fill(5, Y - 1, 5, W - 6, Y - 1, D - 6, cut)
    # oasis pool in the courtyard
    b.disc(c, 34, Y - 1, 4, "minecraft:water")
    b.disc(c, 34, Y - 1, 5, smooth, ring=True)
    for (x, z) in ((c - 6, 31), (c + 6, 31), (c - 6, 37), (c + 6, 37)):
        tree(b, x, Y, z, log="minecraft:jungle_log", leaves="minecraft:jungle_leaves", height=6, radius=2, seed=x + z)
    # palace block with the great dome and four minarets
    x1, x2, z1, z2 = 10, W - 11, 8, 26
    b.box(x1, Y - 1, z1, x2, Y + 9, z2, smooth, floor=cut, ceil=cut)
    for x in range(x1 + 2, x2 - 1, 3):
        b.fill(x, Y + 2, z2, x, Y + 5, z2, "minecraft:air")
        b.set(x, Y + 6, z2, "minecraft:sandstone_stairs[facing=south,half=top]")
    b.air(c - 1, Y, z2, c + 1, Y + 4, z2)
    for x in range(x1, x2 + 1, 2):
        b.set(x, Y + 10, z1, "minecraft:sandstone_wall")
        b.set(x, Y + 10, z2, "minecraft:sandstone_wall")
    b.cylinder(c, 17, Y + 10, Y + 13, 6, smooth)
    b.dome(c, 17, Y + 14, 6, "minecraft:smooth_quartz")
    b.fill(c, Y + 20, 17, c, Y + 22, 17, "minecraft:gold_block")
    for (x, z) in ((x1, z1), (x2, z1), (x1, z2), (x2, z2)):
        b.cylinder(x, z, Y - 1, Y + 15, 2, smooth)
        b.dome(x, z, Y + 16, 2, "minecraft:smooth_quartz")
        b.set(x, Y + 19, z, "minecraft:lightning_rod")
    # throne hall and treasury
    b.fill(c - 1, Y, z1 + 1, c + 1, Y, z2 - 1, "minecraft:red_carpet")
    b.set(c, Y, z1 + 2, "minecraft:gold_block")
    b.set(c, Y + 1, z1 + 2, "minecraft:sandstone_stairs[facing=south]")
    b.chest(c - 3, Y, z1 + 1, "south", f"{NS}:chests/alubarna_treasury")
    b.chest(c + 3, Y, z1 + 1, "south", f"{NS}:chests/alubarna_treasury")
    # rooftop garden where Luffy fought Crocodile
    b.fill(x1 + 1, Y + 10, z1 + 1, x2 - 1, Y + 10, z2 - 1, "minecraft:grass_block")
    b.cylinder(c, 17, Y + 10, Y + 13, 6, smooth)
    b.spawner(x1 + 4, Y, z2 + 3, f"{NS}:baroque_works_billions", count=2, max_nearby=4)
    return b


def tower_of_justice():
    b = Build("tower_of_justice")
    W, D = 41, 41
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:polished_andesite", under="minecraft:stone")
    st, dark = "minecraft:stone_bricks", "minecraft:polished_deepslate"
    # courthouse at the front
    b.box(8, G - 1, 24, W - 9, G + 9, 36, "minecraft:smooth_quartz", floor=st, ceil=st)
    b.gable_roof(8, 24, W - 9, 36, G + 10, "stone_brick", axis="x", overhang=1)
    for x in range(10, W - 9, 3):
        b.fill(x, G, 37, x, G + 8, 37, "minecraft:quartz_pillar[axis=y]")
    b.fill(9, G + 9, 37, W - 10, G + 9, 37, "minecraft:smooth_quartz")
    b.air(c - 1, G, 36, c + 1, G + 3, 36)
    b.fill(c - 2, G, 26, c + 2, G + 1, 26, "minecraft:dark_oak_planks")      # judge's bench
    b.chest(c, G, 25, "south", f"{NS}:chests/enies_courthouse")
    # the bridge across the abyss to the Tower of Justice
    b.fill(c - 2, G - 1, 13, c + 2, G - 1, 23, st)
    for z in range(13, 24):
        b.set(c - 2, G, z, "minecraft:stone_brick_wall")
        b.set(c + 2, G, z, "minecraft:stone_brick_wall")
    for z in range(13, 24):
        for x in list(range(2, c - 2)) + list(range(c + 3, W - 2)):
            b.air(x, 0, z, x, G - 1, z)
    # the tower: square, tall, dark, a clock face and the World Government flag
    tx1, tx2, tz1, tz2 = c - 6, c + 6, 1, 12
    b.box(tx1, G - 1, tz1, tx2, G + 34, tz2, dark, floor=st)
    for y in range(G + 5, G + 34, 6):
        b.fill(tx1 + 1, y, tz1 + 1, tx2 - 1, y, tz2 - 1, st)
        b.air(tx1 + 2, y, tz1 + 2, tx1 + 3, y, tz1 + 3)
        for x in range(tx1 + 2, tx2 - 1, 3):
            b.set(x, y + 3, tz2, "minecraft:glass_pane")
    for y in range(G, G + 34):
        b.set(tx1 + 2, y, tz1 + 1, "minecraft:ladder[facing=south]")
    b.air(c - 1, G, tz2, c + 1, G + 3, tz2)
    b.disc(c, tz2 + 1, G + 26, 3, "minecraft:white_concrete")
    b.fill(c, G + 26, tz2 + 1, c, G + 28, tz2 + 1, "minecraft:black_concrete")
    b.fill(c, G + 26, tz2 + 1, c + 2, G + 26, tz2 + 1, "minecraft:black_concrete")
    b.hip_roof(tx1, tz1, tx2, tz2, G + 35, "deepslate_tile", overhang=1)
    b.fill(c, G + 41, 6, c, G + 47, 6, "minecraft:iron_bars")
    b.fill(c + 1, G + 44, 6, c + 4, G + 47, 6, "minecraft:blue_wool")
    b.chest(tx2 - 1, G + 30, tz1 + 1, "west", f"{NS}:chests/cp9_vault")
    b.spawner(c - 4, G, 5, f"{NS}:cp_agent", count=1, max_nearby=3)
    b.spawner(c + 4, G, 30, f"{NS}:marine_soldier", count=2, max_nearby=4)
    return b


def shandora():
    b = Build("shandora")
    W, D = 45, 45
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:moss_block", under="minecraft:dirt")
    old = ["minecraft:mossy_stone_bricks", "minecraft:cracked_stone_bricks", "minecraft:mossy_cobblestone",
           "minecraft:stone_bricks"]
    # ruined city blocks, once covered in gold
    for i, (x, z, w, d, h) in enumerate(((3, 3, 9, 8, 7), (33, 4, 8, 9, 6), (4, 32, 10, 9, 5),
                                         (32, 33, 9, 8, 8), (14, 34, 6, 6, 4))):
        for x_ in range(x, x + w):
            for z_ in range(z, z + d):
                edge = x_ in (x, x + w - 1) or z_ in (z, z + d - 1)
                if edge:
                    top = G + h - ((x_ * 3 + z_ * 7) % 4) - (2 if (x_ + z_) % 5 == 0 else 0)
                    for y in range(G - 1, top):
                        b.set(x_, y, z_, old[(x_ + y + z_) % 4])
        b.set(x + 1, G + 1, z + 1, "minecraft:raw_gold_block")
    # the Giant Jack beanstalk and the Great Belfry with the Golden Bell
    for y in range(G - 1, G + 30):
        r = 3.2 - y / 30.0
        a = y * 0.35
        b.disc(c + round(2 * math.cos(a)), c + round(2 * math.sin(a)), y, max(1.5, r), "minecraft:jungle_wood")
    for y in range(G + 8, G + 30, 5):
        for k in range(4):
            a = k * math.pi / 2 + y
            for t in range(2, 6):
                b.set(c + round(t * math.cos(a)), y + t // 2, c + round(t * math.sin(a)), "minecraft:jungle_leaves[persistent=true]")
    by = G + 30
    b.fill(c - 4, by, c - 4, c + 4, by, c + 4, "minecraft:gold_block")
    for (x, z) in ((c - 4, c - 4), (c + 4, c - 4), (c - 4, c + 4), (c + 4, c + 4)):
        b.fill(x, by + 1, z, x, by + 7, z, "minecraft:cut_sandstone")
    b.hip_roof(c - 4, c - 4, c + 4, c + 4, by + 8, "sandstone", overhang=1)
    b.fill(c - 1, by + 4, c - 1, c + 1, by + 7, c + 1, "minecraft:gold_block")
    b.air(c, by + 4, c - 1, c, by + 4, c + 1)
    b.air(c - 1, by + 4, c, c + 1, by + 4, c)
    b.set(c, by + 3, c, "minecraft:bell[attachment=ceiling,facing=north]")
    b.set(c - 2, by + 1, c - 2, "minecraft:chiseled_stone_bricks")   # the Poneglyph
    b.set(c - 2, by + 2, c - 2, "minecraft:chiseled_stone_bricks")
    b.chest(c + 2, by + 1, c + 2, "west", f"{NS}:chests/golden_belfry")
    # vines up the stalk
    for y in range(G, by):
        b.set(c + 4, y, c, "minecraft:vine[east=false,north=false,south=false,up=false,west=true]")
    for y in range(G, by):
        b.set(c + 3, y, c, "minecraft:jungle_wood")
    # the wall carved in Poneglyph script
    b.fill(18, G - 1, 6, 26, G + 3, 6, "minecraft:chiseled_stone_bricks")
    b.chest(22, G, 7, "south", f"{NS}:chests/shandora_ruins")
    b.spawner(10, G, 22, f"{NS}:god_army_soldier", count=1, max_nearby=3)
    return b


def onigashima():
    b = Build("onigashima")
    W, D = 53, 49
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:stone", under="minecraft:stone")
    bone, rock = "minecraft:bone_block[axis=y]", "minecraft:smooth_basalt"
    # the island rock behind the skull
    for x in range(W):
        for z in range(0, 22):
            h = int(18 + 10 * math.sin(x / 7.0) * math.cos(z / 5.0) - abs(x - c) * 0.3)
            if h > 0:
                b.fill(x, G - 1, z, x, G + h, z, rock if (x + z) % 3 else "minecraft:deepslate")
    # the Skull Dome: a giant skull with horns
    sx, sy, sz, r = c, G + 14, 22, 14
    for x in range(c - r, c + r + 1):
        for y in range(G - 1, sy + r + 1):
            for z in range(sz - r, sz + r + 1):
                dx, dy, dz = (x - sx) / r, (y - sy) / (r * 1.05), (z - sz) / (r * 0.9)
                d = dx * dx + dy * dy + dz * dz
                if d <= 1.0:
                    b.set(x, y, z, bone if d > 0.8 else "minecraft:air")
    # jaw and teeth
    b.fill(c - 9, G - 1, sz + 10, c + 9, G + 4, sz + 12, bone)
    for x in range(c - 8, c + 9, 2):
        b.fill(x, G + 5, sz + 12, x, G + 6, sz + 12, "minecraft:quartz_block")
    # eye sockets and nose
    for ex in (c - 6, c + 6):
        for y in range(sy - 1, sy + 5):
            for x in range(ex - 3, ex + 4):
                if (x - ex) ** 2 + (y - sy - 2) ** 2 <= 9:
                    for z in range(sz + 7, sz + 14):
                        b.set(x, y, z, "minecraft:air")
        b.set(ex, sy + 2, sz + 6, "minecraft:shroomlight")
    for y in range(sy - 5, sy - 2):
        b.air(c - 1, y, sz + 9, c + 1, y, sz + 13)
    # horns
    for side in (-1, 1):
        for t in range(14):
            x = c + side * (9 + t // 2)
            y = sy + 10 + t
            z = sz - t // 3
            b.disc(x, z, y, max(0.6, 2.2 - t * 0.15), "minecraft:bone_block[axis=y]")
    # the front gate from the sea into the mouth
    b.air(c - 4, G, sz + 7, c + 4, G + 8, sz + 13)
    b.fill(c - 6, G - 1, sz + 13, c + 6, G - 1, D - 1, "minecraft:water")
    b.fill(c - 6, G - 2, sz + 13, c + 6, G - 2, D - 1, "minecraft:water")
    for z in (sz + 15, D - 2):
        b.fill(c - 7, G - 1, z, c - 7, G + 8, z, "minecraft:red_concrete")
        b.fill(c + 7, G - 1, z, c + 7, G + 8, z, "minecraft:red_concrete")
        b.fill(c - 8, G + 8, z, c + 8, G + 8, z, "minecraft:black_concrete")
    # the hall inside the dome, Kaido's seat and the Beasts Pirates' stores
    b.disc(sx, sz, G - 1, r - 3, "minecraft:dark_oak_planks")
    b.fill(c - 2, G, sz - 9, c + 2, G + 1, sz - 7, "minecraft:red_concrete")
    b.set(c, G + 2, sz - 8, "minecraft:dark_oak_stairs[facing=south]")
    for (x, z) in ((c - 8, sz - 4), (c + 8, sz - 4), (c - 8, sz + 4), (c + 8, sz + 4)):
        b.set(x, G, z, "minecraft:lantern[hanging=false]")
    b.chest(c - 4, G, sz - 9, "south", f"{NS}:chests/onigashima_hoard")
    b.chest(c + 4, G, sz - 9, "south", f"{NS}:chests/onigashima_hoard")
    b.spawner(c - 7, G, sz, f"{NS}:beasts_pirates_gifter", count=2, max_nearby=4)
    b.spawner(c + 7, G, sz, f"{NS}:beasts_pirates_gifter", count=2, max_nearby=4)
    return b


STRUCTURES = [
    dict(id="thousand_sunny", name="Thousand Sunny", build=thousand_sunny, sink=5, adaptation="none",
         biomes=OCEAN),
    dict(id="baratie", name="Baratie", build=baratie, sink=4, adaptation="none", weight=1, biomes=OCEAN),
    dict(id="marineford", name="Marineford", build=marineford, weight=1, guardian="sengoku",
         spawn_overrides={"monster": [(f"{NS}:marine_soldier", 8, 1, 3), (f"{NS}:marine_captain", 2, 1, 1)]},
         biomes=["minecraft:plains", "minecraft:beach", "minecraft:sunflower_plains"]),
    dict(id="arlong_park", name="Arlong Park", build=arlong_park, guardian="arlong",
         biomes=["minecraft:beach", "minecraft:plains", "minecraft:savanna"]),
    dict(id="alubarna_palace", name="Alubarna Palace", build=alubarna_palace, guardian="crocodile",
         biomes=["minecraft:desert"]),
    dict(id="tower_of_justice", name="Tower of Justice, Enies Lobby", build=tower_of_justice, guardian="rob_lucci",
         biomes=["minecraft:plains", "minecraft:savanna", "minecraft:stony_shore"]),
    dict(id="shandora", name="Shandora", build=shandora, guardian="enel",
         biomes=["minecraft:jungle", "minecraft:sparse_jungle", "minecraft:bamboo_jungle"]),
    dict(id="onigashima", name="Onigashima", build=onigashima, weight=1, guardian="kaido",
         biomes=["minecraft:stony_shore", "minecraft:taiga", "minecraft:dark_forest", "minecraft:snowy_plains"]),
]

LOOT = {
    "sunny_galley": [
        (f"{NS}:cola", 14, 2, 6), 
        ("minecraft:cooked_beef", 14, 2, 6), ("minecraft:cooked_cod", 10, 2, 6), ("minecraft:cake", 3),
        ("minecraft:bread", 10, 2, 5),
    ],
    "sunny_hold": [
        (f"{NS}:cola", 10, 2, 6), (f"{NS}:straw_hat_fleet_key", 1), (f"{NS}:luffy_straw_hat", 1), 
        ("minecraft:iron_ingot", 12, 2, 6), ("minecraft:gunpowder", 10, 2, 6), ("minecraft:map", 6),
        ("minecraft:emerald", 8, 1, 4), ("minecraft:gold_ingot", 6, 1, 4),
    ],
    "baratie_kitchen": [
        (f"{NS}:cola", 6, 1, 3), 
        ("minecraft:cooked_salmon", 14, 2, 6), ("minecraft:pumpkin_pie", 10, 1, 4), ("minecraft:rabbit_stew", 6),
        ("minecraft:cake", 3), ("minecraft:golden_carrot", 6, 1, 4),
    ],
    "baratie_storeroom": [
        ("minecraft:wheat", 12, 3, 9), ("minecraft:sugar", 10, 2, 6), ("minecraft:egg", 10, 2, 6),
        ("minecraft:cod", 10, 2, 6), ("minecraft:emerald", 4, 1, 3),
    ],
    "marine_hq": [
        (f"{NS}:marine_cap", 4), (f"{NS}:marine_shirt", 4), (f"{NS}:marine_saber", 4), (f"{NS}:marine_rifle", 3), (f"{NS}:seastone_cuffs", 3), (f"{NS}:admiral_coat", 1), 
        ("minecraft:iron_ingot", 14, 2, 8), ("minecraft:gunpowder", 10, 2, 6), ("minecraft:paper", 10, 2, 8),
        ("minecraft:diamond", 3, 1, 2), ("minecraft:experience_bottle", 8, 2, 5),
    ],
    "arlong_weapons": [
        (f"{NS}:kiribachi", 3), (f"{NS}:wado_ichimonji", 1), (f"{NS}:pirate_cutlass", 6), 
        ("minecraft:iron_sword", 10), ("minecraft:trident", 3), ("minecraft:iron_ingot", 10, 2, 5),
        ("minecraft:prismarine_shard", 10, 2, 6),
    ],
    "nami_map_room": [
        (f"{NS}:clima_tact", 1), 
        ("minecraft:map", 12, 1, 3), ("minecraft:compass", 6), ("minecraft:paper", 12, 2, 8),
        ("minecraft:gold_ingot", 10, 2, 6), ("minecraft:emerald", 8, 2, 5),
    ],
    "alubarna_treasury": [
        (f"{NS}:suna_suna_no_mi", 1), (f"{NS}:golden_hook", 2), 
        ("minecraft:gold_ingot", 14, 2, 8), ("minecraft:gold_block", 3), ("minecraft:emerald", 10, 2, 6),
        ("minecraft:diamond", 4, 1, 3), ("minecraft:golden_apple", 4),
    ],
    "enies_courthouse": [
        (f"{NS}:seastone", 8, 1, 3), (f"{NS}:flintlock", 3), 
        ("minecraft:paper", 12, 2, 6), ("minecraft:book", 10, 1, 3), ("minecraft:iron_ingot", 8, 1, 4),
        ("minecraft:emerald", 6, 1, 3),
    ],
    "cp9_vault": [
        (f"{NS}:cp0_mask", 3), (f"{NS}:cp0_suit", 3), (f"{NS}:seastone", 8, 1, 4), 
        ("minecraft:diamond", 6, 1, 3), ("minecraft:ender_pearl", 8, 1, 3), ("minecraft:experience_bottle", 10, 2, 6),
        ("minecraft:gold_ingot", 10, 2, 6),
    ],
    "golden_belfry": [
        (f"{NS}:goro_goro_no_mi", 1), (f"{NS}:nonosama_bo", 2), 
        ("minecraft:gold_block", 6, 1, 2), ("minecraft:gold_ingot", 14, 3, 9), ("minecraft:raw_gold", 10, 2, 6),
        ("minecraft:diamond", 3, 1, 2),
    ],
    "shandora_ruins": [
        (f"{NS}:kabuto", 2), 
        ("minecraft:gold_nugget", 14, 3, 12), ("minecraft:raw_gold", 8, 1, 4), ("minecraft:cocoa_beans", 8, 2, 6),
        ("minecraft:bone", 8, 1, 4),
    ],
    "onigashima_hoard": [
        (f"{NS}:uo_uo_no_mi_model_seiryu", 1), (f"{NS}:hassaikai", 2), (f"{NS}:samurai_kabuto", 3), (f"{NS}:seastone", 8, 1, 4), 
        ("minecraft:gold_ingot", 12, 2, 8), ("minecraft:diamond", 5, 1, 3), ("minecraft:netherite_scrap", 2),
        ("minecraft:experience_bottle", 10, 2, 6), ("minecraft:golden_apple", 4),
    ],
}
