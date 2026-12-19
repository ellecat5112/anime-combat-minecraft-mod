# Marvel pack generator

`tools/marvel/build.sh` regenerates the whole Marvel pack (namespace `marvel`) into `src/main/resources`, then runs
`tools/vfx/enhance.py marvel` for the set-piece effects. It leaves the structures tool's files under `data/marvel`
(structure, worldgen, loot tables, worldgen tags) alone.

## Source data

`wiki/fetch.py` downloads every page of the Marvel Database (marvel.fandom.com) that uses the Character, Item, Race,
Team, Organization, Vehicle, Location or Reality template (141,908 pages; resumable). `wiki/parse.py` turns that into
`wiki/infobox.json.gz` (template fields + categories per page), which is the only file the generator reads and the only
one committed. `pages.json` and `cats.json` are large and ignored.

## Generator (`gen/`)

| Module | What it makes |
| --- | --- |
| `kit.py` | Shared kit: Bleach modelling tools, Code Geass machine kit, Marvel materials (vibranium, uru, arc reactor glow, the six stones...) |
| `roster.py` | The hand-built main cast: 155 heroes, villains and rank-and-file, with abilities, costumes, transformations (Hulk forms, Dark Phoenix, God Emperor Doom...), structure guardians (`GUARDIANS`) and grunts |
| `wikigen.py` | Wiki characters: the `MARVEL_WIKI_LIMIT` (4000) most prominent powered characters with kits from their listed powers, and `MARVEL_VARIANT_LIMIT` (3000) other-reality versions of the main cast (they share its power and costume, recoloured per reality) |
| `powers.py` | Power name to behaviour mapping and shared kits (armour, speedster, telepath, symbiote, sorcerer...) |
| `races.py` | Framework races with transformation lines (X-Gene, Terrigenesis, Odinforce, Symbiote Bond, Hulk Out...), origin items and the Infinity Stones |
| `weapons.py` | 30 hand-modelled weapons, several with evolution stages (Mjolnir, Stormbreaker, Cap's shield, the Infinity Gauntlet...) |
| `mv_armor.py` | 30 3D suits on the `tools/armor3d` kit (Spider-Man, Iron Man Mk III and 85, Thor, Black Panther, Doctor Strange, Doom...) |
| `vehicles.py` | 27 rideable vehicles and battle suits (Hulkbuster, Sentinel, the Destroyer, Quinjet, Helicarrier, Milano, Goblin Glider...) |
| `mv_skins.py` | Costume painter (suits, armour, masks, emblems, patterns) on top of the One Piece skin painter |
| `content.py` | Writes everything |
| `preview.py` | Contact sheets: `skins`, `weapons`, `rigs` |

Later waves raise the two limits (46,665 powered characters and about 23,000 variants of the main cast are in the dump).
