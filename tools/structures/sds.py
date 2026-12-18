"""The Seven Deadly Sins landmarks.

References (Seven Deadly Sins wiki, nanatsu-no-taizai.fandom.com):
  Boar Hat           - Meliodas' tavern, carried around Britannia on the back
                       of the giant pig Hawk's Mama.
  Liones Castle      - the royal castle of the Kingdom of Liones, home of the
                       Holy Knights.
  Fairy King's Forest - the fairies' forest around the Sacred Tree, whose
                       Fountain of Youth Elaine guarded.
  Great Vaizel Rock  - the rock pillar in the merchant town of Vaizel where the
                       annual fighting festival is held.
"""
import math

from core import Build
from parts import foundation, tree

G = 3
NS = "sds"


def boar_hat():
    b = Build("boar_hat")
    W, D = 27, 37
    foundation(b, 0, 0, W - 1, D - 1)
    pink, dark = "minecraft:pink_terracotta", "minecraft:brown_terracotta"
    cx = W // 2
    # Hawk's Mama: an ellipsoid body on four stubby legs
    body_y, rx, ry, rz = G + 11, 9.5, 8.0, 13.0
    for x in range(W):
        for z in range(D):
            for y in range(G, G + 20):
                d = ((x - cx) / rx) ** 2 + ((y - body_y) / ry) ** 2 + ((z - 17) / rz) ** 2
                if d <= 1.0:
                    b.set(x, y, z, pink if (x + z * 3 + y) % 17 else "minecraft:pink_concrete")
    for (lx, lz) in ((cx - 6, 9), (cx + 5, 9), (cx - 6, 24), (cx + 5, 24)):
        b.fill(lx, G, lz, lx + 1, G + 5, lz + 1, pink)
        b.fill(lx, G, lz, lx + 1, G, lz + 1, dark)
    # head, snout and ears
    hz = 31
    for x in range(cx - 5, cx + 6):
        for y in range(G + 5, G + 16):
            for z in range(hz - 3, hz + 4):
                if ((x - cx) / 5.5) ** 2 + ((y - G - 10) / 5.5) ** 2 + ((z - hz) / 4) ** 2 <= 1:
                    b.set(x, y, z, pink)
    b.fill(cx - 2, G + 7, hz + 4, cx + 2, G + 10, hz + 5, "minecraft:pink_concrete")
    b.set(cx - 1, G + 8, hz + 6, dark)
    b.set(cx + 1, G + 8, hz + 6, dark)
    for sx in (-1, 1):
        b.set(cx + sx * 3, G + 12, hz + 4, "minecraft:black_concrete")
        b.fill(cx + sx * 4, G + 15, hz - 1, cx + sx * 5, G + 17, hz, pink)
    # flatten the back and build the tavern on it
    deck = G + 18
    b.fill(cx - 7, deck, 7, cx + 7, deck, 26, "minecraft:spruce_planks")
    b.air(cx - 7, deck + 1, 7, cx + 7, deck + 20, 26)
    x1, x2, z1, z2 = cx - 6, cx + 6, 9, 24
    b.box(x1, deck, z1, x2, deck + 6, z2, "minecraft:oak_planks", floor="minecraft:spruce_planks",
          ceil="minecraft:spruce_planks")
    b.corners(x1, deck + 1, z1, x2, deck + 6, z2, "minecraft:stripped_spruce_log[axis=y]")
    for z in range(z1 + 2, z2 - 1, 3):
        b.fill(x1, deck + 2, z, x1, deck + 3, z, "minecraft:glass_pane")
        b.fill(x2, deck + 2, z, x2, deck + 3, z, "minecraft:glass_pane")
    b.gable_roof(x1, z1, x2, z2, deck + 7, "minecraft:spruce", axis="z", gable="minecraft:oak_planks")
    # boar head sign over the door
    b.air(cx, deck + 1, z2, cx, deck + 2, z2)
    b.fill(cx - 1, deck + 4, z2 + 1, cx + 1, deck + 6, z2 + 1, "minecraft:pink_terracotta")
    b.set(cx, deck + 4, z2 + 2, "minecraft:pink_concrete")
    # bar, kegs and tables
    b.fill(x1 + 1, deck + 1, z1 + 3, x2 - 1, deck + 1, z1 + 3, "minecraft:spruce_slab[type=top]")
    for x in range(x1 + 1, x2, 2):
        b.barrel(x, deck + 1, z1 + 1, f"{NS}:chests/boar_hat", facing="south")
    b.chest(x2 - 1, deck + 1, z1 + 2, "west", f"{NS}:chests/boar_hat_cellar")
    for (tx, tz) in ((cx - 3, 17), (cx + 3, 17), (cx - 3, 21), (cx + 3, 21)):
        b.set(tx, deck + 1, tz, "minecraft:spruce_fence")
        b.set(tx, deck + 2, tz, "minecraft:spruce_pressure_plate")
        b.set(tx - 1, deck + 1, tz, "minecraft:spruce_stairs[facing=east]")
        b.set(tx + 1, deck + 1, tz, "minecraft:spruce_stairs[facing=west]")
    for z in (12, 18, 23):
        b.set(cx, deck + 5, z, "minecraft:lantern[hanging=true]")
    # ladder up the pig's flank
    b.air(cx + 8, G, 17, cx + 10, deck, 17)
    for y in range(G, deck + 1):
        b.set(cx + 8, y, 17, "minecraft:ladder[facing=east]")
        b.set(cx + 7, y, 17, pink)
    return b


def liones_castle():
    b = Build("liones_castle")
    W, D = 47, 43
    foundation(b, 0, 0, W - 1, D - 1)
    stone, roof = "minecraft:stone_bricks", "minecraft:light_blue_terracotta"
    c = W // 2
    # curtain wall with corner towers
    x1, x2, z1, z2 = 3, W - 4, 3, D - 4
    for y in range(G - 1, G + 9):
        b.walls(x1, y, z1, x2, y, z2, stone)
    for x in range(x1, x2 + 1, 2):
        b.set(x, G + 9, z1, stone)
        b.set(x, G + 9, z2, stone)
    for z in range(z1, z2 + 1, 2):
        b.set(x1, G + 9, z, stone)
        b.set(x2, G + 9, z, stone)
    for (tx, tz) in ((x1, z1), (x2, z1), (x1, z2), (x2, z2)):
        b.cylinder(tx, tz, G - 1, G + 14, 3, stone)
        b.cone(tx, tz, G + 15, 4, 7, roof)
    # gatehouse
    b.air(c - 2, G, z2, c + 2, G + 4, z2)
    b.fill(c - 4, G - 1, z2 - 1, c + 4, G + 12, z2 + 1, stone)
    b.air(c - 2, G, z2 - 1, c + 2, G + 4, z2 + 1)
    b.fill(c - 2, G + 4, z2 + 1, c + 2, G + 4, z2 + 1, "minecraft:iron_bars")
    for x in (c - 3, c + 3):
        b.set(x, G + 9, z2 + 2, "minecraft:blue_wall_banner[facing=south]")
    # the keep: tall central block with spired towers
    kx1, kx2, kz1, kz2 = c - 9, c + 9, 8, 24
    b.box(kx1, G - 1, kz1, kx2, G + 20, kz2, "minecraft:polished_diorite", floor="minecraft:polished_andesite",
          ceil="minecraft:smooth_stone")
    for y in (G + 5, G + 10, G + 15):
        b.fill(kx1 + 1, y, kz1 + 1, kx2 - 1, y, kz2 - 1, "minecraft:spruce_planks")
    for x in range(kx1 + 2, kx2 - 1, 3):
        for y in (G + 2, G + 7, G + 12, G + 17):
            b.fill(x, y, kz2, x, y + 1, kz2, "minecraft:glass_pane")
            b.fill(x, y, kz1, x, y + 1, kz1, "minecraft:glass_pane")
    b.gable_roof(kx1, kz1, kx2, kz2, G + 21, "minecraft:prismarine_brick", axis="x",
                 gable="minecraft:polished_diorite")
    for (tx, tz, h) in ((kx1, kz2, 30), (kx2, kz2, 30), (c, kz1, 36)):
        b.cylinder(tx, tz, G - 1, G + h, 3, "minecraft:polished_diorite")
        b.cone(tx, tz, G + h + 1, 4, 9, roof)
        b.set(tx, G + h + 10, tz, "minecraft:lightning_rod[facing=up]")
    b.air(c - 1, G, kz2, c + 1, G + 3, kz2)
    # throne room
    b.fill(c - 1, G - 1, kz1 + 1, c + 1, G - 1, kz2 - 1, "minecraft:red_terracotta")
    b.fill(c - 2, G, kz1 + 1, c + 2, G, kz1 + 2, "minecraft:polished_diorite")
    b.set(c, G + 1, kz1 + 1, "minecraft:quartz_stairs[facing=south]")
    b.set(c, G + 2, kz1 + 1, "minecraft:gold_block")
    b.chest(c - 3, G, kz1 + 1, "south", f"{NS}:chests/liones_castle_treasury")
    b.chest(c + 3, G, kz1 + 1, "south", f"{NS}:chests/liones_castle")
    for x in (kx1 + 3, kx2 - 3):
        for z in range(kz1 + 3, kz2 - 2, 4):
            b.fill(x, G, z, x, G + 4, z, "minecraft:quartz_pillar[axis=y]")
    for i in range(5):
        b.set(kx2 - 2, G + i, kz2 - 2 - i, "minecraft:stone_brick_stairs[facing=north]")
        b.air(kx2 - 2, G + 5, kz2 - 2 - i, kx2 - 2, G + 5, kz2 - 2 - i)
    # courtyard: training dummies and the knights' barracks
    b.fill(x1 + 1, G - 1, kz2 + 2, x2 - 1, G - 1, z2 - 1, "minecraft:gravel")
    b.fill(c - 1, G - 1, kz2 + 1, c + 1, G - 1, z2, "minecraft:stone_bricks")
    for x in (8, 12, 34, 38):
        b.set(x, G, 31, "minecraft:oak_fence")
        b.set(x, G + 1, 31, "minecraft:hay_block")
        b.set(x, G + 2, 31, "minecraft:carved_pumpkin[facing=south]")
    b.chest(x1 + 1, G, z2 - 1, "east", f"{NS}:chests/liones_castle")
    return b


def sacred_tree():
    b = Build("sacred_tree")
    W = 45
    c = W // 2
    foundation(b, 0, 0, W - 1, W - 1, top="minecraft:moss_block")
    # trunk: a wide hollow cylinder with buttress roots
    trunk_h = 30
    b.cylinder(c, c, G - 1, G + trunk_h, 5, "minecraft:jungle_wood[axis=y]")
    for k in range(8):
        t = 2 * math.pi * k / 8
        for r in range(5, 10):
            h = max(0, 9 - r) + 1
            x = round(c + r * math.cos(t))
            z = round(c + r * math.sin(t))
            b.fill(x, G - 1, z, x, G - 1 + h, z, "minecraft:jungle_wood[axis=y]")
    # branches and a vast canopy
    top = G + trunk_h
    for k in range(6):
        t = 2 * math.pi * k / 6 + 0.3
        for r in range(4, 14):
            b.set(round(c + r * math.cos(t)), top - 4 + r // 3, round(c + r * math.sin(t)),
                  "minecraft:jungle_wood[axis=y]")
    for y in range(top - 5, top + 7):
        rr = 19 - abs(y - top) * 1.4
        for x in range(W):
            for z in range(W):
                d = math.hypot(x - c, z - c) + 1.5 * math.sin(x * 0.9 + z * 0.6)
                if d <= rr and b.get(x, y, z) is None:
                    b.set(x, y, z, "minecraft:azalea_leaves[persistent=true]" if (x + y + z) % 7
                          else "minecraft:flowering_azalea_leaves[persistent=true]")
    # interior: spiral stair up to fairy houses in the crown
    for y in range(G, top):
        a = (y - G) * 0.6
        x = round(c + 3 * math.cos(a))
        z = round(c + 3 * math.sin(a))
        b.set(x, y, z, "minecraft:jungle_slab[type=top]")
    b.air(c - 1, G, c + 5, c + 1, G + 2, c + 5)
    for (hx, hz) in ((c - 9, c - 3), (c + 8, c + 4), (c + 1, c - 10)):
        b.box(hx - 2, top - 2, hz - 2, hx + 2, top + 2, hz + 2, "minecraft:mushroom_stem[down=true,up=true,north=true,south=true,east=true,west=true]",
              floor="minecraft:jungle_planks")
        b.dome(hx, hz, top + 3, 3, "minecraft:red_mushroom_block[down=true,up=true,north=true,south=true,east=true,west=true]",
               inside=None, ry=2)
        b.air(hx, top - 1, hz + 2, hx, top, hz + 2)
        b.chest(hx, top - 1, hz, "south", f"{NS}:chests/sacred_tree")
    # the Fountain of Youth at the foot of the tree
    fx, fz = c, c + 13
    b.disc(fx, fz, G - 1, 4, "minecraft:mossy_stone_bricks")
    b.disc(fx, fz, G - 1, 3, "minecraft:water")
    b.disc(fx, fz, G - 2, 3, "minecraft:prismarine")
    b.set(fx, G - 1, fz, "minecraft:sea_lantern")
    b.chest(fx + 4, G, fz, "west", f"{NS}:chests/fountain_of_youth")
    for (x, z) in ((5, 6), (38, 8), (6, 38), (39, 37)):
        tree(b, x, G, z, log="minecraft:birch_log", leaves="minecraft:birch_leaves", height=6, radius=2, seed=x)
    return b


def vaizel_arena():
    b = Build("vaizel_arena")
    W = 45
    c = W // 2
    foundation(b, 0, 0, W - 1, W - 1, top="minecraft:coarse_dirt")
    # the Great Vaizel Rock with the ring on top
    R = 11
    top = G + 14
    for y in range(G - 1, top + 1):
        r = R + max(0, (G + 4 - y)) * 0.6
        for x in range(W):
            for z in range(W):
                d = math.hypot(x - c, z - c) + 0.8 * math.sin(x * 1.1) * math.cos(z * 0.7)
                if d <= r:
                    b.set(x, y, z, "minecraft:stone" if (x * 5 + y + z * 3) % 9 else "minecraft:granite")
    b.disc(c, c, top, R - 1, "minecraft:smooth_stone")
    b.disc(c, c, top, R - 1, "minecraft:polished_andesite", ring=True)
    for k in range(12):
        t = 2 * math.pi * k / 12
        x, z = round(c + (R - 1) * math.cos(t)), round(c + (R - 1) * math.sin(t))
        b.fill(x, top + 1, z, x, top + 3, z, "minecraft:spruce_fence")
        b.set(x, top + 4, z, "minecraft:lantern[hanging=false]")
    # winding ramp around the rock
    for i in range(0, 64):
        a = i * 0.21
        y = G + i * (top - G) // 64
        x = round(c + (R + 4) * math.cos(a))
        z = round(c + (R + 4) * math.sin(a))
        b.fill(x, G - 1, z, x, y, z, "minecraft:cobblestone")
        b.set(x, y + 1, z, "minecraft:cobblestone_slab[type=bottom]")
    # spectator stands and market stalls around the base
    for k in range(16):
        t = 2 * math.pi * k / 16
        for s in range(3):
            x = round(c + (R + 7 + s) * math.cos(t))
            z = round(c + (R + 7 + s) * math.sin(t))
            b.fill(x, G - 1, z, x, G - 1 + s, z, "minecraft:oak_planks")
    colors = ("red", "yellow", "blue", "lime")
    for i, (x, z) in enumerate(((3, 3), (W - 7, 3), (3, W - 7), (W - 7, W - 7))):
        for (dx, dz) in ((0, 0), (3, 0), (0, 3), (3, 3)):
            b.fill(x + dx, G, z + dz, x + dx, G + 2, z + dz, "minecraft:oak_fence")
        b.fill(x, G + 3, z, x + 3, G + 3, z + 3, f"minecraft:{colors[i]}_wool")
        b.barrel(x + 1, G, z + 1, f"{NS}:chests/vaizel_market")
    b.chest(c, top + 1, c, "south", f"{NS}:chests/vaizel_prize")
    return b


STRUCTURES = [
    dict(id="boar_hat", weight=3, name="Boar Hat", build=boar_hat,
         biomes=["minecraft:plains", "minecraft:sunflower_plains", "minecraft:savanna"]),
    dict(id="liones_castle", weight=1, name="Liones Castle", build=liones_castle,
         biomes=["minecraft:plains", "minecraft:sunflower_plains", "minecraft:forest"]),
    dict(id="sacred_tree", name="Sacred Tree, Fairy King's Forest", build=sacred_tree,
         biomes=["minecraft:forest", "minecraft:flower_forest", "minecraft:birch_forest",
                 "minecraft:old_growth_birch_forest", "minecraft:dark_forest"],
         spawn_overrides={"monster": [("sds:troll", 2, 1, 1), ("sds:black_hound", 4, 1, 2)]}),
    dict(id="vaizel_arena", name="Great Vaizel Rock", build=vaizel_arena,
         biomes=["minecraft:savanna", "minecraft:plains", "minecraft:badlands"]),
]

LOOT = {
    "boar_hat": [
        ("minecraft:honey_bottle", 15, 1, 4), ("minecraft:potion", 6), ("minecraft:cooked_porkchop", 10, 2, 5),
        ("minecraft:bread", 10, 2, 5), ("minecraft:apple", 8, 2, 5), ("minecraft:emerald", 5, 1, 3),
    ],
    "boar_hat_cellar": [
        ("sds:lostvayne", 1), ("sds:sin_vest", 2), ("sds:sin_trousers", 2), ("sds:sin_boots", 2),
        ("minecraft:honey_bottle", 10, 2, 6), ("minecraft:diamond", 4, 1, 2), ("minecraft:experience_bottle", 8, 1, 4),
    ],
    "liones_castle": [
        ("sds:holy_knight_helm", 3), ("sds:holy_knight_cuirass", 3), ("sds:holy_knight_greaves", 3),
        ("sds:holy_knight_sabatons", 3), ("sds:holy_knight_sword", 3), ("minecraft:iron_ingot", 12, 2, 6),
        ("minecraft:arrow", 8, 4, 12), ("minecraft:bread", 8, 2, 5),
    ],
    "liones_castle_treasury": [
        ("sds:liones_crown", 2), ("sds:liones_regalia", 2), ("sds:liones_hose", 2), ("sds:liones_shoes", 2),
        ("minecraft:gold_ingot", 12, 2, 8), ("minecraft:diamond", 6, 1, 3), ("minecraft:emerald", 8, 2, 6),
    ],
    "sacred_tree": [
        ("sds:fairy_king_crown", 1), ("sds:fairy_king_hoodie", 2), ("sds:fairy_king_trousers", 2),
        ("sds:fairy_king_shoes", 2), ("sds:fairy_bow", 3), ("minecraft:honeycomb", 10, 1, 4),
        ("minecraft:glow_berries", 12, 2, 6), ("minecraft:experience_bottle", 6, 1, 4),
    ],
    "fountain_of_youth": [
        ("sds:chastiefol", 1), ("minecraft:golden_apple", 6), ("minecraft:enchanted_golden_apple", 1),
        ("minecraft:potion", 10), ("minecraft:experience_bottle", 10, 2, 6),
    ],
    "vaizel_market": [
        ("minecraft:emerald", 10, 1, 4), ("minecraft:leather", 10, 2, 5), ("minecraft:iron_ingot", 8, 1, 4),
        ("sds:giant_hairband", 2), ("sds:giant_boots", 2), ("minecraft:bread", 10, 2, 5),
    ],
    "vaizel_prize": [
        ("sds:giant_leotard", 2), ("sds:gideon", 1), ("sds:aldan", 1), ("minecraft:diamond", 6, 1, 3),
        ("minecraft:gold_ingot", 10, 3, 8), ("minecraft:experience_bottle", 10, 2, 6),
    ],
}
