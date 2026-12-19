package dev.animecombat.core.content;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.stat.StatModifier;
import dev.animecombat.core.text.Display;
import java.util.List;

/**
 * A playable race (Saiyan, Namekian, Hollow, Fish-Man...). Any pack can add races under
 * {@code data/<ns>/animecombat/races/<id>.json}. A character slot holds one race: it applies the race's stat
 * modifiers, grants its racial powers, and decides which transformation lines the slot may enter
 * (each line is a power whose mode stages are the forms, unlocked one by one through quests).
 *
 * <pre>
 * { "name": "Saiyan", "description": "...", "icon": "minecraft:...", "group": "Dragon Ball",
 *   "modifiers": [{"stat": "hp", "add": 4}], "effects": ["minecraft:strength:0"],
 *   "traits": ["Zenkai: ..."], "powers": ["dragonball:saiyan_physiology"],
 *   "transformations": ["dragonball:super_saiyan", "dragonball:great_ape"], "tags": [], "hidden": false, "color": "#E8C040" }
 * </pre>
 */
public record RaceDef(
   ContentId id,
   Display display,
   String group,
   List<StatModifier> modifiers,
   List<String> effects,
   List<String> traits,
   List<ContentId> powers,
   List<ContentId> transformations,
   List<String> tags,
   boolean hidden,
   int color
) {
   public RaceDef {
      modifiers = List.copyOf(modifiers);
      effects = List.copyOf(effects);
      traits = List.copyOf(traits);
      powers = List.copyOf(powers);
      transformations = List.copyOf(transformations);
      tags = List.copyOf(tags);
      group = group == null ? "" : group;
   }

   public boolean allows(ContentId transformation) {
      return this.transformations.contains(transformation);
   }
}
