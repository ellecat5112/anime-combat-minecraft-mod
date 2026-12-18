package dev.animecombat.core.content;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.stat.StatRequirements;
import dev.animecombat.core.text.Display;
import dev.animecombat.core.text.TextRef;
import java.util.List;

public record CatalystDef(ContentId id, Display display, List<UnlockTarget> unlocks, StatRequirements requirements, TextRef hint, boolean consumable) {
   public CatalystDef(ContentId id, Display display, List<UnlockTarget> unlocks, StatRequirements requirements, TextRef hint, boolean consumable) {
      unlocks = unlocks.stream().sorted().distinct().toList();
      this.id = id;
      this.display = display;
      this.unlocks = unlocks;
      this.requirements = requirements;
      this.hint = hint;
      this.consumable = consumable;
   }
}
