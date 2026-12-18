# Seven Deadly Sins pack generator

Produces everything under `assets/sds`, `data/sds`, `animecombat/sds.json`, `animecombat/sds_evolution.json`
and the `sds` armour sets in `animecombat/armor.json`.

```
tools/sds/build.sh          # regenerate and install into src/main/resources (python3 + Pillow)
python3 tools/sds/gen/preview.py weapons|creatures|characters [ids...]   # contact sheets in /tmp
```

It reuses the Bleach generator's model kit, rigs, renderer and skin painter from `tools/bleach/gen`.

| File | What it holds |
| --- | --- |
| `wiki/fetch.py`, `wiki/parse.py` | Fetch the Nanatsu no Taizai fandom wiki (553 pages) into `pages.json` / `cats.json` and extract infoboxes |
| `gen/kit.py` | Atlas materials (Lostvayne, Rhitta, Chastiefol, demon marks, hellblaze...) on top of the Bleach kit |
| `gen/weapons.py` | 52 hand-modelled sacred treasures and weapons with their evolution stages |
| `gen/roster.py` | ~45 hand-written main characters: stats, techniques from the wiki, transformations, summons |
| `gen/creatures.py` | 64 creatures with their own rigs (demons, dragons, Albion, Hawk, chimeras...) |
| `gen/wikigen.py` | Everyone else from the wiki: race, rank, side, techniques, procedural weapons, auto forms |
| `gen/sds_skins.py` | Outfits and marks painted over the Bleach skin painter |
| `gen/sds_armor.py` | 15 wearable 3D armour sets |
| `gen/content.py` | Writes the whole pack |

Mob transformations and weapon stages are read at runtime by `dev.animecombat.jjk.PackEvolution`
from `/animecombat/<pack>_evolution.json` ("weapons", "forms", "min_stage").
