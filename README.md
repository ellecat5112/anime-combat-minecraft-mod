# Anime Combat Framework

A data-driven anime combat framework for Minecraft Java 26.4 (Fabric), with Naruto, Jujutsu Kaisen, Fullmetal Alchemist, Bleach, Seven Deadly Sins, Code Geass, One Piece, Marvel and Dragon Ball content packs, playable races with race-specific transformations, and a rideable mecha/vehicle framework.

## What is in this repository

The original project folder was not available, so this source was rebuilt from the released `animecombat-0.1.0.jar` by decompiling it with [Vineflower](https://github.com/Vineflower/vineflower). Resources are byte-for-byte what shipped. The Java code is functionally the same, but comments are gone and local variable names are generated (`var1`, `var2`, ...), so expect to tidy it up as you touch it.

| Path | Contents |
| --- | --- |
| `src/main/java` | The mod (`dev.animecombat`): items, entities, JJK/Naruto/FMA content, networking, server logic, mixins |
| `src/client/java` | Client-only code: HUD, screens, renderers, rigs, looks, VFX dispatcher, keybinds |
| `src/main/resources` | Shared assets and data packs, `fabric.mod.json`, `animecombat.mixins.json` |
| `src/client/resources` | Client-only assets (VFX definitions, rigs, textures, models, `animecombat.client.mixins.json`) |
| `core/` | Pure-Java framework: registries, slots, stats, gates, unlocks, quests, progression, save data |
| `combat/` | Pure-Java combat engine |
| `vfx/` | Pure-Java VFX definitions and the shared effect emitter (see `docs/VFX.md`) |
| `tools/bleach`, `tools/armor3d` | Python generators that produced the Bleach pack (roster, evolving zanpakuto, rigs, armor) and the 3D armor models |
| `tools/vfx` | `enhance.py` adds domes, pillars, beams, impact frames and the rest to every pack's effects by ability type; `preview/` renders before/after GIFs. See `docs/VFX.md` |
| `tools/structures` | Generator for the anime landmarks that spawn in the world (templates, worldgen, loot); previews in `docs/structures` |
| `tools/sds` | Python generator for the Seven Deadly Sins pack (wiki snapshot, hand-modelled sacred treasures, roster, transformations, creatures, armor); `tools/sds/build.sh` regenerates it into `src/main/resources`. Contents are listed in `docs/SDS_CONTENTS.md` |
| `tools/codegeass` | Python generator for the Code Geass pack (wiki snapshot, 282 hand-built Knightmare Frame and vehicle rigs, Geass roster, 3D weapons and armour); `tools/codegeass/build.sh` regenerates it into `src/main/resources`. See `tools/codegeass/README.md` |
| `tools/onepiece` | Python generator for the One Piece pack (wiki snapshot of every character, Devil Fruit, ship and weapon across all continuities; hand-built main cast with Haki and transformations, 3D weapons, outfits and sailing ships); `tools/onepiece/build.sh` regenerates it into `src/main/resources`. See `tools/onepiece/README.md` |
| `tools/marvel` | Python generator for the Marvel pack (Marvel Database snapshot of 107,698 characters across every reality; hand-built main cast of 155 with transformations, 4,000 more powered characters, 3,000 reality variants of the main cast, races with transformation lines, origins, the six Infinity Stones and the Snap, 30 hand-modelled weapons, 30 3D suits, 27 vehicles and battle suits); `tools/marvel/build.sh` regenerates it into `src/main/resources`. See `tools/marvel/README.md` |
| `tools/dragonball` | Python generator for the Dragon Ball pack (wiki snapshot of every character, race, technique, transformation, weapon, Dragon Ball and vehicle across every continuity; races with transformation lines and their looks, 3D weapons and outfits, Senzu Beans and wish-granting Dragon Balls); `tools/dragonball/build.sh` regenerates it into `src/main/resources`. See `tools/dragonball/README.md` |
| `docs/RACES.md` | The Races framework: data-driven races (stat bonuses, passive effects, racial powers) that decide which transformation lines a slot can enter; Races tab and Transform key |
| `INSTALL.txt`, `docs/` | Player install guide and preview images from the playable build |

`core`, `combat` and `vfx` are nested inside the mod jar (jar-in-jar), as in the original build. They compile cleanly on their own; the Gradle build for the full mod is set up from the Fabric 26.x template and has not been run yet.

## Building

```
./gradlew build
```

The jar lands in `build/libs/`. You need a Java 25 JDK.

## Downloads

Every push is built by GitHub Actions. The newest jar is always on the **Latest build** release on the [Releases page](https://github.com/ellecat5112/anime-combat-minecraft-mod/releases). Pushing a tag such as `v0.1.1` publishes a versioned release.

## Requirements

- Minecraft Java Edition 26.4
- Fabric Loader 0.20.1+
- Fabric API 0.169.4+26.4
- Java 25
