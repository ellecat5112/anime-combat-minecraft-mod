"""Reusable pieces: torii gates, lanterns, trees, statues, glyphs."""
import math
import random


def foundation(b, x1, z1, x2, z2, top="minecraft:grass_block", under="minecraft:dirt", depth=3):
    """Solid ground under a footprint: y=0..depth-1, with `top` on the last layer."""
    b.fill(x1, 0, z1, x2, depth - 2, z2, under)
    b.fill(x1, depth - 1, z1, x2, depth - 1, z2, top)


def clear_above(b, x1, y1, z1, x2, y2, z2):
    """Air over a footprint so terrain and trees do not cut into the build."""
    b.fill(x1, y1, z1, x2, y2, z2, "minecraft:air", only_empty=True)


def torii(b, x, y, z, width=7, height=7, axis="x", colour="minecraft:red_concrete",
          beam="minecraft:black_concrete"):
    """Torii gate centred on (x, z), posts `width` apart, facing along the other axis."""
    half = width // 2
    def p(i, yy):
        return (x + i, yy, z) if axis == "x" else (x, yy, z + i)
    for i in (-half, half):
        for yy in range(y, y + height):
            b.set(*p(i, yy), colour)
        b.set(*p(i, y), "minecraft:stone_bricks")
    for i in range(-half - 1, half + 2):
        b.set(*p(i, y + height - 2), colour)       # nuki
    b.set(*p(0, y + height - 1), colour)            # gakuzuka
    for i in range(-half - 2, half + 3):
        b.set(*p(i, y + height), beam)              # kasagi
    for i in (-half - 2, half + 2):
        b.set(*p(i, y + height + 1), beam)


def stone_lantern(b, x, y, z, stone="minecraft:stone_bricks"):
    b.set(x, y, z, stone)
    b.set(x, y + 1, z, "minecraft:stone_brick_wall")
    b.set(x, y + 2, z, "minecraft:lantern[hanging=false]")
    b.set(x, y + 3, z, "minecraft:stone_brick_slab[type=bottom]")


def tree(b, x, y, z, log="minecraft:oak_log", leaves="minecraft:oak_leaves", height=5, radius=2, seed=0):
    rnd = random.Random(seed)
    for yy in range(y, y + height):
        b.set(x, yy, z, log)
    top = y + height
    for dy in range(-2, 2):
        r = radius - (1 if dy == 1 else 0)
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if abs(dx) == r and abs(dz) == r and rnd.random() < 0.6:
                    continue
                if b.get(x + dx, top + dy, z + dz) in (None, "minecraft:air"):
                    b.set(x + dx, top + dy, z + dz, leaves + "[persistent=true]")


def humanoid_statue(b, x, y, z, h, facing="south", stone="minecraft:stone", dark="minecraft:andesite",
                    hair=None, robe=None, pose="seal"):
    """A blocky statue about `h` tall, standing at (x, y, z) (centre of feet)."""
    s = h / 22.0
    hair = hair or dark
    robe = robe or stone
    def put(dx, dy, dz, st):
        # local: dx across, dz forward (towards `facing`)
        if facing == "south":
            b.set(x + dx, y + dy, z + dz, st)
        elif facing == "north":
            b.set(x - dx, y + dy, z - dz, st)
        elif facing == "east":
            b.set(x + dz, y + dy, z - dx, st)
        else:
            b.set(x - dz, y + dy, z + dx, st)
    def cuboid(x1, x2, y1, y2, z1, z2, st):
        for dx in range(round(x1 * s), round(x2 * s) + 1):
            for dy in range(round(y1 * s), round(y2 * s) + 1):
                for dz in range(round(z1 * s), round(z2 * s) + 1):
                    put(dx, dy, dz, st)
    # pedestal
    cuboid(-5, 5, 0, 1, -4, 4, dark)
    # legs and robe skirt
    cuboid(-3, -1, 2, 9, -1, 1, robe)
    cuboid(1, 3, 2, 9, -1, 1, robe)
    cuboid(-4, 4, 6, 10, -2, 2, robe)
    # torso and armour plates
    cuboid(-4, 4, 10, 16, -2, 2, robe)
    cuboid(-4, 4, 11, 15, 2, 2, stone)
    # shoulders
    cuboid(-6, -5, 14, 16, -2, 2, stone)
    cuboid(5, 6, 14, 16, -2, 2, stone)
    if pose == "seal":
        # upper arms down, forearms raised to a two-finger seal in front of the chest
        cuboid(-6, -5, 10, 13, -1, 1, robe)
        cuboid(5, 6, 10, 13, -1, 1, robe)
        cuboid(-5, -2, 10, 11, 1, 3, robe)
        cuboid(2, 5, 10, 11, 1, 3, robe)
        cuboid(-1, 1, 11, 15, 3, 4, stone)
    else:
        cuboid(-6, -5, 7, 13, -1, 1, robe)
        cuboid(5, 6, 7, 13, -1, 1, robe)
    # neck and head
    cuboid(-1, 1, 17, 17, -1, 1, stone)
    cuboid(-3, 3, 18, 22, -2, 2, stone)
    # hair: back and top
    cuboid(-3, 3, 22, 23, -3, 2, hair)
    cuboid(-4, 4, 15, 22, -4, -3, hair)
    # eyes
    put(round(-1 * s) - 0, round(20 * s), round(2 * s) + 1, dark)
    put(round(1 * s) + 0, round(20 * s), round(2 * s) + 1, dark)


# 9x9 glyphs, '#' = stroke
GLYPHS = {
    "fire": [   # 火
        "....#....",
        "....#....",
        ".#..#..#.",
        ".#..#.#..",
        "#...#....",
        "...#.#...",
        "..#...#..",
        ".#.....#.",
        "#.......#",
    ],
    "leaf": [   # Konoha leaf symbol
        "...###...",
        "..#...#..",
        ".#..#..#.",
        "#..#.#..#",
        "#..#..#.#",
        "#...##..#",
        ".#.....#.",
        "..#####..",
        "......##.",
    ],
    "sun": [    # Leto sun
        "#...#...#",
        ".#..#..#.",
        "..#####..",
        "..#...#..",
        "####.####",
        "..#...#..",
        "..#####..",
        ".#..#..#.",
        "#...#...#",
    ],
    "flamel": [  # Flamel cross (snake on a cross)
        "....#....",
        "..#####..",
        "....#....",
        "...##....",
        "....##...",
        "...##....",
        "....##...",
        "....#....",
        "...###...",
    ],
    "one": [    # 一 (Squad 1)
        ".........",
        ".........",
        ".........",
        ".........",
        "#########",
        ".........",
        ".........",
        ".........",
        ".........",
    ],
    "urahara": [  # 浦原 simplified to the shop's diamond crest
        "....#....",
        "...#.#...",
        "..#...#..",
        ".#..#..#.",
        "#..###..#",
        ".#..#..#.",
        "..#...#..",
        "...#.#...",
        "....#....",
    ],
}


def ring(b, cx, cz, y, r, s, thick=1):
    for a in range(0, 720):
        t = math.radians(a / 2)
        for k in range(thick):
            x = round(cx + (r - k) * math.cos(t))
            z = round(cz + (r - k) * math.sin(t))
            b.set(x, y, z, s)


def line(b, x1, z1, x2, z2, y, s):
    n = int(max(abs(x2 - x1), abs(z2 - z1))) + 1
    for i in range(n + 1):
        t = i / n
        b.set(round(x1 + (x2 - x1) * t), y, round(z1 + (z2 - z1) * t), s)


def polygon(b, cx, cz, y, r, sides, s, rot=0.0, step=1):
    pts = []
    for i in range(sides):
        a = rot + 2 * math.pi * i / sides
        pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    for i in range(sides):
        a = pts[i]
        c = pts[(i + step) % sides]
        line(b, a[0], a[1], c[0], c[1], y, s)


def transmutation_circle(b, cx, cz, y, r, s, inner=None):
    inner = inner or s
    ring(b, cx, cz, y, r, s)
    ring(b, cx, cz, y, r - 2, s)
    polygon(b, cx, cz, y, r - 2, 6, inner, rot=math.pi / 6, step=2)   # hexagram
    ring(b, cx, cz, y, max(2, r // 3), inner)
