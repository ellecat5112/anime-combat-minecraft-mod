"""DC landmarks, comics and screen.

References (DC Database, dc.fandom.com):
  Wayne Manor / Batcave - Batman's command centre in the caverns under Wayne Manor.
  Arkham Asylum         - the Elizabeth Arkham Asylum on the outskirts of Gotham City.
  Blackgate             - Blackgate Penitentiary on a small island in Gotham Bay.
  Ace Chemicals         - the chemical plant where the Joker was born.
  Fortress of Solitude  - Superman's crystal home in the Arctic, storing Kryptonian relics.
  Daily Planet          - the Metropolis newspaper, its globe on the roof.
  LexCorp Tower         - Lex Luthor's headquarters in Metropolis.
  Kent Farm             - the Kents' farm outside Smallville, Kansas.
  Hall of Justice       - the Justice League's headquarters.
  Watchtower            - the Justice League's satellite in orbit.
  Themyscira            - Paradise Island, home of the Amazons.
  Atlantis              - the sunken kingdom in the North Atlantic.
  Titans Tower          - the Teen Titans' T-shaped tower on a small island.
  Oa                    - the Guardians' world and the Central Power Battery.
  Apokolips             - Darkseid's world of burning Fire Pits.
  S.T.A.R. Labs         - the research labs in Central City, home of the particle accelerator.
  Belle Reve            - the Louisiana prison that runs Task Force X.
"""
import math

from core import Build
from parts import foundation, humanoid_statue, ring, tree
from city import rock_underside, sign, tower

G = 3
NS = "dc"   # the DC pack's namespace
OCEAN = ["minecraft:ocean", "minecraft:lukewarm_ocean", "minecraft:cold_ocean"]
CITY = ["minecraft:plains", "minecraft:sunflower_plains", "minecraft:meadow"]


def wayne_manor():
    b = Build("wayne_manor")
    W, D = 47, 41
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:grass_block", under="minecraft:stone", depth=G + 14)
    Y = G + 13
    st = "minecraft:stone_bricks"
    # the manor
    for (x1, x2, z1, z2, h) in ((c - 9, c + 9, 6, 20, 14), (4, c - 10, 9, 18, 10), (c + 10, W - 5, 9, 18, 10)):
        b.box(x1, Y, z1, x2, Y + h, z2, st, floor="minecraft:dark_oak_planks", ceil="minecraft:dark_oak_planks")
        for y in range(Y + 5, Y + h, 5):
            b.fill(x1 + 1, y, z1 + 1, x2 - 1, y, z2 - 1, "minecraft:dark_oak_planks")
        for x in range(x1 + 2, x2 - 1, 3):
            for y in range(Y + 2, Y + h - 1, 5):
                b.fill(x, y, z2, x, y + 1, z2, "minecraft:glass_pane")
        b.gable_roof(x1, z1, x2, z2, Y + h + 1, "deepslate_tile", axis="x", overhang=1)
    b.air(c - 1, Y + 1, 20, c + 1, Y + 3, 20)
    # the grandfather clock leading down to the Batcave
    b.fill(c + 6, Y + 1, 7, c + 6, Y + 3, 7, "minecraft:dark_oak_planks")
    b.set(c + 6, Y + 2, 8, "minecraft:clock") if False else None
    b.air(c + 5, G, 6, c + 7, Y, 8)
    for y in range(G, Y + 1):
        b.set(c + 5, y, 7, "minecraft:ladder[facing=east]")
    # the Batcave: a cavern with the computer, the Batmobile and the T-rex and penny
    b.air(4, G, 6, W - 5, G + 9, D - 6)
    b.fill(4, G - 1, 6, W - 5, G - 1, D - 6, "minecraft:polished_deepslate")
    for (x, z) in ((6, 8), (W - 7, D - 8), (10, D - 8), (W - 10, 9)):
        b.fill(x, G + 6, z, x, G + 9, z, "minecraft:pointed_dripstone[thickness=tip,vertical_direction=down]") if False else None
        b.fill(x, G + 7, z, x, G + 9, z, "minecraft:dripstone_block")
    b.fill(c - 5, G, 8, c + 5, G + 5, 8, "minecraft:black_concrete")
    b.fill(c - 4, G + 1, 9, c + 4, G + 4, 9, "minecraft:light_blue_stained_glass_pane")
    b.fill(c - 2, G - 1, 20, c + 2, G - 1, 30, "minecraft:gray_concrete")
    b.fill(c - 1, G, 22, c + 1, G, 28, "minecraft:black_concrete")
    b.fill(c - 1, G + 1, 23, c + 1, G + 1, 25, "minecraft:tinted_glass")
    b.disc(9, 28, G, 2, "minecraft:copper_block")          # the giant penny
    b.fill(W - 12, G, 26, W - 7, G + 3, 29, "minecraft:green_terracotta")   # the T-rex
    b.fill(W - 7, G + 3, 26, W - 5, G + 5, 29, "minecraft:green_terracotta")
    b.chest(c - 7, G, 9, "south", f"{NS}:chests/batcave")
    b.chest(c + 7, G, 9, "south", f"{NS}:chests/batcave_armory")
    b.chest(c - 6, Y + 1, 7, "south", f"{NS}:chests/wayne_manor")
    return b


def arkham_asylum():
    b = Build("arkham_asylum")
    W, D = 47, 45
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:podzol", under="minecraft:dirt")
    st = "minecraft:deepslate_bricks"
    b.walls(0, G - 1, 0, W - 1, G + 5, D - 1, st)
    for x in range(0, W, 2):
        b.set(x, G + 6, 0, "minecraft:iron_bars")
        b.set(x, G + 6, D - 1, "minecraft:iron_bars")
    b.air(c - 2, G, D - 1, c + 2, G + 4, D - 1)
    b.fill(c - 3, G + 5, D - 1, c + 3, G + 7, D - 1, "minecraft:iron_bars")
    # the gothic main building with a central tower
    b.box(6, G - 1, 6, W - 7, G + 12, 24, st, floor="minecraft:polished_deepslate", ceil=st)
    for y in (G + 4, G + 8):
        b.fill(7, y, 7, W - 8, y, 23, "minecraft:polished_deepslate")
    for x in range(8, W - 8, 3):
        for y in (G + 2, G + 6, G + 10):
            b.set(x, y, 24, "minecraft:iron_bars")
    b.gable_roof(6, 6, W - 7, 24, G + 13, "deepslate_tile", axis="x", overhang=1)
    b.box(c - 4, G - 1, 2, c + 4, G + 24, 10, st, floor="minecraft:polished_deepslate")
    b.hip_roof(c - 4, 2, c + 4, 10, G + 25, "deepslate_tile", overhang=1)
    b.air(c - 1, G, 24, c + 1, G + 3, 24)
    # cells along the ground floor corridor, the greenhouse
    for x in range(8, W - 8, 4):
        b.fill(x, G, 8, x + 2, G + 3, 8, "minecraft:iron_bars")
    for y in range(G, G + 8):
        b.set(7, y, 23, "minecraft:ladder[facing=north]")
    b.air(7, G + 4, 23, 7, G + 4, 23)
    b.air(7, G + 8, 23, 7, G + 8, 23)
    b.box(4, G - 1, 30, 16, G + 5, 40, "minecraft:glass", floor="minecraft:moss_block")
    for (x, z) in ((7, 33), (12, 37)):
        b.set(x, G, z, "minecraft:big_dripleaf[facing=north,tilt=none]")
    b.chest(8, G + 9, 22, "north", f"{NS}:chests/arkham_records")
    b.chest(W - 9, G, 22, "north", f"{NS}:chests/arkham_evidence")
    b.spawner(c, G, 30, f"{NS}:arkham_inmate", count=2, max_nearby=4)
    b.spawner(c, G + 5, 15, f"{NS}:arkham_inmate", count=2, max_nearby=4)
    return b


def blackgate():
    b = Build("blackgate")
    W, D = 35, 35
    c = W // 2
    SEA = 8
    for y in range(0, SEA + 1):
        b.disc(c, c, y, 16, "minecraft:stone" if y < SEA else "minecraft:gravel")
    b.box(c - 10, SEA, c - 10, c + 10, SEA + 14, c + 10, "minecraft:gray_concrete", floor="minecraft:polished_andesite",
          ceil="minecraft:gray_concrete")
    for y in range(SEA + 5, SEA + 14, 5):
        b.fill(c - 9, y, c - 9, c + 9, y, c + 9, "minecraft:polished_andesite")
    for x in range(c - 8, c + 9, 3):
        for y in (SEA + 2, SEA + 7, SEA + 12):
            b.set(x, y, c + 10, "minecraft:iron_bars")
    for (x, z) in ((c - 10, c - 10), (c + 10, c - 10), (c - 10, c + 10), (c + 10, c + 10)):
        b.fill(x, SEA, z, x, SEA + 18, z, "minecraft:polished_andesite")
        b.set(x, SEA + 19, z, "minecraft:redstone_lamp[lit=true]")
    b.air(c - 1, SEA + 1, c + 10, c + 1, SEA + 3, c + 10)
    b.fill(c - 1, SEA, c + 11, c + 1, SEA, D - 1, "minecraft:oak_planks")
    for y in range(SEA + 1, SEA + 14):
        b.set(c - 9, y, c - 9, "minecraft:ladder[facing=south]")
    for y in (SEA + 5, SEA + 10):
        b.air(c - 9, y, c - 9, c - 9, y, c - 9)
    b.chest(c + 8, SEA + 1, c - 9, "south", f"{NS}:chests/blackgate")
    b.spawner(c, SEA + 6, c, f"{NS}:blackgate_inmate", count=2, max_nearby=4)
    return b


def ace_chemicals():
    b = Build("ace_chemicals")
    W, D = 45, 41
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:gray_concrete", under="minecraft:stone")
    b.box(4, G - 1, 4, 24, G + 10, 20, "minecraft:light_gray_concrete", floor="minecraft:gray_concrete")
    sign(b, "ACE", 8, G + 16, 4, "minecraft:red_concrete")
    b.fill(6, G + 11, 4, 18, G + 11, 4, "minecraft:iron_bars")
    # tanks, catwalks and the vat of chemicals
    for (x, z) in ((30, 8), (38, 8), (30, 18), (38, 18)):
        b.cylinder(x, z, G - 1, G + 10, 3, "minecraft:white_concrete")
        b.disc(x, z, G + 11, 3, "minecraft:white_concrete")
    b.fill(27, G + 11, 8, 41, G + 11, 8, "minecraft:iron_trapdoor[facing=north,half=top,open=false]")
    b.fill(30, G + 11, 8, 30, G + 11, 18, "minecraft:iron_trapdoor[facing=north,half=top,open=false]")
    b.fill(12, G - 2, 27, 30, G - 1, 36, "minecraft:green_stained_glass")
    b.fill(13, G - 1, 28, 29, G - 1, 35, "minecraft:lime_concrete")
    b.walls(11, G - 1, 26, 31, G, 37, "minecraft:iron_bars")
    b.fill(20, G + 6, 24, 20, G + 6, 31, "minecraft:iron_trapdoor[facing=north,half=top,open=false]")
    for (x, z) in ((6, 28), (6, 34), (38, 30)):
        b.fill(x, G - 1, z, x, G + 14, z, "minecraft:bricks")
        b.set(x, G + 15, z, "minecraft:campfire[lit=true,signal_fire=true,facing=north]")
    b.chest(6, G, 6, "south", f"{NS}:chests/ace_chemicals")
    b.spawner(22, G, 15, f"{NS}:joker_henchman", count=2, max_nearby=4)
    return b


def fortress_of_solitude():
    b = Build("fortress_of_solitude")
    W, D = 45, 45
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:snow_block", under="minecraft:packed_ice")
    # leaning crystal spires around a hall
    for k in range(14):
        a = k * 2 * math.pi / 14
        x, z = c + round(14 * math.cos(a)), c + round(14 * math.sin(a))
        h = 18 + (k * 7) % 13
        lean = (round(-math.cos(a)), round(-math.sin(a)))
        for i in range(h):
            r = 1.8 * (1 - i / h) + 0.4
            b.disc(x + lean[0] * i // 6, z + lean[1] * i // 6, G - 1 + i, r, "minecraft:white_stained_glass" if i % 4 else "minecraft:light_blue_stained_glass")
    b.disc(c, c, G - 1, 12, "minecraft:packed_ice")
    for k in range(8):
        a = k * math.pi / 4
        x, z = c + round(8 * math.cos(a)), c + round(8 * math.sin(a))
        b.fill(x, G, z, x, G + 10, z, "minecraft:white_stained_glass")
    # Jor-El's console, the Kandor bottle, the House of El crest
    b.fill(c - 2, G, c - 2, c + 2, G, c + 2, "minecraft:quartz_block")
    b.set(c, G + 1, c, "minecraft:sea_lantern")
    b.set(c + 4, G, c, "minecraft:glass")
    b.set(c + 4, G + 1, c, "minecraft:light_blue_stained_glass")
    rows = [".#####.", "#.....#", "#.####.", ".#....#", "..####.", "...#..."]   # stylised S shield
    b.pixels(rows, (c - 3, G + 9, c - 12), (1, 0, 0), (0, -1, 0), {"#": "minecraft:red_concrete"})
    b.chest(c - 3, G, c + 3, "north", f"{NS}:chests/fortress_relics")
    b.chest(c + 3, G, c - 3, "south", f"{NS}:chests/kryptonian_armory")
    return b


def daily_planet():
    b = Build("daily_planet")
    W, D = 25, 25
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:smooth_stone", under="minecraft:stone")
    tower(b, 2, 2, W - 3, D - 3, G - 1, 38, "minecraft:smooth_sandstone", "minecraft:glass_pane")
    tower(b, 6, 6, W - 7, D - 7, G + 38, 6, "minecraft:smooth_sandstone", "minecraft:glass_pane")
    # the globe with its ring on the roof
    b.dome(c, c, G + 46, 5, "minecraft:gold_block", ry=5) if False else None
    for x in range(c - 5, c + 6):
        for y in range(-5, 6):
            for z in range(c - 5, c + 6):
                d = math.sqrt((x - c) ** 2 + y * y + (z - c) ** 2)
                if 4.3 < d <= 5.3:
                    b.set(x, G + 51 + y, z, "minecraft:gold_block")
    ring(b, c, c, G + 51, 7, "minecraft:gold_block")
    b.fill(c, G + 45, c, c, G + 46, c, "minecraft:iron_bars")
    sign(b, "PLANET", 0, G + 43, c + 7, "minecraft:white_concrete") if False else None
    b.air(c - 1, G, D - 3, c + 1, G + 2, D - 3)
    b.chest(4, G + 32, 4, "south", f"{NS}:chests/daily_planet")
    b.chest(4, G, 4, "south", f"{NS}:chests/daily_planet")
    return b


def lexcorp_tower():
    G = 13   # deep enough for the basement
    b = Build("lexcorp_tower")
    W, D = 27, 27
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:smooth_stone", under="minecraft:stone", depth=G)
    tower(b, c - 8, c - 8, c + 8, c + 8, G - 1, 36, "minecraft:black_concrete", "minecraft:gray_stained_glass")
    tower(b, c - 6, c - 6, c + 6, c + 6, G + 36, 12, "minecraft:black_concrete", "minecraft:green_stained_glass")
    sign(b, "LEX", c - 5, G + 33, c + 9, "minecraft:lime_concrete")
    b.fill(c, G + 49, c, c, G + 54, c, "minecraft:lightning_rod")
    b.air(c - 1, G, c + 8, c + 1, G + 2, c + 8)
    # the kryptonite vault and Lex's penthouse
    b.fill(c - 6, G - 6, c - 6, c + 6, G - 2, c + 6, "minecraft:air")
    b.walls(c - 7, G - 7, c - 7, c + 7, G - 1, c + 7, "minecraft:iron_block")
    b.fill(c - 7, G - 7, c - 7, c + 7, G - 7, c + 7, "minecraft:iron_block")
    b.set(c, G - 6, c, "minecraft:emerald_block")
    for y in range(G - 6, G):
        b.set(c - 6, y, c - 6, "minecraft:ladder[facing=south]")
    b.chest(c + 4, G - 6, c - 5, "south", f"{NS}:chests/lexcorp_vault")
    b.chest(c - 4, G + 37, c - 5, "south", f"{NS}:chests/lex_penthouse")
    b.spawner(c + 5, G, c + 5, f"{NS}:lexcorp_guard", count=2, max_nearby=4)
    return b


def kent_farm():
    G = 13   # deep enough for the basement
    b = Build("kent_farm")
    W, D = 41, 37
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:grass_block", under="minecraft:dirt", depth=G)
    # the white farmhouse with a porch, the red barn, wheat and corn
    b.box(4, G - 1, 4, 14, G + 7, 12, "minecraft:white_concrete", floor="minecraft:oak_planks", ceil="minecraft:oak_planks")
    b.fill(5, G + 3, 5, 13, G + 3, 11, "minecraft:oak_planks")
    b.gable_roof(4, 4, 14, 12, G + 8, "dark_oak", axis="x", overhang=1) if False else \
        b.gable_roof(4, 4, 14, 12, G + 8, "deepslate_tile", axis="x", overhang=1)
    b.fill(4, G - 1, 13, 14, G - 1, 15, "minecraft:oak_planks")
    for x in (4, 9, 14):
        b.fill(x, G, 15, x, G + 2, 15, "minecraft:oak_fence")
    b.fill(4, G + 3, 13, 14, G + 3, 15, "minecraft:oak_slab[type=bottom]")
    b.air(9, G, 12, 9, G + 1, 12)
    b.box(24, G - 1, 4, 36, G + 8, 16, "minecraft:red_terracotta", floor="minecraft:hay_block")
    b.gable_roof(24, 4, 36, 16, G + 9, "deepslate_tile", axis="z", overhang=1)
    b.air(28, G, 16, 32, G + 4, 16)
    for (x, z) in ((26, 6), (34, 6)):
        b.fill(x, G, z, x + 1, G + 1, z + 1, "minecraft:hay_block")
    for x in range(4, 36):
        for z in range(22, 34):
            b.set(x, G - 1, z, "minecraft:farmland[moisture=7]" if (x % 4) else "minecraft:water")
            if x % 4:
                b.set(x, G, z, "minecraft:wheat[age=7]" if x < 20 else "minecraft:carrots[age=7]")
    # the storm cellar holding the ship that brought Kal-El
    b.air(16, G - 5, 4, 21, G - 2, 9)
    b.fill(16, G - 6, 4, 21, G - 6, 9, "minecraft:stone")
    b.fill(18, G - 5, 6, 19, G - 4, 7, "minecraft:light_gray_concrete")
    b.set(18, G - 3, 6, "minecraft:light_blue_stained_glass")
    for y in range(G - 5, G):
        b.set(16, y, 4, "minecraft:ladder[facing=south]")
    b.chest(21, G - 5, 9, "west", f"{NS}:chests/kent_cellar")
    b.chest(5, G, 5, "south", f"{NS}:chests/kent_farmhouse")
    return b


def hall_of_justice():
    b = Build("hall_of_justice")
    W, D = 45, 37
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:smooth_stone", under="minecraft:stone")
    wall = "minecraft:smooth_quartz"
    # columned front, the great central dome
    b.box(6, G - 1, 6, W - 7, G + 12, 26, wall, floor="minecraft:polished_diorite", ceil=wall)
    for x in range(7, W - 7, 3):
        b.fill(x, G, 27, x, G + 12, 27, "minecraft:quartz_pillar[axis=y]")
    b.fill(6, G + 13, 27, W - 7, G + 13, 28, wall)
    for i in range(4):
        b.fill(6 + i * 2, G + 14 + i, 27, W - 7 - i * 2, G + 14 + i, 28, "minecraft:smooth_quartz")
    b.dome(c, 16, G + 13, 9, "minecraft:light_blue_terracotta", ry=8)
    b.air(c - 2, G, 26, c + 2, G + 5, 26)
    for i in range(4):
        b.fill(c - 6, G - 1 + i, D - 1 - i, c + 6, G - 1 + i, D - 1 - i, "minecraft:quartz_stairs[facing=north]") if False else None
    # statues of the founding members along the hall
    for k, x in enumerate(range(9, W - 9, 6)):
        humanoid_statue(b, x, G, 10, 9, facing="south", stone="minecraft:polished_diorite", dark="minecraft:polished_andesite")
    b.set(c, G, 16, "minecraft:lectern[facing=south,has_book=false]")
    b.chest(8, G, 24, "north", f"{NS}:chests/hall_of_justice")
    b.chest(W - 9, G, 24, "north", f"{NS}:chests/justice_trophies")
    return b


def watchtower():
    b = Build("watchtower")
    W, D = 47, 47
    c = W // 2
    # the satellite: a central hub with a ring, spokes and the great window onto Earth
    b.cylinder(c, c, 6, 16, 8, "minecraft:light_gray_concrete")
    b.disc(c, c, 6, 7, "minecraft:polished_andesite")
    b.disc(c, c, 11, 7, "minecraft:polished_andesite")
    b.dome(c, c, 17, 8, "minecraft:light_blue_stained_glass", ry=5)
    for k in range(4):
        a = k * math.pi / 2
        for t in range(8, 21):
            x, z = c + round(t * math.cos(a)), c + round(t * math.sin(a))
            b.fill(x, 9, z, x, 11, z, "minecraft:light_gray_concrete")
            b.set(x, 10, z, "minecraft:sea_lantern")
    for y in range(8, 13):
        b.disc(c, c, y, 21, "minecraft:white_concrete", ring=True, thick=2)
    b.disc(c, c, 10, 20, "minecraft:light_blue_stained_glass", ring=True)
    # the round table with seven seats and the teleporter
    b.disc(c, c, 12, 3, "minecraft:polished_andesite")
    for k in range(7):
        a = k * 2 * math.pi / 7
        b.set(c + round(4 * math.cos(a)), 12, c + round(4 * math.sin(a)), "minecraft:quartz_stairs[facing=north]")
    b.disc(c, c, 7, 2, "minecraft:end_rod[facing=up]") if False else b.disc(c, c, 6, 2, "minecraft:sea_lantern")
    b.air(c - 4, 7, c - 4, c + 4, 10, c + 4)
    for y in range(7, 12):
        b.set(c + 6, y, c, "minecraft:ladder[facing=west]")
    b.air(c + 6, 11, c, c + 6, 11, c)
    b.chest(c - 5, 7, c, "east", f"{NS}:chests/watchtower")
    b.chest(c + 3, 12, c + 3, "west", f"{NS}:chests/watchtower")
    return b


def themyscira():
    b = Build("themyscira")
    W, D = 49, 49
    c = W // 2
    SEA = 6
    for y in range(0, SEA + 3):
        r = 22 if y < SEA else 22 - (y - SEA) * 1.5
        b.disc(c, c, y, r, "minecraft:sand" if y == SEA - 1 else ("minecraft:grass_block" if y >= SEA else "minecraft:stone"))
    T = SEA + 3
    b.disc(c, c, T - 1, 17, "minecraft:grass_block")
    st = "minecraft:smooth_quartz"
    # the temple of the Amazons: columns, pediment, the Amazon arena
    b.fill(c - 8, T - 1, c - 14, c + 8, T, c - 4, st)
    for x in range(c - 8, c + 9, 2):
        for z in (c - 14, c - 4):
            b.fill(x, T + 1, z, x, T + 8, z, "minecraft:quartz_pillar[axis=y]")
    b.fill(c - 9, T + 9, c - 15, c + 9, T + 9, c - 3, st)
    for i in range(4):
        b.fill(c - 9 + i * 2, T + 10 + i, c - 15, c + 9 - i * 2, T + 10 + i, c - 3, st)
    humanoid_statue(b, c, T + 1, c - 9, 10, facing="south", stone="minecraft:gold_block", dark="minecraft:gold_block")
    b.disc(c, c + 8, T - 1, 7, "minecraft:sand")
    b.disc(c, c + 8, T, 8, st, ring=True)
    b.disc(c, c + 8, T + 1, 8, st, ring=True)
    for (x, z) in ((c - 14, c + 4), (c + 14, c + 2), (c - 10, c + 13)):
        tree(b, x, T, z, log="minecraft:birch_log", leaves="minecraft:birch_leaves", height=6, radius=2, seed=x + z)
    b.chest(c - 6, T + 1, c - 12, "south", f"{NS}:chests/themyscira_temple")
    b.chest(c + 6, T + 1, c - 12, "south", f"{NS}:chests/amazon_armory")
    b.spawner(c - 5, T, c + 8, f"{NS}:amazon_warrior", count=2, max_nearby=4)
    return b


def atlantis():
    b = Build("atlantis")
    W, D = 45, 45
    c = W // 2
    # built on the sea floor: a glowing domed city
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:sand", under="minecraft:sandstone")
    pr = "minecraft:prismarine_bricks"
    b.dome(c, c, G - 1, 20, "minecraft:light_blue_stained_glass", ry=14, inside=None)
    for (x, z, h) in ((c, c, 20), (c - 9, c - 6, 12), (c + 9, c - 6, 13), (c - 7, c + 9, 11), (c + 8, c + 8, 12)):
        b.cylinder(x, z, G - 1, G + h, 2, pr, inside=None)
        b.cone(x, z, G + h + 1, 3, 4, "minecraft:dark_prismarine")
        b.set(x, G + h + 5, z, "minecraft:sea_lantern")
    b.disc(c, c, G - 1, 6, "minecraft:dark_prismarine")
    b.fill(c - 1, G, c - 1, c + 1, G + 1, c + 1, "minecraft:gold_block")
    b.set(c, G + 2, c, "minecraft:trident") if False else b.set(c, G + 2, c, "minecraft:conduit")
    for k in range(10):
        a = k * math.pi / 5
        b.set(c + round(15 * math.cos(a)), G, c + round(15 * math.sin(a)), "minecraft:sea_lantern")
    b.chest(c + 3, G, c + 3, "west", f"{NS}:chests/atlantis_throne")
    b.chest(c - 9, G, c - 3, "south", f"{NS}:chests/atlantis")
    b.spawner(c - 10, G, c + 3, f"{NS}:atlantean_soldier", count=2, max_nearby=4)
    return b


def titans_tower():
    b = Build("titans_tower")
    W, D = 35, 35
    c = W // 2
    SEA = 6
    for y in range(0, SEA + 2):
        b.disc(c, c, y, 15 - max(0, y - SEA) * 2, "minecraft:stone" if y < SEA else "minecraft:grass_block")
    T = SEA + 2
    glass, frame = "minecraft:light_blue_stained_glass", "minecraft:white_concrete"
    # the T: a stem and a crossbar on top
    tower(b, c - 4, c - 4, c + 4, c + 4, T - 1, 26, frame, glass)
    tower(b, c - 4, c - 14, c + 4, c + 14, T + 25, 7, frame, glass)
    b.air(c - 1, T, c + 4, c + 1, T + 2, c + 4)
    b.fill(c - 1, T - 1, c + 5, c + 1, T - 1, D - 1, "minecraft:smooth_stone")
    b.chest(c - 2, T + 26, c - 12, "south", f"{NS}:chests/titans_tower")
    b.chest(c + 2, T, c - 2, "west", f"{NS}:chests/titans_tower")
    return b


def oa():
    b = Build("oa")
    W, D = 39, 39
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:green_terracotta", under="minecraft:stone")
    # the Central Power Battery: a giant green lantern on a citadel, guardians' towers around
    b.fill(c - 8, G - 1, c - 8, c + 8, G + 3, c + 8, "minecraft:polished_blackstone")
    b.cylinder(c, c, G + 4, G + 22, 6, "minecraft:lime_stained_glass")
    b.disc(c, c, G + 4, 6, "minecraft:emerald_block")
    b.disc(c, c, G + 23, 7, "minecraft:polished_blackstone")
    b.disc(c, c, G + 3, 7, "minecraft:polished_blackstone")
    for k in range(4):
        a = k * math.pi / 2
        x, z = c + round(6.5 * math.cos(a)), c + round(6.5 * math.sin(a))
        b.fill(x, G + 4, z, x, G + 22, z, "minecraft:polished_blackstone")
    b.fill(c, G + 5, c, c, G + 21, c, "minecraft:lime_stained_glass")
    b.fill(c, G + 8, c, c, G + 18, c, "minecraft:ochre_froglight[axis=y]") if False else b.fill(c, G + 8, c, c, G + 18, c, "minecraft:verdant_froglight[axis=y]")
    for (x, z) in ((3, 3), (W - 4, 3), (3, D - 4), (W - 4, D - 4)):
        b.cylinder(x, z, G - 1, G + 16, 2, "minecraft:polished_blackstone")
        b.cone(x, z, G + 17, 3, 6, "minecraft:emerald_block")
    for i in range(4):
        b.fill(c - 2, G - 1 + i, c + 9 + i, c + 2, G - 1 + i, c + 9 + i, "minecraft:polished_blackstone_stairs[facing=north]") if False else None
    b.chest(c - 7, G + 4, c - 7, "south", f"{NS}:chests/oa")
    b.chest(c + 7, G + 4, c + 7, "north", f"{NS}:chests/lantern_relics")
    return b


def apokolips_fire_pit():
    b = Build("apokolips_fire_pit")
    W, D = 45, 45
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:blackstone", under="minecraft:netherrack", depth=G + 6)
    Y = G + 5
    # the Fire Pit and the towers of Darkseid's citadel
    for x in range(W):
        for z in range(D):
            d = math.hypot(x - c, z - 30)
            if d < 9:
                b.air(x, G + 1, z, x, Y + 1, z)
                b.set(x, G, z, "minecraft:lava" if d < 7 else "minecraft:magma_block")
    for (x, z, h) in ((6, 6, 30), (16, 4, 24), (W - 7, 6, 32), (W - 16, 4, 22), (c, 8, 38)):
        r = 4 if h > 30 else 3
        b.fill(x - r, Y, z - r, x + r, Y + h, z + r, "minecraft:polished_blackstone_bricks")
        b.fill(x - r + 1, Y + h + 1, z - r + 1, x + r - 1, Y + h + 4, z + r - 1, "minecraft:polished_blackstone_bricks")
        for y in range(Y + 3, Y + h, 4):
            b.set(x, y, z + r, "minecraft:orange_stained_glass")
    humanoid_statue(b, c, Y + 1, 18, 16, facing="south", stone="minecraft:polished_blackstone", dark="minecraft:blackstone")
    for (x, z) in ((10, 20), (W - 11, 20), (c - 12, 36), (c + 12, 36)):
        b.set(x, Y + 1, z, "minecraft:campfire[lit=true,signal_fire=true,facing=north]")
    b.chest(c + 3, Y + 1, 12, "south", f"{NS}:chests/apokolips")
    b.spawner(c - 6, Y + 1, 16, f"{NS}:parademon", count=2, max_nearby=5)
    b.spawner(c + 6, Y + 1, 16, f"{NS}:parademon", count=2, max_nearby=5)
    return b


def star_labs():
    b = Build("star_labs")
    W, D = 41, 41
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:smooth_stone", under="minecraft:stone")
    # the round main building, the particle accelerator ring under the grounds
    b.cylinder(c, c, G - 1, G + 14, 10, "minecraft:white_concrete")
    for y in range(G + 1, G + 14, 4):
        b.disc(c, c, y, 10, "minecraft:light_blue_stained_glass", ring=True)
    for y in (G + 4, G + 8, G + 12):
        b.disc(c, c, y, 9, "minecraft:smooth_quartz")
        b.air(c - 8, y, c, c - 7, y, c)
    b.disc(c, c, G + 15, 10, "minecraft:light_gray_concrete")
    b.cylinder(c, c, G + 15, G + 20, 5, "minecraft:light_blue_stained_glass")
    b.disc(c, c, G + 21, 5, "minecraft:white_concrete")
    sign(b, "STAR", c - 7, G + 25, c + 6, "minecraft:red_concrete") if False else None
    for y in range(G, G + 13):
        b.set(c - 8, y, c, "minecraft:ladder[facing=east]")
    b.air(c - 1, G, c + 10, c + 1, G + 2, c + 10)
    for k in range(40):
        a = k * math.pi / 20
        b.set(c + round(17 * math.cos(a)), G - 1, c + round(17 * math.sin(a)), "minecraft:light_blue_concrete")
    b.chest(c + 5, G, c - 5, "south", f"{NS}:chests/star_labs")
    b.chest(c - 5, G + 13, c + 5, "north", f"{NS}:chests/star_labs_cortex")
    return b


def belle_reve():
    b = Build("belle_reve")
    W, D = 43, 43
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:mud", under="minecraft:dirt")
    for (x, z) in ((5, 5), (8, D - 8), (W - 6, 12), (W - 8, D - 6)):
        b.fill(x - 2, G - 1, z - 2, x + 2, G - 1, z + 2, "minecraft:water")
        tree(b, x + 3, G, z, log="minecraft:mangrove_log", leaves="minecraft:mangrove_leaves", height=6, radius=2, seed=x)
    b.box(c - 13, G - 1, c - 11, c + 13, G + 11, c + 11, "minecraft:gray_concrete", floor="minecraft:polished_andesite",
          ceil="minecraft:gray_concrete")
    b.fill(c - 12, G + 5, c - 10, c + 12, G + 5, c + 10, "minecraft:polished_andesite")
    for x in range(c - 11, c + 12, 3):
        for y in (G + 2, G + 8):
            b.set(x, y, c + 11, "minecraft:iron_bars")
    b.box(c - 3, G - 1, c - 3, c + 3, G + 4, c + 3, "minecraft:iron_block")
    b.air(c, G, c + 3, c, G + 1, c + 3)
    for (x, z) in ((c - 13, c - 11), (c + 13, c - 11), (c - 13, c + 11), (c + 13, c + 11)):
        b.fill(x, G + 11, z, x, G + 16, z, "minecraft:polished_andesite")
        b.set(x, G + 17, z, "minecraft:redstone_lamp[lit=true]")
    b.air(c - 1, G, c + 11, c + 1, G + 3, c + 11)
    for y in range(G, G + 5):
        b.set(c - 12, y, c - 10, "minecraft:ladder[facing=south]")
    b.air(c - 12, G + 5, c - 10, c - 12, G + 5, c - 10)
    b.chest(c, G, c - 2, "south", f"{NS}:chests/task_force_x")
    b.chest(c + 10, G + 6, c - 9, "south", f"{NS}:chests/belle_reve")
    b.spawner(c - 8, G, c + 6, f"{NS}:belle_reve_guard", count=2, max_nearby=4)
    return b


STRUCTURES = [
    dict(id="wayne_manor", name="Wayne Manor and the Batcave", build=wayne_manor, sink=G + 14,
         biomes=["minecraft:forest", "minecraft:dark_forest", "minecraft:plains"]),
    dict(id="arkham_asylum", name="Arkham Asylum", build=arkham_asylum, guardian="joker",
         biomes=["minecraft:dark_forest", "minecraft:swamp", "minecraft:taiga"]),
    dict(id="blackgate", name="Blackgate Penitentiary", build=blackgate, sink=9, adaptation="none", weight=1, biomes=OCEAN),
    dict(id="ace_chemicals", name="Ace Chemicals", build=ace_chemicals, biomes=CITY + ["minecraft:swamp"]),
    dict(id="fortress_of_solitude", name="Fortress of Solitude", build=fortress_of_solitude, weight=1,
         biomes=["minecraft:snowy_plains", "minecraft:ice_spikes", "minecraft:frozen_ocean"]),
    dict(id="daily_planet", name="Daily Planet", build=daily_planet, biomes=CITY),
    dict(id="lexcorp_tower", name="LexCorp Tower", build=lexcorp_tower, sink=13, guardian="lex_luthor", biomes=CITY),
    dict(id="kent_farm", name="Kent Farm, Smallville", build=kent_farm, sink=13, biomes=["minecraft:plains", "minecraft:sunflower_plains"]),
    dict(id="hall_of_justice", name="Hall of Justice", build=hall_of_justice, biomes=CITY),
    dict(id="watchtower", name="Justice League Watchtower", build=watchtower, sink=-30, adaptation="none", weight=1,
         biomes=["minecraft:plains", "minecraft:ocean", "minecraft:desert"]),
    dict(id="themyscira", name="Themyscira", build=themyscira, sink=9, adaptation="none", weight=1, guardian="ares_dc",
         biomes=["minecraft:warm_ocean", "minecraft:lukewarm_ocean", "minecraft:ocean"]),
    dict(id="atlantis", name="Atlantis", build=atlantis, sink=-1, adaptation="none", weight=1, guardian="black_manta",
         biomes=["minecraft:deep_ocean", "minecraft:deep_lukewarm_ocean", "minecraft:deep_cold_ocean"]),
    dict(id="titans_tower", name="Titans Tower", build=titans_tower, sink=7, adaptation="none", weight=1,
         guardian="deathstroke", biomes=OCEAN),
    dict(id="oa", name="Oa and the Central Power Battery", build=oa, weight=1, guardian="sinestro",
         biomes=["minecraft:plains", "minecraft:savanna", "minecraft:badlands"]),
    dict(id="apokolips_fire_pit", name="Apokolips Fire Pits", build=apokolips_fire_pit, sink=G + 6, weight=1,
         guardian="darkseid", biomes=["minecraft:badlands", "minecraft:desert", "minecraft:savanna"]),
    dict(id="star_labs", name="S.T.A.R. Labs", build=star_labs, guardian="reverse_flash", biomes=CITY),
    dict(id="belle_reve", name="Belle Reve Penitentiary", build=belle_reve, guardian="amanda_waller",
         biomes=["minecraft:swamp", "minecraft:mangrove_swamp"]),
]

LOOT = {
    "batcave": [("minecraft:redstone", 12, 2, 8), ("minecraft:iron_ingot", 12, 2, 6), ("minecraft:diamond", 4, 1, 3),
                ("minecraft:ender_pearl", 6, 1, 2),
        ("dc:batarang", 10, 2, 6), ("dc:batrope", 6), ("dc:bat_signal", 2)],
    "batcave_armory": [("minecraft:crossbow", 6), ("minecraft:arrow", 10, 4, 12), ("minecraft:netherite_scrap", 2),
                       ("minecraft:shield", 4),
        ("dc:batarang", 12, 3, 8), ("dc:bo_staff", 4), ("dc:batcomputer", 1)],
    "wayne_manor": [("minecraft:gold_ingot", 12, 2, 6), ("minecraft:emerald", 10, 2, 6), ("minecraft:book", 8, 1, 3),
                    ("minecraft:cake", 3),
        ("dc:batarang", 6, 1, 4)],
    "arkham_records": [("minecraft:paper", 14, 3, 9), ("minecraft:book", 10, 1, 3), ("minecraft:writable_book", 4),
        ("dc:scarecrows_fear_toxin", 3)],
    "arkham_evidence": [("minecraft:tnt", 4, 1, 2), ("minecraft:spider_eye", 8, 1, 4), ("minecraft:iron_sword", 4),
                        ("minecraft:fermented_spider_eye", 6, 1, 3),
        ("dc:joker_venom", 5, 1, 2), ("dc:scarecrows_fear_toxin", 4), ("dc:catwoman_whip", 2), ("dc:bane_mask", 1), ("dc:venom", 3, 1, 2)],
    "blackgate": [("minecraft:iron_ingot", 10, 2, 6), ("minecraft:bread", 10, 2, 5), ("minecraft:iron_sword", 4),
        ("dc:venom", 3)],
    "ace_chemicals": [("minecraft:slime_ball", 10, 2, 6), ("minecraft:glowstone_dust", 10, 2, 6), ("minecraft:redstone", 10, 2, 6),
                      ("minecraft:fermented_spider_eye", 6, 1, 3),
        ("dc:joker_venom", 8, 1, 3)],
    "fortress_relics": [("minecraft:diamond", 6, 1, 3), ("minecraft:end_crystal", 2), ("minecraft:experience_bottle", 12, 2, 6),
                        ("minecraft:emerald", 8, 2, 5),
        ("dc:sunstone", 6, 1, 2), ("dc:kryptonite", 4, 1, 2), ("dc:blue_kryptonite", 2), ("dc:gold_kryptonite", 1), ("dc:red_kryptonite", 2)],
    "kryptonian_armory": [("minecraft:netherite_scrap", 3), ("minecraft:diamond", 4, 1, 3), ("minecraft:iron_block", 4, 1, 2),
        ("dc:phantom_zone_projector", 2), ("dc:sunstone", 4)],
    "daily_planet": [("minecraft:paper", 14, 3, 9), ("minecraft:book", 8, 1, 3), ("minecraft:emerald", 6, 1, 3)],
    "lexcorp_vault": [("minecraft:emerald_block", 4, 1, 2), ("minecraft:diamond", 5, 1, 3), ("minecraft:gold_ingot", 10, 2, 6),
                      ("minecraft:netherite_scrap", 2),
        ("dc:kryptonite", 8, 1, 3), ("dc:kryptonite_shard", 8, 1, 4), ("dc:kryptonite_spear", 1), ("dc:red_kryptonite", 2)],
    "lex_penthouse": [("minecraft:gold_ingot", 12, 2, 8), ("minecraft:emerald", 10, 2, 6), ("minecraft:book", 6, 1, 3),
        ("dc:kryptonite_shard", 4, 1, 2)],
    "kent_cellar": [("minecraft:iron_ingot", 10, 2, 5), ("minecraft:diamond", 3, 1, 2), ("minecraft:experience_bottle", 8, 2, 5),
        ("dc:kryptonite_shard", 2), ("dc:sunstone", 3)],
    "kent_farmhouse": [("minecraft:bread", 14, 2, 6), ("minecraft:apple", 10, 2, 6), ("minecraft:pumpkin_pie", 8, 1, 3),
                       ("minecraft:milk_bucket", 4)],
    "hall_of_justice": [("minecraft:golden_apple", 4), ("minecraft:diamond", 4, 1, 3), ("minecraft:experience_bottle", 10, 2, 6),
        ("dc:justice_league_signal_device", 4), ("dc:batarang", 4, 1, 4)],
    "justice_trophies": [("minecraft:gold_block", 3, 1, 2), ("minecraft:totem_of_undying", 1), ("minecraft:emerald", 10, 2, 6),
        ("dc:lasso_of_truth", 1), ("dc:green_lantern_ring", 1), ("dc:trident_of_neptune", 1), ("dc:wonder_woman_tiara", 2)],
    "watchtower": [("minecraft:diamond", 5, 1, 3), ("minecraft:ender_pearl", 8, 1, 3), ("minecraft:experience_bottle", 12, 2, 6),
                   ("minecraft:enchanted_golden_apple", 1),
        ("dc:justice_league_teleporter", 2), ("dc:justice_league_signal_device", 4), ("dc:nth_metal", 3, 1, 2), ("dc:legion_flight_ring", 1)],
    "themyscira_temple": [("minecraft:gold_ingot", 12, 2, 8), ("minecraft:golden_apple", 4), ("minecraft:enchanted_golden_apple", 1),
        ("dc:lasso_of_truth", 2), ("dc:bracelets_of_submission", 2), ("dc:sword_of_athena", 1), ("dc:wonder_woman_tiara", 2)],
    "amazon_armory": [("minecraft:bow", 6), ("minecraft:arrow", 10, 4, 12), ("minecraft:iron_sword", 6), ("minecraft:shield", 6),
        ("dc:amazon_shield", 6), ("dc:amazon_helm", 4), ("dc:sword_of_athena", 1)],
    "atlantis_throne": [("minecraft:trident", 3), ("minecraft:heart_of_the_sea", 2), ("minecraft:prismarine_crystals", 10, 2, 6),
                        ("minecraft:diamond", 4, 1, 3),
        ("dc:trident_of_neptune", 2), ("dc:aquaman_crown", 2), ("dc:atlantean_key", 4)],
    "atlantis": [("minecraft:prismarine_shard", 12, 2, 8), ("minecraft:nautilus_shell", 6, 1, 2), ("minecraft:cod", 10, 2, 6),
        ("dc:atlantean_key", 4)],
    "titans_tower": [("minecraft:cooked_chicken", 10, 2, 6), ("minecraft:cake", 4), ("minecraft:iron_ingot", 10, 2, 6),
                     ("minecraft:diamond", 3, 1, 2),
        ("dc:deathstroke_sword", 2), ("dc:bo_staff", 3)],
    "oa": [("minecraft:emerald", 14, 3, 9), ("minecraft:emerald_block", 4, 1, 2), ("minecraft:experience_bottle", 10, 2, 6),
        ("dc:green_lantern_ring", 6), ("dc:green_lantern_power_battery", 3), ("dc:book_of_oa", 2)],
    "lantern_relics": [("minecraft:lantern", 8, 1, 3), ("minecraft:emerald", 10, 2, 6), ("minecraft:diamond", 4, 1, 3),
        ("dc:yellow_lantern_ring", 4), ("dc:red_lantern_ring", 4), ("dc:orange_lantern_ring", 2), ("dc:blue_lantern_ring", 3), ("dc:indigo_lantern_ring", 3), ("dc:violet_lantern_ring", 3), ("dc:star_sapphire", 3), ("dc:black_lantern_ring", 2), ("dc:white_lantern_ring", 1), ("dc:ultraviolet_lantern_ring", 1), ("dc:gold_lantern_ring", 1), ("dc:yellow_lantern_power_battery", 2), ("dc:red_lantern_power_battery", 2)],
    "apokolips": [("minecraft:netherite_scrap", 3, 1, 2), ("minecraft:blaze_rod", 10, 2, 5), ("minecraft:magma_cream", 8, 1, 4),
                  ("minecraft:diamond", 4, 1, 3),
        ("dc:mother_box", 4), ("dc:boom_tube_activator", 3), ("dc:apokoliptian_tesseract", 1), ("dc:anti_life_equation", 1)],
    "star_labs": [("minecraft:redstone", 14, 3, 9), ("minecraft:glowstone_dust", 10, 2, 6), ("minecraft:comparator", 4),
        ("dc:velocity_9", 6, 1, 3), ("dc:cold_gun", 3)],
    "star_labs_cortex": [("minecraft:diamond", 4, 1, 3), ("minecraft:redstone_block", 6, 1, 3), ("minecraft:ender_pearl", 6, 1, 2),
        ("dc:cosmic_treadmill", 1), ("dc:captain_colds_cold_gun", 2), ("dc:promethium", 4, 1, 2), ("dc:nth_metal", 3, 1, 2)],
    "task_force_x": [("minecraft:crossbow", 6), ("minecraft:tnt", 4, 1, 3), ("minecraft:iron_ingot", 10, 2, 6),
                     ("minecraft:diamond", 2, 1, 2),
        ("dc:deathstroke_sword", 2), ("dc:canary_cry_bomb", 3, 1, 2)],
    "belle_reve": [("minecraft:paper", 12, 2, 6), ("minecraft:bread", 10, 2, 5), ("minecraft:iron_ingot", 8, 1, 4),
        ("dc:venom", 2)],
}
