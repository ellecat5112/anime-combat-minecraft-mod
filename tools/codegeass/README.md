# Code Geass pack

`build.sh` regenerates the pack into `src/main/resources` (needs python3, numpy, Pillow).

## Mecha / vehicle framework (Java: `dev.animecombat.mecha`)

* `/animecombat/<ns>_mechs.json` lists `mechs` (rideable entities: size, armour, speed, flight, energy,
  up to four weapons = ability ids, seat, passengers) and `lines` (one activation key per line; each
  stage is a mech, unlocked by an ability on the player's active slot).
* **Activation Key**: use to deploy / recall your frame, right-click the frame to board. The key shows
  the frame it currently deploys and upgrades itself when you unlock the next stage.
* **Piloting**: WASD + mouse, Jump / Sprint to rise / descend in flying frames, ability keys 1-4 fire
  the weapons, Dash boosts, Heavy attack is a frame melee, Guard spends energy on a shield. Damage to
  the pilot goes to the frame; when it is destroyed the pilot ejects and the key needs a minute of
  repairs. **Energy Filler** recharges a frame (made from Sakuradite).
* AI frames are ordinary pack characters (`<frame>_unit` hostile, `<frame>_ally` allied) using the
  frame's rig and weapons. Named pilots board theirs mid-fight (`pilots` table) and eject when it falls.

## Geass (Java: `dev.animecombat.codegeass`)

Ability behaviours `codegeass:absolute_obedience` (order obey / die / stop / sleep / forget, once per
target), `memory_rewrite`, `time_freeze`, `mind_read`, `future_sight`, `geass_canceller` and `code`
(immortality: death is refused). Code bearers listed under `immortals` get the Code on spawn.

## Generator (`gen/`)

| file | what |
| --- | --- |
| `knightmares.py`, `frames.py` | every Mecha / Vehicle wiki page → a hand-built rig family (Lancelot, Guren, Gawain, Sutherland, Gloucester, Vincent, Tristan, Mordred, Galahad, tanks, VTOLs, battleships...), stats by generation, weapons from the armament list, upgrade lines |
| `roster.py` | 46 hand-built characters (Lelouch, C.C., Suzaku, Kallen, Charles, Schneizel, Cornelia, the Knights of the Round, the Geass Order, troops) |
| `wikigen.py` | every other wiki character: side, outfit, colours, Geass, Code and Knightmare from their page |
| `cg_skins.py` | 64x64 skins (Zero costume, uniforms, pilot suits, Round capes, robes, Geass eye) |
| `weapons.py` | 18 hand-modelled weapons (guns fire on right-click) |
| `cg_armor.py` | 7 layered 3D armour sets built with `tools/armor3d` |
| `content.py` | writes everything; `preview.py frames|weapons|armor` draws contact sheets |
