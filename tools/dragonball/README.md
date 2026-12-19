# Dragon Ball pack generator

Generates the `dragonball` content pack from the Dragon Ball wiki (dragonball.fandom.com), the same way the One Piece,
Bleach, Seven Deadly Sins and Code Geass packs are built. It covers every continuity the wiki documents: Dragon Ball, Z, GT,
Super, Daima, Super Dragon Ball Heroes, the films and specials, the video games (Xenoverse, FighterZ, Legends, Fusions...),
Xeno and Future versions, fusions, Dr. Slump guests, Jaco and Dragonball Evolution.

    tools/dragonball/build.sh        # regenerate and install into src/main/resources

The wiki dump lives in `wiki/` and is refreshed with:

    cd tools/dragonball/wiki
    python3 fetch.py                 # every page using Character Infobox, Race Infobox2, Infobox Technique, Faction Infobox, Planet Infobox
    python3 parse.py                 # infobox.json

## What it makes

| Source | Output |
| --- | --- |
| `gen/races.py` | Every race page as a playable **race** (Races tab; see `docs/RACES.md`): Saiyan, Half-Saiyan, Earthling, Namekian, Frieza Race, Android, Bio-Android, Majin, Demon, Glind, Shinjin, Angel, God of Destruction, Tuffle, Machine Mutant, Cerealian, Yardrat, Jiren's race... with stat bonuses, passive effects, traits and a racial power. Every transformation becomes a **transformation line** (a power whose modes are the forms), each form unlocked by a race-gated quest: Super Saiyan (Grades 2-3, Full Power, SSJ2, SSJ3), Super Saiyan God > Blue > Blue Kaio-ken > Perfected Blue > Blue Evolved, Ultra Instinct, Ultra Ego, Super Saiyan 4 > Full Power > Limit Breaker, Great Ape > Golden Great Ape (giant scale), Legendary Super Saiyan, Rose, Beast, Kaio-ken, Potential Unleashed, Namekian giant forms, Orange Piccolo, Frieza's forms up to Black Frieza, Cooler, Cell's forms up to Cell Max, android upgrades, Buu's forms, Dark Magic and Demon God, Tuffle forms, Shadow Dragons, fusions... plus one line per other transformation page of the wiki. |
| `gen/looks.py` | How each form looks on players (3D hair rigs: SSJ spikes, SSJ2 bangs, SSJ3 mane, SSJ4 fur, God, Blue, Rose, Ultra Instinct silver, Ultra Ego; body recolours for Golden/Black Frieza, Great Ape, Majin, Perfect Cell with crest and wings; a glowing aura shell) and its VFX (looping aura with lightning, pillar-and-shockwave entry burst). |
| `gen/techniques.py` | Every technique page, sorted into techniques, transformations, weapons, clothing, vehicles, foods, Dragon Balls and objects; the ki behaviour of each technique from its wiki class (energy waves become beams, spheres projectiles, barrages, rush attacks, ki blades, explosive waves, barriers, restraints, movement, power-ups, magic) and its colours from the wiki. |
| `gen/wikigen.py` | Every character page (real people left out): race, side, grade, outfit and colours, the techniques that list it as a user (signature moves first), its transformations as forms it turns into mid-fight, weapon and continuity tags. |
| `gen/db_gear.py` | Hand-modelled 3D weapons (Power Pole, Z Sword, Brave Sword, Tapion's sword, Angel staff...), a builder for every other weapon page, 3D outfit sets (Turtle School gi, Whis Symbol gi, Saiyan battle armour and Scouter, Vegeta's royal armour, Frieza Force armour, Piccolo's weighted clothing, Great Saiyaman, Pride Trooper, Time Patroller, Angel robe, Destroyer garb, Supreme Kai robe, Potara, Time Ring...) and every spaceship and vehicle as a rideable machine. |
| `gen/db_skins.py` | Dragon Ball outfits and bodies on top of the shared skin painter. |
| `gen/content.py` | Writes everything: races, powers, quests, questlines, Technique Scrolls (catalysts), bosses, `animecombat/dragonball.json`, `dragonball_evolution.json`, `dragonball_mechs.json`, `dragonball_armor_sets.json`, assets. Every technique no character slot took goes into a *Martial Arts Compendium* power so every technique of the wiki is learnable. |

Java: `dev.animecombat.dragonball` (Senzu Beans and other healing foods; the seven Dragon Balls of each set grant a wish).

Landmark guardians (structures from `tools/structures`) are listed in `GUARDIANS` in `gen/content.py`.
