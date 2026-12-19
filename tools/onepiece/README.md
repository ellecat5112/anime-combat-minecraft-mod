# One Piece pack generator

Generates the `onepiece` content pack from the One Piece wiki (onepiece.fandom.com), the same way the
Bleach, Seven Deadly Sins and Code Geass packs are built.

    tools/onepiece/build.sh          # regenerate and install into src/main/resources

The wiki dump lives in `wiki/` and is refreshed with:

    cd tools/onepiece/wiki
    python3 fetch.py                 # every page using Char Box, Devil Fruit Box, Crew Box, Fighting Style Box, Ship Box, Weapon Box
    python3 fetch.py extras          # tabbed pages (Luffy, Zoro...): their Char Box and Abilities/Techniques subpages
    python3 parse.py                 # infobox.json

## What it makes

| Source | Output |
| --- | --- |
| `gen/roster.py` | The hand-built main cast (Straw Hats, Emperors, Admirals, Warlords, Revolutionaries, Roger and Whitebeard Pirates, the great villains) with Haki, Devil Fruits and transformations: Luffy's Gear 2, 4 and 5, Zoro's Asura and King of Hell, Sanji's Raid Suit and Ifrit Jambe, Chopper's Points, Kaido's Azure Dragon, Marco's Phoenix, Lucci's leopard forms and more. Also the rank and file that spawn naturally and guard landmarks (Marine soldiers and captains, Fish-Man pirates, Baroque Works Billions, CP agents, Enel's Divine Soldiers, Beasts Pirates Gifters and Pleasures, pirates). |
| `gen/wikigen.py` | Every other character page of the wiki, canon and non-canon (films, specials, games, filler): faction, strength (from bounty and rank), skin, height, Devil Fruit techniques, fighting styles, Six Powers, Fish-Man Karate, Haki, weapon kit, and Zoan hybrid/beast, Awakening and Sulong forms. |
| `gen/fruits.py` | All Devil Fruits as edible items (one per body; a second one nearly kills you) with a power holding the fruit's techniques from the wiki, staged Fruit > Mastery > Awakening (or Hybrid > Beast > Awakening for Zoans). |
| `gen/powers.py` | Technique name > ability behaviour rules, Haki (Armament, Observation, Supreme King), Six Powers, Fish-Man Karate, weapon kits. |
| `gen/weapons.py` | Hand-modelled 3D weapons (the Meito: Wado Ichimonji, Enma, Yoru, Kikoku, Gryphon, Murakumogiri, Hassaikai, Clima-Tact...; Kabuto, Napoleon, Kiribachi, Seastone cuffs...) with evolution stages, plus a procedural builder for every other wiki weapon. |
| `gen/op_armor.py` | 3D outfit sets with the shared `tools/armor3d` kit: Luffy, Zoro, Sanji, Marine, Admiral, Whitebeard, Wano samurai, Germa Raid Suit, CP0, Celestial Dragon, Mihawk, Law, Doflamingo, Revolutionary Army, Hancock. |
| `gen/ships.py` | Every Ship Box page as a rideable vehicle on the mecha framework (ships float, submarines dive): hand-built Going Merry, Thousand Sunny, Moby Dick, Red Force, Oro Jackson, Polar Tang, Queen Mama Chanter, Thriller Bark, Ark Maxim and more, with their own guns (Gaon Cannon, Coup de Burst). The Going Merry upgrades to the Thousand Sunny through quests. |
| `gen/beasts.py` | Zoan beast forms as rigs (the SDS creature body plans painted in each fruit's colours). |
| `gen/op_skins.py` | One Piece outfits and features on top of the shared skin painter. |
| `gen/content.py` | Writes everything: `animecombat/onepiece.json`, `onepiece_evolution.json`, `onepiece_mechs.json`, `onepiece_armor_sets.json`, assets and data. |

Java: `dev.animecombat.onepiece` (Devil Fruit items, fruit users sinking in the sea, Seastone, Supreme
King Haki as `onepiece:conquerors_haki`). Observation Haki uses `codegeass:future_sight`.

`content.py` keeps `GUARDIANS` (bosses that guard landmarks of `tools/structures`) in step with the
structures generator.
