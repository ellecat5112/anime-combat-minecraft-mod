"""Voxel builder and NBT writer for the anime structure generator.

A Build is a sparse grid of block states. Coordinates are x (east), y (up),
z (south), all starting at 0. Builders write to it with small helpers
(fill, box, cylinder, dome, roofs, pixel art) and the generator saves it as
a vanilla structure template (.nbt), the same format the Structure Block
writes, so the files can be opened and edited in game.
"""
import gzip
import io
import math
import struct

DATA_VERSION = 5136  # Minecraft 26.4 (world_version in the server jar)

AIR = "minecraft:air"


# --------------------------------------------------------------------------
# NBT
# --------------------------------------------------------------------------
class Int(int):
    pass


class Short(int):
    pass


class Byte(int):
    pass


def _tag_id(v):
    if isinstance(v, Byte) or isinstance(v, bool):
        return 1
    if isinstance(v, Short):
        return 2
    if isinstance(v, int):
        return 3
    if isinstance(v, float):
        return 5
    if isinstance(v, str):
        return 8
    if isinstance(v, list):
        return 9
    if isinstance(v, dict):
        return 10
    raise TypeError(f"cannot encode {v!r}")


def _str(out, s):
    b = s.encode("utf-8")
    out.write(struct.pack(">H", len(b)))
    out.write(b)


def _payload(out, v):
    t = _tag_id(v)
    if t == 1:
        out.write(struct.pack(">b", int(v)))
    elif t == 2:
        out.write(struct.pack(">h", v))
    elif t == 3:
        out.write(struct.pack(">i", v))
    elif t == 5:
        out.write(struct.pack(">f", v))
    elif t == 8:
        _str(out, v)
    elif t == 9:
        et = _tag_id(v[0]) if v else 0
        out.write(struct.pack(">bi", et, len(v)))
        for e in v:
            _payload(out, e)
    elif t == 10:
        for k, e in v.items():
            out.write(struct.pack(">b", _tag_id(e)))
            _str(out, k)
            _payload(out, e)
        out.write(b"\x00")


def write_nbt(path, root):
    out = io.BytesIO()
    out.write(b"\x0a")
    _str(out, "")
    _payload(out, root)
    with open(path, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0, filename="") as f:
        f.write(out.getvalue())


# --------------------------------------------------------------------------
# Block states
# --------------------------------------------------------------------------
def parse_state(s):
    """'oak_stairs[facing=north]' -> ('minecraft:oak_stairs', {'facing': 'north'})"""
    props = {}
    if "[" in s:
        name, rest = s.split("[", 1)
        for kv in rest.rstrip("]").split(","):
            if kv:
                k, v = kv.split("=")
                props[k.strip()] = v.strip()
    else:
        name = s
    if ":" not in name:
        name = "minecraft:" + name
    return name, props


def state(name, **props):
    if not props:
        return name
    return name + "[" + ",".join(f"{k}={v}" for k, v in props.items()) + "]"


OPP = {"north": "south", "south": "north", "east": "west", "west": "east"}
CW = {"north": "east", "east": "south", "south": "west", "west": "north"}


# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------
class Build:
    def __init__(self, name):
        self.name = name
        self.blocks = {}   # (x, y, z) -> state string
        self.nbt = {}      # (x, y, z) -> block entity compound

    # -- primitives --------------------------------------------------------
    def set(self, x, y, z, s, nbt=None):
        if x < 0 or y < 0 or z < 0:
            return  # outside the template; callers may sketch past the edge
        self.blocks[(x, y, z)] = s
        if nbt is not None:
            self.nbt[(x, y, z)] = nbt
        else:
            self.nbt.pop((x, y, z), None)

    def get(self, x, y, z):
        return self.blocks.get((x, y, z))

    def clear(self, x, y, z):
        self.blocks.pop((x, y, z), None)
        self.nbt.pop((x, y, z), None)

    def fill(self, x1, y1, z1, x2, y2, z2, s, only_empty=False):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            for y in range(min(y1, y2), max(y1, y2) + 1):
                for z in range(min(z1, z2), max(z1, z2) + 1):
                    if only_empty and (x, y, z) in self.blocks and self.blocks[(x, y, z)] != AIR:
                        continue
                    self.set(x, y, z, s)

    def air(self, x1, y1, z1, x2, y2, z2):
        self.fill(x1, y1, z1, x2, y2, z2, AIR)

    def box(self, x1, y1, z1, x2, y2, z2, wall, floor=None, ceil=None, inside=AIR):
        """Hollow box: walls, optional floor/ceiling, interior set to air."""
        xa, xb = sorted((x1, x2))
        ya, yb = sorted((y1, y2))
        za, zb = sorted((z1, z2))
        if inside is not None:
            self.fill(xa + 1, ya + 1, za + 1, xb - 1, yb - 1, zb - 1, inside)
        self.fill(xa, ya, za, xb, yb, za, wall)
        self.fill(xa, ya, zb, xb, yb, zb, wall)
        self.fill(xa, ya, za, xa, yb, zb, wall)
        self.fill(xb, ya, za, xb, yb, zb, wall)
        self.fill(xa, ya, za, xb, ya, zb, floor or wall)
        self.fill(xa, yb, za, xb, yb, zb, ceil or wall)

    def walls(self, x1, y1, z1, x2, y2, z2, s):
        xa, xb = sorted((x1, x2))
        za, zb = sorted((z1, z2))
        self.fill(xa, y1, za, xb, y2, za, s)
        self.fill(xa, y1, zb, xb, y2, zb, s)
        self.fill(xa, y1, za, xa, y2, zb, s)
        self.fill(xb, y1, za, xb, y2, zb, s)

    def corners(self, x1, y1, z1, x2, y2, z2, s):
        for x in (x1, x2):
            for z in (z1, z2):
                self.fill(x, y1, z, x, y2, z, s)

    def disc(self, cx, cz, y, r, s, ring=False, thick=1.0):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            for z in range(int(cz - r - 1), int(cz + r + 2)):
                d = math.hypot(x - cx, z - cz)
                if d <= r + 0.5 and (not ring or d > r + 0.5 - thick - 0.5):
                    if x >= 0 and z >= 0:
                        self.set(x, y, z, s)

    def cylinder(self, cx, cz, y1, y2, r, wall, hollow=True, inside=AIR):
        for y in range(y1, y2 + 1):
            if hollow:
                if inside is not None:
                    self.disc(cx, cz, y, r - 1, inside)
                self.disc(cx, cz, y, r, wall, ring=True)
            else:
                self.disc(cx, cz, y, r, wall)

    def dome(self, cx, cz, y0, r, s, inside=AIR, ry=None, shell=1.2):
        ry = ry or r
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            for z in range(int(cz - r - 1), int(cz + r + 2)):
                for y in range(0, int(ry) + 1):
                    d = math.sqrt(((x - cx) / r) ** 2 + ((z - cz) / r) ** 2 + (y / ry) ** 2)
                    if d <= 1.0 + 0.5 / r:
                        inner = math.sqrt(((x - cx) / (r - shell)) ** 2 + ((z - cz) / (r - shell)) ** 2
                                          + (y / (ry - shell)) ** 2) if r > shell and ry > shell else 2
                        if inner > 1.0:
                            self.set(x, y0 + y, z, s)
                        elif inside is not None:
                            self.set(x, y0 + y, z, inside)

    def cone(self, cx, cz, y0, r, h, s):
        for i in range(h):
            rr = r * (1 - i / h)
            self.disc(cx, cz, y0 + i, max(rr, 0), s)

    # -- roofs -------------------------------------------------------------
    def hip_roof(self, x1, z1, x2, z2, y, mat, slab=None, overhang=1, flare=True, ridge=None):
        """Japanese style hip roof: rings of stairs stepping inward."""
        xa, xb = x1 - overhang, x2 + overhang
        za, zb = z1 - overhang, z2 + overhang
        level = 0
        while xa <= xb and za <= zb:
            yy = y + level
            if xb - xa < 1 or zb - za < 1:
                self.fill(xa, yy, za, xb, yy, zb, slab or ridge or f"{mat}_slab[type=bottom]")
                break
            for x in range(xa, xb + 1):
                self.set(x, yy, za, f"{mat}_stairs[facing=south,half=bottom]")
                self.set(x, yy, zb, f"{mat}_stairs[facing=north,half=bottom]")
            for z in range(za, zb + 1):
                self.set(xa, yy, z, f"{mat}_stairs[facing=east,half=bottom]")
                self.set(xb, yy, z, f"{mat}_stairs[facing=west,half=bottom]")
            self.set(xa, yy, za, f"{mat}_stairs[facing=south,half=bottom,shape=outer_left]")
            self.set(xb, yy, za, f"{mat}_stairs[facing=south,half=bottom,shape=outer_right]")
            self.set(xa, yy, zb, f"{mat}_stairs[facing=north,half=bottom,shape=outer_right]")
            self.set(xb, yy, zb, f"{mat}_stairs[facing=north,half=bottom,shape=outer_left]")
            if flare and level == 0:
                # upturned corner tips
                for (cx, cz) in ((xa, za), (xb, za), (xa, zb), (xb, zb)):
                    self.set(cx, yy + 1, cz, f"{mat}_slab[type=bottom]")
            xa += 1
            xb -= 1
            za += 1
            zb -= 1
            level += 1
            if xa <= xb and za <= zb:
                self.fill(xa, yy, za, xb, yy, zb, f"{mat}_planks" if mat in WOODS else ridge or mat_block(mat))
        return y + level

    def gable_roof(self, x1, z1, x2, z2, y, mat, axis="x", overhang=1, gable=None):
        """Gable roof with the ridge along `axis`."""
        if axis == "x":
            za, zb = z1 - overhang, z2 + overhang
            level = 0
            while za <= zb:
                yy = y + level
                if za == zb:
                    self.fill(x1 - overhang, yy, za, x2 + overhang, yy, za, f"{mat}_slab[type=bottom]")
                    break
                self.fill(x1 - overhang, yy, za, x2 + overhang, yy, za, f"{mat}_stairs[facing=south]")
                self.fill(x1 - overhang, yy, zb, x2 + overhang, yy, zb, f"{mat}_stairs[facing=north]")
                if gable and za + 1 <= zb - 1:
                    for x in (x1, x2):
                        self.fill(x, yy, za + 1, x, yy, zb - 1, gable)
                za += 1
                zb -= 1
                level += 1
        else:
            xa, xb = x1 - overhang, x2 + overhang
            level = 0
            while xa <= xb:
                yy = y + level
                if xa == xb:
                    self.fill(xa, yy, z1 - overhang, xa, yy, z2 + overhang, f"{mat}_slab[type=bottom]")
                    break
                self.fill(xa, yy, z1 - overhang, xa, yy, z2 + overhang, f"{mat}_stairs[facing=east]")
                self.fill(xb, yy, z1 - overhang, xb, yy, z2 + overhang, f"{mat}_stairs[facing=west]")
                if gable and xa + 1 <= xb - 1:
                    for z in (z1, z2):
                        self.fill(xa + 1, yy, z, xb - 1, yy, z, gable)
                xa += 1
                xb -= 1
                level += 1

    # -- pixel art ---------------------------------------------------------
    def pixels(self, rows, origin, right, down, palette, out=(0, 0, 0), depth=None):
        """Draw a list of strings. origin is the top-left (x, y, z); right and
        down are unit vectors in world space. palette maps characters to
        states; characters missing from it are skipped. depth maps a
        character to how many blocks it sticks out along `out`."""
        ox, oy, oz = origin
        for r, line in enumerate(rows):
            for c, ch in enumerate(line):
                s = palette.get(ch)
                if s is None:
                    continue
                x = ox + right[0] * c + down[0] * r
                y = oy + right[1] * c + down[1] * r
                z = oz + right[2] * c + down[2] * r
                for k in range((depth or {}).get(ch, 1)):
                    self.set(x + out[0] * k, y + out[1] * k, z + out[2] * k, s)

    # -- block entities ----------------------------------------------------
    def chest(self, x, y, z, facing, loot, kind="chest"):
        self.set(x, y, z, f"minecraft:{kind}[facing={facing}]",
                 {"id": f"minecraft:{kind}", "LootTable": loot})

    def barrel(self, x, y, z, loot, facing="up"):
        self.set(x, y, z, f"minecraft:barrel[facing={facing}]",
                 {"id": "minecraft:barrel", "LootTable": loot})

    def spawner(self, x, y, z, entity, count=2, max_nearby=5, rng=16):
        ent = {"entity": {"id": entity}}
        self.set(x, y, z, "minecraft:spawner", {
            "id": "minecraft:mob_spawner",
            "SpawnData": ent,
            "SpawnPotentials": [{"data": {"entity": {"id": entity}}, "weight": Int(1)}],
            "SpawnCount": Short(count),
            "MaxNearbyEntities": Short(max_nearby),
            "RequiredPlayerRange": Short(rng),
            "SpawnRange": Short(4),
            "Delay": Short(0),
            "MinSpawnDelay": Short(200),
            "MaxSpawnDelay": Short(800),
        })

    # -- transforms --------------------------------------------------------
    def shift(self, dx, dy, dz):
        self.blocks = {(x + dx, y + dy, z + dz): s for (x, y, z), s in self.blocks.items()}
        self.nbt = {(x + dx, y + dy, z + dz): s for (x, y, z), s in self.nbt.items()}

    def size(self):
        xs = [p[0] for p in self.blocks]
        ys = [p[1] for p in self.blocks]
        zs = [p[2] for p in self.blocks]
        return max(xs) + 1, max(ys) + 1, max(zs) + 1

    # -- output ------------------------------------------------------------
    def to_nbt(self):
        palette = []
        index = {}
        blocks = []
        for pos in sorted(self.blocks, key=lambda p: (p[1], p[2], p[0])):
            s = self.blocks[pos]
            if s not in index:
                index[s] = len(palette)
                name, props = parse_state(s)
                # 26.x templates name palette entries "id"/"properties" (was Name/Properties)
                entry = {"id": name}
                if props:
                    entry["properties"] = dict(props)
                palette.append(entry)
            b = {"pos": [Int(pos[0]), Int(pos[1]), Int(pos[2])], "state": Int(index[s])}
            if pos in self.nbt:
                b["nbt"] = self.nbt[pos]
            blocks.append(b)
        w, h, d = self.size()
        return {
            "size": [Int(w), Int(h), Int(d)],
            "entities": [],
            "blocks": blocks,
            "palette": palette,
            "DataVersion": Int(DATA_VERSION),
        }


WOODS = {"oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove", "cherry",
         "bamboo", "crimson", "warped", "pale_oak"}


def mat_block(mat):
    """Full block for a stairs/slab family name."""
    special = {
        "stone_brick": "minecraft:stone_bricks",
        "deepslate_tile": "minecraft:deepslate_tiles",
        "deepslate_brick": "minecraft:deepslate_bricks",
        "polished_blackstone_brick": "minecraft:polished_blackstone_bricks",
        "nether_brick": "minecraft:nether_bricks",
        "red_nether_brick": "minecraft:red_nether_bricks",
        "brick": "minecraft:bricks",
        "mud_brick": "minecraft:mud_bricks",
        "quartz": "minecraft:quartz_block",
        "prismarine_brick": "minecraft:prismarine_bricks",
        "end_stone_brick": "minecraft:end_stone_bricks",
        "tuff_brick": "minecraft:tuff_bricks",
        "resin_brick": "minecraft:resin_bricks",
    }
    return special.get(mat, f"minecraft:{mat}" if ":" not in mat else mat)


def validate(build, blocks_report):
    """Check every state against the server's blocks report."""
    bad = []
    for s in set(build.blocks.values()):
        name, props = parse_state(s)
        info = blocks_report.get(name)
        if info is None:
            bad.append(f"unknown block {name}")
            continue
        allowed = info.get("properties", {})
        for k, v in props.items():
            if k not in allowed or v not in allowed[k]:
                bad.append(f"{s}: bad property {k}={v}")
    return bad
