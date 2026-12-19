# DC pack generator

Builds the `dc` namespace from the DC Database (dc.fandom.com): every character page in every universe and
continuity (New Earth, Prime Earth, Earth-One, Earth-Two, the DCAU, the Arrowverse, the DCEU, Smallville, Injustice,
Kingdom Come, Elseworlds, video games... 761 universes), every race, and every item.

    tools/dc/build.sh          # regenerate and install into src/main/resources (about five minutes)
    python3 tools/dc/wiki/fetch.py   # refresh the wiki dump (wiki/pages.json.gz, wiki/cats.json)

## What it makes

| Content | Source | Notes |
| --- | --- | --- |
| 33,800+ characters (37,000+ with transformations) | `Character Template` pages | one entity, power, skin, Multiverse Archive card and spawn egg each. Every version of a character is its own entity: Superman (Kal-El, Prime Earth), Superman (Clark Kent, Earth-Two), Superman (Kal-L, Kingdom Come)... |
| Powers | the `Powers` field's templates (`{{Energy Projection|Heat Vision}}`) | `gen/powers.py` turns each template and named power into abilities; Lantern rings, the Speed Force, Bat-gadgets, trick arrows, Amazon and Martian kits are shared |
| Signature heroes and villains | `gen/roster.py` | 100+ hand-tuned kits, costumes per era and transformations (Superman Solar Flare, Hellbat, Emperor Joker, Parallax, Darkseid's true form...); they get questlines |
| 400 races | `Race Template` pages + `roster.RACES` | in the Races tab; Kryptonian, Amazon, Martian, Atlantean, New God, Demon and more have transformation lines |
| 269 weapons | `gen/weapons.py` (36 hand-modelled, with evolution stages) + weapon `Item Template` pages | |
| 711 relics | every other `Item Template` page | |
| Power relics | Lantern rings of all nine corps, the Mother Box | right-click: the relic chooses you (`dc.PowerRelicItem`) |
| Kryptonite | green, red, gold, blue | green Kryptonite weakens Kryptonian players (by race) and mobs (`#dc:kryptonians`) nearby (`dc.DC`) |
| 54 costume sets | `gen/dc_armor.py` | hand-modelled 3D armour with swaying capes and wings, built on tools/armor3d |
| Landmark guardians and grunts | `content.py` GUARDIANS / GRUNTS | kept in step with tools/structures/dc.py |

## Files

- `wiki/fetch.py`: downloads every page that embeds the seven DC Database templates, trimmed to the infobox.
- `gen/wikitext.py`: infobox parsing, power templates, universes.
- `gen/wikigen.py`: a character for every page: name, universe, race, Lantern corps, grade, faction, skin, abilities, forms.
- `gen/roster.py`, `gen/powers.py`: signature kits, races and the power-template table.
- `gen/dc_skins.py`: superhero skins (suits, capes, cowls, emblems) on top of the SDS and Bleach skin painters.
- `gen/weapons.py`, `gen/dc_armor.py`, `gen/beasts.py`: models.
- `gen/content.py`: writes everything. `--universes "New Earth;Prime Earth"` limits a test run.
- `gen/preview.py`: contact sheets of skins, weapons and armour.
