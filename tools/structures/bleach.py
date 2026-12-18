"""Bleach landmarks.

References (Bleach wiki, bleach.fandom.com):
  Urahara Shop   - an ordinary-looking candy shop in Karakura Town that
                   caters to Shinigami; a vast training ground lies beneath it.
  Kurosaki Clinic - Isshin Kurosaki's private clinic and the family home.
  Senkaimon      - the giant gate on a courtyard high in the Seireitei;
                   white light pours out when it opens.
  Sokyoku Hill   - a rocky mesa with sheer cliffs at the centre of the
                   Seireitei, reached by a long zigzag stair; the Sokyoku
                   execution stand at the undercut end, a white forest at
                   the other.
  Las Noches     - Aizen's white fortress in Hueco Mundo: a main building
                   with a domed centre, five small towers on the dome and
                   several large towers around it.
"""
import math

from core import Build
from parts import GLYPHS, foundation, stone_lantern, tree

G = 3
NS = "bleach"


def urahara_shop():
    b = Build("urahara_shop")
    UG = 10
    Gs = G + UG
    W, D = 23, 21
    b.fill(0, 0, 0, W - 1, Gs - 2, D - 1, "minecraft:stone")
    b.fill(0, Gs - 1, 0, W - 1, Gs - 1, D - 1, "minecraft:grass_block")
    b.fill(2, Gs - 1, 14, W - 3, Gs - 1, D - 1, "minecraft:gravel")
    # the shop: single-storey wooden front with a two-storey living quarter behind
    x1, x2, z1, z2 = 4, 18, 3, 13
    b.box(x1, Gs - 1, z1, x2, Gs + 4, z2, "minecraft:spruce_planks", floor="minecraft:oak_planks",
          ceil="minecraft:spruce_planks")
    b.corners(x1, Gs, z1, x2, Gs + 4, z2, "minecraft:dark_oak_log[axis=y]")
    for x in range(x1 + 1, x2):
        for y in range(Gs, Gs + 3):
            b.set(x, y, z2, "minecraft:white_stained_glass_pane" if x % 3 else "minecraft:spruce_planks")
    b.air(10, Gs, z2, 12, Gs + 2, z2)
    b.hip_roof(x1, z1, x2, z2, Gs + 5, "deepslate_tile", overhang=1, flare=False)
    # shop sign: dark board with the shop crest
    b.fill(8, Gs + 3, z2 + 2, 14, Gs + 4, z2 + 2, "minecraft:dark_oak_planks")
    b.pixels(GLYPHS["urahara"][2:7], (9, Gs + 4, z2 + 3), (1, 0, 0), (0, -1, 0), {}, out=(0, 0, 1))
    b.fill(x1, Gs + 3, z2 + 1, x2, Gs + 3, z2 + 1, "minecraft:spruce_slab[type=top]")
    # candy shelves and counter
    for x in range(x1 + 1, x2, 2):
        b.barrel(x, Gs, z1 + 1, f"{NS}:chests/urahara_shop", facing="south")
    b.fill(x1 + 2, Gs, z1 + 5, x2 - 2, Gs, z1 + 5, "minecraft:spruce_slab[type=top]")
    b.chest(x2 - 1, Gs, z1 + 3, "west", f"{NS}:chests/urahara_shop_back")
    b.set(x1 + 1, Gs + 3, z1 + 5, "minecraft:lantern[hanging=true]")
    b.set(x2 - 1, Gs + 3, z1 + 5, "minecraft:lantern[hanging=true]")
    # hatch to the training ground below
    hx, hz = x1 + 2, z1 + 8
    b.set(hx, Gs - 1, hz, "minecraft:spruce_trapdoor[facing=south,half=top,open=false]")
    for y in range(G, Gs - 1):
        b.set(hx, y, hz, "minecraft:ladder[facing=south]")
    # the underground training ground: a desert cavern with rocks and dead trees
    b.fill(1, 0, 1, W - 2, 0, D - 2, "minecraft:sandstone")
    b.air(1, G - 1, 1, W - 2, Gs - 3, D - 2)
    b.fill(1, G - 2, 1, W - 2, G - 2, D - 2, "minecraft:sand")
    b.fill(1, Gs - 3, 1, W - 2, Gs - 3, D - 2, "minecraft:light_blue_concrete")    # painted sky ceiling
    for (x, z) in ((5, 5), (16, 15), (17, 4)):
        for y in range(G - 1, G + 4 + (x % 3)):
            b.fill(x, y, z, x + 1, y, z + 1, "minecraft:sandstone" if y % 3 else "minecraft:smooth_sandstone")
    for (x, z) in ((10, 16), (3, 15)):
        for y in range(G - 1, G + 3):
            b.set(x, y, z, "minecraft:stripped_oak_log[axis=y]")
        b.set(x + 1, G + 3, z, "minecraft:stripped_oak_log[axis=x]")
        b.set(x - 1, G + 2, z, "minecraft:stripped_oak_log[axis=x]")
    b.set(hx, G - 1, hz, "minecraft:sand")
    b.chest(12, G - 1, 9, "south", f"{NS}:chests/urahara_training_ground")
    for (x, z) in ((2, 2), (W - 3, 2), (2, D - 3), (W - 3, D - 3)):
        b.set(x, Gs - 4, z, "minecraft:lantern[hanging=true]")
    return b


def kurosaki_clinic():
    b = Build("kurosaki_clinic")
    W, D = 23, 21
    foundation(b, 0, 0, W - 1, D - 1)
    b.fill(2, G - 1, 14, W - 3, G - 1, D - 1, "minecraft:smooth_stone")
    x1, x2, z1, z2 = 3, 19, 3, 13
    wall = "minecraft:white_concrete"
    b.box(x1, G - 1, z1, x2, G + 8, z2, wall, floor="minecraft:birch_planks", ceil="minecraft:light_gray_concrete")
    b.fill(x1 + 1, G + 4, z1 + 1, x2 - 1, G + 4, z2 - 1, "minecraft:birch_planks")
    b.walls(x1, G + 4, z1, x2, G + 4, z2, "minecraft:light_gray_concrete")
    for x in range(x1 + 2, x2 - 1, 3):
        for y in (G + 1, G + 5):
            b.fill(x, y, z1, x + 1, y + 1, z1, "minecraft:glass_pane")
            b.fill(x, y, z2, x + 1, y + 1, z2, "minecraft:glass_pane")
    b.gable_roof(x1, z1, x2, z2, G + 9, "minecraft:dark_prismarine", axis="x", gable=wall)
    # clinic entrance with the red cross sign
    b.air(7, G, z2, 8, G + 2, z2)
    b.fill(6, G + 3, z2 + 1, 9, G + 3, z2 + 2, "minecraft:smooth_stone_slab[type=bottom]")
    cross = [".#.", "###", ".#."]
    b.fill(5, G + 4, z2 + 1, 9, G + 7, z2 + 1, "minecraft:white_concrete")
    b.pixels(cross, (6, G + 7, z2 + 2), (1, 0, 0), (0, -1, 0), {"#": "minecraft:red_concrete"})
    # family door on the side
    b.air(15, G, z2, 15, G + 1, z2)
    b.set(15, G, z2, "minecraft:birch_door[facing=south,half=lower,hinge=left,open=false]")
    b.set(15, G + 1, z2, "minecraft:birch_door[facing=south,half=upper,hinge=left,open=false]")
    # examination room and beds
    for x in (x1 + 2, x1 + 5):
        b.set(x, G, z1 + 1, "minecraft:white_bed[facing=north,part=head]")
        b.set(x, G, z1 + 2, "minecraft:white_bed[facing=north,part=foot]")
    b.set(x1 + 8, G, z1 + 1, "minecraft:brewing_stand[has_bottle_0=false,has_bottle_1=false,has_bottle_2=false]")
    b.chest(x1 + 9, G, z1 + 1, "south", f"{NS}:chests/kurosaki_clinic")
    b.fill(x1 + 11, G, z1 + 1, x2 - 1, G, z1 + 1, "minecraft:white_concrete")
    for i in range(4):
        b.set(x2 - 1, G + i, z2 - 2 - i, "minecraft:birch_stairs[facing=north]")
        b.air(x2 - 1, G + 4, z2 - 2 - i, x2 - 1, G + 4, z2 - 2 - i)
    b.set(x1 + 2, G + 5, z1 + 1, "minecraft:orange_bed[facing=north,part=head]")
    b.set(x1 + 2, G + 5, z1 + 2, "minecraft:orange_bed[facing=north,part=foot]")
    b.chest(x1 + 4, G + 5, z1 + 1, "south", f"{NS}:chests/kurosaki_home")
    b.set(x1 + 6, G + 5, z1 + 1, "minecraft:bookshelf")
    for x in range(x1 + 3, x2 - 1, 5):
        for y in (G + 3, G + 7):
            b.set(x, y, (z1 + z2) // 2, "minecraft:lantern[hanging=true]")
    return b


def senkaimon():
    b = Build("senkaimon")
    W, D = 33, 27
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:smooth_stone", under="minecraft:stone")
    c = W // 2
    # raised courtyard of white stone with a stair
    b.fill(2, G - 1, 2, W - 3, G + 2, D - 7, "minecraft:smooth_quartz")
    b.walls(2, G + 3, 2, W - 3, G + 3, D - 7, "minecraft:quartz_slab[type=bottom]")
    for i in range(4):
        b.fill(c - 3, G - 1 + i, D - 3 - i, c + 3, G - 1 + i, D - 3 - i, "minecraft:quartz_stairs[facing=south]")
        b.fill(c - 3, G - 1 + i, D - 2 - i, c + 3, G + 2, D - 2 - i, "minecraft:air") if i else None
    b.air(c - 3, G + 3, D - 7, c + 3, G + 3, D - 7)
    y0 = G + 3
    # the gate: tall red frame with paper doors and a tiled roof
    gx1, gx2 = c - 6, c + 6
    gz = 10
    for x in (gx1, gx1 + 1, gx2 - 1, gx2):
        b.fill(x, y0, gz - 1, x, y0 + 13, gz + 1, "minecraft:red_concrete")
    b.fill(gx1, y0 + 14, gz - 1, gx2, y0 + 15, gz + 1, "minecraft:red_concrete")
    b.fill(gx1 + 2, y0, gz, gx2 - 2, y0 + 13, gz, "minecraft:white_stained_glass")
    for y in range(y0, y0 + 14, 3):
        b.fill(gx1 + 2, y, gz, gx2 - 2, y, gz, "minecraft:stripped_dark_oak_log[axis=x]")
    b.fill(c, y0, gz, c, y0 + 13, gz, "minecraft:stripped_dark_oak_log[axis=y]")
    # light pouring from the gate
    for y in range(y0 + 2, y0 + 13, 3):
        b.set(c - 3, y, gz + 1, "minecraft:end_rod[facing=south]")
        b.set(c + 3, y, gz + 1, "minecraft:end_rod[facing=south]")
    b.hip_roof(gx1 - 1, gz - 2, gx2 + 1, gz + 2, y0 + 16, "deepslate_tile", overhang=2)
    # lanterns and guard posts
    for x in (5, W - 6):
        for z in (6, 15):
            stone_lantern(b, x, y0, z, stone="minecraft:smooth_quartz")
    b.chest(4, y0, 4, "south", f"{NS}:chests/senkaimon")
    b.set(W - 5, y0, 4, "minecraft:white_banner[rotation=0]")
    return b


def sokyoku_hill():
    b = Build("sokyoku_hill")
    W, D = 47, 41
    foundation(b, 0, 0, W - 1, D - 1, top="minecraft:grass_block")
    top = G + 22
    # the mesa: sheer cliffs, slightly irregular edge, undercut at the north end
    cx, cz = 23, 20
    for x in range(W):
        for z in range(D):
            rx, rz = (x - cx) / 21.0, (z - cz) / 18.0
            d = math.sqrt(rx * rx + rz * rz) + 0.05 * math.sin(x * 1.3) + 0.05 * math.cos(z * 1.7)
            if d > 1.0:
                continue
            bottom = G - 1
            if z < 8:     # undercut end
                bottom = G - 1 + (8 - z) * 2
            for y in range(bottom, top + 1):
                b.set(x, y, z, "minecraft:stone" if (x * 3 + y * 5 + z) % 13 else "minecraft:andesite")
            b.set(x, top + 1, z, "minecraft:grass_block")
            if bottom > G - 1:
                b.air(x, G - 1 + 1, z, x, bottom - 1, z)
    # zigzag stairway carved into the south cliff
    x, y, z, dx = 10, G, 37, 1
    while y < top + 1:
        for k in range(8):
            if y > top:
                break
            b.set(x, y, z, f"minecraft:stone_brick_stairs[facing={'east' if dx > 0 else 'west'}]")
            b.air(x, y + 1, z, x, y + 3, z)
            x += dx
            y += 1
        b.fill(x - dx, y - 1, z - 1, x - dx, y - 1, z, "minecraft:stone_bricks")
        z -= 1
        dx = -dx
    # the Sokyoku: execution scaffold and the giant halberd
    sx, sz = cx, 8
    fy = top + 2
    b.fill(sx - 4, top + 1, sz - 2, sx + 4, top + 1, sz + 2, "minecraft:polished_andesite")
    for x in (sx - 4, sx + 4):
        b.fill(x, fy, sz, x, fy + 24, sz, "minecraft:dark_oak_log[axis=y]")
    b.fill(sx - 4, fy + 24, sz, sx + 4, fy + 24, sz, "minecraft:dark_oak_log[axis=x]")
    b.fill(sx - 4, fy + 6, sz, sx + 4, fy + 6, sz, "minecraft:dark_oak_log[axis=x]")
    b.fill(sx, fy, sz, sx, fy + 12, sz, "minecraft:stripped_dark_oak_log[axis=y]")   # execution pole
    b.set(sx, fy + 13, sz, "minecraft:dark_oak_fence")
    for y in range(fy + 14, fy + 23):     # halberd shaft held in the frame
        b.set(sx, y, sz, "minecraft:iron_chain[axis=y]" if y < fy + 18 else "minecraft:gold_block")
    for k, (dx2, dy) in enumerate(((1, 22), (2, 21), (2, 22), (3, 22), (-1, 22), (-2, 21), (-2, 22), (-3, 22))):
        b.set(sx + dx2, fy + dy, sz, "minecraft:gold_block")
    b.set(sx, fy + 23, sz, "minecraft:gold_block")
    # the white forest at the south end
    for i, (x, z) in enumerate(((14, 28), (20, 31), (27, 30), (33, 26), (17, 24), (30, 22), (24, 26))):
        tree(b, x, top + 2, z, log="minecraft:pale_oak_log", leaves="minecraft:pale_oak_leaves", height=5,
             radius=2, seed=i)
    # Urahara's secret training cave in the cliff
    b.air(36, G, 30, 38, G + 2, 34)
    b.air(30, G, 22, 38, G + 5, 30)
    b.chest(31, G, 23, "south", f"{NS}:chests/sokyoku_hill")
    b.set(34, G + 4, 26, "minecraft:lantern[hanging=true]")
    return b


def las_noches():
    b = Build("las_noches")
    W = 49
    c = W // 2
    white = "minecraft:white_concrete"
    trim = "minecraft:quartz_block"
    foundation(b, 0, 0, W - 1, W - 1, top="minecraft:white_concrete_powder", under="minecraft:sandstone")
    # outer wall ring
    for y in range(G, G + 6):
        b.disc(c, c, y, 23, white, ring=True, thick=2)
    b.air(c - 2, G, c + 21, c + 2, G + 4, c + 23)
    # main dome
    R = 15
    b.cylinder(c, c, G, G + 5, R, white)
    b.disc(c, c, G - 1, R, "minecraft:smooth_quartz")
    b.dome(c, c, G + 6, R, white, ry=12, shell=1.5)
    b.disc(c, c, G + 5, R, trim, ring=True)
    b.air(c - 2, G, c + R - 2, c + 2, G + 4, c + R)
    # painted sky inside the dome
    for x in range(c - R, c + R + 1):
        for z in range(c - R, c + R + 1):
            for y in range(G + 6, G + 19):
                d = math.sqrt(((x - c) / R) ** 2 + ((z - c) / R) ** 2 + ((y - G - 6) / 12) ** 2)
                if 0.86 < d <= 0.93 and b.get(x, y, z) == "minecraft:air":
                    b.set(x, y, z, "minecraft:light_blue_concrete")
    # five small towers on the dome
    for (tx, tz) in ((c, c), (c - 7, c - 4), (c + 7, c - 4), (c - 5, c + 7), (c + 5, c + 7)):
        base = G + 6 + int(12 * math.sqrt(max(0.0, 1 - ((tx - c) / R) ** 2 - ((tz - c) / R) ** 2)))
        h = 9 if (tx, tz) == (c, c) else 6
        b.cylinder(tx, tz, base - 2, base + h, 2, white, hollow=False)
        b.disc(tx, tz, base + h + 1, 2, trim)
        b.set(tx, base + h + 2, tz, trim)
    # tall towers around the palace
    for k in range(6):
        t = 2 * math.pi * k / 6 + math.pi / 6
        tx = round(c + 19 * math.cos(t))
        tz = round(c + 19 * math.sin(t))
        b.cylinder(tx, tz, G, G + 24 + (k % 2) * 6, 2, white, hollow=False)
        b.disc(tx, tz, G + 25 + (k % 2) * 6, 2, trim)
        b.set(tx, G + 26 + (k % 2) * 6, tz, "minecraft:end_rod[facing=up]")
    # throne room
    b.fill(c - 3, G, c - 10, c + 3, G, c - 8, "minecraft:quartz_stairs[facing=south]")
    b.fill(c - 1, G + 1, c - 10, c + 1, G + 1, c - 10, trim)
    b.set(c, G + 2, c - 10, "minecraft:quartz_stairs[facing=south]")
    b.fill(c - 1, G + 3, c - 11, c + 1, G + 6, c - 11, trim)
    b.fill(c - 1, G - 1, c - 7, c + 1, G - 1, c + R - 1, "minecraft:black_concrete")
    b.chest(c - 4, G, c - 10, "south", f"{NS}:chests/las_noches_throne")
    b.chest(c + 4, G, c - 10, "south", f"{NS}:chests/las_noches")
    # Espada meeting table
    b.fill(c - 1, G, c - 4, c + 1, G, c + 4, "minecraft:polished_deepslate_slab[type=top]")
    for z in range(c - 4, c + 5, 2):
        b.set(c - 2, G, z, "minecraft:quartz_stairs[facing=east]")
        b.set(c + 2, G, z, "minecraft:quartz_stairs[facing=west]")
    # Arrancar and Hollows within the walls
    b.spawner(c - 9, G, c + 5, "bleach:arrancar_numeros", count=1, max_nearby=3)
    b.spawner(c + 9, G, c + 5, "bleach:hollow", count=2, max_nearby=4)
    for (x, z) in ((c - 10, c), (c + 10, c), (c, c + 10)):
        b.set(x, G + 4, z, "minecraft:end_rod[facing=down]")
    return b


STRUCTURES = [
    dict(id="urahara_shop", weight=3, name="Urahara Shop", build=urahara_shop, sink=G + 10,
         biomes=["minecraft:plains", "minecraft:sunflower_plains", "minecraft:forest", "minecraft:birch_forest"]),
    dict(id="kurosaki_clinic", weight=3, name="Kurosaki Clinic", build=kurosaki_clinic,
         biomes=["minecraft:plains", "minecraft:sunflower_plains", "minecraft:forest"]),
    dict(id="senkaimon", name="Senkaimon", build=senkaimon,
         biomes=["minecraft:forest", "minecraft:birch_forest",
                 "minecraft:plains"]),
    dict(id="sokyoku_hill", weight=1, name="Sokyoku Hill", build=sokyoku_hill,
         biomes=["minecraft:plains", "minecraft:savanna", "minecraft:sunflower_plains"]),
    dict(id="las_noches", weight=1, name="Las Noches", build=las_noches,
         biomes=["minecraft:desert"],
         spawn_overrides={"monster": [("bleach:hollow", 8, 1, 2), ("bleach:crawler_hollow", 6, 1, 2),
                                      ("bleach:arrancar_numeros", 3, 1, 1)]}),
]

LOOT = {
    "urahara_shop": [
        ("minecraft:cookie", 15, 2, 8), ("minecraft:sugar", 12, 2, 6), ("minecraft:honey_bottle", 6, 1, 2),
        ("minecraft:sweet_berries", 10, 2, 8), ("minecraft:emerald", 4, 1, 2),
    ],
    "urahara_shop_back": [
        ("bleach:urahara_hat", 2), ("bleach:urahara_coat", 2), ("bleach:urahara_geta", 2), ("bleach:urahara_pants", 2),
        ("bleach:asauchi", 4), ("minecraft:experience_bottle", 8, 1, 4), ("minecraft:ender_pearl", 6, 1, 3),
    ],
    "urahara_training_ground": [
        ("bleach:benihime", 1), ("bleach:asauchi", 4), ("bleach:shihakusho_kosode", 3), ("bleach:shihakusho_hakama", 3),
        ("minecraft:golden_apple", 4), ("minecraft:diamond", 4, 1, 2), ("minecraft:experience_bottle", 10, 2, 6),
    ],
    "kurosaki_clinic": [
        ("minecraft:potion", 8), ("minecraft:glistering_melon_slice", 8, 1, 3), ("minecraft:golden_carrot", 8, 1, 4),
        ("minecraft:paper", 10, 2, 5), ("minecraft:honey_bottle", 6, 1, 2), ("minecraft:golden_apple", 2),
    ],
    "kurosaki_home": [
        ("bleach:zangetsu", 1), ("bleach:shihakusho_kosode", 3), ("bleach:shihakusho_waraji", 3),
        ("minecraft:bread", 10, 2, 5), ("minecraft:cookie", 10, 2, 6), ("minecraft:emerald", 5, 1, 3),
    ],
    "senkaimon": [
        ("bleach:shihakusho_kosode", 4), ("bleach:shihakusho_hakama", 4), ("bleach:shihakusho_waraji", 4),
        ("bleach:shihakusho_hachimaki", 3), ("bleach:asauchi", 4), ("bleach:onmitsukido_hood", 2),
        ("minecraft:ender_pearl", 6, 1, 3), ("minecraft:experience_bottle", 6, 1, 4),
    ],
    "sokyoku_hill": [
        ("bleach:captain_haori", 2), ("bleach:kenseikan", 2), ("bleach:senbonzakura", 1), ("bleach:sode_no_shirayuki", 1),
        ("bleach:asauchi", 4), ("minecraft:diamond", 4, 1, 3), ("minecraft:experience_bottle", 10, 2, 6),
    ],
    "las_noches": [
        ("bleach:arrancar_jacket", 4), ("bleach:arrancar_hakama", 4), ("bleach:arrancar_sandals", 4),
        ("bleach:arrancar_mask_fragment", 6, 1, 2), ("bleach:numeros_blade", 4), ("minecraft:bone", 12, 2, 8),
        ("minecraft:experience_bottle", 8, 1, 4),
    ],
    "las_noches_throne": [
        ("bleach:kyoka_suigetsu", 1), ("bleach:murcielago", 1), ("bleach:pantera", 1), ("bleach:santa_teresa", 1),
        ("bleach:ulquiorra_helmet", 1), ("minecraft:diamond", 6, 1, 3), ("minecraft:netherite_scrap", 2),
        ("minecraft:experience_bottle", 10, 3, 8),
    ],
}
