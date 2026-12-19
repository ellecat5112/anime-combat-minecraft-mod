"""Shared pieces for modern-city landmarks (Marvel, DC): towers, lettering, floating rocks."""
import math

FONT = {
    "A": [".#.", "#.#", "###", "#.#", "#.#"], "B": ["##.", "#.#", "##.", "#.#", "##."],
    "C": ["###", "#..", "#..", "#..", "###"], "D": ["##.", "#.#", "#.#", "#.#", "##."],
    "E": ["###", "#..", "##.", "#..", "###"], "F": ["###", "#..", "##.", "#..", "#.."],
    "G": ["###", "#..", "#.#", "#.#", "###"], "H": ["#.#", "#.#", "###", "#.#", "#.#"],
    "I": ["###", ".#.", ".#.", ".#.", "###"], "J": ["..#", "..#", "..#", "#.#", "###"],
    "K": ["#.#", "#.#", "##.", "#.#", "#.#"], "L": ["#..", "#..", "#..", "#..", "###"],
    "M": ["#.#", "###", "###", "#.#", "#.#"], "N": ["#.#", "###", "###", "###", "#.#"],
    "O": ["###", "#.#", "#.#", "#.#", "###"], "P": ["###", "#.#", "###", "#..", "#.."],
    "Q": ["###", "#.#", "#.#", "###", "..#"], "R": ["##.", "#.#", "##.", "#.#", "#.#"],
    "S": ["###", "#..", "###", "..#", "###"], "T": ["###", ".#.", ".#.", ".#.", ".#."],
    "U": ["#.#", "#.#", "#.#", "#.#", "###"], "V": ["#.#", "#.#", "#.#", "#.#", ".#."],
    "W": ["#.#", "#.#", "###", "###", "#.#"], "X": ["#.#", "#.#", ".#.", "#.#", "#.#"],
    "Y": ["#.#", "#.#", ".#.", ".#.", ".#."], "Z": ["###", "..#", ".#.", "#..", "###"],
    "4": ["#.#", "#.#", "###", "..#", "..#"], " ": ["...", "...", "...", "...", "..."],
}


def text_rows(word):
    rows = [""] * 5
    for ch in word.upper():
        for i in range(5):
            rows[i] += FONT[ch][i] + "."
    return [r[:-1] for r in rows]


def sign(b, word, x, y, z, block, axis="x", facing=+1):
    """Letters standing on a wall: x, y is the top-left; reads along +x (axis x) or +z (axis z)."""
    rows = text_rows(word)
    right = (1, 0, 0) if axis == "x" else (0, 0, 1)
    b.pixels(rows, (x, y, z), right, (0, -1, 0), {"#": block})
    return len(rows[0])


def tower(b, x1, z1, x2, z2, y0, h, wall, glass, floor_every=4, floor="minecraft:smooth_stone", crown=None):
    """A glass-and-frame tower: frame on the corners and every third column, glass between, floors inside."""
    b.box(x1, y0, z1, x2, y0 + h, z2, glass, floor=floor, ceil=wall)
    for x in range(x1, x2 + 1):
        for z in (z1, z2):
            if (x - x1) % 3 == 0 or x == x2:
                b.fill(x, y0, z, x, y0 + h, z, wall)
    for z in range(z1, z2 + 1):
        for x in (x1, x2):
            if (z - z1) % 3 == 0 or z == z2:
                b.fill(x, y0, z, x, y0 + h, z, wall)
    for y in range(y0 + floor_every, y0 + h, floor_every):
        b.fill(x1 + 1, y, z1 + 1, x2 - 1, y, z2 - 1, floor)
        b.walls(x1, y, z1, x2, y, z2, wall)
        b.air(x1 + 1, y, z1 + 1, x1 + 1, y, z1 + 1)
    for y in range(y0 + 1, y0 + h):
        b.set(x1 + 1, y, z1 + 1, "minecraft:ladder[facing=south]")
    if crown:
        b.fill(x1, y0 + h + 1, z1, x2, y0 + h + 1, z2, crown)


def rock_underside(b, cx, cz, top, r, depth, mats=("minecraft:stone", "minecraft:andesite")):
    """The hanging rock under a floating island, tapering to a point."""
    for i in range(depth):
        rr = r * (1 - i / depth) ** 0.8
        b.disc(cx, cz, top - i, max(rr, 0.6), mats[i % len(mats)])
