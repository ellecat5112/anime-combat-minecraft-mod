# Visual effects

Effects live in `assets/<namespace>/animecombat_vfx/<path>.json` as a list of `parts`. The shared engine
(`vfx/src/main/java/dev/animecombat/vfx/VfxEmitter.java`) turns parts into particles; the client draws them with the
mod's own full-bright particle (`animecombat:fx`: glow, white-hot core, spark, smoke) plus block debris and any
vanilla particle a part names.

## Part types

| type | what it draws | main fields |
| --- | --- | --- |
| `slash` | a crescent blade: glow body, white-hot edge, sparks off the tip | `radius`, `arc`, `roll`, `duration`, `thickness`, `color`, `glow_color`, `edge_color` |
| `ring` | an expanding ring (eases out), dust skirt when on the ground | `start_radius`, `end_radius`, `tilt`, `color` |
| `projectile` | glowing head, two-strand helix trail, impact pop at the end | `speed`, `lifetime`, `size`, `gravity`, `head_particle`, `trail_particle` |
| `aura` | rising flame tongues, embers, a pulsing foot ring | `radius`, `height`, `density`, `follow` |
| `burst` | flash, blast of glow and sparks | `count`, `spread`, `speed` |
| `beam` | a beam along the cast direction: shell, core, spiral, travelling rings, end blast | `length`, `width`, `core_color`, `spiral` |
| `lightning` | a jagged branching bolt, flickering | `length`, `branches`, `jitter`, `from_sky` |
| `dome` | a Domain Expansion barrier that unfolds, with a floor sigil | `radius`, `expand`, `secondary_color`, `segments` |
| `vortex` | spiralling arms around a white-hot eye | `radius`, `height`, `arms`, `spin`, `inward` |
| `pillar` | a column of energy erupting skyward | `radius`, `height`, `core_color` |
| `shockwave` | ground wave with a dust wall, flying block debris and glowing cracks | `radius`, `debris`, `cracks` |
| `orbit` | motes circling the anchor | `radius`, `count`, `speed`, `height` |
| `screen` | full-screen effect for those involved or within `radius` | `effect`: `flash`, `impact`, `tint`, `vignette`, `speedlines`, `letterbox`; `intensity` |
| `camera` | shake, FOV punch, hitstop | `shake`, `shake_ticks`, `fov_punch`, `hitstop`, `radius` |
| `sound` | a sound | `sound`, `volume`, `pitch`, `pitch_variance` |

Every part also takes `delay`, `anchor` (`origin`, `source`, `target`) and usually `offset` and `color`
(`#RRGGBB`). Very dark colours are drawn as a swirl of dark smoke rather than light.

A file can set `"pose"` (`slash`, `thrust`, `throw`, `cast`, `sign`, `power_up`, `slam`, or `none`): the caster
acts it out (players, characters, rigged mobs and mechs). Without it the pose is picked from the parts.

## Pack enhancer

`python3 tools/vfx/enhance.py [namespace...]` reads every power, works out what each effect is for (domain,
transformation, beam, slam, dash, ultimate...) and adds matching set pieces, marked `"flair": true`. It replaces
its own earlier additions on each run and never touches hand-written parts; `"handcrafted": true` opts a file out.
Domains also get `<vfx>_open.json`, played once when the domain unfolds. The SDS, Code Geass and One Piece
`build.sh` scripts run it after regenerating.

## Previews

`tools/vfx/preview/render.sh <namespace:path> [after-id] [out.gif]` renders the default branch's version next to
the working copy, using the same emitter the game uses (needs `./gradlew :vfx:jar :core:jar` first).

## Player settings

`/vfx screen full|reduced|off` (reduced swaps impact frames for a soft flash), `/vfx shake <0..2>`,
`/vfx poses on|off`, and `/vfx play <namespace:path>` to try any effect. Saved to `config/animecombat-vfx.properties`.
