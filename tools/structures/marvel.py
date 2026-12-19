"""Marvel landmarks, comics and screen.

References (Marvel Database, marvel.fandom.com):
  Avengers Mansion    - three-storey Fifth Avenue townhouse built by Howard Stark, with
                        housing, training and medical facilities and quinjet hangars.
  Avengers Tower      - Stark Tower, Tony Stark's skyscraper and the Avengers' base.
  Baxter Building     - 35-storey building at 42nd and Madison, home of the Fantastic Four.
  Xavier Institute    - Xavier's School for Gifted Youngsters, the X-Men's mansion.
  Sanctum Sanctorum   - Doctor Strange's townhouse at 177A Bleecker Street with the round
                        Window of the Worlds.
  Kamar-Taj           - the Ancient One's temple in Kathmandu.
  Wakanda             - the isolated, most advanced nation; Birnin Zana, its capital.
  Castle Doom         - Doctor Doom's castle in Latveria.
  Bifrost / Asgard    - the Rainbow Bridge and Heimdall's observatory at the edge of Asgard.
  Helicarrier         - S.H.I.E.L.D.'s flying aircraft carrier.
  The Raft            - S.H.I.E.L.D.'s super-max prison near Ryker's Island.
  Daily Bugle         - J. Jonah Jameson's newspaper building.
  Oscorp Tower        - Norman Osborn's headquarters.
  Savage Land         - hidden prehistoric jungle in Antarctica.
  Attilan             - the Inhumans' city, later on the Blue Area of the Moon.
  Knowhere            - mining colony in the severed head of a Celestial.
  Weapon X Facility   - the Weapon X Program's complex in Alberta.
  Krakoa              - the living mutant island nation.
"""
import math

from core import Build
from parts import foundation, humanoid_statue, ring, tree
from city import rock_underside, sign, tower

G = 3
NS = "marvel"   # the Marvel pack's namespace
OCEAN = ["minecraft:ocean", "minecraft:lukewarm_ocean", "minecraft:cold_ocean"]
CITY = ["minecraft:plains", "minecraft:sunflower_plains", "minecraft:meadow"]


def avengers_mansion():
    b = Build("avengers_mansion")
    W, D = 41, 37
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:grass_block", under="minecraft:dirt")
    b.walls(0, G - 1, 0, W - 1, G + 1, D - 1, "minecraft:iron_bars")
    b.fill(0, G - 1, 0, W - 1, G - 1, 0, "minecraft:stone_bricks")
    b.air(c - 2, G, D - 1, c + 2, G + 1, D - 1)
    b.fill(c - 1, G - 1, 20, c + 1, G - 1, D - 1, "minecraft:smooth_stone")
    brick, trim = "minecraft:bricks", "minecraft:smooth_quartz"
    x1, x2, z1, z2 = 4, W - 5, 4, 19
    b.box(x1, G - 1, z1, x2, G + 12, z2, brick, floor="minecraft:dark_oak_planks", ceil=trim)
    for y in (G + 4, G + 8):
        b.fill(x1 + 1, y, z1 + 1, x2 - 1, y, z2 - 1, "minecraft:dark_oak_planks")
        b.walls(x1, y, z1, x2, y, z2, trim)
    for x in range(x1 + 2, x2 - 1, 3):
        for y in (G + 1, G + 5, G + 9):
            b.fill(x, y, z2, x, y + 1, z2, "minecraft:glass_pane")
    b.hip_roof(x1, z1, x2, z2, G + 13, "deepslate_tile", overhang=1)
    for x in (c - 3, c + 3):
        b.fill(x, G, z2 + 1, x, G + 4, z2 + 1, "minecraft:quartz_pillar[axis=y]")
    b.fill(c - 4, G + 5, z2 + 1, c + 4, G + 5, z2 + 1, trim)
    b.air(c - 1, G, z2, c + 1, G + 2, z2)
    sign(b, "A", c - 1, G + 11, z2 + 1, "minecraft:red_concrete")
    for y in range(G, G + 8):
        b.set(x1 + 1, y, z1 + 1, "minecraft:ladder[facing=south]")
    b.air(x1 + 1, G + 4, z1 + 1, x1 + 1, G + 4, z1 + 1)
    b.air(x1 + 1, G + 8, z1 + 1, x1 + 1, G + 8, z1 + 1)
    # the quinjet on the back lawn hangar pad
    b.fill(c - 6, G - 1, 25, c + 6, G - 1, 33, "minecraft:gray_concrete")
    b.fill(c - 1, G, 26, c + 1, G + 1, 32, "minecraft:black_concrete")
    b.fill(c - 5, G, 29, c + 5, G, 30, "minecraft:black_concrete")
    b.set(c, G + 1, 26, "minecraft:tinted_glass")
    b.chest(x1 + 3, G, z1 + 1, "south", f"{NS}:chests/avengers_mansion")
    b.chest(x2 - 3, G + 9, z1 + 1, "south", f"{NS}:chests/avengers_vault")
    return b


def avengers_tower():
    b = Build("avengers_tower")
    W, D = 31, 31
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:smooth_stone", under="minecraft:stone")
    tower(b, c - 8, c - 8, c + 8, c + 8, G - 1, 30, "minecraft:light_gray_concrete", "minecraft:light_blue_stained_glass")
    tower(b, c - 6, c - 6, c + 6, c + 6, G + 30, 14, "minecraft:white_concrete", "minecraft:light_blue_stained_glass")
    tower(b, c - 4, c - 4, c + 4, c + 4, G + 44, 8, "minecraft:white_concrete", "minecraft:light_blue_stained_glass")
    # the landing pad and the great "A"
    b.fill(c + 7, G + 44, c - 3, c + 12, G + 44, c + 3, "minecraft:smooth_quartz")
    b.fill(c + 12, G + 45, c - 3, c + 12, G + 45, c + 3, "minecraft:iron_bars")
    sign(b, "A", c - 1, G + 42, c + 7, "minecraft:white_concrete")
    b.fill(c, G + 53, c, c, G + 58, c, "minecraft:lightning_rod")
    b.air(c - 1, G, c + 8, c + 1, G + 2, c + 8)
    b.set(c, G + 1, c, "minecraft:beacon")
    b.set(c, G, c, "minecraft:iron_block")
    b.chest(c + 3, G + 45, c - 3, "south", f"{NS}:chests/stark_lab")
    b.chest(c - 6, G, c - 6, "south", f"{NS}:chests/avengers_vault")
    return b


def baxter_building():
    b = Build("baxter_building")
    W, D = 25, 25
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:smooth_stone", under="minecraft:stone")
    tower(b, 2, 2, W - 3, D - 3, G - 1, 42, "minecraft:white_concrete", "minecraft:light_blue_stained_glass")
    tower(b, 6, 6, W - 7, D - 7, G + 42, 6, "minecraft:white_concrete", "minecraft:blue_stained_glass")
    # the giant blue 4 on top
    rows = ["#.#", "#.#", "###", "..#", "..#"]
    b.pixels(rows, (c - 1, G + 54, c), (1, 0, 0), (0, -1, 0), {"#": "minecraft:blue_concrete"})
    b.air(c - 1, G, D - 3, c + 1, G + 2, D - 3)
    b.chest(4, G + 43, 7, "south", f"{NS}:chests/ff_lab")
    b.chest(4, G, 4, "south", f"{NS}:chests/ff_lab")
    b.fill(c - 2, G + 43, c - 2, c + 2, G + 43, c + 2, "minecraft:crying_obsidian")   # the Negative Zone portal
    return b


def xavier_institute():
    G = 13   # deep enough for the basement
    b = Build("xavier_institute")
    W, D = 51, 41
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:grass_block", under="minecraft:dirt", depth=G)
    stone, roof = "minecraft:stone_bricks", "deepslate_tile"
    # the mansion: central block, two wings
    for (x1, x2, z1, z2, h) in ((c - 8, c + 8, 6, 20, 14), (4, c - 9, 8, 18, 10), (c + 9, W - 5, 8, 18, 10)):
        b.box(x1, G - 1, z1, x2, G + h, z2, stone, floor="minecraft:oak_planks", ceil="minecraft:oak_planks")
        for y in range(G + 4, G + h, 4):
            b.fill(x1 + 1, y, z1 + 1, x2 - 1, y, z2 - 1, "minecraft:oak_planks")
        for x in range(x1 + 2, x2 - 1, 3):
            for y in range(G + 1, G + h - 1, 4):
                b.fill(x, y, z2, x, y + 1, z2, "minecraft:glass_pane")
        b.hip_roof(x1, z1, x2, z2, G + h + 1, roof, overhang=1)
    b.air(c - 1, G, 20, c + 1, G + 3, 20)
    for y in range(G, G + 14):
        b.set(c - 7, y, 7, "minecraft:ladder[facing=south]")
    for y in range(G + 4, G + 14, 4):
        b.air(c - 7, y, 7, c - 7, y, 7)
    # the X on the lawn hiding the hangar, and Cerebro's dome underground
    b.fill(c - 9, G - 1, 26, c + 9, G - 1, 38, "minecraft:smooth_stone")
    for i in range(-5, 6):
        b.set(c + i, G - 1, 32 + i, "minecraft:yellow_concrete")
        b.set(c + i, G - 1, 32 - i, "minecraft:yellow_concrete")
    b.air(c - 7, G - 9, 8, c + 7, G - 3, 18)
    b.dome(c, 13, G - 9, 6, "minecraft:iron_block", ry=5)
    b.set(c, G - 9, 13, "minecraft:light_blue_stained_glass")
    b.set(c, G - 8, 13, "minecraft:lectern[facing=south,has_book=false]")
    b.chest(c - 5, G, 8, "south", f"{NS}:chests/xavier_school")
    b.chest(c + 4, G - 9, 12, "west", f"{NS}:chests/cerebro")
    for y in range(G - 9, G):
        b.set(c - 6, y, 9, "minecraft:ladder[facing=south]")
    # the Danger Room door and the basketball court
    b.fill(4, G - 1, 26, 16, G - 1, 36, "minecraft:orange_terracotta")
    b.fill(10, G - 1, 26, 10, G - 1, 36, "minecraft:white_concrete")
    for (x, z) in ((5, 31), (15, 31)):
        b.fill(x, G, z, x, G + 3, z, "minecraft:iron_bars")
    for (x, z) in ((W - 7, 30), (W - 12, 36), (W - 4, 24)):
        tree(b, x, G, z, height=6, radius=2, seed=x + z)
    return b


def sanctum_sanctorum():
    b = Build("sanctum_sanctorum")
    W, D = 25, 25
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:smooth_stone", under="minecraft:stone")
    brick = "minecraft:bricks"
    b.box(3, G - 1, 3, W - 4, G + 13, D - 6, brick, floor="minecraft:dark_oak_planks", ceil="minecraft:dark_oak_planks")
    for y in (G + 4, G + 8):
        b.fill(4, y, 4, W - 5, y, D - 7, "minecraft:dark_oak_planks")
        b.air(5, y, 5, 6, y, 6)
    for y in range(G, G + 13):
        b.set(5, y, 4, "minecraft:ladder[facing=south]")
    b.air(5, G + 4, 4, 5, G + 4, 4)
    b.air(5, G + 8, 4, 5, G + 8, 4)
    b.fill(3, G + 14, 3, W - 4, G + 14, D - 6, "minecraft:stone_brick_slab[type=bottom]")
    # the Window of the Worlds: round, with the Seal of Vishanti's sweeping lines
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            d = math.hypot(dx, dy)
            if d <= 3.4:
                b.set(c + dx, G + 9 + dy, 3, "minecraft:white_stained_glass" if d < 2.6 else "minecraft:dark_oak_planks")
    for i in range(-2, 3):
        b.set(c + i, G + 9 + i, 3, "minecraft:dark_oak_planks")
        b.set(c + i, G + 9 - i, 3, "minecraft:dark_oak_planks")
    b.air(c - 1, G, D - 6, c + 1, G + 2, D - 6)
    b.fill(c - 2, G - 1, D - 5, c + 2, G - 1, D - 1, "minecraft:stone_stairs[facing=south]")
    # relics and the library
    for x in range(4, W - 4, 2):
        b.fill(x, G + 5, D - 7, x, G + 7, D - 7, "minecraft:bookshelf")
    b.set(c, G + 1, c, "minecraft:enchanting_table")
    b.chest(W - 6, G + 9, 5, "south", f"{NS}:chests/sanctum_relics")
    b.chest(6, G + 5, D - 8, "north", f"{NS}:chests/sanctum_library")
    return b


def kamar_taj():
    b = Build("kamar_taj")
    W, D = 39, 39
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:stone_bricks", under="minecraft:stone")
    wall = "minecraft:smooth_sandstone"
    b.walls(1, G - 1, 1, W - 2, G + 4, D - 2, wall)
    b.air(c - 2, G, D - 2, c + 2, G + 3, D - 2)
    b.fill(c - 3, G + 4, D - 2, c + 3, G + 6, D - 2, "minecraft:red_terracotta")
    # courtyard for training and the main temple hall
    b.fill(6, G - 1, 18, W - 7, G - 1, D - 6, "minecraft:polished_andesite")
    b.box(6, G - 1, 4, W - 7, G + 8, 15, "minecraft:white_terracotta", floor="minecraft:dark_oak_planks",
          ceil="minecraft:dark_oak_planks")
    b.hip_roof(6, 4, W - 7, 15, G + 9, "mud_brick", overhang=2)
    b.hip_roof(c - 5, 7, c + 5, 12, G + 14, "mud_brick", overhang=1)
    b.air(c - 1, G, 15, c + 1, G + 3, 15)
    for x in range(8, W - 8, 3):
        b.fill(x, G, 16, x, G + 6, 16, "minecraft:red_terracotta")
    # the sling-ring portal and the library
    b.disc(c, 28, G - 1, 3, "minecraft:orange_glazed_terracotta", ring=True)
    for x in range(8, 16, 2):
        b.fill(x, G, 5, x, G + 3, 5, "minecraft:bookshelf")
    b.chest(W - 9, G, 5, "south", f"{NS}:chests/kamar_taj")
    b.spawner(c, G, 22, f"{NS}:zealot", count=2, max_nearby=4)
    return b


def wakanda_palace():
    b = Build("wakanda_palace")
    W, D = 47, 47
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:grass_block", under="minecraft:dirt")
    # the Golden City: a stepped royal palace, vibranium-lit, with the great panther statue
    for i, r in enumerate((16, 13, 10, 7)):
        y = G - 1 + i * 5
        b.box(c - r, y, c - r, c + r, y + 4, c + r, "minecraft:smooth_sandstone", floor="minecraft:polished_blackstone")
        b.walls(c - r, y + 4, c - r, c + r, y + 4, c + r, "minecraft:gold_block")
        for k in range(-r + 2, r - 1, 3):
            b.set(c + k, y + 2, c + r, "minecraft:purple_stained_glass")
            b.set(c + r, y + 2, c + k, "minecraft:purple_stained_glass")
    b.fill(c - 2, G + 19, c - 2, c + 2, G + 24, c + 2, "minecraft:gold_block")
    b.set(c, G + 25, c, "minecraft:amethyst_cluster[facing=up]")
    b.air(c - 1, G, c + 16, c + 1, G + 3, c + 16)
    b.fill(c - 1, G - 1, c + 16, c + 1, G - 1, D - 1, "minecraft:purpur_block")
    # Warrior Falls on the side, the heart-shaped herb garden
    b.fill(1, G - 1, 2, 5, G + 7, D - 3, "minecraft:stone")
    b.fill(6, G - 2, 2, 8, G - 1, D - 3, "minecraft:water")
    for (x, z) in ((W - 6, 5), (W - 6, D - 6)):
        b.disc(x, z, G - 1, 3, "minecraft:purple_concrete_powder")
        b.set(x, G, z, "minecraft:allium")
    humanoid_statue(b, c, G + 20, c + 8, 14, facing="south", stone="minecraft:polished_blackstone",
                    dark="minecraft:blackstone")
    b.chest(c - 5, G, c - 14, "south", f"{NS}:chests/wakanda_vault")
    b.chest(c + 5, G + 15, c - 5, "south", f"{NS}:chests/wakanda_lab")
    return b


def castle_doom():
    b = Build("castle_doom")
    W, D = 45, 45
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:stone", under="minecraft:stone")
    st, green = "minecraft:deepslate_bricks", "minecraft:green_terracotta"
    b.walls(2, G - 1, 2, W - 3, G + 8, D - 3, st)
    for x in range(2, W - 2, 2):
        b.set(x, G + 9, 2, "minecraft:deepslate_brick_wall")
        b.set(x, G + 9, D - 3, "minecraft:deepslate_brick_wall")
    for (x, z) in ((2, 2), (W - 3, 2), (2, D - 3), (W - 3, D - 3)):
        b.cylinder(x, z, G - 1, G + 14, 3, st)
        b.cone(x, z, G + 15, 4, 7, green)
    b.air(c - 2, G, D - 3, c + 2, G + 5, D - 3)
    b.fill(c - 2, G, D - 3, c + 2, G + 5, D - 3, "minecraft:iron_bars")
    b.air(c - 2, G, D - 3, c + 2, G + 3, D - 3)
    # the keep, with Doom's banner and the throne
    b.box(c - 9, G - 1, 8, c + 9, G + 18, 24, st, floor="minecraft:polished_deepslate", ceil=st)
    b.fill(c - 8, G + 9, 9, c + 8, G + 9, 23, "minecraft:polished_deepslate")
    b.cylinder(c, 16, G + 18, G + 26, 4, st)
    b.cone(c, 16, G + 27, 5, 9, green)
    for x in range(c - 7, c + 8, 3):
        b.fill(x, G + 4, 24, x, G + 6, 24, "minecraft:green_stained_glass")
    b.fill(c - 1, G + 10, 24, c + 1, G + 16, 24, green)
    b.air(c - 1, G, 24, c + 1, G + 3, 24)
    b.fill(c - 1, G, 10, c + 1, G, 22, "minecraft:green_carpet")
    b.fill(c - 1, G, 9, c + 1, G + 1, 9, "minecraft:iron_block")
    b.set(c, G + 2, 9, "minecraft:polished_deepslate_stairs[facing=south]")
    for y in range(G, G + 9):
        b.set(c - 8, y, 9, "minecraft:ladder[facing=south]")
    b.air(c - 8, G + 9, 9, c - 8, G + 9, 9)
    b.chest(c - 6, G, 9, "south", f"{NS}:chests/doom_armory")
    b.chest(c + 6, G + 10, 9, "south", f"{NS}:chests/doom_lab")
    b.spawner(c - 10, G, c + 10, f"{NS}:doombot", count=1, max_nearby=3)
    b.spawner(c + 10, G, c + 10, f"{NS}:doombot", count=1, max_nearby=3)
    return b


def bifrost_observatory():
    b = Build("bifrost_observatory")
    W, D = 49, 21
    c = D // 2
    # a floating rock, the golden domed observatory at the end, the rainbow bridge leading off
    rock_underside(b, 10, c, 12, 9, 12)
    T = 12
    b.disc(10, c, T, 9, "minecraft:stone_bricks")
    b.cylinder(10, c, T + 1, T + 7, 6, "minecraft:gold_block")
    b.dome(10, c, T + 8, 6, "minecraft:gold_block", ry=5)
    b.disc(10, c, T, 5, "minecraft:polished_blackstone")
    b.disc(10, c, T, 2, "minecraft:end_gateway") if False else b.disc(10, c, T, 2, "minecraft:crying_obsidian")
    b.air(16, T + 1, c - 1, 16, T + 4, c + 1)
    colours = ["red", "orange", "yellow", "lime", "light_blue", "blue", "purple"]
    for x in range(17, W):
        for k, col in enumerate(colours):
            b.set(x, T, c - 3 + k, f"minecraft:{col}_stained_glass")
    # Heimdall's pedestal for Hofund
    b.fill(9, T + 1, c, 11, T + 1, c, "minecraft:gold_block")
    b.chest(6, T + 1, c, "east", f"{NS}:chests/asgard")
    return b


def helicarrier():
    b = Build("helicarrier")
    L, Bm = 57, 23
    c = Bm // 2
    # hull and flight deck
    for x in range(L):
        t = x / (L - 1)
        hw = c * (0.55 + 0.45 * math.sin(min(1, t * 1.6) * math.pi / 2)) if t < 0.9 else c * (1 - (t - 0.9) * 6)
        for y in range(0, 6):
            w = hw * (0.6 + 0.4 * y / 5)
            for z in range(int(c - w), int(c + w) + 1):
                edge = abs(z - c) >= w - 1 or y == 0
                b.set(x, y, z, "minecraft:gray_concrete" if edge else "minecraft:air")
    for x in range(2, L - 3):
        b.fill(x, 6, 2, x, 6, Bm - 3, "minecraft:gray_concrete")
    for x in range(4, L - 4, 6):
        b.set(x, 6, c, "minecraft:white_concrete")
    # the bridge tower
    b.box(30, 7, 2, 40, 18, 6, "minecraft:light_gray_concrete", floor="minecraft:gray_concrete")
    for x in range(31, 40, 2):
        b.set(x, 15, 6, "minecraft:light_blue_stained_glass")
    b.fill(35, 19, 4, 35, 24, 4, "minecraft:iron_bars")
    # four lift rotors in housings under the deck edges
    for (x, z) in ((12, 0), (12, Bm - 1), (44, 0), (44, Bm - 1)):
        b.cylinder(x, z, 2, 5, 4, "minecraft:gray_concrete")
        b.disc(x, z, 3, 3, "minecraft:light_gray_stained_glass")
    b.chest(32, 7, 3, "south", f"{NS}:chests/shield_armory")
    b.chest(38, 1, c, "west", f"{NS}:chests/shield_vault")
    b.spawner(20, 7, c, f"{NS}:shield_agent", count=2, max_nearby=4)
    return b


def the_raft():
    b = Build("the_raft")
    W, D = 33, 33
    c = W // 2
    SEA = 8
    for y in range(0, SEA):
        b.disc(c, c, y, 14, "minecraft:stone")
    b.box(c - 12, SEA, c - 12, c + 12, SEA + 12, c + 12, "minecraft:gray_concrete", floor="minecraft:polished_andesite",
          ceil="minecraft:gray_concrete")
    b.fill(c - 11, SEA + 6, c - 11, c + 11, SEA + 6, c + 11, "minecraft:polished_andesite")
    # cell blocks along each wall, a central guard post
    for y0 in (SEA + 1, SEA + 7):
        for x in range(c - 10, c + 11, 3):
            b.fill(x, y0, c - 11, x + 1, y0 + 2, c - 9, "minecraft:air")
            b.fill(x, y0, c - 8, x + 1, y0 + 2, c - 8, "minecraft:iron_bars")
            b.fill(x, y0, c + 9, x + 1, y0 + 2, c + 11, "minecraft:air")
            b.fill(x, y0, c + 8, x + 1, y0 + 2, c + 8, "minecraft:iron_bars")
    b.cylinder(c, c, SEA + 1, SEA + 4, 2, "minecraft:tinted_glass")
    b.air(c - 12, SEA + 1, c - 1, c - 12, SEA + 3, c + 1)
    b.fill(c - 16, SEA, c - 1, c - 13, SEA, c + 1, "minecraft:iron_block")
    b.fill(c + 10, SEA + 13, c + 10, c + 10, SEA + 18, c + 10, "minecraft:iron_bars")
    for y in range(SEA + 1, SEA + 7):
        b.set(c + 11, y, c, "minecraft:ladder[facing=west]")
    b.air(c + 11, SEA + 6, c, c + 11, SEA + 6, c)
    b.chest(c - 11, SEA + 1, c + 4, "east", f"{NS}:chests/raft_evidence")
    b.spawner(c + 5, SEA + 1, c, f"{NS}:raft_inmate", count=2, max_nearby=4)
    return b


def daily_bugle():
    b = Build("daily_bugle")
    W, D = 23, 23
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:smooth_stone", under="minecraft:stone")
    tower(b, 2, 2, W - 3, D - 3, G - 1, 32, "minecraft:stone_bricks", "minecraft:glass_pane")
    # the DAILY BUGLE sign on the roof
    b.fill(1, G + 33, c, W - 2, G + 33, c, "minecraft:iron_bars")
    sign(b, "BUGLE", 2, G + 39, c, "minecraft:red_concrete")
    b.air(c - 1, G, D - 3, c + 1, G + 2, D - 3)
    b.chest(4, G + 28, 4, "south", f"{NS}:chests/jameson_office")
    b.chest(4, G, 4, "south", f"{NS}:chests/daily_bugle")
    return b


def oscorp_tower():
    b = Build("oscorp_tower")
    W, D = 27, 27
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:smooth_stone", under="minecraft:stone")
    tower(b, c - 8, c - 8, c + 8, c + 8, G - 1, 40, "minecraft:green_concrete", "minecraft:green_stained_glass")
    tower(b, c - 5, c - 5, c + 5, c + 5, G + 40, 10, "minecraft:green_concrete", "minecraft:lime_stained_glass")
    sign(b, "OSCORP", c - 11, G + 46, c + 9, "minecraft:white_concrete") if False else None
    sign(b, "OS", c - 3, G + 38, c + 9, "minecraft:white_concrete")
    b.fill(c, G + 51, c, c, G + 58, c, "minecraft:iron_bars")
    b.air(c - 1, G, c + 8, c + 1, G + 2, c + 8)
    # the genetics lab and the goblin glider bay
    b.fill(c - 6, G + 1, c - 6, c - 4, G + 2, c - 6, "minecraft:lime_stained_glass")
    b.chest(c - 7, G, c - 7, "south", f"{NS}:chests/oscorp_lab")
    b.chest(c + 3, G + 41, c - 4, "south", f"{NS}:chests/goblin_bay")
    b.spawner(c + 5, G, c + 5, f"{NS}:oscorp_guard", count=2, max_nearby=4)
    return b


def savage_land():
    b = Build("savage_land")
    W, D = 45, 45
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:grass_block", under="minecraft:dirt")
    # volcano, giant ferns and cycads, a dinosaur skeleton and Ka-Zar's camp
    for i in range(14):
        b.disc(10, 10, G - 1 + i, 9 - i * 0.6, "minecraft:basalt[axis=y]" if i % 3 else "minecraft:blackstone")
    b.disc(10, 10, G + 12, 2, "minecraft:lava")
    for (x, z, h) in ((30, 8, 9), (38, 20, 8), (25, 30, 10), (8, 34, 7), (36, 38, 9), (18, 20, 8)):
        tree(b, x, G, z, log="minecraft:jungle_log", leaves="minecraft:jungle_leaves", height=h, radius=3, seed=x * z)
    # skeleton
    for x in range(14, 30):
        b.set(x, G + 2 + int(math.sin((x - 14) / 5) * 2), 40, "minecraft:bone_block[axis=x]")
    for x in range(16, 27, 2):
        b.fill(x, G, 40, x, G + 2, 40, "minecraft:bone_block[axis=y]")
    b.fill(29, G + 2, 39, 31, G + 4, 41, "minecraft:bone_block[axis=y]")
    b.box(c - 3, G - 1, c + 4, c + 3, G + 3, c + 9, "minecraft:jungle_planks", floor="minecraft:jungle_planks")
    b.air(c, G, c + 4, c, G + 1, c + 4)
    b.chest(c - 2, G, c + 8, "north", f"{NS}:chests/savage_land")
    b.spawner(30, G, 25, f"{NS}:savage_land_raptor", count=2, max_nearby=4)
    return b


def attilan():
    b = Build("attilan")
    W, D = 45, 45
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:white_concrete_powder", under="minecraft:end_stone")
    # the Blue Area of the Moon: pale ground, a crystal dome over Inhuman spires
    b.dome(c, c, G - 1, 20, "minecraft:light_blue_stained_glass", ry=18)
    b.disc(c, c, G - 1, 19, "minecraft:smooth_quartz")
    for (x, z, h) in ((c, c, 26), (c - 9, c - 5, 16), (c + 9, c - 5, 18), (c - 6, c + 9, 14), (c + 7, c + 8, 15)):
        b.cylinder(x, z, G - 1, G + h, 2, "minecraft:white_concrete")
        b.cone(x, z, G + h + 1, 3, 5, "minecraft:gold_block")
    b.air(c - 1, G, c + 19, c + 1, G + 3, c + 20)
    # the Terrigen mist chamber
    b.cylinder(c, c, G, G + 3, 5, "minecraft:cyan_stained_glass")
    b.disc(c, c, G - 1, 4, "minecraft:prismarine")
    b.chest(c - 3, G, c - 2, "east", f"{NS}:chests/attilan")
    b.chest(c + 10, G, c - 10, "west", f"{NS}:chests/kree_ruins")
    return b


def knowhere():
    b = Build("knowhere")
    W, D = 45, 45
    c = W // 2
    # the severed head of a Celestial, floating, with a mining colony in its skull
    rock = "minecraft:polished_basalt[axis=y]"
    for x in range(W):
        for y in range(0, 36):
            for z in range(D):
                dx, dy, dz = (x - c) / 20, (y - 18) / 17, (z - c) / 18
                d = dx * dx + dy * dy + dz * dz
                if d <= 1.0:
                    b.set(x, y, z, rock if d > 0.78 else "minecraft:air")
    # the face: brow, eye sockets and the cut neck where the colony docks
    for ex in (c - 7, c + 7):
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if dx * dx + dy * dy <= 9:
                    b.set(ex + dx, 22 + dy, D - 4, "minecraft:air")
                    b.set(ex + dx, 22 + dy, D - 3, "minecraft:air")
        b.set(ex, 22, D - 6, "minecraft:shroomlight")
    b.fill(c - 10, 27, D - 4, c + 10, 28, D - 2, rock)
    b.fill(c - 10, 2, c - 10, c + 10, 2, c + 10, "minecraft:polished_andesite")
    for (x, z) in ((c - 6, c - 6), (c + 6, c - 6), (c - 6, c + 6), (c + 6, c + 6)):
        b.box(x - 2, 3, z - 2, x + 2, 7, z + 2, "minecraft:rusted_iron_block" if False else "minecraft:waxed_weathered_copper",
              floor="minecraft:polished_andesite")
        b.air(x, 3, z + 2, x, 4, z + 2)
        b.set(x, 8, z, "minecraft:lantern[hanging=false]")
    b.air(c - 4, 2, D - 6, c + 4, 10, D - 1)
    b.chest(c, 3, c, "south", f"{NS}:chests/collector")
    b.chest(c + 6, 3, c - 6, "south", f"{NS}:chests/knowhere")
    return b


def weapon_x():
    b = Build("weapon_x")
    W, D = 39, 35
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:snow_block", under="minecraft:dirt")
    metal = "minecraft:iron_block"
    b.box(4, G - 1, 4, W - 5, G + 7, 18, "minecraft:light_gray_concrete", floor="minecraft:polished_andesite",
          ceil="minecraft:light_gray_concrete")
    b.air(c - 1, G, 18, c + 1, G + 2, 18)
    sign(b, "X", c - 1, G + 6, 19, "minecraft:red_concrete")
    # the adamantium tank and the lab
    b.cylinder(c, 10, G, G + 5, 3, "minecraft:light_blue_stained_glass")
    b.disc(c, 10, G - 1, 2, metal)
    b.disc(c, 10, G + 6, 3, metal)
    b.fill(6, G, 5, 12, G + 1, 5, "minecraft:redstone_lamp[lit=true]")
    b.chest(W - 7, G, 5, "south", f"{NS}:chests/weapon_x")
    # fences, a watchtower and the pine forest of Alberta
    b.walls(1, G - 1, 1, W - 2, G + 2, D - 2, "minecraft:iron_bars")
    b.fill(W - 4, G - 1, D - 4, W - 4, G + 9, D - 4, "minecraft:spruce_log[axis=y]")
    b.fill(W - 6, G + 10, D - 6, W - 2, G + 10, D - 2, "minecraft:spruce_planks")
    for (x, z) in ((5, 25), (12, 30), (25, 26), (32, 22)):
        tree(b, x, G, z, log="minecraft:spruce_log", leaves="minecraft:spruce_leaves", height=8, radius=2, seed=x + z)
    b.spawner(c + 6, G, 12, f"{NS}:weapon_x_soldier", count=2, max_nearby=4)
    return b


def krakoa():
    b = Build("krakoa")
    W, D = 43, 43
    c = W // 2
    SEA = 6
    # the living island: a mound of moss and roots, its face and the habitat flowers
    for y in range(0, SEA + 10):
        r = 20 if y < SEA else 20 - (y - SEA) * 1.6
        b.disc(c, c, y, max(r, 2), "minecraft:moss_block" if y >= SEA else "minecraft:mud")
    for k in range(10):
        a = k * math.pi / 5
        for t in range(6, 19):
            b.set(c + round(t * math.cos(a)), SEA + 9 - t // 2, c + round(t * math.sin(a)), "minecraft:mangrove_roots")
    for ex in (c - 4, c + 4):
        b.fill(ex, SEA + 7, c + 9, ex + 1, SEA + 8, c + 11, "minecraft:air")
        b.set(ex, SEA + 7, c + 8, "minecraft:ochre_froglight[axis=y]")
    b.fill(c - 3, SEA + 3, c + 13, c + 3, SEA + 4, c + 15, "minecraft:air")
    # habitat flowers (the gates) and the Quiet Council's ring
    for (x, z) in ((c - 10, c - 6), (c + 10, c - 4), (c, c - 12)):
        b.fill(x, SEA + 6, z, x, SEA + 14, z, "minecraft:mangrove_log[axis=y]")
        b.disc(x, z, SEA + 15, 3, "minecraft:pink_petals[facing=north,flower_amount=4]") if False else b.disc(x, z, SEA + 15, 3, "minecraft:pink_wool")
        b.set(x, SEA + 16, z, "minecraft:shroomlight")
    ring(b, c, c, SEA + 16, 4, "minecraft:mangrove_planks")
    b.chest(c, SEA + 16, c, "south", f"{NS}:chests/krakoa")
    return b


STRUCTURES = [
    dict(id="avengers_mansion", name="Avengers Mansion", build=avengers_mansion, biomes=CITY),
    dict(id="avengers_tower", name="Avengers Tower", build=avengers_tower, biomes=CITY),
    dict(id="baxter_building", name="Baxter Building", build=baxter_building, biomes=CITY),
    dict(id="xavier_institute", name="Xavier's School for Gifted Youngsters", build=xavier_institute, sink=13,
         biomes=["minecraft:forest", "minecraft:plains", "minecraft:birch_forest"]),
    dict(id="sanctum_sanctorum", name="Sanctum Sanctorum", build=sanctum_sanctorum, biomes=CITY),
    dict(id="kamar_taj", name="Kamar-Taj", build=kamar_taj, biomes=["minecraft:taiga", "minecraft:snowy_taiga",
                                                                    "minecraft:windswept_forest"]),
    dict(id="wakanda_palace", name="Birnin Zana, Wakanda", build=wakanda_palace, guardian="killmonger",
         biomes=["minecraft:savanna", "minecraft:jungle", "minecraft:sparse_jungle"]),
    dict(id="castle_doom", name="Castle Doom, Latveria", build=castle_doom, guardian="doctor_doom",
         biomes=["minecraft:taiga", "minecraft:dark_forest", "minecraft:old_growth_spruce_taiga"]),
    dict(id="bifrost_observatory", name="Bifrost Observatory", build=bifrost_observatory, sink=-24,
         adaptation="none", weight=1, guardian="hela", biomes=["minecraft:plains", "minecraft:meadow", "minecraft:ocean"]),
    dict(id="helicarrier", name="S.H.I.E.L.D. Helicarrier", build=helicarrier, sink=-30, adaptation="none", weight=1,
         biomes=["minecraft:ocean", "minecraft:plains", "minecraft:deep_ocean"]),
    dict(id="the_raft", name="The Raft", build=the_raft, sink=9, adaptation="none", weight=1, biomes=OCEAN),
    dict(id="daily_bugle", name="Daily Bugle", build=daily_bugle, biomes=CITY),
    dict(id="oscorp_tower", name="Oscorp Tower", build=oscorp_tower, guardian="green_goblin", biomes=CITY),
    dict(id="savage_land", name="Savage Land", build=savage_land, biomes=["minecraft:jungle", "minecraft:bamboo_jungle"]),
    dict(id="attilan", name="Attilan, Blue Area of the Moon", build=attilan, weight=1,
         biomes=["minecraft:snowy_plains", "minecraft:ice_spikes", "minecraft:desert"]),
    dict(id="knowhere", name="Knowhere", build=knowhere, sink=-24, adaptation="none", weight=1,
         guardian="the_collector", biomes=["minecraft:plains", "minecraft:badlands", "minecraft:ocean"]),
    dict(id="weapon_x", name="Weapon X Facility", build=weapon_x, guardian="sabretooth",
         biomes=["minecraft:snowy_taiga", "minecraft:taiga", "minecraft:snowy_plains"]),
    dict(id="krakoa", name="Krakoa", build=krakoa, sink=7, adaptation="none", weight=1, biomes=OCEAN),
]

LOOT = {
    "avengers_mansion": [(f"{NS}:quinjet_key", 1), (f"{NS}:shield_earpiece", 4), ("minecraft:iron_ingot", 12, 2, 6), ("minecraft:golden_apple", 3), ("minecraft:cooked_beef", 10, 2, 6),
                         ("minecraft:emerald", 8, 1, 4)],
    "avengers_vault": [(f"{NS}:captain_americas_shield", 1), (f"{NS}:mjolnir", 1), (f"{NS}:super_soldier_serum", 2), ("minecraft:diamond", 5, 1, 3), ("minecraft:netherite_scrap", 2), ("minecraft:experience_bottle", 10, 2, 6),
                       ("minecraft:gold_ingot", 10, 2, 6)],
    "stark_lab": [(f"{NS}:arc_reactor", 4), (f"{NS}:iron_man_helmet", 2), (f"{NS}:extremis_injector", 2), (f"{NS}:hulkbuster_key", 1), ("minecraft:redstone", 12, 3, 9), ("minecraft:iron_block", 4, 1, 2), ("minecraft:diamond", 4, 1, 3),
                  ("minecraft:comparator", 6, 1, 2)],
    "ff_lab": [(f"{NS}:cosmic_ray_canister", 4), (f"{NS}:fantastic_four_suit", 2), (f"{NS}:fantasticar_key", 1), (f"{NS}:pym_particles", 3), ("minecraft:redstone", 12, 2, 8), ("minecraft:ender_pearl", 8, 1, 3), ("minecraft:amethyst_shard", 10, 2, 6),
               ("minecraft:diamond", 3, 1, 2)],
    "xavier_school": [(f"{NS}:x_men_suit", 3), (f"{NS}:cyclops_visor", 2), ("minecraft:book", 12, 1, 4), ("minecraft:paper", 10, 2, 6), ("minecraft:cookie", 10, 2, 6),
                      ("minecraft:emerald", 6, 1, 3)],
    "cerebro": [(f"{NS}:mind_stone", 1), (f"{NS}:phoenix_force_ember", 1), (f"{NS}:x_jet_key", 1), ("minecraft:amethyst_shard", 10, 2, 6), ("minecraft:diamond", 4, 1, 3), ("minecraft:experience_bottle", 10, 2, 6)],
    "sanctum_relics": [(f"{NS}:eye_of_agamotto", 1), (f"{NS}:cloak_of_levitation", 1), (f"{NS}:crimson_gem_of_cyttorak", 2), ("minecraft:ender_eye", 6, 1, 2), ("minecraft:amethyst_shard", 10, 2, 6), ("minecraft:totem_of_undying", 1),
                       ("minecraft:experience_bottle", 10, 2, 6)],
    "sanctum_library": [(f"{NS}:book_of_the_vishanti", 2), (f"{NS}:the_darkhold", 1), ("minecraft:book", 14, 2, 6), ("minecraft:enchanted_book", 3), ("minecraft:lapis_lazuli", 10, 2, 8)],
    "kamar_taj": [(f"{NS}:sorcerer_boots", 3), (f"{NS}:sorcerer_trousers", 3), (f"{NS}:time_stone", 1), ("minecraft:book", 10, 1, 4), ("minecraft:lapis_lazuli", 10, 2, 8), ("minecraft:ender_pearl", 6, 1, 2),
                  ("minecraft:experience_bottle", 8, 2, 5)],
    "wakanda_vault": [(f"{NS}:black_panther_claws", 2), (f"{NS}:panther_mask", 2), (f"{NS}:heart_shaped_herb", 4), ("minecraft:amethyst_shard", 14, 3, 9), ("minecraft:diamond", 5, 1, 3), ("minecraft:gold_ingot", 10, 2, 6),
                      ("minecraft:netherite_scrap", 2)],
    "wakanda_lab": [(f"{NS}:wakandan_submarine_key", 1), (f"{NS}:royal_talon_fighter_key", 1), ("minecraft:amethyst_cluster", 6, 1, 3), ("minecraft:redstone", 10, 2, 6), ("minecraft:diamond", 3, 1, 2)],
    "doom_armory": [(f"{NS}:doom_mask", 2), (f"{NS}:doom_tunic", 2), (f"{NS}:doom_leggings", 2), (f"{NS}:doom_boots", 2), ("minecraft:iron_ingot", 12, 2, 8), ("minecraft:netherite_scrap", 2), ("minecraft:diamond", 4, 1, 3),
                    ("minecraft:shield", 4)],
    "doom_lab": [(f"{NS}:the_darkhold", 1), (f"{NS}:gamma_bomb_core", 2), ("minecraft:ender_eye", 6, 1, 2), ("minecraft:redstone", 10, 2, 8), ("minecraft:book", 8, 1, 3),
                 ("minecraft:experience_bottle", 10, 2, 6)],
    "asgard": [(f"{NS}:hofund", 2), (f"{NS}:jarnbjorn", 1), (f"{NS}:gungnir", 1), (f"{NS}:stormbreaker", 1), (f"{NS}:thor_helmet", 2), ("minecraft:gold_block", 4, 1, 2), ("minecraft:golden_apple", 6), ("minecraft:enchanted_golden_apple", 1),
               ("minecraft:gold_ingot", 12, 2, 8)],
    "shield_armory": [(f"{NS}:shield_tactical_vest", 4), (f"{NS}:shield_trousers", 4), (f"{NS}:widows_bite", 2), (f"{NS}:hawkeyes_bow", 2), ("minecraft:iron_ingot", 12, 2, 8), ("minecraft:crossbow", 6), ("minecraft:arrow", 10, 4, 12),
                      ("minecraft:shield", 4)],
    "shield_vault": [(f"{NS}:helicarrier_key", 1), (f"{NS}:space_stone", 1), ("minecraft:diamond", 4, 1, 3), ("minecraft:paper", 10, 2, 8), ("minecraft:map", 6),
                     ("minecraft:ender_pearl", 6, 1, 2)],
    "raft_evidence": [(f"{NS}:symbiote_sample", 2), (f"{NS}:goblin_formula", 2), ("minecraft:iron_ingot", 10, 2, 6), ("minecraft:tnt", 4, 1, 2), ("minecraft:iron_sword", 4),
                      ("minecraft:diamond", 2, 1, 2)],
    "jameson_office": [("minecraft:paper", 14, 3, 9), ("minecraft:book", 8, 1, 3), ("minecraft:emerald", 6, 1, 4)],
    "daily_bugle": [("minecraft:paper", 14, 3, 9), ("minecraft:ink_sac", 10, 2, 6), ("minecraft:bread", 8, 1, 3)],
    "oscorp_lab": [(f"{NS}:goblin_formula", 4), (f"{NS}:radioactive_spider", 2), (f"{NS}:symbiote_sample", 2), ("minecraft:slime_ball", 10, 2, 6), ("minecraft:spider_eye", 10, 2, 6), ("minecraft:redstone", 10, 2, 6),
                   ("minecraft:diamond", 3, 1, 2)],
    "goblin_bay": [(f"{NS}:goblin_glider_key", 2), ("minecraft:tnt", 6, 1, 3), ("minecraft:firework_rocket", 10, 2, 6), ("minecraft:pumpkin", 6, 1, 2),
                   ("minecraft:gunpowder", 10, 2, 6)],
    "savage_land": [(f"{NS}:kravens_spear", 2), ("minecraft:bone", 12, 2, 6), ("minecraft:leather", 10, 2, 5), ("minecraft:cooked_beef", 10, 2, 6),
                    ("minecraft:sniffer_egg", 1)],
    "attilan": [(f"{NS}:nega_bands", 2), ("minecraft:prismarine_crystals", 10, 2, 6), ("minecraft:diamond", 4, 1, 3), ("minecraft:experience_bottle", 10, 2, 6)],
    "kree_ruins": [(f"{NS}:universal_weapon", 2), (f"{NS}:kree_warship_key", 1), ("minecraft:iron_ingot", 10, 2, 6), ("minecraft:amethyst_shard", 10, 2, 6), ("minecraft:netherite_scrap", 2)],
    "collector": [(f"{NS}:power_stone", 1), (f"{NS}:reality_stone", 1), (f"{NS}:soul_stone", 1), (f"{NS}:milano_key", 1), ("minecraft:diamond", 5, 1, 3), ("minecraft:emerald", 10, 2, 6), ("minecraft:totem_of_undying", 1),
                  ("minecraft:dragon_breath", 2)],
    "knowhere": [(f"{NS}:ravager_m_ship_key", 1), (f"{NS}:star_lord_mask", 2), ("minecraft:raw_iron", 12, 2, 8), ("minecraft:raw_copper", 12, 2, 8), ("minecraft:raw_gold", 8, 1, 4)],
    "weapon_x": [(f"{NS}:weapon_x_adamantium", 4), (f"{NS}:adamantium_claws", 2), (f"{NS}:wolverine_cowl", 2), ("minecraft:iron_block", 4, 1, 2), ("minecraft:netherite_scrap", 2), ("minecraft:redstone", 10, 2, 6),
                 ("minecraft:experience_bottle", 8, 2, 5)],
    "krakoa": [(f"{NS}:x_men_suit", 3), ("minecraft:glow_berries", 12, 2, 6), ("minecraft:moss_block", 8, 2, 6), ("minecraft:golden_apple", 3),
               ("minecraft:diamond", 3, 1, 2)],
}
