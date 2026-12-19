# Races

Races are a framework feature: any pack can add them, and every pack should. A character slot has one race.
The race

- adds stat modifiers to the slot (they show in the Stats tab and count for every requirement),
- keeps passive potion effects on the player (refreshed every 5 seconds),
- grants racial powers while the slot has the race (they are taken away if the race changes),
- decides which **transformation lines** the slot can enter.

Players pick a race in the player menu's **Races** tab. That tab also lists the race's transformation lines:
select one, then press **Transform** (default `J`) in combat mode to climb its forms one stage at a time. **Leave Mode**
(default `H`) powers down. The ordinary Mode key keeps working for the equipped power's own modes.

## Files

`data/<ns>/animecombat/races/<id>.json`

```json
{
  "name": "Saiyan",
  "description": "A warrior race from Planet Vegeta...",
  "group": "Dragon Ball",
  "color": "#E8C040",
  "icon": "minecraft:blaze_powder",
  "modifiers": [{"stat": "animecombat:stamina", "add": 4}, {"stat": "animecombat:hp", "multiply": 0.1}],
  "effects": ["minecraft:strength:0"],
  "traits": ["Zenkai: every near-death fight makes a Saiyan stronger."],
  "powers": ["dragonball:saiyan_physiology"],
  "transformations": ["dragonball:super_saiyan", "dragonball:super_saiyan_god", "dragonball:great_ape"],
  "tags": [],
  "hidden": false
}
```

| Field | Meaning |
| --- | --- |
| `group` | Heading in the Races tab (defaults to the pack name). |
| `modifiers` | Stat modifiers, as in buffs and fighting styles. |
| `effects` | `effect[:amplifier]` potion effects kept on the player. |
| `traits` | Lines of text shown in the tab. |
| `powers` | Powers unlocked while the slot has this race. |
| `transformations` | Powers whose `modes` are the race's forms. Several races can share a line (Ultra Instinct). |
| `hidden` | Not offered in the tab (for NPC-only races). |

## Transformation lines

A transformation line is an ordinary power with `modes` (stage 1, 2, 3...). Each stage is unlocked through its
`unlock` path, usually a quest. A quest that unlocks a stage of a race's line can only be accepted by slots of a
race that has that line, and the Quests tab hides it from everyone else, so races do not see each other's paths.

A mode stage can also set `"scale"` (the player's size while in it, e.g. `4.0` for a Great Ape) and `"effects"`
(`["minecraft:strength:1"]`, kept on the player for as long as the stage lasts). Both work for any power's modes.

Mode looks work as for any mode: `assets/<ns>/looks/index.json` maps `"<power id>#<stage>"` to a look (hair,
glowing skin layers, rigs). Add your namespace to `Looks.NAMESPACES` if it is new.

## Code

- `core`: `RaceDef`, `ContentType.RACE`, `ContentParser.race`, `ContentRegistry.races()` / `questAllowedForRace`;
  `CharacterSlot.race()` / `transformation()` (saved in the profile).
- `combat`: `CombatGate.transformationLine`, `ModeService.advance(..., race)`, `CombatEngine.transform`.
- `server`: `Races` (effects, chat), `ServerActions.raceAction` / `setRace`; payload `RaceAction`, `ModeOp.TRANSFORM`.
- `client`: the Races tab in `PlayerMenuScreen`, the Transform key.
