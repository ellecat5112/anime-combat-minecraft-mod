"""Dragon Ball landmarks.

References (Dragon Ball wiki, dragonball.fandom.com):
  Kame House          - Master Roshi's house on a very small island in the middle
                        of the sea: painted pink, red roof, "KAME HOUSE" on the
                        front of the upper storey.
  Capsule Corporation - the Brief family's dome-shaped headquarters in West City:
                        three floors and a basement, a lobby leading to a nearly
                        column-free atrium with animals and a sparring arena,
                        Dr. Brief's lab, and West and East towers on level 3.
  Kami's Lookout      - an ancient platform in the sky directly above Korin Tower,
                        with the entrance to the Hyperbolic Time Chamber.
  World Tournament    - the martial arts tournament held at an old temple: a
                        stone ring, ring-out rules, a crowd around it.
  Red Ribbon Army HQ  - main base in a deep forest: turrets, cannons and machine
                        guns, Commander Red's quarters, a control room with the
                        Global Dragon Radar.
  Namekian village    - white domed houses on a planet of blue-green grass and
                        Ajisa trees, under three suns.
  Frieza's Spaceship  - a large round ship styled like a hermit crab, carried by an
                        anti-gravity underside.
  Cell Games Arena    - a square stone ring Cell built from a giant piece of rock
                        in a rural, mountainous region.
"""
import math

from core import Build
from parts import foundation, ring, tree

G = 3
NS = "dragonball"   # the Dragon Ball pack's namespace

OCEAN = ["minecraft:ocean", "minecraft:lukewarm_ocean", "minecraft:warm_ocean"]

# letters for signs, 3x5
FONT = {
    "K": ["#.#", "#.#", "##.", "#.#", "#.#"], "A": [".#.", "#.#", "###", "#.#", "#.#"],
    "M": ["#.#", "###", "###", "#.#", "#.#"], "E": ["###", "#..", "##.", "#..", "###"],
    "H": ["#.#", "#.#", "###", "#.#", "#.#"], "O": ["###", "#.#", "#.#", "#.#", "###"],
    "U": ["#.#", "#.#", "#.#", "#.#", "###"], "S": ["###", "#..", "###", "..#", "###"],
    "C": ["###", "#..", "#..", "#..", "###"], "P": ["###", "#.#", "###", "#..", "#.."],
    "L": ["#..", "#..", "#..", "#..", "###"], " ": ["...", "...", "...", "...", "..."], "R": ["##.", "#.#", "##.", "#.#", "#.#"],
}
# the four-star Dragon Ball
STAR = [".###.", "#####", "##.##", "#####", ".###."]


def text_rows(word):
    rows = [""] * 5
    for ch in word:
        for i in range(5):
            rows[i] += FONT[ch][i] + "."
    return [r[:-1] for r in rows]


def palm(b, x, y, z, h=7, lean=(1, 0)):
    px, pz = x, z
    for i in range(h):
        if i and i % 3 == 0:
            px += lean[0]
            pz += lean[1]
        b.set(px, y + i, pz, "minecraft:jungle_log[axis=y]")
    top = y + h
    b.set(px, top, pz, "minecraft:jungle_leaves[persistent=true]")
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        for t in range(1, 4):
            b.set(px + dx * t, top - (t // 2), pz + dz * t, "minecraft:jungle_leaves[persistent=true]")


def kame_house():
    b = Build("kame_house")
    W, D, SEA = 29, 29, 8         # SEA: y of the water surface in the template
    c = W // 2
    # the islet: a sand mound rising from the sea floor
    for y in range(0, SEA + 2):
        r = 13.5 - max(0, y - SEA + 2) * 2.5 if y >= SEA - 2 else 13.5 + (SEA - 2 - y) * 0.0
        b.disc(c, c, y, r, "minecraft:sand" if y >= SEA - 1 else "minecraft:sandstone")
    top = SEA + 1
    # the house: pink walls, red roof, KAME HOUSE on the upper storey
    x1, x2, z1, z2 = c - 4, c + 4, c - 3, c + 3
    b.box(x1, top, z1, x2, top + 7, z2, "minecraft:pink_concrete", floor="minecraft:oak_planks",
          ceil="minecraft:oak_planks")
    b.fill(x1 + 1, top + 4, z1 + 1, x2 - 1, top + 4, z2 - 1, "minecraft:oak_planks")
    for x in (x1 + 2, x2 - 2):
        b.fill(x, top + 2, z2, x, top + 3, z2, "minecraft:glass_pane")
    b.air(c, top + 1, z2, c, top + 2, z2)
    b.set(c, top + 1, z2, "minecraft:oak_door[facing=south,half=lower,hinge=left,open=false]")
    b.set(c, top + 2, z2, "minecraft:oak_door[facing=south,half=upper,hinge=left,open=false]")
    b.hip_roof(x1, z1, x2, z2, top + 8, "red_nether_brick", overhang=1)
    # sign fits on the upper storey front wall
    sign = text_rows("KAME")
    b.pixels(sign, (c - len(sign[0]) // 2, top + 7, z2 + 1), (1, 0, 0), (0, -1, 0), {"#": "minecraft:red_concrete"})
    for y in range(top + 1, top + 4):
        b.set(x1 + 1, y, z1 + 1, "minecraft:ladder[facing=south]")
    b.air(x1 + 1, top + 4, z1 + 1, x1 + 1, top + 4, z1 + 1)
    b.chest(x2 - 1, top + 1, z1 + 1, "south", f"{NS}:chests/kame_house")
    b.chest(x2 - 1, top + 5, z1 + 1, "south", f"{NS}:chests/roshi_room")
    b.set(x1 + 2, top + 1, z1 + 1, "minecraft:jukebox")
    # palm trees, deck chair and parasol
    palm(b, c - 8, top, c + 5, 8, (-1, 0))
    palm(b, c + 8, top, c - 5, 7, (1, 0))
    palm(b, c - 7, top, c - 7, 6, (0, -1))
    b.set(c + 5, top, c + 7, "minecraft:white_carpet")
    b.set(c + 5, top, c + 8, "minecraft:white_carpet")
    b.fill(c + 3, top, c + 8, c + 3, top + 2, c + 8, "minecraft:oak_fence")
    b.disc(c + 3, c + 8, top + 3, 1.5, "minecraft:red_wool")
    # the jetty
    b.fill(c - 1, SEA, D - 3, c + 1, SEA, D - 1, "minecraft:oak_planks")
    return b


def capsule_corp():
    b = Build("capsule_corp")
    W, D = 45, 45
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:smooth_stone", under="minecraft:stone")
    # the dome: white shell, three floors inside, a ring of windows
    r = 16
    b.dome(c, c, G - 1, r, "minecraft:white_concrete", ry=13)
    b.disc(c, c, G - 1, r - 1, "minecraft:smooth_quartz")
    for k in range(24):
        a = k * math.pi / 12
        for y in (G + 3, G + 7):
            rr = math.sqrt(max(0, 1 - ((y - G + 1) / 13.0) ** 2)) * r
            b.set(c + round(rr * math.cos(a)), y, c + round(rr * math.sin(a)), "minecraft:light_blue_stained_glass")
    for y in (G + 5, G + 9):
        rr = math.sqrt(max(0, 1 - ((y - G + 1) / 13.0) ** 2)) * r - 1.5
        b.disc(c, c, y, rr, "minecraft:smooth_quartz", ring=True, thick=3)
    # atrium garden with a sparring ring in the middle
    b.disc(c, c, G - 1, 9, "minecraft:grass_block")
    b.fill(c - 3, G - 1, c - 3, c + 3, G - 1, c + 3, "minecraft:polished_andesite")
    for (x, z) in ((c - 7, c - 2), (c + 6, c + 5), (c - 3, c + 7)):
        tree(b, x, G, z, height=5, radius=2, seed=x * 3 + z)
    # lobby and the CAPSULE CORP sign over the door
    b.air(c - 2, G, c + r - 3, c + 2, G + 3, c + r + 1)
    b.fill(c - 2, G - 1, c + r - 3, c + 2, G - 1, D - 1, "minecraft:smooth_stone")
    sign = text_rows("CAPSULE")
    b.pixels(sign, (c - len(sign[0]) // 2, G + 9, c + r - 5), (1, 0, 0), (0, -1, 0), {"#": "minecraft:blue_concrete"},
             out=(0, 0, 1))
    # the West and East towers on level 3
    for tx in (c - 12, c + 12):
        b.cylinder(tx, c, G - 1, G + 16, 3, "minecraft:white_concrete")
        b.dome(tx, c, G + 17, 3, "minecraft:light_blue_concrete")
        for y in range(G + 2, G + 16, 4):
            b.set(tx, y, c + 3, "minecraft:light_blue_stained_glass")
    # Dr. Brief's lab and the capsule room
    b.fill(c - 10, G, c - 9, c - 6, G, c - 9, "minecraft:crafting_table")
    b.set(c - 5, G, c - 9, "minecraft:smithing_table")
    b.chest(c - 8, G, c - 8, "south", f"{NS}:chests/capsule_lab")
    b.chest(c + 8, G + 6, c - 4, "south", f"{NS}:chests/capsule_room")
    b.fill(c + 7, G + 6, c - 5, c + 9, G + 6, c - 5, "minecraft:iron_block")
    for y in range(G, G + 10):
        b.set(c + 9, y, c + 2, "minecraft:ladder[facing=west]")
    b.air(c + 9, G + 5, c + 2, c + 9, G + 5, c + 2)
    b.air(c + 9, G + 9, c + 2, c + 9, G + 9, c + 2)
    return b


def kami_lookout():
    b = Build("kami_lookout")
    W, D = 41, 41
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:grass_block", under="minecraft:dirt")
    # Korin Tower: a tall white pillar with a red ring band, Korin's tower top
    T = 44
    b.cylinder(c, c, G - 1, G + T, 3, "minecraft:white_terracotta", inside="minecraft:air")
    for y in range(G + 4, G + T, 9):
        b.disc(c, c, y, 3, "minecraft:red_terracotta", ring=True)
    b.dome(c, c, G + T + 1, 5, "minecraft:white_terracotta", ry=3)
    b.disc(c, c, G + T + 1, 4, "minecraft:smooth_quartz")
    for y in range(G, G + T + 1):
        b.set(c, y, c - 2, "minecraft:ladder[facing=south]")
    b.air(c - 1, G, c + 3, c + 1, G + 2, c + 3)
    # the Power Pole rising to the Lookout
    L = G + T + 6
    b.fill(c, G + T + 4, c, c, L - 1, c, "minecraft:red_concrete")
    # the Lookout: a round white platform, the palace and its dome, palm trees
    b.disc(c, c, L, 18, "minecraft:smooth_quartz")
    b.disc(c, c, L, 18, "minecraft:white_concrete", ring=True)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        x, z = c + round(13 * math.cos(a)), c + round(13 * math.sin(a))
        palm(b, x, L + 1, z, 6, (0, 0))
    for y, rr in ((L - 1, 15), (L - 2, 11), (L - 3, 7), (L - 4, 4)):
        b.disc(c, c, y, rr, "minecraft:white_terracotta")
    b.fill(c, L - 8, c, c, L - 5, c, "minecraft:white_terracotta")
    b.cylinder(c, c - 6, L + 1, L + 5, 4, "minecraft:white_concrete")
    b.dome(c, c - 6, L + 6, 4, "minecraft:white_concrete")
    b.set(c, L + 11, c - 6, "minecraft:gold_block")
    b.air(c, L + 1, c - 2, c, L + 2, c - 2)
    # the door to the Hyperbolic Time Chamber
    b.box(c + 8, L, c - 8, c + 12, L + 5, c - 4, "minecraft:white_concrete", floor="minecraft:smooth_quartz",
          ceil="minecraft:white_concrete")
    b.air(c + 10, L + 1, c - 4, c + 10, L + 2, c - 4)
    b.fill(c + 9, L + 1, c - 7, c + 11, L + 4, c - 5, "minecraft:white_stained_glass")
    b.air(c + 10, L + 1, c - 5, c + 10, L + 2, c - 5)
    b.chest(c + 9, L + 1, c - 5, "east", f"{NS}:chests/time_chamber")
    b.chest(c - 2, L + 1, c - 9, "south", f"{NS}:chests/kami_lookout")
    b.chest(c + 2, G + T + 2, c, "west", f"{NS}:chests/korin_tower")
    return b


def world_tournament():
    b = Build("world_tournament")
    W, D = 45, 45
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:grass_block", under="minecraft:dirt")
    st = "minecraft:stone_bricks"
    # the ring: a raised square of stone tiles
    R = 8
    b.fill(c - R, G - 1, c - R, c + R, G, c + R, "minecraft:smooth_stone")
    for x in range(c - R, c + R + 1, 4):
        b.fill(x, G, c - R, x, G, c + R, "minecraft:polished_andesite")
    for z in range(c - R, c + R + 1, 4):
        b.fill(c - R, G, z, c + R, G, z, "minecraft:polished_andesite")
    # stands around it
    for k in range(3):
        y = G + k
        off = R + 5 + k
        for x in range(c - off, c + off + 1):
            for z in (c - off, c + off):
                b.set(x, y, z, st)
        for z in range(c - off, c + off + 1):
            for x in (c - off, c + off):
                b.set(x, y, z, st)
    b.air(c - 1, G, c + R + 5, c + 1, G + 3, c + R + 7)
    # the temple gate: a red pagoda arch on the south side
    gz = D - 4
    b.fill(c - 6, G - 1, gz - 2, c + 6, G - 1, gz + 2, st)
    for x in (c - 5, c + 5):
        b.fill(x, G, gz, x, G + 8, gz, "minecraft:red_concrete")
    b.fill(c - 6, G + 8, gz - 1, c + 6, G + 8, gz + 1, "minecraft:red_concrete")
    b.hip_roof(c - 6, gz - 1, c + 6, gz + 1, G + 9, "deepslate_tile", overhang=1)
    b.fill(c - 2, G + 6, gz + 1, c + 2, G + 7, gz + 1, "minecraft:yellow_concrete")
    # the old temple behind the ring, with the fighters' waiting hall
    b.box(c - 9, G - 1, 1, c + 9, G + 6, 7, "minecraft:white_concrete", floor=st, ceil=st)
    b.hip_roof(c - 9, 1, c + 9, 7, G + 7, "deepslate_tile", overhang=1)
    b.air(c - 1, G, 7, c + 1, G + 2, 7)
    for x in range(c - 8, c + 9, 3):
        b.set(x, G + 3, 7, "minecraft:red_stained_glass_pane")
    b.chest(c - 7, G, 2, "south", f"{NS}:chests/tournament_hall")
    b.chest(c + 7, G, 2, "south", f"{NS}:chests/tournament_prize")
    return b


def red_ribbon_hq():
    b = Build("red_ribbon_hq")
    W, D = 47, 47
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:gray_concrete", under="minecraft:stone")
    metal, red = "minecraft:light_gray_concrete", "minecraft:red_concrete"
    # perimeter wall with gun towers
    b.walls(0, G - 1, 0, W - 1, G + 4, D - 1, metal)
    b.air(c - 2, G, D - 1, c + 2, G + 3, D - 1)
    for (x, z) in ((0, 0), (W - 1, 0), (0, D - 1), (W - 1, D - 1)):
        b.fill(x - 1 if x else 0, G - 1, z - 1 if z else 0, x + (0 if x else 1), G + 8, z + (0 if z else 1), metal)
        b.set(x, G + 9, z, "minecraft:dispenser[facing=up,triggered=false]")
    # the headquarters block with its red ribbon
    x1, x2, z1, z2 = 9, W - 10, 8, 28
    b.box(x1, G - 1, z1, x2, G + 14, z2, metal, floor="minecraft:gray_concrete", ceil=metal)
    for y in (G + 5, G + 10):
        b.fill(x1 + 1, y, z1 + 1, x2 - 1, y, z2 - 1, "minecraft:gray_concrete")
        b.air(x1 + 2, y, z1 + 2, x1 + 3, y, z1 + 2)
    for x in range(x1 + 2, x2 - 1, 3):
        for y in (G + 2, G + 7, G + 12):
            b.set(x, y, z2, "minecraft:gray_stained_glass_pane")
    for y in range(G, G + 14):
        b.set(x1 + 2, y, z1 + 1, "minecraft:ladder[facing=south]")
    b.air(c - 1, G, z2, c + 1, G + 2, z2)
    # the ribbon emblem: an R on a red band across the front, a bow on the roof
    b.fill(x1, G + 8, z2 + 1, x2, G + 9, z2 + 1, red)
    rib = text_rows("RR")
    b.pixels(rib, (c - len(rib[0]) // 2, G + 15, z2 - 4), (1, 0, 0), (0, -1, 0), {"#": red})
    b.fill(c - 3, G + 15, z2 - 4, c + 3, G + 15, z2 - 4, metal)
    # Commander Red's quarters and the Dragon Radar control room
    b.fill(x2 - 6, G + 11, z1 + 1, x2 - 1, G + 11, z1 + 4, "minecraft:red_carpet")
    b.chest(x2 - 2, G + 11, z1 + 1, "south", f"{NS}:chests/commander_red")
    b.set(c, G + 6, z1 + 1, "minecraft:lectern[facing=south,has_book=false]")
    b.fill(c - 3, G + 6, z1 + 1, c + 3, G + 7, z1 + 1, "minecraft:redstone_lamp[lit=true]")
    b.chest(c + 5, G + 6, z1 + 1, "south", f"{NS}:chests/red_ribbon_control")
    b.chest(x1 + 4, G, z2 - 1, "north", f"{NS}:chests/red_ribbon_armory")
    # parked hover jets on the apron
    for jx in (8, W - 14):
        b.fill(jx, G, 35, jx + 5, G, 36, "minecraft:red_concrete")
        b.fill(jx + 2, G, 33, jx + 3, G, 38, "minecraft:light_gray_concrete")
        b.set(jx + 5, G + 1, 35, "minecraft:glass")
    b.spawner(c - 8, G, 32, f"{NS}:red_ribbon_soldier", count=2, max_nearby=4)
    b.spawner(c + 8, G, 32, f"{NS}:red_ribbon_soldier", count=2, max_nearby=4)
    return b


def ajisa(b, x, y, z, h, seed):
    for i in range(h):
        b.set(x, y + i, z, "minecraft:stripped_birch_log[axis=y]")
    b.disc(x, z, y + h, 2.2, "minecraft:lime_wool")
    b.disc(x, z, y + h + 1, 1.5, "minecraft:lime_wool")


def namek_village():
    b = Build("namek_village")
    W, D = 41, 41
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:warped_nylium", under="minecraft:dirt")
    # white domed houses with round windows and a low door
    for (x, z, r) in ((c, c - 6, 6), (8, 10, 4), (W - 9, 11, 4), (9, D - 10, 4), (W - 10, D - 9, 5)):
        b.dome(x, z, G - 1, r, "minecraft:white_concrete", ry=r + 1)
        b.disc(x, z, G - 1, r - 1, "minecraft:smooth_quartz")
        b.air(x - 1, G, z + r - 1, x + 1, G + 2, z + r + 1)
        for a in (math.pi / 4, 3 * math.pi / 4, -math.pi / 4):
            b.set(x + round((r - 0.5) * math.cos(a)), G + r // 2 + 1, z + round((r - 0.5) * math.sin(a)),
                  "minecraft:light_blue_stained_glass")
        b.fill(x - r // 2, G + r + 1, z, x + r // 2, G + r + 1, z, "minecraft:white_concrete")
    b.chest(c + 3, G, c - 6, "west", f"{NS}:chests/namek_elder")
    b.chest(8, G, 9, "south", f"{NS}:chests/namek_house")
    # Ajisa trees on thin trunks, a pond, and a Namekian Dragon Ball on a pedestal
    for i, (x, z) in enumerate(((c - 10, c + 4), (c + 9, c + 3), (c - 3, D - 5), (c + 14, D - 3), (3, c),
                                (W - 4, c - 6))):
        ajisa(b, x, G, z, 6 + i % 3, i)
    b.disc(c + 2, c + 9, G - 1, 4, "minecraft:water")
    b.disc(c + 2, c + 9, G - 1, 5, "minecraft:sand", ring=True)
    b.fill(c - 1, G, c + 3, c - 1, G + 1, c + 3, "minecraft:polished_diorite")
    b.set(c - 1, G + 2, c + 3, "minecraft:orange_stained_glass")
    return b


def frieza_spaceship():
    b = Build("frieza_spaceship")
    W, D = 39, 39
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:warped_nylium", under="minecraft:dirt")
    # landing legs, the anti-gravity underside, then the round saucer hull
    for k in range(6):
        a = k * math.pi / 3
        lx, lz = c + round(12 * math.cos(a)), c + round(12 * math.sin(a))
        b.fill(lx, G - 1, lz, lx, G + 2, lz, "minecraft:light_gray_concrete")
    b.disc(c, c, G + 3, 10, "minecraft:purple_concrete")
    b.disc(c, c, G + 3, 4, "minecraft:sea_lantern")
    R = 17
    for y in range(0, 8):
        rr = R * math.sqrt(max(0, 1 - ((y - 3.5) / 4.5) ** 2))
        b.disc(c, c, G + 4 + y, rr, "minecraft:light_gray_concrete" if y not in (3, 4) else "minecraft:white_concrete",
               ring=True, thick=1.5)
        b.disc(c, c, G + 4 + y, rr - 1.5, "minecraft:air")
    b.disc(c, c, G + 4, R - 3, "minecraft:white_concrete")
    b.disc(c, c, G + 11, R - 6, "minecraft:white_concrete")
    # the ring of round portholes
    for k in range(16):
        a = k * math.pi / 8
        b.set(c + round((R - 0.5) * math.cos(a)), G + 8, c + round((R - 0.5) * math.sin(a)), "minecraft:orange_stained_glass")
    # the crown dome
    b.dome(c, c, G + 12, 6, "minecraft:white_concrete", ry=4)
    b.set(c, G + 16, c, "minecraft:purple_stained_glass")
    # ramp and door
    b.air(c - 1, G + 5, c + R - 2, c + 1, G + 7, c + R + 1)
    for i in range(5):
        b.fill(c - 1, G + i, c + R + 5 - i, c + 1, G + i, c + R + 5 - i, "minecraft:smooth_quartz_slab[type=top]")
    # the throne room and the medical bay
    b.set(c, G + 5, c - 8, "minecraft:purple_concrete")
    b.set(c, G + 6, c - 8, "minecraft:quartz_stairs[facing=south]")
    b.chest(c - 3, G + 5, c - 9, "south", f"{NS}:chests/frieza_ship")
    b.fill(c + 6, G + 5, c - 2, c + 6, G + 7, c, "minecraft:light_blue_stained_glass")
    b.chest(c + 7, G + 5, c + 2, "west", f"{NS}:chests/frieza_medical")
    b.spawner(c - 6, G + 5, c + 4, f"{NS}:frieza_force_soldier", count=2, max_nearby=4)
    b.spawner(c + 6, G, c + 14, f"{NS}:frieza_force_soldier", count=2, max_nearby=4)
    return b


def cell_games_arena():
    b = Build("cell_games_arena")
    W, D = 43, 43
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:coarse_dirt", under="minecraft:dirt")
    R = 10
    b.fill(c - R, G - 1, c - R, c + R, G + 1, c + R, "minecraft:smooth_stone")
    for x in range(c - R, c + R + 1, 5):
        b.fill(x, G + 1, c - R, x, G + 1, c + R, "minecraft:polished_andesite")
    for z in range(c - R, c + R + 1, 5):
        b.fill(c - R, G + 1, z, c + R, G + 1, z, "minecraft:polished_andesite")
    # corner pillars and cracks from the fight
    for (x, z) in ((c - R, c - R), (c + R, c - R), (c - R, c + R), (c + R, c + R)):
        b.fill(x, G + 2, z, x, G + 4, z, "minecraft:polished_andesite")
        b.set(x, G + 5, z, "minecraft:polished_andesite_slab[type=bottom]")
    for (x, z) in ((c - 3, c + 2), (c - 2, c + 3), (c + 4, c - 4), (c + 5, c - 3), (c + 1, c + 6)):
        b.set(x, G + 1, z, "minecraft:cobblestone")
    # boulders and broken cliffs around the wasteland
    for (x, z, r) in ((5, 6, 3), (W - 6, 8, 4), (6, D - 6, 4), (W - 7, D - 7, 3), (c, 3, 2)):
        for dy in range(r + 1):
            b.disc(x, z, G - 1 + dy, r - dy * 0.7, "minecraft:terracotta" if dy % 2 else "minecraft:brown_terracotta")
    b.chest(c, G + 2, c, "south", f"{NS}:chests/cell_games")
    b.spawner(c - 6, G + 2, c - 6, f"{NS}:cell_jr", count=1, max_nearby=3)
    b.spawner(c + 6, G + 2, c + 6, f"{NS}:cell_jr", count=1, max_nearby=3)
    return b



# ---------------------------------------------------------------- Dragon Ball (original)
def pilaf_castle():
    """Emperor Pilaf's castle in the Diablo Desert: a domed, onion-towered palace with a trap maze below."""
    b = Build("pilaf_castle")
    W, D = 41, 41
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:sand", under="minecraft:sandstone")
    wall = "minecraft:light_gray_terracotta"
    b.box(8, G - 1, 10, W - 9, G + 10, D - 9, wall, floor="minecraft:smooth_stone", ceil="minecraft:smooth_stone")
    b.fill(9, G + 5, 11, W - 10, G + 5, D - 10, "minecraft:smooth_stone")
    # the dark maze on the first floor
    for x in range(10, W - 10, 4):
        b.fill(x, G, 12, x, G + 3, D - 12 - (x % 8), "minecraft:stone_bricks")
    b.air(c - 1, G, D - 9, c + 1, G + 2, D - 9)
    # the central onion dome and four towers
    b.cylinder(c, c, G + 11, G + 15, 5, wall)
    b.dome(c, c, G + 16, 5, "minecraft:green_terracotta", ry=6)
    b.fill(c, G + 22, c, c, G + 24, c, "minecraft:gold_block")
    for (x, z) in ((8, 10), (W - 9, 10), (8, D - 9), (W - 9, D - 9)):
        b.cylinder(x, z, G - 1, G + 15, 2, wall)
        b.dome(x, z, G + 16, 2, "minecraft:green_terracotta", ry=3)
        b.set(x, G + 19, z, "minecraft:lightning_rod")
    # throne room, the shared bedroom and the hangar
    b.fill(c - 1, G + 6, 12, c + 1, G + 6, D - 11, "minecraft:red_carpet")
    b.set(c, G + 6, 12, "minecraft:gold_block")
    b.set(c, G + 7, 12, "minecraft:quartz_stairs[facing=south]")
    for x in (11, 13, 15):
        b.set(x, G + 6, D - 11, "minecraft:red_bed[facing=north,part=foot]")
        b.set(x, G + 6, D - 12, "minecraft:red_bed[facing=north,part=head]")
    b.chest(c + 4, G + 6, 12, "south", f"{NS}:chests/pilaf_throne")
    b.chest(12, G, 12, "south", f"{NS}:chests/pilaf_maze")
    for y in range(G, G + 6):
        b.set(W - 11, y, 11, "minecraft:ladder[facing=south]")
    b.air(W - 11, G + 5, 11, W - 11, G + 5, 11)
    return b


def muscle_tower():
    """General White's Red Ribbon tower by Jingle Village: six floors and a basement in the snow."""
    b = Build("muscle_tower")
    W, D = 27, 27
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:snow_block", under="minecraft:dirt")
    metal = "minecraft:light_gray_concrete"
    for f in range(6):
        y = G - 1 + f * 6
        r = 8 - f // 2
        b.box(c - r, y, c - r, c + r, y + 6, c + r, metal, floor="minecraft:gray_concrete")
        for x in range(c - r + 2, c + r - 1, 3):
            b.set(x, y + 3, c + r, "minecraft:gray_stained_glass_pane")
        b.air(c - r + 1, y + 6, c - r + 1, c - r + 2, y + 6, c - r + 1)
        for yy in range(y + 1, y + 7):
            b.set(c - r + 1, yy, c - r + 1, "minecraft:ladder[facing=south]")
    b.fill(c - 6, G + 35, c - 6, c + 6, G + 35, c + 6, metal)
    b.fill(c - 5, G + 30, c + 6, c + 5, G + 32, c + 6, "minecraft:red_concrete")
    b.air(c - 1, G, c + 8, c + 1, G + 2, c + 8)
    b.chest(c + 5, G + 30, c - 5, "south", f"{NS}:chests/muscle_tower")
    b.chest(c - 6, G, c + 6, "north", f"{NS}:chests/red_ribbon_armory")
    b.spawner(c, G + 6, c, f"{NS}:red_ribbon_soldier", count=2, max_nearby=4)
    b.spawner(c, G + 18, c, f"{NS}:red_ribbon_soldier", count=2, max_nearby=4)
    return b


def baba_palace():
    """Fortuneteller Baba's palace by a lake: entrance, hall, fighting arena over water, the Devil's Toilet."""
    b = Build("baba_palace")
    W, D = 43, 41
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:sand", under="minecraft:sandstone")
    b.fill(2, G - 2, 2, W - 3, G - 1, 18, "minecraft:water")
    # the arena: a square ring over the lake, the Devil's Toilet bridge to it
    b.fill(c - 6, G - 1, 5, c + 6, G - 1, 15, "minecraft:smooth_stone")
    b.fill(c - 1, G - 1, 16, c + 1, G - 1, 22, "minecraft:dark_oak_planks")
    for z in range(16, 23):
        b.set(c - 2, G, z, "minecraft:dark_oak_fence")
        b.set(c + 2, G, z, "minecraft:dark_oak_fence")
    # the hall: an onion dome palace
    b.box(c - 9, G - 1, 23, c + 9, G + 7, 34, "minecraft:white_terracotta", floor="minecraft:smooth_quartz",
          ceil="minecraft:white_terracotta")
    b.dome(c, 28, G + 8, 6, "minecraft:purple_terracotta", ry=7)
    b.fill(c, G + 15, 28, c, G + 17, 28, "minecraft:gold_block")
    b.air(c - 1, G, 34, c + 1, G + 3, 34)
    b.air(c - 1, G, 23, c + 1, G + 2, 23)
    # the crystal ball
    b.set(c, G, 28, "minecraft:polished_blackstone")
    b.set(c, G + 1, 28, "minecraft:light_blue_stained_glass")
    b.chest(c - 7, G, 25, "south", f"{NS}:chests/baba_palace")
    # the queue at the front entrance: a pair of gate posts
    for x in (c - 3, c + 3):
        b.fill(x, G, D - 3, x, G + 4, D - 3, "minecraft:purple_terracotta")
    b.fill(c - 3, G + 5, D - 3, c + 3, G + 5, D - 3, "minecraft:purple_terracotta")
    return b


def goku_house():
    """Goku and Chi-Chi's round-roofed house at the foot of Mount Paozu, beside Grandpa Gohan's hut."""
    b = Build("goku_house")
    W, D = 31, 27
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:grass_block", under="minecraft:dirt")
    # main house: a white cylinder with a red domed roof, a smaller dome beside it
    b.cylinder(c, 12, G - 1, G + 4, 6, "minecraft:white_terracotta")
    b.disc(c, 12, G - 1, 5, "minecraft:oak_planks")
    b.dome(c, 12, G + 5, 6, "minecraft:red_terracotta", ry=4)
    b.cylinder(c + 8, 10, G - 1, G + 3, 3, "minecraft:white_terracotta")
    b.dome(c + 8, 10, G + 4, 3, "minecraft:red_terracotta", ry=2)
    b.air(c, G, 17, c, G + 1, 18)
    for a in (0.5, 2.6, 4.2):
        b.set(c + round(6 * math.cos(a)), G + 2, 12 + round(6 * math.sin(a)), "minecraft:glass_pane")
    b.set(c - 3, G, 9, "minecraft:furnace[facing=south,lit=false]")
    b.set(c - 2, G, 9, "minecraft:crafting_table")
    b.chest(c + 3, G, 9, "south", f"{NS}:chests/goku_house")
    # Grandpa Gohan's little hut, where the four-star ball sat on a cushion
    b.box(3, G - 1, 4, 8, G + 3, 9, "minecraft:spruce_planks", floor="minecraft:spruce_planks")
    b.hip_roof(3, 4, 8, 9, G + 4, "spruce", overhang=1)
    b.air(5, G, 9, 5, G + 1, 9)
    b.set(5, G, 5, "minecraft:red_carpet")
    b.set(5, G + 1, 5, "minecraft:orange_stained_glass")
    b.chest(7, G, 5, "west", f"{NS}:chests/grandpa_gohan")
    # laundry line, firewood, the stream
    b.fill(20, G, 21, 20, G + 2, 21, "minecraft:oak_fence")
    b.fill(26, G, 21, 26, G + 2, 21, "minecraft:oak_fence")
    for x in range(21, 26):
        b.set(x, G + 2, 21, "minecraft:white_wool" if x % 2 else "minecraft:orange_wool")
    b.fill(2, G - 1, 22, W - 3, G - 1, 24, "minecraft:water")
    for (x, z) in ((3, 15), (27, 4), (25, 15)):
        tree(b, x, G, z, height=6, radius=2, seed=x + z)
    return b


# ---------------------------------------------------------------- Dragon Ball Z
def king_kai_planet():
    """King Kai's tiny planet in the Other World: grass, a road round it, a few trees, his round house and car."""
    b = Build("king_kai_planet")
    W, D = 31, 31
    c = W // 2
    R = 13
    for x in range(W):
        for y in range(0, 2 * R + 1):
            for z in range(D):
                d = math.sqrt((x - c) ** 2 + (y - R) ** 2 + (z - c) ** 2)
                if d <= R + 0.3 and y <= R + 3:
                    top = y >= R + 2 or d > R - 1
                    b.set(x, y, z, "minecraft:grass_block" if top and y >= R else
                          ("minecraft:dirt" if d > R - 2 else "minecraft:stone"))
    T = R + 4
    b.disc(c, c, T - 1, R - 2, "minecraft:grass_block")
    b.disc(c, c, T - 1, 9, "minecraft:dirt_path", ring=True, thick=1.5)
    # the round house with the dome roof
    b.cylinder(c, c, T, T + 3, 3, "minecraft:white_terracotta")
    b.dome(c, c, T + 4, 3, "minecraft:red_terracotta", ry=3)
    b.air(c, T, c + 3, c, T + 1, c + 3)
    b.chest(c - 1, T, c - 1, "south", f"{NS}:chests/king_kai")
    # the car and Bubbles' tree
    b.fill(c + 6, T, c - 3, c + 7, T, c - 1, "minecraft:red_concrete")
    b.set(c + 6, T + 1, c - 2, "minecraft:glass")
    for (x, z) in ((c - 6, c + 4), (c + 5, c + 6), (c - 4, c - 7)):
        tree(b, x, T, z, height=4, radius=2, seed=x * 7 + z)
    return b


def saiyan_pod_crater():
    """Space pods landed in a crater, as when Raditz, Nappa and Vegeta reached Earth."""
    b = Build("saiyan_pod_crater")
    W, D = 33, 33
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:coarse_dirt", under="minecraft:dirt", depth=G + 6)
    for x in range(W):
        for z in range(D):
            d = math.hypot(x - c, z - c)
            if d < 14:
                depth = int(7 * (1 - (d / 14) ** 2))
                b.air(x, G + 5 - depth, z, x, G + 6, z)
                b.set(x, G + 4 - depth, z, "minecraft:gravel" if (x + z) % 3 else "minecraft:coarse_dirt")
            elif d < 16:
                b.fill(x, G + 6, z, x, G + 6 + int(16 - d), z, "minecraft:coarse_dirt")
    # the pods: white spheres, a red window, half buried
    for (x, z) in ((c, c), (c - 6, c + 3), (c + 5, c - 4)):
        y0 = G + 4 - int(7 * (1 - (math.hypot(x - c, z - c) / 14) ** 2))
        b.dome(x, z, y0 - 1, 2, "minecraft:white_concrete", ry=3)
        b.set(x, y0 + 1, z + 2, "minecraft:red_stained_glass")
        b.set(x, y0, z, "minecraft:air")
    b.chest(c + 1, G - 2, c, "west", f"{NS}:chests/saiyan_pod")
    b.spawner(c - 3, G - 2, c - 3, f"{NS}:saibaman", count=3, max_nearby=6)
    return b


def gero_lab():
    """Dr. Gero's lab inside a mountain of the Northern Mountains: steel doors, android pods, a basement supercomputer."""
    G = 10   # deep enough for the basement
    b = Build("gero_lab")
    W, D = 35, 33
    c = W // 2
    rock = "minecraft:stone"
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:stone", under="minecraft:stone", depth=G)
    for x in range(W):
        for z in range(D):
            h = int(18 - 0.04 * ((x - c) ** 2 + (z - 12) ** 2) * 1.6)
            if h > 0:
                b.fill(x, G - 1, z, x, G + h, z, rock if (x * z) % 7 else "minecraft:andesite")
    # the lab carved inside
    b.air(c - 9, G, 4, c + 9, G + 7, 20)
    b.fill(c - 9, G - 1, 4, c + 9, G - 1, 20, "minecraft:polished_andesite")
    b.fill(c - 9, G + 8, 4, c + 9, G + 8, 20, "minecraft:smooth_stone")
    for x in range(c - 8, c + 9, 4):
        b.set(x, G + 7, 12, "minecraft:sea_lantern")
    # the heavy steel double door
    b.air(c - 2, G, 21, c + 2, G + 4, D - 1)
    b.fill(c - 2, G, 21, c + 2, G + 4, 21, "minecraft:iron_block")
    b.air(c - 1, G, 21, c + 1, G + 2, 21)
    b.set(c - 1, G, 21, "minecraft:iron_door[facing=south,half=lower,hinge=left,open=false]")
    b.set(c - 1, G + 1, 21, "minecraft:iron_door[facing=south,half=upper,hinge=left,open=false]")
    b.set(c + 1, G, 21, "minecraft:iron_door[facing=south,half=lower,hinge=right,open=false]")
    b.set(c + 1, G + 1, 21, "minecraft:iron_door[facing=south,half=upper,hinge=right,open=false]")
    b.set(c + 3, G + 1, 20, "minecraft:stone_button[face=wall,facing=north]")
    # the android capsules along the wall, 16's in the middle of the floor
    for x in (c - 6, c - 2, c + 2, c + 6):
        b.fill(x, G, 5, x + 1, G + 3, 5, "minecraft:light_gray_concrete")
        b.fill(x, G + 1, 6, x + 1, G + 2, 6, "minecraft:light_blue_stained_glass")
    b.fill(c - 1, G, 12, c + 2, G, 13, "minecraft:light_gray_concrete")
    b.fill(c - 1, G + 1, 12, c + 2, G + 1, 13, "minecraft:light_blue_stained_glass")
    # basement supercomputer
    b.air(c - 6, G - 6, 6, c + 6, G - 2, 16)
    b.fill(c - 6, G - 6, 6, c + 6, G - 6, 16, "minecraft:polished_andesite")
    b.fill(c - 5, G - 5, 6, c + 5, G - 3, 6, "minecraft:redstone_lamp[lit=true]")
    b.fill(c - 5, G - 5, 7, c + 5, G - 5, 7, "minecraft:observer[facing=south,powered=false]")
    for y in range(G - 5, G):
        b.set(c + 6, y, 16, "minecraft:ladder[facing=north]")
    b.air(c + 6, G - 1, 16, c + 6, G - 1, 16)
    b.chest(c - 8, G, 18, "east", f"{NS}:chests/gero_lab")
    b.chest(c, G - 5, 15, "north", f"{NS}:chests/gero_computer")
    return b


def babidi_spaceship():
    """Babidi's ship: a tall cylinder with a door on top and a wide base, sunk into the Southwest Forest."""
    b = Build("babidi_spaceship")
    W, D = 31, 31
    c = W // 2
    UG = 18
    Gs = G + UG
    b.fill(0, 0, 0, W - 1, Gs - 2, D - 1, "minecraft:dirt")
    b.fill(0, Gs - 1, 0, W - 1, Gs - 1, D - 1, "minecraft:grass_block")
    # the wide base and the floors, one per opponent (Pui Pui, Yakon, Dabura, Babidi)
    b.cylinder(c, c, G - 1, G + 3, 13, "minecraft:cyan_terracotta")
    b.disc(c, c, G - 1, 12, "minecraft:polished_andesite")
    b.cylinder(c, c, G + 4, Gs + 4, 7, "minecraft:white_terracotta")
    for y in range(G + 4, Gs + 3, 5):
        b.disc(c, c, y, 6, "minecraft:polished_andesite")
        b.air(c + 3, y, c, c + 4, y, c)
    for y in range(G, Gs + 3):
        b.set(c + 4, y, c, "minecraft:ladder[facing=west]")
    b.dome(c, c, Gs + 5, 7, "minecraft:white_terracotta", ry=3)
    b.cylinder(c, c, Gs + 7, Gs + 8, 2, "minecraft:cyan_terracotta")
    b.air(c, Gs + 6, c, c, Gs + 8, c)
    b.set(c + 1, Gs + 9, c, "minecraft:iron_trapdoor[facing=west,half=bottom,open=true]")
    # the sealed ball of Majin Buu at the bottom
    b.dome(c - 5, c, G, 3, "minecraft:gray_concrete", ry=3)
    b.chest(c + 6, G, c + 4, "west", f"{NS}:chests/babidi_ship")
    b.chest(c - 4, G + 14, c - 3, "south", f"{NS}:chests/dabura_floor")
    b.spawner(c - 3, G + 5, c + 3, f"{NS}:majin", count=2, max_nearby=4)
    return b


def majin_buu_house():
    """Majin Buu's house near Gingertown: a pink domed, arthropod-like shell with holes like his forehead."""
    b = Build("majin_buu_house")
    W, D = 29, 29
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:grass_block", under="minecraft:dirt")
    for i, (x, z, r) in enumerate(((c, c - 2, 7), (c, c + 6, 4), (c - 6, c + 3, 3), (c + 6, c + 3, 3))):
        b.dome(x, z, G - 1, r, "minecraft:pink_terracotta", ry=r + 2)
        b.disc(x, z, G - 1, r - 1, "minecraft:pink_wool")
    # holes on top like the ones on Buu's head
    for k in range(6):
        a = k * math.pi / 3
        b.set(c + round(4 * math.cos(a)), G + 7, c - 2 + round(4 * math.sin(a)), "minecraft:air")
    b.fill(c - 1, G + 8, c - 2, c + 1, G + 10, c - 2, "minecraft:pink_terracotta")
    b.air(c, G, c + 9, c, G + 2, c + 10)
    b.air(c, G, c + 2, c, G + 2, c + 3)
    # kitchen with cake and candy, Bee's kennel
    b.set(c - 3, G, c - 6, "minecraft:cake")
    b.set(c - 2, G, c - 6, "minecraft:smoker[facing=south,lit=false]")
    b.chest(c + 3, G, c - 6, "south", f"{NS}:chests/buu_house")
    b.box(W - 6, G - 1, D - 6, W - 3, G + 1, D - 3, "minecraft:oak_planks", floor="minecraft:oak_planks")
    b.air(W - 5, G, D - 6, W - 5, G, D - 6)
    return b


# ---------------------------------------------------------------- Dragon Ball GT
def m2_fortress():
    """M-2, the Machine Mutant planet: a city of grey steel towers, pipes and Dr. Myuu's lab."""
    b = Build("m2_fortress")
    W, D = 41, 41
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:iron_block", under="minecraft:stone")
    b.fill(0, G - 1, 0, W - 1, G - 1, D - 1, "minecraft:polished_andesite")
    for x in range(0, W, 5):
        b.fill(x, G - 1, 0, x, G - 1, D - 1, "minecraft:iron_block")
    for i, (x, z, h) in enumerate(((6, 6, 18), (W - 7, 7, 22), (7, D - 8, 14), (W - 8, D - 7, 20))):
        b.cylinder(x, z, G - 1, G + h, 3, "minecraft:light_gray_concrete")
        b.dome(x, z, G + h + 1, 3, "minecraft:gray_concrete", ry=2)
        for y in range(G + 2, G + h, 4):
            b.disc(x, z, y, 3, "minecraft:cyan_stained_glass", ring=True)
    # pipes between them
    for (x1, z1, x2, z2) in ((6, 9, 6, D - 11), (9, 6, W - 10, 6), (W - 7, 10, W - 7, D - 10)):
        b.fill(x1, G + 6, z1, x2, G + 6, z2, "minecraft:copper_block")
    # Dr. Myuu's lab in the middle: a domed hall
    b.cylinder(c, c, G - 1, G + 6, 8, "minecraft:gray_concrete")
    b.dome(c, c, G + 7, 8, "minecraft:light_gray_concrete", ry=5)
    b.disc(c, c, G - 1, 7, "minecraft:polished_andesite")
    b.air(c - 1, G, c + 8, c + 1, G + 2, c + 8)
    b.fill(c - 3, G, c - 6, c + 3, G + 2, c - 6, "minecraft:redstone_lamp[lit=true]")
    b.set(c, G, c, "minecraft:light_blue_stained_glass")
    b.set(c, G + 1, c, "minecraft:light_blue_stained_glass")
    b.chest(c - 4, G, c - 5, "south", f"{NS}:chests/myuu_lab")
    b.chest(c + 4, G, c - 5, "south", f"{NS}:chests/machine_mutant")
    b.spawner(c - 10, G, c, f"{NS}:machine_mutant", count=2, max_nearby=4)
    b.spawner(c + 10, G, c, f"{NS}:machine_mutant", count=2, max_nearby=4)
    return b


# ---------------------------------------------------------------- Dragon Ball Super
def beerus_planet():
    """Beerus' planet: an upside-down pyramid of rock topped with a garden, a huge tree and his pyramid palace."""
    b = Build("beerus_planet")
    W, D = 39, 39
    c = W // 2
    H = 16
    for i in range(H):
        r = 2 + i * (c - 3) / H
        b.fill(round(c - r), i, round(c - r), round(c + r), i, round(c + r),
               "minecraft:stone" if i < H - 2 else "minecraft:dirt")
    T = H
    b.fill(2, T, 2, W - 3, T, D - 3, "minecraft:grass_block")
    # the giant tree and the rock spires
    for y in range(T + 1, T + 16):
        b.disc(c - 9, c - 9, y, 1.6 if y < T + 12 else 0.6, "minecraft:dark_oak_wood")
    for dy in range(5):
        b.disc(c - 9, c - 9, T + 13 + dy, 6 - abs(dy - 2) * 1.5, "minecraft:dark_oak_leaves[persistent=true]")
    # the stepped pyramid palace
    for i in range(6):
        r = 8 - i
        b.fill(c + 3 - r, T + 1 + i * 2, c + 3 - r, c + 3 + r, T + 2 + i * 2, c + 3 + r, "minecraft:smooth_sandstone")
    b.air(c + 2, T + 1, c + 10, c + 4, T + 3, c + 11)
    b.air(c, T + 1, c + 1, c + 6, T + 3, c + 5)
    b.set(c + 3, T + 1, c + 1, "minecraft:purple_bed[facing=south,part=head]")
    b.set(c + 3, T + 1, c + 2, "minecraft:purple_bed[facing=south,part=foot]")
    b.fill(c + 3, T + 14, c + 3, c + 3, T + 16, c + 3, "minecraft:gold_block")
    b.chest(c + 5, T + 1, c + 1, "south", f"{NS}:chests/beerus_palace")
    # Whis' fruit trees and the table
    for (x, z) in ((5, D - 7), (W - 7, 5)):
        tree(b, x, T + 1, z, height=4, radius=2, seed=x + z)
    b.set(c - 6, T + 1, c + 9, "minecraft:white_concrete")
    b.chest(c - 7, T + 1, c + 9, "east", f"{NS}:chests/whis_table")
    return b


def tournament_of_power():
    """The Tournament of Power stage in the World of Void: a vast round arena of stacked white tiers."""
    b = Build("tournament_of_power")
    W, D = 49, 49
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:smooth_stone", under="minecraft:stone")
    for i, r in enumerate((22, 18, 13, 8)):
        b.disc(c, c, G - 1 + i, r, "minecraft:white_concrete" if i % 2 == 0 else "minecraft:light_gray_concrete")
    # floating pillars and the god stands
    for k in range(8):
        a = k * math.pi / 4
        x, z = c + round(17 * math.cos(a)), c + round(17 * math.sin(a))
        b.fill(x, G + 1, z, x, G + 7, z, "minecraft:quartz_pillar[axis=y]")
    b.fill(c - 6, G + 12, 0, c + 6, G + 12, 3, "minecraft:smooth_quartz")
    b.fill(c - 2, G + 13, 0, c + 2, G + 13, 0, "minecraft:gold_block")
    b.fill(c, G - 1, 1, c, G + 11, 1, "minecraft:quartz_pillar[axis=y]")
    b.chest(c, G + 3, c, "south", f"{NS}:chests/tournament_of_power")
    return b


def zeno_palace():
    """Zeno's palace on a huge jellyfish among golden clouds, shaped like the kanji 'all', floating rocks around it."""
    b = Build("zeno_palace")
    W, D = 41, 41
    c = W // 2
    # jellyfish: a translucent bell with trailing tentacles
    for k in range(10):
        a = k * math.pi / 5
        for t in range(10):
            b.set(c + round(8 * math.cos(a)), t, c + round(8 * math.sin(a)), "minecraft:light_blue_stained_glass")
    b.dome(c, c, 10, 12, "minecraft:light_blue_stained_glass", ry=6)
    T = 17
    b.disc(c, c, T, 9, "minecraft:smooth_quartz")
    # the palace: a roof of two sloping wings over a square hall (the shape of the kanji)
    b.box(c - 6, T, c - 6, c + 6, T + 7, c + 6, "minecraft:white_concrete", floor="minecraft:sea_lantern",
          ceil="minecraft:white_concrete")
    for i in range(8):
        b.fill(c - 8 + i, T + 8 + i, c - 7, c - 8 + i, T + 8 + i, c + 7, "minecraft:purple_concrete")
        b.fill(c + 8 - i, T + 8 + i, c - 7, c + 8 - i, T + 8 + i, c + 7, "minecraft:purple_concrete")
    b.air(c - 1, T + 1, c + 6, c + 1, T + 3, c + 6)
    for (x, z) in ((c - 3, c - 3), (c + 3, c - 3), (c - 3, c + 3), (c + 3, c + 3)):
        b.fill(x, T + 1, z, x, T + 6, z, "minecraft:quartz_pillar[axis=y]")
    b.chest(c, T + 1, c - 5, "south", f"{NS}:chests/zeno_palace")
    # floating rocks for the universes
    for k in range(6):
        a = k * math.pi / 3
        x, z = c + round(17 * math.cos(a)), c + round(17 * math.sin(a))
        b.disc(x, z, T + 2, 2, "minecraft:stone")
        b.disc(x, z, T + 1, 1, "minecraft:stone")
        b.set(x, T + 3, z, "minecraft:light_blue_stained_glass")
    return b


def planet_vampa():
    """Planet Vampa from Super: Broly: yellow-green wasteland, craters with green pools, the cave Broly lived in."""
    b = Build("planet_vampa")
    W, D = 41, 41
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:yellow_terracotta", under="minecraft:terracotta", depth=G + 4)
    for (x, z, r) in ((10, 10, 6), (W - 11, 14, 5), (14, D - 10, 5)):
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                d = math.hypot(dx, dz)
                if d <= r:
                    dep = int(3 * (1 - d / r)) + 1
                    b.air(x + dx, G + 4 - dep, z + dz, x + dx, G + 4, z + dz)
                    if d < r - 1.5:
                        b.set(x + dx, G + 3 - dep, z + dz, "minecraft:slime_block" if d < r - 3 else "minecraft:lime_terracotta")
    # the cave in a rock outcrop, with Broly and Paragus' things
    b.dome(W - 11, D - 11, G + 3, 8, "minecraft:terracotta", ry=8)
    b.air(W - 12, G + 4, D - 4, W - 10, G + 6, D - 2)
    b.chest(W - 11, G + 4, D - 12, "south", f"{NS}:chests/broly_cave")
    for (x, z) in ((c, 4), (4, c), (c + 4, c - 2)):
        for y in range(G + 4, G + 9):
            b.set(x, y, z, "minecraft:brown_terracotta")
    b.spawner(10, G, 10, f"{NS}:vampa_beast", count=1, max_nearby=3)
    return b


# ---------------------------------------------------------------- Xenoverse
def time_nest():
    """Chronoa's Time Nest: a giant birdcage dome with the Time Vault temple, her home and Tokitoki's pond."""
    b = Build("time_nest")
    W, D = 43, 43
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:grass_block", under="minecraft:dirt")
    # the birdcage: gold ribs over a dome
    for k in range(16):
        a = k * math.pi / 8
        for t in range(0, 91, 3):
            th = math.radians(t)
            x = c + round(19 * math.cos(th) * math.cos(a))
            z = c + round(19 * math.cos(th) * math.sin(a))
            y = G - 1 + round(19 * math.sin(th))
            b.set(x, y, z, "minecraft:gold_block")
            b.set(x, y + 1, z, "minecraft:gold_block")
    b.disc(c, c, G + 19, 2, "minecraft:gold_block")
    # the Time Vault: a pale temple with pillars and the scrolls
    b.box(c - 5, G - 1, c - 7, c + 5, G + 6, c + 1, "minecraft:smooth_quartz", floor="minecraft:chiseled_quartz_block")
    b.fill(c - 6, G + 7, c - 8, c + 6, G + 7, c + 2, "minecraft:quartz_slab[type=bottom]")
    for x in (c - 4, c - 1, c + 2):
        b.fill(x, G, c + 2, x, G + 6, c + 2, "minecraft:quartz_pillar[axis=y]")
    b.air(c - 1, G, c + 1, c + 1, G + 3, c + 1)
    for x in range(c - 4, c + 5, 2):
        b.set(x, G, c - 6, "minecraft:bookshelf")
    b.chest(c, G, c - 6, "south", f"{NS}:chests/time_vault")
    # Chronoa's home and Tokitoki's pond with two perches
    b.box(c + 8, G - 1, c + 6, c + 13, G + 4, c + 11, "minecraft:pink_terracotta", floor="minecraft:oak_planks")
    b.air(c + 10, G, c + 6, c + 10, G + 1, c + 6)
    b.chest(c + 12, G, c + 10, "north", f"{NS}:chests/chronoa_home")
    b.disc(c - 9, c + 9, G - 1, 5, "minecraft:water")
    for x in (c - 11, c - 7):
        b.fill(x, G, c + 9, x, G + 4, c + 9, "minecraft:dark_oak_fence")
    return b


# ---------------------------------------------------------------- Dragon Ball Daima
def demon_palace():
    """The Supreme Demon King's palace in the First Demon World: dark spires, a small sun orbiting above."""
    b = Build("demon_palace")
    W, D = 45, 45
    c = W // 2
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:crimson_nylium", under="minecraft:netherrack")
    dark, trim = "minecraft:polished_blackstone_bricks", "minecraft:purpur_block"
    b.box(c - 12, G - 1, c - 12, c + 12, G + 9, c + 12, dark, floor="minecraft:polished_blackstone",
          ceil="minecraft:polished_blackstone")
    b.walls(c - 12, G + 4, c - 12, c + 12, G + 4, c + 12, trim)
    b.air(c - 2, G, c + 12, c + 2, G + 4, c + 12)
    b.fill(c - 2, G - 1, c + 12, c + 2, G - 1, D - 1, trim)
    for (x, z, h) in ((c - 12, c - 12, 22), (c + 12, c - 12, 22), (c - 12, c + 12, 18), (c + 12, c + 12, 18), (c, c, 30)):
        r = 3 if (x, z) != (c, c) else 5
        b.cylinder(x, z, G - 1, G + h, r, dark)
        b.cone(x, z, G + h + 1, r + 1, r * 3, "minecraft:purple_concrete")
    b.disc(c, c, G + 39, 2, "minecraft:shroomlight")
    b.disc(c, c, G + 40, 1.5, "minecraft:shroomlight")
    # throne hall
    b.fill(c - 1, G, c - 10, c + 1, G, c + 10, "minecraft:purple_carpet")
    b.fill(c - 2, G, c - 11, c + 2, G + 1, c - 11, "minecraft:gold_block")
    b.set(c, G + 2, c - 11, "minecraft:blackstone_stairs[facing=south]")
    b.chest(c - 6, G, c - 10, "south", f"{NS}:chests/demon_palace")
    b.chest(c + 6, G, c - 10, "south", f"{NS}:chests/demon_palace")
    b.spawner(c - 7, G, c + 5, f"{NS}:demon_realm_soldier", count=2, max_nearby=4)
    b.spawner(c + 7, G, c + 5, f"{NS}:demon_realm_soldier", count=2, max_nearby=4)
    return b


def demon_volcano():
    """A floating volcano island of the Third Demon World, venting thick gas under a purple sky."""
    b = Build("demon_volcano")
    W, D = 33, 33
    c = W // 2
    # the hanging rock underneath
    for i in range(12):
        b.disc(c, c, i, 2 + i * 1.1, "minecraft:blackstone" if i % 3 else "minecraft:basalt[axis=y]")
    T = 12
    b.disc(c, c, T, 15, "minecraft:crimson_nylium")
    b.disc(c, c, T - 1, 15, "minecraft:netherrack")
    # the cone with its crater and lava
    for i in range(12):
        b.disc(c, c, T + 1 + i, 11 - i * 0.75, "minecraft:blackstone")
    b.disc(c, c, T + 12, 2.5, "minecraft:lava")
    b.disc(c, c, T + 11, 2.5, "minecraft:magma_block")
    for k in range(5):
        a = k * 1.3
        b.set(c + round(3 * math.cos(a)), T + 13, c + round(3 * math.sin(a)), "minecraft:campfire[lit=true,signal_fire=true,facing=north]")
    # a worn-out shrine on the shore of the island
    b.box(3, T, c - 3, 8, T + 4, c + 3, "minecraft:mossy_stone_bricks", floor="minecraft:stone_bricks")
    b.air(8, T + 1, c, 8, T + 2, c)
    b.chest(4, T + 1, c, "east", f"{NS}:chests/demon_volcano")
    return b

STRUCTURES = [
    dict(id="kame_house", name="Kame House", build=kame_house, sink=9, adaptation="none", weight=1, biomes=OCEAN),
    dict(id="capsule_corp", name="Capsule Corporation", build=capsule_corp,
         biomes=["minecraft:plains", "minecraft:sunflower_plains"]),
    dict(id="kami_lookout", name="Korin Tower and Kami's Lookout", build=kami_lookout, weight=1,
         biomes=["minecraft:plains", "minecraft:forest", "minecraft:savanna"]),
    dict(id="world_tournament", name="World Martial Arts Tournament", build=world_tournament,
         biomes=["minecraft:plains", "minecraft:forest", "minecraft:flower_forest"]),
    dict(id="red_ribbon_hq", name="Red Ribbon Army Headquarters", build=red_ribbon_hq, guardian="commander_red",
         biomes=["minecraft:forest", "minecraft:dark_forest", "minecraft:birch_forest"]),
    dict(id="namek_village", name="Namekian Village", build=namek_village,
         biomes=["minecraft:plains", "minecraft:savanna", "minecraft:sunflower_plains"]),
    dict(id="frieza_spaceship", name="Frieza's Spaceship", build=frieza_spaceship, guardian="frieza",
         biomes=["minecraft:plains", "minecraft:savanna", "minecraft:desert"]),
    dict(id="cell_games_arena", name="Cell Games Arena", build=cell_games_arena, guardian="cell",
         biomes=["minecraft:badlands", "minecraft:desert", "minecraft:savanna"]),
    # Dragon Ball
    dict(id="pilaf_castle", name="Pilaf's Castle", build=pilaf_castle, guardian="emperor_pilaf",
         biomes=["minecraft:desert", "minecraft:badlands"]),
    dict(id="muscle_tower", name="Muscle Tower", build=muscle_tower, guardian="general_white",
         biomes=["minecraft:snowy_plains", "minecraft:snowy_taiga"]),
    dict(id="baba_palace", name="Fortuneteller Baba's Palace", build=baba_palace, weight=1,
         biomes=["minecraft:desert", "minecraft:savanna"]),
    dict(id="goku_house", name="Goku's House, Mount Paozu", build=goku_house,
         biomes=["minecraft:forest", "minecraft:plains", "minecraft:birch_forest"]),
    # Dragon Ball Z
    dict(id="king_kai_planet", name="King Kai's Planet", build=king_kai_planet, sink=-22, adaptation="none", weight=1,
         biomes=["minecraft:plains", "minecraft:meadow", "minecraft:flower_forest"]),
    dict(id="saiyan_pod_crater", name="Saiyan Pod Crater", build=saiyan_pod_crater, sink=G + 6, guardian="nappa",
         biomes=["minecraft:plains", "minecraft:savanna", "minecraft:desert"]),
    dict(id="gero_lab", name="Dr. Gero's Lab", build=gero_lab, sink=10, guardian="dr_gero",
         biomes=["minecraft:taiga", "minecraft:snowy_taiga", "minecraft:stony_shore"]),
    dict(id="babidi_spaceship", name="Babidi's Spaceship", build=babidi_spaceship, sink=G + 18, guardian="dabura_db",
         biomes=["minecraft:forest", "minecraft:dark_forest", "minecraft:jungle"]),
    dict(id="majin_buu_house", name="Majin Buu's House", build=majin_buu_house, guardian="kid_buu",
         biomes=["minecraft:plains", "minecraft:savanna"]),
    # Dragon Ball GT
    dict(id="m2_fortress", name="M-2, Planet of Machine Mutants", build=m2_fortress, guardian="dr_myuu", weight=1,
         biomes=["minecraft:badlands", "minecraft:desert", "minecraft:stony_shore"]),
    # Dragon Ball Super
    dict(id="beerus_planet", name="Beerus' Planet", build=beerus_planet, sink=-24, adaptation="none", weight=1,
         guardian="beerus", biomes=["minecraft:plains", "minecraft:forest", "minecraft:jungle"]),
    dict(id="tournament_of_power", name="Tournament of Power Stage", build=tournament_of_power, weight=1,
         guardian="jiren", biomes=["minecraft:plains", "minecraft:snowy_plains", "minecraft:desert"]),
    dict(id="zeno_palace", name="Zeno's Palace", build=zeno_palace, sink=-26, adaptation="none", weight=1,
         biomes=["minecraft:plains", "minecraft:ocean", "minecraft:sunflower_plains"]),
    dict(id="planet_vampa", name="Planet Vampa", build=planet_vampa, sink=G + 4, guardian="broly",
         biomes=["minecraft:badlands", "minecraft:desert"]),
    # Xenoverse
    dict(id="time_nest", name="Time Nest", build=time_nest, weight=1, guardian="towa",
         biomes=["minecraft:plains", "minecraft:flower_forest", "minecraft:meadow"]),
    # Dragon Ball Daima
    dict(id="demon_palace", name="Palace of the First Demon World", build=demon_palace, guardian="gomah", weight=1,
         biomes=["minecraft:badlands", "minecraft:dark_forest", "minecraft:savanna"]),
    dict(id="demon_volcano", name="Floating Volcano, Third Demon World", build=demon_volcano, sink=-20, guardian="mechikabura",
         adaptation="none", biomes=["minecraft:badlands", "minecraft:savanna", "minecraft:desert"]),
]

LOOT = {
    "kame_house": [(f"{NS}:turtle_school_gi_top", 3), (f"{NS}:turtle_shell", 2), (f"{NS}:senzu_bean", 4, 1, 2), ("minecraft:cooked_cod", 12, 2, 6), ("minecraft:bread", 10, 2, 5), ("minecraft:book", 6, 1, 3),
                   ("minecraft:turtle_scute", 4, 1, 2), ("minecraft:emerald", 6, 1, 3)],
    "roshi_room": [(f"{NS}:dirty_magazine", 4), (f"{NS}:earth_dragon_ball_4", 1), ("minecraft:book", 10, 1, 3), ("minecraft:experience_bottle", 10, 2, 5),
                   ("minecraft:turtle_helmet", 2), ("minecraft:golden_apple", 3)],
    "capsule_lab": [(f"{NS}:dragon_radar", 2), (f"{NS}:capsule", 6, 1, 3), (f"{NS}:gravity_machine", 1), ("minecraft:redstone", 12, 2, 8), ("minecraft:iron_ingot", 12, 2, 6), ("minecraft:copper_ingot", 10, 2, 8),
                    ("minecraft:diamond", 3, 1, 2), ("minecraft:comparator", 4)],
    "capsule_room": [(f"{NS}:capsule_house", 3), (f"{NS}:capsule_corp_jacket_top", 3), (f"{NS}:time_machine_key", 1), ("minecraft:iron_ingot", 10, 2, 6), ("minecraft:gold_ingot", 8, 2, 5), ("minecraft:emerald", 8, 2, 5),
                     ("minecraft:ender_pearl", 4, 1, 2)],
    "kami_lookout": [(f"{NS}:sacred_water", 3), (f"{NS}:earth_dragon_ball_1", 1), ("minecraft:golden_apple", 4), ("minecraft:experience_bottle", 10, 2, 6),
                     ("minecraft:emerald", 8, 2, 5), ("minecraft:diamond", 3, 1, 2)],
    "korin_tower": [(f"{NS}:senzu_bean", 12, 1, 3), (f"{NS}:ultra_divine_water", 2), ("minecraft:sweet_berries", 12, 2, 6), ("minecraft:glow_berries", 8, 2, 6),
                    ("minecraft:experience_bottle", 6, 1, 3)],
    "time_chamber": [(f"{NS}:senzu_bean", 6, 1, 3), (f"{NS}:z_sword", 1), ("minecraft:experience_bottle", 14, 3, 8), ("minecraft:diamond", 4, 1, 3),
                     ("minecraft:enchanted_golden_apple", 1), ("minecraft:bread", 8, 2, 6)],
    "tournament_hall": [("minecraft:bread", 10, 2, 5), ("minecraft:cooked_chicken", 10, 2, 5), ("minecraft:paper", 8, 2, 6),
                        ("minecraft:emerald", 6, 1, 3)],
    "tournament_prize": [(f"{NS}:champion_cape", 3), (f"{NS}:earth_dragon_ball_3", 1), ("minecraft:gold_ingot", 12, 2, 8), ("minecraft:emerald", 12, 3, 8), ("minecraft:diamond", 4, 1, 3),
                         ("minecraft:golden_apple", 3)],
    "commander_red": [(f"{NS}:dragon_radar", 2), (f"{NS}:earth_dragon_ball_7", 1), ("minecraft:gold_ingot", 10, 2, 6), ("minecraft:diamond", 4, 1, 3), ("minecraft:emerald", 8, 2, 5),
                      ("minecraft:map", 6)],
    "red_ribbon_control": [(f"{NS}:dr_geros_confidential_disc", 2), ("minecraft:redstone", 12, 3, 9), ("minecraft:compass", 6), ("minecraft:map", 8),
                           ("minecraft:iron_ingot", 10, 2, 6)],
    "red_ribbon_armory": [(f"{NS}:flamethrower", 3), (f"{NS}:battle_jacket_key", 1), ("minecraft:iron_ingot", 12, 2, 8), ("minecraft:gunpowder", 12, 2, 8), ("minecraft:tnt", 4, 1, 2),
                          ("minecraft:crossbow", 4), ("minecraft:arrow", 8, 4, 12)],
    "namek_elder": [(f"{NS}:namekian_dragon_ball_1", 1), (f"{NS}:namekian_book_of_legends", 2), ("minecraft:experience_bottle", 12, 2, 6), ("minecraft:golden_apple", 4), ("minecraft:emerald", 8, 2, 5),
                    ("minecraft:diamond", 3, 1, 2)],
    "namek_house": [(f"{NS}:ajisa", 6, 1, 3), (f"{NS}:namekian_dragon_ball_4", 1), ("minecraft:water_bucket", 8), ("minecraft:wheat_seeds", 10, 2, 6), ("minecraft:lily_pad", 6, 1, 3),
                    ("minecraft:bone_meal", 10, 2, 6)],
    "frieza_ship": [(f"{NS}:scouter", 6), (f"{NS}:frieza_force_armor_chestplate", 3), (f"{NS}:royal_saiyan_armor_chestplate", 1), ("minecraft:amethyst_shard", 10, 2, 6), ("minecraft:diamond", 5, 1, 3), ("minecraft:ender_pearl", 8, 1, 3),
                    ("minecraft:netherite_scrap", 2)],
    "frieza_medical": [(f"{NS}:frieza_force_armor_scouter", 4), (f"{NS}:culture_fluid", 3), ("minecraft:golden_apple", 4), ("minecraft:glistering_melon_slice", 10, 2, 5),
                       ("minecraft:experience_bottle", 8, 2, 5)],
    "cell_games": [(f"{NS}:senzu_bean", 6, 1, 3), (f"{NS}:earth_dragon_ball_2", 1), ("minecraft:diamond", 5, 1, 3), ("minecraft:gold_ingot", 10, 2, 6), ("minecraft:experience_bottle", 12, 2, 6),
                   ("minecraft:enchanted_golden_apple", 1)],
    "pilaf_throne": [(f"{NS}:emperor_pilaf_sword", 2), (f"{NS}:dragon_radar", 1), ("minecraft:gold_ingot", 10, 2, 6), ("minecraft:emerald", 8, 1, 4), ("minecraft:cake", 3),
                     ("minecraft:diamond", 2, 1, 2)],
    "pilaf_maze": [("minecraft:arrow", 10, 4, 12), ("minecraft:tnt", 4, 1, 2), ("minecraft:iron_ingot", 10, 1, 4)],
    "muscle_tower": [("minecraft:iron_ingot", 12, 2, 6), ("minecraft:gunpowder", 10, 2, 6), ("minecraft:map", 6),
                     ("minecraft:diamond", 2, 1, 2)],
    "baba_palace": [(f"{NS}:crystal_ball", 2), ("minecraft:ender_eye", 4, 1, 2), ("minecraft:amethyst_shard", 10, 2, 6), ("minecraft:emerald", 10, 2, 5),
                    ("minecraft:experience_bottle", 8, 1, 4)],
    "goku_house": [(f"{NS}:chi_chis_helmet", 2), (f"{NS}:electric_rice_cooker", 2), ("minecraft:cooked_beef", 14, 2, 8), ("minecraft:cooked_salmon", 10, 2, 6), ("minecraft:bread", 10, 2, 6),
                   ("minecraft:apple", 8, 2, 6)],
    "grandpa_gohan": [(f"{NS}:four_star_dragon_ball_hat", 2), (f"{NS}:power_pole", 1), (f"{NS}:earth_dragon_ball_4", 1), ("minecraft:book", 8, 1, 2), ("minecraft:stick", 10, 2, 6), ("minecraft:experience_bottle", 6, 1, 3)],
    "king_kai": [(f"{NS}:senzu_bean", 4, 1, 2), ("minecraft:experience_bottle", 12, 3, 8), ("minecraft:golden_apple", 4), ("minecraft:apple", 10, 2, 6)],
    "saiyan_pod": [(f"{NS}:saiyan_battle_armor_scouter", 4), (f"{NS}:scouter", 4), ("minecraft:iron_ingot", 10, 2, 6), ("minecraft:redstone", 10, 2, 6), ("minecraft:amethyst_shard", 6, 1, 4)],
    "gero_lab": [("minecraft:redstone", 14, 3, 9), ("minecraft:iron_ingot", 12, 2, 8), ("minecraft:observer", 4),
                 ("minecraft:diamond", 3, 1, 2)],
    "gero_computer": [(f"{NS}:dr_geros_confidential_disc", 3), (f"{NS}:energy_suction_device", 2), ("minecraft:redstone_block", 8, 1, 3), ("minecraft:comparator", 6, 1, 2), ("minecraft:diamond", 4, 1, 3)],
    "babidi_ship": [(f"{NS}:book_of_magic_items", 2), (f"{NS}:babidis_spaceship_key", 1), ("minecraft:ender_pearl", 8, 1, 3), ("minecraft:amethyst_shard", 10, 2, 6), ("minecraft:experience_bottle", 10, 2, 6),
                    ("minecraft:diamond", 3, 1, 2)],
    "dabura_floor": [("minecraft:blaze_rod", 8, 1, 3), ("minecraft:magma_cream", 8, 1, 3), ("minecraft:gold_ingot", 10, 2, 6)],
    "buu_house": [(f"{NS}:buu_gi_top", 3), (f"{NS}:fancy_chocolates_help_yourself", 4), ("minecraft:cake", 8), ("minecraft:cookie", 14, 4, 12), ("minecraft:pumpkin_pie", 10, 1, 4),
                  ("minecraft:sugar", 10, 2, 8)],
    "myuu_lab": [(f"{NS}:black_star_dragon_ball_1", 1), ("minecraft:redstone", 12, 2, 8), ("minecraft:iron_block", 4, 1, 2), ("minecraft:diamond", 4, 1, 3),
                 ("minecraft:netherite_scrap", 2)],
    "machine_mutant": [("minecraft:iron_ingot", 14, 2, 8), ("minecraft:copper_ingot", 12, 2, 8), ("minecraft:observer", 4)],
    "beerus_palace": [(f"{NS}:destroyer_garb_top", 2), (f"{NS}:super_dragon_ball_1", 1), ("minecraft:enchanted_golden_apple", 1), ("minecraft:diamond", 6, 1, 3), ("minecraft:netherite_scrap", 3),
                      ("minecraft:experience_bottle", 12, 3, 8)],
    "whis_table": [(f"{NS}:whis_symbol_gi_top", 3), (f"{NS}:angel_attendants_staff", 1), ("minecraft:cake", 6), ("minecraft:cooked_salmon", 10, 2, 6), ("minecraft:golden_carrot", 10, 2, 6),
                   ("minecraft:honey_bottle", 8, 1, 3)],
    "tournament_of_power": [(f"{NS}:pride_trooper_uniform_top", 3), (f"{NS}:super_dragon_ball_7", 1), ("minecraft:enchanted_golden_apple", 1), ("minecraft:diamond", 8, 1, 4),
                            ("minecraft:netherite_ingot", 1), ("minecraft:experience_bottle", 12, 3, 8)],
    "zeno_palace": [(f"{NS}:zenos_button", 1), (f"{NS}:zeno_orb", 2), ("minecraft:nether_star", 1), ("minecraft:diamond", 8, 2, 4), ("minecraft:end_crystal", 2),
                    ("minecraft:experience_bottle", 12, 3, 8)],
    "broly_cave": [(f"{NS}:brolys_ring", 2), (f"{NS}:broly_control_mechanism", 1), ("minecraft:cooked_porkchop", 12, 2, 6), ("minecraft:leather", 10, 2, 6), ("minecraft:bone", 10, 2, 6),
                   ("minecraft:diamond", 2, 1, 2)],
    "time_vault": [(f"{NS}:scroll_of_eternity", 2), (f"{NS}:time_ring", 2), ("minecraft:book", 12, 2, 6), ("minecraft:clock", 6), ("minecraft:experience_bottle", 12, 2, 6),
                   ("minecraft:diamond", 3, 1, 2)],
    "chronoa_home": [("minecraft:cake", 4), ("minecraft:cookie", 10, 2, 6), ("minecraft:feather", 10, 2, 6)],
    "demon_palace": [(f"{NS}:demon_realm_dragon_ball_1", 1), (f"{NS}:demon_realm_crystal", 4, 1, 2), (f"{NS}:demon_clothes_top", 3), ("minecraft:gold_ingot", 12, 2, 8), ("minecraft:diamond", 5, 1, 3), ("minecraft:ender_pearl", 8, 1, 3),
                     ("minecraft:netherite_scrap", 2)],
    "demon_volcano": [(f"{NS}:demon_realm_crystal", 6, 1, 3), (f"{NS}:dark_dragon_ball_1", 1), ("minecraft:magma_cream", 10, 1, 4), ("minecraft:blaze_powder", 10, 2, 5), ("minecraft:obsidian", 8, 2, 6),
                      ("minecraft:gold_nugget", 12, 3, 9)],
}
