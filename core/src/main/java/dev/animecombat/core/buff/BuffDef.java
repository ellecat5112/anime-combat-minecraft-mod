package dev.animecombat.core.buff;

import dev.animecombat.core.id.ContentId;
import dev.animecombat.core.stat.StatModifier;
import dev.animecombat.core.text.Display;
import java.util.List;

public record BuffDef(ContentId id, Display display, List<StatModifier> modifiers, int durationTicks, BuffDef.StackPolicy stacking, int maxStacks) {
   public BuffDef(ContentId id, Display display, List<StatModifier> modifiers, int durationTicks, BuffDef.StackPolicy stacking, int maxStacks) {
      modifiers = List.copyOf(modifiers);
      if (maxStacks < 1) {
         throw new IllegalArgumentException("maxStacks must be >= 1");
      } else {
         this.id = id;
         this.display = display;
         this.modifiers = modifiers;
         this.durationTicks = durationTicks;
         this.stacking = stacking;
         this.maxStacks = maxStacks;
      }
   }

   public boolean permanent() {
      return this.durationTicks <= 0;
   }

   public static enum StackPolicy {
      REFRESH,
      EXTEND,
      STACK,
      IGNORE;
   }
}
