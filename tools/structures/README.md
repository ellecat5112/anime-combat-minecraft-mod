# Anime structures generator

Builds the world-generating landmarks for every pack (22 so far) as vanilla
structure templates plus the worldgen data that places them.

| Pack | Landmarks |
| --- | --- |
| Naruto | Hokage Residence, Hokage Rock, Valley of the End, Ramen Ichiraku, Forest of Death Tower |
| Jujutsu Kaisen | Tokyo Jujutsu High, Malevolent Shrine, Shibuya Station |
| Fullmetal Alchemist | Rockbell Automail, Church of Leto (Lior), Central Command, Fort Briggs, Ruins of Xerxes |
| Bleach | Urahara Shop, Kurosaki Clinic, Senkaimon, Sokyoku Hill, Las Noches |
| Seven Deadly Sins | Boar Hat, Liones Castle, Sacred Tree (Fairy King's Forest), Great Vaizel Rock |

Each pack module (`naruto.py`, `jjk.py`, ...) notes the wiki pages it follows.
Previews are in `docs/structures/`.

## Running

```
python3 tools/structures/build.py                       # all packs
python3 tools/structures/build.py jjk bleach            # some packs
python3 tools/structures/build.py --blocks blocks.json  # also validate every block state
python3 tools/structures/build.py --textures <client>/assets/minecraft/textures/block --preview out/
```

`blocks.json` comes from the server's data generator:
`java -DbundlerMainClass=net.minecraft.data.Main -jar server.jar --reports`.
Previews need Pillow and the block textures from the client jar.

## What it writes

Under `src/main/resources/data/<pack>/`:

- `structure/<id>.nbt`: the template. 26.x templates name palette entries
  `id`/`properties`; the old `Name`/`Properties` keys load as empty.
- `worldgen/structure/<id>.json`, `worldgen/template_pool/<id>/start.json`: a
  one-piece jigsaw structure, `beard_box` terrain adaptation so hills are cut
  back around it.
- `tags/worldgen/biome/has_structure/<id>.json`: where it may generate.
- `loot_table/chests/*.json`: chest loot (mod items are checked to exist).
- `animecombat/structures/<id>.json`: discovery reward, like the vanilla entries.

All landmarks share one placement grid,
`data/animecombat/worldgen/structure_set/anime_landmarks.json` (spacing 24
chunks, separation 8). Each cell picks a landmark by `weight`, so two never
overlap, and a cell whose biome does not suit the pick tries the others.

A structure entry with `guardian` sets that boss's `structure` field in the
pack's JSON so `StructureGuardians` spawns it there: Sukuna at the Malevolent
Shrine, Wrath at Central Command, Father at the Ruins of Xerxes. Only bosses
with no natural spawn can be guardians.

## Testing in game

`/place structure jjk:jujutsu_high`, `/locate structure fma:fort_briggs`.
Templates can also be loaded with a Structure Block (`jjk:malevolent_shrine`).
