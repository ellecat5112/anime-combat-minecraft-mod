"""Generate the anime structures: templates, worldgen, loot tables, discovery entries.

    python3 tools/structures/build.py [--blocks blocks.json] [--textures DIR] [--preview DIR] [pack ...]

Writes into src/main/resources/data/<namespace>/:
  structure/<id>.nbt                       structure template (editable with a Structure Block)
  worldgen/structure/<id>.json             jigsaw structure, one piece
  worldgen/template_pool/<id>/start.json   pool holding the template
  tags/worldgen/biome/has_structure/<id>.json
  loot_table/chests/*.json                 chest loot
  animecombat/structures/<id>.json         discovery reward entry (same format as the existing ones)

--blocks points at blocks.json from the server's data generator (registries.json beside it,
if present, is used to check vanilla loot items)
(java -DbundlerMainClass=net.minecraft.data.Main -jar server.jar --reports) and
checks every block state.

Every landmark from every pack shares one structure set,
data/animecombat/worldgen/structure_set/anime_landmarks.json, so two
landmarks never generate on top of each other: each grid cell picks one
landmark by weight, and if its biome does not fit the next one is tried. --preview renders an isometric PNG of each build.
"""
import argparse
import importlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from core import validate, write_nbt  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
DATA = os.path.join(ROOT, "src", "main", "resources", "data")
PACKS = {"naruto": "naruto", "jjk": "jjk", "fma": "fma", "bleach": "bleach", "sds": "sds", "codegeass": "code_geass", "onepiece": "one_piece", "dragonball": "dragon_ball", "marvel": "marvel", "dc": "dc"}


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(obj, f, indent=2)
        f.write("\n")


VANILLA_ITEMS = None   # filled from registries.json next to --blocks, when present


def item_exists(item):
    ns, path = item.split(":")
    if ns == "minecraft":
        return VANILLA_ITEMS is None or item in VANILLA_ITEMS
    for side in ("main", "client"):
        if os.path.exists(os.path.join(ROOT, "src", side, "resources", "assets", ns, "items", path + ".json")):
            return True
    return False


def loot_table(entries, rolls=(3, 6)):
    pool_entries = []
    for e in entries:
        item, weight = e[0], e[1]
        lo, hi = (e[2], e[3]) if len(e) > 3 else (1, 1)
        if not item_exists(item):
            raise SystemExit(f"loot item {item} does not exist")
        ent = {"type": "minecraft:item", "name": item, "weight": weight}
        if hi > 1:
            ent["functions"] = [{"function": "minecraft:set_count",
                                 "count": {"type": "minecraft:uniform", "min": lo, "max": hi}}]
        pool_entries.append(ent)
    return {"type": "minecraft:chest",
            "pools": [{"rolls": {"type": "minecraft:uniform", "min": rolls[0], "max": rolls[1]},
                       "entries": pool_entries}]}


def emit(ns, s, build, blocks_report, preview, textures):
    sid = s["id"]
    if blocks_report is not None:
        bad = validate(build, blocks_report)
        if bad:
            raise SystemExit(f"{ns}:{sid} has invalid blocks:\n  " + "\n  ".join(sorted(bad)))
    w, h, d = build.size()
    base = os.path.join(DATA, ns)
    os.makedirs(os.path.join(base, "structure"), exist_ok=True)
    write_nbt(os.path.join(base, "structure", sid + ".nbt"), build.to_nbt())

    dump(os.path.join(base, "worldgen", "template_pool", sid, "start.json"), {
        "elements": [{"element": {"element_type": "minecraft:single_pool_element",
                                  "location": f"{ns}:{sid}",
                                  "processors": {"processors": []},
                                  "projection": "rigid"},
                      "weight": 1}],
        "fallback": "minecraft:empty",
    })
    spawn = {}
    for cat, mobs in s.get("spawn_overrides", {}).items():
        spawn[cat] = {"bounding_box": "full",
                      "spawns": [{"type": t, "weight": wt,
                                  "count": lo if lo == hi else {"type": "minecraft:uniform",
                                                                "min_inclusive": lo, "max_inclusive": hi}}
                                 for (t, wt, lo, hi) in mobs]}
    dump(os.path.join(base, "worldgen", "structure", sid + ".json"), {
        "type": "minecraft:jigsaw",
        "biomes": f"#{ns}:has_structure/{sid}",
        "max_distance_from_center": max(80, (max(w, d) // 2) + 16),
        "project_start_to_heightmap": "WORLD_SURFACE_WG",
        "size": 1,
        "spawn_overrides": spawn,
        "start_height": {"absolute": -s.get("sink", 3)},
        "start_pool": f"{ns}:{sid}/start",
        "step": "surface_structures",
        "terrain_adaptation": s.get("adaptation", "beard_box"),
        "use_expansion_hack": False,
    })
    dump(os.path.join(base, "tags", "worldgen", "biome", "has_structure", sid + ".json"),
         {"values": s["biomes"]})
    dump(os.path.join(base, "animecombat", "structures", sid + ".json"), {
        "name": s["name"],
        "structure": f"{ns}:{sid}",
        "rewards": [{"type": "stat_points", "amount": s.get("reward", 3)}],
    })
    if preview:
        from render import render
        os.makedirs(preview, exist_ok=True)
        render(build, os.path.join(preview, f"{ns}_{sid}.png"), tex=textures)
    print(f"  {ns}:{sid:<26} {w}x{h}x{d}  {len(build.blocks)} blocks")


PACK_FILES = {"naruto": None, "jjk": "jjk.json", "fma": "fma.json", "bleach": "bleach.json", "codegeass": "codegeass.json", "onepiece": "onepiece.json", "marvel": "marvel.json", "dragonball": "dragonball.json", "dc": "dc.json"}


def set_guardians(ns, structures):
    """Point boss characters at their structure so StructureGuardians spawns them there."""
    fname = PACK_FILES.get(ns)
    wanted = {s["guardian"]: f"{ns}:{s['id']}" for s in structures if s.get("guardian")}
    if not fname or not wanted:
        return
    path = os.path.join(ROOT, "src", "main", "resources", "animecombat", fname)
    text = open(path).read()
    data = json.loads(text)
    for c in data["characters"]:
        if c["id"] in wanted:
            if c.get("spawn"):
                print(f"  note: guardian {c['id']} also spawns naturally")
            c["structure"] = wanted.pop(c["id"])
    if wanted:
        raise SystemExit(f"unknown guardian characters: {sorted(wanted)}")
    indent = len(text.split("\n", 2)[1]) - len(text.split("\n", 2)[1].lstrip(" ")) or 2
    with open(path, "w") as f:
        json.dump(data, f, indent=indent, ensure_ascii=False)
        if text.endswith("\n"):
            f.write("\n")


SET = {"spacing": 24, "separation": 8, "salt": 20261218}


def write_structure_set():
    entries = []
    for ns, modname in PACKS.items():
        if not os.path.exists(os.path.join(HERE, modname + ".py")):
            continue
        mod = importlib.import_module(modname)
        for s in mod.STRUCTURES:
            entries.append({"structure": f"{ns}:{s['id']}", "weight": s.get("weight", 2)})
    dump(os.path.join(DATA, "animecombat", "worldgen", "structure_set", "anime_landmarks.json"), {
        "placement": {"type": "minecraft:random_spread", "salt": SET["salt"],
                      "separation": SET["separation"], "spacing": SET["spacing"]},
        "structures": entries,
    })


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("packs", nargs="*")
    ap.add_argument("--blocks")
    ap.add_argument("--textures")
    ap.add_argument("--preview")
    a = ap.parse_args()
    report = json.load(open(a.blocks)) if a.blocks else None
    if a.blocks:
        reg = os.path.join(os.path.dirname(a.blocks), "registries.json")
        if os.path.exists(reg):
            global VANILLA_ITEMS
            VANILLA_ITEMS = set(json.load(open(reg))["minecraft:item"]["entries"])
    for ns in a.packs or [p for p in PACKS if os.path.exists(os.path.join(HERE, PACKS[p] + ".py"))]:
        mod = importlib.import_module(PACKS[ns])
        print(ns)
        for table, entries in getattr(mod, "LOOT", {}).items():
            dump(os.path.join(DATA, ns, "loot_table", "chests", table + ".json"), loot_table(entries))
        set_guardians(ns, mod.STRUCTURES)
        for s in mod.STRUCTURES:
            emit(ns, s, s["build"](), report, a.preview, a.textures)
    write_structure_set()


if __name__ == "__main__":
    main()
